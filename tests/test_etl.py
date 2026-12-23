"""ETL unit tests using synthetic fixtures (never touch production DB)."""
import sqlite3

import pytest

from src.etl._load import bool_to_int, to_json, upsert


@pytest.fixture()
def conn():
    c = sqlite3.connect(":memory:")
    c.executescript(
        "CREATE TABLE t (id INTEGER PRIMARY KEY, k TEXT UNIQUE, v REAL, raw TEXT);")
    yield c
    c.close()


def test_upsert_idempotent(conn):
    cols = ["id", "k", "v", "raw"]
    rows = [(1, "a", 1.5, "{}"), (2, "b", 2.5, "{}")]
    assert upsert(conn, "t", cols, ["id"], rows) == 2
    # rerun with same natural key 'k' but different id -> REPLACE on conflict? k unique
    rows2 = [(9, "a", 9.9, "{}")]
    upsert(conn, "t", cols, ["k"], rows2)
    got = conn.execute("SELECT v FROM t WHERE k='a'").fetchone()[0]
    assert got == 9.9
    assert conn.execute("SELECT COUNT(*) FROM t").fetchone()[0] == 2


def test_bool_to_int():
    assert bool_to_int(True) == 1
    assert bool_to_int(False) == 0
    assert bool_to_int(None) is None


def test_to_json():
    assert '"a"' in to_json({"a": 1})
