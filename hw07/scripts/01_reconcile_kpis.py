"""
01_reconcile_kpis.py
MIS 3060 HW07 - reconcile the Page 1 and Page 2 KPIs in Power BI against an independent pandas recompute.
Extended from the Assignment 6 script (hw06/scripts/01_reconcile_measures.py).

Inputs
  ../hw06/Wildcat Capital Clean/*.csv   - the ONLY source for the pandas calculations
  reports/powerbi_values.csv            - Power BI numbers (measure, slice, value), used only for comparison
  data/growth_extract.csv               - prototype extract, used only for the extract check
Outputs
  reports/kpi_reconciliation.csv
    measure, slice, powerbi_value, pandas_value, abs_diff, match
  reports/extract_check.csv
    measure, slice, extract_value, reconciled_value, abs_diff, match

Coverage (all 2024)
  - Every Page 1 KPI at firm level: Ending AUM, AUM YoY %, Net Flows, Market Change, Organic Growth Rate
  - Net Flows and Market Change for each client tier and each region (dim_advisor[region])
  - Page 2 KPIs for one tier (UHNW): Ending AUM, Ending Clients, Avg AUM per Client,
    Fee Yield (bps), AUM-Weighted Alpha, Alpha Signal

Tolerance (same as Assignment 6): 0.01 for currency, 0.0001 for ratios (and bps);
text and counts must match exactly.
Run from anywhere:  python scripts/01_reconcile_kpis.py
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent            # hw07/
DATA = ROOT.parent / "hw06" / "Wildcat Capital Clean"    # same CSVs as Assignment 6
PBI_FILE = ROOT / "reports" / "powerbi_values.csv"
EXTRACT_FILE = ROOT / "data" / "growth_extract.csv"
OUT_FILE = ROOT / "reports" / "kpi_reconciliation.csv"
EXTRACT_OUT = ROOT / "reports" / "extract_check.csv"

YEAR = 2024
SEGMENT_TIER = "UHNW"    # the tier used for the Page 2 cards

# ---------------------------------------------------------------- load data (CSV only)
snap = pd.read_csv(DATA / "fact_portfolio_snapshot.csv", parse_dates=["snapshot_date"])
fees = pd.read_csv(DATA / "fact_fees.csv", parse_dates=["fee_date"])
txns = pd.read_csv(DATA / "fact_transactions.csv", parse_dates=["txn_date"])
clients = pd.read_csv(DATA / "dim_client.csv", usecols=["client_id", "client_tier"])
advisors = pd.read_csv(DATA / "dim_advisor.csv", usecols=["advisor_id", "region"])

# Same relationships as the Power BI model:
#   fact[client_id]  -> dim_client  (client tier)
#   fact[advisor_id] -> dim_advisor (region)
snap = snap.merge(clients, on="client_id", how="left").merge(advisors, on="advisor_id", how="left")
fees = fees.merge(clients, on="client_id", how="left").merge(advisors, on="advisor_id", how="left")
txns = txns.merge(clients, on="client_id", how="left").merge(advisors, on="advisor_id", how="left")

CURRENCY = {"Ending AUM", "Net Flows", "Market Change", "Avg AUM per Client"}
COUNT = {"Ending Clients"}
TEXT = {"Alpha Signal"}
# everything else is a ratio (AUM YoY %, Organic Growth Rate, Fee Yield (bps), AUM-Weighted Alpha)


def safe_div(a, b):
    return None if a is None or b is None or b == 0 else a / b


def alpha_signal(alpha):
    if alpha is None:
        return None
    if alpha >= 0.02:
        return "Outperforming"
    if alpha <= -0.02:
        return "Lagging"
    return "In line"


def ending_balance(s):
    """Ending AUM: sum AUM on the last snapshot date that has rows in this filter (LASTNONBLANK)."""
    if s.empty:
        return None, None
    last_date = s.snapshot_date.max()
    return s.loc[s.snapshot_date == last_date, "aum"].sum(), last_date


def measures(year, column=None, value=None):
    """Compute every KPI for one year and an optional filter (column == value)."""
    s, f, t = snap, fees, txns
    if column is not None:
        s, f, t = s[s[column] == value], f[f[column] == value], t[t[column] == value]

    s_yr = s[s.snapshot_date.dt.year == year]
    s_ly = s[s.snapshot_date.dt.year == year - 1]
    f_yr = f[f.fee_date.dt.year == year]
    t_yr = t[t.txn_date.dt.year == year]

    ending, last_date = ending_balance(s_yr)
    ending_ly, _ = ending_balance(s_ly)                    # same period last year
    last = s_yr[s_yr.snapshot_date == last_date]

    net_flows = (t_yr.loc[t_yr.txn_type == "Deposit", "amount"].sum()
                 - t_yr.loc[t_yr.txn_type == "Withdrawal", "amount"].sum())
    market_change = None if ending_ly is None else (ending - ending_ly) - net_flows

    clients_n = last.client_id.nunique()
    # fees annualised per dollar of AUM, in basis points (same formula as the DAX measure)
    fee_yield = safe_div(f_yr.amount.sum() * 12 * 10_000, s_yr.aum.sum())

    clean = last[(last.is_return_suspect != 1) & last.active_alpha_ytd.notna()]
    alpha = safe_div((clean.active_alpha_ytd * clean.aum).sum(), clean.aum.sum())

    return {
        "Ending AUM": ending,
        "AUM YoY %": safe_div(None if ending_ly is None else ending - ending_ly, ending_ly),
        "Net Flows": net_flows,
        "Market Change": market_change,
        "Organic Growth Rate": safe_div(net_flows, ending_ly),
        "Ending Clients": clients_n,
        "Avg AUM per Client": safe_div(ending, clients_n),
        "Fee Yield (bps)": fee_yield,
        "AUM-Weighted Alpha": alpha,
        "Alpha Signal": alpha_signal(alpha),
    }


# ---------------------------------------------------------------- required coverage
FIRM_MEASURES = ["Ending AUM", "AUM YoY %", "Net Flows", "Market Change", "Organic Growth Rate"]
SPLIT_MEASURES = ["Net Flows", "Market Change"]
SEGMENT_MEASURES = ["Ending AUM", "Ending Clients", "Avg AUM per Client",
                    "Fee Yield (bps)", "AUM-Weighted Alpha", "Alpha Signal"]

pandas_rows = []
vals = measures(YEAR)
pandas_rows += [(m, f"Year={YEAR}", vals[m]) for m in FIRM_MEASURES]
for tier in sorted(clients.client_tier.dropna().unique()):
    vals = measures(YEAR, "client_tier", tier)
    pandas_rows += [(m, f"Tier={tier} | Year={YEAR}", vals[m]) for m in SPLIT_MEASURES]
for region in sorted(advisors.region.dropna().unique()):
    vals = measures(YEAR, "region", region)
    pandas_rows += [(m, f"Region={region} | Year={YEAR}", vals[m]) for m in SPLIT_MEASURES]
vals = measures(YEAR, "client_tier", SEGMENT_TIER)
pandas_rows += [(m, f"Tier={SEGMENT_TIER} | Year={YEAR}", vals[m]) for m in SEGMENT_MEASURES]

pd_df = pd.DataFrame(pandas_rows, columns=["measure", "slice", "pandas_value"])

# ---------------------------------------------------------------- compare with Power BI
pbi = pd.read_csv(PBI_FILE, dtype=str).rename(columns={"value": "powerbi_value"})
rec = pd_df.merge(pbi, on=["measure", "slice"], how="outer")


def compare(row):
    p, q, m = row.powerbi_value, row.pandas_value, row.measure
    if pd.isna(p) or pd.isna(q):
        return pd.Series({"abs_diff": None, "match": False})
    if m in TEXT:
        return pd.Series({"abs_diff": None, "match": str(p).strip().lower() == str(q).strip().lower()})
    diff = abs(float(p) - float(q))
    tol = 0.01 if m in CURRENCY else 0 if m in COUNT else 0.0001
    return pd.Series({"abs_diff": diff, "match": diff <= tol})


rec[["abs_diff", "match"]] = rec.apply(compare, axis=1)
rec = rec[["measure", "slice", "powerbi_value", "pandas_value", "abs_diff", "match"]]
rec.to_csv(OUT_FILE, index=False)

print(f"{rec.match.sum()} / {len(rec)} rows match  ->  {OUT_FILE.relative_to(ROOT)}")
bad = rec[~rec.match]
if len(bad):
    print("\nMISMATCHES:")
    print(bad.to_string(index=False))

# ---------------------------------------------------------------- extract check
# The 2024 rows of growth_extract.csv, summed to tier and to region, must match the
# tier and region rows of the reconciliation (currency tolerance 0.01).
ext = pd.read_csv(EXTRACT_FILE)
ext = ext[ext.year == YEAR]
ext_rows = []
for col, label in [("client_tier", "Tier"), ("region", "Region")]:
    sums = ext.groupby(col)[["net_flows", "market_change"]].sum()
    for key, r in sums.iterrows():
        ext_rows.append(("Net Flows", f"{label}={key} | Year={YEAR}", r.net_flows))
        ext_rows.append(("Market Change", f"{label}={key} | Year={YEAR}", r.market_change))

chk = pd.DataFrame(ext_rows, columns=["measure", "slice", "extract_value"])
split_rec = rec[rec.slice.str.startswith(("Tier=", "Region="))
                & rec.measure.isin(SPLIT_MEASURES)][["measure", "slice", "pandas_value"]]
chk = chk.merge(split_rec.rename(columns={"pandas_value": "reconciled_value"}),
                on=["measure", "slice"], how="left")
chk["abs_diff"] = (chk.extract_value - chk.reconciled_value.astype(float)).abs()
chk["match"] = chk.abs_diff <= 0.01
chk.to_csv(EXTRACT_OUT, index=False)

print(f"\nExtract check: {chk.match.sum()} / {len(chk)} tier and region rows match"
      f"  ->  {EXTRACT_OUT.relative_to(ROOT)}")
if (~chk.match).any():
    print(chk[~chk.match].to_string(index=False))
