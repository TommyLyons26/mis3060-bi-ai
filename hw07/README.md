# MIS 3060 HW07: Where Did 2024 AUM Growth Come From?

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
