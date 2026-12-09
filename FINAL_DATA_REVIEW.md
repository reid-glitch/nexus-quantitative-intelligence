# NEXUS — Final data integrity review

This release preserves the Stage 10 interface, 13 research tools and scoring weights. It uses the existing December 8, 2026 financial/market snapshot, not a new data download.

## Eligibility and reconciliation

The original universe contained 1,086 issuers. The final active universe contains 1,014. A conservative data quality review removed 72 unique issuers (overlapping categories): 29 with latest annual balance-sheet reconciliation gaps above 10% of assets, 44 classified as Financial Services, and two identified REITs (INVH and TRNO). BRP remains excluded. The threshold is an experimental quality-control rule: abs(assets − liabilities − reported shareholders' equity) / positive assets > 0.10. A gap can reflect noncontrolling interests, redeemable equity, or differences in accounting definitions; it is not proof of error or misconduct. This is not an exhaustive verification of all company classifications or filings.

For 46 older observations of retained issuers with the same reconciliation flag, balance-sheet fields are withheld in the active annual panel. Dates and income/cash-flow figures are retained. No values are estimated, substituted or zero-filled. Original excluded records and historical balance-sheet observations are preserved in `data/audit/`, outside the application's active universe. The active root CSV, real-data mirror, annual panel, price returns and coverage reports have been synchronized.

## Coverage after screening

- 1,014 eligible company records; 4,980 annual observations.
- 560 computable BUY scores; 671 computable SELL scores; 495 computable paired scores.
- A final classification requires both scores, so not every company receives a directional classification. Sector rankings were recalculated using the cleaned universe; results can differ from Stage 10 even though weights and formula definitions did not change.

## Remaining limitations

SNOA is a proxy; PMAN and Piotroski F_SCORE are not implemented. Altman Z is diagnostic only; the original manufacturing-model limitations apply. Enterprise-value definitions may differ by provider. Composite weights are experimental and not backtested. The balance-sheet review is a consistency screen, not a financial statement audit. Scenario valuation uses CFO less capital expenditure as a cash-flow proxy. The Financial Time Machine is a historical viewer, not a point-in-time backtest. The user must write their own investment cases and verify public deployment.

## Validation

`python -m pytest -q`: 12 tests passed, one Streamlit test module skipped because Streamlit was unavailable in the editing environment. The revised smoke tests are included for a runtime with Streamlit. Run these tests and manually inspect all pages before submitting. Install requirements and use `streamlit run app.py` to launch the app. Deploy from the root `app.py` using GitHub and Streamlit Community Cloud.
