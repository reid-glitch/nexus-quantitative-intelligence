"""Section 3: SELL — Financial Forensics (Rich Core View)."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from nexus.components import (
    build_engine_readiness_chart,
    format_currency_m,
    render_hypothetical_banner,
    render_kpi_row,
    render_progressive_disclosure,
    render_section_header,
)
from nexus.config import SECTION_BY_SLUG
from nexus.data import compute_row_completeness, is_real_universe_df
from nexus.engines import SellFinancialForensicsEngine


def render_sell_forensics(filtered_df: pd.DataFrame, full_df: pd.DataFrame) -> None:
    """Render the structurally independent SELL — Financial Forensics view."""
    spec = SECTION_BY_SLUG["sell_financial_forensics"]
    is_real = is_real_universe_df(full_df)
    retrieval_date = (
        str(full_df["retrieval_date"].iloc[0])
        if is_real and not full_df.empty and "retrieval_date" in full_df.columns
        else ""
    )

    render_section_header(spec, len(filtered_df), len(full_df), is_real_dataset=is_real)
    render_hypothetical_banner(
        "SELL — Financial Forensics uses a dedicated accounting-forensics and deterioration architecture, "
        "never a reversed BUY score. Custom forensic formulas remain dormant until Stage 2B."
        if is_real
        else "SELL — Financial Forensics uses a dedicated accounting-forensics and deterioration architecture, "
        "never a reversed BUY score. All issuers shown are hypothetical Stage 1 placeholders.",
        is_real_dataset=is_real,
        retrieval_date=retrieval_date,
    )

    sell_engine = SellFinancialForensicsEngine()
    readiness_rows = sell_engine.universe_readiness_table(filtered_df)
    avg_readiness = (
        sum(float(r["readiness_pct"]) for r in readiness_rows) / len(readiness_rows)
        if readiness_rows
        else 0.0
    )

    if is_real:
        sell_pool = filtered_df.sort_values("market_cap_m", ascending=False).copy()
        forensic_ready = int(
            filtered_df[["net_income_m", "operating_cash_flow_m", "total_assets_m", "accounts_receivable_m"]]
            .notna()
            .all(axis=1)
            .sum()
        )
        render_kpi_row(
            [
                ("Forensic Audit Universe", f"{len(sell_pool):,}", "Real US-listed operating companies"),
                ("Accrual Inputs Ready", f"{forensic_ready:,}", "Non-null NI, OCF, Assets & Receivables"),
                ("Forensic Input Readiness", f"{avg_readiness:.1f}%", "Avg Stage 2B required-input coverage"),
                ("SELL Architecture", "4 Forensic Engines", "Structurally separate from BUY scoring"),
            ]
        )
    else:
        sell_pool = filtered_df[filtered_df["demo_hypothetical_stance"] == "SELL_DEMO"].copy()
        high_alert = int((sell_pool["demo_hypothetical_conviction"] == "High").sum()) if not sell_pool.empty else 0
        render_kpi_row(
            [
                ("SELL Forensic Watch", f"{len(sell_pool):,}", "Filtered hypothetical short-side placeholders"),
                ("High-Priority Demo", f"{high_alert:,}", "Illustrative Stage 1 alert tier"),
                ("Forensic Input Readiness", f"{avg_readiness:.1f}%", "Avg Stage 2 required-input coverage"),
                ("SELL Architecture", "4 Forensic Engines", "Structurally separate from BUY scoring"),
            ]
        )

    st.markdown("<div class='nexus-divider'></div>", unsafe_allow_html=True)

    render_progressive_disclosure(
        conclusion_title="Short-Side Financial Forensics Architecture (Stage 2A Real Data Ready)",
        conclusion_body=(
            "NEXUS runs financial forensics on a dedicated short-side architecture focused on "
            "earnings illusion, profit-cash disconnection, multi-period operating deterioration, "
            "and balance-sheet survival stress — structurally independent from BUY valuation."
        ),
        evidence_bullets=[
            f"**Constituent Forensic Engines:** {', '.join(sell_engine.engine_names)}.",
            f"**Audit Domains:** {' · '.join(sell_engine.accounting_audit_domains)}.",
            f"**Active Forensic Universe:** {len(sell_pool):,} issuers available for Stage 2B forensic auditing.",
        ],
        math_specification=(
            "All four SELL-side forensic engines (`EarningsIllusionIndexEngine`, "
            "`ProfitCashDisconnectionEngine`, `FinancialDeteriorationVelocityEngine`, and "
            "`CorporateSurvivalEngine`) return `score=None` and `status='AWAITING_STAGE_2_FORMULA'`. "
            "Zero forensic thresholds or coefficients are invented in Stage 2A."
        ),
        risks_note="Working-capital timing or intentional inventory builds can temporarily resemble forensic red flags.",
    )

    st.plotly_chart(
        build_engine_readiness_chart(
            readiness_rows,
            title="SELL-Side Forensic Engine Input Readiness (Filtered Universe)",
        ),
        use_container_width=True,
    )

    st.markdown(
        "### Real Operating Universe — Forensic Raw Inputs (Formulas Pending Stage 2B)"
        if is_real
        else "### Hypothetical SELL Forensic Watch Ledger (Filtered)"
    )
    if sell_pool.empty:
        st.info("No companies match the active sidebar filters.")
        return

    sell_pool["completeness_pct"] = compute_row_completeness(sell_pool).round(1)
    if is_real:
        cols = [
            "ticker",
            "company_name",
            "sector",
            "industry",
            "net_income_m",
            "operating_cash_flow_m",
            "accounts_receivable_m",
            "inventory_m",
            "total_debt_m",
            "completeness_pct",
        ]
        cols = [c for c in cols if c in sell_pool.columns]
        table_df = sell_pool[cols].head(50).rename(
            columns={
                "ticker": "Ticker",
                "company_name": "Company",
                "sector": "Sector",
                "industry": "Industry",
                "net_income_m": "Net Income ($M)",
                "operating_cash_flow_m": "OCF ($M)",
                "accounts_receivable_m": "Receivables ($M)",
                "inventory_m": "Inventory ($M)",
                "total_debt_m": "Total Debt ($M)",
                "completeness_pct": "Completeness (%)",
            }
        )
    else:
        table_df = sell_pool[
            [
                "ticker",
                "company_name",
                "sector",
                "industry",
                "demo_hypothetical_conviction",
                "demo_hypothetical_theme",
                "net_income_m",
                "operating_cash_flow_m",
                "accounts_receivable_m",
                "total_debt_m",
                "completeness_pct",
            ]
        ].rename(
            columns={
                "ticker": "Ticker",
                "company_name": "Company (Hypothetical)",
                "sector": "Sector",
                "industry": "Industry",
                "demo_hypothetical_conviction": "Demo Priority",
                "demo_hypothetical_theme": "Illustrative Forensic Theme",
                "net_income_m": "Net Income ($M)",
                "operating_cash_flow_m": "OCF ($M)",
                "accounts_receivable_m": "Receivables ($M)",
                "total_debt_m": "Total Debt ($M)",
                "completeness_pct": "Completeness (%)",
            }
        )
    st.dataframe(table_df, use_container_width=True, hide_index=True)

    st.markdown("### Quick Forensic Engine Contract Inspection")
    options = sell_pool["ticker"].tolist()
    chosen_ticker = st.selectbox(
        "Inspect Stage 2B SELL forensic contract for an issuer",
        options=options,
        key="sell_inspect_ticker",
    )
    row = sell_pool[sell_pool["ticker"] == chosen_ticker].iloc[0]
    audit = sell_engine.evaluate_company(row)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Net Income", format_currency_m(row["net_income_m"]))
    c2.metric("Operating Cash Flow", format_currency_m(row["operating_cash_flow_m"]))
    c3.metric("Receivables", format_currency_m(row["accounts_receivable_m"]))
    c4.metric("Total Debt", format_currency_m(row["total_debt_m"]))

    st.caption(
        f"SELL Forensic Contract Audit for {audit.ticker}: status=`{audit.status}`, "
        f"composite_forensic_risk_score=`{audit.composite_forensic_risk_score}`, "
        f"avg required-input readiness=`{audit.readiness_pct:.1f}%`."
    )
