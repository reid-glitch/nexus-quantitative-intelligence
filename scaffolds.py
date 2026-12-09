"""Sections 4 and 6–13: Structured Institutional Architectural Scaffolds."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from nexus.components import render_section_scaffold
from nexus.config import SECTION_BY_SLUG
from nexus.engines import (
    ALL_CUSTOM_ENGINES,
    CUSTOM_ENGINE_REGISTRY,
    BuyEconomicValueEngine,
    SellFinancialForensicsEngine,
)


def render_value_trap_detection(filtered_df: pd.DataFrame, full_df: pd.DataFrame) -> None:
    render_section_scaffold(
        spec=SECTION_BY_SLUG["value_trap_detection"],
        filtered_df=filtered_df,
        full_df=full_df,
        linked_engines=[
            CUSTOM_ENGINE_REGISTRY["economic_value_discovery_index"],
            CUSTOM_ENGINE_REGISTRY["business_economic_quality"],
            CUSTOM_ENGINE_REGISTRY["financial_deterioration_velocity"],
            CUSTOM_ENGINE_REGISTRY["earnings_illusion_index"],
        ],
        executive_summary=(
            "Value Trap Detection acts as a mandatory analytical filter between cheap valuation "
            "multiples and BUY conviction, separating durable mispricing from structurally eroding "
            "businesses."
        ),
        planned_capabilities=(
            "Cross-check low-multiple candidates against Business Economic Quality and Financial Deterioration Velocity.",
            "Flag companies whose apparent cheapness is driven by unsustainable accounting earnings or cash-flow decay.",
            "Document plain-English trap invalidation evidence before any issuer reaches Investment Conclusions.",
        ),
        stage2_formula_note=(
            "Stage 2 will supply exact Value Trap screening thresholds combining Quantitative Value "
            "(Gray & Carlisle) quality/forensic screens with NEXUS custom engine outputs. Zero "
            "formulas are invented in Stage 1."
        ),
    )


def render_signal_autopsy(filtered_df: pd.DataFrame, full_df: pd.DataFrame) -> None:
    render_section_scaffold(
        spec=SECTION_BY_SLUG["signal_autopsy"],
        filtered_df=filtered_df,
        full_df=full_df,
        linked_engines=list(ALL_CUSTOM_ENGINES),
        executive_summary=(
            "Signal Autopsy provides transparent attribution for every NEXUS indication, breaking "
            "each conclusion into individual engine contributions, missing-data penalties, and "
            "peer-group context."
        ),
        planned_capabilities=(
            "Decompose any BUY or SELL signal into constituent engine contributions without black-box opacity.",
            "Highlight exactly which missing financial fields (NaN) limited or blocked an engine's evaluation.",
            "Export professor-ready attribution breakdowns for classroom or committee review.",
        ),
        stage2_formula_note=(
            "Attribution weights and component decompositions will populate automatically once "
            "Stage 2 engine formulas are registered in `nexus/engines/`."
        ),
    )


def render_market_expectations_decoder(filtered_df: pd.DataFrame, full_df: pd.DataFrame) -> None:
    render_section_scaffold(
        spec=SECTION_BY_SLUG["market_expectations_decoder"],
        filtered_df=filtered_df,
        full_df=full_df,
        linked_engines=[
            CUSTOM_ENGINE_REGISTRY["market_expectation_gap"],
            CUSTOM_ENGINE_REGISTRY["fundamental_acceleration_index"],
            CUSTOM_ENGINE_REGISTRY["market_neglect_index"],
        ],
        executive_summary=(
            "Market Expectations Decoder reverses current market pricing into plain-English "
            "expectations for revenue growth, operating margins, and capital returns so analysts "
            "can judge whether consensus assumptions are realistic."
        ),
        planned_capabilities=(
            "Compare market-implied operating expectations against historical delivery across the filtered universe.",
            "Highlight extreme optimism or pessimism via the Stage 2 Market Expectation Gap engine.",
            "Link neglected, low-coverage companies to expectation dislocations.",
        ),
        stage2_formula_note=(
            "Stage 2 will provide the exact mathematical specification for `MarketExpectationGapEngine` "
            "and implied-expectations calibration. Zero valuation assumptions are invented in Stage 1."
        ),
    )


def render_valuation_laboratory(filtered_df: pd.DataFrame, full_df: pd.DataFrame) -> None:
    render_section_scaffold(
        spec=SECTION_BY_SLUG["valuation_laboratory"],
        filtered_df=filtered_df,
        full_df=full_df,
        linked_engines=[
            CUSTOM_ENGINE_REGISTRY["economic_value_discovery_index"],
            CUSTOM_ENGINE_REGISTRY["business_economic_quality"],
            CUSTOM_ENGINE_REGISTRY["market_expectation_gap"],
        ],
        executive_summary=(
            "Valuation Laboratory provides a disciplined, transparent workspace for Stage 2 "
            "Quantitative Value (Gray & Carlisle) valuation models and custom economic value "
            "cross-checks."
        ),
        planned_capabilities=(
            "Evaluate enterprise-value-based economic earning power alongside peer distributions.",
            "Expose every input and missing-value (NaN) boundary explicitly inside each valuation model.",
            "Support interactive sensitivity inspection without concealing assumptions.",
        ),
        stage2_formula_note=(
            "Stage 2 will integrate established Quantitative Value valuation definitions alongside "
            "custom Stage 2 formulas. No valuation multiples or discount rates are invented in Stage 1."
        ),
    )


def render_corporate_stress_testing(filtered_df: pd.DataFrame, full_df: pd.DataFrame) -> None:
    render_section_scaffold(
        spec=SECTION_BY_SLUG["corporate_stress_testing"],
        filtered_df=filtered_df,
        full_df=full_df,
        linked_engines=[
            CUSTOM_ENGINE_REGISTRY["corporate_survival_engine"],
            CUSTOM_ENGINE_REGISTRY["profit_cash_disconnection"],
            CUSTOM_ENGINE_REGISTRY["financial_deterioration_velocity"],
        ],
        executive_summary=(
            "Corporate Stress Testing evaluates balance-sheet durability, debt-service headroom, "
            "and liquidity resilience under adverse revenue and margin scenarios."
        ),
        planned_capabilities=(
            "Stress-test leverage, cash reserves, and operating cash flow across filtered sectors.",
            "Flag companies whose solvency depends on uninterrupted refinancing or working-capital inflows.",
            "Feed survival diagnostics directly into SELL Forensics and Value Trap Detection.",
        ),
        stage2_formula_note=(
            "Stage 2 will supply exact distress and survival equations inside `CorporateSurvivalEngine`. "
            "Zero distress coefficients (e.g., arbitrary Z-score weights) are invented in Stage 1."
        ),
    )


def render_investment_thesis_fragility(filtered_df: pd.DataFrame, full_df: pd.DataFrame) -> None:
    render_section_scaffold(
        spec=SECTION_BY_SLUG["investment_thesis_fragility"],
        filtered_df=filtered_df,
        full_df=full_df,
        linked_engines=[
            CUSTOM_ENGINE_REGISTRY["investment_thesis_fragility_index"],
            CUSTOM_ENGINE_REGISTRY["corporate_survival_engine"],
            CUSTOM_ENGINE_REGISTRY["market_expectation_gap"],
        ],
        executive_summary=(
            "Investment Thesis Fragility identifies the single-point assumptions, balance-sheet "
            "vulnerabilities, and data gaps most capable of breaking an investment conclusion."
        ),
        planned_capabilities=(
            "Rank active theses by assumption sensitivity and missing-data exposure.",
            "Surface explicit pre-mortem invalidation triggers for every BUY and SELL candidate.",
            "Integrate directly with Company Intelligence Reports' 7-part explainability framework.",
        ),
        stage2_formula_note=(
            "Stage 2 will supply the formal `InvestmentThesisFragilityIndexEngine` specification. "
            "Stage 1 tracks required-input readiness only."
        ),
    )


def render_financial_time_machine(filtered_df: pd.DataFrame, full_df: pd.DataFrame) -> None:
    render_section_scaffold(
        spec=SECTION_BY_SLUG["financial_time_machine"],
        filtered_df=filtered_df,
        full_df=full_df,
        linked_engines=[
            CUSTOM_ENGINE_REGISTRY["fundamental_acceleration_index"],
            CUSTOM_ENGINE_REGISTRY["financial_deterioration_velocity"],
        ],
        executive_summary=(
            "Financial Time Machine enables point-in-time historical trajectory analysis across "
            "multi-year financial disclosures while strictly preserving missing historical periods."
        ),
        planned_capabilities=(
            "Compare FY-3 through TTM operating trajectories across filtered peers without forward-filling gaps.",
            "Visualize inflection points for Fundamental Acceleration and Financial Deterioration Velocity.",
            "Preserve point-in-time auditability for Stage 2 historical validation.",
        ),
        stage2_formula_note=(
            "Multi-period growth and velocity formulas will be supplied in Stage 2. Stage 1 "
            "already preserves FY-3, FY-2, FY-1, and TTM series with explicit `NaN` gaps."
        ),
    )


def render_investment_conclusions(filtered_df: pd.DataFrame, full_df: pd.DataFrame) -> None:
    render_section_scaffold(
        spec=SECTION_BY_SLUG["investment_conclusions"],
        filtered_df=filtered_df,
        full_df=full_df,
        linked_engines=list(ALL_CUSTOM_ENGINES),
        executive_summary=(
            "Investment Conclusions synthesizes verified BUY Economic Value discoveries, SELL "
            "Financial Forensics alerts, Value Trap clearances, and Thesis Fragility ratings into "
            "a decision-ready institutional research ledger."
        ),
        planned_capabilities=(
            "Present plain-English institutional conclusions backed by progressive disclosure.",
            "Enforce explicit separation between long-side economic value theses and short-side forensic warnings.",
            "Require transparent data-completeness disclosure alongside every ranked conclusion.",
        ),
        stage2_formula_note=(
            "Stage 2 will activate live conclusion synthesis once all BUY, SELL, and diagnostic "
            "engine formulas are supplied and verified."
        ),
    )


def render_mathematical_methodology(filtered_df: pd.DataFrame, full_df: pd.DataFrame) -> None:
    render_section_scaffold(
        spec=SECTION_BY_SLUG["mathematical_methodology"],
        filtered_df=filtered_df,
        full_df=full_df,
        linked_engines=list(ALL_CUSTOM_ENGINES),
        executive_summary=(
            "Mathematical Methodology is NEXUS's governance and transparency ledger — documenting "
            "the Quantitative Value (Gray & Carlisle) foundation, the structural separation between "
            "BUY and SELL engines, and the exact Stage 2 contracts for all ten custom analytical engines."
        ),
        planned_capabilities=(
            "Publish full plain-English explanations paired with exact Stage 2 mathematical definitions.",
            "Verify zero silent imputation: every NaN handling rule is explicitly declared per engine.",
            "Document academic provenance and Quantitative Value (Wesley R. Gray & Tobias E. Carlisle) lineage.",
        ),
        stage2_formula_note=(
            "**Stage 1 Governance Confirmation:** Zero financial formulas or model coefficients "
            "have been invented. Every custom engine in `nexus/engines/custom_engines.py` and the "
            "separate `BuyEconomicValueEngine` / `SellFinancialForensicsEngine` orchestrators "
            "enforce `status='AWAITING_STAGE_2_FORMULA'` and `score=None` until Stage 2 specifications arrive."
        ),
    )

    st.markdown("### Structural Separation: BUY vs. SELL Engine Architecture")
    buy_engine = BuyEconomicValueEngine()
    sell_engine = SellFinancialForensicsEngine()
    sep_df = pd.DataFrame(
        [
            {
                "Pipeline": "BUY — Economic Value Discovery",
                "Architecture Type": buy_engine.architecture_type,
                "Constituent Engines": ", ".join(buy_engine.engine_names),
                "Gating / Audit Rule": "Mandatory Value Trap Detection gate",
            },
            {
                "Pipeline": "SELL — Financial Forensics",
                "Architecture Type": sell_engine.architecture_type,
                "Constituent Engines": ", ".join(sell_engine.engine_names),
                "Gating / Audit Rule": "4 independent forensic accounting domains",
            },
        ]
    )
    st.dataframe(sep_df, use_container_width=True, hide_index=True)
