"""Loads data/schemes.json into SQLite (insert or update)."""
import json
from pathlib import Path

from backend.database import init_db, upsert_scheme, delete_missing, count_schemes

JSON_PATH = Path(__file__).resolve().parent / "schemes.json"
REQUIRED = ["id", "name", "level", "description", "benefits", "documents", "procedure",
            "official_website", "source_url"]


def load_json(path: Path = JSON_PATH) -> list:
    with open(path, encoding="utf-8") as f:
        schemes = json.load(f)
    for s in schemes:
        missing = [k for k in REQUIRED if k not in s]
        if missing:
            raise ValueError(f"Scheme '{s.get('name', s.get('id'))}' is missing fields: {missing}")
    return schemes


def sync_database(path: Path = JSON_PATH) -> int:
    """Create tables, upsert every scheme, return the number of schemes stored."""
    init_db()
    schemes = load_json(path)
    for s in schemes:
        upsert_scheme(s)
    delete_missing([s["id"] for s in schemes])
    return count_schemes()


if __name__ == "__main__":
    print(f"Synced {sync_database()} schemes.")
