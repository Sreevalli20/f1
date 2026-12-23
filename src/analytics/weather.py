"""Weather analytics (SQL-backed)."""
from functools import lru_cache

from src.database import repository as repo


@lru_cache(maxsize=128)
def weather_summary_by_race(year: int = 2025):
    return repo.query("weather_summary_by_race", {"year": year})


@lru_cache(maxsize=128)
def rainy_vs_dry_pit_stops(year: int = 2025):
    return repo.query("rainy_vs_dry_pit_stops", {"year": year})


@lru_cache(maxsize=128)
def track_temp_bands(year: int = 2025):
    return repo.query("track_temp_bands", {"year": year})


@lru_cache(maxsize=128)
def weather_pit_correlation(year: int = 2025):
    return repo.query("weather_pit_correlation", {"year": year})


@lru_cache(maxsize=128)
def weather_coverage(year: int = 2025):
    return repo.query("weather_coverage", {"year": year})


@lru_cache(maxsize=128)
def race_weather_samples(session_key: int):
    return repo.raw(
        "SELECT sample_date, air_temperature, track_temperature, humidity, "
        "pressure, rainfall, wind_speed, wind_direction "
        "FROM race_weather WHERE session_key = ? ORDER BY sample_date",
        (session_key,))
