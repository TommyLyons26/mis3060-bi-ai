"""Growth Overview page: the Assignment 7 growth analysis rebuilt in Streamlit."""

import math

import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import streamlit as st

from wildcat.metrics import growth_split, money, ending_aum

BLUE = "#1F5FA8"     # accent: Market Change, and AUM
ORANGE = "#E07B1F"   # Net Flows
GREY = "#B8C2CC"     # totals (beginning and ending AUM)

year = st.session_state["year"]
filtered = st.session_state["filtered"]


def split_by(column):
    """Net Flows and Market Change for each value of one column (client_tier or region), for the selected year."""
    rows = []
    for value, group in filtered.groupby(column):
        split = growth_split(group, year)
        rows.append({column: value, "Market Change": split["market_change"], "Net Flows": split["net_flows"]})
    return pd.DataFrame(rows).sort_values("Market Change", ascending=True)  # ascending: largest bar ends up on top


def split_chart(df, column, title):
    """Grouped horizontal bars of Market Change and Net Flows, from zero, labelled in $M."""
    long = df.melt(id_vars=column, var_name="Measure", value_name="Amount")
    long["Label"] = long["Amount"].map(money)
    fig = px.bar(
        long, x="Amount", y=column, color="Measure", orientation="h", barmode="group",
        text="Label", title=title,
        color_discrete_map={"Market Change": BLUE, "Net Flows": ORANGE},
        category_orders={column: list(df[column]), "Measure": ["Market Change", "Net Flows"]},
    )
    fig.update_traces(textposition="outside", cliponaxis=False,
                      hovertemplate="%{y}<br>%{fullData.name}: $%{x:,.0f}<extra></extra>")
    fig.update_xaxes(rangemode="tozero", tickprefix="$", title=None, showticklabels=False)
    fig.update_yaxes(title=None, autorange="reversed")
    # Half-width chart: break the insight title onto two lines at the semicolon so it is not cut off.
    fig.update_layout(title_text=title.replace("; ", ";<br>"), legend_title_text=None,
                      legend=dict(orientation="h", y=1.08), margin=dict(r=60, t=90))
    return fig


# --- Title and active-filter caption ---
st.title("Growth Overview: where did AUM growth come from?")
st.caption(st.session_state["filter_caption"])

selected_year = filtered[filtered["year"] == year]
if selected_year.empty:
    st.warning("No data for this selection. Pick at least one client tier and one region in the sidebar.")
    st.stop()

g = growth_split(filtered, year)

# --- KPI cards ---
col1, col2, col3, col4 = st.columns(4)
col1.metric(
    "Ending AUM", money(g["ending_aum"]),
    delta=None if math.isnan(g["aum_yoy_pct"]) else f"{g['aum_yoy_pct']:+.1%} vs {year - 1}",
    border=True, help="AUM at the last month of the year (a balance).",
)
col2.metric("Net Flows", money(g["net_flows"]), border=True,
            help="Deposits minus withdrawals over the year (net new money).")
col3.metric("Market Change", money(g["market_change"]), border=True,
            help="(Ending AUM − prior-year Ending AUM) − Net Flows: everything except net new money.")
col4.metric("Organic Growth Rate",
            "n/a" if math.isnan(g["organic_growth_rate"]) else f"{g['organic_growth_rate']:.2%}",
            border=True, help="Net Flows ÷ prior-year Ending AUM.")

# 2020 is the first year in the data: there is no prior-year balance to split.
if math.isnan(g["ending_aum_ly"]):
    st.warning(f"{year} is the first year in the data, so there is no prior-year balance to split growth into "
               "net flows and market change. Pick a later year in the sidebar.")
    st.stop()

# --- Waterfall: beginning AUM -> net flows -> market change -> ending AUM ---
change = g["ending_aum"] - g["ending_aum_ly"]
if change >= 0 and g["market_change"] >= 0 and g["net_flows"] >= 0:
    bridge_title = (f"{year} AUM grew {money(change)}: {g['market_change'] / change:.0%} from markets, "
                    f"{g['net_flows'] / change:.0%} from net new money")
else:
    bridge_title = (f"{year} AUM {'rose' if change >= 0 else 'fell'} {money(abs(change))}: "
                    f"markets {'+' if g['market_change'] >= 0 else ''}{money(g['market_change'])}, "
                    f"net new money {'+' if g['net_flows'] >= 0 else ''}{money(g['net_flows'])}")

values = [g["ending_aum_ly"], g["net_flows"], g["market_change"], g["ending_aum"]]
fig = go.Figure(go.Waterfall(
    x=[f"Dec {year - 1} AUM", "Net flows", "Market change", f"Dec {year} AUM"],
    measure=["absolute", "relative", "relative", "total"],
    y=values,
    text=[money(v) for v in values],
    textposition="outside",
    increasing={"marker": {"color": BLUE}},
    decreasing={"marker": {"color": ORANGE}},
    totals={"marker": {"color": GREY}},
    connector={"line": {"color": "#999999", "width": 1, "dash": "dot"}},
    hovertemplate="%{x}: $%{y:,.0f}<extra></extra>",
))
fig.update_layout(title=bridge_title, showlegend=False, margin=dict(t=60))
fig.update_yaxes(rangemode="tozero", showticklabels=False, title=None)
st.plotly_chart(fig, width="stretch")
st.caption(
    f"Waterfall of {year} AUM: {money(g['ending_aum_ly'])} at the end of {year - 1}, "
    f"net flows {money(g['net_flows'])}, market change {money(g['market_change'])}, "
    f"{money(g['ending_aum'])} at the end of {year}. "
    "**Market Change** is the part of the year's AUM change not explained by net new money "
    "(deposits − withdrawals): investment performance plus fees and other cash effects."
)

# --- The same split by client tier and by region ---
left, right = st.columns(2)

with left:
    tiers = split_by("client_tier")
    # Name the tier with the biggest market move (gain or loss) and the one with the most new money.
    big_mkt = tiers.loc[tiers["Market Change"].abs().idxmax()]
    top_nf = tiers.loc[tiers["Net Flows"].idxmax()]
    move = "gain" if big_mkt["Market Change"] >= 0 else "loss"
    title = (f"{big_mkt['client_tier']} had the largest market {move} ({money(big_mkt['Market Change'])}); "
             f"{top_nf['client_tier']} brought in the most new money ({money(top_nf['Net Flows'])})")
    st.plotly_chart(split_chart(tiers, "client_tier", title), width="stretch")
    st.caption("By client tier, market change and net flows: " + "; ".join(
        f"{r.client_tier} {money(r._2)} and {money(r._3)}" for r in tiers.iloc[::-1].itertuples()) + ".")

with right:
    regions = split_by("region")
    total = regions[["Market Change", "Net Flows"]].sum()
    regions_chg = regions["Market Change"] + regions["Net Flows"]
    if total["Market Change"] >= 0 and total["Net Flows"] >= 0 and total.sum() > 0:
        top_r = regions.loc[regions_chg.idxmax()]
        title = (f"{top_r['region']} added the most AUM ({money(regions_chg.max())}); across regions, "
                 f"{total['Market Change'] / total.sum():.0%} of the change came from markets")
    else:
        # Down year: a percentage share of a negative change is meaningless, so show dollars.
        big_r = regions.loc[regions_chg.abs().idxmax()]
        big_chg = big_r["Market Change"] + big_r["Net Flows"]
        title = (f"{big_r['region']} had the largest change ({money(big_chg)}); across regions, "
                 f"markets {money(total['Market Change'])} vs. net new money {money(total['Net Flows'])}")
    st.plotly_chart(split_chart(regions, "region", title), width="stretch")
    st.caption("By region, market change and net flows: " + "; ".join(
        f"{r.region} {money(r._2)} and {money(r._3)}" for r in regions.iloc[::-1].itertuples()) + ".")

# --- AUM trend (all months, selected year shaded) ---
trend = filtered.groupby("month", as_index=False)["ending_aum"].sum()
first, last = trend.iloc[0], trend.iloc[-1]
fig = px.line(
    trend, x="month", y="ending_aum", markers=True,
    title=(f"AUM went from {money(first['ending_aum'])} in {first['month']:%b %Y} "
           f"to {money(last['ending_aum'])} in {last['month']:%b %Y}"),
)
fig.update_traces(line_color=BLUE, marker_color=BLUE,
                  hovertemplate="%{x|%b %Y}<br>AUM: $%{y:,.0f}<extra></extra>")
fig.add_vrect(x0=pd.Timestamp(year, 1, 1), x1=pd.Timestamp(year, 12, 1),
              fillcolor=BLUE, opacity=0.08, line_width=0,
              annotation_text=str(year), annotation_position="top left")
fig.update_yaxes(rangemode="tozero", tickprefix="$", title=None)
fig.update_xaxes(title=None)
st.plotly_chart(fig, width="stretch")
st.caption(
    f"Line chart of month-end AUM from {first['month']:%B %Y} ({money(first['ending_aum'])}) "
    f"to {last['month']:%B %Y} ({money(last['ending_aum'])}); {year} is shaded. "
    "Each point is that month's balance; balances are never added across months."
)

with st.expander("Show the data"):
    table = pd.concat([
        tiers.assign(Group="Client tier").rename(columns={"client_tier": "Segment"}),
        regions.assign(Group="Region").rename(columns={"region": "Segment"}),
    ])[["Group", "Segment", "Market Change", "Net Flows"]]
    st.dataframe(
        table, hide_index=True, width="stretch",
        column_config={
            "Market Change": st.column_config.NumberColumn(format="dollar"),
            "Net Flows": st.column_config.NumberColumn(format="dollar"),
        },
    )
