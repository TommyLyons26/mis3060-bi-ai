"""Data layer for the Wildcat Streamlit app: load the Wildcat CSV files and build
the tables the pages use. Extended from ICE 13's wildcat_data.py.

No caching here: streamlit_app.py calls these functions through one cached
wrapper (@st.cache_data), so the pages never re-read the raw CSV files.
"""

from pathlib import Path

import pandas as pd

# This file sits in hw08/wildcat/, so go up one folder to hw08/ and then into data/wildcat.
DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "wildcat"

# The six files the app uses, and which columns in each are dates.
TABLE_DATE_COLUMNS = {
    "dim_client": [],
    "dim_advisor": [],
    "dim_benchmark": [],
    "fact_portfolio_snapshot": ["snapshot_date"],
    "fact_fees": ["fee_date"],
    "fact_transactions": ["txn_date"],
}

KEYS = ["month", "client_tier", "advisor_id"]


def load_tables():
    """Read the six Wildcat CSVs into a dict keyed by file name, and add each advisor's full name."""
    tables = {}
    for name, date_cols in TABLE_DATE_COLUMNS.items():
        tables[name] = pd.read_csv(DATA_DIR / f"{name}.csv", parse_dates=date_cols)

    # Full advisor name, e.g. "Danielle Johnson".
    advisors = tables["dim_advisor"]
    advisors["advisor"] = advisors["first_name"] + " " + advisors["last_name"]

    return tables


def build_monthly(tables):
    """One row per month x client_tier x advisor_id with ending AUM, clients, fees, fee basis, net flows and the alpha numerator/denominator."""
    # Business rule: AUM is a balance. It is summed across clients within one
    # month here; it must never be summed across months.
    client_tier = tables["dim_client"][["client_id", "client_tier"]]

    # a. Snapshots -> ending AUM, number of clients, and the alpha sums.
    snap = tables["fact_portfolio_snapshot"].merge(client_tier, on="client_id", how="left")
    snap["month"] = snap["snapshot_date"]
    # Alpha counts only rows whose return is not flagged as suspect (is_return_suspect = 0).
    clean = snap["is_return_suspect"] == 0
    snap["alpha_num"] = (snap["aum"] * snap["active_alpha_ytd"]).where(clean, 0)
    snap["alpha_den"] = snap["aum"].where(clean, 0)
    snap_monthly = snap.groupby(KEYS, as_index=False).agg(
        ending_aum=("aum", "sum"),
        clients=("client_id", "nunique"),
        alpha_num=("alpha_num", "sum"),
        alpha_den=("alpha_den", "sum"),
    )

    # b. Fees -> total fees and the AUM they were charged on.
    fees = tables["fact_fees"].merge(client_tier, on="client_id", how="left")
    fees["month"] = fees["fee_date"]
    fee_monthly = fees.groupby(KEYS, as_index=False).agg(
        fees=("amount", "sum"),
        fee_basis=("aum_basis", "sum"),
    )

    # c. Transactions -> net flows (deposits minus withdrawals).
    txn = tables["fact_transactions"]
    txn = txn[txn["txn_type"].isin(["Deposit", "Withdrawal"])].copy()
    txn = txn.merge(client_tier, on="client_id", how="left")
    # First day of the month, same date type as snapshot_date and fee_date.
    txn["month"] = txn["txn_date"].dt.to_period("M").dt.to_timestamp()
    txn["signed_amount"] = txn["amount"].where(txn["txn_type"] == "Deposit", -txn["amount"])
    flow_monthly = txn.groupby(KEYS, as_index=False).agg(
        net_flows=("signed_amount", "sum"),
    )

    # d. Combine a, b and c; keep every row that appears in any of them.
    monthly = (
        snap_monthly
        .merge(fee_monthly, on=KEYS, how="outer")
        .merge(flow_monthly, on=KEYS, how="outer")
    )
    number_cols = ["ending_aum", "clients", "fees", "fee_basis", "net_flows", "alpha_num", "alpha_den"]
    monthly[number_cols] = monthly[number_cols].fillna(0)
    monthly["clients"] = monthly["clients"].astype(int)

    advisors = tables["dim_advisor"][["advisor_id", "advisor", "region"]]
    monthly = monthly.merge(advisors, on="advisor_id", how="left")
    monthly["year"] = monthly["month"].dt.year

    columns = [
        "month", "year", "client_tier", "advisor_id", "advisor", "region",
        "ending_aum", "clients", "fees", "fee_basis", "net_flows", "alpha_num", "alpha_den",
    ]
    return monthly[columns].sort_values(KEYS).reset_index(drop=True)


def client_snapshots(tables):
    """One row per client x month (not aggregated) with client name, tier, risk profile, advisor, region, benchmark name, AUM and returns."""
    clients = tables["dim_client"][["client_id", "first_name", "last_name", "client_tier", "risk_profile", "is_active"]]
    advisors = tables["dim_advisor"][["advisor_id", "advisor", "region"]]
    benchmarks = tables["dim_benchmark"][["benchmark_id", "name"]].rename(columns={"name": "benchmark"})

    snap = (
        tables["fact_portfolio_snapshot"]
        .merge(clients, on="client_id", how="left")
        .merge(advisors, on="advisor_id", how="left")   # the snapshot's advisor, as in the Power BI model
        .merge(benchmarks, on="benchmark_id", how="left")
    )
    snap["month"] = snap["snapshot_date"]
    snap["year"] = snap["month"].dt.year
    snap["client"] = snap["first_name"] + " " + snap["last_name"]

    columns = [
        "month", "year", "client_id", "client", "client_tier", "risk_profile", "is_active",
        "advisor_id", "advisor", "region", "benchmark_id", "benchmark",
        "aum", "return_ytd", "benchmark_return_ytd", "active_alpha_ytd", "is_return_suspect",
    ]
    return snap[columns].sort_values(["client_id", "month"]).reset_index(drop=True)
