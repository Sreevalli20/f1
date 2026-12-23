import sqlite3
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "sql" / "schema.sql"

TABLES = ["meetings", "sessions", "teams", "drivers", "race_results",
          "pit_stops", "stints", "race_weather", "etl_runs"]


@pytest.fixture()
def conn():
    c = sqlite3.connect(":memory:")
    c.executescript(SCHEMA.read_text(encoding="utf-8"))
    yield c
    c.close()


def test_all_tables_created(conn):
    names = {r[0] for r in conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table'")}
    for t in TABLES:
        assert t in names, f"missing table {t}"


def test_foreign_keys_enforced(conn):
    conn.execute("PRAGMA foreign_keys = ON")
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute(
            "INSERT INTO sessions (session_key, meeting_key) VALUES (1, 999)")


def test_unique_constraints(conn):
    conn.execute("INSERT INTO meetings (meeting_key, meeting_name, year) "
                 "VALUES (1, 'Test GP', 2025)")
    conn.execute("INSERT INTO sessions (session_key, meeting_key, year, "
                 "session_type) VALUES (10, 1, 2025, 'Race')")
    conn.execute("INSERT INTO drivers (session_key, meeting_key, driver_number, "
                 "full_name) VALUES (10, 1, 1, 'Test Driver')")
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("INSERT INTO drivers (session_key, meeting_key, driver_number, "
                     "full_name) VALUES (10, 1, 1, 'Duplicate')")


def test_indexes_exist(conn):
    idx = {r[0] for r in conn.execute(
        "SELECT name FROM sqlite_master WHERE type='index'")}
    for expected in ["idx_sessions_meeting", "idx_drivers_number",
                     "idx_pit_session", "idx_stints_compound",
                     "idx_results_position"]:
        assert expected in idx
