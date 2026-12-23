"""Fetch sessions for a season from OpenF1."""
import logging
import sqlite3

from src.etl._load import bool_to_int, log_etl_run, to_json, upsert
from src.etl.client import fetch

log = logging.getLogger("f1.etl.sessions")

COLS = ["session_key", "session_type", "session_name", "date_start", "date_end",
        "meeting_key", "circuit_key", "circuit_short_name", "country_key",
        "country_code", "country_name", "location", "gmt_offset", "year",
        "is_cancelled", "raw_json"]


def run(conn: sqlite3.Connection, year: int = 2025) -> dict:
    data = fetch("sessions", {"year": year})
    rows = []
    for r in data:
        rows.append((
            r.get("session_key"), r.get("session_type"), r.get("session_name"),
            r.get("date_start"), r.get("date_end"), r.get("meeting_key"),
            r.get("circuit_key"), r.get("circuit_short_name"),
            r.get("country_key"), r.get("country_code"), r.get("country_name"),
            r.get("location"), r.get("gmt_offset"), r.get("year"),
            bool_to_int(r.get("is_cancelled")), to_json(r),
        ))
    n = upsert(conn, "sessions", COLS, ["session_key"], rows)
    log_etl_run(conn, "sessions", f"year={year}", n, "ok")
    log.info("sessions: %d rows for %d", n, year)
    return {"endpoint": "sessions", "records": n, "status": "ok"}


def race_session_keys(conn: sqlite3.Connection, year: int = 2025) -> list[int]:
    cur = conn.execute(
        "SELECT session_key FROM sessions "
        "WHERE year = ? AND session_type = 'Race' AND COALESCE(is_cancelled,0) = 0 "
        "ORDER BY date_start", (year,))
    return [r[0] for r in cur.fetchall()]
