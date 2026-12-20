from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from typing import Any

from ccm_brain.config import DB_PATH, RUNTIME_DIR


def _connect() -> sqlite3.Connection:
    RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS audit (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            asked_by TEXT NOT NULL,
            tool TEXT NOT NULL,
            arguments TEXT NOT NULL,
            data_returned TEXT NOT NULL,
            timestamp TEXT NOT NULL
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS drafts (
            id TEXT PRIMARY KEY,
            project TEXT NOT NULL,
            question TEXT NOT NULL,
            discipline TEXT NOT NULL,
            status TEXT NOT NULL,
            created_by TEXT NOT NULL,
            created_at TEXT NOT NULL,
            reviewed_by TEXT,
            reviewed_at TEXT,
            review_note TEXT,
            submitted_to_live_system INTEGER NOT NULL DEFAULT 0
        )
        """
    )
    conn.commit()
    return conn


def now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def log_audit(asked_by: str, tool: str, arguments: dict[str, Any], data_returned: Any) -> None:
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO audit (asked_by, tool, arguments, data_returned, timestamp)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                asked_by,
                tool,
                json.dumps(arguments, default=str),
                json.dumps(data_returned, default=str),
                now(),
            ),
        )
        conn.commit()


def list_audit(limit: int = 100) -> list[dict[str, Any]]:
    with _connect() as conn:
        rows = conn.execute(
            "SELECT * FROM audit ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [dict(row) for row in rows]


def next_draft_id() -> str:
    with _connect() as conn:
        count = conn.execute("SELECT COUNT(*) FROM drafts").fetchone()[0]
    return f"DRAFT-{count + 1:03d}"


def create_draft(
    *,
    project: str,
    question: str,
    discipline: str,
    created_by: str,
) -> dict[str, Any]:
    draft = {
        "id": next_draft_id(),
        "project": project,
        "question": question,
        "discipline": discipline,
        "status": "pending_approval",
        "created_by": created_by,
        "created_at": now(),
        "reviewed_by": None,
        "reviewed_at": None,
        "review_note": None,
        "submitted_to_live_system": False,
    }
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO drafts (
                id, project, question, discipline, status, created_by, created_at,
                reviewed_by, reviewed_at, review_note, submitted_to_live_system
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0)
            """,
            (
                draft["id"],
                draft["project"],
                draft["question"],
                draft["discipline"],
                draft["status"],
                draft["created_by"],
                draft["created_at"],
                None,
                None,
                None,
            ),
        )
        conn.commit()
    return draft


def get_draft(draft_id: str) -> dict[str, Any] | None:
    with _connect() as conn:
        row = conn.execute("SELECT * FROM drafts WHERE id = ?", (draft_id,)).fetchone()
    return _draft_row(row) if row else None


def list_drafts() -> list[dict[str, Any]]:
    with _connect() as conn:
        rows = conn.execute("SELECT * FROM drafts ORDER BY created_at DESC").fetchall()
    return [_draft_row(row) for row in rows]


def review_draft(
    draft_id: str,
    *,
    decision: str,
    reviewed_by: str,
    question: str | None = None,
    note: str | None = None,
) -> dict[str, Any] | None:
    draft = get_draft(draft_id)
    if draft is None:
        return None
    if decision not in {"approve", "edit", "reject"}:
        raise ValueError("decision must be approve, edit, or reject")

    status = {
        "approve": "approved_locally",
        "edit": "pending_approval",
        "reject": "rejected",
    }[decision]
    new_question = question.strip() if question else draft["question"]
    with _connect() as conn:
        conn.execute(
            """
            UPDATE drafts
            SET question = ?, status = ?, reviewed_by = ?, reviewed_at = ?,
                review_note = ?, submitted_to_live_system = 0
            WHERE id = ?
            """,
            (new_question, status, reviewed_by, now(), note, draft_id),
        )
        conn.commit()
    return get_draft(draft_id)


def _draft_row(row: sqlite3.Row) -> dict[str, Any]:
    item = dict(row)
    item["submitted_to_live_system"] = bool(item["submitted_to_live_system"])
    return item
