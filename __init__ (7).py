"""Section router mapping all 13 NEXUS application sections."""

from __future__ import annotations

from typing import Callable, Dict

import pandas as pd

from nexus.sections.briefing import render_briefing
from nexus.sections.buy_discovery import render_buy_discovery
from nexus.sections.company_reports import render_company_reports
from nexus.sections.scaffolds import (
    render_corporate_stress_testing,
    render_financial_time_machine,
    render_investment_conclusions,
    render_investment_thesis_fragility,
    render_market_expectations_decoder,
    render_mathematical_methodology,
    render_signal_autopsy,
    render_valuation_laboratory,
    render_value_trap_detection,
)
from nexus.sections.sell_forensics import render_sell_forensics

SectionRenderer = Callable[[pd.DataFrame, pd.DataFrame], None]

SECTION_RENDERERS: Dict[str, SectionRenderer] = {
    "market_intelligence_briefing": render_briefing,
    "buy_economic_value_discovery": render_buy_discovery,
    "sell_financial_forensics": render_sell_forensics,
    "value_trap_detection": render_value_trap_detection,
    "company_intelligence_reports": render_company_reports,
    "signal_autopsy": render_signal_autopsy,
    "market_expectations_decoder": render_market_expectations_decoder,
    "valuation_laboratory": render_valuation_laboratory,
    "corporate_stress_testing": render_corporate_stress_testing,
    "investment_thesis_fragility": render_investment_thesis_fragility,
    "financial_time_machine": render_financial_time_machine,
    "investment_conclusions": render_investment_conclusions,
    "mathematical_methodology": render_mathematical_methodology,
}


def render_section(slug: str, filtered_df: pd.DataFrame, full_df: pd.DataFrame) -> None:
    """Dispatch rendering to the selected NEXUS section."""
    if not full_df["is_hypothetical"].any():
        from nexus.sections.live import render_live
        return render_live(slug, filtered_df, full_df)
    renderer = SECTION_RENDERERS.get(slug, render_briefing)
    renderer(filtered_df, full_df)
