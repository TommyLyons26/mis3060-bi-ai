"""Client Explorer page: filter clients, download the list, and see one client's return vs. benchmark."""

import math

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from wildcat.metrics import money

BLUE = "#1F5FA8"
GREY = "#8C96A0"

year = st.session_state["year"]
clients = st.session_state["filtered_clients"]

st.title("Client Explorer: which clients beat their benchmarks?")
st.caption(st.session_state["filter_caption"])

year_rows = clients[clients["year"] == year]
if year_rows.empty:
    st.warning("No clients for this selection. Pick at least one client tier and one region in the sidebar.")
    st.stop()

# Each client's position at the end of the selected year: their last snapshot in that year.
year_end = year_rows.sort_values("month").groupby("client_id").tail(1)

# --- Page-specific filters (they apply to this page only) ---
f1, f2, f3 = st.columns([2, 2, 1])
all_profiles = sorted(year_end["risk_profile"].dropna().unique())
profiles = f1.multiselect("Risk profile", all_profiles, default=all_profiles, key="ce_profiles")
max_m = math.ceil(year_end["aum"].max() / 1e6)
aum_range = f2.slider("Ending AUM range ($M)", 0, max_m, (0, max_m), key="ce_aum_range")
exclude_suspect = f3.checkbox("Exclude suspect returns", value=True, key="ce_exclude_suspect",
                              help="Drops clients whose year-end return is flagged as suspect (is_return_suspect = 1).")

shown = year_end[
    year_end["risk_profile"].isin(profiles)
    & year_end["aum"].between(aum_range[0] * 1e6, aum_range[1] * 1e6)
]
if exclude_suspect:
    shown = shown[shown["is_return_suspect"] == 0]

st.caption(
    f"Page filters: Risk profile: {'All' if len(profiles) == len(all_profiles) else ', '.join(profiles) or 'None'}"
    f"  ·  AUM ${aum_range[0]:,}M–${aum_range[1]:,}M  ·  Suspect returns {'excluded' if exclude_suspect else 'included'}"
)
if shown.empty:
    st.warning("No clients match these filters. Widen the AUM range or pick at least one risk profile.")
    st.stop()

# --- Client list ---
beat = (shown["active_alpha_ytd"] > 0).mean()
st.subheader(f"{len(shown):,} clients with {money(shown['aum'].sum())} of AUM; "
             f"{beat:.0%} beat their benchmark in {year}")

client_list = (
    shown.sort_values("aum", ascending=False)
    [["client_id", "client", "client_tier", "risk_profile", "advisor", "region", "benchmark",
      "aum", "return_ytd", "benchmark_return_ytd", "active_alpha_ytd", "is_return_suspect"]]
    .rename(columns={
        "client_id": "Client ID", "client": "Client", "client_tier": "Tier", "risk_profile": "Risk profile",
        "advisor": "Advisor", "region": "Region", "benchmark": "Benchmark", "aum": "Ending AUM",
        "return_ytd": "Return YTD", "benchmark_return_ytd": "Benchmark YTD", "active_alpha_ytd": "Alpha YTD",
        "is_return_suspect": "Suspect return",
    })
)
client_list["Suspect return"] = client_list["Suspect return"].astype(bool)
# Readable units for the table: AUM in $ millions, returns in percent.
client_list["Ending AUM"] = client_list["Ending AUM"] / 1e6
for col in ["Return YTD", "Benchmark YTD", "Alpha YTD"]:
    client_list[col] = client_list[col] * 100

st.dataframe(
    client_list, hide_index=True, width="stretch", height=400,
    column_config={
        "Client ID": st.column_config.NumberColumn(format="%d"),
        "Ending AUM": st.column_config.NumberColumn("Ending AUM", format="$%.2fM"),
        "Return YTD": st.column_config.NumberColumn(format="%.1f%%"),
        "Benchmark YTD": st.column_config.NumberColumn(format="%.1f%%"),
        "Alpha YTD": st.column_config.NumberColumn(format="%+.1f%%"),
        "Suspect return": st.column_config.CheckboxColumn(),
    },
)
st.download_button(
    "Download client list as CSV",
    data=client_list.rename(columns={"Ending AUM": "Ending AUM ($M)", "Return YTD": "Return YTD (%)",
                                     "Benchmark YTD": "Benchmark YTD (%)", "Alpha YTD": "Alpha YTD (pp)"})
    .round(4).to_csv(index=False),
    file_name=f"clients_{year}.csv",
    mime="text/csv",
)

# --- One client's return vs. benchmark ---
st.divider()
options = client_list["Client ID"].tolist()
labels = dict(zip(client_list["Client ID"], client_list["Client"]))
client_id = st.selectbox(
    "Choose a client (largest first)", options,
    format_func=lambda cid: f"{labels[cid]} (ID {cid})", key="ce_client",
)

history = year_rows[year_rows["client_id"] == client_id].sort_values("month")
latest = history.iloc[-1]
alpha = latest["active_alpha_ytd"]

verb = "beat" if alpha >= 0 else "trailed"
st.subheader(f"{latest['client']} {verb} the {latest['benchmark']} benchmark by "
             f"{abs(alpha) * 100:.1f} percentage points in {year}")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Ending AUM", money(latest["aum"]), border=True)
c2.metric("Return YTD", f"{latest['return_ytd']:.1%}", border=True)
c3.metric("Benchmark YTD", f"{latest['benchmark_return_ytd']:.1%}", border=True, help=latest["benchmark"])
c4.metric("Alpha YTD", f"{alpha:+.1%}", border=True)
st.caption(f"{latest['client_tier']} · {latest['risk_profile']} · Advisor: {latest['advisor']} ({latest['region']})")

if latest["is_return_suspect"] == 1:
    st.warning("This client's year-end return is flagged as suspect, so treat the comparison with caution.")

fig = go.Figure()
fig.add_scatter(x=history["month"], y=history["return_ytd"], mode="lines+markers", name=latest["client"],
                line_color=BLUE, hovertemplate="%{x|%b %Y}<br>Client YTD: %{y:.1%}<extra></extra>")
fig.add_scatter(x=history["month"], y=history["benchmark_return_ytd"], mode="lines", name=latest["benchmark"],
                line=dict(color=GREY, dash="dash"), hovertemplate="%{x|%b %Y}<br>Benchmark YTD: %{y:.1%}<extra></extra>")
fig.add_hline(y=0, line_color="#999999", line_width=1)
fig.update_layout(title=f"Year-to-date return vs. {latest['benchmark']}, {year}",
                  legend=dict(orientation="h", y=1.1))
fig.update_yaxes(tickformat=".0%", title=None)
fig.update_xaxes(title=None, dtick="M1", tickformat="%b")
st.plotly_chart(fig, width="stretch")
st.caption(
    f"Line chart of {latest['client']}'s year-to-date return through {year} against the {latest['benchmark']} "
    f"benchmark: {latest['return_ytd']:.1%} vs {latest['benchmark_return_ytd']:.1%} at {latest['month']:%B}."
)
