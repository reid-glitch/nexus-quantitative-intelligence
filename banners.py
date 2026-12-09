"""Data provenance banners and institutional section headers (Stage 2A real & Stage 1 hypothetical)."""

from __future__ import annotations

import streamlit as st

from nexus.config import SectionSpec


def render_hypothetical_banner(
    context_note: str = "",
    is_real_dataset: bool = True,
    retrieval_date: str = "",
) -> None:
    """Display an unambiguous data provenance notice on every data view."""
    extra = f" {context_note}" if context_note else ""
    if is_real_dataset:
        ret_str = f" (retrieved <code>{retrieval_date}</code>)" if retrieval_date else ""
        st.markdown(
            f"""
            <div class="nexus-hyp-banner">
                <strong>STAGE 2A REAL FINANCIAL DATA</strong> — Local CSV universe of US-listed
                operating companies sourced from Yahoo Finance (<code>yfinance</code>) and official
                SEC EDGAR XBRL 10-K/20-F filings{ret_str}.
                BRP Inc. (<code>DOOO</code>, <code>DOO</code>, <code>DOO.TO</code>), banks,
                insurance, REITs, ETFs, funds, and duplicate listings are excluded.
                Missing financial values are preserved verbatim as <code>NaN</code>, and zero
                custom financial scoring formulas are active until Stage 2B.{extra}
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f"""
            <div class="nexus-hyp-banner">
                <strong>HYPOTHETICAL STAGE 1 DEMONSTRATION</strong> — All company records
                (<code>NX0001–NX1000</code>) and demonstration stances are explicitly fictional.
                Missing financial values are preserved verbatim as <code>NaN</code>, and zero
                unverified financial formulas or model coefficients are active.{extra}
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_section_header(
    spec: SectionSpec,
    filtered_count: int,
    total_count: int,
    is_real_dataset: bool = True,
) -> None:
    """Render clean institutional section heading with active universe scope."""
    if is_real_dataset:
        mode_label = (
            "Stage 2A Core View"
            if spec.stage1_mode == "rich_core"
            else "Stage 2A Architectural Scaffold"
        )
        issuer_noun = "real operating issuers"
    else:
        mode_label = (
            "Stage 1 Core Demonstration"
            if spec.stage1_mode == "rich_core"
            else "Stage 1 Architectural Scaffold"
        )
        issuer_noun = "hypothetical issuers"

    st.markdown(
        f"""
        <div class="nexus-eyebrow">
            Section {spec.number:02d} · {spec.group} · {mode_label} ·
            Showing {filtered_count:,} of {total_count:,} {issuer_noun}
        </div>
        <h1 class="nexus-page-title">{spec.title}</h1>
        <p class="nexus-page-subtitle">{spec.summary}</p>
        """,
        unsafe_allow_html=True,
    )
