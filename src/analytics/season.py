"""Season-level analytics (all SQL-backed)."""
import streamlit as st

from src.database import repository as repo


@st.cache_data(show_spinner=False)
def race_calendar(year: int = 2025):
    return repo.query("race_calendar", {"year": year})


@st.cache_data(show_spinner=False)
def session_type_summary(year: int = 2025):
    return repo.query("session_type_summary", {"year": year})


@st.cache_data(show_spinner=False)
def meetings_list(year: int = 2025):
    return repo.query("meetings_list", {"year": year})


@st.cache_data(show_spinner=False)
def race_sessions_with_results(year: int = 2025):
    return repo.query("race_sessions_with_results", {"year": year})


@st.cache_data(show_spinner=False)
def circuit_race_counts(year: int = 2025):
    return repo.query("circuit_race_counts", {"year": year})


@st.cache_data(show_spinner=False)
def season_bounds(year: int = 2025):
    return repo.query("season_bounds", {"year": year}).iloc[0].to_dict()


@st.cache_data(show_spinner=False)
def season_kpis(year: int = 2025) -> dict:
    cal = race_calendar(year)
    drivers = repo.query("driver_season_summary", {"year": year})
    teams = repo.query("drivers_by_team", {"year": year})
    stops = repo.raw(
        "SELECT COUNT(*) c, MIN(pit_duration) fastest FROM pit_stops p "
        "JOIN sessions s ON s.session_key=p.session_key "
        "WHERE s.year=? AND s.session_type='Race' AND s.session_name='Race' AND COALESCE(s.is_cancelled,0)=0",
        (year,)).iloc[0].to_dict()
    podiums = int(repo.raw(
        "SELECT COUNT(*) c FROM race_results rr JOIN sessions s "
        "ON s.session_key=rr.session_key WHERE s.year=? AND s.session_type='Race' "
        "AND s.session_name='Race' AND rr.position<=3",
        (year,)).iloc[0]["c"])
    return {
        "race_sessions": int(len(cal)),
        "unique_winners": int(drivers["wins"].gt(0).sum()) if len(drivers) else 0,
        "total_pit_stops": int(stops["c"] or 0),
        "fastest_pit": stops["fastest"],
        "podiums": podiums,
        "drivers": int(drivers["driver"].nunique()) if len(drivers) else 0,
        "constructors": int(teams["team_name"].nunique()) if len(teams) else 0,
    }
