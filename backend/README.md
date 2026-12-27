# NorthGuard AI backend

FastAPI service for Rust server event ingestion and moderation orchestration.

## Local development

```bash
cd backend
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

Set a unique secret token of at least 32 characters. Do not use the example placeholder:

```bash
# Linux/macOS
export INGEST_API_TOKEN="$(python -c 'import secrets; print(secrets.token_urlsafe(48))')"
export EVENT_DB_PATH="./data/northguard-events.sqlite3"
uvicorn app.main:app --reload
```

On Windows PowerShell, use `$env:INGEST_API_TOKEN = "<generated-secret>"` and `$env:EVENT_DB_PATH = ".\data\northguard-events.sqlite3"`.

## Health checks

- `GET /health/live` — process liveness.
- `GET /health/ready` — MVP readiness placeholder.

## Event ingestion

Send `POST /api/v1/events` with header `X-Server-Token`. Example body:

```json
{
  "event_id": "a9d8a98b-6172-4c1a-8bb9-4c03dff7e3d2",
  "server_id": "tyumen-north-x2",
  "event_type": "chat_message",
  "occurred_at": "2026-12-27T12:00:00Z",
  "player_id": "76561198000000000",
  "payload": {"message": "hello"}
}
```

Supported types: `chat_message`, `player_connected`, `player_disconnected`, `player_report`, `anticheat_signal`, `plugin_heartbeat`, `server_metric`.

The endpoint validates the schema, requires a configured secret, limits payload size, and uses `event_id` as an idempotency key. Accepted events are stored in SQLite. This is an MVP single-instance store; PostgreSQL migration and production deployment hardening remain future work.

**Safety:** this release is observe-only. Event ingestion never executes RCON commands or applies player punishments. Do not expose the API without TLS and network restrictions. Rotate the token if disclosed.
