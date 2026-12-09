"""Data integrity tests for NEXUS Stage 2A real financial dataset and isolated hypothetical test data."""

from __future__ import annotations

import pandas as pd

from nexus.data import (
    FINANCIAL_STATEMENT_COLUMNS,
    HYPOTHETICAL_DATA_SOURCE,
    REAL_DATA_SOURCES,
    REQUIRED_COLUMNS,
    FilterState,
    apply_filters,
    compute_completeness_matrix,
    load_annual_statements,
    load_coverage_report,
    load_coverage_summary,
    load_excluded_companies,
    load_hypothetical_universe,
    load_universe,
    summarize_universe_integrity,
)
from nexus.data.exclusions import BRP_EXCLUDED_TICKERS, check_post_fetch_exclusion


def test_real_universe_has_at_least_1000_eligible_operating_companies() -> None:
    df = load_universe()
    assert len(df) >= 1000, f"Expected >= 1,000 eligible real companies, got {len(df)}"
    for col in REQUIRED_COLUMNS:
        assert col in df.columns

    assert (~df["is_hypothetical"]).all(), "Real universe must have is_hypothetical=False"
    assert df["data_source"].isin(REAL_DATA_SOURCES).all()
    assert df["ticker"].is_unique, "Duplicate tickers found in real universe"
    assert df["latest_reporting_date"].notna().all()
    assert df["retrieval_date"].notna().all()
    assert df["reporting_currency"].notna().all()


def test_explicit_exclusions_enforced() -> None:
    df = load_universe()
    tickers = set(df["ticker"].astype(str).str.upper())

    # BRP Inc. strictly excluded
    assert tickers.isdisjoint(BRP_EXCLUDED_TICKERS)
    assert not df["company_name"].astype(str).str.lower().str.contains("brp inc").any()

    # Zero banks, insurance companies, REITs, ETFs, or funds in eligible universe
    for _, row in df.iterrows():
        reason = check_post_fetch_exclusion(
            ticker=str(row["ticker"]),
            company_name=str(row["company_name"]),
            quote_type="EQUITY",
            sector=str(row["sector"]),
            industry=str(row["industry"]),
        )
        assert reason is None, f"Excluded company leaked into universe: {row['ticker']} ({reason})"

    excluded_df = load_excluded_companies()
    assert not excluded_df.empty
    assert "exclusion_reason" in excluded_df.columns


def test_missing_financial_values_are_preserved_as_nan() -> None:
    df = load_universe()
    summary = summarize_universe_integrity(df)
    assert summary.total_companies >= 1000
    assert summary.is_real_dataset is True
    assert summary.all_explicitly_hypothetical is False
    assert summary.missing_financial_cells > 0
    assert summary.companies_with_any_missing > 0
    assert 0.0 < summary.overall_completeness_pct < 100.0

    matrix = compute_completeness_matrix(df)
    assert len(matrix) == len(FINANCIAL_STATEMENT_COLUMNS)
    assert int(matrix["missing_count"].sum()) == summary.missing_financial_cells

    cov_df = load_coverage_report()
    cov_summary = load_coverage_summary()
    assert not cov_df.empty
    assert cov_summary.get("eligible_companies") == len(df)
    assert cov_summary.get("data_access_limitations")


def test_annual_statements_panel_present_and_multi_year() -> None:
    df = load_universe()
    ann = load_annual_statements()
    assert not ann.empty
    assert set(ann["ticker"]).issubset(set(df["ticker"]))
    assert len(ann) >= len(df) * 2
    assert "fiscal_period_end" in ann.columns
    assert "reporting_currency" in ann.columns
    assert "retrieval_date" in ann.columns


def test_hypothetical_testing_data_kept_separate() -> None:
    hyp_df = load_hypothetical_universe()
    assert len(hyp_df) == 1000
    assert hyp_df["is_hypothetical"].all()
    assert (hyp_df["data_source"] == HYPOTHETICAL_DATA_SOURCE).all()
    assert hyp_df["ticker"].str.startswith("NX").all()


def test_filters_materially_change_results_without_imputing_nans() -> None:
    df = load_universe()
    filtered = apply_filters(
        df,
        FilterState(
            sectors=("Industrials",),
            min_completeness_pct=70.0,
        ),
    )
    assert 0 < len(filtered) < len(df)
    assert set(filtered["sector"]) == {"Industrials"}

    raw_sub = df.loc[filtered.index]
    pd.testing.assert_frame_equal(filtered.isna(), raw_sub.isna())


def test_final_data_review():
    from pathlib import Path
    root=Path(__file__).resolve().parents[1]
    df=load_universe(); ann=load_annual_statements()
    archive=pd.read_csv(root/'data/audit/excluded_snapshot_review.csv')
    history=pd.read_csv(root/'data/audit/historical_balance_sheet_review.csv')
    assert len(archive)==72 and len(history)==46
    assert set(df.ticker).isdisjoint(archive.ticker)
    assert not df.sector.eq('Financial Services').any()
    assert set(df.ticker).isdisjoint({'INVH','TRNO'})
    gap=(ann.total_assets_m-ann.total_liabilities_m-ann.shareholders_equity_m).abs()/ann.total_assets_m.where(ann.total_assets_m>0)
    assert not gap.gt(.10).any()
    keys=['ticker','fiscal_period_end']
    merged=history[keys].merge(ann,on=keys,how='left',validate='one_to_one')
    assert len(merged)==46 and merged.total_assets_m.isna().all()
    assert merged.total_liabilities_m.isna().all() and merged.shareholders_equity_m.isna().all()
    pd.testing.assert_frame_equal(df,load_universe(root/'data/real/universe_real.csv'))
    from nexus.engines.live import calculate
    scores=calculate(df,ann)
    for col in ['BUY score','SELL score']:
        assert scores[col].notna().sum()>=500
        assert scores[col].dropna().between(0,100).all()
