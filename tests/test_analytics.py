"""Analytics tests: every named query parses and runs on a fixture DB."""
import sqlite3
from pathlib import Path

import pytest

from src.analytics._queries import load_queries, query_names

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "sql" / "schema.sql"

REQUIRED_QUERIES = {
    # calendar & sessions (6)
    "race_calendar", "session_type_summary", "meetings_list",
    "race_sessions_with_results", "circuit_race_counts", "season_bounds",
    # drivers & results (7)
    "driver_season_summary", "driver_race_results", "driver_team_transitions",
    "driver_points_by_race", "drivers_by_team", "championship_standings",
    "top_finishers",
    # pit & strategy (10)
    "pit_summary_by_session", "fastest_pit_stops", "pit_stops_by_driver",
    "tyre_compound_usage", "stint_lengths", "strategy_per_driver",
    "avg_position_by_strategy", "team_pit_rankings", "winning_start_tyres",
    "strategy_by_race",
    # weather (5)
    "weather_summary_by_race", "rainy_vs_dry_pit_stops", "track_temp_bands",
    "weather_pit_correlation", "weather_coverage",
}


def _params(name):
    if name == "driver_race_results":
        return {"year": 2099, "driver_name": "Nobody"}
    if name in ("fastest_pit_stops", "stint_lengths"):
        return {"year": 2099, "limit": 5}
    if name == "pit_stops_by_driver":
        return {"year": 2099, "session_key": -1}
    if name == "strategy_by_race":
        return {"session_key": -1}
    return {"year": 2099}


def test_all_26_queries_present():
    names = set(query_names())
    missing = REQUIRED_QUERIES - names
    assert not missing, f"missing queries: {missing}"
    assert len(names) >= 26


def test_queries_execute_on_empty_db():
    conn = sqlite3.connect(":memory:")
    conn.executescript(SCHEMA.read_text(encoding="utf-8"))
    for name, sql in load_queries().items():
        try:
            conn.execute(sql, _params(name)).fetchall()
        except sqlite3.Error as exc:
            pytest.fail(f"query {name} failed on empty schema: {exc}")
    conn.close()
