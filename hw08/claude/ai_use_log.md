# AI use log

How I used AI tools on HW08, what they flagged, how I checked each point, and what I changed.

**Workflow:** Claude (desktop app) drafted the spec, the data and metrics modules and the four pages. I then asked Claude Code to review each script in order (what it should do, what the output should be, and any discrepancies), run it, and report what happened. I checked each finding against the data or the code before deciding what to do.

---

## Review 1: `wildcat/data.py`

**Claude Code's summary:** `load_tables()` reads the six Wildcat CSVs and adds each advisor's full name. `build_monthly()` builds one row per month × client tier × advisor with ending AUM, clients, fees, fee basis, net flows and the alpha numerator/denominator (suspect returns zeroed out). `client_snapshots()` returns one unaggregated row per client per month for the Client Explorer. It confirmed the balance/flow split is enforced downstream in `metrics.py` (balances read from the last month only, flows summed).

**Run result:** the data layer ran cleanly on the real CSVs (2,500 clients, 129,547 snapshot rows, 122,197 fee rows, 298,572 transactions). The live app's 2024 numbers matched the headless run exactly: Ending AUM $12.73B (+19.6% vs 2023), Net Flows $77.5M, Market Change $2.01B, Organic Growth Rate 0.73%. All four pages rendered.

| # | What Claude Code flagged | How I checked it | What I did |
|---|---|---|---|
| 1 | **Transaction types other than Deposit and Withdrawal are dropped**, including "Advisory Fee" rows, while fees come from the separate `fact_fees` table. It asked whether those rows should feed any metric, and warned of double counting if the two fee sources were assumed to match. | Net Flows is defined as deposits minus withdrawals, the same as my HW06 `Net Flows` DAX measure, so Buy, Sell, Dividend and Advisory Fee rows are correctly excluded. All fee figures (total fees, fee yield) come only from `fact_fees`, as in Power BI (`Total Fees = SUM(fact_fees[amount])`), so nothing is double counted. I also compared the two sources: in 2024, Advisory Fee transactions total $62.2M while `fact_fees` totals $48.7M, so they do not reconcile. | **No code change.** The app uses one fee source (`fact_fees`), the same one my reconciled Power BI measures use. The mismatch between the two fee sources is a data limitation worth noting. |
| 2 | **`month` column overlap.** The snapshot CSV has its own integer `year` and `month` columns, but `data.py` creates `month` from `snapshot_date` (a full date) and ignores the CSV's integers. Not a bug, since snapshot dates are already month starts, but potentially confusing. | Checked the data: every `snapshot_date` is the first of a month, so the derived date and the CSV's integers describe the same month. Using a real date is deliberate, so it lines up with `fee_date` and the month-start transaction dates in the joins. | **No change.** Intended; the date form is what the joins and charts need. |
| 3 | **The three outer joins assume each side is unique per month × tier × advisor.** True today, because each is grouped to exactly those keys first, but the riskiest place to recheck if the keys change. | Confirmed: each table is grouped by `KEYS` before the join, and `check_data.py` reports 0 duplicate month/tier/advisor rows (4,500 rows). | **No change.** Already guaranteed by the grouping. |
| 4 | **Inactive clients are not filtered out** (`dim_client.is_active`), so departed clients still count in AUM, clients, fees and flows for the months they have records, and `is_post_departure_txn` is never used. | Checked the data: the December 2024 snapshot has 2,325 clients and **none** is inactive, so year-end Ending AUM and Ending Clients are not inflated. Departed clients appear only in the months they were still clients, which is correct for a monthly balance. The 516 post-departure deposits and withdrawals are included on purpose: my HW06 `Net Flows` measure includes them, and my HW07 reconciliation matched Power BI with them included. | **No change.** Matches the Power BI measures the app has to mirror. |
| 5 | **No handling for a missing advisor first or last name** when building the full name. | `dim_advisor` has 25 rows and no blank names. | **No change.** Not an issue with this data. |

### Issue found when running the app

| What Claude Code found | Cause (my check) | Fix |
|---|---|---|
| A **Plotly deprecation warning banner** on the Growth Overview page: "The keyword arguments have been deprecated… Use `config` instead to specify Plotly configuration options." | My `.venv` installed **Streamlit 1.50.0** (the minimum allowed by `requirements.txt`). In 1.50.0, `st.plotly_chart` has **no `width` parameter**, so `width="stretch"` is treated as a leftover Plotly keyword argument, which triggers the warning. The `width` parameter was added in Streamlit 1.51.0. Claude had tested on a newer Streamlit, so the warning never appeared there. | **Fixed:** raised the minimum in `requirements.txt` from `streamlit>=1.50` to `streamlit>=1.51` and kept `width="stretch"` as the assignment requires. The upgrade first failed, because Streamlit 1.51+ needs Python 3.10 or newer and my `.venv` used Python 3.9.6 (Apple's built-in Python). I installed Python 3.12 from python.org, rebuilt the `.venv` with `python3.12 -m venv .venv` (now Python 3.12.10 with Streamlit 1.68.0), and reinstalled the requirements. The warning banner no longer appears. |

---

## Review 2: `wildcat/metrics.py`

**Claude Code's summary:** every function is a pure helper with no Streamlit code: it takes an already-filtered DataFrame and returns one number or label. Balances (`ending_aum`, `ending_clients`) are read only at the last month with AUM (`_last_month`), never summed across months; flows (`total_fees`, `net_flows`) are summed; rates are recomputed from sums, never averaged; `growth_split` returns NaN (not 0) for the prior-year values when there is no prior year; `weighted_alpha` uses only the last month with suspect returns excluded.

**Run result:** no errors and no bugs found. Whole-dataset values: Ending AUM $12.73B, 2,325 clients, $204.7M total fees, $327.4M net flows, 45.61 bps effective fee rate, 43.34 bps fee yield, 1.448% weighted alpha ("In line"). `growth_split` gave NaN for Ending AUM LY, AUM YoY %, Market Change and Organic Growth Rate in 2020, and sensible values for 2021–2024 (AUM YoY +23% in 2021, −7% in 2022 with a negative Market Change, +14% to +20% in 2023–2024). `money()` and `pct_change()` produced the documented text, including the negative-sign and `n/a` cases. An empty DataFrame returned 0, 0.0 and NaN without crashing.

**My check of the run:** the whole-dataset fee yield (43.34 bps), weighted alpha (1.448%) and client count (2,325) match my HW06 Part C results for the full dataset, and the 2024 values from these functions already matched all 27 rows of my HW07 reconciliation (`hw07/reports/kpi_reconciliation.csv`) when the module was built.

| # | What Claude Code flagged | How I checked it | What I did |
|---|---|---|---|
| 1 | **`ending_clients` could double-count** on slices with several tier rows per month (e.g. one advisor across three tiers), because it sums the pre-counted `clients` column. Safe today, but fragile if the grouping keys ever change. | Summing is correct as long as each client sits in exactly one tier and one advisor per month. In HW07 I checked that every snapshot row's advisor matches the client's advisor in `dim_client`, and each client has one tier, so no client can be counted twice. Claude Code's own per-advisor test returned 97 clients without double counting. | **No change.** Correct for this data; the risk only appears if the monthly table's keys change. |
| 2 | **The `end_ly == 0` guards in `growth_split` can never trigger**, because `_last_month` only accepts months with AUM above 0, so a missing prior year already becomes NaN. | Confirmed by reading the code: `_last_month` filters `ending_aum > 0`. | **No change.** The guard is redundant but harmless, and protects against a division by zero if `_last_month` is ever changed. |
| 3 | **`effective_fee_rate_bps` and `fee_yield_bps` have no built-in year filter**, so passing the unfiltered table gives a multi-year blended rate (its whole-dataset run shows 43.34 bps). | By design: the assignment asks for functions that take an already-filtered DataFrame. Every page passes year-filtered data (the Advisor Explorer uses `selected_year` and its per-advisor groups), and the docstrings define the rate "in df". | **No change.** Filtering is done once in `streamlit_app.py` and the pages, as planned. |
| 4 | **`weighted_alpha` returns NaN when every client in the last month is flagged suspect** (`alpha_den` = 0). Claude Code noted this is correct, not a bug. | Agreed: with no clean AUM there is no valid alpha, and NaN shows as "n/a" through `alpha_signal`. | **No change.** |
| 5 | **An empty DataFrame doesn't raise an error**; it returns 0 or NaN. | Confirmed by its run. The pages also stop with `st.warning` before calling the metrics on an empty selection. | **No change.** |
| 6 | **`NAN = float("nan")` duplicates `math.nan`.** | True; purely cosmetic. | **No change.** Same value, no effect on results. |

**Notes on Claude Code's review:** all six points were checked and none needed a code change. It did not compare its outputs with my HW07 reconciliation, so I added that check above.

---

## Review 3: `check_data.py`

**Claude Code's summary:** a short standalone script (not part of the app), run from `hw08/` with `python check_data.py`. It builds the monthly table through `wildcat/data.py`, the same way the app does, then prints six checks (shape, column names, first five rows, date range, duplicate keys, missing values) and the 2024 KPIs. It writes no files.

**Run result:** every check came back clean: 4,500 rows and 13 columns, columns in the expected order, sorted by month, tier and advisor, dates from 2020-01-01 to 2024-12-01, **0 duplicate** month/tier/advisor rows and **0 missing values**. 2024 KPIs: Ending AUM $12.73B, Total fees $48.7M, Net flows $77.5M, Effective fee rate 45.5 bps.

**My check of the run:** the 2024 values match my HW06/HW07 work: Ending AUM and Net Flows match the HW07 reconciliation, and Total Fees ($48,714,005.93 → $48.7M) and the effective fee rate (45.53 bps → 45.5 bps) match my HW06 Part C (b) results for 2024.

| # | What Claude Code flagged | How I checked it | What I did |
|---|---|---|---|
| 1 | **Check (6) reports one combined missing-value total**, so a non-zero result wouldn't show which column (for example `advisor`/`region` from a failed join) has the gaps. | True. It returns 0 for this data, so there is nothing to locate. | **No change.** It is a quick sanity check; the result is 0. |
| 2 | **`KEYS` is redefined in the script instead of imported from `wildcat/data.py`**, so if the keys changed in `data.py` the duplicate check could use a stale list. | True: both files define the same `["month", "client_tier", "advisor_id"]`. | **No change for now.** The two lists are identical today. Importing `KEYS` from `wildcat.data` would remove the risk if the keys ever change. |
| 3 | **No assertions**: the script only prints numbers, so a regression wouldn't fail on its own. | True. This is the job of the pytest tests in `tests/test_metrics.py`, which come later in the assignment. | **No change.** Automated checks go in the tests. |
| 4 | `effective_fee_rate_bps` is called on a year-filtered slice, which Claude Code confirmed is the correct use (the function relies on the caller to filter). | Agreed. | **No change.** |

### Something Claude Code got wrong

While describing the first five rows, Claude Code explained that `fee_basis` ($64.28M) differs from `ending_aum` ($69.14M) for one row **"since fee basis is charged on a prior balance, not the current month's ending AUM."** That explanation is wrong. I matched every fee row to its snapshot: for all 122,197 client-months that have a fee row, `aum_basis` **equals** that month's snapshot AUM exactly. The totals differ because **7,350 client-months have a balance but no fee row at all**, the same gap I found in HW06 Part C (b). So summed fee basis is lower than summed AUM because fee records are missing, not because fees are charged on an earlier balance. This is already listed under "Incomplete fee records" on the About page.

---

## Review 4: `streamlit_app.py`

**Claude Code's summary:** the entry point, run with `streamlit run streamlit_app.py`. It sets the page config, loads the data once through the cached `load_data()` wrapper (`@st.cache_data`, so the CSVs are not re-read on every rerun), builds the shared sidebar (Year, Client tier, Region, each with a `key=` stored in `st.session_state`), filters by tier and region once, stores `filtered`, `filtered_clients` and `filter_caption` in `st.session_state`, and hands over to the four pages with `st.navigation`. Each page then slices by year itself.

**Run result:** the app loaded with the documented defaults (Year 2024, all tiers, all regions) and the 2024 KPIs ($12.73B, +19.6% vs 2023, $77.5M net flows, $2.01B market change, 0.73% organic growth). The Plotly warning banner from Review 1 no longer appeared. Removing UHNW updated the caption to "Client tier: HNW, Retail" and recalculated everything (Ending AUM $3.08B, Net Flows $69.4M). Clearing every tier showed "Client tier: None" and the page's warning, with no error. The Advisor Explorer and Client Explorer both picked up the shared filters.

**My check of the run:** removing UHNW should leave HNW + Retail. Net Flows: $25.2M + $44.2M = $69.4M, using the 2024 tier values in my HW07 reconciliation. Ending AUM: the HW07 reconciliation only covers UHNW and the whole firm, so I checked the other two tiers in the app itself by selecting one tier at a time in the sidebar: HNW alone shows $2.55B and Retail alone $533.5M, which add up to the $3.08B the app showed with both selected.

| # | What Claude Code flagged | How I checked it | What I did |
|---|---|---|---|
| 1 | **The empty-selection guard is on each page, not in `streamlit_app.py`**, even though the docstring says the data is filtered "in ONE place". | True, and intended. The filtering happens once in `streamlit_app.py`; the assignment asks every page to show `st.warning(...)` and `st.stop()` for an empty selection, so each page checks its own year slice and shows a message that fits that page. Claude Code's run confirmed the warning appears with no error. | **No change.** |
| 2 | **`describe()` could mislabel the caption if the list of options changed between reruns** while old selections stayed in `st.session_state`. | The tier and region options come from the data and never change while the app runs. | **No change.** Cannot happen with this data. |
| 3 | **Year is not part of the shared filter**, so the "filtered in ONE place" docstring is slightly overstated. Claude Code noted this is likely deliberate, because `growth_split()` needs the selected year and the prior year from the same table. | Correct: the shared table is filtered by tier and region only, so the Growth Overview and Advisor Explorer can take the prior year (for Ending AUM LY) and show the multi-year AUM trend. Each page then slices the selected year. | **No code change.** The behavior is intended; the docstring could say "tier and region are filtered once; each page slices by year". |
| 4 | **The page files aren't checked for errors before `st.navigation` runs**, so a broken page would only fail when opened. | True, but Streamlit shows the error on that page, and every page file has been run without errors. | **No change.** |

### Something Claude Code got wrong

On the Advisor Explorer, Claude Code said the firm fee yield shown for 2024 (**43.2 bps**) "matches the **43.34 bps** whole-dataset figure from the earlier metrics.py run, rounding to 43.2 for this filter combo." That is wrong on two counts. The 43.34 bps figure is the fee yield for **all five years (2020–2024) together**, while the page shows **2024 only**, which my HW06 Part C (b) calculated as 43.15 bps (shown as 43.2). They are different measures of different periods, and 43.34 would round to 43.3, not 43.2.

---

## Review 5: `app_pages/growth_overview.py`

**Claude Code's summary:** the default page, which only runs inside the app because it reads `year`, `filtered` and `filter_caption` from `st.session_state`. It guards against an empty selection, calls `growth_split()` once for the four KPI cards and the waterfall, stops with a warning for the first year (no prior-year balance), builds the waterfall with wording that changes when any part is negative, builds the tier and region split charts (re-running `growth_split()` per group), shows a full-history AUM trend with the selected year shaded, and ends with a "Show the data" expander.

**Run result (Claude Code):** the default view matched the expected 2024 values. The edge cases I asked it to test all behaved as intended:
- **2022:** waterfall title "2022 AUM fell $702.1M: markets -$777.7M, net new money +$75.6M"; tier title "UHNW had the largest market loss (-$548.1M); Retail brought in the most new money".
- **2020:** Market Change and Organic Growth Rate show "n/a", then the first-year warning, with no charts below it.
- **No tiers selected:** caption "Client tier: None" and the "No data for this selection" warning, with no error.

**My manual check:** I repeated the tests myself in the app and everything matched: the 2024 cards ($12.73B with +19.6% vs 2023, $77.5M, $2.01B, 0.73%), the 2024 waterfall bars and titles, the AUM trend starting at $0 with 2024 shaded, hover values, the "Show the data" table, the 2022 down-year wording and orange Market Change bar, the 2020 warning with no charts, the empty-tier and empty-region warnings, a Retail-only selection, and the chart titles at a narrower window width.

| # | What Claude Code flagged | How I checked it | What I did |
|---|---|---|---|
| 1 | `split_by()` slices the year itself, from a table that is not filtered by year. | Intended: `growth_split()` needs the selected year and the prior year (see Review 4). | **No change.** |
| 2 | **`idxmax()` could fail if every Market Change in the split is NaN**, e.g. a tier or region with no prior-year history while the firm as a whole has one. | From 2021 on, every tier and region has prior-year data, and the 2020 case is stopped before the charts by the page's first-year guard. Its explanation also contradicted itself: it first said the call "will raise", then that pandas skips NaN and does not raise unless every value is NaN. | **No change.** Cannot happen with this data. |
| 3 | **A divide-by-zero "crash"** in the waterfall title if the year's AUM change is exactly $0 while both parts are non-negative. | Partly wrong. The values are numpy numbers (from pandas sums), so 0 ÷ 0 gives NaN with a warning rather than raising an error; the worst case is a title showing "nan%", not a crash. It would also need AUM to end the year exactly where it started, to the cent. | **No change.** Very unlikely edge case, and it cannot crash the page. |
| 4 | Bar order depends on `split_by()` returning rows already sorted by Market Change. | Correct and intended: `split_by()` sorts before `split_chart()` uses the order. | **No change.** |
| 5 | The AUM trend shows all five years instead of only the selected year. | Intended: it gives context for the selected year, which is shaded. | **No change.** |
| 6 | The About page says "Every KPI is computed in `wildcat/metrics.py`", but the page also calculates title wording and percentage shares. | The KPIs themselves all come from `metrics.py`; the page only builds display text and shares from them. | **No change.** |

**Small error in Claude Code's review:** it gave the markets share as $2.01B ÷ $2.08B ≈ 96.6%. The exact figure is $2,007.1M ÷ $2,084.6M = 96.3%. The page's "96%" is correct.

---

## Review 6: `app_pages/advisor_explorer.py`

**Claude Code's summary:** reads the shared state set by `streamlit_app.py` and has two parts. The **scorecard** groups the selected year by advisor and region and shows Ending AUM, clients, fee yield, gap vs. the firm's fee yield and a flag (more than ±3 bps from the firm = "Above firm" / "Below firm", otherwise "In line"), with a CSV download and a bar chart of the gaps (flagged advisors in the accent blue). The **drill-down** (`selectbox`, `key="advisor"`) shows one advisor's five KPI cards, a full-history AUM trend with the selected year shaded, and the top 10 clients at year end.

**Run result (Claude Code):** the default 2024 view showed "3 advisor(s) price above the firm and 1 below it (more than ±3 bps from the firm's 43.2 bps in 2024)". The edge cases I asked it to test:
- **2022:** the scorecard still worked: "3 advisor(s) price above the firm and 0 below it (… firm's 44.2 bps in 2022)", with the table, chart and drill-down all rendering.
- **Retail + Midwest only:** exactly one advisor left (Nicholas Arnold, Midwest); the scorecard, chart, cards, trend and top 10 table all rendered without errors.
- **No tiers selected:** "Client tier: None" and the "No data for this selection" warning, with nothing else rendered.

| # | What Claude Code flagged | How I checked it | What I did |
|---|---|---|---|
| 1 | **Grouping by advisor and region assumes each advisor has one region**; a second region would split an advisor into two scorecard rows. | `dim_advisor` has 25 advisors with one region each, and the region comes from the advisor, so every advisor appears once (25 rows in the 2024 scorecard). | **No change.** True for this data. |
| 2 | **The drill-down selectbox has no explicit default**, so it opens on the first advisor in the scorecard, i.e. the one with the highest Ending AUM. | Intended: the scorecard is sorted by Ending AUM, so the drill opens on the largest advisor. | **No change.** |
| 3 | **The top 10 share depends on line order**: it must be calculated before the AUM column is converted to $ millions. | Correct: the share is calculated on raw dollars, and the largest client's name and AUM are stored before the conversion. | **No change.** Works as written. |
| 4 | **Possible divide-by-zero** in the top 10 share if all of an advisor's clients had $0 AUM at year end; Claude Code noted it would give "nan", not crash. | The page stops with a message before this point if the advisor has no client snapshots, and a client in the year-end snapshot has a balance. As in Review 5, numpy division gives NaN rather than an error. | **No change.** Cannot crash, and does not occur in this data. |
| 5 | **The gap chart's caption always said "(largest five shown here; all advisors are in the table above)"**, even when fewer than five advisors remain. Claude Code reproduced it with Retail + Midwest: the caption listed one advisor but still claimed five. | Confirmed. The caption is the chart's text description (in place of alt text), so it must be accurate. | **Fixed.** The caption now counts the advisors it lists: "(all N advisors shown)" when there are five or fewer, otherwise "(the five highest of N advisors shown here; all are in the table above)". I also changed "largest" to "highest", since the five listed are the highest gaps, not the largest advisors. Tested with 25 advisors, 1 advisor (Retail + Midwest) and 3 advisors (Midwest + West), and confirmed in the running app that Retail + Midwest now ends with "(all 1 advisor shown)." |
| 6 | Claude Code first suggested `ending_clients()` could double-count here, then corrected itself in the same review: each group holds one advisor's rows and `_last_month` picks one month, so it is safe. | Agreed (see Review 2, point 1). | **No change.** |

---

## Review 7: `app_pages/client_explorer.py`

**Claude Code's summary:** reads `year`, `filtered_clients` and `filter_caption` from the shared state set by `streamlit_app.py`. It has two parts:
- **The client list** takes each client's last snapshot in the selected year (their year-end position). It then applies three filters that belong to this page only: risk profile, an Ending AUM range slider in $M, and "Exclude suspect returns" (on by default). It shows a headline, a sortable client table and a CSV download.
- **The single-client drill-down** (`selectbox`, `key="ce_client"`, largest first) shows a beat/trailed headline, four KPI cards, a warning if the return is flagged as suspect, and a line chart of the client's YTD return against their benchmark.

**Run result (Claude Code):** the default 2024 view showed "2,177 clients with $12.71B of AUM; 62% beat their benchmark in 2024". The edge cases I asked it to test:
- **Untick "Exclude suspect returns":** "2,325 clients with $12.73B of AUM; 61% beat their benchmark".
- **Conservative profile only:** 404 clients with suspect returns excluded (the default), and 427 with them included.
- **AUM range 0–0:** "No clients match these filters. Widen the AUM range or pick at least one risk profile." was shown instead of the table.
- **Pick a client, then filter them out:** with Conservative selected, the drill-down opened on Bradley Gonzales ($62.1M). Narrowing the AUM range to $0M–$60M removed him, and the drill-down moved to the next-largest client, Laura Newman ($53.8M), without an error.

| # | What Claude Code flagged | How I checked it | What I did |
|---|---|---|---|
| 1 | **The AUM slider's maximum is recalculated from the data**, so a custom range might be left outside the new bounds after a year, tier or region change. Claude Code thought Streamlit "clips" the stored value to the new bounds. | Tested with AppTest: set 2024 to $70M–$83M, then switched to 2020 (largest client $63M). No error occurred, but Streamlit does not clip the range: it **resets the slider to the full new range** ($0M–$63M), because a slider with a new maximum counts as a new widget. The page showed all 1,756 clients for 2020. The yearly maximums are $63M, $71M, $56M, $68M and $83M for 2020–2024. | **No change.** Safe, and resetting to the full range is a sensible result. |
| 2 | **Is the suspect-return filter applied before the "% beat" figure is calculated?** | Claude Code answered this itself: `shown` is filtered for suspect returns before `beat` is calculated, so the order is correct. | **No change.** |
| 3 | **The drill-down chart uses the client's whole year (`year_rows`), not the page-filtered rows (`shown`).** | Intended: the client list and the dropdown are filtered, but once a client is picked their full-year trend is shown. | **No change.** |
| 4 | **`max_m` could be 0, or `.max()` could fail on an empty table.** | Claude Code ruled this out itself: rounding up a small positive number gives 1, and the page stops before this line if the year has no rows. | **No change.** |
| 5 | **`', '.join(profiles) or 'None'` in the page-filter caption is "redundant" and the `'None'` part is "unreachable".** | Wrong. When every risk profile is removed, the list is empty, so the code takes the `else` branch, `', '.join([])` gives `""`, and `or 'None'` makes the caption say "Risk profile: None". That fallback is exactly what handles that case. | **No change.** Works as written. |
| 6 | **Does a custom AUM range survive a change to the risk-profile filter?** | Yes: the slider's bounds come from all of the year's clients, not the risk-profile selection, so they do not change, and Streamlit keeps the range. It resets only when the bounds change (point 1). | **No change.** |
| 7 | **The dropdown label "(largest first)" relies on `client_list` being sorted by AUM**, a similar risk to the advisor caption bug in Review 6. | The sort is on the line that builds `client_list` in the same file, so the label is true. Unlike the Review 6 caption, it does not depend on how many rows are left. | **No change.** |

**On Claude Code's explanation of edge case 4:** it said a keyed `selectbox` "falls back gracefully" to the first option when the stored client is no longer in the list. What it observed is correct: the drill-down moved to the largest remaining client without an error.

**My manual check:** I repeated all of these in the running app: the default view, including suspect returns, Conservative only (404 / 427), filtering out Bradley Gonzales (switches to Laura Newman), "Risk profile: None", the 0–0 range, the slider resetting to $0M–$63M when switching from 70–83 in 2024 to 2020, and a custom range staying put when a risk profile is removed. All matched.

---

## Review 8: `app_pages/about.py`

**Claude Code's summary:** a static page with no widgets and no data loading; it only reads `filter_caption` from the shared state. It shows four sections:
- an intro paragraph
- a table of 12 KPI definitions, built from a hard-coded list as a markdown table
- seven data-limitation bullets
- the audited AI-assisted executive summary: the contents of `executive_summary.md` if that file exists, otherwise a blue info box saying it "is added in Part F"

Before running it, Claude Code checked the two numbers the page states about the data against the CSVs: 3,875 suspect snapshots (exact) and "about 6%" of 2024 client-months with no fee row (6.04%).

**Run result (Claude Code):**
- All 12 KPI rows render in full, and inline code such as `is_return_suspect = 1` renders as code.
- All seven limitation bullets render.
- Because `executive_summary.md` does not exist yet, the page ends with the "added in Part F" info box, with no error.

| # | What Claude Code flagged | How I checked it | What I did |
|---|---|---|---|
| 1 | No real bugs: the page has no widgets, no data dependencies and only one branch (whether the summary file exists). | Agreed. | **No change.** |
| 2 | **The two data figures (3,875 suspect snapshots, about 6% missing fee rows) are typed into the text**, so they would go stale if the CSVs were regenerated. | Both are correct for the committed data, which is fixed for this assignment. | **No change.** |
| 3 | **`read_text()` has no try/except**, so a summary file that exists but cannot be read would show an error instead of the info box. | True, but the file will be my own markdown file in the repo, so this is very unlikely. | **No change.** |
| 4 | **"Every KPI is computed in `wildcat/metrics.py`" is not quite precise**, because Gap vs firm and Flag are calculated in `advisor_explorer.py`. Claude Code also listed Alpha Signal as page-level logic, then in the same sentence correctly said it comes from `alpha_signal()` in `metrics.py`. | Partly right. Gap vs firm is the difference of two `fee_yield_bps()` results, and Flag is a label applied to that gap in the page (`flag()`, `FLAG_BPS = 3`). The 10 other KPIs, Alpha Signal included, come from `metrics.py`. The same point came up in Review 5, point 6. | **No change.** The underlying fee yields come from `metrics.py`; the page only subtracts them and labels the result. |
| 5 | **The thresholds in the definitions table are typed twice**: ±3 bps (also `FLAG_BPS` in `advisor_explorer.py`) and ±2% (also in `alpha_signal()`), with nothing keeping them in sync. | Confirmed they match the code today: `FLAG_BPS = 3` and `alpha >= 0.02` / `alpha <= -0.02`. | **No change.** |

---

## Review 9: `tests/test_metrics.py`

**Claude Code's summary:** a `pytest` suite run from `hw08/` with `pytest -q`. The empty `conftest.py` makes `hw08/` the root, so `wildcat` can be imported. Two module-scoped fixtures build the monthly table once: `monthly`, and `year_2024` made from it. The tests check the metrics functions against values that were not produced by this code: the ICE 13 Checkpoint 2b output and my Assignment 6 reconciliation (`hw06/reports/measure_reconciliation.csv`). They cover:
- 2024 Ending AUM, Total fees, Net flows and Effective fee rate
- the 2024 growth split
- the UHNW segment
- the trap that Ending AUM is not the sum of monthly AUM
- 2020 having no prior year

**Run result (Claude Code):** all 8 tests passed (`pytest -q` and `pytest -v`), with no errors or warnings.

| # | What Claude Code flagged | How I checked it | What I did |
|---|---|---|---|
| 1 | **`test_total_fees_2024` only checks the formatted "$48.7M"**, so it would pass for anything from about $48.65M to $48.75M, unlike the cent-level checks for Ending AUM and Net Flows. | True. The test matches Checkpoint 2b at the rounding the checkpoint states ($48.7M). | **No change.** The assignment asks for the Checkpoint 2b values, and the test checks them as given. |
| 2 | **No tests for `weighted_alpha`, `alpha_signal`, `pct_change` or the edge cases of `money`.** | True. These functions are not called in the test file. The assignment's required tests (Checkpoint 2b values, growth split, one segment, the trap test and the first year) are all covered. | **No change.** Not required. |
| 3 | **No tests for empty tables** (e.g. `ending_aum` of an empty table returning 0). | True. The pages already stop with a warning before calling the metrics on empty data. | **No change.** Not required. |
| 4 | **AUM YoY % (the "+19.6% vs 2023" on the Ending AUM card) has no direct test.** | True: `test_growth_split_2024` checks Ending AUM LY, Market Change and Organic Growth Rate, but not `aum_yoy_pct`. | **No change.** Not required. |
| 5 | **Module-scoped fixtures are shared**, so a future test that changed the table in place could affect later tests. | Correct, but every current test only reads the data. | **No change.** |
| 6 | Dollar values use a 1-cent tolerance and rates a tighter one. | Claude Code noted this is intended and good practice. | **No change.** |

**Something Claude Code got wrong:** in its review it said the file has 7 tests and predicted "7 passed". The file has 8 test functions, and the run showed 8 passed; Claude Code corrected its count after running.

---

## Review 10: the whole `hw08/` folder (final check)

**Prompt to Claude Code:** "Review the whole `hw08/` folder as a final check before submission. Don't change any files. Check: (1) balances vs flows: Ending AUM and clients are only ever taken at the last month (never summed across months); net flows and fees are summed; ratios are recomputed from sums, never averaged; (2) caching: the CSVs are read once (`@st.cache_data`) and no page re-reads the data or mutates the cached DataFrames; (3) empty states: every page handles an empty selection with a message instead of an error; (4) deployment readiness: `requirements.txt`, relative paths, `.gitignore` keeps `.venv/` out, the theme `config.toml` at the repo root, and the live app. For each finding, say what it is, where it is, and whether it's a real problem."

**What Claude Code confirmed:**
- **Balances vs flows:** every balance (Ending AUM, clients, AUM-Weighted Alpha) goes through `_last_month()` in `metrics.py`; fees and net flows are summed; both fee rates sum first and divide once; the trend lines sum within each month, not across months; and the Client Explorer sums one year-end row per client.
- **Caching:** the CSVs are read only inside the cached `load_data()`; no page re-reads them, and every in-place write is on a derived copy, never on the cached tables.
- **Empty states:** the pages stop with a message when there are no tiers or regions, on 2020 (Growth Overview), when page filters leave no clients, or when the selected advisor has no data.
- **Deployment:** the paths are relative to the code files, `.venv/` is not tracked, and the live app at https://wildcat-capital-tommy.streamlit.app shows the same numbers as the local app ($12.73B, +19.6%, $77.5M, $2.01B, 0.73%).

| # | What Claude Code flagged | How I checked it | What I did |
|---|---|---|---|
| 1 | **The advisor gap-chart caption hard-codes "(largest five shown here…)"**, which is wrong when fewer than five advisors remain; Claude Code called this "the only functional bug". | Out of date: this was fixed in Review 6. `advisor_explorer.py` now counts the advisors it lists and says "(all N advisors shown)" when there are five or fewer. Claude Code described the old code instead of the current file. | **Already fixed** (Review 6). |
| 2 | **`pytest` is not in `requirements.txt`** although `tests/test_metrics.py` imports it. | The assignment says pytest "is only for local testing and does not need to be listed". The README's run instructions include `pip install pytest`. | **Won't fix.** Not required, and the deployed app does not use it. |
| 3 | **`hw08/.gitignore` starts with a UTF-8 BOM** (a hidden marker character) and repeats some rules from the root `.gitignore`. | True: the file starts with the bytes `ef bb bf`. But git still reads line 1 correctly (`git check-ignore` matches `__pycache__/` from line 1, and `.venv/` from line 5). | **Won't fix.** Harmless: the ignore rules work. |
| 4 | **The theme `config.toml`**: Claude Code said a config is "never placed literally at a bare repo root" and read the assignment as meaning `hw08/.streamlit/`. | Wrong. The assignment asks for `mis3060-bi-ai/.streamlit/config.toml`, because Community Cloud starts the app from the repo root and Streamlit reads `.streamlit/config.toml` from the folder it is started in. That file exists (Part E), and the deployed app shows the blue theme. | **No change.** |
| 5 | `effective_fee_rate_bps` and `fee_yield_bps` do not check that their input covers one year. | True, but every caller filters to the selected year first. | **Won't fix.** A design note, not a bug. |
| 6 | `load_tables()` adds the advisor's full name to `dim_advisor` in place. | It edits a freshly read table inside `load_tables()`, before the result is cached, so the cached data is never changed. | **Won't fix.** |

**Something Claude Code got wrong:**
- Its top finding (#1) was a bug that had already been fixed. It reported the old caption code from its earlier session rather than reading the current file.
- Its point about the theme location (#4) misread the assignment: the root copy is required for Community Cloud, and it exists.
