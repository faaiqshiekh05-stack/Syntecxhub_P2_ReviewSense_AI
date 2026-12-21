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


def add_batch_and_reviews(db_engine, user_id, filename, reviews):
    TestSession = sessionmaker(autocommit=False, autoflush=False, bind=db_engine)
    db = TestSession()
    try:
        batch = models.Batch(user_id=user_id, filename=filename, category="General")
        db.add(batch)
        db.commit()
        db.refresh(batch)
        batch_id = batch.id
        for index, (text, label) in enumerate(reviews):
            review = models.Review(
                review_text=text,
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


def add_single_review(db_engine, user_id, text, label=None, created_at=None):
    TestSession = sessionmaker(autocommit=False, autoflush=False, bind=db_engine)
    db = TestSession()
    try:
        review = models.Review(
            review_text=text,
            user_id=user_id,
            category="General",
            product_name="Test product",
            created_at=created_at or datetime(2025, 1, 5),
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
    finally:
        db.close()


def test_dataset_intelligence_without_token_returns_401(client):
    response = client.get("/dataset-intelligence")
    assert response.status_code == 401


def test_dataset_intelligence_calculates_counts_and_batch_scope(client, db_engine, monkeypatch):
    user_id, headers = register_and_login(client, "User A", "a@example.com")
    batch_id = add_batch_and_reviews(
        db_engine,
        user_id,
        "quality.csv",
        [
            ("123456789", "Negative"),
            ("Great quality", "Positive"),
            (" great QUALITY ", "Positive"),
            ("", None),
        ],
    )
    add_single_review(db_engine, user_id, "Café", "Neutral")
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "")
    llm_mock = Mock()
    monkeypatch.setattr(ai_service, "ask_llm", llm_mock)

    response = client.get("/dataset-intelligence", headers=headers)
    assert response.status_code == 200
    stats = response.json()["stats"]
    assert stats["total_reviews"] == 5
    assert stats["empty_or_short_text"] == 3
    assert stats["duplicate_text"] == 1
    assert stats["non_ascii_reviews"] == 1
    assert stats["sentiment_balance"] == {
        "positive": {"count": 2, "percent": 40.0},
        "neutral": {"count": 1, "percent": 20.0},
        "negative": {"count": 1, "percent": 20.0},
        "unlabeled": {"count": 1, "percent": 20.0},
    }
    assert stats["average_review_length"] == 8.2
    assert stats["longest_review_length"] == 15
    assert stats["first_review_date"] == "2025-01-01T00:00:00"
    assert stats["last_review_date"] == "2025-01-05T00:00:00"
    assert stats["per_batch"] == [{
        "batch_id": batch_id,
        "name": "quality.csv",
        "review_count": 4,
    }]

    batch_response = client.get(
        f"/dataset-intelligence?batch_id={batch_id}",
        headers=headers,
    )
    batch_stats = batch_response.json()["stats"]
    assert batch_stats["total_reviews"] == 4
    assert batch_stats["reviews_in_batch"] == 4
    assert batch_stats["average_review_length"] == 9.25
    llm_mock.assert_not_called()


def test_dataset_intelligence_isolates_users_and_rejects_foreign_batch(client, db_engine, monkeypatch):
    user_a_id, headers_a = register_and_login(client, "User A", "a@example.com")
    user_b_id, headers_b = register_and_login(client, "User B", "b@example.com")
    add_batch_and_reviews(db_engine, user_a_id, "a.csv", [("User A review text", "Positive")])
    batch_b_id = add_batch_and_reviews(
        db_engine, user_b_id, "private-b.csv", [("Private User B review", "Negative")]
    )
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "")

    response = client.get("/dataset-intelligence", headers=headers_a)
    assert response.status_code == 200
    assert response.json()["stats"]["total_reviews"] == 1
    assert all(
        batch["name"] != "private-b.csv"
        for batch in response.json()["stats"]["per_batch"]
    )

    foreign_batch = client.get(
        f"/dataset-intelligence?batch_id={batch_b_id}",
        headers=headers_a,
    )
    assert foreign_batch.status_code == 404


def test_dataset_intelligence_without_llm_key_returns_stats_without_calling_llm(
    client, db_engine, monkeypatch
):
    user_id, headers = register_and_login(client, "User A", "a@example.com")
    add_single_review(db_engine, user_id, "A complete review")
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "")
    llm_mock = Mock()
    monkeypatch.setattr(ai_service, "ask_llm", llm_mock)

    response = client.get("/dataset-intelligence", headers=headers)

    assert response.status_code == 200
    body = response.json()
    assert body["stats"]["total_reviews"] == 1
    assert body["ai_summary"] is None
    assert body["ai_error"] == "AI is not configured. Add LLM_API_KEY to backend/.env."
    llm_mock.assert_not_called()


def test_dataset_intelligence_includes_stats_in_mocked_ai_prompt(client, db_engine, monkeypatch):
    user_id, headers = register_and_login(client, "User A", "a@example.com")
    add_single_review(db_engine, user_id, "A sufficiently long review.", "Positive")
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "test-key")
    llm_mock = Mock(return_value="One issue found; clean duplicate and short entries.")
    monkeypatch.setattr(ai_service, "ask_llm", llm_mock)

    response = client.get("/dataset-intelligence", headers=headers)

    assert response.status_code == 200
    body = response.json()
    assert body["ai_summary"] == "One issue found; clean duplicate and short entries."
    assert body["ai_error"] is None
    system_prompt, user_prompt = llm_mock.call_args.args
    assert "data quality analyst" in system_prompt
    assert '"total_reviews": 1' in user_prompt
    assert '"positive": {"count": 1, "percent": 100.0}' in user_prompt
    assert "A sufficiently long review." not in user_prompt


def test_dataset_intelligence_llm_failure_keeps_stats_and_returns_short_error(
    client, db_engine, monkeypatch
):
    user_id, headers = register_and_login(client, "User A", "a@example.com")
    add_single_review(db_engine, user_id, "A sufficiently long review.", "Neutral")
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "test-key")
    llm_mock = Mock(side_effect=RuntimeError("private provider error"))
    monkeypatch.setattr(ai_service, "ask_llm", llm_mock)

    response = client.get("/dataset-intelligence", headers=headers)

    assert response.status_code == 200
    body = response.json()
    assert body["stats"]["total_reviews"] == 1
    assert body["ai_summary"] is None
    assert body["ai_error"] == "The AI summary is temporarily unavailable."


def test_dataset_intelligence_exposes_ai_unavailable_message(
    client, db_engine, monkeypatch
):
    user_id, headers = register_and_login(client, "User A", "a@example.com")
    add_single_review(db_engine, user_id, "A sufficiently long review.", "Neutral")
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "test-key")
    llm_mock = Mock(
        side_effect=ai_service.AIUnavailable(
            "The AI service is rate limited. Wait a minute and try again."
        )
    )
    monkeypatch.setattr(ai_service, "ask_llm", llm_mock)

    response = client.get("/dataset-intelligence", headers=headers)

    assert response.status_code == 200
    body = response.json()
    assert body["stats"]["total_reviews"] == 1
    assert body["ai_summary"] is None
    assert body["ai_error"] == (
        "The AI service is rate limited. Wait a minute and try again."
    )
