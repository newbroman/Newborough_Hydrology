#!/usr/bin/env python3
"""make_lake_outlet.py - the drainage line from Llyn Rhos-Ddu towards the Afon Braint, for Paper M's site map (Martin, 2026-12-30: "I think
the lake should also be coloured ... as well as the drainage to the Braint").

Cut from data/geo/streams.kml (the channel network GRASS traced on the LiDAR terrain model), not digitised: the route along that
network from the lake's north-eastern end towards the eastern edge of the terrain model, ending where it
meets the ground below mean high water springs that joins the Strait: from there on it is the tidal Afon Braint. Written to data/geo/lake_outlet.geojson.

Usage:  python3 tools/make_lake_outlet.py [--check]      (--check: exit 1 if the committed file differs from a rebuild)
"""
__version__ = "1.0.0"  # 2026-12-30: new
import argparse
import json
import sys
import warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
OUT = ROOT / "data/geo/lake_outlet.geojson"
END_EN = (243990.0, 363680.0)      # where the channel leaves the terrain model's eastern edge
SNAP_M = 4.0                       # network vertices this close are one node (the raster cell is 2 m)


def build() -> dict:
    import geopandas as gpd
    import heapq
    from shapely.geometry import LineString, Point
    from utils.map_utils import _safe_read_kml
    from utils.paths import DATA_KML_FEATURES, DATA_KML_STREAMS
    warnings.filterwarnings("ignore", message="More than one layer")
    s = gpd.read_file(DATA_KML_STREAMS).to_crs(27700).explode(index_parts=False)
    k = _safe_read_kml(DATA_KML_FEATURES).set_crs(4326, allow_override=True).to_crs(27700)
    lake = k[k["Name"].fillna("").str.contains("Rhos")].geometry.iloc[0]
    key = lambda p: (round(p[0] / SNAP_M), round(p[1] / SNAP_M))
    adj, pos = {}, {}
    for g in s.geometry:
        if g.geom_type != "LineString":
            continue
        c = [p[:2] for p in g.coords]
        for a, b in zip(c, c[1:]):
            ka, kb = key(a), key(b); pos.setdefault(ka, a); pos.setdefault(kb, b)
            d = ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5
            adj.setdefault(ka, {})[kb] = d; adj.setdefault(kb, {})[ka] = d
    near = lambda n: [(n[0] + i, n[1] + j) for i in (-1, 0, 1) for j in (-1, 0, 1) if (i or j)]
    end = min(pos, key=lambda n: (pos[n][0] - END_EN[0]) ** 2 + (pos[n][1] - END_EN[1]) ** 2)
    dist, prev, q = {end: 0.0}, {}, [(0.0, end)]
    hit = None
    while q:
        d, n = heapq.heappop(q)
        if d > dist[n]:
            continue
        if lake.buffer(2).contains(Point(pos[n])):
            hit = n; break
        for m, w in list(adj.get(n, {}).items()) + [(m, SNAP_M) for m in near(n) if m in pos]:
            if d + w < dist.get(m, 1e18):
                dist[m], prev[m] = d + w, n; heapq.heappush(q, (d + w, m))
    if hit is None:
        raise SystemExit("no route from the lake to the eastern edge")
    path = [hit]
    while path[-1] != end:
        path.append(prev[path[-1]])
    import numpy as np
    import pandas as pd
    import rasterio
    from scipy import ndimage
    from utils.paths import DATA_DEM
    mhws = float(pd.read_csv(ROOT / "data/geo/tidal_levels_caernarfon_bar.csv").set_index("level")["od_m"]["MHWS"])
    with rasterio.open(DATA_DEM) as r:
        z = r.read(1).astype(float); z[z == r.nodata] = np.nan
        lab, _ = ndimage.label(ndimage.binary_opening(np.nan_to_num(z, nan=-9.0) <= mhws, iterations=2))
        tidal = lab == lab[r.index(*END_EN)]               # the tidal ground joined to the Braint at the eastern edge
        hit_ = [bool(tidal[r.index(*pos[n])]) for n in path]
    stop = next((i for i, v in enumerate(hit_) if v), len(path) - 1)
    line = LineString([pos[n] for n in path[:stop + 1]]).simplify(2.0)
    return dict(type="FeatureCollection", crs=dict(type="name", properties=dict(name="urn:ogc:def:crs:EPSG::27700")),
                features=[dict(type="Feature", properties=dict(name="Llyn Rhos-Ddu outlet channel, towards the Afon Braint", source="data/geo/streams.kml"),
                               geometry=dict(type="LineString", coordinates=[[round(x, 1), round(y, 1)] for x, y in line.coords]))])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0]); ap.add_argument("--check", action="store_true")
    a = ap.parse_args(); new = json.dumps(build(), indent=1) + "\n"
    if a.check:
        ok = OUT.exists() and OUT.read_text(encoding="utf-8") == new
        print(f"make_lake_outlet: {'current' if ok else 'STALE - run tools/make_lake_outlet.py'}"); return 0 if ok else 1
    OUT.write_text(new, encoding="utf-8"); print(f"wrote {OUT.relative_to(ROOT)}"); return 0


if __name__ == "__main__":
    raise SystemExit(main())
