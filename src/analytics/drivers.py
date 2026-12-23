"""Driver analytics (SQL-backed)."""
from functools import lru_cache

from src.database import repository as repo


@lru_cache(maxsize=128)
def driver_season_summary(year: int = 2025):
    return repo.query("driver_season_summary", {"year": year})


@lru_cache(maxsize=128)
def driver_race_results(year: int, driver_name: str):
    return repo.query("driver_race_results",
                      {"year": year, "driver_name": driver_name})


@lru_cache(maxsize=128)
def driver_team_transitions(year: int = 2025):
    return repo.query("driver_team_transitions", {"year": year})


@lru_cache(maxsize=128)
def driver_points_by_race(year: int = 2025):
    return repo.query("driver_points_by_race", {"year": year})


@lru_cache(maxsize=128)
def drivers_by_team(year: int = 2025):
    return repo.query("drivers_by_team", {"year": year})


@lru_cache(maxsize=128)
def championship_standings(year: int = 2025):
    return repo.query("championship_standings", {"year": year})


@lru_cache(maxsize=128)
def top_finishers(year: int = 2025):
    return repo.query("top_finishers", {"year": year})


@lru_cache(maxsize=128)
def driver_list(year: int = 2025):
    df = driver_season_summary(year)
    if df.empty:
        return []
    return sorted(df["driver"].dropna().unique().tolist())
