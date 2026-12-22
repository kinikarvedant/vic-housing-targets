"""Turn the ABS council boundaries into SVG paths for the site's map. Only needed when the ABS changes the boundaries.

    python make_map.py        writes demo/map.json
"""
import csv
import json
import math
from pathlib import Path
from urllib.parse import urlencode

from fetch import get

ROOT = Path(__file__).parent
LAYER = "https://geo.abs.gov.au/arcgis/rest/services/ASGS2025/LGA/MapServer/1/query"  # layer 1 is the ABS's own simplified version
WEST, NORTH, SCALE = 140.9, -33.9, 100  # top left of Victoria, and map units per degree of latitude
SQUASH = math.cos(math.radians(36.6))  # a degree of longitude is shorter than a degree of latitude this far south


def xy(point):
    return round((point[0] - WEST) * SQUASH * SCALE, 1), round((NORTH - point[1]) * SCALE, 1)


def path(geometry):
    shapes = geometry["coordinates"] if geometry["type"] == "MultiPolygon" else [geometry["coordinates"]]
    out = []
    for ring in (r for s in shapes for r in s):
        points = [p for p, before in zip(map(xy, ring), [None, *map(xy, ring)]) if p != before]
        if len(points) > 3:  # smaller than that is a speck at this scale
            out.append("M" + "L".join(f"{x:g} {y:g}" for x, y in points[:-1]) + "Z")
    return "".join(out), [p for r in (r for s in shapes for r in s) for p in map(xy, r)]


def main():
    query = {"where": "STATE_CODE_2021='2'", "outFields": "LGA_CODE_2025", "outSR": 4326, "maxAllowableOffset": 0.002, "geometryPrecision": 4, "f": "geojson"}
    features = json.loads(get(f"{LAYER}?{urlencode(query)}"))["features"]
    with open(ROOT / "data/targets.csv", encoding="utf-8") as f:
        councils = {r["code"]: r["area"] for r in csv.DictReader(f)}
    shapes = {x["properties"]["LGA_CODE_2025"]: path(x["geometry"]) for x in features if x["geometry"]}
    assert councils.keys() <= shapes.keys(), councils.keys() - shapes.keys()

    def box(codes, pad):
        pts = [p for c in codes for p in shapes[c][1]]
        x0, y0, x1, y1 = min(p[0] for p in pts) - pad, min(p[1] for p in pts) - pad, max(p[0] for p in pts) + pad, max(p[1] for p in pts) + pad
        return f"{x0:g} {y0:g} {x1 - x0:g} {y1 - y0:g}"

    metro = [c for c, a in councils.items() if a.endswith("Melbourne") or a == "Growth Municipalities"]
    out = {"victoria": box(councils, 4), "melbourne": box([c for c in metro if c != "24850"], 2),  # Mitchell reaches far north
           "paths": {c: shapes[c][0] for c in sorted(councils)}}
    (ROOT / "demo/map.json").write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8", newline="\n")
    print(f"map: {len(out['paths'])} councils")


if __name__ == "__main__":
    main()
