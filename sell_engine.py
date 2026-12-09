"""Structurally distinct SELL — Financial Forensics engine interface.

Design principle:
- The SELL engine is an independent forensic accounting, earnings-quality, and
  financial-deterioration architecture.
- It does NOT simply reverse or negate the BUY economic value scoring formula.
- Stage 1 implements only the typed contract, forensic input readiness checks,
  and Stage 2 integration slots (zero invented formulas).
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
    CorporateSurvivalEngine,
    EarningsIllusionIndexEngine,
    FinancialDeteriorationVelocityEngine,
    ProfitCashDisconnectionEngine,
)


@dataclass(frozen=True)
class SellForensicsResult:
    """Short-side forensic Stage 1 audit output — structurally separate from BUY discovery."""

    ticker: str
    company_name: str
    architecture_type: str
    status: EngineStageStatus
    composite_forensic_risk_score: None
    forensic_alert_level: str
    accounting_audit_domains: Tuple[str, ...]
    constituent_evaluations: Tuple[EngineEvaluation, ...]
    readiness_pct: float
    stage2_methodology_note: str


class SellFinancialForensicsEngine:
    """Orchestrator interface for SELL — Financial Forensics (Stage 1 scaffold)."""

    architecture_type = "SHORT_SIDE_FINANCIAL_FORENSICS"
    accounting_audit_domains: Tuple[str, ...] = (
        "Accrual & Earnings Illusion Diagnostics",
        "Profit-to-Cash-Flow Disconnection",
        "Multi-Period Operating Deterioration Velocity",
        "Balance-Sheet Solvency & Survival Stress",
    )

    def __init__(self) -> None:
        self.constituent_engines = (
            EarningsIllusionIndexEngine(),
            ProfitCashDisconnectionEngine(),
            FinancialDeteriorationVelocityEngine(),
            CorporateSurvivalEngine(),
        )

    @property
    def engine_names(self) -> Tuple[str, ...]:
        return tuple(e.metadata.name for e in self.constituent_engines)

    def evaluate_company(self, row: pd.Series) -> SellForensicsResult:
        """Audit SELL-side forensic input readiness without computing any unverified score."""
        evals = tuple(engine.evaluate_company(row) for engine in self.constituent_engines)
        avg_readiness = (
            sum(ev.completeness.required_coverage_pct for ev in evals) / len(evals)
            if evals
            else 0.0
        )
        return SellForensicsResult(
            ticker=str(row.get("ticker", "UNKNOWN")),
            company_name=str(row.get("company_name", "Unknown (Hypothetical)")),
            architecture_type=self.architecture_type,
            status=STAGE_1_FORMULA_STATUS,
            composite_forensic_risk_score=None,
            forensic_alert_level=STAGE_1_SIGNAL_PLACEHOLDER,
            accounting_audit_domains=self.accounting_audit_domains,
            constituent_evaluations=evals,
            readiness_pct=round(avg_readiness, 1),
            stage2_methodology_note=(
                "Stage 2 will integrate forensic accounting diagnostics (Earnings Illusion, "
                "Profit-Cash Disconnection, Financial Deterioration Velocity, and Corporate "
                "Survival) using a dedicated short-side architecture independent of BUY scoring."
            ),
        )

    def universe_readiness_table(self, df: pd.DataFrame) -> List[Dict[str, object]]:
        """Summarize input readiness across SELL-side forensic constituent engines."""
        return [engine.universe_readiness_summary(df) for engine in self.constituent_engines]
