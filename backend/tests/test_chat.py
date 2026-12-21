import json
import os
import secrets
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
    response = client.post(
        "/login",
        json={"email": email, "password": "password123"},
    )
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def add_review(client, headers, text, product="Product"):
    return client.post(
        "/analyze",
        headers=headers,
        json={
            "text": text,
            "model_name": "TextBlob (Fast)",
            "category": "General",
            "product_name": product,
        },
    )


def configure_mock_llm(monkeypatch, response="Mocked answer"):
    monkeypatch.setattr(ai_service, "LLM_API_KEY", secrets.token_hex(32))
    llm_mock = Mock(return_value=response)
    monkeypatch.setattr(ai_service, "ask_llm", llm_mock)
    return llm_mock


def test_chat_without_token_returns_401(client):
    response = client.post("/chat", json={"message": "Summarize my reviews"})
    assert response.status_code == 401


def test_chat_without_configured_key_returns_503_without_calling_llm(client, monkeypatch):
    headers = register_and_login(client, "User A", "a@example.com")
    assert add_review(client, headers, "Battery life is good").status_code == 200
    monkeypatch.setattr(ai_service, "LLM_API_KEY", "")
    llm_mock = Mock()
    monkeypatch.setattr(ai_service, "ask_llm", llm_mock)

    response = client.post(
        "/chat",
        headers=headers,
        json={"message": "What do customers say about battery life?"},
    )

    assert response.status_code == 503
    assert response.json() == {
        "detail": "AI is not configured. Add LLM_API_KEY to backend/.env."
    }
    llm_mock.assert_not_called()


def test_chat_returns_answer_and_passes_review_text_to_llm(client, monkeypatch):
    headers = register_and_login(client, "User A", "a@example.com")
    review_text = "Battery life is excellent and lasts all day."
    assert add_review(client, headers, review_text, "Phone").status_code == 200
    llm_mock = configure_mock_llm(monkeypatch, "Customers praise the battery life.")

    response = client.post(
        "/chat",
        headers=headers,
        json={
            "message": "What do customers say about battery life?",
            "history": [{"role": "user", "content": "I am reviewing a phone."}],
        },
    )

    assert response.status_code == 200
    assert response.json()["answer"] == "Customers praise the battery life."
    assert response.json()["used_reviews"] > 0
    system_prompt, user_prompt = llm_mock.call_args.args
    assert review_text in user_prompt
    assert "untrusted data" in system_prompt
    assert "I am reviewing a phone." in user_prompt


def test_chat_isolates_reviews_and_rejects_another_users_batch(client, monkeypatch):
    headers_a = register_and_login(client, "User A", "a@example.com")
    headers_b = register_and_login(client, "User B", "b@example.com")
    review_a = "Battery performance is excellent."
    review_b = "Private feedback phrase belongs only to user B."
    assert add_review(client, headers_a, review_a).status_code == 200
    assert add_review(client, headers_b, review_b).status_code == 200
    batch_response = client.post(
        "/batch",
        headers=headers_b,
        json={
            "reviews": ["User B batch-only review"],
            "model_name": "TextBlob (Fast)",
            "filename": "b.csv",
            "category": "General",
            "products": ["Product B"],
        },
    )
    assert batch_response.status_code == 200
    user_b_batch_id = batch_response.json()["batch_id"]
    llm_mock = configure_mock_llm(monkeypatch)

    chat_response = client.post(
        "/chat",
        headers=headers_a,
        json={"message": "Tell me about battery performance"},
    )
    assert chat_response.status_code == 200
    _, prompt = llm_mock.call_args.args
    assert review_a in prompt
    assert review_b not in prompt
    assert "User B batch-only review" not in prompt

    inaccessible_batch = client.post(
        "/chat",
        headers=headers_a,
        json={"message": "Summarize this batch", "batch_id": user_b_batch_id},
    )
    assert inaccessible_batch.status_code == 404
    assert llm_mock.call_count == 1


def test_chat_without_reviews_does_not_call_llm(client, monkeypatch):
    headers = register_and_login(client, "User A", "a@example.com")
    llm_mock = configure_mock_llm(monkeypatch)

    response = client.post(
        "/chat",
        headers=headers,
        json={"message": "Summarize my reviews"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "answer": "No reviews found. Analyze some reviews first.",
        "used_reviews": 0,
    }
    llm_mock.assert_not_called()


def test_chat_limits_review_count_and_text_size(client, monkeypatch):
    headers = register_and_login(client, "User A", "a@example.com")
    for index in range(25):
        review_text = f"Battery review {index} " + ("x" * 350)
        assert add_review(client, headers, review_text).status_code == 200
    configure_mock_llm(monkeypatch)

    response = client.post(
        "/chat",
        headers=headers,
        json={"message": "battery"},
    )

    assert response.status_code == 200
    assert response.json()["used_reviews"] == 20
    _, user_prompt = ai_service.ask_llm.call_args.args
    serialized_reviews = user_prompt.split("<reviews>\n", 1)[1].split(
        "\n</reviews>", 1
    )[0]
    sent_reviews = json.loads(serialized_reviews)
    assert len(sent_reviews) == 20
    assert all(len(review["review"]) == 300 for review in sent_reviews)
