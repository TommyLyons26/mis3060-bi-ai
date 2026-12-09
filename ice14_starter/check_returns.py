"""Check mention_returns() and summary() from market.py (ICE 14 Task 3).
All numbers are shown to two decimals. The two sample mentions are also recalculated
by hand straight from the price CSV, and the script checks both answers agree to two decimals."""
import pandas as pd
from market import (load_trades, load_snapshot, mention_returns, summary, STAKE, BENCH,
                    holding_curve, portfolio_curve)

trades = load_trades()
prices = load_snapshot()
total = len(trades)

# ---- 1) Summary and skipped count for each holding period -------------------------------
print("=== Summary by holding period (two decimals) ===")
for horizon in [63, 126, 252, None]:
    s = summary(mention_returns(trades, prices, horizon))
    label = "latest close" if horizon is None else f"{horizon} trading days"
    print(f"\n{label}")
    print(f"  mentions kept:   {s['mentions']} of {total}  (skipped {total - s['mentions']})")
    print(f"  avg return:      {s['avg_return']:.2%}")
    print(f"  avg SPY return:  {s['avg_spy_return']:.2%}")
    print(f"  avg excess:      {s['avg_excess']:.2%}")
    print(f"  hit rate:        {s['hit_rate']:.2%}")
    print(f"  total P&L:       ${s['pnl']:,.2f}")


# ---- 2) The 126-day rows for two mentions, checked by hand --------------------------------
def hand_check(ticker, episode_date, horizon=126):
    """Recalculate one mention without mention_returns(), straight from the price rows."""
    trading_days = sorted(prices["date"].unique())                     # every trading day, in order
    entry = next(d for d in trading_days if d >= pd.Timestamp(episode_date))   # episode day or next open day
    exit_ = trading_days[trading_days.index(entry) + horizon]          # count 126 trading days forward

    def close(t, d):
        return prices[(prices["ticker"] == t) & (prices["date"] == d)]["close"].iloc[0]

    ret = close(ticker, exit_) / close(ticker, entry) - 1
    spy = close(BENCH, exit_) / close(BENCH, entry) - 1
    return {"entry_date": entry, "exit_date": exit_, "return": ret, "spy_return": spy,
            "excess": ret - spy, "pnl": STAKE * ret, "beat_spy": ret > spy}


r126 = mention_returns(trades, prices, 126)
all_ok = True
for ticker, date in [("HOOD", "2025-01-03"), ("AMZN", "2025-07-17")]:
    row = r126[(r126["ticker"] == ticker) & (r126["episode_date"] == pd.Timestamp(date))].iloc[0]
    hand = hand_check(ticker, date)
    print(f"\n=== 126-day row: {ticker}, {date} ({row['guest']}) ===")
    print(f"  bought {row['entry_date']:%Y-%m-%d}, sold {row['exit_date']:%Y-%m-%d} "
          f"({row['trading_days']} trading days)")
    print(f"  {'':12}{'function':>12}{'by hand':>12}  agree?")
    for col in ["return", "spy_return", "excess", "pnl"]:
        a, b = row[col], hand[col]
        if col == "pnl":                        # dollars to two decimals
            a_txt, b_txt = f"${a:,.2f}", f"${b:,.2f}"
        else:                                   # percentages to two decimals
            a_txt, b_txt = f"{a:.2%}", f"{b:.2%}"
        ok = a_txt == b_txt
        all_ok = all_ok and ok
        print(f"  {col:12}{a_txt:>12}{b_txt:>12}  {'yes' if ok else 'NO'}")
    dates_ok = row["entry_date"] == hand["entry_date"] and row["exit_date"] == hand["exit_date"]
    beat_ok = bool(row["beat_spy"]) == bool(hand["beat_spy"])
    all_ok = all_ok and dates_ok and beat_ok
    print(f"  {'dates':12}{'':>24}  {'yes' if dates_ok else 'NO'}")
    print(f"  {'beat_spy':12}{str(bool(row['beat_spy'])):>12}{str(bool(hand['beat_spy'])):>12}  "
          f"{'yes' if beat_ok else 'NO'}")

print("\nRESULT:", "PASS - function and hand calculation agree to two decimals"
      if all_ok else "FAIL - see 'NO' above")


# ---- 3) Holding curve: same mentions at 3, 6, 9 and 12 months ----------------------------
curve = holding_curve(trades, prices)
show = curve.copy()
for col in ["avg_return", "avg_spy_return", "avg_excess", "hit_rate"]:
    show[col] = show[col].map("{:.2%}".format)
show["pnl"] = show["pnl"].map("${:,.2f}".format)
print("\n=== holding_curve() - same mentions at every point ===")
print(show.to_string(index=False))

# ---- 4) Portfolio curve: first and last day ----------------------------------------------
port = portfolio_curve(trades, prices)
print("\n=== portfolio_curve() - first and last rows ===")
ends = port.iloc[[0, -1]].copy()
ends["date"] = ends["date"].dt.strftime("%Y-%m-%d")
for col in ["invested", "picks_value", "spy_value"]:
    ends[col] = ends[col].map("${:,.2f}".format)
print(ends.to_string(index=False))
print(f"({len(port)} trading days in total)")
