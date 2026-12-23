"""Fetch weather samples per race session."""
import logging
import sqlite3

from src.etl._load import log_etl_run, to_json, upsert
from src.etl.client import fetch
from src.etl.fetch_sessions import race_session_keys

log = logging.getLogger("f1.etl.weather")

COLS = ["session_key", "meeting_key", "sample_date", "wind_direction",
        "air_temperature", "humidity", "pressure", "rainfall", "wind_speed",
        "track_temperature", "raw_json"]


def run(conn: sqlite3.Connection, year: int = 2025) -> dict:
    keys = race_session_keys(conn, year)
    total = 0
    failures = []
    for sk in keys:
        try:
            data = fetch("weather", {"session_key": sk})
        except RuntimeError as exc:
            failures.append((sk, str(exc)))
            log.error("weather session_key=%s failed: %s", sk, exc)
            continue
        rows = []
        seen = set()
        for r in data:
            sd = r.get("date")
            if sd in seen:
                continue
            seen.add(sd)
            rows.append((
                r.get("session_key"), r.get("meeting_key"), sd,
                r.get("wind_direction"), r.get("air_temperature"),
                r.get("humidity"), r.get("pressure"), r.get("rainfall"),
                r.get("wind_speed"), r.get("track_temperature"), to_json(r),
            ))
        total += upsert(conn, "race_weather", COLS,
                        ["session_key", "sample_date"], rows)
        log.info("weather session_key=%s: %d rows", sk, len(rows))
    status = "ok" if not failures else "partial"
    log_etl_run(conn, "weather", f"year={year}", total, status,
                "; ".join(f"{sk}:{e}" for sk, e in failures))
    return {"endpoint": "weather", "records": total, "status": status,
            "failures": failures}
