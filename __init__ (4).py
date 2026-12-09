"""Reusable institutional UI components for NEXUS."""

from nexus.components.banners import render_hypothetical_banner, render_section_header
from nexus.components.charts import (
    build_company_historical_chart,
    build_engine_readiness_chart,
    build_missingness_audit_chart,
    build_sector_coverage_chart,
    build_stance_breakdown_chart,
)
from nexus.components.disclosure import render_progressive_disclosure
from nexus.components.filters import render_universe_filters
from nexus.components.metrics import (
    format_currency_m,
    format_int,
    format_pct,
    render_kpi_row,
)
from nexus.components.scaffold import render_section_scaffold

__all__ = [
    "build_company_historical_chart",
    "build_engine_readiness_chart",
    "build_missingness_audit_chart",
    "build_sector_coverage_chart",
    "build_stance_breakdown_chart",
    "format_currency_m",
    "format_int",
    "format_pct",
    "render_hypothetical_banner",
    "render_kpi_row",
    "render_progressive_disclosure",
    "render_section_header",
    "render_section_scaffold",
    "render_universe_filters",
]
