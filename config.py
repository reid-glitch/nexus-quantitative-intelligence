"""Application-wide configuration, visual palette, and 13-section registry."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Tuple

APP_TITLE = "NEXUS"
APP_SUBTITLE = "Quantitative Investment Intelligence"
APP_STAGE = "Equity Research Terminal"
ROOT_DIR = Path(__file__).resolve().parent.parent
UNIVERSE_CSV_PATH = ROOT_DIR / "universe.csv"
REAL_DATA_DIR = ROOT_DIR / "data" / "real"
HYPOTHETICAL_UNIVERSE_CSV_PATH = ROOT_DIR / "data" / "hypothetical" / "universe_hypothetical.csv"
ANNUAL_STATEMENTS_CSV_PATH = REAL_DATA_DIR / "financial_statements_annual.csv"
PRICE_RETURNS_CSV_PATH = REAL_DATA_DIR / "price_returns.csv"
EXCLUDED_COMPANIES_CSV_PATH = REAL_DATA_DIR / "excluded_companies.csv"
COVERAGE_REPORT_CSV_PATH = REAL_DATA_DIR / "data_coverage_report.csv"
COVERAGE_SUMMARY_JSON_PATH = REAL_DATA_DIR / "data_coverage_summary.json"

PALETTE = {
    "bg_primary": "#0B1220",
    "bg_secondary": "#111A2C",
    "bg_surface": "#162238",
    "bg_elevated": "#1B2A44",
    "border": "#263754",
    "border_subtle": "#1E2D47",
    "text_primary": "#E8EEF8",
    "text_secondary": "#9FB0C9",
    "text_muted": "#6E82A0",
    "accent_teal": "#2DD4BF",
    "accent_teal_dim": "#14B8A6",
    "accent_teal_bg": "rgba(45, 212, 191, 0.10)",
    "positive": "#34D399",
    "warning": "#F59E0B",
    "negative": "#F87171",
    "neutral": "#94A3B8",
}


@dataclass(frozen=True)
class SectionSpec:
    number: int
    slug: str
    title: str
    group: str
    stage1_mode: str  # "rich_core" or "architectural_scaffold"
    summary: str


SECTIONS: Tuple[SectionSpec, ...] = (
    SectionSpec(
        number=1,
        slug="market_intelligence_briefing",
        title="Executive Briefing",
        group="Executive Intelligence",
        stage1_mode="rich_core",
        summary="High-level investment conclusions, universe data integrity, and evidence-first cross-sectional overview.",
    ),
    SectionSpec(
        number=2,
        slug="buy_economic_value_discovery",
        title="BUY — Economic Value Discovery",
        group="Core Directional Engines",
        stage1_mode="rich_core",
        summary="Long-side economic value, business quality, fundamental acceleration, and market neglect research.",
    ),
    SectionSpec(
        number=3,
        slug="sell_financial_forensics",
        title="SELL — Financial Forensics",
        group="Core Directional Engines",
        stage1_mode="rich_core",
        summary="Short-side accounting forensics, earnings illusion, profit-cash disconnection, and deterioration monitoring.",
    ),
    SectionSpec(
        number=4,
        slug="value_trap_detection",
        title="Value Trap Detection",
        group="Core Directional Engines",
        stage1_mode="architectural_scaffold",
        summary="Separating genuine economic mispricing from optically cheap businesses in structural decline.",
    ),
    SectionSpec(
        number=5,
        slug="company_intelligence_reports",
        title="Company Intelligence",
        group="Deep-Dive Research",
        stage1_mode="rich_core",
        summary="Single-issuer institutional dossier with 7-part explainability, missing-data audit, and all 10 engine slots.",
    ),
    SectionSpec(
        number=6,
        slug="signal_autopsy",
        title="Signal Autopsy",
        group="Deep-Dive Research",
        stage1_mode="architectural_scaffold",
        summary="Decomposing every analytical indication into individual engine contributions and data completeness limits.",
    ),
    SectionSpec(
        number=7,
        slug="market_expectations_decoder",
        title="Market Expectations Decoder",
        group="Expectations & Valuation",
        stage1_mode="architectural_scaffold",
        summary="Translating market valuations into implied growth, margin, and reinvestment expectations.",
    ),
    SectionSpec(
        number=8,
        slug="valuation_laboratory",
        title="Valuation Laboratory",
        group="Expectations & Valuation",
        stage1_mode="architectural_scaffold",
        summary="Transparent valuation framework for Stage 2 Quantitative Value and intrinsic value models.",
    ),
    SectionSpec(
        number=9,
        slug="corporate_stress_testing",
        title="Corporate Stress Testing",
        group="Risk & Fragility",
        stage1_mode="architectural_scaffold",
        summary="Balance-sheet resilience, liquidity runway, and survival diagnostics under adverse scenarios.",
    ),
    SectionSpec(
        number=10,
        slug="investment_thesis_fragility",
        title="Investment Thesis Fragility",
        group="Risk & Fragility",
        stage1_mode="architectural_scaffold",
        summary="Identifying the assumptions, sensitivities, and catalysts capable of invalidating an investment thesis.",
    ),
    SectionSpec(
        number=11,
        slug="financial_time_machine",
        title="Financial Time Machine",
        group="Historical & Synthesis",
        stage1_mode="architectural_scaffold",
        summary="Multi-year fundamental trajectory inspection and point-in-time historical comparison scaffold.",
    ),
    SectionSpec(
        number=12,
        slug="investment_conclusions",
        title="Investment Conclusions",
        group="Historical & Synthesis",
        stage1_mode="architectural_scaffold",
        summary="Consolidated institutional conviction ledger linking BUY, SELL, and Value Trap evidence.",
    ),
    SectionSpec(
        number=13,
        slug="mathematical_methodology",
        title="Mathematical Methodology",
        group="Governance & Transparency",
        stage1_mode="architectural_scaffold",
        summary="Governance ledger for Quantitative Value foundations and the 10 custom Stage 2 analytical engines.",
    ),
)

SECTION_BY_SLUG = {s.slug: s for s in SECTIONS}
