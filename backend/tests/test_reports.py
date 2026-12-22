import os
from datetime import datetime, timedelta
from unittest.mock import Mock

os.environ["SECRET_KEY"] = "test-secret-key-with-at-least-32-characters"
os.environ["ACCESS_TOKEN_EXPIRE_MINUTES"] = "60"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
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


def add_rating_column(db_engine):
    with db_engine.begin() as connection:
        connection.exec_driver_sql("ALTER TABLE reviews ADD COLUMN rating FLOAT")


def add_batch_reviews(db_engine, user_id, filename, reviews):
    TestSession = sessionmaker(autocommit=False, autoflush=False, bind=db_engine)
    db = TestSession()
    try:
        batch = models.Batch(user_id=user_id, filename=filename, category="General")
        db.add(batch)
        db.commit()
        db.refresh(batch)
        batch_id = batch.id
        for index, (review_text, label, product_name, rating) in enumerate(reviews):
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
            if rating is not None:
                db.execute(
                    text("UPDATE reviews SET rating = :rating WHERE id = :review_id"),
                    {"rating": rating, "review_id": review.id},
                )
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


def test_reports_summary_without_token_returns_401(client):
    response = client.get("/reports/summary")
    assert response.status_code == 401


def test_reports_summary_calculates_metrics_and_product_sentiment(client, db_engine, monkeypatch):
    user_id, headers = register_and_login(client, "User A", "a@example.com")
    add_rating_column(db_engine)
    batch_id = add_batch_reviews(
        db_engine,
        user_id,
        "user-a.csv",
        [
            ("Product A positive one", "Positive", "Product A", 5),
            ("Product A positive two", "Positive", "Product A", 4),
            ("Product A neutral", "Neutral", "Product A", 3),
            ("Product A negative", "Negative", "Product A", 2),
            ("Product A positive three", "Positive", "Product A", None),
            ("Product B negative", "Negative", "Product B", 1),
            ("Product B unlabeled", None, "Product B", None),
        ],
    )
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "")
    llm_mock = Mock()
    monkeypatch.setattr(ai_service, "ask_llm", llm_mock)

    response = client.get("/reports/summary", headers=headers)

    assert response.status_code == 200
    body = response.json()
    report = body["report"]
    assert report["total_reviews"] == 7
    assert report["total_batches"] == 1
    assert report["average_rating"] == 3.0
    assert report["reviews_with_rating"] == 5
    assert report["period"] == {
        "first_review_date": "2025-01-01T00:00:00",
        "last_review_date": "2025-01-07T00:00:00",
    }
    assert report["sentiment_breakdown"] == {
        "positive": {"count": 3, "percent": 42.86},
        "neutral": {"count": 1, "percent": 14.29},
        "negative": {"count": 2, "percent": 28.57},
        "unlabeled": {"count": 1, "percent": 14.29},
    }
    assert report["top_products"] == [
        {
            "product_name": "Product A",
            "review_count": 5,
            "sentiment_percent": {
                "positive": 60.0,
                "neutral": 20.0,
                "negative": 20.0,
                "unlabeled": 0.0,
            },
            "low_sample": False,
        },
        {
            "product_name": "Product B",
            "review_count": 2,
            "sentiment_percent": {
                "positive": 0.0,
                "neutral": 0.0,
                "negative": 50.0,
                "unlabeled": 50.0,
            },
            "low_sample": True,
        },
    ]
    assert report["aspects"] == []
    assert report["aspect_note"] == "aspect data unavailable"
    assert body["generated_at"]

    batch_response = client.get(
        f"/reports/summary?batch_id={batch_id}",
        headers=headers,
    )
    assert batch_response.status_code == 200
    assert batch_response.json()["report"]["total_reviews"] == 7
    llm_mock.assert_not_called()


def test_dashboard_product_sentiment_auth_scope_order_low_sample_and_batch_filter(
    client, db_engine
):
    assert client.get("/dashboard/product-sentiment").status_code == 401

    user_a_id, headers_a = register_and_login(client, "User A", "dashboard-a@example.com")
    user_b_id, headers_b = register_and_login(client, "User B", "dashboard-b@example.com")

    first_batch = add_batch_reviews(
        db_engine,
        user_a_id,
        "dashboard-first.csv",
        [
            ("Alpha review 1", "Positive", "Alpha", None),
            ("Alpha review 2", "Positive", "Alpha", None),
            ("Alpha review 3", "Negative", "Alpha", None),
            ("Alpha review 4", "Neutral", "Alpha", None),
            ("Alpha review 5", "Positive", "Alpha", None),
            ("Beta review 1", "Negative", "Beta", None),
            ("Beta review 2", "Positive", "Beta", None),
            ("Beta review 3", "Neutral", "Beta", None),
            ("Beta review 4", "Negative", "Beta", None),
            ("Beta review 5", "Positive", "Beta", None),
            ("Gamma review 1", "Positive", "Gamma", None),
            ("Gamma review 2", "Negative", "Gamma", None),
            ("Gamma review 3", "Neutral", "Gamma", None),
            ("Gamma review 4", "Positive", "Gamma", None),
            ("Delta review 1", "Positive", "Delta", None),
            ("Delta review 2", "Negative", "Delta", None),
            ("Delta review 3", "Neutral", "Delta", None),
            ("Epsilon review 1", "Positive", "Epsilon", None),
            ("Epsilon review 2", "Negative", "Epsilon", None),
            ("Zeta review", "Positive", "Zeta", None),
        ],
    )
    second_batch = add_batch_reviews(
        db_engine,
        user_a_id,
        "dashboard-second.csv",
        [
            ("Second batch review 1", "Positive", "Batch Only", None),
            ("Second batch review 2", "Neutral", "Batch Only", None),
            ("Unnamed review 1", "Positive", None, None),
            ("Unnamed review 2", "Negative", "", None),
        ],
    )
    with db_engine.begin() as connection:
        connection.execute(
            text("UPDATE reviews SET product_name = NULL WHERE review_text = :review_text"),
            {"review_text": "Unnamed review 1"},
        )
    add_batch_reviews(
        db_engine,
        user_b_id,
        "dashboard-private.csv",
        [
            (f"Private review {index}", "Negative", "Private Product", None)
            for index in range(7)
        ],
    )

    response = client.get("/dashboard/product-sentiment", headers=headers_a)
    assert response.status_code == 200
    body = response.json()
    assert body["batch_id"] is None
    assert [product["product_name"] for product in body["products"]] == [
        "Alpha",
        "Beta",
        "Gamma",
        "Delta",
        "Batch Only",
    ]
    assert all(product["product_name"] != "Private Product" for product in body["products"])
    assert "Alpha review 1" not in response.text
    assert body["products"][0] == {
        "product_name": "Alpha",
        "total": 5,
        "positive": 3,
        "negative": 1,
        "neutral": 1,
        "avg_polarity": 0.0,
        "low_sample": False,
    }
    assert body["products"][2]["low_sample"] is True

    filtered = client.get(
        f"/dashboard/product-sentiment?batch_id={first_batch}",
        headers=headers_a,
    )
    assert filtered.status_code == 200
    assert filtered.json()["batch_id"] == first_batch
    assert [product["product_name"] for product in filtered.json()["products"]] == [
        "Alpha",
        "Beta",
        "Gamma",
        "Delta",
        "Epsilon",
    ]

    second_batch_filtered = client.get(
        f"/dashboard/product-sentiment?batch_id={second_batch}",
        headers=headers_a,
    )
    assert second_batch_filtered.status_code == 200
    assert [
        (product["product_name"], product["total"])
        for product in second_batch_filtered.json()["products"]
    ] == [("Batch Only", 2), ("Unnamed product", 2)]

    other_user_batch = client.get(
        f"/dashboard/product-sentiment?batch_id={second_batch}",
        headers=headers_b,
    )
    assert other_user_batch.status_code == 404


def test_reports_summary_isolates_users_and_rejects_foreign_batch(client, db_engine, monkeypatch):
    user_a_id, headers_a = register_and_login(client, "User A", "a@example.com")
    user_b_id, headers_b = register_and_login(client, "User B", "b@example.com")
    add_batch_reviews(
        db_engine,
        user_a_id,
        "a.csv",
        [("A private review text", "Positive", "Product A", None)],
    )
    batch_b_id = add_batch_reviews(
        db_engine,
        user_b_id,
        "b.csv",
        [("B private review text", "Negative", "Private Product B", None)],
    )
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "")

    response = client.get("/reports/summary", headers=headers_a)
    assert response.status_code == 200
    report = response.json()["report"]
    assert report["total_reviews"] == 1
    assert report["total_batches"] == 1
    assert [product["product_name"] for product in report["top_products"]] == ["Product A"]
    assert report["average_rating"] is None
    assert report["reviews_with_rating"] == 0

    foreign_batch = client.get(
        f"/reports/summary?batch_id={batch_b_id}",
        headers=headers_a,
    )
    assert foreign_batch.status_code == 404


def test_reports_summary_without_llm_key_returns_data_without_calling_llm(
    client, db_engine, monkeypatch
):
    user_id, headers = register_and_login(client, "User A", "a@example.com")
    add_batch_reviews(
        db_engine,
        user_id,
        "a.csv",
        [("A customer review", "Neutral", "Product A", None)],
    )
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "")
    llm_mock = Mock()
    monkeypatch.setattr(ai_service, "ask_llm", llm_mock)

    response = client.get("/reports/summary", headers=headers)

    assert response.status_code == 200
    body = response.json()
    assert body["report"]["total_reviews"] == 1
    assert body["ai_report"] is None
    assert body["ai_error"] == "AI is not configured. Add LLM_API_KEY to backend/.env."
    llm_mock.assert_not_called()


def test_reports_summary_includes_report_numbers_in_mocked_prompt(client, db_engine, monkeypatch):
    user_id, headers = register_and_login(client, "User A", "a@example.com")
    add_batch_reviews(
        db_engine,
        user_id,
        "a.csv",
        [("A private review phrase", "Positive", "Product A", None)],
    )
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "test-key")
    llm_mock = Mock(return_value="## Overview\nOne review is recorded.")
    monkeypatch.setattr(ai_service, "ask_llm", llm_mock)

    response = client.get("/reports/summary", headers=headers)

    assert response.status_code == 200
    body = response.json()
    assert body["ai_report"] == "## Overview\nOne review is recorded."
    assert body["ai_error"] is None
    system_prompt, user_prompt = llm_mock.call_args.args
    assert "Overview, Sentiment, Products, Risks" in system_prompt
    assert "low_sample" in system_prompt
    assert '"total_reviews": 1' in user_prompt
    assert '"positive": {"count": 1, "percent": 100.0}' in user_prompt
    assert '"product_name": "Product A"' in user_prompt
    assert "A private review phrase" not in user_prompt


def test_reports_summary_llm_failure_preserves_report_and_returns_short_error(
    client, db_engine, monkeypatch
):
    user_id, headers = register_and_login(client, "User A", "a@example.com")
    add_batch_reviews(
        db_engine,
        user_id,
        "a.csv",
        [("A customer review", "Negative", "Product A", None)],
    )
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "test-key")
    llm_mock = Mock(side_effect=RuntimeError("private provider error"))
    monkeypatch.setattr(ai_service, "ask_llm", llm_mock)

    response = client.get("/reports/summary", headers=headers)

    assert response.status_code == 200
    body = response.json()
    assert body["report"]["total_reviews"] == 1
    assert body["ai_report"] is None
    assert body["ai_error"] == "The AI report is temporarily unavailable."
