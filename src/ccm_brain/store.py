from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from typing import Any

from ccm_brain.config import DB_PATH, FEEDBACK_SEED_PATH, RUNTIME_DIR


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
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS feedback (
            id TEXT PRIMARY KEY,
            tool TEXT NOT NULL,
            rating INTEGER NOT NULL,
            comment TEXT NOT NULL,
            status TEXT NOT NULL,
            owner TEXT,
            submitted_by TEXT NOT NULL,
            source TEXT NOT NULL,
            date TEXT NOT NULL
        )
        """
    )
    conn.commit()
    _seed_feedback(conn)
    return conn


def _seed_feedback(conn: sqlite3.Connection) -> None:
    count = conn.execute("SELECT COUNT(*) FROM feedback").fetchone()[0]
    if count or not FEEDBACK_SEED_PATH.exists():
        return
    payload = json.loads(FEEDBACK_SEED_PATH.read_text(encoding="utf-8"))
    for entry in payload["entries"]:
        conn.execute(
            """
            INSERT INTO feedback (
                id, tool, rating, comment, status, owner, submitted_by, source, date
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                entry["id"],
                entry["tool"],
                entry["rating"],
                entry["comment"],
                entry["status"],
                entry.get("owner", ""),
                entry["submitted_by"],
                entry["source"],
                entry["date"],
            ),
        )
    conn.commit()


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


def next_feedback_id() -> str:
    with _connect() as conn:
        count = conn.execute("SELECT COUNT(*) FROM feedback").fetchone()[0]
    return f"FB-{count + 1:03d}"


def add_feedback(
    *,
    tool: str,
    rating: int,
    comment: str,
    submitted_by: str,
    source: str,
) -> dict[str, Any]:
    entry = {
        "id": next_feedback_id(),
        "tool": tool,
        "rating": rating,
        "comment": comment,
        "status": "new",
        "owner": "",
        "submitted_by": submitted_by,
        "source": source,
        "date": now()[:10],
    }
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO feedback (
                id, tool, rating, comment, status, owner, submitted_by, source, date
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                entry["id"],
                entry["tool"],
                entry["rating"],
                entry["comment"],
                entry["status"],
                entry["owner"],
                entry["submitted_by"],
                entry["source"],
                entry["date"],
            ),
        )
        conn.commit()
    return entry


def list_feedback() -> list[dict[str, Any]]:
    with _connect() as conn:
        rows = conn.execute(
            "SELECT * FROM feedback ORDER BY date DESC, id DESC"
        ).fetchall()
    return [dict(row) for row in rows]


def feedback_by_status() -> dict[str, list[dict[str, Any]]]:
    columns = {
        "new": [],
        "triaged": [],
        "in_progress": [],
        "shipped": [],
    }
    for entry in list_feedback():
        status = entry["status"].replace(" ", "_")
        columns.setdefault(status, []).append(entry)
    return columns


def _draft_row(row: sqlite3.Row) -> dict[str, Any]:
    item = dict(row)
    item["submitted_to_live_system"] = bool(item["submitted_to_live_system"])
    return item
