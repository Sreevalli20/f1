"""Fetch pit stop records per race session."""
import logging
import sqlite3

from src.etl._load import log_etl_run, to_json, upsert
from src.etl.client import fetch
from src.etl.fetch_sessions import race_session_keys

log = logging.getLogger("f1.etl.pit")

COLS = ["session_key", "meeting_key", "driver_number", "pit_date",
        "lap_number", "lane_duration", "stop_duration", "pit_duration",
        "raw_json"]


def run(conn: sqlite3.Connection, year: int = 2025) -> dict:
    keys = race_session_keys(conn, year)
    total = 0
    failures = []
    for sk in keys:
        try:
            data = fetch("pit", {"session_key": sk})
        except RuntimeError as exc:
            failures.append((sk, str(exc)))
            log.error("pit session_key=%s failed: %s", sk, exc)
            continue
        rows = []
        seen = set()
        for r in data:
            # Natural key: session + driver + timestamp + lap. Skip exact dupes.
            key = (r.get("session_key"), r.get("driver_number"),
                   r.get("date"), r.get("lap_number"))
            if key in seen:
                continue
            seen.add(key)
            rows.append((
                r.get("session_key"), r.get("meeting_key"),
                r.get("driver_number"), r.get("date"), r.get("lap_number"),
                r.get("lane_duration"), r.get("stop_duration"),
                r.get("pit_duration"), to_json(r),
            ))
        total += upsert(conn, "pit_stops", COLS,
                        ["session_key", "driver_number", "pit_date", "lap_number"],
                        rows)
        log.info("pit session_key=%s: %d rows", sk, len(rows))
    status = "ok" if not failures else "partial"
    log_etl_run(conn, "pit", f"year={year}", total, status,
                "; ".join(f"{sk}:{e}" for sk, e in failures))
    return {"endpoint": "pit", "records": total, "status": status,
            "failures": failures}
