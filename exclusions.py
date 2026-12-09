"""Explicit universe exclusion rules for NEXUS Stage 2A real financial data.

Enforces deterministic exclusion of:
- BRP Inc. (DOOO, DOO, DOO.TO) — excluded per academic assignment boundary
- Banks, insurance companies, REITs, ETFs, funds, trusts, and shell companies
- Duplicate company listings (multi-class shares / same CIK or canonical issuer)
"""

from __future__ import annotations

import re
from typing import Optional, Set, Tuple

# Explicitly excluded issuer (used in a previous academic assignment)
BRP_EXCLUDED_TICKERS: Set[str] = {"DOOO", "DOO", "DOO.TO"}
BRP_EXCLUDED_NAME_PATTERNS: Tuple[str, ...] = (
    "brp inc",
    "bombardier recreational products",
)

# Ticker suffixes / patterns indicating non-common-operating listings
NON_OPERATING_TICKER_PATTERN = re.compile(
    r"(-WT|-WS|-W|-U|-R|-UN|-RT|-P[A-Z]?|\.[A-Z]{2,}|[A-Z]{4}[WUR])$"
)

# Name patterns indicating funds, ETFs, trusts, SPACs, or blank-check shells
FUND_OR_SHELL_NAME_KEYWORDS: Tuple[str, ...] = (
    " etf",
    "exchange traded fund",
    "exchange-traded fund",
    "closed-end fund",
    "closed end fund",
    "mutual fund",
    "index fund",
    "income fund",
    "bond fund",
    "equity fund",
    "trust fund",
    "investment trust",
    "acquisition corp",
    "acquisition co",
    "blank check",
    "special purpose acquisition",
    "spac ",
    "royalty trust",
    " grantor trust",
    "ishares",
    "spdr ",
    "invesco ",
    "vanguard ",
    "proshares",
    "direxion",
    "first trust",
    "global x ",
    "wisdomtree",
    "vaneck ",
    "ark ",
    "schwab ",
    "fidelity ",
    "pimco ",
    "nuveen ",
    "blackrock ",
    "eaton vance",
    "john hancock",
    "gabelli ",
    "cohen & steers",
    "kkr income",
    "guggenheim ",
)

# Yahoo Finance quoteTypes that are not operating equities
ALLOWED_QUOTE_TYPES: Set[str] = {"EQUITY"}

# Yahoo Finance industries to exclude (banks, insurance, REITs, funds, shells)
EXCLUDED_INDUSTRY_SUBSTRINGS: Tuple[str, ...] = (
    "bank",
    "insurance",
    "reit",
    "mortgage finance",
    "shell compan",
    "closed-end fund",
    "exchange traded fund",
    "asset management",
)

EXCLUDED_EXACT_INDUSTRIES: Set[str] = {
    "banks—diversified",
    "banks—regional",
    "banks - diversified",
    "banks - regional",
    "insurance—diversified",
    "insurance—life",
    "insurance—property & casualty",
    "insurance—reinsurance",
    "insurance—specialty",
    "insurance brokers",
    "reit—diversified",
    "reit—healthcare facilities",
    "reit—hotel & motel",
    "reit—industrial",
    "reit—mortgage",
    "reit—office",
    "reit—residential",
    "reit—retail",
    "reit—specialty",
    "shell companies",
}

ALLOWED_US_EXCHANGES: Set[str] = {"NYSE", "Nasdaq", "NYSE American", "NYSE MKT", "CBOE"}


def normalize_ticker(ticker: str) -> str:
    """Normalize ticker format for consistent matching (e.g., BRK.B -> BRK-B for yfinance)."""
    return str(ticker or "").strip().upper()


def is_brp_excluded(ticker: str, company_name: str = "") -> bool:
    """Return True if the security is BRP Inc. (DOOO, DOO, DOO.TO)."""
    t = normalize_ticker(ticker)
    if t in BRP_EXCLUDED_TICKERS or t.startswith("DOO.") or t == "DOO":
        return True
    name_l = str(company_name or "").strip().lower()
    return any(pat in name_l for pat in BRP_EXCLUDED_NAME_PATTERNS)


def check_pre_fetch_exclusion(
    ticker: str,
    company_name: str,
    exchange: Optional[str] = None,
) -> Optional[str]:
    """Return an exclusion reason code before calling Yahoo Finance, or None if eligible to fetch."""
    t = normalize_ticker(ticker)
    name_l = f" {str(company_name or '').strip().lower()} "

    if is_brp_excluded(t, company_name):
        return "EXCLUDED_BRP_ACADEMIC_ASSIGNMENT"

    if exchange is not None and str(exchange).strip() not in ALLOWED_US_EXCHANGES:
        return "EXCLUDED_NON_US_MAJOR_EXCHANGE"

    if not t or len(t) > 6 or NON_OPERATING_TICKER_PATTERN.search(t):
        return "EXCLUDED_NON_COMMON_SECURITY"

    if any(kw in name_l for kw in FUND_OR_SHELL_NAME_KEYWORDS):
        return "EXCLUDED_ETF_FUND_OR_SHELL"

    # Pre-exclude obvious banks / bancorps / REITs / insurance by legal name to save API calls
    if any(
        tok in name_l
        for tok in (
            " bancorp",
            " bancshares",
            " bank ",
            " bank,",
            " savings bank",
            " financial bank",
            " reit",
            " real estate investment trust",
            " insurance ",
            " assurance ",
            " reinsurance ",
            " mutual holding",
        )
    ):
        if "reit" in name_l or "real estate investment trust" in name_l:
            return "EXCLUDED_REIT"
        if "insurance" in name_l or "assurance" in name_l or "reinsurance" in name_l:
            return "EXCLUDED_INSURANCE"
        return "EXCLUDED_BANK"

    return None


def check_post_fetch_exclusion(
    ticker: str,
    company_name: str,
    quote_type: Optional[str],
    sector: Optional[str],
    industry: Optional[str],
) -> Optional[str]:
    """Return an exclusion reason code using Yahoo Finance classification metadata, or None."""
    if is_brp_excluded(ticker, company_name):
        return "EXCLUDED_BRP_ACADEMIC_ASSIGNMENT"

    qt = str(quote_type or "").strip().upper()
    if qt and qt not in ALLOWED_QUOTE_TYPES:
        return f"EXCLUDED_QUOTE_TYPE_{qt}"

    ind_l = str(industry or "").strip().lower()
    sec_l = str(sector or "").strip().lower()
    name_l = f" {str(company_name or '').strip().lower()} "

    if normalize_ticker(ticker) in {"INVH", "TRNO"} or "reit" in ind_l or "real estate investment trust" in name_l:
        return "EXCLUDED_REIT"

    if "bank" in ind_l or "mortgage finance" in ind_l:
        return "EXCLUDED_BANK"

    if "insurance" in ind_l:
        return "EXCLUDED_INSURANCE"

    if (
        "shell compan" in ind_l
        or "closed-end" in ind_l
        or "exchange traded" in ind_l
        or "etf" in ind_l
        or "fund" in ind_l
        or ind_l in EXCLUDED_EXACT_INDUSTRIES
    ):
        return "EXCLUDED_ETF_FUND_OR_SHELL"

    # Conservative comparability rule for the final research universe.
    if sec_l == "financial services":
        return "EXCLUDED_FINANCIAL_INTERMEDIARY"

    if any(kw in name_l for kw in FUND_OR_SHELL_NAME_KEYWORDS):
        return "EXCLUDED_ETF_FUND_OR_SHELL"

    return None


def canonical_company_key(company_name: str) -> str:
    """Normalize company name for duplicate-listing detection across share classes."""
    s = str(company_name or "").lower()
    s = re.sub(r"\b(inc|corp|corporation|co|company|ltd|limited|plc|llc|lp|nv|sa|se|ag|holdings|holding|group|class [a-z])\b\.?", "", s)
    s = re.sub(r"[^a-z0-9]", "", s)
    return s
