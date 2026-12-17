"""SQLite storage for schemes and anonymous search logs."""
import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path(os.getenv("DB_PATH", Path(__file__).resolve().parent / "scheme_saath.db"))


def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_connection()
    with conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS schemes (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            level TEXT NOT NULL,
            category_tag TEXT,
            source_url TEXT,
            official_website TEXT,
            last_verified TEXT,
            data TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS search_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            searched_at TEXT NOT NULL,
            state TEXT,
            occupation TEXT,
            eligible_count INTEGER,
            additional_count INTEGER
        );
        """)
    conn.close()


def upsert_scheme(scheme: dict) -> None:
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    conn = get_connection()
    with conn:
        conn.execute("""
            INSERT INTO schemes (id, name, level, category_tag, source_url, official_website,
                                 last_verified, data, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                name=excluded.name, level=excluded.level, category_tag=excluded.category_tag,
                source_url=excluded.source_url, official_website=excluded.official_website,
                last_verified=excluded.last_verified, data=excluded.data, updated_at=excluded.updated_at
        """, (scheme["id"], scheme["name"], scheme["level"], scheme.get("category_tag"),
              scheme.get("source_url"), scheme.get("official_website"),
              scheme.get("last_verified"), json.dumps(scheme, ensure_ascii=False), now))
    conn.close()


def delete_missing(valid_ids: list) -> None:
    """Remove schemes no longer present in schemes.json."""
    conn = get_connection()
    with conn:
        if valid_ids:
            marks = ",".join("?" * len(valid_ids))
            conn.execute(f"DELETE FROM schemes WHERE id NOT IN ({marks})", valid_ids)
    conn.close()


def get_all_schemes() -> list:
    conn = get_connection()
    rows = conn.execute("SELECT data FROM schemes ORDER BY name").fetchall()
    conn.close()
    return [json.loads(r["data"]) for r in rows]


def get_scheme(scheme_id: str):
    conn = get_connection()
    row = conn.execute("SELECT data FROM schemes WHERE id = ?", (scheme_id,)).fetchone()
    conn.close()
    return json.loads(row["data"]) if row else None


def count_schemes() -> int:
    conn = get_connection()
    n = conn.execute("SELECT COUNT(*) FROM schemes").fetchone()[0]
    conn.close()
    return n


def log_search(state: str, occupation: str, eligible: int, additional: int) -> None:
    """Stores only coarse, non-identifying values (no age, income or name)."""
    conn = get_connection()
    with conn:
        conn.execute("INSERT INTO search_log (searched_at, state, occupation, eligible_count, additional_count) "
                     "VALUES (?, ?, ?, ?, ?)",
                     (datetime.now(timezone.utc).isoformat(timespec="seconds"), state, occupation, eligible, additional))
    conn.close()
