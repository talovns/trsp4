from fastapi.testclient import TestClient

from my_project.task_10_1_errors import app

client = TestClient(app)


def test_custom_exception_a_returns_custom_error_response():
    response = client.get("/condition/5")

    assert response.status_code == 400
    data = response.json()
    assert data == {
        "status_code": 400,
        "error": "CONDITION_FAILED",
        "message": "Value must be greater than or equal to 10",
        "details": {"value": 5, "minimum": 10},
    }


def test_condition_endpoint_success():
    response = client.get("/condition/10")

    assert response.status_code == 200
    assert response.json() == {"ok": True, "value": 10}


def test_custom_exception_b_returns_custom_error_response():
    response = client.get("/resources/999")

    assert response.status_code == 404
    data = response.json()
    assert data["status_code"] == 404
    assert data["error"] == "RESOURCE_NOT_FOUND"
    assert data["message"] == "Resource not found"
    assert data["details"] == {"resource_id": 999}


def test_resource_endpoint_success():
    response = client.get("/resources/1")

    assert response.status_code == 200
    assert response.json() == {"id": 1, "title": "First resource"}
