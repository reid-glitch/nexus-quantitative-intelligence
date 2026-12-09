"""Interactive universe filter controls affecting all analytical sections."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from nexus.data.loader import FilterState, is_real_universe_df


def render_universe_filters(df: pd.DataFrame) -> FilterState:
    """Render sidebar universe filters that genuinely filter all views and charts."""
    st.sidebar.markdown("### Universe Filters")
    st.sidebar.caption("Every filter dynamically updates all KPIs, tables, and charts.")

    is_real = is_real_universe_df(df)
    sectors_all = sorted(df["sector"].dropna().unique().tolist())
    regions_all = sorted(df["region"].dropna().unique().tolist())
    tiers_all = [
        "Large Cap ($10B+)",
        "Mid Cap ($2B–$10B)",
        "Small Cap ($300M–$2B)",
        "Micro Cap (<$300M)",
    ]

    search_query = st.sidebar.text_input(
        "Search ticker, company, or industry",
        value="",
        placeholder="e.g. AAPL, MSFT, or Semiconductors" if is_real else "e.g. NX0012 or Aerospace",
        key="nexus_filter_search",
    )

    selected_sectors = st.sidebar.multiselect(
        "Sector",
        options=sectors_all,
        default=[],
        key="nexus_filter_sectors",
    )

    selected_regions = st.sidebar.multiselect(
        "Region",
        options=regions_all,
        default=[],
        key="nexus_filter_regions",
    )

    selected_tiers = st.sidebar.multiselect(
        "Market Cap Tier",
        options=tiers_all,
        default=[],
        key="nexus_filter_tiers",
    )

    selected_stances: list[str] = []
    if not is_real:
        stances_all = ["BUY_DEMO", "SELL_DEMO", "WATCHLIST_DEMO", "INSUFFICIENT_DATA"]
        selected_stances = st.sidebar.multiselect(
            "Demo Stance (Hypothetical)",
            options=stances_all,
            default=[],
            key="nexus_filter_stances",
        )

    min_comp = st.sidebar.slider(
        "Minimum Financial Completeness (%)",
        min_value=0,
        max_value=100,
        value=0,
        step=5,
        key="nexus_filter_min_comp",
    )

    only_missing = st.sidebar.checkbox(
        "Only issuers with missing values (NaN)",
        value=False,
        key="nexus_filter_only_missing",
    )

    return FilterState(
        sectors=tuple(selected_sectors),
        regions=tuple(selected_regions),
        market_cap_tiers=tuple(selected_tiers),
        stances=tuple(selected_stances),
        min_completeness_pct=float(min_comp),
        search_query=search_query,
        only_with_missing_values=only_missing,
    )
