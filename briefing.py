"""Section 1: Market Intelligence Briefing (Rich Core View — Stage 2A Real Financial Data)."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from nexus.components import (
    build_missingness_audit_chart,
    build_sector_coverage_chart,
    build_stance_breakdown_chart,
    format_currency_m,
    render_hypothetical_banner,
    render_kpi_row,
    render_progressive_disclosure,
    render_section_header,
)
from nexus.config import SECTION_BY_SLUG
from nexus.data import (
    compute_completeness_matrix,
    compute_row_completeness,
    is_real_universe_df,
    load_coverage_summary,
    load_excluded_companies,
    summarize_universe_integrity,
)
from nexus.engines import ALL_CUSTOM_ENGINES


def render_briefing(filtered_df: pd.DataFrame, full_df: pd.DataFrame) -> None:
    """Render the homepage Market Intelligence Briefing (evidence-first, no primary scatter plot)."""
    spec = SECTION_BY_SLUG["market_intelligence_briefing"]
    is_real = is_real_universe_df(full_df)
    retrieval_date = (
        str(full_df["retrieval_date"].iloc[0])
        if is_real and not full_df.empty and "retrieval_date" in full_df.columns
        else ""
    )
    render_section_header(spec, len(filtered_df), len(full_df), is_real_dataset=is_real)

    if is_real:
        render_hypothetical_banner(
            "This briefing displays the screened real US-listed operating company universe, "
            "coverage audit, and live filtering across locally stored CSV financial data.",
            is_real_dataset=True,
            retrieval_date=retrieval_date,
        )
    else:
        render_hypothetical_banner(
            "This briefing demonstrates NEXUS's executive-first layout and live filtering across fictional issuers.",
            is_real_dataset=False,
        )

    integrity = summarize_universe_integrity(filtered_df)
    coverage_summary = load_coverage_summary() if is_real else {}
    excluded_df = load_excluded_companies() if is_real else pd.DataFrame()

    if is_real:
        excluded_total = int(coverage_summary.get("excluded_companies_total", len(excluded_df)))
        annual_rows = int(coverage_summary.get("annual_statement_rows", 0))
        render_kpi_row(
            [
                (
                    "Eligible Universe",
                    f"{integrity.total_companies:,}",
                    f"of {len(full_df):,} real US-listed operating companies",
                ),
                (
                    "Excluded Records",
                    f"{excluded_total:,}",
                    "BRP Inc., banks, insurance, REITs, ETFs, duplicates & low coverage",
                ),
                (
                    "Annual Statements",
                    f"{annual_rows:,}",
                    "Up to 5 annual fiscal years stored locally",
                ),
                (
                    "Financial Completeness",
                    f"{integrity.overall_completeness_pct:.1f}%",
                    f"{integrity.missing_financial_cells:,} NaN cells preserved verbatim",
                ),
            ]
        )
    else:
        buy_count = int((filtered_df["demo_hypothetical_stance"] == "BUY_DEMO").sum())
        sell_count = int((filtered_df["demo_hypothetical_stance"] == "SELL_DEMO").sum())
        render_kpi_row(
            [
                (
                    "Filtered Universe",
                    f"{integrity.total_companies:,}",
                    f"of {len(full_df):,} hypothetical companies",
                ),
                (
                    "BUY Demo Candidates",
                    f"{buy_count:,}",
                    "Illustrative Stage 1 placeholder stance",
                ),
                (
                    "SELL Forensic Watch",
                    f"{sell_count:,}",
                    "Illustrative Stage 1 placeholder stance",
                ),
                (
                    "Financial Completeness",
                    f"{integrity.overall_completeness_pct:.1f}%",
                    f"{integrity.missing_financial_cells:,} NaN cells preserved verbatim",
                ),
            ]
        )

    st.markdown("<div class='nexus-divider'></div>", unsafe_allow_html=True)

    if filtered_df.empty:
        st.warning("No companies match the current sidebar filters. Relax one or more filters to view briefing results.")
        return

    top_sector = str(filtered_df["sector"].value_counts().index[0])
    top_sector_n = int(filtered_df["sector"].value_counts().iloc[0])

    if is_real:
        render_progressive_disclosure(
            conclusion_title="Executive Briefing Summary — Stage 2A Real Financial Universe",
            conclusion_body=(
                f"NEXUS currently holds {integrity.total_companies:,} filtered US-listed operating "
                f"companies across {integrity.sector_count} sectors (out of {len(full_df):,} total "
                f"screened eligible issuers). Original multi-year annual income statements, balance "
                f"sheets, cash flows, share prices, and historical returns are stored locally in CSV. "
                f"All {len(ALL_CUSTOM_ENGINES)} custom scoring engines remain intentionally dormant "
                f"until Stage 2B mathematical specifications are supplied."
            ),
            evidence_bullets=[
                f"**Largest Sector Representation:** {top_sector} ({top_sector_n:,} operating companies in active filter).",
                f"**Strict Missing-Value Discipline:** {integrity.companies_with_any_missing:,} of {integrity.total_companies:,} issuers contain at least one `NaN` financial disclosure; zero values are fabricated or zero-filled.",
                f"**Explicit Exclusions Enforced:** BRP Inc. (`DOOO`, `DOO`, `DOO.TO`), banks, insurance companies, REITs, ETFs, funds, and duplicate company listings are excluded and logged in `data/real/excluded_companies.csv`.",
            ],
            math_specification=(
                "Stage 2A delivers real financial statement inputs and data coverage auditing only. "
                "No custom financial scoring formulas or model coefficients are evaluated yet. "
                "All 10 custom engines under `nexus/engines/` return `score=None` and "
                "`status='AWAITING_STAGE_2_FORMULA'` until Stage 2B."
            ),
            risks_note=(
                "Yahoo Finance (`yfinance`) typically provides 4 full annual fiscal years plus an "
                "often-empty 5th year column; absent R&D, inventory, analyst coverage, or 5Y return "
                "observations are preserved as `NaN` rather than imputed."
            ),
            completeness_note=(
                f"{integrity.companies_with_full_coverage:,} issuers have 100% core financial field coverage; "
                f"{integrity.missing_financial_cells:,} of {integrity.total_financial_cells:,} cells are preserved as `NaN`."
            ),
        )
    else:
        buy_count = int((filtered_df["demo_hypothetical_stance"] == "BUY_DEMO").sum())
        sell_count = int((filtered_df["demo_hypothetical_stance"] == "SELL_DEMO").sum())
        insuff_count = int((filtered_df["demo_hypothetical_stance"] == "INSUFFICIENT_DATA").sum())
        render_progressive_disclosure(
            conclusion_title="Executive Briefing Summary — Active Hypothetical Universe Slice",
            conclusion_body=(
                f"Across {integrity.total_companies:,} filtered hypothetical issuers spanning "
                f"{integrity.sector_count} sectors and {integrity.region_count} regions, "
                f"{buy_count:,} carry illustrative BUY placeholders, {sell_count:,} carry SELL "
                f"forensic watch placeholders, and {insuff_count:,} are flagged for insufficient "
                f"financial coverage. All live scoring remains intentionally dormant until Stage 2 "
                f"formulas are supplied."
            ),
            evidence_bullets=[
                f"**Largest Sector Representation:** {top_sector} ({top_sector_n:,} hypothetical issuers in active filter).",
                f"**Strict Missing-Value Discipline:** {integrity.companies_with_any_missing:,} of {integrity.total_companies:,} issuers contain at least one `NaN` financial disclosure; zero values are imputed or filled.",
                f"**Architectural Separation Ready:** BUY Economic Value Discovery and SELL Financial Forensics run on independent modular contracts across {len(ALL_CUSTOM_ENGINES)} registered Stage 2 engines.",
            ],
            math_specification=(
                "Stage 1 computes **only** descriptive counts and non-null data completeness percentages. "
                "No Quantitative Value (Gray & Carlisle) formulas or custom engine coefficients are "
                "evaluated in Stage 1."
            ),
            risks_note=(
                "Demonstration stances in Stage 1 are synthetic placeholders designed solely to verify "
                "information hierarchy, filtering, and progressive disclosure — not investment signals."
            ),
            completeness_note=(
                f"{integrity.companies_with_full_coverage:,} issuers have 100% raw financial field coverage; "
                f"{integrity.missing_financial_cells:,} of {integrity.total_financial_cells:,} cells are preserved as `NaN`."
            ),
        )

    col_left, col_right = st.columns(2)
    with col_left:
        st.plotly_chart(build_stance_breakdown_chart(filtered_df), use_container_width=True)
    with col_right:
        st.plotly_chart(build_sector_coverage_chart(filtered_df), use_container_width=True)

    if is_real:
        st.markdown("### Real Operating Universe & Stage 2A Data Coverage Report")
        tab_univ, tab_audit, tab_excl = st.tabs(
            [
                f"Screened Universe Ledger ({len(filtered_df):,})",
                "Missing-Value & Data Coverage Report",
                f"Excluded Companies Audit ({len(excluded_df):,})",
            ]
        )

        with tab_univ:
            work = filtered_df.sort_values("market_cap_m", ascending=False).copy()
            work["completeness_pct"] = compute_row_completeness(work).round(1)
            cols_wanted = [
                "ticker",
                "company_name",
                "sector",
                "industry",
                "market_cap_m",
                "revenue_ttm_m",
                "ebit_m",
                "operating_cash_flow_m",
                "return_1y_pct",
                "latest_reporting_date",
                "reporting_currency",
                "completeness_pct",
            ]
            cols_present = [c for c in cols_wanted if c in work.columns]
            display = work[cols_present].head(50).rename(
                columns={
                    "ticker": "Ticker",
                    "company_name": "Company",
                    "sector": "Sector",
                    "industry": "Industry",
                    "market_cap_m": "Market Cap ($M)",
                    "revenue_ttm_m": "Revenue ($M)",
                    "ebit_m": "EBIT ($M)",
                    "operating_cash_flow_m": "OCF ($M)",
                    "return_1y_pct": "1Y Return (%)",
                    "latest_reporting_date": "Reporting Date",
                    "reporting_currency": "Currency",
                    "completeness_pct": "Completeness (%)",
                }
            )
            st.dataframe(display, use_container_width=True, hide_index=True)

        with tab_audit:
            comp_matrix = compute_completeness_matrix(filtered_df)
            st.plotly_chart(build_missingness_audit_chart(comp_matrix), use_container_width=True)
            st.dataframe(
                comp_matrix.rename(
                    columns={
                        "column": "Raw Financial Field",
                        "present_count": "Present",
                        "missing_count": "Missing (NaN)",
                        "completeness_pct": "Completeness (%)",
                    }
                ),
                use_container_width=True,
                hide_index=True,
            )
            limitations = coverage_summary.get("data_access_limitations", [])
            if limitations:
                st.markdown("#### Documented Data Access Limitations")
                for lim in limitations:
                    st.markdown(f"- {lim}")
            st.caption(
                f"Median Market Cap in active slice (non-null): "
                f"{format_currency_m(filtered_df['market_cap_m'].median(skipna=True))} · "
                f"Retrieval Date: {retrieval_date or 'N/A'} · Source: YAHOO_FINANCE_YFINANCE."
            )

        with tab_excl:
            if excluded_df.empty:
                st.info("No exclusion log found.")
            else:
                reason_counts = (
                    excluded_df["exclusion_reason"]
                    .value_counts()
                    .rename_axis("Exclusion Reason")
                    .reset_index(name="Count")
                )
                st.dataframe(reason_counts, use_container_width=True, hide_index=True)
                st.markdown("#### Sample Excluded Records (Full Log Stored in `data/real/excluded_companies.csv`)")
                st.dataframe(excluded_df.head(50), use_container_width=True, hide_index=True)
    else:
        buy_count = int((filtered_df["demo_hypothetical_stance"] == "BUY_DEMO").sum())
        sell_count = int((filtered_df["demo_hypothetical_stance"] == "SELL_DEMO").sum())
        st.markdown("### Highlighted Hypothetical Research Queue (Filtered)")
        tab_buy, tab_sell, tab_audit = st.tabs(
            [
                f"BUY Demo Highlights ({buy_count:,})",
                f"SELL Forensic Highlights ({sell_count:,})",
                "Missing-Value Integrity Audit",
            ]
        )

        with tab_buy:
            buy_df = filtered_df[filtered_df["demo_hypothetical_stance"] == "BUY_DEMO"].copy()
            if buy_df.empty:
                st.info("No hypothetical BUY candidates in the current filter slice.")
            else:
                buy_df["completeness_pct"] = compute_row_completeness(buy_df).round(1)
                display = buy_df[
                    [
                        "ticker",
                        "company_name",
                        "sector",
                        "market_cap_tier",
                        "demo_hypothetical_conviction",
                        "demo_hypothetical_theme",
                        "market_cap_m",
                        "completeness_pct",
                    ]
                ].head(15)
                st.dataframe(display, use_container_width=True, hide_index=True)

        with tab_sell:
            sell_df = filtered_df[filtered_df["demo_hypothetical_stance"] == "SELL_DEMO"].copy()
            if sell_df.empty:
                st.info("No hypothetical SELL forensic watch issuers in the current filter slice.")
            else:
                sell_df["completeness_pct"] = compute_row_completeness(sell_df).round(1)
                display = sell_df[
                    [
                        "ticker",
                        "company_name",
                        "sector",
                        "market_cap_tier",
                        "demo_hypothetical_conviction",
                        "demo_hypothetical_theme",
                        "market_cap_m",
                        "completeness_pct",
                    ]
                ].head(15)
                st.dataframe(display, use_container_width=True, hide_index=True)

        with tab_audit:
            comp_matrix = compute_completeness_matrix(filtered_df)
            st.plotly_chart(build_missingness_audit_chart(comp_matrix), use_container_width=True)
