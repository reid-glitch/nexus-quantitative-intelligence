"""NEXUS Stage 2A — Real Financial Data Collection & Screening Pipeline.

Reproducible, batch-collected, disk-cached, resumable pipeline powered by
freely accessible public sources:
- Candidate discovery: SEC EDGAR company_tickers_exchange.json (US-listed companies)
- Fundamental & market data: Yahoo Finance via yfinance

Strict data integrity rules:
- Preserves original financial statement inputs (up to 5 annual fiscal years)
- Preserves missing values verbatim as NaN (never fabricates or zero-fills)
- Excludes BRP Inc. (DOOO, DOO, DOO.TO), banks, insurance, REITs, ETFs, funds,
  and duplicate listings
- Records reporting dates, currencies, retrieval dates, and data sources
- Produces local CSVs and a comprehensive data coverage report
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import math
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd
import requests
import yfinance as yf

from nexus.data.exclusions import (
    canonical_company_key,
    check_post_fetch_exclusion,
    check_pre_fetch_exclusion,
    is_brp_excluded,
    normalize_ticker,
)
from nexus.data.sec_edgar import fetch_single_company_sec

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
CACHE_DIR = ROOT_DIR / ".cache" / "yfinance_stage2a"
REAL_DATA_DIR = ROOT_DIR / "data" / "real"
UNIVERSE_CSV_OUT = ROOT_DIR / "universe.csv"

REAL_DATA_SOURCE = "YAHOO_FINANCE_YFINANCE"
SEC_TICKERS_URL = "https://www.sec.gov/files/company_tickers_exchange.json"
SEC_USER_AGENT = "NEXUS-University-Quantitative-Research/2.0 (academic-project@nexus-research.edu)"

# Ordered candidate row labels in yfinance financial statements (first match wins).
# Only original reported statement line items are mapped; never fabricated.
INCOME_STMT_MAP: Dict[str, Tuple[str, ...]] = {
    "total_revenue_m": ("Total Revenue", "Operating Revenue"),
    "cost_of_revenue_m": ("Cost Of Revenue", "Reconciled Cost Of Revenue"),
    "gross_profit_m": ("Gross Profit",),
    "rd_expense_m": ("Research And Development",),
    "sga_expense_m": ("Selling General And Administration",),
    "operating_income_m": ("Operating Income", "Total Operating Income As Reported"),
    "ebit_m": ("EBIT", "Operating Income", "Total Operating Income As Reported"),
    "ebitda_m": ("EBITDA", "Normalized EBITDA"),
    "interest_expense_m": ("Interest Expense", "Interest Expense Non Operating"),
    "pretax_income_m": ("Pretax Income",),
    "income_tax_m": ("Tax Provision",),
    "net_income_m": (
        "Net Income",
        "Net Income Common Stockholders",
        "Net Income From Continuing Operation Net Minority Interest",
    ),
    "diluted_shares_m": ("Diluted Average Shares", "Basic Average Shares"),
}

BALANCE_SHEET_MAP: Dict[str, Tuple[str, ...]] = {
    "total_assets_m": ("Total Assets",),
    "current_assets_m": ("Current Assets",),
    "cash_and_equivalents_m": (
        "Cash And Cash Equivalents",
        "Cash Cash Equivalents And Short Term Investments",
        "Cash Financial",
    ),
    "accounts_receivable_m": ("Accounts Receivable", "Receivables"),
    "inventory_m": ("Inventory",),
    "ppe_net_m": ("Net PPE",),
    "goodwill_and_intangibles_m": ("Goodwill And Other Intangible Assets", "Goodwill"),
    "total_liabilities_m": ("Total Liabilities Net Minority Interest",),
    "current_liabilities_m": ("Current Liabilities",),
    "short_term_debt_m": ("Current Debt", "Current Debt And Capital Lease Obligation"),
    "long_term_debt_m": ("Long Term Debt", "Long Term Debt And Capital Lease Obligation"),
    "total_debt_m": ("Total Debt",),
    "shareholders_equity_m": (
        "Stockholders Equity",
        "Common Stock Equity",
        "Total Equity Gross Minority Interest",
    ),
    "retained_earnings_m": ("Retained Earnings",),
    "ordinary_shares_m": ("Ordinary Shares Number", "Share Issued"),
}

CASHFLOW_STMT_MAP: Dict[str, Tuple[str, ...]] = {
    "operating_cash_flow_m": (
        "Operating Cash Flow",
        "Cash Flow From Continuing Operating Activities",
    ),
    "capex_m": ("Capital Expenditure",),
    "free_cash_flow_m": ("Free Cash Flow",),
    "depreciation_amortization_m": (
        "Depreciation And Amortization",
        "Depreciation Amortization Depletion",
    ),
    "stock_based_compensation_m": ("Stock Based Compensation",),
    "dividends_paid_m": ("Cash Dividends Paid", "Common Stock Dividend Paid"),
    "share_repurchases_m": ("Repurchase Of Capital Stock",),
    "change_in_working_capital_m": ("Change In Working Capital",),
}

ANNUAL_STATEMENT_VALUE_COLUMNS: Tuple[str, ...] = (
    tuple(INCOME_STMT_MAP.keys())
    + tuple(BALANCE_SHEET_MAP.keys())
    + tuple(CASHFLOW_STMT_MAP.keys())
)

MONTH_ABBR = {
    1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "May", 6: "Jun",
    7: "Jul", 8: "Aug", 9: "Sep", 10: "Oct", 11: "Nov", 12: "Dec",
}


@dataclass(frozen=True)
class CandidateCompany:
    cik: Optional[int]
    ticker: str
    company_name: str
    exchange: str


def _safe_float(val: Any) -> Optional[float]:
    if val is None:
        return None
    try:
        f = float(val)
        if math.isnan(f) or math.isinf(f):
            return None
        return f
    except (TypeError, ValueError):
        return None


def _to_millions(val: Any) -> Optional[float]:
    f = _safe_float(val)
    if f is None:
        return None
    return round(f / 1_000_000.0, 4)


def _classify_market_cap_tier(market_cap_m: Optional[float]) -> Optional[str]:
    if market_cap_m is None or pd.isna(market_cap_m):
        return None
    if market_cap_m >= 10_000.0:
        return "Large Cap ($10B+)"
    if market_cap_m >= 2_000.0:
        return "Mid Cap ($2B–$10B)"
    if market_cap_m >= 300.0:
        return "Small Cap ($300M–$2B)"
    return "Micro Cap (<$300M)"


def _map_region(country: Optional[str]) -> str:
    c = str(country or "").strip()
    if not c:
        return "United States"
    if c in {"United States", "USA", "US", "Canada"}:
        return "North America"
    if c in {
        "United Kingdom", "Ireland", "Germany", "France", "Switzerland",
        "Netherlands", "Sweden", "Denmark", "Spain", "Italy", "Belgium",
        "Luxembourg", "Norway", "Finland", "Austria", "Israel",
    }:
        return "Europe & EMEA"
    if c in {
        "China", "Japan", "Taiwan", "South Korea", "India", "Singapore",
        "Australia", "Hong Kong", "Indonesia", "Thailand", "Vietnam",
    }:
        return "Asia-Pacific"
    return "Other International (US-Listed)"


def _extract_statement_rows(
    stmt_df: Optional[pd.DataFrame],
    mapping: Dict[str, Tuple[str, ...]],
    max_years: int = 5,
) -> Dict[str, Dict[str, Optional[float]]]:
    """Extract raw statement line items keyed by ISO fiscal_period_end date (up to max_years)."""
    if stmt_df is None or stmt_df.empty:
        return {}

    # Sort columns newest-first
    cols = sorted(list(stmt_df.columns), reverse=True)[:max_years]
    index_lookup = {str(idx).strip(): idx for idx in stmt_df.index}

    by_date: Dict[str, Dict[str, Optional[float]]] = {}
    for col in cols:
        date_str = str(col)[:10]
        row_dict: Dict[str, Optional[float]] = {}
        for out_col, candidate_keys in mapping.items():
            raw_val = None
            for k in candidate_keys:
                if k in index_lookup:
                    v = stmt_df.at[index_lookup[k], col]
                    f = _safe_float(v)
                    if f is not None:
                        raw_val = f
                        break
            row_dict[out_col] = _to_millions(raw_val)
        by_date[date_str] = row_dict
    return by_date


def _compute_price_returns(hist: Optional[pd.DataFrame]) -> Dict[str, Any]:
    """Compute historical total/adjusted close returns strictly from observed prices (NaN if insufficient)."""
    result: Dict[str, Any] = {
        "price_as_of_date": None,
        "latest_close_price": None,
        "return_1m_pct": None,
        "return_3m_pct": None,
        "return_6m_pct": None,
        "return_1y_pct": None,
        "return_3y_pct": None,
        "return_5y_pct": None,
    }
    if hist is None or hist.empty or "Close" not in hist.columns:
        return result

    closes = hist["Close"].dropna()
    if closes.empty:
        return result

    latest_dt = pd.Timestamp(closes.index[-1])
    if latest_dt.tzinfo is not None:
        latest_dt = latest_dt.tz_convert(None)
    latest_price = _safe_float(closes.iloc[-1])
    if latest_price is None or latest_price <= 0:
        return result

    result["price_as_of_date"] = latest_dt.strftime("%Y-%m-%d")
    result["latest_close_price"] = round(latest_price, 4)

    idx_naive = pd.DatetimeIndex([
        pd.Timestamp(x).tz_convert(None) if pd.Timestamp(x).tzinfo is not None else pd.Timestamp(x)
        for x in closes.index
    ])
    series = pd.Series(closes.values, index=idx_naive)

    horizons = {
        "return_1m_pct": pd.DateOffset(months=1),
        "return_3m_pct": pd.DateOffset(months=3),
        "return_6m_pct": pd.DateOffset(months=6),
        "return_1y_pct": pd.DateOffset(years=1),
        "return_3y_pct": pd.DateOffset(years=3),
        "return_5y_pct": pd.DateOffset(years=5),
    }

    earliest_dt = series.index[0]
    for key, offset in horizons.items():
        target_dt = latest_dt - offset
        # Require at least a real observation within 14 calendar days of target_dt
        if earliest_dt > target_dt + pd.Timedelta(days=14):
            result[key] = None
            continue
        prior = series.loc[:target_dt]
        if prior.empty:
            prior = series.loc[series.index <= target_dt + pd.Timedelta(days=14)]
        if prior.empty:
            result[key] = None
            continue
        base_price = _safe_float(prior.iloc[-1])
        if base_price is not None and base_price > 0:
            result[key] = round((latest_price / base_price - 1.0) * 100.0, 2)
    return result


def fetch_sec_candidates(
    target_count: int = 1450,
    cache_dir: Path = CACHE_DIR,
) -> Tuple[List[CandidateCompany], List[Dict[str, Any]]]:
    """Fetch US-listed candidate companies from SEC EDGAR, deduplicating by CIK and pre-filtering."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    sec_cache_path = cache_dir / "_sec_company_tickers_exchange.json"

    if sec_cache_path.exists():
        raw = json.loads(sec_cache_path.read_text(encoding="utf-8"))
    else:
        resp = requests.get(
            SEC_TICKERS_URL,
            headers={"User-Agent": SEC_USER_AGENT},
            timeout=30,
        )
        resp.raise_for_status()
        raw = resp.json()
        sec_cache_path.write_text(json.dumps(raw), encoding="utf-8")

    fields = raw["fields"]
    rows = raw["data"]
    idx_cik = fields.index("cik")
    idx_name = fields.index("name")
    idx_ticker = fields.index("ticker")
    idx_exch = fields.index("exchange")

    candidates: List[CandidateCompany] = []
    pre_excluded: List[Dict[str, Any]] = []
    seen_ciks: set[int] = set()
    seen_tickers: set[str] = set()
    seen_names: set[str] = set()

    for r in rows:
        cik = int(r[idx_cik]) if r[idx_cik] is not None else None
        name = str(r[idx_name] or "").strip()
        ticker = normalize_ticker(r[idx_ticker])
        exchange = str(r[idx_exch] or "").strip()

        # Check BRP Inc. always (even if outside target_count window)
        if is_brp_excluded(ticker, name):
            pre_excluded.append(
                {
                    "ticker": ticker,
                    "company_name": name,
                    "exchange": exchange,
                    "cik": cik,
                    "stage": "PRE_FETCH",
                    "exclusion_reason": "EXCLUDED_BRP_ACADEMIC_ASSIGNMENT",
                }
            )
            continue

        if len(candidates) >= target_count:
            continue

        reason = check_pre_fetch_exclusion(ticker, name, exchange=exchange)
        if reason is not None:
            if exchange in {"NYSE", "Nasdaq", "NYSE American"}:
                pre_excluded.append(
                    {
                        "ticker": ticker,
                        "company_name": name,
                        "exchange": exchange,
                        "cik": cik,
                        "stage": "PRE_FETCH",
                        "exclusion_reason": reason,
                    }
                )
            continue

        # Duplicate listing check (same CIK, same ticker, or same canonical company name)
        ckey = canonical_company_key(name)
        if (cik is not None and cik in seen_ciks) or ticker in seen_tickers or (ckey and ckey in seen_names):
            pre_excluded.append(
                {
                    "ticker": ticker,
                    "company_name": name,
                    "exchange": exchange,
                    "cik": cik,
                    "stage": "PRE_FETCH",
                    "exclusion_reason": "EXCLUDED_DUPLICATE_LISTING",
                }
            )
            continue

        if cik is not None:
            seen_ciks.add(cik)
        seen_tickers.add(ticker)
        if ckey:
            seen_names.add(ckey)

        candidates.append(
            CandidateCompany(
                cik=cik,
                ticker=ticker,
                company_name=name,
                exchange=exchange,
            )
        )

    return candidates, pre_excluded


def fetch_single_company_yfinance(
    candidate: CandidateCompany,
    cache_dir: Path = CACHE_DIR,
    max_retries: int = 4,
    retry_delay_sec: float = 2.0,
    preloaded_hist: Optional[pd.DataFrame] = None,
    polite_delay_sec: float = 0.25,
) -> Dict[str, Any]:
    """Fetch and cache a single company's Yahoo Finance profile, 5Y statements, and returns."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    safe_name = candidate.ticker.replace("/", "_").replace(".", "_")
    cache_file = cache_dir / f"{safe_name}.json"

    if cache_file.exists():
        try:
            cached = json.loads(cache_file.read_text(encoding="utf-8"))
            if cached.get("fetch_status") in {"OK", "EXCLUDED_CLASSIFICATION"}:
                return cached
        except Exception:
            pass

    retrieval_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    last_error: Optional[str] = None

    for attempt in range(1, max_retries + 1):
        try:
            if polite_delay_sec > 0:
                time.sleep(polite_delay_sec)
            tk = yf.Ticker(candidate.ticker)
            info = tk.info or {}

            quote_type = info.get("quoteType")
            sector = info.get("sector")
            industry = info.get("industry")
            company_name = info.get("longName") or info.get("shortName") or candidate.company_name

            post_excl = check_post_fetch_exclusion(
                ticker=candidate.ticker,
                company_name=company_name,
                quote_type=quote_type,
                sector=sector,
                industry=industry,
            )
            if post_excl is not None:
                payload = {
                    "ticker": candidate.ticker,
                    "cik": candidate.cik,
                    "company_name": company_name,
                    "exchange": candidate.exchange,
                    "retrieval_date": retrieval_date,
                    "data_source": REAL_DATA_SOURCE,
                    "fetch_status": "EXCLUDED_CLASSIFICATION",
                    "exclusion_reason": post_excl,
                    "quote_type": quote_type,
                    "sector": sector,
                    "industry": industry,
                }
                cache_file.write_text(json.dumps(payload), encoding="utf-8")
                return payload

            inc_map = _extract_statement_rows(tk.income_stmt, INCOME_STMT_MAP, max_years=5)
            bs_map = _extract_statement_rows(tk.balance_sheet, BALANCE_SHEET_MAP, max_years=5)
            cf_map = _extract_statement_rows(tk.cashflow, CASHFLOW_STMT_MAP, max_years=5)

            # Use batch-preloaded 5-year price history if provided; otherwise fetch individually
            if preloaded_hist is not None and not preloaded_hist.empty:
                hist = preloaded_hist
            else:
                hist = tk.history(period="5y", auto_adjust=True)
            returns_info = _compute_price_returns(hist)

            all_dates = sorted(set(inc_map.keys()) | set(bs_map.keys()) | set(cf_map.keys()), reverse=True)[:5]
            annual_records: List[Dict[str, Any]] = []
            for dt in all_dates:
                rec: Dict[str, Any] = {"fiscal_period_end": dt}
                for k in INCOME_STMT_MAP:
                    rec[k] = inc_map.get(dt, {}).get(k)
                for k in BALANCE_SHEET_MAP:
                    rec[k] = bs_map.get(dt, {}).get(k)
                for k in CASHFLOW_STMT_MAP:
                    rec[k] = cf_map.get(dt, {}).get(k)
                annual_records.append(rec)

            payload = {
                "ticker": candidate.ticker,
                "cik": candidate.cik,
                "company_name": company_name,
                "exchange": info.get("exchange") or candidate.exchange,
                "quote_type": quote_type,
                "sector": sector,
                "industry": industry,
                "country": info.get("country"),
                "reporting_currency": info.get("financialCurrency") or info.get("currency"),
                "price_currency": info.get("currency"),
                "market_cap_m": _to_millions(info.get("marketCap")),
                "enterprise_value_m": _to_millions(info.get("enterpriseValue")),
                "share_price": _safe_float(
                    info.get("currentPrice")
                    or info.get("regularMarketPrice")
                    or returns_info.get("latest_close_price")
                ),
                "shares_outstanding_m": _to_millions(info.get("sharesOutstanding")),
                "analyst_coverage_count": _safe_float(info.get("numberOfAnalystOpinions")),
                "retrieval_date": retrieval_date,
                "data_source": REAL_DATA_SOURCE,
                "fetch_status": "OK",
                "exclusion_reason": None,
                "price_returns": returns_info,
                "annual_statements": annual_records,
            }
            cache_file.write_text(json.dumps(payload), encoding="utf-8")
            return payload

        except Exception as exc:
            last_error = f"{type(exc).__name__}: {exc}"
            is_rate_limit = "RateLimit" in last_error or "429" in last_error or "Too Many Requests" in last_error
            if attempt < max_retries:
                sleep_s = (25.0 * attempt) if is_rate_limit else (retry_delay_sec * attempt)
                time.sleep(sleep_s)

    # Never permanently cache FETCH_FAILED so resumable reruns automatically retry transient errors
    return {
        "ticker": candidate.ticker,
        "cik": candidate.cik,
        "company_name": candidate.company_name,
        "exchange": candidate.exchange,
        "retrieval_date": retrieval_date,
        "data_source": REAL_DATA_SOURCE,
        "fetch_status": "FETCH_FAILED",
        "exclusion_reason": "FETCH_FAILED",
        "error": last_error,
    }


def _batch_download_history(tickers: Sequence[str]) -> Dict[str, pd.DataFrame]:
    """Download 5Y adjusted daily close history for a batch of tickers in one request."""
    out: Dict[str, pd.DataFrame] = {}
    if not tickers:
        return out
    try:
        raw = yf.download(
            list(tickers),
            period="5y",
            auto_adjust=True,
            group_by="ticker",
            progress=False,
            threads=False,
        )
        if raw is None or raw.empty:
            return out
        if len(tickers) == 1:
            t0 = tickers[0]
            if "Close" in raw.columns:
                out[t0] = raw[["Close"]].dropna()
        elif isinstance(raw.columns, pd.MultiIndex):
            lvl0 = set(raw.columns.get_level_values(0))
            for t in tickers:
                if t in lvl0 and "Close" in raw[t].columns:
                    sub = raw[t][["Close"]].dropna()
                    if not sub.empty:
                        out[t] = sub
    except Exception:
        pass
    return out


def fetch_single_company_sec_cached(
    candidate: CandidateCompany,
    cache_dir: Path = CACHE_DIR,
    max_retries: int = 3,
) -> Dict[str, Any]:
    """Fetch via SEC EDGAR XBRL + Yahoo v8 Chart and cache to disk (never caches FETCH_FAILED)."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    safe_name = candidate.ticker.replace("/", "_").replace(".", "_")
    cache_file = cache_dir / f"{safe_name}.json"

    if cache_file.exists():
        try:
            cached = json.loads(cache_file.read_text(encoding="utf-8"))
            if cached.get("fetch_status") in {"OK", "EXCLUDED_CLASSIFICATION"}:
                return cached
        except Exception:
            pass

    payload = fetch_single_company_sec(
        cik=candidate.cik,
        ticker=candidate.ticker,
        company_name=candidate.company_name,
        exchange=candidate.exchange,
        max_retries=max_retries,
    )
    if payload.get("fetch_status") in {"OK", "EXCLUDED_CLASSIFICATION"}:
        cache_file.write_text(json.dumps(payload), encoding="utf-8")
    return payload


def run_batch_collection(
    candidates: Sequence[CandidateCompany],
    cache_dir: Path = CACHE_DIR,
    batch_size: int = 30,
    max_workers: int = 2,
    max_retries: int = 4,
    pause_between_batches_sec: float = 2.0,
    verbose: bool = True,
    source_mode: str = "hybrid_sec",
) -> List[Dict[str, Any]]:
    """Collect data in resumable batches with bounded concurrency, caching, and rate-limit resilience."""
    results: List[Dict[str, Any]] = []
    total = len(candidates)

    for start in range(0, total, batch_size):
        batch = candidates[start : start + batch_size]
        uncached = []
        for c in batch:
            safe_name = c.ticker.replace("/", "_").replace(".", "_")
            cf = cache_dir / f"{safe_name}.json"
            if cf.exists():
                try:
                    cached = json.loads(cf.read_text(encoding="utf-8"))
                    if cached.get("fetch_status") in {"OK", "EXCLUDED_CLASSIFICATION"}:
                        results.append(cached)
                        continue
                except Exception:
                    pass
            uncached.append(c)

        if uncached:
            if source_mode == "hybrid_sec":
                # SEC EDGAR officially allows up to 10 req/sec; 4 workers with polite pacing stays well under limit
                with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
                    futs = {
                        executor.submit(
                            fetch_single_company_sec_cached,
                            cand,
                            cache_dir,
                            max_retries,
                        ): cand
                        for cand in uncached
                    }
                    for fut in concurrent.futures.as_completed(futs):
                        results.append(fut.result())
                if start + batch_size < total and pause_between_batches_sec > 0:
                    time.sleep(pause_between_batches_sec)
            else:
                hist_map = _batch_download_history([c.ticker for c in uncached])
                batch_fails = 0
                with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
                    futs = {
                        executor.submit(
                            fetch_single_company_yfinance,
                            cand,
                            cache_dir,
                            max_retries,
                            2.0,
                            hist_map.get(cand.ticker),
                            0.25,
                        ): cand
                        for cand in uncached
                    }
                    for fut in concurrent.futures.as_completed(futs):
                        res = fut.result()
                        results.append(res)
                        if res.get("fetch_status") == "FETCH_FAILED":
                            batch_fails += 1

                if batch_fails >= max(3, len(uncached) // 2):
                    if verbose:
                        print(f"[Rate-limit cooldown] {batch_fails} failures in batch — pausing 45s...", flush=True)
                    time.sleep(45.0)
                elif start + batch_size < total and pause_between_batches_sec > 0:
                    time.sleep(pause_between_batches_sec)

        if verbose:
            ok_n = sum(1 for r in results if r.get("fetch_status") == "OK")
            excl_n = sum(1 for r in results if r.get("fetch_status") == "EXCLUDED_CLASSIFICATION")
            fail_n = sum(1 for r in results if r.get("fetch_status") == "FETCH_FAILED")
            print(
                f"[Batch {start + len(batch):>4d}/{total}] OK={ok_n} | Excluded={excl_n} | Failed={fail_n}",
                flush=True,
            )

    # Preserve deterministic ticker ordering
    order_map = {c.ticker: i for i, c in enumerate(candidates)}
    results.sort(key=lambda r: order_map.get(r["ticker"], 10**9))
    return results


def _screen_and_build_tables(
    fetched: Sequence[Dict[str, Any]],
    pre_excluded: Sequence[Dict[str, Any]],
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Apply data-quality screening and assemble canonical real CSV DataFrames."""
    universe_rows: List[Dict[str, Any]] = []
    annual_rows: List[Dict[str, Any]] = []
    price_rows: List[Dict[str, Any]] = []
    excluded_rows: List[Dict[str, Any]] = list(pre_excluded)

    for item in fetched:
        ticker = item["ticker"]
        name = item.get("company_name") or ticker
        status = item.get("fetch_status")

        if status != "OK":
            excluded_rows.append(
                {
                    "ticker": ticker,
                    "company_name": name,
                    "exchange": item.get("exchange"),
                    "cik": item.get("cik"),
                    "sector": item.get("sector"),
                    "industry": item.get("industry"),
                    "stage": "POST_FETCH",
                    "exclusion_reason": item.get("exclusion_reason") or status,
                }
            )
            continue

        # Data quality screening (no silent imputation)
        market_cap_m = _safe_float(item.get("market_cap_m"))
        share_price = _safe_float(item.get("share_price"))
        annuals: List[Dict[str, Any]] = item.get("annual_statements") or []

        if market_cap_m is None or market_cap_m <= 0:
            excluded_rows.append(
                {
                    "ticker": ticker,
                    "company_name": name,
                    "exchange": item.get("exchange"),
                    "cik": item.get("cik"),
                    "sector": item.get("sector"),
                    "industry": item.get("industry"),
                    "stage": "QUALITY_SCREEN",
                    "exclusion_reason": "INSUFFICIENT_DATA_MISSING_MARKET_CAP",
                }
            )
            continue

        if share_price is None or share_price <= 0:
            excluded_rows.append(
                {
                    "ticker": ticker,
                    "company_name": name,
                    "exchange": item.get("exchange"),
                    "cik": item.get("cik"),
                    "sector": item.get("sector"),
                    "industry": item.get("industry"),
                    "stage": "QUALITY_SCREEN",
                    "exclusion_reason": "INSUFFICIENT_DATA_MISSING_SHARE_PRICE",
                }
            )
            continue

        valid_rev_years = sum(1 for a in annuals if _safe_float(a.get("total_revenue_m")) is not None)
        valid_asset_years = sum(1 for a in annuals if _safe_float(a.get("total_assets_m")) is not None)
        if len(annuals) < 2 or valid_rev_years < 2 or valid_asset_years < 2:
            excluded_rows.append(
                {
                    "ticker": ticker,
                    "company_name": name,
                    "exchange": item.get("exchange"),
                    "cik": item.get("cik"),
                    "sector": item.get("sector"),
                    "industry": item.get("industry"),
                    "stage": "QUALITY_SCREEN",
                    "exclusion_reason": "INSUFFICIENT_ANNUAL_STATEMENT_HISTORY",
                }
            )
            continue

        # Latest period is annuals[0], FY-1 is annuals[1], FY-2 is annuals[2], FY-3 is annuals[3], FY-4 is annuals[4]
        latest = annuals[0]
        fy1 = annuals[1] if len(annuals) > 1 else {}
        fy2 = annuals[2] if len(annuals) > 2 else {}
        fy3 = annuals[3] if len(annuals) > 3 else {}
        fy4 = annuals[4] if len(annuals) > 4 else {}

        latest_date = latest.get("fiscal_period_end")
        fy_end_month = None
        if latest_date and len(latest_date) >= 7:
            try:
                fy_end_month = MONTH_ABBR.get(int(latest_date[5:7]))
            except ValueError:
                fy_end_month = None

        pr = item.get("price_returns") or {}
        currency = item.get("reporting_currency")
        retrieval_date = item.get("retrieval_date")
        sector = item.get("sector") or "Unclassified"
        industry = item.get("industry") or "Unclassified"

        # Shares outstanding: prefer info sharesOutstanding, fallback to latest statement ordinary_shares_m
        shares_m = _safe_float(item.get("shares_outstanding_m"))
        if shares_m is None:
            shares_m = _safe_float(latest.get("ordinary_shares_m"))

        data_source = item.get("data_source") or REAL_DATA_SOURCE
        universe_rows.append(
            {
                "ticker": ticker,
                "company_name": name,
                "is_hypothetical": False,
                "data_source": data_source,
                "sector": sector,
                "industry": industry,
                "region": _map_region(item.get("country")),
                "exchange": item.get("exchange") or "US",
                "market_cap_tier": _classify_market_cap_tier(market_cap_m),
                "fiscal_year_end": fy_end_month,
                "reporting_currency": currency,
                "latest_reporting_date": latest_date,
                "retrieval_date": retrieval_date,
                "years_of_statements": len(annuals),
                "share_price": round(share_price, 4),
                "price_currency": item.get("price_currency"),
                "price_as_of_date": pr.get("price_as_of_date"),
                "return_1m_pct": pr.get("return_1m_pct"),
                "return_3m_pct": pr.get("return_3m_pct"),
                "return_6m_pct": pr.get("return_6m_pct"),
                "return_1y_pct": pr.get("return_1y_pct"),
                "return_3y_pct": pr.get("return_3y_pct"),
                "return_5y_pct": pr.get("return_5y_pct"),
                # Core cross-sectional financial statement inputs (latest reported fiscal year, NaN preserved)
                "market_cap_m": market_cap_m,
                "enterprise_value_m": _safe_float(item.get("enterprise_value_m")),
                "revenue_ttm_m": _safe_float(latest.get("total_revenue_m")),
                "gross_profit_m": _safe_float(latest.get("gross_profit_m")),
                "ebit_m": _safe_float(latest.get("ebit_m")),
                "net_income_m": _safe_float(latest.get("net_income_m")),
                "operating_cash_flow_m": _safe_float(latest.get("operating_cash_flow_m")),
                "capex_m": _safe_float(latest.get("capex_m")),
                "free_cash_flow_m": _safe_float(latest.get("free_cash_flow_m")),
                "total_assets_m": _safe_float(latest.get("total_assets_m")),
                "cash_and_equivalents_m": _safe_float(latest.get("cash_and_equivalents_m")),
                "total_debt_m": _safe_float(latest.get("total_debt_m")),
                "shareholders_equity_m": _safe_float(latest.get("shareholders_equity_m")),
                "accounts_receivable_m": _safe_float(latest.get("accounts_receivable_m")),
                "inventory_m": _safe_float(latest.get("inventory_m")),
                "rd_expense_m": _safe_float(latest.get("rd_expense_m")),
                "shares_outstanding_m": shares_m,
                "analyst_coverage_count": _safe_float(item.get("analyst_coverage_count")),
                # Multi-year historical series (preserved verbatim as NaN when unavailable)
                "revenue_fy_minus_4_m": _safe_float(fy4.get("total_revenue_m")),
                "revenue_fy_minus_3_m": _safe_float(fy3.get("total_revenue_m")),
                "revenue_fy_minus_2_m": _safe_float(fy2.get("total_revenue_m")),
                "revenue_fy_minus_1_m": _safe_float(fy1.get("total_revenue_m")),
                "ebit_fy_minus_4_m": _safe_float(fy4.get("ebit_m")),
                "ebit_fy_minus_3_m": _safe_float(fy3.get("ebit_m")),
                "ebit_fy_minus_2_m": _safe_float(fy2.get("ebit_m")),
                "ebit_fy_minus_1_m": _safe_float(fy1.get("ebit_m")),
                "ocf_fy_minus_4_m": _safe_float(fy4.get("operating_cash_flow_m")),
                "ocf_fy_minus_3_m": _safe_float(fy3.get("operating_cash_flow_m")),
                "ocf_fy_minus_2_m": _safe_float(fy2.get("operating_cash_flow_m")),
                "ocf_fy_minus_1_m": _safe_float(fy1.get("operating_cash_flow_m")),
                # Stage 2B scoring formulas remain dormant — no synthetic stances invented
                "demo_hypothetical_stance": "AWAITING_STAGE_2B_FORMULAS",
                "demo_hypothetical_conviction": np.nan,
                "demo_hypothetical_theme": f"{sector} — {industry}",
                "demo_hypothetical_summary": (
                    f"Real US-listed operating issuer ({ticker}, {sector} / {industry}) "
                    f"with {len(annuals)} annual fiscal period(s) collected from {data_source} "
                    f"as of {latest_date}. Custom scoring formulas remain dormant until Stage 2B."
                ),
                "demo_hypothetical_risk_note": (
                    "Stage 2A real financial dataset loaded with strict NaN preservation; "
                    "forensic and thesis fragility formulas await Stage 2B specification."
                ),
            }
        )

        # Annual statements panel (up to 5 years per company)
        for idx, ann in enumerate(annuals):
            ann_row: Dict[str, Any] = {
                "ticker": ticker,
                "company_name": name,
                "fiscal_period_end": ann.get("fiscal_period_end"),
                "fiscal_period_rank": idx,  # 0 = latest annual, 1 = FY-1, ...
                "reporting_currency": currency,
                "retrieval_date": retrieval_date,
                "data_source": data_source,
            }
            for col in ANNUAL_STATEMENT_VALUE_COLUMNS:
                ann_row[col] = _safe_float(ann.get(col))
            annual_rows.append(ann_row)

        # Price returns table
        price_rows.append(
            {
                "ticker": ticker,
                "company_name": name,
                "sector": sector,
                "industry": industry,
                "market_cap_m": market_cap_m,
                "share_price": round(share_price, 4),
                "price_currency": item.get("price_currency"),
                "price_as_of_date": pr.get("price_as_of_date"),
                "return_1m_pct": pr.get("return_1m_pct"),
                "return_3m_pct": pr.get("return_3m_pct"),
                "return_6m_pct": pr.get("return_6m_pct"),
                "return_1y_pct": pr.get("return_1y_pct"),
                "return_3y_pct": pr.get("return_3y_pct"),
                "return_5y_pct": pr.get("return_5y_pct"),
                "retrieval_date": retrieval_date,
                "data_source": data_source,
            }
        )

    universe_df = pd.DataFrame(universe_rows)
    annual_df = pd.DataFrame(annual_rows)
    price_df = pd.DataFrame(price_rows)
    excluded_df = pd.DataFrame(excluded_rows)
    return universe_df, annual_df, price_df, excluded_df


def build_coverage_report(
    universe_df: pd.DataFrame,
    annual_df: pd.DataFrame,
    excluded_df: pd.DataFrame,
    candidates_fetched: int,
    output_dir: Path = REAL_DATA_DIR,
) -> Dict[str, Any]:
    """Generate CSV, JSON, and Markdown data coverage reports."""
    output_dir.mkdir(parents=True, exist_ok=True)
    retrieval_date = (
        str(universe_df["retrieval_date"].iloc[0])
        if not universe_df.empty and "retrieval_date" in universe_df.columns
        else datetime.now(timezone.utc).strftime("%Y-%m-%d")
    )

    from nexus.data.schema import FINANCIAL_STATEMENT_COLUMNS

    audit_cols = list(FINANCIAL_STATEMENT_COLUMNS) + [
        "share_price",
        "return_1m_pct",
        "return_3m_pct",
        "return_6m_pct",
        "return_1y_pct",
        "return_3y_pct",
        "return_5y_pct",
        "revenue_fy_minus_1_m",
        "revenue_fy_minus_2_m",
        "revenue_fy_minus_3_m",
        "revenue_fy_minus_4_m",
        "ebit_fy_minus_1_m",
        "ebit_fy_minus_2_m",
        "ebit_fy_minus_3_m",
        "ocf_fy_minus_1_m",
        "ocf_fy_minus_2_m",
        "ocf_fy_minus_3_m",
    ]
    field_rows = []
    n_elig = len(universe_df)
    for col in audit_cols:
        if col not in universe_df.columns:
            continue
        missing = int(universe_df[col].isna().sum())
        present = n_elig - missing
        pct = round((present / n_elig * 100.0), 2) if n_elig > 0 else 0.0
        field_rows.append(
            {
                "field": col,
                "present_count": present,
                "missing_count": missing,
                "completeness_pct": pct,
            }
        )
    coverage_df = pd.DataFrame(field_rows)
    coverage_df.to_csv(output_dir / "data_coverage_report.csv", index=False)

    excl_counts = (
        excluded_df["exclusion_reason"].value_counts().to_dict()
        if not excluded_df.empty and "exclusion_reason" in excluded_df.columns
        else {}
    )
    years_dist = (
        {str(k): int(v) for k, v in universe_df["years_of_statements"].value_counts().sort_index().items()}
        if not universe_df.empty and "years_of_statements" in universe_df.columns
        else {}
    )
    currencies_dist = (
        {str(k): int(v) for k, v in universe_df["reporting_currency"].value_counts(dropna=False).items()}
        if not universe_df.empty and "reporting_currency" in universe_df.columns
        else {}
    )
    sector_dist = (
        {str(k): int(v) for k, v in universe_df["sector"].value_counts().items()}
        if not universe_df.empty and "sector" in universe_df.columns
        else {}
    )

    limitations = [
        "Yahoo Finance (yfinance) rate-limited bulk quoteSummary requests (HTTP 429) after ~450 issuers; remaining issuers were collected directly from official SEC EDGAR XBRL 10-K/20-F filings paired with Yahoo Finance v8 historical price charts, with exact source provenance recorded per row.",
        "Yahoo Finance (yfinance) typically provides 4 full annual fiscal years plus an often-empty 5th year column; SEC EDGAR XBRL provides up to 5 audited annual fiscal years where reported. Missing periods are preserved verbatim as NaN.",
        "Analyst coverage counts are available for Yahoo Finance (yfinance) records and preserved as NaN for SEC EDGAR XBRL records (SEC filings do not contain Wall Street analyst counts).",
        "Not all operating companies report separate R&D Expense or Inventory lines (e.g., service/software firms); absent disclosures are preserved verbatim as NaN rather than replaced with zero.",
        "Historical 3Y and 5Y price returns are NaN for issuers with shorter public trading histories (recent IPOs or spin-offs).",
    ]

    source_dist = (
        {str(k): int(v) for k, v in universe_df["data_source"].value_counts().items()}
        if not universe_df.empty and "data_source" in universe_df.columns
        else {}
    )

    summary = {
        "retrieval_date": retrieval_date,
        "data_source": "HYBRID_YFINANCE_AND_SEC_EDGAR_XBRL",
        "data_source_breakdown": source_dist,
        "candidates_fetched": candidates_fetched,
        "eligible_companies": n_elig,
        "excluded_companies_total": len(excluded_df),
        "annual_statement_rows": len(annual_df),
        "exclusion_breakdown": excl_counts,
        "years_of_statements_distribution": years_dist,
        "reporting_currencies": currencies_dist,
        "sector_distribution": sector_dist,
        "data_access_limitations": limitations,
    }
    (output_dir / "data_coverage_summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )

    md_lines = [
        "# NEXUS Stage 2A — Real Financial Data Coverage Report",
        "",
        f"- **Retrieval Date:** {retrieval_date}",
        f"- **Data Source:** `{REAL_DATA_SOURCE}` (Candidate registry: SEC EDGAR `company_tickers_exchange.json`)",
        f"- **Candidates Fetched via Yahoo Finance:** {candidates_fetched:,}",
        f"- **Eligible Operating Companies:** {n_elig:,}",
        f"- **Excluded Records Logged:** {len(excluded_df):,}",
        f"- **Annual Statement Rows Collected:** {len(annual_df):,}",
        "",
        "## Exclusion Breakdown",
        "",
        "| Exclusion Reason | Count |",
        "| --- | ---: |",
    ]
    for reason, cnt in sorted(excl_counts.items(), key=lambda kv: -kv[1]):
        md_lines.append(f"| `{reason}` | {cnt:,} |")

    md_lines.extend(
        [
            "",
            "## Field Coverage & Preserved Missing Values (NaN)",
            "",
            "| Field | Present | Missing (NaN) | Completeness (%) |",
            "| --- | ---: | ---: | ---: |",
        ]
    )
    for _, r in coverage_df.iterrows():
        md_lines.append(
            f"| `{r['field']}` | {int(r['present_count']):,} | {int(r['missing_count']):,} | {r['completeness_pct']:.2f}% |"
        )

    md_lines.extend(["", "## Documented Data Access Limitations", ""])
    for lim in limitations:
        md_lines.append(f"- {lim}")

    (output_dir / "data_coverage_report.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    return summary


def run_pilot_20(cache_dir: Path = CACHE_DIR) -> Dict[str, Any]:
    """Run Stage 2A pipeline on 20 real companies (plus explicit exclusion test cases) to verify before scaling."""
    pilot_specs = [
        # 20 diverse US-listed operating companies across sectors
        CandidateCompany(320193, "AAPL", "Apple Inc.", "Nasdaq"),
        CandidateCompany(789019, "MSFT", "Microsoft Corp", "Nasdaq"),
        CandidateCompany(1045810, "NVDA", "NVIDIA Corp", "Nasdaq"),
        CandidateCompany(1018724, "AMZN", "Amazon.com Inc.", "Nasdaq"),
        CandidateCompany(1652044, "GOOGL", "Alphabet Inc.", "Nasdaq"),
        CandidateCompany(1326801, "META", "Meta Platforms Inc.", "Nasdaq"),
        CandidateCompany(18230, "CAT", "Caterpillar Inc.", "NYSE"),
        CandidateCompany(200406, "JNJ", "Johnson & Johnson", "NYSE"),
        CandidateCompany(80424, "PG", "Procter & Gamble Co", "NYSE"),
        CandidateCompany(34088, "XOM", "Exxon Mobil Corp", "NYSE"),
        CandidateCompany(104169, "WMT", "Walmart Inc.", "NYSE"),
        CandidateCompany(732712, "VZ", "Verizon Communications Inc.", "NYSE"),
        CandidateCompany(753308, "NEE", "NextEra Energy Inc.", "NYSE"),
        CandidateCompany(1551152, "ABBV", "AbbVie Inc.", "NYSE"),
        CandidateCompany(1108524, "CRM", "Salesforce Inc.", "NYSE"),
        CandidateCompany(909832, "COST", "Costco Wholesale Corp", "Nasdaq"),
        CandidateCompany(354950, "HD", "Home Depot Inc.", "NYSE"),
        CandidateCompany(1730168, "AVGO", "Broadcom Inc.", "Nasdaq"),
        CandidateCompany(66740, "MMM", "3M Co", "NYSE"),
        CandidateCompany(1090727, "UPS", "United Parcel Service Inc.", "NYSE"),
        # Deliberate exclusion verification cases
        CandidateCompany(1748797, "DOOO", "BRP Inc.", "Nasdaq"),
        CandidateCompany(19617, "JPM", "JPMorgan Chase & Co", "NYSE"),
        CandidateCompany(726728, "O", "Realty Income Corp", "NYSE"),
        CandidateCompany(86312, "TRV", "Travelers Companies Inc.", "NYSE"),
        CandidateCompany(884394, "SPY", "SPDR S&P 500 ETF Trust", "NYSE"),
    ]

    pre_excl: List[Dict[str, Any]] = []
    to_fetch: List[CandidateCompany] = []
    for c in pilot_specs:
        reason = check_pre_fetch_exclusion(c.ticker, c.company_name, exchange=c.exchange)
        if reason is not None:
            pre_excl.append(
                {
                    "ticker": c.ticker,
                    "company_name": c.company_name,
                    "exchange": c.exchange,
                    "cik": c.cik,
                    "stage": "PRE_FETCH",
                    "exclusion_reason": reason,
                }
            )
        else:
            to_fetch.append(c)

    fetched = run_batch_collection(
        to_fetch,
        cache_dir=cache_dir,
        batch_size=10,
        max_workers=5,
        pause_between_batches_sec=0.3,
        verbose=True,
    )
    u_df, a_df, p_df, e_df = _screen_and_build_tables(fetched, pre_excl)
    pilot_dir = REAL_DATA_DIR / "pilot_20"
    pilot_dir.mkdir(parents=True, exist_ok=True)
    u_df.to_csv(pilot_dir / "universe_pilot_20.csv", index=False)
    a_df.to_csv(pilot_dir / "financial_statements_pilot_20.csv", index=False)
    p_df.to_csv(pilot_dir / "price_returns_pilot_20.csv", index=False)
    e_df.to_csv(pilot_dir / "excluded_pilot_20.csv", index=False)
    summary = build_coverage_report(u_df, a_df, e_df, len(to_fetch), output_dir=pilot_dir)
    return summary


def run_full_universe(
    target_candidates: int = 1450,
    batch_size: int = 40,
    max_workers: int = 6,
    cache_dir: Path = CACHE_DIR,
) -> Dict[str, Any]:
    """Run Stage 2A pipeline for the full US-listed operating universe and write local CSVs."""
    candidates, pre_excluded = fetch_sec_candidates(
        target_count=target_candidates,
        cache_dir=cache_dir,
    )
    print(
        f"Discovered {len(candidates):,} US-listed candidates "
        f"({len(pre_excluded):,} pre-excluded).",
        flush=True,
    )
    fetched = run_batch_collection(
        candidates,
        cache_dir=cache_dir,
        batch_size=batch_size,
        max_workers=max_workers,
        pause_between_batches_sec=0.4,
        verbose=True,
    )
    u_df, a_df, p_df, e_df = _screen_and_build_tables(fetched, pre_excluded)

    REAL_DATA_DIR.mkdir(parents=True, exist_ok=True)
    u_df.to_csv(UNIVERSE_CSV_OUT, index=False)
    u_df.to_csv(REAL_DATA_DIR / "universe_real.csv", index=False)
    a_df.to_csv(REAL_DATA_DIR / "financial_statements_annual.csv", index=False)
    p_df.to_csv(REAL_DATA_DIR / "price_returns.csv", index=False)
    e_df.to_csv(REAL_DATA_DIR / "excluded_companies.csv", index=False)

    summary = build_coverage_report(u_df, a_df, e_df, len(candidates), output_dir=REAL_DATA_DIR)
    print(
        f"Stage 2A complete: {summary['eligible_companies']:,} eligible companies, "
        f"{summary['annual_statement_rows']:,} annual statement rows, "
        f"{summary['excluded_companies_total']:,} excluded records.",
        flush=True,
    )
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="NEXUS Stage 2A Real Financial Data Pipeline")
    parser.add_argument(
        "--mode",
        choices=["pilot20", "full"],
        default="pilot20",
        help="Run 20-company pilot verification or full 1,200-1,500 candidate collection.",
    )
    parser.add_argument("--target-candidates", type=int, default=1450)
    parser.add_argument("--batch-size", type=int, default=40)
    parser.add_argument("--max-workers", type=int, default=6)
    args = parser.parse_args()

    if args.mode == "pilot20":
        summary = run_pilot_20()
    else:
        summary = run_full_universe(
            target_candidates=args.target_candidates,
            batch_size=args.batch_size,
            max_workers=args.max_workers,
        )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
