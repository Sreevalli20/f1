"""Team/constructor analytics (SQL-backed)."""
import streamlit as st

from src.analytics import drivers as drv
from src.database import repository as repo


@st.cache_data(show_spinner=False)
def team_season_summary(year: int = 2025):
    """Aggregate driver_season_summary to constructor level."""
    df = drv.drivers_by_team(year)
    if df.empty:
        return df
    grouped = (df.groupby(["team_name", "team_colour"], as_index=False)
                 .agg(drivers=("driver", "count"),
                      races=("races", "sum"),
                      points=("points", "sum")))
    # podiums/wins/dnfs per team need result-level data
    detail = repo.raw(
        "SELECT d.team_name, rr.position, rr.dnf, rr.points "
        "FROM race_results rr "
        "JOIN sessions s ON s.session_key=rr.session_key "
        "JOIN drivers d ON d.session_key=rr.session_key AND d.driver_number=rr.driver_number "
        "WHERE s.year=? AND s.session_type='Race' AND s.session_name='Race' AND COALESCE(s.is_cancelled,0)=0",
        (year,))
    if not detail.empty:
        agg = detail.groupby("team_name").agg(
            wins=("position", lambda s: int((s == 1).sum())),
            podiums=("position", lambda s: int((s <= 3).sum())),
            points_finishes=("points", lambda s: int((s > 0).sum())),
            dnfs=("dnf", "sum"),
        ).reset_index()
        grouped = grouped.merge(agg, on="team_name", how="left")
    return grouped.sort_values("points", ascending=False)


@st.cache_data(show_spinner=False)
def team_pit_rankings(year: int = 2025):
    return repo.query("team_pit_rankings", {"year": year})


@st.cache_data(show_spinner=False)
def team_driver_detail(year: int, team_name: str):
    return drv.drivers_by_team(year)
    # filtered in page
