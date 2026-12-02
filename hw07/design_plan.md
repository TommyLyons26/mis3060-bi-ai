# Design Plan — Wildcat Capital: Where Did 2024 AUM Growth Come From?

## 1. Audience, question, and the 10-second conclusion

**Audience:** Wildcat Capital's managing director, a strategic-level executive who needs a few KPIs, a comparison against last year, and the segments and regions that stand out.

**Question:** Did 2024 AUM growth come from markets or from net new money, and which client segments and regions drove it?

**What the reader must conclude in 10 seconds:** AUM grew $2.08B (+19.6%) in 2024, from $10.64B to $12.73B. About 96% of that growth ($2.01B) came from markets, meaning investment performance plus fees and other cash effects. Only about 4% ($77.5M, a 0.7% organic growth rate) came from net new money.

Definitions used throughout, taken from the model's existing measures:

| Term | Measure | Additivity |
|---|---|---|
| Beginning AUM | `[Ending AUM LY]` (last snapshot of the prior year) | Semi-additive (balance): sums across clients, segments and regions, never across months |
| Ending AUM | `[Ending AUM]` (`LASTNONBLANK` snapshot in the period) | Semi-additive (balance) |
| New money | `[Net Flows]` = `[Deposit]` − `[Withdraws]` | Fully additive (flow) |
| Markets (the rest of the change) | `[Market Change]` = Ending AUM − Ending AUM LY − Net Flows | Fully additive across clients, segments and regions in a period |
| Ratios | `[AUM YoY%]`, `[Organic Growth Rate]` | Non-additive: always recomputed, never summed |

---

## 2. Wireframes

Two pages: an executive overview, and a drill-through detail page. Every visual is labeled with an ID, its fields or measures, and the question it answers.

### Page 1 — 2024 AUM Growth: Markets vs. New Money
![Page 1 wireframe](design/page1_overview_wireframe.png)

Layout follows the Z-pattern: KPIs on top, the bridge and trend in the middle, breakdowns at the bottom. The page has 5 visual groups (KPI band, bridge, trend, two breakdowns) plus 2 slicers, which is 7 objects and within the 5 ± 2 rule.

| ID | Visual | Fields / measures | Question it answers |
|---|---|---|---|
| V1 | Card (new) | Value `[Ending AUM]`; reference label `[AUM YoY%]` | What is total AUM at year-end, and how much did it grow vs. last year? |
| V2 | Card (new) | Value `[Net Flows]`; reference label `[Organic Growth Rate]` | How much growth came from new money? |
| V3 | Card (new) | Value `[Market Change]`; reference label `[Ending AUM LY]` | How much growth came from markets? |
| V4 | Waterfall chart | Start `[Ending AUM LY]` → + `[Net Flows]` → + `[Market Change]` → end `[Ending AUM]` | Where did the year's AUM growth come from: markets or new money? |
| V5 | Line chart | X: `dim_date[year]` → `dim_date[month]` (drill-down); Y: `[Ending AUM]` | How has firm AUM moved from 2020 to 2024 (context for 2024)? |
| V6 | Clustered bar chart | Y: `dim_client[client_tier]`; X: `[Net Flows]`, `[Market Change]` | Which client segments drove growth, and through markets or new money? |
| V7 | Clustered bar chart | Y: `dim_advisor[region]`; X: `[Net Flows]`, `[Market Change]` | Which regions drove growth, and through markets or new money? |
| S1 | Slicer (dropdown, single-select) | `dim_date[year]`, 2021–2024, default 2024 | Which year am I analyzing? |
| S2 | Slicer (dropdown, multi-select) | `dim_client[risk_profile]` | Does the picture change by client risk profile? |

### Page 2 — Segment Detail (drill-through target)
![Page 2 wireframe](design/page2_segment_detail_wireframe.png)

| ID | Visual | Fields / measures | Question it answers |
|---|---|---|---|
| D1 | Card (new) | Value `[Ending AUM]`; reference label `[AUM YoY%]` | How big is this segment, and how fast did it grow? |
| D2 | Card (new) | Value `[Net Flows]`; reference label `[Organic Growth Rate]` | How much new money did this segment bring in? |
| D3 | Card (new) | Value `[Market Change]`; reference label `[Ending AUM LY]` | How much came from markets for this segment? |
| D4 | Scatter chart | Values `dim_advisor[Advisor]`; X `[Net Flows]`; Y `[Market Change]`; Size `[Ending AUM]` | Within this segment, which advisors' growth came from new money vs. markets? |
| D5 | Table | `dim_advisor[Advisor]`, `dim_advisor[region]`, `[Ending AUM LY]`, `[Net Flows]`, `[Market Change]`, `[Ending AUM]`, `[AUM YoY%]`, `[Organic Growth Rate]` | What are the exact bridge numbers for each advisor in this segment? |
| B1 | Back button | — | Return to the overview |

---

## 3. Visual choices (Week 11 reasoning)

Data types follow the Week 11 classification. All AUM, flow and change measures are **quantitative ratio** data (absolute zero; × and ÷ are meaningful). `client_tier` is **qualitative ordinal** (Retail < HNW < UHNW). `region` and `Advisor` are **qualitative nominal**. `year`/`month` form a **time (interval) dimension**.

| ID | Visual | Data types | # measures / # dimensions | Analysis type | Why this visual (Week 11) |
|---|---|---|---|---|---|
| V1–V3 | Card (new) with reference label | Ratio measures; no dimension | 1 measure each, 0 dimensions | Comparison (deviation vs. last year) | Based on Week 11 reasoning, a measure with 0 dimensions calls for a KPI or gauge. Week 11 prefers a card with a comparison over a gauge. Each card follows the KPI card anatomy: value in readable units ($B, $M, %), a comparison, and context (year and filters). |
| V4 | Waterfall chart | Ratio measures (balance + flows) | 4 values in one unit ($): start, two changes, end; 0 dimensions | Composition (how a change is built up) | The question is how the year's change breaks into parts. Based on Week 11 reasoning, a waterfall shows composition, and Week 11 names it for exactly this AUM bridge (start + flows + market = end). Week 11 rates it a less direct way to show composition than a pie, but a pie can't show a start balance, signed changes and an end balance. It uses position and length, the most accurate encodings. This is the main visual: one accent color for Market Change, and the insight as the title. |
| V5 | Line chart | Ratio measure over a time (interval) dimension | 1 measure, 1 dimension, many categories (60 months) | Comparison over time (time series) | Based on Week 11 reasoning, comparison over time with 1 measure and many time points calls for a line chart. `[Ending AUM]` is a balance, so a line, which shows the level at each point, is correct. A stacked or summed column would wrongly imply AUM adds across months. The y-axis may zoom in as long as it is clearly labeled. |
| V6 | Clustered bar chart | Ordinal dimension (3 tiers); ratio measures | 2 measures, same unit ($); 1 dimension, few categories | Comparison (nominal/ordinal dimension) plus composition of each tier's growth | Based on Week 11 reasoning, comparison across a nominal dimension with 2 same-unit measures and few categories calls for a bar chart. Side-by-side bars put Net Flows and Market Change on one zero-based axis, so the size of each source is compared by length. Bars are sorted by Market Change, with blue/orange series (colorblind-safe). |
| V7 | Clustered bar chart | Nominal dimension (regions); ratio measures | 2 measures, same unit ($); 1 dimension, few categories | Comparison (nominal dimension) | Same reasoning as V6. A map is deliberately avoided: Week 11 notes that Wildcat's geography fields are unreliable, and a sorted bar ranks regions more accurately than color on a map. |
| D1–D3 | Card (new) | As V1–V3 | 1 measure each, 0 dimensions | Comparison (deviation) | Controlled repetition of the Page 1 KPI band, so the reader sees the same three numbers for the selected segment without relearning the layout. |
| D4 | Scatter chart | Two ratio measures; nominal dimension (advisors) as points | 2 measures (+ size), 1 dimension, many categories | Relationship (correlation) | Based on Week 11 reasoning, 2 measures across many categories calls for a scatter chart. Plotting Net Flows against Market Change for each advisor shows at a glance which advisors' client assets grew from new money and which simply rode the market. |
| D5 | Table | Nominal dimension; ratio and percentage measures | 6 measures, 1–2 dimensions, many categories | Comparison (detail and lookup) | Based on Week 11 reasoning, 3+ measures calls for a table. This is the details-on-demand view with exact values. Data bars on Market Change add a length encoding without another chart. |

Design rules applied to every visual (Week 11): insight titles rather than field lists; one accent color per chart; Market Change and Net Flows in the same blue/orange on every page; bar and column axes start at 0; labels in $B/$M/% with no excess decimals; no 3-D, backgrounds or single-series legends.

---

## 4. Interaction plan

**Slicers**
- **S1 `dim_date[year]`**: single-select dropdown, default 2024, values limited to 2021–2024. 2020 has no prior-year balance, so its Market Change would be meaningless. Synced to Page 2.
- **S2 `dim_client[risk_profile]`**: multi-select dropdown, synced to Page 2. This lets the MD check whether the markets-vs-new-money split holds across risk profiles. Client tier and region are not slicers because V6 and V7 already filter by them when clicked (this avoids over-interactivity).

**Edited interactions** (Format → Edit interactions)

| Source | Target | Setting | Reason |
|---|---|---|---|
| S1 Year slicer | V5 Line chart | **None** | The trend always shows 2020–2024, so 2024 is seen in context. |
| V6 Tier bars | V1–V4, V7 | **Filter** | Clicking a tier (e.g., UHNW) recomputes the cards, the bridge and the region bars for that tier. |
| V6 Tier bars | V5 Line chart | **Filter** | The trend shows that tier's AUM history. |
| V7 Region bars | V1–V4, V6 | **Filter** | Clicking a region recomputes the cards, the bridge and the tier bars for that region. |
| V7 Region bars | V5 Line chart | **Filter** | The trend shows that region's AUM history. |
| V4 Waterfall | all visuals | **None** | Clicking a bridge step (Net Flows / Market Change) is not a meaningful filter. |

**Drill-through path**
- Page 1 **V6** (client tier) or **V7** (region) → right-click a bar → **Drill through → Segment Detail** (Page 2).
- Page 2 drill-through fields: `dim_client[client_tier]` and `dim_advisor[region]`, with **Keep all filters = On**, so the year (S1) and risk profile (S2) carry over.
- Page 2 shows the same bridge KPIs (D1–D3) for that segment, then the advisor scatter (D4) and the advisor detail table (D5). **B1 Back button** returns to Page 1.

**Tooltips**
- **V6 and V7** tooltip fields: `[Ending AUM]`, `[AUM YoY%]`, `[Organic Growth Rate]`, `[Ending Clients]`. Hovering a tier or region bar gives its size, growth rate and organic rate without adding more visuals.
- **D4** tooltip fields: `[AUM YoY%]`, `[Organic Growth Rate]`, `[Ending Clients]` for the hovered advisor.

---

## 5. Prototype comparison and choice

Claude built four prototype charts from `data/growth_extract.csv` (one row per year × client tier × region). The images are in `design/prototypes/`. All four use visuals available in Power BI Desktop.

### Comparing the options in Week 11 terms

| | Option 1 · Waterfall | Option 2 · Clustered bar | Option 3 · 100% stacked bar | Option 4 · Stacked column |
|---|---|---|---|---|
| **What it shows** | Firm 2024 bridge: $10.64B start → +$77.5M net new money → +$2.01B market change → $12.73B end | 2024 net flows vs. market change in dollars, by client tier | Each tier's and region's share of its 2024 growth from new money vs. markets | Net flows + market change for each year, 2021–2024 |
| **Analysis type** | Composition of a change | Comparison across a dimension | Composition (part-to-whole) | Composition over time |
| **Data types** | Ratio measures, no dimension | Ratio measures × ordinal tier | Ratio shares × ordinal tier and nominal region | Ratio measures × interval year |
| **Measures / dimensions** | 4 values in one unit, 0 dimensions | 2 measures (same unit), 1 dimension, few categories | 2 measures as shares, 2 dimensions on one axis | 2 measures, 1 dimension (4 years) |
| **Week 11 fit** | Week 11 names the waterfall for the AUM bridge (start + flows + market = end) | 2 same-unit measures with few categories → bar chart | Week 11 uses 100% stacked for composition over time, not across segments | Composition over time fits, but the main question is about 2024, not the trend |
| **Encoding** | Position and length from a $0 baseline (most accurate) | Length from $0 (most accurate) | Length, but only relative; dollar size is hidden | Length, but the new-money segments are barely visible |
| **Works if the year slicer is changed?** | Yes; a negative step (2022) simply drops down | Yes | No; shares go above 100% when market change is negative | Yes |
| **Answers the question in 10 seconds?** | Yes (markets vs. new money) | Partly (which tiers) | Partly (tiers and regions, but mixed together) | No (it shows the trend) |

### Which Claude design I would pick and why

**Main chart: Claude's Option 1, the waterfall prototype (`design/prototypes/option1_waterfall_firm_2024.png`).** It answers the first half of the managing director's question in one look. AUM started 2024 at $10.64B, net new money added only $77.5M, markets added $2.01B, and AUM ended at $12.73B. So about 96% of the growth came from markets and about 4% from new money. Week 11 names the waterfall for exactly this kind of bridge, it reads from a $0 baseline using position and length, and it still works when the year slicer is set to a year with a negative market change, such as 2022.

**Secondary chart: Claude's Option 2, the clustered bar by client tier prototype (`design/prototypes/option2_clustered_bar_by_tier_2024.png`).** It explains which client segments drove the growth, and whether through markets or new money. UHNW's growth was almost entirely markets ($1.57B market change vs. $8.1M new money). Retail is the exception: about half of its growth came from new money ($44.2M vs. $41.5M). Week 11's chart choice for 2 measures in the same unit across a few categories is a bar chart, and the shared $0 axis lets the reader compare the two sources by length.

**Gap: the two charts I picked do not answer the region part of the question.** Option 1 is the firm total and Option 2 is by client tier only; neither breaks growth down by region. The prototypes only covered regions in Option 3, which I am not building. To answer "which regions drove it," the page still needs the region version of Option 2 (V7: clustered bar of net flows vs. market change by `dim_advisor[region]`), which is in the wireframe but was not prototyped. In the prototype data every region is about 96% markets, so the region chart will mostly show that no region stands out.

### What Claude got wrong

**Balances across years: checked, not a problem.** None of the four prototypes adds `ending_aum` or `ending_aum_ly` across years. Option 4 adds net flows and market change across years, which is allowed because both are flows (see `data/README.md`). 2020 is left out of every year-based chart because it has no prior-year balance.

Mistakes Claude made in the prototype charts:

1. **Option 3 mixes two dimensions on one axis.** Tiers and regions are stacked in one chart, which breaks Week 11's "one question per visual." The same clients are counted once in the tier rows and again in the region rows, so the rows are not comparable categories.
2. **Option 3 rounds UHNW's new-money share to "1%".** The real value is 0.5% ($8.1M of $1.58B), so the label doubles it.
3. **Option 3 puts dark labels on dark blue.** The 3–4% labels are hard to read, which fails the Week 11 color and accessibility guidance on contrast.
4. **Option 4 puts the 2022 total in a misleading place.** "Net −$702.1M" sits above the zero line on top of the orange segment, so at a glance it looks like a positive year.
5. **Option 2 mixes units.** The bar labels say "$1.57B" while the axis says "$1,500M"; Week 11's declutter guidance asks for one readable unit.
6. **Option 2 flattens Retail.** Retail's bars ($41.5M and $44.2M) are tiny next to UHNW's $1.57B on a shared axis, the problem Week 11 shows for tiers on one scale. Retail's finding (half its growth from new money) is the most interesting one and the hardest to see. Data labels are needed in the Power BI build.
7. **Option 1 could use a single accent.** Two colors are allowed, but the steps are already labeled, so the Week 11 preattentive guidance (grey plus one accent) would make market change, the answer, stand out more. In the Power BI build, market change will be the only accent color.

---

## 6. Claude-assisted formatting measure

**What it is:** `Title Bridge` is a measure that writes the insight title of the Page 1 waterfall from the live numbers. It is applied through **Format → General → Title → fx → Field value**, so the title updates whenever the year or risk-profile slicer changes, or when a tier or region bar is clicked. This follows the Week 11 rule that a title should state the insight, not list the fields.

### Claude's draft

I asked Claude for a dynamic title that states how much AUM grew in the selected year and what share came from markets vs. net new money. Claude drafted:

```dax
Title Bridge =
VAR yr  = SELECTEDVALUE ( dim_date[year] )
VAR chg = [Ending AUM] - [Ending AUM LY]
VAR mkt = [Market Change]
VAR nf  = [Net Flows]
RETURN
IF (
    chg >= 0 && mkt >= 0 && nf >= 0,
    yr & " AUM grew " & FORMAT ( chg / 1e9, "$0.00" ) & "B: "
        & FORMAT ( DIVIDE ( mkt, chg ), "0%" ) & " from markets, "
        & FORMAT ( DIVIDE ( nf, chg ), "0%" ) & " from net new money",
    yr & " AUM " & IF ( chg >= 0, "rose ", "fell " )
        & FORMAT ( ABS ( chg ) / 1e6, "$#,0" ) & "M: markets "
        & FORMAT ( mkt / 1e6, "+$#,0;-$#,0" ) & "M, net new money "
        & FORMAT ( nf / 1e6, "+$#,0;-$#,0" ) & "M"
)
```

### My final DAX

The same as the draft. I tested it before applying it rather than changing it:

| Filter | Title produced | Check |
|---|---|---|
| 2024 | 2024 AUM grew $2.08B: 96% from markets, 4% from net new money | Matches Ending AUM − Ending AUM LY = $2,084.6M; Market Change $2,007.1M ÷ $2,084.6M = 96% |
| 2021 | 2021 AUM grew $1.88B: 97% from markets, 3% from net new money | Matches the 2021 bridge ($8,130.2M → $10,010.3M) |
| 2022 | 2022 AUM fell $702M: markets -$778M, net new money +$76M | Down year: switches to dollar amounts |
| 2024, UHNW clicked | 2024 AUM grew $1.58B: 99% from markets, 1% from net new money | Responds to cross-filtering from the tier chart |

### What I changed and why

1. **`Title Bridge`: kept the down-year branch.** A single "X% from markets, Y% from new money" sentence breaks when AUM falls. In 2022, Market Change (−$778M) is larger than the total change (−$702M), which would give "111% from markets, −11% from new money". Claude's draft already switched to dollar amounts when any part is negative, and I kept that branch after confirming the 2022 output above.

2. **`Title Tier` (the tier chart's title): changed from shares to dollars.** Claude's first draft named the tier with the highest *share* of growth from new money:
   ```dax
   VAR topNF    = MAXX ( TOPN ( 1, t, DIVIDE ( [@nf], [@nf] + [@mc] ), DESC ), dim_client[client_tier] )
   VAR topNFPct = MAXX ( TOPN ( 1, t, DIVIDE ( [@nf], [@nf] + [@mc] ), DESC ), DIVIDE ( [@nf], [@nf] + [@mc] ) )
   ...  topNF & " got the most from new money (" & FORMAT ( topNFPct, "0%" ) & " of its growth)"
   ```
   I changed it to rank tiers by **dollars** of net new money:
   ```dax
   VAR topNF    = MAXX ( TOPN ( 1, t, [@nf], DESC ), dim_client[client_tier] )
   VAR topNFAmt = MAXX ( TOPN ( 1, t, [@nf], DESC ), [@nf] )
   ...  topNF & " brought in the most new money (" & FORMAT ( topNFAmt / 1e6, "$#,0.0" ) & "M)"
   ```
   **Why:** the share version divides by each tier's total change. In a down year like 2022 that denominator is negative or close to zero, so the "share" can exceed 100% or flip sign, and the wrong tier gets named. Dollars are always meaningful and match the bar chart's data labels. For 2024 the final title reads *"UHNW had the largest market change ($1,572M); Retail brought in the most new money ($44.2M)"*, which matches the chart's labels.

### All Claude-assisted formatting measures in the report

`Title Bridge` is documented in detail above. The report uses the same approach for every insight title, the Page 2 subtitle and the dynamic alt text. Each measure below is applied through an **fx** button (Title text, Subtitle, Alt text or a text-box value), so it changes how a visual reads, not the data it shows. All were drafted with Claude and checked against the visuals for 2024 before being applied.

| Page | Measure | Applied to | Purpose |
|---|---|---|---|
| 1 | `Title Bridge` | Waterfall: Title (fx) | Insight title: AUM change and the markets vs. new-money split |
| 1 | `Title Tier` | Tier bar chart: Title (fx) | Insight title: tier with the largest market change and the most new money |
| 1 | `Title Region` | Region bar chart: Title (fx) | Insight title: region that added the most AUM, and the markets share |
| 1 | `Alt KPI` | KPI table: Alt text (fx) | Dynamic alt text with the KPI values |
| 1 | `Alt Bridge` | Waterfall: Alt text (fx) | Dynamic alt text with the four waterfall values |
| 1 | `Alt Tier` | Tier bar chart: Alt text (fx) | Dynamic alt text listing each tier's values |
| 1 | `Alt Region` | Region bar chart: Alt text (fx) | Dynamic alt text listing each region's values |
| 1 | `Alt Year Slicer` | Year slicer: Alt text (fx) | Dynamic alt text naming the selected year |
| 2 | `Segment Subtitle` | Subtitle text box: dynamic value | Names the drilled-through segment and year (`SELECTEDVALUE`) |
| 2 | `Title Trend` | AUM trend line: Title (fx) | Insight title: segment AUM at the start and end of the year |
| 2 | `Title Top 10` | Top 10 clients table: Title (fx) | Insight title: share of segment AUM held by the top 10 clients |
| 2 | `Alt Segment KPI` | KPI table: Alt text (fx) | Dynamic alt text with the segment KPI values |
| 2 | `Alt Trend` | AUM trend line: Alt text (fx) | Dynamic alt text with start and end AUM |
| 2 | `Alt Top 10` | Top 10 clients table: Alt text (fx) | Dynamic alt text naming the largest client and the top 10 total |

#### Page 1: insight titles

```dax
Title Tier =
VAR t =
    ADDCOLUMNS ( VALUES ( dim_client[client_tier] ),
        "@nf", [Net Flows], "@mc", [Market Change] )
VAR topMkt    = MAXX ( TOPN ( 1, t, [@mc], DESC ), dim_client[client_tier] )
VAR topMktAmt = MAXX ( TOPN ( 1, t, [@mc], DESC ), [@mc] )
VAR topNF     = MAXX ( TOPN ( 1, t, [@nf], DESC ), dim_client[client_tier] )
VAR topNFAmt  = MAXX ( TOPN ( 1, t, [@nf], DESC ), [@nf] )
RETURN
    topMkt & " had the largest market change (" & FORMAT ( topMktAmt / 1e6, "$#,0;-$#,0" )
        & "M); " & topNF & " brought in the most new money (" & FORMAT ( topNFAmt / 1e6, "$#,0.0" ) & "M)"
```

```dax
Title Region =
VAR t =
    ADDCOLUMNS ( VALUES ( dim_advisor[region] ), "@chg", [Net Flows] + [Market Change] )
VAR topR   = MAXX ( TOPN ( 1, t, [@chg], DESC ), dim_advisor[region] )
VAR topAmt = MAXX ( TOPN ( 1, t, [@chg], DESC ), [@chg] )
RETURN
    topR & " added the most AUM (" & FORMAT ( topAmt / 1e6, "$#,0;-$#,0" ) & "M); across regions, "
        & FORMAT ( DIVIDE ( [Market Change], [Net Flows] + [Market Change] ), "0%" )
        & " of the change came from markets"
```

#### Page 1: dynamic alt text

```dax
Alt KPI =
"KPI table for " & SELECTEDVALUE ( dim_date[year] ) & ": Ending AUM "
    & FORMAT ( [Ending AUM], "$#,0" ) & ", " & FORMAT ( [AUM YoY %], "0.00%" )
    & " vs prior year; Net Flows " & FORMAT ( [Net Flows], "$#,0;-$#,0" )
    & "; Market Change " & FORMAT ( [Market Change], "$#,0;-$#,0" )
    & "; Organic Growth Rate " & FORMAT ( [Organic Growth Rate], "0.00%" ) & "."
```

```dax
Alt Bridge =
"Waterfall chart of " & SELECTEDVALUE ( dim_date[year] ) & " AUM. Beginning AUM "
    & FORMAT ( [Ending AUM LY] / 1e6, "$#,0.0" ) & "M, net flows "
    & FORMAT ( [Net Flows] / 1e6, "+$#,0.0;-$#,0.0" ) & "M, market change "
    & FORMAT ( [Market Change] / 1e6, "+$#,0.0;-$#,0.0" ) & "M, total (ending AUM) "
    & FORMAT ( [Ending AUM] / 1e6, "$#,0.0" ) & "M."
```

```dax
Alt Tier =
"Bar chart of " & SELECTEDVALUE ( dim_date[year] ) & " market change and net flows by client tier: "
    & CONCATENATEX ( VALUES ( dim_client[client_tier] ),
        dim_client[client_tier] & " " & FORMAT ( [Market Change] / 1e6, "$#,0.0;-$#,0.0" )
            & "M and " & FORMAT ( [Net Flows] / 1e6, "$#,0.0;-$#,0.0" ) & "M",
        "; ", [Market Change], DESC ) & "."
```

```dax
Alt Region =
"Bar chart of " & SELECTEDVALUE ( dim_date[year] ) & " market change and net flows by region: "
    & CONCATENATEX ( VALUES ( dim_advisor[region] ),
        dim_advisor[region] & " " & FORMAT ( [Market Change] / 1e6, "$#,0.0;-$#,0.0" )
            & "M and " & FORMAT ( [Net Flows] / 1e6, "$#,0.0;-$#,0.0" ) & "M",
        "; ", [Market Change], DESC ) & "."
```

```dax
Alt Year Slicer =
"Year slicer, set to " & SELECTEDVALUE ( dim_date[year], "multiple years" ) & "."
```

#### Page 2: subtitle and insight titles

```dax
Segment Subtitle =
SELECTEDVALUE ( dim_client[client_tier], "All tiers" ) & " clients · "
    & SELECTEDVALUE ( dim_date[year], "All years" )
```

```dax
Title Trend =
VAR tier = SELECTEDVALUE ( dim_client[client_tier], "All tiers" )
VAR d1 = CALCULATE ( MIN ( fact_portfolio_snapshot[snapshot_date] ) )
VAR d2 = CALCULATE ( MAX ( fact_portfolio_snapshot[snapshot_date] ) )
VAR a1 = CALCULATE ( SUM ( fact_portfolio_snapshot[aum] ), fact_portfolio_snapshot[snapshot_date] = d1 )
VAR a2 = CALCULATE ( SUM ( fact_portfolio_snapshot[aum] ), fact_portfolio_snapshot[snapshot_date] = d2 )
RETURN
    tier & " AUM " & IF ( a2 >= a1, "rose", "fell" ) & " from "
        & FORMAT ( a1 / 1e9, "$0.00" ) & "B in " & FORMAT ( d1, "mmm" ) & " to "
        & FORMAT ( a2 / 1e9, "$0.00" ) & "B in " & FORMAT ( d2, "mmm yyyy" )
```

```dax
Title Top 10 =
VAR segAUM =
    CALCULATE ( [Ending AUM], REMOVEFILTERS ( dim_client[client_id] ), REMOVEFILTERS ( dim_client[is_active] ) )
VAR top10AUM = [Ending AUM]
RETURN
    "Top 10 " & SELECTEDVALUE ( dim_client[client_tier], "" ) & " clients hold "
        & FORMAT ( DIVIDE ( top10AUM, segAUM ), "0.0%" ) & " of the segment's AUM"
```

#### Page 2: dynamic alt text

```dax
Alt Segment KPI =
"KPI table for " & SELECTEDVALUE ( dim_client[client_tier], "all tiers" ) & " clients, "
    & SELECTEDVALUE ( dim_date[year] ) & ": Ending AUM " & FORMAT ( [Ending AUM], "$#,0" )
    & "; Ending Clients " & FORMAT ( [Ending Clients], "#,0" )
    & "; Avg AUM per Client " & FORMAT ( [Avg AUM per Client], "$#,0" )
    & "; Fee Yield " & FORMAT ( [Fee Yield (bps)], "0.0" ) & " bps; AUM-Weighted Alpha "
    & FORMAT ( [AUM-Weighted Alpha], "0.00%" ) & " (" & [Alpha Signal] & ")."
```

```dax
Alt Trend =
VAR tier = SELECTEDVALUE ( dim_client[client_tier], "all tiers" )
VAR d1 = CALCULATE ( MIN ( fact_portfolio_snapshot[snapshot_date] ) )
VAR d2 = CALCULATE ( MAX ( fact_portfolio_snapshot[snapshot_date] ) )
VAR a1 = CALCULATE ( SUM ( fact_portfolio_snapshot[aum] ), fact_portfolio_snapshot[snapshot_date] = d1 )
VAR a2 = CALCULATE ( SUM ( fact_portfolio_snapshot[aum] ), fact_portfolio_snapshot[snapshot_date] = d2 )
RETURN
    "Line chart of monthly " & tier & " AUM in " & SELECTEDVALUE ( dim_date[year] ) & ", from "
        & FORMAT ( a1 / 1e6, "$#,0.0" ) & "M in " & FORMAT ( d1, "mmmm" ) & " to "
        & FORMAT ( a2 / 1e6, "$#,0.0" ) & "M in " & FORMAT ( d2, "mmmm" ) & "."
```

```dax
Alt Top 10 =
VAR segAUM =
    CALCULATE ( [Ending AUM], REMOVEFILTERS ( dim_client[client_id] ), REMOVEFILTERS ( dim_client[is_active] ) )
VAR top10AUM = [Ending AUM]
VAR t = TOPN ( 1, VALUES ( dim_client[client_id] ), [Ending AUM] )
VAR nm = CONCATENATEX ( t, CALCULATE ( SELECTEDVALUE ( dim_client[first_name] ) & " " & SELECTEDVALUE ( dim_client[last_name] ) ), ", " )
VAR amt = MAXX ( t, [Ending AUM] )
RETURN
    "Table of the top 10 " & SELECTEDVALUE ( dim_client[client_tier], "" ) & " clients by ending AUM in "
        & SELECTEDVALUE ( dim_date[year] ) & ", with data bars. Largest: " & nm & " at "
        & FORMAT ( amt, "$#,0" ) & ". Together they hold " & FORMAT ( top10AUM, "$#,0" ) & ", "
        & FORMAT ( DIVIDE ( top10AUM, segAUM ), "0.0%" ) & " of the segment's AUM."
```

---

## 7. Changes from the plan

Sections 1–4 are the plan as written before building in Power BI. The finished report differs in the places below.

| Planned | Built | Why |
|---|---|---|
| KPI cards (3 cards; Organic Growth Rate as a reference label) | One-row KPI table with 5 columns, including Organic Growth Rate | Card (new) wouldn't display in my Power BI. Part B also lists Organic Growth Rate as its own KPI. |
| V5 line chart of AUM 2020–2024 on Page 1 | Dropped | Not required by Part B, and Page 1 was already at 8 objects (past 5 ± 2). |
| No caveat on Page 1 | Market Change caveat text box under the waterfall | Required by Part B. |
| Year slicer 2021–2024, risk-profile slicer | As planned | — |
| Page 2: repeated bridge KPIs, advisor scatter (D4), advisor table (D5) | KPI table (Ending AUM, Ending Clients, Avg AUM per Client, Fee Yield, Alpha + Alpha Signal), monthly AUM trend, top 10 clients table with data bars, dynamic subtitle | Part C specified the Page 2 content. |
| Drill-through on client tier and region | As planned (region kept as the optional field) | — |
| Static insight titles in the wireframes | Dynamic titles and alt text from DAX measures (section 6) | Titles stay correct when the slicers change, and dynamic alt text is needed for full marks. |
| Edited interactions (tier/region → Filter, waterfall → None) | As planned | — |
