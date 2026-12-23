"""Fetch race classification (session_result) per race session."""
import logging
import sqlite3

from src.etl._load import bool_to_int, log_etl_run, to_json, upsert
from src.etl.client import fetch
from src.etl.fetch_sessions import race_session_keys

log = logging.getLogger("f1.etl.results")

COLS = ["session_key", "meeting_key", "driver_number", "position",
        "number_of_laps", "points", "dnf", "dns", "dsq", "duration",
        "gap_to_leader", "raw_json"]


def run(conn: sqlite3.Connection, year: int = 2025) -> dict:
    keys = race_session_keys(conn, year)
    total = 0
    failures = []
    for sk in keys:
        try:
            data = fetch("session_result", {"session_key": sk})
        except RuntimeError as exc:
            failures.append((sk, str(exc)))
            log.error("session_result session_key=%s failed: %s", sk, exc)
            continue
        rows = []
        for r in data:
            rows.append((
                r.get("session_key"), r.get("meeting_key"),
                r.get("driver_number"), r.get("position"),
                r.get("number_of_laps"), r.get("points"),
                bool_to_int(r.get("dnf")), bool_to_int(r.get("dns")),
                bool_to_int(r.get("dsq")), r.get("duration"),
                r.get("gap_to_leader"), to_json(r),
            ))
        total += upsert(conn, "race_results", COLS,
                        ["session_key", "driver_number"], rows)
        log.info("session_result session_key=%s: %d rows", sk, len(rows))
    status = "ok" if not failures else "partial"
    log_etl_run(conn, "session_result", f"year={year}", total, status,
                "; ".join(f"{sk}:{e}" for sk, e in failures))
    return {"endpoint": "session_result", "records": total, "status": status,
            "failures": failures}
