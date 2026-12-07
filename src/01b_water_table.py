#!/usr/bin/env python3
"""
01b_water_table.py — the water table by kriging, and how water moves between
the slacks, wet, mean and dry
==============================================================================

WHAT THIS IS

  Spec NRG_spec_slack_flow_C_2026-09-27 (revision 5; Martin signed off
  2026-09-27). The streams on the maps were put there as a Tóth-style indication
  of groundwater movement, and cannot give it: streams.kml is surface routing
  (D-082), which spills each closed slack over its saddle, and T-66 measured it
  ~50° off the head surface. This step builds the water table from what measures
  it — the dipwells, and the sea as a boundary — with topography entering as a
  DRIFT chosen by test, and shows flow as arrows of -grad h. Sentinel-2 is a
  check, not data: 2026-09-27's quicklooks found 22 % of the ever-wet cells imply
  heads over a metre above the wells (perched, lake-fed or vegetation wetness)
  and that routing a surface built from them followed noise.

  1. States. Wet, mean and dry: the months in the top / bottom decile of the
     network-median level (the D-178 definition, imported from
     tools/sentinel_wet_floor.py, not rewritten) and all months.
  2. Data. Every well with a surveyed ground (reference + extended), its mean head
     in the state; sea anchors along the committed HWM line at the coastal head.
  3. Drift, chosen by test: none (ordinary kriging), the raw DEM, the DEM smoothed
     at HEAD_DEM_HEADLINE_SMOOTHING_M (T-66), and the slack-floor lower envelope.
     Judged by leave-one-well-out (well out of the fit AND the variogram) and a
     physical test (water table above the ground outside ever-wet cells).
  4. Coastal head: FITTED to the coastal wells in [mean tide level, mean high
     water] from the Admiralty levels (Martin: "the headline follow the wells");
     0 m, mean tide level, the midpoint and MHW run as fixed sensitivities.
  5. Sentinel check: each ever-wet cell's implied head against the wet surface,
     with the LiDAR slack-floor offset measured here at the wells (D-165 measured
     it independently at 0.302 m). The cells above the surface by more than
     SLACK_FLOW_EXCESS_M are the wetness the aquifer does not explain. A cell is
     tested only where a dipwell lies within SLACK_FLOW_WELL_SUPPORT_M; beyond it
     the surface is interpolation between sea anchors and distant wells, and the
     cell is "unconstrained" (Martin, 2026-09-27: 83 % of the first run's
     "unexplained" cells were of this kind). A tested cell more than
     SLACK_FLOW_EXCESS_M above the surface is then explained, in order, as
     "shadow" (in cast terrain shadow at the lowest-sun scene of the D-178 winter
     fit: a cell's switching level is set by its first wet reading, so one
     shadowed scene suffices), "reached by well" (its floor is at or below the
     nearest well's wet-state head: the surface, not the cell, is low there) or
     "floor edge" (steeper than SLACK_FLOW_EDGE_SLOPE_PCTL of the consistent
     cells: a mixed floor-and-dune pixel). What survives all three is "unexplained" (not read as perched water: Martin, 2026-09-27).
     The sun comes from the scene manifest dates at SLACK_FLOW_S2_ACQ_UTC_H (NOAA
     solar position equations); the shadow from the DEM by horizon search.
  5b. Coastal check: does the sea set the level at the coastal wells? The
     wet-minus-dry range against distance from the HWM, per sector, with ground
     height partialled out; the unexplained floors against their nearest well; the
     Sentinel excess by distance and support. Nothing is extrapolated to the
     shoreline, whose head the network does not identify.
  6. Arrows of -grad h, sized (length, shaft and head) on a log scale of |grad h|, in all three states:
     drainage continues when the warren is dry (Martin). Per slack, its mean
     direction in each state and the wet-to-dry turn.
  7. Transects: a radial fan from the wet-state water-table high, and a
     coast-normal series along Caernarfon Bay placed where the network supports
     it (not at a fixed interval); one radial merges into the series.

  REGISTERED 2026-09-27 (D-205): step 2 of Phase 1 of run_analysis.py, straight
  after Script 01, tier A, default pass; documented in the Methods Supplement,
  S.23e. It needs nothing produced after Script 01, and it runs this early so that
  every script that draws or samples the water table (19, 20, 44) reads this
  surface in the same run (spec NRG_spec_water_table_kriged_everywhere, rev 2).
  Written as Script 49 on 2026-09-27; renamed and moved the same day. The
  kriging, the states and the boundary parts live in utils/water_table.py, which
  Script 19 also uses for the viewer's weights.

INPUTS — all committed (lidar_wg_2020_22_10m.tif and its tile list in the private repository)
  outputs/01_wells_all.csv, 01_well_elevations.csv, 01_locations.csv (in_forest, phase 6b); data/geo/newborough_dem.tif,
  lidar_wg_2020_22_10m.tif and lidar_wg_2020_22_tiles.csv (phase 6b),
  coastline_hwm.geojson, study_area.geojson (D-203), tidal_levels_caernarfon_bar.csv
  (NP201B-26); data/sentinel/cell_thresholds.npz and sentinel_scene_manifest.csv (D-178).

OUTPUTS — outputs/01b_water_table/ (paths.OUT_01B_*)
  01b_water_table_<state>.tif, 01b_kriging_se_<state>.tif ... surfaces, m OD / m
  01b_01_drift_selection.csv ... 4 drifts x 3 states: LOO median |e|, bias, p90;
                                above-ground share; variogram; fitted head
  01b_02_loo_per_well.csv ...... per well, selected drift, per state
  01b_03_slack_directions.csv .. per slack and state: direction, gradient, turn
  01b_04_sentinel_check.csv .... per ever-wet cell: implied head, surface, class
  01b_05_sensitivity.csv ....... fixed heads and the runner-up drift vs headline
  01b_06_transects.csv, 01b_07_transect_profiles.csv
  01b_08_coastal_head_fit.csv .. the LOO error curve over the coastal head
  01b_09_coastal_wells.csv ..... per well: distance to HWM, wet-dry range, unexplained cells nearest it
  01b_10_coastal_tests.csv ..... seasonal damping per sector: Spearman and partial
  01b_11_coastal_excess.csv .... Sentinel minus kriged head by distance from HWM and support
  01b_12_boundary_anchors.csv, 01b_13_boundary_test.csv
  01b_14_head_vs_dem.csv ....... T-66 on the kriged mean surface: r and slope per DEM smoothing width
  01b_15_lidar_vs_dgps.csv ..... T-181: per DGPS-ground well, each DEM x sampling, DEM - DGPS, outlier flags
  01b_flow_<state>.kml, 01b_unexplained_wetness.kml
  01b_01..06 figures; 01b_report_numbers.csv

USAGE
  python3 src/01b_water_table.py [--no-fig]
"""
from __future__ import annotations

__version__ = "1.8.1"  # Hollingham (2026) - 2026-12-07. J-60 (T-181): phase 6b keys the upstand check Martin asked
#   for (q-2026-12-07-t181-upstand): per group, the upstand's spread, and per DEM (bilinear) the Pearson r between a
#   well's Upstand_m and its DEM - DGPS difference and the SD of (difference - upstand); keys lidar_dgps_upstand_*.
#   Additive: no existing key or output moves.
# 1.8.0  # Hollingham (2026) - 2026-12-07. J-58 (T-181): phase 6b, the LiDAR DTM against the DGPS ground at
#   the wells whose pipeline ground is the DGPS survey, as keyed numbers (lidar_dgps_*) and a per-well file
#   01b_15_lidar_vs_dgps.csv. Design fixed by Martin (q-2026-12-06-t181-lidar; q-2026-12-07-01b-lidar-design "the 2020-22
#   WG DTM is the headline (its date is known) and newborough_dem.tif the second row"): bilinear headline, nearest and
#   3x3 median as sensitivity rows; all, open and forest; wells over 1 m listed and the statistics given with and without
#   them; the 2010 survey against the WG flight dates stated, not corrected. Replaces nothing that was measured: the
#   T-172 numbers were DEM_Ground_Elev - DGPS, i.e. the upstand (D-182). New input: lidar_wg_2020_22_10m.tif and its
#   tile list (private repository). Additive: no existing output moves.
# 1.7.1  # Hollingham (2026) - 2026-10-15. Display only: Figure 1 panel (d) dot-size legend runs
#   in one row across the foot of the panel instead of standing in the lower-right corner, where it covered
#   the largest direction changes (Martin: "dot size legend in panel d is too high"). No value moves.
# 1.7.0  # Hollingham (2026) - 2026-10-10. Emit-first (spec NRG_spec_emit_first_report9_2026-10-09):
#   report9 quotes the 90th-percentile |LOO error| on the mean-state surface and CEH14's distance from the
#   high-water mark; new rows loo_p90_abs_mean_m (percentile from config SLACK_FLOW_LOO_PCTL, over the
#   01b_02 frame) and ceh14_d_hwm_km (the south-west sector's farthest well from the HWM, well id in Well)
#   in 01b_report_numbers.csv. Emit-only; no other output moves.
# 1.6.0  # Hollingham (2026) - 2026-10-05. T-108: emits n_wells_kriged per state, the distinct
#   wells in the leave-one-out frame (report9 4.9.5 quotes "the 83 wells" and "45 of the 83"). Emit-only.
# 1.5.0  # Hollingham (2026) - 2026-10-01. Streams off Figure 4 (unexplained wetness):
#   base() takes show_streams and the wetness map passes False, so surface routing stays only on
#   Figure 1, beside the -grad h arrows it is compared with (D-215). Figure 4 legend drops the
#   streams entry. Figure only; no output value moves.
# 1.4.0  # Hollingham (2026) - 2026-09-29. 1.4.0: T-96 batch 2 - n_slacks_turn_over_report_deg
#   (Era = config.SLACK_FLOW_TURN_REPORT_DEG), the slacks whose wet-to-dry direction turns by more than the
#   reporting angle (report9 SS4.9.5 "7 of 116 ... more than 20 degrees"), beside n_slacks_with_turn. Emit-only.
# 1.3.0  # Hollingham (2026) - 2026-09-29. 1.3.0: T-96 emit list — sentinel_cells_tested,
#   sentinel_cells_above_excess and sentinel_share_above_excess (report9 §4.8.5 "of 11,616 tested cells ... 4.2%
#   (488 cells)") and n_slacks_with_turn (report9 §4.9.5 "7 of 116") join 01b_report_numbers.csv. Emit-only.
# 1.2.0  # Hollingham (2026) - 2026-09-27. 1.2.0: map arrows sized as a whole by the gradient
#   (length, shaft and head; SLACK_FLOW_ARROW_WIDTH_MAX, _SIZE_CLASSES, _HEAD; Martin: "size is better"); the
#   Sentinel class "perched" renamed "unexplained" in the outputs, report numbers and figures, and
#   SLACK_FLOW_PERCHED_M renamed SLACK_FLOW_EXCESS_M (Martin: "I dont think they are real"; D-205). The head-vs-ground
#   and transect figures resized for a 160 mm page (SLACK_FLOW_FIGSIZE_*; legibility warnings cleared). No number moves.
# 1.1.0: renamed from 49_slack_flow.py and moved
#   to step 2 of Phase 1 (Martin: "lets call it 01b"); the kriging, states and boundary parts moved to
#   utils/water_table.py unchanged; outputs renamed 49_* -> 01b_* in outputs/01b_water_table/. 1.0.1: registered (Phase 20, tier A,
#   default; D-205); docstring only, no behaviour change. 1.0.0: new, per spec NRG_spec_slack_flow_C
#   (revision 5, signed off 2026-09-27).

import argparse
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
for _p in (REPO / "src", REPO / "tools"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import numpy as np                                             # noqa: E402
import pandas as pd                                            # noqa: E402
import rasterio                                                # noqa: E402
from rasterio.transform import from_origin                     # noqa: E402
from scipy.ndimage import label, uniform_filter                # noqa: E402
from scipy.spatial import cKDTree                              # noqa: E402
from scipy.stats import rankdata, spearmanr                    # noqa: E402
import shapely                                                 # noqa: E402
from shapely.geometry import LineString, Point                 # noqa: E402
from shapely.ops import unary_union                            # noqa: E402
from pyproj import Transformer                                 # noqa: E402

from utils import config as C                                  # noqa: E402
from utils.paths import (                                      # noqa: E402
    DATA_DEM, DATA_COASTLINE_HWM, DATA_STUDY_AREA_GEOJSON,
    DATA_KML_STREAMS, SENTINEL_CELL_THRESHOLDS, SENTINEL_SCENE_MANIFEST, INT_WELLS_REFERENCE,
    DIR_01B, OUT_01B_DRIFT_SELECTION, OUT_01B_LOO, OUT_01B_SLACK_DIRECTIONS,
    OUT_01B_SENTINEL_CHECK, OUT_01B_SENSITIVITY, OUT_01B_TRANSECTS, OUT_01B_TRANSECT_PROFILES,
    OUT_01B_COASTAL_HEAD, OUT_01B_REPORT_NUMBERS, OUT_01B_FIG_FLOW, OUT_01B_FIG_TRANSECTS,
    OUT_01B_FIG_DRIFT, OUT_01B_FIG_WETNESS, OUT_01B_KML_UNEXPLAINED,
    OUT_01B_COASTAL_WELLS, OUT_01B_COASTAL_TESTS, OUT_01B_COASTAL_EXCESS, OUT_01B_FIG_COASTAL,
    OUT_01B_BOUNDARY_ANCHORS, OUT_01B_BOUNDARY_TEST, OUT_01B_HEAD_VS_DEM, OUT_01B_FIG_HEAD_VS_DEM,
    OUT_01B_LIDAR_VS_DGPS, DATA_DEM_WIDE_10M, DATA_DEM_WIDE_10M_TILES, INT_WELL_ELEVATIONS, INT_LOCATIONS,
    out_01b_surface, out_01b_se, out_01b_kml,
)
from utils.report_numbers_utils import ReportNumbers           # noqa: E402
from utils.console_utils import banner, done, info, phase, result, saved, warn  # noqa: E402
from utils.water_table import (                                # noqa: E402  the shared water-table code (D-205)
    STATES, geojson_geom, tidal_levels, load_dem, drift_rasters, sample, bilinear, network_states,
    well_heads, Surface, fit_coastal_head, sea_anchors, ridge_depths, boundary_arcs, lake_boundary,
    channel_level,
)

SCRIPT_ID = "01b"
DRIFTS = ("o", "s", "e", "r")          # simplicity order for ties: none < smoothed < envelope < raw
DRIFT_NAME = {"o": "ordinary kriging (no drift)", "s": f"DEM smoothed {C.HEAD_DEM_HEADLINE_SMOOTHING_M} m",
              "e": f"slack-floor envelope {C.SLACK_FLOW_ENVELOPE_R_M:g} m", "r": "raw DEM"}


# ═══════════════════════════════════════════════════════════════════════════
# INPUTS
# ═══════════════════════════════════════════════════════════════════════════
def sun_position(dates, lat_deg: float, lon_deg: float, hour_utc: float):
    """Solar elevation and azimuth (degrees; azimuth clockwise from north) at hour_utc
    on each date: the NOAA general solar position equations (Spencer's series)."""
    t = pd.to_datetime(pd.Series(dates))
    doy = t.dt.dayofyear.values.astype(float)
    g = 2 * np.pi / 365.0 * (doy - 1 + (hour_utc - 12) / 24)
    decl = (0.006918 - 0.399912 * np.cos(g) + 0.070257 * np.sin(g) - 0.006758 * np.cos(2 * g)
            + 0.000907 * np.sin(2 * g) - 0.002697 * np.cos(3 * g) + 0.00148 * np.sin(3 * g))
    eqt = 229.18 * (0.000075 + 0.001868 * np.cos(g) - 0.032077 * np.sin(g) - 0.014615 * np.cos(2 * g)
                    - 0.040849 * np.sin(2 * g))
    tst = hour_utc * 60 + eqt + 4 * lon_deg
    ha = np.radians(tst / 4 - 180)
    lat = np.radians(lat_deg)
    cz = np.sin(lat) * np.sin(decl) + np.cos(lat) * np.cos(decl) * np.cos(ha)
    el = 90 - np.degrees(np.arccos(np.clip(cz, -1, 1)))
    az = (np.degrees(np.arctan2(np.sin(ha), np.cos(ha) * np.sin(lat) - np.tan(decl) * np.cos(lat))) + 180) % 360
    return el, az


def cast_shadow(Z: np.ndarray, dres: float, az_deg: float, el_deg: float) -> np.ndarray:
    """Cells in cast shadow with the sun at (az, el): some ground toward the sun rises
    above the sun's line. The search reaches as far as the DEM's relief can throw a shadow."""
    ux, uy = np.sin(np.radians(az_deg)), np.cos(np.radians(az_deg))
    tan_el = np.tan(np.radians(el_deg))
    reach = (float(np.nanmax(Z)) - float(np.nanmin(Z))) / tan_el
    lowest = float(np.nanmin(Z)) - 1.0 - reach * tan_el       # below anything: pads the shifted edge
    Zf = np.where(np.isfinite(Z), Z, lowest)
    shade = np.zeros(Z.shape, bool)
    for d in np.arange(dres, reach + dres, dres):
        dc, dr = int(round(ux * d / dres)), -int(round(uy * d / dres))
        S = np.full(Z.shape, lowest)
        r0, r1 = max(0, -dr), min(Z.shape[0], Z.shape[0] - dr)
        c0, c1 = max(0, -dc), min(Z.shape[1], Z.shape[1] - dc)
        if r1 > r0 and c1 > c0:
            S[r0:r1, c0:c1] = Zf[r0 + dr:r1 + dr, c0 + dc:c1 + dc]
        shade |= (S - Zf) > tan_el * d
    return shade


def cell_blocks(A: np.ndarray, mask: np.ndarray, rr0: int, cc0: int, k: int, fn) -> np.ndarray:
    """fn over the k x k DEM block under each masked Sentinel cell (NaN elsewhere)."""
    H, W = mask.shape
    out = np.full((H, W), np.nan)
    for i in range(H):
        r0 = rr0 + i * k
        if r0 < 0 or r0 + k > A.shape[0]:
            continue
        for j in np.where(mask[i])[0]:
            c0 = cc0 + j * k
            if 0 <= c0 and c0 + k <= A.shape[1]:
                out[i, j] = fn(A[r0:r0 + k, c0:c0 + k])
    return out


# ═══════════════════════════════════════════════════════════════════════════
# GEOMETRY HELPERS
# ═══════════════════════════════════════════════════════════════════════════
def grad_field(H: np.ndarray, res: float):
    """-grad h on the grid (rows run north to south). Returns (east, north) components."""
    gy, gx = np.gradient(H, res)            # d/drow, d/dcol
    return -gx, gy                            # -dh/dE ; -dh/dN = +dh/drow (rows go south)


def az_of(u, v):
    return (np.degrees(np.arctan2(u, v)) + 360.0) % 360.0


def ang_diff(a, b):
    d = np.abs((np.asarray(a) - np.asarray(b) + 180.0) % 360.0 - 180.0)
    return d


def _kml(path, placemarks: list[str], name: str):
    body = "\n".join(placemarks)
    path.write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<kml xmlns="http://www.opengis.net/kml/2.2">'
                    f"<Document><name>{name}</name>\n{body}\n</Document></kml>\n", encoding="utf-8")


# ═══════════════════════════════════════════════════════════════════════════
# TRANSECTS
# ═══════════════════════════════════════════════════════════════════════════
def coast_points(coast: LineString, area, inland_pt):
    """Candidate starts along the Caernarfon Bay HWM with the local landward normal."""
    out = []
    shapely.prepare(area)
    step_m, half = C.SLACK_FLOW_TRANSECT_COAST_STEP_M, C.SLACK_FLOW_SHORE_TANGENT_M / 2
    for t in np.arange(half, coast.length - half, step_m):
        p = coast.interpolate(t)
        if p.distance(area) > C.SLACK_FLOW_TRANSECT_BAND_M:
            continue
        a, b = coast.interpolate(t - half), coast.interpolate(t + half)
        tx, ty = b.x - a.x, b.y - a.y
        n1 = np.array([-ty, tx]) / np.hypot(tx, ty)
        probe = Point(p.x + C.SLACK_FLOW_SEA_PROBE_M * n1[0], p.y + C.SLACK_FLOW_SEA_PROBE_M * n1[1])
        n = n1 if area.contains(probe) else -n1
        az = az_of(n[0], n[1])
        lo, hi = C.SLACK_FLOW_BAY_LANDWARD_AZ
        if lo <= az <= hi:
            out.append((p.x, p.y, az))
    return out


def ray(x0, y0, az, area_b, max_len=C.SLACK_FLOW_RAY_MAX_M):
    """From (x0, y0) along az, within the (buffered, prepared) study area, to where it
    first leaves it."""
    a = np.radians(az)
    ln = LineString([(x0, y0), (x0 + max_len * np.sin(a), y0 + max_len * np.cos(a))])
    seg = ln.intersection(area_b)
    if seg.is_empty:
        return None
    parts = list(seg.geoms) if hasattr(seg, "geoms") else [seg]
    first = min(parts, key=lambda g: Point(x0, y0).distance(g))
    c = list(first.coords)
    far = max(c, key=lambda q: np.hypot(q[0] - x0, q[1] - y0))
    return LineString([(x0, y0), far])


def wells_on(line: LineString, wells: pd.DataFrame):
    """Wells within the band: index, distance along the line."""
    pts = shapely.points(wells.E.values, wells.N.values)
    near = shapely.distance(line, pts) <= C.SLACK_FLOW_TRANSECT_BAND_M
    idx = list(wells.index[near])
    along = list(shapely.line_locate_point(line, pts[near]))
    return idx, along


def supported(line, wells):
    idx, along = wells_on(line, wells)
    if len(idx) < C.SLACK_FLOW_TRANSECT_MIN_WELLS:
        return False, idx
    span = (max(along) - min(along)) / line.length
    return span >= C.SLACK_FLOW_TRANSECT_MIN_SPAN, idx


def choose_transects(coast, area, wells, high_xy):
    """The radial fan and the network-supported coast-normal series (one radial merged)."""
    inland = Point(high_xy)
    area_b = area.buffer(C.SLACK_FLOW_TRANSECT_BAND_M)
    shapely.prepare(area_b)
    cpts = coast_points(coast, area, inland)
    cands = []
    for x, y, az in cpts:
        for d in np.arange(-C.SLACK_FLOW_TRANSECT_AZ_TOL_DEG, C.SLACK_FLOW_TRANSECT_AZ_TOL_DEG + 1e-9,
                           C.SLACK_FLOW_TRANSECT_AZ_STEP_DEG):
            ln = ray(x, y, (az + d) % 360, area_b)
            if ln is None or ln.length < C.SLACK_FLOW_TRANSECT_MIN_LEN_M:
                continue
            ok, idx = supported(ln, wells)
            if ok:
                cands.append({"line": ln, "start": (x, y), "az": (az + d) % 360, "normal_az": az, "idx": idx})
    # radials
    radials = []
    for az in C.SLACK_FLOW_RADIAL_AZ:
        a = np.radians(az)
        ln = LineString([high_xy, (high_xy[0] + C.SLACK_FLOW_RAY_MAX_M * np.sin(a),
                                   high_xy[1] + C.SLACK_FLOW_RAY_MAX_M * np.cos(a))])
        ln = ln.intersection(area_b)
        if ln.is_empty:
            continue
        if hasattr(ln, "geoms"):
            ln = min(ln.geoms, key=lambda g: inland.distance(g))
        radials.append({"az": az, "line": LineString([high_xy, ln.coords[-1]])})
    # merged radial: the fan azimuth closest to the local normal (reversed: landward) where it meets the coast
    merged = None
    best = None
    for rd in radials:
        end = Point(rd["line"].coords[-1])
        near = min(cpts or [(0, 0, 0)],
                   key=lambda q: end.distance(Point(q[0], q[1])))
        if end.distance(Point(near[0], near[1])) > C.SLACK_FLOW_MERGE_REACH_STEPS * C.SLACK_FLOW_TRANSECT_COAST_STEP_M:
            continue
        dev = ang_diff((rd["az"] + 180) % 360, near[2])
        ok, idx = supported(rd["line"], wells)
        if dev <= C.SLACK_FLOW_TRANSECT_AZ_TOL_DEG and ok and (best is None or dev < best):
            best, merged = dev, {**rd, "idx": idx, "start": (end.x, end.y), "normal_az": near[2]}
    chosen, covered = [], set()
    w_rec = wells["n_record"]
    if merged is not None:
        chosen.append({"kind": "coast-normal (merged radial)", **merged}); covered |= set(merged["idx"])
    while True:
        best_c, best_gain = None, 0.0
        for c in cands:
            if any(Point(c["start"]).distance(Point(k["start"])) < C.SLACK_FLOW_TRANSECT_MIN_SEP_M for k in chosen):
                continue
            new = set(c["idx"]) - covered
            if len(new) < C.SLACK_FLOW_TRANSECT_MIN_NEW_WELLS:
                continue
            gain = float(w_rec.loc[list(new)].sum())
            if gain > best_gain:
                best_c, best_gain = c, gain
        if best_c is None:
            break
        chosen.append({"kind": "coast-normal", **best_c}); covered |= set(best_c["idx"])
    fan = [r for r in radials if merged is None or r["az"] != merged["az"]]
    for r in fan:
        r["idx"], _ = wells_on(r["line"], wells)
    return chosen, fan, merged is not None


def arrow_length(grad):
    """Arrow length (m) on a log scale of |grad h|, shared by the figures and the KML."""
    L0 = C.SLACK_FLOW_ARROW_GRID_M * C.SLACK_FLOW_ARROW_LEN_FRAC
    f = np.clip((np.log10(np.asarray(grad, float)) - np.log10(C.SLACK_FLOW_MIN_GRADIENT))
                / C.SLACK_FLOW_ARROW_DECADES, 0, 1)
    return L0 * (C.SLACK_FLOW_ARROW_MIN_FRAC + (1 - C.SLACK_FLOW_ARROW_MIN_FRAC) * f)


# ═══════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════
def main(no_fig: bool = False) -> int:
    banner(SCRIPT_ID, "The water table by kriging with an external drift, and slack flow", __version__)
    DIR_01B.mkdir(parents=True, exist_ok=True)
    rn = ReportNumbers()

    phase(1, "Inputs, states and tidal levels")
    area = geojson_geom(DATA_STUDY_AREA_GEOJSON)
    coast = geojson_geom(DATA_COASTLINE_HWM)
    tide = tidal_levels()
    src, Z = load_dem()
    M, states = network_states()
    heads, lev, el = well_heads(states)
    for st in STATES:
        info(f"{st}: {len(states[st])} months, {len(heads[st])} wells")
    mid = 0.5 * (tide["MTL"] + tide["MHW"])
    hwm_pts = [coast.interpolate(t) for t in np.arange(0, coast.length, C.SLACK_FLOW_HWM_SAMPLE_M)]
    hwm_z = sample(src, Z, [p.x for p in hwm_pts], [p.y for p in hwm_pts])
    hwm_med = float(np.nanmedian(hwm_z))
    info(f"tides (NP201B-26): mean tide level {tide['MTL']:.3f} m, MHW {tide['MHW']:.3f} m OD; "
         f"LiDAR along the HWM line {hwm_med:.3f} m")
    if abs(hwm_med - tide["MHW"]) > C.SLACK_FLOW_HWM_OFFSET_TOL_M:
        warn(f"the committed HWM line reads {hwm_med:.3f} m on the LiDAR, {tide['MHW'] - hwm_med:.3f} m below "
             f"the Admiralty mean high water — the anchors sit on the line whatever head they carry")
    rn.add("tide_mean_tide_level_m", tide["MTL"], note="mean of MHWS, MHWN, MLWN, MLWS, NP201B-26 Caernarfon Bar")
    rn.add("tide_mhw_m", tide["MHW"], note="mean of MHWS and MHWN, NP201B-26 Caernarfon Bar")
    rn.add("hwm_line_lidar_median_m", hwm_med, note="median LiDAR elevation along coastline_hwm.geojson")

    phase(2, "Drift rasters, grid and sea anchors")
    dres = float(src.res[0])
    rasters = drift_rasters(Z, dres)
    res = C.SLACK_FLOW_GRID_M
    x0 = np.floor(area.bounds[0] / res) * res; x1 = np.ceil(area.bounds[2] / res) * res
    y1 = np.ceil(area.bounds[3] / res) * res; y0 = np.floor(area.bounds[1] / res) * res
    gx = np.arange(x0 + res / 2, x1, res); gy = np.arange(y1 - res / 2, y0, -res)
    GX, GY = np.meshgrid(gx, gy)
    inside = shapely.contains_xy(area, GX, GY)
    on_dem = np.isfinite(sample(src, rasters["e"], GX.ravel(), GY.ravel())).reshape(GX.shape)
    node = inside & on_dem
    txy = np.column_stack([GX[node], GY[node]])
    tD = {k: sample(src, rasters[k], txy[:, 0], txy[:, 1])[:, None] for k in ("s", "e", "r")}
    tD["o"] = None
    Zb = uniform_filter(Z, size=max(1, int(round(res / dres))), mode="nearest")
    ground_t = sample(src, Zb, txy[:, 0], txy[:, 1])
    info(f"grid {res} m: {node.sum()} nodes in the study area on the DEM "
         f"({(inside & ~on_dem).sum()} study-area nodes off the DEM, not estimated)")
    rn.add("grid_nodes_off_dem", int((inside & ~on_dem).sum()), unit="nodes",
           note="study-area nodes west of the DEM (the hand-drawn west end, D-203); not estimated")
    anchors = sea_anchors(area, coast, src, rasters)
    info(f"{len(anchors)} sea anchors on the DEM within {C.SLACK_FLOW_SEA_BUFFER_M:g} m of the study area")
    ridge_xy, river_xy = boundary_arcs(area, coast, src, Z)
    rdepth = ridge_depths(lev, states)
    lake_xy, lake_lev, lake_poly, lake_rec = lake_boundary(states)
    if len(lake_xy):
        rp = lake_poly.representative_point()
        lz = float(sample(src, Z, [rp.x], [rp.y])[0])
        info(f"lake: {len(lake_xy)} points; level wet {lake_lev['wet']:.3f}, mean {lake_lev['mean']:.3f}, "
             f"dry {lake_lev['dry']:.3f} m OD (gauge); LiDAR water surface {lz:.3f} m OD")
        for st in STATES:
            rn.add(f"lake_level_{st}_m", lake_lev[st], era=st, note="Llyn Rhos-Ddu gauge, mean of the state's months")
        rn.add("lake_lidar_m", float(lz), note="LiDAR at a point inside the lake outline (the water surface at survey)")
        rn.add("lake_gauge_record_mean_m", lake_rec)
    ridge_ground = sample(src, Z, ridge_xy[:, 0], ridge_xy[:, 1])
    river_z = channel_level(src, Z, river_xy)
    fixed_b = {st: (np.vstack([ridge_xy, river_xy]),
                    np.concatenate([ridge_ground - rdepth[st][0], river_z])) for st in STATES}
    for st in STATES:
        info(f"ridge depth, {st}: {rdepth[st][0]:.3f} m below ground ({rdepth[st][1]})")
        rn.add(f"ridge_depth_{st}_m", rdepth[st][0], era=st, note=f"{C.SLACK_FLOW_RIDGE_WELL}: {rdepth[st][1]}")
    info(f"{len(ridge_xy)} ridge anchors (ground {np.nanmin(ridge_ground):.1f}-{np.nanmax(ridge_ground):.1f} m OD), "
         f"{len(river_xy)} river anchors (channel {np.nanmin(river_z):.2f}-{np.nanmax(river_z):.2f} m OD)")
    rn.add("n_ridge_anchors", len(ridge_xy), unit="anchors"); rn.add("n_river_anchors", len(river_xy), unit="anchors")
    ba = pd.DataFrame({"E": np.r_[ridge_xy[:, 0], river_xy[:, 0], lake_xy[:, 0]],
                       "N": np.r_[ridge_xy[:, 1], river_xy[:, 1], lake_xy[:, 1]],
                       "kind": ["ridge"] * len(ridge_xy) + ["river"] * len(river_xy) + ["lake"] * len(lake_xy),
                       "ground_m": np.r_[ridge_ground, sample(src, Z, river_xy[:, 0], river_xy[:, 1]),
                                         sample(src, Z, lake_xy[:, 0], lake_xy[:, 1])]})
    for st in STATES:
        ba[f"head_{st}_m"] = np.r_[fixed_b[st][1], np.full(len(lake_xy), lake_lev.get(st, np.nan))]
    ba.to_csv(OUT_01B_BOUNDARY_ANCHORS, index=False); saved(OUT_01B_BOUNDARY_ANCHORS)

    # Sentinel ever-wet cells (10 m) and their floors
    z = np.load(SENTINEL_CELL_THRESHOLDS)
    L, B, R, T, sres = [int(v) for v in z["grid"]]
    s_cell = z["h_wet_floor"]; ever = np.isfinite(s_cell) & z["floor"]
    H, W = s_cell.shape
    cx = L + (np.arange(W) + 0.5) * sres; cy = T - (np.arange(H) + 0.5) * sres
    CX, CY = np.meshgrid(cx, cy)
    kk = int(round(sres / dres))
    rr0 = int(round((src.bounds.top - T) / dres)); cc0 = int(round((L - src.bounds.left) / dres))
    zf = cell_blocks(Z, ever, rr0, cc0, kk, lambda b: np.percentile(b, C.SLACK_FLOW_FLOOR_PCTL))
    ever_node = np.zeros(len(txy), bool); floor_node = np.zeros(len(txy), bool)
    ci = np.floor((txy[:, 0] - L) / sres).astype(int); ri = np.floor((T - txy[:, 1]) / sres).astype(int)
    okc = (ri >= 0) & (ri < H) & (ci >= 0) & (ci < W)
    ever_node[okc] = ever[ri[okc], ci[okc]]
    floor_node[okc] = z["floor"][ri[okc], ci[okc]]
    # The physical test is judged only where Sentinel can see the ground (its floor
    # mask: canopy and non-floor excluded), and outside the cells it has seen wet.
    # Martin 2026-09-27: under canopy Sentinel cannot tell wet forest floor from dry,
    # so counting it as a fault penalised the drift-free surface for ground no one
    # observed.
    test_node = floor_node & ~ever_node
    info(f"physical test on {test_node.sum()} nodes Sentinel observes and never saw wet")

    phase(3, "Landward boundary: each part kept only if it does not worsen the wells near it")
    wm = heads["mean"]
    rw = C.SLACK_FLOW_RIDGE_WELL
    rw_xy = np.array([[el.loc[rw, "E"], el.loc[rw, "N"]]]) if rw in el.index else np.zeros((0, 2))
    rw_z = {st: (np.array([el.loc[rw, "ground_elev_m"] - rdepth[st][0]]) if len(rw_xy) else np.zeros(0))
            for st in STATES}
    parts = [   # in order; each is judged given the parts already kept
        ("river", river_xy, {st: river_z for st in STATES}),
        ("lake", lake_xy, {st: np.full(len(lake_xy), lake_lev.get(st, np.nan)) for st in STATES}),
        (f"ridge well {rw}", rw_xy, rw_z),
        ("ridge line", ridge_xy, {st: ridge_ground - rdepth[st][0] for st in STATES}),
    ]
    b_all = np.vstack([p_[1] for p_ in parts if len(p_[1])])
    b_pts = shapely.multipoints(b_all) if len(b_all) else None   # points, not a line: the parts are separate
    near_b = ([] if b_pts is None else
              list(np.where(shapely.distance(b_pts, shapely.points(wm.E.values, wm.N.values))
                            <= C.SLACK_FLOW_BOUNDARY_TEST_M)[0]))

    def fixed_of(kept, st):
        if not kept:
            return None
        return (np.vstack([p_[1] for p_ in kept]), np.concatenate([p_[2][st] for p_ in kept]))

    def near_loo(kept):
        e = Surface(wm, anchors, "o", rasters, src, fixed_of(kept, "mean")).loo(mid, near_b)
        return float(np.median(np.abs(e))), float(np.percentile(np.abs(e), C.SLACK_FLOW_LOO_PCTL))

    kept, bt = [], []
    base_m, base_p = near_loo(kept)
    bt.append({"step": "none", "n_wells": len(near_b), "median_abs_m": base_m,
               f"p{C.SLACK_FLOW_LOO_PCTL}_abs_m": base_p, "kept": True})
    for part in parts:
        if not len(part[1]):
            continue
        m_, p_ = near_loo(kept + [part])
        ok_ = m_ <= base_m + C.SLACK_FLOW_LOO_TIE_M
        bt.append({"step": f"+ {part[0]}", "n_wells": len(near_b), "median_abs_m": m_,
                   f"p{C.SLACK_FLOW_LOO_PCTL}_abs_m": p_, "kept": ok_})
        result(f"boundary: {part[0]}", f"{'kept' if ok_ else 'dropped'} (near-boundary LOO {m_:.3f} m against "
               f"{base_m:.3f}; p{C.SLACK_FLOW_LOO_PCTL} {p_:.3f} m)")
        rn.add(f"boundary_kept_{part[0].replace(' ', '_')}", bool(ok_), unit="",
               note=f"near-boundary LOO {m_:.3f} m against {base_m:.3f} m, {len(near_b)} wells")
        if ok_:
            kept.append(part); base_m, base_p = m_, p_
    if len(rw_xy) and rw in lev.columns:
        obs_rw = float(el.loc[rw, "ground_elev_m"] + lev[rw].mean())
        p_rw, _, _ = Surface(wm, anchors, "o", rasters, src).predict(mid, rw_xy, None)
        bt.append({"step": f"check: {rw} predicted without any boundary", "observed_m": obs_rw,
                   "predicted_m": float(p_rw[0]), "error_m": float(p_rw[0] - obs_rw)})
        rn.add("ridge_well_head_m", obs_rw, note=f"{rw}, mean of its record")
        rn.add("ridge_well_error_without_boundary_m", float(p_rw[0] - obs_rw),
               note="kriged surface without the boundary minus the ridge well's head")
    pd.DataFrame(bt).to_csv(OUT_01B_BOUNDARY_TEST, index=False); saved(OUT_01B_BOUNDARY_TEST)
    kept_names = [p_[0] for p_ in kept]
    info(f"landward boundary kept: {', '.join(kept_names) if kept_names else 'none'}")
    fixed = {st: fixed_of(kept, st) for st in STATES}
    ridge_line_kept = "ridge line" in kept_names

    phase(4, "Drift selection: coastal head fitted per drift, leave-one-well-out, physical test")
    dist_coast = np.array([coast.distance(Point(e, n)) for e, n in zip(wm.E, wm.N)])
    coastal_idx = list(np.where(dist_coast <= C.SLACK_FLOW_COASTAL_WELL_M)[0])
    info(f"{len(coastal_idx)} coastal wells within {C.SLACK_FLOW_COASTAL_WELL_M:g} m of the HWM decide the head")
    rows, curves, fits = [], [], {}
    for d in DRIFTS:
        S = Surface(wm, anchors, d, rasters, src, fixed["mean"])
        h_fit, e_fit, curve, flat = fit_coastal_head(S, coastal_idx, tide["MTL"], tide["MHW"])
        h_use = mid if flat else h_fit
        curve["drift"] = d; curves.append(curve)
        p, se, vgm = S.predict(h_use, txy, tD[d])
        above = (p - ground_t > C.SLACK_FLOW_ABOVE_GROUND_TOL_M) & test_node
        share = float(above.sum() / max(test_node.sum(), 1))
        row = {"drift": d, "drift_name": DRIFT_NAME[d], "coastal_head_fit_m": h_fit, "coastal_head_used_m": h_use,
               "coastal_curve_flat": flat, "above_ground_share": share,
               "passes_physical": share <= C.SLACK_FLOW_ABOVE_GROUND_MAX,
               "vgm_nugget": vgm["nugget"], "vgm_psill": vgm["psill"], "vgm_range_m": vgm["range"], "vgm_ok": vgm["ok"]}
        for st in STATES:
            Sst = Surface(heads[st], anchors, d, rasters, src, fixed[st])
            e = Sst.loo(h_use)
            row[f"loo_median_abs_{st}_m"] = float(np.median(np.abs(e)))
            row[f"loo_bias_{st}_m"] = float(np.median(e))
            row[f"loo_p{C.SLACK_FLOW_LOO_PCTL}_abs_{st}_m"] = float(np.percentile(np.abs(e), C.SLACK_FLOW_LOO_PCTL))
            if st == "mean":
                fits[d] = {"loo": e}
        rows.append(row)
        result(f"drift {d}", f"head {h_use:.3f} m{' (wells cannot choose: midpoint)' if flat else ''}; "
               f"LOO {row['loo_median_abs_mean_m']:.3f} m; above ground {share:.3f}; vgm ok={vgm['ok']}")
        if not vgm["ok"]:
            warn(f"drift {d}: variogram fit did not converge ({vgm.get('why', '')}); the starting model was used")
    sel = pd.DataFrame(rows)
    sel.to_csv(OUT_01B_DRIFT_SELECTION, index=False); saved(OUT_01B_DRIFT_SELECTION)
    pd.concat(curves).to_csv(OUT_01B_COASTAL_HEAD, index=False); saved(OUT_01B_COASTAL_HEAD)
    passing = sel[sel["passes_physical"]]
    pool = passing if len(passing) else sel
    if not len(passing):
        warn("no drift passes the physical test; the best by leave-one-out is used and the report says so")
    best_loo = pool["loo_median_abs_mean_m"].min()
    tied = pool[pool["loo_median_abs_mean_m"] <= best_loo + C.SLACK_FLOW_LOO_TIE_M]
    chosen = min(tied["drift"], key=DRIFTS.index)
    ranked = pool.sort_values("loo_median_abs_mean_m")["drift"].tolist()
    runner = next((d for d in ranked if d != chosen), None)
    head_sea = float(sel.set_index("drift").loc[chosen, "coastal_head_used_m"])
    result("selected drift", f"{DRIFT_NAME[chosen]}; coastal head {head_sea:.3f} m OD; runner-up {runner}")
    rn.add("drift_selected", chosen, unit="", note=DRIFT_NAME[chosen])
    rn.add("coastal_head_m", head_sea, note="fitted to the coastal wells in [mean tide level, MHW]")
    rn.add("coastal_head_flat", bool(sel.set_index("drift").loc[chosen, "coastal_curve_flat"]), unit="",
           note="True: the coastal wells could not choose and the midpoint is used")
    for st in STATES:
        rn.add(f"loo_median_abs_{st}_m", sel.set_index("drift").loc[chosen, f"loo_median_abs_{st}_m"], era=st)
        rn.add(f"loo_bias_{st}_m", sel.set_index("drift").loc[chosen, f"loo_bias_{st}_m"], era=st)
    rn.add("n_coastal_wells", len(coastal_idx), unit="wells")

    phase(5, "The surfaces, wet, mean and dry")
    grids, ses = {}, {}
    tr = from_origin(x0, y1, res, res)
    loo_rows = []
    for st in STATES:
        S = Surface(heads[st], anchors, chosen, rasters, src, fixed[st])
        p, se, _ = S.predict(head_sea, txy, tD[chosen])
        G = np.full(GX.shape, np.nan); G[node] = p
        E = np.full(GX.shape, np.nan); E[node] = se
        grids[st], ses[st] = G, E
        for arr, path in ((G, out_01b_surface(st)), (E, out_01b_se(st))):
            with rasterio.open(path, "w", driver="GTiff", height=G.shape[0], width=G.shape[1], count=1,
                               dtype="float32", crs=C.SLACK_FLOW_CRS, transform=tr,
                               nodata=C.SLACK_FLOW_TIF_NODATA) as o:
                o.write(np.where(np.isfinite(arr), arr, C.SLACK_FLOW_TIF_NODATA).astype("float32"), 1)
            saved(path)
        e = S.loo(head_sea)
        for i, v in e.items():
            w = heads[st].iloc[i]
            loo_rows.append({"state": st, "well": w.well, "E": w.E, "N": w.N, "observed_m": w["head"],
                             "predicted_m": w["head"] + v, "error_m": v})
    _loo = pd.DataFrame(loo_rows)
    _loo.to_csv(OUT_01B_LOO, index=False); saved(OUT_01B_LOO)
    # T-108: the kriged network size the documents quote, per state.
    for _st, _g in _loo.groupby("state"):
        rn.add("n_wells_kriged", int(_g["well"].nunique()), unit="wells", era=str(_st),
               note="distinct wells in the leave-one-out frame (01b_02_loo_per_well.csv)")
    # 1.7.0 (emit-first, report9): the upper percentile of |LOO error| on the mean-state surface,
    # over the frame just written (01b_02), not the drift-selection pass
    _lm = _loo.loc[_loo["state"] == "mean", "error_m"].abs()
    rn.add(f"loo_p{C.SLACK_FLOW_LOO_PCTL}_abs_mean_m", float(np.percentile(_lm, C.SLACK_FLOW_LOO_PCTL)), era="mean",
           note=f"{C.SLACK_FLOW_LOO_PCTL}th percentile of absolute leave-one-out error, mean-state surface, "
                f"selected drift, over the {_lm.size} wells of 01b_02_loo_per_well.csv. report9 §4.9.5")
    # the radial fan starts at the highest dipwell in the wet state, not at the surface maximum,
    # which the ridge boundary would move onto the ridge
    wh = heads["wet"].loc[heads["wet"]["head"].idxmax()]
    high_xy = (float(wh.E), float(wh.N))
    rn.add("wet_high_E", high_xy[0], unit="m"); rn.add("wet_high_N", high_xy[1], unit="m")
    rn.add("wet_high_head_m", float(wh["head"]), era="wet", well=wh.well, note="highest dipwell, wet state")

    phase(6, "Head against the ground (T-66, on the kriged mean surface)")
    ref_ids = set(pd.read_csv(INT_WELLS_REFERENCE, index_col=0, nrows=1).columns.str.lower())
    _head_vs_dem(src, Z, dres, grids["mean"], GX, GY, node, heads["mean"], ref_ids, rn, no_fig)

    phase("6b", "LiDAR against the DGPS ground at the surveyed wells (T-181)")
    _lidar_vs_dgps(rn)

    phase(7, "The Sentinel check")
    s_range = (float(np.nanmin(s_cell[ever])), float(np.nanmax(s_cell[ever])))
    in_rng = M[(M >= s_range[0]) & (M <= s_range[1])]
    offs = []
    ex, ey, ez, es = CX[ever], CY[ever], zf[ever], s_cell[ever]
    for _, w in heads["mean"].iterrows():
        near = (np.hypot(ex - w.E, ey - w.N) <= C.SLACK_FLOW_BIAS_RADIUS_M) & np.isfinite(ez)
        if near.sum() < C.SLACK_FLOW_BIAS_MIN_CELLS or w.well not in lev.columns:
            continue
        obs = (w.ground + lev[w.well]).reindex(in_rng.index).dropna()
        if len(obs) < C.SLACK_FLOW_BIAS_MIN_MONTHS:
            continue
        pred = np.array([np.median(ez[near] + m - es[near]) for m in in_rng.reindex(obs.index)])
        offs.append(float(np.mean(pred - obs.values)))
    bias = float(np.median(offs)) if offs else 0.0
    info(f"cell-to-well offset {bias:.3f} m from {len(offs)} wells (D-165 measured 0.302 m independently)")
    rn.add("sentinel_offset_m", bias, note=f"median cell-minus-well head offset at {len(offs)} wells, in-range months")
    rn.add("sentinel_offset_wells", len(offs), unit="wells")
    m_wet = float(M.reindex(states["wet"]).mean())
    Hc = ez + m_wet - es - bias
    surf_c = bilinear(grids["wet"], x0 + res / 2, y1 - res / 2, res, ex, ey)
    diff = Hc - surf_c
    # a cell is tested only where a dipwell constrains the surface (SLACK_FLOW_WELL_SUPPORT_M)
    wset = heads["mean"]
    d_well = cKDTree(wset[["E", "N"]].values).query(np.column_stack([ex, ey]))[0]
    d_hwm = shapely.distance(coast, shapely.points(ex, ey))
    # terrain shadow at the lowest-sun scene of the D-178 winter fit
    man = pd.read_csv(SENTINEL_SCENE_MANIFEST, comment="#")
    man = man[man["winter"] & man["used_in_fit"] & ~man["excluded"]]
    lon_c, lat_c = Transformer.from_crs(C.SLACK_FLOW_CRS, C.SLACK_FLOW_LONLAT_CRS,
                                        always_xy=True).transform(area.centroid.x, area.centroid.y)
    el_s, az_s = sun_position(man["date"], lat_c, lon_c, C.SLACK_FLOW_S2_ACQ_UTC_H)
    lo_i = int(np.argmin(el_s))
    info(f"{len(man)} winter scenes: sun {el_s.min():.1f}-{el_s.max():.1f} deg high, azimuth "
         f"{az_s.min():.0f}-{az_s.max():.0f} deg; shadow cast at the lowest ({man['date'].iloc[lo_i]}, "
         f"{el_s[lo_i]:.1f} deg at {az_s[lo_i]:.0f} deg)")
    rn.add("shadow_sun_elevation_min_deg", float(el_s[lo_i]), unit="deg", note=f"scene {man['date'].iloc[lo_i]}")
    rn.add("shadow_sun_azimuth_deg", float(az_s[lo_i]), unit="deg")
    rn.add("shadow_sun_elevation_max_deg", float(el_s.max()), unit="deg")
    rn.add("shadow_winter_scenes", len(man), unit="scenes")
    shade = cast_shadow(Z, dres, float(az_s[lo_i]), float(el_s[lo_i]))
    gy_, gx_ = np.gradient(Z, dres)
    slope = np.degrees(np.arctan(np.hypot(gx_, gy_)))
    sh_c = cell_blocks(shade.astype(float), ever, rr0, cc0, kk, np.mean)[ever]
    sl_c = cell_blocks(slope, ever, rr0, cc0, kk, np.mean)[ever]
    _, iw = cKDTree(heads["wet"][["E", "N"]].values).query(np.column_stack([ex, ey]))
    near_wet = heads["wet"]["head"].values[iw]
    base_cls = np.where(~np.isfinite(diff), "no surface",
               np.where(d_well > C.SLACK_FLOW_WELL_SUPPORT_M, "unconstrained",
               np.where(np.abs(diff) <= C.SLACK_FLOW_SENTINEL_TOL_M, "consistent",
               np.where(diff > C.SLACK_FLOW_EXCESS_M, "above", "other"))))
    edge_slope = float(np.percentile(sl_c[base_cls == "consistent"], C.SLACK_FLOW_EDGE_SLOPE_PCTL))
    above = base_cls == "above"
    cls = base_cls.astype(object)                             # labels longer than the base ones
    cls[above & (sh_c > C.SLACK_FLOW_SHADOW_FRAC)] = "shadow"
    cls[(cls == "above") & (ez <= near_wet)] = "reached by well"
    cls[(cls == "above") & (sl_c > edge_slope)] = "floor edge"
    cls[cls == "above"] = "unexplained"
    rn.add("edge_slope_deg", edge_slope, unit="deg",
           note=f"{C.SLACK_FLOW_EDGE_SLOPE_PCTL}th percentile of the consistent cells' mean slope")
    chk = pd.DataFrame({"E": ex, "N": ey, "floor_m": ez, "h_wet_floor": es, "implied_head_m": Hc,
                        "surface_m": surf_c, "difference_m": diff, "d_well_m": d_well, "d_hwm_m": d_hwm,
                        "shadow_frac": sh_c, "slope_deg": sl_c, "nearest_well": heads["wet"]["well"].values[iw],
                        "nearest_well_wet_m": near_wet, "class": cls})
    chk.to_csv(OUT_01B_SENTINEL_CHECK, index=False); saved(OUT_01B_SENTINEL_CHECK)
    ok = np.isfinite(diff)
    for c in ("consistent", "unconstrained", "other", "shadow", "reached by well", "floor edge", "unexplained"):
        share = float((cls[ok] == c).mean())
        result(f"cells {c}", f"{share:.3f} of {ok.sum()}")
        rn.add(f"sentinel_share_{c.replace(' ', '_')}", share, unit="",
               note=f"share of {ok.sum()} ever-wet cells with a surface")
        rn.add(f"sentinel_cells_{c.replace(' ', '_')}", int((cls[ok] == c).sum()), unit="cells")
    # 1.3.0 (T-96): report9 §4.8.5 quotes the denominator and the four "above" classes together
    n_above = int((base_cls[ok] == "above").sum())
    rn.add("sentinel_cells_tested", int(ok.sum()), unit="cells",
           note="ever-wet cells with a surface (class other than 'no surface'); the denominator of every sentinel_share_*")
    rn.add("sentinel_cells_above_excess", n_above, unit="cells",
           note=f"cells with a well within {C.SLACK_FLOW_WELL_SUPPORT_M:g} m implying a water table more than "
                f"{C.SLACK_FLOW_EXCESS_M:g} m above the surface: shadow + reached by well + floor edge + unexplained")
    rn.add("sentinel_share_above_excess", float(n_above / ok.sum()) if ok.sum() else np.nan, unit="",
           note=f"sentinel_cells_above_excess as a share of the {ok.sum()} cells with a surface")
    above_all = ok & (diff > C.SLACK_FLOW_EXCESS_M)
    rn.add("sentinel_above_share_unsupported", float((d_well[above_all] > C.SLACK_FLOW_WELL_SUPPORT_M).mean()), unit="",
           note=f"of cells more than {C.SLACK_FLOW_EXCESS_M:g} m above the surface, the share with no well within "
                f"{C.SLACK_FLOW_WELL_SUPPORT_M} m")

    phase(8, "Coastal check")
    _coastal_check(heads, coast, chk, rn)

    phase(9, "Arrows and slack directions")
    sub = C.SLACK_FLOW_ARROW_GRID_M // res
    arrows = {}
    for st in STATES:
        u, v = grad_field(grids[st], res)
        g = np.hypot(u, v)
        rs, cs = np.meshgrid(np.arange(sub // 2, GX.shape[0], sub), np.arange(sub // 2, GX.shape[1], sub), indexing="ij")
        rs, cs = rs.ravel(), cs.ravel()
        m = node[rs, cs] & np.isfinite(g[rs, cs]) & (g[rs, cs] > C.SLACK_FLOW_MIN_GRADIENT)
        arrows[st] = pd.DataFrame({"E": GX[rs[m], cs[m]], "N": GY[rs[m], cs[m]], "u": u[rs[m], cs[m]],
                                   "v": v[rs[m], cs[m]], "grad": g[rs[m], cs[m]]})
        arrows[st]["az"] = az_of(arrows[st].u, arrows[st].v)
        rn.add(f"arrows_{st}", len(arrows[st]), unit="arrows", era=st)
        rn.add(f"median_gradient_{st}", float(arrows[st]["grad"].median()), unit="m/m", era=st)
    keep_cells = ever & np.isfinite(zf)
    keep_cells[ever] &= ~np.isin(cls, ["shadow", "floor edge", "unexplained"])
    lab, n = label(keep_cells, structure=np.ones((3, 3)))
    sizes = np.bincount(lab.ravel())
    slack_rows = []
    fields = {st: grad_field(grids[st], res) for st in STATES}
    for sid in range(1, n + 1):
        if sizes[sid] < C.SLACK_FLOW_MIN_SLACK_CELLS:
            continue
        mm = lab == sid
        sx, sy = CX[mm], CY[mm]
        rec = {"slack": sid, "E": float(sx.mean()), "N": float(sy.mean()), "cells": int(mm.sum())}
        for st in STATES:
            u, v = fields[st]
            uu = bilinear(u, x0 + res / 2, y1 - res / 2, res, sx, sy)
            vv = bilinear(v, x0 + res / 2, y1 - res / 2, res, sx, sy)
            okk = np.isfinite(uu) & np.isfinite(vv)
            if not okk.any():
                rec[f"az_{st}"] = np.nan; rec[f"grad_{st}"] = np.nan; continue
            mu, mv = uu[okk].mean(), vv[okk].mean()
            rec[f"az_{st}"] = float(az_of(mu, mv)); rec[f"grad_{st}"] = float(np.hypot(uu[okk], vv[okk]).mean())
        rec["turn_wet_dry_deg"] = float(ang_diff(rec["az_wet"], rec["az_dry"]))
        rec["turn_flag"] = bool(rec["turn_wet_dry_deg"] > C.SLACK_FLOW_TURN_DEG)
        slack_rows.append(rec)
    slacks = pd.DataFrame(slack_rows)
    slacks.to_csv(OUT_01B_SLACK_DIRECTIONS, index=False); saved(OUT_01B_SLACK_DIRECTIONS)
    rn.add("n_slacks", len(slacks), unit="slacks", note="connected ever-wet cells passing the Sentinel check")
    rn.add("slacks_turning", int(slacks["turn_flag"].sum()), unit="slacks",
           note=f"wet-to-dry direction change > {C.SLACK_FLOW_TURN_DEG:g} deg")
    rn.add("median_turn_wet_dry_deg", float(slacks["turn_wet_dry_deg"].median()), unit="deg")
    rn.add("n_slacks_with_turn", int(slacks["turn_wet_dry_deg"].notna().sum()), unit="slacks",
           note="slacks with a direction in both the wet and the dry state (turn_wet_dry_deg defined); "
                "the base of slacks_turning and median_turn_wet_dry_deg. report9 §4.9.5")
    rn.add("n_slacks_turn_over_report_deg",
           int((slacks["turn_wet_dry_deg"] > C.SLACK_FLOW_TURN_REPORT_DEG).sum()), unit="slacks",
           era=f"{C.SLACK_FLOW_TURN_REPORT_DEG:g} deg",
           note=f"slacks whose wet-to-dry direction change exceeds SLACK_FLOW_TURN_REPORT_DEG "
                f"({C.SLACK_FLOW_TURN_REPORT_DEG:g} deg), of n_slacks_with_turn. report9 §4.9.5")

    phase(10, "Sensitivity")
    base_u, base_v = fields["mean"]
    coast_node = np.array([coast.distance(Point(e, n)) <= C.SLACK_FLOW_COASTAL_WELL_M for e, n in txy])
    Cn = np.zeros(GX.shape, bool); Cn[node] = coast_node
    sens = []
    fx = fixed["mean"]
    runs = [("head 0 m", chosen, 0.0, fx), ("head mean tide level", chosen, tide["MTL"], fx),
            ("head midpoint", chosen, mid, fx), ("head MHW", chosen, tide["MHW"], fx)]
    if runner:
        runs.append((f"runner-up drift {runner}", runner,
                     float(sel.set_index('drift').loc[runner, 'coastal_head_used_m']), fx))
    others = [p_ for p_ in kept if p_[0] != "ridge line"]
    for dz in C.SLACK_FLOW_RIDGE_DEPTH_SENS_M:
        ridge_dz = ("ridge line", ridge_xy, {st: ridge_ground - dz for st in STATES})
        runs.append((f"ridge line {dz:g} m below ground", chosen, head_sea, fixed_of(others + [ridge_dz], "mean")))
    runs.append(("no landward boundary", chosen, head_sea, None))
    base_az = az_of(base_u, base_v)
    mask_g = node & (np.hypot(base_u, base_v) > C.SLACK_FLOW_MIN_GRADIENT)
    for name, d, h, fxr in runs:
        S = Surface(heads["mean"], anchors, d, rasters, src, fxr)
        p, _, _ = S.predict(h, txy, tD[d])
        G = np.full(GX.shape, np.nan); G[node] = p
        u, v = grad_field(G, res)
        dd = ang_diff(az_of(u, v), base_az)
        row = {"run": name, "drift": d, "coastal_head_m": h,
               "median_angle_change_deg": float(np.nanmedian(dd[mask_g])),
               "median_angle_change_coastal_deg": float(np.nanmedian(dd[mask_g & Cn])) if (mask_g & Cn).any() else np.nan}
        turned = 0
        for _, sl in slacks.iterrows():
            mm = lab == sl.slack
            uu = bilinear(u, x0 + res / 2, y1 - res / 2, res, CX[mm], CY[mm])
            vv = bilinear(v, x0 + res / 2, y1 - res / 2, res, CX[mm], CY[mm])
            okk = np.isfinite(uu) & np.isfinite(vv)
            if okk.any() and ang_diff(az_of(uu[okk].mean(), vv[okk].mean()), sl["az_mean"]) > C.SLACK_FLOW_TURN_DEG:
                turned += 1
        row["share_slacks_turning"] = turned / max(len(slacks), 1)
        sens.append(row)
        result(name, f"median arrow change {row['median_angle_change_deg']:.1f} deg "
               f"(coastal {row['median_angle_change_coastal_deg']:.1f}); slacks turning {row['share_slacks_turning']:.3f}")
    pd.DataFrame(sens).to_csv(OUT_01B_SENSITIVITY, index=False); saved(OUT_01B_SENSITIVITY)
    for r in sens:
        key = r["run"].replace(" ", "_").replace("-", "_")
        rn.add(f"sens_{key}_angle_deg", r["median_angle_change_deg"], unit="deg")

    phase(11, "Transects")
    wells_all = heads["mean"].reset_index(drop=True)
    series, fan, merged = choose_transects(coast, area, wells_all, high_xy)
    for nm, a0, a1 in C.SLACK_FLOW_EXTRA_TRANSECTS:
        ln = LineString([a0, a1]); idx, _ = wells_on(ln, wells_all)
        series.append({"kind": f"named: {nm}", "line": ln, "az": float(az_of(a1[0] - a0[0], a1[1] - a0[1])),
                       "start": a0, "idx": idx})
    rows_t, prof = [], []
    all_t = [(f"C{i + 1}", t) for i, t in enumerate(series)] + [(f"R{t['az']}", {**t, "kind": "radial"}) for t in fan]
    for tid, t in all_t:
        ln = t["line"]; idx = t.get("idx", [])
        anchor = ln.coords[0]              # where the transect was built from: the coast (C) or the high (R)
        if ln.coords[0][0] > ln.coords[-1][0]:
            ln = LineString(ln.coords[::-1])   # every profile reads west to east (Martin, 2026-09-27)
        rows_t.append({"transect": tid, "kind": t["kind"], "E0": ln.coords[0][0], "N0": ln.coords[0][1],
                       "E1": ln.coords[-1][0], "N1": ln.coords[-1][1], "anchor_E": anchor[0], "anchor_N": anchor[1],
                       "azimuth_deg": t["az"], "length_m": ln.length,
                       "n_wells": len(idx), "wells": " ".join(wells_all.loc[idx, "well"])})
        d = np.arange(0, ln.length, C.SLACK_FLOW_TRANSECT_STEP_M)
        px = np.array([ln.interpolate(q).x for q in d]); py = np.array([ln.interpolate(q).y for q in d])
        pr = {"transect": tid, "distance_m": d, "E": px, "N": py, "ground_m": sample(src, Z, px, py)}
        for st in STATES:
            pr[f"{st}_m"] = bilinear(grids[st], x0 + res / 2, y1 - res / 2, res, px, py)
            pr[f"{st}_se_m"] = bilinear(ses[st], x0 + res / 2, y1 - res / 2, res, px, py)
        prof.append(pd.DataFrame(pr))
    tdf = pd.DataFrame(rows_t)
    tdf["spacing_to_next_m"] = np.nan
    ser = tdf[tdf.kind.str.startswith("coast")].copy()
    if len(ser) > 1:
        ptsS = [Point(r.anchor_E, r.anchor_N) for r in ser.itertuples()]
        proj = np.array([coast.project(p) for p in ptsS]); o = np.argsort(proj)
        for a_, b_ in zip(o, o[1:]):
            tdf.loc[ser.index[a_], "spacing_to_next_m"] = proj[b_] - proj[a_]
    tdf.to_csv(OUT_01B_TRANSECTS, index=False); saved(OUT_01B_TRANSECTS)
    pd.concat(prof).to_csv(OUT_01B_TRANSECT_PROFILES, index=False); saved(OUT_01B_TRANSECT_PROFILES)
    reached = set(sum([t.get("idx", []) for _, t in all_t], []))
    unreached = sorted(set(wells_all.index) - reached)
    rn.add("n_coast_normal_transects", int(tdf.kind.str.startswith("coast").sum()), unit="transects")
    rn.add("radial_merged", bool(merged), unit="")
    rn.add("wells_on_transects", len(reached), unit="wells")
    rn.add("wells_on_no_transect", len(unreached), unit="wells", note=" ".join(wells_all.loc[unreached, "well"]))
    result("transects", f"{int(tdf.kind.str.startswith('coast').sum())} coast-normal "
           f"({'one merged radial' if merged else 'no radial merged'}), {len(fan)} radial; "
           f"{len(reached)} wells covered, {len(unreached)} not")

    phase(12, "KML")
    to_ll = Transformer.from_crs(C.SLACK_FLOW_CRS, C.SLACK_FLOW_LONLAT_CRS, always_xy=True)
    for st in STATES:
        pm = []
        a = arrows[st]
        hf, hr = C.SLACK_FLOW_ARROW_HEAD_FRAC, C.SLACK_FLOW_ARROW_HEAD_RAD
        for r, ln_ in zip(a.itertuples(), arrow_length(a.grad)):
            ux, uy = r.u / r.grad, r.v / r.grad
            x_1, y_1 = r.E + ux * ln_, r.N + uy * ln_
            hx1, hy1 = x_1 - ln_ * hf * (ux * np.cos(hr) - uy * np.sin(hr)), y_1 - ln_ * hf * (uy * np.cos(hr) + ux * np.sin(hr))
            hx2, hy2 = x_1 - ln_ * hf * (ux * np.cos(-hr) - uy * np.sin(-hr)), y_1 - ln_ * hf * (uy * np.cos(-hr) + ux * np.sin(-hr))
            pts = [to_ll.transform(*q) for q in ((r.E, r.N), (x_1, y_1), (hx1, hy1), (x_1, y_1), (hx2, hy2))]
            coords = " ".join(f"{q[0]:.7f},{q[1]:.7f},0" for q in pts)
            pm.append(f"<Placemark><name>{r.az:.0f} deg</name><LineString><coordinates>{coords}</coordinates></LineString></Placemark>")
        _kml(out_01b_kml(st), pm, f"Groundwater flow arrows, {st} state (Script 01b)"); saved(out_01b_kml(st))
    pm = []
    per = chk[chk["class"].isin(["shadow", "reached by well", "floor edge", "unexplained"])]
    for e_, n_, d_, k_ in zip(per.E, per.N, per.difference_m, per["class"]):
        x_, y_ = to_ll.transform(e_, n_)
        pm.append(f"<Placemark><name>{k_}: +{d_:.2f} m</name><Point><coordinates>{x_:.7f},{y_:.7f},0</coordinates></Point></Placemark>")
    _kml(OUT_01B_KML_UNEXPLAINED, pm, "Sentinel wetness the aquifer does not explain (Script 01b)"); saved(OUT_01B_KML_UNEXPLAINED)

    if not no_fig:
        phase(13, "Figures")
        _figures(src, Z, area, coast, grids, ses, arrows, heads, slacks, chk, sel, chosen, head_sea, tdf,
                 pd.concat(prof), series, fan, wells_all, high_xy, x0, y1, res, GX, GY,
                 ridge_xy if ridge_line_kept else None, river_xy if "river" in kept_names else None,
                 rw_xy if f"ridge well {rw}" in kept_names else None,
                 lake_xy if "lake" in kept_names else None)
        _figure_coastal(chk, area)

    rn.save(OUT_01B_REPORT_NUMBERS); saved(OUT_01B_REPORT_NUMBERS)
    done(SCRIPT_ID)
    return 0


def _dem_samples(path, x, y) -> dict:
    """Each LIDAR_DGPS_SAMPLERS value of the DEM at path at the points: bilinear between pixel centres, the
    nearest pixel, and the median of a LIDAR_DGPS_WINDOW_CELLS-square window about the nearest pixel (NaN-aware;
    NaN where the window holds no value). Points off the raster are NaN."""
    with rasterio.open(path) as d:
        A = d.read(1).astype(float)
        if d.nodata is not None and np.isfinite(d.nodata):
            A[A == d.nodata] = np.nan
        left, top, res = d.bounds.left, d.bounds.top, float(d.res[0])
    x, y = np.asarray(x, float), np.asarray(y, float)
    out = {"bilinear": bilinear(A, left + res / 2, top - res / 2, res, x, y)}
    r = np.floor((top - y) / res).astype(int); c = np.floor((x - left) / res).astype(int)
    ok = (r >= 0) & (r < A.shape[0]) & (c >= 0) & (c < A.shape[1])
    out["nearest"] = np.where(ok, A[np.clip(r, 0, A.shape[0] - 1), np.clip(c, 0, A.shape[1] - 1)], np.nan)
    h = C.LIDAR_DGPS_WINDOW_CELLS // 2
    med = np.full(len(x), np.nan)
    for i in np.flatnonzero(ok):
        win = A[max(0, r[i] - h):r[i] + h + 1, max(0, c[i] - h):c[i] + h + 1]
        if np.isfinite(win).any():
            med[i] = float(np.nanmedian(win))
    out["median3"] = med
    return out


def _diff_stats(d: pd.Series, wells: pd.Series) -> dict:
    """n, bias (mean), median, SD (ddof 1), RMSE, the shares within LIDAR_DGPS_WITHIN_M and the worst well."""
    ok = d.notna()
    d, wells = d[ok], wells[ok]
    if not len(d):
        return {"n": 0}
    k = int(np.argmax(np.abs(d.values)))
    st = {"n": int(len(d)), "bias_m": float(d.mean()), "median_m": float(d.median()),
          "sd_m": float(d.std(ddof=1)) if len(d) > 1 else np.nan, "rmse_m": float(np.sqrt((d ** 2).mean())),
          "worst_m": float(d.values[k]), "worst_well": str(wells.values[k])}
    for t in C.LIDAR_DGPS_WITHIN_M:
        st[f"within_{int(round(t * 100)):03d}"] = float((d.abs() <= t).mean())
    return st


def _lidar_vs_dgps(rn) -> None:
    """T-181 (J-58): the LiDAR DTM sampled at the wells whose ground is the DGPS survey, against that ground.

    The design is Martin's (q-2026-12-06-t181-lidar, q-2026-12-07-01b-lidar-design; config LIDAR_DGPS_*): the
    Welsh Government 2020-22 DTM at 10 m is the headline, newborough_dem.tif (2 m) the second row; bilinear the
    headline sampling, nearest and the 3x3 median the sensitivity rows; all wells, open and forest (01_locations
    in_forest); every well over LIDAR_DGPS_OUTLIER_M listed by name and the statistics given with and without
    them. Difference = DEM - DGPS_Ground_Elev. DEM_Ground_Elev is never read: it is DGPS + upstand at most
    surveyed wells (D-182), the withdrawn T-172 artefact. The 2010 survey against the flight dates is stated as
    keyed numbers and not corrected for.

    Keys: the headline (WG, bilinear, outliers in) as lidar_dgps_<stat>[_open|_forest]; every other
    DEM x sampling x group x (in/out) cell as lidar_dgps_<dem>_<sampler>_<group>_<in|out>_<stat>, each cell once.
    """
    el = pd.read_csv(INT_WELL_ELEVATIONS)
    loc = pd.read_csv(INT_LOCATIONS, usecols=["Name", "in_forest"])
    src_ = el["ground_source"].astype(str).str.strip().str.lower()
    w = el[src_.eq(C.LIDAR_DGPS_GROUND_SOURCE) & el["DGPS_Ground_Elev"].notna()].copy()
    w = w.merge(loc, on="Name", how="left", validate="one_to_one")
    if w["in_forest"].isna().any():
        raise ValueError(f"wells with no in_forest flag in 01_locations.csv: {sorted(w.loc[w.in_forest.isna(), 'Name'])}")
    w["in_forest"] = w["in_forest"].astype(bool)
    left_out = el[el["DGPS_Ground_Elev"].notna() & ~src_.eq(C.LIDAR_DGPS_GROUND_SOURCE)]["Name"].tolist()
    info(f"{len(w)} wells with ground_source {C.LIDAR_DGPS_GROUND_SOURCE!r} ({int(w.in_forest.sum())} forest); "
         f"{len(left_out)} with a DGPS value but a LiDAR ground by design, not admitted (D-165): {', '.join(left_out)}")
    tiles = pd.read_csv(DATA_DEM_WIDE_10M_TILES, dtype={"survey_date": str})
    tiles["survey_date"] = pd.to_datetime(tiles["survey_date"], format="%Y%m%d")
    w["wg_tile"] = (w.E // 1000).astype(int).astype(str) + "_" + (w.N // 1000).astype(int).astype(str)
    tdate = dict(zip(tiles.tile_e_km.astype(str) + "_" + tiles.tile_n_km.astype(str), tiles.survey_date))
    w["wg_flight_date"] = w["wg_tile"].map(tdate)
    if w["wg_flight_date"].isna().any():
        raise ValueError(f"wells under no listed WG tile: {sorted(w.loc[w.wg_flight_date.isna(), 'Name'])}")
    paths_ = {"wg": DATA_DEM_WIDE_10M, "nrw": DATA_DEM}
    for dem in C.LIDAR_DGPS_DEMS:
        if not paths_[dem].exists():
            raise FileNotFoundError(f"{paths_[dem]} missing (the WG DTM is in the private repository; "
                                    "tools/build_wide_dem.py rebuilds it)")
        smp = _dem_samples(paths_[dem], w.E.values, w.N.values)
        for sm in C.LIDAR_DGPS_SAMPLERS:
            w[f"{dem}_{sm}_m"] = smp[sm]
            w[f"{dem}_{sm}_diff_m"] = w[f"{dem}_{sm}_m"] - w["DGPS_Ground_Elev"]
    hd = f"{C.LIDAR_DGPS_DEMS[0]}_{C.LIDAR_DGPS_SAMPLERS[0]}_diff_m"
    diff_cols = [f"{d}_{s}_diff_m" for d in C.LIDAR_DGPS_DEMS for s in C.LIDAR_DGPS_SAMPLERS]
    # a well is an outlier on a cell's own differences; the per-well flag names the headline and any other row
    w["outlier_headline"] = w[hd].abs() > C.LIDAR_DGPS_OUTLIER_M
    w["outlier_in_rows"] = [";".join(c[:-len("_diff_m")] for c in diff_cols if abs(r[c]) > C.LIDAR_DGPS_OUTLIER_M)
                            for _, r in w.iterrows()]
    out = w[["Name", "E", "N", "in_forest", "DGPS_Ground_Elev", "wg_tile", "wg_flight_date"]
            + [c for d in C.LIDAR_DGPS_DEMS for s in C.LIDAR_DGPS_SAMPLERS for c in (f"{d}_{s}_m", f"{d}_{s}_diff_m")]
            + ["outlier_headline", "outlier_in_rows"]].rename(columns={"DGPS_Ground_Elev": "dgps_ground_m"})
    out["wg_flight_date"] = out["wg_flight_date"].dt.strftime("%Y-%m-%d")
    out = out.sort_values(hd, key=lambda s: -s.abs()).reset_index(drop=True)
    out.to_csv(OUT_01B_LIDAR_VS_DGPS, index=False, float_format="%.4f"); saved(OUT_01B_LIDAR_VS_DGPS)

    groups = {"all": np.ones(len(w), bool), "open": ~w.in_forest.values, "forest": w.in_forest.values}
    stat_unit = {"n": "wells", "bias_m": "m", "median_m": "m", "sd_m": "m", "rmse_m": "m", "worst_m": "m"}
    stat_unit.update({f"within_{int(round(t * 100)):03d}": "share" for t in C.LIDAR_DGPS_WITHIN_M})
    dem_name = {"wg": "WG LiDAR DTM 2020-22, 10 m (lidar_wg_2020_22_10m.tif)", "nrw": "NRW LiDAR DTM, 2 m (newborough_dem.tif)"}
    for dem in C.LIDAR_DGPS_DEMS:
        for sm in C.LIDAR_DGPS_SAMPLERS:
            col = f"{dem}_{sm}_diff_m"
            far = w[col].abs() > C.LIDAR_DGPS_OUTLIER_M
            for g, gm in groups.items():
                for io in ("in", "out"):
                    m = gm & (np.ones(len(w), bool) if io == "in" else ~far.values)
                    st = _diff_stats(w.loc[m, col], w.loc[m, "Name"])
                    head = (dem, sm, io) == (C.LIDAR_DGPS_DEMS[0], C.LIDAR_DGPS_SAMPLERS[0], "in")
                    note = (f"{dem_name[dem]}, {sm} sample, minus the DGPS ground ({C.LIDAR_DGPS_SURVEY_YEAR}); "
                            f"{g} wells, |difference| > {C.LIDAR_DGPS_OUTLIER_M:g} m {'included' if io == 'in' else 'excluded'}"
                            + ("; the headline" if head else ""))
                    for k, u in stat_unit.items():
                        key = (f"lidar_dgps_{k}" + ("" if g == "all" else f"_{g}") if head
                               else f"lidar_dgps_{dem}_{sm}_{g}_{io}_{k}")
                        rn.add(key, st.get(k, np.nan), unit=u, era=g,
                               well=st.get("worst_well", "") if k == "worst_m" else "", note=note)
                    if (sm, g, io) == ("bilinear", "all", "in") or head:
                        result(f"{dem} {sm} {g} {io}",
                               f"n {st['n']}, bias {st['bias_m']:+.3f}, median {st['median_m']:+.3f}, SD {st['sd_m']:.3f}, "
                               f"RMSE {st['rmse_m']:.3f} m; within 0.15 {st['within_015']:.0%}, 0.30 {st['within_030']:.0%}; "
                               f"worst {st['worst_well']} {st['worst_m']:+.2f} m")
    # the outliers, by name, on the headline row
    far = w[w["outlier_headline"]].sort_values(hd, key=lambda s: -s.abs())
    rn.add("lidar_dgps_n_outliers", len(far), unit="wells",
           note=f"wells with |WG bilinear - DGPS| > {C.LIDAR_DGPS_OUTLIER_M:g} m (listed in 01b_15_lidar_vs_dgps.csv)")
    rn.add("lidar_dgps_n_outliers_forest", int(far.in_forest.sum()), unit="wells", note="of lidar_dgps_n_outliers, in the forest")
    rn.add("lidar_dgps_n_not_admitted", len(left_out), unit="wells",
           note="wells with a DGPS value whose pipeline ground is the LiDAR by design (D-165, GEOMETRY_ARCHITECTURE_SPEC): "
                + ", ".join(left_out))
    _upstand_check(w, groups, rn)
    # time: stated, not corrected
    fd = w["wg_flight_date"]
    rn.add("lidar_dgps_survey_year", C.LIDAR_DGPS_SURVEY_YEAR, unit="year", note="the DGPS survey (D-182, Martin)")
    rn.add("lidar_dgps_wg_flight_first", fd.min().strftime("%Y-%m-%d"), unit="date",
           note="earliest WG tile survey date under the admitted wells (lidar_wg_2020_22_tiles.csv)")
    rn.add("lidar_dgps_wg_flight_last", fd.max().strftime("%Y-%m-%d"), unit="date",
           note="latest WG tile survey date under the admitted wells")
    rn.add("lidar_dgps_wg_n_tiles", int(w["wg_tile"].nunique()), unit="tiles", note="1 km WG tiles under the admitted wells")
    rn.add("lidar_dgps_gap_years_min", int(fd.min().year - C.LIDAR_DGPS_SURVEY_YEAR), unit="years",
           note="earliest WG flight year minus the DGPS survey year; stated, not corrected for")
    rn.add("lidar_dgps_gap_years_max", int(fd.max().year - C.LIDAR_DGPS_SURVEY_YEAR), unit="years",
           note="latest WG flight year minus the DGPS survey year; stated, not corrected for")
    rn.add("lidar_dgps_outlier_threshold_m", C.LIDAR_DGPS_OUTLIER_M, note="config.LIDAR_DGPS_OUTLIER_M")
    for t in C.LIDAR_DGPS_WITHIN_M:
        rn.add(f"lidar_dgps_within_{int(round(t * 100)):03d}_threshold_m", t, note="config.LIDAR_DGPS_WITHIN_M")
    if len(far):
        warn(f"{len(far)} wells beyond {C.LIDAR_DGPS_OUTLIER_M:g} m on the headline row: "
             + ", ".join(f"{r['Name']} {r[hd]:+.2f}" for _, r in far.iterrows()))


def _upstand_check(w: pd.DataFrame, groups: dict, rn) -> None:
    """J-60 (T-181): is the DEM - DGPS offset the pipe upstand? Martin (q-2026-12-07-t181-upstand) asked for the
    check keyed. For each group (all, open, forest; outliers in) the upstand's spread, and for each DEM on the
    headline sampler (bilinear) the Pearson r between a well's Upstand_m (01_well_elevations.csv) and its
    DEM - DGPS difference, and the SD of (difference - upstand) beside the SD of the difference already keyed.
    If the offset were the upstand, r would be strongly positive and subtracting the upstand would narrow the
    scatter.

    Keys: lidar_dgps_upstand_<group>_{n,mean_m,median_m,min_m,max_m,n_estimated};
    lidar_dgps_upstand_<dem>_<group>_{r,resid_sd_m}."""
    el = pd.read_csv(INT_WELL_ELEVATIONS, usecols=["Name", "Upstand_m", "Upstand_Estimated"])
    u = w[["Name"]].merge(el, on="Name", how="left", validate="one_to_one")
    up = u["Upstand_m"].to_numpy(float)
    est = u["Upstand_Estimated"].astype(str).str.strip().str.lower().isin(["true", "1", "yes"]).to_numpy()
    sm = C.LIDAR_DGPS_SAMPLERS[0]
    for g, gm in groups.items():
        m = gm & np.isfinite(up)
        x = up[m]
        note = f"pipe upstand (01_well_elevations.csv Upstand_m) at the {g} DGPS-ground wells of phase 6b"
        rn.add(f"lidar_dgps_upstand_{g}_n", int(m.sum()), unit="wells", era=g, note=note)
        rn.add(f"lidar_dgps_upstand_{g}_n_estimated", int(est[m].sum()), unit="wells", era=g,
               note=note + "; of these, Upstand_Estimated true")
        for k, f in (("mean_m", np.mean), ("median_m", np.median), ("min_m", np.min), ("max_m", np.max)):
            rn.add(f"lidar_dgps_upstand_{g}_{k}", float(f(x)) if len(x) else np.nan, unit="m", era=g, note=note)
        for dem in C.LIDAR_DGPS_DEMS:
            d = w[f"{dem}_{sm}_diff_m"].to_numpy(float)
            ok = m & np.isfinite(d)
            r = float(np.corrcoef(up[ok], d[ok])[0, 1]) if ok.sum() > 2 else np.nan
            res_sd = float(np.std(d[ok] - up[ok], ddof=1)) if ok.sum() > 1 else np.nan
            dn = f"{dem.upper()} {sm} DEM - DGPS, {g} wells, outliers included"
            rn.add(f"lidar_dgps_upstand_{dem}_{g}_r", r, unit="", era=g,
                   note=f"Pearson r, upstand against {dn} (n {int(ok.sum())})")
            rn.add(f"lidar_dgps_upstand_{dem}_{g}_resid_sd_m", res_sd, unit="m", era=g,
                   note=f"SD (ddof 1) of ({dn}) minus the upstand; beside the SD of the difference itself")
            result(f"upstand {dem} {g}", f"n {int(ok.sum())}, upstand mean {np.mean(up[ok]):.3f} m, r {r:+.3f}, "
                                         f"SD {np.std(d[ok], ddof=1):.3f} -> {res_sd:.3f} m less the upstand")


def _fit_line(x, y):
    """OLS of y on x over the finite pairs: (slope, intercept, r, n)."""
    ok = np.isfinite(x) & np.isfinite(y)
    x, y = x[ok], y[ok]
    if len(x) < 3:
        return np.nan, np.nan, np.nan, int(len(x))
    slope, intercept = np.polyfit(x, y, 1)
    return float(slope), float(intercept), float(np.corrcoef(x, y)[0, 1]), int(len(x))


def _head_vs_dem(src, Z, dres, H, GX, GY, node, wells_mean, ref_ids, rn, no_fig) -> None:
    """T-66, re-based on the kriged mean-state surface (was Script 20's Delaunay surface).

    (a) The surface against the LiDAR DEM, node by node inside the convex hull of the
        reference network, the DEM smoothed by a square mean filter of each width in
        HEAD_DEM_SMOOTHING_M (0 = native). The median nearest-well spacing is emitted:
        the surface cannot carry relief finer than the network resolves.
    (b) Mean head at the reference wells against their surveyed ground. NOT the
        topographic control: dipwells stand on slack floors cut to the water table
        (Ranwell, 1959), so at the wells the ground follows the water table.
    """
    from scipy.spatial import Delaunay                          # noqa: PLC0415
    ref = wells_mean[wells_mean.well.isin(ref_ids)]
    inside = node & np.isfinite(H) & (Delaunay(ref[["E", "N"]].values).find_simplex(
        np.c_[GX.ravel(), GY.ravel()]) >= 0).reshape(GX.shape)
    filled = np.where(np.isfinite(Z), Z, np.nanmean(Z))
    rows, sampled = [], {}
    for w in C.HEAD_DEM_SMOOTHING_M:
        arr = Z if w <= 0 else uniform_filter(filled, size=max(1, int(round(w / dres))))
        g = np.full(GX.shape, np.nan)
        g[inside] = sample(src, arr, GX[inside], GY[inside])
        sampled[w] = g
        slope, intercept, r, n = _fit_line(g[inside], H[inside])
        rows.append({"smoothing_m": int(w), "r": r, "slope": slope, "intercept_m": intercept, "n_nodes": n,
                     "sd_dem_m": float(np.nanstd(g[inside])), "sd_head_m": float(np.nanstd(H[inside]))})
    sweep = pd.DataFrame(rows)
    sweep.to_csv(OUT_01B_HEAD_VS_DEM, index=False); saved(OUT_01B_HEAD_VS_DEM)
    w_slope, w_int, w_r, w_n = _fit_line(ref["ground"].values, ref["head"].values)
    xy = ref[["E", "N"]].values
    d = np.sqrt(((xy[:, None, :] - xy[None, :, :]) ** 2).sum(-1)); np.fill_diagonal(d, np.inf)
    spacing = float(np.median(d.min(axis=1)))
    if C.HEAD_DEM_HEADLINE_SMOOTHING_M not in set(sweep["smoothing_m"]):
        raise ValueError(f"HEAD_DEM_HEADLINE_SMOOTHING_M={C.HEAD_DEM_HEADLINE_SMOOTHING_M} is not in "
                         f"HEAD_DEM_SMOOTHING_M {C.HEAD_DEM_SMOOTHING_M}")
    raw = sweep[sweep.smoothing_m == 0].iloc[0]
    hl = sweep[sweep.smoothing_m == C.HEAD_DEM_HEADLINE_SMOOTHING_M].iloc[0]
    note_a = (f"kriged mean-state water table against the LiDAR DEM at the {C.SLACK_FLOW_GRID_M} m grid nodes "
              "inside the convex hull of the reference network; DEM smoothed by a square mean filter of the "
              "stated width (0 = native). T-66, re-based on 01b (D-205).")
    rn.add("head_dem_r_raw", raw["r"], unit="", note=note_a)
    rn.add("head_dem_slope_raw", raw["slope"], unit="m/m", note=note_a)
    rn.add("head_dem_n_nodes", raw["n_nodes"], unit="nodes", note=note_a)
    rn.add("head_dem_headline_smoothing_m", C.HEAD_DEM_HEADLINE_SMOOTHING_M, unit="m",
           note="config.HEAD_DEM_HEADLINE_SMOOTHING_M")
    rn.add("head_dem_r_smoothed", hl["r"], unit="", note=note_a)
    rn.add("head_dem_slope_smoothed", hl["slope"], unit="m/m", note=note_a)
    note_b = ("mean-state head on surveyed ground at the reference wells: the slack-formation relation, "
              "not topographic control. T-66.")
    rn.add("wells_wt_ground_slope", w_slope, unit="m/m", note=note_b)
    rn.add("wells_wt_ground_intercept", w_int, unit="m", note=note_b)
    rn.add("wells_wt_ground_r", w_r, unit="", note=note_b)
    rn.add("wells_wt_ground_n", w_n, unit="wells", note=note_b)
    rn.add("well_spacing_median_m", spacing, unit="m",
           note="median nearest-neighbour spacing of the reference wells: the finest relief the surface can carry")
    # config's definition of the headline width: the first width in the sweep at or beyond which the
    # water table tracks the smoothed ground 1:1 (slope reaches 1)
    reach = sweep[sweep.slope >= 1.0]
    first = int(reach.smoothing_m.iloc[0]) if len(reach) else None
    rn.add("head_dem_first_width_slope_1_m", first if first is not None else np.nan, unit="m",
           note="first smoothing width at which the slope of water table on ground reaches 1")
    result("head vs DEM", f"raw r {raw['r']:.3f} slope {raw['slope']:.3f}; {C.HEAD_DEM_HEADLINE_SMOOTHING_M} m "
           f"r {hl['r']:.3f} slope {hl['slope']:.3f}; slope reaches 1 at {first} m; wells slope "
           f"{w_slope:.3f} r {w_r:.3f} n {w_n}; median spacing {spacing:.0f} m")
    if first != C.HEAD_DEM_HEADLINE_SMOOTHING_M:
        warn(f"on the kriged surface the slope first reaches 1 at {first} m, not at "
             f"HEAD_DEM_HEADLINE_SMOOTHING_M={C.HEAD_DEM_HEADLINE_SMOOTHING_M} m (also the smoothed-DEM drift "
             "width): for Martin")
    if no_fig:
        return
    import matplotlib                                          # noqa: PLC0415
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt                            # noqa: PLC0415
    from utils.render_utils import render_figure, apply_house_style  # noqa: PLC0415
    apply_house_style()
    FS_S = C.SLACK_FLOW_FONT_PT[0] - C.SLACK_FLOW_HEAD_DEM_FONT_DOWN   # a compact three-panel figure for a 160 mm page
    fig, axes = plt.subplots(1, 3, figsize=C.SLACK_FLOW_FIGSIZE_HEAD_DEM, constrained_layout=True)
    g0 = sampled[0][inside]; hq = H[inside]
    lo = float(np.floor(min(np.nanmin(hq), np.nanmin(g0))))
    hi = float(np.ceil(max(np.nanpercentile(g0, C.SLACK_FLOW_DEM_CLIP_PCTL), np.nanmax(hq)) + 1))
    for ax, w, tag in ((axes[0], 0, "a"), (axes[1], C.HEAD_DEM_HEADLINE_SMOOTHING_M, "b")):
        g = sampled[w][inside]; row = sweep[sweep.smoothing_m == w].iloc[0]
        ok = np.isfinite(g) & np.isfinite(hq)
        beyond = int((g[ok] > hi).sum())
        ax.hexbin(g[ok], hq[ok], gridsize=40, cmap="Greys", mincnt=1, bins="log", extent=(lo, hi, lo, hi),
                  linewidths=0.2)
        xx = np.array([lo, hi])
        ax.plot(xx, xx, color="k", lw=0.8, ls="--", label="1:1")
        ax.plot(xx, row["intercept_m"] + row["slope"] * xx, color="firebrick", lw=1.4,
                label=f"slope {row['slope']:.2f}, r {row['r']:.2f}")
        if w == 0:
            ax.scatter(ref["ground"], ref["head"], s=16, c="lime", edgecolors="k", lw=0.4, zorder=4,
                       label="reference wells")
            ax.plot(xx, w_int + w_slope * xx, color="dodgerblue", lw=1.0, ls=":",
                    label=f"wells: slope {w_slope:.2f}, r {w_r:.2f}")
        ax.set_xlim(lo, hi); ax.set_ylim(lo, hi); ax.set_aspect("equal")
        ax.set_xlabel("ground (m OD)", fontsize=FS_S)
        ax.set_ylabel("mean water table (m OD)" if w == 0 else "", fontsize=FS_S)
        ax.set_title(f"({tag}) " + ("native DEM" if w == 0 else f"DEM smoothed {w} m")
                     + (f" ({beyond} beyond axis)" if beyond else ""), fontsize=FS_S)
        ax.legend(fontsize=FS_S - 1, loc="upper left", framealpha=0.9); ax.tick_params(labelsize=FS_S - 1)
    ax = axes[2]
    xs = sweep["smoothing_m"].replace(0, dres).values
    ax.plot(xs, sweep["r"], marker="o", ms=4, color="k", label="r")
    ax.plot(xs, sweep["slope"], marker="s", ms=4, color="firebrick", label="slope")
    ax.axhline(1.0, color="grey", lw=0.6, ls=":")
    ax.axvline(spacing, color="dodgerblue", lw=1.0, ls="--", label=f"well spacing {spacing:.0f} m")
    ax.set_xscale("log"); ax.set_xlabel("smoothing width (m)", fontsize=FS_S)
    ax.set_ylabel("r, slope", fontsize=FS_S)
    ax.set_title("(c) by smoothing width", fontsize=FS_S); ax.legend(fontsize=FS_S - 1, loc="lower right")
    ax.tick_params(labelsize=FS_S - 1)
    render_figure(fig, OUT_01B_FIG_HEAD_VS_DEM); plt.close(fig)


CLASS_STYLE = {   # Sentinel cell classes: colour, legend label (display only)
    "consistent": ("#4393c3", "consistent (within {tol:g} m of the water table)"),
    "other": ("#bdbdbd", "between the thresholds"),
    "unconstrained": ("#fdae61", "no dipwell within {sup} m (not tested)"),
    "shadow": ("#6a3d9a", "over {pm:g} m above: terrain shadow, lowest winter sun"),
    "reached by well": ("#1b9e77", "over {pm:g} m above: nearest well reaches the floor"),
    "floor edge": ("#a6761d", "over {pm:g} m above: floor edge (slope over {edge})"),
    "unexplained": ("#e31a1c", "over {pm:g} m above, unexplained"),
}


def _class_label(k: str, edge: str = "") -> str:
    return CLASS_STYLE[k][1].format(tol=C.SLACK_FLOW_SENTINEL_TOL_M, sup=C.SLACK_FLOW_WELL_SUPPORT_M,
                                    pm=C.SLACK_FLOW_EXCESS_M, edge=edge)


def _partial_spearman(x, y, z):
    """Spearman correlation of x and y with z partialled out of both ranks (rho, p)."""
    rx, ry, rz = rankdata(x), rankdata(y), rankdata(z)
    ex_ = rx - np.polyval(np.polyfit(rz, rx, 1), rz)
    ey_ = ry - np.polyval(np.polyfit(rz, ry, 1), rz)
    r = spearmanr(ex_, ey_)
    return float(r[0]), float(r[1])


def _coastal_check(heads, coast, chk, rn) -> None:
    """Does the sea set the level at the coastal wells, and where does the Sentinel excess sit?

    1. Seasonal damping: the wet-minus-dry head against distance from the HWM, per
       sector, with ground height partialled out (and the reverse). A sea-controlled
       coastal well swings less than an inland one; a well held up by the dune alone
       need not. Nothing is extrapolated to the shoreline: the nearest well is well
       inland, and the shoreline head is not identified by the network.
    2. Perched cells (a well within SLACK_FLOW_WELL_SUPPORT_M) against their nearest
       well: the floor minus that well's wet-state head.
    3. The Sentinel-minus-kriged excess by distance from the HWM, split by well support.
    """
    w = heads["wet"].set_index("well")[["E", "N", "ground", "head"]].rename(columns={"head": "wet_m"})
    w = w.join(heads["dry"].set_index("well")["head"].rename("dry_m"))
    w = w.join(heads["mean"].set_index("well")["head"].rename("mean_m")).dropna(subset=["wet_m", "dry_m"])
    w["range_m"] = w.wet_m - w.dry_m
    w["d_hwm_m"] = shapely.distance(coast, shapely.points(w.E.values, w.N.values))
    w["sector"] = np.where(w.E < C.SLACK_FLOW_COAST_SECTOR_E, "south-west", "east")
    per = chk[chk["class"] == "unexplained"]
    if len(per):
        _, i = cKDTree(w[["E", "N"]].values).query(per[["E", "N"]].values)
        pw = per.assign(well=w.index[i]).groupby("well").agg(unexplained_cells=("E", "size"), unexplained_floor_m=("floor_m", "median"))
        w = w.join(pw)
    else:
        w["unexplained_cells"] = np.nan; w["unexplained_floor_m"] = np.nan
    w["unexplained_cells"] = w["unexplained_cells"].fillna(0).astype(int)
    w["unexplained_floor_minus_wet_m"] = w.unexplained_floor_m - w.wet_m
    w.reset_index().to_csv(OUT_01B_COASTAL_WELLS, index=False); saved(OUT_01B_COASTAL_WELLS)

    rows = []
    for name, m in (("south-west", w.sector == "south-west"), ("east", w.sector == "east"), ("all", w.sector != "")):
        s_ = w[m]
        if len(s_) < C.SLACK_FLOW_COAST_MIN_WELLS:
            warn(f"coastal check: {name} has {len(s_)} wells, not tested"); continue
        r1 = spearmanr(s_.range_m, s_.d_hwm_m)
        r2 = _partial_spearman(s_.range_m.values, s_.d_hwm_m.values, s_.ground.values)
        r3 = _partial_spearman(s_.range_m.values, s_.ground.values, s_.d_hwm_m.values)
        rows.append({"sector": name, "n_wells": len(s_), "nearest_well_to_hwm_m": float(s_.d_hwm_m.min()),
                     "rho_range_distance": float(r1[0]), "p_range_distance": float(r1[1]),
                     "partial_rho_distance_given_ground": r2[0], "p_distance_given_ground": r2[1],
                     "partial_rho_ground_given_distance": r3[0], "p_ground_given_distance": r3[1]})
        result(f"damping, {name}", f"rho {r1[0]:.3f} (p {r1[1]:.3g}); given ground {r2[0]:.3f} (p {r2[1]:.3g}); "
               f"ground given distance {r3[0]:.3f} (p {r3[1]:.3g}); n {len(s_)}")
        key = name.replace("-", "_")
        rn.add(f"damping_rho_{key}", float(r1[0]), unit="", note=f"Spearman, wet-dry range vs distance from HWM, n={len(s_)}")
        rn.add(f"damping_p_{key}", float(r1[1]), unit="")
        rn.add(f"damping_partial_rho_{key}", r2[0], unit="", note="ground height partialled out")
        rn.add(f"damping_partial_p_{key}", r2[1], unit="")
        rn.add(f"ground_partial_rho_{key}", r3[0], unit="", note="distance from HWM partialled out")
        rn.add(f"ground_partial_p_{key}", r3[1], unit="")
        rn.add(f"nearest_well_to_hwm_{key}_m", float(s_.d_hwm_m.min()), unit="m")
    pd.DataFrame(rows).to_csv(OUT_01B_COASTAL_TESTS, index=False); saved(OUT_01B_COASTAL_TESTS)
    # 1.7.0 (emit-first, report9): the inland end of the south-west damping gradient, the sector's
    # farthest well from the HWM (the nearest is nearest_well_to_hwm_south_west_m), in km
    _sw = w[w.sector == "south-west"]
    if len(_sw):
        _far = _sw.d_hwm_m.idxmax()
        rn.add("ceh14_d_hwm_km", float(_sw.loc[_far, "d_hwm_m"]) / 1000.0, unit="km", well=str(_far),
               note="distance from the high-water mark of the south-west sector's farthest well (01b_09 "
                    "d_hwm_m / 1000), the inland end of the wet-to-dry damping gradient. report9 §4.9.5")

    for name in ("south-west", "east"):
        pk = w[(w.unexplained_cells > 0) & (w.sector == name)]
        key = name.replace("-", "_")
        rn.add(f"unexplained_cells_{key}", int(pk.unexplained_cells.sum()), unit="cells")
        if len(pk):
            rn.add(f"unexplained_floor_minus_well_wet_{key}_m",
                   float(np.average(pk.unexplained_floor_minus_wet_m, weights=pk.unexplained_cells)), unit="m",
                   note="unexplained-cell floor minus the nearest well's wet-state head, cell-weighted mean")

    c = chk[np.isfinite(chk.difference_m)].copy()
    bins = np.arange(0, C.SLACK_FLOW_COAST_BIN_MAX_M + C.SLACK_FLOW_COAST_BIN_M, C.SLACK_FLOW_COAST_BIN_M)
    c["bin"] = pd.cut(c.d_hwm_m, bins)
    c["support"] = np.where(c.d_well_m <= C.SLACK_FLOW_WELL_SUPPORT_M, "well within support", "no well within support")
    ex_ = (c.groupby(["support", "bin"], observed=True)
           .agg(cells=("E", "size"), excess_q25_m=("difference_m", lambda v: v.quantile(0.25)),
                excess_median_m=("difference_m", "median"), excess_q75_m=("difference_m", lambda v: v.quantile(0.75)))
           .reset_index())
    ex_["d_from_m"] = [b.left for b in ex_["bin"]]; ex_["d_to_m"] = [b.right for b in ex_["bin"]]
    ex_.drop(columns="bin").to_csv(OUT_01B_COASTAL_EXCESS, index=False); saved(OUT_01B_COASTAL_EXCESS)


def _figure_coastal(chk, area) -> None:
    import matplotlib                                          # noqa: PLC0415
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt                            # noqa: PLC0415
    from matplotlib.lines import Line2D                        # noqa: PLC0415
    from utils.render_utils import render_figure, apply_house_style  # noqa: PLC0415
    from utils.map_utils import add_en_axes                    # noqa: PLC0415
    apply_house_style()
    FS_S, FS_T = C.SLACK_FLOW_FONT_PT
    FS = FS_S + 1
    w = pd.read_csv(OUT_01B_COASTAL_WELLS); ex_ = pd.read_csv(OUT_01B_COASTAL_EXCESS)
    fig = plt.figure(figsize=(11, 10), constrained_layout=True)
    gs = fig.add_gridspec(2, 2, height_ratios=[1, 1.35])
    ax = [fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1]), fig.add_subplot(gs[1, :])]
    for nm, mk in (("south-west", "o"), ("east", "s")):
        s_ = w[w.sector == nm]
        sc = ax[0].scatter(s_.d_hwm_m, s_.range_m, c=s_.ground, marker=mk, cmap="viridis",
                           vmin=float(w.ground.min()), vmax=float(w.ground.max()),
                           edgecolor="k", lw=0.3, s=28, label=f"{nm} wells")
    cb = fig.colorbar(sc, ax=ax[0], shrink=0.8); cb.set_label("ground (m OD)", fontsize=FS)
    cb.ax.tick_params(labelsize=FS_S)
    ax[0].set_xlabel("distance from the high-water mark (m)", fontsize=FS)
    ax[0].set_ylabel("wet-state minus dry-state head (m)", fontsize=FS)
    ax[0].legend(fontsize=FS_S, loc="lower right"); ax[0].tick_params(labelsize=FS_S)
    ax[0].set_title("(a) seasonal range against distance from the sea", fontsize=FS_T)
    for sup, col in (("well within support", "#2166ac"), ("no well within support", "#d6604d")):
        e = ex_[ex_.support == sup]
        mid = (e.d_from_m + e.d_to_m) / 2
        ax[1].plot(mid, e.excess_median_m, color=col, lw=1.5, marker="o", ms=3,
                   label=f"{'a' if sup.startswith('well') else 'no'} dipwell within {C.SLACK_FLOW_WELL_SUPPORT_M} m")
        ax[1].fill_between(mid, e.excess_q25_m, e.excess_q75_m, color=col, alpha=0.2, lw=0)
    ax[1].axhline(C.SLACK_FLOW_EXCESS_M, color="k", ls="--", lw=0.8)
    ax[1].axhline(0, color="k", lw=0.5)
    ax[1].set_xlabel("distance from the high-water mark (m)", fontsize=FS)
    ax[1].set_ylabel("Sentinel-implied minus kriged\nwet-state head (m); median and IQR", fontsize=FS)
    ax[1].legend(handles=ax[1].get_legend_handles_labels()[0] + [Line2D([0], [0], color="k", ls="--", lw=0.8)],
                 labels=ax[1].get_legend_handles_labels()[1] + [f"unexplained threshold ({C.SLACK_FLOW_EXCESS_M:g} m)"],
                 fontsize=FS_S, loc="upper right")
    ax[1].tick_params(labelsize=FS_S)
    ax[1].set_title("(b) Sentinel excess over the kriged surface", fontsize=FS_T)
    c = chk[np.isfinite(chk.difference_m)]
    for k, (col, _) in CLASS_STYLE.items():
        s_ = c[c["class"] == k]
        ax[2].scatter(s_.E, s_.N, s=1.2, c=col, lw=0, zorder=2 if k in ("consistent", "other", "unconstrained") else 3)
    ax[2].scatter(w.E, w.N, marker="^", s=12, c="lime", edgecolor="k", lw=0.3, zorder=4)
    ax[2].plot(*area.exterior.xy, color="m", lw=0.8)
    edge = f"{float(c.loc[c['class'] == 'consistent', 'slope_deg'].quantile(C.SLACK_FLOW_EDGE_SLOPE_PCTL / 100)):.1f} deg"
    ax[2].legend(handles=[Line2D([0], [0], marker="o", color="w", markerfacecolor=col, markersize=6,
                                 label=_class_label(k, edge)) for k, (col, _) in CLASS_STYLE.items()]
                 + [Line2D([0], [0], marker="^", color="w", markerfacecolor="lime", markeredgecolor="k",
                           markersize=7, label="dipwell")], fontsize=FS_S, loc="center left",
                 bbox_to_anchor=(1.02, 0.5), ncol=1, frameon=False)
    with rasterio.open(DATA_DEM) as dem_:
        ax[2].set_xlim(max(area.bounds[0] - C.SLACK_FLOW_MAP_PAD_M, dem_.bounds.left),
                       area.bounds[2] + C.SLACK_FLOW_MAP_PAD_M)
    ax[2].set_ylim(area.bounds[1] - C.SLACK_FLOW_MAP_PAD_M, area.bounds[3] + C.SLACK_FLOW_MAP_PAD_M)
    for axis in (ax[2].xaxis, ax[2].yaxis):
        axis.set_major_locator(matplotlib.ticker.MultipleLocator(C.SLACK_FLOW_MAP_TICK_M))
    add_en_axes(ax[2], apply_extent=False, labelsize=FS_S, label_fontsize=FS)
    ax[2].set_title("(c) Sentinel wet cells by class, wet state", fontsize=FS_T)
    fig.suptitle("Coastal check: the sea and the coastal wells, and where the Sentinel excess lies", fontsize=FS_T + 1)
    render_figure(fig, OUT_01B_FIG_COASTAL, bbox_inches="tight"); plt.close(fig)


def _figures(src, Z, area, coast, grids, ses, arrows, heads, slacks, chk, sel, chosen, head_sea, tdf,
             prof, series, fan, wells, high_xy, x0, y1, res, GX, GY, ridge_xy=None, river_xy=None,
             ridge_well_xy=None, lake_xy=None):
    import matplotlib                                          # noqa: PLC0415
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt                            # noqa: PLC0415
    import matplotlib.ticker                                   # noqa: PLC0415
    from matplotlib.colors import LightSource, LogNorm        # noqa: PLC0415
    from matplotlib.lines import Line2D                       # noqa: PLC0415
    from matplotlib.patches import Patch                      # noqa: PLC0415
    from utils.render_utils import render_figure, apply_house_style  # noqa: PLC0415
    from utils.map_utils import add_en_axes                    # noqa: PLC0415
    from utils.kml_io import read_kml                         # noqa: PLC0415
    apply_house_style()
    FS_S, FS_T = C.SLACK_FLOW_FONT_PT                           # small and panel-title font sizes (pt)
    Zs = rasterio.open(DATA_DEM) if src is None else src
    ext = [Zs.bounds.left, Zs.bounds.right, Zs.bounds.bottom, Zs.bounds.top]
    dres = float(Zs.res[0])
    l_az, l_alt, l_ve = C.SLACK_FLOW_DEM_LIGHT
    hs = LightSource(l_az, l_alt).hillshade(np.where(Z > 0, Z, 0), vert_exag=l_ve, dx=dres, dy=dres)
    gext = [x0, x0 + GX.shape[1] * res, y1 - GX.shape[0] * res, y1]
    try:
        streams = read_kml(DATA_KML_STREAMS, quiet=True)
    except Exception as e:  # noqa: BLE001
        warn(f"streams.kml not drawn ({e})"); streams = None
    # maps start at the DEM's west edge: the hand-drawn west end beyond it (D-203) has no
    # ground data and no estimate, so it is left off the page
    pad = C.SLACK_FLOW_MAP_PAD_M
    xlim = (max(area.bounds[0] - pad, Zs.bounds.left), area.bounds[2] + pad)
    ylim = (area.bounds[1] - pad, area.bounds[3] + pad)
    norm = LogNorm(vmin=C.SLACK_FLOW_MIN_GRADIENT, vmax=C.SLACK_FLOW_GRADIENT_VMAX)
    C_WET, C_MEAN, C_DRY = "#2166ac", "#1a1a1a", "#d6604d"
    C_COAST_T, C_RADIAL_T = "#b2182b", "#3f007d"             # transect lines: red, dark purple (clear of the pale DEM)

    def axes_en(ax):
        """The project's E/N map axes (map_utils.add_en_axes) at this figure's own extent."""
        ax.set_xlim(*xlim); ax.set_ylim(*ylim)
        for axis in (ax.xaxis, ax.yaxis):
            axis.set_major_locator(matplotlib.ticker.MultipleLocator(C.SLACK_FLOW_MAP_TICK_M))
        add_en_axes(ax, apply_extent=False, labelsize=FS_S, label_fontsize=FS_S)

    def base(ax, st, contours=True, show_streams=True):
        ax.imshow(hs, extent=ext, cmap="gray", vmin=0, vmax=1.2)
        if show_streams and streams is not None:   # Figure 1 only (1.5.0, D-215)
            streams.plot(ax=ax, color="#6a51a3", lw=0.3, alpha=0.3)
        if contours:
            top = float(np.nanmax(grids[st]))
            cs = ax.contour(grids[st], levels=np.arange(0, top + 1, C.SLACK_FLOW_CONTOUR_M), extent=[gext[0], gext[1], gext[2], gext[3]],
                            origin="upper", colors="#8c510a", linewidths=0.5, alpha=0.85)
            lab = ax.clabel(cs, levels=np.arange(0, top + 1, C.SLACK_FLOW_CONTOUR_LABEL_M), fmt="%d m", fontsize=FS_S - 1, inline_spacing=2)
            placed = []
            for t in lab:   # thin crowded labels (the steep ground by the ridge)
                xy_ = np.array(t.get_position())
                if any(np.hypot(*(xy_ - q)) < C.SLACK_FLOW_LABEL_MIN_SEP_M for q in placed):
                    t.remove(); continue
                placed.append(xy_)
                t.set_bbox(dict(facecolor="white", edgecolor="none", alpha=0.6, pad=0.3))
        ax.plot(*area.exterior.xy, color="m", lw=1.0)
        ax.plot(*coast.xy, color="teal", lw=0.9)
        axes_en(ax)

    wtree = cKDTree(wells[["E", "N"]].values)
    support = unary_union([Point(e, n).buffer(C.SLACK_FLOW_FLOW_SUPPORT_M) for e, n in zip(wells.E, wells.N)])
    support = support.intersection(area)

    def quiv(ax, a):
        # Each arrow is sized as a whole by the head gradient (Martin, 2026-09-27: "size is better"): the
        # length on the log scale of arrow_length(), and the shaft and head in proportion, drawn in
        # SLACK_FLOW_ARROW_SIZE_CLASSES width classes because a quiver takes one shaft width per call.
        scale = arrow_length(a.grad)
        U, V = a.u / a.grad * scale, a.v / a.grad * scale
        near = wtree.query(a[["E", "N"]].values)[0] <= C.SLACK_FLOW_FLOW_SUPPORT_M
        frac = scale / (C.SLACK_FLOW_ARROW_GRID_M * C.SLACK_FLOW_ARROW_LEN_FRAC)
        k = C.SLACK_FLOW_ARROW_SIZE_CLASSES
        cls_ = np.clip(np.ceil((frac - C.SLACK_FLOW_ARROW_MIN_FRAC) / (1 - C.SLACK_FLOW_ARROW_MIN_FRAC) * k), 1, k)
        hw, hl, hal = C.SLACK_FLOW_ARROW_HEAD
        q = None
        for j in range(1, k + 1):
            w_ = C.SLACK_FLOW_ARROW_WIDTH_MAX * (C.SLACK_FLOW_ARROW_MIN_FRAC
                                               + (1 - C.SLACK_FLOW_ARROW_MIN_FRAC) * j / k)
            kw = dict(cmap="viridis_r", norm=norm, angles="xy", scale_units="xy", scale=1, width=w_,
                      headwidth=hw, headlength=hl, headaxislength=hal, zorder=5)
            for sel_, alpha_ in ((~near) & (cls_ == j), 0.3), (near & (cls_ == j), 1.0):
                if sel_.any():   # beyond well support (alpha 0.3) the boundary, not data, sets the arrows
                    qq = ax.quiver(a.E[sel_], a.N[sel_], U[sel_], V[sel_], a.grad[sel_], alpha=alpha_, **kw)
                    if alpha_ == 1.0:
                        q = qq
        return q

    def boundary_marks(ax):
        for g in getattr(support, "geoms", [support]):
            ax.plot(*g.exterior.xy, color="k", ls=":", lw=0.9, zorder=6)
        if ridge_xy is not None and len(ridge_xy):
            ax.scatter(ridge_xy[:, 0], ridge_xy[:, 1], s=6, c="#8c2d04", marker="s", lw=0, zorder=6)
        if river_xy is not None and len(river_xy):
            ax.scatter(river_xy[:, 0], river_xy[:, 1], s=6, c="#08519c", marker="s", lw=0, zorder=6)
        if lake_xy is not None and len(lake_xy):
            ax.scatter(lake_xy[:, 0], lake_xy[:, 1], s=6, c="#41b6c4", marker="s", lw=0, zorder=6)
        if ridge_well_xy is not None and len(ridge_well_xy):
            ax.scatter(ridge_well_xy[:, 0], ridge_well_xy[:, 1], s=40, c="#8c2d04", marker="^", edgecolor="k",
                       lw=0.5, zorder=7)

    map_legend = [Line2D([0], [0], color="#8c510a", lw=1, label=f"water table, {C.SLACK_FLOW_CONTOUR_M:g} m contours (m OD)"),
                  Line2D([0], [0], marker=r"$\rightarrow$", color="#35608d", lw=0, markersize=12,
                         label="groundwater flow (-grad h); colour and size = gradient"),
                  Line2D([0], [0], marker="^", color="w", markerfacecolor="lime", markeredgecolor="k", markersize=7,
                         label="dipwell"),
                  Line2D([0], [0], color="m", lw=1, label="study area (D-203)"),
                  Line2D([0], [0], color="teal", lw=1, label="high-water mark"),
                  Line2D([0], [0], color="#6a51a3", lw=1, alpha=0.5, label="surface routing (streams.kml), context only"),
                  Line2D([0], [0], color="k", ls=":", lw=0.9,
                         label=f"limit of well support ({C.SLACK_FLOW_FLOW_SUPPORT_M} m); fainter arrows beyond it"),
                  Line2D([0], [0], marker="^", color="w", markerfacecolor="#8c2d04", markeredgecolor="k", markersize=7,
                         label=f"ridge well {C.SLACK_FLOW_RIDGE_WELL.upper()} (bedrock ridge, 2006-2010)"),
                  Line2D([0], [0], marker="s", color="w", markerfacecolor="#08519c", markersize=5,
                         label="river boundary: channel elevation"),
                  Line2D([0], [0], marker="s", color="w", markerfacecolor="#41b6c4", markersize=5,
                         label="Llyn Rhos-Ddu: gauged lake level")]

    # ── Figure 1: flow in three states, and the wet-to-dry change ──────────────
    fig, axs = plt.subplots(2, 2, figsize=(11.5, 11.5), constrained_layout=True)
    for ax, st in zip(axs.flat[:3], STATES):
        base(ax, st)
        q = quiv(ax, arrows[st])
        boundary_marks(ax)
        ax.scatter(heads[st].E, heads[st].N, marker="^", s=12, c="lime", edgecolor="k", lw=0.3, zorder=6)
        ax.set_title(f"({'abc'[STATES.index(st)]}) {st} state", fontsize=FS_T)
    ax = axs.flat[3]
    base(ax, "mean", contours=False)
    aw, ad = arrows["wet"].set_index(["E", "N"]), arrows["dry"].set_index(["E", "N"])
    j = aw.join(ad, lsuffix="_w", rsuffix="_d", how="inner")
    turn = ang_diff(j["az_w"], j["az_d"])
    ratio = (j["grad_d"] / j["grad_w"]).clip(0, 2)
    sc = ax.scatter([i[0] for i in j.index], [i[1] for i in j.index], c=turn, s=8 + 22 * ratio,
                    cmap="magma_r", vmin=0, vmax=2 * C.SLACK_FLOW_TURN_DEG, zorder=5, edgecolor="none")
    ax.set_title("(d) change in flow direction, wet to dry", fontsize=FS_T)
    cb = fig.colorbar(sc, ax=ax, shrink=0.8, pad=0.02)
    cb.set_label("direction change (degrees)", fontsize=FS_S); cb.ax.tick_params(labelsize=FS_S)
    size_leg = [Line2D([0], [0], marker="o", color="w", markerfacecolor="0.4", markersize=np.sqrt(8 + 22 * r),
                       label=f"{r:g}") for r in (0.5, 1, 1.5)]
    # 1.7.1: one row along the foot of the panel, over the sea, so it covers no dots (Martin 2026-10-15)
    ax.legend(handles=size_leg, loc="lower left", ncol=len(size_leg), fontsize=FS_S - 1, framealpha=0.9,
              title="dot size: dry gradient / wet gradient", title_fontsize=FS_S - 1, borderpad=0.3, columnspacing=1.0, handletextpad=0.3)
    cb = fig.colorbar(q, ax=axs[0, 1], shrink=0.8, pad=0.02)
    cb.set_label("head gradient (m per m)", fontsize=FS_S); cb.ax.tick_params(labelsize=FS_S)
    fig.legend(handles=map_legend, loc="lower center", ncol=3, fontsize=FS_S, frameon=False,
               bbox_to_anchor=(0.5, -0.07))
    fig.suptitle(f"Groundwater flow at Newborough Warren: water table by {DRIFT_NAME[chosen]}, "
                 f"coastal head {head_sea:.2f} m OD", fontsize=FS_T + 1)
    render_figure(fig, OUT_01B_FIG_FLOW, full_page=True, bbox_inches="tight"); plt.close(fig)

    # ── Figure 2: transects ─────────────────────────────────────────────────────
    tlist = list(tdf.itertuples())
    ncol = 3; nrow = int(np.ceil(len(tlist) / ncol))
    fig = plt.figure(figsize=(C.SLACK_FLOW_FIGSIZE_TRANSECTS[0], C.SLACK_FLOW_FIGSIZE_TRANSECTS[1] + C.SLACK_FLOW_FIGSIZE_TRANSECTS[2] * nrow), constrained_layout=True)
    gs = fig.add_gridspec(nrow + 1, ncol, height_ratios=[2.2] + [1] * nrow)
    axm = fig.add_subplot(gs[0, :2])
    # colour-shaded DEM here only: the location map carries no coloured data layer, so
    # ground height can take the colour; the flow maps keep the grey hillshade so their
    # gradient and direction colour scales are the only colour on the page
    zmax = float(np.nanpercentile(Z[Z > 0], C.SLACK_FLOW_DEM_CLIP_PCTL))
    # gamma < 1 spreads the 2-15 m dune range, which is most of the site, instead of
    # spending the colour scale on the ridge
    # low to high: blue, green, yellow, brown, white (hypsometric), mixed with white so the
    # transect lines carry the colour and the ground stays in the background
    dem_cmap = matplotlib.colors.LinearSegmentedColormap.from_list(
        "dem01b", C.SLACK_FLOW_DEM_COLOURS, N=256)
    pale = C.SLACK_FLOW_DEM_PALE
    dem_cmap = matplotlib.colors.ListedColormap(
        (1 - pale) * dem_cmap(np.linspace(0.0, 1.0, 256))[:, :3] + pale)
    dem_norm = matplotlib.colors.PowerNorm(gamma=C.SLACK_FLOW_DEM_GAMMA, vmin=0, vmax=zmax)
    rgb = LightSource(l_az, l_alt).shade(np.clip(np.where(Z > 0, Z, 0), 0, zmax), cmap=dem_cmap, norm=dem_norm,
                                         blend_mode="soft", vert_exag=l_ve, dx=dres, dy=dres)
    rgb[Z <= 0, :3] = matplotlib.colors.to_rgb("#d9d9d9")    # sea and DEM no-data: grey, not low ground
    axm.imshow(rgb, extent=ext)
    sm = matplotlib.cm.ScalarMappable(norm=dem_norm, cmap=dem_cmap)
    cb = fig.colorbar(sm, ax=axm, shrink=0.6, pad=0.01)
    cb.set_ticks([t for t in C.SLACK_FLOW_DEM_TICKS_M if t <= zmax])
    cb.set_label("ground (m OD, LiDAR DTM)", fontsize=FS_S); cb.ax.tick_params(labelsize=FS_S - 1)
    axm.plot(*area.exterior.xy, color="m", lw=1); axm.plot(*coast.xy, color="teal", lw=0.9)
    axm.scatter(wells.E, wells.N, marker="^", s=14, c="lime", edgecolor="k", lw=0.4, zorder=5)
    axm.scatter(*high_xy, marker="*", s=220, c="yellow", edgecolor="k", zorder=6)
    d_hi = np.hypot(wells.E - high_xy[0], wells.N - high_xy[1])
    hi_well = wells.well.iloc[int(np.argmin(d_hi.values))].upper() if d_hi.min() <= res else None
    if hi_well:
        axm.annotate(hi_well, high_xy, xytext=(-10, 8), textcoords="offset points", ha="right",
                     fontsize=FS_S, weight="bold", bbox=dict(facecolor="white", edgecolor="none", alpha=0.8, pad=0.4))
    for r in tlist:
        col = C_COAST_T if r.kind.startswith("coast") else C_RADIAL_T
        axm.plot([r.E0, r.E1], [r.N0, r.N1], color=col, lw=1.8)
        # label the coast end of a coast-normal transect and the far end of a radial
        far = (r.E1, r.N1) if np.hypot(r.E0 - r.anchor_E, r.N0 - r.anchor_N) < 1 else (r.E0, r.N0)
        lx, ly = far if (r.kind == "radial" or "merged" in r.kind) else (r.anchor_E, r.anchor_N)
        axm.annotate(r.transect, (lx, ly), fontsize=FS_S, weight="bold", color=col,
                     xytext=(3, -3 if r.kind == "radial" else -10), textcoords="offset points",
                     bbox=dict(facecolor="white", edgecolor="none", alpha=0.7, pad=0.4))
    axes_en(axm)
    axm.set_title("(a) transect locations", fontsize=FS_T)
    axl = fig.add_subplot(gs[0, 2]); axl.axis("off")
    leg = [Line2D([0], [0], color=C_COAST_T, lw=2, label="coast-normal transect (C),\nspaced where wells support it"),
           Line2D([0], [0], color=C_RADIAL_T, lw=2, label="radial transect (R) from the\nwet-state water-table high"),
           Line2D([0], [0], marker="*", color="w", markerfacecolor="yellow", markeredgecolor="k", markersize=13,
                  label="wet-state water-table high" + (f" (at {hi_well})" if hi_well else "")),
           Line2D([0], [0], marker="^", color="w", markerfacecolor="lime", markeredgecolor="k", markersize=7,
                  label="dipwell (map)"),
           Patch(facecolor="#e6d8b8", label="ground (LiDAR DTM, profiles)"),
           Line2D([0], [0], color=C_WET, lw=1.5, label="water table, wet state"),
           Line2D([0], [0], color=C_MEAN, lw=1.5, label="water table, mean state"),
           Line2D([0], [0], color=C_DRY, lw=1.5, label="water table, dry state"),
           Patch(facecolor="0.6", alpha=0.3, label="± kriging standard error"),
           Line2D([0], [0], marker="^", color="w", markerfacecolor=C_WET, markeredgecolor="k", markersize=8,
                  label="dipwell head, wet (labelled)"),
           Line2D([0], [0], marker="^", color="w", markerfacecolor=C_DRY, markeredgecolor="k", markersize=8,
                  label="dipwell head, dry"),
           Line2D([0], [0], marker="o", color="w", markerfacecolor=CLASS_STYLE["consistent"][0], markersize=5,
                  label="Sentinel wet cell, consistent"),
           Line2D([0], [0], marker="x", color=CLASS_STYLE["shadow"][0], lw=0, markersize=7,
                  label="Sentinel wet cell, terrain shadow"),
           Line2D([0], [0], marker="x", color=CLASS_STYLE["floor edge"][0], lw=0, markersize=7,
                  label="Sentinel wet cell, floor edge"),
           Line2D([0], [0], marker="x", color=CLASS_STYLE["reached by well"][0], lw=0, markersize=7,
                  label="Sentinel wet cell, reached by the nearest well"),
           Line2D([0], [0], marker="x", color=CLASS_STYLE["unexplained"][0], lw=0, markersize=7,
                  label="Sentinel wet cell, unexplained"),
           Line2D([0], [0], color="teal", ls="--", lw=1, label=f"coastal head ({head_sea:.2f} m OD)")]
    axl.legend(handles=leg, loc="center left", fontsize=FS_S, frameon=False)
    chk_xy = chk[np.isfinite(chk["difference_m"])]
    ymax = min(C.SLACK_FLOW_PROFILE_YMAX_M, float(np.nanmax(prof["ground_m"])) + 1)
    for k_, r in enumerate(tlist):
        ax = fig.add_subplot(gs[1 + k_ // ncol, k_ % ncol])
        p = prof[prof.transect == r.transect]
        ax.fill_between(p.distance_m, p.ground_m, -3, color="#e6d8b8", lw=0)
        for st, col in (("wet", C_WET), ("mean", C_MEAN), ("dry", C_DRY)):
            ax.plot(p.distance_m, p[f"{st}_m"], color=col, lw=1.2)
            ax.fill_between(p.distance_m, p[f"{st}_m"] - p[f"{st}_se_m"], p[f"{st}_m"] + p[f"{st}_se_m"],
                            color=col, alpha=0.1, lw=0)
        ln = LineString([(r.E0, r.N0), (r.E1, r.N1)])
        labelled = []
        for st, col in (("wet", C_WET), ("dry", C_DRY)):
            for w_ in heads[st].itertuples():
                pt = Point(w_.E, w_.N)
                if ln.distance(pt) <= C.SLACK_FLOW_TRANSECT_BAND_M:
                    a_ = ln.project(pt)
                    ax.scatter(a_, w_.head, marker="^", s=26, c=col, edgecolor="k", lw=0.4, zorder=6)
                    if st == "wet" and all(abs(a_ - b) > 0.06 * ln.length for b in labelled):
                        edge = "left" if a_ < 0.08 * ln.length else ("right" if a_ > 0.92 * ln.length else "center")
                        dx = {"left": 2, "right": -2, "center": 0}[edge]
                        ax.annotate(w_.well.upper(), (a_, w_.head), xytext=(dx, 6), textcoords="offset points",
                                    fontsize=FS_S - 1, ha=edge,
                                    bbox=dict(facecolor="white", edgecolor="none", alpha=0.6, pad=0.2))
                        labelled.append(a_)
        near = chk_xy[shapely.distance(ln, shapely.points(chk_xy.E.values, chk_xy.N.values))
                      <= C.SLACK_FLOW_TRANSECT_CELL_BAND_M]
        if len(near):
            al = shapely.line_locate_point(ln, shapely.points(near.E.values, near.N.values))
            for k in ("consistent", "shadow", "reached by well", "floor edge", "unexplained"):
                m_ = (near["class"] == k).values
                if m_.any():
                    ax.scatter(al[m_], near.implied_head_m.values[m_], s=4 if k == "consistent" else 10,
                               marker="o" if k == "consistent" else "x", c=CLASS_STYLE[k][0],
                               alpha=0.5 if k == "consistent" else 1, lw=0 if k == "consistent" else 0.8)
        ax.axhline(head_sea, color="teal", lw=0.8, ls="--")
        pad = 0.05 * ln.length                                 # keeps end-of-line wells and labels off the axes
        ax.set_ylim(-1, ymax); ax.set_xlim(-pad, ln.length + pad)
        merged_note = "*" if "merged" in r.kind else ""
        ax.set_title(f"({'bcdefghijklmnop'[k_]}) {r.transect}{merged_note}, {r.azimuth_deg:.0f}°",
                     fontsize=FS_S)   # well counts and the merge are in the caption
        ax.set_xlabel("distance from west end (m)", fontsize=FS_S - 1); ax.set_ylabel("m OD", fontsize=FS_S - 1)
        ax.tick_params(labelsize=FS_S - 1)
    fig.suptitle("Water-table transects: coast-normal series and radial fan", fontsize=FS_T + 1)
    render_figure(fig, OUT_01B_FIG_TRANSECTS, full_page=True, bbox_inches="tight"); plt.close(fig)

    # ── Figure 3: drift selection ───────────────────────────────────────────────
    fig, axs = plt.subplots(1, 2, figsize=(10, 4.3), constrained_layout=True)
    x = np.arange(len(sel)); names = [DRIFT_NAME[d].replace(" (", "\n(").replace("smoothed ", "smoothed\n")
                                      .replace("envelope ", "envelope\n") for d in sel.drift]
    for k_, (st, col) in enumerate((("wet", C_WET), ("mean", C_MEAN), ("dry", C_DRY))):
        axs[0].bar(x + (k_ - 1) * 0.26, sel[f"loo_median_abs_{st}_m"], 0.26, color=col, label=f"{st} state")
    axs[0].set_xticks(x); axs[0].set_xticklabels(names, fontsize=FS_S - 1)
    axs[0].set_ylabel("leave-one-well-out\nmedian |error| (m)", fontsize=FS_S)
    axs[0].legend(fontsize=FS_S - 1); axs[0].set_title("(a) accuracy at the wells", fontsize=FS_T)
    axs[1].bar(x, 100 * sel["above_ground_share"],
               color=["#1a9850" if p_ else "#d73027" for p_ in sel.passes_physical])
    axs[1].axhline(100 * C.SLACK_FLOW_ABOVE_GROUND_MAX, color="k", ls="--", lw=0.8)
    axs[1].set_xticks(x); axs[1].set_xticklabels(names, fontsize=FS_S - 1)
    axs[1].set_ylabel("observed ground with water\ntable above it (%)", fontsize=FS_S)
    axs[1].legend(handles=[Patch(color="#1a9850", label="passes"), Patch(color="#d73027", label="fails"),
                           Line2D([0], [0], color="k", ls="--", label="limit")], fontsize=FS_S - 1)
    axs[1].set_title("(b) physical test", fontsize=FS_T)
    for a in axs:
        a.tick_params(axis="y", labelsize=FS_S)
    fig.suptitle(f"Drift selection: {DRIFT_NAME[chosen]} chosen", fontsize=FS_T + 1)
    render_figure(fig, OUT_01B_FIG_DRIFT); plt.close(fig)

    # ── Figure 4: unexplained wetness ───────────────────────────────────────────
    fig, ax = plt.subplots(figsize=(10, 10), constrained_layout=True)
    base(ax, "wet", show_streams=False)
    c = chk[np.isfinite(chk.difference_m)]
    for k, (col, _) in CLASS_STYLE.items():
        if k == "other":
            continue
        s_ = c[c["class"] == k]
        ax.scatter(s_.E, s_.N, s=1.5 if k in ("consistent", "unconstrained") else 4, c=col, lw=0,
                   zorder=4 if k in ("consistent", "unconstrained") else 5)
    ax.scatter(wells.E, wells.N, marker="^", s=14, c="lime", edgecolor="k", lw=0.4, zorder=6)
    edge = f"{float(c.loc[c['class'] == 'consistent', 'slope_deg'].quantile(C.SLACK_FLOW_EDGE_SLOPE_PCTL / 100)):.1f} deg"
    leg = [Line2D([0], [0], marker="o", color="w", markerfacecolor=col, markersize=6, label=_class_label(k, edge))
           for k, (col, _) in CLASS_STYLE.items() if k != "other"] \
        + [h for h in map_legend if not any(k in h.get_label() for k in ("flow", "support", "boundary:", "streams.kml"))]
    # inside the frame, at the top left, where the ground lies outside the study area and carries no data
    ax.legend(handles=leg, loc="upper left", fontsize=FS_S - 1, framealpha=0.9, borderpad=0.4, labelspacing=0.3)
    ax.set_title("Sentinel-2 wetness the aquifer does not explain (wet state)", fontsize=FS_T)
    render_figure(fig, OUT_01B_FIG_WETNESS); plt.close(fig)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--no-fig", action="store_true")
    raise SystemExit(main(ap.parse_args().no_fig))
