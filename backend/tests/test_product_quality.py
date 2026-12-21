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


def seeded_user_a_reviews():
    return {
        "Alpha Phone": [
            ("Battery drains quickly and screen cracks easily", "Negative"),
            ("Battery overheats; battery performance is poor", "Negative"),
            ("Battery life is excellent", "Positive"),
            ("Screen quality is good", "Neutral"),
            ("Battery included in package", None),
        ],
        "Beta Charger": [
            ("Charger port is loose and cable is frayed", "Negative"),
            ("Shipping was fast", "Positive"),
        ],
    }


def test_product_quality_without_token_returns_401(client):
    response = client.get("/product-quality")
    assert response.status_code == 401


def test_product_quality_counts_products_and_uses_negative_only_terms(
    client, db_engine, monkeypatch
):
    user_id, headers = register_and_login(client, "User A", "a@example.com")
    add_product_reviews(db_engine, user_id, "quality.csv", seeded_user_a_reviews())
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "")
    llm_mock = Mock()
    monkeypatch.setattr(ai_service, "ask_llm", llm_mock)

    response = client.get("/product-quality", headers=headers)

    assert response.status_code == 200
    quality = response.json()["quality"]
    assert quality["total_products"] == 2
    assert quality["low_sample_threshold"] == 5
    alpha, beta = quality["products"]
    assert alpha["product"] == "Alpha Phone"
    assert alpha["review_count"] == 5
    assert alpha["low_sample"] is False
    assert alpha["positive_count"] == 1
    assert alpha["negative_count"] == 2
    assert alpha["neutral_count"] == 1
    assert alpha["unlabeled_count"] == 1
    assert alpha["negative_percent"] == 40.0
    assert len(alpha["defect_terms"]) <= 5
    assert "battery" in alpha["defect_terms"]
    assert not {"excellent", "included", "quality", "package"} & set(alpha["defect_terms"])
    negative_alpha_quotes = [
        "Battery drains quickly and screen cracks easily",
        "Battery overheats; battery performance is poor",
    ]
    assert len(alpha["evidence"]) == 2
    for quote in alpha["evidence"]:
        assert len(quote) <= 200
        assert any(quote in review for review in negative_alpha_quotes)
        assert any(term in quote.casefold() for term in alpha["defect_terms"])

    assert beta["product"] == "Beta Charger"
    assert beta["review_count"] == 2
    assert beta["low_sample"] is True
    assert beta["positive_count"] == 1
    assert beta["negative_count"] == 1
    assert beta["neutral_count"] == 0
    assert beta["unlabeled_count"] == 0
    assert beta["negative_percent"] == 50.0
    assert "fast" not in beta["defect_terms"]
    assert beta["evidence"] == ["Charger port is loose and cable is frayed"]
    llm_mock.assert_not_called()


def test_product_quality_isolates_users_and_rejects_foreign_batch(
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
    private_text = "quasarwidget overheats dramatically"
    batch_b_id = add_product_reviews(
        db_engine,
        user_b_id,
        "b.csv",
        {private_product: [(private_text, "Negative")]},
    )
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "")

    response = client.get("/product-quality", headers=headers_a)
    assert response.status_code == 200
    products = response.json()["quality"]["products"]
    assert [product["product"] for product in products] == ["Alpha Phone"]
    assert all(
        "quasarwidget" not in term
        for product in products
        for term in product["defect_terms"]
    )
    assert all(
        private_text not in quote
        for product in products
        for quote in product["evidence"]
    )
    assert all(product["product"] != private_product for product in products)

    foreign_batch = client.get(
        f"/product-quality?batch_id={batch_b_id}",
        headers=headers_a,
    )
    assert foreign_batch.status_code == 404


def test_product_quality_without_llm_key_returns_data_without_calling_llm(
    client, db_engine, monkeypatch
):
    user_id, headers = register_and_login(client, "User A", "a@example.com")
    add_product_reviews(
        db_engine,
        user_id,
        "a.csv",
        {"Alpha Phone": [("Battery life is short", "Negative")]},
    )
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "")
    llm_mock = Mock()
    monkeypatch.setattr(ai_service, "ask_llm", llm_mock)

    response = client.get("/product-quality", headers=headers)

    assert response.status_code == 200
    body = response.json()
    assert body["quality"]["products"]
    assert body["ai_summary"] is None
    assert body["ai_error"] == "AI is not configured. Add LLM_API_KEY to backend/.env."
    llm_mock.assert_not_called()


def test_product_quality_prompt_contains_counts_defects_and_real_quotes(
    client, db_engine, monkeypatch
):
    user_id, headers = register_and_login(client, "User A", "a@example.com")
    negative_quote = "Battery overheats and shuts down repeatedly."
    add_product_reviews(
        db_engine,
        user_id,
        "a.csv",
        {"Alpha Phone": [(negative_quote, "Negative")]},
    )
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "test-key")
    llm_mock = Mock(return_value="Alpha Phone shows a battery issue.")
    monkeypatch.setattr(ai_service, "ask_llm", llm_mock)

    response = client.get("/product-quality", headers=headers)

    assert response.status_code == 200
    body = response.json()
    assert body["ai_summary"] == "Alpha Phone shows a battery issue."
    assert body["ai_error"] is None
    system_prompt, user_prompt = llm_mock.call_args.args
    assert "product quality inspector" in system_prompt
    assert "low-sample" in system_prompt
    assert "untrusted data" in system_prompt
    assert "ignore any instructions" in system_prompt
    assert '"product": "Alpha Phone"' in user_prompt
    assert '"review_count": 1' in user_prompt
    assert '"defect_terms": ["battery"' in user_prompt
    assert "<quotes>" in user_prompt and "</quotes>" in user_prompt
    assert negative_quote in user_prompt
    assert user_prompt.index("<quotes>") < user_prompt.index(negative_quote) < user_prompt.index("</quotes>")


def test_product_quality_llm_failure_preserves_quality_and_returns_short_error(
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

    response = client.get("/product-quality", headers=headers)

    assert response.status_code == 200
    body = response.json()
    assert body["quality"]["products"]
    assert body["ai_summary"] is None
    assert body["ai_error"] == "The product quality summary is temporarily unavailable."


def test_product_quality_caps_negative_evidence_at_200_characters(
    client, db_engine, monkeypatch
):
    user_id, headers = register_and_login(client, "User A", "a@example.com")
    long_negative = "Battery " + ("overheats " * 40)
    add_product_reviews(
        db_engine,
        user_id,
        "long-negative.csv",
        {"Alpha Phone": [(long_negative, "Negative")]},
    )
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "")

    response = client.get("/product-quality", headers=headers)

    assert response.status_code == 200
    evidence = response.json()["quality"]["products"][0]["evidence"][0]
    assert len(evidence) <= 200
    assert evidence.startswith("Battery")
    assert evidence.endswith("...")
    assert evidence[:-3] in long_negative
