from __future__ import annotations

import hmac
import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Header, HTTPException, Request, status
from pydantic import BaseModel, ConfigDict, Field, field_validator
from starlette.concurrency import run_in_threadpool

router = APIRouter(prefix="/api/v1", tags=["events"])


from enum import Enum


class EventType(str, Enum):
    CHAT_MESSAGE = "chat_message"
    PLAYER_CONNECTED = "player_connected"
    PLAYER_DISCONNECTED = "player_disconnected"
    PLAYER_REPORT = "player_report"
    ANTICHEAT_SIGNAL = "anticheat_signal"
    PLUGIN_HEARTBEAT = "plugin_heartbeat"
    SERVER_METRIC = "server_metric"


class GameEvent(BaseModel):
    model_config = ConfigDict(extra="forbid")

    event_id: UUID
    server_id: str = Field(min_length=1, max_length=80, pattern=r"^[a-zA-Z0-9_.-]+$")
    event_type: EventType
    occurred_at: datetime
    player_id: str | None = Field(default=None, max_length=80)
    payload: dict[str, Any] = Field(default_factory=dict)

    @field_validator("occurred_at")
    @classmethod
    def validate_timestamp(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("occurred_at must include a timezone")
        now = datetime.now(timezone.utc)
        if (value - now).total_seconds() > 300:
            raise ValueError("occurred_at is too far in the future")
        return value

    @field_validator("payload")
    @classmethod
    def validate_payload_size(cls, value: dict[str, Any]) -> dict[str, Any]:
        encoded = json.dumps(value, ensure_ascii=False, separators=(",", ":"))
        if len(encoded.encode("utf-8")) > 16_384:
            raise ValueError("payload exceeds 16 KiB")
        return value


def _database_path() -> str:
    return os.getenv("EVENT_DB_PATH", "./data/northguard-events.sqlite3")


def save_event(event: GameEvent) -> bool:
    path = _database_path()
    if path != ":memory:":
        Path(path).parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path, timeout=5)
    try:
        connection.execute("PRAGMA journal_mode=WAL")
        connection.execute("""
            CREATE TABLE IF NOT EXISTS ingested_events (
                event_id TEXT PRIMARY KEY,
                server_id TEXT NOT NULL,
                event_type TEXT NOT NULL,
                occurred_at TEXT NOT NULL,
                received_at TEXT NOT NULL,
                player_id TEXT,
                payload_json TEXT NOT NULL
            )
        """)
        cursor = connection.execute("""
            INSERT OR IGNORE INTO ingested_events
            (event_id, server_id, event_type, occurred_at, received_at, player_id, payload_json)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            str(event.event_id), event.server_id, event.event_type.value,
            event.occurred_at.isoformat(), datetime.now(timezone.utc).isoformat(),
            event.player_id, json.dumps(event.payload, ensure_ascii=False, separators=(",", ":")),
        ))
        connection.commit()
        return cursor.rowcount == 1
    finally:
        connection.close()


@router.post("/events", status_code=status.HTTP_202_ACCEPTED)
async def ingest_event(
    event: GameEvent,
    request: Request,
    x_server_token: str | None = Header(default=None, alias="X-Server-Token"),
) -> dict[str, Any]:
    configured = os.getenv("INGEST_API_TOKEN", "").strip()
    if len(configured) < 32 or configured.startswith("replace-with-"):
        raise HTTPException(status_code=503, detail="Event ingestion is not configured with a secure server token")
    if not x_server_token or not hmac.compare_digest(x_server_token, configured):
        raise HTTPException(status_code=401, detail="Invalid server token")
    content_length = request.headers.get("content-length")
    if content_length and content_length.isdigit() and int(content_length) > 24_000:
        raise HTTPException(status_code=413, detail="Event too large")
    inserted = await run_in_threadpool(save_event, event)
    return {
        "accepted": True,
        "duplicate": not inserted,
        "event_id": str(event.event_id),
        "mode": "observe_only",
    }
