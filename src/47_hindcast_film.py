#!/usr/bin/env python3
"""
47_hindcast_film.py — the century hindcast film: a free-running SSM from 1930,
calibrated to the well period, through the wet-area model (T-39, D-178)
==========================================================================

WHAT THIS IS

  Today's reserve under the weather of every month since December 1930. One
  state-space rule, the open-dune warren's (03_22; 1.10.0), is run forward from a seed,
  one month at a time, over the whole RAF Valley record; the modelled water table is quantile-mapped
  onto the observed one over the years the dipwells exist; the calibrated level
  goes through D-178's two area curves; and each 10 m cell is lit at the level
  Sentinel-2 was seen to light it. It is a what-if, not a history: the ground,
  the forest and the model are today's.

  Display tier, ON DEMAND ONLY (`run_analysis.py --hindcast-film`). It renders
  over a thousand frames and needs the ffmpeg binary, so it is deliberately not
  part of `--full` or `--with-supplementary`.

WHY A FREE RUN CAN BE CALIBRATED AT ALL

  Martin, 2026-09-17: "surely the better way is to calibrate the runs through the
  SSM runs through the well record period and extend backwards?" The recurrence
  cannot be run backwards — it amplifies error by 1/(1-b3) a month — but a free
  run CAN be calibrated where wells exist and the calibration carried through the
  whole run. Empirical quantile mapping does that: ranks are kept, the mean bias
  goes, and the tails continue on the outer decile's slope.

WHAT IT IS NOT

  Not a flood map. Not a record of what happened. The cells say WHERE the classes
  have appeared at a given level, learned 2016-2026; the model says WHEN. The
  study area is the warren slack floor and nothing outside it is assessed.

INPUTS — all committed; nothing from the private store

  outputs/01_climate.csv .................. P and PET, 1930-12 on, in METRES
  outputs/03_state_space_model/03_03_cluster_mechanistic_coefficients.csv .. beta
  outputs/03_master_data.csv .............. well -> cluster
  outputs/01_wells_reference.csv .......... the reference network
  outputs/01_wells_clean.csv .............. observed monthly levels, for the seed
                                            and for the calibration target
  living/wet_area_model.json .............. the curves, the grid and the cells

  The presentation cut's slides also show report figures (read from outputs/, their
  numbers from tools/figure_map.csv), the 45_01/45_02 axes sidecars (callout
  geometry), outputs/45_wet_area/45_02_ssm_through_nir_curves.csv (the check's
  months), and data/sentinel/thumbs/ with two_class_series.csv (true-colour
  thumbnails and their scenes' levels and areas).

  The background is a greyscale Copernicus Sentinel-2 scene of 2021-04-04,
  committed beside the outputs as 47_00_background_2021-04-04.png. Sentinel-2
  data are free and open under the Copernicus licence.

USAGE
  python3 run_analysis.py --hindcast-film
  python3 src/47_hindcast_film.py --no-film      # the CSVs only, no rendering
  python3 src/47_hindcast_film.py --check-phase27 PATH   # recurrence check only
"""
from __future__ import annotations

__version__ = "1.15.2"  # 2026-12-30 (changelog 2026-12-30b): a mean bias that rounds to nothing is written 0.00, not -0.00, on the free-run figure. Was "1.15.1"  # 2026-12-20: the open-dune median takes only the cluster-level members of FILM_WARREN_CLUSTERS (in_cluster_level, D-348), the 37 wells 03_22 is fitted on; 1.15.0 took all 50 wells of those clusters. Was "1.15.0"  # 2026-12-20 (Martin: "open dune median redraw"): observed_median() adds the median of the open-dune wells the rule is fitted on (config.FILM_WARREN_CLUSTERS; columns median_level_observed_open_m, n_wells_observed_open, appended); 47_06b is drawn against it, with its own R2 and bias; report keys free_run_resid_open_* beside the unchanged network keys. The calibration, the quantile map and the film are unchanged. Was "1.14.0"  # 2026-12-20 (Martin, Gemini on Paper M v1_108): 47_06b states the mean bias in metres at two decimals, as Paper M Section 4.7 quotes it. Figure only. Was "1.13.0"  # 2026-12-16 (Martin on Paper M Figure 5: "in 2012 and 2019 there is a big deviation from the model from the observed"; wording approved in chat): report numbers free_run_resid_* (mean, each year's mean, the largest month, rho against the preceding 12 months' P - PET). Additive. Was "1.12.0"  # 2026-12-07 (coordinator; Martin: "1. Restyle 44_07; add a paper-style copy of 47_06"): plot_free_run_paper() writes 47_06b_free_run_vs_wells_paper.png (English only, white ground, 50_56 colours) for Paper M; 47_06 and the film unchanged. Was "1.11.0"  # Hollingham (2026) - 2026-11-12 (D-332, J-9 phase 2a). The one rule is now Model B on the
#   warren's MEDIAN hydrograph (Script 03 1.30.0, 03_22; Martin 2026-11-12): load_warren() reads alpha and the run passes it
#   to simulate_ssm (Model B is Model A at the datum DRAINAGE_DATUM - alpha/beta_3). Every film number moves with it.
#   Slide 1 (47_06): the legend below the axes, off the data.
# 1.10.0  # Hollingham (2026) - 2026-10-29 (T-129, D-289; spec NRG_spec_film_one_warren_model_2026-10-29;
#   Martin 2026-10-29 "Script 03", "One run", "Field, not fixed text"). The film runs ONE rule, the open-dune warren:
#   Model A fitted by Script 03 to the centroid of every member well of config.FILM_WARREN_CLUSTERS (03_22), seeded once
#   from that centroid's mean Aug-Sep minimum, instead of a run per well on its cluster's coefficients and the median
#   of the runs. The forest wells are left out of the run as the forest is left out of the maps. The calibration target
#   is unchanged (the observed median of the reference network) and so is the quantile map. The "wet decade" sentence
#   is bound to a number: wet_decade_ratio() emits it to OUT_47_REPORT_NUMBERS and says_p1 formats it ({r60});
#   m1_p2 gains one sentence saying which rule the film runs (film_text_* 1.0.2). median_level_modelled_m keeps its
#   name for its readers (45, 46, verify_wet_area_panel) though it is now one run, and n_wells_run is the centroid's
#   member-well count. quantile_map() moves to utils.hindcast_utils unchanged (shared with Script 50's E18, T-130).
# 1.9.1  # Hollingham (2026) - 2026-10-15. Text only (film_text_* 1.0.1): the "And a little more"
#   slide drops its datum paragraph (more_p4, added at 1.8.1 for D-226), and "What the film says" reads "about
#   twice" for the 1960s, not "several times" (1.8-2.4x in 47_01). Martin 2026-10-15: "keep the modeling simple,
#   and so the story is straight". Model, datum, calibration and frames unchanged.
# 1.9.0  # Hollingham (2026) - 2026-10-13 (spec NRG_spec_script47_v1_9_languages_2026-10-13;
#   Martin: "make a Polish and Welsh version of the hindcast video"). Every word the film shows is read
#   from a language table, utils/film_text_<lang>.py (en is the 1.8.1 wording, moved out unchanged;
#   cy and pl new), chosen by --lang en|cy|pl|all. One language is one full render: the presentation
#   cut, the still, the caveats file and the free-run chart take a _<lang> suffix (paths.out_47_lang);
#   English keeps its names, and the bare cut is English only. Month names come from the table, not
#   strftime (locale). Pictures, sound, timing and chapters are the same in every language; the
#   report figures on the method slides keep their English axes. FILM_OPEN_CLIP_LABEL retired into
#   the table ("open_clip_label").
# 1.8.1  # Hollingham (2026) - 2026-10-01 (D-226; Martin: "lets proceed as you outline").
#   The "And a little more" slide says why the film runs the published form at the project datum:
#   run back into the drier 1989-96 epoch (the CCW wells, which no fit sees) that form reproduced the
#   average level without a bias, where the faster-forgetting intercept form came out too wet (Script
#   50, D-225). Text only, no figure typed; the model, datum and frames are unchanged.
# 1.8.0  # Hollingham (2026) - 2026-09-29. Three seconds a year (Martin: "the film
#   should be slower 3s a year ... draw the inbetween frame"; the last-decade clip keeps its
#   span at the same speed): FILM_FRAMES_PER_MONTH frames a month, the in-between frames drawn
#   at the level interpolated linearly to the next month (paint(i, frac); a drawing
#   convenience, said so on "How to read the film"), the readout, marker, caption and sound
#   staying on the month. Index times, chapters and the still follow from the frame count.
# v1.7.0  # Hollingham (2026) - 2026-09-29. The Warren track, after Martin
#   listened for patterns ("is there a pattern or am I just imagining it" — there were: the
#   January note and the breath marking the same beat, and the pad's five voices swelling and
#   drifting on fixed 7-16 s periods): the January note is REMOVED (the breath carries the
#   year); the pad is DATA-DRIVEN — root and fifth steady, the octave following the month's
#   rainfall, the tenth its evaporation, the top voice the level (FILM_PAD_*), no periods, no
#   random phases, a fixed stereo spread; render() takes the climate frame for it. "What you
#   hear" says so. Sample H1 approved ("lets go with the no note pad").
# v1.6.1  # Hollingham (2026) - 2026-09-29. The "weather-driven groundwater model"
#   slide names what each panel of the climate figure shows — (a) rain, (b) evaporation, (c) the
#   running balance, (d) the water table — and which line of the chart is the model and which the
#   wells (Martin: "it isn't clear what each panel represents"; wording approved). The climate
#   figure is squeezed to MODEL_FIG_SQUEEZE of its width ("squash the fig to the left a little";
#   _place gains squeeze_x) so the column beside it is wider, and the chart fills that column.
#   The slide holds longer for its extra words, so the chapters after it start later.
# v1.6.0  # Hollingham (2026) - 2026-09-29. The slides restyled for a gallery
#   (Martin: "present it to an art gallery ... the text slides are a little plain ... I don't want
#   it too far out as it is a scientific product"), per the signed-off spec
#   NRG_spec_script47_v1_6_2026-09-29 — treatment B, "the museum label", chosen by eye from mock-ups:
#   - a flat sand ground (config FILM_SLIDE_BG) replaces the banded gradient; _shade() is gone;
#   - titles in DejaVu Serif Bold (FILM_TITLE_FAMILY), measured in that font for the fit;
#   - a blue bar (FILM_COL_BAR) down the left of every slide's title-and-text block;
#   - text slides wrap to a measured column (FILM_MARGIN, FILM_TEXT_MEASURE) at TEXT_SIZES;
#   - a running footer — the film's title in small capitals and the slide count n / N, N
#     being the length of the slide list — and the century's calibrated water table, as a
#     FILM_TRACE_SMOOTH_MONTHS rolling mean, drawn faintly along the foot of every slide;
#   - the title and opening slides carry the film's own true-colour Sentinel scene of the
#     warren as a feathered panel at the right (FILM_TITLE_PHOTO_*), the deck's one photograph;
#   - figure slides draw the film copies of the report figures (OUT_45_*_FILM,
#     OUT_00_CLIMATE_TIMESERIES_SHORT_FILM: the same figures saved by Scripts 45 1.6.0 and
#     00 1.15.0 with the ground as their margin colour), falling back to the report copies;
#   - the monthly frames share the ground (Martin: "F1"), so the cut into the film is seamless.
#   Every word, every hold and every chapter time is unchanged; no CSV changes.
# v1.5.0  # Hollingham (2026) - 2026-09-29. The Warren track reworked, per the spec
#   NRG_spec_script47_v1_5_2026-09-29, settled by ear over nineteen audio-only samples
#   rendered from the committed 47_01 series (Martin's rulings, in order: seasonal steps and
#   a tension-by-level tone; the tone from -1.5 m; linear loudness; the aug 7th tried; the
#   stepped clock "sounds like a police siren"; rebalanced, "the drone drowns out the other
#   notes"; "drop the 5th"; the minor seventh; the winter breath, "maj instead of 5th"; F2):
#   - the surf wash is retired. In its place the FLOOD TONE: a chorused A3-C#4-E4 triad
#     whose loudness is linear in the calibrated water table from silence at
#     FILM_FLOOD_TONE_LEVEL_LO_M to full at the record top, with G4 (the minor seventh)
#     fading in linearly above the wet-floor arrival line at a full voice's weight. It
#     inherits the surf's stereo place (FILM_WASH_PAN_WIDTH, where the water is);
#   - the WINTER BREATH keeps time: C#4, breathed in at the start of November, held to
#     April, out at the start of May, silent through summer — one soft pulse a film year;
#   - FILM_MIX_CHORD 0.16 -> 0.24; the pad, the January note and the tremolo unchanged;
#   - "What you hear" says so; scipy is no longer imported by the track.
# v1.4.0  # Hollingham (2026) - 2026-09-26. Review of the 1.3.0 presentation
#   (Martin: "Review the film and how would you improve it. Implement the changes"),
#   recorded in NRG_spec_script47_v1_4_2026-09-26:
#   - the hydrograph is legible at 720p: taller (ax2 [0.07, 0.07, 0.78, 0.18]), fonts
#     9-10 pt, x-limits the record itself; the arrival-line labels, which ran off the
#     right edge, sit in a margin beside the axes; the era labels ("model only" / "wells
#     measured") head the axes instead of crowding the 2021 band, and "beyond anything
#     measured" sits inside that band;
#   - during the opening clip the hydrograph zooms to the clip's years, era labels
#     hidden, and is restored for the film;
#   - a "What you hear" slide, just before "Please read this before watching", says what
#     each voice of the Warren track follows (only when FILM_SOUND_TRACK is "warren"), and
#     Credits name the sound as synthesised by this script;
#   - Martin, same day ("lets include your proposed changes"): "And a little more" moves
#     after the film, behind "What the film says", so the film starts sooner; the
#     one-paragraph "How it was made" slide is folded into "How to read the film";
#   - Martin, same day, colours: the readout's open-water and wet-floor values are in the
#     map's colours (the yellow darkened, FILM_COL_FLOOR_TEXT); in the caption "Blue: open
#     water.", "Yellow: wet floor." and "pale orange" are in theirs and the beyond-the-
#     record line is bold; the water-table trace is blue above the open-water line and
#     ochre above the wet-floor line; slide titles are in FILM_COL_TITLE;
#   - Martin, same day, sound: the surf's stereo place follows the east-west centre of the
#     wetted cells (FILM_WASH_PAN_WIDTH); "What you hear" says so. A rain voice was tried
#     and withdrawn at Martin's request ("replace the patter with the original wash").
# v1.3.0  # Hollingham (2026) - 2026-09-25. Per the signed-off spec
#   NRG_spec_script47_v1_3_2026-09-25 (Martin: "a short title page, and a clip from
#   2015-2026 shortly after, then the full presentation with the new sound track"):
#   - the presentation cut opens with a short title page (FILM_OPEN_TITLE_S) and the
#     monthly frames from FILM_OPEN_CLIP_START to the last month, labelled
#     FILM_OPEN_CLIP_LABEL, before the title-and-contents page; two chapter markers added;
#   - the "Warren" sound track, sound_track_warren(): the ambient pad runs throughout and
#     opens with the water table (tremolo beyond the record); one note each January whose
#     pitch and loudness follow that year's largest open water; a wash, largely pitched
#     through resonators on the chord, whose loudness follows the wetted area; and a held
#     chord voice above each line drawn on the hydrograph (wet floor, open water, 2021).
#   - FILM_SOUND_TRACK selects it ("warren") or the 1.1.0 track ("classic"), which is kept.
# v1.2.0  # Hollingham (2026) - 2026-09-25. Presentation cut, per Martin's spec
#   NRG_spec_script47_v1_2_2026-09-25 (signed off the same day):
#   - a title page with a contents list and start times, which are also written into
#     the mp4 as chapter markers;
#   - "How it was made" split into steps. Step 1 sets report Figure 4 (the climate
#     record) beside Figure 16b (the 100-month CEH6 simulation, now saved on its own by
#     Script 08 1.6.0) and explains the link. The correction to the wells gets its own
#     slide;
#   - Figures 49 and 50 have four true-colour Sentinel-2 thumbnails beneath them
#     (tools/sentinel_thumbs.py), with callouts to each picture's points on Figure 49
#     and its month (peak or trough) on Figure 50, placed through the axes sidecars
#     that Script 45 1.5.0 writes;
#   - a new slide sets the driest and wettest thumbnail beside the film's map of the
#     same month, labelled as an illustration rather than a test. Copernicus credits
#     are on the slides and in "Please read this" and "Credits";
#   - slides are shaded (FILM_SLIDE_TOP to FILM_SLIDE_FOOT), and all slide text is
#     measured and fitted rather than wrapped by a character count;
#   - on the monthly frames the readout is fixed fields at a size fitted once, so
#     nothing moves between frames, and the caption is sized once;
#   - the dry end of the tone is an octave deeper (config FILM_TONE_F_LOW_HZ), with a
#     2nd harmonic (FILM_TONE_HARMONIC_GAIN).
#   done() now names step 47 (it said 45).
#   Same day, Martin's review of the preview: slide 1's right-hand chart is this film's
#   own weather-only run against the median of the reference wells (47_06; the CEH6
#   panel and the TLM are gone, and Script 08 is left at 1.5.1); the calibration slides'
#   thumbnails are the near-infrared band the method reads, each scaled to its own floor
#   median; slide 3's Figure 51 is now stacked in the report too (Script 45); and the
#   readout's year sits at
#   a fixed place. 47_02_calibration.csv gains r2_raw (additive). The frames are
#   streamed to the encoder instead of held in memory (the century took over 6 GB).
# 1.1.0  # Hollingham (2026) - 2026-09-25. The presentation cut gains (Martin,
#   2026-09-25) the three wet-area figures of report §4.8.5 among its opening slides,
#   each introduced in the words of the "How it was made" slide it illustrates, their
#   report numbers read from tools/figure_map.csv; and a sound track: a slow ambient
#   pad under the text and figure slides, and over the monthly frames a tone whose
#   pitch follows the calibrated water table, a second voice whose loudness follows
#   the flooded area, and a tremolo on the months beyond the record. Synthesised here
#   (numpy), muxed with the imageio-ffmpeg binary. The bare cut stays silent and
#   slide-free. No CSV output changes.
# 1.0.1  # Hollingham (2026) - 2026-09-21. The int16 sentinel fallback was
#   the literal 32767; it is config.WET_AREA_CELL_NEVER (pipeline_lint --check literals).
# 1.0.0  # Hollingham (2026) - 2026-09-17. First cut: T-39, the
#   prototype tools/hindcast_calibrate.py 1.0.0 moved into the pipeline with its
#   quantile map, curves, renderer and slide text unchanged in substance. The
#   recurrence now comes from committed inputs (01_climate.csv, not
#   03_regional_averages.csv, which spans only the well years) and from the
#   shared model_utils.simulate_ssm; the cells come from living/wet_area_model.json
#   rather than the private npz; the study-area boundary is drawn and labelled.

import argparse
import base64
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
if str(REPO / "src") not in sys.path:
    sys.path.insert(0, str(REPO / "src"))

import numpy as np                                            # noqa: E402
import pandas as pd                                           # noqa: E402

from utils.paths import (                                     # noqa: E402
    INT_CLIMATE, INT_MASTER_DATA, INT_WELLS_CLEAN, INT_WELLS_REFERENCE,
    LIVING_WET_AREA_MODEL, OUT_03_WARREN, OUT_47_REPORT_NUMBERS,
    DIR_47, OUT_47_LEVEL_MONTHLY, OUT_47_CALIBRATION, OUT_47_QUANTILE_MAP,
    OUT_47_PRESENTATION, OUT_47_FILM, OUT_47_CAVEATS, OUT_47_BACKGROUND,
    out_47_still, out_47_lang, FIGURE_MAP,
    OUT_45_MODEL_FIG, OUT_45_SSM_CURVES_FIG, OUT_45_SWITCHING_LEVELS_MAP,
    OUT_45_MODEL_AXES, OUT_45_SSM_CURVES_AXES, OUT_45_SSM_CURVES,
    OUT_00_CLIMATE_TIMESERIES_SHORT, OUT_47_FREE_RUN_FIG, OUT_47_FREE_RUN_PAPER_FIG,
    OUT_45_MODEL_FIG_FILM, OUT_45_SSM_CURVES_FIG_FILM, OUT_45_SWITCHING_LEVELS_MAP_FILM,
    OUT_00_CLIMATE_TIMESERIES_SHORT_FILM,
    SENTINEL_THUMBS_DIR, SENTINEL_THUMBS_MANIFEST, SENTINEL_TWO_CLASS_SERIES,
)
from utils.config import (                                    # noqa: E402
    WET_AREA_CELL_NEVER,
    DRAINAGE_DATUM, HINDCAST_SEED_MONTHS, HINDCAST_SPIN_UP_YEARS,
    FILM_DECADE_MONTHS, FILM_WET_DECADE, FILM_WARREN_CLUSTERS,
    QMAP_MIN_WELLS, QMAP_MIN_MONTHS,
    FILM_FPS, FILM_FRAMES_PER_MONTH, FILM_WORDS_PER_MINUTE, FILM_SLIDE_LEAD_S,
    FILM_QUALITY_PRESENTATION, FILM_QUALITY_FULL, FILM_FIGURE_VIEW_S,
    FILM_AUDIO_RATE_HZ, FILM_AUDIO_FADE_S, FILM_AMBIENT_ROOT_HZ, FILM_AMBIENT_GAIN,
    FILM_TONE_F_LOW_HZ, FILM_TONE_F_HIGH_HZ, FILM_TONE_GAIN, FILM_FLOOD_VOICE_GAIN,
    FILM_TREMOLO_HZ, FILM_TREMOLO_DEPTH, FILM_AUDIO_BITRATE,
    FILM_INDEX_VIEW_S, FILM_TONE_HARMONIC_GAIN,
    FILM_SOUND_TRACK, FILM_OPEN_TITLE_S, FILM_OPEN_CLIP_START,
    FILM_PAD_RATIOS, FILM_PAD_DRIVER_PCT, FILM_PAD_REST, FILM_PAD_SPREAD,
    FILM_CHORD_SEMITONES, FILM_CHORD_RELEASE_S,
    FILM_MIX_PAD, FILM_MIX_CHORD,
    FILM_COL_FLOOR_TEXT, FILM_COL_TITLE, FILM_WASH_PAN_WIDTH,
    FILM_FLOOD_TONE_LEVEL_LO_M, FILM_FLOOD_TONE_SEMITONES, FILM_FLOOD_TONE_SEVENTH_SEMITONES,
    FILM_MIX_FLOOD_TONE, FILM_BREATH_SEMITONES, FILM_BREATH_MONTHS, FILM_BREATH_EDGE_S,
    FILM_MIX_BREATH,
    FILM_SLIDE_BG, FILM_TITLE_FAMILY, FILM_COL_BAR, FILM_MARGIN, FILM_TEXT_MEASURE,
    FILM_FOOTER_PT, FILM_TRACE_SMOOTH_MONTHS, FILM_COL_TRACE_LINE, FILM_COL_TRACE_FILL,
    FILM_TITLE_PHOTO_FRAC, FILM_TITLE_PHOTO_FEATHER,
)
from utils.model_utils import simulate_ssm                    # noqa: E402
from utils.hindcast_utils import quantile_map                 # noqa: E402  (moved there at 1.10.0, shared with Script 50 E18)
from utils.console_utils import (                             # noqa: E402
    banner, done, info, phase, progress, result, saved, step, warn,
)

WET_AREA_SCHEMA = "nw-wet-area-1"
COL_WATER, COL_FLOOR, COL_BEYOND = (0.04, 0.43, 0.56), (0.85, 0.68, 0.10), (0.95, 0.72, 0.55)
# The hydrograph's y-axis (m, 0 = ground). The tone's pitch spans the same axis, so the
# pitch and the trace the viewer is watching move together.
TRACE_LO_M, TRACE_HI_M = -1.4, 0.4

# Layout of the 1280 x 720 frame (rendering decisions, not results).
FRAME_W, FRAME_H, FRAME_DPI = 1280, 720, 100
LINE_EM, PARA_GAP = 1.42, 0.55            # line height (em) and paragraph gap (lines)
TEXT_SIZES = (13.0, 12.5, 12.0, 11.5, 11.0, 10.5, 10.0)          # figure-slide text, pt
TEXT_SIZES_WIDE = (15.0, 14.0, 13.5, 13.0, 12.5, 12.0, 11.5)   # text-only slides, pt (1.6.0: 16 pt dropped, the column is measured now)
TITLE_PT_MAX = 24.0
TITLE_PT_TEXT = 30.0                       # 1.6.0: the text slides' larger title
MODEL_FIG_SQUEEZE = 0.82                   # 1.6.1: the model slide's climate figure, horizontal compression
TITLE_PT_FILM = 32.0                       # 1.6.0: the film title on the title slides, wrapped to two lines
READOUT_X0, READOUT_X1, READOUT_Y = 0.02, 0.98, 0.945
READOUT_PT_MAX, READOUT_GAP = 30.0, "     "
INDEX_ENTRY_S = 0.6                        # seconds of the title page per contents entry
CAPTION_PT_MAX = 13.0
FRAME_EDGE, CALLOUT = "#cfc8b8", "#b03a2e"
THUMB_STRETCH_PCT, THUMB_GAMMA = (2, 98), 0.8     # one stretch for every true-colour thumbnail
THUMB_NIR_TOP = 1.6                       # NIR thumbnails show 0 .. this x the scene's floor median
CHECK_EXTREMUM_HALF_WINDOW = 3            # months either side: a peak/trough is the max/min in it
# 1.9.0: the film's words. T is the language table (utils/film_text); main() sets it from --lang,
# and every function reads T at call time, so the English default holds for imports and tests.
from utils import film_text                                   # noqa: E402
T = film_text.load(film_text.DEFAULT_LANG)


# ─────────────────────────────────────────────────────────────────────────────
# INPUTS
# ─────────────────────────────────────────────────────────────────────────────
def load_climate() -> pd.DataFrame:
    """The climate record, 1930-12 on, in its native METRES.

    `01_climate.csv`, NOT `03_regional_averages.csv`. That file is indexed on the
    cluster centroids, which exist only for months carrying a dipwell reading, so
    it spans the well years alone and silently drops unmeasured months — the T-33
    / D-171 defect that had phase 27 modelling the winter of 2022-23 with no
    December rainfall. It also carries the same quantities x1000 as P_mm/PET_mm,
    so mixing the two conventions is a factor of a thousand, in silence.
    """
    c = pd.read_csv(INT_CLIMATE, parse_dates=["Date"], float_precision="round_trip")
    c = c.sort_values("Date").reset_index(drop=True)
    c["month"] = c["Date"].dt.to_period("M").astype(str)
    c["climate_flagged"] = ~(c["P_m"].notna() & c["PET"].notna())
    n_bad = int(c["climate_flagged"].sum())
    step(f"climate {c['month'].iloc[0]} to {c['month'].iloc[-1]}, {len(c)} months, metres")
    if n_bad:
        # One month in the record — 1941-06, no rainfall. Phase 27 SKIPS such a
        # month and carries the recurrence over; run naively the NaN eats the
        # 1,017 months after it, measured 2026-09-17.
        warn(f"{n_bad} month(s) with no P or PET — the recurrence carries over them, "
             f"flagged climate_flagged: {', '.join(c.loc[c['climate_flagged'], 'month'])}")
    return c


def load_warren() -> dict:
    """The film's one rule (03_22, T-129): (b1, b2, b3) in the table's own units — m per
    mm of a climate series in mm, equivalently m per m of one in metres; the two cancel
    and the climate above is metres — with the seed and the member-well count Script 03
    wrote beside them."""
    r = pd.read_csv(OUT_03_WARREN, float_precision="round_trip").iloc[0]
    b3 = float(r["beta_3_drainage"])
    if b3 < 0:
        warn(f"warren beta_3 = {b3:.4f} is negative (expected positive under the "
             f"displacement formulation); magnitude used")
    # 1.11.0 (D-332): the rule is Model B on the warren's median hydrograph; its intercept enters the run
    out = {"betas": (float(r["beta_1_recharge"]), float(r["beta_2_atmospheric_draw"]), abs(b3)),
           "alpha": float(r["alpha"]),
           "seed_m": float(r["seed_level_m"]), "n_wells": int(r["n_wells"]),
           "clusters": str(r["clusters"])}
    step(f"one rule from {OUT_03_WARREN.name}: {out['clusters']}, {out['n_wells']} wells, "
         f"seed {out['seed_m']:+.3f} m")
    return out


def load_wells() -> pd.DataFrame:
    """The reference network with its cluster and its seed — the calibration target's
    wells (1.10.0: the run itself is the warren centroid, load_warren()).

    The seed is the well's mean August-September minimum over its own record
    (config.HINDCAST_SEED_MONTHS) — phase 27's seed, and deliberately NOT
    config.SUMMER_MINIMUM_MONTHS, which is Jun-Sep and means the reports' summer
    minimum. Seeding from the wider window would sit the century run lower than
    phase 27's and make the check against it a comparison of two constructions.
    """
    md = pd.read_csv(INT_MASTER_DATA, float_precision="round_trip")
    cl = {str(r["Name_Original"]): int(r["Cluster"]) for _, r in md.iterrows()}
    ref = pd.read_csv(INT_WELLS_REFERENCE, index_col=0, parse_dates=True,
                      float_precision="round_trip")
    obs = pd.read_csv(INT_WELLS_CLEAN, index_col=0, parse_dates=True,
                      float_precision="round_trip")
    rows = []
    for w in ref.columns:
        cid = cl.get(w)
        if cid is None or w not in obs.columns:
            continue
        s = obs[w].dropna()
        m = s[s.index.month.isin(HINDCAST_SEED_MONTHS)]
        if m.empty:
            continue
        rows.append({"well": w, "cluster": cid,
                     "seed_m": float(m.groupby(m.index.year).min().mean())})
    W = pd.DataFrame(rows)
    if W.empty:
        raise SystemExit("no reference well carries a seed — check 01_wells_clean.csv")
    step(f"{len(W)} reference well(s) seeded from their "
         f"{'/'.join(str(m) for m in HINDCAST_SEED_MONTHS)} minimum "
         f"(mean seed {W['seed_m'].mean():+.3f} m)")
    return W


def observed_median(wells: pd.DataFrame) -> pd.DataFrame:
    """The observed monthly median across the same wells, with its count — the
    calibration target, and the film's "wells measured" span."""
    obs = pd.read_csv(INT_WELLS_CLEAN, index_col=0, parse_dates=True,
                      float_precision="round_trip")[list(wells["well"])]
    g = pd.DataFrame({"median_level_observed_m": obs.median(axis=1),
                      "n_wells_observed": obs.notna().sum(axis=1)})
    # 1.15.0 (Martin 2026-12-20: "open dune median redraw"): beside the network median (the calibration target,
    # unchanged), the median of the wells the rule is fitted on - the reference wells of config.FILM_WARREN_CLUSTERS,
    # as Script 03 builds 03_22 - on their read months, for Figure 47_06b and the free_run_resid_open_* keys
    # 1.15.1: and only the cluster-level members (D-348, In_Cluster_Level), as Script 03 fits 03_22 on (37 wells):
    # 1.15.0 took every reference well of those clusters (50)
    from utils.cluster_series import in_cluster_level
    _md = pd.read_csv(INT_MASTER_DATA, float_precision="round_trip")
    _lvl = set(_md.loc[in_cluster_level(_md), "Name_Original"].astype(str))
    _open = [w for w, c in zip(wells["well"], wells["cluster"]) if int(c) in FILM_WARREN_CLUSTERS and str(w) in _lvl]
    g["median_level_observed_open_m"] = obs[_open].median(axis=1)
    g["n_wells_observed_open"] = obs[_open].notna().sum(axis=1)
    g["month"] = g.index.to_period("M").astype(str)
    return g.reset_index(drop=True)


def load_feed() -> dict:
    """living/wet_area_model.json — the curves, the grid and the cells. The
    private-store CSV and npz are never opened here; the feed is the contract."""
    if not LIVING_WET_AREA_MODEL.exists():
        raise SystemExit(f"no {LIVING_WET_AREA_MODEL}: run "
                         f"`python3 tools/sentinel_wet_floor.py --emit-feed` first")
    feed = json.loads(LIVING_WET_AREA_MODEL.read_text(encoding="utf-8"))
    if feed.get("schema") != WET_AREA_SCHEMA:
        raise SystemExit(f"{LIVING_WET_AREA_MODEL.name} is schema {feed.get('schema')!r}, "
                         f"not {WET_AREA_SCHEMA!r}")
    step(f"wet-area model {feed['source_hash']} ({feed['source']}), generated {feed['generated']}")
    return feed


def decode_cells(feed: dict):
    """(open-water level, dark-total level, floor mask), all (rows, cols), metres.

    int16 centimetres with 32767 for never/not-floor, and the floor mask packed
    with numpy.packbits — the feed's own encoding, stated in `cells.encoding` and
    `cells.floor_encoding`. NOTE the asymmetry D-178 records: `cells.wet_floor` is
    the DARK-TOTAL switching level, so it is drawn as the yellow layer with open
    water overdrawn in blue, and the wet-floor ring is the difference.
    """
    g, c = feed["grid"], feed["cells"]
    rows, cols = int(g["rows"]), int(g["cols"])
    never = int(c.get("never", WET_AREA_CELL_NEVER))   # the feed carries it; config is the fallback, not a retyping

    def lvl(key):
        a = np.frombuffer(base64.b64decode(c[key]), dtype="<i2").astype(np.float64)
        if a.size != rows * cols:
            raise SystemExit(f"cells.{key} is {a.size} values, grid says {rows * cols}")
        a[a == never] = np.inf
        return (a / 100.0).reshape(rows, cols)

    if "floor" not in c:
        raise SystemExit("the feed carries no cells.floor — regenerate it with "
                         "sentinel_wet_floor.py >= 1.10.0 (--emit-feed)")
    floor = np.unpackbits(np.frombuffer(base64.b64decode(c["floor"]), dtype=np.uint8),
                          count=rows * cols).astype(bool).reshape(rows, cols)
    step(f"cells {rows} x {cols} at {g['res']} m, {int(floor.sum())} on the floor "
         f"({float(floor.sum()) * 0.01:.1f} ha study area)")
    return lvl("open_water"), lvl("wet_floor"), floor


# ─────────────────────────────────────────────────────────────────────────────
# THE RECURRENCE
# ─────────────────────────────────────────────────────────────────────────────
def _simulate_across_holes(h0, P, E, ok, b1, b2, b3, alpha=0.0):
    """The recurrence over a climate record with holes in it.

    A hole takes NO STEP AT ALL: h(t) = h(t-1), and month t+1 continues from that
    same level. Phase 27's rule, and the distinction matters more than it looks.
    Zero-filling P and PET instead still applies the drainage term -b3*(D + h),
    which for C1 is about a quarter of a metre; masking the month afterwards hides
    that one value but leaves every later month on the stepped trajectory. Measured
    2026-09-17 on the first run of this script: whole-run RMSE against phase 27
    0.0147 m with a 0.163 m spike after 1941-06, against 0.0023 m / 0.040 m once
    the step is properly skipped. The 2005-on figure was 0.0003 m either way,
    because sixty-five years of (1 - b3) decay hide it exactly where anyone would
    look for it.

    Every real month still goes through the shared model_utils.simulate_ssm; only
    the segmentation is here.
    """
    n = len(P)
    h = np.empty(n, dtype=float)
    cur, i = float(h0), 0
    while i < n:
        if not ok[i]:
            h[i] = cur                       # skipped; the recurrence carries over
            i += 1
            continue
        j = i
        while j < n and ok[j]:
            j += 1
        seg = simulate_ssm(cur, P[i:j], E[i:j], b1, b2, b3, drainage_datum=DRAINAGE_DATUM, alpha=alpha)
        h[i:j] = seg
        cur = float(seg[-1])
        i = j
    return h


def run_recurrence(clim: pd.DataFrame, warren: dict) -> pd.DataFrame:
    """ONE run (1.10.0, T-129): the warren rule forward from the warren seed over the
    whole climate record. The column keeps the name median_level_modelled_m that its
    readers expect; it is the one run, not a median of runs.

    Seeded once and never re-seeded — phase 27's Mode C. A month with no P or PET
    is skipped and the recurrence carries over, which is phase 27's rule and is
    why `climate_flagged` exists.
    """
    P = clim["P_m"].to_numpy(float)
    E = clim["PET"].to_numpy(float)
    ok = np.isfinite(P) & np.isfinite(E)
    b1, b2, b3 = warren["betas"]
    h = _simulate_across_holes(-abs(warren["seed_m"]), P, E, ok, b1, b2, b3, alpha=warren["alpha"])
    out = pd.DataFrame({
        "month": clim["month"],
        "median_level_modelled_m": h,
        "n_wells_run": int(warren["n_wells"]),
        "climate_flagged": clim["climate_flagged"].to_numpy(),
    })
    # Two YEARS from the first month, not two calendar years: the record starts in
    # December, so the calendar reading gave 13 months where the guide slide says
    # "the first two years are the model settling from its starting guess".
    out["spin_up"] = np.arange(len(out)) < 12 * HINDCAST_SPIN_UP_YEARS
    step(f"one recurrence over {len(out)} months ({warren['clusters']} median-hydrograph rule, Model B); "
         f"first {int(out['spin_up'].sum())} months flagged spin_up")
    return out


def wet_decade_ratio(level: pd.DataFrame) -> float:
    """The number behind the film's "wet decade" sentence (T-129). Winter open water
    (config.FILM_DECADE_MONTHS, spin-up excluded), averaged per decade; the
    config.FILM_WET_DECADE mean over the median of the other decades' means."""
    m = pd.PeriodIndex(level["month"], freq="M")
    sel = np.isin(m.month, FILM_DECADE_MONTHS) & ~level["spin_up"].to_numpy(bool)
    dec = pd.Series(level.loc[sel, "open_water_ha"].to_numpy(float),
                    index=(m[sel].year // 10) * 10)
    means = dec.groupby(level=0).mean()
    if FILM_WET_DECADE not in means.index or len(means) < 2:
        raise SystemExit(f"no {FILM_WET_DECADE}s winter months to set against the other decades")
    return float(means[FILM_WET_DECADE] / means.drop(FILM_WET_DECADE).median())


def write_report_numbers(ratio: float, level: pd.DataFrame = None, clim: pd.DataFrame = None) -> None:
    from utils.report_numbers_utils import ReportNumbers  # noqa: PLC0415
    rpt = ReportNumbers()
    # 1.13.0 (Martin 2026-12-16, on Paper M Figure 5: "in 2012 and 2019 there is a big deviation from the model from
    # the observed, and yet the vegetation hasn't changed that much"; the wording approved in chat): the free run's
    # departure from the network median in the months Figure 5 draws (n_wells_observed >= QMAP_MIN_WELLS), before
    # the quantile map - its mean, each calendar year's mean, the largest month, and Spearman's rho against the
    # preceding twelve months' rainfall less PET (no p: the months are autocorrelated).
    # 1.15.0 (Martin 2026-12-20: "open dune median redraw"): the same keys against the median of the wells the rule
    # was fitted on (config.FILM_WARREN_CLUSTERS, their read months), with suffix _open; the network keys unchanged
    if level is not None:
        for _sfx, _obs, _n, _whose in (("", "median_level_observed_m", "n_wells_observed", "the reference wells"),
                                       ("_open", "median_level_observed_open_m", "n_wells_observed_open",
                                        "the open-dune wells the rule is fitted on")):
            if _obs not in level.columns:
                continue
            ok = level[_obs].notna() & (level[_n] >= QMAP_MIN_WELLS)
            d = level.loc[ok, ["month", "median_level_modelled_m", _obs]].copy()
            d["r"] = d["median_level_modelled_m"] - d[_obs]
            d["y"] = d["month"].str[:4].astype(int)
            _what = (f"free run of the open-dune rule from 1930 less the median of " + _whose + ", months with "
                     f"{QMAP_MIN_WELLS}+ wells, before the quantile map (Figure 47_06b)")
            rpt.add(f"free_run_resid{_sfx}_mean_m", float(d["r"].mean()), unit="m", note=f"mean of the {_what}")
            rpt.add(f"free_run_resid{_sfx}_first_year", str(int(d["y"].min())), unit="year", note=f"first year of the {_what}")
            rpt.add(f"free_run_resid{_sfx}_last_year", str(int(d["y"].max())), unit="year", note=f"last year of the {_what}")
            for y, v in d.groupby("y")["r"].mean().items():
                rpt.add(f"free_run_resid{_sfx}_mean_m_{y}", float(v), unit="m", note=f"{y} mean of the {_what}")
            # the two calendar years with the largest mean departure, in date order (peak_a the earlier), so prose can
            # name them as fields rather than as typed years
            _yr = d.groupby("y")["r"].mean()
            for tag, (y, v) in zip(("a", "b"), sorted(_yr.nlargest(2).items())):
                rpt.add(f"free_run_resid{_sfx}_peak_{tag}_year", str(int(y)), unit="year",
                        note=f"{'earlier' if tag == 'a' else 'later'} of the two years with the largest mean {_what}")
                rpt.add(f"free_run_resid{_sfx}_peak_{tag}_mean_m", float(v), unit="m",
                        note=f"mean in free_run_resid{_sfx}_peak_{tag}_year of the {_what}")
            top =d.loc[d["r"].idxmax()]
            rpt.add(f"free_run_resid{_sfx}_max_m", float(top["r"]), unit="m", note=f"largest month of the {_what}")
            rpt.add(f"free_run_resid{_sfx}_max_month", str(top["month"]), unit="month", note=f"month of free_run_resid{_sfx}_max_m")
            if clim is not None:
                from scipy.stats import spearmanr  # noqa: PLC0415
                c = clim.set_index("month")
                wb12 = ((c["P_m"] - c["PET"]) * 1000).rolling(12).sum()
                j = d.set_index("month").join(wb12.rename("wb12"), how="inner").dropna(subset=["wb12"])
                rho = spearmanr(j["r"], j["wb12"]).statistic if len(j) > 2 else np.nan
                rpt.add(f"free_run_resid{_sfx}_rho_wb12", float(rho), unit="",
                        note=f"Spearman rho of the {_what} against the preceding 12 months' P less PET (mm); "
                             f"n = {len(j)}; no p quoted, the months are autocorrelated")
    mths = "/".join(str(k) for k in FILM_DECADE_MONTHS)
    rpt.add("film_wet_decade_ratio", ratio, unit="x",
            note=f"mean winter (months {mths}) open water of the {FILM_WET_DECADE}s over the median "
                 f"of the other decades' means, spin-up excluded (47_01, T-129)")
    n = rpt.save(OUT_47_REPORT_NUMBERS)
    saved(f"{OUT_47_REPORT_NUMBERS.name} ({n} report numbers)")


def check_against_phase27(level: pd.DataFrame, path: Path) -> None:
    """The spec's pre-build control: this construction against phase 27's own
    from1930 Mode C run. Reported, never used to adjust anything."""
    if not path.exists():
        warn(f"no {path}; the phase 27 control is not run")
        return
    hc = pd.read_csv(path)
    g = hc[hc["mode"] == "C"].set_index("month")["median_level_modelled_m"]
    j = level.set_index("month")[["median_level_modelled_m"]].join(
        g.rename("phase27"), how="inner").dropna()
    if j.empty:
        warn("no overlapping month with the phase 27 run")
        return
    d = j["median_level_modelled_m"] - j["phase27"]
    late = j[j.index >= "2005-01"]
    dl = late["median_level_modelled_m"] - late["phase27"]
    result("phase 27 control",
           f"whole run n {len(j)} RMSE {np.sqrt((d ** 2).mean()):.4f} m "
           f"(max |d| {d.abs().max():.4f}); 2005 on n {len(late)} "
           f"RMSE {np.sqrt((dl ** 2).mean()):.4f} m")


# ─────────────────────────────────────────────────────────────────────────────
# THE CALIBRATION
# ─────────────────────────────────────────────────────────────────────────────
def calibrate(level: pd.DataFrame) -> tuple:
    """Fit the map on the months with wells, apply it to every month."""
    ok = (level["median_level_observed_m"].notna()
          & (level["n_wells_observed"] >= QMAP_MIN_WELLS))
    if int(ok.sum()) < QMAP_MIN_MONTHS:
        warn(f"{int(ok.sum())} month(s) with >= {QMAP_MIN_WELLS} wells — fewer than "
             f"{QMAP_MIN_MONTHS}; the run is left RAW and said so in 47_02")
        return level["median_level_modelled_m"].to_numpy(float), None, None
    qm, m, o = quantile_map(level.loc[ok, "median_level_modelled_m"],
                            level.loc[ok, "median_level_observed_m"])
    cal = qm(level["median_level_modelled_m"].to_numpy(float))
    d0 = (level.loc[ok, "median_level_modelled_m"] - level.loc[ok, "median_level_observed_m"])
    d1 = (pd.Series(cal, index=level.index)[ok] - level.loc[ok, "median_level_observed_m"])
    wet = level.loc[ok, "median_level_observed_m"] > -0.3
    stats = {
        "n_months": int(ok.sum()),
        "bias_raw": d0.mean(), "bias_mapped": d1.mean(),
        "rmse_raw": float(np.sqrt((d0 ** 2).mean())), "rmse_mapped": float(np.sqrt((d1 ** 2).mean())),
        "r2_raw": float(np.corrcoef(level.loc[ok, "median_level_modelled_m"],
                                    level.loc[ok, "median_level_observed_m"])[0, 1] ** 2),
        "wet_end_bias_raw": d0[wet].mean(), "wet_end_bias_mapped": d1[wet].mean(),
        "level_max_raw": float(level["median_level_modelled_m"].max()),
        "level_max_mapped": float(cal.max()),
    }
    step(f"calibrated over {stats['n_months']} months: bias {stats['bias_raw']:+.3f} -> "
         f"{stats['bias_mapped']:+.3f} m; RMSE {stats['rmse_raw']:.3f} -> {stats['rmse_mapped']:.3f}; "
         f"wet-end bias {stats['wet_end_bias_raw']:+.3f} -> {stats['wet_end_bias_mapped']:+.3f}; "
         f"level max {stats['level_max_raw']:+.2f} -> {stats['level_max_mapped']:+.2f}")
    return cal, stats, pd.DataFrame({"model_quantile_m": m, "well_quantile_m": o})


def areas(level: pd.DataFrame, feed: dict, floor_ha: float) -> pd.DataFrame:
    """D-178's two curves on the calibrated level, and on the raw level beside it.

    Capped at the floor's own area: the curves are an exponential fit and have no
    knowledge of how much slack floor exists, so far above the fitted range they
    would otherwise exceed the ground they describe.
    """
    cur = feed["curves"]
    for cls in ("open_water", "wet_floor"):
        a, b = float(cur[cls]["a"]), float(cur[cls]["b"])
        for src, tag in (("median_level_calibrated_m", ""), ("median_level_modelled_m", "_raw_level")):
            level[f"{cls}_ha{tag}"] = np.minimum(a * np.exp(b * level[src].to_numpy(float)), floor_ha)
    level["wet_floor_ha"] = np.minimum(level["wet_floor_ha"], floor_ha - level["open_water_ha"])
    level["wet_floor_ha_raw_level"] = np.minimum(level["wet_floor_ha_raw_level"],
                                                 floor_ha - level["open_water_ha_raw_level"])
    return level


# ─────────────────────────────────────────────────────────────────────────────
# THE WORDS
# ─────────────────────────────────────────────────────────────────────────────
def report_figure(source: Path) -> tuple:
    """(figure number, section) of a report figure, read from tools/figure_map.csv by
    its source image — never typed, since the report renumbers. (None, None) when the
    map is absent or does not carry the image."""
    import csv                                                # noqa: PLC0415
    if not FIGURE_MAP.exists():
        warn(f"{FIGURE_MAP.name} not found; figure slides carry no report number")
        return None, None
    with open(FIGURE_MAP, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if Path(r.get("source", "")).name == source.name:
                return r.get("number"), r.get("section")
    warn(f"{source.name} is not in {FIGURE_MAP.name}; its slide carries no report number")
    return None, None


def _foot(*sources) -> str:
    """'Report Figure 49, section 4.8.5', or 'Report Figures 4 (section 4.1.1) and 16b
    (section 4.4)' — each source a Path or (Path, panel suffix)."""
    parts = []
    for s in sources:
        src, panel = (s if isinstance(s, tuple) else (s, ""))
        num, sec = report_figure(src)
        if num:
            parts.append((f"{num}{panel}", sec))
    if not parts:
        return T["foot_none"]
    if len(parts) == 1:
        num, sec = parts[0]
        return T.f("foot_one", num=num) + (T.f("foot_one_section", sec=sec) if sec else "")
    return T["foot_many"] + T["foot_and"].join(
        f"{num}" + (T.f("foot_many_section", sec=sec) if sec else "") for num, sec in parts)


def load_thumbs(floor: np.ndarray | None = None) -> list:
    """The thumbnails (tools/sentinel_thumbs.py), driest to wettest, each with its
    scene's level and class areas from the committed scene series.

    True colour ("rgb", the comparison slide): one stretch for all of them, the 2nd to
    98th percentile of every pixel, so a darker picture is a wetter warren.
    Near-infrared ("nir", the calibration slides): each scene divided by its own median
    over the slack floor and shown on 0 .. THUMB_NIR_TOP x that median — the way the
    method reads it (open water is B8 <= NIR_BLACK_RATIO x the floor median), so the
    same grey means the same class in every picture. The stored PNGs are unstretched;
    both stretches are rendering decisions."""
    import hashlib                                            # noqa: PLC0415
    from PIL import Image                                     # noqa: PLC0415
    if not SENTINEL_THUMBS_MANIFEST.exists():
        warn(f"no {SENTINEL_THUMBS_MANIFEST.name}: the calibration slides carry no satellite "
             f"thumbnails (tools/sentinel_thumbs.py writes them)")
        return []
    M = pd.read_csv(SENTINEL_THUMBS_MANIFEST, comment="#")
    S = pd.read_csv(SENTINEL_TWO_CLASS_SERIES, float_precision="round_trip")
    M = M.merge(S[["date", "open_water_ha", "wet_floor_ha"]], on="date", how="left")
    out, arrs = [], []
    for r in M.itertuples(index=False):
        files = [(SENTINEL_THUMBS_DIR / r.file, r.sha256)]
        if "nir_file" in M.columns:
            files.append((SENTINEL_THUMBS_DIR / r.nir_file, r.nir_sha256))
        bad = [p.name for p, h in files
               if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest() != h]
        if bad:
            warn(f"{', '.join(bad)} missing or not matching the manifest hash; scene left out")
            continue
        arrs.append(np.asarray(Image.open(files[0][0]).convert("RGB")).astype(float))
        d = dict(date=pd.Timestamp(r.date), month=str(r.date)[:7], h=float(r.h_scene),
                 ow=float(r.open_water_ha), wf=float(r.wet_floor_ha))
        if len(files) > 1:
            b8 = np.asarray(Image.open(files[1][0])).astype(float)
            ref = b8[floor] if floor is not None and floor.shape == b8.shape else b8[b8 > 0]
            g = np.clip(b8 / max(float(np.median(ref)), 1e-9) / THUMB_NIR_TOP, 0, 1)
            d["nir"] = np.repeat(g[..., None], 3, axis=-1)
        out.append(d)
    if not out:
        return []
    lo, hi = np.percentile(np.stack(arrs), THUMB_STRETCH_PCT)
    for d, a in zip(out, arrs):
        d["rgb"] = np.clip((a - lo) / max(hi - lo, 1e-9), 0, 1) ** THUMB_GAMMA
        d.setdefault("nir", d["rgb"])
    step(f"{len(out)} satellite thumbnail(s): " + ", ".join(d["month"] for d in out))
    return out


def plot_free_run(level: pd.DataFrame, stats: dict | None) -> None:
    """Slide 1's chart (Martin, 2026-09-25: "the average water level of the warren,
    rather than CEH6, and the TLM dropped"): the median of the reference dipwells
    against the model's own water table over the well years, the model having run on
    the weather alone since 1930 with nothing to correct it. Before the quantile map,
    so the bias the next slide removes is visible."""
    import matplotlib                                         # noqa: PLC0415
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt                           # noqa: PLC0415
    ok = (level["median_level_observed_m"].notna()
          & (level["n_wells_observed"] >= QMAP_MIN_WELLS)).to_numpy()
    if not ok.any():
        warn("no well months to set the free run against; slide 1 chart not drawn")
        return
    t = pd.PeriodIndex(level["month"], freq="M").to_timestamp()
    span = (t >= t[ok].min()) & (t <= t[ok].max())
    fig, ax = plt.subplots(figsize=(10, 4.9))   # 1.11.0: taller, the legend sits below the axes
    ax.plot(t[span], level.loc[span, "median_level_modelled_m"], color=COL_WATER, lw=1.6,
            label=T["fr_label_model"]
            + (T.f("fr_label_model_stats", r2=stats["r2_raw"],
                   bias=_minus(f"{stats['bias_raw'] * 100:+.0f}"))
               if stats else ""))
    obs = level["median_level_observed_m"].where(ok)
    ax.plot(t[span], obs[span], color="black", lw=1.6,
            label=T.f("fr_label_wells", n=QMAP_MIN_WELLS))
    ax.axhline(0, color="grey", lw=0.6, ls=":")
    ax.set_ylabel(T["fr_ylabel"])
    ax.set_title(T["fr_title"], fontsize=12,
                 weight="bold", loc="left")
    ax.grid(alpha=0.3)
    # 1.11.0 (J-9): the legend below the axes, off the data (it hid the 2011-12 trough)
    ax.legend(fontsize=9, loc="upper left", bbox_to_anchor=(0.0, -0.07), frameon=False, ncol=1)
    fig.tight_layout()
    DIR_47.mkdir(parents=True, exist_ok=True)
    target = out_47_lang(OUT_47_FREE_RUN_FIG, T.lang)
    fig.savefig(target, dpi=160, facecolor=FILM_SLIDE_BG)   # 1.6.0: the slide's ground
    plt.close(fig)
    saved(target.name)


def plot_free_run_paper(level: pd.DataFrame, stats: dict | None) -> None:
    """2026-12-07 (Martin: "1. Restyle 44_07; add a paper-style copy of 47_06"): 47_06 for Paper M.

    The same two series as slide 1 -- the open-dune rule's weather-only run from 1930 against the median of
    the reference wells, BEFORE the quantile map -- on a white ground, 7.2 in wide, in the colours of Script
    50b's 50_56 (wells black, model green) and with the paper's wording. English only: the film's three
    languages keep 47_06. The rule's coefficients are fitted on the wells it is drawn against, so this shows
    the fit, not out-of-sample skill; the caption in the document says so.
    """
    import matplotlib                                         # noqa: PLC0415
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt                           # noqa: PLC0415
    from utils.render_utils import apply_house_style, render_figure   # noqa: PLC0415
    # 1.15.0 (Martin 2026-12-20: "open dune median redraw"): drawn against the median of the open-dune wells the rule
    # is fitted on, not the whole network (the calibration target), so the figure compares like with like
    _oc, _nc = (("median_level_observed_open_m", "n_wells_observed_open") if "median_level_observed_open_m" in level
                else ("median_level_observed_m", "n_wells_observed"))
    ok = (level[_oc].notna() & (level[_nc] >= QMAP_MIN_WELLS)).to_numpy()
    if not ok.any():
        return
    apply_house_style()
    t = pd.PeriodIndex(level["month"], freq="M").to_timestamp()
    span = (t >= t[ok].min()) & (t <= t[ok].max())
    fig, ax = plt.subplots(figsize=(7.2, 3.3))
    obs = level[_oc].where(ok)
    _nw = int(level[_nc].max())
    ax.plot(t[span], obs[span], color="black", lw=1.4, zorder=3,
            label=(f"observed: median of the {_nw} open-dune wells the rule is fitted on (months with {QMAP_MIN_WELLS}+ read)"
                   if _oc.endswith("_open_m") else
                   f"observed: median of the reference wells (months with {QMAP_MIN_WELLS}+ wells)"))
    _lab = "fitted-floor model, open-dune rule, free run from 1930"
    if _oc.endswith("_open_m"):
        _m, _o = level.loc[ok, "median_level_modelled_m"], level.loc[ok, _oc]
        stats = {"bias_raw": float((_m - _o).mean()), "r2_raw": float(np.corrcoef(_m, _o)[0, 1] ** 2)}
    if stats:
        # 1.14.0 (Martin 2026-12-20, Gemini on Paper M v1_108: "+9 cm" in the figure against "0.10 m" in Section 4.7):
        # in metres at two decimals, as the text quotes free_run_resid_mean_m (the same months and the same mean)
        _b = _minus(f"{round(stats['bias_raw'], 2) + 0.0:+.2f}".replace("+0.00", "0.00"))
        _lab += f" (R\u00b2 {stats['r2_raw']:.2f}, mean bias {_b} m)"
    ax.plot(t[span], level.loc[span, "median_level_modelled_m"], color="#1f7a4d", lw=1.3, zorder=2, label=_lab)
    ax.axhline(0, color="#888888", lw=0.7, ls=":", zorder=0)
    ax.set_ylabel("water table (m; 0 = ground)", fontsize=8)
    ax.tick_params(labelsize=7)
    ax.legend(fontsize=7.5, loc="upper left", bbox_to_anchor=(0.0, -0.1), frameon=False, ncol=1)
    fig.tight_layout()
    DIR_47.mkdir(parents=True, exist_ok=True)
    render_figure(fig, OUT_47_FREE_RUN_PAPER_FIG)
    plt.close(fig)
    saved(OUT_47_FREE_RUN_PAPER_FIG.name)


def _minus(s: str) -> str:
    return s.replace("-", "−")


def _thumb_label(d: dict) -> str:
    lvl = _minus(f"{d['h']:+.2f}")
    return T.f("thumb_label", when=T.when_day(d["date"]), lvl=lvl)


def _check_targets(thumbs: list) -> list:
    """Each thumbnail's month on Figure 50's upper panel (Mode R), and whether that month
    is a peak or a trough of the modelled area. [] when the curves CSV is absent."""
    import matplotlib.dates as mdates                         # noqa: PLC0415
    if not OUT_45_SSM_CURVES.exists():
        warn(f"no {OUT_45_SSM_CURVES.name}: the check slide's callouts are left out")
        return []
    C = pd.read_csv(OUT_45_SSM_CURVES, float_precision="round_trip")
    g = C[C["mode"] == "R"].reset_index(drop=True)
    tot = (g["open_water_ha_modelled"] + g["wet_floor_ha_modelled"]).to_numpy(float)
    months = g["month"].astype(str).str[:7].tolist()
    hw = CHECK_EXTREMUM_HALF_WINDOW
    ext = []                  # (month index, "peak"/"trough"): the max/min of its window
    for j in range(len(tot)):
        w = tot[max(0, j - hw): j + hw + 1]
        if tot[j] >= w.max():
            ext.append((j, "peak"))
        elif tot[j] <= w.min():
            ext.append((j, "trough"))
    out = []
    for d in thumbs:
        if d["month"] not in months:
            out.append(None)
            continue
        i = months.index(d["month"])
        j, kind = min(ext, key=lambda e: abs(e[0] - i))
        when = T.when(pd.Timestamp(months[j] + "-01"))
        rel = (T.f("rel_same", kind=T[kind]) if j == i else
               T.f("rel_other", n=abs(i - j), dir=T["after" if i > j else "before"],
                   when=when, kind=T[kind]))
        x = mdates.date2num(pd.Timestamp(d["month"] + "-01"))
        out.append(dict(points=[(x, float(tot[i]))],
                        label=f"{T.when(d['date'])}\n{rel}"))
    return out


def method_slides(n: int, rng: dict, thumbs: list, stats: dict | None = None) -> list:
    """'How it was made', step by step, each step beside the report figures that
    calibrate or test it. (title, paragraphs, footer, extra) — extra None for a text
    slide, else a dict naming the layout. Numbers from the feed; figure numbers from
    tools/figure_map.csv."""
    lo_s, hi_s = (_minus(f"{float(rng[k]):+.2f}") for k in ("min", "max"))
    cop = T["cop"]
    out = []

    fr_fig = out_47_lang(OUT_47_FREE_RUN_FIG, T.lang)      # 1.9.0: the language's own chart
    if OUT_00_CLIMATE_TIMESERIES_SHORT.exists() and fr_fig.exists():
        n4, _ = report_figure(OUT_00_CLIMATE_TIMESERIES_SHORT)
        f4 = T.f("f4_number", n4=n4) if n4 else T["f4_none"]
        low = (T.f("low_phrase", cm=abs(stats["bias_raw"]) * 100,
                   dir=T["low" if stats["bias_raw"] < 0 else "high"]) if stats else "")
        out.append((
            T["m1_title"],
            [T.f("m1_p1", f4=f4), T["m1_p2"], T.f("m1_p3", low=low)],
            _foot(OUT_00_CLIMATE_TIMESERIES_SHORT) + T["foot_model_run"],
            dict(kind="model", left=OUT_00_CLIMATE_TIMESERIES_SHORT, right=fr_fig)))
    else:
        warn("the climate figure or the free-run chart is missing; slide 1 is text only")
    out.append((
        T["m2_title"],
        [T["m2_p1"], T["m2_p2"]],
        None, None))

    specs = (
        (OUT_45_MODEL_FIG, T["m3_title"],
         [T.f("m3_p1", n=n), T["m3_p2"], T["m3_p3"], T.f("m3_p4", lo_s=lo_s, hi_s=hi_s)],
         "fit", OUT_45_MODEL_AXES),
        (OUT_45_SSM_CURVES_FIG, T["m4_title"],
         [T["m4_p1"], T["m4_p2"], T["m4_p3"]],
         "check", OUT_45_SSM_CURVES_AXES),
    )
    check = _check_targets(thumbs) if thumbs else []
    for src, title_, paras, which, axes_json in specs:
        if not src.exists():
            warn(f"{src.name} not found; its figure slide is left out")
            continue
        if thumbs:
            if which == "fit":
                targets = [dict(points=[(d["h"], d["ow"]), (d["h"], d["wf"])],
                                label=_thumb_label(d)) for d in thumbs]
            else:
                targets = check or [None] * len(thumbs)
            extra = dict(kind="thumbs", image=src, axes=axes_json, ax_index=0,
                         thumbs=thumbs, targets=targets, band="nir")
        else:
            extra = dict(kind="figure", image=src)
        out.append((title_, paras, _foot(src) + f" · {cop}", extra))

    if OUT_45_SWITCHING_LEVELS_MAP.exists():
        out.append((
            T["m5_title"],
            [T["m5_p1"], T["m5_p2"], T["m5_p3"]],
            _foot(OUT_45_SWITCHING_LEVELS_MAP) + f" · {cop}",
            dict(kind="figure", image=OUT_45_SWITCHING_LEVELS_MAP)))
    else:
        warn(f"{OUT_45_SWITCHING_LEVELS_MAP.name} not found; its figure slide is left out")

    if len(thumbs) >= 2:
        dry, wet = thumbs[0], thumbs[-1]
        out.append((
            T["m6_title"],
            [T["m6_p1"], T["m6_p2"], T["m6_p3"]],
            T.f("m6_foot", cop=cop, y0=dry["date"].year, y1=wet["date"].year),
            dict(kind="compare", pairs=[dry, wet])))
    return out


def build_text(feed: dict, floor_ha: float, thumbs: list | None = None,
               stats: dict | None = None, r60: float | None = None) -> tuple:
    """The caption and the slides, with every figure read from the feed.

    The prototype typed "41 clear winter pictures"; the committed model says 43,
    and D-178's prose says 41 with a dated Note recording the drift. A number the
    CSV carries does not belong in a sentence, so `n` and both sigmas come from
    the feed and move with a refit.
    """
    ow, wf = feed["curves"]["open_water"], feed["curves"]["wet_floor"]
    n = int(ow.get("n", 0))
    s_ow, s_wf = float(ow["sigma_factor"]), float(wf["sigma_factor"])
    rng = feed["fitted_range_m"]
    yrs = sorted({d["date"].year for d in (thumbs or [])})
    cop_years = T.f("cop_years", years=", ".join(map(str, yrs))) if yrs else T["cop"]
    wf_pct = (s_wf - 1) * 100
    caption = T.f("caption", s_ow=s_ow, wf_pct=wf_pct)
    caption_beyond = T["caption_beyond"]
    before = [
        (T["about_title"], [T["about_p1"], T["about_p2"], T["about_p3"]], T["byline"], None),
        (T["howto_title"],
         [T["howto_p1"], T["howto_p2"], T.f("howto_p3", floor_ha=floor_ha), T["howto_p4"],
          T["howto_p5"], T["howto_p6"]], None, None),
        *method_slides(n, rng, thumbs or [], stats),
        *([(T["hear_title"],
            [T["hear_p1"], T["hear_p2"], T["hear_p3"], T["hear_p4"], T["hear_p5"]],
            None, None)] if FILM_SOUND_TRACK == "warren" else []),
        (T["read_title"], [T["read_p1"], T["read_p2"], T.f("read_p3", cop_years=cop_years)],
         None, None),
        (T["big_title"],
         [T.f("big_p1", hmax=float(rng["max"])), T["big_p2"], T["big_p3"]], None, None),
    ]
    after = [
        (T["says_title"], [T.f("says_p1", r60=r60), T["says_p2"], T["says_p3"], T["says_p4"]], None, None),
        (T["more_title"],
         [T["more_p1"], T.f("more_p2", wf_pct=wf_pct, s_ow=s_ow), T["more_p3"]],
         None, None),
        (T["credits_title"],
         [T["credits_p1"], T["credits_p2"], T.f("credits_p3", cop_years=cop_years),
          T["credits_p4"], T["credits_p5"]], None, None),
    ]
    return caption, caption_beyond, before, after


def write_caveats(caption, caption_beyond, before, after, feed, arrivals=None) -> None:
    """Every string the film shows, in one file, so the wording is lint-visible
    and diffable — a frame is not."""
    DIR_47.mkdir(parents=True, exist_ok=True)
    target = out_47_lang(OUT_47_CAVEATS, T.lang)
    L = [f"# Frame text — 47_hindcast_film.py {__version__}" + (f" — {T.lang} ({T.name})" if T.lang != "en" else ""),
         f"# wet-area model {feed['source_hash']} ({feed['source']})"]
    if arrivals:
        L.append("# the trace's arrival lines — the level at which each class first covers 1 ha "
                 "of the study area: " + ", ".join(
                     f"{k} {('%+.3f m' % v) if v is not None else 'never'}"
                     for k, v in sorted(arrivals.items())))
    L += ["",
         "## CAPTION (every frame)", caption, "",
         "## CAPTION, appended when the month is beyond the fitted range",
         caption_beyond.strip(), ""]
    for name, slides in (("SLIDES BEFORE THE FILM", before), ("SLIDES AFTER THE FILM", after)):
        L += [f"## {name}", ""]
        for title, paras, foot, extra in slides:
            figs = [v.name for k, v in (extra or {}).items() if isinstance(v, Path)
                    and k in ("image", "left", "right")]
            thumbs = [d["month"] for d in (extra or {}).get("thumbs", []) + (extra or {}).get(
                "pairs", [])]
            L += ([f"### {title}"] + [f"[figure] {f}" for f in figs]
                  + ([f"[satellite] {', '.join(thumbs)}"] if thumbs else []) + list(paras)
                  + ([f"[footer] {foot}"] if foot else []) + [""])
    if T.missing:
        L += ["", "## KEYS SHOWN IN ENGLISH (missing from this language)"] + [f"- {k}" for k in T.missing]
    target.write_text("\n".join(L) + "\n", encoding="utf-8")
    saved(target.name)


# ─────────────────────────────────────────────────────────────────────────────
# THE RENDER
# ─────────────────────────────────────────────────────────────────────────────
def first_hectare_levels(cells, hectares: float = 1.0) -> dict:
    """The level at which each class first covers `hectares` of the study area.

    NOT the minimum switching level. One cell is 0.01 ha and invisible at this
    frame size, so a line drawn at the first cell would tell the viewer "yellow
    appears" while the map still looks empty. The level at which a hectare is lit
    is the level at which the colour actually arrives on screen (Martin,
    2026-09-17).

    `open_water` is the blue array directly. `wet_floor` is the RING, so it is the
    dark-total count less the open-water count at the same level — the same
    subtraction the frame draws, not the dark-total array on its own.
    """
    hb, hd, floor = cells
    need = int(round(hectares * 100))          # 10 m cells: 100 to the hectare
    ow = np.sort(hb[floor & np.isfinite(hb)])          # open-water switching levels
    dk = np.sort(hd[floor & np.isfinite(hd)])          # dark-total switching levels
    out = {"open_water": float(ow[need - 1]) if ow.size >= need else None}
    # The ring count at a level h is (dark <= h) - (open <= h). The count can only
    # change at a dark level, so evaluate it at each of those: the open-water count
    # there is a binary search, and the dark count is just the position in the
    # sorted array. Exact, and O(n log n) rather than a scan of every pair.
    if dk.size:
        ring_n = np.arange(1, dk.size + 1) - np.searchsorted(ow, dk, side="right")
        hit = np.flatnonzero(ring_n >= need)
        out["wet_floor"] = float(dk[hit[0]]) if hit.size else None
    else:
        out["wet_floor"] = None
    for k, v in out.items():
        if v is None:
            warn(f"no level reaches {hectares:.0f} ha of {k} anywhere in the record")
        else:
            step(f"{k}: first {hectares:.0f} ha at {v:+.3f} m")
    return out


def _background(shape):
    """The greyscale Sentinel-2 scene behind the cells, or a flat grey."""
    from PIL import Image                                     # noqa: PLC0415
    if OUT_47_BACKGROUND.exists():
        base = np.array(Image.open(OUT_47_BACKGROUND).convert("L")).astype(float) / 255.0
        if base.shape != shape:
            warn(f"{OUT_47_BACKGROUND.name} is {base.shape}, the grid is {shape}; flat grey used")
            base = np.full(shape, 0.6)
    else:
        warn(f"no {OUT_47_BACKGROUND.name}; flat grey behind the cells")
        base = np.full(shape, 0.6)
    return np.stack([base * 0.55 + 0.25] * 3, -1)


# ─────────────────────────────────────────────────────────────────────────────
# THE SOUND TRACK — presentation cut only
# ─────────────────────────────────────────────────────────────────────────────
def _smooth(x: np.ndarray, seconds: float, sr: int) -> np.ndarray:
    """Moving average over `seconds` — the crossfades and the glides."""
    w = max(1, int(seconds * sr))
    c = np.cumsum(np.concatenate([[0.0], x]))
    y = (c[w:] - c[:-w]) / w
    pad = x.size - y.size
    return np.concatenate([np.full(pad // 2, y[0]), y, np.full(pad - pad // 2, y[-1])])


def sound_track(marks: list, lvl: np.ndarray, flooded_ha: np.ndarray, hmax: float) -> np.ndarray:
    """Stereo float track, sample-aligned to the frames.

    Under the slides (mark None): a slow ambient pad — a soft chord on
    FILM_AMBIENT_ROOT_HZ, each note slightly detuned against itself and breathing on
    its own slow cycle, with a faint filtered-noise swell.
    Over the monthly frames: a tone whose pitch rises with the calibrated water table
    across the hydrograph's axis (TRACE_LO_M..TRACE_HI_M -> FILM_TONE_F_LOW_HZ..HIGH),
    held at the top of the record beyond it; a brighter voice a fifth above whose
    loudness follows the flooded area (open water + wet floor), silent on a dry floor;
    and, in the months beyond the record, a tremolo. The two beds crossfade over
    FILM_AUDIO_FADE_S.
    """
    sr, fps = FILM_AUDIO_RATE_HZ, FILM_FPS
    nf = len(marks)
    ns = int(round(nf / fps * sr))
    fidx = np.minimum((np.arange(ns) * fps // sr).astype(int), nf - 1)
    t = np.arange(ns) / sr
    rng = np.random.default_rng(47)

    is_tone = np.array([m is not None for m in marks], float)
    mi = np.array([m if m is not None else 0 for m in marks], int)
    h_f = np.where(is_tone > 0, lvl[mi], np.nan)
    # carry the nearest month's level across the slides so the glide has no jump
    h_f = pd.Series(h_f).ffill().bfill().to_numpy()
    over_f = (h_f > hmax).astype(float) * is_tone
    fl = np.nan_to_num(flooded_ha[mi], nan=0.0) * is_tone
    fl_max = max(float(np.nanmax(flooded_ha)), 1e-9)

    w_tone = np.clip(_smooth(is_tone[fidx], FILM_AUDIO_FADE_S, sr), 0, 1)
    w_amb = 1.0 - w_tone

    # the tone: pitch from the level, gliding between months
    x = np.clip((np.minimum(h_f, hmax) - TRACE_LO_M) / (TRACE_HI_M - TRACE_LO_M), 0, 1)
    x_s = _smooth(x[fidx], 1.0 / fps, sr)
    f = FILM_TONE_F_LOW_HZ * (FILM_TONE_F_HIGH_HZ / FILM_TONE_F_LOW_HZ) ** x_s
    ph = 2 * np.pi * np.cumsum(f) / sr
    # The 2nd harmonic carries the dry end on speakers that cannot reproduce A1.
    tone = (np.sin(ph) + FILM_TONE_HARMONIC_GAIN * np.sin(2 * ph) + 0.10 * np.sin(3 * ph)) * (
        1.4 / (1.1 + FILM_TONE_HARMONIC_GAIN))
    flood_amp = np.sqrt(_smooth((fl / fl_max)[fidx], 2.0 / fps, sr))
    voice = sum(np.sin(k * 1.5 * ph) / k for k in range(1, 6))
    trem = 1.0 - FILM_TREMOLO_DEPTH * _smooth(over_f[fidx], 0.5, sr) * (
        0.5 + 0.5 * np.sin(2 * np.pi * FILM_TREMOLO_HZ * t))
    tone_bed = (FILM_TONE_GAIN * tone / 1.4 + FILM_FLOOD_VOICE_GAIN * flood_amp * voice / 2.3) * trem

    # the ambient pad: root, fifth, octave, tenth and ninth-above-octave
    left = np.zeros(ns); right = np.zeros(ns)
    for k, ratio in enumerate((1.0, 1.5, 2.0, 2.5, 4.5)):
        f0 = FILM_AMBIENT_ROOT_HZ * ratio
        period = 7.0 + 2.3 * k
        breath = 0.55 + 0.45 * np.sin(2 * np.pi * t / period + rng.uniform(0, 2 * np.pi))
        note = (np.sin(2 * np.pi * (f0 - 0.35) * t) + np.sin(2 * np.pi * (f0 + 0.35) * t)) / 2
        g = breath * note / (1.0 + 0.6 * k)
        pan = 0.5 + 0.35 * np.sin(2 * np.pi * t / (period * 1.7))
        left += g * (1 - pan); right += g * pan
    swell = _smooth(rng.standard_normal(ns), 0.004, sr)
    swell *= (0.5 + 0.5 * np.sin(2 * np.pi * t / 11.0)) / max(np.abs(swell).max(), 1e-9)
    amb_l = FILM_AMBIENT_GAIN * (left / 2.5 + 0.25 * swell)
    amb_r = FILM_AMBIENT_GAIN * (right / 2.5 + 0.25 * swell)

    out = np.stack([w_amb * amb_l + w_tone * tone_bed, w_amb * amb_r + w_tone * tone_bed], -1)
    edge = np.minimum(1.0, np.minimum(t / 2.0, (t[-1] - t) / 3.0))
    out *= edge[:, None]
    peak = float(np.abs(out).max())
    return out * (0.8 / peak) if peak > 0 else out


def sound_track_warren(marks: list, lvl: np.ndarray, aw: np.ndarray, af: np.ndarray,
                       months: list, hmax: float, arrivals: dict,
                       wet_pan: np.ndarray | None = None,
                       P: np.ndarray | None = None, PET: np.ndarray | None = None) -> np.ndarray:
    """The Warren track (1.3.0, reworked 1.5.0 and 1.7.0): stereo float32, sample-aligned to
    the frames.

    Pad (1.7.0, data-driven): the ambient chord on FILM_AMBIENT_ROOT_HZ runs under
    everything. Its root and fifth are steady; over the monthly frames the octave follows
    the month's rainfall `P`, the tenth its evaporation `PET` (each scaled between the
    record's FILM_PAD_DRIVER_PCT percentiles) and the top voice the calibrated water table
    (0 at TRACE_LO_M, 1 at the top of the record), every driver glided over a month and
    resting at FILM_PAD_REST under the slides. No fixed periods and no random phases: the
    only movement in the pad is the data's, and two renders are identical. The tremolo on
    the months beyond the record stays. (The January note of 1.3.0 is gone: the breath
    carries the year.)
    Flood tone (1.5.0, in the surf's place): a chorused triad on FILM_FLOOD_TONE_SEMITONES
    whose loudness is linear in the calibrated level, silent at FILM_FLOOD_TONE_LEVEL_LO_M
    and full at `hmax`; above the wet-floor arrival line a fourth voice, the minor seventh
    (FILM_FLOOD_TONE_SEVENTH_SEMITONES), fades in linearly to full at `hmax`. Its stereo
    place follows `wet_pan` (-1 west .. +1 east, per month), as the surf's did.
    Chord: one held voice per line on the hydrograph (wet floor and open water arrival
    levels, the 2021 flood), struck as the level rises through it, held while above.
    Breath (1.5.0): FILM_BREATH_SEMITONES above the root, breathed in over FILM_BREATH_EDGE_S
    at the first frame of a FILM_BREATH_MONTHS month, held through them, out at the first
    frame after — one soft pulse a film year, the clock. Off under the slides.

    The presentation runs ~10 minutes (~26 M samples), so each layer is added into one
    float32 buffer and its temporaries released before the next is built.
    """
    sr, fps = FILM_AUDIO_RATE_HZ, FILM_FPS
    nf = len(marks)
    ns = int(round(nf / fps * sr))
    fidx = np.minimum((np.arange(ns, dtype=np.int64) * fps // sr), nf - 1).astype(np.int32)
    t = np.arange(ns) / sr
    sm = lambda x, sec: _smooth(x, sec, sr)                   # noqa: E731
    out = np.zeros((ns, 2), np.float32)

    def add(y, gain, pan=None):
        """Mix y (mono, or stereo (ns, 2)) into out at gain, optionally panned."""
        if y.ndim == 2:
            out[:] += (gain * y).astype(np.float32)
        elif pan is None:
            out[:] += (gain * y).astype(np.float32)[:, None]
        else:
            out[:, 0] += (gain * (0.5 - pan / 2) * y).astype(np.float32)
            out[:, 1] += (gain * (0.5 + pan / 2) * y).astype(np.float32)

    is_m = np.array([m is not None for m in marks], float)
    mi = np.array([m if m is not None else 0 for m in marks], int)
    h_m = pd.Series(np.where(is_m > 0, lvl[mi], np.nan)).ffill().bfill().to_numpy()  # per frame
    w_m = np.clip(sm(is_m[fidx], FILM_AUDIO_FADE_S), 0, 1)   # 1 over the months, 0 under slides

    # pad (1.7.0): root and fifth steady; octave <- rainfall, tenth <- evaporation, top
    # voice <- the level; each per month, glided over a month, at rest under the slides
    def driver(v):
        if v is None:
            return None
        lo, hi = np.nanpercentile(v, FILM_PAD_DRIVER_PCT[0]), np.nanpercentile(v, FILM_PAD_DRIVER_PCT[1])
        return np.clip((np.nan_to_num(np.asarray(v, float), nan=lo) - lo) / max(hi - lo, 1e-9), 0, 1)
    x_lvl = np.clip((np.minimum(lvl, hmax) - TRACE_LO_M) / (hmax - TRACE_LO_M), 0, 1)
    drivers = {2: driver(P), 3: driver(PET), 4: x_lvl}
    for k in (2, 3):
        if drivers[k] is None:
            warn("no climate series for the pad; that voice follows the level instead")
            drivers[k] = x_lvl
    for k, ratio in enumerate(FILM_PAD_RATIOS):
        f0 = FILM_AMBIENT_ROOT_HZ * ratio
        if k in drivers:
            d_m = np.where(is_m > 0, drivers[k][mi], np.nan)
            d_m = pd.Series(d_m).ffill().bfill().to_numpy()
            g = (1 - w_m) * FILM_PAD_REST + w_m * (0.15 + 0.85 * sm(d_m[fidx], FILM_FRAMES_PER_MONTH / fps))
        else:
            g = np.full(ns, FILM_PAD_REST, np.float32)
        g = g * (np.sin(2 * np.pi * (f0 - 0.35) * t) + np.sin(2 * np.pi * (f0 + 0.35) * t)) / 2
        g /= 2.0 * (1.0 + 0.6 * k)
        pan = 0.5 + FILM_PAD_SPREAD * (k - 2)                   # a fixed spread, not a drift
        out[:, 0] += (FILM_MIX_PAD * g * (1 - pan)).astype(np.float32)
        out[:, 1] += (FILM_MIX_PAD * g * pan).astype(np.float32)
        del g
    del drivers
    # the tremolo on the months beyond the record, applied to the pad alone
    over = sm(((h_m > hmax) * is_m)[fidx], 0.5)
    trem = (1.0 - FILM_TREMOLO_DEPTH * over
            * (0.5 + 0.5 * np.sin(2 * np.pi * FILM_TREMOLO_HZ * t))).astype(np.float32)
    out *= trem[:, None]
    del over, trem

    # the flood tone (1.5.0): loudness linear in the level, silent at FILM_FLOOD_TONE_LEVEL_LO_M,
    # full at hmax, glided over two frames; the seventh's ramp is from the yellow line to hmax
    lo_h = FILM_FLOOD_TONE_LEVEL_LO_M
    wl = sm((np.clip((h_m - lo_h) / (hmax - lo_h), 0, 1) * is_m)[fidx], 2.0 / fps).astype(np.float32)
    wf_h = arrivals.get("wet_floor")
    if wf_h is None:
        warn("no wet-floor arrival level: the flood tone's seventh is left out")
        w7 = np.zeros(ns, np.float32)
    else:
        w7 = sm((np.clip((h_m - wf_h) / (hmax - wf_h), 0, 1) * is_m)[fidx], 2.0 / fps).astype(np.float32)
    wp = None
    if wet_pan is not None:          # where the water is, eased in only over the months
        wp = sm((np.nan_to_num(np.asarray(wet_pan, float))[mi] * is_m)[fidx], 0.6)
        wp = np.clip(wp * w_m, -1, 1) * FILM_WASH_PAN_WIDTH
    voices = [(st, 1.0, -0.5 + k / max(len(FILM_FLOOD_TONE_SEMITONES) - 1, 1), wl)
              for k, st in enumerate(FILM_FLOOD_TONE_SEMITONES)]
    voices.append((FILM_FLOOD_TONE_SEVENTH_SEMITONES, 1.0, 0.0, wl * w7))
    n_v = len(FILM_FLOOD_TONE_SEMITONES)
    for k, (st, gk, pan, env) in enumerate(voices):
        f0 = FILM_AMBIENT_ROOT_HZ * 2 ** (st / 12)
        det = 1 + 0.0025 * np.sin(2 * np.pi * (0.13 + 0.07 * k) * t + k)   # a slow chorus
        ph = 2 * np.pi * np.cumsum(f0 * det) / sr
        del det
        y = ((np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)) / 1.47 * env
             * (gk / n_v)).astype(np.float32)
        del ph
        if wp is None:
            out[:, 0] += (FILM_MIX_FLOOD_TONE * (0.5 - pan / 2) * y).astype(np.float32)
            out[:, 1] += (FILM_MIX_FLOOD_TONE * (0.5 + pan / 2) * y).astype(np.float32)
        else:                        # the voice's own spread, then the water's place, equal-power
            for ch in (0, 1):
                g_ch = (0.5 - pan / 2) if ch == 0 else (0.5 + pan / 2)
                g_ch = g_ch * np.sqrt(2.0) * (np.cos if ch == 0 else np.sin)((wp + 1) * np.pi / 4)
                out[:, ch] += (FILM_MIX_FLOOD_TONE * g_ch * y).astype(np.float32)
        del y
    del wl, w7, wp

    # the winter breath (1.5.0): the clock
    mon = np.array([int(m[5:7]) for m in months])
    winter = np.isin(mon, FILM_BREATH_MONTHS).astype(float)
    g = sm((winter[mi] * is_m)[fidx], FILM_BREATH_EDGE_S).astype(np.float32)
    f0 = FILM_AMBIENT_ROOT_HZ * 2 ** (FILM_BREATH_SEMITONES / 12)
    y = (FILM_MIX_BREATH * g * np.sin(2 * np.pi * f0 * t)).astype(np.float32)
    out[:, 0] += y
    out[:, 1] += y
    del g, y


    # chord: a held voice above each line on the hydrograph
    lines = [(arrivals.get("wet_floor"), FILM_CHORD_SEMITONES[0], -0.35),
             (arrivals.get("open_water"), FILM_CHORD_SEMITONES[1], 0.0),
             (hmax, FILM_CHORD_SEMITONES[2], 0.35)]
    for th, st, pan in lines:
        if th is None:
            continue
        f = FILM_AMBIENT_ROOT_HZ * 2 ** (st / 12)
        gate = ((h_m >= th) * is_m)[fidx]
        g_out = sm(gate, FILM_CHORD_RELEASE_S)
        env = np.where(np.gradient(g_out) >= 0, np.maximum(sm(gate, 0.03), g_out), g_out)
        del g_out
        ph = 2 * np.pi * np.cumsum(f * (1 + 0.003 * np.sin(2 * np.pi * 4.5 * t + f))) / sr
        y = 0.7 * env * (np.sin(ph) + 0.30 * np.sin(2 * ph) + 0.10 * np.sin(3 * ph)) / 1.4
        del ph, env
        for a0 in np.flatnonzero(np.diff(gate) > 0) + 1:
            tt = np.arange(min(ns - a0, int(0.6 * sr))) / sr
            y[a0:a0 + tt.size] += 0.5 * np.exp(-tt / 0.12) * np.sin(2 * np.pi * 2 * f * tt)
        add(y, FILM_MIX_CHORD, pan)
        del y, gate

    out *= np.minimum(1.0, np.minimum(t / 2.0, (t[-1] - t) / 3.0)).astype(np.float32)[:, None]
    peak = float(np.abs(out).max())
    return out * np.float32(0.85 / peak) if peak > 0 else out


def write_wav(path: Path, track: np.ndarray) -> None:
    import wave                                               # noqa: PLC0415
    pcm = (np.clip(track, -1, 1) * np.iinfo(np.int16).max).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(FILM_AUDIO_RATE_HZ)
        w.writeframes(pcm.tobytes())


def mux(video: Path, audio: Path, target: Path, chapters: Path | None = None) -> None:
    """Video copied as encoded, the track encoded to AAC, chapters (FFMETADATA) if
    given, into `target`."""
    import subprocess                                         # noqa: PLC0415
    import imageio_ffmpeg                                     # noqa: PLC0415
    cmd = [imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error",
           "-i", str(video), "-i", str(audio)]
    if chapters is not None:
        cmd += ["-i", str(chapters), "-map_metadata", "2", "-map_chapters", "2"]
    cmd += ["-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
            "-b:a", FILM_AUDIO_BITRATE, "-shortest", "-movflags", "+faststart", str(target)]
    subprocess.run(cmd, check=True)


# ─────────────────────────────────────────────────────────────────────────────
# LAYOUT — text measured in the font matplotlib draws with, not guessed
# ─────────────────────────────────────────────────────────────────────────────
_FONT100 = {}


def _text_w(s: str, fs: float, bold: bool = False, serif: bool = False) -> float:
    """Width in pixels of `s` at `fs` points on the FRAME_DPI frame: DejaVu Sans, the
    matplotlib default the frames are drawn in, or (1.6.0) DejaVu Serif, the titles' face
    (FILM_TITLE_FAMILY) — both shipped by matplotlib, so the measure is the face drawn."""
    key = (bold, serif)
    if key not in _FONT100:
        import matplotlib                                     # noqa: PLC0415
        from PIL import ImageFont                             # noqa: PLC0415
        name = ("DejaVuSerif" if serif else "DejaVuSans") + ("-Bold" if bold else "") + ".ttf"
        _FONT100[key] = ImageFont.truetype(
            str(Path(matplotlib.get_data_path()) / "fonts" / "ttf" / name), 100)
    return _FONT100[key].getlength(s) * (fs * FRAME_DPI / 72.0) / 100.0


def _wrap(p: str, fs: float, width_px: float) -> list:
    lines, cur = [], ""
    for w in p.split():
        t = f"{cur} {w}" if cur else w
        if cur and _text_w(t, fs) > width_px:
            lines.append(cur)
            cur = w
        else:
            cur = t
    return lines + ([cur] if cur else [])


def _text_block(ax, paras, x0, x1, y_top, y_bot, sizes=TEXT_SIZES, color="#2a2a2a") -> float:
    """The paragraphs, wrapped to x0..x1 (frame fractions), at the largest size in
    `sizes` whose lines fit between y_top and y_bot. Returns the size used."""
    width, avail = (x1 - x0) * FRAME_W, (y_top - y_bot) * FRAME_H
    for fs in sizes:
        lines = [_wrap(p, fs, width) for p in paras]
        lh = fs * FRAME_DPI / 72.0 * LINE_EM
        if sum(map(len, lines)) * lh + (len(paras) - 1) * PARA_GAP * lh <= avail:
            break
    else:
        warn(f"text does not fit its block even at {sizes[-1]} pt: {paras[0][:40]}...")
    y = y_top
    for block in lines:
        for line in block:
            ax.text(x0, y, line, fontsize=fs, va="top", color=color)
            y -= lh / FRAME_H
        y -= PARA_GAP * lh / FRAME_H
    return y + PARA_GAP * lh / FRAME_H       # the foot of the last line (frame fraction)


def _title(ax, title_, x0, x1, y, fs_max=TITLE_PT_MAX, lines_max=1):
    """As large as fits x0..x1, in the titles' serif (1.6.0): one line shrunk to fit, or
    (`lines_max` > 1, the title slides) wrapped at `fs_max` into up to that many lines.
    Returns (font size, number of lines)."""
    width = (x1 - x0) * FRAME_W
    lines = [title_]
    if lines_max > 1:
        for fs in np.arange(fs_max, 8.0, -1.0):
            lines = _wrap_serif(title_, fs, width)
            if len(lines) <= lines_max:
                break
    else:
        fs = min(fs_max, fs_max * width / max(_text_w(title_, fs_max, True, serif=True), 1.0))
    lh = fs * FRAME_DPI / 72.0 * 1.25 / FRAME_H
    for k, line in enumerate(lines):
        ax.text(x0, y - k * lh, line, fontsize=fs, weight="bold", va="top",
                color=FILM_COL_TITLE, family=FILM_TITLE_FAMILY)
    return float(fs), len(lines)


def _wrap_serif(p: str, fs: float, width_px: float) -> list:
    lines, cur = [], ""
    for w in p.split():
        t = f"{cur} {w}" if cur else w
        if cur and _text_w(t, fs, True, serif=True) > width_px:
            lines.append(cur)
            cur = w
        else:
            cur = t
    return lines + ([cur] if cur else [])


def _bar(ax, y_top, y_bot, x=None):
    """1.6.0: the blue bar down the left of a slide's title-and-text block."""
    from matplotlib.patches import Rectangle                  # noqa: PLC0415
    x = FILM_MARGIN - 0.022 if x is None else x
    ax.add_patch(Rectangle((x, y_bot), 6.0 / FRAME_W, y_top - y_bot, color=FILM_COL_BAR, lw=0))


def _footer(ax, num=None):
    """1.6.0: the running footer (the film's title, small capitals) and the slide count."""
    ax.text(FILM_MARGIN, 0.052, T["title"].upper(), fontsize=FILM_FOOTER_PT * 0.82,
            va="center", color="#8a8272")
    if num:
        ax.text(1 - FILM_MARGIN, 0.052, T.f("slide_count", a=num[0], b=num[1]), fontsize=FILM_FOOTER_PT,
                va="center", ha="right", color="#8a8272")


def slide_grounds(lvl: np.ndarray, photo: Path | None) -> tuple:
    """1.6.0: the two slide backgrounds, drawn once as RGB arrays. Both are the flat sand
    ground (FILM_SLIDE_BG) with the century's calibrated water table — a
    FILM_TRACE_SMOOTH_MONTHS centred rolling mean — filled faintly along the foot. The
    second also carries the film's own true-colour Sentinel scene as a panel at the right,
    its left edge feathered into the ground (the title and opening slides).

    Returns (plain, with_photo, x_photo): x_photo is the panel's left edge as a frame
    fraction, so the title slide's text and trace can stop there.
    """
    from PIL import Image, ImageDraw                          # noqa: PLC0415
    from matplotlib.colors import to_rgb                      # noqa: PLC0415
    W, H = FRAME_W, FRAME_H
    bg = tuple(int(round(255 * c)) for c in to_rgb(FILM_SLIDE_BG))
    pw = int(round(FILM_TITLE_PHOTO_FRAC * W))
    x_photo = 1.0 - pw / W

    def trace(im, x1_px):
        d = ImageDraw.Draw(im)
        h = (pd.Series(lvl).rolling(FILM_TRACE_SMOOTH_MONTHS, center=True, min_periods=1)
             .mean().to_numpy(float))
        n = h.size
        xs = x1_px * np.arange(n) / max(n - 1, 1)
        y0, y1 = H - 0.18 * H, H - 0.08 * H           # the band, frame fractions from the top
        ys = y1 - (y1 - y0) * np.clip((h - TRACE_LO_M) / (TRACE_HI_M - TRACE_LO_M), 0, 1)
        pts = list(zip(xs.tolist(), ys.tolist()))
        fill = tuple(int(round(255 * c)) for c in to_rgb(FILM_COL_TRACE_FILL))
        line = tuple(int(round(255 * c)) for c in to_rgb(FILM_COL_TRACE_LINE))
        d.polygon([(0, y1)] + pts + [(x1_px, y1)], fill=fill)
        d.line(pts, fill=line, width=1)

    plain = Image.new("RGB", (W, H), bg)
    trace(plain, W)
    with_photo = Image.new("RGB", (W, H), bg)
    trace(with_photo, int(round((x_photo + FILM_TITLE_PHOTO_FEATHER * 0.6) * W)))
    if photo is not None and photo.exists():
        sat = Image.open(photo).convert("RGB")
        sat = sat.resize((max(int(round(sat.width * H / sat.height)), pw), H), Image.LANCZOS)
        crop = sat.crop((sat.width - pw, 0, sat.width, H))
        feather = max(1, int(round(FILM_TITLE_PHOTO_FEATHER * W)))
        mask = Image.new("L", (pw, H), 255)
        md = ImageDraw.Draw(mask)
        for i in range(feather):
            md.line([(i, 0), (i, H)], fill=int(255 * i / feather))
        with_photo.paste(crop, (W - pw, 0), mask)
    else:
        warn(f"no {photo.name if photo else 'photo'}: the title slide carries no photograph")
    return np.asarray(plain), np.asarray(with_photo), x_photo


def _ground(fig, bg: np.ndarray) -> None:
    """1.6.0: the slide background, one pre-drawn array (slide_grounds) behind everything."""
    axb = fig.add_axes([0, 0, 1, 1], zorder=-10)
    axb.imshow(bg, aspect="auto", extent=(0, 1, 0, 1), interpolation="nearest")
    axb.set_axis_off()


def _place(fig, img, x0, y0, x1, y1, ha="center", va="center", border=True,
           squeeze_x: float = 1.0) -> list:
    """An image (Path or array) fitted inside the box x0..x1, y0..y1 (frame fractions)
    at its own aspect — or, with `squeeze_x` < 1 (1.6.1), compressed horizontally by that
    factor. Returns the rectangle it occupies [x, y, w, h]."""
    from matplotlib.patches import Rectangle                  # noqa: PLC0415
    from PIL import Image                                     # noqa: PLC0415
    a = np.asarray(Image.open(img).convert("RGB")) if isinstance(img, Path) else img
    h, w = a.shape[:2]
    w = w * squeeze_x
    s = min((x1 - x0) * FRAME_W / w, (y1 - y0) * FRAME_H / h)
    pw, ph = w * s / FRAME_W, h * s / FRAME_H
    x = {"left": x0, "right": x1 - pw}.get(ha, (x0 + x1 - pw) / 2)
    y = {"bottom": y0, "top": y1 - ph}.get(va, (y0 + y1 - ph) / 2)
    ax = fig.add_axes([x, y, pw, ph])
    ax.imshow(a, aspect="auto", interpolation="antialiased")
    ax.set_axis_off()
    if border:
        fig.add_artist(Rectangle((x, y), pw, ph, transform=fig.transFigure, fill=False,
                                 edgecolor=FRAME_EDGE, lw=0.8, zorder=5))
    return [x, y, pw, ph]


def _to_frame(rect: list, meta: dict, x: float, y: float) -> tuple:
    """A data point of a saved figure's axes -> frame fractions, through the axes
    sidecar Script 45 writes beside the figure (box and limits, y from the bottom)."""
    b, (x0, x1), (y0, y1) = meta["box"], meta["xlim"], meta["ylim"]
    u = b[0] + (x - x0) / (x1 - x0) * (b[2] - b[0])
    v = b[1] + (y - y0) / (y1 - y0) * (b[3] - b[1])
    return rect[0] + u * rect[2], rect[1] + v * rect[3]


def _fmt_time(frames: int) -> str:
    s = int(round(frames / FILM_FPS))
    return f"{s // 60}:{s % 60:02d}"


def write_chapters(path: Path, entries: list, total_frames: int) -> None:
    """ffmpeg FFMETADATA chapters: (title, start frame) in order."""
    L = [";FFMETADATA1"]
    for k, (title_, f0) in enumerate(entries):
        f1 = entries[k + 1][1] if k + 1 < len(entries) else total_frames
        L += ["[CHAPTER]", "TIMEBASE=1/1000", f"START={int(f0 * 1000 / FILM_FPS)}",
              f"END={int(f1 * 1000 / FILM_FPS)}",
              "title=" + title_.replace("=", r"\=").replace(";", r"\;").replace("#", r"\#")]
    path.write_text("\n".join(L) + "\n", encoding="utf-8")


def render(level, cells, feed, floor_ha, text, arrivals, presentation, still_month=None,
           climate=None):
    """The film. One frame a month, plus the guide slides on the presentation cut.

    Returns the still's frame when `still_month` is given, so the PNG and the film
    are the same render rather than two that might drift.
    """
    import imageio                                            # noqa: PLC0415
    import matplotlib                                         # noqa: PLC0415
    matplotlib.use("Agg")
    import matplotlib.patheffects as pe                       # noqa: PLC0415
    import matplotlib.pyplot as plt                           # noqa: PLC0415
    from PIL import Image                                     # noqa: PLC0415

    hb, hd, floor = cells
    caption, caption_beyond, before, after = text
    # 1.4.0: the bold beyond-the-record heading on a line of its own (it is drawn bold, and
    # the reflow measures regular weight)
    head_b = T["caption_beyond_head"]
    caption_beyond = caption_beyond.replace(head_b, head_b + "\n\n", 1)
    hmax = float(feed["fitted_range_m"]["max"])
    t = pd.PeriodIndex(level["month"], freq="M").to_timestamp()
    months = level["month"].astype(str).str[:7].tolist()
    lvl = level["median_level_calibrated_m"].to_numpy(float)
    aw = level["open_water_ha"].to_numpy(float)
    af = level["wet_floor_ha"].to_numpy(float)
    # 1.7.0: the month's rainfall and evaporation drive two of the pad's voices
    if climate is not None:
        cm = climate.set_index("month")
        P_m = cm["P_m"].reindex(level["month"].astype(str)).to_numpy(float)
        PET_m = cm["PET"].reindex(level["month"].astype(str)).to_numpy(float)
    else:
        P_m = PET_m = None
    # Where the water is (1.4.0): the east-west centre of the wetted cells each month,
    # scaled over the months' own range to -1 (west) .. +1 (east); 0 under 1 ha wet.
    thr = np.minimum(hd, hb)[floor]
    col = np.nonzero(floor)[1].astype(float)
    order = np.argsort(thr)
    thr_s, ccum = thr[order], np.cumsum(col[order])
    nwet = np.searchsorted(thr_s, np.minimum(lvl, hmax), side="right")
    cx = np.where(nwet >= 100, ccum[np.maximum(nwet, 1) - 1] / np.maximum(nwet, 1), np.nan)
    if np.isfinite(cx).sum() > 1:
        lo_x, hi_x = np.nanpercentile(cx, [5, 95])
        wet_pan = np.nan_to_num(np.clip(2 * (cx - lo_x) / max(hi_x - lo_x, 1e-9) - 1, -1, 1))
    else:
        wet_pan = np.zeros(len(lvl))
    rgb = _background(floor.shape)
    still = {}

    def paint(i: int, frac: float = 0.0) -> np.ndarray:
        """The map of month i: the cells lit at its level, the floor pale orange beyond
        the record. The film's frames and the comparison slide both draw with this.

        1.8.0: `frac` in (0, 1) draws an in-between frame at the level interpolated
        linearly towards month i+1 — a drawing convenience so the water rises and
        drains smoothly at FILM_FRAMES_PER_MONTH frames a month, not a modelled
        quantity. The beyond-the-record state is the MONTH's, so the orange floor
        never appears on an in-between frame of a month that is inside the record."""
        h = lvl[i]
        over = h > hmax
        if frac > 0 and i + 1 < len(lvl) and np.isfinite(lvl[i + 1]):
            h = h + frac * (lvl[i + 1] - h)
            if not over:
                h = min(h, hmax)
        hc = min(h, hmax)
        img = rgb.copy()
        y, b = floor & (hd <= hc), floor & (hb <= hc)
        if over:
            img[floor & ~y] = COL_BEYOND
        img[y] = COL_FLOOR
        img[b] = COL_WATER
        return img

    def even(a):
        return a[:a.shape[0] // 2 * 2, :a.shape[1] // 2 * 2].copy()

    # 1.6.0: the two slide grounds, drawn once; the slide count over the deck
    bg_plain, bg_photo, x_photo = slide_grounds(lvl, OUT_47_BACKGROUND)
    n_slides = 1 + len(before) + len(after) if presentation else 0
    x0_t = FILM_MARGIN                                  # the slides' left margin

    def new_slide(photo=False):
        fig = plt.figure(figsize=(FRAME_W / FRAME_DPI, FRAME_H / FRAME_DPI), dpi=FRAME_DPI)
        fig.patch.set_facecolor(FILM_SLIDE_BG)
        _ground(fig, bg_photo if photo else bg_plain)
        ax = fig.add_axes([0, 0, 1, 1]); ax.set_axis_off()
        ax.set_xlim(0, 1); ax.set_ylim(0, 1)
        return fig, ax

    def film_copy(image):
        """The film copy of a report figure (its margin in the ground colour, Scripts 45/00),
        else the report copy with a warning: the white margin then shows on the sand."""
        twins = {OUT_45_MODEL_FIG: OUT_45_MODEL_FIG_FILM,
                 OUT_45_SSM_CURVES_FIG: OUT_45_SSM_CURVES_FIG_FILM,
                 OUT_45_SWITCHING_LEVELS_MAP: OUT_45_SWITCHING_LEVELS_MAP_FILM,
                 OUT_00_CLIMATE_TIMESERIES_SHORT: OUT_00_CLIMATE_TIMESERIES_SHORT_FILM}
        twin = twins.get(image)
        if twin is None:
            return image
        if twin.exists():
            return twin
        warn(f"no {twin.name}: the report copy {image.name} is drawn (re-run its script)")
        return image

    def grab(fig, seconds):
        fig.canvas.draw()
        a = even(np.asarray(fig.canvas.buffer_rgba())[..., :3])
        plt.close(fig)
        return [a] * int(round(seconds * FILM_FPS))

    def hold(title_, paras, figure=False, extra_s=0.0):
        words = len(title_.split()) + sum(len(p.split()) for p in paras)
        return (FILM_SLIDE_LEAD_S + words / (FILM_WORDS_PER_MINUTE / 60.0)
                + (FILM_FIGURE_VIEW_S if figure else 0.0) + extra_s)

    def foot_line(ax, foot, num):
        """1.6.0: a slide's own footer (the figure reference and credits) sits above the
        running footer; the running footer and the count are on every slide."""
        if foot:
            ax.text(x0_t, 0.092, foot, fontsize=9.5, color="#666")
        _footer(ax, num)

    def text_slide(title_, paras, foot, num):
        fig, ax = new_slide()
        y_t = 0.885
        _title(ax, title_, x0_t, 1 - FILM_MARGIN, y_t, fs_max=TITLE_PT_TEXT)
        y_b = _text_block(ax, paras, x0_t, x0_t + FILM_TEXT_MEASURE, y_t - 0.115, 0.22,
                          sizes=TEXT_SIZES_WIDE)
        _bar(ax, y_t, y_b)
        foot_line(ax, foot, num)
        return grab(fig, hold(title_, paras))

    def left_column(ax, title_, paras, foot, num, x1=0.36):
        y_t = 0.935
        _title(ax, title_, x0_t, 1 - FILM_MARGIN / 2, y_t)
        y_b = _text_block(ax, paras, x0_t, x1, 0.835, 0.13)
        _bar(ax, y_t, y_b)
        foot_line(ax, foot, num)

    def figure_slide(title_, paras, foot, image, num):
        """A report figure beside the words that explain it: text left, figure right."""
        fig, ax = new_slide()
        left_column(ax, title_, paras, foot, num)
        _place(fig, film_copy(image), 0.385, 0.13, 0.99, 0.855, border=False)
        return grab(fig, hold(title_, paras, figure=True))

    def model_slide(title_, paras, foot, left, right, num):
        """Slide 1: the climate figure large on the left, this film's own model-against-
        wells chart top right, the words beneath it."""
        fig, ax = new_slide()
        y_t = 0.935
        _title(ax, title_, x0_t, 1 - FILM_MARGIN / 2, y_t)
        # 1.6.1: the climate figure squeezed a little (Martin: "squash the fig to the left a
        # little") so the column beside it is wider; the chart fills that column and yields
        # height to the fuller text beneath it
        r = _place(fig, film_copy(left), x0_t, 0.13, 0.45, 0.855, ha="left", border=False,
                   squeeze_x=MODEL_FIG_SQUEEZE)
        x0 = r[0] + r[2] + 0.03
        rr = _place(fig, right, x0, 0.53, 0.985, 0.855, va="top", border=False)
        _text_block(ax, paras, x0, 0.985, rr[1] - 0.025, 0.125)
        _bar(ax, y_t, 0.13)
        foot_line(ax, foot, num)
        return grab(fig, hold(title_, paras, figure=True))

    def thumbs_slide(title_, paras, foot, ex, num):
        """A report figure with the satellite thumbnails beneath it, a callout from each
        thumbnail to the point or month it is on the figure."""
        fig, ax = new_slide()
        left_column(ax, title_, paras, foot, num)
        rect = _place(fig, film_copy(ex["image"]), 0.385, 0.36, 0.99, 0.855, border=False)
        meta = None
        if ex["axes"].exists():
            meta = json.loads(ex["axes"].read_text(encoding="utf-8"))["axes"][ex["ax_index"]]
        else:
            warn(f"no {ex['axes'].name}: thumbnails drawn without callouts "
                 f"(re-run Script 45 to write it)")
        th = ex["thumbs"]
        gap = 0.012
        cw = (0.99 - 0.385 - gap * (len(th) - 1)) / len(th)
        ov = fig.add_axes([0, 0, 1, 1], zorder=20); ov.set_axis_off()
        ov.set_xlim(0, 1); ov.set_ylim(0, 1)
        halo = [pe.withStroke(linewidth=2.6, foreground="white")]
        for k, (d, tg) in enumerate(zip(th, ex["targets"])):
            x0 = 0.385 + k * (cw + gap)
            r = _place(fig, (d[ex.get("band", "rgb")] * 255).astype(np.uint8), x0, 0.15,
                       x0 + cw, 0.31,
                       va="top")
            label = tg["label"] if tg else _thumb_label(d)
            ax.text(r[0] + r[2] / 2, r[1] - 0.008, label, fontsize=8.5, ha="center", va="top",
                    color="#333")
            if meta is None or tg is None:
                continue
            sx, sy = r[0] + r[2] / 2, r[1] + r[3]
            for (px, py) in tg["points"]:
                fx, fy = _to_frame(rect, meta, px, py)
                ov.plot([sx, fx], [sy, fy], color=CALLOUT, lw=1.0, alpha=0.9, path_effects=halo)
                ov.plot([fx], [fy], marker="o", ms=7, mfc="none", mec=CALLOUT, mew=1.4)
        return grab(fig, hold(title_, paras, figure=True))

    def compare_slide(title_, paras, foot, ex, num):
        """The driest and the wettest thumbnail, each beside the film's map of its month."""
        fig, ax = new_slide()
        left_column(ax, title_, paras, foot, num, x1=0.33)
        xs = (0.35, 0.6725, 0.995)
        ax.text((xs[0] + xs[1]) / 2, 0.86, T["compare_left"], fontsize=11,
                ha="center", va="top", weight="bold", color="#333")
        ax.text((xs[1] + xs[2]) / 2, 0.86, T["compare_right"], fontsize=11,
                ha="center", va="top", weight="bold", color="#333")
        rows = ((0.50, 0.82), (0.15, 0.47))
        for d, (y0, y1) in zip(ex["pairs"], rows):
            if d["month"] not in months:
                warn(f"{d['month']} is not in the film's record; comparison row left out")
                continue
            i = months.index(d["month"])
            r1 = _place(fig, (d["rgb"] * 255).astype(np.uint8), xs[0] + 0.005, y0 + 0.035,
                        xs[1] - 0.005, y1)
            r2 = _place(fig, paint(i), xs[1] + 0.005, y0 + 0.035, xs[2] - 0.005, y1)
            ax.text(r1[0] + r1[2] / 2, r1[1] - 0.006, _thumb_label(d), fontsize=9.5,
                    ha="center", va="top", color="#333")
            ax.text(r2[0] + r2[2] / 2, r2[1] - 0.006,
                    T.f("compare_row", when=T.when(t[i]), lvl=_minus(f"{lvl[i]:+.2f}"),
                        aw=aw[i], af=af[i]),
                    fontsize=9.5, ha="center", va="top", color="#333")
        return grab(fig, hold(title_, paras, figure=True))

    # 1.6.0: the title slides' column stops short of the photo panel's feathered edge
    x1_title = x_photo - FILM_TITLE_PHOTO_FEATHER * 0.4

    def title_block(ax, y):
        """The title (wrapped to two lines), the strap and the accent rule, from y downward;
        returns the strap's foot."""
        fs_t, n_l = _title(ax, T["title"], x0_t, x1_title, y, fs_max=TITLE_PT_FILM, lines_max=2)
        lh_t = fs_t * FRAME_DPI / 72.0 * 1.25 / FRAME_H
        y_s = y - n_l * lh_t - 0.015
        return _text_block(ax, [T["subtitle"]], x0_t, x1_title, y_s, y_s - 0.14,
                           sizes=(15.0, 14.0, 13.0))

    def index_slide(entries):
        """The title page and the contents, each entry with its start time."""
        fig, ax = new_slide(photo=True)
        y_s = title_block(ax, 0.92)
        y_r = y_s - 0.03
        ax.plot([x0_t, x1_title - 0.02], [y_r, y_r], color=COL_WATER, lw=2.2)
        ax.text(x0_t, y_r - 0.03, T["contents"], fontsize=13, weight="bold", va="top",
                color=FILM_COL_TITLE)
        # one column inside the text column (1.6.0): the size is the largest at which every
        # entry fits above the footer
        y_first = y_r - 0.085
        for fs in (12.0, 11.5, 11.0, 10.5, 10.0):
            lh = fs * FRAME_DPI / 72.0 * 1.45 / FRAME_H
            if y_first - (len(entries) - 1) * lh - lh > 0.115:
                break
        for k, (title_, f0) in enumerate(entries):
            y = y_first - k * lh
            ax.text(x0_t + 0.042, y, _fmt_time(f0), fontsize=fs, va="top", ha="right",
                    color=COL_WATER, weight="bold")
            ax.text(x0_t + 0.054, y, title_, fontsize=fs, va="top", color="#2a2a2a")
        _bar(ax, 0.92, y_first - (len(entries) - 1) * lh - lh * 0.75)
        ax.text(x0_t, 0.052, T["byline"], fontsize=FILM_FOOTER_PT, va="center", color="#8a8272")
        ax.text(x1_title - 0.02, 0.052, T.f("slide_count", a=1, b=n_slides), fontsize=FILM_FOOTER_PT, va="center",
                ha="right", color="#8a8272")
        # The contents are scanned, not read: a fixed glance per entry, not a word count.
        words = len(T["title"].split()) + len(T["subtitle"].split())
        return grab(fig, FILM_SLIDE_LEAD_S + words / (FILM_WORDS_PER_MINUTE / 60.0)
                    + INDEX_ENTRY_S * len(entries) + FILM_INDEX_VIEW_S)

    def open_title_slide():
        """The short opening page (1.3.0): title, subtitle and byline, no contents."""
        fig, ax = new_slide(photo=True)
        y_s = title_block(ax, 0.62)
        y_r = y_s - 0.03
        ax.plot([x0_t, x1_title - 0.02], [y_r, y_r], color=COL_WATER, lw=2.2)
        _bar(ax, 0.62, y_r)
        ax.text(x0_t, 0.052, T["byline"], fontsize=FILM_FOOTER_PT, va="center", color="#8a8272")
        return grab(fig, FILM_OPEN_TITLE_S)

    def build_slide(title_, paras, foot, extra, num):
        kind = (extra or {}).get("kind")
        if kind == "figure":
            return figure_slide(title_, paras, foot, extra["image"], num)
        if kind == "model":
            return model_slide(title_, paras, foot, extra["left"], extra["right"], num)
        if kind == "thumbs":
            return thumbs_slide(title_, paras, foot, extra, num)
        if kind == "compare":
            return compare_slide(title_, paras, foot, extra, num)
        return text_slide(title_, paras, foot, num)

    # The film is planned as segments and STREAMED to the encoder: a slide is one
    # image held for its length (the list repeats one array), the monthly frames are
    # drawn one at a time as they are written. Holding every monthly frame in memory
    # (1.2.0's first cut) took over 6 GB for the century.
    def slide_segments(slides, first):
        """`first` is the deck number of the first slide here; the title page is 1."""
        return [(title_, build_slide(title_, paras, foot, extra, (first + k, n_slides)))
                for k, (title_, paras, foot, extra) in enumerate(slides)]
    seg_before = slide_segments(before, 2) if presentation else []
    seg_after = slide_segments(after, 2 + len(before)) if presentation else []

    fig = plt.figure(figsize=(FRAME_W / FRAME_DPI, FRAME_H / FRAME_DPI), dpi=FRAME_DPI)
    fig.patch.set_facecolor(FILM_SLIDE_BG)          # 1.6.0: the frames share the slides' ground
    ax = fig.add_axes([0.02, 0.30, 0.62, 0.60])
    ax2 = fig.add_axes([0.07, 0.07, 0.78, 0.18])
    axt = fig.add_axes([0.66, 0.30, 0.33, 0.60]); axt.set_axis_off()
    axr = fig.add_axes([0, 0, 1, 1], zorder=-1); axr.set_axis_off()
    axr.set_xlim(0, 1); axr.set_ylim(0, 1)
    im = ax.imshow(rgb); ax.set_axis_off()
    # The study area, drawn once: the boundary of the floor mask itself. Without
    # it an unassessed cell and a dry cell are the same blank pixel.
    ax.contour(floor.astype(float), levels=[0.5], colors=["#1f1f1f"],
               linewidths=0.7, linestyles="dashed")

    # The readout above the map (Martin, 2026-09-25: "the fields remained static and
    # the text as large as it can without running in to 2 lines"). Each field has a
    # fixed anchor: a static label, then its value right-aligned in a slot as wide as
    # the widest value in the record (DejaVu digits are all one width, so a value
    # never shifts inside its slot). The size is fitted ONCE, to the widest line the
    # record can produce, so nothing moves or re-wraps from frame to frame.
    fmt_level = [_minus(f"{v:+.2f} m") for v in lvl]
    fmt_ow = [f"{v:.0f} ha" for v in aw]
    fmt_wf = [f"{v:.0f} ha" for v in af]
    fmt_mname = [T.month(d.month) for d in t]
    fmt_year = [d.strftime("%Y") for d in t]
    study = T.f("study", floor_ha=floor_ha)
    beyond = T["beyond"]
    # The month name is right-aligned in its slot and the year follows at a fixed
    # place, so the year never moves as the month names change length.
    fields = (("", fmt_mname), ("", fmt_year), (T["readout_water_table"], fmt_level),
              (T["readout_open_water"], fmt_ow), (T["readout_wet_floor"], fmt_wf))

    def line_width(fs):
        w = 0.0
        for k, (lab, vals) in enumerate(fields):
            w += (_text_w(lab + " ", fs) if lab else 0) + max(_text_w(v, fs, True) for v in vals)
            w += _text_w(" " if k == 0 else READOUT_GAP, fs)
        return w + _text_w(study, fs) + _text_w(READOUT_GAP, fs) + _text_w(beyond, fs, True)

    avail = (READOUT_X1 - READOUT_X0) * FRAME_W
    fs_r = min(READOUT_PT_MAX, READOUT_PT_MAX * avail / line_width(READOUT_PT_MAX))
    x = READOUT_X0
    slots = []
    for k, (lab, vals) in enumerate(fields):
        if lab:
            axr.text(x, READOUT_Y, lab, fontsize=fs_r, va="center", ha="left", color="#555")
            x += _text_w(lab + " ", fs_r) / FRAME_W
        vw = max(_text_w(v, fs_r, True) for v in vals) / FRAME_W
        left = k == 1                                  # the year: left-aligned after the month
        # 1.4.0: open water and wet floor in the map's colours, so the title is the legend
        col_v = {3: COL_WATER, 4: FILM_COL_FLOOR_TEXT}.get(k, "#1f1f1f")
        slots.append(axr.text(x if left else x + vw, READOUT_Y, "", fontsize=fs_r, va="center",
                              ha="left" if left else "right", weight="bold", color=col_v))
        x += vw + _text_w(" " if k == 0 else READOUT_GAP, fs_r) / FRAME_W
    axr.text(x, READOUT_Y, study, fontsize=fs_r, va="center", ha="left", color="#777")
    x += (_text_w(study, fs_r) + _text_w(READOUT_GAP, fs_r)) / FRAME_W
    over_txt = axr.text(x, READOUT_Y, "", fontsize=fs_r, va="center", ha="left",
                        weight="bold", color="#b5532a")

    obs = level["median_level_observed_m"]
    wells_from = t[obs.notna().to_numpy()].min() if obs.notna().any() else t.max()
    ax2.fill_between(t, TRACE_LO_M, TRACE_HI_M, where=t < wells_from, color="#eeeeee", zorder=0)
    # 1.4.0: the trace in the colour of what the map shows at that level
    from matplotlib.collections import LineCollection          # noqa: PLC0415
    from matplotlib.colors import to_rgb                        # noqa: PLC0415
    import matplotlib.dates as _md                              # noqa: PLC0415
    xs = _md.date2num(t)
    segs = np.stack([np.column_stack([xs[:-1], lvl[:-1]]), np.column_stack([xs[1:], lvl[1:]])], 1)
    mid = np.maximum(lvl[:-1], lvl[1:])
    ow_h, wf_h = arrivals.get("open_water", np.inf), arrivals.get("wet_floor", np.inf)
    seg_col = np.where(mid[:, None] >= ow_h, np.array([COL_WATER]),
                       np.where(mid[:, None] >= wf_h, np.array([to_rgb(FILM_COL_FLOOR_TEXT)]),
                                np.array([(0.0, 0.0, 0.0)])))
    ax2.add_collection(LineCollection(segs, colors=seg_col, linewidths=0.7))
    ax2.axhline(0, color="grey", lw=0.6, ls=":")
    # Where each colour arrives. Drawn in its own colour so the line and the cells
    # it describes cannot be mixed up, and labelled, because an unlabelled
    # horizontal line on a hydrograph reads as a threshold someone chose.
    for cls, colour, label in (("wet_floor", COL_FLOOR, T["arrival_wet_floor"]),
                               ("open_water", COL_WATER, T["arrival_open_water"])):
        hv = arrivals.get(cls)
        if hv is None:
            continue
        ax2.axhline(hv, color=colour, lw=0.9, ls="-", alpha=0.9)
        # 1.4.0: in the margin beside the axes (it ran off the frame's edge at 1.3.0)
        ax2.annotate(f"{label} {hv:+.2f} m".replace("-", "\u2212"),
                     xy=(1.0, hv), xycoords=("axes fraction", "data"),
                     xytext=(5, 0), textcoords="offset points", fontsize=8,
                     color=FILM_COL_FLOOR_TEXT if cls == "wet_floor" else colour,
                     va="center", ha="left", annotation_clip=False)
    ax2.axhline(hmax, color="#0b6e8f", lw=0.6, ls="--")
    ax2.fill_between(t, hmax, TRACE_HI_M, color="#e8734a", alpha=0.10)
    ax2.set_ylim(TRACE_LO_M, TRACE_HI_M)
    ax2.set_xlim(t[0], t[-1])
    xlim_full = ax2.get_xlim()
    ax2.set_ylabel(T["hydro_ylabel"], fontsize=9)
    ax2.tick_params(labelsize=9)
    ax2.margins(x=0)
    # The eras head the axes (1.4.0); inside, they crowded the 2021 band.
    era = [ax2.text(t[0], 1.03, T["era_before"],
                    transform=ax2.get_xaxis_transform(), fontsize=9, color="#555", va="bottom"),
           ax2.text(wells_from, 1.03, T["era_wells"], transform=ax2.get_xaxis_transform(),
                    fontsize=9, color="#555", va="bottom"),
           ax2.text(t[len(t) // 40], (hmax + TRACE_HI_M) / 2,
                    T["era_above"],
                    fontsize=8.5, color="#b5532a", va="center")]
    marker = ax2.axvline(t[0], color="#c0504d", lw=1.4)
    # The opening clip's label (1.3.0), in the strip between the map and the hydrograph;
    # blank for the full film.
    clip_txt = axr.text(0.98, 0.275, "", fontsize=16, weight="bold", va="center", ha="right",
                        color=COL_WATER)

    # The caption, reflowed to its box and sized ONCE for its longest form (with the
    # beyond-the-record paragraphs), so it never changes size or re-wraps between frames.
    # The hand line breaks in build_text are joined; paragraph breaks are kept.
    def reflow(block, fs):
        paras = [" ".join(p.split()) for p in block.strip("\n").split("\n\n")]
        return "\n\n".join("\n".join(_wrap(p, fs, 0.33 * FRAME_W)) for p in paras)
    box_h = 0.60 * FRAME_H
    fs_c = CAPTION_PT_MAX
    while fs_c > 7.0:
        full = reflow(caption, fs_c) + "\n\n" + reflow(caption_beyond, fs_c)
        if (full.count("\n") + 1) * 1.4 * fs_c * FRAME_DPI / 72.0 <= box_h:
            break
        fs_c -= 0.25
    cap_now = reflow(caption, fs_c)
    cap_over = cap_now + "\n\n" + reflow(caption_beyond, fs_c)
    # 1.4.0: the caption is drawn line by line in runs, so its colour words carry the map's
    # colours. Redrawn only when the month crosses into or out of the beyond-the-record state.
    import re as _re                                            # noqa: PLC0415
    keys = [("Blue: open water.", COL_WATER, False), ("Yellow: wet floor.", FILM_COL_FLOOR_TEXT, False),
            ("pale orange", "#c0632a", False), (head_b, "#b5532a", True)]
    lh_c = 1.4 * fs_c * FRAME_DPI / 72.0 / (0.60 * FRAME_H)
    cap_art = []

    def draw_caption(block, base):
        for a_ in cap_art:
            a_.remove()
        cap_art.clear()
        cols = [(base, False)] * len(block)
        for key, colour, bold in keys:
            for m_ in _re.finditer(r"\s+".join(map(_re.escape, key.split())), block):
                cols[m_.start():m_.end()] = [(colour, bold)] * (m_.end() - m_.start())
        pos = 0
        for n_l, line in enumerate(block.split("\n")):
            x_, j = 0.0, 0
            while j < len(line):
                k_ = j
                while k_ < len(line) and cols[pos + k_] == cols[pos + j]:
                    k_ += 1
                colour, bold = cols[pos + j]
                run = line[j:k_]
                cap_art.append(axt.text(x_, 1.0 - n_l * lh_c, run, fontsize=fs_c, va="top",
                                        ha="left", color=colour,
                                        weight="bold" if bold else "normal"))
                x_ += _text_w(run, fs_c, bold) / (0.33 * FRAME_W)
                j = k_
            pos += len(line) + 1
    cap_state = [None]

    def frame(i, frac=0.0):
        over = lvl[i] > hmax
        im.set_data(paint(i, frac))
        marker.set_xdata([t[i], t[i]])
        if cap_state[0] != over:
            draw_caption(cap_over if over else cap_now, "#7a2e0e" if over else "#222")
            cap_state[0] = over
        for s_, v in zip(slots, (fmt_mname[i], fmt_year[i], fmt_level[i], fmt_ow[i], fmt_wf[i])):
            s_.set_text(v)
        over_txt.set_text(beyond if over else "")
        fig.canvas.draw()
        return even(np.asarray(fig.canvas.buffer_rgba())[..., :3])

    n = len(level)
    fpm = FILM_FRAMES_PER_MONTH                    # 1.8.0: frames a month (3 -> three seconds a year)
    n_sim = FILM_FPS + n * fpm + 2 * FILM_FPS      # a second on the first month, two on the last
    # Per frame, for the sound track: None under a slide (the ambient bed), else the
    # index of the month the frame shows (the tone). The in-between frames carry their
    # month's index: the sound stays on the month.
    sim_marks = [0] * FILM_FPS + [i for i in range(n) for _ in range(fpm)] + [n - 1] * (2 * FILM_FPS)
    entries, pos = [], 0                           # (title, start frame) for the index
    for title_, fr in seg_before:
        entries.append((title_, pos)); pos += len(fr)
    entries.append((T.f("chapter_film", y0=t[0].year, y1=t[-1].year), pos)); pos += n_sim
    for title_, fr in seg_after:
        entries.append((title_, pos)); pos += len(fr)
    idx, opening, clip = [], [], []
    if presentation:
        # 1.3.0: the opening, a short title page and the last decade, comes before the
        # title-and-contents page. Its length is known before the contents are drawn.
        opening = open_title_slide()
        c0 = int(np.searchsorted(np.array(months), FILM_OPEN_CLIP_START))
        clip = list(range(c0, n))
        n_open = len(opening) + len(clip) * fpm + 2 * FILM_FPS
        # The title page goes first; its length is fixed by its words and the number of
        # entries, not by the times it lists, so the times are known before it is drawn.
        shift = len(index_slide(entries))
        entries = [(e[0], e[1] + n_open + shift) for e in entries]
        idx = index_slide(entries)
        if len(idx) != shift:
            raise RuntimeError("the title page changed length between probe and render")
        entries[:0] = [(T["chapter_opening"], 0),
                       (T.f("chapter_clip", label=T["open_clip_label"], y0=t[c0].year, y1=t[-1].year),
                        len(opening)),
                       (T["chapter_title"], n_open)]
    open_marks = ([None] * len(opening) + [i for i in clip for _ in range(fpm)]
                  + [clip[-1]] * (2 * FILM_FPS)) if clip else []
    marks = (open_marks + [None] * len(idx) + [None] * sum(len(f) for _, f in seg_before)
             + sim_marks + [None] * sum(len(f) for _, f in seg_after))

    target = out_47_lang(OUT_47_PRESENTATION, T.lang) if presentation else OUT_47_FILM
    quality = FILM_QUALITY_PRESENTATION if presentation else FILM_QUALITY_FULL
    import tempfile                                           # noqa: PLC0415
    import time as _time                                      # noqa: PLC0415
    with tempfile.TemporaryDirectory() as td:
        silent = Path(td) / "silent.mp4" if presentation else target
        w = imageio.get_writer(silent, fps=FILM_FPS, codec="libx264", quality=quality,
                               macro_block_size=None)
        n_written = 0

        def put(arrs):
            nonlocal n_written
            for a_ in arrs:
                w.append_data(a_)
                n_written += 1
        if clip:
            put(opening)
            clip_txt.set_text(T["open_clip_label"])
            # 1.4.0: the hydrograph zooms to the clip's years; the eras are off-screen
            ax2.set_xlim(t[clip[0]], t[-1])
            for e_ in era:
                e_.set_visible(False)
            for i in clip:
                for k_ in range(fpm):
                    a = frame(i, k_ / fpm)
                    put([a])
            put([a] * (2 * FILM_FPS))
            clip_txt.set_text("")
            ax2.set_xlim(*xlim_full)
            for e_ in era:
                e_.set_visible(True)
        put(idx)
        for _, fr in seg_before:
            put(fr)
        a = frame(0)
        put([a] * FILM_FPS)
        t0 = _time.time()
        for i in range(n):
            for k_ in range(fpm):
                a = frame(i, k_ / fpm)
                put([a])
                if k_ == 0 and still_month is not None and level["month"].iloc[i] == still_month:
                    still[still_month] = a
            if i % 25 == 0 or i == n - 1:
                progress(i + 1, n, t[i].strftime("%Y-%m"), started=t0)
        print(flush=True)
        put([a] * (2 * FILM_FPS))
        plt.close(fig)
        for _, fr in seg_after:
            put(fr)
        w.close()
        if n_written != len(marks):
            raise RuntimeError(f"wrote {n_written} frames against a plan of {len(marks)}")
        if presentation:
            wav, meta = Path(td) / "track.wav", Path(td) / "chapters.txt"
            if FILM_SOUND_TRACK == "classic":
                track = sound_track(marks, lvl, aw + af, hmax)
            else:
                track = sound_track_warren(marks, lvl, aw, af, months, hmax, arrivals,
                                           wet_pan=wet_pan, P=P_m, PET=PET_m)
            write_wav(wav, track)
            write_chapters(meta, entries, n_written)
            mux(silent, wav, target, meta)
            for title_, f0 in entries:
                info(f"{_fmt_time(f0):>6}  {title_}")
    saved(target.name, f"{n_written / FILM_FPS:.0f} s, {n_written} frames, quality {quality}"
          + (f", with sound and {len(entries)} chapters" if presentation else ""))
    if still:
        m, a = next(iter(still.items()))
        Image.fromarray(a).save(out_47_lang(out_47_still(m), T.lang))
        saved(out_47_lang(out_47_still(m), T.lang).name)
    return 0


# ─────────────────────────────────────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────────────────────────────────────
def main(no_film: bool = False, check_phase27: str | None = None, lang: str = "en") -> int:
    """One language per call: the recurrence and the CSVs are language-free and are written
    identically each time; the words, the still, the caveats file, the free-run chart and the
    presentation cut are the language's. The bare cut is English only."""
    global T
    T = film_text.load(lang, warn=warn)
    banner("47", "The century hindcast film" + (f" — {T.name}" if lang != "en" else ""),
           version=__version__)
    phase(1, "Committed inputs")
    clim = load_climate()
    warren = load_warren()
    wells = load_wells()
    feed = load_feed()

    phase(2, "The recurrence, 1930 on — one warren rule, seeded once")
    level = run_recurrence(clim, warren)
    if check_phase27:
        check_against_phase27(level, Path(check_phase27))

    phase(3, "Calibrating to the well period")
    level = level.merge(observed_median(wells), on="month", how="left")
    cal, stats, qmap = calibrate(level)
    level["median_level_calibrated_m"] = cal
    level["above_fitted_range"] = level["median_level_calibrated_m"] > float(
        feed["fitted_range_m"]["max"])

    phase(4, "Through the two curves")
    ow, wf, floor = decode_cells(feed)
    floor_ha = float(floor.sum()) * 0.01
    level = areas(level, feed, floor_ha)
    plot_free_run(level, stats)
    if T.lang == "en":
        plot_free_run_paper(level, stats)
    DIR_47.mkdir(parents=True, exist_ok=True)
    keep = ["month", "median_level_modelled_m", "median_level_calibrated_m", "n_wells_run",
            "median_level_observed_m", "n_wells_observed", "above_fitted_range", "spin_up",
            "climate_flagged", "open_water_ha", "wet_floor_ha",
            "open_water_ha_raw_level", "wet_floor_ha_raw_level"]
    level[keep].round(3).to_csv(OUT_47_LEVEL_MONTHLY, index=False)
    saved(OUT_47_LEVEL_MONTHLY.name)
    if stats is not None:
        pd.DataFrame([stats]).round(3).to_csv(OUT_47_CALIBRATION, index=False)
        saved(OUT_47_CALIBRATION.name)
        qmap.round(3).to_csv(OUT_47_QUANTILE_MAP, index=False)
        saved(OUT_47_QUANTILE_MAP.name)
    n_over = int(level["above_fitted_range"].sum())
    wettest = level.loc[level["open_water_ha"].idxmax(), "month"]
    result("beyond the fitted range", f"{n_over} of {len(level)} month(s); wettest {wettest} "
                                     f"at {level['open_water_ha'].max():.0f} ha open water")

    r60 = wet_decade_ratio(level)
    result("wet decade", f"{FILM_WET_DECADE}s winter open water {r60:.2f} x the other decades' median")
    write_report_numbers(r60, level, clim)

    step("The level at which each colour arrives on the map")
    arrivals = first_hectare_levels((ow, wf, floor))

    phase(5, "The words")
    thumbs = load_thumbs(floor)
    text = build_text(feed, floor_ha, thumbs, stats, r60)
    write_caveats(*text, feed, arrivals)

    if no_film:
        info("--no-film: the CSVs and the text only")
        done("47")
        return 0

    phase(6, "Rendering — the presentation cut (tracked) and the bare cut")
    try:
        import imageio_ffmpeg                                 # noqa: PLC0415,F401
    except ImportError:
        warn("imageio-ffmpeg is not installed, so no MP4 can be written. "
             "`pip install imageio-ffmpeg` in the project venv; see MACHINE_SETUP.md. "
             "There is no GIF fallback here — the tracked artefact is an MP4.")
        return 1
    rc = render(level, (ow, wf, floor), feed, floor_ha, text, arrivals, presentation=True,
                still_month=wettest, climate=clim)
    if lang == "en":
        rc |= render(level, (ow, wf, floor), feed, floor_ha, text, arrivals, presentation=False)
    done("47")
    return rc


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="The century hindcast film (T-39, D-178)")
    ap.add_argument("--no-film", action="store_true",
                    help="write the CSVs and the frame text, render nothing")
    ap.add_argument("--check-phase27", metavar="CSV", default=None,
                    help="also report this run against a phase 27 *_hindcast_monthly.csv")
    ap.add_argument("--lang", default=film_text.DEFAULT_LANG,
                    choices=list(film_text.LANGS) + ["all"],
                    help="the film's language (1.9.0): en, cy, pl, or all in turn")
    args = ap.parse_args()
    langs = list(film_text.LANGS) if args.lang == "all" else [args.lang]
    rc_all = 0
    for lang_ in langs:
        rc_all |= main(no_film=args.no_film, check_phase27=args.check_phase27, lang=lang_)
    sys.exit(rc_all)
