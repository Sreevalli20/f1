"""Thin repository over the analytics SQL layer.

All dashboard data flows through here so the web application never builds raw
SQL in the frontend and never touches the OpenF1 API.
"""
import sqlite3
import threading
from pathlib import Path

import pandas as pd

from src.analytics._queries import get_query
from src.database.connection import DB_PATH


_local = threading.local()


def _connect() -> sqlite3.Connection:
    conn = getattr(_local, "conn", None)
    if conn is not None:
        return conn
    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found at {DB_PATH}. Run `python -m src.etl.run_pipeline` first."
        )
    conn = sqlite3.connect(f"file:{DB_PATH.as_posix()}?mode=ro", uri=True,
                           check_same_thread=False)
    conn.row_factory = sqlite3.Row
    _local.conn = conn
    return conn


def _close_connection() -> None:
    conn = getattr(_local, "conn", None)
    if conn is not None:
        conn.close()
        _local.conn = None


def query(sql_name: str, params: dict | None = None) -> pd.DataFrame:
    """Execute a named analytics query and return a DataFrame."""
    try:
        return pd.read_sql_query(get_query(sql_name), _connect(), params=params or {})
    except Exception:
        _close_connection()
        raise


def raw(sql: str, params: dict | tuple | None = None) -> pd.DataFrame:
    """Execute ad-hoc read-only SQL (used sparingly by pages)."""
    try:
        return pd.read_sql_query(sql, _connect(), params=params or {})
    except Exception:
        _close_connection()
        raise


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
