"""Thin repository over the analytics SQL layer.

All dashboard data flows through here so Streamlit pages never build raw SQL
and never touch the OpenF1 API.
"""
import sqlite3
from functools import lru_cache
from pathlib import Path

import pandas as pd

from src.analytics._queries import get_query
from src.database.connection import DB_PATH


@lru_cache(maxsize=1)
def _connect() -> sqlite3.Connection:
    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found at {DB_PATH}. Run `python -m src.etl.run_pipeline` first."
        )
    conn = sqlite3.connect(f"file:{DB_PATH.as_posix()}?mode=ro", uri=True,
                           check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def query(sql_name: str, params: dict | None = None) -> pd.DataFrame:
    """Execute a named analytics query and return a DataFrame."""
    conn = _connect()
    try:
        return pd.read_sql_query(get_query(sql_name), conn, params=params or {})
    except Exception:
        conn.close()
        _connect.cache_clear()
        raise


def raw(sql: str, params: dict | None = None) -> pd.DataFrame:
    """Execute ad-hoc read-only SQL (used sparingly by pages)."""
    conn = _connect()
    return pd.read_sql_query(sql, conn, params=params or {})


def table_exists(table: str) -> bool:
    try:
        conn = _connect()
        row = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
            (table,)).fetchone()
        return row is not None
    except Exception:
        return False


def db_mtime() -> float:
    try:
        return DB_PATH.stat().st_mtime
    except OSError:
        return 0.0
