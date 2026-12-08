"""About page: KPI definitions, data limitations, and the audited AI-assisted summary."""

from pathlib import Path

import streamlit as st

SUMMARY_FILE = Path(__file__).resolve().parent.parent / "executive_summary.md"

st.title("About this app")
st.caption(st.session_state["filter_caption"])

st.markdown(
    "This app rebuilds my Assignment 7 Power BI report for Wildcat Capital's managing director in Streamlit "
    "and extends it with advisor and client explorers. Every KPI is computed in `wildcat/metrics.py` from the "
    "Wildcat CSV files, with the same definitions as my Assignment 6 DAX measures."
)

# --- KPI definitions ---
st.header("KPI definitions")
definitions = [
    ("Ending AUM", "Balance", "AUM in the last month of the selected year. Added across clients, tiers and regions within that month; never added across months."),
    ("Ending AUM LY", "Balance", "Ending AUM in the last month of the prior year (the starting balance). Blank for 2020, the first year in the data."),
    ("AUM YoY %", "Ratio", "(Ending AUM − Ending AUM LY) ÷ Ending AUM LY."),
    ("Net Flows", "Flow", "Deposits minus withdrawals, summed over the year (net new money)."),
    ("Market Change", "Flow", "(Ending AUM − Ending AUM LY) − Net Flows: the part of the year's AUM change not explained by net new money."),
    ("Organic Growth Rate", "Ratio", "Net Flows ÷ Ending AUM LY."),
    ("Ending Clients", "Balance", "Clients in the last month of the selected year."),
    ("Fee yield (bps)", "Ratio", "Fees × 12 × 10,000 ÷ the sum of monthly AUM over the year (annualized fees per dollar managed)."),
    ("Gap vs firm (bps)", "Ratio", "An advisor's fee yield minus the fee yield of all advisors in the current filters."),
    ("Flag", "Label", "'Above firm' if the gap is more than +3 bps, 'Below firm' if less than −3 bps, otherwise 'In line'."),
    ("AUM-Weighted Alpha", "Ratio", "Σ(AUM × alpha) ÷ Σ AUM at the last month of the year, excluding suspect returns (alpha is a year-to-date value)."),
    ("Alpha Signal", "Label", "'Outperforming' if alpha ≥ +2%, 'Lagging' if ≤ −2%, otherwise 'In line'."),
    ]
st.markdown(
    "| KPI | Type | Definition |\n|---|---|---|\n"
    + "\n".join(f"| {kpi} | {kind} | {definition} |" for kpi, kind, definition in definitions)
)
st.caption("Balances are point-in-time values and are never summed across months. Flows are summed over the "
           "year. Ratios are always recomputed from sums, never averaged.")

# --- Data limitations ---
st.header("Data limitations")
st.markdown(
    """
- **Synthetic data.** Wildcat Capital is a fictional firm; the data was generated for the course, so the
  numbers illustrate the methods, not a real business.
- **Market Change is a residual.** It is everything that changed AUM except deposits and withdrawals, so it
  mixes investment performance with fees and other cash effects. It should not be read as pure investment return.
- **Suspect returns.** 3,875 client-month snapshots are flagged `is_return_suspect = 1`, with impossible returns
  (alphas up to several thousand percent). They are excluded from AUM-Weighted Alpha, and the Client Explorer
  excludes them by default.
- **Incomplete fee records.** About 6% of 2024 client-months have a balance but no fee row, so fee yield may
  understate the true rate if those fees were charged but not recorded.
- **Regions come from the advisor.** A client's region is the region of their advisor, not where the client lives.
- **2020 has no prior year.** Ending AUM LY, AUM YoY %, Market Change and Organic Growth Rate are blank for 2020.
- **Fee yield depends on client mix.** Smaller (Retail) clients pay higher rates than UHNW clients, so an
  advisor flagged "Above firm" is not necessarily overcharging.
"""
)

# --- Audited AI-assisted summary (Part F) ---
st.header("AI-assisted executive summary (audited)")
if SUMMARY_FILE.exists():
    st.markdown(SUMMARY_FILE.read_text(encoding="utf-8"))
else:
    st.info("The audited AI-assisted summary is added in Part F.")
