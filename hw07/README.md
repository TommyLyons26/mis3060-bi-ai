# MIS 3060 HW07: Where Did 2024 AUM Growth Come From?

## Structure

```
hw07/
├── README.md                     This file: structure, how to run, Claude Code findings, extract check, filter audit
├── design_plan.md                Part A design plan (sections 1–4), prototype comparison (5),
│                                 Claude-assisted formatting measures (6), changes from the plan (7)
├── executive_summary.md          Part F executive summary with its audit table
├── design/
│   ├── page1_overview_wireframe.png         Page 1 wireframe
│   ├── page2_segment_detail_wireframe.png   Page 2 wireframe
│   └── prototypes/                          Claude prototypes of the flows vs. market split (4 options)
├── scripts/
│   ├── 00_make_extract.py        Builds data/growth_extract.csv from the Assignment 6 source CSVs
│   └── 01_reconcile_kpis.py      Reconciles the Power BI KPIs against pandas; runs the extract check
├── data/
│   ├── growth_extract.csv        Year × client tier × region extract (75 rows)
│   └── README.md                 Column definitions: balance vs. flow
├── reports/
│   ├── powerbi_values.csv        Power BI values read with a DAX query (measure, slice, value)
│   ├── kpi_reconciliation.csv    Power BI vs. pandas, row by row (27 / 27 match)
│   └── extract_check.csv         Extract summed to tier and region vs. the reconciliation (16 / 16 match)
├── dashboard/
│   ├── hw07.pbix                 Power BI report (about 22 MB, under GitHub's 100 MB limit)
│   ├── page1.png                 Page 1 Growth Drivers, with slicer and filter state
│   └── page2.png                 Page 2 Segment Detail after drilling through on UHNW, with drill-through state
└── claude/
    ├── design_critique.md        Part E critique log: suggestions, decisions, wrong claim, before/after
    ├── before.png / after.png    Page 2 before and after the accepted changes (#4, #13)
    └── before_page1.png / after_page1.png   Page 1 before and after (#1, #2, #3)
```

Source data: `../hw06/Wildcat Capital Clean/*.csv` (the same files the Assignment 6 script reads). Both scripts read these CSVs directly, not Power BI.

## Prototype extract

`scripts/00_make_extract.py` builds `data/growth_extract.csv` with pandas from the same source files the Assignment 6 script reads (`../hw06/Wildcat Capital Clean/*.csv`), not from Power BI. The grain is one row per year × client tier × region (75 rows). Column definitions and balance/flow labels are in `data/README.md`.

**How to run** (from the `hw07` folder):

```
python scripts/00_make_extract.py
```

The script asserts 75 rows, warns about any tier × region cell with no December snapshot, and prints firm totals by year for checking against Power BI.

## Workflow

1. **Claude Desktop** drafted `scripts/00_make_extract.py` from the assignment's column definitions and the Power BI measures.
2. **Claude Code reviewed** the script, confirmed the source paths and column names, and ran it.
3. I checked each finding below against the data and the Power BI model.

## Claude Code findings and what I did

| # | What Claude Code flagged | What I did |
|---|---|---|
| 1 | **Advisor relationship.** Region comes from each fact row's own `advisor_id`, not from the client's advisor in `dim_client`. If a client switched advisors, the two could differ. | Checked the data: there are 0 snapshot rows and 0 deposit/withdrawal rows where the fact `advisor_id` differs from `dim_client[advisor_id]`. Using the fact table's `advisor_id` is also how the Power BI model relates facts to `dim_advisor`. **No change.** |
| 2 | **Data-quality flags are ignored.** `is_post_departure_txn` and `is_return_suspect` are not filtered, which could stop totals reconciling if the Power BI measures exclude them. | Neither `Net Flows` nor `Ending AUM` in the Power BI model filters on these flags, so the script matches the model by not filtering either. The 516 post-departure deposits and withdrawals are included, as in Power BI. `is_return_suspect` only affects return/alpha columns, which the extract does not use. **No change.** |
| 3 | **No `account_type` filter.** If the model excluded some account types from AUM, the script would overstate it. | The model's `Ending AUM` sums all account types, so the script does the same. **No change.** |
| 4 | **Silent row drops in net flows.** `.dropna(subset=["signed"])` correctly drops non-flow transaction types, but would also hide rows whose tier or region join failed. | Checked the joins: every `client_id` and `advisor_id` in the snapshots and in the deposit/withdrawal rows matches a dimension row, so no flow rows are lost. **No change.** |
| 5 | **Relative path.** `SRC` assumes `hw06/Wildcat Capital Clean` sits next to `hw07` with that exact name. | Claude Code confirmed the path exists and matches. This is the repo layout, so it is intended. **No change.** |

**Result:** none of the findings needed a code change. Claude Code's run reproduced the same 75-row file with no warnings, and the firm totals match the Power BI measures to the cent:

| Year | Ending AUM | Ending AUM LY | Net Flows | Market Change |
|---|---|---|---|---|
| 2020 | 8,130,190,789.37 | (blank) | 46,436,725.00 | (blank) |
| 2021 | 10,010,301,949.11 | 8,130,190,789.37 | 50,408,895.94 | 1,829,702,263.80 |
| 2022 | 9,308,159,286.53 | 10,010,301,949.11 | 75,574,310.83 | −777,716,973.41 |
| 2023 | 10,644,971,737.00 | 9,308,159,286.53 | 77,506,039.59 | 1,259,306,410.88 |
| 2024 | 12,729,572,078.86 | 10,644,971,737.00 | 77,513,055.26 | 2,007,087,286.60 |

---

# Part D: Verification

## KPI reconciliation

`scripts/01_reconcile_kpis.py` extends the Assignment 6 script (`hw06/scripts/01_reconcile_measures.py`). It recomputes every reconciled KPI independently in pandas from the Wildcat Capital Clean CSVs (`../hw06/Wildcat Capital Clean/`), compares the results with the Power BI values in `reports/powerbi_values.csv`, and writes `reports/kpi_reconciliation.csv` with the columns `measure, slice, powerbi_value, pandas_value, abs_diff, match`.

**Power BI values:** read from the model with one DAX query in DAX query view (the same measures the Page 1 and Page 2 visuals use) and saved in `reports/powerbi_values.csv` in the Assignment 6 format (`measure, slice, value`).

**Coverage (all 2024):**
- Every Page 1 KPI at firm level: Ending AUM, AUM YoY %, Net Flows, Market Change, Organic Growth Rate.
- The flows vs. market split (Net Flows, Market Change) for each client tier (3) and each region (5).
- The Page 2 KPIs for one tier (UHNW): Ending AUM, Ending Clients, Avg AUM per Client, Fee Yield (bps), AUM-Weighted Alpha, Alpha Signal.

**Tolerances (same as Assignment 6):** 0.01 for currency, 0.0001 for ratios and bps. Text and counts must match exactly.

**How to run** (from the `hw07` folder):

```
python scripts/01_reconcile_kpis.py
```

**Result: 27 / 27 rows match.** The largest difference is $0.00001 (Market Change, firm level), which is floating-point rounding and far inside the 0.01 tolerance.

## Workflow

1. **Claude Desktop** drafted `scripts/01_reconcile_kpis.py` from the Assignment 6 script and the Page 1 and Page 2 requirements.
2. **I ran it** against the CSVs and my Power BI export.
3. **Claude Code reviewed** the script and its output, and re-ran it. I checked each finding below against the data and the Power BI model.

## Claude Code findings and what I did

| # | What Claude Code flagged | What I did |
|---|---|---|
| 1 | **Different "ending AUM" logic from the extract script.** This script takes the last snapshot date in each slice (like `LASTNONBLANK` in DAX), while `00_make_extract.py` uses the December snapshot. If a slice had no December row, the two could disagree. | Checked the data: in both 2023 and 2024, the last snapshot for every tier and every region is December, so both methods pick the same date. The extract check (16 / 16) confirms they agree. The script keeps the `LASTNONBLANK` logic because that is what the Power BI measure does. **No change.** |
| 2 | **Alpha filter could let blank flags through.** `is_return_suspect != 1` keeps rows where the flag is blank (NaN), so a suspect row with a missing flag would be included. | Checked the column: it is always 0 or 1, with no blanks (125,672 zeros, 3,875 ones). The filter therefore excludes exactly the suspect rows, and AUM-Weighted Alpha matches Power BI (1.41%). **No change.** |
| 3 | **Hardcoded `YEAR = 2024` and `SEGMENT_TIER = "UHNW"`.** Other years or tiers added to `powerbi_values.csv` would not be computed and would show as unmatched rows. | Intended: the assignment asks for 2024 and one tier of my choice, and I chose UHNW. Both are named constants at the top of the script, so they are easy to change. **No change.** |
| 4 | **Fee Yield sums every fee type.** `fact_fees` is not filtered by `fee_type`, so if the DAX measure excluded some types the two would diverge. | Checked the model: `Total Fees = SUM ( fact_fees[amount] )` includes all four fee types (Management, Advisory, Custodial, Performance), and `Fee Yield (bps)` is built on it. The script does the same, and Fee Yield matches Power BI (36.14 bps). **No change.** |
| 5 | **Outer merge shows gaps as mismatches.** A measure or slice missing from either side appears as a non-matching row instead of an error, so the row count (27) is the sanity check. | Intended, same as Assignment 6: a missing row is reported, not hidden. All 27 expected rows are present on both sides. **No change.** |
| 6 | Claude Code's description said `extract_check.csv` has 20 rows (2 measures × (3 tiers + 5 regions)). | That arithmetic gives 16, not 20. The file has 16 rows, and Claude Code's own re-run reported 16 / 16. **No change to the script; noted as an error in the review.** |

**Result:** none of the findings needed a code change. Claude Code's re-run reproduced 27 / 27 reconciliation matches and 16 / 16 extract-check matches with no errors.

## Extract check

The script also checks that the prototype extract agrees with the reconciliation. It sums the 2024 rows of `data/growth_extract.csv` to each client tier and each region, and compares them with the tier and region rows in `kpi_reconciliation.csv` (currency tolerance 0.01). The comparison is written to `reports/extract_check.csv`.

**Result: 16 / 16 rows match** (Net Flows and Market Change for 3 tiers and 5 regions).

| Slice (2024) | Net Flows | Market Change | Match |
|---|---|---|---|
| Tier = HNW | $25,227,406.26 | $393,139,597.65 | ✓ |
| Tier = Retail | $44,184,047.61 | $41,472,801.61 | ✓ |
| Tier = UHNW | $8,101,601.39 | $1,572,474,887.34 | ✓ |
| Region = Mid-Atlantic | $22,187,226.96 | $598,795,967.58 | ✓ |
| Region = Midwest | $1,799,229.70 | $58,661,621.61 | ✓ |
| Region = Northeast | $32,200,393.44 | $703,081,496.10 | ✓ |
| Region = Southeast | $16,770,096.18 | $479,273,300.29 | ✓ |
| Region = West | $4,556,108.98 | $167,274,901.02 | ✓ |

The tiers and the regions each add up to the firm totals in Power BI: Net Flows $77,513,055.26 and Market Change $2,007,087,286.60.

## Filter audit

I checked the Filters pane for each page with nothing selected (page- and report-level filters), then selected each visual to see its visual-level filters, and checked the drill-through settings and every edited interaction. Fields that a visual uses automatically appear in its Filters pane as "is (All)"; these do not filter anything and are not listed below.

**Report level (Filters on all pages):** none, on both pages.

### Page 1: Growth Drivers

| Filter / interaction | Level | Setting | Changes a number silently? |
|---|---|---|---|
| Page-level filters | Page | None | — |
| Year slicer | Slicer | Single select, saved on 2024 | No. It is visible on the page, and every title and alt-text measure names the selected year. |
| Year slicer list excludes 2020 | Visual (on the slicer) | Year is 2021, 2022, 2023, 2024 | No. It only removes 2020 from the dropdown, because 2020 has no prior-year balance (Ending AUM LY is blank and Market Change would be meaningless). No data is removed from any other visual. |
| Risk Profile slicer | Slicer | Saved on All | No. It is visible and saved with nothing selected. |
| Tier chart → KPI table, waterfall, region chart | Edited interaction | Filter | No. It only applies when the user clicks a tier, and the selected bar stays highlighted. The waterfall title updates to the filtered numbers. |
| Region chart → KPI table, waterfall, tier chart | Edited interaction | Filter | No. Same as above, for a clicked region. |
| Waterfall → all other visuals | Edited interaction | None | No. Clicking a waterfall step filters nothing. |
| `Bridge Steps` table | Model | No relationship to any other table | No. It only names the waterfall's bars, so it cannot filter the measures. |

### Page 2: Segment Detail

| Filter / interaction | Level | Setting | Changes a number silently? |
|---|---|---|---|
| Page-level filters | Page | None | — |
| Drill-through fields | Page (drill-through) | `dim_client[client_tier]` (required) and `dim_advisor[region]` (optional) | No. The page is only reached by drilling through, and the dynamic subtitle names the tier and year (e.g. "UHNW clients · 2024"). |
| Keep all filters | Page (drill-through) | On | No. The year and risk profile carry over from Page 1, and the year is named in the subtitle. |
| Top 10 table: Client ID | Visual | Top 10 by Ending AUM | No. The title states "Top 10", and its percentage is calculated against the whole segment, not just the ten rows shown. |
| Top 10 table: is_active | Visual | is True | **Not in the saved 2024 view; yes in one older view.** See the note below. |
| KPI table, AUM trend | Visual | No filters beyond the drill-through | No. They show the whole drilled-through segment. |

**Note on `is_active`.** The filter keeps departed clients out of the top 10, because `Ending AUM` would otherwise show a departed client's last balance as if they were still a client. I checked its effect for every tier in every selectable year (2021–2024):
- **2024, all tiers:** no effect. Every client in the unfiltered top 10 is active, so the table is the same with or without the filter.
- **2021, Retail:** it hides one client. Client 1556 held $742,282 in December 2021 and was still a client at the end of 2021, but left the firm later. `is_active` describes a client's status today, not in the selected year, so in this one view the table drops a genuine top-10 client.

The report is saved and reconciled on 2024, where the filter changes nothing. The 2021 Retail case is a known limitation of using a current-status flag on a historical view.

**Conclusion:** no filter or interaction changes a reconciled number without the reader being able to see it. The only filter that can change what a visual shows without a visible cue is `is_active` on the top 10 table, and only for 2021 Retail. It does not affect any of the 2024 values reconciled above.
