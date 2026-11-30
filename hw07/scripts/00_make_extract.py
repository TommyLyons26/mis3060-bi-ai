"""
00_make_extract.py
MIS 3060 HW07 - build a small aggregated extract for prototyping the AUM growth page.

Input (the same source files the Assignment 6 script reads)
  ../hw06/Wildcat Capital Clean/fact_portfolio_snapshot.csv
  ../hw06/Wildcat Capital Clean/fact_transactions.csv
  ../hw06/Wildcat Capital Clean/dim_client.csv
  ../hw06/Wildcat Capital Clean/dim_advisor.csv
Output
  data/growth_extract.csv
    year, client_tier, region, ending_aum, ending_aum_ly, net_flows, market_change

Grain: one row per year x client tier x region (5 x 3 x 5 = 75 rows).
Run from anywhere:  python scripts/00_make_extract.py
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent            # hw07/
SRC = ROOT.parent / "hw06" / "Wildcat Capital Clean"     # same CSVs as Assignment 6
OUT_FILE = ROOT / "data" / "growth_extract.csv"
KEYS = ["year", "client_tier", "region"]

# ---------------------------------------------------------------- load data (CSV only)
snap = pd.read_csv(SRC / "fact_portfolio_snapshot.csv", parse_dates=["snapshot_date"])
txns = pd.read_csv(SRC / "fact_transactions.csv", parse_dates=["txn_date"])
clients = pd.read_csv(SRC / "dim_client.csv", usecols=["client_id", "client_tier"])
advisors = pd.read_csv(SRC / "dim_advisor.csv", usecols=["advisor_id", "region"])

# Same relationships as the Power BI model:
#   fact[client_id]  -> dim_client[client_id]   (client tier)
#   fact[advisor_id] -> dim_advisor[advisor_id] (region of the client's advisor)
snap = snap.merge(clients, on="client_id", how="left").merge(advisors, on="advisor_id", how="left")
txns = txns.merge(clients, on="client_id", how="left").merge(advisors, on="advisor_id", how="left")

# ---------------------------------------------------------------- ending_aum (balance)
# The December month-end snapshot of each year (dated YYYY-12-01 in the source).
dec = snap[snap.snapshot_date.dt.month == 12]
ending = dec.groupby(KEYS, as_index=False).aum.sum().rename(columns={"aum": "ending_aum"})

# ---------------------------------------------------------------- net_flows (flow)
# Same definition as the Net Flows measure: Deposit amounts minus Withdrawal amounts
# (amounts are stored as positive numbers), summed over the calendar year.
txns["year"] = txns.txn_date.dt.year
sign = txns.txn_type.map({"Deposit": 1, "Withdrawal": -1})
flows = (txns.assign(signed=txns.amount * sign)
         .dropna(subset=["signed"])
         .groupby(KEYS, as_index=False).signed.sum()
         .rename(columns={"signed": "net_flows"}))

# ---------------------------------------------------------------- full 75-row grid
years = sorted(snap.snapshot_date.dt.year.unique())
grid = pd.MultiIndex.from_product(
    [years, sorted(clients.client_tier.dropna().unique()), sorted(advisors.region.dropna().unique())],
    names=KEYS).to_frame(index=False)

out = (grid.merge(ending, on=KEYS, how="left")
           .merge(flows, on=KEYS, how="left"))
out["net_flows"] = out.net_flows.fillna(0.0)   # no deposits or withdrawals in that cell = 0 flow

# ---------------------------------------------------------------- ending_aum_ly and market_change
# The same tier x region balance one year earlier. Blank (NaN) for the first year in the data.
prior = out[KEYS + ["ending_aum"]].copy()
prior["year"] = prior.year + 1
out = out.merge(prior.rename(columns={"ending_aum": "ending_aum_ly"}), on=KEYS, how="left")
out["market_change"] = out.ending_aum - out.ending_aum_ly - out.net_flows   # NaN when ly is blank

out = out[KEYS + ["ending_aum", "ending_aum_ly", "net_flows", "market_change"]]
out = out.sort_values(KEYS).round(2)

OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
out.to_csv(OUT_FILE, index=False)

# ---------------------------------------------------------------- quick checks
assert len(out) == len(years) * 3 * 5, f"expected 75 rows, got {len(out)}"
missing = out[out.ending_aum.isna()]
if len(missing):
    print("WARNING: cells with no December snapshot:\n", missing[KEYS].to_string(index=False))

print(f"{len(out)} rows -> {OUT_FILE.relative_to(ROOT)}")
firm = out.groupby("year")[["ending_aum", "ending_aum_ly", "net_flows", "market_change"]].sum(min_count=1)
print("\nFirm totals by year (should match Power BI Ending AUM, Ending AUM LY, Net Flows, Market Change):")
print(firm.to_string(float_format=lambda v: f"{v:,.2f}"))
