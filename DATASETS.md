# Datasets

## Residential electricity prices by state (EIA)

Cents per kilowatt-hour, residential customers, 50 states, DC and the U.S. total.

- `data/annual.csv`, 1990 to 2024. 1990 to 2000 come from EIA's historical state file (`https://www.eia.gov/electricity/data/state/avgprice_annual.xlsx`, rows marked "Total Electric Industry"). 2001 to 2024 come from the EIA Open Data API v2 (`electricity/retail-sales`, sector RES, annual).
- `data/monthly.csv`, all months of 2024, and 2026 on. From the same API, monthly.

All years count every type of electricity provider together. In states where homes can buy power from one company and have it delivered by another, prices from full-service utilities alone are different: in 2020 they were 1.27 cents lower in Massachusetts and 0.84 cents lower in DC. Checked December 29, 2026: the API and the historical file give the same price for every state and year from 2001 to 2020 where the API has a price.

A price EIA leaves out is blank in the file, never zero. The API has no 2016 price for Alaska. The charts skip that year, and no map uses it. Every monthly price in the file is published. The page offers an end month only when every state has a price for every month in the window.

EIA revises recent months. Its price for Maryland in March 2026 was 35.85 cents in July 2026 and 22.20 cents in December 2026. That took Maryland's increase for January to April from 31.4% to 13.3%.

## Consumer Price Index (BLS)

`data/cpi.csv`, series CUUR0000SA0: CPI-U, all items, U.S. city average, not seasonally adjusted. BLS published no figure for October 2025. No window uses 2025.

## Calculation

- 1990 to 2024: the 1990 price times the 2024 annual average CPI, divided by the 1990 annual average CPI, compared with the 2024 price.
- Since 2024: each month's price is put in dollars of the end month. The simple average of January to the end month is compared with the simple average of the same months of 2024.
