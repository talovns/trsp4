from fastapi.testclient import TestClient

from my_project.task_10_2_validation import app

client = TestClient(app)


def test_create_user_with_valid_payload_returns_201():
    payload = {
        "username": "alice",
        "age": 25,
        "email": "alice@example.com",
        "password": "secret123",
    }

    response = client.post("/users", json=payload)

    assert response.status_code == 201
    data = response.json()
    assert data["message"] == "User created"
    assert data["user"] == {
        "username": "alice",
        "age": 25,
        "email": "alice@example.com",
        "password": "secret123",
        "phone": "Unknown",
    }


def test_create_user_with_invalid_payload_returns_custom_422_response():
    payload = {
        "username": "bob",
        "age": 18,
        "email": "not-an-email",
        "password": "short",
    }

    response = client.post("/users", json=payload)

    assert response.status_code == 422
    data = response.json()
    assert data["status_code"] == 422
    assert data["error"] == "VALIDATION_ERROR"
    assert data["message"] == "Request data validation failed"

    fields = {item["field"] for item in data["details"]}
    assert "body.age" in fields
    assert "body.email" in fields
    assert "body.password" in fields


def test_age_must_be_greater_than_18():
    payload = {
        "username": "charlie",
        "age": 19,
        "email": "charlie@example.com",
        "password": "12345678",
        "phone": "+79990000000",
    }

    response = client.post("/users", json=payload)

    assert response.status_code == 201
    assert response.json()["user"]["age"] == 19
