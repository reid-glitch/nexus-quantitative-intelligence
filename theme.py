"""Institutional visual identity CSS and Plotly styling for NEXUS."""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from nexus.config import PALETTE


def inject_institutional_css() -> None:
    """Inject refined deep navy/charcoal institutional equity research CSS."""
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap');

        html, body, [class*="css"] {{
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            color: {PALETTE["text_primary"]};
        }}

        .stApp {{
            background-color: {PALETTE["bg_primary"]};
        }}

        section[data-testid="stSidebar"] {{
            background-color: {PALETTE["bg_secondary"]};
            border-right: 1px solid {PALETTE["border_subtle"]};
        }}

        .block-container {{
            padding-top: 1.75rem;
            padding-bottom: 3rem;
            max-width: 1540px;
            padding-left: 2rem;
            padding-right: 2rem;
        }}

        .nexus-eyebrow {{
            font-size: 0.72rem;
            font-weight: 600;
            letter-spacing: 0.12em;
            text-transform: uppercase;
            color: {PALETTE["accent_teal"]};
            margin-bottom: 0.25rem;
        }}

        .nexus-page-title {{
            font-size: 1.85rem;
            font-weight: 700;
            letter-spacing: -0.02em;
            color: {PALETTE["text_primary"]};
            margin: 0 0 0.35rem 0;
            line-height: 1.2;
        }}

        .nexus-page-subtitle {{
            font-size: 0.96rem;
            color: {PALETTE["text_secondary"]};
            margin: 0 0 1.25rem 0;
            line-height: 1.5;
            max-width: 860px;
        }}

        .nexus-hyp-banner {{
            background-color: {PALETTE["bg_surface"]};
            border: 1px solid {PALETTE["border"]};
            border-left: 3px solid {PALETTE["accent_teal"]};
            border-radius: 6px;
            padding: 0.7rem 1rem;
            margin-bottom: 1.25rem;
            font-size: 0.84rem;
            color: {PALETTE["text_secondary"]};
            line-height: 1.45;
        }}

        .nexus-hyp-banner strong {{
            color: {PALETTE["accent_teal"]};
            font-weight: 600;
            letter-spacing: 0.04em;
        }}

        .nexus-kpi-card {{
            background-color: {PALETTE["bg_surface"]};
            border: 1px solid {PALETTE["border_subtle"]};
            border-radius: 8px;
            padding: 1rem 1.15rem;
            height: 100%;
        }}

        .nexus-kpi-label {{
            font-size: 0.74rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: {PALETTE["text_muted"]};
            margin-bottom: 0.35rem;
        }}

        .nexus-kpi-value {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 1.48rem;
            font-weight: 600;
            color: {PALETTE["text_primary"]};
            line-height: 1.2;
        }}

        .nexus-kpi-caption {{
            font-size: 0.78rem;
            color: {PALETTE["text_secondary"]};
            margin-top: 0.35rem;
        }}

        .nexus-conclusion-card {{
            background-color: {PALETTE["bg_surface"]};
            border: 1px solid {PALETTE["border"]};
            border-radius: 8px;
            padding: 1.15rem 1.3rem;
            margin-bottom: 0.9rem;
        }}

        .nexus-tier-tag {{
            display: inline-block;
            font-size: 0.68rem;
            font-weight: 600;
            letter-spacing: 0.09em;
            text-transform: uppercase;
            color: {PALETTE["accent_teal"]};
            background-color: {PALETTE["accent_teal_bg"]};
            border: 1px solid rgba(45, 212, 191, 0.25);
            border-radius: 4px;
            padding: 0.14rem 0.48rem;
            margin-bottom: 0.5rem;
        }}

        .nexus-badge-buy {{
            color: {PALETTE["positive"]};
            font-family: 'JetBrains Mono', monospace;
            font-weight: 600;
            font-size: 0.78rem;
        }}

        .nexus-badge-sell {{
            color: {PALETTE["negative"]};
            font-family: 'JetBrains Mono', monospace;
            font-weight: 600;
            font-size: 0.78rem;
        }}

        .nexus-badge-muted {{
            color: {PALETTE["text_muted"]};
            font-family: 'JetBrains Mono', monospace;
            font-weight: 500;
            font-size: 0.78rem;
        }}

        .nexus-divider {{
            height: 1px;
            background-color: {PALETTE["border_subtle"]};
            margin: 1.35rem 0;
        }}

        .nexus-sidebar-brand {{
            padding: 0.25rem 0 0.75rem 0;
            border-bottom: 1px solid {PALETTE["border_subtle"]};
            margin-bottom: 0.9rem;
        }}

        .nexus-sidebar-logo {{
            font-size: 1.25rem;
            font-weight: 700;
            letter-spacing: 0.14em;
            color: {PALETTE["text_primary"]};
        }}

        .nexus-sidebar-sub {{
            font-size: 0.75rem;
            color: {PALETTE["text_muted"]};
            margin-top: 0.15rem;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def apply_institutional_layout(
    fig: go.Figure,
    title: str,
    subtitle: str = "",
    height: int = 340,
) -> go.Figure:
    """Apply restrained deep-navy institutional styling to any Plotly figure."""
    full_title = (
        f"<b>{title}</b><br><span style='font-size:11px;color:{PALETTE['text_secondary']}'>{subtitle}</span>"
        if subtitle
        else f"<b>{title}</b>"
    )
    fig.update_layout(
        title=dict(text=full_title, x=0.0, xanchor="left", font=dict(size=14, color=PALETTE["text_primary"])),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor=PALETTE["bg_surface"],
        font=dict(family="Inter, sans-serif", color=PALETTE["text_secondary"], size=12),
        height=height,
        margin=dict(l=16, r=20, t=64 if subtitle else 46, b=28),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            font=dict(size=11, color=PALETTE["text_secondary"]),
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1.0,
        ),
        xaxis=dict(
            gridcolor=PALETTE["border_subtle"],
            zerolinecolor=PALETTE["border"],
            tickfont=dict(color=PALETTE["text_secondary"]),
        ),
        yaxis=dict(
            gridcolor=PALETTE["border_subtle"],
            zerolinecolor=PALETTE["border"],
            tickfont=dict(color=PALETTE["text_secondary"]),
        ),
    )
    return fig
