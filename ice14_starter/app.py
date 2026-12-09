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
  [data-testid="stSidebar"] [data-testid="stWidgetLabel"] p, [data-testid="stSidebar"] h3,
  [data-testid="stSidebar"] [role="radiogroup"] p {{ color: white !important; }}
  [data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {{ color: #C9D4E3 !important; }}
  [data-testid="stSidebar"] svg {{ color: #C9D4E3; }}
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
plain = st.sidebar.toggle("🗣️ Plain English", value=False,
                          help="Swaps finance words (return, excess, P&L, hit rate…) for everyday language "
                               "in the cards, charts and tables.")


def T(finance: str, everyday: str) -> str:
    """Pick the finance wording or the plain-English wording, depending on the sidebar switch."""
    return everyday if plain else finance


live = st.sidebar.toggle(T("Try live prices (Yahoo Finance)", "Download today's prices (slow)"), value=False,
                         help="Downloads about 300 tickers, so it is slow. Falls back to the saved snapshot "
                              "if the download fails.")

PLAIN_HZ = {63: "3 months", 126: "6 months", 252: "1 year", None: "until today"}
horizon_label = st.sidebar.selectbox(
    T("Holding period", "How long each pick is kept"), list(market.HORIZONS),
    index=list(market.HORIZONS).index("12 months (252 trading days)"),
    format_func=lambda k: T(k, PLAIN_HZ[market.HORIZONS[k]]))
horizon_days = market.HORIZONS[horizon_label]
hz = T(horizon_label.lower(), PLAIN_HZ[horizon_days])          # short text used in titles

# Analysts: "All" by default, or choose a few (sorted by how often they made picks)
st.sidebar.subheader(T("Analysts", "TV guests making the picks"))
guest_counts = trades_all["guest"].value_counts()
choose = st.sidebar.radio("Analysts", ["All", "Choose…"], horizontal=True, label_visibility="collapsed")
if choose == "All":
    analysts = list(guest_counts.index)
    st.sidebar.caption(f"All {len(guest_counts)} {T('analysts', 'guests')} · {len(trades_all):,} picks")
else:
    analysts = st.sidebar.multiselect(
        "Pick one or more", list(guest_counts.index), placeholder="Type a name…",
        format_func=lambda g: f"{g} ({guest_counts[g]} picks)")
    st.sidebar.caption("Sorted by number of picks.")

# ---------- prices ----------------------------------------------------------------------------
tickers = tuple(sorted(set(trades_all["ticker"]) | {market.BENCH}))
prices, source = load_prices(tickers, live)
last_price_date = prices["date"].max()
is_live = source.startswith("live")

# ---------- table labels (finance wording, everyday wording) -----------------------------------
LABELS = {
    "mention_id": ("ID", "ID"), "months": ("Months", "Months held"),
    "trading_days": ("Trading days", "Market days held"), "mentions": ("Mentions", "Picks"),
    "analyst": ("Analyst", "TV guest"), "guest": ("Analyst", "TV guest"),
    "ticker": ("Ticker", "Stock symbol"), "company": ("Company", "Company"),
    "episode_date": ("Episode", "Picked on TV"), "entry_date": ("Entry", "Bought"),
    "exit_date": ("Exit", "Sold"), "status": ("Status", "Status"),
    "return": ("Return", "Gain/loss %"), "spy_return": ("SPY return", "Market gain %"),
    "excess": ("Excess vs SPY", "Better/worse than market"),
    "avg_return": ("Avg return", "Avg gain/loss %"), "avg_spy_return": ("Avg SPY return", "Avg market gain %"),
    "avg_excess": ("Avg excess vs SPY", "Better/worse than market"),
    "hit_rate": ("Hit rate", "% of picks that beat market"), "pnl": ("P&L", "Profit/loss ($)"),
    "beat_spy": ("Beat SPY", "Beat the market?"),
}
PCT_COLS = {"return", "spy_return", "excess", "avg_return", "avg_spy_return", "avg_excess", "hit_rate"}
DATE_COLS = {"episode_date", "entry_date", "exit_date"}


def table_config(df: pd.DataFrame) -> dict:
    """Column names and number formats for st.dataframe, in the wording chosen in the sidebar."""
    cfg = {}
    for c in df.columns:
        label = T(*LABELS[c]) if c in LABELS else c
        if c in PCT_COLS:
            cfg[c] = st.column_config.NumberColumn(label, format="percent")
        elif c == "pnl":
            cfg[c] = st.column_config.NumberColumn(label, format="dollar")
        elif c in DATE_COLS:
            cfg[c] = st.column_config.DateColumn(label, format="YYYY-MM-DD")
        else:
            cfg[c] = st.column_config.Column(label)
    return cfg


def show_table(df: pd.DataFrame, **kwargs):
    st.dataframe(df, hide_index=True, column_config=table_config(df), **kwargs)


# ---------- title and captions ----------------------------------------------------------------
badge = ('<span class="tv-badge tv-live">● LIVE PRICES</span>' if is_live
         else '<span class="tv-badge tv-snap">SAVED PRICES</span>')
intro = T(f"Would buying every 2025 <i>Halftime Report</i> Final Trade have beaten simply buying <b>SPY</b>? "
          f"$1,000 per mention, held for <b>{hz}</b>.",
          f"TV guests recommend a stock at the end of every show. If you had put <b>$1,000</b> into each 2025 "
          f"pick and kept it for <b>{hz}</b>, would you have done better than just buying the whole market?")
st.markdown(f"""
<div class="tv-banner">
  <h1>📈 Final Trades Scorecard {badge}</h1>
  <p>{intro}</p>
</div>
""", unsafe_allow_html=True)

trades = trades_all[trades_all["guest"].isin(analysts)]
if trades.empty:
    st.warning(T("No mentions match these filters. Choose at least one analyst in the sidebar.",
                 "Nothing to show yet. Choose at least one TV guest in the sidebar."))
    st.stop()

r = market.mention_returns(trades, prices, horizon_days)
s = market.summary(r)

skipped = trades[~trades["mention_id"].isin(r["mention_id"])]
no_prices = int((~skipped["ticker"].isin(set(prices["ticker"]))).sum())
not_reached = len(skipped) - no_prices
reasons = []
if not_reached:
    reasons.append(T(f"{not_reached} have not reached the holding period yet (or miss a price)",
                     f"{not_reached} are too recent to have been held for {hz} (or miss a price)"))
if no_prices:
    reasons.append(T(f"{no_prices} have no price data", f"{no_prices} have no prices available"))
reason_text = f" — skipped: {'; '.join(reasons)}." if reasons else "."
src_text = "live from Yahoo Finance" if is_live else "saved snapshot (CSV file)"
st.caption(f"Prices: **{src_text}** · last price date **{last_price_date:%b %d, %Y}** · "
           f"**{s['mentions']:,} of {len(trades):,} {T('mentions', 'picks')} included**{reason_text}")

if s["mentions"] == 0:
    st.warning(T("None of the selected mentions have reached this holding period yet. "
                 "Try a shorter holding period or more analysts.",
                 f"None of these picks have been held for {hz} yet. Try a shorter time or more TV guests."))
    st.stop()

# ---------- ticker tape: most-picked tickers, average excess vs SPY ---------------------------------
tape = [(t, market.summary(g)) for t, g in r.groupby("ticker")]
tape = sorted(tape, key=lambda x: -x[1]["mentions"])[:40]
items = "".join(
    f'<span>{t} <span class="{"up" if v["avg_excess"] >= 0 else "down"}">'
    f'{"▲" if v["avg_excess"] >= 0 else "▼"} {v["avg_excess"]:+.1%}</span></span>' for t, v in tape)
tape_label = T(f"NOT REAL-TIME · AVG EXCESS vs SPY OF EACH STOCK'S 2025 PICKS · {hz.upper()}",
               f"NOT REAL-TIME · HOW EACH STOCK'S 2025 PICKS DID vs THE MARKET · {hz.upper()}")
st.markdown(f'<div class="tape" title="Not live market data: results calculated by this app">'
            f'<div class="tape-inner"><span style="color:{GOLD}">{tape_label}</span>{items}</div></div>',
            unsafe_allow_html=True)
st.caption(T(
    f"ℹ️ **What is the moving banner?** It is *not* a live stock quote. It replays this app's results for the "
    f"{len(tape)} most-picked stocks: the average excess return vs SPY of their 2025 picks over {hz}, from "
    f"{src_text} prices through {last_price_date:%b %d, %Y}. ▲ green beat SPY, ▼ red trailed it. "
    f"It changes with the sidebar filters. Hover over it to pause.",
    f"ℹ️ **What is the moving banner?** It is *not* live stock prices. It is a scoreboard of this app's results "
    f"for the {len(tape)} stocks picked most often: how much better (▲ green) or worse (▼ red) each stock did "
    f"than the overall market after {hz}, using {src_text} prices up to {last_price_date:%b %d, %Y}. "
    f"It changes when you change the sidebar. Hover over it to pause."))

# ---------- how to read this (for non-finance readers) ------------------------------------------
with st.expander("📖 How to read this (no finance background needed)", expanded=plain):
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

**Tip:** switch on **🗣️ Plain English** in the sidebar to see everyday words on every card, chart and table.

**Fine print.** Prices include dividends. Picks are bought at the closing price on the episode day (or the
next day the market was open). Picks that have not been held long enough yet are left out.
""")

# ---------- KPI cards -------------------------------------------------------------------------
c1, c2, c3, c4 = st.columns(4)
c1.metric(T("Mentions included", "Picks scored"), f"{s['mentions']:,}", border=True)
c2.metric(T("Average return", "Typical gain per pick"), pct(s["avg_return"]),
          delta=T(f"{s['avg_excess']:+.1%} vs SPY", f"{s['avg_excess']:+.1%} vs the market"), border=True,
          help=f"SPY over the same dates averaged {pct(s['avg_spy_return'])}.")
c3.metric(T("Beat SPY", "Picks that beat the market"), pct(s["hit_rate"]), border=True,
          help="Share of picks whose gain was bigger than SPY's over the same dates.")
c4.metric(T("Total P&L ($1,000 each)", "Total profit ($1,000 each)"), money(s["pnl"]), border=True,
          help=f"{s['mentions']:,} picks × $1,000 = {money(s['mentions'] * market.STAKE)} invested.")

# ---------- tabs ------------------------------------------------------------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs([T("Holding period", "Hold longer?"), "Follow the picks",
                                        T("Analysts", "TV guests"), T("Mentions", "Every pick"),
                                        T("Ticker lookup", "Look up a stock")])
MARKET = T("SPY", "the market (SPY)")

# 1) Holding period ----------------------------------------------------------------------------
with tab1:
    curve = market.holding_curve(trades, prices)
    if curve.empty or curve["mentions"].iloc[0] == 0:
        st.warning(T("None of the selected mentions have reached 12 months yet, so there is no curve to draw.",
                     "None of these picks have been held for a full year yet, so there is no chart to draw."))
    else:
        behind = int((curve["avg_excess"] < 0).sum())
        last = curve.iloc[-1]
        if behind == len(curve):
            title = T(f"The picks trailed SPY at every holding period, by {abs(last['avg_excess']):.1%} at 12 months",
                      f"The picks did worse than the market no matter how long you kept them "
                      f"({abs(last['avg_excess']):.1%} worse after a year)")
        elif behind == 0:
            title = T(f"The picks beat SPY at every holding period, by {last['avg_excess']:.1%} at 12 months",
                      f"The picks beat the market no matter how long you kept them "
                      f"({last['avg_excess']:.1%} better after a year)")
        else:
            title = T(f"The picks trailed SPY at {behind} of {len(curve)} holding periods; "
                      f"{last['avg_excess']:+.1%} vs SPY at 12 months",
                      f"The picks did worse than the market at {behind} of {len(curve)} check-ins; "
                      f"{last['avg_excess']:+.1%} vs the market after a year")
        picks_name, spy_name = T("Final Trades picks", "The TV picks"), MARKET
        chart = curve.rename(columns={"avg_return": picks_name, "avg_spy_return": spy_name})
        chart = chart.melt(id_vars="months", value_vars=[picks_name, spy_name],
                           var_name="Series", value_name=T("Average return", "Typical gain"))
        fig = px.line(chart, x="months", y=T("Average return", "Typical gain"), color="Series", markers=True,
                      title=title, color_discrete_map={picks_name: BLUE, spy_name: GREY})
        fig.update_layout(xaxis=dict(title="Months held", tickvals=list(curve["months"])),
                          yaxis_tickformat=".0%", legend_title_text="")
        st.plotly_chart(fig, width="stretch")

        show_table(curve, width="stretch")
        st.caption(T(f"Uses the same **{int(last['mentions']):,} mentions** at every point: only those that have "
                     f"reached 12 months, so the line shows the effect of holding longer, not a change in picks. "
                     f"This tab ignores the holding period chosen in the sidebar.",
                     f"Uses the same **{int(last['mentions']):,} picks** at every check-in (only picks old enough "
                     f"to have been kept a full year), so the only thing changing is how long you hold them. "
                     f"This tab ignores the \"how long\" setting in the sidebar."))

# 2) Follow the picks ----------------------------------------------------------------------------
with tab2:
    port = market.portfolio_curve(trades, prices)
    if port.empty:
        st.warning("None of the selected picks could be bought (no price on the day they were picked).")
    else:
        end = port.iloc[-1]
        picks_gain = end["picks_value"] / end["invested"] - 1
        spy_gain = end["spy_value"] / end["invested"] - 1
        k1, k2, k3 = st.columns(3)
        k1.metric(T("Invested", "Money put in"), money(end["invested"]), border=True,
                  help="$1,000 in every pick on the day it was made, never sold.")
        k2.metric(T("Picks portfolio", "Worth today: TV picks"), money(end["picks_value"]),
                  delta=f"{picks_gain:+.1%}", border=True)
        k3.metric(T("Same dollars in SPY", "Worth today: whole market"), money(end["spy_value"]),
                  delta=f"{spy_gain:+.1%}", border=True)

        gap = end["picks_value"] - end["spy_value"]
        word = "ahead of" if gap >= 0 else "behind"
        title = T(f"Following every pick ends {money(abs(gap))} {word} the same dollars in SPY "
                  f"({picks_gain:+.1%} vs {spy_gain:+.1%})",
                  f"Buying every TV pick left you with {money(abs(gap))} {'more' if gap >= 0 else 'less'} than "
                  f"just buying the whole market ({picks_gain:+.1%} vs {spy_gain:+.1%})")
        n_picks, n_spy, n_inv = (T("Picks portfolio", "TV picks"), T("Same dollars in SPY", "Whole market (SPY)"),
                                 T("Dollars invested", "Money put in"))
        chart = port.rename(columns={"picks_value": n_picks, "spy_value": n_spy, "invested": n_inv})
        chart = chart.melt(id_vars="date", var_name="Series", value_name="Value ($)")
        fig = px.line(chart, x="date", y="Value ($)", color="Series", title=title,
                      color_discrete_map={n_picks: BLUE, n_spy: GREY, n_inv: ORANGE})
        fig.update_traces(selector=dict(name=n_inv), line_dash="dash")
        fig.update_layout(xaxis_title="", yaxis_tickprefix="$", yaxis_tickformat=",.0f", legend_title_text="")
        st.plotly_chart(fig, width="stretch")
        st.caption(f"Each pick is bought at the closing price on its day and held to {last_price_date:%b %d, %Y}. "
                   + T("This tab ignores the holding period chosen in the sidebar.",
                       "This tab ignores the \"how long\" setting in the sidebar."))

# 3) Analysts ----------------------------------------------------------------------------------
with tab3:
    min_n = st.slider(T("Minimum mentions per analyst", "Only show guests with at least this many picks"),
                      min_value=1, max_value=50, value=5, help="Hides guests with too few picks to judge.")
    rows = [{"analyst": guest, **market.summary(g)} for guest, g in r.groupby("guest")]
    by_analyst = pd.DataFrame(rows)
    if by_analyst.empty:
        by_analyst = pd.DataFrame(columns=["analyst", "mentions", "avg_excess"])
    by_analyst = by_analyst[by_analyst["mentions"] >= min_n].sort_values("avg_excess")

    if by_analyst.empty:
        st.warning(f"No {T('analyst', 'guest')} has at least {min_n} picks for this setting. Lower the slider.")
    else:
        winners = int((by_analyst["avg_excess"] > 0).sum())
        best = by_analyst.iloc[-1]
        title = T(f"{winners} of {len(by_analyst)} analysts beat SPY on average "
                  f"(best: {best['analyst']}, {best['avg_excess']:+.1%})",
                  f"{'Only ' if winners < len(by_analyst) / 2 else ''}{winners} of {len(by_analyst)} TV guests beat the market on average "
                  f"(best: {best['analyst']}, {best['avg_excess']:+.1%} better)")
        beat, trail = T("Beat SPY", "Beat the market"), T("Trailed SPY", "Did worse than the market")
        by_analyst["Result"] = by_analyst["avg_excess"].map(lambda x: beat if x > 0 else trail)
        fig = px.bar(by_analyst, x="avg_excess", y="analyst", orientation="h", color="Result", title=title,
                     color_discrete_map={beat: BLUE, trail: ORANGE},
                     hover_data={"mentions": True, "avg_excess": ":.1%"})
        fig.update_layout(xaxis_tickformat=".0%",
                          xaxis_title=T(f"Average excess vs SPY ({horizon_label})",
                                        f"How much better or worse than the market, on average ({hz})"),
                          yaxis_title="", legend_title_text="",
                          yaxis={"categoryorder": "array", "categoryarray": list(by_analyst["analyst"])},
                          height=max(350, 28 * len(by_analyst)))
        st.plotly_chart(fig, width="stretch")
        show_table(by_analyst.drop(columns="Result").sort_values("avg_excess", ascending=False), width="stretch")

# 4) Mentions ----------------------------------------------------------------------------------
with tab4:
    trailed = (r["excess"] < 0).mean()
    title = T(f"{trailed:.0%} of mentions trailed SPY over {hz}; median excess {r['excess'].median():+.1%}",
              f"{trailed:.0%} of picks did worse than the market after {hz}; "
              f"the middle pick was {r['excess'].median():+.1%} vs the market")
    fig = px.histogram(r, x="excess", nbins=50, title=title, color_discrete_sequence=[BLUE])
    fig.add_vline(x=0, line_dash="dash", line_color=ORANGE, annotation_text=T("Same as SPY", "Same as market"))
    fig.update_layout(xaxis_tickformat=".0%",
                      xaxis_title=T("Excess return vs SPY", "Better (right) or worse (left) than the market"),
                      yaxis_title=T("Mentions", "Number of picks"), bargap=0.05)
    st.plotly_chart(fig, width="stretch")

    cols = ["episode_date", "guest", "ticker", "company", "entry_date", "exit_date",
            "return", "spy_return", "excess", "pnl"]
    left, right = st.columns(2)
    with left:
        st.subheader(T("Best 10 (vs SPY)", "10 best picks"))
        show_table(r.nlargest(10, "excess")[cols])
    with right:
        st.subheader(T("Worst 10 (vs SPY)", "10 worst picks"))
        show_table(r.nsmallest(10, "excess")[cols])

    with st.expander(f"{T('All mentions', 'All picks')} ({len(r):,})"):
        show_table(r, width="stretch")
        st.download_button("Download CSV", r.to_csv(index=False).encode("utf-8"),
                           file_name=f"final_trades_{horizon_days or 'latest'}.csv", mime="text/csv")

# 5) Ticker lookup -----------------------------------------------------------------------------
with tab5:
    counts = trades["ticker"].value_counts()
    options = list(counts.index)                         # most-mentioned first
    pick = st.selectbox(T("Search a ticker (type to search)", "Find a stock (type its symbol or scroll)"), options,
                        format_func=lambda t: f"{t} - {trades.loc[trades['ticker'] == t, 'company'].iloc[0]} "
                                              f"({counts[t]} pick{'s' if counts[t] != 1 else ''})")
    t_trades = trades[trades["ticker"] == pick].sort_values("episode_date")
    t_scored = r[r["ticker"] == pick]
    t_sum = market.summary(t_scored)

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Times picked", f"{len(t_trades)}", border=True,
              help=f"{t_sum['mentions']} of them have been held for {hz}.")
    n_g = t_trades["guest"].nunique()
    k2.metric("Picked by", f"{n_g} {T('analyst', 'guest')}{'s' if n_g != 1 else ''}",
              border=True, help=", ".join(sorted(t_trades["guest"].unique())))
    if t_sum["mentions"]:
        k3.metric(T("Average return", "Typical gain per pick"), pct(t_sum["avg_return"]),
                  delta=T(f"{t_sum['avg_excess']:+.1%} vs SPY", f"{t_sum['avg_excess']:+.1%} vs the market"),
                  border=True)
        k4.metric(T("Beat SPY", "Beat the market"), f"{int(t_scored['beat_spy'].sum())} of {t_sum['mentions']}",
                  border=True)
    else:
        k3.metric(T("Average return", "Typical gain per pick"), "n/a", border=True,
                  help=f"No pick has been held for {hz} yet.")
        k4.metric(T("Beat SPY", "Beat the market"), "n/a", border=True)

    # price chart with a marker on every day it was picked
    t_prices = prices[prices["ticker"] == pick].sort_values("date")
    if t_prices.empty:
        st.warning(f"There is no price data for {pick}, so its picks cannot be scored.")
    else:
        times = f"{len(t_trades)} time{'s' if len(t_trades) != 1 else ''}"
        if t_sum["mentions"]:
            better = t_sum["avg_excess"] > 0
            title = T(f"{pick} was picked {times}; on average it {'beat' if better else 'trailed'} SPY by "
                      f"{abs(t_sum['avg_excess']):.1%} over {hz}",
                      f"{pick} was picked {times}; on average it did {abs(t_sum['avg_excess']):.1%} "
                      f"{'better' if better else 'worse'} than the market after {hz}")
        else:
            title = f"{pick} was picked {times}; none has been held for {hz} yet"
        fig = px.line(t_prices, x="date", y="close", title=title, color_discrete_sequence=[GREY])
        marks = t_trades.merge(t_prices, left_on="episode_date", right_on="date", how="left")
        marks["close"] = marks["close"].fillna(
            marks["episode_date"].map(lambda d: t_prices.loc[t_prices["date"] >= d, "close"].head(1).squeeze()
                                      if (t_prices["date"] >= d).any() else None))
        fig.add_scatter(x=marks["episode_date"], y=marks["close"], mode="markers", name="Picked on air",
                        marker=dict(color=ORANGE, size=10, line=dict(color="white", width=1)),
                        text=marks["guest"], hovertemplate="%{x|%b %d, %Y}<br>%{text}<extra></extra>")
        fig.update_layout(xaxis_title="", yaxis_title=T("Price ($)", "Share price ($)"), yaxis_tickprefix="$",
                          legend_title_text="")
        st.plotly_chart(fig, width="stretch")

    # every pick of this ticker, scored or not yet
    detail = t_trades[["mention_id", "episode_date", "guest"]].merge(
        t_scored[["mention_id", "entry_date", "exit_date", "return", "spy_return", "excess", "pnl", "beat_spy"]],
        on="mention_id", how="left")
    detail["status"] = detail["return"].map(lambda x: "scored" if pd.notna(x) else "not scored yet")
    show_table(detail.drop(columns="mention_id"), width="stretch")
    st.caption("Orange dots mark each day the stock was picked on air. \"Not scored yet\" means the pick has not "
               f"been held for {hz} yet, or a price is missing.")

# ---------- footer ----------------------------------------------------------------------------
st.info("Educational analysis, not investment advice.")
st.caption("Student project for MIS 3060. Not affiliated with, endorsed by or sponsored by CNBC or NBCUniversal. "
           "Show and network names are used only to describe the data source.")
