import pytest
import os

os.environ["SECRET_KEY"] = "test-secret-key-with-at-least-32-characters"
os.environ["ACCESS_TOKEN_EXPIRE_MINUTES"] = "60"

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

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


def register(client, name, email, password="password123"):
    return client.post(
        "/register",
        json={
            "name": name,
            "email": email,
            "password": password,
            "contact_number": "",
        },
    )


def login(client, email, password="password123"):
    return client.post("/login", json={"email": email, "password": password})


def auth_headers(token):
    return {"Authorization": f"Bearer {token}"}


def test_register_then_login_returns_token(client):
    registered = register(client, "User A", "a@example.com")
    assert registered.status_code == 200

    logged_in = login(client, "a@example.com")
    assert logged_in.status_code == 200
    body = logged_in.json()
    assert body["access_token"]
    assert body["token_type"] == "bearer"
    assert body["email"] == "a@example.com"


def test_protected_call_without_token_returns_401(client):
    response = client.get("/history")
    assert response.status_code == 401


@pytest.mark.parametrize(
    ("method", "path", "json_body"),
    [
        ("post", "/analyze", {
            "text": "good",
            "model_name": "TextBlob (Fast)",
            "category": "General",
            "product_name": "Test",
        }),
        ("post", "/batch", {
            "reviews": ["good"],
            "model_name": "TextBlob (Fast)",
            "filename": "test.csv",
            "category": "General",
            "products": ["Test"],
        }),
        ("get", "/batches", None),
        ("get", "/batches/1/reviews", None),
        ("get", "/dashboard/metrics", None),
        ("get", "/history", None),
        ("delete", "/batches/1", None),
        ("delete", "/history/clear", None),
        ("delete", "/history/singles", None),
    ],
)
def test_protected_route_without_token_returns_401(client, method, path, json_body):
    if method == "post":
        response = client.post(path, json=json_body)
    elif method == "delete":
        response = client.delete(path)
    else:
        response = client.get(path)
    assert response.status_code == 401


def test_bad_token_returns_401(client):
    response = client.get("/history", headers=auth_headers("not-a-valid-token"))
    assert response.status_code == 401


def test_analyze_saves_review_under_caller_user(client, db_engine):
    register(client, "Other User", "other@example.com")
    register(client, "User A", "a@example.com")
    token = login(client, "a@example.com").json()["access_token"]

    response = client.post(
        "/analyze",
        headers=auth_headers(token),
        json={
            "text": "The battery is excellent",
            "model_name": "TextBlob (Fast)",
            "category": "Electronic Devices",
            "product_name": "Phone",
        },
    )
    assert response.status_code == 200

    TestSession = sessionmaker(autocommit=False, autoflush=False, bind=db_engine)
    db = TestSession()
    try:
        user = db.query(models.User).filter(models.User.email == "a@example.com").first()
        review = db.query(models.Review).filter(
            models.Review.review_text == "The battery is excellent"
        ).first()
        assert review is not None
        assert review.user_id == user.id
        assert review.user_id != 1
    finally:
        db.close()


def test_batch_is_isolated_from_other_users(client, db_engine):
    register(client, "User A", "a@example.com")
    register(client, "User B", "b@example.com")
    token_a = login(client, "a@example.com").json()["access_token"]
    token_b = login(client, "b@example.com").json()["access_token"]

    response = client.post(
        "/batch",
        headers=auth_headers(token_a),
        json={
            "reviews": ["Excellent product", "Fast delivery"],
            "model_name": "TextBlob (Fast)",
            "filename": "caller-a.csv",
            "category": "Electronic Devices",
            "products": ["Phone", "Phone"],
        },
    )
    assert response.status_code == 200
    batch_id = response.json()["batch_id"]

    TestSession = sessionmaker(autocommit=False, autoflush=False, bind=db_engine)
    db = TestSession()
    try:
        user_a = db.query(models.User).filter(models.User.email == "a@example.com").first()
        batch = db.query(models.Batch).filter(models.Batch.id == batch_id).first()
        reviews = db.query(models.Review).filter(models.Review.batch_id == batch_id).all()
        assert batch.user_id == user_a.id
        assert len(reviews) == 2
        assert all(review.user_id == user_a.id for review in reviews)
    finally:
        db.close()

    user_b_batches = client.get("/batches", headers=auth_headers(token_b)).json()
    assert all(batch["batch_id"] != batch_id for batch in user_b_batches)

    user_b_history = client.get("/history", headers=auth_headers(token_b)).json()
    assert all(review["text"] not in {"Excellent product", "Fast delivery"} for review in user_b_history)

    user_b_metrics = client.get("/dashboard/metrics", headers=auth_headers(token_b)).json()
    assert user_b_metrics["total_reviews"] == 0
    assert user_b_metrics["sentiment_breakdown"] == {
        "Positive": 0,
        "Negative": 0,
        "Neutral": 0,
    }


def test_user_a_cannot_read_or_delete_user_b_batch(client):
    register(client, "User A", "a@example.com")
    register(client, "User B", "b@example.com")
    token_a = login(client, "a@example.com").json()["access_token"]
    token_b = login(client, "b@example.com").json()["access_token"]

    batch_response = client.post(
        "/batch",
        headers=auth_headers(token_b),
        json={
            "reviews": ["Battery life is excellent"],
            "model_name": "TextBlob (Fast)",
            "filename": "user-b.csv",
            "category": "General",
            "products": ["Phone"],
        },
    )
    assert batch_response.status_code == 200
    batch_id = batch_response.json()["batch_id"]

    read_response = client.get(
        f"/batches/{batch_id}/reviews",
        headers=auth_headers(token_a),
    )
    assert read_response.status_code == 404

    delete_response = client.delete(
        f"/batches/{batch_id}",
        headers=auth_headers(token_a),
    )
    assert delete_response.status_code == 404

    owner_read = client.get(
        f"/batches/{batch_id}/reviews",
        headers=auth_headers(token_b),
    )
    assert owner_read.status_code == 200


def test_history_clear_removes_only_caller_data(client):
    register(client, "User A", "a@example.com")
    register(client, "User B", "b@example.com")
    token_a = login(client, "a@example.com").json()["access_token"]
    token_b = login(client, "b@example.com").json()["access_token"]

    client.post(
        "/batch",
        headers=auth_headers(token_a),
        json={
            "reviews": ["A batch review"],
            "model_name": "TextBlob (Fast)",
            "filename": "a.csv",
            "category": "General",
            "products": ["A Product"],
        },
    )
    client.post(
        "/analyze",
        headers=auth_headers(token_a),
        json={
            "text": "A single review",
            "model_name": "TextBlob (Fast)",
            "category": "General",
            "product_name": "A Product",
        },
    )
    client.post(
        "/batch",
        headers=auth_headers(token_b),
        json={
            "reviews": ["B batch review"],
            "model_name": "TextBlob (Fast)",
            "filename": "b.csv",
            "category": "General",
            "products": ["B Product"],
        },
    )

    cleared = client.delete("/history/clear", headers=auth_headers(token_a))
    assert cleared.status_code == 200

    assert client.get("/history", headers=auth_headers(token_a)).json() == []
    b_history = client.get("/history", headers=auth_headers(token_b)).json()
    assert len(b_history) == 1
    assert b_history[0]["text"] == "B batch review"


def test_history_singles_removes_only_caller_single_reviews(client):
    register(client, "User A", "a@example.com")
    register(client, "User B", "b@example.com")
    token_a = login(client, "a@example.com").json()["access_token"]
    token_b = login(client, "b@example.com").json()["access_token"]

    client.post(
        "/analyze",
        headers=auth_headers(token_a),
        json={
            "text": "A single",
            "model_name": "TextBlob (Fast)",
            "category": "General",
            "product_name": "A Product",
        },
    )
    client.post(
        "/batch",
        headers=auth_headers(token_a),
        json={
            "reviews": ["A batch"],
            "model_name": "TextBlob (Fast)",
            "filename": "a.csv",
            "category": "General",
            "products": ["A Product"],
        },
    )
    client.post(
        "/analyze",
        headers=auth_headers(token_b),
        json={
            "text": "B single",
            "model_name": "TextBlob (Fast)",
            "category": "General",
            "product_name": "B Product",
        },
    )

    cleared = client.delete("/history/singles", headers=auth_headers(token_a))
    assert cleared.status_code == 200

    a_history = client.get("/history", headers=auth_headers(token_a)).json()
    assert len(a_history) == 1
    assert a_history[0]["text"] == "A batch"

    b_history = client.get("/history", headers=auth_headers(token_b)).json()
    assert len(b_history) == 1
    assert b_history[0]["text"] == "B single"
