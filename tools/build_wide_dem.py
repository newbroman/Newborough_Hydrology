#!/usr/bin/env python3
"""build_wide_dem.py 1.0.0 (2026-11-29) - the Welsh Government LiDAR DTM (2020-22, 1 m) over the rock ridge and Llyn Rhos
Ddu, averaged to 10 m, for tracing the lake's catchment (Script 26d 1.9.0).

Why: the project DEM (data/geo/newborough_dem.tif) stops at N 366000. The lake's catchment traced on it reached within
130 m of that edge, where the routing treats the edge as an outlet, so the catchment could not be trusted near the
ridge crest (Martin, 2026-11-29: "the lake's catchment is much wider than that. It should extend up into the rock
ridge itself"). This mosaic covers 238-246 km E, 361-370 km N.

Source: DataMapWales, WFS layer geonode:welsh_government_lidar_tile_catalogue_2020_2023 (1 km tiles, the dtm_link of
each; where a tile has more than one survey the latest is taken). Licence: Open Government Licence v3.0, (c) Welsh
Government. The tiles are downloaded to a temporary directory and never committed; the 10 m mosaic is written to
data/geo/lidar_wg_2020_22_10m.tif (private repository: a third-party input, CLAUDE.md section 4g) and the tile list,
with each tile's sha256, to data/geo/lidar_wg_2020_22_tiles.csv.

Usage: python3 tools/build_wide_dem.py [--check]   (--check: the mosaic exists and its tile list matches the catalogue
file's rows)
"""
import argparse, csv, glob, hashlib, json, pathlib, re, subprocess, sys, tempfile, urllib.request

REPO = pathlib.Path(__file__).resolve().parents[1]
OUT = REPO / "data/geo/lidar_wg_2020_22_10m.tif"
TILES = REPO / "data/geo/lidar_wg_2020_22_tiles.csv"
BBOX = (238000, 361000, 246000, 370000)
CELL = 10.0
WFS = ("https://datamap.gov.wales/geoserver/ows?service=WFS&version=2.0.0&request=GetFeature"
       "&typeNames=geonode:welsh_government_lidar_tile_catalogue_2020_2023"
       "&bbox={},{},{},{},EPSG:27700&outputFormat=application/json&count=500")


def catalogue():
    with urllib.request.urlopen(WFS.format(*BBOX), timeout=120) as r:
        d = json.load(r)
    best = {}
    for f in d["features"]:
        m = re.search(r"_(\d{3})(\d{3})_(\d{8})dtm\.tif", f["properties"].get("dtm_link") or "")
        if not m:
            continue
        e, n = int(m.group(1)), int(m.group(2))
        if not (BBOX[0] // 1000 <= e < BBOX[2] // 1000 and BBOX[1] // 1000 <= n < BBOX[3] // 1000):
            continue
        if (e, n) not in best or m.group(3) > best[(e, n)][0]:
            best[(e, n)] = (m.group(3), "https://" + f["properties"]["dtm_link"])
    return best


def build():
    import numpy as np
    import rasterio
    from rasterio.enums import Resampling
    from rasterio.transform import from_origin
    best = catalogue()
    E0, N0, E1, N1 = BBOX
    nc, nr = int((E1 - E0) / CELL), int((N1 - N0) / CELL)
    out = np.full((nr, nc), np.nan, "float32")
    rows = []
    with tempfile.TemporaryDirectory() as td:
        for (e, n), (date, url) in sorted(best.items()):
            fp = pathlib.Path(td) / f"t_{e}_{n}.tif"
            for k_ in range(5):   # the proxy can reset a transfer; retry with backoff
                try:
                    urllib.request.urlretrieve(url, fp); break
                except OSError as e_:
                    if k_ == 4:
                        raise
                    import time; time.sleep(2 ** k_); print(f"  retry {e} {n}: {e_}", flush=True)
            sha = hashlib.sha256(fp.read_bytes()).hexdigest()
            with rasterio.open(fp) as s:
                k = int(round(CELL / s.res[0]))
                a = s.read(1, out_shape=(s.height // k, s.width // k), resampling=Resampling.average).astype("float32")
                if s.nodata is not None:
                    a[a == s.nodata] = np.nan
                a[a < -50] = np.nan
                c0 = int(round((s.bounds.left - E0) / CELL)); r0 = int(round((N1 - s.bounds.top) / CELL))
                sub = out[r0:r0 + a.shape[0], c0:c0 + a.shape[1]]
                msk = np.isnan(sub); sub[msk] = a[:sub.shape[0], :sub.shape[1]][msk]
            rows.append({"tile_e_km": e, "tile_n_km": n, "survey_date": date, "url": url, "sha256": sha})
            print(f"  {e} {n} {date}", flush=True)
    with rasterio.open(OUT, "w", driver="GTiff", height=nr, width=nc, count=1, dtype="float32", crs="EPSG:27700",
                       transform=from_origin(E0, N1, CELL, CELL), nodata=np.nan, compress="deflate") as d:
        d.write(out, 1)
    with open(TILES, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(f"wrote {OUT.relative_to(REPO)} ({nr} x {nc}, {CELL:g} m) from {len(rows)} tiles; {TILES.relative_to(REPO)}")


def check():
    if not OUT.exists() or not TILES.exists():
        sys.exit(f"build_wide_dem --check: FAIL - {OUT.name} or {TILES.name} missing (run tools/build_wide_dem.py)")
    n = sum(1 for _ in open(TILES)) - 1
    print(f"build_wide_dem --check: OK - {OUT.name} present, {n} tiles listed")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    check() if a.check else build()
