"""Final Trades data layer (MIS3060 Week 14).

2025 CNBC Halftime Report "Final Trades" picks + daily prices -> long-term returns on $1,000 per
mention vs SPY, a holding-period curve, and a "follow the picks" portfolio over time.
"""
from pathlib import Path
import os
import pandas as pd

DATA_DIR = Path(os.environ.get("FT_DATA_DIR", Path(__file__).parent / "data"))
TRADES_FILE = "final_trades_2025.csv"     # instructor-provided: episode_date, guest, ticker, company
SNAPSHOT_FILE = "prices_snapshot.csv"     # built by build_market_snapshot.py: date, ticker, close
BENCH = "SPY"
STAKE = 1_000.0
PRICE_START = "2024-12-31"                # prices are needed from just before the first 2025 episode

# Holding periods in trading days (about 21 trading days per month)
HORIZONS = {
    "3 months (63 trading days)": 63,
    "6 months (126 trading days)": 126,
    "12 months (252 trading days)": 252,
    "To latest close": None,
}
CURVE_DAYS = (63, 126, 189, 252)          # 3, 6, 9 and 12 months


def load_trades(data_dir: Path = DATA_DIR) -> pd.DataFrame:
    t = pd.read_csv(Path(data_dir) / TRADES_FILE, parse_dates=["episode_date"])
    t["ticker"] = t["ticker"].str.strip().str.upper()
    t["mention_id"] = range(1, len(t) + 1)
    return t


def load_snapshot(data_dir: Path = DATA_DIR) -> pd.DataFrame:
    p = pd.read_csv(Path(data_dir) / SNAPSHOT_FILE, parse_dates=["date"])
    return p[["date", "ticker", "close"]]


def download_prices(tickers, start, end) -> pd.DataFrame:
    """Live adjusted closes from Yahoo Finance via yfinance, in long format. Raises on failure."""
    import logging
    import yfinance as yf
    logging.getLogger("yfinance").setLevel(logging.CRITICAL)      # silence per-ticker error spam
    tickers = sorted(set(tickers))
    raw = yf.download(tickers, start=start, end=end, auto_adjust=True, progress=False)
    close = raw["Close"] if isinstance(raw.columns, pd.MultiIndex) else raw[["Close"]].rename(columns={"Close": tickers[0]})
    long = close.reset_index().melt(id_vars="Date", var_name="ticker", value_name="close").dropna()
    long = long.rename(columns={"Date": "date"})
    if long.empty:
        raise RuntimeError("yfinance returned no data")
    return long


def get_prices(tickers, start, end, live: bool = False, data_dir: Path = DATA_DIR):
    """Try live data if asked; fall back to the committed snapshot. Returns (prices, source).
    Live is used only if every ticker that is in the snapshot also came back live."""
    snap = load_snapshot(data_dir)
    snap = snap[snap["ticker"].isin(set(tickers))]
    if live:
        try:
            live_prices = download_prices(tickers, start, end)
            if set(snap["ticker"]) <= set(live_prices["ticker"]):
                return live_prices, "live (Yahoo Finance)"
        except Exception:
            pass
    return snap, "snapshot CSV"


def price_table(prices: pd.DataFrame) -> pd.DataFrame:
    """Prices pivoted wide: one row per trading day, one column per ticker."""
    return prices.pivot_table(index="date", columns="ticker", values="close").sort_index()


def mention_returns(trades: pd.DataFrame, prices: pd.DataFrame, horizon_days) -> pd.DataFrame:
    """TODO (ICE 14 Task 3, with Claude): one row per mention with mention_id, episode_date, guest, ticker,
    company, entry_date, exit_date, trading_days, return, spy_return, excess, pnl ($1,000 stake) and beat_spy.
    Entry = close on the episode date or the next trading day; exit = horizon_days trading days later,
    or the latest close when horizon_days is None. SPY over the same two dates is the benchmark.
    Skip mentions whose holding period has not been reached yet or whose prices are missing."""
    wide = price_table(prices)          # one row per trading day, one column per ticker
    days = wide.index                   # the list of trading days, oldest first
    last_row = len(days) - 1            # row number of the latest close
    columns = ["mention_id", "episode_date", "guest", "ticker", "company", "entry_date", "exit_date",
               "trading_days", "return", "spy_return", "excess", "pnl", "beat_spy"]
    if BENCH not in wide.columns:
        return pd.DataFrame(columns=columns)

    rows = []
    for m in trades.itertuples(index=False):
        # Buying day: the first trading day on or after the episode date.
        entry_row = days.searchsorted(m.episode_date)
        if entry_row > last_row:
            continue                    # episode is after the last price we have
        # Selling day: horizon_days rows later, or the latest close when horizon_days is None.
        exit_row = last_row if horizon_days is None else entry_row + horizon_days
        if exit_row > last_row:
            continue                    # holding period not reached yet
        if m.ticker not in wide.columns:
            continue                    # no prices at all for this ticker

        entry_date, exit_date = days[entry_row], days[exit_row]
        buy, sell = wide.at[entry_date, m.ticker], wide.at[exit_date, m.ticker]
        spy_buy, spy_sell = wide.at[entry_date, BENCH], wide.at[exit_date, BENCH]
        if pd.isna(buy) or pd.isna(sell) or pd.isna(spy_buy) or pd.isna(spy_sell):
            continue                    # a price is missing on one of the two days

        ret = sell / buy - 1
        spy_ret = spy_sell / spy_buy - 1
        rows.append({
            "mention_id": m.mention_id, "episode_date": m.episode_date, "guest": m.guest,
            "ticker": m.ticker, "company": m.company, "entry_date": entry_date, "exit_date": exit_date,
            "trading_days": exit_row - entry_row, "return": ret, "spy_return": spy_ret,
            "excess": ret - spy_ret, "pnl": STAKE * ret, "beat_spy": bool(ret > spy_ret),
        })
    return pd.DataFrame(rows, columns=columns)


def summary(r: pd.DataFrame) -> dict:
    """TODO (Task 3): dictionary with mentions, avg_return, avg_spy_return, avg_excess,
    hit_rate (share that beat SPY) and pnl (sum). Handle an empty table."""
    if r.empty:
        return {"mentions": 0, "avg_return": float("nan"), "avg_spy_return": float("nan"),
                "avg_excess": float("nan"), "hit_rate": float("nan"), "pnl": 0.0}
    return {
        "mentions": int(len(r)),
        "avg_return": float(r["return"].mean()),
        "avg_spy_return": float(r["spy_return"].mean()),
        "avg_excess": float(r["excess"].mean()),
        "hit_rate": float(r["beat_spy"].mean()),
        "pnl": float(r["pnl"].sum()),
    }


def holding_curve(trades: pd.DataFrame, prices: pd.DataFrame, days=CURVE_DAYS) -> pd.DataFrame:
    """TODO (Task 4): average return, SPY return, excess and hit rate after each holding period in
    `days` (3, 6, 9, 12 months), using the SAME mentions at every point: only those that have reached the
    longest period. One row per period with months, trading_days and the summary() values."""
    # Step 1: find the mentions that have a result at EVERY holding period (so the longest one too).
    results = {d: mention_returns(trades, prices, d) for d in days}
    same_ids = set(trades["mention_id"])
    for r in results.values():
        same_ids &= set(r["mention_id"])

    # Step 2: summarise each holding period using only those same mentions.
    rows = []
    for d in days:
        r = results[d]
        s = summary(r[r["mention_id"].isin(same_ids)])
        rows.append({"months": round(d / 21), "trading_days": d, **s})
    return pd.DataFrame(rows)


def portfolio_curve(trades: pd.DataFrame, prices: pd.DataFrame) -> pd.DataFrame:
    """TODO (Task 4): 'follow the picks'. $1,000 invested in every mention at its entry close and never
    sold, vs the same dollars put into SPY on the same dates. One row per trading day from the first
    entry: date, invested, picks_value, spy_value. An entry needs a real price that day; a ticker that
    stops trading later is carried at its last price."""
    wide = price_table(prices)                 # one row per trading day, one column per ticker
    days = wide.index
    filled = wide.ffill()                      # a ticker that stops trading keeps its last price

    # Step 1: work out each mention's entry day and how many shares $1,000 buys.
    buys = []
    for m in trades.itertuples(index=False):
        entry_row = days.searchsorted(m.episode_date)      # episode day, or the next trading day
        if entry_row >= len(days) or m.ticker not in wide.columns:
            continue
        entry_date = days[entry_row]
        price, spy_price = wide.at[entry_date, m.ticker], wide.at[entry_date, BENCH]
        if pd.isna(price) or pd.isna(spy_price):
            continue                                       # needs a real price on the entry day
        buys.append({"date": entry_date, "ticker": m.ticker,
                     "shares": STAKE / price, "spy_shares": STAKE / spy_price})
    if not buys:
        return pd.DataFrame(columns=["date", "invested", "picks_value", "spy_value"])
    buys = pd.DataFrame(buys)

    # Step 2: shares held of each ticker on each day = all shares bought on or before that day.
    bought = buys.pivot_table(index="date", columns="ticker", values="shares", aggfunc="sum")
    held = bought.reindex(index=days, fill_value=0).fillna(0).cumsum()
    spy_held = buys.groupby("date")["spy_shares"].sum().reindex(days, fill_value=0).cumsum()
    invested = (buys.groupby("date").size() * STAKE).reindex(days, fill_value=0).cumsum()

    # Step 3: value each day = shares held x that day's price, added up across all tickers.
    picks_value = (held * filled[held.columns]).sum(axis=1)
    spy_value = spy_held * filled[BENCH]

    out = pd.DataFrame({"date": days, "invested": invested.values,
                        "picks_value": picks_value.values, "spy_value": spy_value.values})
    return out[out["date"] >= buys["date"].min()].reset_index(drop=True)
