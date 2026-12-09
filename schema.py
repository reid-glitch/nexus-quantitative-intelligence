"""Canonical schema for universe.csv supporting Stage 2A real financial data and separate Stage 1 hypothetical tests."""

from __future__ import annotations

from typing import Dict, Tuple

HYPOTHETICAL_DATA_SOURCE = "HYPOTHETICAL_DEMO_STAGE_1"
REAL_DATA_SOURCE = "YAHOO_FINANCE_YFINANCE"
REAL_DATA_SOURCES = {
    "YAHOO_FINANCE_YFINANCE",
    "SEC_EDGAR_XBRL+YAHOO_CHART",
}

CORE_IDENTITY_COLUMNS: Tuple[str, ...] = (
    "ticker",
    "company_name",
    "is_hypothetical",
    "data_source",
    "sector",
    "industry",
    "region",
    "exchange",
    "market_cap_tier",
    "fiscal_year_end",
    "reporting_currency",
)

REAL_METADATA_COLUMNS: Tuple[str, ...] = (
    "latest_reporting_date",
    "retrieval_date",
    "years_of_statements",
    "share_price",
    "price_currency",
    "price_as_of_date",
    "return_1m_pct",
    "return_3m_pct",
    "return_6m_pct",
    "return_1y_pct",
    "return_3y_pct",
    "return_5y_pct",
)

FINANCIAL_STATEMENT_COLUMNS: Tuple[str, ...] = (
    "market_cap_m",
    "enterprise_value_m",
    "revenue_ttm_m",
    "gross_profit_m",
    "ebit_m",
    "net_income_m",
    "operating_cash_flow_m",
    "capex_m",
    "free_cash_flow_m",
    "total_assets_m",
    "cash_and_equivalents_m",
    "total_debt_m",
    "shareholders_equity_m",
    "accounts_receivable_m",
    "inventory_m",
    "rd_expense_m",
    "shares_outstanding_m",
    "analyst_coverage_count",
)

HISTORICAL_SERIES_COLUMNS: Tuple[str, ...] = (
    "revenue_fy_minus_3_m",
    "revenue_fy_minus_2_m",
    "revenue_fy_minus_1_m",
    "ebit_fy_minus_3_m",
    "ebit_fy_minus_2_m",
    "ebit_fy_minus_1_m",
    "ocf_fy_minus_3_m",
    "ocf_fy_minus_2_m",
    "ocf_fy_minus_1_m",
)

OPTIONAL_EXTENDED_NUMERIC_COLUMNS: Tuple[str, ...] = (
    "years_of_statements",
    "share_price",
    "return_1m_pct",
    "return_3m_pct",
    "return_6m_pct",
    "return_1y_pct",
    "return_3y_pct",
    "return_5y_pct",
    "revenue_fy_minus_4_m",
    "ebit_fy_minus_4_m",
    "ocf_fy_minus_4_m",
)

DEMO_PLACEHOLDER_COLUMNS: Tuple[str, ...] = (
    "demo_hypothetical_stance",
    "demo_hypothetical_conviction",
    "demo_hypothetical_theme",
    "demo_hypothetical_summary",
    "demo_hypothetical_risk_note",
)

REQUIRED_COLUMNS: Tuple[str, ...] = (
    CORE_IDENTITY_COLUMNS
    + FINANCIAL_STATEMENT_COLUMNS
    + HISTORICAL_SERIES_COLUMNS
    + DEMO_PLACEHOLDER_COLUMNS
)

NUMERIC_COLUMNS: Tuple[str, ...] = (
    FINANCIAL_STATEMENT_COLUMNS + HISTORICAL_SERIES_COLUMNS
)

COLUMN_LABELS: Dict[str, str] = {
    "ticker": "Ticker",
    "company_name": "Company Name",
    "sector": "Sector",
    "industry": "Industry",
    "region": "Region",
    "exchange": "Exchange",
    "market_cap_tier": "Market Cap Tier",
    "latest_reporting_date": "Latest Reporting Date",
    "retrieval_date": "Retrieval Date",
    "reporting_currency": "Reporting Currency",
    "share_price": "Share Price",
    "return_1m_pct": "1M Return (%)",
    "return_3m_pct": "3M Return (%)",
    "return_6m_pct": "6M Return (%)",
    "return_1y_pct": "1Y Return (%)",
    "return_3y_pct": "3Y Return (%)",
    "return_5y_pct": "5Y Return (%)",
    "market_cap_m": "Market Cap ($M)",
    "enterprise_value_m": "Enterprise Value ($M)",
    "revenue_ttm_m": "Revenue (Latest FY, $M)",
    "gross_profit_m": "Gross Profit ($M)",
    "ebit_m": "EBIT ($M)",
    "net_income_m": "Net Income ($M)",
    "operating_cash_flow_m": "Operating Cash Flow ($M)",
    "capex_m": "Capital Expenditures ($M)",
    "free_cash_flow_m": "Free Cash Flow ($M)",
    "total_assets_m": "Total Assets ($M)",
    "cash_and_equivalents_m": "Cash & Equivalents ($M)",
    "total_debt_m": "Total Debt ($M)",
    "shareholders_equity_m": "Shareholders' Equity ($M)",
    "accounts_receivable_m": "Accounts Receivable ($M)",
    "inventory_m": "Inventory ($M)",
    "rd_expense_m": "R&D Expense ($M)",
    "shares_outstanding_m": "Shares Outstanding (M)",
    "analyst_coverage_count": "Analyst Coverage",
    "demo_hypothetical_stance": "Stage Status / Stance",
    "demo_hypothetical_conviction": "Conviction Tier",
    "demo_hypothetical_theme": "Sector / Research Classification",
}
