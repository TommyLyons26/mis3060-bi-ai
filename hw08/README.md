# MIS 3060 HW08: Wildcat Capital Streamlit app

## Tests

`tests/test_metrics.py` has 8 `pytest` tests that call `wildcat/metrics.py` directly (not the app). They check the KPI functions against the ICE 13 Checkpoint 2b values (2024, all tiers and regions: Ending AUM $12.73B, Total fees $48.7M, Net flows $77.5M, Effective fee rate 45.5 bps) and against my Assignment 6 reconciliation (`hw06/reports/measure_reconciliation.csv`).

| Test | What it checks |
|---|---|
| `test_ending_aum_2024` | 2024 Ending AUM = $12,729,572,078.86 ($12.73B) |
| `test_total_fees_2024` | 2024 Total fees = $48.7M |
| `test_net_flows_2024` | 2024 Net flows = $77,513,055.26 ($77.5M) |
| `test_effective_fee_rate_2024` | 2024 Effective fee rate = 45.5 bps |
| `test_growth_split_2024` | 2024 growth split: Ending AUM LY $10,644,971,737.00, Market Change $2,007,087,286.60, Organic Growth Rate 0.728%; Net Flows + Market Change = the year's AUM change |
| `test_uhnw_segment_2024` | One segment (UHNW, 2024): Ending AUM $9,647,598,426.64, 244 clients, fee yield 36.14 bps |
| `test_ending_aum_is_not_sum_of_months` | Trap: adding the 12 month-ends of 2024 gives $135.46B; `ending_aum` does not return that, it returns December's AUM only |
| `test_first_year_has_no_prior_year` | 2020 has no prior year: Ending AUM LY, AUM YoY %, Market Change and Organic Growth Rate are NaN (blank), not 0 |

Run from the `hw08/` folder (the empty `conftest.py` there lets the tests import `wildcat`):

```
pytest -q
........                                                                 [100%]
8 passed in 1.40s
```

## App check

Screenshots of each page with the 2024 default filters (Year 2024, all client tiers, all regions) are in `screenshots/`: `growth_overview.png`, `advisor_explorer.png`, `client_explorer.png` and `about.png`.

Three numbers from the Growth Overview page, matched to my Assignment 6 verified values (`hw06/reports/measure_reconciliation.csv`) and to my Assignment 7 Power BI report (Growth Drivers page, Year = 2024, Risk Profile = All):

| KPI (2024, all tiers and regions) | Streamlit (on screen) | Assignment 6 verified value | Assignment 7 Power BI (on screen) | Match |
|---|---|---|---|---|
| Ending AUM | $12.73B | $12,729,572,078.86 | $12,729,572,079 | ✅ |
| Net Flows | $77.5M | $77,513,055.26 | $77,513,055 | ✅ |
| Market Change | $2.01B | $2,007,087,286.60 | $2,007,087,287 | ✅ |

The values differ only in display rounding: Streamlit shows $B/$M, and the Power BI KPI table shows whole dollars.

Side by side, the Power BI Growth Drivers page and the Streamlit Growth Overview page (`design/side_by_side_growth.png`):

![Power BI Growth Drivers next to the Streamlit Growth Overview, 2024](design/side_by_side_growth.png)
