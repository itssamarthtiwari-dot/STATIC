from fastapi.testclient import TestClient

from static_core.main import app

client = TestClient(app)


def test_health_is_local_only():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["local_only"] is True


def test_chat_rejects_empty_message():
    response = client.post("/api/chat", json={"message": ""})
    assert response.status_code == 422


def test_chat_rejects_oversized_message():
    response = client.post("/api/chat", json={"message": "x" * 8001})
    assert response.status_code == 422
