"""Section 2: BUY — Economic Value Discovery (Rich Core View)."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from nexus.components import (
    build_engine_readiness_chart,
    format_currency_m,
    format_int,
    render_hypothetical_banner,
    render_kpi_row,
    render_progressive_disclosure,
    render_section_header,
)
from nexus.config import SECTION_BY_SLUG
from nexus.data import compute_row_completeness, is_real_universe_df
from nexus.engines import BuyEconomicValueEngine


def render_buy_discovery(filtered_df: pd.DataFrame, full_df: pd.DataFrame) -> None:
    """Render the structurally independent BUY — Economic Value Discovery view."""
    spec = SECTION_BY_SLUG["buy_economic_value_discovery"]
    is_real = is_real_universe_df(full_df)
    retrieval_date = (
        str(full_df["retrieval_date"].iloc[0])
        if is_real and not full_df.empty and "retrieval_date" in full_df.columns
        else ""
    )

    render_section_header(spec, len(filtered_df), len(full_df), is_real_dataset=is_real)
    render_hypothetical_banner(
        "BUY — Economic Value Discovery uses a dedicated long-side architecture independent of SELL forensics. "
        "Custom BUY scoring formulas remain dormant until Stage 2B."
        if is_real
        else "BUY — Economic Value Discovery uses a dedicated long-side architecture independent of SELL forensics. "
        "All candidates shown are hypothetical Stage 1 placeholders.",
        is_real_dataset=is_real,
        retrieval_date=retrieval_date,
    )

    buy_engine = BuyEconomicValueEngine()
    readiness_rows = buy_engine.universe_readiness_table(filtered_df)
    avg_readiness = (
        sum(float(r["readiness_pct"]) for r in readiness_rows) / len(readiness_rows)
        if readiness_rows
        else 0.0
    )

    if is_real:
        buy_pool = filtered_df.sort_values("market_cap_m", ascending=False).copy()
        full_ready = int(
            filtered_df[["enterprise_value_m", "ebit_m", "free_cash_flow_m", "total_assets_m"]]
            .notna()
            .all(axis=1)
            .sum()
        )
        render_kpi_row(
            [
                ("Screened BUY Universe", f"{len(buy_pool):,}", "Real US-listed operating companies"),
                ("Core EV/EBIT/FCF Ready", f"{full_ready:,}", "Non-null core valuation inputs"),
                ("BUY Engine Readiness", f"{avg_readiness:.1f}%", "Avg Stage 2B required-input coverage"),
                ("BUY Architecture", "4 Custom Engines", "Independent of SELL forensic scoring"),
            ]
        )
    else:
        buy_pool = filtered_df[filtered_df["demo_hypothetical_stance"] == "BUY_DEMO"].copy()
        high_conv = int((buy_pool["demo_hypothetical_conviction"] == "High").sum()) if not buy_pool.empty else 0
        render_kpi_row(
            [
                ("BUY Demo Candidates", f"{len(buy_pool):,}", "Filtered hypothetical long-side placeholders"),
                ("High-Conviction Demo", f"{high_conv:,}", "Illustrative Stage 1 tier"),
                ("BUY Engine Readiness", f"{avg_readiness:.1f}%", "Avg Stage 2 required-input coverage"),
                ("BUY Architecture", "4 Custom Engines", "Independent of SELL forensic scoring"),
            ]
        )

    st.markdown("<div class='nexus-divider'></div>", unsafe_allow_html=True)

    render_progressive_disclosure(
        conclusion_title="Long-Side Economic Value Architecture (Stage 2A Real Data Ready)",
        conclusion_body=(
            "NEXUS isolates BUY-side discovery on an independent analytical pipeline combining "
            "Quantitative Value (Gray & Carlisle) principles with four dedicated long-side custom "
            "engines, gated by Value Trap Detection. It never reuses or inverts SELL forensic formulas."
        ),
        evidence_bullets=[
            f"**Constituent BUY Engines:** {', '.join(buy_engine.engine_names)}.",
            f"**Active Filtered Universe:** {len(buy_pool):,} issuers available for Stage 2B BUY-side evaluation.",
            "**Value Trap Clearance Gate:** Every Stage 2B BUY candidate must explicitly pass Value Trap Detection before entering Investment Conclusions.",
        ],
        math_specification=(
            "All four BUY-side engines (`EconomicValueDiscoveryIndexEngine`, "
            "`BusinessEconomicQualityEngine`, `FundamentalAccelerationIndexEngine`, and "
            "`MarketNeglectIndexEngine`) return `score=None` and `status='AWAITING_STAGE_2_FORMULA'`. "
            "Zero formulas or weights are invented in Stage 2A."
        ),
        risks_note="Optically inexpensive businesses can conceal structural decline; Stage 2B Value Trap clearance is mandatory.",
    )

    st.plotly_chart(
        build_engine_readiness_chart(
            readiness_rows,
            title="BUY-Side Constituent Engine Input Readiness (Filtered Universe)",
        ),
        use_container_width=True,
    )

    st.markdown(
        "### Real Operating Universe — BUY-Side Raw Inputs (Formulas Pending Stage 2B)"
        if is_real
        else "### Hypothetical BUY Candidate Ledger (Filtered)"
    )
    if buy_pool.empty:
        st.info("No companies match the active sidebar filters.")
        return

    buy_pool["completeness_pct"] = compute_row_completeness(buy_pool).round(1)
    if is_real:
        cols = [
            "ticker",
            "company_name",
            "sector",
            "industry",
            "enterprise_value_m",
            "ebit_m",
            "free_cash_flow_m",
            "analyst_coverage_count",
            "return_1y_pct",
            "completeness_pct",
        ]
        cols = [c for c in cols if c in buy_pool.columns]
        table_df = buy_pool[cols].head(50).rename(
            columns={
                "ticker": "Ticker",
                "company_name": "Company",
                "sector": "Sector",
                "industry": "Industry",
                "enterprise_value_m": "EV ($M)",
                "ebit_m": "EBIT ($M)",
                "free_cash_flow_m": "FCF ($M)",
                "analyst_coverage_count": "Analysts",
                "return_1y_pct": "1Y Return (%)",
                "completeness_pct": "Completeness (%)",
            }
        )
    else:
        table_df = buy_pool[
            [
                "ticker",
                "company_name",
                "sector",
                "industry",
                "demo_hypothetical_conviction",
                "demo_hypothetical_theme",
                "enterprise_value_m",
                "ebit_m",
                "free_cash_flow_m",
                "analyst_coverage_count",
                "completeness_pct",
            ]
        ].rename(
            columns={
                "ticker": "Ticker",
                "company_name": "Company (Hypothetical)",
                "sector": "Sector",
                "industry": "Industry",
                "demo_hypothetical_conviction": "Demo Conviction",
                "demo_hypothetical_theme": "Illustrative BUY Theme",
                "enterprise_value_m": "EV ($M)",
                "ebit_m": "EBIT ($M)",
                "free_cash_flow_m": "FCF ($M)",
                "analyst_coverage_count": "Analysts",
                "completeness_pct": "Completeness (%)",
            }
        )
    st.dataframe(table_df, use_container_width=True, hide_index=True)

    st.markdown("### Quick BUY Engine Contract Inspection")
    options = buy_pool["ticker"].tolist()
    chosen_ticker = st.selectbox(
        "Inspect Stage 2B BUY engine contract for an issuer",
        options=options,
        key="buy_inspect_ticker",
    )
    row = buy_pool[buy_pool["ticker"] == chosen_ticker].iloc[0]
    audit = buy_engine.evaluate_company(row)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Enterprise Value", format_currency_m(row["enterprise_value_m"]))
    c2.metric("EBIT (Latest FY)", format_currency_m(row["ebit_m"]))
    c3.metric("Free Cash Flow", format_currency_m(row["free_cash_flow_m"]))
    c4.metric("Analyst Coverage", format_int(row["analyst_coverage_count"]))

    st.caption(
        f"BUY Engine Contract Audit for {audit.ticker}: status=`{audit.status}`, "
        f"composite_buy_score=`{audit.composite_buy_score}`, avg required-input readiness=`{audit.readiness_pct:.1f}%`."
    )
