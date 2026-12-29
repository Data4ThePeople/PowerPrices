"""State outlines from src/states-10m.json (us-atlas), projected like the usual U.S. map with Alaska and Hawaii at lower left."""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
K = 1070                       # map units; the map is 960 wide
SKIP = {"60", "66", "69", "72", "78"}


def albers(p1, p2, rotate, center, k, tx, ty):
    s1, s2 = math.sin(math.radians(p1)), math.sin(math.radians(p2))
    n = (s1 + s2) / 2
    c = math.cos(math.radians(p1)) ** 2 + 2 * n * s1

    def raw(lon, lat):
        r = math.sqrt(max(0, c - 2 * n * math.sin(math.radians(lat)))) / n
        return r * math.sin(n * math.radians(lon)), -r * math.cos(n * math.radians(lon))
    cx, cy = raw(*center)

    def project(lon, lat):
        x, y = raw((lon + rotate + 180) % 360 - 180, lat)
        return tx + k * (x - cx), ty - k * (y - cy)
    return project


LOWER = albers(29.5, 45.5, 96, (-.6, 38.7), K, 480, 250)
ALASKA = albers(55, 65, 154, (-2, 58.5), .35 * K, 480 - .307 * K, 250 + .201 * K)
HAWAII = albers(8, 18, 157, (-3, 19.9), K, 480 - .205 * K, 250 + .212 * K)


def area(r):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:] + r[:1])) / 2


def thin(r, step):
    out = [r[0]]
    for p in r[1:-1]:
        if abs(p[0] - out[-1][0]) + abs(p[1] - out[-1][1]) >= step:
            out.append(p)
    return out + [r[-1]]


def states(step=.9, smallest=1.5):
    """{name: [rings]} in map units. Arcs are thinned before joining, so neighbors still meet."""
    t = json.load(open(ROOT / "src/states-10m.json"))
    (sx, sy), (dx, dy) = t["transform"]["scale"], t["transform"]["translate"]
    arcs = []
    for a in t["arcs"]:
        x = y = 0
        pts = []
        for u, v in a:
            x += u
            y += v
            pts.append((x * sx + dx, y * sy + dy))
        arcs.append(pts)
    out = {}
    for g in t["objects"]["states"]["geometries"]:
        if g["id"] in SKIP:
            continue
        proj = {"02": ALASKA, "15": HAWAII}.get(g["id"], LOWER)
        rings = []
        for poly in (g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]]):
            for ring in poly:
                pts = []
                for i in ring:
                    a = thin([proj(*p) for p in arcs[~i if i < 0 else i]], step)
                    a = a[::-1] if i < 0 else a
                    pts += a[1:] if pts else a
                rings.append([(round(x, 1), round(y, 1)) for x, y in pts])
        big = max(abs(area(r)) for r in rings)
        out[g["properties"]["name"]] = [r for r in rings if abs(area(r)) >= min(smallest, big)]
    assert len(out) == 51, len(out)
    return out
