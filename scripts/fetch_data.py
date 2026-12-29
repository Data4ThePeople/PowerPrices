"""Download the prices and the inflation index and write data/annual.csv, data/monthly.csv and data/cpi.csv.

  EIA   residential electricity prices by state. 1990 to 2000 from the historical state file; from 2001 on from the Open Data API
  BLS   CPI-U, all items, U.S. city average, not seasonally adjusted (CUUR0000SA0)

Prints every monthly price EIA has changed by 1% or more since the last run, and any month that stands far away from the months
around it. Standard library only. Needs free keys in EIA_API_KEY (https://www.eia.gov/opendata/) and BLS_API_KEY
(https://data.bls.gov/registrationEngine/).

    python3 scripts/fetch_data.py
"""
import csv
import datetime
import io
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

sys.path.insert(0, os.path.expanduser("~/.claude/d4tp-process"))
try:
    from d4tp_env import load_env
    load_env()
except ImportError:
    pass

ROOT = Path(__file__).resolve().parents[1]
HISTORY = "https://www.eia.gov/electricity/data/state/avgprice_annual.xlsx"
API = "https://api.eia.gov/v2/electricity/retail-sales/data/"
BASE = 2024                     # the first year of the recent comparison
LAST_ANNUAL = 2024              # the last year of the long comparison


def key(name):
    if not os.environ.get(name):
        raise SystemExit(f"{name} is not set. See the top of this file.")
    return os.environ[name]


def read(url, data=None, headers=None):
    try:                        # errors name the host only, so a key never reaches the screen
        return urllib.request.urlopen(urllib.request.Request(url, data=data, headers=headers or {}), timeout=90).read()
    except (urllib.error.URLError, OSError) as e:
        raise SystemExit(f"{urllib.parse.urlsplit(url).netloc}: {getattr(e, 'code', '') or getattr(e, 'reason', e)}") from None


def history():
    """{(year, state): price} for residential customers of all providers together, from EIA's Excel file."""
    z = zipfile.ZipFile(io.BytesIO(read(HISTORY)))
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    words = ["".join(t.text or "" for t in si.iter(ns + "t")) for si in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    out = {}
    for row in ET.fromstring(z.read("xl/worksheets/sheet1.xml")).iter(ns + "row"):
        r = {}
        for c in row:
            v = c.find(ns + "v")
            if v is not None:
                r[re.sub(r"\d", "", c.get("r"))] = words[int(v.text)] if c.get("t") == "s" else v.text
        if r.get("A", "").isdigit() and r.get("C") == "Total Electric Industry":
            out[int(r["A"]), r["B"]] = float(r["D"])
    assert len({k[1] for k in out}) == 52 and out[1990, "HI"] == 10.26, "EIA's historical file has changed"
    return out


def api(frequency, start):
    """{(period, state): price or None}. None is a value EIA left out, never zero."""
    rows = []
    while True:
        q = urllib.parse.urlencode({"api_key": key("EIA_API_KEY"), "frequency": frequency, "data[]": "price", "facets[sectorid][]": "RES",
                                    "start": start, "sort[0][column]": "period", "sort[0][direction]": "asc", "sort[1][column]": "stateid",
                                    "sort[1][direction]": "asc", "offset": len(rows), "length": 5000})
        r = json.loads(read(API + "?" + q))["response"]
        rows += r["data"]
        if not r["data"] or len(rows) >= int(r["total"]):
            break
    names.update({r["stateid"]: r["stateDescription"] for r in rows if len(r["stateid"]) == 2})
    return {(r["period"], r["stateid"]): float(r["price"]) if r["price"] not in (None, "") else None for r in rows if len(r["stateid"]) == 2}


def cpi():
    out, last = {}, datetime.date.today().year
    for first in range(1990, last + 1, 20):
        body = {"seriesid": ["CUUR0000SA0"], "startyear": str(first), "endyear": str(min(last, first + 19)), "annualaverage": True, "registrationkey": key("BLS_API_KEY")}
        j = json.loads(read("https://api.bls.gov/publicAPI/v2/timeseries/data/", json.dumps(body).encode(), {"Content-Type": "application/json"}))
        assert j["status"] == "REQUEST_SUCCEEDED", j["message"]
        for r in j["Results"]["series"][0]["data"]:
            if r["value"] not in ("-", ""):           # October 2025 was never collected
                out[r["year"] if r["period"] == "M13" else f"{r['year']}-{r['period'][1:]}"] = r["value"]
    return out


def write(name, header, rows):
    (ROOT / "data").mkdir(exist_ok=True)
    with open(ROOT / "data" / name, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
    print(f"wrote data/{name}: {len(rows):,} rows")


def report(old, new):
    for k in sorted(new):
        if old.get(k) and new[k] and abs(new[k] / old[k] - 1) >= .01:
            print(f"  EIA changed {names[k[1]]}, {k[0]}: {old[k]} to {new[k]} cents")
    months = sorted({k[0] for k in new})
    for s in sorted(names):
        for a, b, c in zip(months, months[1:], months[2:]):
            if a[:4] == b[:4] == c[:4] and all(new[m, s] for m in (a, b, c)):
                x, y, z = (new[m, s] for m in (a, b, c))
                if (y - x) * (y - z) > 0 and min(abs(y / x - 1), abs(y / z - 1)) > .15:
                    print(f"  Look at {names[s]}, {b}: {y} cents, between {x} and {z}")


names = {}
if __name__ == "__main__":
    monthly = {k: v for k, v in api("monthly", f"{BASE}-01").items() if int(k[0][:4]) == BASE or int(k[0][:4]) >= BASE + 2}
    past = {k: v for k, v in history().items() if k[0] <= 2000}
    annual = {(str(y), s): v for (y, s), v in past.items()} | {k: v for k, v in api("annual", "2001").items() if int(k[0]) <= LAST_ANNUAL}
    index = cpi()
    f = ROOT / "data/monthly.csv"
    old = {(r["month"], r["abbr"]): float(r["cents_per_kwh"] or 0) for r in csv.DictReader(open(f))} if f.exists() else {}
    report(old, monthly)
    show = lambda v: "" if v is None else f"{v:g}"      # noqa: E731
    write("annual.csv", ["year", "abbr", "state", "cents_per_kwh"], [[y, s, names[s], show(v)] for (y, s), v in sorted(annual.items())])
    write("monthly.csv", ["month", "abbr", "state", "cents_per_kwh"], [[m, s, names[s], show(v)] for (m, s), v in sorted(monthly.items())])
    write("cpi.csv", ["period", "cpi_u"], sorted(index.items()))
