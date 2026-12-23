"""Branded application header."""
import streamlit as st

ACCENT = "#E10600"


def render_header(title: str, subtitle: str = "") -> None:
    st.markdown(
        f"""
        <div style="display:flex;align-items:baseline;gap:14px;margin-bottom:4px;">
            <div style="font-size:22px;font-weight:800;letter-spacing:0.5px;color:{ACCENT};">
                F1 PIT WALL</div>
            <div style="font-size:15px;font-weight:600;color:#9AA7B8;letter-spacing:2px;">
                EXPLORER</div>
        </div>
        <div style="font-size:26px;font-weight:700;color:#F5F7FA;margin-bottom:2px;">{title}</div>
        {f'<div style="font-size:13px;color:#9AA7B8;margin-bottom:14px;">{subtitle}</div>' if subtitle else ''}
        <div style="height:2px;background:linear-gradient(90deg,#E10600 0%,#283244 60%,transparent 100%);margin-bottom:18px;"></div>
        """,
        unsafe_allow_html=True,
    )


def render_status_banner(kind: str, message: str) -> None:
    """kind: 'info' | 'warn' | 'error'"""
    colours = {"info": "#283244", "warn": "#E10600", "error": "#E10600"}
    icons = {"info": "●", "warn": "▲", "error": "■"}
    st.markdown(
        f"""<div style="background:{colours[kind]};border-left:4px solid {ACCENT};
        padding:10px 14px;border-radius:4px;color:#F5F7FA;font-size:13px;margin-bottom:14px;">
        <b>{icons[kind]}</b> {message}</div>""",
        unsafe_allow_html=True)
