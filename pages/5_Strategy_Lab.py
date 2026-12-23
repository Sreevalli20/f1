import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.analytics import season as seas
from src.analytics import strategy as strat
from src.components import charts
from src.components.header import render_header
from src.components.tables import show_table
from src.utils.formatting import fmt_float, tyre_colour

YEAR = 2025
render_header("Strategy Lab", "Pit-stop strategy analysis — one-stop vs two-stop and beyond")

st.caption(
    "**Methodology:** stop counts are derived per driver per race from tyre-stint "
    "records (`stint_count − 1`), falling back to pit-stop record counts when stint "
    "data is missing. `ZERO_STOP` means no pit records exist (mostly early DNFs); "
    "drivers with neither record are `UNKNOWN` — a missing pit record is never "
    "assumed to be a zero-stop race."
)

# ---- Season-wide strategy comparison ----
strat_df = strat.strategy_per_driver(YEAR)
avg_pos = strat.avg_position_by_strategy(YEAR)

if not strat_df.empty:
    st.subheader("Strategy Distribution — Season")
    dist = strat_df.groupby("strategy").size().reset_index(name="driver_races")
    fig = px.pie(dist, names="strategy", values="driver_races", hole=0.45,
                 color="strategy",
                 color_discrete_map={"ZERO_STOP": "#5A6A80", "ONE_STOP": "#00A651", "TWO_STOP": "#F5C400",
                                     "THREE_STOP": "#E10600", "FOUR_PLUS_STOP": "#B14AED",
                                     "UNKNOWN": "#283244"})
    fig.update_layout(**charts.base_layout(
        title=dict(text="Driver-race strategies", font=dict(size=14)), height=340))
    st.plotly_chart(fig, use_container_width=True)

if not avg_pos.empty:
    st.subheader("Performance by Strategy")
    c1, c2 = st.columns(2)
    with c1:
        ap = avg_pos.dropna(subset=["avg_position"])
        fig = px.bar(ap, x="strategy", y="avg_position",
                     color="strategy",
                     color_discrete_map={"ZERO_STOP": "#5A6A80", "ONE_STOP": "#00A651", "TWO_STOP": "#F5C400",
                                         "THREE_STOP": "#E10600",
                                         "FOUR_PLUS_STOP": "#B14AED",
                                         "UNKNOWN": "#283244"},
                     title="Avg finishing position by strategy")
        fig.update_layout(**charts.base_layout(
            title=dict(text="Avg Position by Stop Strategy", font=dict(size=14)),
            height=340, showlegend=False,
            yaxis=dict(title="Position (lower = better)", gridcolor=charts.GRID,
                       autorange="reversed"),
            xaxis=dict(gridcolor=charts.GRID)))
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        fig2 = px.bar(avg_pos, x="strategy", y="wins",
                      color="strategy",
                      color_discrete_map={"ZERO_STOP": "#5A6A80", "ONE_STOP": "#00A651", "TWO_STOP": "#F5C400",
                                          "THREE_STOP": "#E10600",
                                          "FOUR_PLUS_STOP": "#B14AED",
                                          "UNKNOWN": "#283244"},
                      title="Wins by strategy")
        fig2.update_layout(**charts.base_layout(
            title=dict(text="Wins by Strategy", font=dict(size=14)), height=340,
            showlegend=False, yaxis=dict(gridcolor=charts.GRID),
            xaxis=dict(gridcolor=charts.GRID)))
        st.plotly_chart(fig2, use_container_width=True)
    show_table(avg_pos.rename(columns={
        "strategy": "Strategy", "runs": "Driver-Races",
        "avg_position": "Avg Position", "wins": "Wins",
        "total_points": "Total Points"}), height=220)

# ---- Tyre usage ----
st.subheader("Tyre Compound Usage")
comp = strat.tyre_compound_usage(YEAR)
if not comp.empty:
    comp2 = comp.copy()
    comp2["colour"] = comp2["compound"].map(tyre_colour)
    fig = px.bar(comp2.sort_values("stints"), x="stints", y="compound",
                 orientation="h", color="compound", color_discrete_map={
                     c: tyre_colour(c) for c in comp2["compound"]},
                 title="Stints by compound")
    fig.update_layout(**charts.base_layout(
        title=dict(text="Tyre Compound Usage", font=dict(size=14)),
        height=max(300, 50 * len(comp2)), showlegend=False,
        xaxis=dict(title="Stints", gridcolor=charts.GRID),
        yaxis=dict(gridcolor=charts.GRID)))
    st.plotly_chart(fig, use_container_width=True)

# ---- Winning start tyres & longest stints ----
c1, c2 = st.columns(2)
with c1:
    st.subheader("Winning Drivers' Starting Tyres")
    wt = strat.winning_start_tyres(YEAR)
    if not wt.empty:
        wsum = wt.groupby("starting_compound").size().reset_index(name="wins")
        wsum["colour"] = wsum["starting_compound"].map(tyre_colour)
        fig = px.pie(wsum, names="starting_compound", values="wins", hole=0.45,
                     color="starting_compound",
                     color_discrete_map={r.starting_compound: tyre_colour(r.starting_compound)
                                         for r in wsum.itertuples()})
        fig.update_layout(**charts.base_layout(
            title=dict(text="Race wins by starting compound", font=dict(size=14)),
            height=340))
        st.plotly_chart(fig, use_container_width=True)
        show_table(wt.rename(columns={"driver": "Winner", "meeting_name": "Grand Prix",
                                      "starting_compound": "Start Tyre"}), height=260)
    else:
        st.info("No winning stint data.")

with c2:
    st.subheader("Longest Stints")
    ls = strat.stint_lengths(YEAR, limit=15)
    if not ls.empty:
        fig = px.bar(ls.head(15).sort_values("stint_laps"), x="stint_laps",
                     y="driver", orientation="h",
                     color="compound", color_discrete_map={
                         c: tyre_colour(c) for c in ls["compound"].dropna().unique()},
                     title="Longest stints (laps)",
                     hover_data=["meeting_name", "lap_start", "lap_end"])
        fig.update_layout(**charts.base_layout(
            title=dict(text="Longest Recorded Stints", font=dict(size=14)),
            height=420, showlegend=True,
            xaxis=dict(title="Laps", gridcolor=charts.GRID),
            yaxis=dict(gridcolor=charts.GRID)))
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No stint data.")

# ---- Pit performance ----
st.subheader("Pit-Stop Performance")
fast = strat.fastest_pit_stops(YEAR, limit=20)
if not fast.empty:
    f = fast.copy()
    f["pit_s"] = f["pit_duration"].round(3)
    fig = px.bar(f.head(20).sort_values("pit_duration", ascending=False),
                 x="pit_s", y="driver", orientation="h",
                 color="meeting_name", title="Fastest pit stops (s)",
                 hover_data=["meeting_name", "lap_number", "team_name"])
    fig.update_layout(**charts.base_layout(
        title=dict(text="20 Fastest Pit Stops", font=dict(size=14)),
        height=520, showlegend=False,
        xaxis=dict(title="Seconds", gridcolor=charts.GRID),
        yaxis=dict(gridcolor=charts.GRID)))
    st.plotly_chart(fig, use_container_width=True)

# ---- Team pit rankings ----
st.subheader("Team Pit-Stop Rankings")
rank = __import__("src.analytics.teams", fromlist=["x"]).team_pit_rankings(YEAR)
if not rank.empty:
    show_table(rank.rename(columns={
        "team_name": "Constructor", "total_stops": "Stops",
        "avg_pit_duration": "Avg Pit (s)", "fastest_stop": "Fastest (s)",
        "driver_races": "Car-Races"}), height=280)

# ---- Race-specific comparison ----
st.divider()
st.subheader("Race-Specific Strategy Comparison")
cal = seas.race_calendar(YEAR)
labels = [f"{r.race_date} — {r.meeting_name}" for r in cal.itertuples()]
sel = st.selectbox("Race", range(len(cal)), format_func=lambda i: labels[i],
                   key="strat_race")
sk = int(cal.iloc[sel]["session_key"])
spd = strat.strategy_per_driver(YEAR)
rspd = spd[spd["session_key"] == sk] if not spd.empty else spd
if not rspd.empty:
    show_table(rspd[["driver", "team_name", "stops", "strategy", "position",
                     "points"]].rename(columns={
        "driver": "Driver", "team_name": "Team", "stops": "Stops",
        "strategy": "Strategy", "position": "Pos", "points": "Pts"}), height=400)
    dist = rspd.groupby("strategy").size().reset_index(name="count")
    fig = px.bar(dist, x="strategy", y="count", color="strategy",
                 color_discrete_map={"ZERO_STOP": "#5A6A80", "ONE_STOP": "#00A651", "TWO_STOP": "#F5C400",
                                     "THREE_STOP": "#E10600",
                                     "FOUR_PLUS_STOP": "#B14AED",
                                     "UNKNOWN": "#283244"})
    fig.update_layout(**charts.base_layout(
        title=dict(text="Strategy mix — selected race", font=dict(size=14)),
        height=300, showlegend=False, yaxis=dict(gridcolor=charts.GRID),
        xaxis=dict(gridcolor=charts.GRID)))
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("No strategy data for this race.")
