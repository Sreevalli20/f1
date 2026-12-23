"""F1 Pit Wall Explorer — entry point."""
import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.database.connection import database_exists  # noqa: E402

st.set_page_config(
    page_title="F1 Pit Wall Explorer",
    page_icon="🏁",
    layout="wide",
    initial_sidebar_state="expanded",
)

CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
    .stApp { background-color: #080B12; }
    section[data-testid="stSidebar"] {
        background-color: #101622;
        border-right: 1px solid #283244;
    }
    [data-testid="stMetric"] {
        background-color: #151E2C;
        border: 1px solid #283244;
        border-radius: 8px;
        padding: 10px 14px;
    }
    .stDataFrame { border: 1px solid #283244; border-radius: 8px; }
    div[data-testid="stStatusWidget"] { border-radius: 6px; }
    ::-webkit-scrollbar { width: 10px; height: 10px; }
    ::-webkit-scrollbar-track { background: #101622; }
    ::-webkit-scrollbar-thumb { background: #283244; border-radius: 5px; }
    ::-webkit-scrollbar-thumb:hover { background: #E10600; }
    h1, h2, h3 { color: #F5F7FA; }
    .block-container { padding-top: 1.6rem; }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

# Sidebar branding
with st.sidebar:
    st.markdown(
        """<div style="padding:6px 4px 14px 4px;">
        <div style="font-size:20px;font-weight:800;color:#E10600;letter-spacing:1px;">F1 PIT WALL</div>
        <div style="font-size:11px;color:#9AA7B8;letter-spacing:2.5px;">EXPLORER · 2025 SEASON</div>
        <div style="height:2px;background:#283244;margin-top:10px;"></div>
        </div>""",
        unsafe_allow_html=True,
    )

if not database_exists():
    st.error(
        "**Database not found.** The analytics database has not been built yet.\n\n"
        "Run the ETL pipeline locally:\n\n"
        "```\npython -m src.etl.run_pipeline --year 2025\n```\n\n"
        "This downloads public historical data from `api.openf1.org` (no API key "
        "required) into `database/f1_analytics.db`."
    )
    st.stop()
