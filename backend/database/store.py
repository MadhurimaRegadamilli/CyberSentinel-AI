import json
import sqlite3
from collections.abc import Generator
from contextlib import contextmanager
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

from backend.config import ROOT, get_settings


@contextmanager
def connect() -> Generator[sqlite3.Connection, None, None]:
    path = get_settings().database_path
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path, timeout=15)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize() -> None:
    with connect() as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS events (
                event_id TEXT PRIMARY KEY,
                payload TEXT NOT NULL,
                verified_outcome TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS investigations (
                investigation_id TEXT PRIMARY KEY,
                event_id TEXT NOT NULL REFERENCES events(event_id),
                memory_enabled INTEGER NOT NULL,
                payload TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS analyst_feedback (
                feedback_id TEXT PRIMARY KEY,
                investigation_id TEXT NOT NULL REFERENCES investigations(investigation_id),
                event_id TEXT NOT NULL REFERENCES events(event_id),
                action TEXT NOT NULL,
                verified_outcome TEXT,
                note TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            """
        )
        events_path = ROOT / "data" / "synthetic_logins.json"
        if not events_path.exists():
            raise FileNotFoundError(f"Synthetic event fixture is missing: {events_path}")
        events = json.loads(events_path.read_text(encoding="utf-8"))
        for event in events:
            payload = {key: value for key, value in event.items() if key != "verified_outcome"}
            connection.execute(
                "INSERT OR IGNORE INTO events(event_id, payload, verified_outcome) VALUES (?, ?, ?)",
                (
                    event["event_id"],
                    json.dumps(payload),
                    event["verified_outcome"],
                ),
            )


def get_event(event_id: str, include_ground_truth: bool = False) -> dict[str, Any] | None:
    with connect() as connection:
        row = connection.execute(
            "SELECT payload, verified_outcome FROM events WHERE event_id = ?",
            (event_id,),
        ).fetchone()
    if row is None:
        return None
    event = json.loads(row["payload"])
    if include_ground_truth:
        event["verified_outcome"] = row["verified_outcome"]
    return event


def list_events() -> list[dict[str, Any]]:
    with connect() as connection:
        rows = connection.execute("SELECT payload FROM events ORDER BY event_id").fetchall()
    return [json.loads(row["payload"]) for row in rows]


def save_investigation(result: dict[str, Any]) -> None:
    with connect() as connection:
        connection.execute(
            """
            INSERT INTO investigations(investigation_id, event_id, memory_enabled, payload, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                result["investigation_id"],
                result["event"]["event_id"],
                int(result["memory_enabled"]),
                json.dumps(result),
                result["created_at"],
            ),
        )


def get_investigation(investigation_id: str) -> dict[str, Any] | None:
    with connect() as connection:
        row = connection.execute(
            "SELECT payload FROM investigations WHERE investigation_id = ?",
            (investigation_id,),
        ).fetchone()
    return json.loads(row["payload"]) if row else None


def list_investigations(limit: int = 100) -> list[dict[str, Any]]:
    with connect() as connection:
        rows = connection.execute(
            "SELECT payload FROM investigations ORDER BY created_at DESC LIMIT ?",
            (limit,),
        ).fetchall()
    results = [json.loads(row["payload"]) for row in rows]
    for result in results:
        result["feedback"] = list_feedback(result["investigation_id"])
    return results


def save_feedback(
    investigation_id: str,
    event_id: str,
    action: str,
    verified_outcome: str | None,
    note: str,
    feedback_id: str | None = None,
    created_at: str | None = None,
) -> dict[str, Any]:
    feedback = {
        "feedback_id": feedback_id or str(uuid4()),
        "investigation_id": investigation_id,
        "event_id": event_id,
        "action": action,
        "verified_outcome": verified_outcome,
        "note": note,
        "created_at": created_at or datetime.now(timezone.utc).isoformat(),
    }
    with connect() as connection:
        connection.execute(
            """
            INSERT INTO analyst_feedback(
                feedback_id, investigation_id, event_id, action, verified_outcome, note, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                feedback["feedback_id"],
                investigation_id,
                event_id,
                action,
                verified_outcome,
                note,
                feedback["created_at"],
            ),
        )
    return feedback


def list_feedback(investigation_id: str | None = None) -> list[dict[str, Any]]:
    query = "SELECT * FROM analyst_feedback"
    params: tuple[Any, ...] = ()
    if investigation_id:
        query += " WHERE investigation_id = ?"
        params = (investigation_id,)
    query += " ORDER BY created_at DESC"
    with connect() as connection:
        rows = connection.execute(query, params).fetchall()
    return [dict(row) for row in rows]


def verified_outcome_for(event_id: str) -> str | None:
    with connect() as connection:
        row = connection.execute(
            "SELECT verified_outcome FROM events WHERE event_id = ?",
            (event_id,),
        ).fetchone()
    return row["verified_outcome"] if row else None
