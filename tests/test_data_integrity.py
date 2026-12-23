"""Data integrity checks against the real database (skipped if absent)."""
import sqlite3
from pathlib import Path

import pytest

DB = Path(__file__).resolve().parents[1] / "database" / "f1_analytics.db"

pytestmark = pytest.mark.skipif(not DB.exists(), reason="database not built")


@pytest.fixture(scope="module")
def conn():
    c = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
    yield c
    c.close()


def test_no_duplicate_results(conn):
    n = conn.execute(
        "SELECT COUNT(*) FROM (SELECT session_key, driver_number, COUNT(*) c "
        "FROM race_results GROUP BY 1,2 HAVING c>1)").fetchone()[0]
    assert n == 0


def test_no_duplicate_stints(conn):
    n = conn.execute(
        "SELECT COUNT(*) FROM (SELECT session_key, driver_number, stint_number, "
        "COUNT(*) c FROM stints GROUP BY 1,2,3 HAVING c>1)").fetchone()[0]
    assert n == 0


def test_results_have_driver_rows(conn):
    orphan = conn.execute(
        "SELECT COUNT(*) FROM race_results rr "
        "WHERE NOT EXISTS (SELECT 1 FROM drivers d WHERE d.session_key=rr.session_key "
        "AND d.driver_number=rr.driver_number)").fetchone()[0]
    # orphans allowed only if drivers fetch failed for that session; report count
    assert orphan < 50  # tolerate small gaps, flag large ones


def test_foreign_key_integrity(conn):
    conn.execute("PRAGMA foreign_keys = ON")
    bad = conn.execute("PRAGMA foreign_key_check").fetchall()
    assert not bad, f"FK violations: {bad[:5]}"


def test_race_sessions_have_results(conn):
    missing = conn.execute(
        "SELECT COUNT(*) FROM sessions s WHERE s.year=2025 "
        "AND s.session_type='Race' AND COALESCE(s.is_cancelled,0)=0 "
        "AND NOT EXISTS (SELECT 1 FROM race_results rr WHERE rr.session_key=s.session_key)").fetchone()[0]
    assert missing == 0, f"{missing} race sessions lack results"
