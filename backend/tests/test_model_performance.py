import os
from datetime import datetime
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
        for index, (text, label, confidence, polarity) in enumerate(reviews):
            review = models.Review(
                review_text=text,
                user_id=user_id,
                batch_id=batch_id,
                category="General",
                product_name="Test product",
                created_at=datetime(2025, 1, index + 1),
            )
            db.add(review)
            db.commit()
            db.refresh(review)
            if label is not None:
                db.add(models.SentimentResult(
                    review_id=review.id,
                    sentiment_label=label,
                    confidence=confidence,
                    polarity=polarity,
                    model_used="test",
                ))
                db.commit()
        return batch_id
    finally:
        db.close()


def test_model_performance_without_token_returns_401(client):
    response = client.get("/model-performance")
    assert response.status_code == 401


def test_no_labelled_set_reports_facts_and_sends_honest_ai_prompt(
    client, db_engine, monkeypatch
):
    user_id, headers = register_and_login(client, "User A", "a@example.com")
    add_reviews(
        db_engine,
        user_id,
        "user-a.csv",
        [
            ("positive sample", "Positive", 0.8, 0.6),
            ("negative sample", "Negative", 0.4, -0.7),
            ("neutral sample", "Neutral", None, 0.0),
            ("unlabeled sample", None, None, None),
        ],
    )
    monkeypatch.setattr(main, "load_labelled_test_set", lambda: None)
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "test-key")
    llm_mock = Mock(return_value="Accuracy has not been measured.")
    monkeypatch.setattr(ai_service, "ask_llm", llm_mock)

    response = client.get("/model-performance", headers=headers)

    assert response.status_code == 200
    body = response.json()
    performance = body["performance"]
    assert performance["dataset"]["total_reviews"] == 4
    assert performance["dataset"]["reviews_with_sentiment"] == 3
    assert performance["dataset"]["label_counts"] == {
        "positive": 1,
        "neutral": 1,
        "negative": 1,
        "unlabeled": 1,
    }
    assert performance["dataset"]["score_stats"]["confidence"] == {
        "count": 2,
        "average": 0.6,
        "minimum": 0.4,
        "maximum": 0.8,
    }
    assert performance["evaluation"] is None
    assert performance["evaluation_status"] == (
        "No labelled test set found. Model accuracy cannot be measured."
    )
    system_prompt, user_prompt = llm_mock.call_args.args
    assert "accuracy is not measured and why" in system_prompt
    assert "No labelled test set found. Model accuracy cannot be measured." in user_prompt
    assert '"evaluation": null' in user_prompt
    assert '"accuracy":' not in user_prompt


def test_model_performance_computes_metrics_from_mocked_labelled_set(
    client, db_engine, monkeypatch
):
    user_id, headers = register_and_login(client, "User A", "a@example.com")
    add_reviews(db_engine, user_id, "user-a.csv", [])
    labelled_rows = [
        {"text": "p1", "label": "positive"},
        {"text": "p2", "label": "positive"},
        {"text": "n1", "label": "negative"},
        {"text": "n2", "label": "negative"},
        {"text": "z1", "label": "neutral"},
    ]
    predicted_labels = {
        "p1": "positive",
        "p2": "neutral",
        "n1": "positive",
        "n2": "negative",
        "z1": "neutral",
    }
    predictor = Mock(side_effect=lambda text: predicted_labels[text])
    monkeypatch.setattr(main, "load_labelled_test_set", lambda: labelled_rows)
    monkeypatch.setattr(main, "predict_label_for_evaluation", predictor)
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "")
    llm_mock = Mock()
    monkeypatch.setattr(ai_service, "ask_llm", llm_mock)

    response = client.get("/model-performance", headers=headers)

    assert response.status_code == 200
    performance = response.json()["performance"]
    assert performance["evaluation_status"] == (
        "Evaluation computed from 5 labelled test items."
    )
    assert performance["evaluation"] == {
        "labelled_count": 5,
        "accuracy": 0.6,
        "per_class": [
            {"label": "positive", "precision": 0.5, "recall": 0.5, "f1": 0.5},
            {"label": "neutral", "precision": 0.5, "recall": 1.0, "f1": 0.6667},
            {"label": "negative", "precision": 1.0, "recall": 0.5, "f1": 0.6667},
        ],
        "confusion_matrix": {
            "positive": {"positive": 1, "neutral": 1, "negative": 0},
            "neutral": {"positive": 0, "neutral": 1, "negative": 0},
            "negative": {"positive": 1, "neutral": 0, "negative": 1},
        },
    }
    assert predictor.call_count == 5
    llm_mock.assert_not_called()


def test_model_performance_isolates_users_and_rejects_foreign_batch(
    client, db_engine, monkeypatch
):
    user_a_id, headers_a = register_and_login(client, "User A", "a@example.com")
    user_b_id, headers_b = register_and_login(client, "User B", "b@example.com")
    add_reviews(
        db_engine,
        user_a_id,
        "a.csv",
        [("A review", "Positive", 0.5, 0.2)],
    )
    batch_b_id = add_reviews(
        db_engine,
        user_b_id,
        "b.csv",
        [
            ("B one", "Negative", 0.9, -0.9),
            ("B two", "Negative", 0.9, -0.9),
        ],
    )
    monkeypatch.setattr(main, "load_labelled_test_set", lambda: None)
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "")

    response = client.get("/model-performance", headers=headers_a)
    assert response.status_code == 200
    dataset = response.json()["performance"]["dataset"]
    assert dataset["total_reviews"] == 1
    assert dataset["reviews_with_sentiment"] == 1
    assert dataset["label_counts"] == {
        "positive": 1,
        "neutral": 0,
        "negative": 0,
        "unlabeled": 0,
    }
    assert dataset["score_stats"]["confidence"]["average"] == 0.5

    foreign_batch = client.get(
        f"/model-performance?batch_id={batch_b_id}",
        headers=headers_a,
    )
    assert foreign_batch.status_code == 404


def test_model_performance_without_llm_key_returns_data_without_calling_llm(
    client, db_engine, monkeypatch
):
    user_id, headers = register_and_login(client, "User A", "a@example.com")
    add_reviews(db_engine, user_id, "user-a.csv", [])
    monkeypatch.setattr(main, "load_labelled_test_set", lambda: None)
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "")
    llm_mock = Mock()
    monkeypatch.setattr(ai_service, "ask_llm", llm_mock)

    response = client.get("/model-performance", headers=headers)

    assert response.status_code == 200
    body = response.json()
    assert body["performance"]["evaluation"] is None
    assert body["ai_summary"] is None
    assert body["ai_error"] == "AI is not configured. Add LLM_API_KEY to backend/.env."
    llm_mock.assert_not_called()


def test_model_performance_llm_failure_preserves_facts_and_returns_short_error(
    client, db_engine, monkeypatch
):
    user_id, headers = register_and_login(client, "User A", "a@example.com")
    add_reviews(
        db_engine,
        user_id,
        "user-a.csv",
        [("A review", "Neutral", 0.2, 0.0)],
    )
    monkeypatch.setattr(main, "load_labelled_test_set", lambda: None)
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "test-key")
    llm_mock = Mock(side_effect=RuntimeError("private provider error"))
    monkeypatch.setattr(ai_service, "ask_llm", llm_mock)

    response = client.get("/model-performance", headers=headers)

    assert response.status_code == 200
    body = response.json()
    assert body["performance"]["dataset"]["total_reviews"] == 1
    assert body["performance"]["evaluation"] is None
    assert body["ai_summary"] is None
    assert body["ai_error"] == "The model performance summary is temporarily unavailable."
