"""SQLite storage for logs and configuration."""

from __future__ import annotations

import json
import sqlite3
import time
import uuid
from contextlib import contextmanager
from pathlib import Path


DB_PATH = Path(__file__).parent.parent.parent / "data" / "llmguard.db"


def get_db_path() -> Path:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return DB_PATH


@contextmanager
def get_connection():
    conn = sqlite3.connect(str(get_db_path()))
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    """Initialize database tables."""
    with get_connection() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS logs (
                id TEXT PRIMARY KEY,
                timestamp REAL NOT NULL,
                original_text TEXT DEFAULT '',
                anonymized_text TEXT DEFAULT '',
                llm_response TEXT DEFAULT '',
                deanonymized_response TEXT DEFAULT '',
                entities_found TEXT DEFAULT '[]',
                endpoint_name TEXT DEFAULT '',
                status TEXT DEFAULT 'success'
            );

            CREATE TABLE IF NOT EXISTS config (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS custom_rules (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                entity_type TEXT NOT NULL,
                regex_pattern TEXT NOT NULL,
                context_words TEXT DEFAULT '[]',
                score REAL DEFAULT 0.7,
                enabled INTEGER DEFAULT 1
            );

            CREATE TABLE IF NOT EXISTS endpoints (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                url TEXT NOT NULL,
                api_key TEXT DEFAULT '',
                default_model TEXT DEFAULT '',
                max_tokens INTEGER DEFAULT 4096,
                is_active INTEGER DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL NOT NULL,
                requests INTEGER DEFAULT 0,
                entities INTEGER DEFAULT 0
            );

            CREATE INDEX IF NOT EXISTS idx_logs_timestamp ON logs(timestamp);
            CREATE INDEX IF NOT EXISTS idx_stats_timestamp ON stats(timestamp);
        """)


# --- Logs ---

def add_log(
    original_text: str = "",
    anonymized_text: str = "",
    llm_response: str = "",
    deanonymized_response: str = "",
    entities_found: list | None = None,
    endpoint_name: str = "",
    status: str = "success",
) -> str:
    log_id = str(uuid.uuid4())
    with get_connection() as conn:
        conn.execute(
            """INSERT INTO logs (id, timestamp, original_text, anonymized_text,
               llm_response, deanonymized_response, entities_found, endpoint_name, status)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                log_id, time.time(), original_text, anonymized_text,
                llm_response, deanonymized_response,
                json.dumps(entities_found or []), endpoint_name, status,
            ),
        )
    return log_id


def get_logs(page: int = 1, page_size: int = 20) -> tuple[list[dict], int]:
    with get_connection() as conn:
        total = conn.execute("SELECT COUNT(*) FROM logs").fetchone()[0]
        offset = (page - 1) * page_size
        rows = conn.execute(
            "SELECT * FROM logs ORDER BY timestamp DESC LIMIT ? OFFSET ?",
            (page_size, offset),
        ).fetchall()
        items = []
        for row in rows:
            d = dict(row)
            d["entities_found"] = json.loads(d["entities_found"])
            from datetime import datetime
            d["timestamp"] = datetime.fromtimestamp(d["timestamp"]).isoformat()
            items.append(d)
        return items, total


def get_log_by_id(log_id: str) -> dict | None:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM logs WHERE id = ?", (log_id,)).fetchone()
        if row is None:
            return None
        d = dict(row)
        d["entities_found"] = json.loads(d["entities_found"])
        from datetime import datetime
        d["timestamp"] = datetime.fromtimestamp(d["timestamp"]).isoformat()
        return d


# --- Config ---

def get_config(key: str, default: str = "{}") -> str:
    with get_connection() as conn:
        row = conn.execute("SELECT value FROM config WHERE key = ?", (key,)).fetchone()
        return row[0] if row else default


def set_config(key: str, value: str):
    with get_connection() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO config (key, value) VALUES (?, ?)",
            (key, value),
        )


# --- Custom Rules ---

def get_custom_rules() -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM custom_rules").fetchall()
        result = []
        for row in rows:
            d = dict(row)
            d["context_words"] = json.loads(d["context_words"])
            d["enabled"] = bool(d["enabled"])
            result.append(d)
        return result


def add_custom_rule(rule: dict) -> str:
    rule_id = str(uuid.uuid4())
    with get_connection() as conn:
        conn.execute(
            """INSERT INTO custom_rules (id, name, entity_type, regex_pattern,
               context_words, score, enabled) VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                rule_id, rule["name"], rule["entity_type"], rule["regex_pattern"],
                json.dumps(rule.get("context_words", [])),
                rule.get("score", 0.7), int(rule.get("enabled", True)),
            ),
        )
    return rule_id


def update_custom_rule(rule_id: str, rule: dict) -> bool:
    with get_connection() as conn:
        conn.execute(
            """UPDATE custom_rules SET name=?, entity_type=?, regex_pattern=?,
               context_words=?, score=?, enabled=? WHERE id=?""",
            (
                rule["name"], rule["entity_type"], rule["regex_pattern"],
                json.dumps(rule.get("context_words", [])),
                rule.get("score", 0.7), int(rule.get("enabled", True)),
                rule_id,
            ),
        )
        return conn.total_changes > 0


def delete_custom_rule(rule_id: str) -> bool:
    with get_connection() as conn:
        conn.execute("DELETE FROM custom_rules WHERE id=?", (rule_id,))
        return conn.total_changes > 0


# --- Endpoints ---

def get_endpoints() -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM endpoints").fetchall()
        return [
            {**dict(row), "is_active": bool(row["is_active"])}
            for row in rows
        ]


def add_endpoint(ep: dict) -> str:
    ep_id = str(uuid.uuid4())
    with get_connection() as conn:
        conn.execute(
            """INSERT INTO endpoints (id, name, url, api_key, default_model,
               max_tokens, is_active) VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                ep_id, ep["name"], ep["url"], ep.get("api_key", ""),
                ep.get("default_model", ""), ep.get("max_tokens", 4096),
                int(ep.get("is_active", False)),
            ),
        )
    return ep_id


def update_endpoint(ep_id: str, ep: dict) -> bool:
    with get_connection() as conn:
        conn.execute(
            """UPDATE endpoints SET name=?, url=?, api_key=?, default_model=?,
               max_tokens=?, is_active=? WHERE id=?""",
            (
                ep["name"], ep["url"], ep.get("api_key", ""),
                ep.get("default_model", ""), ep.get("max_tokens", 4096),
                int(ep.get("is_active", False)), ep_id,
            ),
        )
        return conn.total_changes > 0


def delete_endpoint(ep_id: str) -> bool:
    with get_connection() as conn:
        conn.execute("DELETE FROM endpoints WHERE id=?", (ep_id,))
        return conn.total_changes > 0


# --- Stats ---

def record_stats(requests: int = 1, entities: int = 0):
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO stats (timestamp, requests, entities) VALUES (?, ?, ?)",
            (time.time(), requests, entities),
        )


def get_stats_summary() -> dict:
    with get_connection() as conn:
        total_req = conn.execute("SELECT COALESCE(SUM(requests), 0) FROM stats").fetchone()[0]
        total_ent = conn.execute("SELECT COALESCE(SUM(entities), 0) FROM stats").fetchone()[0]
        day_ago = time.time() - 86400
        today_req = conn.execute(
            "SELECT COALESCE(SUM(requests), 0) FROM stats WHERE timestamp > ?",
            (day_ago,),
        ).fetchone()[0]
        return {
            "total_requests": total_req,
            "total_entities_found": total_ent,
            "requests_today": today_req,
        }


def get_stats_history(hours: int = 24) -> list[dict]:
    since = time.time() - hours * 3600
    with get_connection() as conn:
        rows = conn.execute(
            """SELECT timestamp, requests, entities FROM stats
               WHERE timestamp > ? ORDER BY timestamp""",
            (since,),
        ).fetchall()
        from datetime import datetime
        return [
            {
                "timestamp": datetime.fromtimestamp(row["timestamp"]).isoformat(),
                "requests": row["requests"],
                "entities": row["entities"],
            }
            for row in rows
        ]
