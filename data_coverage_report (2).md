# NEXUS Stage 2A — Real Financial Data Coverage Report

- **Retrieval Date:** 2026-12-08
- **Data Source:** `YAHOO_FINANCE_YFINANCE` (Candidate registry: SEC EDGAR `company_tickers_exchange.json`)
- **Candidates Fetched via Yahoo Finance:** 23
- **Eligible Operating Companies:** 20
- **Excluded Records Logged:** 5
- **Annual Statement Rows Collected:** 99

## Exclusion Breakdown

| Exclusion Reason | Count |
| --- | ---: |
| `EXCLUDED_BRP_ACADEMIC_ASSIGNMENT` | 1 |
| `EXCLUDED_ETF_FUND_OR_SHELL` | 1 |
| `EXCLUDED_BANK` | 1 |
| `EXCLUDED_REIT` | 1 |
| `EXCLUDED_INSURANCE` | 1 |

## Field Coverage & Preserved Missing Values (NaN)

| Field | Present | Missing (NaN) | Completeness (%) |
| --- | ---: | ---: | ---: |
| `market_cap_m` | 20 | 0 | 100.00% |
| `enterprise_value_m` | 20 | 0 | 100.00% |
| `revenue_ttm_m` | 20 | 0 | 100.00% |
| `gross_profit_m` | 20 | 0 | 100.00% |
| `ebit_m` | 20 | 0 | 100.00% |
| `net_income_m` | 20 | 0 | 100.00% |
| `operating_cash_flow_m` | 20 | 0 | 100.00% |
| `capex_m` | 20 | 0 | 100.00% |
| `free_cash_flow_m` | 20 | 0 | 100.00% |
| `total_assets_m` | 20 | 0 | 100.00% |
| `cash_and_equivalents_m` | 20 | 0 | 100.00% |
| `total_debt_m` | 20 | 0 | 100.00% |
| `shareholders_equity_m` | 20 | 0 | 100.00% |
| `accounts_receivable_m` | 20 | 0 | 100.00% |
| `inventory_m` | 17 | 3 | 85.00% |
| `rd_expense_m` | 11 | 9 | 55.00% |
| `shares_outstanding_m` | 20 | 0 | 100.00% |
| `analyst_coverage_count` | 20 | 0 | 100.00% |
| `share_price` | 20 | 0 | 100.00% |
| `return_1m_pct` | 20 | 0 | 100.00% |
| `return_3m_pct` | 20 | 0 | 100.00% |
| `return_6m_pct` | 20 | 0 | 100.00% |
| `return_1y_pct` | 20 | 0 | 100.00% |
| `return_3y_pct` | 20 | 0 | 100.00% |
| `return_5y_pct` | 20 | 0 | 100.00% |
| `revenue_fy_minus_1_m` | 20 | 0 | 100.00% |
| `revenue_fy_minus_2_m` | 20 | 0 | 100.00% |
| `revenue_fy_minus_3_m` | 20 | 0 | 100.00% |
| `revenue_fy_minus_4_m` | 0 | 20 | 0.00% |
| `ebit_fy_minus_1_m` | 20 | 0 | 100.00% |
| `ebit_fy_minus_2_m` | 20 | 0 | 100.00% |
| `ebit_fy_minus_3_m` | 20 | 0 | 100.00% |
| `ocf_fy_minus_1_m` | 20 | 0 | 100.00% |
| `ocf_fy_minus_2_m` | 20 | 0 | 100.00% |
| `ocf_fy_minus_3_m` | 20 | 0 | 100.00% |

## Documented Data Access Limitations

- Yahoo Finance (yfinance) typically provides 4 to 5 annual fiscal years per US-listed issuer; 5th year (FY-4) is frequently unavailable and preserved verbatim as NaN.
- Not all operating companies report separate R&D Expense or Inventory lines (e.g., service/software firms); absent disclosures are preserved as NaN rather than replaced with zero.
- Analyst coverage counts and Enterprise Value are unavailable for some smaller-cap issuers on Yahoo Finance and are preserved as NaN.
- Historical 3Y and 5Y price returns are NaN for issuers with shorter public trading histories (recent IPOs or spin-offs).
- All financial statements are collected at the annual fiscal reporting granularity available via Yahoo Finance and reflect the issuer's reported financial currency.
