"""Structurally distinct BUY — Economic Value Discovery engine interface.

Design principle:
- The BUY engine is an independent economic-value and business-quality discovery
  architecture rooted in Quantitative Value (Gray & Carlisle) and four dedicated
  long-side custom engines.
- It is NOT the mathematical inverse of the SELL forensic engine.
- Stage 1 implements only the typed contract, input readiness checks, and
  explicitly labelled Stage 2 integration slots (zero invented formulas).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

import pandas as pd

from nexus.engines.contracts import (
    STAGE_1_FORMULA_STATUS,
    STAGE_1_SIGNAL_PLACEHOLDER,
    EngineEvaluation,
    EngineStageStatus,
)
from nexus.engines.custom_engines import (
    BusinessEconomicQualityEngine,
    EconomicValueDiscoveryIndexEngine,
    FundamentalAccelerationIndexEngine,
    MarketNeglectIndexEngine,
)


@dataclass(frozen=True)
class BuyDiscoveryResult:
    """Long-side specific Stage 1 audit output — structurally separate from SELL forensics."""

    ticker: str
    company_name: str
    architecture_type: str
    status: EngineStageStatus
    composite_buy_score: None
    buy_signal: str
    value_trap_gate_required: bool
    constituent_evaluations: Tuple[EngineEvaluation, ...]
    readiness_pct: float
    stage2_methodology_note: str


class BuyEconomicValueEngine:
    """Orchestrator interface for BUY — Economic Value Discovery (Stage 1 scaffold)."""

    architecture_type = "LONG_SIDE_ECONOMIC_VALUE_DISCOVERY"

    def __init__(self) -> None:
        self.constituent_engines = (
            EconomicValueDiscoveryIndexEngine(),
            BusinessEconomicQualityEngine(),
            FundamentalAccelerationIndexEngine(),
            MarketNeglectIndexEngine(),
        )

    @property
    def engine_names(self) -> Tuple[str, ...]:
        return tuple(e.metadata.name for e in self.constituent_engines)

    def evaluate_company(self, row: pd.Series) -> BuyDiscoveryResult:
        """Audit BUY-side input readiness without computing any unverified score."""
        evals = tuple(engine.evaluate_company(row) for engine in self.constituent_engines)
        avg_readiness = (
            sum(ev.completeness.required_coverage_pct for ev in evals) / len(evals)
            if evals
            else 0.0
        )
        return BuyDiscoveryResult(
            ticker=str(row.get("ticker", "UNKNOWN")),
            company_name=str(row.get("company_name", "Unknown (Hypothetical)")),
            architecture_type=self.architecture_type,
            status=STAGE_1_FORMULA_STATUS,
            composite_buy_score=None,
            buy_signal=STAGE_1_SIGNAL_PLACEHOLDER,
            value_trap_gate_required=True,
            constituent_evaluations=evals,
            readiness_pct=round(avg_readiness, 1),
            stage2_methodology_note=(
                "Stage 2 will integrate Quantitative Value (Gray & Carlisle) screens with "
                "Economic Value Discovery, Business Economic Quality, Fundamental Acceleration, "
                "and Market Neglect formulas, gated by Value Trap Detection."
            ),
        )

    def universe_readiness_table(self, df: pd.DataFrame) -> List[Dict[str, object]]:
        """Summarize input readiness across BUY-side constituent engines."""
        return [engine.universe_readiness_summary(df) for engine in self.constituent_engines]
