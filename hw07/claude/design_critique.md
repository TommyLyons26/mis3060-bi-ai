# Design critique with Claude

## How the critique was run

I gave Claude Desktop a screenshot of each page (Page 1 Growth Drivers with 2024 selected; Page 2 Segment Detail after drilling through on UHNW), the audience and the question, and asked for a critique against the Week 11 checklist and the top three changes:

> These are the two pages of my Power BI report for Wildcat Capital's managing director, who needs to see whether 2024 AUM growth came from markets or new money, and which client segments and regions drove it. Page 2 is a drill-through for one client tier. Critique both pages against this checklist: chart choice · preattentive focus · clutter · axes · color and accessibility · layout · titles. List your suggestions, then the top 3 changes in priority order.

**Claude's top three changes:**
1. Make net new money visible and comparable: show organic growth % and market return % by segment and region (normalized by beginning AUM), and give net flows one accent color throughout.
2. Turn the KPI tables into cards and format the numbers: round to $B/$M, add Beginning AUM and a prior-year comparison.
3. Make the drill-through answer the same question for the segment: add a segment waterfall, replace the top-balance table with top contributors to growth, fix the hidden 10th row, and add a drill-through cue on Page 1.

## Suggestions and my decisions

| # | Claude's suggestion | Checklist item | Decision | Reason |
|---|---|---|---|---|
| 1 | Round the KPI values instead of showing full precision with cents ($12,729,572,078.86 → $12.73B, $77.5M) | Clutter | **Adapt** | I removed the cents (Currency, 0 decimals) but kept full dollars instead of $B/$M, and kept percentages at two decimals. Organic Growth Rate is small (0.73%), so one decimal (0.7%) would lose precision on the number the MD cares most about. I updated the dynamic alt text measure (`Alt KPI`) so its numbers still match the table. |
| 2 | The bold italic caveat is the loudest text on Page 1; make it smaller and muted grey | Preattentive focus | **Adapt** | I took the caveat off bold. Bold made it the heaviest text on the page, pulling the eye away from the charts and the waterfall's insight title. Without bold it reads as a supporting note rather than the headline, while staying visible and readable at its current size, since Part B requires the Market Change caveat on the page. |
| 3 | Drop the value axes and gridlines; keep the data labels | Clutter | **Adapt** | I removed the y-axis scale from the waterfall, because every bar already has a data label, so the $0M–$14,000M scale repeated information. I kept the x-axis values and the light gridlines on the tier and region bar charts: the "$0M" at the start of the axis shows the reader that the bars start at zero (Week 11: honest axes), and the scale helps compare UHNW's long bar with the short ones. Week 11's declutter rule targets heavy gridlines; these are faint grey and guide the eye without adding noise. |
| 4 | The top 10 table shows only 9 of the 10 rows promised in its title, with a scrollbar | Layout | **Accept** | True: the 10th client was hidden below a scrollbar, so the table did not match its own title. I made the table bigger so all 10 clients and the Total row are visible without scrolling. |
| 5 | Nothing on Page 1 tells the MD that drill-through exists | Layout | **Reject** | Page 1 has no free space for another text box without crowding the charts, and it already has 8 objects (title, two slicers, KPI table, waterfall, caveat and two bar charts), already past the top of Week 11's 5 ± 2 guideline. The cue also already exists: hovering over a tier or region bar shows Power BI's tooltip with a "Drill through ›" option at the bottom, so the MD sees the path to Segment Detail without an extra element. |
| 6 | The Page 2 back button is an icon with no text | Color and accessibility | **Adapt** | I replaced the icon with the text "Back to Growth Drivers". The arrow alone did not say where it leads, while the text states the destination directly, so the icon was no longer needed and removing it keeps the button simple. The button has alt text for screen readers. |
| 7 | Start the waterfall axis near $10B so the $77.5M net-flows step is visible | Axes / chart choice | **Reject** | Week 11: bars and columns start at zero because length encodes value. A $10B baseline would make $2.0B of growth look several times larger. The tiny net-flows step is the finding (4% of growth), and the title and data label already state it. |
| 8 | Normalize the segment and region bars to organic growth % and market return % of beginning AUM | Chart choice | **Adapt** | Fair point: dollars mostly reflect segment size. But Part B asks for the split of growth into net flows vs. market change, which I reconciled in dollars. I kept the dollar bars and use the tooltips, which already show Organic Growth Rate, for the relative view (Retail 9.87% vs. UHNW 0.10%). |
| 9 | Use cards instead of a table for the KPIs | Chart choice | **Reject** | Card (new) would not display in my Power BI. The one-row table shows the same measures, with AUM YoY % next to Ending AUM as its comparison, and its formatting issues are fixed by #1. |
| 10 | Remove the data bars from the top 10 table, because they are nearly the same length | Preattentive focus | **Reject** | Part C requires conditional formatting on the top 10 table. The near-equal bars are honest: they start at zero, and the top 10 UHNW clients really are similar in size ($74M–$82M). |
| 11 | Rank the top 10 by AUM change or net flows instead of balance | Chart choice | **Reject** | Part C specifies the top 10 clients **by Ending AUM**. |
| 12 | Add a segment waterfall or stacked monthly columns to Page 2 | Chart choice | **Reject** | Page 2's content is set by Part C, and Page 1's waterfall already shows the split for any clicked tier through the edited interaction. Another visual would also push Page 2 past 5 ± 2 objects. |
| 13 | Use horizontal month labels (Jan…Dec) instead of diagonal full names | Axes | **Accept** | The diagonal full month names were hard to read. I added a short month column (`Month Short = LEFT ( dim_date[month_name], 3 )`), sorted it by `dim_date[month]` so the months stay in calendar order, and used it on the trend chart's x-axis. The labels now read Jan to Dec horizontally. |
| 14 | "Alpha Signal: In line" doesn't say what it is in line with | Titles | **Adapt** | Rather than naming the threshold or dropping the metric, I renamed the column header to "Alpha vs benchmark", so "In line" now clearly means in line with the clients' benchmarks. The ±2% threshold behind the label is defined in the Alpha Signal measure. |
| 15 | Use $B for amounts over a billion in the waterfall labels | Clutter | **Reject** | One unit ($M) across the waterfall and bar labels keeps the steps directly comparable (Week 11: one readable unit). Mixing $B and $M in one chart makes the small steps harder to compare. |

## A claim Claude made about my page that was wrong

**Claude's claim:** "No KPI has any comparison, such as prior year, target or firm average."

**What is actually true:** the Page 1 KPI table shows **AUM YoY %** (19.58% for 2024) directly next to **Ending AUM** as its prior-year comparison, which is the comparison Part B requires. Claude read the KPI strip as five unrelated numbers and missed that the second column is the comparison for the first.

**How I know:** the column is visible in the screenshot I gave Claude, and its value matches my reconciliation (`AUM YoY %, Year=2024 = 0.195829…` in `reports/kpi_reconciliation.csv`).

Two other claims were also wrong:
- **"Beginning AUM … isn't shown at all."** It is the first bar of the waterfall ($10,645.0M).
- **"Check that the titles are dynamic … a hard-coded '2024… $2.08B… 96%' will be wrong the moment someone changes a filter."** Every chart title on both pages is a DAX measure applied through fx (`Title Bridge`, `Title Tier`, `Title Region`, `Title Trend`, `Title Top 10`) and updates with the slicers. A screenshot cannot show this, so Claude guessed.

## Before and after

### Page 1: suggestions #1, #2 and #3

- **#1:** the KPI currency values lost their cents ($12,729,572,078.86 → $12,729,572,079; $77,513,055.26 → $77,513,055).
- **#2:** the Market Change caveat is no longer bold.
- **#3:** the waterfall's y-axis scale is removed; the data labels carry the values.

#### Before
![Before: Page 1](before_page1.png)

#### After
![After: Page 1](after_page1.png)

### Page 2: suggestions #4 and #13 (both accepted)

Both accepted changes are on Page 2 (Segment Detail, drilled through on UHNW for 2024):
- **#4:** before, the top 10 table showed only 9 clients with a scrollbar, so it did not match its title. After, the table is bigger and shows all 10 clients and the Total row.
- **#13:** before, the trend chart's x-axis used diagonal full month names. After, it uses the `Month Short` column (Jan to Dec), shown horizontally.

#### Before
![Before: Page 2 with 9 visible rows and diagonal month labels](before.png)

#### After
![After: Page 2 with all 10 rows and horizontal short month labels](after.png)
