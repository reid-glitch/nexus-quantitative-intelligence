"""Typed contracts and abstract base classes for NEXUS Stage 2 analytical engines.

Stage 1 invariant:
- No financial formulas or model coefficients are invented or computed.
- Every engine evaluation returns score=None and status='AWAITING_STAGE_2_FORMULA'.
- Engines only inspect input availability (non-null counts) while preserving NaN values.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Dict, List, Literal, Optional, Tuple

import pandas as pd

EngineStageStatus = Literal["AWAITING_STAGE_2_FORMULA"]
EngineDirection = Literal["BUY_SIDE", "SELL_SIDE", "EXPECTATIONS", "RISK_AND_SURVIVAL"]

STAGE_1_FORMULA_STATUS: EngineStageStatus = "AWAITING_STAGE_2_FORMULA"
STAGE_1_SIGNAL_PLACEHOLDER = "UNCOMPUTED_STAGE_1"


@dataclass(frozen=True)
class EngineMetadata:
    """Declarative specification for a NEXUS analytical engine."""

    engine_id: str
    name: str
    direction: EngineDirection
    section_slug: str
    purpose: str
    required_inputs: Tuple[str, ...]
    optional_inputs: Tuple[str, ...]
    theoretical_lineage: str
    formula_status: EngineStageStatus = STAGE_1_FORMULA_STATUS
    formula_note: str = (
        "Formula intentionally omitted in Stage 1. Precise mathematical definition "
        "and coefficients will be supplied separately in Stage 2."
    )


@dataclass(frozen=True)
class DataCompletenessReport:
    """Transparent input availability audit for a single company or universe slice."""

    required_present: Tuple[str, ...]
    required_missing: Tuple[str, ...]
    optional_present: Tuple[str, ...]
    optional_missing: Tuple[str, ...]
    required_coverage_pct: float
    is_evaluable_when_stage2_enabled: bool


@dataclass(frozen=True)
class ExplainabilityPayload:
    """Seven-part institutional explainability contract for every NEXUS indication."""

    plain_english_conclusion: str
    financial_evidence: str
    industry_comparison: str
    formula_contributions: str
    historical_trends: str
    invalidation_risks: str
    data_completeness_and_limitations: str


@dataclass(frozen=True)
class EngineEvaluation:
    """Standardized Stage 1 output from any custom analytical engine."""

    engine_id: str
    engine_name: str
    ticker: str
    status: EngineStageStatus
    score: Optional[float]
    signal: str
    is_hypothetical_context: bool
    completeness: DataCompletenessReport
    explainability: ExplainabilityPayload


class BaseAnalyticalEngine(ABC):
    """Abstract base interface for all NEXUS custom analytical engines."""

    @property
    @abstractmethod
    def metadata(self) -> EngineMetadata:
        """Return static metadata and required input contract."""

    def audit_company_inputs(self, row: pd.Series) -> DataCompletenessReport:
        """Inspect which required and optional inputs are present vs. NaN (never imputes)."""
        meta = self.metadata
        req_present: List[str] = []
        req_missing: List[str] = []
        for col in meta.required_inputs:
            val = row.get(col, None)
            if pd.notna(val):
                req_present.append(col)
            else:
                req_missing.append(col)

        opt_present: List[str] = []
        opt_missing: List[str] = []
        for col in meta.optional_inputs:
            val = row.get(col, None)
            if pd.notna(val):
                opt_present.append(col)
            else:
                opt_missing.append(col)

        total_req = len(meta.required_inputs)
        cov_pct = (len(req_present) / total_req * 100.0) if total_req > 0 else 100.0

        return DataCompletenessReport(
            required_present=tuple(req_present),
            required_missing=tuple(req_missing),
            optional_present=tuple(opt_present),
            optional_missing=tuple(opt_missing),
            required_coverage_pct=round(cov_pct, 1),
            is_evaluable_when_stage2_enabled=len(req_missing) == 0,
        )

    def evaluate_company(self, row: pd.Series) -> EngineEvaluation:
        """Return a Stage 1 stub evaluation with zero invented formulas or coefficients."""
        meta = self.metadata
        completeness = self.audit_company_inputs(row)
        ticker = str(row.get("ticker", "UNKNOWN"))
        is_hyp = bool(row.get("is_hypothetical", True))
        missing_str = (
            ", ".join(completeness.required_missing)
            if completeness.required_missing
            else "None"
        )

        explainability = ExplainabilityPayload(
            plain_english_conclusion=(
                f"Stage 1 placeholder for {meta.name}: no live analytical score is computed "
                f"until Stage 2 mathematical formulas are supplied."
            ),
            financial_evidence=(
                f"Input readiness check only: {len(completeness.required_present)} of "
                f"{len(meta.required_inputs)} required fields are non-null in the current record."
            ),
            industry_comparison=(
                f"Industry peer benchmarking ({row.get('industry', 'N/A')}) will activate "
                f"once Stage 2 formulas are registered."
            ),
            formula_contributions=(
                "Awaiting Stage 2 mathematical specification. Zero formulas or coefficients "
                "have been invented."
            ),
            historical_trends=(
                "Multi-year historical trend decomposition is wired for Stage 2 evaluation."
            ),
            invalidation_risks=(
                "Thesis invalidation triggers will be populated once Stage 2 thresholds are provided."
            ),
            data_completeness_and_limitations=(
                f"Required input coverage: {completeness.required_coverage_pct:.1f}%. "
                f"Missing required fields (preserved as NaN): {missing_str}."
            ),
        )

        return EngineEvaluation(
            engine_id=meta.engine_id,
            engine_name=meta.name,
            ticker=ticker,
            status=STAGE_1_FORMULA_STATUS,
            score=None,
            signal=STAGE_1_SIGNAL_PLACEHOLDER,
            is_hypothetical_context=is_hyp,
            completeness=completeness,
            explainability=explainability,
        )

    def universe_readiness_summary(self, df: pd.DataFrame) -> Dict[str, object]:
        """Compute universe-wide input availability for this engine without imputing NaNs."""
        meta = self.metadata
        total = len(df)
        if total == 0:
            return {
                "engine_id": meta.engine_id,
                "engine_name": meta.name,
                "direction": meta.direction,
                "total_companies": 0,
                "evaluable_companies": 0,
                "readiness_pct": 0.0,
                "formula_status": meta.formula_status,
            }

        req_cols = [c for c in meta.required_inputs if c in df.columns]
        if len(req_cols) < len(meta.required_inputs):
            evaluable = 0
        else:
            evaluable = int(df[req_cols].notna().all(axis=1).sum())

        return {
            "engine_id": meta.engine_id,
            "engine_name": meta.name,
            "direction": meta.direction,
            "total_companies": total,
            "evaluable_companies": evaluable,
            "readiness_pct": round(evaluable / total * 100.0, 1),
            "formula_status": meta.formula_status,
        }
