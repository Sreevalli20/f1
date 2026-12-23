"""Pit-stop and tyre strategy analytics (SQL-backed)."""
import streamlit as st

from src.database import repository as repo


@st.cache_data(show_spinner=False)
def pit_summary_by_session(year: int = 2025):
    return repo.query("pit_summary_by_session", {"year": year})


@st.cache_data(show_spinner=False)
def fastest_pit_stops(year: int = 2025, limit: int = 20):
    return repo.query("fastest_pit_stops", {"year": year, "limit": limit})


@st.cache_data(show_spinner=False)
def pit_stops_by_driver(year: int, session_key: int):
    return repo.query("pit_stops_by_driver",
                      {"year": year, "session_key": session_key})


@st.cache_data(show_spinner=False)
def tyre_compound_usage(year: int = 2025):
    return repo.query("tyre_compound_usage", {"year": year})


@st.cache_data(show_spinner=False)
def stint_lengths(year: int = 2025, limit: int = 25):
    return repo.query("stint_lengths", {"year": year, "limit": limit})


@st.cache_data(show_spinner=False)
def strategy_per_driver(year: int = 2025):
    return repo.query("strategy_per_driver", {"year": year})


@st.cache_data(show_spinner=False)
def avg_position_by_strategy(year: int = 2025):
    return repo.query("avg_position_by_strategy", {"year": year})


@st.cache_data(show_spinner=False)
def strategy_by_race(session_key: int):
    return repo.query("strategy_by_race", {"session_key": session_key})


@st.cache_data(show_spinner=False)
def winning_start_tyres(year: int = 2025):
    return repo.query("winning_start_tyres", {"year": year})


@st.cache_data(show_spinner=False)
def race_stints(year: int, session_key: int):
    """All stints for one race, joined with driver/team names."""
    return repo.raw(
        "SELECT st.session_key, st.driver_number, st.stint_number, "
        "st.lap_start, st.lap_end, st.compound, st.tyre_age_at_start, "
        "d.full_name AS driver, d.team_name, d.team_colour, "
        "rr.position "
        "FROM stints st "
        "JOIN sessions s ON s.session_key = st.session_key "
        "LEFT JOIN drivers d ON d.session_key = st.session_key "
        "    AND d.driver_number = st.driver_number "
        "LEFT JOIN race_results rr ON rr.session_key = st.session_key "
        "    AND rr.driver_number = st.driver_number "
        "WHERE st.session_key = ? ORDER BY rr.position, st.stint_number",
        (session_key,))


@st.cache_data(show_spinner=False)
def race_pit_stops(year: int, session_key: int):
    return repo.raw(
        "SELECT p.driver_number, p.lap_number, p.pit_date, p.lane_duration, "
        "p.stop_duration, p.pit_duration, d.full_name AS driver, "
        "d.team_name, d.team_colour, rr.position "
        "FROM pit_stops p "
        "JOIN sessions s ON s.session_key = p.session_key "
        "LEFT JOIN drivers d ON d.session_key = p.session_key "
        "    AND d.driver_number = p.driver_number "
        "LEFT JOIN race_results rr ON rr.session_key = p.session_key "
        "    AND rr.driver_number = p.driver_number "
        "WHERE p.session_key = ? ORDER BY rr.position, p.lap_number",
        (session_key,))


@st.cache_data(show_spinner=False)
def race_results_detail(session_key: int):
    return repo.raw(
        "SELECT rr.position, rr.driver_number, rr.number_of_laps, rr.points, "
        "rr.gap_to_leader, rr.dnf, rr.dns, rr.dsq, rr.duration, "
        "d.full_name AS driver, d.team_name, d.team_colour "
        "FROM race_results rr "
        "LEFT JOIN drivers d ON d.session_key = rr.session_key "
        "    AND d.driver_number = rr.driver_number "
        "WHERE rr.session_key = ? ORDER BY rr.position",
        (session_key,))
