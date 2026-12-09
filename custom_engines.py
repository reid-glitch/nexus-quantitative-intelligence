"""All ten custom analytical engine stubs for NEXUS Stage 1.

Each engine defines its typed interface, required/optional inputs, and
explainability contract while intentionally omitting unverified formulas
and model coefficients until Stage 2.
"""

from __future__ import annotations

from typing import Dict, List, Tuple

import pandas as pd

from nexus.engines.contracts import BaseAnalyticalEngine, EngineEvaluation, EngineMetadata


class EarningsIllusionIndexEngine(BaseAnalyticalEngine):
    """Detects divergence between reported accounting earnings and underlying economic reality."""

    @property
    def metadata(self) -> EngineMetadata:
        return EngineMetadata(
            engine_id="earnings_illusion_index",
            name="Earnings Illusion Index",
            direction="SELL_SIDE",
            section_slug="sell_financial_forensics",
            purpose="Identify companies where reported net income masks weak cash generation or aggressive accruals.",
            required_inputs=("net_income_m", "operating_cash_flow_m", "total_assets_m", "accounts_receivable_m"),
            optional_inputs=("revenue_ttm_m", "inventory_m"),
            theoretical_lineage="Forensic accounting & accrual quality (Stage 2 formula pending)",
        )


class FinancialDeteriorationVelocityEngine(BaseAnalyticalEngine):
    """Measures the rate at which core operating fundamentals and margins are deteriorating."""

    @property
    def metadata(self) -> EngineMetadata:
        return EngineMetadata(
            engine_id="financial_deterioration_velocity",
            name="Financial Deterioration Velocity",
            direction="SELL_SIDE",
            section_slug="sell_financial_forensics",
            purpose="Track accelerating multi-period erosion in revenue, operating profit, and cash flow.",
            required_inputs=(
                "revenue_ttm_m",
                "revenue_fy_minus_1_m",
                "ebit_m",
                "ebit_fy_minus_1_m",
                "operating_cash_flow_m",
                "ocf_fy_minus_1_m",
            ),
            optional_inputs=("revenue_fy_minus_2_m", "ebit_fy_minus_2_m", "ocf_fy_minus_2_m"),
            theoretical_lineage="Multi-period fundamental momentum & forensic decline tracking (Stage 2 formula pending)",
        )


class ProfitCashDisconnectionEngine(BaseAnalyticalEngine):
    """Isolates persistent gaps between accrual profitability and free cash flow conversion."""

    @property
    def metadata(self) -> EngineMetadata:
        return EngineMetadata(
            engine_id="profit_cash_disconnection",
            name="Profit-Cash Disconnection",
            direction="SELL_SIDE",
            section_slug="sell_financial_forensics",
            purpose="Flag sustained separation between accounting profit, operating cash flow, and free cash flow.",
            required_inputs=("net_income_m", "ebit_m", "operating_cash_flow_m", "free_cash_flow_m"),
            optional_inputs=("capex_m", "accounts_receivable_m", "inventory_m"),
            theoretical_lineage="Cash conversion & working-capital forensics (Stage 2 formula pending)",
        )


class EconomicValueDiscoveryIndexEngine(BaseAnalyticalEngine):
    """Surfaces businesses trading at compelling discounts to underlying economic earnings power."""

    @property
    def metadata(self) -> EngineMetadata:
        return EngineMetadata(
            engine_id="economic_value_discovery_index",
            name="Economic Value Discovery Index",
            direction="BUY_SIDE",
            section_slug="buy_economic_value_discovery",
            purpose="Discover deep economic mispricing relative to enterprise value and normalized operating earning power.",
            required_inputs=("enterprise_value_m", "ebit_m", "free_cash_flow_m", "total_assets_m"),
            optional_inputs=("cash_and_equivalents_m", "total_debt_m", "shareholders_equity_m"),
            theoretical_lineage="Quantitative Value (Gray & Carlisle) + custom economic value framework (Stage 2 formula pending)",
        )


class BusinessEconomicQualityEngine(BaseAnalyticalEngine):
    """Evaluates durable capital efficiency, operating franchise strength, and economic profitability."""

    @property
    def metadata(self) -> EngineMetadata:
        return EngineMetadata(
            engine_id="business_economic_quality",
            name="Business Economic Quality",
            direction="BUY_SIDE",
            section_slug="buy_economic_value_discovery",
            purpose="Distinguish high-quality economic franchises from capital-intensive or low-return businesses.",
            required_inputs=("gross_profit_m", "ebit_m", "total_assets_m", "shareholders_equity_m", "operating_cash_flow_m"),
            optional_inputs=("rd_expense_m", "capex_m", "free_cash_flow_m"),
            theoretical_lineage="Quantitative Value franchise quality & return-on-capital architecture (Stage 2 formula pending)",
        )


class FundamentalAccelerationIndexEngine(BaseAnalyticalEngine):
    """Detects inflection points where operating fundamentals are strengthening ahead of consensus."""

    @property
    def metadata(self) -> EngineMetadata:
        return EngineMetadata(
            engine_id="fundamental_acceleration_index",
            name="Fundamental Acceleration Index",
            direction="BUY_SIDE",
            section_slug="buy_economic_value_discovery",
            purpose="Capture improving multi-year operating inflection across revenue, EBIT, and cash flow.",
            required_inputs=(
                "revenue_ttm_m",
                "revenue_fy_minus_1_m",
                "revenue_fy_minus_2_m",
                "ebit_m",
                "ebit_fy_minus_1_m",
                "operating_cash_flow_m",
            ),
            optional_inputs=("ocf_fy_minus_1_m", "ocf_fy_minus_2_m"),
            theoretical_lineage="Fundamental inflection & operating leverage analysis (Stage 2 formula pending)",
        )


class MarketNeglectIndexEngine(BaseAnalyticalEngine):
    """Identifies under-followed, under-researched issuers where mispricing is most likely to persist."""

    @property
    def metadata(self) -> EngineMetadata:
        return EngineMetadata(
            engine_id="market_neglect_index",
            name="Market Neglect Index",
            direction="BUY_SIDE",
            section_slug="buy_economic_value_discovery",
            purpose="Quantify institutional neglect via analyst coverage scarcity and market capitalization structure.",
            required_inputs=("analyst_coverage_count", "market_cap_m", "enterprise_value_m"),
            optional_inputs=("shares_outstanding_m",),
            theoretical_lineage="Behavioral mispricing & neglected-firm research (Stage 2 formula pending)",
        )


class MarketExpectationGapEngine(BaseAnalyticalEngine):
    """Contrasts market-implied expectations against observable fundamental performance."""

    @property
    def metadata(self) -> EngineMetadata:
        return EngineMetadata(
            engine_id="market_expectation_gap",
            name="Market Expectation Gap",
            direction="EXPECTATIONS",
            section_slug="market_expectations_decoder",
            purpose="Measure the gap between expectations embedded in market prices and historical operating delivery.",
            required_inputs=("market_cap_m", "enterprise_value_m", "revenue_ttm_m", "ebit_m", "free_cash_flow_m"),
            optional_inputs=("revenue_fy_minus_1_m", "revenue_fy_minus_2_m", "analyst_coverage_count"),
            theoretical_lineage="Expectations investing & implied-growth decomposition (Stage 2 formula pending)",
        )


class CorporateSurvivalEngine(BaseAnalyticalEngine):
    """Assesses balance-sheet resilience, debt burden, and financial distress vulnerability."""

    @property
    def metadata(self) -> EngineMetadata:
        return EngineMetadata(
            engine_id="corporate_survival_engine",
            name="Corporate Survival Engine",
            direction="RISK_AND_SURVIVAL",
            section_slug="corporate_stress_testing",
            purpose="Evaluate solvency runway, leverage stress, and cash-flow capacity under adverse conditions.",
            required_inputs=("cash_and_equivalents_m", "total_debt_m", "total_assets_m", "ebit_m", "operating_cash_flow_m"),
            optional_inputs=("shareholders_equity_m", "free_cash_flow_m"),
            theoretical_lineage="Corporate distress, liquidity runway & balance-sheet stress testing (Stage 2 formula pending)",
        )


class InvestmentThesisFragilityIndexEngine(BaseAnalyticalEngine):
    """Measures how sensitive an investment conclusion is to key assumptions and missing disclosures."""

    @property
    def metadata(self) -> EngineMetadata:
        return EngineMetadata(
            engine_id="investment_thesis_fragility_index",
            name="Investment Thesis Fragility Index",
            direction="RISK_AND_SURVIVAL",
            section_slug="investment_thesis_fragility",
            purpose="Quantify assumption sensitivity, concentration risk, and data-completeness fragility of a thesis.",
            required_inputs=("enterprise_value_m", "ebit_m", "operating_cash_flow_m", "total_debt_m", "cash_and_equivalents_m"),
            optional_inputs=("free_cash_flow_m", "accounts_receivable_m", "inventory_m", "rd_expense_m"),
            theoretical_lineage="Thesis robustness & sensitivity diagnostics (Stage 2 formula pending)",
        )


ALL_CUSTOM_ENGINES: Tuple[BaseAnalyticalEngine, ...] = (
    EarningsIllusionIndexEngine(),
    FinancialDeteriorationVelocityEngine(),
    ProfitCashDisconnectionEngine(),
    EconomicValueDiscoveryIndexEngine(),
    BusinessEconomicQualityEngine(),
    FundamentalAccelerationIndexEngine(),
    MarketNeglectIndexEngine(),
    MarketExpectationGapEngine(),
    CorporateSurvivalEngine(),
    InvestmentThesisFragilityIndexEngine(),
)

CUSTOM_ENGINE_REGISTRY: Dict[str, BaseAnalyticalEngine] = {
    engine.metadata.engine_id: engine for engine in ALL_CUSTOM_ENGINES
}


def evaluate_all_engines_for_company(row: pd.Series) -> List[EngineEvaluation]:
    """Run Stage 1 input-readiness evaluations across all ten custom engines for one company."""
    return [engine.evaluate_company(row) for engine in ALL_CUSTOM_ENGINES]
