from fastapi.testclient import TestClient
import app.main as main

def test_health_endpoint():
    with TestClient(main.app) as client:
        response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["project"] == "YUI APEX"

def test_chat_rejects_bad_user_id():
    with TestClient(main.app) as client:
        response = client.post("/chat", json={"user_id": "bad user id", "message": "hello"})
    assert response.status_code == 422

def test_chat_uses_mocked_model(monkeypatch):
    monkeypatch.setattr(main, "get_recent_messages", lambda user_id, limit: [])
    monkeypatch.setattr(main, "save_exchange", lambda *args: None)
    async def fake_generate(history, user_message):
        assert user_message == "Hello YUI"
        return "Hello! I am YUI."
    monkeypatch.setattr(main, "generate_reply", fake_generate)
    with TestClient(main.app) as client:
        response = client.post("/chat", json={"user_id": "demo", "message": "Hello YUI"})
    assert response.status_code == 200
    assert response.json()["reply"] == "Hello! I am YUI."
