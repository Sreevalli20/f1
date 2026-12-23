"""Premium KPI card renderer."""
import streamlit as st


def kpi_card(label: str, value: str, delta: str | None = None,
             accent: bool = False) -> None:
    colour = "#E10600" if accent else "#F5F7FA"
    delta_html = (f'<div style="font-size:11px;color:#9AA7B8;margin-top:2px;">{delta}</div>'
                  if delta else "")
    st.markdown(
        f"""<div style="background:#151E2C;border:1px solid #283244;border-radius:8px;
        padding:14px 16px;height:100%;">
        <div style="font-size:11px;letter-spacing:1px;color:#9AA7B8;text-transform:uppercase;">{label}</div>
        <div style="font-size:26px;font-weight:800;color:{colour};line-height:1.2;margin-top:4px;">{value}</div>
        {delta_html}
        </div>""",
        unsafe_allow_html=True,
    )


def kpi_row(cards: list[tuple[str, str, str | None]]) -> None:
    """cards: list of (label, value, delta)."""
    cols = st.columns(len(cards))
    for col, (label, value, delta) in zip(cols, cards):
        with col:
            kpi_card(label, value, delta)
