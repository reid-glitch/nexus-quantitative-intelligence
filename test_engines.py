"""Verification tests for NEXUS modular financial engine interfaces (Stage 2A: formulas dormant)."""

from __future__ import annotations

from nexus.data import load_hypothetical_universe, load_universe
from nexus.engines import (
    ALL_CUSTOM_ENGINES,
    CUSTOM_ENGINE_REGISTRY,
    STAGE_1_FORMULA_STATUS,
    STAGE_1_SIGNAL_PLACEHOLDER,
    BuyEconomicValueEngine,
    SellFinancialForensicsEngine,
    evaluate_all_engines_for_company,
)

EXPECTED_TEN_ENGINE_NAMES = {
    "Earnings Illusion Index",
    "Financial Deterioration Velocity",
    "Profit-Cash Disconnection",
    "Economic Value Discovery Index",
    "Business Economic Quality",
    "Fundamental Acceleration Index",
    "Market Neglect Index",
    "Market Expectation Gap",
    "Corporate Survival Engine",
    "Investment Thesis Fragility Index",
}


def test_all_ten_custom_engines_registered_with_zero_invented_formulas() -> None:
    assert len(ALL_CUSTOM_ENGINES) == 10
    assert len(CUSTOM_ENGINE_REGISTRY) == 10
    assert {e.metadata.name for e in ALL_CUSTOM_ENGINES} == EXPECTED_TEN_ENGINE_NAMES

    df = load_universe()
    sample_row = df.iloc[0]
    evaluations = evaluate_all_engines_for_company(sample_row)
    assert len(evaluations) == 10

    for ev in evaluations:
        assert ev.status == STAGE_1_FORMULA_STATUS
        assert ev.score is None
        assert ev.signal == STAGE_1_SIGNAL_PLACEHOLDER
        assert ev.is_hypothetical_context is False
        assert 0.0 <= ev.completeness.required_coverage_pct <= 100.0
        assert ev.explainability.plain_english_conclusion
        assert ev.explainability.formula_contributions

    # Hypothetical testing dataset still evaluates cleanly with is_hypothetical_context=True
    hyp_evals = evaluate_all_engines_for_company(load_hypothetical_universe().iloc[0])
    assert all(ev.is_hypothetical_context is True and ev.score is None for ev in hyp_evals)


def test_buy_and_sell_engines_are_structurally_distinct() -> None:
    buy_engine = BuyEconomicValueEngine()
    sell_engine = SellFinancialForensicsEngine()

    assert buy_engine.architecture_type != sell_engine.architecture_type
    assert set(buy_engine.engine_names).isdisjoint(set(sell_engine.engine_names))

    df = load_universe()
    row = df.iloc[0]
    buy_res = buy_engine.evaluate_company(row)
    sell_res = sell_engine.evaluate_company(row)

    assert type(buy_res) is not type(sell_res)
    assert buy_res.composite_buy_score is None
    assert sell_res.composite_forensic_risk_score is None
    assert buy_res.status == STAGE_1_FORMULA_STATUS
    assert sell_res.status == STAGE_1_FORMULA_STATUS
    assert buy_res.value_trap_gate_required is True
    assert len(sell_res.accounting_audit_domains) == 4
