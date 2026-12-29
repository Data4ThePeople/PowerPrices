"""Build dist/index.html from data/. Standard library only. The build stops if the data no longer match a number in the post.

    python3 scripts/build_chart.py [--force]        --force builds anyway, after you have read what changed
"""
import json
import sys
from method import ROOT, ends, load, long, recent
from shapes import states

POST = "2026-04"                # the post's words describe January to April 2026


def path(rings):
    return "".join("M" + "L".join(f"{x:g} {y:g}" for x, y in r) + "Z" for r in rings)


def check(annual, monthly, cpi, places):
    """Every number and rank the post gives for a state."""
    r = {s: recent(monthly, cpi, s, POST)[2] for s in places}
    g = {s: long(annual, cpi, s)[2] for s in places}
    up = sum(v > 0 for v in r.values())
    tests = {"DC up 33%, the largest increase": max(r, key=r.get) == "DC" and round(r["DC"]) == 33, "New Jersey up 23%": round(r["NJ"]) == 23,
             "Nevada the largest decline": min(r, key=r.get) == "NV", "Maryland up 13%": round(r["MD"]) == 13, "Hawaii up 74% since 1990": round(g["HI"]) == 74,
             "up across most of the country": up >= 34, "down in most states since 1990": sum(v < 0 for v in g.values()) >= 34}
    wrong = [k for k, ok in tests.items() if not ok]
    if wrong:
        print("The post says, but the data no longer show: " + "; ".join(wrong))
        if "--force" not in sys.argv:
            raise SystemExit("Nothing was built. Fix the words, or run again with --force.")


def main():
    annual, monthly, cpi, names = load()
    places = sorted((s for s in names if s != "US"), key=names.get)
    assert len(places) == 51
    check(annual, monthly, cpi, places)
    last = ends(monthly, cpi)[-1]
    years = [str(y) for y in range(1990, 2025)]
    months = sorted({k[0] for k in monthly if k[0] <= last})
    shapes = states()
    data = {"years": years, "ycpi": [cpi[y] for y in years], "months": months, "mcpi": [cpi[m] for m in months], "ends": ends(monthly, cpi),
            "s": [{"n": names[s], "d": path(shapes[names[s]]) if s != "US" else "", "p": [annual.get((y, s)) for y in years], "m": [monthly[m, s] for m in months]}
                  for s in places + ["US"]]}
    html = (ROOT / "src/template.html").read_text()
    for k, v in {"/*__D4CSS__*/": (ROOT / "src/d4tp_chart.css").read_text(), "__DATA__": json.dumps(data, separators=(",", ":"))}.items():
        assert html.count(k) == 1, (k, html.count(k))
        html = html.replace(k, v)
    out = ROOT / "dist/index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(html)
    print(f"wrote dist/index.html: {out.stat().st_size:,} bytes, data through {last}")


if __name__ == "__main__":
    main()
