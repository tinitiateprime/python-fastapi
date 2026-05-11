from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_compute_returns_result():
    client.get("/cache/clear")
    response = client.get("/cache/compute/5")
    assert response.status_code == 200
    data = response.json()
    assert data["result"] == 15
    assert "source" in data


def test_compute_is_cached():
    client.get("/cache/clear")
    r1 = client.get("/cache/compute/10")
    r2 = client.get("/cache/compute/10")
    assert r1.json()["source"] == "computed"
    assert r2.json()["source"] == "cache"


def test_cache_status():
    response = client.get("/cache/status")
    assert response.status_code == 200
    assert "active_keys" in response.json()


def test_cache_clear():
    client.get("/cache/compute/99")
    response = client.get("/cache/clear")
    assert response.status_code == 200
    assert response.json()["message"] == "Cache cleared"
