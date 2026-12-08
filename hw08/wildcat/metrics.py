"""KPI functions for the Wildcat app. No Streamlit code in this file.

Each function takes an already-filtered DataFrame (the monthly table from
wildcat/data.py) and returns one number. They mirror the Assignment 6 DAX
measures behind the Assignment 7 report. Rates are recomputed from sums,
never averaged, and a missing prior year returns NaN, not zero.
"""

import math

NAN = float("nan")


def _last_month(df):
    """The latest month in df with AUM above 0, or None if there is none."""
    with_aum = df[df["ending_aum"] > 0]
    return None if with_aum.empty else with_aum["month"].max()


def ending_aum(df):
    """AUM summed over the last month in df only (a balance, never summed across months); 0 if df has no AUM."""
    last = _last_month(df)
    return 0 if last is None else df.loc[df["month"] == last, "ending_aum"].sum()


def ending_clients(df):
    """Number of clients in the last month in df (a balance, never summed across months); 0 if df has no AUM."""
    last = _last_month(df)
    return 0 if last is None else int(df.loc[df["month"] == last, "clients"].sum())


def total_fees(df):
    """Total fee dollars in df (a flow, summed over all months)."""
    return df["fees"].sum()


def net_flows(df):
    """Deposits minus withdrawals in df (a flow, summed over all months)."""
    return df["net_flows"].sum()


def effective_fee_rate_bps(df):
    """Fees x 12 x 10,000 / fee basis (the AUM the fees were charged on), in basis points; NaN if the fee basis is 0."""
    basis = df["fee_basis"].sum()
    return NAN if basis == 0 else df["fees"].sum() * 12 * 10_000 / basis


def fee_yield_bps(df):
    """Fees x 12 x 10,000 / sum of monthly AUM in df, in basis points (as the HW06 Fee Yield measure); NaN if AUM is 0."""
    aum_sum = df["ending_aum"].sum()
    return NAN if aum_sum == 0 else df["fees"].sum() * 12 * 10_000 / aum_sum


def growth_split(df, year):
    """Ending AUM, Ending AUM LY, AUM YoY %, Net Flows, Market Change = (Ending AUM − LY) − Net Flows, and Organic Growth Rate = Net Flows / LY for one year."""
    this_year = df[df["year"] == year]
    last_year = df[df["year"] == year - 1]

    end = ending_aum(this_year)
    # No prior-year data (e.g. 2020, the first year) gives NaN, not zero.
    end_ly = ending_aum(last_year) if _last_month(last_year) is not None else NAN
    flows = net_flows(this_year)

    return {
        "ending_aum": end,
        "ending_aum_ly": end_ly,
        "aum_yoy_pct": NAN if math.isnan(end_ly) or end_ly == 0 else (end - end_ly) / end_ly,
        "net_flows": flows,
        "market_change": (end - end_ly) - flows,
        "organic_growth_rate": NAN if math.isnan(end_ly) or end_ly == 0 else flows / end_ly,
    }


def weighted_alpha(df):
    """AUM-weighted alpha at the last month in df = alpha_num / alpha_den (suspect returns excluded); NaN if there is no clean AUM."""
    last = _last_month(df)
    if last is None:
        return NAN
    rows = df[df["month"] == last]
    den = rows["alpha_den"].sum()
    return NAN if den == 0 else rows["alpha_num"].sum() / den


def alpha_signal(alpha):
    """'Outperforming' if alpha >= +2%, 'Lagging' if alpha <= -2%, otherwise 'In line'; 'n/a' if alpha is NaN."""
    if alpha is None or math.isnan(alpha):
        return "n/a"
    if alpha >= 0.02:
        return "Outperforming"
    if alpha <= -0.02:
        return "Lagging"
    return "In line"


def pct_change(current, previous, previous_year):
    """Text for an st.metric delta, (current − previous) / |previous|, e.g. '+19.6% vs 2023'; 'n/a' if previous is 0 or NaN."""
    if previous == 0 or math.isnan(previous):
        return f"n/a vs {previous_year}"
    change = (current - previous) / abs(previous) * 100
    return f"{change:+.1f}% vs {previous_year}"


def money(x):
    """Dollar text with the sign first: $12.73B, $48.7M, $512K, -$1.2M; 'n/a' for a missing value (NaN)."""
    if x is None or math.isnan(x):
        return "n/a"
    sign = "-" if x < 0 else ""
    x = abs(x)
    if x >= 1e9:
        return f"{sign}${x / 1e9:.2f}B"
    if x >= 1e6:
        return f"{sign}${x / 1e6:.1f}M"
    return f"{sign}${x / 1e3:.0f}K"
