"""Fetch driver roster per race session from OpenF1."""
import logging
import sqlite3

from src.etl._load import log_etl_run, to_json, upsert
from src.etl.client import fetch
from src.etl.fetch_sessions import race_session_keys

log = logging.getLogger("f1.etl.drivers")

COLS = ["session_key", "meeting_key", "driver_number", "broadcast_name",
        "full_name", "name_acronym", "first_name", "last_name", "team_name",
        "team_colour", "country_code", "headshot_url", "raw_json"]


def run(conn: sqlite3.Connection, year: int = 2025) -> dict:
    keys = race_session_keys(conn, year)
    total = 0
    failures = []
    for sk in keys:
        try:
            data = fetch("drivers", {"session_key": sk})
        except RuntimeError as exc:
            failures.append((sk, str(exc)))
            log.error("drivers session_key=%s failed: %s", sk, exc)
            continue
        rows = []
        for r in data:
            rows.append((
                r.get("session_key"), r.get("meeting_key"),
                r.get("driver_number"), r.get("broadcast_name"),
                r.get("full_name"), r.get("name_acronym"),
                r.get("first_name"), r.get("last_name"),
                r.get("team_name"), r.get("team_colour"),
                r.get("country_code"), r.get("headshot_url"), to_json(r),
            ))
        # upsert teams referenced
        for tname, tcolour in {(r[8], r[9]) for r in rows if r[8]}:
            conn.execute(
                "INSERT OR IGNORE INTO teams (team_name, team_colour) VALUES (?,?)",
                (tname, tcolour))
        total += upsert(conn, "drivers", COLS, ["session_key", "driver_number"], rows)
        log.info("drivers session_key=%s: %d rows", sk, len(rows))
    status = "ok" if not failures else "partial"
    log_etl_run(conn, "drivers", f"year={year}", total, status,
                "; ".join(f"{sk}:{e}" for sk, e in failures))
    return {"endpoint": "drivers", "records": total, "status": status,
            "failures": failures}
