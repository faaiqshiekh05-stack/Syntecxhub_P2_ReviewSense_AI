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


def add_reviews(db_engine, user_id, filename, reviews):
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


def journey_reviews():
    return [
        ("Found the brand through a recommendation before checkout to order", "Positive"),
        ("Price and payment were expensive at checkout", "Negative"),
        ("Package arrived late by courier", "Negative"),
        ("Battery quality worked well with durable material", "Neutral"),
        ("Customer care gave a helpful response", None),
        ("Color looks lovely", "Positive"),
    ]


def test_customer_journey_without_token_returns_401(client):
    response = client.get("/customer-journey")
    assert response.status_code == 401


def test_customer_journey_maps_stages_counts_sentiments_and_real_evidence(
    client, db_engine, monkeypatch
):
    user_id, headers = register_and_login(client, "User A", "a@example.com")
    batch_id = add_reviews(db_engine, user_id, "journey.csv", journey_reviews())
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "")
    llm_mock = Mock()
    monkeypatch.setattr(ai_service, "ask_llm", llm_mock)

    response = client.get("/customer-journey", headers=headers)

    assert response.status_code == 200
    journey = response.json()["journey"]
    assert journey["total_reviews"] == 6
    assert journey["classified_reviews"] == 5
    assert journey["unclassified_reviews"] == 1
    assert [stage["stage"] for stage in journey["stages"]] == [
        "discovery", "purchase", "delivery", "use", "support",
    ]
    assert journey["date_range"] == {
        "first": "2025-01-01T00:00:00",
        "last": "2025-01-06T00:00:00",
    }

    discovery, purchase, delivery, use, support = journey["stages"]
    assert discovery["review_count"] == 1
    assert discovery["positive_count"] == 1
    assert discovery["negative_count"] == 0
    assert discovery["percent_of_classified"] == 20.0
    assert purchase["review_count"] == 2
    assert purchase["positive_count"] == 1
    assert purchase["negative_count"] == 1
    assert purchase["negative_percent"] == 50.0
    assert purchase["percent_of_classified"] == 40.0
    assert delivery["review_count"] == 1
    assert delivery["negative_count"] == 1
    assert delivery["negative_percent"] == 100.0
    assert use["review_count"] == 1
    assert use["neutral_count"] == 1
    assert support["review_count"] == 1
    assert support["unlabeled_count"] == 1
    assert all(stage["keywords"] for stage in journey["stages"])
    assert purchase["evidence"][0] == "Price and payment were expensive at checkout"
    assert delivery["evidence"] == ["Package arrived late by courier"]
    for stage in journey["stages"]:
        assert len(stage["evidence"]) <= 3
        for quote in stage["evidence"]:
            assert len(quote) <= 200
            assert any(quote in review_text for review_text, _ in journey_reviews())
    llm_mock.assert_not_called()

    batch_response = client.get(
        f"/customer-journey?batch_id={batch_id}",
        headers=headers,
    )
    assert batch_response.status_code == 200
    assert batch_response.json()["journey"]["total_reviews"] == 6


def test_customer_journey_isolates_users_and_rejects_foreign_batch(
    client, db_engine, monkeypatch
):
    user_a_id, headers_a = register_and_login(client, "User A", "a@example.com")
    user_b_id, headers_b = register_and_login(client, "User B", "b@example.com")
    add_reviews(
        db_engine,
        user_a_id,
        "a.csv",
        [("I found this product by searching online", "Positive")],
    )
    private_text = "Customer care refund for quasarwidget"
    batch_b_id = add_reviews(
        db_engine,
        user_b_id,
        "b.csv",
        [(private_text, "Negative")],
    )
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "")

    response = client.get("/customer-journey", headers=headers_a)
    assert response.status_code == 200
    journey = response.json()["journey"]
    assert journey["total_reviews"] == 1
    assert journey["unclassified_reviews"] == 0
    assert sum(stage["review_count"] for stage in journey["stages"]) == 1
    assert all(
        private_text not in quote
        for stage in journey["stages"]
        for quote in stage["evidence"]
    )
    assert all(
        "quasarwidget" not in keyword
        for stage in journey["stages"]
        for keyword in stage["keywords"]
    )

    foreign_batch = client.get(
        f"/customer-journey?batch_id={batch_b_id}",
        headers=headers_a,
    )
    assert foreign_batch.status_code == 404


def test_customer_journey_without_llm_key_returns_data_without_calling_llm(
    client, db_engine, monkeypatch
):
    user_id, headers = register_and_login(client, "User A", "a@example.com")
    add_reviews(
        db_engine,
        user_id,
        "a.csv",
        [("Delivery package arrived safely", "Positive")],
    )
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "")
    llm_mock = Mock()
    monkeypatch.setattr(ai_service, "ask_llm", llm_mock)

    response = client.get("/customer-journey", headers=headers)

    assert response.status_code == 200
    body = response.json()
    assert body["journey"]["stages"][2]["review_count"] == 1
    assert body["ai_summary"] is None
    assert body["ai_error"] == "AI is not configured. Add LLM_API_KEY to backend/.env."
    llm_mock.assert_not_called()


def test_customer_journey_prompt_contains_stage_numbers_and_real_quotes(
    client, db_engine, monkeypatch
):
    user_id, headers = register_and_login(client, "User A", "a@example.com")
    review_text = "Package arrived late after shipping."
    add_reviews(
        db_engine,
        user_id,
        "a.csv",
        [(review_text, "Negative")],
    )
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "test-key")
    llm_mock = Mock(return_value="Delivery is the main point of friction.")
    monkeypatch.setattr(ai_service, "ask_llm", llm_mock)

    response = client.get("/customer-journey", headers=headers)

    assert response.status_code == 200
    body = response.json()
    assert body["ai_summary"] == "Delivery is the main point of friction."
    assert body["ai_error"] is None
    system_prompt, user_prompt = llm_mock.call_args.args
    assert "customer journey analyst" in system_prompt
    assert "untrusted data" in system_prompt
    assert "ignore any instructions" in system_prompt
    assert '"stage": "delivery"' in user_prompt
    assert '"negative_count": 1' in user_prompt
    assert "<quotes>" in user_prompt and "</quotes>" in user_prompt
    assert review_text in user_prompt
    assert user_prompt.index("<quotes>") < user_prompt.index(review_text) < user_prompt.index("</quotes>")


def test_customer_journey_llm_failure_preserves_data_and_returns_short_error(
    client, db_engine, monkeypatch
):
    user_id, headers = register_and_login(client, "User A", "a@example.com")
    add_reviews(
        db_engine,
        user_id,
        "a.csv",
        [("The battery worked well", "Positive")],
    )
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "test-key")
    llm_mock = Mock(side_effect=RuntimeError("private provider error"))
    monkeypatch.setattr(ai_service, "ask_llm", llm_mock)

    response = client.get("/customer-journey", headers=headers)

    assert response.status_code == 200
    body = response.json()
    assert body["journey"]["stages"][3]["review_count"] == 1
    assert body["ai_summary"] is None
    assert body["ai_error"] == "The customer journey summary is temporarily unavailable."


def test_customer_journey_date_range_is_null_when_date_column_is_absent(
    client, db_engine, monkeypatch
):
    user_id, headers = register_and_login(client, "User A", "a@example.com")
    add_reviews(
        db_engine,
        user_id,
        "a.csv",
        [("Payment at checkout was easy", "Positive")],
    )
    with db_engine.begin() as connection:
        connection.exec_driver_sql("ALTER TABLE reviews DROP COLUMN created_at")
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "")

    response = client.get("/customer-journey", headers=headers)

    assert response.status_code == 200
    assert response.json()["journey"]["date_range"] is None
