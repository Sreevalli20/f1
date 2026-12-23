"""Fetch meetings for a season from OpenF1."""
import logging
import sqlite3

from src.etl._load import bool_to_int, log_etl_run, to_json, upsert
from src.etl.client import fetch

log = logging.getLogger("f1.etl.meetings")

COLS = ["meeting_key", "meeting_name", "meeting_official_name", "location",
        "country_key", "country_code", "country_name", "circuit_key",
        "circuit_short_name", "circuit_type", "gmt_offset", "date_start",
        "date_end", "year", "is_cancelled", "raw_json"]


def run(conn: sqlite3.Connection, year: int = 2025) -> dict:
    data = fetch("meetings", {"year": year})
    rows = []
    for r in data:
        rows.append((
            r.get("meeting_key"), r.get("meeting_name"),
            r.get("meeting_official_name"), r.get("location"),
            r.get("country_key"), r.get("country_code"), r.get("country_name"),
            r.get("circuit_key"), r.get("circuit_short_name"),
            r.get("circuit_type"), r.get("gmt_offset"), r.get("date_start"),
            r.get("date_end"), r.get("year"), bool_to_int(r.get("is_cancelled")),
            to_json(r),
        ))
    n = upsert(conn, "meetings", COLS, ["meeting_key"], rows)
    log_etl_run(conn, "meetings", f"year={year}", n, "ok")
    log.info("meetings: %d rows for %d", n, year)
    return {"endpoint": "meetings", "records": n, "status": "ok"}
