import sys
from pathlib import Path

import plotly.express as px
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.analytics import teams as tm
from src.analytics.drivers import drivers_by_team
from src.components import charts
from src.components.header import render_header
from src.components.tables import show_table
from src.utils.formatting import team_badge_colour

YEAR = 2025
render_header("Team Performance", "Constructor comparison across the 2025 season")

summary = tm.team_season_summary(YEAR)
if summary.empty:
    st.warning("No team data available.")
    st.stop()

# Interactive constructor selector
teams = summary["team_name"].tolist()
selected_team = st.selectbox("Constructor", teams,
                             index=teams.index(summary.iloc[0]["team_name"]))

c1, c2, c3, c4, c5, c6 = st.columns(6)
trow = summary[summary["team_name"] == selected_team].iloc[0]
team_colour = team_badge_colour(trow.get("team_colour"))
c1.metric("Constructor", selected_team)
c2.metric("Wins", int(trow.get("wins", 0)))
c3.metric("Podiums", int(trow.get("podiums", 0)))
c4.metric("Points", f"{trow.get('points', 0):.1f}")
c5.metric("DNFs", int(trow.get("dnfs", 0)))
c6.metric("Drivers", int(trow.get("drivers", 0)))

st.markdown(f'<div style="width:14px;height:14px;background:{team_colour};'
            f'border-radius:3px;display:inline-block;margin-right:6px;"></div>'
            f'<span style="color:#9AA7B8;font-size:12px;">Official team colour</span>',
            unsafe_allow_html=True)

st.divider()
st.subheader("Constructor Comparison")

col_a, col_b = st.columns(2)
with col_a:
    metric = st.selectbox("Metric", ["points", "wins", "podiums", "dnfs", "drivers"])
    s = summary.sort_values(metric, ascending=True)
    cmap = {r.team_name: team_badge_colour(r.team_colour) for r in summary.itertuples()}
    fig = px.bar(s, x=metric, y="team_name", orientation="h", color="team_name",
                 color_discrete_map=cmap,
                 title=f"Constructors by {metric.replace('_',' ').title()}")
    fig.update_layout(**charts.base_layout(
        title=dict(text=f"Constructors by {metric.replace('_',' ').title()}", font=dict(size=14)),
        height=max(340, 40 * len(s)), showlegend=False,
        xaxis=dict(gridcolor=charts.GRID), yaxis=dict(gridcolor=charts.GRID)))
    st.plotly_chart(fig, use_container_width=True)

with col_b:
    pit = tm.team_pit_rankings(YEAR)
    if not pit.empty:
        p = pit.sort_values("avg_pit_duration", ascending=True)
        cmap2 = {r.team_name: team_badge_colour(r.team_colour) for r in pit.itertuples()}
        fig2 = px.bar(p, x="avg_pit_duration", y="team_name", orientation="h",
                      color="team_name", color_discrete_map=cmap2,
                      title="Avg Pit Duration by Constructor (s)")
        fig2.update_layout(**charts.base_layout(
            title=dict(text="Pit Performance", font=dict(size=14)),
            height=max(340, 40 * len(p)), showlegend=False,
            xaxis=dict(title="Seconds", gridcolor=charts.GRID),
            yaxis=dict(gridcolor=charts.GRID)))
        st.plotly_chart(fig2, use_container_width=True)

st.subheader("Season Summary Table")
show_table(summary[["team_name", "drivers", "wins", "podiums", "points",
                    "points_finishes", "dnfs"]].rename(columns={
    "team_name": "Constructor", "drivers": "Drivers", "wins": "Wins",
    "podiums": "Podiums", "points": "Points",
    "points_finishes": "Pts Finishes", "dnfs": "DNFs"}), height=320)

st.subheader("Driver Roster — Selected Constructor")
roster = drivers_by_team(YEAR)
roster = roster[roster["team_name"] == selected_team]
if not roster.empty:
    show_table(roster[["driver", "races", "points"]].rename(columns={
        "driver": "Driver", "races": "Races", "points": "Points"}), height=220)
else:
    st.info("No drivers found for this constructor.")
