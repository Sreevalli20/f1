"""ETL orchestrator: fetch -> clean -> load -> validate for a season."""
import argparse
import json
import logging
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

from src.database.connection import DB_PATH, RAW_DIR, init_db
from src.etl import (fetch_drivers, fetch_meetings, fetch_pit_stops,
                     fetch_results, fetch_sessions, fetch_stints,
                     fetch_weather)
from src.utils.logging_config import setup_logging

log = logging.getLogger("f1.pipeline")

TABLES = ["meetings", "sessions", "drivers", "teams", "race_results",
          "pit_stops", "stints", "race_weather"]


def count(conn, table):
    return conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]


def validate(conn: sqlite3.Connection, year: int) -> dict:
    report = {"generated_at": datetime.now(timezone.utc).isoformat(),
              "year": year, "tables": {}, "checks": {}}
    for t in TABLES:
        report["tables"][t] = count(conn, t)
    report["checks"]["race_sessions"] = conn.execute(
        "SELECT COUNT(*) FROM sessions WHERE year=? AND session_type='Race' "
        "AND COALESCE(is_cancelled,0)=0", (year,)).fetchone()[0]
    report["checks"]["results_rows"] = conn.execute(
        "SELECT COUNT(*) FROM race_results rr JOIN sessions s "
        "ON rr.session_key=s.session_key WHERE s.year=?", (year,)).fetchone()[0]
    report["checks"]["duplicate_results"] = conn.execute(
        "SELECT COUNT(*) FROM (SELECT session_key, driver_number, COUNT(*) c "
        "FROM race_results GROUP BY 1,2 HAVING c>1)").fetchone()[0]
    report["checks"]["null_compounds"] = conn.execute(
        "SELECT COUNT(*) FROM stints WHERE compound IS NULL").fetchone()[0]
    report["checks"]["sessions_without_weather"] = conn.execute(
        "SELECT COUNT(*) FROM sessions s WHERE s.year=? AND s.session_type='Race' "
        "AND NOT EXISTS (SELECT 1 FROM race_weather w WHERE w.session_key=s.session_key)",
        (year,)).fetchone()[0]
    report["checks"]["etl_failures"] = conn.execute(
        "SELECT COUNT(*) FROM etl_runs WHERE status != 'ok'").fetchone()[0]
    report["complete"] = (
        report["checks"]["race_sessions"] > 0
        and report["checks"]["results_rows"] > 0
        and report["checks"]["etl_failures"] == 0
    )
    return report


def write_report(report: dict) -> Path:
    path = Path("reports") / f"validation_{report['year']}.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    md = Path("reports") / f"VALIDATION_{report['year']}.md"
    md.write_text(
        f"# Dataset Validation — {report['year']} season\n\n"
        f"Generated: {report['generated_at']}\n\n"
        f"**Complete:** {'YES' if report['complete'] else 'NO'}\n\n"
        "## Row counts\n\n| Table | Rows |\n|---|---|\n"
        + "\n".join(f"| {t} | {n} |" for t, n in report["tables"].items())
        + "\n\n## Checks\n\n| Check | Value |\n|---|---|\n"
        + "\n".join(f"| {k} | {v} |" for k, v in report["checks"].items())
        + "\n", encoding="utf-8")
    return md


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--year", type=int, default=2025)
    ap.add_argument("--db", default=str(DB_PATH))
    args = ap.parse_args()

    setup_logging()
    init_db()
    conn = sqlite3.connect(args.db)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("DELETE FROM etl_runs")  # audit log reflects this run only
    conn.commit()

    steps = [
        ("meetings", lambda: fetch_meetings.run(conn, args.year)),
        ("sessions", lambda: fetch_sessions.run(conn, args.year)),
        ("drivers", lambda: fetch_drivers.run(conn, args.year)),
        ("results", lambda: fetch_results.run(conn, args.year)),
        ("pit_stops", lambda: fetch_pit_stops.run(conn, args.year)),
        ("stints", lambda: fetch_stints.run(conn, args.year)),
        ("weather", lambda: fetch_weather.run(conn, args.year)),
    ]
    results = []
    for name, fn in steps:
        log.info("=== ETL step: %s ===", name)
        try:
            results.append(fn())
        except Exception as exc:  # keep going; report marks incomplete
            log.exception("Step %s failed", name)
            results.append({"endpoint": name, "records": 0,
                            "status": "failed", "error": str(exc)})
    conn.commit()

    report = validate(conn, args.year)
    report["steps"] = results
    md = write_report(report)
    print(json.dumps(report, indent=2))
    print(f"\nValidation report: {md}")
    print(f"Raw backups: {RAW_DIR}")
    conn.close()
    return 0 if report["complete"] else 1


if __name__ == "__main__":
    sys.exit(main())
