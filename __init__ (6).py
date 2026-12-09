"""NEXUS modular financial engine interfaces (Stage 1 — zero invented formulas)."""

from nexus.engines.buy_engine import BuyDiscoveryResult, BuyEconomicValueEngine
from nexus.engines.contracts import (
    STAGE_1_FORMULA_STATUS,
    STAGE_1_SIGNAL_PLACEHOLDER,
    BaseAnalyticalEngine,
    DataCompletenessReport,
    EngineEvaluation,
    EngineMetadata,
    ExplainabilityPayload,
)
from nexus.engines.custom_engines import (
    ALL_CUSTOM_ENGINES,
    CUSTOM_ENGINE_REGISTRY,
    BusinessEconomicQualityEngine,
    CorporateSurvivalEngine,
    EarningsIllusionIndexEngine,
    EconomicValueDiscoveryIndexEngine,
    FinancialDeteriorationVelocityEngine,
    FundamentalAccelerationIndexEngine,
    InvestmentThesisFragilityIndexEngine,
    MarketExpectationGapEngine,
    MarketNeglectIndexEngine,
    ProfitCashDisconnectionEngine,
    evaluate_all_engines_for_company,
)
from nexus.engines.sell_engine import SellFinancialForensicsEngine, SellForensicsResult

__all__ = [
    "ALL_CUSTOM_ENGINES",
    "CUSTOM_ENGINE_REGISTRY",
    "STAGE_1_FORMULA_STATUS",
    "STAGE_1_SIGNAL_PLACEHOLDER",
    "BaseAnalyticalEngine",
    "BusinessEconomicQualityEngine",
    "BuyDiscoveryResult",
    "BuyEconomicValueEngine",
    "CorporateSurvivalEngine",
    "DataCompletenessReport",
    "EarningsIllusionIndexEngine",
    "EconomicValueDiscoveryIndexEngine",
    "EngineEvaluation",
    "EngineMetadata",
    "ExplainabilityPayload",
    "FinancialDeteriorationVelocityEngine",
    "FundamentalAccelerationIndexEngine",
    "InvestmentThesisFragilityIndexEngine",
    "MarketExpectationGapEngine",
    "MarketNeglectIndexEngine",
    "ProfitCashDisconnectionEngine",
    "SellFinancialForensicsEngine",
    "SellForensicsResult",
    "evaluate_all_engines_for_company",
]
