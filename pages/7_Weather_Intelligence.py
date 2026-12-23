import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.analytics import weather as wx
from src.components import charts
from src.components.header import render_header
from src.components.kpi_cards import kpi_row
from src.components.tables import show_table
from src.utils.formatting import fmt_float

YEAR = 2025
render_header("Weather Intelligence", "Track and air conditions vs pit-stop performance")

summary = wx.weather_summary_by_race(YEAR)
coverage = wx.weather_coverage(YEAR)

if summary.empty or summary["samples"].fillna(0).sum() == 0:
    st.warning("No weather records found in the database for this season.")
    st.stop()

kpi_row([
    ("Races w/ Weather", f"{int((summary['samples'].fillna(0) > 0).sum())}",
     "sessions with samples"),
    ("Avg Track Temp", f"{fmt_float(summary['avg_track_temp'].mean(),1)}°C", "season mean"),
    ("Max Track Temp", f"{fmt_float(summary['max_track_temp'].max(),1)}°C", "season peak"),
    ("Rain-Affected", f"{int(summary['had_rain'].fillna(0).sum())}", "races with rain"),
    ("No Data", f"{len(coverage)}", "races missing weather"),
])

if not coverage.empty:
    with st.expander(f"Weather data unavailable for {len(coverage)} race(s)"):
        show_table(coverage.rename(columns={
            "session_key": "Session", "meeting_name": "Grand Prix",
            "circuit": "Circuit", "race_date": "Date"}), height=200)

st.subheader("Weather by Race")
wdf = summary[summary["samples"].fillna(0) > 0].copy()
wdf["race_date"] = wdf["race_date"].astype(str)
fig = px.line(wdf, x="race_date", y=["avg_track_temp", "avg_air_temp"],
              markers=True, title="Average temperatures per race")
fig.update_layout(**charts.base_layout(
    title=dict(text="Track vs Air Temperature by Race", font=dict(size=14)),
    height=360, hovermode="x unified",
    yaxis=dict(title="°C", gridcolor=charts.GRID),
    xaxis=dict(gridcolor=charts.GRID)))
fig.for_each_trace(lambda t: t.update(line=dict(width=2)))
st.plotly_chart(fig, use_container_width=True)

col_a, col_b = st.columns(2)
with col_a:
    st.subheader("Rain vs Dry Pit Stops")
    rd = wx.rainy_vs_dry_pit_stops(YEAR)
    if not rd.empty:
        fig = px.bar(rd, x="condition", y="avg_pit_duration", color="condition",
                     color_discrete_map={"RAIN": "#00A8E8", "DRY": "#F5C400"},
                     title="Avg pit duration by condition",
                     text=rd["avg_pit_duration"].map(lambda v: f"{v:.2f}s"))
        fig.update_layout(**charts.base_layout(
            title=dict(text="Pit Stops — Rain vs Dry", font=dict(size=14)),
            height=320, showlegend=False, yaxis=dict(gridcolor=charts.GRID),
            xaxis=dict(gridcolor=charts.GRID)))
        st.plotly_chart(fig, use_container_width=True)
        show_table(rd.rename(columns={
            "condition": "Condition", "stops": "Stops",
            "avg_pit_duration": "Avg Pit (s)", "fastest_stop": "Fastest (s)"}),
            height=160)
    else:
        st.info("Insufficient data.")

with col_b:
    st.subheader("Track Temperature Bands")
    bands = wx.track_temp_bands(YEAR)
    if not bands.empty:
        order = ["<25C", "25-35C", "35-45C", "45C+"]
        bands["temp_band"] = pd.Categorical(bands["temp_band"], categories=order,
                                            ordered=True)
        bands = bands.sort_values("temp_band")
        fig = px.bar(bands, x="temp_band", y="avg_pit_duration", color="temp_band",
                     color_discrete_sequence=["#00A8E8", "#F5C400", "#E10600", "#B14AED"],
                     title="Avg pit duration by track-temp band")
        fig.update_layout(**charts.base_layout(
            title=dict(text="Pit Duration by Temperature Band", font=dict(size=14)),
            height=320, showlegend=False, yaxis=dict(gridcolor=charts.GRID),
            xaxis=dict(gridcolor=charts.GRID, title="Avg Track Temp")))
        st.plotly_chart(fig, use_container_width=True)

st.subheader("Weather vs Pit-Stop Correlation")
corr = wx.weather_pit_correlation(YEAR)
if not corr.empty:
    c = corr[corr["avg_track_temp"].notna() & corr["avg_pit_duration"].notna()]
    if len(c) >= 3:
        pearson = c["avg_track_temp"].corr(c["avg_pit_duration"])
        st.caption(f"Pearson correlation (avg track temp vs avg pit duration): "
                   f"**{pearson:.3f}** across {len(c)} races. Descriptive only — "
                   "correlation does not imply causation.")
        fig = px.scatter(c, x="avg_track_temp", y="avg_pit_duration",
                         size="pit_stops", color="had_rain",
                         color_discrete_map={0: "#F5C400", 1: "#00A8E8"},
                         hover_name="meeting_name",
                         title="Avg track temp vs avg pit duration")
        fig.update_layout(**charts.base_layout(
            title=dict(text="Weather–Pit Correlation", font=dict(size=14)),
            height=420, xaxis=dict(title="Avg Track Temp (°C)", gridcolor=charts.GRID),
            yaxis=dict(title="Avg Pit Duration (s)", gridcolor=charts.GRID)))
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Not enough overlapping weather/pit data for correlation.")

st.subheader("Per-Race Weather Detail")
wshow = wdf[["meeting_name", "circuit", "race_date", "avg_air_temp",
             "avg_track_temp", "max_track_temp", "avg_humidity", "avg_rainfall",
             "had_rain"]].rename(columns={
    "meeting_name": "Grand Prix", "circuit": "Circuit", "race_date": "Date",
    "avg_air_temp": "Avg Air °C", "avg_track_temp": "Avg Track °C",
    "max_track_temp": "Max Track °C", "avg_humidity": "Humidity %",
    "avg_rainfall": "Avg Rainfall", "had_rain": "Rain"})
wshow["Rain"] = wshow["Rain"].map({0: "No", 1: "Yes"})
show_table(wshow, height=400)
