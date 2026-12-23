import sys
from pathlib import Path

import plotly.express as px
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.analytics import drivers as drv
from src.analytics import season as seas
from src.analytics import teams as tm
from src.components import charts, kpi_cards
from src.components.header import render_header
from src.components.tables import show_table
from src.database import repository as repo
from src.utils.formatting import fmt_float, fmt_int

YEAR = 2025
render_header("Season Dashboard",
              "Formula 1 2025 — full season analytics from verified OpenF1 records")

kpis = seas.season_kpis(YEAR)
kpi_cards.kpi_row([
    ("Race Sessions", fmt_int(kpis["race_sessions"]), "completed races w/ results"),
    ("Race Winners", fmt_int(kpis["unique_winners"]), "unique drivers"),
    ("Pit Stops", fmt_int(kpis["total_pit_stops"]), "recorded across season"),
    ("Fastest Pit", f"{fmt_float(kpis['fastest_pit'], 3)}s" if kpis["fastest_pit"] else "—",
     "stationary time"),
    ("Podiums", fmt_int(kpis["podiums"]), "top-3 finishes"),
    ("Drivers", fmt_int(kpis["drivers"]), "classified"),
    ("Constructors", fmt_int(kpis["constructors"]), "teams"),
])

st.divider()

left, right = st.columns([1, 1])

with left:
    st.subheader("Race Winners — Calendar Order")
    wdf = repo.raw(
        "SELECT substr(s.date_start,1,10) AS race_date, m.meeting_name, "
        "d.full_name AS winner, d.team_name, d.team_colour "
        "FROM race_results rr "
        "JOIN sessions s ON s.session_key = rr.session_key "
        "JOIN meetings m ON m.meeting_key = s.meeting_key "
        "JOIN drivers d ON d.session_key = rr.session_key "
        "    AND d.driver_number = rr.driver_number "
        "WHERE s.year = ? AND s.session_type = 'Race' AND s.session_name = 'Race' "
        "AND COALESCE(s.is_cancelled,0) = 0 AND rr.position = 1 "
        "ORDER BY s.date_start", (YEAR,))
    if not wdf.empty:
        wdf["team_colour"] = "#" + wdf["team_colour"].fillna("9AA7B8").astype(str)
        colour_map = {r.winner: r.team_colour for r in wdf.itertuples()}
        fig = px.bar(wdf, x="race_date", y="winner", orientation="h",
                     color="winner", color_discrete_map=colour_map,
                     title="Race winners by date",
                     height=30 * len(wdf) + 90)
        fig.update_layout(**charts.base_layout(
            title=dict(text="Race Winners — Calendar Order", font=dict(size=14)),
            height=30 * len(wdf) + 90, showlegend=False,
            xaxis=dict(title="Date", gridcolor=charts.GRID),
            yaxis=dict(title="", gridcolor=charts.GRID, autorange="reversed")))
        fig.update_traces(hovertemplate="%{y}<br>%{x}<extra></extra>")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No winner data available yet.")

with right:
    st.subheader("Constructor Performance")
    teams = tm.team_season_summary(YEAR)
    if not teams.empty:
        tdf = teams.sort_values("points", ascending=True)
        colour_map = {r.team_name: ("#" + str(r.team_colour)
                                    if str(r.team_colour) not in ("nan", "None")
                                    else "#9AA7B8")
                      for r in teams.itertuples()}
        fig = px.bar(tdf, x="points", y="team_name", orientation="h",
                     color="team_name", color_discrete_map=colour_map)
        fig.update_layout(**charts.base_layout(
            title=dict(text="Constructors — Season Points", font=dict(size=14)),
            height=max(320, 36 * len(tdf)), showlegend=False,
            xaxis=dict(title="Points", gridcolor=charts.GRID),
            yaxis=dict(title="", gridcolor=charts.GRID)))
        st.plotly_chart(fig, use_container_width=True)
        show_table(teams[["team_name", "drivers", "wins", "podiums", "points",
                          "dnfs", "points_finishes"]].rename(columns={
            "team_name": "Constructor", "drivers": "Drivers", "wins": "Wins",
            "podiums": "Podiums", "points": "Points", "dnfs": "DNFs",
            "points_finishes": "Points Finishes"}), height=min(360, 60 * len(teams)))
    else:
        st.info("No constructor data available yet.")

st.subheader("Driver Championship")
standings = drv.championship_standings(YEAR)
if not standings.empty:
    fig = px.bar(standings.head(20), x="points", y="driver", orientation="h",
                 color="points", color_continuous_scale=["#283244", "#E10600"])
    fig.update_layout(**charts.base_layout(
        title=dict(text="Top 20 — Season Points", font=dict(size=14)),
        height=520, showlegend=False,
        xaxis=dict(title="Points", gridcolor=charts.GRID),
        yaxis=dict(title="", gridcolor=charts.GRID, autorange="reversed")))
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("No championship data available yet.")

st.subheader("Race Calendar")
cal = seas.race_calendar(YEAR)
show_table(cal[["race_date", "meeting_name", "location", "country_name", "circuit",
                "classified_entries", "days_since_previous"]].rename(columns={
    "race_date": "Date", "meeting_name": "Grand Prix", "location": "Location",
    "country_name": "Country", "circuit": "Circuit",
    "classified_entries": "Classified", "days_since_previous": "Days Gap"}),
    height=380)
