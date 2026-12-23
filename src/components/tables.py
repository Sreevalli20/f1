"""Styled data table helpers."""
import pandas as pd
import streamlit as st


def show_table(df: pd.DataFrame, height: int | None = 400,
               column_config: dict | None = None,
               hide_index: bool = True) -> None:
    if df is None or df.empty:
        st.info("No records available for this selection.")
        return
    st.dataframe(
        df,
        height=height,
        hide_index=hide_index,
        column_config=column_config or {},
        use_container_width=True,
    )
