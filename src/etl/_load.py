"""Shared loading helpers: pandas -> SQLite with idempotent upserts."""
import json
import logging
import sqlite3

import pandas as pd

log = logging.getLogger("f1.etl")

# Columns present in every table that must be excluded from inserts
META_COLS = {"raw_json"}


def upsert(conn: sqlite3.Connection, table: str, columns: list[str],
           conflict_cols: list[str], rows: list[tuple]) -> int:
    """INSERT OR REPLACE rows. Idempotent given UNIQUE constraints."""
    if not rows:
        return 0
    placeholders = ",".join("?" for _ in columns)
    col_sql = ",".join(columns)
    sql = f"INSERT OR REPLACE INTO {table} ({col_sql}) VALUES ({placeholders})"
    conn.executemany(sql, rows)
    return len(rows)


def to_json(row: dict) -> str:
    return json.dumps(row, default=str)


def bool_to_int(v):
    if v is None:
        return None
    return int(bool(v))


def log_etl_run(conn: sqlite3.Connection, endpoint: str, params: str,
                records: int, status: str, message: str = "") -> None:
    from datetime import datetime, timezone
    now = datetime.now(timezone.utc).isoformat()
    conn.execute(
        "INSERT INTO etl_runs (endpoint, params, records, status, message, started_at, finished_at) "
        "VALUES (?,?,?,?,?,?,?)",
        (endpoint, params, records, status, message, now, now),
    )
