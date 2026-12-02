# Executive summary: where did 2024 growth come from?

Wildcat's 2024 growth came almost entirely from markets, not new money. Ending AUM rose 19.58% to $12.73 billion, an increase of about $2.08 billion. Market Change contributed $2.01 billion, about 96% of the increase, while net new money added only $77.5 million, an organic growth rate of 0.73%.

The client tiers grew in different ways. UHNW clients generated $1.57 billion of Market Change, 78% of the firm total, but only $8.1 million of net flows. Retail was the exception: it brought in $44.2 million, 57% of the firm's net new money, slightly more than its $41.5 million of Market Change. HNW added $393 million of Market Change and $25.2 million of net flows.

By region, the Northeast and Mid-Atlantic contributed the most, together producing 65% of Market Change and 70% of net flows, while the Midwest contributed the least ($58.7 million and $1.8 million). This mostly reflects their size, not a different pattern: in every region, 96–97% of growth came from markets.

Limitation: Market Change is a residual. It combines investment performance with fees and other cash effects, so it should not be read as pure investment return. Regions are based on each client's advisor, not the client's location.

*(200 words)*

---

## How this was written

I gave Claude Desktop my verified 2024 KPI values as text (from `reports/kpi_reconciliation.csv`, not from a screenshot), with the business question and the definition of Market Change, and asked for a 150–200-word executive summary answering the question and stating at least one limitation. I then checked every number against the reconciliation and edited the draft into my own words.

## Audit table

All reconciliation rows are in `reports/kpi_reconciliation.csv` (Power BI vs. pandas, all 27 rows matched). Derived figures are calculated from reconciled rows, and the calculation is shown.

| # | Number or claim in the summary | Measure | Supporting reconciliation row(s) | Status |
|---|---|---|---|---|
| 1 | Ending AUM rose 19.58% | AUM YoY % | `AUM YoY %, Year=2024` = 0.195830 | Correct |
| 2 | to $12.73 billion | Ending AUM | `Ending AUM, Year=2024` = 12,729,572,078.86 | Correct |
| 3 | an increase of about $2.08 billion | Market Change + Net Flows | `Market Change, Year=2024` (2,007,087,286.60) + `Net Flows, Year=2024` (77,513,055.26) = 2,084,600,341.86 | Correct (derived) |
| 4 | Market Change contributed $2.01 billion | Market Change | `Market Change, Year=2024` = 2,007,087,286.60 | Correct |
| 5 | about 96% of the increase | Market Change ÷ (Market Change + Net Flows) | Rows in #3: 2,007,087,286.60 ÷ 2,084,600,341.86 = 96.3% | Correct (derived) |
| 6 | net new money added only $77.5 million | Net Flows | `Net Flows, Year=2024` = 77,513,055.26 | Correct |
| 7 | an organic growth rate of 0.73% | Organic Growth Rate | `Organic Growth Rate, Year=2024` = 0.007282 | Correct |
| 8 | UHNW generated $1.57 billion of Market Change | Market Change | `Market Change, Tier=UHNW \| Year=2024` = 1,572,474,887.34 | Correct |
| 9 | 78% of the firm total | Market Change share | 1,572,474,887.34 ÷ 2,007,087,286.60 (`Year=2024`) = 78.3% | Correct (derived) |
| 10 | UHNW only $8.1 million of net flows | Net Flows | `Net Flows, Tier=UHNW \| Year=2024` = 8,101,601.39 | Correct |
| 11 | Retail brought in $44.2 million | Net Flows | `Net Flows, Tier=Retail \| Year=2024` = 44,184,047.61 | Correct |
| 12 | 57% of the firm's net new money | Net Flows share | 44,184,047.61 ÷ 77,513,055.26 (`Year=2024`) = 57.0% | Correct (derived) |
| 13 | slightly more than its $41.5 million of Market Change | Market Change | `Market Change, Tier=Retail \| Year=2024` = 41,472,801.61 (less than 44,184,047.61) | Correct |
| 14 | HNW added $393 million of Market Change | Market Change | `Market Change, Tier=HNW \| Year=2024` = 393,139,597.65 | Correct |
| 15 | and $25.2 million of net flows | Net Flows | `Net Flows, Tier=HNW \| Year=2024` = 25,227,406.26 | Correct |
| 16 | Northeast and Mid-Atlantic contributed the most | Market Change, Net Flows | `Region=Northeast` (703,081,496.10; 32,200,393.44) and `Region=Mid-Atlantic` (598,795,967.58; 22,187,226.96) are the two largest region rows for both measures | Correct |
| 17 | together 65% of Market Change | Market Change share | (703,081,496.10 + 598,795,967.58) ÷ 2,007,087,286.60 = 64.9% | Correct (derived) |
| 18 | and 70% of net flows | Net Flows share | (32,200,393.44 + 22,187,226.96) ÷ 77,513,055.26 = 70.2% | Correct (derived) |
| 19 | Midwest contributed the least ($58.7 million and $1.8 million) | Market Change, Net Flows | `Market Change, Region=Midwest \| Year=2024` = 58,661,621.61; `Net Flows, Region=Midwest \| Year=2024` = 1,799,229.70 (smallest of the five regions for both) | Correct |
| 20 | This mostly reflects their size | Ending AUM LY by region | Not in the reconciliation. Supported by `data/growth_extract.csv` (2024 `ending_aum_ly`): Northeast $3.80B and Mid-Atlantic $3.14B are the two largest regions, Midwest $0.30B the smallest. The extract's firm totals match Power BI to the cent, and its tier and region rows pass the extract check (16 / 16). | Correct (supported by the extract) |
| 21 | in every region, 96–97% of growth came from markets | Market Change ÷ (Market Change + Net Flows), per region | Region rows: Northeast 95.6%, Mid-Atlantic 96.4%, Southeast 96.6%, Midwest 97.0%, West 97.3% | Correct (derived; Northeast rounds to 96%) |
| 22 | Market Change is a residual that combines investment performance with fees and other cash effects | Market Change definition | `Market Change = ( [Ending AUM] - [Ending AUM LY] ) - [Net Flows]`; no row isolates investment return | Correct (limitation) |
| 23 | Regions are based on each client's advisor, not the client's location | `dim_advisor[region]` | Region slices are filtered through each fact row's `advisor_id` → `dim_advisor`; `dim_client` has no region column | Correct (limitation) |

### What I corrected in Claude's draft

| Claude's draft | Problem | Correction |
|---|---|---|
| "Their AUM-weighted alpha of 1.41% is classed as in line with benchmark, so these gains mostly reflect benchmark returns on a large asset base rather than meaningful outperformance." (about UHNW) | Overclaim. It treats Market Change as investment return, but Market Change also includes fees and other cash effects (as the draft's own limitation says). The 1.41% alpha is "in line" by the ±2% threshold but is still positive, so the data does not show the gains are "mostly benchmark returns". | **Corrected:** removed the sentence. |
| Claude stated the draft was "about 187 words". | Wrong word count: the draft was 216 words, over the 200-word limit. | **Corrected:** cut the draft to 200 words. |
| "Regions are also assigned by the advisor's location, not the client's." | Imprecise: region is the advisor's assigned region in `dim_advisor[region]`, not necessarily the advisor's physical location. | **Corrected:** "Regions are based on each client's advisor, not the client's location." |
| "the Northeast and Mid-Atlantic led on both measures" | Correct, but incomplete for the MD's question: it implies those regions drove growth differently, when every region's growth was 96–97% markets. | **Corrected:** added "This mostly reflects their size, not a different pattern: in every region, 96–97% of growth came from markets." |
| "about 18.9 points of the growth" | Correct (Market Change ÷ prior-year AUM = 18.85%), but jargon for an executive reader. | Removed for readability; no factual change. |
