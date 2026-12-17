"""Compatibility wrapper for the project database module."""

from database import (
    DB_PATH,
    count_schemes,
    delete_missing,
    get_all_schemes,
    get_connection,
    get_scheme,
    init_db,
    log_search,
    upsert_scheme,
)

__all__ = [
    "DB_PATH",
    "count_schemes",
    "delete_missing",
    "get_all_schemes",
    "get_connection",
    "get_scheme",
    "init_db",
    "log_search",
    "upsert_scheme",
]
