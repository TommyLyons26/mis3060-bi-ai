# data/

## growth_extract.csv

Built by `scripts/00_make_extract.py` from the Wildcat Capital Clean CSVs (the same source files as Assignment 6), not from Power BI.

**Grain:** one row per year × client tier × region (5 years × 3 tiers × 5 regions = 75 rows). Each client's AUM and flows are assigned to the region of the client's advisor (`dim_advisor[region]`), through the same `advisor_id` relationship as the Power BI model.

| Column | Type | Meaning |
|---|---|---|
| `year` | Dimension | Calendar year (2020–2024) |
| `client_tier` | Dimension | Retail, HNW or UHNW (`dim_client[client_tier]`) |
| `region` | Dimension | Region of the client's advisor (`dim_advisor[region]`) |
| `ending_aum` | **Balance** | AUM on the December month-end snapshot of that year. A point-in-time snapshot: it can be added across tiers and regions for the same year, but **never across years**. |
| `ending_aum_ly` | **Balance** | The same balance one year earlier (December of the prior year). Blank for 2020, the first year in the data. Never add across years. |
| `net_flows` | **Flow** | Deposits minus withdrawals, summed over the calendar year (same definition as the `Net Flows` measure). Can be added across tiers, regions and years. |
| `market_change` | **Flow** | `ending_aum − ending_aum_ly − net_flows`: the part of the year's AUM change not explained by net new money (investment performance, plus fees and other cash effects). Can be added across tiers, regions and years. Blank for 2020. |
