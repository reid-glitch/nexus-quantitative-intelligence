"""Deterministic generator for the 1,000-company hypothetical Stage 1 universe.csv.

Strict data integrity rules:
- Zero real company names, zero real ticker symbols, zero fabricated real financials.
- Every row is explicitly tagged with is_hypothetical=True and data_source=HYPOTHETICAL_DEMO_STAGE_1.
- Realistic missing values (NaN) are deliberately injected and preserved verbatim.
- Demo stance/theme labels are illustrative Stage 1 placeholders, NOT computed by any financial formula.
"""

from __future__ import annotations

from pathlib import Path
from typing import List, Tuple

import numpy as np
import pandas as pd

from nexus.data.schema import HYPOTHETICAL_DATA_SOURCE, REQUIRED_COLUMNS

SECTORS_AND_INDUSTRIES: List[Tuple[str, Tuple[str, ...]]] = [
    ("Industrials", ("Precision Machinery", "Aerospace Components", "Freight Logistics", "Industrial Automation")),
    ("Information Technology", ("Enterprise Software", "Semiconductor Equipment", "Infrastructure Cloud", "Industrial Photonics")),
    ("Health Care", ("Diagnostics Systems", "Specialty MedTech", "Bioprocessing Tools", "Clinical Services")),
    ("Consumer Staples", ("Packaged Nutrition", "Household Products", "Specialty Beverages", "Food Distribution")),
    ("Consumer Discretionary", ("Specialty Retail", "Automotive Systems", "Hospitality Platforms", "Home Furnishings")),
    ("Energy", ("Midstream Infrastructure", "Oilfield Services", "Refining & Marketing", "Grid Transition Services")),
    ("Materials", ("Specialty Chemicals", "Industrial Gases", "Engineered Metals", "Packaging Materials")),
    ("Financials", ("Specialty Insurance", "Capital Markets Tech", "Regional Lending", "Asset Servicing")),
    ("Communication Services", ("Enterprise Media", "Fiber Networks", "Digital Publishing", "Broadcast Infrastructure")),
    ("Utilities", ("Regulated Electric", "Water Infrastructure", "District Thermal", "Transmission Assets")),
]

NAME_PREFIXES: Tuple[str, ...] = (
    "Alderbrook", "Bramwell", "Calderon", "Dunmore", "Eastbridge",
    "Fairhaven", "Greystone", "Halcyon", "Ironwood", "Kestrel",
    "Linden", "Marlowe", "Northstar", "Oakridge", "Pembrook",
    "Quarry", "Redwood", "Stonebridge", "Tamarack", "Upland",
    "Vanguardia", "Westbrook", "Yarrow", "Zephyr", "Ashford",
    "Belmont", "Corvus", "Delmar", "Everhart", "Fenwick",
    "Glenwood", "Harrow", "Ivory", "Juniper", "Kingsley",
    "Langford", "Meridian", "Newbury", "Orchard", "Prescott",
)

NAME_SUFFIXES: Tuple[str, ...] = (
    "Holdings", "Industries", "Systems", "Corporation", "Group",
    "Technologies", "Dynamics", "Enterprises", "Solutions", "Partners",
    "Manufacturing", "Resources", "Logistics", "Instruments", "Labs",
    "Networks", "Materials", "Ventures", "Capital", "Analytics",
    "Diagnostics", "Controls", "Components", "Services", "Works",
)

REGIONS_AND_EXCHANGES: Tuple[Tuple[str, str, str], ...] = (
    ("North America", "NYSE-SIM", "USD"),
    ("North America", "NASDAQ-SIM", "USD"),
    ("North America", "TSX-SIM", "CAD"),
    ("Europe", "LSE-SIM", "GBP"),
    ("Europe", "XETRA-SIM", "EUR"),
    ("Europe", "EURONEXT-SIM", "EUR"),
    ("Asia-Pacific", "TSE-SIM", "JPY"),
    ("Asia-Pacific", "ASX-SIM", "AUD"),
)

DEMO_BUY_THEMES: Tuple[Tuple[str, str, str], ...] = (
    (
        "Cash-Generative Compounding (Hypothetical)",
        "Illustrative Stage 1 placeholder: hypothetical profile showing steady operating cash flow relative to enterprise value.",
        "Hypothetical thesis risk: cyclical demand slowdown or margin compression could invalidate Stage 2 valuation assumptions.",
    ),
    (
        "Under-Followed Industrial Quality (Hypothetical)",
        "Illustrative Stage 1 placeholder: low hypothetical analyst coverage alongside resilient operating margins.",
        "Hypothetical thesis risk: limited market liquidity or capital allocation missteps in Stage 2 review.",
    ),
    (
        "Balance-Sheet Value Dislocation (Hypothetical)",
        "Illustrative Stage 1 placeholder: conservative hypothetical leverage paired with depressed valuation multiples.",
        "Hypothetical thesis risk: potential structural industry headwind requires Stage 2 Value Trap verification.",
    ),
)

DEMO_SELL_THEMES: Tuple[Tuple[str, str, str], ...] = (
    (
        "Profit-Cash Divergence Watch (Hypothetical)",
        "Illustrative Stage 1 placeholder: hypothetical net income outpacing operating cash flow with rising receivables.",
        "Hypothetical thesis risk: temporary working-capital timing could reverse in subsequent reporting periods.",
    ),
    (
        "Margin & Leverage Pressure (Hypothetical)",
        "Illustrative Stage 1 placeholder: softening hypothetical EBIT trajectory alongside elevated total debt.",
        "Hypothetical thesis risk: refinancing access or asset divestitures could stabilize near-term solvency.",
    ),
    (
        "Inventory & Demand Deceleration (Hypothetical)",
        "Illustrative Stage 1 placeholder: hypothetical inventory build-up paired with slowing top-line cadence.",
        "Hypothetical thesis risk: intentional pre-launch stocking could mask underlying demand strength.",
    ),
)

DEMO_WATCHLIST_THEMES: Tuple[Tuple[str, str, str], ...] = (
    (
        "Balanced Fundamental Profile (Hypothetical)",
        "Illustrative Stage 1 placeholder: awaiting Stage 2 quantitative formulas to determine directional conviction.",
        "Hypothetical thesis risk: full quantitative decomposition pending Stage 2 engine implementation.",
    ),
    (
        "Mixed Quality & Expectations (Hypothetical)",
        "Illustrative Stage 1 placeholder: conflicting hypothetical operating signals requiring Stage 2 Market Expectation Gap review.",
        "Hypothetical thesis risk: valuation sensitivity to consensus growth assumptions.",
    ),
)

MISSING_RATES = {
    "enterprise_value_m": 0.04,
    "gross_profit_m": 0.07,
    "ebit_m": 0.06,
    "net_income_m": 0.05,
    "operating_cash_flow_m": 0.08,
    "capex_m": 0.11,
    "free_cash_flow_m": 0.12,
    "total_assets_m": 0.03,
    "cash_and_equivalents_m": 0.05,
    "total_debt_m": 0.09,
    "shareholders_equity_m": 0.05,
    "accounts_receivable_m": 0.14,
    "inventory_m": 0.24,
    "rd_expense_m": 0.42,
    "shares_outstanding_m": 0.04,
    "analyst_coverage_count": 0.15,
    "revenue_fy_minus_3_m": 0.10,
    "revenue_fy_minus_2_m": 0.06,
    "revenue_fy_minus_1_m": 0.03,
    "ebit_fy_minus_3_m": 0.12,
    "ebit_fy_minus_2_m": 0.08,
    "ebit_fy_minus_1_m": 0.05,
    "ocf_fy_minus_3_m": 0.13,
    "ocf_fy_minus_2_m": 0.09,
    "ocf_fy_minus_1_m": 0.06,
}


def _classify_market_cap_tier(market_cap_m: float) -> str:
    if market_cap_m >= 10_000.0:
        return "Large Cap ($10B+)"
    if market_cap_m >= 2_000.0:
        return "Mid Cap ($2B–$10B)"
    if market_cap_m >= 300.0:
        return "Small Cap ($300M–$2B)"
    return "Micro Cap (<$300M)"


def generate_hypothetical_universe(n_companies: int = 1000, seed: int = 20261207) -> pd.DataFrame:
    """Generate a deterministic, explicitly hypothetical company universe preserving NaN values."""
    rng = np.random.default_rng(seed)
    rows = []

    for i in range(n_companies):
        ticker = f"NX{i + 1:04d}"
        prefix = NAME_PREFIXES[i % len(NAME_PREFIXES)]
        suffix = NAME_SUFFIXES[(i // len(NAME_PREFIXES)) % len(NAME_SUFFIXES)]
        cohort = (i // (len(NAME_PREFIXES) * len(NAME_SUFFIXES))) + 1
        company_name = (
            f"{prefix} {suffix} (Hypothetical)"
            if cohort == 1
            else f"{prefix} {suffix} {cohort} (Hypothetical)"
        )

        sector, industries = SECTORS_AND_INDUSTRIES[int(rng.integers(0, len(SECTORS_AND_INDUSTRIES)))]
        industry = industries[int(rng.integers(0, len(industries)))]
        region, exchange, currency = REGIONS_AND_EXCHANGES[int(rng.integers(0, len(REGIONS_AND_EXCHANGES)))]
        fy_end = ("Dec 31", "Mar 31", "Jun 30", "Sep 30")[int(rng.choice([0, 0, 0, 1, 2, 3]))]

        # Log-normal synthetic scale ($120M to ~$65B)
        market_cap_m = float(np.round(np.exp(rng.normal(loc=7.4, scale=1.35)), 2))
        market_cap_m = float(np.clip(market_cap_m, 120.0, 68_000.0))
        tier = _classify_market_cap_tier(market_cap_m)

        # Synthetic financial magnitudes (strictly hypothetical)
        rev_multiple = float(rng.uniform(0.35, 2.20))
        revenue_ttm_m = float(np.round(market_cap_m * rev_multiple, 2))
        gross_margin = float(rng.uniform(0.22, 0.72))
        gross_profit_m = float(np.round(revenue_ttm_m * gross_margin, 2))
        ebit_margin = float(rng.uniform(-0.08, 0.28))
        ebit_m = float(np.round(revenue_ttm_m * ebit_margin, 2))
        net_income_m = float(np.round(ebit_m * rng.uniform(0.62, 0.85) - revenue_ttm_m * rng.uniform(0.0, 0.03), 2))

        ocf_m = float(np.round(ebit_m * rng.uniform(0.65, 1.35) + revenue_ttm_m * rng.uniform(-0.02, 0.06), 2))
        capex_m = float(np.round(revenue_ttm_m * rng.uniform(0.015, 0.11), 2))
        fcf_m = float(np.round(ocf_m - capex_m, 2))

        total_assets_m = float(np.round(revenue_ttm_m * rng.uniform(0.85, 2.90), 2))
        cash_m = float(np.round(total_assets_m * rng.uniform(0.03, 0.24), 2))
        total_debt_m = float(np.round(total_assets_m * rng.uniform(0.04, 0.52), 2))
        equity_m = float(np.round(total_assets_m - total_debt_m * rng.uniform(0.85, 1.15), 2))
        ev_m = float(np.round(max(50.0, market_cap_m + total_debt_m - cash_m), 2))

        ar_m = float(np.round(revenue_ttm_m * rng.uniform(0.05, 0.22), 2))
        inv_m = float(np.round(revenue_ttm_m * rng.uniform(0.02, 0.19), 2))
        rd_m = float(np.round(revenue_ttm_m * rng.uniform(0.01, 0.16), 2))
        shares_m = float(np.round(max(5.0, market_cap_m / rng.uniform(8.0, 145.0)), 2))
        analyst_count = float(int(np.clip(rng.poisson(lam=8.0), 0, 34)))

        # Historical 3-year series
        g1 = float(rng.uniform(-0.12, 0.20))
        g2 = float(rng.uniform(-0.12, 0.20))
        g3 = float(rng.uniform(-0.12, 0.20))
        rev_m1 = float(np.round(revenue_ttm_m / (1.0 + g1), 2))
        rev_m2 = float(np.round(rev_m1 / (1.0 + g2), 2))
        rev_m3 = float(np.round(rev_m2 / (1.0 + g3), 2))

        ebit_m1 = float(np.round(rev_m1 * (ebit_margin + rng.uniform(-0.04, 0.04)), 2))
        ebit_m2 = float(np.round(rev_m2 * (ebit_margin + rng.uniform(-0.05, 0.05)), 2))
        ebit_m3 = float(np.round(rev_m3 * (ebit_margin + rng.uniform(-0.06, 0.06)), 2))

        ocf_m1 = float(np.round(ebit_m1 * rng.uniform(0.7, 1.3), 2))
        ocf_m2 = float(np.round(ebit_m2 * rng.uniform(0.7, 1.3), 2))
        ocf_m3 = float(np.round(ebit_m3 * rng.uniform(0.7, 1.3), 2))

        # Assign illustrative Stage 1 demo placeholders (NOT computed from any financial formula)
        stance_draw = float(rng.random())
        if stance_draw < 0.20:
            stance = "BUY_DEMO"
            conviction = ("High", "Moderate", "Low")[int(rng.choice([0, 1, 1, 2]))]
            theme, summary, risk_note = DEMO_BUY_THEMES[int(rng.integers(0, len(DEMO_BUY_THEMES)))]
        elif stance_draw < 0.36:
            stance = "SELL_DEMO"
            conviction = ("High", "Moderate", "Low")[int(rng.choice([0, 1, 1, 2]))]
            theme, summary, risk_note = DEMO_SELL_THEMES[int(rng.integers(0, len(DEMO_SELL_THEMES)))]
        elif stance_draw < 0.88:
            stance = "WATCHLIST_DEMO"
            conviction = ("Moderate", "Low")[int(rng.integers(0, 2))]
            theme, summary, risk_note = DEMO_WATCHLIST_THEMES[int(rng.integers(0, len(DEMO_WATCHLIST_THEMES)))]
        else:
            stance = "INSUFFICIENT_DATA"
            conviction = np.nan
            theme = "Incomplete Financial Coverage (Hypothetical)"
            summary = "Illustrative Stage 1 placeholder: key hypothetical financial disclosures are missing and preserved as NaN."
            risk_note = "Missing financial fields cannot be imputed; Stage 2 engines will flag coverage limitations."

        row = {
            "ticker": ticker,
            "company_name": company_name,
            "is_hypothetical": True,
            "data_source": HYPOTHETICAL_DATA_SOURCE,
            "sector": sector,
            "industry": industry,
            "region": region,
            "exchange": exchange,
            "market_cap_tier": tier,
            "fiscal_year_end": fy_end,
            "reporting_currency": currency,
            "market_cap_m": market_cap_m,
            "enterprise_value_m": ev_m,
            "revenue_ttm_m": revenue_ttm_m,
            "gross_profit_m": gross_profit_m,
            "ebit_m": ebit_m,
            "net_income_m": net_income_m,
            "operating_cash_flow_m": ocf_m,
            "capex_m": capex_m,
            "free_cash_flow_m": fcf_m,
            "total_assets_m": total_assets_m,
            "cash_and_equivalents_m": cash_m,
            "total_debt_m": total_debt_m,
            "shareholders_equity_m": equity_m,
            "accounts_receivable_m": ar_m,
            "inventory_m": inv_m,
            "rd_expense_m": rd_m,
            "shares_outstanding_m": shares_m,
            "analyst_coverage_count": analyst_count,
            "revenue_fy_minus_3_m": rev_m3,
            "revenue_fy_minus_2_m": rev_m2,
            "revenue_fy_minus_1_m": rev_m1,
            "ebit_fy_minus_3_m": ebit_m3,
            "ebit_fy_minus_2_m": ebit_m2,
            "ebit_fy_minus_1_m": ebit_m1,
            "ocf_fy_minus_3_m": ocf_m3,
            "ocf_fy_minus_2_m": ocf_m2,
            "ocf_fy_minus_1_m": ocf_m1,
            "demo_hypothetical_stance": stance,
            "demo_hypothetical_conviction": conviction,
            "demo_hypothetical_theme": theme,
            "demo_hypothetical_summary": summary,
            "demo_hypothetical_risk_note": risk_note,
        }

        # Deliberate missingness (preserved as NaN; never imputed)
        extra_missing_boost = 0.25 if stance == "INSUFFICIENT_DATA" else 0.0
        for col, base_rate in MISSING_RATES.items():
            if rng.random() < min(0.75, base_rate + extra_missing_boost):
                row[col] = np.nan

        # Preserve consistency: if OCF or CapEx is missing, FCF is also missing in some cases
        if pd.isna(row["operating_cash_flow_m"]) or pd.isna(row["capex_m"]):
            row["free_cash_flow_m"] = np.nan

        rows.append(row)

    df = pd.DataFrame(rows, columns=list(REQUIRED_COLUMNS))
    return df


def write_universe_csv(output_path: Path, n_companies: int = 1000, seed: int = 20261207) -> pd.DataFrame:
    """Generate and persist universe.csv with blank cells representing NaN."""
    df = generate_hypothetical_universe(n_companies=n_companies, seed=seed)
    df.to_csv(output_path, index=False, na_rep="")
    return df


if __name__ == "__main__":
    hyp_csv = (
        Path(__file__).resolve().parent.parent.parent
        / "data"
        / "hypothetical"
        / "universe_hypothetical.csv"
    )
    hyp_csv.parent.mkdir(parents=True, exist_ok=True)
    generated = write_universe_csv(hyp_csv)
    print(f"Generated {len(generated)} hypothetical companies at {hyp_csv}")
