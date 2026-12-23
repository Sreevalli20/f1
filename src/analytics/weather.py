"""Weather analytics (SQL-backed)."""
import streamlit as st

from src.database import repository as repo


@st.cache_data(show_spinner=False)
def weather_summary_by_race(year: int = 2025):
    return repo.query("weather_summary_by_race", {"year": year})


@st.cache_data(show_spinner=False)
def rainy_vs_dry_pit_stops(year: int = 2025):
    return repo.query("rainy_vs_dry_pit_stops", {"year": year})


@st.cache_data(show_spinner=False)
def track_temp_bands(year: int = 2025):
    return repo.query("track_temp_bands", {"year": year})


@st.cache_data(show_spinner=False)
def weather_pit_correlation(year: int = 2025):
    return repo.query("weather_pit_correlation", {"year": year})


@st.cache_data(show_spinner=False)
def weather_coverage(year: int = 2025):
    return repo.query("weather_coverage", {"year": year})


@st.cache_data(show_spinner=False)
def race_weather_samples(session_key: int):
    return repo.raw(
        "SELECT sample_date, air_temperature, track_temperature, humidity, "
        "pressure, rainfall, wind_speed, wind_direction "
        "FROM race_weather WHERE session_key = ? ORDER BY sample_date",
        (session_key,))
