# App spec: Wildcat Capital growth dashboard (Streamlit)

This app rebuilds my Assignment 7 Power BI report (`hw07/dashboard/hw07.pbix`) as a multipage Streamlit app and extends it with advisor and client explorers. Sections 1–3 were written before the code and updated after Part C to match what was built; section 4 describes the shared state.

## 1. Users and questions

All four pages are for the same reader: Wildcat Capital's managing director (MD), a strategic reader who needs the headline in about 10 seconds and can then drill in.

| App page | Built from | The one question it answers |
|---|---|---|
| **Growth Overview** (default) | Power BI Page 1: Growth Drivers | Did the selected year's AUM growth come from markets or from net new money, and which client tiers and regions drove it? |
| **Advisor Explorer** | Power BI Page 2: Segment Detail (the drill-through idea, applied to advisors) | How do advisors compare on size and pricing, which ones charge noticeably more or less than the firm, and what does one advisor's book look like? |
| **Client Explorer** | New | Which clients beat their benchmarks in the selected year, and how did one client's return track their benchmark through the year? |
| **About** | New | How is each KPI defined, what are the data's limitations, and what does the audited AI-assisted summary say? |

## 2. Design from Power BI

Screenshots of the two Assignment 7 report pages are in `design/`. Page 1 is shown with Year = 2024 and Risk Profile = All. Page 2 is a drill-through page, so it always shows one tier: it is shown after drilling through on UHNW with 2024 selected.

The app is a **multipage app** built with `st.navigation` and `st.Page` (one file per page in `app_pages/`). `streamlit_app.py` loads the data, draws the shared sidebar filters and filters the data once for every page. Status: **Keep** = same visual and fields; **Change** = rebuilt differently, with the reason; **Add** = new beyond Power BI.

### Shared sidebar (all pages)

| Power BI | Streamlit element | Status | Notes |
|---|---|---|---|
| Year slicer (dropdown, single select) | Sidebar `st.selectbox`, `key="year"`, 2020–2024, default 2024 | **Change** | 2020 can be selected so the advisor and client pages can show it; Growth Overview shows a warning for 2020 because it has no prior-year balance to split. |
| Risk Profile slicer | Moved to the Client Explorer as a page filter | **Change** | Risk profile is a client attribute, so it belongs with the client list. The growth and advisor pages are filtered by tier and region instead. |
| (none: tier and region were chart axes) | Sidebar `st.multiselect` for Client tier (`key="tiers"`) and Region (`key="regions"`), default all | **Add** | Replaces Power BI's click-to-filter on the tier and region bars: one choice applies to every chart on every page. |
| (none) | Active-filter caption under each page title | **Add** | States the year, tiers and regions in use, so a screenshot is never ambiguous. |

### Power BI Page 1: Growth Drivers → page "Growth Overview"

![Power BI Page 1: Growth Drivers](design/page1.png)

| Power BI visual | Fields / measures | Streamlit element | Status | Notes |
|---|---|---|---|---|
| Page title | "Growth Drivers: Where did AUM growth come from?" | `st.title`: "Growth Overview: where did AUM growth come from?" | Keep | |
| KPI table (one row): Ending AUM, AUM YoY %, Net Flows, Market Change, Organic Growth Rate | `[Ending AUM]`, `[AUM YoY %]`, `[Net Flows]`, `[Market Change]`, `[Organic Growth Rate]` | Four `st.metric(border=True)` cards in `st.columns(4)` | **Change** | In Power BI I used a one-row table because the Card (new) visual would not display. Streamlit's `st.metric` works, so the app goes back to cards. AUM YoY % is shown as the Ending AUM card's delta ("+19.6% vs 2023"). Values are rounded to $B/$M ($12.73B, $77.5M), which also applies Claude's HW07 critique suggestion #1. Each card has a `help` tooltip with its definition. |
| Waterfall: Beginning AUM → Net Flows → Market Change → Total | `Bridge Steps[Step]`, `[Bridge Value]` | Plotly `go.Waterfall` | **Change** | Same four bars, but the beginning and ending AUM bars are grey totals, increases blue and decreases orange; Power BI's waterfall showed Beginning AUM in the Increase color. Dynamic insight title (as `Title Bridge`), which switches to dollar wording in a down year. |
| Market Change caveat (text box) | — | Part of the `st.caption` under the waterfall | Keep | |
| Clustered bar chart by client tier: Market Change and Net Flows | `dim_client[client_tier]`, `[Market Change]`, `[Net Flows]` | Plotly `px.bar` (horizontal, `barmode="group"`), left half of `st.columns(2)` | Keep | Sorted by Market Change; Market Change blue (#1F5FA8), Net Flows orange (#E07B1F); from zero; $M labels; dynamic title (as `Title Tier`) naming the largest market gain or loss. |
| Clustered bar chart by region | `dim_advisor[region]`, `[Market Change]`, `[Net Flows]` | Plotly `px.bar`, right half | Keep | Same formatting; dynamic title (as `Title Region`), in dollars in a down year. |
| Tooltips on the tier and region bars | `[Ending AUM]`, `[AUM YoY %]`, `[Organic Growth Rate]`, `[Ending Clients]` | Plotly hover showing the segment, measure and exact dollar value | **Change** | Simpler hover; the full numbers are in "Show the data". |
| Edited interactions (click a bar to filter the page) | — | Not rebuilt; the sidebar tier and region filters do this job | **Change** | Streamlit charts do not cross-filter each other by default. |
| (none) | AUM trend: Plotly `px.line` of month-end AUM, 2020–2024, selected year shaded with `add_vrect` | **Add** | Shows where the selected year sits in the five-year story; y-axis from zero. |
| (none) | `st.expander("Show the data")` with the tier and region numbers | **Add** | Replaces Power BI's "Show as a table". |
| Alt text on every visual (dynamic via fx) | `Alt KPI`, `Alt Bridge`, `Alt Tier`, `Alt Region` | `st.caption` under each chart, built from the same numbers | **Change** | Plotly charts in Streamlit have no alt-text field, so the caption carries the chart's key values. |

### Power BI Page 2: Segment Detail (drill-through) → page "Advisor Explorer"

![Power BI Page 2: Segment Detail, drilled through on UHNW for 2024](design/page2.png)

| Power BI visual | Fields / measures | Streamlit element | Status | Notes |
|---|---|---|---|---|
| Drill-through on `client_tier` (right-click a tier bar), Keep all filters On | `dim_client[client_tier]` | `st.selectbox("Choose an advisor to drill into")`, `key="advisor"`, largest advisor first | **Change** | The drill is by advisor instead of tier: one tier can already be chosen in the sidebar, so drilling by advisor answers a new question. The sidebar filters carry over, as "Keep all filters" did. |
| Back button | — | Not needed | **Change** | The sidebar navigation switches pages in one click. |
| Title and dynamic subtitle ("UHNW clients · 2024") | `[Segment Subtitle]` | `st.subheader`: "advisor · region · year" | Keep | |
| KPI table: Ending AUM, Ending Clients, Avg AUM per Client, Fee Yield (bps), AUM-Weighted Alpha, Alpha vs Benchmark | `[Ending AUM]`, `[Ending Clients]`, `[Avg AUM per Client]`, `[Fee Yield (bps)]`, `[AUM-Weighted Alpha]`, `[Alpha Signal]` | Five `st.metric` cards: Ending AUM (YoY delta), Clients, Fee yield (gap vs firm as delta), Net Flows, AUM-Weighted Alpha (Alpha Signal as delta) | **Change** | Cards instead of a table, as on Page 1. Avg AUM per Client replaced by Net Flows; fee yield now shows how far the advisor is from the firm. |
| AUM trend line (monthly, one tier) | `dim_date[Month Short]`, `[Ending AUM]` | Plotly `px.line` of the advisor's month-end AUM, 2020–2024, selected year shaded | **Change** | Full history instead of one year; y-axis from zero (the Power BI line zoomed in from $8,000M). |
| Top 10 clients table with data bars, active clients only | `client_id`, names, `[Ending AUM]`; Top N = 10, `is_active` = True | `st.dataframe` with `ProgressColumn` (`$%.1fM`) for Ending AUM and Alpha YTD in % | Keep | The advisor's clients in the year's last snapshot. Title states the top 10's share of the advisor's AUM (as `Title Top 10`). |
| Alt text on each visual | `Alt Segment KPI`, `Alt Trend`, `Alt Top 10` | `st.caption` under each chart or table | **Change** | As on Page 1. |
| (none) | Advisor scorecard: `st.dataframe` of every advisor with Ending AUM ($M), Clients, Fee yield, Gap vs firm and Flag (more than ±3 bps from the firm) | **Add** | Compares all advisors at once before drilling into one. |
| (none) | `st.download_button` for the scorecard (CSV) | **Add** | Take the numbers into Excel. |
| (none) | Horizontal bar chart of each advisor's gap vs the firm's fee yield, flagged advisors in blue | **Add** | Shows at a glance who prices above or below the firm. |

### Added beyond Power BI (new pages and tests)

| Addition | Streamlit element | Why |
|---|---|---|
| **Client Explorer** page | Page filters (risk profile, Ending AUM range slider in $M, "Exclude suspect returns" on by default); client list with CSV download; client picker with four cards and a YTD return vs benchmark line chart | Answers whether clients beat their benchmarks, using `dim_benchmark`, which the Power BI report did not use. |
| **About** page | KPI definitions table, data limitations, and the audited AI-assisted executive summary (Part F) | Documents the definitions and caveats inside the app. |
| Tests | `pytest` tests for the KPI functions in `wildcat/metrics.py` | Each KPI is checked against the reconciled HW07 values (e.g. 2024 Ending AUM = $12,729,572,078.86, Net Flows = $77,513,055.26), so a code change that breaks a number fails a test. |

## 3. Data plan

**Source:** six Wildcat Capital Clean CSV files in `hw08/data/wildcat/` (the same data as HW06 and HW07). ICE 13 used five of them; `dim_benchmark` is new here, for the Client Explorer.

| CSV | Used for |
|---|---|
| `fact_portfolio_snapshot.csv` | Month-end AUM per client, plus `return_ytd`, `benchmark_return_ytd`, `active_alpha_ytd`, `is_return_suspect` and `benchmark_id` |
| `fact_transactions.csv` | Deposits and withdrawals (net flows) |
| `fact_fees.csv` | Fee amounts and `aum_basis` |
| `dim_client.csv` | `client_tier`, `risk_profile`, client names, `is_active` |
| `dim_advisor.csv` | Advisor name and `region` (a client's region is the region of their advisor, as in the Power BI model) |
| `dim_benchmark.csv` | Benchmark name for each client's `benchmark_id` (Client Explorer) |

`wildcat/data.py` reads the CSVs and builds two tables. `streamlit_app.py` builds them once inside an `@st.cache_data` function, so the raw files are not re-read on every rerun or page switch.

### The two tables the app builds

**A. Monthly summary table** (`build_monthly`): one row per **month × client tier × advisor** (4,500 rows).
Columns: `month`, `year`, `client_tier`, `advisor_id`, `advisor`, `region`, `ending_aum`, `clients`, `fees`, `fee_basis`, `net_flows`, `alpha_num`, `alpha_den`.
This is the ICE 13 grain. `alpha_num` (Σ AUM × alpha) and `alpha_den` (Σ AUM) are pre-summed with suspect returns left out, so AUM-Weighted Alpha can be recomputed for any filter by dividing the two sums. Each client has one tier and one advisor, so adding clients up within a month never double-counts.

**B. Client snapshot table** (`client_snapshots`): one row per **client × month** (129,547 rows).
Columns: `month`, `year`, `client_id`, `client`, `client_tier`, `risk_profile`, `is_active`, `advisor_id`, `advisor`, `region`, `benchmark_id`, `benchmark`, `aum`, `return_ytd`, `benchmark_return_ytd`, `active_alpha_ytd`, `is_return_suspect`.
Needed wherever individual clients appear: the top 10 table and the Client Explorer.

### What each page uses

| Page | Visual | Table |
|---|---|---|
| Growth Overview | KPI cards, waterfall, tier and region bars, AUM trend | A |
| Advisor Explorer | Scorecard, gap chart, the advisor's KPI cards and AUM trend | A |
| Advisor Explorer | Top 10 clients | B (the advisor's clients in the year's last month) |
| Client Explorer | Client list, client cards and return vs benchmark chart | B (each client's last snapshot in the year; the chart uses all of that client's months in the year) |
| About | Static text; reads `executive_summary.md` if it exists | — |

All pages use the sidebar filters (year, tier, region). Only the Client Explorer adds risk profile, AUM range and suspect-return filters.

### Balances and flows

Every KPI is recomputed from the filtered rows by a function in `wildcat/metrics.py`, never averaged from pre-calculated ratios, and follows the same definitions as my HW07 DAX measures, so the app can be checked against the HW07 reconciliation.

| Measure | Type | Rule in the app |
|---|---|---|
| Ending AUM | **Balance** | AUM in the **last month** of the selected year only. Summed across tiers, regions and advisors within that month; **never summed across months**. |
| Ending AUM LY (starting balance) | **Balance** | Ending AUM in the last month of the **prior** year. Blank (NaN) for 2020, the first year in the data. |
| Ending Clients | **Balance** (count) | Clients in the last month of the selected year. |
| Monthly AUM on the trend lines | **Balance** | One value per month, plotted, not added up. |
| Net Flows | **Flow** | Deposits minus withdrawals, **summed** over every month of the selected year. |
| Fees | **Flow** | Fee amounts summed over the selected year. |
| Market Change | **Flow** (derived) | (Ending AUM − Ending AUM LY) − Net Flows. A change over the year, so it can be added across tiers and regions. Blank for 2020. |
| AUM YoY %, Organic Growth Rate | Ratio | Recomputed from the balances and flows above: (Ending − LY) ÷ LY; Net Flows ÷ LY. |
| Fee yield (bps) | Ratio | Fees × 12 × 10,000 ÷ the sum of monthly AUM over the year, the same as the HW07 measure (36.1 bps for UHNW in 2024; 43.2 bps for the firm). This is the only place monthly AUM is added across months, and it is immediately divided back down (annualized fees ÷ average monthly AUM). |
| Gap vs firm (bps) | Ratio | An advisor's fee yield minus the fee yield of all advisors in the current filters. |
| Flag | Label | "Above firm" if the gap is more than +3 bps, "Below firm" if less than −3 bps, otherwise "In line". |
| AUM-Weighted Alpha | Ratio | `alpha_num ÷ alpha_den` at the **last month** of the year (alpha is a year-to-date value), excluding `is_return_suspect` = 1. |
| Alpha Signal | Label | ≥ +2% Outperforming, ≤ −2% Lagging, otherwise In line. |
| Client beat benchmark (Client Explorer) | Label / share | A client beat their benchmark if `active_alpha_ytd` > 0 in their last snapshot of the year; the headline shows the share of listed clients that did. |

## 4. Shared state

`streamlit_app.py` runs on every rerun, before the selected page. It draws the sidebar, filters the data in one place and puts the results in `st.session_state`, so every page reads the same filtered data and never filters by tier or region itself.

### Keys

| Key | Set by | Holds | Read by |
|---|---|---|---|
| `year` | Sidebar `st.selectbox` | Selected year (default 2024) | All pages |
| `tiers` | Sidebar `st.multiselect` | Selected client tiers (default all) | `streamlit_app.py` |
| `regions` | Sidebar `st.multiselect` | Selected regions (default all) | `streamlit_app.py` |
| `filtered` | `streamlit_app.py` | Table A filtered by tier and region (all years, so pages can find the prior year) | Growth Overview, Advisor Explorer |
| `filtered_clients` | `streamlit_app.py` | Table B filtered by tier and region | Advisor Explorer, Client Explorer |
| `filter_caption` | `streamlit_app.py` | "Year: … · Client tier: … · Region: …" ("All" or "None" where it applies) | Every page, under the title |
| `advisor` | Advisor Explorer `st.selectbox` | Advisor to drill into (default: largest by Ending AUM) | Advisor Explorer |
| `ce_profiles` | Client Explorer `st.multiselect` | Risk profiles (default all) | Client Explorer |
| `ce_aum_range` | Client Explorer `st.slider` | Ending AUM range in $M (default 0 to the year's largest client) | Client Explorer |
| `ce_exclude_suspect` | Client Explorer `st.checkbox` | Drop suspect returns (default on) | Client Explorer |
| `ce_client` | Client Explorer `st.selectbox` | Client to show (default: largest listed) | Client Explorer |

The page-specific keys start with `ce_` on the Client Explorer so they cannot clash with the sidebar keys.

### How the state behaves

- **Sidebar choices carry across pages.** The sidebar is drawn by `streamlit_app.py` on every page, so year, tiers and regions stay set when the reader switches pages.
- **Page filters reset when the reader leaves a page.** Streamlit clears the state of widgets that are not drawn, so the advisor pick and the Client Explorer filters go back to their defaults after visiting another page.
- **A choice that is no longer valid falls back to the default.** If the selected advisor or client is filtered out, the selectbox moves to the largest remaining one; if a year change lowers the largest client's AUM, the AUM slider resets to the full new range.

### Empty states

Each page checks for empty data before drawing a chart, shows `st.warning` with what to change, and calls `st.stop()`:

| Situation | Page | Message |
|---|---|---|
| No tiers or no regions selected | Growth Overview, Advisor Explorer, Client Explorer | "No data / No clients for this selection. Pick at least one client tier and one region in the sidebar." |
| 2020 selected | Growth Overview | 2020 is the first year, so there is no prior-year balance to split; pick a later year. |
| The selected advisor has no rows in the year | Advisor Explorer | "<advisor> has no data in <year> for the current filters." |
| Page filters leave no clients (e.g. no risk profiles, or an AUM range of 0–0) | Client Explorer | "No clients match these filters. Widen the AUM range or pick at least one risk profile." |
