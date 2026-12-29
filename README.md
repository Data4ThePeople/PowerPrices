# Power Prices

Two maps of home electricity prices by state after inflation: the change from 1990 to 2024, and the change since 2024, updated by month.

## Links

- Maps: https://data4thepeople.github.io/PowerPrices/
- Post: https://www.data4thepeople.com/p/cheaper-for-generation-then-the-surge/

## Choosing a view by address

| Address ending | What it shows |
|---|---|
| `?map=long` | 1990 to 2024 |
| `?map=recent` | January to the newest month, against the same months of 2024 |
| `?map=recent&end=2026-04` | January to April 2026, against the same months of 2024 |
| `&state=Nevada` | Opens with a state selected |

## What's here

- `dist/index.html`: both maps in one self-contained page. GitHub Pages serves this folder.
- `src/`: the page's template and style sheet, and the state outlines (from the us-atlas project, built from Census Bureau files).
- `data/annual.csv`, `data/monthly.csv`: residential prices by state, in cents per kilowatt-hour, before the inflation adjustment.
- `data/cpi.csv`: the Consumer Price Index. A period with only a year is the annual average.
- `scripts/update.py`: gets the newest data and rebuilds the page.
- `scripts/fetch_data.py`: downloads the data. It lists prices that EIA changed and months that look unusual.
- `scripts/method.py`: the calculation.
- `scripts/build_chart.py`: builds the page. It stops if a number in the post no longer matches the data.
- `scripts/pictures.py`: draws the post's cover and share picture.
- `DATASETS.md`: what each dataset is and its known limits.

## Data sources

| Source | Used for |
|---|---|
| U.S. Energy Information Administration (EIA) | Residential electricity prices by state |
| Bureau of Labor Statistics (BLS), CPI-U | Inflation adjustment |

## How to rebuild

```sh
export EIA_API_KEY=your-free-key
export BLS_API_KEY=your-free-key
python3 scripts/update.py
```

Run it once a month, after EIA publishes a new month. `pictures.py` also needs matplotlib, Pillow and the Data 4 The People chart theme, which is not in this repo.

## Method notes

- A price is what homes paid divided by the electricity they used. It is an average, not a rate on any one bill.
- The recent map always compares the same months of the year, because electricity prices change with the seasons. Each month counts the same. The shortest window is four months.
- Recent monthly prices are preliminary, and EIA revises them.
