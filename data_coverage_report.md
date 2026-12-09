# NEXUS — Final financial data coverage

Original snapshot: 1,086 issuers. Active universe: 1,014. Annual observations: 4,980.

72 unique issuers excluded; 46 older balance-sheet observations withheld. See data/audit and FINAL_DATA_REVIEW.md.

## Limitations

- Yahoo Finance (yfinance) rate-limited bulk quoteSummary requests (HTTP 429) after ~450 issuers; remaining issuers were collected directly from official SEC EDGAR XBRL 10-K/20-F filings paired with Yahoo Finance v8 historical price charts, with exact source provenance recorded per row.
- Yahoo Finance (yfinance) typically provides 4 full annual fiscal years plus an often-empty 5th year column; SEC EDGAR XBRL provides up to 5 audited annual fiscal years where reported. Missing periods are preserved verbatim as NaN.
- Analyst coverage counts are available for Yahoo Finance (yfinance) records and preserved as NaN for SEC EDGAR XBRL records (SEC filings do not contain Wall Street analyst counts).
- Not all operating companies report separate R&D Expense or Inventory lines (e.g., service/software firms); absent disclosures are preserved verbatim as NaN rather than replaced with zero.
- Historical 3Y and 5Y price returns are NaN for issuers with shorter public trading histories (recent IPOs or spin-offs).
- Final conservative data review: latest balance-sheet reconciliation gaps above 10% trigger issuer exclusion; older flagged balance-sheet fields are withheld while flow figures and dates are retained. A gap can reflect noncontrolling interests or accounting classifications, not necessarily error. All Financial Services issuers and the identified REITs INVH/TRNO are excluded. See data/audit for source rows.

See data_coverage_report.csv for field-level coverage and excluded_companies.csv for the exclusion log.
