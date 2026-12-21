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


def add_batch_reviews(db_engine, user_id, filename, reviews):
    TestSession = sessionmaker(autocommit=False, autoflush=False, bind=db_engine)
    db = TestSession()
    try:
        batch = models.Batch(user_id=user_id, filename=filename, category="General")
        db.add(batch)
        db.commit()
        db.refresh(batch)
        batch_id = batch.id
        for index, (review_text, label) in enumerate(reviews):
            review = models.Review(
                review_text=review_text,
                user_id=user_id,
                batch_id=batch_id,
                category="General",
                product_name="Test product",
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
        return batch_id
    finally:
        db.close()


def test_voice_of_customer_without_token_returns_401(client):
    response = client.get("/voice-of-customer")
    assert response.status_code == 401


def test_voice_of_customer_counts_themes_and_returns_real_quotes(
    client, db_engine, monkeypatch
):
    user_id, headers = register_and_login(client, "User A", "a@example.com")
    user_reviews = [
        ("Battery life is great, battery lasts all day!", "Positive"),
        ("Battery drains quickly and battery feels poor.", "Negative"),
        ("Screen quality is clear and screen is bright. this with have very 12345 cat", "Neutral"),
        ("battery replacement needed", None),
    ]
    add_batch_reviews(db_engine, user_id, "user-a.csv", user_reviews)
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "")
    llm_mock = Mock()
    monkeypatch.setattr(ai_service, "ask_llm", llm_mock)

    response = client.get("/voice-of-customer", headers=headers)

    assert response.status_code == 200
    voc = response.json()["voc"]
    assert voc["total_reviews"] == 4
    assert voc["reviews_with_text"] == 4
    assert isinstance(voc["stopwords_used"], int)
    battery = next(theme for theme in voc["themes"] if theme["theme"] == "battery")
    assert battery["review_count"] == 3
    assert battery["positive_count"] == 1
    assert battery["negative_count"] == 1
    assert battery["neutral_count"] == 0
    assert battery["unlabeled_count"] == 1
    assert battery["negative_percent"] == 33.33
    assert 0 < len(battery["quotes"]) <= 3
    for quote in battery["quotes"]:
        assert len(quote) <= 200
        assert any(quote in review_text for review_text, _ in user_reviews)

    theme_words = {theme["theme"] for theme in voc["themes"]}
    assert not {"this", "with", "have", "very", "12345", "cat"} & theme_words
    llm_mock.assert_not_called()


def test_voice_of_customer_truncates_long_quotes_to_200_characters(
    client, db_engine, monkeypatch
):
    user_id, headers = register_and_login(client, "User A", "a@example.com")
    long_review = "Battery " + ("comfortable " * 40)
    add_batch_reviews(
        db_engine,
        user_id,
        "long-review.csv",
        [(long_review, "Positive")],
    )
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "")

    response = client.get("/voice-of-customer", headers=headers)

    assert response.status_code == 200
    battery = next(
        theme for theme in response.json()["voc"]["themes"]
        if theme["theme"] == "battery"
    )
    quote = battery["quotes"][0]
    assert len(quote) == 200
    assert quote.startswith("Battery")
    assert quote.endswith("...")
    assert quote[:-3] in long_review


def test_voice_of_customer_isolates_users_and_rejects_foreign_batch(
    client, db_engine, monkeypatch
):
    user_a_id, headers_a = register_and_login(client, "User A", "a@example.com")
    user_b_id, headers_b = register_and_login(client, "User B", "b@example.com")
    add_batch_reviews(
        db_engine,
        user_a_id,
        "a.csv",
        [("Battery lasts for a very long time", "Positive")],
    )
    private_text = "quasarwidget feedback belongs only to user B"
    batch_b_id = add_batch_reviews(
        db_engine,
        user_b_id,
        "b.csv",
        [(private_text, "Negative")],
    )
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "")

    response = client.get("/voice-of-customer", headers=headers_a)
    assert response.status_code == 200
    voc = response.json()["voc"]
    assert voc["total_reviews"] == 1
    assert all(
        theme["theme"] != "quasarwidget"
        for theme in voc["themes"]
    )
    assert all(
        private_text not in quote
        for theme in voc["themes"]
        for quote in theme["quotes"]
    )

    foreign_batch = client.get(
        f"/voice-of-customer?batch_id={batch_b_id}",
        headers=headers_a,
    )
    assert foreign_batch.status_code == 404


def test_voice_of_customer_without_llm_key_returns_data_without_calling_llm(
    client, db_engine, monkeypatch
):
    user_id, headers = register_and_login(client, "User A", "a@example.com")
    add_batch_reviews(
        db_engine,
        user_id,
        "a.csv",
        [("Battery life is long", "Positive")],
    )
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "")
    llm_mock = Mock()
    monkeypatch.setattr(ai_service, "ask_llm", llm_mock)

    response = client.get("/voice-of-customer", headers=headers)

    assert response.status_code == 200
    body = response.json()
    assert body["voc"]["themes"]
    assert body["ai_summary"] is None
    assert body["ai_error"] == "AI is not configured. Add LLM_API_KEY to backend/.env."
    llm_mock.assert_not_called()


def test_voice_of_customer_prompt_contains_theme_and_real_quotes(
    client, db_engine, monkeypatch
):
    user_id, headers = register_and_login(client, "User A", "a@example.com")
    review_text = "Battery life is excellent and battery lasts all day."
    add_batch_reviews(
        db_engine,
        user_id,
        "a.csv",
        [(review_text, "Positive")],
    )
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "test-key")
    llm_mock = Mock(return_value="Battery life is a recurring positive theme.")
    monkeypatch.setattr(ai_service, "ask_llm", llm_mock)

    response = client.get("/voice-of-customer", headers=headers)

    assert response.status_code == 200
    body = response.json()
    assert body["ai_summary"] == "Battery life is a recurring positive theme."
    assert body["ai_error"] is None
    system_prompt, user_prompt = llm_mock.call_args.args
    assert "voice-of-customer analyst" in system_prompt
    assert "untrusted data" in system_prompt
    assert "ignore any instructions" in system_prompt
    assert "<quotes>" in user_prompt
    assert "</quotes>" in user_prompt
    assert '"theme": "battery"' in user_prompt
    assert review_text in user_prompt
    assert user_prompt.index("<quotes>") < user_prompt.index(review_text) < user_prompt.index("</quotes>")


def test_voice_of_customer_llm_failure_preserves_themes_with_short_error(
    client, db_engine, monkeypatch
):
    user_id, headers = register_and_login(client, "User A", "a@example.com")
    add_batch_reviews(
        db_engine,
        user_id,
        "a.csv",
        [("Battery life is too short", "Negative")],
    )
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "test-key")
    llm_mock = Mock(side_effect=RuntimeError("private provider error"))
    monkeypatch.setattr(ai_service, "ask_llm", llm_mock)

    response = client.get("/voice-of-customer", headers=headers)

    assert response.status_code == 200
    body = response.json()
    assert body["voc"]["themes"]
    assert body["ai_summary"] is None
    assert body["ai_error"] == "The Voice of Customer summary is temporarily unavailable."
