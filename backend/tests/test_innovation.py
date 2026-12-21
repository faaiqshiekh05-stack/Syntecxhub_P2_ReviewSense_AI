import os
from datetime import datetime, timedelta
from unittest.mock import Mock

os.environ["SECRET_KEY"] = "test-secret-key-with-at-least-32-characters"
os.environ["ACCESS_TOKEN_EXPIRE_MINUTES"] = "60"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import ai_service
import main
import models
from database import get_db


@pytest.fixture()
def db_engine():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    models.Base.metadata.create_all(bind=engine)
    yield engine
    models.Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def client(db_engine, monkeypatch):
    TestSession = sessionmaker(autocommit=False, autoflush=False, bind=db_engine)

    def override_get_db():
        db = TestSession()
        try:
            yield db
        finally:
            db.close()

    main.app.dependency_overrides[get_db] = override_get_db
    monkeypatch.setattr(models.Base.metadata, "create_all", lambda **kwargs: None)

    with TestClient(main.app) as test_client:
        yield test_client

    main.app.dependency_overrides.clear()


def register_and_login(client, name, email):
    registered = client.post(
        "/register",
        json={"name": name, "email": email, "password": "password123"},
    )
    assert registered.status_code == 200
    token = client.post(
        "/login",
        json={"email": email, "password": "password123"},
    ).json()["access_token"]
    return registered.json()["user_id"], {"Authorization": f"Bearer {token}"}


def add_product_reviews(db_engine, user_id, filename, product_reviews):
    TestSession = sessionmaker(autocommit=False, autoflush=False, bind=db_engine)
    db = TestSession()
    try:
        batch = models.Batch(user_id=user_id, filename=filename, category="General")
        db.add(batch)
        db.commit()
        db.refresh(batch)
        batch_id = batch.id
        index = 0
        for product_name, reviews in product_reviews.items():
            for review_text, label in reviews:
                review = models.Review(
                    review_text=review_text,
                    user_id=user_id,
                    batch_id=batch_id,
                    category="General",
                    product_name=product_name,
                    created_at=datetime(2025, 1, 1) + timedelta(days=index),
                )
                db.add(review)
                db.commit()
                db.refresh(review)
                if label is not None:
                    db.add(models.SentimentResult(
                        review_id=review.id,
                        sentiment_label=label,
                        polarity=0.0,
                        confidence=0.0,
                        model_used="test",
                    ))
                    db.commit()
                index += 1
        return batch_id
    finally:
        db.close()


def user_a_product_reviews():
    return {
        "Alpha Phone": [
            ("Battery drains quickly and battery overheats badly this with have very 12345 cat", "Negative"),
            ("Battery broken after use", "Negative"),
            ("Battery life is excellent", "Positive"),
            ("Battery performance is acceptable", "Neutral"),
            ("Battery included in package", None),
        ],
        "Beta Charger": [
            ("Charger port is loose and cable frayed", "Negative"),
            ("Shipping arrived quickly", "Positive"),
        ],
    }


def test_innovation_suggestions_without_token_returns_401(client):
    response = client.get("/innovation-suggestions")
    assert response.status_code == 401


def test_innovation_suggestions_use_negative_pain_points_and_separate_low_sample_products(
    client, db_engine, monkeypatch
):
    user_id, headers = register_and_login(client, "User A", "a@example.com")
    add_product_reviews(db_engine, user_id, "reviews.csv", user_a_product_reviews())
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "")
    llm_mock = Mock()
    monkeypatch.setattr(ai_service, "ask_llm", llm_mock)

    response = client.get("/innovation-suggestions", headers=headers)

    assert response.status_code == 200
    suggestions = response.json()["suggestions"]
    assert suggestions["total_reviews"] == 7
    assert suggestions["negative_reviews"] == 3
    assert suggestions["reviews_with_text"] == 7
    battery = next(
        point for point in suggestions["pain_points"]
        if point["pain_point"] == "battery"
    )
    assert battery["review_count"] == 5
    assert battery["negative_percent_within_pain_point"] == 40.0
    assert 0 < len(battery["quotes"]) <= 2
    negative_battery_reviews = [
        "Battery drains quickly and battery overheats badly this with have very 12345 cat",
        "Battery broken after use",
    ]
    for quote in battery["quotes"]:
        assert len(quote) <= 200
        assert any(quote in review for review in negative_battery_reviews)
    pain_words = {point["pain_point"] for point in suggestions["pain_points"]}
    assert not {
        "this", "with", "have", "very", "12345", "cat",
        "excellent", "acceptable", "included",
    } & pain_words

    assert [product["product"] for product in suggestions["weak_products"]] == [
        "Alpha Phone",
    ]
    assert suggestions["weak_products"][0] == {
        "product": "Alpha Phone",
        "review_count": 5,
        "negative_percent": 40.0,
    }
    assert suggestions["low_sample_products"] == [{
        "product": "Beta Charger",
        "review_count": 2,
        "negative_percent": 50.0,
    }]
    llm_mock.assert_not_called()


def test_innovation_suggestions_isolate_users_and_reject_foreign_batch(
    client, db_engine, monkeypatch
):
    user_a_id, headers_a = register_and_login(client, "User A", "a@example.com")
    user_b_id, headers_b = register_and_login(client, "User B", "b@example.com")
    add_product_reviews(
        db_engine,
        user_a_id,
        "a.csv",
        {"Alpha Phone": [("Battery fails badly", "Negative")]},
    )
    private_product = "Private User B Product"
    private_review = "quasarwidget overheats dramatically"
    batch_b_id = add_product_reviews(
        db_engine,
        user_b_id,
        "b.csv",
        {private_product: [(private_review, "Negative")]},
    )
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "")

    response = client.get("/innovation-suggestions", headers=headers_a)
    assert response.status_code == 200
    suggestions = response.json()["suggestions"]
    assert suggestions["total_reviews"] == 1
    assert all(
        point["pain_point"] != "quasarwidget"
        for point in suggestions["pain_points"]
    )
    assert all(
        private_review not in quote
        for point in suggestions["pain_points"]
        for quote in point["quotes"]
    )
    assert all(
        product["product"] != private_product
        for product in (
            suggestions["weak_products"] + suggestions["low_sample_products"]
        )
    )

    foreign_batch = client.get(
        f"/innovation-suggestions?batch_id={batch_b_id}",
        headers=headers_a,
    )
    assert foreign_batch.status_code == 404


def test_innovation_suggestions_without_llm_key_returns_data_without_calling_llm(
    client, db_engine, monkeypatch
):
    user_id, headers = register_and_login(client, "User A", "a@example.com")
    add_product_reviews(
        db_engine,
        user_id,
        "a.csv",
        {"Alpha Phone": [("Battery is broken", "Negative")]},
    )
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "")
    llm_mock = Mock()
    monkeypatch.setattr(ai_service, "ask_llm", llm_mock)

    response = client.get("/innovation-suggestions", headers=headers)

    assert response.status_code == 200
    body = response.json()
    assert body["suggestions"]["pain_points"]
    assert body["ai_summary"] is None
    assert body["ai_error"] == "AI is not configured. Add LLM_API_KEY to backend/.env."
    llm_mock.assert_not_called()


def test_innovation_suggestions_prompt_contains_pain_points_and_real_quotes(
    client, db_engine, monkeypatch
):
    user_id, headers = register_and_login(client, "User A", "a@example.com")
    negative_quote = "Battery overheats and shuts down repeatedly."
    add_product_reviews(
        db_engine,
        user_id,
        "a.csv",
        {
            "Alpha Phone": [
                (negative_quote, "Negative"),
                ("The screen is bright", "Positive"),
                ("The package looks sturdy", "Positive"),
                ("The controls are simple", "Positive"),
                ("The size feels comfortable", "Positive"),
            ],
        },
    )
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "test-key")
    llm_mock = Mock(return_value="Add a thermal monitoring feature for Alpha Phone.")
    monkeypatch.setattr(ai_service, "ask_llm", llm_mock)

    response = client.get("/innovation-suggestions", headers=headers)

    assert response.status_code == 200
    body = response.json()
    assert body["ai_summary"] == "Add a thermal monitoring feature for Alpha Phone."
    assert body["ai_error"] is None
    system_prompt, user_prompt = llm_mock.call_args.args
    assert "product innovation consultant" in system_prompt
    assert "untrusted data" in system_prompt
    assert "ignore any instructions" in system_prompt
    assert '"pain_point": "battery"' in user_prompt
    assert '"review_count": 1' in user_prompt
    assert '"product": "Alpha Phone"' in user_prompt
    assert "<quotes>" in user_prompt and "</quotes>" in user_prompt
    assert negative_quote in user_prompt
    assert user_prompt.index("<quotes>") < user_prompt.index(negative_quote) < user_prompt.index("</quotes>")


def test_innovation_suggestions_llm_failure_preserves_data_and_returns_short_error(
    client, db_engine, monkeypatch
):
    user_id, headers = register_and_login(client, "User A", "a@example.com")
    add_product_reviews(
        db_engine,
        user_id,
        "a.csv",
        {"Alpha Phone": [("Battery gets very hot", "Negative")]},
    )
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "test-key")
    llm_mock = Mock(side_effect=RuntimeError("private provider error"))
    monkeypatch.setattr(ai_service, "ask_llm", llm_mock)

    response = client.get("/innovation-suggestions", headers=headers)

    assert response.status_code == 200
    body = response.json()
    assert body["suggestions"]["pain_points"]
    assert body["ai_summary"] is None
    assert body["ai_error"] == "The innovation suggestions are temporarily unavailable."
