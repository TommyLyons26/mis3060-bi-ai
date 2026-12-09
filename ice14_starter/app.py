"""Final Trades scorecard (MIS3060 ICE 14).

Would following the 2025 CNBC Halftime Report "Final Trades" picks have beaten the market?
All numbers come from the functions in market.py; this file only displays them.
Run with:  streamlit run app.py
"""
from datetime import date

import pandas as pd
import plotly.express as px
import plotly.io as pio
import streamlit as st

import market

st.set_page_config(page_title="Final Trades Scorecard", page_icon="📈", layout="wide")


# ---------- helpers ---------------------------------------------------------------------------
def money(x: float) -> str:
    """$1,234 for gains and -$1,234 for losses (not $-1,234)."""
    return f"-${abs(x):,.0f}" if x < 0 else f"${x:,.0f}"


def pct(x: float) -> str:
    return "n/a" if pd.isna(x) else f"{x:.1%}"


# Business-TV colour scheme: deep navy, broadcast blue, orange and gold accents
NAVY, BLUE, ORANGE, GOLD, GREY = "#0B1F3A", "#005594", "#F37021", "#FCB711", "#8A94A6"
UP, DOWN = "#0DB14B", "#E4002B"                           # green / red for the ticker tape
FONT = "Helvetica Neue, Arial, sans-serif"

# Every Plotly chart: clean white background, bold navy titles, the same font
_tmpl = pio.templates["plotly_white"]
_tmpl.layout.font = dict(family=FONT, color=NAVY)
_tmpl.layout.title = dict(font=dict(family=FONT, size=17, color=NAVY, weight="bold"))
_tmpl.layout.colorway = [BLUE, ORANGE, GOLD, GREY]
pio.templates["tv"] = _tmpl
px.defaults.template = "tv"

st.markdown(f"""
<style>
  html, body, [class*="css"] {{ font-family: {FONT}; }}
  /* broadcast header */
  .tv-banner {{ background: linear-gradient(90deg, {NAVY} 0%, {BLUE} 100%); color: white;
               padding: 18px 24px 14px; border-radius: 6px; border-bottom: 5px solid {GOLD}; }}
  .tv-banner h1 {{ color: white; font-size: 2.1rem; font-weight: 800; letter-spacing: 1px;
                  text-transform: uppercase; margin: 0; padding: 0; }}
  .tv-banner p {{ color: #DCE6F2; margin: 4px 0 0; font-size: 1rem; }}
  .tv-badge {{ display: inline-block; font-size: .75rem; font-weight: 800; letter-spacing: 1px;
              padding: 2px 9px; border-radius: 3px; margin-left: 10px; vertical-align: middle; }}
  .tv-live {{ background: {DOWN}; color: white; }}
  .tv-snap {{ background: {GOLD}; color: {NAVY}; }}
  /* scrolling ticker tape */
  .tape {{ background: {NAVY}; overflow: hidden; white-space: nowrap; border-radius: 0 0 6px 6px;
          padding: 7px 0; margin: -2px 0 10px; font-weight: 700; font-size: .95rem; }}
  .tape-inner {{ display: inline-block; padding-left: 100%; animation: tape 90s linear infinite; }}
  .tape:hover .tape-inner {{ animation-play-state: paused; }}
  .tape span {{ margin: 0 22px; color: white; }}
  .tape .up {{ color: {UP}; }} .tape .down {{ color: {DOWN}; }}
  @keyframes tape {{ 0% {{ transform: translateX(0); }} 100% {{ transform: translateX(-100%); }} }}
  /* KPI cards */
  [data-testid="stMetric"] {{ border-top: 4px solid {BLUE} !important; background: #F7F9FC; }}
  [data-testid="stMetricLabel"] p {{ text-transform: uppercase; letter-spacing: .5px; font-weight: 700;
                                    color: {NAVY}; font-size: .8rem; }}
  [data-testid="stMetricValue"] {{ font-weight: 800; color: {NAVY}; }}
  /* tabs */
  [data-testid="stTab"] p {{ text-transform: uppercase; font-weight: 700; letter-spacing: .5px; }}
  /* sidebar */
  [data-testid="stSidebar"] {{ background: {NAVY}; }}
  [data-testid="stSidebar"] h2, [data-testid="stSidebar"] label p,
  [data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {{ color: white !important; }}
</style>
""", unsafe_allow_html=True)
PCT = st.column_config.NumberColumn(format="percent")     # 0.123 shows as 12.30%
USD = st.column_config.NumberColumn(format="dollar")      # -1041 shows as -$1,041.00


@st.cache_data(ttl=6 * 60 * 60, show_spinner="Loading prices…")   # remember for 6 hours
def load_prices(tickers: tuple, live: bool):
    return market.get_prices(list(tickers), market.PRICE_START, date.today().isoformat(), live=live)


# ---------- data ------------------------------------------------------------------------------
trades_all = market.load_trades()

# ---------- sidebar ---------------------------------------------------------------------------
st.sidebar.header("Settings")
live = st.sidebar.toggle("Try live prices (Yahoo Finance)", value=False,
                         help="Downloads about 300 tickers, so it is slow. Falls back to the snapshot CSV if it fails.")
horizon_label = st.sidebar.selectbox("Holding period", list(market.HORIZONS),
                                     index=list(market.HORIZONS).index("12 months (252 trading days)"))
horizon_days = market.HORIZONS[horizon_label]

all_analysts = sorted(trades_all["guest"].unique())
analysts = st.sidebar.multiselect("Analysts to include", all_analysts, default=all_analysts)

# ---------- prices ----------------------------------------------------------------------------
tickers = tuple(sorted(set(trades_all["ticker"]) | {market.BENCH}))
prices, source = load_prices(tickers, live)
last_price_date = prices["date"].max()

# ---------- title and captions ----------------------------------------------------------------
badge = ('<span class="tv-badge tv-live">● LIVE</span>' if source.startswith("live")
         else '<span class="tv-badge tv-snap">SNAPSHOT</span>')
st.markdown(f"""
<div class="tv-banner">
  <h1>📈 Final Trades Scorecard {badge}</h1>
  <p>Would buying every 2025 <i>Halftime Report</i> Final Trade have beaten simply buying <b>SPY</b>?
     $1,000 per mention, held for <b>{horizon_label.lower()}</b>.</p>
</div>
""", unsafe_allow_html=True)

trades = trades_all[trades_all["guest"].isin(analysts)]
if trades.empty:
    st.warning("No mentions match these filters. Pick at least one analyst in the sidebar.")
    st.stop()

r = market.mention_returns(trades, prices, horizon_days)
s = market.summary(r)

skipped = trades[~trades["mention_id"].isin(r["mention_id"])]
no_prices = int((~skipped["ticker"].isin(set(prices["ticker"]))).sum())
not_reached = len(skipped) - no_prices
reasons = []
if not_reached:
    reasons.append(f"{not_reached} have not reached the holding period yet (or miss a price)")
if no_prices:
    reasons.append(f"{no_prices} have no price data")
reason_text = f" — skipped: {'; '.join(reasons)}." if reasons else "."

st.caption(f"Prices: **{source}** · last price date **{last_price_date:%b %d, %Y}** · "
           f"**{s['mentions']:,} of {len(trades):,} mentions included**{reason_text}")

if s["mentions"] == 0:
    st.warning("None of the selected mentions have reached this holding period yet. "
               "Try a shorter holding period or more analysts.")
    st.stop()

# ---------- ticker tape: most-picked tickers, average excess vs SPY ---------------------------------
tape = [(t, market.summary(g)) for t, g in r.groupby("ticker")]
tape = sorted(tape, key=lambda x: -x[1]["mentions"])[:40]
items = "".join(
    f'<span>{t} <span class="{"up" if v["avg_excess"] >= 0 else "down"}">'
    f'{"▲" if v["avg_excess"] >= 0 else "▼"} {v["avg_excess"]:+.1%}</span></span>' for t, v in tape)
st.markdown(f'<div class="tape"><div class="tape-inner">'
            f'<span style="color:{GOLD}">FINAL TRADES vs SPY · {horizon_label.upper()}</span>{items}</div></div>',
            unsafe_allow_html=True)

# ---------- how to read this (for non-finance readers) ------------------------------------------
with st.expander("📖 How to read this (no finance background needed)"):
    st.markdown(f"""
**The experiment.** Every weekday, guests on CNBC's *Halftime Report* end the show with one stock they like:
their "Final Trade". This app pretends you put **$1,000** into every one of those picks in 2025 and asks
whether you would have done better than the simplest alternative: putting the same money into **SPY**.

**What is SPY?** A single fund that owns the 500 biggest US companies, basically "the whole stock market".
Most professionals fail to beat it, so it is the standard yardstick. To be fair, SPY is bought and sold on
**exactly the same days** as each pick.

**Holding period.** How long each pick is held before we check the result (chosen in the sidebar).
"Trading days" are days the stock market was open; about 21 make a month, 252 make a year.

**The numbers on the cards**
- **Average return:** how much a typical $1,000 grew or shrank. 10% means $1,000 became $1,100.
- **vs SPY (the small coloured number):** the pick's return *minus* SPY's return over the same dates,
  called **excess return**. Green and positive means the picks beat the market; red and negative means
  you would have done better just buying SPY.
- **Beat SPY:** the share of picks that did better than SPY. Above 50% means most picks won; below 50%
  means most lost to the market.
- **Total P&L:** "profit and loss", the dollars gained or lost across all picks combined.

**Right now, with your filters:** the average pick returned **{pct(s['avg_return'])}** while SPY returned
**{pct(s['avg_spy_return'])}** over the same dates, so the excess is **{s['avg_excess']:+.1%}**.
**{pct(s['hit_rate'])}** of picks beat SPY. A pick can still make money (positive return) and lose to the
market (negative excess). That is the key thing this app measures.

**Fine print.** Prices include dividends. Picks are bought at the closing price on the episode day (or the
next day the market was open). Picks that have not been held long enough yet are left out.
""")

# ---------- KPI cards -------------------------------------------------------------------------
c1, c2, c3, c4 = st.columns(4)
c1.metric("Mentions included", f"{s['mentions']:,}", border=True)
c2.metric("Average return", pct(s["avg_return"]),
          delta=f"{s['avg_excess']:+.1%} vs SPY", border=True,
          help=f"SPY over the same dates averaged {pct(s['avg_spy_return'])}.")
c3.metric("Beat SPY", pct(s["hit_rate"]), border=True,
          help="Share of mentions whose return was higher than SPY's over the same dates.")
c4.metric("Total P&L ($1,000 each)", money(s["pnl"]), border=True,
          help=f"{s['mentions']:,} mentions × $1,000 = {money(s['mentions'] * market.STAKE)} invested.")

# ---------- tabs ------------------------------------------------------------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs(["Holding period", "Follow the picks", "Analysts", "Mentions", "Ticker lookup"])

# 1) Holding period ----------------------------------------------------------------------------
with tab1:
    curve = market.holding_curve(trades, prices)
    if curve.empty or curve["mentions"].iloc[0] == 0:
        st.warning("None of the selected mentions have reached 12 months yet, so there is no curve to draw.")
    else:
        behind = int((curve["avg_excess"] < 0).sum())
        last = curve.iloc[-1]
        if behind == len(curve):
            title = f"The picks trailed SPY at every holding period, by {abs(last['avg_excess']):.1%} at 12 months"
        elif behind == 0:
            title = f"The picks beat SPY at every holding period, by {last['avg_excess']:.1%} at 12 months"
        else:
            title = (f"The picks trailed SPY at {behind} of {len(curve)} holding periods; "
                     f"{last['avg_excess']:+.1%} vs SPY at 12 months")
        chart = curve.rename(columns={"avg_return": "Final Trades picks", "avg_spy_return": "SPY"})
        chart = chart.melt(id_vars="months", value_vars=["Final Trades picks", "SPY"],
                           var_name="Series", value_name="Average return")
        fig = px.line(chart, x="months", y="Average return", color="Series", markers=True, title=title,
                      color_discrete_map={"Final Trades picks": BLUE, "SPY": GREY})
        fig.update_layout(xaxis=dict(title="Months held", tickvals=list(curve["months"])),
                          yaxis_tickformat=".0%", legend_title_text="")
        st.plotly_chart(fig, width="stretch")

        st.dataframe(curve, hide_index=True, width="stretch",
                     column_config={"avg_return": PCT, "avg_spy_return": PCT, "avg_excess": PCT,
                                    "hit_rate": PCT, "pnl": USD})
        st.caption(f"Uses the same **{int(last['mentions']):,} mentions** at every point: only those that have "
                   f"reached 12 months, so the line shows the effect of holding longer, not a change in picks. "
                   f"This tab ignores the holding period chosen in the sidebar.")

# 2) Follow the picks ----------------------------------------------------------------------------
with tab2:
    port = market.portfolio_curve(trades, prices)
    if port.empty:
        st.warning("None of the selected mentions could be bought (no price on the entry day).")
    else:
        end = port.iloc[-1]
        picks_gain = end["picks_value"] / end["invested"] - 1
        spy_gain = end["spy_value"] / end["invested"] - 1
        k1, k2, k3 = st.columns(3)
        k1.metric("Invested", money(end["invested"]), border=True,
                  help="$1,000 in every mention on its entry day, never sold.")
        k2.metric("Picks portfolio", money(end["picks_value"]), delta=f"{picks_gain:+.1%}", border=True)
        k3.metric("Same dollars in SPY", money(end["spy_value"]), delta=f"{spy_gain:+.1%}", border=True)

        gap = end["picks_value"] - end["spy_value"]
        word = "ahead of" if gap >= 0 else "behind"
        title = (f"Following every pick ends {money(abs(gap))} {word} the same dollars in SPY "
                 f"({picks_gain:+.1%} vs {spy_gain:+.1%})")
        chart = port.rename(columns={"picks_value": "Picks portfolio", "spy_value": "Same dollars in SPY",
                                     "invested": "Dollars invested"})
        chart = chart.melt(id_vars="date", var_name="Series", value_name="Value ($)")
        fig = px.line(chart, x="date", y="Value ($)", color="Series", title=title,
                      color_discrete_map={"Picks portfolio": BLUE, "Same dollars in SPY": GREY,
                                          "Dollars invested": ORANGE})
        fig.update_traces(selector=dict(name="Dollars invested"), line_dash="dash")
        fig.update_layout(xaxis_title="", yaxis_tickprefix="$", yaxis_tickformat=",.0f", legend_title_text="")
        st.plotly_chart(fig, width="stretch")
        st.caption(f"Each pick is bought at its entry close and held to {last_price_date:%b %d, %Y}. "
                   "This tab ignores the holding period chosen in the sidebar.")

# 3) Analysts ----------------------------------------------------------------------------------
with tab3:
    min_n = st.slider("Minimum mentions per analyst", min_value=1, max_value=50, value=5,
                      help="Hides analysts with too few picks to judge.")
    rows = [{"analyst": guest, **market.summary(g)} for guest, g in r.groupby("guest")]
    by_analyst = pd.DataFrame(rows)
    if by_analyst.empty:
        by_analyst = pd.DataFrame(columns=["analyst", "mentions", "avg_excess"])
    by_analyst = by_analyst[by_analyst["mentions"] >= min_n].sort_values("avg_excess")

    if by_analyst.empty:
        st.warning(f"No analyst has at least {min_n} mentions for this holding period. Lower the slider.")
    else:
        winners = int((by_analyst["avg_excess"] > 0).sum())
        best = by_analyst.iloc[-1]
        title = (f"{winners} of {len(by_analyst)} analysts beat SPY on average "
                 f"(best: {best['analyst']}, {best['avg_excess']:+.1%})")
        by_analyst["Result"] = by_analyst["avg_excess"].map(lambda x: "Beat SPY" if x > 0 else "Trailed SPY")
        fig = px.bar(by_analyst, x="avg_excess", y="analyst", orientation="h", color="Result", title=title,
                     color_discrete_map={"Beat SPY": BLUE, "Trailed SPY": ORANGE},
                     hover_data={"mentions": True, "avg_excess": ":.1%"})
        fig.update_layout(xaxis_tickformat=".0%", xaxis_title=f"Average excess vs SPY ({horizon_label})",
                          yaxis_title="", legend_title_text="",
                          yaxis={"categoryorder": "array", "categoryarray": list(by_analyst["analyst"])},
                          height=max(350, 28 * len(by_analyst)))
        st.plotly_chart(fig, width="stretch")

        st.dataframe(by_analyst.drop(columns="Result").sort_values("avg_excess", ascending=False),
                     hide_index=True, width="stretch",
                     column_config={"avg_return": PCT, "avg_spy_return": PCT, "avg_excess": PCT,
                                    "hit_rate": PCT, "pnl": USD})

# 4) Mentions ----------------------------------------------------------------------------------
with tab4:
    trailed = (r["excess"] < 0).mean()
    title = (f"{trailed:.0%} of mentions trailed SPY over {horizon_label.lower()}; "
             f"median excess {r['excess'].median():+.1%}")
    fig = px.histogram(r, x="excess", nbins=50, title=title, color_discrete_sequence=[BLUE])
    fig.add_vline(x=0, line_dash="dash", line_color=ORANGE, annotation_text="Same as SPY")
    fig.update_layout(xaxis_tickformat=".0%", xaxis_title="Excess return vs SPY", yaxis_title="Mentions",
                      bargap=0.05)
    st.plotly_chart(fig, width="stretch")

    cols = ["episode_date", "guest", "ticker", "company", "entry_date", "exit_date",
            "return", "spy_return", "excess", "pnl"]
    table_cfg = {"episode_date": st.column_config.DateColumn(format="YYYY-MM-DD"),
                 "entry_date": st.column_config.DateColumn(format="YYYY-MM-DD"),
                 "exit_date": st.column_config.DateColumn(format="YYYY-MM-DD"),
                 "return": PCT, "spy_return": PCT, "excess": PCT, "pnl": USD}
    left, right = st.columns(2)
    with left:
        st.subheader("Best 10 (vs SPY)")
        st.dataframe(r.nlargest(10, "excess")[cols], hide_index=True, column_config=table_cfg)
    with right:
        st.subheader("Worst 10 (vs SPY)")
        st.dataframe(r.nsmallest(10, "excess")[cols], hide_index=True, column_config=table_cfg)

    with st.expander(f"All mentions ({len(r):,})"):
        st.dataframe(r, hide_index=True, width="stretch", column_config=table_cfg)
        st.download_button("Download CSV", r.to_csv(index=False).encode("utf-8"),
                           file_name=f"final_trades_{horizon_days or 'latest'}.csv", mime="text/csv")

# 5) Ticker lookup -----------------------------------------------------------------------------
with tab5:
    counts = trades["ticker"].value_counts()
    options = list(counts.index)                         # most-mentioned first
    pick = st.selectbox("Search a ticker (type to search)", options,
                        format_func=lambda t: f"{t} - {trades.loc[trades['ticker'] == t, 'company'].iloc[0]} "
                                              f"({counts[t]} mention{'s' if counts[t] != 1 else ''})")
    t_trades = trades[trades["ticker"] == pick].sort_values("episode_date")
    t_scored = r[r["ticker"] == pick]
    t_sum = market.summary(t_scored)

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Times picked", f"{len(t_trades)}", border=True,
              help=f"{t_sum['mentions']} of them have reached {horizon_label.lower()}.")
    k2.metric("Picked by", f"{t_trades['guest'].nunique()} analyst{'s' if t_trades['guest'].nunique() != 1 else ''}",
              border=True, help=", ".join(sorted(t_trades["guest"].unique())))
    if t_sum["mentions"]:
        k3.metric("Average return", pct(t_sum["avg_return"]),
                  delta=f"{t_sum['avg_excess']:+.1%} vs SPY", border=True)
        k4.metric("Beat SPY", f"{int(t_scored['beat_spy'].sum())} of {t_sum['mentions']}", border=True)
    else:
        k3.metric("Average return", "n/a", border=True, help="No pick has reached the holding period yet.")
        k4.metric("Beat SPY", "n/a", border=True)

    # price chart with a marker on every day it was picked
    t_prices = prices[prices["ticker"] == pick].sort_values("date")
    if t_prices.empty:
        st.warning(f"There is no price data for {pick}, so its picks cannot be scored.")
    else:
        if t_sum["mentions"]:
            verdict = "beat" if t_sum["avg_excess"] > 0 else "trailed"
            title = (f"{pick} was picked {len(t_trades)} time{'s' if len(t_trades) != 1 else ''}; on average it "
                     f"{verdict} SPY by {abs(t_sum['avg_excess']):.1%} over {horizon_label.lower()}")
        else:
            title = f"{pick} was picked {len(t_trades)} time(s); none has reached {horizon_label.lower()} yet"
        fig = px.line(t_prices, x="date", y="close", title=title, color_discrete_sequence=[GREY])
        marks = t_trades.merge(t_prices, left_on="episode_date", right_on="date", how="left")
        marks["close"] = marks["close"].fillna(
            marks["episode_date"].map(lambda d: t_prices.loc[t_prices["date"] >= d, "close"].head(1).squeeze()
                                      if (t_prices["date"] >= d).any() else None))
        fig.add_scatter(x=marks["episode_date"], y=marks["close"], mode="markers", name="Picked on air",
                        marker=dict(color=ORANGE, size=10, line=dict(color="white", width=1)),
                        text=marks["guest"], hovertemplate="%{x|%b %d, %Y}<br>%{text}<extra></extra>")
        fig.update_layout(xaxis_title="", yaxis_title="Price ($)", yaxis_tickprefix="$", legend_title_text="")
        st.plotly_chart(fig, width="stretch")

    # every pick of this ticker, scored or not yet
    detail = t_trades[["mention_id", "episode_date", "guest"]].merge(
        t_scored[["mention_id", "entry_date", "exit_date", "return", "spy_return", "excess", "pnl", "beat_spy"]],
        on="mention_id", how="left")
    detail["status"] = detail["return"].map(lambda x: "scored" if pd.notna(x) else "not scored yet")
    st.dataframe(detail.drop(columns="mention_id"), hide_index=True, width="stretch",
                 column_config={"episode_date": st.column_config.DateColumn(format="YYYY-MM-DD"),
                                "entry_date": st.column_config.DateColumn(format="YYYY-MM-DD"),
                                "exit_date": st.column_config.DateColumn(format="YYYY-MM-DD"),
                                "return": PCT, "spy_return": PCT, "excess": PCT, "pnl": USD})
    st.caption("Orange dots mark each day the stock was picked on air. \"Not scored yet\" means the pick has not "
               "been held for the chosen holding period, or a price is missing.")

# ---------- footer ----------------------------------------------------------------------------
st.info("Educational analysis, not investment advice.")
st.caption("Student project for MIS 3060. Not affiliated with, endorsed by or sponsored by CNBC or NBCUniversal. "
           "Show and network names are used only to describe the data source.")
