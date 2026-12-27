from datetime import datetime, timezone
from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
TOKEN = "test-token-that-is-at-least-thirty-two-characters-long"


def event_body(event_id=None):
    return {
        "event_id": str(event_id or uuid4()),
        "server_id": "tyumen-north-x2",
        "event_type": "chat_message",
        "occurred_at": datetime.now(timezone.utc).isoformat(),
        "player_id": "76561198000000000",
        "payload": {"message": "hello"},
    }


def test_ingestion_rejects_missing_token(monkeypatch):
    monkeypatch.setenv("INGEST_API_TOKEN", TOKEN)
    response = client.post("/api/v1/events", json=event_body())
    assert response.status_code == 401


def test_ingestion_rejects_placeholder_token(monkeypatch):
    monkeypatch.setenv("INGEST_API_TOKEN", "replace-with-long-random-token")
    response = client.post(
        "/api/v1/events",
        json=event_body(),
        headers={"X-Server-Token": "replace-with-long-random-token"},
    )
    assert response.status_code == 503


def test_ingestion_rejects_unknown_fields(monkeypatch):
    monkeypatch.setenv("INGEST_API_TOKEN", TOKEN)
    body = event_body()
    body["unexpected"] = "not allowed"
    response = client.post("/api/v1/events", json=body, headers={"X-Server-Token": TOKEN})
    assert response.status_code == 422


def test_ingestion_is_idempotent(monkeypatch, tmp_path):
    monkeypatch.setenv("INGEST_API_TOKEN", TOKEN)
    monkeypatch.setenv("EVENT_DB_PATH", str(tmp_path / "events.sqlite3"))
    body = event_body()
    headers = {"X-Server-Token": TOKEN}

    first = client.post("/api/v1/events", json=body, headers=headers)
    second = client.post("/api/v1/events", json=body, headers=headers)

    assert first.status_code == 202
    assert first.json()["duplicate"] is False
    assert second.status_code == 202
    assert second.json()["duplicate"] is True


def test_health_liveness_does_not_require_token(monkeypatch):
    monkeypatch.delenv("INGEST_API_TOKEN", raising=False)
    response = client.get("/health/live")
    assert response.status_code == 200
