# MIS 3060 HW08: Wildcat Capital Streamlit app

**Live app:** https://wildcat-capital-tommy.streamlit.app

This app rebuilds my Assignment 7 Power BI report for Wildcat Capital's managing director as a multipage Streamlit app and extends it with advisor and client explorers. Every KPI is computed in `wildcat/metrics.py` with the same definitions as my Assignment 6 DAX measures. The design and data plan are in `spec.md`.

## Pages

The sidebar filters (Year, Client tier, Region) apply to every page.

| Page | The question it answers | Assignment 7 page |
|---|---|---|
| **Growth Overview** | Did the year's AUM growth come from markets or from net new money, and which client tiers and regions drove it? | **Replaces** Page 1, Growth Drivers: KPI cards, waterfall, and tier and region bars, plus a five-year AUM trend and "Show the data". |
| **Advisor Explorer** | How do advisors compare on size and pricing, which ones charge more than ±3 bps away from the firm's fee yield, and what does one advisor's book look like? | **Extends** Page 2, Segment Detail: the drill-through becomes a drill into one advisor (KPI cards, AUM trend, top 10 clients), added to a scorecard, CSV download and gap chart for all advisors. |
| **Client Explorer** | Which clients beat their benchmarks in the selected year, and how did one client's return track their benchmark? | **New.** Filters by risk profile (the Power BI Risk Profile slicer moved here), AUM range and suspect returns; client list with CSV download. |
| **About** | How is each KPI defined, and what are the data's limitations? | **New.** Also shows the audited AI-assisted executive summary. |

## Run locally

Needs Python 3.10 or newer (I use 3.12). From the `hw08/` folder:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run streamlit_app.py
```

The app opens at http://localhost:8501. The data is read from `data/wildcat/` with paths relative to the code, so nothing needs configuring.

To run the tests (pytest is only needed locally, so it is not in `requirements.txt`):

```bash
pip install pytest
pytest -q
```

## Claude Code review

Before finalizing, I had Claude Code review each of the 8 scripts (what it should do, what the output should be, any discrepancies) and then run the app to test the edge cases I chose. I checked every finding against the code and the data myself. The full log is in `claude/ai_use_log.md`.

**What I fixed:**
- **Advisor Explorer gap-chart caption.** It always said "largest five shown" even when fewer than five advisors were left (e.g. Retail + Midwest leaves one). The caption now says how many advisors it lists, and I confirmed it in the running app.
- **Plotly deprecation warning banner.** Streamlit 1.50 has no `width` parameter on `st.plotly_chart`, so `width="stretch"` triggered a warning. I raised the minimum to `streamlit>=1.51` and rebuilt my `.venv` on Python 3.12, since 1.51+ needs Python 3.10 or newer.

**What I checked and left unchanged:** most other findings were intended behaviour or could not happen with this data, for example a divide-by-zero that would show "nan%" rather than crash, and an advisor having two regions (each has one).

**Where Claude Code was wrong, and I corrected it:**
- It said fee basis differs from AUM because fees are "charged on a prior balance". In fact, 7,350 client-months simply have no fee row.
- It said the 2024 firm fee yield (43.2 bps) was the 2020–2024 figure (43.34 bps), rounded.
- It called the Client Explorer's "Risk profile: None" caption "unreachable", but that caption is what shows when every risk profile is removed.
- It guessed the AUM slider "clips" its range when the year changes. I tested it, and the slider actually resets to the full new range.

## Known limitations

- **Synthetic data.** Wildcat Capital is fictional, so the numbers illustrate the methods, not a real business.
- **Market Change is a residual:** (Ending AUM − prior-year Ending AUM) − Net Flows. It mixes investment performance with fees and other cash effects.
- **Suspect returns.** 3,875 client-month snapshots have impossible returns (`is_return_suspect = 1`). They are excluded from AUM-Weighted Alpha, and the Client Explorer excludes them by default.
- **Incomplete fee records.** About 6% of 2024 client-months have a balance but no fee row, so fee yield may understate the true rate.
- **Regions come from the advisor**, not from where the client lives.
- **2020 has no prior year**, so the Growth Overview cannot split 2020's growth.
- **Fee yield depends on client mix.** Advisors with more Retail clients show higher rates, so "Above firm" does not by itself mean overcharging.
- **No click-to-filter.** Unlike Power BI, clicking a chart does not filter the page; the sidebar filters do that job.
- **Page filters reset** (the advisor pick and the Client Explorer filters) when you switch to another page; the sidebar filters stay.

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
