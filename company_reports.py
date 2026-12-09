"""Section 5: Company Intelligence Reports (Rich Core View — Stage 2A Real Financial Data)."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from nexus.components import (
    build_company_historical_chart,
    format_currency_m,
    format_int,
    format_pct,
    render_hypothetical_banner,
    render_kpi_row,
    render_progressive_disclosure,
    render_section_header,
)
from nexus.config import SECTION_BY_SLUG
from nexus.data import is_real_universe_df, load_annual_statements
from nexus.data.schema import COLUMN_LABELS, FINANCIAL_STATEMENT_COLUMNS
from nexus.engines import (
    BuyEconomicValueEngine,
    SellFinancialForensicsEngine,
    evaluate_all_engines_for_company,
)


def render_company_reports(filtered_df: pd.DataFrame, full_df: pd.DataFrame) -> None:
    """Render the single-issuer Company Intelligence Report with 7-part explainability."""
    spec = SECTION_BY_SLUG["company_intelligence_reports"]
    is_real = is_real_universe_df(full_df)
    retrieval_date = (
        str(full_df["retrieval_date"].iloc[0])
        if is_real and not full_df.empty and "retrieval_date" in full_df.columns
        else ""
    )

    render_section_header(spec, len(filtered_df), len(full_df), is_real_dataset=is_real)
    render_hypothetical_banner(
        "Company Intelligence Reports display real multi-year annual statements, historical price returns, "
        "industry peer context, and transparent NaN auditing across all 10 dormant Stage 2B engine slots."
        if is_real
        else "Company Intelligence Reports demonstrate NEXUS's seven-part explainability contract, "
        "industry peer context, historical trend gaps, and transparent NaN auditing on hypothetical issuers.",
        is_real_dataset=is_real,
        retrieval_date=retrieval_date,
    )

    if filtered_df.empty:
        st.warning("No companies match the active filters. Adjust sidebar filters to inspect a company dossier.")
        return

    label_map = {
        row["ticker"]: f"{row['ticker']} — {row['company_name']} ({row['sector']})"
        for _, row in filtered_df.iterrows()
    }
    selected_ticker = st.selectbox(
        "Select a company to inspect",
        options=list(label_map.keys()),
        format_func=lambda t: label_map[t],
        key="company_report_ticker",
    )

    row = filtered_df[filtered_df["ticker"] == selected_ticker].iloc[0]
    peers = full_df[full_df["industry"] == row["industry"]]

    fin_present = [c for c in FINANCIAL_STATEMENT_COLUMNS if pd.notna(row[c])]
    fin_missing = [c for c in FINANCIAL_STATEMENT_COLUMNS if pd.isna(row[c])]
    comp_pct = len(fin_present) / len(FINANCIAL_STATEMENT_COLUMNS) * 100.0

    if is_real:
        price_val = row.get("share_price")
        price_str = f"${float(price_val):,.2f}" if pd.notna(price_val) else "Missing (NaN)"
        ret_1y = row.get("return_1y_pct")
        rep_date = row.get("latest_reporting_date") or row.get("fiscal_year_end") or "N/A"
        render_kpi_row(
            [
                ("Share Price / 1Y Return", price_str, f"1Y Return: {format_pct(ret_1y)} ({row.get('price_as_of_date', 'N/A')})"),
                ("Market Cap", format_currency_m(row["market_cap_m"]), f"{row['market_cap_tier']} · {row['exchange']}"),
                ("Revenue (Latest FY)", format_currency_m(row["revenue_ttm_m"]), f"Reporting Date: {rep_date} ({row['reporting_currency']})"),
                ("Data Completeness", f"{comp_pct:.1f}%", f"{len(fin_missing)} of {len(FINANCIAL_STATEMENT_COLUMNS)} fields missing (NaN)"),
            ]
        )
    else:
        conviction_display = (
            str(row["demo_hypothetical_conviction"])
            if pd.notna(row["demo_hypothetical_conviction"])
            else "Missing (NaN)"
        )
        render_kpi_row(
            [
                ("Hypothetical Stance", str(row["demo_hypothetical_stance"]), f"Demo Conviction: {conviction_display}"),
                ("Market Cap (Hyp.)", format_currency_m(row["market_cap_m"]), f"{row['market_cap_tier']} · {row['exchange']}"),
                ("Revenue TTM (Hyp.)", format_currency_m(row["revenue_ttm_m"]), f"FY End: {row['fiscal_year_end']} ({row['reporting_currency']})"),
                ("Data Completeness", f"{comp_pct:.1f}%", f"{len(fin_missing)} of {len(FINANCIAL_STATEMENT_COLUMNS)} fields missing (NaN)"),
            ]
        )

    st.markdown("<div class='nexus-divider'></div>", unsafe_allow_html=True)

    # Peer medians computed strictly on non-null peers (zero imputation)
    peer_rev_med = peers["revenue_ttm_m"].median(skipna=True)
    peer_ebit_med = peers["ebit_m"].median(skipna=True)
    peer_ocf_med = peers["operating_cash_flow_m"].median(skipna=True)
    peer_ebit_n = int(peers["ebit_m"].notna().sum())

    missing_labels = (
        ", ".join(COLUMN_LABELS.get(c, c) for c in fin_missing)
        if fin_missing
        else "None (100% raw financial field coverage)"
    )

    evidence = [
        f"**Raw Financial Snapshot:** Market Cap {format_currency_m(row['market_cap_m'])}, EV {format_currency_m(row['enterprise_value_m'])}, EBIT {format_currency_m(row['ebit_m'])}, Operating Cash Flow {format_currency_m(row['operating_cash_flow_m'])}, Free Cash Flow {format_currency_m(row['free_cash_flow_m'])}.",
        f"**Industry Peer Comparison ({row['industry']}, n={len(peers)} peers):** Industry median Revenue {format_currency_m(peer_rev_med)}, median EBIT {format_currency_m(peer_ebit_med)} (computed across {peer_ebit_n} non-null peers), median OCF {format_currency_m(peer_ocf_med)}.",
        f"**Analyst Coverage:** {format_int(row['analyst_coverage_count'])} covering analysts.",
    ]
    if is_real:
        evidence.append(
            f"**Historical Price Returns:** 1M {format_pct(row.get('return_1m_pct'))} · "
            f"3M {format_pct(row.get('return_3m_pct'))} · 6M {format_pct(row.get('return_6m_pct'))} · "
            f"1Y {format_pct(row.get('return_1y_pct'))} · 3Y {format_pct(row.get('return_3y_pct'))} · "
            f"5Y {format_pct(row.get('return_5y_pct'))}."
        )

    render_progressive_disclosure(
        conclusion_title=f"{row['ticker']} — {row['demo_hypothetical_theme']}",
        conclusion_body=str(row["demo_hypothetical_summary"]),
        evidence_bullets=evidence,
        math_specification=(
            "In Stage 2B, this section will decompose the issuer's live indication into exact "
            "formula-level contributions from Quantitative Value (Gray & Carlisle) and all 10 "
            "custom analytical engines. In Stage 2A, every engine returns `score=None` and audits "
            "required-input availability on real financial statements only."
        ),
        risks_note=str(row["demo_hypothetical_risk_note"]),
        completeness_note=f"Missing fields preserved verbatim as `NaN`: {missing_labels}.",
    )

    st.plotly_chart(build_company_historical_chart(row), use_container_width=True)

    tab_names = [
        "All 10 Custom Engine Slots (Stage 2B Ready)",
        "Raw Financial Statement Audit (NaN Preserved)",
        "Separate BUY vs. SELL Architecture Audit",
    ]
    if is_real:
        tab_names.insert(1, "Multi-Year Annual Statements (Up to 5Y)")

    tabs = st.tabs(tab_names)
    tab_idx = 0

    with tabs[tab_idx]:
        evals = evaluate_all_engines_for_company(row)
        engine_rows = [
            {
                "Engine": ev.engine_name,
                "Status": ev.status,
                "Score": "None (Stage 2B)" if ev.score is None else ev.score,
                "Required Input Coverage": f"{ev.completeness.required_coverage_pct:.1f}%",
                "Missing Required Inputs (NaN)": ", ".join(ev.completeness.required_missing) or "None",
                "Stage 2B Evaluable": "Yes" if ev.completeness.is_evaluable_when_stage2_enabled else "Incomplete Inputs",
            }
            for ev in evals
        ]
        st.dataframe(pd.DataFrame(engine_rows), use_container_width=True, hide_index=True)
    tab_idx += 1

    if is_real:
        with tabs[tab_idx]:
            ann_df = load_annual_statements()
            if ann_df.empty:
                st.info("Annual financial statements panel not found.")
            else:
                co_ann = ann_df[ann_df["ticker"] == selected_ticker].sort_values(
                    "fiscal_period_end", ascending=False
                )
                if co_ann.empty:
                    st.info("No annual statement rows recorded for this issuer.")
                else:
                    show_cols = [
                        c
                        for c in [
                            "fiscal_period_end",
                            "reporting_currency",
                            "total_revenue_m",
                            "gross_profit_m",
                            "ebit_m",
                            "net_income_m",
                            "operating_cash_flow_m",
                            "capex_m",
                            "free_cash_flow_m",
                            "total_assets_m",
                            "cash_and_equivalents_m",
                            "total_debt_m",
                            "shareholders_equity_m",
                        ]
                        if c in co_ann.columns
                    ]
                    st.dataframe(co_ann[show_cols], use_container_width=True, hide_index=True)
        tab_idx += 1

    with tabs[tab_idx]:
        value_col_label = "Reported Value" if is_real else "Hypothetical Value"
        fin_rows = [
            {
                "Financial Field": COLUMN_LABELS.get(col, col),
                "Raw Column": col,
                value_col_label: (
                    format_int(row[col])
                    if col == "analyst_coverage_count"
                    else format_currency_m(row[col])
                ),
                "Status": "Present" if pd.notna(row[col]) else "Missing (NaN Preserved)",
            }
            for col in FINANCIAL_STATEMENT_COLUMNS
        ]
        st.dataframe(pd.DataFrame(fin_rows), use_container_width=True, hide_index=True)
    tab_idx += 1

    with tabs[tab_idx]:
        buy_audit = BuyEconomicValueEngine().evaluate_company(row)
        sell_audit = SellFinancialForensicsEngine().evaluate_company(row)
        col_b, col_s = st.columns(2)
        with col_b:
            st.markdown("#### BUY — Economic Value Discovery")
            st.caption(f"Architecture: `{buy_audit.architecture_type}`")
            st.write(f"- Status: `{buy_audit.status}`")
            st.write(f"- Composite Score: `{buy_audit.composite_buy_score}`")
            st.write(f"- Required Input Readiness: `{buy_audit.readiness_pct:.1f}%`")
            st.write(f"- Value Trap Gate Required: `{buy_audit.value_trap_gate_required}`")
        with col_s:
            st.markdown("#### SELL — Financial Forensics")
            st.caption(f"Architecture: `{sell_audit.architecture_type}`")
            st.write(f"- Status: `{sell_audit.status}`")
            st.write(f"- Forensic Risk Score: `{sell_audit.composite_forensic_risk_score}`")
            st.write(f"- Required Input Readiness: `{sell_audit.readiness_pct:.1f}%`")
            st.write(f"- Audit Domains: `{len(sell_audit.accounting_audit_domains)}`")
