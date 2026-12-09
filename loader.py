"""Universe data loader, strict NaN preservation, coverage loaders, and interactive filtering."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

import pandas as pd

from nexus.config import (
    ANNUAL_STATEMENTS_CSV_PATH,
    COVERAGE_REPORT_CSV_PATH,
    COVERAGE_SUMMARY_JSON_PATH,
    EXCLUDED_COMPANIES_CSV_PATH,
    HYPOTHETICAL_UNIVERSE_CSV_PATH,
    UNIVERSE_CSV_PATH,
)
from nexus.data.schema import (
    FINANCIAL_STATEMENT_COLUMNS,
    HYPOTHETICAL_DATA_SOURCE,
    NUMERIC_COLUMNS,
    OPTIONAL_EXTENDED_NUMERIC_COLUMNS,
    REAL_DATA_SOURCE,
    REAL_DATA_SOURCES,
    REQUIRED_COLUMNS,
)


@dataclass(frozen=True)
class FilterState:
    """Interactive universe filters applied consistently across analytical views."""

    sectors: Tuple[str, ...] = ()
    regions: Tuple[str, ...] = ()
    market_cap_tiers: Tuple[str, ...] = ()
    stances: Tuple[str, ...] = ()
    min_completeness_pct: float = 0.0
    search_query: str = ""
    only_with_missing_values: bool = False


@dataclass(frozen=True)
class UniverseIntegritySummary:
    """Transparent data quality and missingness metrics for a universe slice."""

    total_companies: int
    hypothetical_companies: int
    real_companies: int
    all_explicitly_hypothetical: bool
    is_real_dataset: bool
    total_financial_cells: int
    missing_financial_cells: int
    overall_completeness_pct: float
    companies_with_any_missing: int
    companies_with_full_coverage: int
    sector_count: int
    region_count: int


def load_universe(csv_path: Optional[Path] = None) -> pd.DataFrame:
    """Load universe CSV strictly preserving all missing values as NaN.

    Never fills, imputes, or drops rows with missing financial values.
    """
    path = Path(csv_path) if csv_path is not None else UNIVERSE_CSV_PATH
    df = pd.read_csv(path, keep_default_na=True, na_values=["", "NA", "N/A", "null", "None"])

    missing_cols = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing_cols:
        raise ValueError(f"{path.name} is missing required schema columns: {missing_cols}")

    for col in NUMERIC_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    for col in OPTIONAL_EXTENDED_NUMERIC_COLUMNS:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    df["is_hypothetical"] = df["is_hypothetical"].astype(bool)
    return df


def load_hypothetical_universe() -> pd.DataFrame:
    """Load the isolated Stage 1 hypothetical testing dataset."""
    return load_universe(HYPOTHETICAL_UNIVERSE_CSV_PATH)


def load_annual_statements(csv_path: Optional[Path] = None) -> pd.DataFrame:
    """Load the local 5-year annual financial statements panel (strictly NaN-preserving)."""
    path = Path(csv_path) if csv_path is not None else ANNUAL_STATEMENTS_CSV_PATH
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path, keep_default_na=True, na_values=["", "NA", "N/A", "null", "None"])


def load_excluded_companies(csv_path: Optional[Path] = None) -> pd.DataFrame:
    """Load the local excluded companies audit log."""
    path = Path(csv_path) if csv_path is not None else EXCLUDED_COMPANIES_CSV_PATH
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path, keep_default_na=True, na_values=["", "NA", "N/A", "null", "None"])


def load_coverage_report(csv_path: Optional[Path] = None) -> pd.DataFrame:
    """Load the local field-level data coverage report CSV."""
    path = Path(csv_path) if csv_path is not None else COVERAGE_REPORT_CSV_PATH
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path)


def load_coverage_summary(json_path: Optional[Path] = None) -> Dict[str, Any]:
    """Load the local Stage 2A data coverage summary JSON."""
    path = Path(json_path) if json_path is not None else COVERAGE_SUMMARY_JSON_PATH
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def is_real_universe_df(df: pd.DataFrame) -> bool:
    """Return True if the dataframe represents real financial data (not hypothetical)."""
    if df.empty or "is_hypothetical" not in df.columns:
        return False
    return bool((~df["is_hypothetical"]).all())


def compute_row_completeness(df: pd.DataFrame) -> pd.Series:
    """Return per-company financial statement completeness percentage (0..100)."""
    cols = [c for c in FINANCIAL_STATEMENT_COLUMNS if c in df.columns]
    if not cols or len(df) == 0:
        return pd.Series(dtype="float64", index=df.index)
    return df[cols].notna().mean(axis=1) * 100.0


def compute_completeness_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """Return per-column non-null count, missing count, and completeness percentage."""
    rows = []
    total = len(df)
    for col in FINANCIAL_STATEMENT_COLUMNS:
        if col not in df.columns:
            continue
        missing = int(df[col].isna().sum())
        present = total - missing
        pct = (present / total * 100.0) if total > 0 else 0.0
        rows.append(
            {
                "column": col,
                "present_count": present,
                "missing_count": missing,
                "completeness_pct": round(pct, 1),
            }
        )
    return pd.DataFrame(rows)


def summarize_universe_integrity(df: pd.DataFrame) -> UniverseIntegritySummary:
    """Compute transparent coverage and missingness summary without mutating data."""
    total = len(df)
    hyp_count = int(df["is_hypothetical"].sum()) if "is_hypothetical" in df.columns else 0
    real_count = total - hyp_count
    all_hyp = bool(
        total > 0
        and hyp_count == total
        and (df["data_source"] == HYPOTHETICAL_DATA_SOURCE).all()
    )
    is_real = bool(
        total > 0
        and real_count == total
        and df["data_source"].isin(REAL_DATA_SOURCES).all()
    )

    fin_cols = [c for c in FINANCIAL_STATEMENT_COLUMNS if c in df.columns]
    total_cells = total * len(fin_cols)
    missing_cells = int(df[fin_cols].isna().sum().sum()) if total > 0 else 0
    completeness_pct = ((total_cells - missing_cells) / total_cells * 100.0) if total_cells > 0 else 0.0

    row_missing_any = df[fin_cols].isna().any(axis=1) if total > 0 else pd.Series(dtype=bool)
    with_missing = int(row_missing_any.sum()) if total > 0 else 0
    full_coverage = total - with_missing

    return UniverseIntegritySummary(
        total_companies=total,
        hypothetical_companies=hyp_count,
        real_companies=real_count,
        all_explicitly_hypothetical=all_hyp,
        is_real_dataset=is_real,
        total_financial_cells=total_cells,
        missing_financial_cells=missing_cells,
        overall_completeness_pct=round(completeness_pct, 1),
        companies_with_any_missing=with_missing,
        companies_with_full_coverage=full_coverage,
        sector_count=int(df["sector"].nunique()) if total > 0 else 0,
        region_count=int(df["region"].nunique()) if total > 0 else 0,
    )


def apply_filters(df: pd.DataFrame, filters: FilterState) -> pd.DataFrame:
    """Apply interactive FilterState to the universe without mutating or imputing values."""
    mask = pd.Series(True, index=df.index)

    if filters.sectors:
        mask &= df["sector"].isin(filters.sectors)
    if filters.regions:
        mask &= df["region"].isin(filters.regions)
    if filters.market_cap_tiers:
        mask &= df["market_cap_tier"].isin(filters.market_cap_tiers)
    if filters.stances:
        mask &= df["demo_hypothetical_stance"].isin(filters.stances)

    if filters.min_completeness_pct > 0.0:
        row_comp = compute_row_completeness(df)
        mask &= row_comp >= filters.min_completeness_pct

    if filters.only_with_missing_values:
        fin_cols = [c for c in FINANCIAL_STATEMENT_COLUMNS if c in df.columns]
        mask &= df[fin_cols].isna().any(axis=1)

    query = filters.search_query.strip().lower()
    if query:
        ticker_match = df["ticker"].astype(str).str.lower().str.contains(query, regex=False)
        name_match = df["company_name"].astype(str).str.lower().str.contains(query, regex=False)
        ind_match = df["industry"].astype(str).str.lower().str.contains(query, regex=False)
        mask &= ticker_match | name_match | ind_match

    return df.loc[mask].copy()
