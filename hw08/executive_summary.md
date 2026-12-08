**AI-assisted and audited.** Claude drafted this summary from my verified 2024 numbers (no live API call; the text is static in this file). I edited the wording and checked every number against the metric function that produces it and a test or reconciliation row (audit table below).

> Wildcat Capital ended 2024 with $12.73B of AUM, up 19.6% from $10.64B at the end of 2023. That growth came mostly from markets, not new money: Market Change contributed $2.01B, about 96% of the $2.08B increase, while net flows added only $77.5M, an organic growth rate of 0.73%. Market Change is a residual, so it includes fees and other cash effects as well as investment returns. The Northeast had the largest market change of any region, at $703.1M. UHNW clients make up most of the firm's assets: 244 clients hold $9.65B, about 76% of AUM, at a fee yield of 36.1 bps, below the firm's 43.2 bps. Client portfolios were in line with their benchmarks, with an AUM-weighted alpha of +1.45%. Recommendation: because a weaker market could reverse much of this growth, set a target for net new money and track organic growth alongside AUM each quarter.

**Audit table** (2024, all tiers and regions unless stated; tests are in `tests/test_metrics.py`, reconciliation rows in `hw06/reports/measure_reconciliation.csv`)

| Number in the summary | Metric function (`wildcat/metrics.py`) | Test or reconciliation row |
|---|---|---|
| $12.73B Ending AUM | `ending_aum()` | `test_ending_aum_2024`; HW06 "Ending AUM, Year=2024" = 12,729,572,078.86 |
| $10.64B at the end of 2023 | `growth_split()["ending_aum_ly"]` | `test_growth_split_2024`; HW06 "Ending AUM LY, Year=2024" = 10,644,971,737.00 |
| up 19.6% | `growth_split()["aum_yoy_pct"]` | HW06 "AUM YoY %, Year=2024" = 0.1958 |
| $2.08B increase | `growth_split()`: Ending AUM − Ending AUM LY | `test_growth_split_2024` (Net Flows + Market Change = the AUM change) |
| $2.01B Market Change | `growth_split()["market_change"]` | `test_growth_split_2024`; HW06 "Market Change, Year=2024" = 2,007,087,286.60 |
| about 96% from markets | Market Change ÷ AUM change | $2,007.1M ÷ $2,084.6M = 96.3% (from the two tested values above) |
| $77.5M net flows | `net_flows()` | `test_net_flows_2024`; HW06 "Net Flows, Year=2024" = 77,513,055.26 |
| 0.73% organic growth rate | `growth_split()["organic_growth_rate"]` | `test_growth_split_2024`; HW06 "Organic Growth Rate, Year=2024" = 0.00728 |
| Northeast $703.1M market change | `growth_split()` on Region = Northeast | HW06 "Market Change, Region=Northeast \| Year=2024" = 703,081,496.10 |
| UHNW $9.65B | `ending_aum()` on Tier = UHNW | `test_uhnw_segment_2024`; HW06 "Ending AUM, Tier=UHNW \| Year=2024" = 9,647,598,426.64 |
| about 76% of AUM | UHNW Ending AUM ÷ firm Ending AUM | $9.65B ÷ $12.73B = 75.8% (from two tested values) |
| 244 UHNW clients | `ending_clients()` on Tier = UHNW | `test_uhnw_segment_2024`; HW07 "Ending Clients, Tier=UHNW \| Year=2024" = 244 |
| UHNW fee yield 36.1 bps | `fee_yield_bps()` on Tier = UHNW | `test_uhnw_segment_2024`; HW06 "Fee Yield (bps), Tier=UHNW \| Year=2024" = 36.14 |
| firm fee yield 43.2 bps | `fee_yield_bps()` | HW06 "Fee Yield (bps), Year=2024" = 43.15 |
| AUM-weighted alpha +1.45%, in line | `weighted_alpha()`, `alpha_signal()` | HW06 "AUM-Weighted Alpha, Year=2024" = 0.01448 and "Alpha Signal, Year=2024" = In Line |

