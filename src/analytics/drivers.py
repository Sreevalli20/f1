"""Driver analytics (SQL-backed)."""
import streamlit as st

from src.database import repository as repo


@st.cache_data(show_spinner=False)
def driver_season_summary(year: int = 2025):
    return repo.query("driver_season_summary", {"year": year})


@st.cache_data(show_spinner=False)
def driver_race_results(year: int, driver_name: str):
    return repo.query("driver_race_results",
                      {"year": year, "driver_name": driver_name})


@st.cache_data(show_spinner=False)
def driver_team_transitions(year: int = 2025):
    return repo.query("driver_team_transitions", {"year": year})


@st.cache_data(show_spinner=False)
def driver_points_by_race(year: int = 2025):
    return repo.query("driver_points_by_race", {"year": year})


@st.cache_data(show_spinner=False)
def drivers_by_team(year: int = 2025):
    return repo.query("drivers_by_team", {"year": year})


@st.cache_data(show_spinner=False)
def championship_standings(year: int = 2025):
    return repo.query("championship_standings", {"year": year})


@st.cache_data(show_spinner=False)
def top_finishers(year: int = 2025):
    return repo.query("top_finishers", {"year": year})


@st.cache_data(show_spinner=False)
def driver_list(year: int = 2025):
    df = driver_season_summary(year)
    if df.empty:
        return []
    return sorted(df["driver"].dropna().unique().tolist())
