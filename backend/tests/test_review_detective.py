import json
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
    test_session = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=db_engine,
    )

    def override_get_db():
        db = test_session()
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


def add_reviews(db_engine, user_id, entries, batch_id=None):
    test_session = sessionmaker(bind=db_engine)
    db = test_session()
    try:
        if batch_id is None:
            batch = models.Batch(user_id=user_id, filename="detective.csv")
            db.add(batch)
            db.commit()
            db.refresh(batch)
            batch_id = batch.id
        ids = []
        for index, entry in enumerate(entries):
            review = models.Review(
                review_text=entry.get("text", "Battery issue"),
                user_id=user_id,
                batch_id=batch_id,
                product_name=entry.get("product", "Phone"),
                created_at=datetime(2025, 1, 1) + timedelta(days=index),
            )
            db.add(review)
            db.flush()
            db.add(
                models.SentimentResult(
                    review_id=review.id,
                    sentiment_label=entry.get("sentiment", "Negative"),
                    polarity=entry.get("polarity", -0.5),
                    confidence=0.9,
                    model_used="TextBlob (Fast)",
                )
            )
            ids.append(review.id)
        db.commit()
        return batch_id, ids
    finally:
        db.close()


def test_both_routes_require_authentication(client):
    assert client.get("/review-detective/evidence").status_code == 401
    assert client.post("/review-detective/causes", json={}).status_code == 401


def test_evidence_requires_product_or_topic(client):
    _, headers = register_and_login(client, "User A", "a@example.com")
    response = client.get("/review-detective/evidence", headers=headers)
    assert response.status_code == 400
    causes_response = client.post(
        "/review-detective/causes",
        headers=headers,
        json={},
    )
    assert causes_response.status_code == 400


def test_product_match_is_case_insensitive_and_user_scoped(client, db_engine):
    user_a_id, headers_a = register_and_login(client, "User A", "a@example.com")
    user_b_id, _ = register_and_login(client, "User B", "b@example.com")
    add_reviews(
        db_engine,
        user_a_id,
        [{"text": "The phone battery fails", "product": "Phone"}],
    )
    add_reviews(
        db_engine,
        user_b_id,
        [{"text": "The phone battery fails", "product": "Phone"}],
    )

    response = client.get(
        "/review-detective/evidence",
        params={"product_name": "pHoNe"},
        headers=headers_a,
    )
    assert response.status_code == 200
    body = response.json()
    assert body["total_matched"] == 1
    assert len(body["reviews"]) == 1
    assert body["reviews"][0]["product_name"] == "Phone"


def test_topic_match_and_keyword_counts(client, db_engine):
    user_id, headers = register_and_login(client, "User A", "topic@example.com")
    add_reviews(
        db_engine,
        user_id,
        [
            {"text": "Battery life is poor; delivery was late"},
            {"text": "Battery drains quickly"},
            {"text": "Late delivery but no battery problem"},
            {"text": "The screen is cracked"},
        ],
    )

    response = client.get(
        "/review-detective/evidence",
        params={"topic": "  battery delivery  "},
        headers=headers,
    )
    assert response.status_code == 200
    body = response.json()
    assert body["total_matched"] == 3
    assert body["keyword_counts"] == {"battery": 3, "delivery": 2}
    assert body["filters"]["topic"] == "battery delivery"


def test_batch_filter_and_foreign_or_missing_batch_return_404(client, db_engine):
    user_a_id, headers_a = register_and_login(client, "User A", "batch-a@example.com")
    user_b_id, _ = register_and_login(client, "User B", "batch-b@example.com")
    own_batch, _ = add_reviews(
        db_engine,
        user_a_id,
        [{"text": "Battery issue in my batch"}],
    )
    foreign_batch, _ = add_reviews(
        db_engine,
        user_b_id,
        [{"text": "Battery issue in a private batch"}],
    )

    own_response = client.get(
        "/review-detective/evidence",
        params={"topic": "battery", "batch_id": own_batch},
        headers=headers_a,
    )
    assert own_response.status_code == 200
    assert own_response.json()["total_matched"] == 1
    assert own_response.json()["reviews"][0]["text"] == "Battery issue in my batch"

    assert client.get(
        "/review-detective/evidence",
        params={"topic": "battery", "batch_id": foreign_batch},
        headers=headers_a,
    ).status_code == 404
    assert client.get(
        "/review-detective/evidence",
        params={"topic": "battery", "batch_id": 999999},
        headers=headers_a,
    ).status_code == 404


def test_fewer_than_three_matches_does_not_call_llm(client, db_engine, monkeypatch):
    user_id, headers = register_and_login(client, "User A", "few@example.com")
    add_reviews(
        db_engine,
        user_id,
        [{"text": "Battery issue"}, {"text": "Battery is weak"}],
    )
    llm_mock = Mock()
    monkeypatch.setattr(ai_service, "ask_llm", llm_mock)
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "configured-test-key")

    response = client.post(
        "/review-detective/causes",
        headers=headers,
        json={"topic": "battery"},
    )
    assert response.status_code == 200
    assert response.json() == {
        "causes": [],
        "used_reviews": 2,
        "message": (
            "Not enough matching reviews to suggest causes "
            "(found 2). Add more reviews first."
        ),
    }
    llm_mock.assert_not_called()


def test_valid_llm_causes_are_returned_with_evidence_ids(
    client, db_engine, monkeypatch
):
    user_id, headers = register_and_login(client, "User A", "valid@example.com")
    _, review_ids = add_reviews(
        db_engine,
        user_id,
        [{"text": f"Battery drains quickly, review {index}"} for index in range(3)],
    )
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "configured-test-key")
    mock = Mock(
        return_value=json.dumps(
            {"causes": [{"cause": "Battery drains quickly", "review_ids": review_ids[:2]}]}
        )
    )
    monkeypatch.setattr(ai_service, "ask_llm", mock)
    response = client.post(
        "/review-detective/causes",
        headers=headers,
        json={"topic": "battery"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["causes"] == [
        {"cause": "Battery drains quickly", "review_ids": review_ids[:2]}
    ]
    assert body["used_reviews"] == 3
    assert len(body["evidence"]) == 3
    mock.assert_called_once()


def test_unknown_review_ids_are_dropped_and_counted(client, db_engine, monkeypatch):
    user_id, headers = register_and_login(client, "User A", "unknown@example.com")
    _, review_ids = add_reviews(
        db_engine,
        user_id,
        [{"text": f"Battery issue {index}"} for index in range(3)],
    )
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "configured-test-key")
    monkeypatch.setattr(
        ai_service,
        "ask_llm",
        lambda *args: json.dumps(
            {
                "causes": [
                    {"cause": "Supported", "review_ids": [review_ids[0]]},
                    {"cause": "Unsupported", "review_ids": [987654]},
                ]
            }
        ),
    )

    response = client.post(
        "/review-detective/causes",
        headers=headers,
        json={"topic": "battery"},
    )
    assert response.status_code == 200
    assert response.json()["causes"] == [
        {"cause": "Supported", "review_ids": [review_ids[0]]}
    ]
    assert response.json()["dropped_causes"] == 1


def test_invalid_llm_json_returns_safe_ai_error(client, db_engine, monkeypatch):
    user_id, headers = register_and_login(client, "User A", "invalid@example.com")
    add_reviews(
        db_engine,
        user_id,
        [{"text": f"Battery issue {index}"} for index in range(3)],
    )
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "configured-test-key")
    monkeypatch.setattr(ai_service, "ask_llm", lambda *args: "not valid JSON")

    response = client.post(
        "/review-detective/causes",
        headers=headers,
        json={"topic": "battery"},
    )
    assert response.status_code == 200
    assert response.json()["causes"] == []
    assert response.json()["ai_error"] == (
        "The AI reply could not be used. No causes were shown."
    )
    assert "not valid JSON" not in response.text


def test_missing_llm_key_returns_503_without_calling_llm(
    client, db_engine, monkeypatch
):
    user_id, headers = register_and_login(client, "User A", "missing-key@example.com")
    add_reviews(
        db_engine,
        user_id,
        [{"text": f"Battery issue {index}"} for index in range(3)],
    )
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "")
    mock = Mock()
    monkeypatch.setattr(ai_service, "ask_llm", mock)

    response = client.post(
        "/review-detective/causes",
        headers=headers,
        json={"topic": "battery"},
    )
    assert response.status_code == 503
    assert response.json()["detail"] == (
        "AI is not configured. Add LLM_API_KEY to backend/.env."
    )
    mock.assert_not_called()


def test_llm_exception_returns_short_502(client, db_engine, monkeypatch):
    user_id, headers = register_and_login(client, "User A", "llm-error@example.com")
    add_reviews(
        db_engine,
        user_id,
        [{"text": f"Battery issue {index}"} for index in range(3)],
    )
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "configured-test-key")

    def fail_llm(*args):
        raise RuntimeError("sensitive provider detail")

    monkeypatch.setattr(ai_service, "ask_llm", fail_llm)
    response = client.post(
        "/review-detective/causes",
        headers=headers,
        json={"topic": "battery"},
    )
    assert response.status_code == 502
    assert response.json()["detail"] == "The AI service is temporarily unavailable."
    assert "sensitive provider detail" not in response.text
