"""Progressive disclosure component: Conclusion -> Evidence -> Mathematical Specification."""

from __future__ import annotations

from typing import Sequence

import streamlit as st


def render_progressive_disclosure(
    conclusion_title: str,
    conclusion_body: str,
    evidence_bullets: Sequence[str],
    math_specification: str,
    risks_note: str = "",
    completeness_note: str = "",
) -> None:
    """Render NEXUS's three-level institutional progressive disclosure pattern."""
    st.markdown(
        f"""
        <div class="nexus-conclusion-card">
            <div class="nexus-tier-tag">Tier 1 · Executive Summary (Stage 2B Formulas Dormant)</div>
            <div style="font-size:1.05rem;font-weight:600;margin-bottom:0.4rem;">{conclusion_title}</div>
            <div style="font-size:0.93rem;color:#C5D3E8;line-height:1.55;">{conclusion_body}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.expander("Tier 2 · Supporting Financial Evidence & Limitations", expanded=True):
        for item in evidence_bullets:
            st.markdown(f"- {item}")
        if risks_note:
            st.markdown(f"**Invalidation Risks:** {risks_note}")
        if completeness_note:
            st.markdown(f"**Data Completeness & Limitations:** {completeness_note}")

    with st.expander("Tier 3 · Mathematical Specification & Stage 2 Formula Slot", expanded=False):
        st.markdown(math_specification)
