import sys
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.analytics import season as seas
from src.analytics import strategy as strat
from src.analytics import weather as wx
from src.components import charts
from src.components.header import render_header
from src.components.tables import show_table
from src.database import repository as repo
from src.utils.formatting import fmt_float, fmt_gap, fmt_position, status_label, tyre_colour

YEAR = 2025
render_header("Race Explorer", "Classification, pit stops, tyre stints and weather per Grand Prix")

cal = seas.race_calendar(YEAR)
if cal.empty:
    st.warning("No race calendar data available.")
    st.stop()

labels = [f"{r.race_date} — {r.meeting_name} ({r.location})"
          for r in cal.itertuples()]
race_idx = st.selectbox("Select Grand Prix", range(len(cal)),
                        format_func=lambda i: labels[i])
row = cal.iloc[race_idx]
session_key = int(row["session_key"])

# ---- Classification ----
res = strat.race_results_detail(session_key)
res["status"] = res.apply(status_label, axis=1)
res["gap"] = res["gap_to_leader"].map(fmt_gap)
res["pos"] = res["position"].map(fmt_position)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Circuit", row["circuit"] or "—")
c2.metric("Location", row["location"] or "—")
c3.metric("Classified", len(res))
c4.metric("Race Date", row["race_date"])

st.subheader("Classification")
show_table(res[["pos", "driver", "team_name", "number_of_laps", "gap",
                "status", "points"]].rename(columns={
    "pos": "Pos", "driver": "Driver", "team_name": "Team",
    "number_of_laps": "Laps", "gap": "Gap", "status": "Status",
    "points": "Pts"}), height=420)

# ---- Tyre stint visualisation ----
stints = strat.race_stints(YEAR, session_key)
if not stints.empty:
    st.subheader("Tyre Strategy — Stint Timeline")
    stints = stints.sort_values(["position", "stint_number"])
    fig = go.Figure()
    y_labels = []
    y = 0
    for (drv_name, team), grp in stints.groupby(["driver", "team_name"], sort=False):
        grp = grp.sort_values("stint_number")
        y_labels.append(f"{drv_name} ({team})")
        for _, s in grp.iterrows():
            if pd.isna(s["lap_start"]) or pd.isna(s["lap_end"]):
                continue
            compound = str(s["compound"] or "UNKNOWN").upper()
            try:
                lap_a, lap_b = int(s["lap_start"]), int(s["lap_end"])
                stint_no = int(s["stint_number"]) if pd.notna(s["stint_number"]) else "?"
            except (TypeError, ValueError):
                continue
            fig.add_bar(
                x=[lap_b - lap_a + 1],
                y=[drv_name],
                base=[lap_a - 1],
                orientation="h",
                marker_color=tyre_colour(compound),
                name=compound,
                legendgroup=compound,
                showlegend=False,
                hovertemplate=(f"{drv_name}<br>{compound}<br>"
                               f"Laps {lap_a}–{lap_b}<br>"
                               f"Stint {stint_no}<extra></extra>"),
            )
        y += 1
    # legend for compounds
    compounds = sorted({str(c).upper() for c in stints["compound"].dropna()})
    for comp in compounds:
        fig.add_bar(x=[0], y=[None], marker_color=tyre_colour(comp),
                    name=comp, showlegend=True, visible="legendonly",
                    hoverinfo="skip")
    fig.update_layout(**charts.base_layout(
        title=dict(text="Tyre Stints (lap ranges)", font=dict(size=14)),
        height=max(400, 26 * stints["driver"].nunique() + 120),
        barmode="overlay",
        xaxis=dict(title="Lap", gridcolor=charts.GRID, range=[0, None]),
        yaxis=dict(title="", gridcolor=charts.GRID, autorange="reversed",
                   categoryorder="array", categoryarray=y_labels[::-1])))
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("No stint data recorded for this session.")

# ---- Pit stops ----
st.subheader("Pit Stops")
pits = strat.race_pit_stops(YEAR, session_key)
if not pits.empty:
    pit_show = pits.copy()
    pit_show["pit_duration"] = pit_show["pit_duration"].map(lambda v: f"{v:.3f}s" if pd.notna(v) else "—")
    show_table(pit_show[["driver", "team_name", "position", "lap_number",
                         "pit_duration", "stop_duration", "lane_duration"]].rename(columns={
        "driver": "Driver", "team_name": "Team", "position": "Pos",
        "lap_number": "Lap", "pit_duration": "Pit Time",
        "stop_duration": "Stop", "lane_duration": "Lane"}), height=320)
else:
    st.info("No pit-stop records for this session.")

# ---- Weather ----
st.subheader("Weather")
w = wx.weather_summary_by_race(YEAR)
w = w[w["session_key"] == session_key]
if not w.empty and pd.notna(w.iloc[0]["samples"]) and w.iloc[0]["samples"] > 0:
    wr = w.iloc[0]
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Avg Air Temp", f"{fmt_float(wr['avg_air_temp'],1)}°C")
    c2.metric("Avg Track Temp", f"{fmt_float(wr['avg_track_temp'],1)}°C")
    c3.metric("Max Track Temp", f"{fmt_float(wr['max_track_temp'],1)}°C")
    c4.metric("Avg Humidity", f"{fmt_float(wr['avg_humidity'],1)}%")
    c5.metric("Rain", "YES" if wr["had_rain"] else "NO")
    samples = wx.race_weather_samples(session_key)
    if not samples.empty:
        fig = go.Figure()
        fig.add_scatter(x=samples["sample_date"], y=samples["track_temperature"],
                        mode="lines", name="Track °C", line=dict(color="#E10600"))
        fig.add_scatter(x=samples["sample_date"], y=samples["air_temperature"],
                        mode="lines", name="Air °C", line=dict(color="#00A8E8"))
        fig.add_scatter(x=samples["sample_date"], y=samples["rainfall"] * 10,
                        mode="lines", name="Rainfall (x10)", line=dict(color="#00A651"))
        fig.update_layout(**charts.base_layout(
            title=dict(text="Session weather samples", font=dict(size=14)),
            height=300, hovermode="x unified"))
        st.plotly_chart(fig, use_container_width=True)
else:
    st.info("Weather data unavailable for this session.")
