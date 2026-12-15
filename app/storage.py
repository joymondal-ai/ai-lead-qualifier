"""SQLite storage: zero setup, one file, easy to back up or swap for Postgres."""

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone

from .config import settings
from .models import LeadIn, LeadOut, Qualification

SCHEMA = """
CREATE TABLE IF NOT EXISTS leads (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT NOT NULL,
    lead_json TEXT NOT NULL,
    qualification_json TEXT NOT NULL,
    qualified_by TEXT NOT NULL,
    score INTEGER NOT NULL,
    tier TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_leads_score ON leads(score DESC);
"""


@contextmanager
def _connect():
    conn = sqlite3.connect(settings.database_path)
    conn.row_factory = sqlite3.Row
    try:
        conn.executescript(SCHEMA)
        yield conn
        conn.commit()
    finally:
        conn.close()


def _row_to_lead(row: sqlite3.Row) -> LeadOut:
    return LeadOut(
        id=row["id"],
        created_at=row["created_at"],
        lead=LeadIn.model_validate_json(row["lead_json"]),
        qualification=Qualification.model_validate_json(row["qualification_json"]),
        qualified_by=row["qualified_by"],
    )


def save_lead(lead: LeadIn, qualification: Qualification, qualified_by: str) -> LeadOut:
    created = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with _connect() as conn:
        cur = conn.execute(
            "INSERT INTO leads (created_at, lead_json, qualification_json, qualified_by, score, tier)"
            " VALUES (?, ?, ?, ?, ?, ?)",
            (
                created,
                lead.model_dump_json(),
                qualification.model_dump_json(),
                qualified_by,
                qualification.score,
                qualification.tier,
            ),
        )
        lead_id = cur.lastrowid
    return LeadOut(
        id=lead_id, created_at=created, lead=lead,
        qualification=qualification, qualified_by=qualified_by,
    )


def list_leads(limit: int = 500, tier: str | None = None) -> list[LeadOut]:
    query = "SELECT * FROM leads"
    params: list = []
    if tier:
        query += " WHERE tier = ?"
        params.append(tier)
    query += " ORDER BY created_at DESC, id DESC LIMIT ?"
    params.append(limit)
    with _connect() as conn:
        return [_row_to_lead(row) for row in conn.execute(query, params)]


def lead_to_flat_dict(item: LeadOut) -> dict:
    q = item.qualification
    return {
        "id": item.id,
        "created_at": item.created_at,
        **item.lead.model_dump(),
        "score": q.score,
        "tier": q.tier,
        "intent": q.intent,
        "reasons": "; ".join(q.reasons),
        "next_action": q.next_action,
        "followup_subject": q.followup_subject,
        "followup_body": q.followup_body,
        "qualified_by": item.qualified_by,
    }


def to_json(item: LeadOut) -> str:
    return json.dumps(lead_to_flat_dict(item), ensure_ascii=False)
