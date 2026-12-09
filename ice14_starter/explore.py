"""Quick look at the ICE 14 Final Trades data (MIS3060 Week 14)."""
from market import load_trades, load_snapshot

trades = load_trades()
prices = load_snapshot()

print("=== Final Trades data at a glance ===")
print(f"Mentions:            {len(trades):,}")
print(f"Different tickers:   {trades['ticker'].nunique():,}")
print(f"Different analysts:  {trades['guest'].nunique():,}")
print(f"Episode dates:       {trades['episode_date'].min():%Y-%m-%d} to {trades['episode_date'].max():%Y-%m-%d}")
print(f"Price dates:         {prices['date'].min():%Y-%m-%d} to {prices['date'].max():%Y-%m-%d}")

print("\nTop 5 most-mentioned tickers:")
print(trades["ticker"].value_counts().head(5).to_string())

print("\nTop 5 analysts by mentions:")
print(trades["guest"].value_counts().head(5).to_string())
