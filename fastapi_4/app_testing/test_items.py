from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_list_items_default_pagination():
    response = client.get("/deps/items")
    assert response.status_code == 200
    data = response.json()
    assert "pagination" in data
    assert data["pagination"]["page"] == 1
    assert data["pagination"]["size"] == 10
    assert data["pagination"]["offset"] == 0


def test_list_items_custom_pagination():
    response = client.get("/deps/items?page=3&size=5")
    assert response.status_code == 200
    pagination = response.json()["pagination"]
    assert pagination["page"] == 3
    assert pagination["size"] == 5
    assert pagination["offset"] == 10


def test_secure_endpoint_no_key():
    response = client.get("/deps/secure")
    assert response.status_code == 403


def test_secure_endpoint_wrong_key():
    response = client.get("/deps/secure", headers={"X-Api-Key": "wrong-key"})
    assert response.status_code == 403


def test_secure_endpoint_with_correct_key():
    response = client.get("/deps/secure", headers={"X-Api-Key": "my-secret-api-key"})
    assert response.status_code == 200
    assert response.json()["message"] == "Access granted"


def test_place_order():
    payload = {"user_email": "test@example.com", "product": "Book", "quantity": 2}
    response = client.post("/tasks/order", json=payload)
    assert response.status_code == 200
    assert response.json()["product"] == "Book"
    assert response.json()["message"] == "Order placed"


def test_task_log_after_order():
    payload = {"user_email": "log@example.com", "product": "Pen", "quantity": 1}
    client.post("/tasks/order", json=payload)
    response = client.get("/tasks/log")
    assert response.status_code == 200
    assert "task_log" in response.json()
