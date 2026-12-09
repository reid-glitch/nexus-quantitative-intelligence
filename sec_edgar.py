"""SEC EDGAR XBRL CompanyFacts + Submissions + Yahoo v8 Chart collector for NEXUS Stage 2A.

Provides free, official, audited 10-K financial statements (up to 5 annual fiscal years)
and SIC-based industry classification & exclusions when Yahoo Finance quoteSummary is
rate-limited, while recording exact provenance (`SEC_EDGAR_XBRL+YAHOO_CHART`).
"""

from __future__ import annotations

import math
import time
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd
import requests

from nexus.data.exclusions import check_post_fetch_exclusion, is_brp_excluded

SEC_USER_AGENT = "NEXUS-University-Quantitative-Research/2.0 (academic-project@nexus-research.edu)"
SEC_REAL_DATA_SOURCE = "SEC_EDGAR_XBRL+YAHOO_CHART"

# SIC ranges for explicit exclusions (banks, insurance, REITs, investment funds/trusts/SPACs)
def check_sic_exclusion(sic_code: Optional[str], sic_desc: str = "") -> Optional[str]:
    """Return an exclusion reason if the SEC SIC code is a bank, insurance, REIT, or fund/shell."""
    if not sic_code:
        return None
    try:
        sic = int(str(sic_code).strip())
    except ValueError:
        return None

    desc_l = str(sic_desc or "").lower()
    if 6000 <= sic <= 6199 or "bank" in desc_l or "savings institution" in desc_l:
        return "EXCLUDED_BANK"
    if 6300 <= sic <= 6411 or "insurance" in desc_l:
        return "EXCLUDED_INSURANCE"
    if sic == 6798 or "real estate investment trust" in desc_l or "reit" in desc_l:
        return "EXCLUDED_REIT"
    if sic in {6722, 6726, 6732, 6733, 6770, 6792, 6794, 6799} or "blank check" in desc_l or "investment office" in desc_l:
        return "EXCLUDED_ETF_FUND_OR_SHELL"
    return None


def map_sic_to_sector(sic_code: Optional[str], sic_desc: str = "") -> str:
    """Map SEC SIC code to institutional GICS-aligned sector names."""
    try:
        sic = int(str(sic_code or "").strip())
    except ValueError:
        return "Industrials"

    desc_l = str(sic_desc or "").lower()
    if 1000 <= sic <= 1499:
        if 1300 <= sic <= 1399 or "oil" in desc_l or "gas" in desc_l or "petroleum" in desc_l:
            return "Energy"
        return "Basic Materials"
    if 1500 <= sic <= 1799:
        return "Industrials"
    if 2000 <= sic <= 2199:
        return "Consumer Defensive"
    if 2200 <= sic <= 2399 or 2500 <= sic <= 2599:
        return "Consumer Cyclical"
    if 2400 <= sic <= 2499 or 2600 <= sic <= 2699:
        return "Basic Materials"
    if 2700 <= sic <= 2799:
        return "Communication Services"
    if 2830 <= sic <= 2836 or 3841 <= sic <= 3851 or 8000 <= sic <= 8099:
        return "Healthcare"
    if 2800 <= sic <= 2899:
        if "soap" in desc_l or "perfume" in desc_l or "cosmetic" in desc_l:
            return "Consumer Defensive"
        return "Basic Materials"
    if 2900 <= sic <= 2999:
        return "Energy"
    if 3000 <= sic <= 3499:
        if 3300 <= sic <= 3399:
            return "Basic Materials"
        return "Industrials"
    if 3570 <= sic <= 3579 or 3660 <= sic <= 3679 or 7370 <= sic <= 7379:
        return "Technology"
    if 3500 <= sic <= 3999:
        if 3710 <= sic <= 3716:
            return "Consumer Cyclical"
        return "Industrials"
    if 4000 <= sic <= 4799:
        return "Industrials"
    if 4800 <= sic <= 4899:
        return "Communication Services"
    if 4900 <= sic <= 4999:
        return "Utilities"
    if 5000 <= sic <= 5199:
        return "Industrials"
    if 5200 <= sic <= 5999:
        if 5400 <= sic <= 5499 or 5912 == sic:
            return "Consumer Defensive"
        return "Consumer Cyclical"
    if 6200 <= sic <= 6299:
        return "Financial Services"
    if 6500 <= sic <= 6599:
        return "Real Estate"
    if 7000 <= sic <= 7999:
        if 7800 <= sic <= 7841:
            return "Communication Services"
        if 7000 <= sic <= 7099 or 7900 <= sic <= 7999:
            return "Consumer Cyclical"
        return "Industrials"
    return "Industrials"


# Ordered US-GAAP XBRL tags per canonical raw financial statement line item
XBRL_INCOME_TAGS: Dict[str, Tuple[str, ...]] = {
    "total_revenue_m": (
        "RevenueFromContractWithCustomerExcludingAssessedTax",
        "Revenues",
        "SalesRevenueNet",
        "RevenueFromContractWithCustomerIncludingAssessedTax",
        "OperatingRevenue",
    ),
    "cost_of_revenue_m": (
        "CostOfGoodsAndServicesSold",
        "CostOfRevenue",
        "CostOfGoodsSold",
    ),
    "gross_profit_m": ("GrossProfit",),
    "rd_expense_m": ("ResearchAndDevelopmentExpense", "ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost"),
    "sga_expense_m": ("SellingGeneralAndAdministrativeExpense",),
    "operating_income_m": ("OperatingIncomeLoss",),
    "ebit_m": ("OperatingIncomeLoss",),
    "interest_expense_m": ("InterestExpense", "InterestExpenseDebt"),
    "pretax_income_m": (
        "IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest",
        "IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLossFromEquityMethodInvestments",
    ),
    "income_tax_m": ("IncomeTaxExpenseBenefit",),
    "net_income_m": ("NetIncomeLoss", "ProfitLoss"),
    "diluted_shares_m": ("WeightedAverageNumberOfDilutedSharesOutstanding", "WeightedAverageNumberOfSharesOutstandingBasic"),
}

XBRL_BALANCE_TAGS: Dict[str, Tuple[str, ...]] = {
    "total_assets_m": ("Assets",),
    "current_assets_m": ("AssetsCurrent",),
    "cash_and_equivalents_m": (
        "CashAndCashEquivalentsAtCarryingValue",
        "CashCashEquivalentsAndShortTermInvestments",
    ),
    "accounts_receivable_m": ("AccountsReceivableNetCurrent", "ReceivablesNetCurrent"),
    "inventory_m": ("InventoryNet", "InventoryFinishedGoodsAndWorkInProcess"),
    "ppe_net_m": ("PropertyPlantAndEquipmentNet",),
    "goodwill_and_intangibles_m": ("Goodwill", "IntangibleAssetsNetExcludingGoodwill"),
    "total_liabilities_m": ("Liabilities",),
    "current_liabilities_m": ("LiabilitiesCurrent",),
    "short_term_debt_m": ("ShortTermBorrowings", "LongTermDebtCurrent", "DebtCurrent"),
    "long_term_debt_m": ("LongTermDebtNoncurrent", "LongTermDebt"),
    "shareholders_equity_m": (
        "StockholdersEquity",
        "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest",
    ),
    "retained_earnings_m": ("RetainedEarningsAccumulatedDeficit",),
    "ordinary_shares_m": ("CommonStockSharesOutstanding", "EntityCommonStockSharesOutstanding"),
}

XBRL_CASHFLOW_TAGS: Dict[str, Tuple[str, ...]] = {
    "operating_cash_flow_m": (
        "NetCashProvidedByUsedInOperatingActivities",
        "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations",
    ),
    "capex_m": (
        "PaymentsToAcquirePropertyPlantAndEquipment",
        "PaymentsToAcquireProductiveAssets",
    ),
    "depreciation_amortization_m": (
        "DepreciationDepletionAndAmortization",
        "DepreciationAndAmortization",
        "Depreciation",
    ),
    "stock_based_compensation_m": ("ShareBasedCompensation", "AllocatedShareBasedCompensationExpense"),
    "dividends_paid_m": ("PaymentsOfDividendsCommonStock", "PaymentsOfDividends"),
    "share_repurchases_m": ("PaymentsForRepurchaseOfCommonStock",),
}

FLOW_FIELDS = set(XBRL_INCOME_TAGS.keys()) | set(XBRL_CASHFLOW_TAGS.keys()) - {"diluted_shares_m"}
SHARE_FIELDS = {"diluted_shares_m", "ordinary_shares_m"}


def _safe_float(v: Any) -> Optional[float]:
    if v is None:
        return None
    try:
        f = float(v)
        return None if (math.isnan(f) or math.isinf(f)) else f
    except (TypeError, ValueError):
        return None


def _extract_annual_tag_values(
    facts_root: Dict[str, Any],
    tag_names: Tuple[str, ...],
    is_flow: bool,
    is_shares: bool = False,
) -> Tuple[Dict[str, float], Optional[str]]:
    """Extract latest 10-K/20-F annual values keyed by fiscal period end date (YYYY-MM-DD)."""
    out: Dict[str, float] = {}
    detected_currency: Optional[str] = None

    namespaces = ("dei", "us-gaap", "ifrs-full") if is_shares else ("us-gaap", "ifrs-full")
    for ns in namespaces:
        ns_dict = facts_root.get(ns) or {}
        for tag in tag_names:
            if tag not in ns_dict:
                continue
            units = ns_dict[tag].get("units") or {}
            if is_shares:
                unit_key = "shares" if "shares" in units else next(iter(units.keys()), None)
            else:
                unit_key = "USD" if "USD" in units else next((u for u in units if len(u) == 3 and u.isalpha()), None)
            if not unit_key or unit_key not in units:
                continue
            if not is_shares and detected_currency is None:
                detected_currency = unit_key

            # Keep latest filed value per fiscal_period_end
            best_for_end: Dict[str, Tuple[str, float]] = {}
            for obs in units[unit_key]:
                form = str(obs.get("form") or "")
                if form not in {"10-K", "10-K/A", "20-F", "20-F/A", "40-F"}:
                    continue
                end_dt = str(obs.get("end") or "")[:10]
                if len(end_dt) != 10:
                    continue
                if is_flow:
                    start_dt = str(obs.get("start") or "")[:10]
                    if len(start_dt) == 10:
                        try:
                            days = (pd.Timestamp(end_dt) - pd.Timestamp(start_dt)).days
                            if days < 300 or days > 400:
                                continue
                        except Exception:
                            continue
                val = _safe_float(obs.get("val"))
                if val is None:
                    continue
                filed = str(obs.get("filed") or "")
                prev = best_for_end.get(end_dt)
                if prev is None or filed >= prev[0]:
                    best_for_end[end_dt] = (filed, val)

            for end_dt, (_, val) in best_for_end.items():
                if end_dt not in out:
                    out[end_dt] = round(val / 1_000_000.0, 4)

    return out, detected_currency


def fetch_yahoo_v8_chart_returns(ticker: str) -> Dict[str, Any]:
    """Fetch 5-year weekly price history via crumb-free Yahoo v8 chart endpoint."""
    result: Dict[str, Any] = {
        "price_as_of_date": None,
        "latest_close_price": None,
        "price_currency": None,
        "return_1m_pct": None,
        "return_3m_pct": None,
        "return_6m_pct": None,
        "return_1y_pct": None,
        "return_3y_pct": None,
        "return_5y_pct": None,
    }
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?range=5y&interval=1wk"
    try:
        r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
        if not r.ok:
            return result
        data = r.json()
        res_list = (data.get("chart") or {}).get("result") or []
        if not res_list:
            return result
        res0 = res_list[0]
        meta = res0.get("meta") or {}
        result["price_currency"] = meta.get("currency")
        reg_price = _safe_float(meta.get("regularMarketPrice"))

        timestamps = res0.get("timestamp") or []
        indicators = res0.get("indicators") or {}
        adj = ((indicators.get("adjclose") or [{}])[0]).get("adjclose")
        closes = adj if adj else ((indicators.get("quote") or [{}])[0]).get("close")
        if not timestamps or not closes:
            if reg_price and reg_price > 0:
                result["latest_close_price"] = round(reg_price, 4)
            return result

        pts = [
            (pd.Timestamp(ts, unit="s"), _safe_float(px))
            for ts, px in zip(timestamps, closes)
            if _safe_float(px) is not None and _safe_float(px) > 0
        ]
        if not pts:
            return result

        series = pd.Series([p[1] for p in pts], index=pd.DatetimeIndex([p[0] for p in pts])).sort_index()
        latest_dt = series.index[-1]
        latest_px = reg_price if (reg_price and reg_price > 0) else float(series.iloc[-1])

        result["price_as_of_date"] = latest_dt.strftime("%Y-%m-%d")
        result["latest_close_price"] = round(latest_px, 4)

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
            if earliest_dt > target_dt + pd.Timedelta(days=21):
                result[key] = None
                continue
            prior = series.loc[:target_dt]
            if prior.empty:
                prior = series.loc[series.index <= target_dt + pd.Timedelta(days=21)]
            if not prior.empty and float(prior.iloc[-1]) > 0:
                result[key] = round((latest_px / float(prior.iloc[-1]) - 1.0) * 100.0, 2)
    except Exception:
        pass
    return result


def fetch_single_company_sec(
    cik: Optional[int],
    ticker: str,
    company_name: str,
    exchange: str,
    max_retries: int = 3,
) -> Dict[str, Any]:
    """Fetch 5-year audited 10-K financials from SEC EDGAR + 5Y returns from Yahoo v8 chart."""
    retrieval_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    if is_brp_excluded(ticker, company_name):
        return {
            "ticker": ticker,
            "cik": cik,
            "company_name": company_name,
            "exchange": exchange,
            "retrieval_date": retrieval_date,
            "data_source": SEC_REAL_DATA_SOURCE,
            "fetch_status": "EXCLUDED_CLASSIFICATION",
            "exclusion_reason": "EXCLUDED_BRP_ACADEMIC_ASSIGNMENT",
        }

    if cik is None:
        return {
            "ticker": ticker,
            "cik": cik,
            "company_name": company_name,
            "exchange": exchange,
            "retrieval_date": retrieval_date,
            "data_source": SEC_REAL_DATA_SOURCE,
            "fetch_status": "FETCH_FAILED",
            "exclusion_reason": "FETCH_FAILED",
            "error": "Missing SEC CIK",
        }

    cik_str = f"{int(cik):010d}"
    headers = {"User-Agent": SEC_USER_AGENT}
    sub_data: Optional[Dict[str, Any]] = None
    facts_data: Optional[Dict[str, Any]] = None
    last_err: Optional[str] = None

    for attempt in range(1, max_retries + 1):
        try:
            r_sub = requests.get(f"https://data.sec.gov/submissions/CIK{cik_str}.json", headers=headers, timeout=20)
            if r_sub.status_code == 429:
                time.sleep(2.0 * attempt)
                continue
            if r_sub.ok:
                sub_data = r_sub.json()
            break
        except Exception as exc:
            last_err = str(exc)
            time.sleep(1.0 * attempt)

    if sub_data is None:
        return {
            "ticker": ticker,
            "cik": cik,
            "company_name": company_name,
            "exchange": exchange,
            "retrieval_date": retrieval_date,
            "data_source": SEC_REAL_DATA_SOURCE,
            "fetch_status": "FETCH_FAILED",
            "exclusion_reason": "FETCH_FAILED",
            "error": last_err or "SEC submissions fetch failed",
        }

    sic = sub_data.get("sic")
    sic_desc = str(sub_data.get("sicDescription") or "").strip()
    legal_name = str(sub_data.get("name") or company_name).strip()
    sic_excl = check_sic_exclusion(sic, sic_desc)
    if sic_excl is not None:
        return {
            "ticker": ticker,
            "cik": cik,
            "company_name": legal_name,
            "exchange": exchange,
            "retrieval_date": retrieval_date,
            "data_source": SEC_REAL_DATA_SOURCE,
            "fetch_status": "EXCLUDED_CLASSIFICATION",
            "exclusion_reason": sic_excl,
            "sector": map_sic_to_sector(sic, sic_desc),
            "industry": sic_desc,
        }

    sector = map_sic_to_sector(sic, sic_desc)
    industry = sic_desc or sector
    post_excl = check_post_fetch_exclusion(
        ticker=ticker,
        company_name=legal_name,
        quote_type="EQUITY",
        sector=sector,
        industry=industry,
    )
    if post_excl is not None:
        return {
            "ticker": ticker,
            "cik": cik,
            "company_name": legal_name,
            "exchange": exchange,
            "retrieval_date": retrieval_date,
            "data_source": SEC_REAL_DATA_SOURCE,
            "fetch_status": "EXCLUDED_CLASSIFICATION",
            "exclusion_reason": post_excl,
            "sector": sector,
            "industry": industry,
        }

    for attempt in range(1, max_retries + 1):
        try:
            r_cf = requests.get(
                f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik_str}.json",
                headers=headers,
                timeout=25,
            )
            if r_cf.status_code == 429:
                time.sleep(2.0 * attempt)
                continue
            if r_cf.ok:
                facts_data = r_cf.json()
            break
        except Exception as exc:
            last_err = str(exc)
            time.sleep(1.0 * attempt)

    if facts_data is None:
        return {
            "ticker": ticker,
            "cik": cik,
            "company_name": legal_name,
            "exchange": exchange,
            "retrieval_date": retrieval_date,
            "data_source": SEC_REAL_DATA_SOURCE,
            "fetch_status": "FETCH_FAILED",
            "exclusion_reason": "FETCH_FAILED",
            "error": last_err or "SEC companyfacts fetch failed",
        }

    facts_root = facts_data.get("facts") or {}
    all_tag_maps = {**XBRL_INCOME_TAGS, **XBRL_BALANCE_TAGS, **XBRL_CASHFLOW_TAGS}
    extracted: Dict[str, Dict[str, float]] = {}
    detected_currency: Optional[str] = None

    for field, tags in all_tag_maps.items():
        vals, curr = _extract_annual_tag_values(
            facts_root,
            tags,
            is_flow=(field in FLOW_FIELDS),
            is_shares=(field in SHARE_FIELDS),
        )
        extracted[field] = vals
        if detected_currency is None and curr:
            detected_currency = curr

    # Anchor fiscal period dates on core statement lines (revenue / assets / operating cash flow)
    anchor_dates: set[str] = set()
    for anchor_col in ("total_revenue_m", "total_assets_m", "net_income_m", "operating_cash_flow_m"):
        anchor_dates.update(extracted.get(anchor_col, {}).keys())

    # Deduplicate dates within the same calendar year (keep latest fiscal end per year)
    by_year: Dict[str, str] = {}
    for d in sorted(anchor_dates, reverse=True):
        yr = d[:4]
        if yr not in by_year:
            by_year[yr] = d
    sorted_dates = sorted(by_year.values(), reverse=True)[:5]

    annual_records: List[Dict[str, Any]] = []
    for dt in sorted_dates:
        rec: Dict[str, Any] = {"fiscal_period_end": dt}
        for field in all_tag_maps:
            v = extracted[field].get(dt)
            if v is None:
                # Allow +/- 7 day alignment for balance sheet vs income statement end dates
                dt_ts = pd.Timestamp(dt)
                for cand_d, cand_v in extracted[field].items():
                    if abs((pd.Timestamp(cand_d) - dt_ts).days) <= 7:
                        v = cand_v
                        break
            rec[field] = v

        # CapEx sign convention: negative outflow to match Yahoo Finance cashflow convention
        if rec.get("capex_m") is not None and rec["capex_m"] > 0:
            rec["capex_m"] = -rec["capex_m"]

        # Total debt: sum short-term + long-term ONLY if at least one is non-null
        st_d = rec.get("short_term_debt_m")
        lt_d = rec.get("long_term_debt_m")
        if st_d is not None and lt_d is not None:
            rec["total_debt_m"] = round(st_d + lt_d, 4)
        elif lt_d is not None:
            rec["total_debt_m"] = lt_d
        elif st_d is not None:
            rec["total_debt_m"] = st_d
        else:
            rec["total_debt_m"] = None

        # Free Cash Flow: OCF + capex_m (where capex_m is negative) ONLY when both are non-null
        ocf = rec.get("operating_cash_flow_m")
        capex = rec.get("capex_m")
        if ocf is not None and capex is not None:
            rec["free_cash_flow_m"] = round(ocf + capex, 4)
        else:
            rec["free_cash_flow_m"] = None

        # Gross profit from revenue - cost_of_revenue ONLY if GrossProfit absent & both present
        if rec.get("gross_profit_m") is None and rec.get("total_revenue_m") is not None and rec.get("cost_of_revenue_m") is not None:
            rec["gross_profit_m"] = round(rec["total_revenue_m"] - rec["cost_of_revenue_m"], 4)

        rec.setdefault("ebitda_m", None)
        rec.setdefault("change_in_working_capital_m", None)
        annual_records.append(rec)

    # Fetch 5Y price returns + current share price from crumb-free Yahoo v8 chart
    pr = fetch_yahoo_v8_chart_returns(ticker)
    share_price = _safe_float(pr.get("latest_close_price"))

    # Latest reported shares outstanding (prefer ordinary_shares_m, fallback diluted_shares_m)
    shares_m = None
    for rec in annual_records:
        shares_m = _safe_float(rec.get("ordinary_shares_m")) or _safe_float(rec.get("diluted_shares_m"))
        if shares_m is not None and shares_m > 0:
            break

    market_cap_m = (
        round(share_price * shares_m, 4)
        if (share_price is not None and share_price > 0 and shares_m is not None and shares_m > 0)
        else None
    )

    latest = annual_records[0] if annual_records else {}
    ev_m = None
    if market_cap_m is not None and latest.get("total_debt_m") is not None and latest.get("cash_and_equivalents_m") is not None:
        ev_m = round(market_cap_m + latest["total_debt_m"] - latest["cash_and_equivalents_m"], 4)

    return {
        "ticker": ticker,
        "cik": cik,
        "company_name": legal_name,
        "exchange": exchange,
        "quote_type": "EQUITY",
        "sector": sector,
        "industry": industry,
        "country": "United States",
        "reporting_currency": detected_currency or pr.get("price_currency") or "USD",
        "price_currency": pr.get("price_currency") or "USD",
        "market_cap_m": market_cap_m,
        "enterprise_value_m": ev_m,
        "share_price": share_price,
        "shares_outstanding_m": shares_m,
        "analyst_coverage_count": None,
        "retrieval_date": retrieval_date,
        "data_source": SEC_REAL_DATA_SOURCE,
        "fetch_status": "OK",
        "exclusion_reason": None,
        "price_returns": pr,
        "annual_statements": annual_records,
    }
