"""Backend services that expose the verified analytics layer over HTTP."""
import json
import os
from datetime import datetime, timezone

import pandas as pd
from sqlalchemy import text

from src.analytics import drivers as drv
from src.analytics import season as seas
from src.analytics import strategy as strat
from src.analytics import teams as tm
from src.analytics import weather as wx
from src.database import repository as repo
from src.database.connection import DB_PATH, database_exists, get_engine
from src.utils.formatting import status_label

ANALYTICS_TABLES = [
    "meetings",
    "sessions",
    "teams",
    "drivers",
    "race_results",
    "pit_stops",
    "stints",
    "race_weather",
    "etl_runs",
]


def df_records(df: pd.DataFrame | None) -> list[dict]:
    """Serialize a pandas DataFrame to JSON-safe records."""
    if df is None or df.empty:
        return []
    return json.loads(df.to_json(orient="records", date_format="iso"))


def df_one(df: pd.DataFrame | None) -> dict | None:
    rows = df_records(df)
    return rows[0] if rows else None


def require_database() -> None:
    if not database_exists():
        raise FileNotFoundError(
            f"Database not found at {DB_PATH}. Build it with "
            "`python -m src.etl.run_pipeline --year 2025`."
        )


def _safe_year(year: int) -> int:
    if year < 2000 or year > 2100:
        raise ValueError("year must be between 2000 and 2100")
    return year


def table_counts() -> dict[str, int]:
    """Read table counts through the SQLAlchemy engine."""
    engine = get_engine(readonly=True)
    counts: dict[str, int] = {}
    with engine.connect() as conn:
        for table in ANALYTICS_TABLES:
            counts[table] = int(
                conn.execute(text(f'SELECT COUNT(*) FROM "{table}"')).scalar() or 0
            )
    return counts


def available_years() -> list[int]:
    df = repo.raw("SELECT DISTINCT year FROM sessions ORDER BY year")
    return [int(v) for v in df["year"].dropna().tolist()]


def health_payload() -> dict:
    require_database()
    counts = table_counts()
    return {
        "status": "ok",
        "database": "available",
        "database_path": str(DB_PATH),
        "available_years": available_years(),
        "table_counts": counts,
        "live_telemetry": live_status_payload()["live_available"],
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


def season_overview(year: int) -> dict:
    require_database()
    year = _safe_year(year)
    kpis = seas.season_kpis(year)
    winners = repo.raw(
        """
        SELECT substr(s.date_start,1,10) AS race_date, m.meeting_name,
               d.full_name AS winner, d.team_name, d.team_colour
        FROM race_results rr
        JOIN sessions s ON s.session_key = rr.session_key
        JOIN meetings m ON m.meeting_key = s.meeting_key
        JOIN drivers d ON d.session_key = rr.session_key
            AND d.driver_number = rr.driver_number
        WHERE s.year = ? AND s.session_type = 'Race' AND s.session_name = 'Race'
          AND COALESCE(s.is_cancelled,0) = 0 AND rr.position = 1
        ORDER BY s.date_start
        """,
        (year,),
    )
    return {
        "year": year,
        "kpis": kpis,
        "bounds": seas.season_bounds(year),
        "session_types": df_records(seas.session_type_summary(year)),
        "calendar": df_records(seas.race_calendar(year)),
        "race_winners": df_records(winners),
        "team_summary": df_records(tm.team_season_summary(year)),
    }


def season_calendar(year: int) -> dict:
    require_database()
    year = _safe_year(year)
    return {
        "year": year,
        "calendar": df_records(seas.race_calendar(year)),
        "sessions": df_records(seas.session_type_summary(year)),
        "meetings": df_records(seas.meetings_list(year)),
    }


def season_standings(year: int) -> dict:
    require_database()
    year = _safe_year(year)
    return {
        "year": year,
        "driver_standings": df_records(drv.championship_standings(year)),
        "top_finishers": df_records(drv.top_finishers(year)),
        "drivers_by_team": df_records(drv.drivers_by_team(year)),
        "points_by_race": df_records(drv.driver_points_by_race(year)),
    }


def races(year: int, search: str | None = None) -> dict:
    require_database()
    year = _safe_year(year)
    calendar = seas.race_calendar(year)
    pit_summary = strat.pit_summary_by_session(year)
    merged = calendar.merge(pit_summary, on="session_key", how="left")
    if search:
        needle = search.casefold()
        mask = (
            merged["meeting_name"].fillna("").str.casefold().str.contains(needle, regex=False)
            | merged["location"].fillna("").str.casefold().str.contains(needle, regex=False)
            | merged["circuit"].fillna("").str.casefold().str.contains(needle, regex=False)
            | merged["country_name"].fillna("").str.casefold().str.contains(needle, regex=False)
        )
        merged = merged.loc[mask]
    return {"year": year, "races": df_records(merged)}


def race_detail(session_key: int) -> dict:
    require_database()
    row = repo.raw(
        """
        SELECT s.session_key, s.session_type, s.session_name, s.date_start, s.date_end,
               s.circuit_short_name AS circuit, s.location, s.country_name, s.country_code,
               s.is_cancelled, m.meeting_key, m.meeting_name, m.meeting_official_name
        FROM sessions s
        JOIN meetings m ON m.meeting_key = s.meeting_key
        WHERE s.session_key = ?
        """,
        (session_key,),
    )
    detail = df_one(row)
    if detail is None:
        raise KeyError(f"session_key {session_key} not found")
    return detail


def race_results(session_key: int) -> dict:
    require_database()
    rows = df_records(strat.race_results_detail(session_key))
    if not rows:
        raise KeyError(f"No results found for session_key {session_key}")
    return {"session_key": session_key, "results": rows}


def race_pit_stops(session_key: int) -> dict:
    require_database()
    return {
        "session_key": session_key,
        "pit_stops": df_records(strat.race_pit_stops(2025, session_key)),
    }


def race_stints(session_key: int) -> dict:
    require_database()
    return {
        "session_key": session_key,
        "stints": df_records(strat.race_stints(2025, session_key)),
    }


def race_weather(session_key: int) -> dict:
    require_database()
    return {
        "session_key": session_key,
        "samples": df_records(wx.race_weather_samples(session_key)),
    }


def driver_roster(year: int) -> pd.DataFrame:
    return repo.raw(
        """
        WITH ranked AS (
            SELECT d.driver_number, d.full_name, d.name_acronym, d.team_name,
                   d.team_colour, d.country_code, s.date_start,
                   ROW_NUMBER() OVER (
                       PARTITION BY d.full_name ORDER BY s.date_start DESC
                   ) AS rn
            FROM drivers d
            JOIN sessions s ON s.session_key = d.session_key
            WHERE s.year = ?
              AND s.session_type = 'Race'
              AND s.session_name = 'Race'
              AND COALESCE(s.is_cancelled, 0) = 0
        )
        SELECT driver_number, full_name, name_acronym, team_name,
               team_colour, country_code, date_start
        FROM ranked
        WHERE rn = 1
        ORDER BY team_name, full_name
        """,
        (_safe_year(year),),
    )


def drivers(year: int, search: str | None = None, team: str | None = None) -> dict:
    require_database()
    year = _safe_year(year)
    roster = driver_roster(year)
    summary = drv.driver_season_summary(year)
    merged = roster.merge(summary, left_on="full_name", right_on="driver", how="left")
    if search:
        needle = search.casefold()
        mask = (
            merged["full_name"].fillna("").str.casefold().str.contains(needle, regex=False)
            | merged["name_acronym"].fillna("").str.casefold().str.contains(needle, regex=False)
            | merged["team_name"].fillna("").str.casefold().str.contains(needle, regex=False)
        )
        merged = merged.loc[mask]
    if team:
        merged = merged.loc[merged["team_name"] == team]
    merged = merged.sort_values("points", ascending=False, na_position="last")
    return {"year": year, "drivers": df_records(merged)}


def driver_detail(driver_number: int, year: int) -> dict:
    require_database()
    year = _safe_year(year)
    roster = driver_roster(year)
    roster = roster.loc[roster["driver_number"] == driver_number]
    if roster.empty:
        raise KeyError(f"driver_number {driver_number} not found for {year}")

    # A driver number maps to one driver identity in the 2025 dataset; keep the
    # most recent roster row if historical seasons ever contain a reuse.
    roster = roster.sort_values("date_start", ascending=False)
    driver = df_records(roster)[0]
    full_name = driver["full_name"]

    summary = drv.driver_season_summary(year)
    profile = df_one(summary.loc[summary["driver"] == full_name])
    transitions = drv.driver_team_transitions(year)
    if not transitions.empty:
        transitions = transitions.loc[transitions["driver"] == full_name]
    points = drv.driver_points_by_race(year)
    if not points.empty:
        points = points.loc[points["driver"] == full_name]

    return {
        "year": year,
        "driver": driver,
        "profile": profile,
        "results": df_records(drv.driver_race_results(year, full_name)),
        "team_transitions": df_records(transitions),
        "points_by_race": df_records(points),
    }


def teams(year: int) -> dict:
    require_database()
    year = _safe_year(year)
    return {
        "year": year,
        "teams": df_records(tm.team_season_summary(year)),
        "pit_rankings": df_records(tm.team_pit_rankings(year)),
        "roster": df_records(drv.drivers_by_team(year)),
    }


def team_comparison(year: int, team_a: str | None, team_b: str | None) -> dict:
    require_database()
    year = _safe_year(year)
    payload = teams(year)
    selected = [name for name in (team_a, team_b) if name]
    if selected:
        payload["selected_teams"] = [
            row for row in payload["teams"] if row.get("team_name") in selected
        ]
        payload["selected_roster"] = [
            row for row in payload["roster"] if row.get("team_name") in selected
        ]
        payload["selected_pit_rankings"] = [
            row for row in payload["pit_rankings"] if row.get("team_name") in selected
        ]
    return payload


def strategy_overview(year: int, session_key: int | None = None) -> dict:
    require_database()
    year = _safe_year(year)
    per_driver = strat.strategy_per_driver(year)
    distribution = (
        per_driver.groupby("strategy").size().reset_index(name="driver_races")
        if not per_driver.empty
        else pd.DataFrame(columns=["strategy", "driver_races"])
    )
    payload = {
        "year": year,
        "strategy_distribution": df_records(distribution),
        "performance_by_strategy": df_records(strat.avg_position_by_strategy(year)),
        "strategy_per_driver": df_records(per_driver),
        "tyre_compound_usage": df_records(strat.tyre_compound_usage(year)),
        "winning_start_tyres": df_records(strat.winning_start_tyres(year)),
        "longest_stints": df_records(strat.stint_lengths(year, limit=25)),
        "fastest_pit_stops": df_records(strat.fastest_pit_stops(year, limit=20)),
        "team_pit_rankings": df_records(tm.team_pit_rankings(year)),
    }
    if session_key is not None:
        payload["race_strategy"] = df_records(strat.strategy_by_race(session_key))
        payload["race_strategy_detail"] = df_records(
            per_driver.loc[per_driver["session_key"] == session_key]
        )
    return payload


def strategy_leaderboards(year: int) -> dict:
    require_database()
    year = _safe_year(year)
    return {
        "year": year,
        "fastest_pit_stops": df_records(strat.fastest_pit_stops(year, limit=50)),
        "longest_stints": df_records(strat.stint_lengths(year, limit=50)),
        "team_pit_rankings": df_records(tm.team_pit_rankings(year)),
        "winning_start_tyres": df_records(strat.winning_start_tyres(year)),
        "tyre_compound_usage": df_records(strat.tyre_compound_usage(year)),
    }


def weather_overview(year: int, session_key: int | None = None) -> dict:
    require_database()
    year = _safe_year(year)
    payload = {
        "year": year,
        "summary_by_race": df_records(wx.weather_summary_by_race(year)),
        "coverage": df_records(wx.weather_coverage(year)),
        "rainy_vs_dry": df_records(wx.rainy_vs_dry_pit_stops(year)),
        "temperature_bands": df_records(wx.track_temp_bands(year)),
        "pit_correlation": df_records(wx.weather_pit_correlation(year)),
    }
    if session_key is not None:
        payload["samples"] = df_records(wx.race_weather_samples(session_key))
    return payload


def _session_status(row: pd.Series, now: datetime) -> str:
    if row.get("is_cancelled"):
        return "CANCELLED"
    try:
        start = pd.Timestamp(row["date_start"])
        end = pd.Timestamp(row["date_end"])
        if start.tzinfo is None:
            start = start.tz_localize("UTC")
        if end.tzinfo is None:
            end = end.tz_localize("UTC")
        if now > end:
            return "COMPLETED"
        if start <= now <= end:
            return "SCHEDULED WINDOW"
        return "UPCOMING"
    except Exception:
        return "UNKNOWN"


def live_status_payload() -> dict:
    require_database()
    api_key = os.environ.get("OPENF1_API_KEY") or os.environ.get("OPENF1_AUTH_TOKEN")
    sessions = repo.raw(
        """
        SELECT s.session_key, s.session_type, s.session_name, s.date_start, s.date_end,
               s.circuit_short_name AS circuit, s.location, s.is_cancelled,
               m.meeting_name
        FROM sessions s
        JOIN meetings m ON m.meeting_key = s.meeting_key
        WHERE s.year = 2025
        ORDER BY s.date_start
        """
    )
    now = datetime.now(timezone.utc)
    rows = []
    for record in df_records(sessions):
        status = _session_status(pd.Series(record), now)
        record["status"] = status
        record["date"] = str(record.get("date_start") or "")[:10]
        record["start_utc"] = str(record.get("date_start") or "")[11:19]
        record["end_utc"] = str(record.get("date_end") or "")[11:19]
        rows.append(record)

    calendar = seas.race_calendar(2025)
    latest = None
    latest_results: list[dict] = []
    if not calendar.empty:
        latest_sk = int(calendar.iloc[-1]["session_key"])
        latest = df_one(calendar.iloc[[-1]])
        latest_results = df_records(strat.race_results_detail(latest_sk))
        for row in latest_results:
            row["status"] = status_label(row)

    return {
        "live_available": False,
        "authorization": "present" if api_key else "missing",
        "message": (
            "OpenF1 credentials were detected, but this deployment does not include "
            "a live-timing client. Only verified historical records are shown."
            if api_key
            else "Live telemetry requires an authenticated OpenF1 plan. Historical "
            "database records are available; no positions or telemetry are simulated."
        ),
        "sessions": rows,
        "latest_race": latest,
        "latest_classification": latest_results,
        "checked_at": now.isoformat(),
    }
