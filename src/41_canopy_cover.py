#!/usr/bin/env python3
"""
Script 41 — canopy and forest-cover change from the dated aerial series.

WHAT THIS MEASURES, AND WHAT IT DOES NOT

  A TEXTURE INDEX, not a canopy fraction. For each region and each dated frame:
  the local standard deviation of luminance in a small window, averaged over the
  region and divided by that region's mean luminance, then placed between two
  references taken INSIDE THE SAME FRAME:

      index = (region - open) / (conifer - open)

  0 means the region has the texture of open ground, 1 the texture of mature
  conifer. The in-frame normalisation is doing the real work: frame luminance
  runs 28.7 to 81.4 across this series because these are screen captures with
  varying exposure and compression, and both references move with it in step.

  HOW WELL IT WORKS IS MEASURABLE, and it is a result rather than a hope. The
  `forest_in_view` control — mature conifer, same normalisation — reads 1.010
  with a range of 1.004 to 1.019 across 2006-2017. One per cent over eleven
  years of varying exposure is what says the anchoring holds.

  THE INDEX IS NOT BOUNDED ABOVE BY 1, and v1.0.0 said it was. That docstring
  asserted "a closed BROADLEAF canopy legitimately reads below 1". The measured
  restock reaches 1.28 against the conifer control IN THE SAME FRAME, so it is
  not a normalisation artefact: the block genuinely has more normalised local
  variance than mature conifer. Martin's mechanism, and it is the right one —

      THE INDEX SEES CANOPY AND UNDERSTOREY TOGETHER.

  A young open broadleaf block has structure at two levels; a closed conifer
  stand has a bare, shaded floor. So the expected signature of a maturing block
  is a RISE THEN A FALL, as its own closing canopy suppresses the understorey
  that was contributing the roughness — not a plateau, and not a monotone climb.

  It does NOT write BL_CANOPY_FRACTION_2005. That is an input in config.py, and
  D-075 puts fitted results in report-numbers files, not in a constants file —
  the rule that retired COAST_RETREAT_EFFECTIVE_M (D-086) and shaped D-091.

LEAF STATE IS NOT OPTIONAL

  For a deciduous region the index is only comparable between frames in the same
  phenological state, and the difference is large. On the in-frame ratio to the
  conifer control:

      full leaf (May-Jul)   n=4   1.215   sd 0.044  (3.6%)   spans 2012-2019
      emerging  (Mar-Apr)   n=5   1.030   sd 0.148
      leaf off  (Nov-Feb)   n=1   0.567

  Stratifying is what turns this series from unusable into usable, and the
  classes come from config (LEAF_*_MONTHS), named for leaf state rather than
  season under D-100.

  AND IT WITHDRAWS A CLAIM. v1.0.0 emitted a "plateau median" over every frame
  after the first, and the 2006 -> 2012 rise reads as a canopy growth curve. It
  is not one. The three points are 2006-01 LEAF OFF 0.567, 2009-04 EMERGING
  0.897, 2012-05 FULL LEAF 1.206 — three different leaf states in exactly
  ascending order of leaf state — and there is no full-leaf frame before 2012,
  so growth and phenology cannot be separated at all on this record. On the
  full-leaf subset the series is FLAT: 1.206, 1.176, 1.278, 1.200. This version
  reports on a full-leaf basis and emits no growth number.

WHY A TEXTURE MEASURE AND NOT A COLOUR ONE

  Colour confuses species and season: the restock block reads reddish-brown in
  the March frames (deciduous leaf-off) and green in June. Crown-gap structure
  is closer to the physical quantity and survives the season better — though as
  the numbers above show, "better" is not "entirely".

REGISTRATION

  These are perspective screen captures, not orthophotos, so no affine can be
  right everywhere: the control polygon gives 1.35 m/px east-west against 1.59
  north-south, and that 15% anisotropy IS the perspective. So the control
  polygon only STARTS the registration. Every dipwell is a rendered marker and
  the project knows all 88 coordinates, so the markers are detected, matched to
  wells, and an eight-parameter HOMOGRAPHY is fitted by least squares — the
  transform the geometry actually calls for.

  Measured, on this series: validating the control affine without re-fitting
  reported a 51 m p95 against a 40 px search window, which is the WINDOW, not
  the error. Fitting an affine to the matched markers gave 14.3 m median;
  fitting the homography gave 6.8 m median, 17.2 m p95.

  THE MARKERS ARE TWO SIZES, and v1.0.0 only found one of them. The `site*m`
  captures render the same blue markers MUCH SMALLER than the `aerial` captures
  do. A 120 px blob floor rejected every small one, so all 60 of those region-
  frame values were withheld as "0 placemark(s) matched" and 2021 — which has no
  `aerial` frame at all — was lost entirely. Three literals caused it and all
  three are now config constants or derived: the size floor, a 16 px tip offset
  calibrated to the large teardrop, and absolute pixel crop margins that assume
  one frame width. The tip is now taken from each blob's own bounding box, which
  is scale-free, and the margins are fractions of the frame — the 2026 capture is
  a different size because the window shifts when the historic imagery is toggled
  off.

CHANGE IS MEASURED ON THE GROUND, NOT ON THE SCREEN

  v1.0.0's phase 3 walked consecutive rows of the frame MANIFEST and differenced
  raw luminance pixel-by-pixel. Three things followed, all of them in the
  committed CSV: 56 of 112 rows compared a date with itself, because the
  `aerial`, `site` and `seabed` captures of one date are separate manifest rows;
  rows crossing viewpoints compared unaligned images, where the difference is
  dominated by perspective; and the region masks were applied to UNREGISTERED
  frames — the same frames phase 2 correctly refuses, used silently because the
  change output had no withheld_reason column and no gate.

  Frames also differ in size, so a pixel difference is not merely mislabelled,
  it is ill-defined. This version resamples each registered frame onto a common
  OSGB grid at CANOPY_CHANGE_GRID_M and differences there, pairs consecutive
  IMAGERY DATES rather than manifest rows, uses only pairs where both frames
  registered, and carries a withheld_reason so a refused pair is absent rather
  than a plausible number.

THE CONTROL MASK EXCLUDES THE MANAGED BLOCKS

  `forest_in_view` is the control, and in v1.0.0 it was the raw Forest polygon —
  which overlaps the felled area. It read 1.010 over 2006-2017 and 0.954 from
  2018, a 5.6% step coincident with the clearfell. Conifers are evergreen and
  the step is not a month effect (pre-2018 frames span months 1,3,4,5 and
  post-2018 span 3,4,6,7,9, so both cover spring and summer and sun angle is
  excluded), which leaves the polygon. The control now has the managed blocks
  and their CANOPY_REF_BUFFER_M collar subtracted — the same construction the
  conifer REFERENCE already used — and the removed area is reported so the
  correction is visible rather than assumed.

GATING - the D-085 precedent

  A region's index for a frame is WITHHELD, with the reason in the output,
  when the frame did not register, its residual exceeds CANOPY_MAX_RESIDUAL_M,
  the region is not wholly inside the map area, its footprint is under
  CANOPY_MIN_REGION_PX, or the reference separation is under
  CANOPY_MIN_REF_SEPARATION. A withheld value is absent, not a number with a
  caveat beside it. The registration test is now FIRST, because a frame that did
  not register cannot have a meaningful reference separation either and reporting
  the downstream symptom hid the cause.

THE IMAGERY IS NOT IN THE REPOSITORY BY DEFAULT

  It is screen capture of a licensed basemap (Bluesky, Infoterra, COWI via
  Google Earth Pro). D-081 settled the shape of this for the historic OS scan:
  the source stays out, the attribution travels with the derived product. This
  script SKIPS with a notice when the imagery is absent, so a clone without it
  still runs the pipeline.

  A CONSEQUENCE FOR WHOEVER EDITS THIS FILE: it cannot be exercised from a
  clone. Compiling proves nothing. Run it where the imagery is, then READ THE
  ARTEFACTS BACK — 41_03's n_control_points and residuals for the 2021 and 2026
  frames are the test of the marker change, and a recovered frame with a poor
  residual is a false-positive match, not a recovery.

__version__ : 2.19.0
"""
from __future__ import annotations

__version__ = "2.19.0"  # 2026-12-20 (J-62 follow-up, Paper 1 editor): emits well_canopy_p_canopy_elevation and well_canopy_canopy_min/max so Paper 1's canopy paragraph can be fields (Martin: "Make every number a traceable field"). Additive. Was "2.18.0"  # 2026-12-15 (N12b; Martin: "Follow the map for all three blocks"): the three felling_1998_* regions are labelled "2002 replant block N" from document_register.REPLANT_2002_YEAR (NRW FRP Map 2, 2024); region ids unchanged. Was "2.17.0"  # 2026-11-27 (D-348): the forest-well canopy test labels name C3f (group 5; per well, every group-4 and group-5 well); canopy_c5 / mw_p_c4_vs_c5 keys kept. Was "2.16.0"  # Hollingham (2026) - 2026-10-15. Canopy at the forest wells (D-263; spec
#   NRG_spec_canopy_at_wells_2026-10-15, signed off by Martin 06:38: 30 m, pre-felling test, rule fixed before the run).
#   Phase 5 reads the texture index in a CANOPY_WELL_BUFFER_M disc around each C4/C5 well (marker pixels masked, the
#   compartment gates), and tests beta_2 against canopy and elevation by partial correlation (41_06, 41_07, 41_08,
#   well_canopy_* report numbers). Existing outputs unchanged.
# 2.15.0  # Hollingham (2026) - 2026-09-29. T-96 batch 2: 41_report_numbers.csv gains
#   clearfell_share_of_plantation_pct = 100 x clearfell_polygon_area_ha / config.PLANTATION_AREA_HA, beside
#   the area row (report7 "about 0.6 % of the plantation"). Additive; nothing else moves.
# 2.14.0  # Hollingham (2026) - 2026-09-29. T-96: 41_report_numbers.csv also
#   carries clearfell_polygon_area_ha, the area of the clearfell.kml polygon this
#   script already reads as the "clearfell" region (report6 §1 "an experimental
#   clearfell of 4.4 ha"; moved here from Script 13, which has no report-numbers
#   file), and canopy_ratio_forest_control_early_post_clearfell_mean, the mean
#   forest_control ratio_to_conifer over the report-viewpoint frames from
#   CLEARFELL_DATE_ISO to CLEARFELL_ERA_SPLIT (report9 §4.6.8 "about 1.15 and is
#   flat across the BACI window"). The forest_control is evergreen conifer, so
#   every leaf state counts; the full-leaf basis of the rows above is for the
#   deciduous restock. Both from values main() already holds; nothing else moves.
# 2.13.1  # Hollingham (2026) - 2026-09-28. T-91, per the signed-off spec
#   NRG_spec_T91_emits_2026-09-28: 41_report_numbers.csv now also carries the
#   full-leaf restock-vs-conifer coefficient of variation
#   (canopy_ratio_restock_conifer_full_leaf_cv_pct), so the Methods
#   Supplement's "stable to N per cent" sentence binds to a committed number.
#   Computed from `rr`, already in memory alongside the median/sd it already
#   emits; nothing else moves.
# 2.13.0  # Hollingham (2026) - 2026-09-27. The open-dune reference is the
#   site outline from map_utils.load_site_outline() (D-204, spec NRG_spec_site_outline_B) minus the forest;
#   the same union, no longer rebuilt from the 12 MB site_boundary.kml.
# 2.12.0  # Martin, 2026-09-23: a script that runs past 30 s shows
#   progress (T-76). Two loops now report: _register_all's per-frame marker
#   detection (in-place bar — the loop body prints nothing) and main()'s
#   phase-2 per-frame texture-index loop (lines=True — the body prints via
#   _masks_for whenever a frame is the first of a new constellation group,
#   which would otherwise overwrite an in-place bar mid-line). No output
#   changes.
# v2.11.0  # Hollingham (2026) - 2026-09-11. THE REPORT BASIS IS A
#   MANIFEST VIEWPOINT LABEL, NOT THE LITERAL "aerial" — a 2.6.0 regression that
#   emptied a committed file in silence. 2.6.0 moved viewpoint labelling to the
#   manifest, where the aerial series is `vp1`. Four places still filtered on
#   `viewpoint == "aerial"`: the series figure, the trajectory figure, the
#   full-leaf report-number basis, and a figure title. Every one matched NOTHING
#   from 2.6.0 onward, so `41_report_numbers.csv` was written from an empty
#   frame — no rows, not even a header — and both report figures lost every
#   series. `artefact_lint` (empty) caught the file; nothing caught the figures.
#   The basis is now CANOPY_REPORT_VIEWPOINT in config.py, `vp1`, which is the
#   same twelve frames the literal selected before 2.6.0, so the restored
#   numbers are the pre-regression numbers.
#
#   TWO GUARDS, because the failure was silent and a label is exactly the kind
#   of thing that goes stale: the label is checked against the manifest's own
#   viewpoints at phase 4 and warns by name if it matches none; and an empty
#   summary is REFUSED rather than written, leaving the committed file alone —
#   the `_write_or_preserve` rule `artefact_lint` states, applied here.
# v2.10.0  # Hollingham (2026) - 2026-09-11. PER-GROUP MASKS
#   (Martin, 2026-09-11). The region masks are now rasterised once PER
#   CONSTELLATION GROUP, through THAT group's own fitted transform and at that
#   group's frame size, and cached on (group, width, height).
#
#   What this replaces. Until 2.9.0 one pixel-space raster was built from the
#   FIRST frame's group transform, at that frame's size, and applied to every
#   frame. That is geometrically wrong for any frame in another group — the
#   same pixels are a different patch of ground — and it raises outright when
#   the sizes differ, which is what killed the step when the 2026-09-11
#   captures came in at 1920x1040 against the series' 1920x1080. 2.9.0
#   withheld mismatched frames with a stated reason; that guard remains as a
#   defence but can no longer fire, because a mask is now built at the frame's
#   own size by construction.
#
#   THIS MOVES COMMITTED VALUES, deliberately. Any frame outside the first
#   frame's constellation group was previously measured through the wrong
#   transform; it is now measured through its own. The exposure is narrow
#   because the GSD gate already withholds the site and seabed series, so the
#   frame that changes in practice is aerial31-3-2026.png, which sits alone in
#   its own group and was measured through group 0's mask.
#
#   Region pixel counts now differ BETWEEN GROUPS. That is correct, not a
#   regression: the index is a texture contrast normalised by the in-frame
#   reference separation, not a pixel count, and n_px is written per frame so
#   the difference is visible in the output rather than hidden by a single
#   raster. CANOPY_MIN_REGION_PX is therefore applied per frame, against that
#   frame's own count, which is what it was always meant to test.
#
#   The per-group mask inventory is logged where it is built (phase 2), not
#   once in phase 1, so the console says which transform each count came from.
# v2.8.0  # Hollingham (2026) - 2026-09-11.
#   UNSILENCED (D-155): the blanket warnings.filterwarnings('ignore') is
#   removed. It hid every DeprecationWarning and RuntimeWarning this script
#   raised, which is the class of signal that would have flagged the fiona
#   1.10 KML change and the pyogrio/fiona engine split before either broke a
#   run. Python's default shows each unique warning once per location.
# v2.7.0  # Hollingham (2026) - 2026-09-11. EVERY KML READ NOW
#   GOES THROUGH utils.kml_io.read_kml. Script 41 called gpd.read_file with
#   driver="KML" directly in four places, and on 2026-09-11 that stopped
#   working: fiona 1.10.1 no longer lists KML in supported_drivers, so every
#   read raised DriverError and the whole step died. kml_io has existed since
#   2026-08-27 for exactly this failure -- it tries KML, then LIBKML, then a
#   pure-XML route that needs no GDAL driver at all -- and Script 41 was one
#   of the readers that never adopted it. No numeric change: the same
#   geometries, reprojected to EPSG:27700 as before.
# v2.6.0  # Hollingham (2026) - 2026-09-11. THE MANIFEST NOW
#   DECIDES THE VIEWPOINT, NOT THE FILENAME. _viewpoint() parsed the name
#   prefix, so every "seabed*" frame returned one viewpoint -- and the
#   2026-09-11 captures span 1.5 to 4.8 m/px, three scales that the index is
#   explicitly NOT comparable across. A naming convention was the only thing
#   standing between that and a silently pooled mean. aerial_manifest.csv has
#   carried a viewpoint column all along and nothing read it; it is now the
#   authority, and a frame absent from it WARNS before falling back to the
#   prefix. No committed value changes: every pre-existing frame's manifest
#   viewpoint already equals what the prefix returned.
# v2.5.0  # Hollingham (2026) - 2026-09-07. v2.5.0: W96/D-141 -- 41_05 report canopy-trajectory figure (ratio_to_conifer, pre/post-clearfell fits, solid pre-2026 + dotted incl-2026; all regions incl. forest_control, warren_control & broadleaf).
# v2.4.0  # Hollingham (2026) - 2026-09-07. v2.4.0: W96/D-141 -- untouched-forest control added as region forest_control -- MH's Forest_Control.kml (four hand-drawn plantation patches, pooled, kind 'observed', so the conifer control is unchanged); explicit CLOUD_WITHHOLD for the five 2020 frame-region pairs MH flagged for cloud/shadow; broadleaf_restock already a region.
# v2.3.0  # Hollingham (2026) - 2026-09-06. W96 -- the three 1998 felling areas added as kind 'observed' regions (measured, NOT subtracted from the control, so forest_in_view / W110-112 are unchanged).
# v2.2.1 — 2026-09-03. Creates DIR_41 in
#   main() rather than relying on paths.py doing it at import. No behavioural
#   change. See paths.py 1.11.0 and task_register T-18.
# v2.2.0  # Hollingham (2026) — 2026-08-31. THE RESOLUTION GATE,
#   and it closes the 2021 question with a negative rather than leaving it open.
#   v2.1.0 recovered the site* and seabed frames and they promptly produced
#   plausible-looking values that measure nothing: pooled over the managed
#   regions their index correlates with the AERIAL index of the same region on
#   the same day at r = +0.089 (n = 33), and for the restock at -0.513, the
#   wrong sign. The clearfell settles it — aerial 1.235 (2017-04) to 0.141
#   (2018-06) across the December 2017 fell, site 0.016 to -0.048 and already
#   near zero in 2009. Not registration: those frames now sit at 2.7-4.4 m. It
#   is resolution, and the gate is on measured GROUND SAMPLING DISTANCE, derived
#   per group from its own fitted transform. So 2021, which exists only in the
#   site viewpoint, is NOT recoverable as a canopy measurement - and the reason
#   is now in the output rather than in someone's memory.
#
# v2.1.0  # Hollingham (2026) — 2026-08-31. THE SEED, which is what
#   v2.0.0 got wrong. Fixing the marker SIZE was necessary and not sufficient:
#   site24-3-2021m yielded 97 marker blobs and still matched four, because every
#   frame was seeded from the FIRST frame's affine and the site* captures are a
#   different viewpoint 91 px away. Martin: "they are all in the same location in
#   all images, and the same size" - measured true WITHIN a constellation group,
#   to 0.0 px, and the groups differ by a small rigid offset because the view was
#   nudged between sessions. So: group the frames by constellation, seed each
#   group from its OWN control outline where it has one, chain from a solved
#   group where the constellations genuinely coincide, and iterate the match/refit
#   to convergence instead of exactly twice. Also corrects v2.0.0's crop
#   fractions (computed for 1200 x 1920; the frames are 1920 x 1080) and turns
#   dilation off (it merged adjacent large markers).
#
# v2.0.0  # Hollingham (2026) — 2026-08-31. Martin signed off the
#   four changes below on 2026-08-31; spec in
#   working/updates/NRG_spec_script41_2026-08-31.md (W109-W112).
#
#   (1) MARKER DETECTION. The small blue markers of the `site*m` captures were
#   rejected by a 120 px blob floor, taking 60 region-frame values and the whole
#   of 2021 with them. Size bounds are config; the teardrop tip comes from each
#   blob's own bounding box instead of a fixed 16 px; crop margins are fractions
#   of the frame rather than pixels; and a dilation before labelling keeps an
#   anti-aliased small symbol as one component. NOTE what is NOT done: the
#   residual tolerance is untouched. If lowering the floor produces matches with
#   poor residuals, CANOPY_MAX_RESIDUAL_M must refuse them — the withholding
#   gate is the part that has been working correctly throughout.
#
#   (2) LEAF STATE. 41_01 gains leaf_state and ratio_to_conifer; report numbers
#   are computed on a FULL-LEAF basis only. The mislabelled
#   canopy_index_restock_plateau_median is withdrawn — its own note said "median
#   of every frame after the first", which spans two leaf states and the growth
#   limb — and no growth number is emitted, because growth and phenology are not
#   separable before 2012.
#
#   (3) CHANGE ON A COMMON GROUND GRID, pairing imagery dates rather than
#   manifest rows, registered frames only, with a withheld_reason column.
#
#   (4) THE CONTROL MASK subtracts the managed blocks and their buffer, which is
#   what the 2018 step in forest_in_view was.
#
# v1.0.0  # Hollingham (2026) — 2026-08-29. First issue. Formalises
#   the 2026-08-29 prototype (working/updates/NRG_BL_canopy_measurement…), whose
#   own recommendation was tools/ rather than a Script number; Martin ruled it
#   into the pipeline. The prototype's six hand-placed reference patches — its
#   stated weakest joint — are replaced by references derived from the KMLs.

import sys
import pathlib

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from utils.paths import (                                    # noqa: E402
    AERIAL_DIR, AERIAL_MANIFEST, KML_BROADLEAF, DATA_GEO_DIR, DIR_41,
    OUT_41_INDEX, OUT_41_CHANGE, OUT_41_REGISTRATION,
    OUT_41_SERIES_FIG, OUT_41_TRAJECTORY_FIG, OUT_41_REPORT_NUMBERS, INT_LOCATIONS,
    OUT_07_MAPS_DATA, OUT_41_WELL_CANOPY, OUT_41_WELL_CANOPY_TEST, OUT_41_WELL_CANOPY_FIG,
)
from utils.config import (                                   # noqa: E402
    CANOPY_TEXTURE_WINDOW, CANOPY_MIN_REGION_PX, CANOPY_MIN_REF_SEPARATION,
    CANOPY_MAX_RESIDUAL_M, CANOPY_CHANGE_PCTL, CANOPY_REF_BUFFER_M,
    CANOPY_MARKER_MIN_PX, CANOPY_MARKER_MAX_PX, CANOPY_MARKER_DILATE,
    CANOPY_CROP_FRAC_TOP, CANOPY_CROP_FRAC_LEFT, CANOPY_CROP_FRAC_RIGHT,
    CANOPY_CROP_FRAC_BOTTOM, CANOPY_CHANGE_GRID_M,
    CANOPY_CONSTELLATION_TOL_PX, CANOPY_GROUP_MIN_FRACTION, CANOPY_CHAIN_MIN_TIPS,
    CANOPY_MIN_CONTROL_POINTS, CANOPY_MATCH_RADII_NARROW, CANOPY_MATCH_RADII_WIDE,
    CANOPY_MATCH_MAX_ITER, CANOPY_MAX_GSD_M, CANOPY_REPORT_VIEWPOINT,
    LEAF_OFF_MONTHS, LEAF_EMERGING_MONTHS, LEAF_FULL_MONTHS,
    LEAF_SENESCING_MONTHS, CLEARFELL_DATE_ISO, CLEARFELL_ERA_SPLIT,
    PLANTATION_AREA_HA, FOREST_CIDS, CLUSTER_SHORT,
    CANOPY_WELL_BUFFER_M, CANOPY_WELL_BUFFER_SENS_M, WELL_CANOPY_TEST_P, WELL_CANOPY_COLLINEAR_R,
)
from utils.console_utils import banner, phase, step, info, warn, saved, track  # noqa: E402
from utils.render_utils import render_figure                 # noqa: E402
from utils.document_register import REPLANT_2002_YEAR       # noqa: E402  (2.18.0, N12b)
from utils.kml_io import read_kml                            # noqa: E402
from utils.map_utils import load_site_outline                # noqa: E402

# The control polygon: its outline is drawn in every frame, so it is what the
# per-viewpoint affine is measured FROM. Declared, not guessed.
CONTROL_KML = "broadleaf_restock"

# Analysis regions: name -> (kml stem or Features.kml layer name, kind)
# Frame-region values withheld for CLOUD / SHADOW contamination (visual
# inspection, MH 2026-09-07). The automatic gates -- registration, GSD, pixel
# count, reference separation -- do not detect cloud; these are set by eye.
# Keyed by (region, imagery-date 'YYYY-MM-DD'). W96/D-141.
CLOUD_WITHHOLD = {
    ("clearfell",         "2020-03-31"): "cloud shadow over the compartment (visual inspection)",
    ("felling_experiment","2020-03-31"): "cloud shadow over the compartment (visual inspection)",
    ("felling_1998_1",    "2020-03-31"): "cloud shadow over the block (visual inspection)",
    ("felling_1998_2",    "2020-03-31"): "cloud shadow over the block (visual inspection)",
    ("felling_1998_3",    "2020-04-24"): "cloud over the block (visual inspection)",
}

REGIONS = [
    ("broadleaf_restock", "kml:broadleaf_restock", "managed"),
    ("clearfell",         "kml:clearfell",         "managed"),
    ("felling_experiment", "features:Felling experiment", "managed"),
    ("felling_1998_1",    "kml:felling_1998_1",    "observed"),
    ("felling_1998_2",    "kml:felling_1998_2",    "observed"),
    ("felling_1998_3",    "kml:felling_1998_3",    "observed"),
    ("forest_control",    "kml:Forest_Control",    "observed"),
    ("warren_control",    "kml:warren_control",    "observed"),
    ("forest_in_view",    "features:Forest",       "control"),
]

# The control region. Named once here rather than spelled in three places, so
# the ratio, the mask correction and the report numbers cannot drift apart.
CONTROL_REGION = "forest_in_view"


# Frame -> viewpoint, populated from aerial_manifest.csv in main(). Module level
# because _viewpoint() is called per frame-region row and re-reading the CSV
# there would be thousands of reads.
_MANIFEST_VIEWPOINT: dict[str, str] = {}


def _viewpoint(frame_name: str) -> str:
    """Which camera position a frame was captured from.

    THIS MATTERS NOW AND DID NOT BEFORE. Until v2.1.0 only the `aerial` frames
    registered, so every usable value came from one viewpoint and the question
    never arose. With the site* and seabed frames recovered, the same region on
    the same DAY reads very differently between them — measured 2026-08-31 on
    2017-04-22: broadleaf_restock 1.045 from the aerial frame, -0.113 from the
    site frame, 0.113 from the seabed frame.

    That is not an error. Local texture depends on ground sampling distance and
    on obliquity, and these are three different views of the same ground. It
    means the index is comparable WITHIN a viewpoint and not between viewpoints,
    the way it is comparable within a leaf state and not between them.

    THE MANIFEST DECIDES THIS, NOT THE FILENAME (v2.6.0). The prefix parse below
    is a fallback that WARNS, because a frame reaching here without a manifest row
    is an anomaly: the frame list is built from that same manifest. The parse was
    the sole implementation until 2026-09-11, when six captures at 1.99 and
    2.65 km eye altitude joined two at 6.30 km -- all named `seabed*`, all
    therefore pooled into one viewpoint spanning 1.5 to 4.8 m/px. Nothing failed;
    it would simply have averaged three scales and reported the mean.
    """
    name = frame_name.strip()
    vp = _MANIFEST_VIEWPOINT.get(name)
    if isinstance(vp, str) and vp.strip():
        return vp.strip()
    n = name.lower()
    for v in ("aerial", "seabed", "site"):
        if n.startswith(v):
            warn(f"{name}: no viewpoint in the manifest; falling back to the "
                 f"filename prefix '{v}'. Add a viewpoint to its manifest row.")
            return v
    warn(f"{name}: no manifest viewpoint and no recognised prefix.")
    return "unknown"


def _leaf_state(month: int) -> str:
    """Which phenological class a frame's month belongs to.

    Named for LEAF STATE, not season (D-100). The classes are Martin's, set from
    the series itself on 2026-08-31, and they live in config so `season_lint`
    can see them and no script can define a private variant.
    """
    m = int(month)
    if m in LEAF_OFF_MONTHS:
        return "leaf_off"
    if m in LEAF_EMERGING_MONTHS:
        return "emerging"
    if m in LEAF_FULL_MONTHS:
        return "full_leaf"
    if m in LEAF_SENESCING_MONTHS:
        return "senescing"
    return "unclassified"


def _lum(a: np.ndarray) -> np.ndarray:
    """BT.709 luminance, matching the greyscale convention used elsewhere."""
    return (0.2126 * a[:, :, 0] + 0.7152 * a[:, :, 1] + 0.0722 * a[:, :, 2])


def _texture(lum: np.ndarray, w: int) -> np.ndarray:
    """Local standard deviation in a w x w window."""
    from scipy import ndimage
    k = np.ones((w, w), float) / (w * w)
    m = ndimage.convolve(lum, k, mode="nearest")
    m2 = ndimage.convolve(lum * lum, k, mode="nearest")
    return np.sqrt(np.maximum(m2 - m * m, 0.0))


def _region_stat(tex: np.ndarray, lum: np.ndarray, mask: np.ndarray):
    """mean(sd)/mean(luminance) over a mask, with the pixel count."""
    n = int(mask.sum())
    if n == 0:
        return np.nan, 0
    ml = float(lum[mask].mean())
    if ml < 1.0:                      # a 0-255 luminance; guard the DIVISOR, not
        return np.nan, n              # a 1e-6 epsilon (the prototype's bug)
    return float(tex[mask].mean()) / ml, n


def _frame_window(h: int, w: int) -> tuple:
    """The usable rectangle of a frame, as FRACTIONS of its own size.

    v1.0.0 wrote these as pixels — [:90], [:215], [1845:], [1000:] — which
    assumes one frame width. The 2026 capture is a different size because the
    window shifts when the historic imagery is toggled off, so absolute margins
    mask the wrong part of it. Returns (row0, row1, col0, col1).
    """
    return (int(round(CANOPY_CROP_FRAC_TOP * h)),
            int(round(CANOPY_CROP_FRAC_BOTTOM * h)),
            int(round(CANOPY_CROP_FRAC_LEFT * w)),
            int(round(CANOPY_CROP_FRAC_RIGHT * w)))


def _apply_window(mask: np.ndarray) -> np.ndarray:
    """Zero everything outside the usable rectangle, in place-safe fashion."""
    h, w = mask.shape
    r0, r1, c0, c1 = _frame_window(h, w)
    out = np.zeros_like(mask)
    out[r0:r1, c0:c1] = mask[r0:r1, c0:c1]
    return out


def _load_geometries():
    """Region polygons, plus the in-frame conifer and open references.

    The CONTROL region has the managed blocks and their buffer subtracted. It is
    a control for the managed change, so any overlap with a felled block makes it
    partly a control for the thing it is controlling — which is what the 5.6%
    step in forest_in_view after 2018 was. The same buffer the conifer REFERENCE
    already used is applied, so the two are constructed alike.

    Returns (regions, conifer_ref, open_ref, control_overlap_m2).
    """
    import geopandas as gpd
    import warnings
    from shapely.ops import unary_union

    out = {}
    feats = read_kml(DATA_GEO_DIR / "Features.kml")
    for name, spec, kind in REGIONS:
        if spec.startswith("kml:"):
            g = read_kml(DATA_GEO_DIR / f"{spec[4:]}.kml")
            geom = unary_union([x for x in g.geometry if x.geom_type in ("Polygon", "MultiPolygon")])
        else:
            sel = feats[feats["Name"] == spec.split(":", 1)[1]]
            geom = unary_union(list(sel.geometry)) if len(sel) else None
        if geom is None or geom.is_empty:
            warn(f"region {name}: no polygon found; skipped")
            continue
        out[name] = (geom, kind)

    # References, from the KMLs rather than by hand — the prototype's weakest
    # joint and the first thing it said an implementation must fix.
    forest = unary_union(list(feats[feats["Name"] == "Forest"].geometry))
    managed = unary_union([out[n][0] for n, _, k in REGIONS
                           if n in out and k == "managed"])
    conifer_ref = forest.difference(managed.buffer(CANOPY_REF_BUFFER_M))
    site_u = load_site_outline()
    open_ref = site_u.difference(forest.buffer(CANOPY_REF_BUFFER_M))

    # The control has the managed blocks subtracted, but NOT the buffer collar
    # the conifer REFERENCE uses. Subtracting both makes the control identical
    # to the reference, and the index of a region that IS the reference is 1.000
    # by construction with zero variance — measured, 2026-08-31, on the first
    # v2.1.0 run. A control that cannot move is not a control.
    overlap = 0.0
    if CONTROL_REGION in out:
        raw, kind = out[CONTROL_REGION]
        cleaned = raw.difference(managed)
        overlap = float(raw.area - cleaned.area)
        out[CONTROL_REGION] = (cleaned, kind)
    return out, conifer_ref, open_ref, overlap


def _affine_from_control(png_paths, control_geom):
    """Pixel<->grid affine per viewpoint, measured from the control outline.

    Returns (fn_grid_to_px, m_per_px_e, m_per_px_n, bbox_px) or None.
    """
    from PIL import Image
    a = np.asarray(Image.open(png_paths[0]).convert("RGB")).astype(int)
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    m = (g > 195) & (b < 60) & (g - b > 150) & (g - r > 50)
    m = _apply_window(m)
    ys, xs = np.nonzero(m)
    if len(xs) < 200:
        return None
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    minx, miny, maxx, maxy = control_geom.bounds
    mpx_e = (maxx - minx) / (x1 - x0)
    mpx_n = (maxy - miny) / (y1 - y0)

    def to_px(E, N):
        return (x0 + (np.asarray(E) - minx) / mpx_e,
                y0 + (maxy - np.asarray(N)) / mpx_n)

    return to_px, mpx_e, mpx_n, (int(x0), int(x1), int(y0), int(y1))


def _detect_markers(a: np.ndarray):
    """Blue placemark tips, in pixel coordinates.

    TWO SIZES. The `aerial` captures render large teardrops; the `site*m`
    captures render the same markers much smaller. v1.0.0 kept blobs of
    120-1500 px and took the tip 16 px below the centroid, both calibrated to
    the large symbol — so every small marker was rejected before matching, and
    even a detected one would have been placed 16 px away from where it points.

    Two changes make it scale-free. The blob floor comes from config and is set
    for the SMALL symbol. The tip is the bottom-centre of each blob's own
    bounding box, which is where a teardrop points regardless of its size.

    A dilation before labelling is the third: a small symbol is mostly
    anti-aliased edge, so a per-pixel colour test fragments it into several
    components, each below any sane floor. Size is measured on the UNDILATED
    mask so the bounds still mean what they say.
    """
    from scipy import ndimage
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    pin = (b > 150) & (b - r > 45) & (b - g > 30)
    pin = _apply_window(pin)
    lab_src = ndimage.binary_dilation(pin) if CANOPY_MARKER_DILATE else pin
    lab, n = ndimage.label(lab_src)
    if n == 0:
        return np.zeros((0, 2), float)
    sizes = ndimage.sum(pin, lab, range(1, n + 1))
    keep = [i + 1 for i in range(n)
            if CANOPY_MARKER_MIN_PX < sizes[i] < CANOPY_MARKER_MAX_PX]
    if not keep:
        return np.zeros((0, 2), float)
    # Bottom-centre of each blob: where the teardrop points, at any scale.
    slices = ndimage.find_objects(lab)
    tips = []
    for k in keep:
        sy, sx = slices[k - 1]
        tips.append([(sx.start + sx.stop - 1) / 2.0, float(sy.stop - 1)])
    return np.asarray(tips, float)


def _homography(P):
    """Eight-parameter projective fit to matched (E, N) -> (px, py) pairs."""
    E_, N_, U_, V_ = P[:, 0], P[:, 1], P[:, 2], P[:, 3]
    E0, N0 = E_.mean(), N_.mean()
    e, nn = (E_ - E0) / 1000.0, (N_ - N0) / 1000.0
    M, rhs = [], []
    for k in range(len(P)):
        M.append([e[k], nn[k], 1, 0, 0, 0, -U_[k] * e[k], -U_[k] * nn[k]])
        rhs.append(U_[k])
        M.append([0, 0, 0, e[k], nn[k], 1, -V_[k] * e[k], -V_[k] * nn[k]])
        rhs.append(V_[k])
    h, *_ = np.linalg.lstsq(np.array(M), np.array(rhs), rcond=None)

    def H(Ev, Nv, h=h, E0=E0, N0=N0):
        ee = (np.asarray(Ev, float) - E0) / 1000.0
        nv = (np.asarray(Nv, float) - N0) / 1000.0
        den = h[6] * ee + h[7] * nv + 1.0
        return ((h[0] * ee + h[1] * nv + h[2]) / den,
                (h[3] * ee + h[4] * nv + h[5]) / den)
    return H


def _match_and_fit(tips, E, N, seed, radii):
    """Match wells to marker tips and refit, ITERATING TO CONVERGENCE.

    v1.0.0 matched at 45 px, refit, matched at 18 px, and stopped. Two passes
    cannot bootstrap: a seed that starts with six matches ends with six. Here
    each radius is re-matched and re-fitted until the match count stops growing
    before the radius tightens, so a roughly-right seed pulls itself in.

    The homography is fitted alongside the affine at every step and kept only
    where it beats the affine on the same points — an affine cannot represent a
    perspective view, and the residual it leaves is structured, not random.
    """
    pred = seed
    P = None
    last = -1
    for radius in radii:
        for _ in range(CANOPY_MATCH_MAX_ITER):
            px, py = pred(E, N)
            pairs, used = [], set()
            for i in range(len(E)):
                d = np.hypot(tips[:, 0] - px[i], tips[:, 1] - py[i])
                j = int(d.argmin())
                if d[j] < radius and j not in used:
                    used.add(j)
                    pairs.append((E[i], N[i], tips[j, 0], tips[j, 1]))
            if len(pairs) < 6:
                return None, np.nan, np.nan, len(pairs)
            P = np.array(pairs)
            A = np.column_stack([P[:, 0], P[:, 1], np.ones(len(P))])
            cx, *_ = np.linalg.lstsq(A, P[:, 2], rcond=None)
            cy, *_ = np.linalg.lstsq(A, P[:, 3], rcond=None)

            def aff(Ev, Nv, cx=cx, cy=cy):
                Ev, Nv = np.asarray(Ev, float), np.asarray(Nv, float)
                return (cx[0] * Ev + cx[1] * Nv + cx[2],
                        cy[0] * Ev + cy[1] * Nv + cy[2])
            pred = aff
            if len(P) >= 8:
                H = _homography(P)
                hu, hv = H(P[:, 0], P[:, 1])
                au, av = aff(P[:, 0], P[:, 1])
                if (np.hypot(hu - P[:, 2], hv - P[:, 3]).mean()
                        < np.hypot(au - P[:, 2], av - P[:, 3]).mean()):
                    pred = H
            if len(pairs) == last:
                break
            last = len(pairs)
    u, v = pred(P[:, 0], P[:, 1])
    res = np.hypot(u - P[:, 2], v - P[:, 3])
    return pred, res, P, len(P)


def _constellation_offset(A, B, span, step=2):
    """Best integer (dx, dy) putting constellation A onto B, and how many
    tips then coincide. Cheap because the offsets are small: the view was
    nudged between sessions, not re-composed."""
    best = (-1, (0, 0))
    for dx in range(-span, span + 1, step):
        for dy in range(-span, span + 1, step):
            d = np.hypot(A[:, None, 0] + dx - B[None, :, 0],
                         A[:, None, 1] + dy - B[None, :, 1]).min(1)
            n = int((d < CANOPY_CONSTELLATION_TOL_PX).sum())
            if n > best[0]:
                best = (n, (dx, dy))
    return best


def _group_by_constellation(tips_by_frame):
    """Frames whose marker constellations coincide are the same viewpoint.

    Martin, 2026-08-31: "they are all in the same location in all images, and
    the same size." Measured true WITHIN a group, to 0.0 px. Between groups the
    view was nudged, so the constellation shifts rigidly — 12 px between the two
    site groups, 49 px for the 2026 aerial frame against its siblings. That 49 px
    against a 45 px first radius is the entire reason 2026 never registered.
    """
    groups = []
    for f, T in tips_by_frame.items():
        if len(T) < 6:
            groups.append([f])
            continue
        for g in groups:
            B = tips_by_frame[g[0]]
            if len(B) < 6:
                continue
            n, _ = _constellation_offset(T, B, span=4, step=1)
            if n >= CANOPY_GROUP_MIN_FRACTION * min(len(T), len(B)):
                g.append(f)
                break
        else:
            groups.append([f])
    return groups


def _seed_from_wells(tips, E, N):
    """A seed for a group with NO control outline: scan scale, vote translation.

    The site* and seabed captures carry no green control outline at all —
    measured, 0 pixels pass the test — so they can never be seeded from the
    control polygon, and v2.0.0's fallback of borrowing the aerial affine put
    them 91 px out. But the wells themselves are the ground truth: for every
    (well, tip) pair the implied translation is (tip - scaled well), and the
    true transform shows up as a PEAK in the histogram of those translations.
    Scan a coarse range of pixels-per-metre, take the best peak.

    Measured on this series: 44 of 88 wells land within 10 px for
    site1-1-2006m and 39 for site24-3-2021m, against 6 for the borrowed aerial
    affine. That is a seed the refinement can work from.
    """
    Ec, Nc = E.mean(), N.mean()
    best = (-1.0, None)
    for sx in np.arange(0.25, 1.25, 0.025):
        wx = (E - Ec) * sx
        for sy in np.arange(0.25, 1.25, 0.025):
            wy = -(N - Nc) * sy
            dx = (tips[:, 0][:, None] - wx[None, :]).ravel()
            dy = (tips[:, 1][:, None] - wy[None, :]).ravel()
            bx = np.arange(dx.min(), dx.max() + 6.0, 6.0)
            by = np.arange(dy.min(), dy.max() + 6.0, 6.0)
            if len(bx) < 2 or len(by) < 2:
                continue
            H, xe, ye = np.histogram2d(dx, dy, bins=[bx, by])
            i, j = np.unravel_index(H.argmax(), H.shape)
            if H[i, j] > best[0]:
                cx = (xe[i] + xe[i + 1]) / 2.0 - Ec * sx
                cy = (ye[j] + ye[j + 1]) / 2.0 + Nc * sy
                best = (float(H[i, j]), (sx, sy, cx, cy))
    if best[1] is None:
        return None
    sx, sy, cx, cy = best[1]

    def seed(Ev, Nv, sx=sx, sy=sy, cx=cx, cy=cy):
        return (np.asarray(Ev, float) * sx + cx, -np.asarray(Nv, float) * sy + cy)
    return seed


def _register_all(paths, ctrl_geom, E, N):
    """Register every frame, seeding each CONSTELLATION GROUP in its own right.

    Three seeds are tried per group, in this order, and the best accepted
    solution is kept:

      1. the group's OWN control outline, where the group has one. This alone
         recovers aerial31-3-2026, whose outline sits 80 px from its siblings'.
      2. a SOLVED group's transform, where the two constellations genuinely
         coincide (>= CANOPY_CHAIN_MIN_TIPS). Measured: the two site groups
         share 20 tips and chain; site-to-aerial shares 3 and does not — which
         is the guard that stops a seed crossing viewpoints, the exact fault in
         v2.0.0.
      3. the base control affine, as a last resort, with a wide radius schedule.

    "Best" is the LOWEST MEDIAN RESIDUAL among solutions with at least
    CANOPY_MIN_CONTROL_POINTS matches. Selecting a registration on its residual
    against known ground truth is not selecting a result on its outcome: the
    residual measures the fit to the 88 surveyed well positions, which is the
    thing being fitted, and it is reported per frame so the choice is auditable.
    """
    from PIL import Image
    tips_by = {}
    for p in track(paths, lambda p: p.name):
        a = np.asarray(Image.open(p).convert("RGB")).astype(int)
        tips_by[p.name] = _detect_markers(a)

    groups = _group_by_constellation(tips_by)
    by_name = {p.name: p for p in paths}
    info(f"{len(groups)} constellation group(s) across {len(paths)} frame(s):")
    for gi, g in enumerate(groups):
        info(f"    group {gi}: {len(tips_by[g[0]]):3d} tips, {len(g)} frame(s) "
             f"— {g[0]}" + (f" +{len(g) - 1} more" if len(g) > 1 else ""))

    base = None
    for p in paths:
        aff = _affine_from_control([p], ctrl_geom)
        if aff is not None:
            base = aff
            break
    if base is None:
        warn("no frame carries the control outline; cannot register anything")
        return {}, groups
    scale = (base[1] + base[2]) / 2.0

    solved, out = {}, {}
    for _pass in range(2):                     # a second pass lets a group chain
        for gi, g in enumerate(groups):        # off one solved in the first
            if gi in solved or len(tips_by[g[0]]) < 6:
                continue
            T = tips_by[g[0]]
            cands = []
            own = None
            for f in g:
                own = _affine_from_control([by_name[f]], ctrl_geom)
                if own is not None:
                    break
            if own is not None:
                cands.append(("own control outline", own[0], CANOPY_MATCH_RADII_NARROW))
            for sj, (spred, sT) in solved.items():
                n, (dx, dy) = _constellation_offset(T, sT, span=160, step=2)
                if n >= CANOPY_CHAIN_MIN_TIPS:
                    def chained(Ev, Nv, spred=spred, dx=dx, dy=dy):
                        u, v = spred(Ev, Nv)
                        return (np.asarray(u) - dx, np.asarray(v) - dy)
                    cands.append((f"chained from group {sj} ({dx:+d},{dy:+d}) px, "
                                  f"{n} tips coincide", chained,
                                  CANOPY_MATCH_RADII_NARROW))
            if own is None:
                vs = _seed_from_wells(T, E, N)
                if vs is not None:
                    cands.append(("well-constellation vote", vs,
                                  CANOPY_MATCH_RADII_NARROW))
                    cands.append(("well-constellation vote, wide", vs,
                                  CANOPY_MATCH_RADII_WIDE))
            cands.append(("base control affine", base[0], CANOPY_MATCH_RADII_WIDE))
            cands.append(("base control affine", base[0], CANOPY_MATCH_RADII_NARROW))

            best = None
            for how, seed, radii in cands:
                pred, res, P, n = _match_and_fit(T, E, N, seed, radii)
                if pred is None or n < CANOPY_MIN_CONTROL_POINTS:
                    continue
                med = float(np.median(res)) * scale
                if best is None or med < best[0]:
                    best = (med, float(np.percentile(res, 95)) * scale, n, pred, how)
            if best is None:
                continue
            med, p95, n, pred, how = best
            solved[gi] = (pred, T)
            # Ground sampling distance from the fitted transform itself: move a
            # well 100 m east and 100 m north and see how far the image moves.
            _E0, _N0 = float(np.mean(E)), float(np.mean(N))
            _u0, _v0 = pred(_E0, _N0)
            _ue, _ve = pred(_E0 + 100.0, _N0)
            _un, _vn = pred(_E0, _N0 + 100.0)
            _ge = 100.0 / max(float(np.hypot(_ue - _u0, _ve - _v0)), 1e-9)
            _gn = 100.0 / max(float(np.hypot(_un - _u0, _vn - _v0)), 1e-9)
            gsd = (_ge + _gn) / 2.0
            for f in g:
                out[f] = dict(fitted=pred, median_m=med, p95_m=p95,
                              n=n, group=gi, seed=how, gsd_m=gsd)
            info(f"    group {gi}: {n} points, median {med:.2f} m, p95 {p95:.2f} m, "
                 f"GSD {gsd:.2f} m/px — {how}")

    for gi, g in enumerate(groups):
        if gi not in solved:
            for f in g:
                out[f] = dict(fitted=None, median_m=np.nan, p95_m=np.nan,
                              n=len(tips_by[f]), group=gi, gsd_m=np.nan,
                              seed="no seed produced an accepted fit")
            warn(f"    group {gi} UNREGISTERED ({len(tips_by[g[0]])} tips): "
                 f"{', '.join(g)}")
    return out, groups


# ── Change detection on a common ground grid ─────────────────────────────────

def _build_grid(geoms):
    """A regular OSGB grid covering the union of the analysis polygons.

    Change is differenced HERE, not in pixel space. The frames differ in size and
    viewpoint, so a pixel difference measures the perspective; a difference on
    the ground measures the ground.
    """
    from shapely.ops import unary_union
    u = unary_union(list(geoms))
    minx, miny, maxx, maxy = u.bounds
    res = float(CANOPY_CHANGE_GRID_M)
    minx, miny = np.floor(minx / res) * res, np.floor(miny / res) * res
    maxx, maxy = np.ceil(maxx / res) * res, np.ceil(maxy / res) * res
    ge = np.arange(minx, maxx + res, res)
    gn = np.arange(maxy, miny - res, -res)          # north-up rows
    EE, NN = np.meshgrid(ge, gn)
    return EE, NN, (minx, miny, maxx, maxy, res)


def _grid_mask_of(geom, extent):
    """Rasterise a polygon onto the ground grid.

    In grid space the transform is a plain affine — the grid IS north-up OSGB —
    so this is exact, unlike the pixel-space rasterisation, which has to project
    through a homography.
    """
    from PIL import Image, ImageDraw
    minx, miny, maxx, maxy, res = extent
    w = int(round((maxx - minx) / res)) + 1
    h = int(round((maxy - miny) / res)) + 1
    img = Image.new("1", (w, h), 0)
    d = ImageDraw.Draw(img)
    polys = (list(geom.geoms) if geom.geom_type == "MultiPolygon" else [geom])
    for poly in polys:
        cc = list(poly.exterior.coords)[:-1]
        d.polygon([((c[0] - minx) / res, (maxy - c[1]) / res) for c in cc], fill=1)
        for ring in poly.interiors:
            cc = list(ring.coords)[:-1]
            d.polygon([((c[0] - minx) / res, (maxy - c[1]) / res) for c in cc], fill=0)
    return np.array(img, dtype=bool)


def _sample_to_grid(lum, fitted, EE, NN):
    """Nearest-neighbour sample of one frame onto the ground grid.

    Returns (values, valid). `valid` is False wherever the grid node falls
    outside the frame's usable window, so a pair is compared only where BOTH
    frames actually saw the ground.
    """
    h, w = lum.shape
    r0, r1, c0, c1 = _frame_window(h, w)
    px, py = fitted(EE.ravel(), NN.ravel())
    xi = np.rint(np.asarray(px, float)).astype(int)
    yi = np.rint(np.asarray(py, float)).astype(int)
    ok = (xi >= c0) & (xi < c1) & (yi >= r0) & (yi < r1)
    vals = np.full(xi.shape, np.nan, float)
    vals[ok] = lum[yi[ok], xi[ok]]
    return vals.reshape(EE.shape), ok.reshape(EE.shape)


def _pin_mask(a: np.ndarray) -> np.ndarray:
    """2.16.0: the rendered placemark pixels, dilated by the texture window.

    Every forest well carries a marker at its own position, so a disc centred
    on the well would otherwise measure the marker's edges as canopy texture.
    The colour test is _detect_markers' own; the dilation covers the window
    over which a marker pixel raises the local SD."""
    from scipy import ndimage
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    pin = (b > 150) & (b - r > 45) & (b - g > 30)
    return ndimage.binary_dilation(pin, iterations=int(CANOPY_TEXTURE_WINDOW))


def _partial_r(y, x, z):
    """Pearson r of y and x with z partialled out (OLS with intercept), and its two-sided p on n - 3 df."""
    from scipy import stats
    y, x, z = (np.asarray(v, float) for v in (y, x, z))
    Z = np.column_stack([np.ones_like(z), z])
    ry = y - Z @ np.linalg.lstsq(Z, y, rcond=None)[0]
    rx = x - Z @ np.linalg.lstsq(Z, x, rcond=None)[0]
    r = float(np.corrcoef(ry, rx)[0, 1])
    df = len(y) - 3
    t = r * np.sqrt(df / max(1e-300, 1.0 - r * r))
    return r, float(2 * stats.t.sf(abs(t), df))


def _canopy_at_wells(paths, cache, ref_stats, rasterise, regions) -> list:
    """2.16.0 (D-263, spec NRG_spec_canopy_at_wells_2026-10-15).

    Paper 1 section 4.8 reads the C4/C5 split in atmospheric draw (beta_2) as
    elevation and substrate "beneath a common pine canopy". The canopy was never
    measured at the wells. Here the texture index is read in a disc of
    CANOPY_WELL_BUFFER_M around each forest well (C4, C5; the Table 7 set and
    basis, 07_coeff_maps_data.csv), marker pixels masked, normalised in-frame
    exactly as the compartment regions are, and gated the same way.

    The TEST uses the pre-felling frames (imagery before CLEARFELL_DATE_ISO) on
    CANOPY_REPORT_VIEWPOINT, because beta_2 is fitted over a record that is
    mostly pre-felling; the full-record median is reported beside it. The rule
    was fixed before the run (Martin, 2026-10-15 06:38):
      not separable      |r(canopy, elevation)| > WELL_CANOPY_COLLINEAR_R
      elevation stands   partial r(beta_2, elevation | canopy) has p < WELL_CANOPY_TEST_P
                         and partial r(beta_2, canopy | elevation) does not
      canopy contributes partial r(beta_2, canopy | elevation) has p < WELL_CANOPY_TEST_P
      not separable      otherwise
    The index is TEXTURE (canopy and understorey together), not canopy fraction.
    Returns report-number rows for the primary radius."""
    from PIL import Image
    from scipy import stats
    from shapely.geometry import Point
    import matplotlib.pyplot as plt

    coeff = pd.read_csv(OUT_07_MAPS_DATA)
    forest = coeff[coeff["Cluster_ID"].isin(FOREST_CIDS)].copy()
    forest["well"] = forest["Name_Original"].str.strip().str.upper()
    felled = {n: g for n, (g, _) in regions.items()
              if n.startswith("clearfell") or n.startswith("felling")}
    radii = (float(CANOPY_WELL_BUFFER_M),) + tuple(float(x) for x in CANOPY_WELL_BUFFER_SENS_M)
    cut = pd.Timestamp(CLEARFELL_DATE_ISO)

    rows = []
    for p in paths:
        if p.name not in ref_stats or p.name not in cache:
            continue
        o_stat, sep, d, gsd, registered, fitted = ref_stats[p.name]
        lum, tex = cache[p.name]
        h_, w_ = lum.shape
        a = np.asarray(Image.open(p).convert("RGB")).astype(float)
        pins = _pin_mask(a)
        area = _apply_window(np.ones((h_, w_), bool))
        for R in radii:
            for _, wr in forest.iterrows():
                disc = Point(float(wr["E"]), float(wr["N"])).buffer(R, 64)
                reason, npx, val = "", 0, np.nan
                if not registered or fitted is None:
                    reason = "frame not registered (or residual over CANOPY_MAX_RESIDUAL_M)"
                elif np.isfinite(gsd) and gsd > CANOPY_MAX_GSD_M:
                    reason = f"ground sampling distance {gsd:.2f} m/px > {CANOPY_MAX_GSD_M}"
                else:
                    full = rasterise(disc, fitted, w_, h_)
                    inview = full & area
                    m = inview & ~pins
                    npx = int(m.sum())
                    # Containment is tested on the disc's projected outline, not on a pixel
                    # count: the frames are perspective views, so a fixed metres-per-pixel
                    # area underestimates the far (northern) side and would reject discs
                    # that are wholly in view.
                    cc = list(disc.exterior.coords)
                    px, py = (np.asarray(v, float) for v in fitted([c[0] for c in cc], [c[1] for c in cc]))
                    r0, r1, c0, c1 = _frame_window(h_, w_)
                    if not ((px >= 0).all() and (px < w_).all() and (py >= 0).all() and (py < h_).all()):
                        reason = "disc not wholly inside the frame"
                    elif not ((px >= c0).all() and (px < c1).all() and (py >= r0).all() and (py < r1).all()):
                        reason = "disc not wholly inside the usable window"
                    elif npx < CANOPY_MIN_REGION_PX:
                        reason = f"disc {npx} px after marker mask < {CANOPY_MIN_REGION_PX}"
                    elif not np.isfinite(sep) or sep < CANOPY_MIN_REF_SEPARATION:
                        reason = f"reference separation {sep:.4f} < {CANOPY_MIN_REF_SEPARATION}"
                    else:
                        r_stat, _ = _region_stat(tex, lum, m)
                        val = (r_stat - o_stat) / sep
                rows.append({"well": wr["well"], "cluster": int(wr["Cluster_ID"]), "radius_m": R,
                             "imagery_date": d.date(), "frame": p.name, "viewpoint": _viewpoint(p.name),
                             "pre_felling": bool(d < cut), "n_px": npx,
                             "index": None if reason else float(val), "withheld_reason": reason})
    det = pd.DataFrame(rows)
    det.to_csv(OUT_41_WELL_CANOPY, index=False)
    saved(OUT_41_WELL_CANOPY.name)

    ok = det[det["index"].notna() & (det["viewpoint"] == CANOPY_REPORT_VIEWPOINT)]
    per = []
    for (w, R), g in ok.groupby(["well", "radius_m"]):
        pre = g[g["pre_felling"]]["index"]
        per.append({"well": w, "radius_m": R, "canopy_pre": float(pre.median()) if len(pre) else np.nan,
                    "n_pre": int(len(pre)), "canopy_all": float(g["index"].median()), "n_all": int(len(g))})
    per = pd.DataFrame(per)
    forest["in_felled_compartment"] = [
        ";".join(n for n, g in felled.items() if Point(e, n_).buffer(CANOPY_WELL_BUFFER_M).intersects(g))
        for e, n_ in zip(forest["E"], forest["N"])]

    tests, rn = [], []
    for R in radii:
        f = forest.merge(per[per["radius_m"] == R], on="well", how="left")
        use = f.dropna(subset=["canopy_pre", "beta_2_atmospheric_draw", "dem"])
        n = len(use)
        row = {"radius_m": R, "basis": "pre-felling median, " + CANOPY_REPORT_VIEWPOINT,
               "n_wells": n, "n_forest_wells": len(f),
               "wells_without_value": ";".join(sorted(set(f["well"]) - set(use["well"]))),
               "elevation_range_m": f"{use['dem'].min():.2f}-{use['dem'].max():.2f}" if n else ""}
        if n >= 5:
            b2, cz, el = use["beta_2_atmospheric_draw"], use["canopy_pre"], use["dem"]
            row["r_beta2_canopy"], row["p_beta2_canopy"] = (float(v) for v in stats.pearsonr(b2, cz))
            row["r_beta2_elevation"], row["p_beta2_elevation"] = (float(v) for v in stats.pearsonr(b2, el))
            row["r_canopy_elevation"], row["p_canopy_elevation"] = (float(v) for v in stats.pearsonr(cz, el))
            row["partial_r_beta2_canopy_given_elev"], row["partial_p_beta2_canopy_given_elev"] = _partial_r(b2, cz, el)
            row["partial_r_beta2_elev_given_canopy"], row["partial_p_beta2_elev_given_canopy"] = _partial_r(b2, el, cz)
            c4 = use[use["Cluster_ID"] == 4]["canopy_pre"]; c5 = use[use["Cluster_ID"] == 5]["canopy_pre"]
            row["canopy_c4_median"] = float(c4.median()) if len(c4) else np.nan
            row["canopy_c5_median"] = float(c5.median()) if len(c5) else np.nan
            row["mw_p_c4_vs_c5"] = (float(stats.mannwhitneyu(c4, c5, alternative="two-sided").pvalue)
                                    if len(c4) and len(c5) else np.nan)
            if abs(row["r_canopy_elevation"]) > WELL_CANOPY_COLLINEAR_R:
                v = "not separable"
            elif (row["partial_p_beta2_elev_given_canopy"] < WELL_CANOPY_TEST_P
                  and row["partial_p_beta2_canopy_given_elev"] >= WELL_CANOPY_TEST_P):
                v = "elevation stands"
            elif row["partial_p_beta2_canopy_given_elev"] < WELL_CANOPY_TEST_P:
                v = "canopy contributes"
            else:
                v = "not separable"
            row["verdict"] = v
        else:
            row["verdict"] = f"not evaluated: {n} wells with a pre-felling value"
        tests.append(row)
        info(f"  radius {R:g} m: {n}/{len(f)} wells; verdict: {row['verdict']}")
        if R == radii[0]:
            prim = use
    tdf = pd.DataFrame(tests)
    tdf.to_csv(OUT_41_WELL_CANOPY_TEST, index=False)
    saved(OUT_41_WELL_CANOPY_TEST.name)

    t0 = tests[0]
    era = f"pre-felling ({CANOPY_REPORT_VIEWPOINT}, before {CLEARFELL_DATE_ISO[:7]})"
    def add(k, v, unit, note):
        rn.append({"Parameter": k, "Well": "", "Era": era, "Value": v, "Unit": unit, "Note": note})
    add("well_canopy_n_wells", float(t0["n_wells"]), "wells",
        f"forest wells (C4, C3f) with a pre-felling canopy value at {CANOPY_WELL_BUFFER_M:g} m, of {t0['n_forest_wells']}")
    for k, unit in [("r_beta2_canopy", "r"), ("p_beta2_canopy", "p"), ("r_canopy_elevation", "r"),
                    ("p_canopy_elevation", "p"),  # 2.19.0: Paper 1's "p = 0.39" (J-62 follow-up)
                    ("partial_r_beta2_canopy_given_elev", "r"), ("partial_p_beta2_canopy_given_elev", "p"),
                    ("partial_r_beta2_elev_given_canopy", "r"), ("partial_p_beta2_elev_given_canopy", "p"),
                    ("canopy_c4_median", "index"), ("canopy_c5_median", "index"), ("mw_p_c4_vs_c5", "p")]:
        if k in t0:
            add(f"well_canopy_{k}", float(t0[k]), unit,
                f"radius {CANOPY_WELL_BUFFER_M:g} m; beta_2 on the Table 7 basis (07_coeff_maps_data.csv); "
                f"texture index (canopy and understorey), not canopy fraction")
    if t0["n_wells"] >= 5:  # 2.19.0: the range of the per-well index Paper 1 quotes ("0.15 to 1.47")
        for k, fn in [("canopy_min", "min"), ("canopy_max", "max")]:
            add(f"well_canopy_{k}", float(getattr(prim["canopy_pre"], fn)()), "index",
                f"{fn} over the {t0['n_wells']} forest wells of the per-well pre-felling median index, radius "
                f"{CANOPY_WELL_BUFFER_M:g} m; texture index (canopy and understorey), not canopy fraction")
    code = {"elevation stands": 1.0, "canopy contributes": 2.0, "not separable": 0.0}.get(t0["verdict"], float("nan"))
    add("well_canopy_verdict", code, "code",
        f"{t0['verdict']} (1 elevation stands, 2 canopy contributes, 0 not separable); rule fixed before the run "
        f"(WELL_CANOPY_TEST_P, WELL_CANOPY_COLLINEAR_R; D-263)")

    if t0["n_wells"] >= 5:
        fig, ax = plt.subplots(figsize=(7.5, 5.5))
        mk = {4: "D", 5: "P"}   # FOREST_CIDS: C4, C3f (D-348)
        sc = None
        for cid, g in prim.groupby("Cluster_ID"):
            sc = ax.scatter(g["dem"], g["beta_2_atmospheric_draw"], c=g["canopy_pre"], cmap="viridis",
                            vmin=float(prim["canopy_pre"].min()), vmax=float(prim["canopy_pre"].max()),
                            marker=mk.get(int(cid), "o"), s=70, edgecolor="k", lw=0.5,
                            label=CLUSTER_SHORT.get(int(cid), f"C{int(cid)}"))   # D-348: C3f
        for _, r_ in prim.iterrows():
            ax.annotate(r_["well"], (r_["dem"], r_["beta_2_atmospheric_draw"]), fontsize=7,
                        xytext=(4, 3), textcoords="offset points")
        cb = fig.colorbar(sc, ax=ax)
        cb.set_label(f"canopy texture index, {CANOPY_WELL_BUFFER_M:g} m disc, pre-felling median")
        ax.set_xlabel("ground elevation (m OD)")
        ax.set_ylabel("β₂ atmospheric draw")
        ax.set_title(f"Forest wells: β₂ against elevation, coloured by canopy texture — {t0['verdict']}")
        from matplotlib.lines import Line2D
        ax.legend(handles=[Line2D([0], [0], marker=mk[c], color="w", markerfacecolor="0.6", markeredgecolor="k",
                                  markersize=8, label=CLUSTER_SHORT.get(c, f"C{c}")) for c in FOREST_CIDS],
                  fontsize=8, loc="upper left")
        render_figure(fig, OUT_41_WELL_CANOPY_FIG)
        saved(OUT_41_WELL_CANOPY_FIG.name)
    return rn


def main() -> int:
    banner("41", "Canopy and forest cover from the dated aerial series",
           version=__version__)

    if not AERIAL_MANIFEST.exists():
        warn(f"No aerial manifest at {AERIAL_MANIFEST.name} — the imagery is not "
             f"in the repository by design (D-081). Skipping Script 41.")
        return 0
    # The script creates its own output directory, as Scripts 30, 32, 34, 35, 36,
    # 37, 37b, 38, 39 and 40 do. paths.py used to do it at import, which meant
    # every module in the project created this directory just by importing paths.
    # DIR_41 is imported by name: `paths` is rebound to a list a few lines below,
    # so `paths.DIR_41` would not resolve here.
    DIR_41.mkdir(parents=True, exist_ok=True)

    man = pd.read_csv(AERIAL_MANIFEST)
    man = man[man["role"] == "registration"].copy()
    man["imagery_date"] = pd.to_datetime(man["imagery_date"])
    man = man.sort_values("imagery_date")
    _MANIFEST_VIEWPOINT.clear()
    if "viewpoint" in man.columns:
        _MANIFEST_VIEWPOINT.update(
            {str(k): str(v) for k, v in zip(man["filename"], man["viewpoint"])
             if isinstance(v, str) and v.strip()})
    else:
        warn("aerial_manifest.csv has no viewpoint column; every frame will "
             "fall back to its filename prefix.")
    paths = [AERIAL_DIR / f for f in man["filename"]]
    missing = [p.name for p in paths if not p.exists()]
    if missing:
        warn(f"{len(missing)} frame(s) named in the manifest are absent "
             f"(e.g. {missing[0]}). Skipping Script 41.")
        return 0

    phase(1, "Geometry and registration")
    regions, conifer_ref, open_ref, ctrl_overlap = _load_geometries()
    import geopandas as gpd
    import warnings
    from shapely.ops import unary_union
    ctrl = unary_union(list(read_kml(DATA_GEO_DIR / f"{CONTROL_KML}.kml").geometry))

    if ctrl_overlap > 0:
        info(f"control region {CONTROL_REGION}: {ctrl_overlap / 10000.0:.2f} ha "
             f"of managed block subtracted (NOT the reference's buffer collar — "
             f"with the collar the control becomes the reference and reads "
             f"1.000 exactly, which is not a control)")
        info("  (the un-subtracted control stepped 1.010 -> 0.954 across the "
             "2017 clearfell; a control must not contain what it controls for)")

    aff = _affine_from_control(paths, ctrl)
    if aff is None:
        warn("control outline not detected in the first frame; cannot register. "
             "Skipping Script 41.")
        return 0
    to_px, mpx_e, mpx_n, bbox = aff
    info(f"affine from {CONTROL_KML}: {mpx_e:.2f} m/px E-W, {mpx_n:.2f} m/px N-S")
    info(f"  the {abs(mpx_e - mpx_n) / max(mpx_e, mpx_n) * 100:.0f}% anisotropy is "
         f"the perspective; these are captures, not orthophotos")

    from PIL import Image, ImageDraw
    h, w = np.asarray(Image.open(paths[0]).convert("RGB")).shape[:2]
    # The crop fractions were chosen to reproduce v1.0.0's pixel literals
    # exactly on the frame size they were written for. Log the derived window so
    # that assumption is visible in the run rather than trusted, and log any
    # frame whose size differs — which is how the 2026 capture announces itself.
    _r0, _r1, _c0, _c1 = _frame_window(h, w)
    info(f"frame {w} x {h}; usable window rows {_r0}-{_r1}, cols {_c0}-{_c1} "
         f"(fractions of the frame, not pixels)")
    _sizes = {}
    for _p in paths:
        with Image.open(_p) as _im:
            _sizes.setdefault(_im.size, []).append(_p.name)
    if len(_sizes) > 1:
        warn(f"{len(_sizes)} different frame sizes in the series — the window is "
             f"scaled per frame, but check the odd ones registered:")
        for _sz, _names in sorted(_sizes.items(), key=lambda kv: -len(kv[1])):
            warn(f"    {_sz[0]} x {_sz[1]}  ({len(_names)} frame(s), "
                 f"e.g. {_names[0]})")

    # Register every frame, one CONSTELLATION GROUP at a time. v1.0.0 fitted
    # once on the first frame and used that transform for everything, which is
    # why a different viewpoint could never register however well its markers
    # were found.
    import pandas as _pd
    _w = _pd.read_csv(INT_LOCATIONS)
    _ec = next(c for c in _w.columns if c.lower() in ("easting", "e", "x"))
    _nc = next(c for c in _w.columns if c.lower() in ("northing", "n", "y"))
    E_all = _w[_ec].values.astype(float)
    N_all = _w[_nc].values.astype(float)
    reg, groups = _register_all(paths, ctrl, E_all, N_all)

    # Masks are rasterised PER CONSTELLATION GROUP, through that group's own
    # fitted transform and at the frame's own size, and cached on
    # (group, width, height). One raster shared across groups measures a
    # different patch of ground for every group but the first; see the 2.10.0
    # version note.
    def _rasterise(geom, project, w_, h_):
        """Rasterise a projected polygon in PIXEL space.

        The transform is a homography, not an affine, so a north-up raster
        transform cannot express it. Projecting the vertices and filling in
        pixel space is exact for the model we actually fitted.
        """
        img = Image.new("1", (int(w_), int(h_)), 0)
        d = ImageDraw.Draw(img)
        polys = (list(geom.geoms) if geom.geom_type == "MultiPolygon" else [geom])
        for poly in polys:
            cc = list(poly.exterior.coords)[:-1]
            xs, ys = project([c[0] for c in cc], [c[1] for c in cc])
            d.polygon(list(zip(np.asarray(xs), np.asarray(ys))), fill=1)
            for ring in poly.interiors:
                cc = list(ring.coords)[:-1]
                xs, ys = project([c[0] for c in cc], [c[1] for c in cc])
                d.polygon(list(zip(np.asarray(xs), np.asarray(ys))), fill=0)
        return np.array(img, dtype=bool)

    _mask_cache = {}

    def _masks_for(frame_name, w_, h_):
        """(masks, ref_con, ref_opn) for one frame's group, at its own size."""
        r = reg.get(frame_name, {})
        gi = r.get("group")
        key = (gi, int(w_), int(h_))
        if key in _mask_cache:
            return _mask_cache[key]
        project = r.get("fitted")
        fallback = project is None
        if fallback:
            # An unregistered group has no transform of its own. The
            # control-polygon affine keeps the pixel counts defined so the
            # frame can still be reported, but it does not model the
            # perspective — and every region on such a frame is withheld a few
            # lines below on the registration test anyway.
            project = to_px
        area = _apply_window(np.ones((int(h_), int(w_)), bool))
        ms = {n: _rasterise(g, project, w_, h_) & area
              for n, (g, _) in regions.items()}
        rc = _rasterise(conifer_ref, project, w_, h_) & area
        ro = _rasterise(open_ref, project, w_, h_) & area
        info(f"  masks for constellation group {gi} at {int(w_)} x {int(h_)} px:")
        if fallback:
            warn(f"    group {gi} did not register; masks fall back to the "
                 f"control-polygon affine, which does not model the perspective")
        for n, m in ms.items():
            info(f"    region {n:20s} {int(m.sum()):7d} px in view")
        info(f"    reference conifer      {int(rc.sum()):7d} px")
        info(f"    reference open         {int(ro.sum()):7d} px")
        _mask_cache[key] = (ms, rc, ro)
        return _mask_cache[key]

    phase(2, "Texture index per frame")
    reg_rows, idx_rows, cache, transforms = [], [], {}, {}
    ref_stats = {}
    for p, d in track(zip(paths, man["imagery_date"]), lambda item: item[0].name,
                       total=len(paths), lines=True):
        r = reg.get(p.name, {})
        fitted, med, p95 = r.get("fitted"), r.get("median_m", np.nan), r.get("p95_m", np.nan)
        nmatch = int(r.get("n", 0))
        reg_rows.append({"frame": p.name, "imagery_date": d.date(),
                         "constellation_group": r.get("group"),
                         "gsd_m": r.get("gsd_m"),
                         "seed": r.get("seed", ""),
                         "n_control_points": nmatch,
                         "residual_median_m": None if not np.isfinite(med) else med,
                         "residual_p95_m": None if not np.isfinite(p95) else p95})
        a = np.asarray(Image.open(p).convert("RGB")).astype(float)
        lum = _lum(a)
        tex = _texture(lum, CANOPY_TEXTURE_WINDOW)
        cache[p.name] = (lum, tex)
        # This frame's own masks: its group's transform, its own pixel size.
        masks, ref_con, ref_opn = _masks_for(p.name, lum.shape[1], lum.shape[0])
        registered = (fitted is not None and np.isfinite(p95)
                      and p95 <= CANOPY_MAX_RESIDUAL_M)
        if registered:
            transforms[p.name] = fitted
        if lum.shape != ref_con.shape:
            c_stat = o_stat = np.nan
        else:
            c_stat, _ = _region_stat(tex, lum, ref_con)
            o_stat, _ = _region_stat(tex, lum, ref_opn)
        sep = c_stat - o_stat
        # 2.16.0: for the wells phase. The transform is captured here because phase 4 rebinds `reg`
        # as a loop variable (`for reg, lab, col, mk in series`).
        ref_stats[p.name] = (o_stat, sep, d, r.get("gsd_m", np.nan), registered, fitted)
        # The registration test comes FIRST. A frame that did not register
        # cannot have a meaningful reference separation either, and v1.0.0
        # reported that downstream symptom instead of the cause.
        vals_this_frame = {}
        # A mask is a PIXEL-SPACE raster and cannot be indexed by a frame of a
        # different size — numpy raises rather than silently misaligning. Since
        # 2.10.0 each frame's masks are built at that frame's own size, so this
        # cannot fire; it stays as a defence, because the failure it catches is
        # an IndexError that kills the step rather than a wrong number.
        _shape_mismatch = (lum.shape != next(iter(masks.values())).shape
                           if masks else False)
        for name, m in masks.items():
            if _shape_mismatch:
                r_stat, npx = np.nan, 0
            else:
                r_stat, npx = _region_stat(tex, lum, m)
            reason = ""
            if _shape_mismatch:
                reason = (f"frame is {lum.shape[1]}x{lum.shape[0]} px; the region "
                          f"masks were rasterised at "
                          f"{m.shape[1]}x{m.shape[0]} and cannot be applied to it")
            _gsd = r.get("gsd_m", np.nan)
            if np.isfinite(_gsd) and _gsd > CANOPY_MAX_GSD_M:
                reason = (f"ground sampling distance {_gsd:.2f} m/px > "
                          f"{CANOPY_MAX_GSD_M} — the {CANOPY_TEXTURE_WINDOW} px "
                          f"texture window spans "
                          f"{_gsd * CANOPY_TEXTURE_WINDOW:.0f} m of ground and "
                          f"cannot resolve a crown. Measured: this viewpoint's "
                          f"index correlates with the aerial index of the same "
                          f"region on the same day at r = +0.089")
            elif not np.isfinite(p95):
                reason = (f"registration failed: only {nmatch} placemark(s) "
                          f"matched — the frame is not registered, so the "
                          f"region mask cannot be trusted")
            elif p95 > CANOPY_MAX_RESIDUAL_M:
                reason = f"registration p95 {p95:.1f} m > {CANOPY_MAX_RESIDUAL_M}"
            elif npx < CANOPY_MIN_REGION_PX:
                reason = f"region {npx} px < {CANOPY_MIN_REGION_PX}"
            elif not np.isfinite(sep) or sep < CANOPY_MIN_REF_SEPARATION:
                reason = f"reference separation {sep:.4f} < {CANOPY_MIN_REF_SEPARATION}"
            _cw = CLOUD_WITHHOLD.get((name, str(d.date())))
            if _cw:
                reason = _cw
            val = np.nan if reason else (r_stat - o_stat) / sep
            vals_this_frame[name] = None if reason else float(val)
            idx_rows.append({"region": name, "imagery_date": d.date(),
                             "frame": p.name,
                             "leaf_state": _leaf_state(d.month),
                             "viewpoint": _viewpoint(p.name),
                             "n_px": npx,
                             "index": None if reason else float(val),
                             "ratio_to_conifer": None,
                             "withheld_reason": reason})
        # The in-frame ratio to the control. Not a convenience: it is what makes
        # frames comparable, by cancelling exposure and any residual frame-level
        # effect, and leaving a reader to compute it invites them not to.
        ctrl_val = vals_this_frame.get(CONTROL_REGION)
        if ctrl_val:
            for row in idx_rows[-len(masks):]:
                if row["index"] is not None:
                    row["ratio_to_conifer"] = row["index"] / ctrl_val

    # D-035: stores carry what the pipeline computed. Rounding is a rendering
    # decision and belongs where a number is shown, not where it is written.
    pd.DataFrame(reg_rows).to_csv(OUT_41_REGISTRATION, index=False)
    saved(OUT_41_REGISTRATION.name)
    idx = pd.DataFrame(idx_rows)
    idx.to_csv(OUT_41_INDEX, index=False)
    saved(OUT_41_INDEX.name)

    phase(3, "Change between consecutive imagery dates, on the ground")
    EE, NN, extent = _build_grid([g for _, (g, _) in regions.items()])
    gmasks = {n: _grid_mask_of(g, extent) for n, (g, _) in regions.items()}
    info(f"change grid {EE.shape[1]} x {EE.shape[0]} at "
         f"{CANOPY_CHANGE_GRID_M:.0f} m; frames are differenced here, never "
         f"pixel-to-pixel")

    # One frame per imagery date: the registered one with the best residual.
    reg_df = pd.DataFrame(reg_rows)
    reg_df["ok"] = reg_df["frame"].isin(transforms)
    per_date = {}
    for d, grp in reg_df.groupby("imagery_date"):
        good = grp[grp["ok"]]
        per_date[d] = (good.sort_values("residual_p95_m").iloc[0]["frame"]
                       if len(good) else None)
    dates = sorted(per_date)

    ch_rows = []
    for i in range(1, len(dates)):
        d0, d1 = dates[i - 1], dates[i]
        f0, f1 = per_date[d0], per_date[d1]
        reason = ""
        if f0 is None and f1 is None:
            reason = "neither frame registered"
        elif f0 is None:
            reason = f"the {d0} frame did not register"
        elif f1 is None:
            reason = f"the {d1} frame did not register"
        if reason:
            for name in gmasks:
                ch_rows.append({"region": name, "from_date": d0, "to_date": d1,
                                "from_frame": f0, "to_frame": f1,
                                "change_fraction": None,
                                "withheld_reason": reason})
            continue
        g0, v0 = _sample_to_grid(cache[f0][0], transforms[f0], EE, NN)
        g1, v1 = _sample_to_grid(cache[f1][0], transforms[f1], EE, NN)
        both = v0 & v1 & np.isfinite(g0) & np.isfinite(g1)
        if both.sum() < CANOPY_MIN_REGION_PX:
            for name in gmasks:
                ch_rows.append({"region": name, "from_date": d0, "to_date": d1,
                                "from_frame": f0, "to_frame": f1,
                                "change_fraction": None,
                                "withheld_reason": (f"only {int(both.sum())} grid "
                                                    f"node(s) seen by both frames")})
            continue
        z0 = (g0 - g0[both].mean()) / max(g0[both].std(), 1e-6)
        z1 = (g1 - g1[both].mean()) / max(g1[both].std(), 1e-6)
        diff = np.abs(z0 - z1)
        thr = np.percentile(diff[both], CANOPY_CHANGE_PCTL)
        changed = (diff > thr) & both
        for name, m in gmasks.items():
            mm = m & both
            n = int(mm.sum())
            ch_rows.append({
                "region": name, "from_date": d0, "to_date": d1,
                "from_frame": f0, "to_frame": f1,
                "change_fraction": (float((changed & mm).sum() / n) if n else None),
                "withheld_reason": ("" if n else
                                    "region not seen by both frames on the grid"),
            })
    pd.DataFrame(ch_rows).to_csv(OUT_41_CHANGE, index=False)
    saved(OUT_41_CHANGE.name)

    phase(4, "Figure and report numbers")
    # The report basis is ONE viewpoint, named in config as a MANIFEST label.
    # Check it against the manifest's own labels before anything is filtered on
    # it: a label that matches nothing silently empties this phase, which is
    # what 2.6.0 did for four versions.
    _vp_seen = sorted(set(str(v) for v in idx["viewpoint"].unique()))
    if CANOPY_REPORT_VIEWPOINT not in _vp_seen:
        warn(f"CANOPY_REPORT_VIEWPOINT is {CANOPY_REPORT_VIEWPOINT!r}, which no "
             f"frame carries — the manifest labels present are "
             f"{', '.join(_vp_seen)}. The report figures and numbers will be "
             f"empty. Fix the label in config.py or the manifest's viewpoint "
             f"column; do not leave them disagreeing.")
    else:
        info(f"report basis: viewpoint {CANOPY_REPORT_VIEWPOINT} "
             f"({int((idx['viewpoint'] == CANOPY_REPORT_VIEWPOINT).sum())} "
             f"region-frame rows, of {len(_vp_seen)} viewpoints present)")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(9, 5))
    marks = {"full_leaf": "o", "emerging": "s", "leaf_off": "^",
             "senescing": "v", "unclassified": "x"}
    for name in regions:
        sub = idx[(idx["region"] == name) & idx["index"].notna()
                  & (idx["viewpoint"] == CANOPY_REPORT_VIEWPOINT)]
        if not len(sub):
            continue
        line, = ax.plot(pd.to_datetime(sub["imagery_date"]), sub["index"],
                        lw=1.0, label=name)
        for st, mk in marks.items():
            s2 = sub[sub["leaf_state"] == st]
            if len(s2):
                ax.plot(pd.to_datetime(s2["imagery_date"]), s2["index"], mk,
                        color=line.get_color(), ms=6, ls="none")
    ax.set_ylabel("texture index  (0 = open ground, 1 = mature conifer)")
    ax.set_xlabel("imagery date")
    ax.set_title(f"Canopy texture index — viewpoint {CANOPY_REPORT_VIEWPOINT} "
                 f"(the index is not comparable between viewpoints)")
    ax.axhline(0, lw=0.6, color="0.6")
    ax.axhline(1, lw=0.6, color="0.6", ls=":")
    ax.legend(fontsize=8, title="marker = leaf state (o full, s emerging, ^ off)",
              title_fontsize=7)
    render_figure(fig, OUT_41_SERIES_FIG)
    saved(OUT_41_SERIES_FIG.name)

    # ---- 41_05: report canopy-trajectory figure (W96 / D-141) -----------------
    # ratio_to_conifer, aerial only. Straight-line fits each side of the Dec-2017
    # clearfell for the felling regions; the post-fell fit is SOLID over the
    # frames before the 2020->2026 imagery gap and DOTTED including the isolated
    # 2026 frame, so the short-frame trend is shown without leaning on 2026.
    _cf_yr = pd.Timestamp(CLEARFELL_DATE_ISO).year + (pd.Timestamp(CLEARFELL_DATE_ISO).month - 1) / 12.0
    traj = idx[(idx["viewpoint"] == CANOPY_REPORT_VIEWPOINT)
               & idx["ratio_to_conifer"].notna()].copy()
    _d = pd.to_datetime(traj["imagery_date"])
    traj["yr"] = _d.dt.year + (_d.dt.month - 1) / 12.0
    fig2, ax2 = plt.subplots(figsize=(9.2, 7.2))
    series = [
        ("clearfell",         "2017 clearfell (kept clear, grazed)", "#b2182b", "o"),
        ("forest_control",    "untouched forest control (4 patches)", "#1a9850", "o"),
        ("broadleaf_restock", "broadleaf restock",                   "#8c6bb1", "v"),
        ("warren_control",    "vegetated warren (open dune)",         "#d8b365", "*"),
        ("felling_1998_1",    f"{REPLANT_2002_YEAR} replant block 1",                "#2166ac", "s"),
        ("felling_1998_2",    f"{REPLANT_2002_YEAR} replant block 2",                "#4393c3", "^"),
        ("felling_1998_3",    f"{REPLANT_2002_YEAR} replant block 3",                "#92c5de", "D"),
    ]
    for reg, lab, col, mk in series:
        s2 = traj[traj["region"] == reg].sort_values("yr")
        if not len(s2):
            continue
        xs = s2["yr"].to_numpy(); ys = s2["ratio_to_conifer"].to_numpy()
        ax2.plot(xs, ys, mk, color=col, ms=4, alpha=0.30, lw=0, label=lab)
        pre = xs < _cf_yr
        if pre.sum() >= 2:
            b = np.polyfit(xs[pre], ys[pre], 1)
            ax2.plot([xs[pre].min(), xs[pre].max()],
                     np.polyval(b, [xs[pre].min(), xs[pre].max()]), "-", color=col, lw=2.0)
        xp = xs[xs >= _cf_yr]; yp = ys[xs >= _cf_yr]
        o = np.argsort(xp); xp, yp = xp[o], yp[o]
        if len(xp) >= 3:
            b = np.polyfit(xp[:-1], yp[:-1], 1)
            ax2.plot([xp[0], xp[-2]], np.polyval(b, [xp[0], xp[-2]]), "-", color=col, lw=2.0)
        if len(xp) >= 2:
            b = np.polyfit(xp, yp, 1)
            ax2.plot([xp[0], xp[-1]], np.polyval(b, [xp[0], xp[-1]]), ":", color=col, lw=1.7)
    ref = traj[traj["region"] == "forest_in_view"]
    if len(ref):
        ax2.plot([ref["yr"].min(), ref["yr"].max()], [1, 1], "--", color="#555", lw=1.4,
                 label="unfelled conifer reference")
    ax2.axvline(_cf_yr, color="k", lw=1, ls=":")
    ax2.text(_cf_yr + 0.15, 1.66, "Dec 2017\nclearfell", fontsize=8, va="top")
    ax2.axhline(1.0, color="#bbb", lw=0.7, ls=":")
    ax2.set_ylabel("canopy-texture index (ratio to mature conifer)")
    ax2.set_xlabel("year"); ax2.set_ylim(-0.5, 1.75)
    ax2.set_title("Canopy trajectories — aerial (contaminated 2020 frames withheld; "
                  "solid = fit to pre-2026 frames, dotted = incl. 2026 frame)")
    from matplotlib.lines import Line2D
    _h, _l = ax2.get_legend_handles_labels()
    _h += [Line2D([0], [0], color="#555", ls="-", lw=2),
           Line2D([0], [0], color="#555", ls=":", lw=1.7)]
    _l += ["fit to pre-2026 frames", "fit incl. 2026"]
    ax2.legend(_h, _l, fontsize=7.5, loc="upper center", bbox_to_anchor=(0.5, -0.10),
               ncol=3, framealpha=0.92)
    render_figure(fig2, OUT_41_TRAJECTORY_FIG)
    saved(OUT_41_TRAJECTORY_FIG.name)

    # Report numbers on a FULL-LEAF basis only. A deciduous region's index is
    # not comparable across leaf states — the emerging class scatters five times
    # as much — so a summary that mixes them is not a summary of anything.
    rn = []
    # ONE viewpoint only — CANOPY_REPORT_VIEWPOINT. The index is not comparable
    # between viewpoints (see _viewpoint), and every earlier finding rests on the
    # aerial series because it is the only one that both registers and passes the
    # GSD gate.
    full = idx[(idx["leaf_state"] == "full_leaf") & idx["index"].notna()
               & (idx["viewpoint"] == CANOPY_REPORT_VIEWPOINT)]
    bl = full[full["region"] == "broadleaf_restock"]
    if len(bl):
        rr = bl["ratio_to_conifer"].dropna()
        rn.append({"Parameter": "canopy_ratio_restock_conifer_full_leaf_median",
                   "Well": "", "Era": f"{bl['imagery_date'].min()}–{bl['imagery_date'].max()}",
                   "Value": float(rr.median()) if len(rr) else float("nan"),
                   "Unit": "ratio",
                   "Note": ("restock texture index divided by the conifer control "
                            "in the SAME frame, full-leaf frames only. Above 1 "
                            "because the index sees canopy and understorey "
                            "together and a young open block has structure at two "
                            "levels; it is not a canopy fraction. AERIAL "
                            "viewpoint only — the index is not comparable "
                            "between viewpoints")})
        rn.append({"Parameter": "canopy_ratio_restock_conifer_full_leaf_sd",
                   "Well": "", "Era": f"{bl['imagery_date'].min()}–{bl['imagery_date'].max()}",
                   "Value": float(rr.std()) if len(rr) > 1 else float("nan"),
                   "Unit": "ratio",
                   "Note": ("spread of the full-leaf class; the emerging class "
                            "scatters several times as much, which is why the "
                            "basis is full leaf only")})
        rn.append({"Parameter": "canopy_ratio_restock_conifer_full_leaf_cv_pct",
                   "Well": "", "Era": f"{bl['imagery_date'].min()}–{bl['imagery_date'].max()}",
                   "Value": (float(rr.std() / rr.median() * 100.0)
                             if len(rr) > 1 and rr.median() else float("nan")),
                   "Unit": "%",
                   "Note": ("coefficient of variation of the full-leaf class "
                            "(sd / median x 100), from the same rr the median "
                            "and sd rows above are drawn from")})
        rn.append({"Parameter": "canopy_full_leaf_frames_n", "Well": "",
                   "Era": f"{bl['imagery_date'].min()}–{bl['imagery_date'].max()}",
                   "Value": float(len(bl)), "Unit": "frames",
                   "Note": "frames on the comparison basis; the rest are withheld "
                           "from the summary, not from the table"})
    cf = full[full["region"] == "clearfell"]
    if len(cf):
        rn.append({"Parameter": "canopy_index_clearfell_full_leaf_median",
                   "Well": "", "Era": f"{cf['imagery_date'].min()}–{cf['imagery_date'].max()}",
                   "Value": float(cf["index"].median()), "Unit": "index",
                   "Note": ("the clearfell area is deliberately kept clear of "
                            "trees (Martin, 2026-08-31), so a low value is a "
                            "management outcome and not failed regeneration")})
    # T-96: the forest_control level across the early post-clearfell era
    # (report9 §4.6.8). Evergreen conifer, so not restricted to full leaf; one
    # viewpoint, as above; withheld frames are already NaN and drop out.
    _dt = pd.to_datetime(idx["imagery_date"])
    fc = idx[(idx["region"] == "forest_control") & idx["ratio_to_conifer"].notna()
             & (idx["viewpoint"] == CANOPY_REPORT_VIEWPOINT)
             & (_dt >= pd.Timestamp(CLEARFELL_DATE_ISO))
             & (_dt < pd.Timestamp(CLEARFELL_ERA_SPLIT))]
    if len(fc):
        rn.append({"Parameter": "canopy_ratio_forest_control_early_post_clearfell_mean",
                   "Well": "", "Era": f"{fc['imagery_date'].min()}–{fc['imagery_date'].max()}",
                   "Value": float(fc["ratio_to_conifer"].mean()), "Unit": "ratio",
                   "Note": (f"mean untouched-forest control ratio_to_conifer over the "
                            f"{len(fc)} {CANOPY_REPORT_VIEWPOINT} frames from "
                            f"CLEARFELL_DATE_ISO to CLEARFELL_ERA_SPLIT (the early "
                            f"post-clearfell era, D-141), every leaf state: the "
                            f"control is evergreen conifer")})
    # T-96: the clearfell compartment's area, from the clearfell.kml polygon
    # already loaded as the "clearfell" region (EPSG:27700, so m2).
    if "clearfell" in regions:
        _cf_ha = float(regions["clearfell"][0].area) / 10000.0
        rn.append({"Parameter": "clearfell_polygon_area_ha", "Well": "", "Era": "",
                   "Value": _cf_ha, "Unit": "ha",
                   "Note": "planar area of the clearfell.kml polygon in OSGB (EPSG:27700)"})
        # T-96 batch 2: the same area as a share of the managed plantation.
        rn.append({"Parameter": "clearfell_share_of_plantation_pct", "Well": "", "Era": "",
                   "Value": 100.0 * _cf_ha / PLANTATION_AREA_HA, "Unit": "%",
                   "Note": (f"100 x clearfell_polygon_area_ha / PLANTATION_AREA_HA "
                            f"({PLANTATION_AREA_HA:g} ha, Stratford et al. 2007)")})
    # 2.16.0 (D-263): the canopy at each forest well, and whether it explains β₂ beyond elevation.
    phase(5, "Canopy at the forest wells")
    rn += _canopy_at_wells(paths, cache, ref_stats, _rasterise, regions)

    # An empty summary is REFUSED, not written. A step that could not produce
    # its numbers must leave the committed file alone rather than replace it with
    # nothing — `pd.DataFrame([]).to_csv()` writes a file with no header at all,
    # which is how the 2.6.0 regression reached the repository.
    if rn:
        pd.DataFrame(rn).to_csv(OUT_41_REPORT_NUMBERS, index=False)
        saved(OUT_41_REPORT_NUMBERS.name)
    else:
        warn(f"no report numbers on the {CANOPY_REPORT_VIEWPOINT} full-leaf "
             f"basis; {OUT_41_REPORT_NUMBERS.name} is LEFT AS COMMITTED rather "
             f"than overwritten with an empty file. This is a fault, not a "
             f"finding: check the viewpoint label and the leaf-state classes.")

    withheld = int(idx["withheld_reason"].astype(bool).sum())
    step(f"{len(idx)} region-frame values, {withheld} withheld")
    by = (idx[idx["index"].notna()].groupby(["viewpoint", "leaf_state"])["region"]
          .count().to_dict())
    info(f"usable values by (viewpoint, leaf state): {by}")
    info("the index is comparable WITHIN a viewpoint and within a leaf state, "
         "and between neither: the same region on the same day reads 1.045 from "
         "the aerial frame and -0.113 from the site frame")
    info("the index is a texture position, not a canopy fraction, and it is NOT "
         "bounded above by 1: it sees canopy and understorey together, so a "
         "young open broadleaf block can exceed a closed conifer stand")
    info("no growth number is emitted — before 2012 there is no full-leaf frame, "
         "so growth and phenology are not separable on this record")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
