import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.analytics import drivers as drv
from src.components import charts
from src.components.header import render_header
from src.components.tables import show_table
from src.utils.formatting import fmt_float, fmt_position, status_label

YEAR = 2025
render_header("Driver Intelligence", "Individual driver profiles, team history and race-by-race results")

drivers = drv.driver_list(YEAR)
if not drivers:
    st.warning("No driver data available.")
    st.stop()

query = st.text_input("Search driver", "")
options = [d for d in drivers if query.lower() in d.lower()] or drivers
selected = st.selectbox("Driver", options)

summary = drv.driver_season_summary(YEAR)
row = summary[summary["driver"] == selected]

results = drv.driver_race_results(YEAR, selected)
transitions = drv.driver_team_transitions(YEAR)
transitions = transitions[transitions["driver"] == selected] if not transitions.empty else transitions

if not row.empty:
    r = row.iloc[0]
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.metric("Driver", selected)
    c2.metric("Races", int(r["races"]))
    c3.metric("Wins", int(r["wins"]))
    c4.metric("Podiums", int(r["podiums"]))
    c5.metric("Points", fmt_float(r["points"], 1))
    c6.metric("Avg Finish", fmt_float(r["avg_position"], 2))

if not transitions.empty:
    st.subheader("Team History / Mid-Season Changes")
    show_table(transitions[["driver", "previous_team", "new_team",
                           "changed_from_race"]].rename(columns={
        "driver": "Driver", "previous_team": "From", "new_team": "To",
        "changed_from_race": "Changed At"}), height=160)
else:
    teams_used = results["team_name"].dropna().unique().tolist() if not results.empty else []
    st.caption(f"Teams raced for: {', '.join(teams_used) if teams_used else '—'}")

st.subheader("Race-by-Race Results")
if not results.empty:
    res = results.copy()
    res["status"] = res.apply(status_label, axis=1)
    res["pos"] = res["position"].map(fmt_position)
    show_table(res[["race_date", "meeting_name", "circuit", "team_name",
                    "pos", "points", "number_of_laps", "status"]].rename(columns={
        "race_date": "Date", "meeting_name": "Grand Prix", "circuit": "Circuit",
        "team_name": "Team", "pos": "Pos", "points": "Pts",
        "number_of_laps": "Laps", "status": "Status"}), height=400)

    # Position trend
    trend = res.dropna(subset=["position"]).copy()
    trend["position_inverted"] = trend["position"].max() - trend["position"] + 1
    fig = px.line(trend, x="race_date", y="position_inverted",
                  markers=True, title="Finishing position trend (higher = better)",
                  labels={"position_inverted": "Relative finish"})
    fig.update_layout(**charts.base_layout(
        title=dict(text="Finishing Position Trend", font=dict(size=14)),
        height=320, yaxis=dict(autorange="reversed", title="Position",
                               gridcolor=charts.GRID),
        xaxis=dict(gridcolor=charts.GRID)))
    fig.update_traces(line=dict(color="#E10600", width=2))
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("No race results for this driver.")
