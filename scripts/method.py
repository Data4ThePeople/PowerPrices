"""The calculation. Prices are nominal cents per kilowatt-hour in data/; everything here is after inflation (CPI-U)."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = "2024"                   # the recent map compares with the same months of this year
FEWEST = 4                      # and never with fewer than this many months


def load():
    """annual {(year, abbr): price}, monthly {(month, abbr): price}, cpi {period: index}, names {abbr: name}. A blank price is None."""
    rows = lambda n: list(csv.DictReader(open(ROOT / "data" / n)))      # noqa: E731
    val = lambda r: float(r["cents_per_kwh"]) if r["cents_per_kwh"] else None      # noqa: E731
    a, m = rows("annual.csv"), rows("monthly.csv")
    return ({(r["year"], r["abbr"]): val(r) for r in a}, {(r["month"], r["abbr"]): val(r) for r in m},
            {r["period"]: float(r["cpi_u"]) for r in rows("cpi.csv")}, {r["abbr"]: r["state"] for r in m})


def ends(monthly, cpi):
    """The end months readers can pick: at least FEWEST months into a year, with a price for every state and a CPI for every month."""
    out = []
    for e in sorted({k[0] for k in monthly if k[0][:4] != BASE}):
        months = [m for y in (BASE, e[:4]) for m in window(y, e)]
        if int(e[5:]) >= FEWEST and all(m in cpi for m in months) and all(monthly.get((m, s)) for m in months for s in {k[1] for k in monthly}):
            out.append(e)
    return out


def window(year, end):
    return [f"{year}-{m:02d}" for m in range(1, int(end[5:]) + 1)]


def recent(monthly, cpi, s, end):
    """(price then, price now, percent change): January to the end month against the same months of 2024, in end-month dollars."""
    a, b = (sum(monthly[m, s] * cpi[end] / cpi[m] for m in window(y, end)) / int(end[5:]) for y in (BASE, end[:4]))
    return a, b, 100 * (b / a - 1)


def long(annual, cpi, s, first="1990", last="2024"):
    a, b = annual[first, s] * cpi[last] / cpi[first], annual[last, s]
    return a, b, 100 * (b / a - 1)
