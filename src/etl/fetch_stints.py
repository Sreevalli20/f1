"""Fetch tyre stint records per race session."""
import logging
import sqlite3

from src.etl._load import log_etl_run, to_json, upsert
from src.etl.client import fetch
from src.etl.fetch_sessions import race_session_keys

log = logging.getLogger("f1.etl.stints")

COLS = ["session_key", "meeting_key", "driver_number", "stint_number",
        "lap_start", "lap_end", "compound", "tyre_age_at_start", "raw_json"]


def run(conn: sqlite3.Connection, year: int = 2025) -> dict:
    keys = race_session_keys(conn, year)
    total = 0
    failures = []
    for sk in keys:
        try:
            data = fetch("stints", {"session_key": sk})
        except RuntimeError as exc:
            failures.append((sk, str(exc)))
            log.error("stints session_key=%s failed: %s", sk, exc)
            continue
        rows = []
        for r in data:
            rows.append((
                r.get("session_key"), r.get("meeting_key"),
                r.get("driver_number"), r.get("stint_number"),
                r.get("lap_start"), r.get("lap_end"),
                (r.get("compound") or "").upper() or None,
                r.get("tyre_age_at_start"), to_json(r),
            ))
        total += upsert(conn, "stints", COLS,
                        ["session_key", "driver_number", "stint_number"], rows)
        log.info("stints session_key=%s: %d rows", sk, len(rows))
    status = "ok" if not failures else "partial"
    log_etl_run(conn, "stints", f"year={year}", total, status,
                "; ".join(f"{sk}:{e}" for sk, e in failures))
    return {"endpoint": "stints", "records": total, "status": status,
            "failures": failures}
