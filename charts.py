"""Institutional Plotly chart builders (restrained palette, zero homepage scatter plots)."""

from __future__ import annotations

from typing import Dict, List

import pandas as pd
import plotly.graph_objects as go

from nexus.config import PALETTE
from nexus.data.loader import compute_row_completeness, is_real_universe_df
from nexus.data.schema import COLUMN_LABELS
from nexus.theme import apply_institutional_layout


def build_stance_breakdown_chart(df: pd.DataFrame) -> go.Figure:
    """Horizontal bar breakdown of Market Cap Tiers (real Stage 2A) or Demo Stances (Stage 1)."""
    if is_real_universe_df(df):
        tier_order = [
            "Large Cap ($10B+)",
            "Mid Cap ($2B–$10B)",
            "Small Cap ($300M–$2B)",
            "Micro Cap (<$300M)",
        ]
        tier_colors = [
            PALETTE["accent_teal"],
            PALETTE["positive"],
            "#60A5FA",
            PALETTE["neutral"],
        ]
        counts = df["market_cap_tier"].value_counts()
        y_labels = tier_order[::-1]
        x_vals = [int(counts.get(k, 0)) for k in tier_order][::-1]
        bar_colors = tier_colors[::-1]

        fig = go.Figure(
            go.Bar(
                x=x_vals,
                y=y_labels,
                orientation="h",
                marker_color=bar_colors,
                text=[f"{v:,}" for v in x_vals],
                textposition="outside",
                textfont=dict(color=PALETTE["text_primary"], family="JetBrains Mono, monospace"),
            )
        )
        return apply_institutional_layout(
            fig,
            title="Real Operating Universe by Market Cap Tier",
            subtitle="Screened US-listed operating companies (scoring formulas dormant until Stage 2B)",
            height=330,
        )

    order = ["BUY_DEMO", "SELL_DEMO", "WATCHLIST_DEMO", "INSUFFICIENT_DATA"]
    labels = {
        "BUY_DEMO": "BUY Candidate (Hypothetical)",
        "SELL_DEMO": "SELL Forensic Watch (Hypothetical)",
        "WATCHLIST_DEMO": "Neutral / Watchlist (Hypothetical)",
        "INSUFFICIENT_DATA": "Insufficient Data (Preserved NaN)",
    }
    colors = {
        "BUY_DEMO": PALETTE["positive"],
        "SELL_DEMO": PALETTE["negative"],
        "WATCHLIST_DEMO": PALETTE["accent_teal"],
        "INSUFFICIENT_DATA": PALETTE["neutral"],
    }

    counts = df["demo_hypothetical_stance"].value_counts()
    y_labels = [labels[k] for k in order][::-1]
    x_vals = [int(counts.get(k, 0)) for k in order][::-1]
    bar_colors = [colors[k] for k in order][::-1]

    fig = go.Figure(
        go.Bar(
            x=x_vals,
            y=y_labels,
            orientation="h",
            marker_color=bar_colors,
            text=[f"{v:,}" for v in x_vals],
            textposition="outside",
            textfont=dict(color=PALETTE["text_primary"], family="JetBrains Mono, monospace"),
        )
    )
    return apply_institutional_layout(
        fig,
        title="Hypothetical Demonstration Stance Distribution",
        subtitle="Illustrative Stage 1 placeholders — filtered universe count (not computed by live formulas)",
        height=310,
    )


def build_sector_coverage_chart(df: pd.DataFrame) -> go.Figure:
    """Horizontal bar chart of filtered company counts and average completeness by sector."""
    if df.empty:
        fig = go.Figure()
        return apply_institutional_layout(
            fig,
            title="Sector Coverage & Data Completeness",
            subtitle="No companies match the active filters",
            height=330,
        )

    work = df[["sector"]].copy()
    work["completeness_pct"] = compute_row_completeness(df)
    grouped = (
        work.groupby("sector", as_index=False)
        .agg(companies=("sector", "count"), avg_completeness=("completeness_pct", "mean"))
        .sort_values("companies", ascending=True)
    )

    is_real = is_real_universe_df(df)
    subtitle = (
        "Real US-listed operating universe with raw non-null financial coverage"
        if is_real
        else "Hypothetical universe distribution with raw non-null financial coverage"
    )

    fig = go.Figure(
        go.Bar(
            x=grouped["companies"],
            y=grouped["sector"],
            orientation="h",
            marker_color=PALETTE["accent_teal_dim"],
            text=[
                f"{int(c):,} ({comp:.1f}% complete)"
                for c, comp in zip(grouped["companies"], grouped["avg_completeness"])
            ],
            textposition="outside",
            textfont=dict(size=11, color=PALETTE["text_secondary"]),
        )
    )
    return apply_institutional_layout(
        fig,
        title="Filtered Universe by Sector & Average Data Completeness",
        subtitle=subtitle,
        height=360,
    )


def build_missingness_audit_chart(completeness_df: pd.DataFrame) -> go.Figure:
    """Horizontal bar chart showing exact missing (NaN) counts per financial statement field."""
    ordered = completeness_df.sort_values("missing_count", ascending=True).tail(12)
    labels = [COLUMN_LABELS.get(c, c) for c in ordered["column"]]

    fig = go.Figure(
        go.Bar(
            x=ordered["missing_count"],
            y=labels,
            orientation="h",
            marker_color="#3B5578",
            text=[
                f"{int(m):,} NaN ({pct:.1f}% present)"
                for m, pct in zip(ordered["missing_count"], ordered["completeness_pct"])
            ],
            textposition="outside",
            textfont=dict(size=11, color=PALETTE["text_secondary"]),
        )
    )
    return apply_institutional_layout(
        fig,
        title="Preserved Missing Financial Values (Top 12 Fields by NaN Count)",
        subtitle="NEXUS preserves missing disclosures verbatim — zero imputation or silent row dropping",
        height=380,
    )


def build_engine_readiness_chart(readiness_rows: List[Dict[str, object]], title: str) -> go.Figure:
    """Horizontal bar chart of Stage 2 input readiness (%) across modular engines."""
    rdf = pd.DataFrame(readiness_rows).sort_values("readiness_pct", ascending=True)
    fig = go.Figure(
        go.Bar(
            x=rdf["readiness_pct"],
            y=rdf["engine_name"],
            orientation="h",
            marker_color=PALETTE["accent_teal"],
            text=[
                f"{pct:.1f}% ({int(ev):,}/{int(tot):,} evaluable)"
                for pct, ev, tot in zip(
                    rdf["readiness_pct"], rdf["evaluable_companies"], rdf["total_companies"]
                )
            ],
            textposition="outside",
            textfont=dict(size=11, color=PALETTE["text_secondary"]),
        )
    )
    fig.update_xaxes(range=[0, 122], title="Required Input Readiness (%)")
    return apply_institutional_layout(
        fig,
        title=title,
        subtitle="Share of filtered companies with all required raw financial inputs non-null for Stage 2B",
        height=max(260, 44 * len(rdf) + 90),
    )


def build_company_historical_chart(row: pd.Series) -> go.Figure:
    """Multi-year Revenue, EBIT, and Operating Cash Flow trend preserving NaN gaps."""
    is_real = not bool(row.get("is_hypothetical", False))
    latest_label = "Latest FY" if is_real else "TTM"
    periods = ["FY-3", "FY-2", "FY-1", latest_label]
    rev = [
        row.get("revenue_fy_minus_3_m"),
        row.get("revenue_fy_minus_2_m"),
        row.get("revenue_fy_minus_1_m"),
        row.get("revenue_ttm_m"),
    ]
    ebit = [
        row.get("ebit_fy_minus_3_m"),
        row.get("ebit_fy_minus_2_m"),
        row.get("ebit_fy_minus_1_m"),
        row.get("ebit_m"),
    ]
    ocf = [
        row.get("ocf_fy_minus_3_m"),
        row.get("ocf_fy_minus_2_m"),
        row.get("ocf_fy_minus_1_m"),
        row.get("operating_cash_flow_m"),
    ]

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=periods,
            y=rev,
            name="Revenue ($M)",
            mode="lines+markers",
            connectgaps=False,
            line=dict(color=PALETTE["accent_teal"], width=2.5),
            marker=dict(size=8),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=periods,
            y=ebit,
            name="EBIT ($M)",
            mode="lines+markers",
            connectgaps=False,
            line=dict(color="#60A5FA", width=2.2),
            marker=dict(size=7),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=periods,
            y=ocf,
            name="Operating Cash Flow ($M)",
            mode="lines+markers",
            connectgaps=False,
            line=dict(color=PALETTE["positive"], width=2.2, dash="dot"),
            marker=dict(size=7),
        )
    )

    missing_points = sum(pd.isna(x) for x in rev + ebit + ocf)
    currency = row.get("reporting_currency") or "USD"
    if is_real:
        subtitle = (
            f"Reported annual series for {row['ticker']} ({currency} millions) — "
            f"{missing_points} missing period value(s) preserved as gaps (connectgaps=False)"
        )
        title = f"Historical Financial Trajectory — {row['ticker']}"
        y_title = f"{currency} Millions"
    else:
        subtitle = (
            f"Hypothetical multi-year series for {row['ticker']} — "
            f"{missing_points} missing period value(s) preserved as gaps (connectgaps=False)"
        )
        title = f"Historical Financial Trajectory — {row['ticker']} (Hypothetical)"
        y_title = "$ Millions (Hypothetical)"

    fig.update_yaxes(title=y_title)
    return apply_institutional_layout(
        fig,
        title=title,
        subtitle=subtitle,
        height=350,
    )
