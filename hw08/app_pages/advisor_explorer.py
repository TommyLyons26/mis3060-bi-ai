"""Advisor Explorer page: a scorecard of every advisor, and a drill into one advisor."""

import math

import pandas as pd
import plotly.express as px
import streamlit as st

from wildcat.metrics import (
    ending_aum, ending_clients, fee_yield_bps, growth_split, money, weighted_alpha, alpha_signal,
)

BLUE = "#1F5FA8"
ORANGE = "#E07B1F"
GREY = "#B8C2CC"
FLAG_BPS = 3  # an advisor is flagged when their fee yield is more than 3 bps above or below the firm's

year = st.session_state["year"]
filtered = st.session_state["filtered"]
clients = st.session_state["filtered_clients"]

st.title("Advisor Explorer: how do advisors compare on size and pricing?")
st.caption(st.session_state["filter_caption"])

selected_year = filtered[filtered["year"] == year]
if selected_year.empty:
    st.warning("No data for this selection. Pick at least one client tier and one region in the sidebar.")
    st.stop()


def flag(gap):
    """'Above firm' if the gap is over +3 bps, 'Below firm' if under −3 bps, otherwise 'In line'."""
    if math.isnan(gap):
        return "n/a"
    if gap > FLAG_BPS:
        return "Above firm"
    if gap < -FLAG_BPS:
        return "Below firm"
    return "In line"


# --- Scorecard: one row per advisor, for the selected year ---
firm_yield = fee_yield_bps(selected_year)
rows = []
for (advisor, region), group in selected_year.groupby(["advisor", "region"]):
    adv_yield = fee_yield_bps(group)
    gap = adv_yield - firm_yield
    rows.append({
        "Advisor": advisor,
        "Region": region,
        "Ending AUM ($M)": ending_aum(group) / 1e6,
        "Clients": ending_clients(group),
        "Fee yield (bps)": adv_yield,
        "Gap vs firm (bps)": gap,
        "Flag": flag(gap),
    })
scorecard = pd.DataFrame(rows).sort_values("Ending AUM ($M)", ascending=False).reset_index(drop=True)

above = (scorecard["Flag"] == "Above firm").sum()
below = (scorecard["Flag"] == "Below firm").sum()
st.subheader(f"{above} advisor(s) price above the firm and {below} below it "
             f"(more than ±{FLAG_BPS} bps from the firm's {firm_yield:.1f} bps in {year})")
st.dataframe(
    scorecard, hide_index=True, width="stretch",
    column_config={
        "Ending AUM ($M)": st.column_config.NumberColumn("Ending AUM", format="$%.1fM"),
        "Clients": st.column_config.NumberColumn(format="%d"),
        "Fee yield (bps)": st.column_config.NumberColumn(format="%.1f bps"),
        "Gap vs firm (bps)": st.column_config.NumberColumn(format="%+.1f bps"),
        "Flag": st.column_config.TextColumn(help=f"Fee yield more than {FLAG_BPS} bps above or below the firm"),
    },
)
st.caption(
    f"Fee yield = fees × 12 × 10,000 ÷ the sum of monthly AUM. The firm figure ({firm_yield:.1f} bps) covers every "
    "advisor in the current sidebar filters. A higher fee yield does not by itself mean overcharging: "
    "advisors with more smaller (Retail) clients naturally show higher rates."
)
st.download_button(
    "Download scorecard as CSV",
    data=scorecard.round(2).to_csv(index=False),
    file_name=f"advisor_scorecard_{year}.csv",
    mime="text/csv",
)

# --- Gap vs firm, sorted, flagged advisors in the accent colour ---
gaps = scorecard.sort_values("Gap vs firm (bps)")
fig = px.bar(
    gaps, x="Gap vs firm (bps)", y="Advisor", orientation="h",
    title=f"Fee yield gap vs firm in {year}: flagged advisors (beyond ±{FLAG_BPS} bps) highlighted",
    text=gaps["Gap vs firm (bps)"].map(lambda v: f"{v:+.1f}"),
)
fig.update_traces(
    marker_color=[GREY if f == "In line" else BLUE for f in gaps["Flag"]],
    textposition="outside", cliponaxis=False,
    hovertemplate="%{y}<br>Gap vs firm: %{x:+.1f} bps<extra></extra>",
)
fig.add_vline(x=0, line_color="#666666", line_width=1)
fig.update_xaxes(title="bps vs firm", zeroline=True)
fig.update_yaxes(title=None)
fig.update_layout(height=650)
st.plotly_chart(fig, width="stretch")
# Caption lists the highest gaps; say how many are listed, so it stays true when few advisors are left.
n_advisors = len(gaps)
listed = "; ".join(f"{r.Advisor} {r._6:+.1f} bps" for r in gaps.iloc[::-1].head(5).itertuples())
if n_advisors <= 5:
    note = f"(all {n_advisors} advisor{'s' if n_advisors != 1 else ''} shown)"
else:
    note = f"… (the five highest of {n_advisors} advisors shown here; all are in the table above)"
st.caption(f"Bar chart of each advisor's fee yield minus the firm's, sorted: {listed} {note}.")

# --- Drill into one advisor ---
st.divider()
advisor = st.selectbox("Choose an advisor to drill into", scorecard["Advisor"], key="advisor")

adv_all = filtered[filtered["advisor"] == advisor]
adv_year = adv_all[adv_all["year"] == year]
if adv_year.empty:
    st.warning(f"{advisor} has no data in {year} for the current filters.")
    st.stop()

g = growth_split(adv_all, year)
alpha = weighted_alpha(adv_year)
row = scorecard.loc[scorecard["Advisor"] == advisor].iloc[0]

st.subheader(f"{advisor} · {row['Region']} · {year}")
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Ending AUM", money(g["ending_aum"]), border=True,
          delta=None if math.isnan(g["aum_yoy_pct"]) else f"{g['aum_yoy_pct']:+.1%} vs {year - 1}")
c2.metric("Clients", f"{ending_clients(adv_year):,}", border=True)
c3.metric("Fee yield", f"{row['Fee yield (bps)']:.1f} bps", border=True,
          delta=f"{row['Gap vs firm (bps)']:+.1f} bps vs firm", delta_color="off")
c4.metric("Net Flows", money(g["net_flows"]), border=True)
c5.metric("AUM-Weighted Alpha", "n/a" if math.isnan(alpha) else f"{alpha:+.2%}", border=True,
          delta=alpha_signal(alpha), delta_color="off",
          help="Within ±2% of benchmark = In line; ≥ +2% Outperforming; ≤ −2% Lagging. Suspect returns excluded.")

left, right = st.columns(2)

with left:
    trend = adv_all.groupby("month", as_index=False)["ending_aum"].sum()
    first, last = trend.iloc[0], trend.iloc[-1]
    fig = px.line(
        trend, x="month", y="ending_aum", markers=True,
        title=(f"{advisor}'s AUM went from {money(first['ending_aum'])} ({first['month']:%b %Y})<br>"
               f"to {money(last['ending_aum'])} ({last['month']:%b %Y})"),
    )
    fig.update_traces(line_color=BLUE, marker_color=BLUE,
                      hovertemplate="%{x|%b %Y}<br>AUM: $%{y:,.0f}<extra></extra>")
    fig.add_vrect(x0=pd.Timestamp(year, 1, 1), x1=pd.Timestamp(year, 12, 1),
                  fillcolor=BLUE, opacity=0.08, line_width=0)
    fig.update_yaxes(rangemode="tozero", tickprefix="$", title=None)
    fig.update_xaxes(title=None)
    st.plotly_chart(fig, width="stretch")
    st.caption(f"Line chart of {advisor}'s month-end AUM, {first['month']:%B %Y} "
               f"({money(first['ending_aum'])}) to {last['month']:%B %Y} ({money(last['ending_aum'])}); {year} shaded.")

with right:
    adv_clients = clients[(clients["advisor"] == advisor) & (clients["year"] == year)]
    last_month = adv_clients["month"].max()
    # Clients still with the advisor at the end of the year: those in the year's last snapshot.
    year_end = adv_clients[adv_clients["month"] == last_month]
    if year_end.empty:
        st.info(f"No client snapshots for {advisor} in {year} with the current filters.")
        st.stop()
    top10 = (
        year_end.nlargest(10, "aum")
        [["client", "client_tier", "risk_profile", "aum", "active_alpha_ytd"]]
        .rename(columns={"client": "Client", "client_tier": "Tier", "risk_profile": "Risk profile",
                         "aum": "Ending AUM", "active_alpha_ytd": "Alpha YTD"})
    )
    share = top10["Ending AUM"].sum() / year_end["aum"].sum()
    largest_name, largest_aum = top10["Client"].iloc[0], top10["Ending AUM"].iloc[0]
    top10["Ending AUM"] = top10["Ending AUM"] / 1e6   # $ millions for the table
    top10["Alpha YTD"] = top10["Alpha YTD"] * 100      # percent
    st.markdown(f"**Top 10 clients hold {share:.0%} of {advisor}'s AUM at the end of {year}**")
    st.dataframe(
        top10, hide_index=True, width="stretch",
        column_config={
            "Ending AUM": st.column_config.ProgressColumn(
                format="$%.1fM", min_value=0, max_value=float(top10["Ending AUM"].max())),
            "Alpha YTD": st.column_config.NumberColumn(format="%+.1f%%"),
        },
    )
    st.caption(f"Table of {advisor}'s ten largest clients at the end of {year}, by ending AUM; "
               f"the largest is {largest_name} ({money(largest_aum)}).")
