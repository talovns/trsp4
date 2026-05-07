import pytest
from fastapi.testclient import TestClient

from my_project.main import app, reset_state


@pytest.fixture(autouse=True)
def clean_state():
    reset_state()
    yield
    reset_state()


@pytest.fixture
def client():
    return TestClient(app)


def test_create_user_returns_201_and_user_structure(client):
    response = client.post("/users", json={"username": "alice", "age": 30})

    assert response.status_code == 201
    assert response.json() == {"id": 1, "username": "alice", "age": 30}


def test_get_existing_user_returns_200(client):
    create_response = client.post("/users", json={"username": "bob", "age": 21})
    user_id = create_response.json()["id"]

    response = client.get(f"/users/{user_id}")

    assert response.status_code == 200
    assert response.json() == {"id": user_id, "username": "bob", "age": 21}


def test_get_missing_user_returns_404(client):
    response = client.get("/users/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "User not found"}


def test_delete_existing_user_returns_204_and_removes_user(client):
    create_response = client.post("/users", json={"username": "carol", "age": 40})
    user_id = create_response.json()["id"]

    delete_response = client.delete(f"/users/{user_id}")
    get_response = client.get(f"/users/{user_id}")

    assert delete_response.status_code == 204
    assert delete_response.content == b""
    assert get_response.status_code == 404


def test_invalid_user_payload_returns_422(client):
    response = client.post("/users", json={"username": "", "age": -1})

    assert response.status_code == 422
