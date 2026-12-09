"""Reusable architectural scaffold renderer for structured sections."""

from __future__ import annotations

from typing import Sequence

import pandas as pd
import streamlit as st

from nexus.components.banners import render_hypothetical_banner, render_section_header
from nexus.components.charts import build_engine_readiness_chart
from nexus.components.disclosure import render_progressive_disclosure
from nexus.components.metrics import render_kpi_row
from nexus.config import SectionSpec
from nexus.data.loader import is_real_universe_df, summarize_universe_integrity
from nexus.engines.contracts import BaseAnalyticalEngine


def render_section_scaffold(
    spec: SectionSpec,
    filtered_df: pd.DataFrame,
    full_df: pd.DataFrame,
    linked_engines: Sequence[BaseAnalyticalEngine],
    executive_summary: str,
    planned_capabilities: Sequence[str],
    stage2_formula_note: str,
) -> None:
    """Render a structured institutional scaffold for Sections 4 and 6–13."""
    is_real = is_real_universe_df(full_df)
    retrieval_date = (
        str(full_df["retrieval_date"].iloc[0])
        if is_real and not full_df.empty and "retrieval_date" in full_df.columns
        else ""
    )
    noun = "real operating companies" if is_real else "hypothetical companies"

    render_section_header(spec, len(filtered_df), len(full_df), is_real_dataset=is_real)
    render_hypothetical_banner(
        f"Section {spec.number:02d} is an architectural scaffold wired to live universe filters and Stage 2B engine contracts.",
        is_real_dataset=is_real,
        retrieval_date=retrieval_date,
    )

    integrity = summarize_universe_integrity(filtered_df)
    readiness_rows = [e.universe_readiness_summary(filtered_df) for e in linked_engines]
    avg_readiness = (
        sum(float(r["readiness_pct"]) for r in readiness_rows) / len(readiness_rows)
        if readiness_rows
        else 0.0
    )

    render_kpi_row(
        [
            ("Filtered Universe", f"{len(filtered_df):,}", f"of {len(full_df):,} {noun}"),
            ("Linked Stage 2B Engines", f"{len(linked_engines)}", "Modular typed interfaces registered"),
            ("Avg Input Readiness", f"{avg_readiness:.1f}%", "Filtered companies with non-null required inputs"),
            ("Formula Status", "Stage 2B Pending", "Zero unverified formulas implemented"),
        ]
    )

    st.markdown("<div class='nexus-divider'></div>", unsafe_allow_html=True)

    render_progressive_disclosure(
        conclusion_title=f"Architectural Role: {spec.title}",
        conclusion_body=executive_summary,
        evidence_bullets=[
            f"**Active Filter Scope:** {len(filtered_df):,} {noun} across {integrity.sector_count} sectors ({integrity.overall_completeness_pct:.1f}% raw financial completeness).",
            *[f"**Planned Capability:** {cap}" for cap in planned_capabilities],
        ],
        math_specification=stage2_formula_note,
        completeness_note=(
            f"{integrity.missing_financial_cells:,} missing financial cells are preserved as NaN in the active slice."
        ),
    )

    if readiness_rows:
        st.markdown(f"### Linked Engine Input Readiness (Filtered {'Real' if is_real else 'Hypothetical'} Universe)")
        st.plotly_chart(
            build_engine_readiness_chart(
                readiness_rows,
                title=f"Stage 2B Input Readiness — {spec.title}",
            ),
            use_container_width=True,
        )

        spec_rows = [
            {
                "Engine": e.metadata.name,
                "Direction": e.metadata.direction,
                "Required Raw Inputs": ", ".join(e.metadata.required_inputs),
                "Theoretical Lineage": e.metadata.theoretical_lineage,
                "Formula Status": e.metadata.formula_status,
            }
            for e in linked_engines
        ]
        st.dataframe(pd.DataFrame(spec_rows), use_container_width=True, hide_index=True)
