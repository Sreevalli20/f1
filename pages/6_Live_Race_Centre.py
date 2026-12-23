import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.analytics import season as seas
from src.analytics import strategy as strat
from src.components.header import render_header
from src.components.kpi_cards import kpi_card
from src.components.tables import show_table
from src.database import repository as repo
from src.utils.formatting import fmt_position, status_label

YEAR = 2025
render_header("Live Race Centre", "Race control interface — live telemetry requires OpenF1 authentication")

# ---- Live data authorization check ----
api_key = os.environ.get("OPENF1_API_KEY") or os.environ.get("OPENF1_AUTH_TOKEN")
if api_key:
    st.warning(
        "An OpenF1 credential was detected in the environment, but this deployment "
        "ships without a live-timing client. Live telemetry is **not** fetched — "
        "only verified historical database records are shown."
    )
else:
    st.markdown(
        """<div style="background:#151E2C;border:1px solid #E10600;border-left:4px solid #E10600;
        border-radius:8px;padding:16px 18px;margin-bottom:16px;">
        <div style="font-size:15px;font-weight:700;color:#E10600;letter-spacing:1px;">
        ⚠ LIVE TELEMETRY UNAVAILABLE</div>
        <div style="font-size:13px;color:#9AA7B8;margin-top:6px;line-height:1.5;">
        Real-time F1 timing data requires an authenticated OpenF1 plan. This application
        uses only the free historical endpoints, so no live positions, lap times,
        pit-stop feeds or safety-car events are displayed. The session calendar below
        is built from verified database records; nothing here is simulated.</div>
        </div>""",
        unsafe_allow_html=True,
    )

# ---- Session calendar with status ----
st.subheader("Session Calendar — 2025")
sessions = repo.raw(
    "SELECT s.session_key, s.session_type, s.session_name, "
    "m.meeting_name, m.location, s.circuit_short_name AS circuit, "
    "s.date_start, s.date_end, s.is_cancelled "
    "FROM sessions s JOIN meetings m ON m.meeting_key = s.meeting_key "
    "WHERE s.year = ? ORDER BY s.date_start", (YEAR,))

now = datetime.now(timezone.utc)

def classify(row):
    if row["is_cancelled"]:
        return "CANCELLED"
    try:
        start = pd.Timestamp(row["date_start"])
        end = pd.Timestamp(row["date_end"])
        if end.tzinfo is None:
            end = end.tz_localize("UTC")
        if start.tzinfo is None:
            start = start.tz_localize("UTC")
        if now > end:
            return "COMPLETED"
        if start <= now <= end:
            return "SCHEDULED WINDOW*"
        return "UPCOMING"
    except Exception:
        return "UNKNOWN"

sessions["status"] = sessions.apply(classify, axis=1)
sessions["date"] = sessions["date_start"].str[:10]
sessions["start_utc"] = sessions["date_start"].str[11:19]
sessions["end_utc"] = sessions["date_end"].str[11:19]

st.caption("* 'SCHEDULED WINDOW' means the clock falls inside the session's scheduled "
           "time range — it does NOT confirm the session is running, and no live "
           "timing is shown without authenticated data.")

show_table(sessions[["date", "start_utc", "end_utc", "session_type", "meeting_name",
                     "circuit", "location", "status"]].rename(columns={
    "date": "Date", "start_utc": "Start UTC", "end_utc": "End UTC",
    "session_type": "Type", "meeting_name": "Event", "circuit": "Circuit",
    "location": "Location", "status": "Status"}), height=460)

# ---- Latest verified result ----
st.subheader("Latest Verified Classification")
cal = seas.race_calendar(YEAR)
if not cal.empty:
    latest_sk = int(cal.iloc[-1]["session_key"])
    res = strat.race_results_detail(latest_sk)
    if not res.empty:
        st.caption(f"Most recent completed race in dataset: "
                   f"**{cal.iloc[-1]['meeting_name']}** ({cal.iloc[-1]['race_date']}) — "
                   f"data source: OpenF1 historical API, retrieved via local ETL.")
        res["status"] = res.apply(status_label, axis=1)
        res["pos"] = res["position"].map(fmt_position)
        show_table(res[["pos", "driver", "team_name", "number_of_laps",
                        "status", "points"]].rename(columns={
            "pos": "Pos", "driver": "Driver", "team_name": "Team",
            "number_of_laps": "Laps", "status": "Status", "points": "Pts"}),
            height=420)

st.caption("Data source: api.openf1.org (historical endpoints, no authentication). "
           "Live timing requires an authenticated OpenF1 subscription and is "
           "intentionally not implemented in this deployment.")
