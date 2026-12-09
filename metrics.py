"""Institutional KPI cards and NaN-preserving number formatters."""

from __future__ import annotations

from typing import Any, Sequence, Tuple

import pandas as pd
import streamlit as st


def format_currency_m(value: Any) -> str:
    """Format a dollar-millions value while explicitly labelling NaN."""
    if pd.isna(value):
        return "Missing (NaN)"
    num = float(value)
    sign = "-" if num < 0 else ""
    abs_num = abs(num)
    if abs_num >= 1_000.0:
        return f"{sign}${abs_num / 1_000.0:,.2f}B"
    return f"{sign}${abs_num:,.1f}M"


def format_pct(value: Any, decimals: int = 1) -> str:
    """Format a percentage value while explicitly labelling NaN."""
    if pd.isna(value):
        return "Missing (NaN)"
    return f"{float(value):.{decimals}f}%"


def format_int(value: Any) -> str:
    """Format an integer count while explicitly labelling NaN."""
    if pd.isna(value):
        return "Missing (NaN)"
    return f"{int(round(float(value))):,}"


def render_kpi_row(items: Sequence[Tuple[str, str, str]]) -> None:
    """Render a horizontal row of institutional KPI cards: (label, value, caption)."""
    cols = st.columns(len(items))
    for col, (label, value, caption) in zip(cols, items):
        with col:
            st.markdown(
                f"""
                <div class="nexus-kpi-card">
                    <div class="nexus-kpi-label">{label}</div>
                    <div class="nexus-kpi-value">{value}</div>
                    <div class="nexus-kpi-caption">{caption}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
