"""
run_analysis.py — Newborough Warren Groundwater Analysis Pipeline
Interactive orchestrator for the Hollingham (2026) analytical pipeline.

Usage
-----
  python run_analysis.py              # interactive menu
  python run_analysis.py --full       # non-interactive: run all default-tier steps
  python run_analysis.py --full --with-supplementary  # ... plus every opt-in diagnostic step
  python run_analysis.py --full --clusters 5          # set the clustering target K (default 5)
  python run_analysis.py --full --log # ... and record all console output to a log file
  python run_analysis.py --from N     # non-interactive: resume from step N
  python run_analysis.py --viewer     # non-interactive: build scenario viewer only
  python run_analysis.py --greyscale  # non-interactive: convert figures to B&W
  python run_analysis.py --manifest-only  # write outputs/pipeline_manifest.json and exit
  python run_analysis.py --explain     # print the in-app help page and exit
  python run_analysis.py --deps        # print the down-pipeline dependency audit and exit
  python run_analysis.py --paper M     # run only the steps Paper M needs (D-383; tools/paper_route.py)
  python run_analysis.py --paper M --dry-run   # ... print that route and run nothing
                                       # every paper of the series has its route: --paper M|U|1|C|2 (D-384)
  python run_analysis.py --no-colour   # disable coloured output

Pipeline structure
------------------
Step numbering and totals are DERIVED, never hard-typed — every step is
registered once as a Step(script, desc, tier, exec, n_substeps) record
below; "{i}/{total}" is rendered at runtime from enumeration position, and
the committed outputs/pipeline_manifest.json (emitted on every run, or
standalone via --manifest-only) is the citable source for the current
totals. Do not cite a fixed step/phase count in the report, supplement,
or elsewhere in code — cite the manifest.

Each step carries a tier for reporting purposes:
  "A" analytical   — the numbered analytical core (Scripts 01–26 excluding
                      26c, plus 22–24, 26/26b, the Phase 15 steps 32/33/35/
                      36/37/37b, and the Phase 16 steps 34/38).
  "D" display/utility — Scripts 26c, 09f, 09g, 27 only.
  "X" diagnostic   — every other registered step (Phase 14, which runs by
                      default, and the Phase 16 remainder 24b/31/31b, which
                      does not).

There is no separate "analytical headline" count. Every figure the report,
Methods Supplement, readme and index.html quote is a field of the manifest,
computed here from the step table: total_registered, total_phases, the tier
breakdown, and the exec breakdown. The tier and exec breakdowns are two
independent partitions of the SAME registered steps and must never be added
to one another — a sentence of the form "N registered, of which A analytical
plus D display/utility" mixes the axes and will not sum. See the note above
_DOCUMENTED_COUNTS.

  Tier "A" analytical steps are those cited with a reproducible figure or
  number in the main report (for example Script 38: §4.8.3 coast-to-inland
  δ₀; Script 34: §5.7.5 window-sensitivity envelope). Tier "X" steps are
  opt-in diagnostics that appear only in the methods enumeration.

Each step also carries an exec flag: "default" (part of a normal --full
run) or "optin" (runs only with --with-supplementary / the menu option 1
prompt). Adding or removing any step moves the manifest counts on the next
run and trips the document-drift guard in build_manifest(), which names
every field that no longer matches what the documents currently state.

Phases 1–11 produce the main analytical results documented in the report.
Phase 12 runs supplementary diagnostics (Scripts 22–24); Phase 16 runs
further standalone diagnostics (Scripts 24b, 31, 31b, 34, 38) before
greyscale conversion. Phase 13 runs the van Willegen et al. (2025) MSL
analyses — observational 5-year MSL aggregation (Script 26), UKCP18 RCP8.5
climate projections (Script 26b), and report-format figures (Script 26c,
for §4.8.4 and §4.10.1) — paired tools documented in §3.7.5 of the report.
Phase 14 runs the post-review cluster framework diagnostics — the C3
detrend check (Script 28, validating the aquifer-architecture framing
of §5.1) and the within-C3 variance attribution (Script 29, characterising
the spatial structure within C3) and the C4 drainage identifiability
diagnostic (Script 30, testing directly whether C4's low β₃ is a β₂/β₃
degeneracy artefact and finding it is not — the centroid β₃ is cleanly
identified and the low value is real) — documented in §5.1.1 and §4.2.2 of
the report and §S.19 of the Methods Supplement.
Phase 15 is wholly analytical-default (Scripts 32, 33, 35, 36, 37, 37b all
run by default). Phase 16 runs Scripts 34, 38 and 39 by default plus a
supplementary opt-in remainder — Scripts
24b, 31, 31b — which still runs only with --with-supplementary (or the menu
option 1 prompt). Phase 17 runs the synthesis figures (Script 09f, and
Script 09g — the §5.8 mechanism grid + coastal reach,
which reads the 09f reach profile emitted moments earlier in the same pass —
both auto-run as part of a normal full run) and the greyscale figure-conversion
utility (Script 27, which never auto-runs — it's a callable utility step,
run separately via menu option 6 / --greyscale).

Two-pass execution (RECOMMENDED for new datasets)
-------------------------------------------------
Two scripts in Phase 3 use Specific-Yield (Sy) values that are produced
later in the pipeline (Phase 6 / Phase 8):

    09b_scraping_propagation     reads OUT_17_SY_TABLE  (produced by Script 17,
                                  see pipeline_manifest.json for its current step index)
    09d_scenario_comparison      reads INT_WTF_WELL_SY  (produced by Script 18,
                                  see pipeline_manifest.json for its current step index)

On a fresh first-pass full-pipeline run those files do not yet exist,
and Phase 3 falls back to documented Newborough-2026 Sy defaults
(0.20 cluster, 0.30 CEH36) with console warnings. The scientific
analyses themselves are unaffected — these scripts use Sy only for a
volumetric scenario-comparison conversion in their figures.

Script 09f (Phase 17, a display/utility synthesis figure) similarly reads
outputs produced earlier in the SAME pass — Scripts 20, 25, 09d and 10a
(see pipeline_manifest.json for their current step indices). It runs last,
so on a normal full run all of these already exist; only on a partial or
interrupted run does it fall back to documented defaults (centralised in
pipeline_params._DEFAULTS, read via default_value()) with warnings. The
figure it produces re-presents existing modelled fields and adds no new
analysis, so first-pass defaults do not affect any analytical result.
Script 09g (also Phase 17, display/utility) reads the 09f_01 reach profile,
the 10m WMC3 BACI and the 10a clearfell steps, all produced earlier in the
same pass, with the same pipeline_params fallback pattern for partial runs.

Script 10a (D-111, from 2026-09-02) reads OUT_25_CORRECTION_DIAGNOSTIC — the
Script 25 coastal donor — which is produced LATER in the pass, not earlier.
It is the first entry in this note that runs BEFORE its source rather than
after, and the first to reach its source through a shared helper
(clearfell_common.coastal_differential_mm_yr) rather than by naming the path
in the script. `pipeline_lint --check deps` scans the numbered scripts for
path symbols and so does not see this read; it is registered here instead,
and the four differentials have rows in tools/defaults_basis.csv so that
defaults_lint checks the fallbacks against the CSV they mirror.

ON A FIRST PASS THIS MATTERS MORE THAN THE Sy CASES ABOVE. The drift
covariate is part of the published clearfell model, not a figure's
volumetric conversion, so a first pass takes the documented differentials
rather than the run's own. On a complete run — Script 25 having been run at
least once before — the live CSV is read and the defaults are never touched.
A first-pass 10a result is therefore provisional until the pipeline has been
round-tripped, which is the same rule the Sy cases carry, applied to a
number that reaches the headline.

For the most accurate scenario figures on a NEW dataset:

    1. python run_analysis.py --full          # first pass
    2. python run_analysis.py --from 9        # second pass — re-run 09b/09d
                                              # with canonical Sy from 17/18

Or accept the documented fallbacks for the first pass (recommended for
the Newborough dataset where the fallbacks are tuned).
"""

import os as _os

# T-176 / D-227: the ENVIRONMENT is the pipeline's machine, not the host. A host image can set
# MATPLOTLIBRC from outside the repository and silently change how every text-bearing figure is
# rendered — measured 2026-11-07, where a cloud container's /etc/matplotlib/matplotlibrc carried
# `text.hinting: no_hinting`, which utils/render_utils does not override, moving bbox_inches
# extents and so the bytes of every figure. Same code, 19 of 19 inputs at their provenance hashes,
# deterministic across runs, env_audit green — and a figure that did not match the committed one.
# Dropped here, before anything imports matplotlib and before any child process inherits this
# environment, so no host config can reach a committed artefact.
_os.environ.pop("MATPLOTLIBRC", None)

import subprocess
import sys

# ── Run under the project venv, the recorded interpreter (D-155, 2026-09-11) ──
# tools/check_all.sh has done this since its v1.6.0 and run_analysis.py did not,
# so the GATE ran pinned while the PIPELINE ran on whatever `python3` resolved
# to. On 2026-09-11 that cost four failed steps and an hour of misdiagnosis:
# system python has no pyogrio, so geopandas fell back to the fiona engine and
# fiona 1.10 does not list the KML driver (Script 41, DriverError); and its
# matplotlib predates ContourSet becoming a Collection, so QuadContourSet has no
# get_paths (Scripts 20, 37, 37b, AttributeError). Both read as code faults and
# neither was one. env_audit reported "nothing has moved" throughout, because
# env_audit runs inside check_all — inside the venv.
#
# Re-exec rather than warn: a warning printed at the top of a long run is a
# warning nobody reads. NRG_VENV_REEXEC stops a loop if the venv python is
# itself somehow not the venv python.
def _reexec_under_venv() -> None:
    import os
    from pathlib import Path
    if os.environ.get("VIRTUAL_ENV") or os.environ.get("NRG_VENV_REEXEC"):
        return
    venv_py = Path(__file__).resolve().parent / "venv" / "bin" / "python3"
    if not venv_py.exists():
        return
    # 2.23.1: compare the interpreter's PREFIX, not the resolved executable. A venv's python is a
    # symlink to the system python, so the resolved paths are always equal and a bare
    # `python3 run_analysis.py` passed this test while running with the system site-packages:
    # on 2026-10-01 the film step died on "imageio-ffmpeg is not installed" under /usr/bin/python3.
    try:
        if Path(sys.prefix).resolve() == venv_py.parent.parent.resolve():
            return
    except OSError:
        return
    os.environ["NRG_VENV_REEXEC"] = "1"
    print(f"  [venv] re-executing under the recorded interpreter: {venv_py}")
    os.execv(str(venv_py), [str(venv_py), *sys.argv])


_reexec_under_venv()
import textwrap
import datetime
import json
import hashlib
import os
import re
import time
import uuid
from collections import namedtuple
from pathlib import Path

__version__ = "2.69.0"  # 2027-01-02 (changelog 2027-01-02d; SQ-48; Martin, Paper 1 editor chat): Script 58, the wells near Llyn Rhos-Ddu against its gauge and the divide to its south, at the end of Phase 19 after 57 (tier X, opt-in). _DOCUMENTED_COUNTS: total_registered 104 -> 105, by_tier.optin_diagnostic 48 -> 49, by_exec.optin 44 -> 45. Was "2.68.0"  # 2027-01-01 (changelog 2027-01-01zf; SQ-47; Martin, NRG coordinator thread, 21:33 and 21:35 UTC): Script 57, whether the fitted level stood lower in 1989-96 and higher in 2005-09, at the end of Phase 19 after 48z (tier X, opt-in). _DOCUMENTED_COUNTS: total_registered 103 -> 104, by_tier.optin_diagnostic 47 -> 48, by_exec.optin 43 -> 44. Was "2.67.0"  # 2027-01-01 (changelog 2027-01-01ze; SQ-46; Martin, NRG coordinator thread, 21:19 and 21:22 UTC): Script 48z, whether the fitted level's ceiling matters in a drier climate, at the end of Phase 19 after 48y (tier X, opt-in). _DOCUMENTED_COUNTS: total_registered 102 -> 103, by_tier.optin_diagnostic 46 -> 47, by_exec.optin 42 -> 43. Was "2.66.0"  # 2027-01-01 (changelog 2027-01-01y; SQ-45; Martin, NRG coordinator thread, 17:55 and 17:59 UTC): Script 48y, whether a short record predicts a well's mean spring level, at the end of Phase 19 after 31c (tier X, opt-in). _DOCUMENTED_COUNTS: total_registered 101 -> 102, by_tier.optin_diagnostic 45 -> 46, by_exec.optin 41 -> 42. Was "2.65.0"  # 2027-01-01 (changelog 2027-01-01g; SQ-44; Martin, NRG coordinator thread, 14:25 UTC): Script 31c, how firm the first split of the cluster tree is, at the end of Phase 19 after 48x (tier X, opt-in). _DOCUMENTED_COUNTS: total_registered 100 -> 101, by_tier.optin_diagnostic 44 -> 45, by_exec.optin 40 -> 41. Was "2.64.0"  # 2027-01-01 (changelog 2027-01-01f; SQ-43; Martin, NRG coordinator thread, 14:02 and 14:06 UTC): Script 48x, the drainage models scored against a levelled TLM and the usual level, at the end of Phase 19 after 48w (tier X, opt-in). _DOCUMENTED_COUNTS: total_registered 99 -> 100, by_tier.optin_diagnostic 43 -> 44, by_exec.optin 39 -> 40. Was "2.63.0"  # 2027-01-01 (changelog 2027-01-01e; SQ-42; Martin, NRG coordinator thread, 13:58 UTC): Script 48w, the open dune's level on the weather alone, at the end of Phase 19 after 48v (tier X, opt-in). _DOCUMENTED_COUNTS: total_registered 98 -> 99, by_tier.optin_diagnostic 42 -> 43, by_exec.optin 38 -> 39. Was "2.62.0"  # 2027-01-01 (changelog 2027-01-01c; SQ-41; Martin, NRG coordinator thread, 13:28 UTC): Script 48v, the moving fitted level at the wells with a forest link, 1989-96, at the end of Phase 19 after 48u (tier X, opt-in). _DOCUMENTED_COUNTS: total_registered 97 -> 98, by_tier.optin_diagnostic 41 -> 42, by_exec.optin 37 -> 38. Was "2.61.0"  # 2026-12-31 (changelog 2026-12-31k; SQ-39, SQ-40; Martin, NRG coordinator thread, 19:16, 19:44 and 19:53 UTC): Scripts 48t (the 2026 forecast test) and 48u (two learnt models), at the end of Phase 19 after 48s (tier X, opt-in). _DOCUMENTED_COUNTS: total_registered 95 -> 97, by_tier.optin_diagnostic 39 -> 41, by_exec.optin 35 -> 37. Was "2.60.0"  # 2026-12-31 (changelog 2026-12-31i; SQ-38; Martin, NRG coordinator thread, 19:11 and 19:14 UTC): Script 48s, the wells in and beside the block felled in December 2017, at the end of Phase 19 after 48r (tier X, opt-in). _DOCUMENTED_COUNTS: total_registered 94 -> 95, by_tier.optin_diagnostic 38 -> 39, by_exec.optin 34 -> 35. Was "2.59.0"  # 2026-12-31 (changelog 2026-12-31h; SQ-37; Martin, NRG coordinator thread, 16:21 and 18:54 UTC): Script 48r, borrowed coefficients against the distance to the donor, at the end of Phase 19 after 48q (tier X, opt-in). _DOCUMENTED_COUNTS: total_registered 93 -> 94, by_tier.optin_diagnostic 37 -> 38, by_exec.optin 33 -> 34. Was "2.58.0"  # 2026-12-31 (changelog 2026-12-31g; SQ-36; Martin, NRG coordinator thread, 16:06 and 16:10 UTC): Script 48q, Ranwell's seasons on his own gauge's rain, at the end of Phase 19 after 48p (tier X, opt-in). _DOCUMENTED_COUNTS: total_registered 92 -> 93, by_tier.optin_diagnostic 36 -> 37, by_exec.optin 32 -> 33. Was "2.57.0"  # 2026-12-31 (changelog 2026-12-31e; Martin, NRG coordinator thread, 14:05 and 14:09 UTC): Script 48p, the weather of the periods the forecasts are tested on, at the end of Phase 19 after 48o (tier X, opt-in). _DOCUMENTED_COUNTS: total_registered 91 -> 92, by_tier.optin_diagnostic 35 -> 36, by_exec.optin 31 -> 32. Was "2.56.0"  # 2026-12-31 (changelog 2026-12-31a; SQ-35; Martin, NRG coordinator thread, 07:35 and 07:39 UTC): Scripts 47c (depth to water at its wettest and driest, tier D) and 47d (that depth against the Sentinel wet cells, tier A), both default, at the end of Phase 18. _DOCUMENTED_COUNTS: total_registered 89 -> 91, analytical 45 -> 46, display 9 -> 10, by_exec.default 55 -> 57, analytical_phases 17 -> 18. Was "2.55.0"  # 2026-12-30 (changelog 2026-12-30b; SQ-34; Gemini's review sent by Martin, NRG coordinator thread, 23:03 UTC): Script 48o, whether the dome is what moves the balance level and whether its ceiling comes from flooding, at the end of Phase 19 after 48n (tier X, opt-in). _DOCUMENTED_COUNTS: total_registered 88 -> 89, by_tier.optin_diagnostic 34 -> 35, by_exec.optin 30 -> 31. Was "2.54.0"  # 2026-12-30 (changelog 2026-12-30b; SQ-30, SQ-31; Martin, NRG coordinator thread: "We should not be hiding weaknesses, we should be exploring them"): Script 48n, whether the record can tell a moving balance level from a still one, at the end of Phase 19 after 48m (tier X, opt-in). _DOCUMENTED_COUNTS: total_registered 87 -> 88, by_tier.optin_diagnostic 33 -> 34, by_exec.optin 29 -> 30. Was "2.53.0"  # 2026-12-30 (changelog 2026-12-30b; SQ-28, SQ-29; Martin, NRG coordinator thread: "is it a scaling problem, theres a shift but it is relative"): Script 48m, a balance level that carries a share of the dome's movement, at the end of Phase 19 after 48l (tier X, opt-in). _DOCUMENTED_COUNTS: total_registered 86 -> 87, by_tier.optin_diagnostic 32 -> 33, by_exec.optin 28 -> 29. Was "2.52.0"  # 2026-12-30 (changelog 2026-12-30b; SQ-27; Martin, NRG coordinator thread: "Let's use 3 meters instead of 3.7 meters"): Script 48l, Paper M's tests with the fixed floor at 3.0 m, at the end of Phase 19 after 26e (tier X, opt-in). _DOCUMENTED_COUNTS: total_registered 85 -> 86, by_tier.optin_diagnostic 31 -> 32, by_exec.optin 27 -> 28. Was "2.51.0"  # 2026-12-30 (changelog 2026-12-30b; SQ-26; Martin, NRG coordinator thread: "it should be a proper test"): Script 26e, where the 2009 fall started and the 2008 erosion, at the end of Phase 19 after 48k (tier X, opt-in; it reads Scripts 20, 25, 26d, 40 and 50d). _DOCUMENTED_COUNTS: total_registered 84 -> 85, by_tier.optin_diagnostic 30 -> 31, by_exec.optin 26 -> 27. Was "2.50.0"  # 2026-12-30 (changelog 2026-12-30b; SQ-24, SQ-25; Martin 2026-12-30: "we should do a full rain gauge analysis", "we need to use the clan, faglan rainfall throughout the corpus"): Script 48j, the rain gauges against RAF Valley, and Script 48k, the main tests on other rain, at the end of Phase 19 after 48i (tier X, opt-in). _DOCUMENTED_COUNTS: total_registered 82 -> 84, by_tier.optin_diagnostic 28 -> 30, by_exec.optin 24 -> 26; phases unchanged (22). Was "2.49.0"  # 2026-12-30 (changelog 2026-12-30a; SQ-22; Martin 2026-12-30: "Yes, please add them"): Script 48i, the 2005-09 and 1951-53 hindcasts with Pastas's own coefficients, registered at the end of Phase 19 after 48h (tier X, opt-in). _DOCUMENTED_COUNTS: total_registered 81 -> 82, by_tier.optin_diagnostic 27 -> 28, by_exec.optin 23 -> 24; phases unchanged (22). Was "2.48.0"  # 2026-12-29 (changelog 2026-12-29e; D-393; SQ-19, SQ-20; Martin 2026-12-29: "Yes, do the full pipeline run"): Script 48g, the two models under the forest, and Script 48h, a balance level that moves with the weather of the years before, registered at the end of Phase 19 after 48f (tier X, opt-in). _DOCUMENTED_COUNTS: total_registered 79 -> 81, by_tier.optin_diagnostic 25 -> 27, by_exec.optin 21 -> 23; phases unchanged (22). Was "2.47.0"  # 2026-12-29 (changelog 2026-12-29d; SQ-18; Martin 2026-12-29: "Yes, add the new step"): Script 48f, the balance level from the shore inland, registered at the end of Phase 19 after 48e (tier X, opt-in): it reads Scripts 48e and 50b and imports 26d. _DOCUMENTED_COUNTS: total_registered 78 -> 79, by_tier.optin_diagnostic 24 -> 25, by_exec.optin 20 -> 21; phases unchanged (22). Was "2.46.0"  # 2026-12-29 (changelog 2026-12-29d; SQ-14 to SQ-17; Martin 2026-12-29: "Yes, build the one pipeline step covering the one-way flow and the vapor transpiration and lake checks"): Script 48e, the fitted floor as a balance level, registered at the end of Phase 19 after 39d (tier X, opt-in): it reads Scripts 01b and 15. _DOCUMENTED_COUNTS: total_registered 77 -> 78, by_tier.optin_diagnostic 23 -> 24, by_exec.optin 19 -> 20; phases unchanged (22). Was "2.45.0"  # 2026-12-29 (changelog 2026-12-29c; SQ-13; Martin 2026-12-29: "yes, register the 2000 rainfall test and build it", then "yes, approve the rule as written"): Script 39d, the wet run of 1998-2002, registered at the end of Phase 19 after 39c (tier X, opt-in): it reads Scripts 39's, 39b's and 39c's outputs and imports 39, 39b and 39c. _DOCUMENTED_COUNTS: total_registered 76 -> 77, by_tier.optin_diagnostic 22 -> 23, by_exec.optin 18 -> 19; phases unchanged (22). Was "2.44.0"  # 2026-12-29 (changelog 2026-12-29a; SQ-12; Martin 2026-12-29: "But what we haven't done is look at the 1989 to 96 dry spell along with the 2005 to 2009 wet spell to see what there might be"): Script 39c, the two extremes together, registered at the end of Phase 19 after 48d (tier X, opt-in): it reads Scripts 39's and 39b's outputs and imports 39, 39b and 50d. _DOCUMENTED_COUNTS: total_registered 75 -> 76, by_tier.optin_diagnostic 21 -> 22, by_exec.optin 17 -> 18; phases unchanged (22). Was "2.43.0"  # 2026-12-28 (changelog 2026-12-28m; SQ-11; Martin 2026-12-28: "Build the register and check the January 2018 split medians at the 30 wells with records from January 2010 against all 66"): Script 48d, the January 2018 split at the wells read from January 2010, registered at the end of Phase 19 after 39b (tier X, opt-in): it reads Script 48's 48_04, 48_11 and report numbers. _DOCUMENTED_COUNTS: total_registered 74 -> 75, by_tier.optin_diagnostic 20 -> 21, by_exec.optin 16 -> 17; phases unchanged (22). Was "2.42.0"  # 2026-12-28 (changelog 2026-12-28l; SQ-10; Martin 2026-12-28: "register the 2005-09 hindcast and build it"): Script 39b, the 2005-09 hindcast, registered at the end of Phase 19 after 48c (tier X, opt-in): it imports Script 39 and reads its report numbers. _DOCUMENTED_COUNTS: total_registered 73 -> 74, by_tier.optin_diagnostic 19 -> 20, by_exec.optin 15 -> 16; phases unchanged (22). Was "2.41.0"  # 2026-12-28 (changelog 2026-12-28a; Martin's coordinator card Q7 on the Gemini review of PaperM_JoH v1_13: "Add it and build the synthetic test"): Script 48c, the estimator synthetic test, registered at the end of Phase 19 after 48b (tier X, opt-in): it reads Scripts 03 and 48b. _DOCUMENTED_COUNTS: total_registered 72 -> 73, by_tier.optin_diagnostic 18 -> 19, by_exec.optin 14 -> 15; phases unchanged (22). Was "2.40.0"  # 2026-12-27 (D-387; Martin 2026-12-27: "If a script needs a new number, we should not just bury it inside an existing script ... Please separate out the new pasta script from 50E"): Script 48b, the Pastas robustness check (Script 50e 1.4.0's E20 until now), registered at the end of Phase 19 after 50e (tier X, opt-in): it reads Scripts 39, 48 and 50b. _DOCUMENTED_COUNTS: total_registered 71 -> 72, by_tier.optin_diagnostic 17 -> 18, by_exec.optin 13 -> 14; phases unchanged (22). Was "2.39.1"  # 2026-12-24 (Martin's data-licensing card for Script 26's quadrat file, NRG coordinator chat: "Declare it; keep it private"): _FILE_TOKEN reads an .xlsx name in a SCRIPT_LEDGER Consumes cell, so data/Ecohydrology_dataset.xlsx, now named in Script 26's row, is hashed into pipeline_provenance.json from 26's next run and reaches the paper routes' Raw inputs. No other Consumes cell names an .xlsx; no step added; _DOCUMENTED_COUNTS untouched. Was "2.39.0"  # 2026-12-24 (D-383 Note 2026-12-24, "every paper gets its route"; Martin, NRG coordinator chat: "Yes to card 5"): --paper takes every paper of the series (D-384: M, U, 1, C, 2), its choices read from tools/paper_route.PAPERS by _paper_keys(), so a later paper is one row there and nothing here; the banner names the paper and any companion traced with it (Paper 1's SI). No step added; _DOCUMENTED_COUNTS untouched. Was "2.38.1"  # 2026-12-23 (the NRG coordinator chat; Martin: "update run analysis"): step 11's description names the clearfell suite 10a\u201310n, the fourteen sub-scripts run_10_clearfell.SUBSCRIPTS runs (10n was added without the text). Text only. Was "2.38.0"  # 2026-12-23 (D-383 (3); the NRG coordinator chat, closing the paper-route gaps Martin approved): _declared_inputs() reads a SCRIPT_LEDGER Consumes token with a directory and a wildcard as a repo-relative glob and records every file it matches, and a gzipped name (.csv.gz) as itself (until now it resolved as the .csv it does not name, so era5_waves_frontage_hourly.csv.gz and every MIDAS hourly file went unrecorded). A step records the new inputs from its next run; nothing else changes. Was "2.37.0"  # 2026-12-23 (D-383 (2); Martin: "create a decision entry log for the paper-m route and page"): --paper M runs only the steps Paper M's fields, figures and tables need, in pipeline order, then the settle pass; the route is worked out by tools/paper_route.py from the paper's fields, number_fields.csv, table_configs and the recorded provenance, never listed here. --dry-run prints it and runs nothing. A reviewer's route: a ship still runs the full pipeline. No step added; _DOCUMENTED_COUNTS untouched. Was "2.36.0"  # 2026-12-23 (D-383 (7); Martin: "script 47's paper M figures into its own step"; changelog 2026-12-23c): Script 47b registered in Phase 18 before 47 (tier D, default): the hindcast's numbers and paper figure in every full run, no film. _DOCUMENTED_COUNTS: total_registered 70 -> 71, by_tier.display_utility 8 -> 9, by_exec.default 54 -> 55; phases unchanged (22). Was "2.35.0"  # 2026-12-02 (D-359, J-36; Martin: "c4 findings should be a pipeline step"): Script 56 registered in Phase 21 after 54 (tier X, opt-in): forest against warren. _DOCUMENTED_COUNTS: total_registered 69 -> 70, by_tier.optin_diagnostic 16 -> 17, by_exec.optin 12 -> 13; phases unchanged (22); the Phase 21 label names Script 56. Was "2.34.0"  # 2026-11-27 (D-347 (4) Note; Martin "include the numbers, add a pipeline step"): Script 26d registered in Phase 13 after 26c (tier A, default): spring level against the summer minimum that follows it. _DOCUMENTED_COUNTS: total_registered 68 -> 69, by_tier.analytical_toplevel 44 -> 45, by_exec.default 53 -> 54; phases unchanged (22). Was "2.33.2"  # 2026-11-27 (D-348): step text and the default-k prompt say k = 4 (pipeline_params). Was "2.33.1"  # 2026-11-27 (D-347 run): a provenance record whose script no longer exists in src/ is dropped when the file is rewritten (50_record_length.py, split into 50a-e by J-15, was carried forward and went stale when its inputs moved). Was "2.33.0"  # Hollingham (2026) - 2026-11-24 (D-340 draft, Martin: "build it"). A --step run takes its
#   pass token from NRG_RUN_SCOPE_ID when tools/run_scope.py sets it, so a scoped run of several steps is one pass.
# 2.32.0  # Hollingham (2026) - 2026-11-24 (Fable review). After each successful step, record the code
#   that ran (tools/code_signature.py -> outputs/pipeline_code_signatures.json); output_lag 1.2.0 judges by it.
# "2.31.0"  # Hollingham (2026) - 2026-11-24 (J-15, T-208). Script 50 is the suite 50a-50e: five Step rows in
#   Phase 19 in place of one (all tier X, opt-in, Martin 2026-11-24). _DOCUMENTED_COUNTS: total_registered 64 -> 68,
#   by_tier.optin_diagnostic 12 -> 16, by_exec.optin 8 -> 12; total_phases unchanged (22).
# "2.30.0"  # Hollingham (2026) - 2026-11-05. Phase 22: Script 55, the water-balance residual
#   analysis (spec NRG_spec_water_balance_diagnostic_2026-11-04, D2: tier X, opt-in). Two-pass, like 09f: it
#   reads Scripts 18 (per-well Sy, full record and windowed), 48 (the Model A/B split-sample scores) and 39
#   (the CCW series), so it registers after all three and a first run on a clean tree skips the stages whose
#   inputs do not exist yet. Counts 63 -> 64 steps, 21 -> 22 phases, optin_diagnostic 11 -> 12, by_exec.optin
#   7 -> 8. Also T-135: the pipeline claim gate calls doc_lock.touch("pipeline") once it permits the run, so a
#   chat doing nothing but pipeline runs is not flagged STALE while it works (D-300 R4, changelog 2026-11-04g).
# 2.29.0  # Hollingham (2026) - 2026-11-03 (D-296; Martin 2026-11-03 "b"). Step 14b (the bootstrap
#   year-of-crossing) is withdrawn from the report: it stays REGISTERED (no step number moves) but becomes tier X,
#   exec "ondemand", reached only by --step 14b; --full no longer runs it. _DOCUMENTED_COUNTS: analytical_toplevel
#   45 -> 44, optin_diagnostic 10 -> 11, by_exec.default 54 -> 53, by_exec.ondemand 2 -> 3; total unchanged.
# 2.28.0  # Hollingham (2026) - 2026-11-01. Step 14b relabelled for its per-well rewrite (D-294); no step added,
#   removed or re-tiered.
# 2.27.0  # Hollingham (2026) - 2026-10-25. PHASE 21 with Scripts 53 (E14, the forest-side drift in
#   the CCW epoch) and 54 (E15, dry-year hysteresis and the 2006-08 excess), both tier X, opt-in. Counts 61 -> 63
#   steps, 20 -> 21 phases, opt-in diagnostic 8 -> 10, by_exec opt-in 5 -> 7.
# 2.26.0  # Hollingham (2026) - 2026-10-24 (D-275). Script 51 (filling gaps from cluster-mates) registered
#   in a new Phase 20, tier X, opt-in. _DOCUMENTED_COUNTS: total_registered 60 -> 61, total_phases 19 -> 20,
#   optin_diagnostic 7 -> 8, by_exec.optin 4 -> 5.
# 2.25.0  # Hollingham (2026) - 2026-10-13 (Script 47 1.9.0). --film-lang en|cy|pl|all passes the
#   film's language to Script 47 with --hindcast-film; default en, so the registered step is unchanged unless asked.
# 2.24.0  # Hollingham (2026) - 2026-10-10 (spec NRG_spec_parallel_chats_2026-10-10). A run is
#   refused while ANOTHER chat holds the `pipeline` claim (tools/doc_lock.py; this chat's name is
#   NRG_CHAT): two chats changing scripts in one tree produce outputs that match neither. --no-claim
#   skips the check for a single read-only step and is refused with --full and --from.
# 2.23.2  # Hollingham (2026) - 2026-10-02 (D-228). The manifest also carries
#   pipeline_release / pipeline_release_date from config (config.py said it did; it did not).
# 2.23.1  # Hollingham (2026) - 2026-10-02. _reexec_under_venv() compares sys.prefix with the venv, not the
#   resolved executable (a venv python is a symlink to the system one, so that test always passed and a bare
#   `python3 run_analysis.py` ran on the system site-packages; the 2026-10-01 film run failed on it).
# 2.23.0  # Hollingham (2026) - 2026-10-01 (D-222). Script 50 (record length) registered in
#   Phase 19, tier X, opt-in; Phase 19 retitled "Independent Checks of the Per-Well SSM (Scripts 48, 50)".
#   _DOCUMENTED_COUNTS: total_registered 59 -> 60, optin_diagnostic 6 -> 7, by_exec.optin 3 -> 4.
# 2.22.1  # Hollingham (2026) - 2026-09-30. --step KEY prints a note when the bare number
#   is also a different step's index (the 2026-09-29 "--step 38" hand-over ran Script 38 for step 38).
#   No behaviour change; _DOCUMENTED_COUNTS untouched.
# 2.22.0  # Hollingham (2026) - 2026-09-29. THE FULL RUN SETTLES ITSELF (D-212; Martin:
#   "can we fix the second run problem?"). After Phase 17, _settle() reads the provenance the pass
#   just wrote, re-runs the steps whose single-writer inputs a later step of the same pass rewrote
#   (today: run_09_scraping.py and run_10_clearfell.py, which read 10a/20 report numbers that gain
#   rows later in the pass), in pipeline order under the same NRG_RUN_ID, and repeats up to
#   SETTLE_MAX_PASSES until provenance_lint.stale_steps() is empty — the same test the gate applies,
#   so a full run ends with a clean provenance gate by construction. The manual "--from 9" second
#   pass in the docstring is now the fallback for a cycle the settle cannot close. _DOCUMENTED_COUNTS
#   untouched.
# 2.21.1  # Hollingham (2026) - 2026-09-28. Step labels: 11c -> Conclusion 6, 14b -> Conclusion 13 (the Conclusions were renumbered).
# 2.21.0  # 2026-09-27: Script 49 renamed 01b_water_table.py and moved to step 2 of
#   Phase 1, relabelled "Core LCSC Chain and the Water Table" (D-205 extended; spec
#   NRG_spec_water_table_kriged_everywhere rev 2; Martin: "lets call it 01b", "update and start").
#   It needs nothing produced after Script 01, and Scripts 19, 20 and 44 read its outputs in the
#   same run. Phase 20 removed. _DOCUMENTED_COUNTS moves deliberately: total_phases 20->19,
#   analytical_phases 18->17; total_registered (59) and every tier/exec count unchanged.
# v2.20.0  # 2026-09-27: PHASE 20 — Script 49, groundwater flow between the
#   slacks (D-205; Martin: "happy to build and include in the pipeline and the report", "continue
#   with registration"; default, tier A). _DOCUMENTED_COUNTS moves deliberately: total_registered
#   58->59, total_phases 19->20, by_tier.analytical_toplevel 44->45, by_exec.default 53->54,
#   analytical_phases 17->18. Docs citing the totals updated in the same push (pipeline_count_claims
#   rows, "N phases", the Methods Supplement's per-chapter "Step N/59").
# v2.19.0  # 2026-09-24: PHASE 19 — Script 48, the Pastas cross-check of the
#   per-well SSM (Martin: "lets implement the pastas check"; default, tier A, Model A
#   and Model B both compared). _DOCUMENTED_COUNTS moves deliberately: total_registered
#   57->58, total_phases 18->19, by_tier.analytical_toplevel 43->44, by_exec.default
#   52->53, analytical_phases 16->17. Docs citing the totals updated in the same push
#   (pipeline_count_claims.csv rows; the Methods Supplement's per-chapter "Step N/58").
#   New dependency: pastas (with tqdm) — requirements.txt, env_audit LIBRARIES.
# v2.18.0  # 2026-09-17: PHASE 18 — the Sentinel wet-area line
#   REGISTERED (T-40, D-178). Scripts 45 (fit), 46 (feed) and 47 (film, ondemand)
#   join as a new phase, all display tier. _DOCUMENTED_COUNTS moves deliberately:
#   total_registered 54->57, total_phases 17->18, by_tier.display_utility 5->8,
#   by_exec.default 50->52, by_exec.ondemand 1->2. analytical_toplevel (43) and
#   analytical_phases (16) are UNCHANGED — the line is display, not analytical
#   (D-177: an illustration, not a flood map). The five committed data/sentinel/
#   inputs are added to REQUIRED_DATA so input_provenance hashes them; --hindcast-film
#   renders Script 47 on demand. Docs cite total_registered (10 sentences) and
#   by_exec.default (2), updated in the same push; total_phases/analytical_phases
#   are cited nowhere. See working/updates/T40_stage3_design_2026-09-17.md.
# v2.17.0  # 2026-09-11: VENV SELF-GUARD. The orchestrator now
#   re-execs under venv/bin/python3 unless a virtualenv is already active,
#   matching what check_all.sh has done since its v1.6.0. See D-155 and the
#   note beside _reexec_under_venv(). No change to any step or output.
# v2.16.0  # 2026-09-08: Script 44 REGISTERED (tier A, default,
#   Phase 17 after Script 43, whose basins it reads) and Script 43's entry
#   reworded for v2 (D-140 revisited, D-145). Counts move: total_registered
#   53->54, analytical_toplevel 42->43, by_exec.default 50->51, and Phase 17
#   now carries a tier-A step so analytical_phases 15->16. _DOCUMENTED_COUNTS
#   updated with it; the documents quote the manifest.
#   2.15.0 (2026-09-07): inter-step PROVENANCE (S1 spec; D-133
#   extended inward). run_script() now records, per step, into
#   outputs/pipeline_provenance.json: the SHA-256 of every declared input
#   (the SCRIPT_LEDGER Consumes cell, resolved under outputs/ and data/), the
#   SHA-256 of every file under outputs/ the step actually changed or created
#   (measured, not declared), every fallback pipeline_params served during the
#   step (outputs/_run/fallbacks.jsonl), the script's __version__ and the
#   elapsed time. Partial runs update only the steps they ran. Gated by
#   tools/provenance_lint.py: an output produced from an upstream that has
#   since changed, or resting on a documented default, is red with the step
#   to re-run named. No registry change.
#   2.14.0 (2026-09-07): step selection by SCRIPT NUMBER. The
#   step prompt (menu 2/3) and a new --step KEY flag resolve "17", "10a", "43"
#   to the script of that number, "s21" to step index 21, and any filename
#   fragment ("17_wtf") to the unique script it matches; a bare integer that is
#   only a step index still works. The step list prints in columns so it fits a
#   screen — in a tmux session without scrollback the 53-line list hid the
#   prompt (Martin, 2026-09-07). No registry change.
#   2.13.0 (2026-09-07): registration REFUSES an undocumented step
#   (D-144 §4). build_manifest() calls tools/ms_chapters.unmapped_steps(): a
#   registered script with no Methods Supplement chapter heading naming it, or
#   no SCRIPT_LEDGER row, stops the run with the missing item named. The rule
#   "add the chapter" lived in prose and Scripts 40 and 43 were both registered
#   without one; the Supplement now follows the pipeline by refusal. No step or
#   count change, so _DOCUMENTED_COUNTS is untouched.
#   2.12.0 (2026-09-05): run_full_pipeline warns (never blocks)
#   when the checkout is behind its upstream, so a run does not produce
#   committed outputs from stale code (the 2026-09-05 case where a run under
#   an out-of-date run_analysis wrote a manifest a version behind HEAD and
#   the input_provenance recording was silently missed).
#   2.10.0 (2026-09-05): Record input_provenance (SHA-256 +
#   byte length of the REQUIRED_DATA raw inputs) in the manifest on a
#   from-step-1 full run; carry it forward unchanged on --manifest-only and
#   a --from N>1 resume. Gated by tools/input_provenance_lint.py (W132).
#   2.9.0 (2026-09-03): Emit per-step "phase" in the manifest step
#   records (1-based ALL_PHASES position via _PHASE_NUM), so pipeline_manifest.json
#   is the complete committed source for (index, total, phase) per script, consumed
#   by tools/step_number_lint.py to keep the Methods Supplement step/phase numbering
#   in sync with the orchestrator. Additive: no step or phase count change, so
#   _DOCUMENTED_COUNTS and the count/version guards are untouched.
#
# v2.8.0  # 2026-08-31: Sets NRG_RUN_ID at the top of main(), so
#   every subprocess this run launches carries one token identifying the pass.
#   utils/site_observations.py stamps it into pipeline_site_observations.csv,
#   which is RUN-SCOPED: Script 01 resets it to placeholders and seven producers
#   overwrite their own rows, so a producer run OUTSIDE a pass silently makes the
#   file a mixture of two runs. The token has to come from HERE and not from the
#   file: a producer that read the existing token and wrote it back would make a
#   standalone write indistinguishable from an in-run one, which is the whole
#   defect. No step count or phase count changes. See D-101.
#
# v2.7.0  # 2026-08-29: Script 41 registered in Phase 16 (tier A,
#   default). _DOCUMENTED_COUNTS moves deliberately: registered 51 -> 52,
#   analytical top-level 41 -> 42, default 49. Phases unchanged at 17. The
#   version bump is part of the guard (D-088): registering a step without it
#   leaves a stale manifest indistinguishable from a current one.
# v2.6.0  # 2026-08-29: Script 40 registered in Phase 16 (tier A,
#   default). _DOCUMENTED_COUNTS moves deliberately: registered 50 -> 51,
#   analytical top-level 40 -> 41, default 47 -> 48. Phase count unchanged.
#   THIS BUMP IS PART OF A FIX, not bookkeeping. Script 40 was registered earlier
#   the same day WITHOUT bumping this, and a pipeline run from a tree predating
#   the registration then rewrote pipeline_manifest.json back to 50 steps with
#   Script 40 absent. Nothing noticed, because the manifest records
#   pipeline_version and the version had not moved: a stale manifest and a
#   current one were indistinguishable. build_manifest() now warns when it is
#   about to write an OLDER orchestrator version over a newer one, and
#   tools/manifest_lint.py gates the committed manifest against the live
#   orchestrator. Registering a step without bumping this is now a gate failure.
#
# v2.5.0  # 2026-08-21: Script 39 registered in Phase 16 (tier A,
#   default) — the SSM hindcast against the 1989-96 CCW record, the pipeline's
#   first out-of-sample validation. _DOCUMENTED_COUNTS moves deliberately:
#   registered 49 -> 50, analytical top-level 39 -> 40, default 46 -> 47.
#   Phase count unchanged. Script 39 skips cleanly if the CCW raw inputs are
#   absent, so a checkout without them still completes a full run.

ROOT_DIR = Path(__file__).resolve().parent
SRC_DIR  = ROOT_DIR / "src"
DATA_DIR = ROOT_DIR / "data"
OUT_DIR  = ROOT_DIR / "outputs"
# Mirrors utils.paths.pipeline_manifest() — this orchestrator does not import
# utils.paths (it keeps its own copies of the root path constants above), so
# the literal filename is kept in sync with that accessor by hand; both name
# the same physical file, outputs/pipeline_manifest.json.
OUT_MANIFEST = OUT_DIR / "pipeline_manifest.json"

# The manifest is a REGISTRY of what the pipeline contains, written on every run
# and by --manifest-only, so its `generated` field records when the registry was
# emitted and not that anything executed. On 2026-08-28 tools/output_lag.py read
# it as a run log and reported every script current while six sat edited and
# unrun. This is the run log the manifest was never claiming to be: one entry per
# step, written as each finishes, carrying the status the manifest cannot.
OUT_RUN_LOG = OUT_DIR / "pipeline_run_log.json"

# Inter-step provenance (2.15.0). What each step READ (declared, hashed), what it
# WROTE (measured, hashed) and which documented defaults it fell back on. Kept
# apart from the manifest so manifest_lint's contract is untouched.
OUT_PROVENANCE = OUT_DIR / "pipeline_provenance.json"
RUN_SCRATCH    = OUT_DIR / "_run"                      # gitignored
FALLBACK_LOG   = RUN_SCRATCH / "fallbacks.jsonl"       # written by pipeline_params.note_fallback
_PROV_EXCLUDE  = {OUT_RUN_LOG.name, OUT_PROVENANCE.name, "pipeline_manifest.json"}

# ── Console styling (ANSI colour, auto-detected) ──────────────────────────────
# Colour is enabled only when stdout is a real terminal and not disabled via
# the NO_COLOR env var or --no-colour. When output is piped or logged, colour
# is suppressed; the log file is additionally stripped of any escape codes
# (see _AnsiStripper) so logs stay clean even if a child script emits colour.


class _Ansi:
    RESET = "\x1b[0m"; BOLD = "\x1b[1m"; DIM = "\x1b[2m"
    RED = "\x1b[31m"; GREEN = "\x1b[32m"; YELLOW = "\x1b[33m"
    BLUE = "\x1b[34m"; MAGENTA = "\x1b[35m"; CYAN = "\x1b[36m"; GREY = "\x1b[90m"
    BRED = "\x1b[91m"; BGREEN = "\x1b[92m"; BYELLOW = "\x1b[93m"
    BBLUE = "\x1b[94m"; BCYAN = "\x1b[96m"


# Status glyphs (unicode; the pipeline already relies on a UTF-8 console)
GLYPH_OK   = "\u2713"   # ✓
GLYPH_FAIL = "\u2717"   # ✗
GLYPH_RUN  = "\u25b6"   # ▶
GLYPH_WARN = "\u26a0"   # ⚠
GLYPH_INFO = "\u2139"   # ℹ
GLYPH_SKIP = "\u2014"   # —


def _enable_windows_ansi() -> bool:
    """Enable ANSI escape processing on Windows 10+ consoles. No-op elsewhere."""
    if os.name != "nt":
        return True
    try:
        import ctypes
        k = ctypes.windll.kernel32
        h = k.GetStdHandle(-11)
        mode = ctypes.c_uint32()
        if not k.GetConsoleMode(h, ctypes.byref(mode)):
            return False
        k.SetConsoleMode(h, mode.value | 0x0004)  # ENABLE_VIRTUAL_TERMINAL_PROCESSING
        return True
    except Exception:
        return False


def _detect_colour() -> bool:
    if os.environ.get("NO_COLOR"):
        return False
    if os.environ.get("FORCE_COLOR"):
        return True
    try:
        if not sys.stdout.isatty():
            return False
    except Exception:
        return False
    return _enable_windows_ansi()


USE_COLOUR = _detect_colour()


def _init_colour(disable: bool = False) -> None:
    """Recompute colour support (called from main once CLI args are known)."""
    global USE_COLOUR
    USE_COLOUR = False if disable else _detect_colour()


def paint(text: str, *codes: str) -> str:
    """Wrap text in ANSI codes when colour is enabled, else return it plain."""
    if not USE_COLOUR or not codes:
        return text
    return "".join(codes) + text + _Ansi.RESET


def say_ok(msg: str) -> None:
    print("  " + paint(f"{GLYPH_OK} {msg}", _Ansi.GREEN))


def say_warn(msg: str) -> None:
    print("  " + paint(f"{GLYPH_WARN} {msg}", _Ansi.BYELLOW))


def say_err(msg: str) -> None:
    print("  " + paint(f"{GLYPH_FAIL} {msg}", _Ansi.BRED))


def say_info(msg: str) -> None:
    print("  " + paint(f"{GLYPH_INFO} {msg}", _Ansi.GREY))

# ── Phase / step definitions ──────────────────────────────────────────────────
# Every step is registered exactly once as a Step record. No step or phase
# TOTAL is ever typed in source — numbering is rendered at runtime from
# enumeration position over ALL_PHASES (see _build_all_steps() below), and
# outputs/pipeline_manifest.json is the citable artefact for current totals.
#
#   tier: "A" analytical | "D" display/utility | "X" opt-in diagnostic
#   exec: "default" (part of a normal --full run) | "optin" (--with-supplementary
#         only) | "ondemand" (neither; reached only by its own flag). "ondemand"
#         was added 2026-09-09 for 27_greyscale_figures.py, which had carried
#         exec="default" by namedtuple default while five call sites excluded it
#         from --full by name -- a label that said it ran by default when nothing
#         ran it.
#   n_substeps: 1, except the two sub-runner suites (run_09, run_10), whose
#               constituent module counts are read from MODULES / SUBSCRIPTS
#               in run_09_scraping.py / run_10_clearfell.py at manifest-build
#               time — see _substep_count() below.
Step = namedtuple("Step", "script desc tier exec n_substeps extra_args")
Step.__new__.__defaults__ = ("default", 1, ())

PHASE_1 = [
    Step("01_data_prep.py",              "Data preparation",                       "A"),
    Step("01b_water_table.py", "The water table (D-205): ordinary kriging from the dipwells, drift chosen by test, with the sea, the river, Llyn Rhos-Ddu and the ridge well CEH12 as tested boundaries; wet/mean/dry surfaces and kriging SE read by Scripts 19, 20 and 44; flow arrows, radial and coast-normal transects, head against the ground (T-66), the Sentinel check (unconstrained, terrain shadow, floor edge) and the coastal damping check", "A"),
    Step("02_clustering.py",             "Behavioural clustering",                 "A"),
    Step("03_state_space_model.py",      "State-space regression + LCSC",          "A"),
    Step("04_cluster_visualisations.py", "Core cluster visualisation",             "A"),
]
PHASE_2 = [
    Step("05_pearson_affinity.py",  "Pearson membership audit",                    "A"),
    Step("06_pearson_extended.py",  "Pearson extended network integration",        "A"),
]
PHASE_3 = [
    Step("07_spatial_coefficients.py",     "Spatial coefficient mapping",                                          "A"),
    Step("08_model_benchmarking.py",       "Model benchmarking (LCSC vs Traditional)",                             "A"),
    Step("run_09_scraping.py",             "Scraping analysis suite (09a\u201309e)",                               "A"),
    Step("run_10_clearfell.py",            "Clear-fell BACI analysis suite (10a\u201310n)",                        "A"),
    Step("11_forecasting_thresholds.py",   "Forecasting and critical thresholds",                                  "A"),
    Step("11b_spatial_thresholds.py",      "Spatial eco-hydrological threshold maps",                              "A"),
    Step("11c_pflood_achievability.py",    "P_flood achievability categorical map (\u00a75.9 / Conclusion 6)",     "A"),
]
PHASE_4 = [
    Step("00_climate_summary.py",            "Climate summary outputs",                                                    "A"),
    Step("14_climate_projections.py",        "Figure: Climate trajectory projections",                                     "A"),
    Step("14b_year_of_crossing.py",          "Year-of-crossing bootstrap, withdrawn from the report (D-296) \u2014 on demand only, via --step 14b",     "X", "ondemand"),
    Step("12_figure_site_overview.py",       "Figure: DEM site overview",                                                  "A"),
    Step("13_figure_experimental_design.py", "Figure: Experimental design GIS map",                                        "A"),
]
PHASE_5 = [
    Step("15_depth_dependent_pet.py", "Depth-dependent PET analysis", "A"),
]
PHASE_6 = [
    Step("17_wtf_specific_yield.py", "WTF cluster Sy estimation", "A"),
]
PHASE_7 = [
    Step("16_water_bal.py", "Water balance decomposition", "A"),
]
PHASE_8 = [
    Step("18_wtf_spatial.py", "WTF spatial analysis and Sy mapping", "A"),
]
PHASE_9 = [
    Step("19_spatial_groundwater.py", "Spatial groundwater analysis", "A"),
    Step("20_spatial_figures.py",     "Spatial paper figures",        "A"),
]
PHASE_10 = [
    Step("21_forestry_scenarios.py", "Forestry scenarios and management figures", "A"),
]
PHASE_11 = [
    Step("25_coastal_gradient.py",   "Coastal-retreat gradient analysis", "A"),
]
PHASE_12 = [
    Step("22_residual_lag_analysis.py",    "Residual lag structure analysis",     "A"),
    Step("23_ridge_recharge_lag_test.py",  "Ridge recharge lag hypothesis test",  "A"),
    Step("24_residual_seasonality.py",     "Residual seasonality diagnostics",    "A"),
]
PHASE_13 = [
    Step("26_van_willegen_msl.py",              "Van Willegen (2025) 5-year MSL aggregation",                        "A"),
    Step("26b_van_willegen_msl_projections.py", "UKCP18 MSL5 climate projections (Tool B)",                          "A"),
    Step("26c_msl5_report_figures.py",          "MSL5 report-format figures (Figures for \u00a74.8.4 / \u00a74.10.1)", "D"),
    Step("26d_spring_summer_gap.py",            "Spring level against the summer minimum that follows it, from 2010 (D-347 (4))", "A"),
]
PHASE_14 = [
    Step("28_c3_detrend_check.py",         "Cluster framework diagnostic: C3 detrend check (H0)",                                     "X"),
    Step("29_c3_within_variance_check.py", "Cluster framework diagnostic: within-C3 spatial structure",                               "X"),
    Step("30_c4_drainage_identifiability.py", "Cluster framework diagnostic: C4 drainage identifiability (tests \u03b22/\u03b23 separability; reports two sensitivities)", "X"),
]
PHASE_15 = [
    Step("32_differential_movement.py",  "Figure: secular differential water-table drift (report Fig 59)",                                                                        "A"),
    Step("33_envelope_amplification.py", "Figure: climate-swing amplification + drought-floor (report Fig 60)",                                                                    "A"),
    Step("35_per_well_amplification.py", "Figure+table: per-well climate-sensitivity coefficient (Paper 1; co-temporal, SSM-calibrated)",                                          "A"),
    Step("36_absolute_climate_trend.py", "Figure: absolute climate-removed per-well secular trend map (spring CWB detrended)",                                                     "A"),
    Step("37_driver_validation.py",      "Validation: predicted-vs-observed driver-change map (scatter + residual map)",                                                          "A"),
    Step("37b_driver_footing.py",        "Part B: comparative driver footing \u2014 forest \u00b7 scrape \u00b7 coast on common currencies (peak / area-integrated / ecological-threshold)", "A"),
]
PHASE_16 = [
    Step("24b_residual_climatology.py",         "Cluster-stratified residual climatology (supplementary diagnostic)",   "X", "optin"),
    Step("31_cluster_validation.py",            "Independent k=4 partition validation (supplementary diagnostic; D-348)",      "X", "optin"),
    Step("31b_separation_vs_recoverability.py", "Cluster separation vs recoverability (supplementary diagnostic)",      "X", "optin"),
    Step("34_window_sensitivity.py",            "MSL5 two-window sensitivity demonstration figure (\u00a75.7.5)",       "A"),
    Step("38_coastal_transect.py",              "Coast-to-inland MAM transect \u2014 observational delta_0 diagnostic (\u00a75.7)", "A"),
    Step("39_ccw_hindcast.py",                  "SSM hindcast against the 1989\u201396 CCW record \u2014 out-of-sample validation (\u00a75.7.8)", "A"),
    Step("40_shoreline_retreat.py",             "Shoreline retreat from the digitised coastline epochs \u2014 signed shore-normal displacement; WITHHOLDS its own headline until the gate passes (D-085)", "A"),
    Step("41_canopy_cover.py",                  "Canopy and forest-cover texture index from the dated aerial series \u2014 registration fitted from the dipwell placemarks; WITHHOLDS a value whose frame is unregistered. Skips when the imagery is absent, which is its normal state in a clone (D-081)", "A"),
]
PHASE_17 = [
    Step("09f_management_effects.py",  "Figure: management-interventions + coastal-retreat spatial reach (\u00a75.8; two-pass, reads Scripts 20/25/09d/10a)",   "D"),
    Step("09g_mechanism_diagrams.py",  "Figure: mechanism grid + coastal reach (\u00a75.8 conceptual; display only, reads 09f/10m/10a)", "D"),
    Step("27_greyscale_figures.py",    "Greyscale figure conversion (journal-ready B&W) \u2014 on demand only, via --greyscale / --greyscale-full; not part of --full or the opt-in tier", "D", "ondemand"),
    Step("43_ranwell_sites.py",       "Ranwell (1959) Fig 3 water-table sites: hand placement over a georeferenced sketch, height-checked against the DEM, basin-tested; slack floors as a diagnostic layer (W95, D-140 revisited). Skips when Route M's input is absent", "D"),
    Step("44_ranwell_hindcast.py",    "Ranwell's 1951\u201353 readings (recovered from his figures) against the SSM hindcast and the modern water-table surface \u2014 out-of-sample validation fifty-four years before calibration and the climate-corrected level change since 1951 (D-145). Skips when the digitised inputs are absent", "A"),
]
PHASE_18 = [
    Step("45_wet_area_model.py", "The Sentinel-2 wet-area model (D-178): the two curves fitted from the committed scene series, and phase 27's SSM level through them. Display tier — an illustration of the area model, not a flood map (D-177)", "D"),
    Step("46_wet_area_feed.py",  "The public wet-area feed living/wet_area_model.json (D-178, T-36): the curves, the per-cell switching levels and the SSM history the scenario viewer and the film read. Assembles committed products; fits nothing", "D"),
    Step("47b_hindcast_paper.py", "The century hindcast's numbers and paper figure without the film (D-383 (7)): Script 47's free run from 1930, phases 1-4, writing 47_report_numbers.csv and 47_06b_free_run_vs_wells_paper.png inside every full run; renders no frames", "D"),
    Step("47_hindcast_film.py",  "The century hindcast film (T-39, D-178): a free-running SSM from 1930 through the wet-area model, calibrated to the well period. On demand only (--hindcast-film); renders a frame per month and needs ffmpeg, so it is not part of --full", "D", "ondemand"),
    Step("47c_depth_to_water.py", "Depth to the water table at its wettest and driest, the DEM less Script 01b's surfaces with every well level on LiDAR heights, saved on the 10 m Sentinel grid and at 2 m", "D"),
    Step("47d_sentinel_depth.py", "Does the depth to the wettest water table say which slack floors Sentinel-2 has seen wet, and does it do better than the ground alone (SQ-35). Reads Script 47c", "A"),
]

PHASE_19 = [
    Step("48_pastas_crosscheck.py", "Pastas cross-check of the per-well SSM: gain, response time, evaporation factor and base level from an independent transfer-function model on the same monthly record, against Model B (its exact counterpart) and Model A (datum-conditional); the unit conversion verified on SSM-generated wells. Needs pastas (requirements.txt)", "A"),
    # J-15 (T-208, Martin 2026-11-24: "five families", "50a-50e suite", "all stay opt-in"): Script 50 split
    # into five steps, each a script like every other step (Martin 2026-11-12: "treated as the other pipeline
    # steps"). 50a runs first: 50e reads its per-well table and 50c's decision tree reads 50a and 50b.
    Step("50a_record_length.py",    "What the record length decides (D-222): Model A and Model B refitted at every reference well on records of RECLEN_LENGTHS_MONTHS and the full record \u2014 coefficient stability, split-sample forecast and within-record hindcast skill, and the CCW 1989\u201396 hindcast (Script 39's, via utils/hindcast_utils.py) at each length. Opt-in diagnostic", "X", "optin"),
    Step("50b_datum_bases.py",      "Which datum and drainage base the record supports (D-225, D-229, D-286, D-287): Model A refitted at every datum of Script 03's sweep against the CCW and Ranwell hindcasts, the split test and the UKCP18 projection; one base in elevation (E16) and a base per cluster (E17). Opt-in diagnostic", "X", "optin"),
    Step("50c_transfer.py",         "Transfer between wells (T-173, D-268, D-282, D-290): a neighbour's coefficients at a well and the transfer rule, per well or per cluster on both hindcasts (E12), placing a new well from a short record (E12b), and a modern-record calibration at CCW 1989\u201396 (E18); Paper M's decision tree. Opt-in diagnostic", "X", "optin"),
    Step("50d_two_stores.py",       "Two stores and non-climatic change (D-231 to D-236, D-255): two drainage time scales per cluster (E8), a non-climatic change and surface flow (E8b/c), rain event structure (E8d), the felling north of NW9 (E8e), the 2014/15 shore clearance (E8f) and the pre-canopy store (E8g). Opt-in diagnostic", "X", "optin"),
    Step("50e_drier_epochs.py",     "Drier epochs and forcing (D-260, D-261, D-273, D-274, D-292): the forest's forcing (E10), what Ranwell's 1951\u201353 readings need (E11), other evaporation estimates and a recharge break (E13/E13b), and whether the film's correction transfers (E19). Opt-in diagnostic", "X", "optin"),
    # D-387 (Martin 2026-12-27: "If a script needs a new number, we should not just bury it inside an existing
    # script"): the Pastas robustness check, until then Script 50e's E20, is its own step. It reads Scripts 39, 48
    # and 50b, so it runs last in the phase; opt-in like 50b, which it needs.
    Step("48b_pastas_robustness.py", "Paper M's three out-of-sample tests with Pastas's own coefficients, a robustness check (D-387): the 2018 split both ways, the 1989\u201396 hindcast from 1930 and the 2050s/2080s summer fall, Pastas fitted afresh on each window against the fitted-floor model, by a materiality rule fixed before the run. Reads Scripts 39, 48 and 50b. Needs pastas. Opt-in diagnostic", "X", "optin"),
    # Changelog 2026-12-28a (Martin's card Q7 on the Gemini review of PaperM_JoH v1_13: "Add it and build the synthetic
    # test"; CLAUDE.md section 1, a new number gets its own step): it reads Script 48b's observed offset, so it runs
    # after 48b; opt-in like 48b.
    Step("48c_estimator_synthetic.py", "The estimator synthetic test (Gemini M1, SQ-08): head series simulated by the fitted-floor model from known beta_1, beta_2, beta_3 on the real RAF Valley forcing, with AR(1) model error and dipwell reading noise, at record lengths from 24 months to the full record, fitted by OLS on the monthly changes (the paper's estimator) and by Pastas on the levels with AR(1) noise; the bias of each in beta_3 and the response time, judged by a rule fixed before the run. Reads Scripts 03 and 48b. Needs pastas. Opt-in diagnostic", "X", "optin"),
    # Changelog 2026-12-28l (SQ-10; Martin 2026-12-28: "register the 2005-09 hindcast and build it"; CLAUDE.md
    # section 1, a new number gets its own step): it imports Script 39's machinery and reads 39's report numbers (the
    # modern spans), so it runs after 39; opt-in like 48b and 48c, last in the phase.
    Step("39b_hindcast_2005_09.py", "The 2005\u201309 hindcast (SQ-10): the fitted-floor model and the two fixed floors, on the comparison-window coefficients Script 39 uses for 1989\u201396, run from 1930 at equilibrium and scored over 2005-01..2009-12 at the modern wells read then (open ground the headline, forest wells separate), against the modern 84-month spans' bias range by a rule fixed before the run. A test of the model, not of the cause of the high stand. Reads Script 39. Opt-in diagnostic", "X", "optin"),
    # Changelog 2026-12-28m (SQ-11; Martin 2026-12-28: "Build the register and check the January 2018 split medians at
    # the 30 wells with records from January 2010 against all 66"; CLAUDE.md section 1, a new number gets its own
    # step): it reads Script 48's per-well split results and well records, so it runs after 48; opt-in, last in the phase.
    Step("48d_split_early_wells.py", "The January 2018 split at the wells read from January 2010 (SQ-11): Script 48's per-well split NSEs (the TLM, the fixed floor at 3.7 m and at mean high water, the fitted floor, both directions) subset to the reference wells first read on or before RECORD_FIT_START, against all reference wells, by a rule fixed before the run (a median moving more than SPLITEARLY_TOL, the order of the models, the TLM's sign). Nothing is refitted. Reads Script 48. Opt-in diagnostic", "X", "optin"),
    # Changelog 2026-12-29a (SQ-12; Martin 2026-12-29: "what we haven't done is look at the 1989 to 96 dry spell along
    # with the 2005 to 2009 wet spell"; CLAUDE.md section 1, a new number gets its own step): it reads Scripts 39's and
    # 39b's per-well results and imports their functions and Script 50d's two-store form, so it runs after them.
    Step("39c_hindcast_extremes.py", "The two extremes together (SQ-12): at the open-ground wells scored in 1989\u201396 (Script 39) or 2005\u201309 (Script 39b), whether Script 50d's two-store Pastas form, fitted per well on the comparison window and run freely, narrows the fitted floor's error in both periods (config.EXTREMES_NARROW_M); and whether the fitted floor's annual error correlates, in both periods, with Valley rainfall's 1-3 year departures, heavy-rain months or the winter NAO (config.EXTREMES_R_MIN, same sign within each period). Reads Scripts 39 and 39b. Opt-in diagnostic", "X", "optin"),
    Step("39d_hindcast_wet2000.py", "The wet run of 1998\u20132002 (SQ-13): at the open-ground wells scored in 1989\u201396 (Script 39) and 2005\u201309 (Script 39b), whether a slow store fed by the fitted floor's own forcing, its time scale fixed in advance (config.WET2000_TAU_YEARS) and one gain set on 1989\u201396, added to the fitted-floor run from 1930, narrows the 2005\u201309 offset and its decay without spoiling 1989\u201396 or the modern record (config.WET2000_TOL_M). Reads Scripts 39, 39b and 39c. Opt-in diagnostic", "X", "optin"),
    Step("48e_balance_level.py", "The fitted level as the place where inflow equals outflow (SQ-14 to SQ-17): at the 43 open wells, whether the water the fitted-floor model returns below its floor is needed (a one-way floor), can be evapotranspiration charged at full rate when the water is deep (Script 15's fading, and a pooled regression), lies in hollows or where the mapped water table converges, or comes from Llyn Rhos-Ddu at the lake-edge wells; and whether a groundwater dome stretches from the lake into the warren (config.BALANCE_*). Reads Scripts 01b and 15. Opt-in diagnostic", "X", "optin"),
    Step("48f_balance_shore.py", "The fitted level from the shore inland (SQ-18): at the 43 open wells, how far mean high water lies below the fitted level against the distance from the high-water line, whether the floor at mean high water forecasts worse the farther below it lies, and one fixed depth at the median fitted level against 3.7 m (config.BALANCE_SHORE_*). Reads Scripts 48e and 50b. Opt-in diagnostic", "X", "optin"),
    Step("48g_forest.py", "The fitted-level and fixed-floor models under the forest: the split scores by floor at the ten main-forest and five coastal-forest wells, whether each record identifies the drainage, how far the fitted level moves between fits, the reverse run by stand and year, and SQ-19, the level against the open dune before and after the 1993 felling (config.FOREST_*). Reads Scripts 03, 39, 48 and 50. Opt-in diagnostic", "X", "optin"),
    Step("48h_moving_level.py", "A fitted level that moves with the weather of the years before (SQ-20): one sensitivity for the 43 open wells set on 2010-26 and tested on 1989-96 and 2005-09 (config.MOVING_*). Imports 39 and 39b. Opt-in diagnostic", "X", "optin"),
    Step("48i_pastas_past_climates.py", "The 2005-09 and 1951-53 hindcasts with Pastas's own coefficients (SQ-22): fitted on the comparison window, scored on Script 39b's and Script 44's readings and rules, beside the fitted-level and fixed-floor models. Reads Scripts 39, 39b, 44 and 48; imports 48b. Opt-in diagnostic", "X", "optin"),
    Step("48j_rain_gauges.py", "The rain gauges within 30 km against RAF Valley (SQ-24): each one's ratio by period, how well each stands in for Newborough Forest's record, and what the choice is worth in water level. Reads the MIDAS gauge tables and Script 39. Opt-in diagnostic", "X", "optin"),
    Step("48k_rain_check.py", "The main tests on other rain (SQ-25): Scripts 03, 39, 44, 39b and 48 re-run in a working copy on RAF Valley's rain as published and on Cefni reservoir's, every coefficient refitted, beside the warren record's. About 15 minutes. Opt-in diagnostic", "X", "optin"),
    Step("26e_fall_origin.py", "Where the 2009 fall of the water table started (SQ-26): each well's fall on its distance from the shore, the forest edge, the lake, the ridge and a free centre; the order the wells fell in; and whether the 2008 coastal erosion explains it. Reads Scripts 20, 26d and 40. Opt-in diagnostic", "X", "optin"),
    Step("48l_paper_floor.py", "Paper M's tests with its fixed floor at 3.0 m, just below the deepest level read (SQ-27): runs Scripts 03, 39, 44, 39b, 50a, 50b, 48, 08, 50c, 48d, 48e, 48f, 48g, 51, 48b and 48k in a working copy with that one depth changed. Opt-in diagnostic", "X", "optin"),
    Step("48m_dome_level.py", "A fitted level that carries a share of the groundwater dome's own movement (SQ-28, SQ-29): the share set on 2010-26, tested on 1951-53, 1989-96, 2005-09 and the 2018 split; the dome's shape and height measured from the wells; the sustained UKCP18 change with it. Opt-in diagnostic", "X", "optin"),
    Step("48n_level_check.py", "Can the record tell a fitted level that moves from one held still (SQ-30, artificial records), and does the moving level predict two-year blocks left out of the modern record (SQ-31). Reads Script 48m. Opt-in diagnostic", "X", "optin"),
    Step("48o_level_shape.py", "Is it the dome that moves the fitted level or a slow store the wells share, and does the ceiling come from flooding (SQ-34). Reads Script 48m. Opt-in diagnostic", "X", "optin"),
    Step("48p_test_period_weather.py", "The rainfall and PET of each period the forecasts are fitted on or tested against, by year and by summer. Description only. Opt-in diagnostic", "X", "optin"),
    Step("48q_ranwell_rain.py", "Ranwell's seasons of 1951-53 on his own gauge's rain, beside the warren record (SQ-36). Reads Script 44. Opt-in diagnostic", "X", "optin"),
    Step("48r_transfer_distance.py", "Borrowed fitted-level coefficients against the distance to the donor, every open-dune well as a donor (SQ-37). Reads Script 50c. Opt-in diagnostic", "X", "optin"),
    Step("48s_felled_block.py", "The fitted-level model at FE1 to FE4 and LIS1, in and beside the block felled in December 2017, since 2018 (SQ-38). Reads Script 03. Opt-in diagnostic", "X", "optin"),
    Step("48t_forecast_2026.py", "The models fixed at February 2026, run on the weather since and scored on the readings since (SQ-39). Reads Scripts 01, 03 and 39. Opt-in diagnostic", "X", "optin"),
    Step("48u_learnt_models.py", "A lagged-weather regression and an average with random trees, against the fitted-level model (SQ-40). Reads Scripts 01, 03, 39, 39b, 44, 50b and 48t. Opt-in diagnostic", "X", "optin"),
    Step("48v_forest_level.py", "A moving fitted level at the wells with a forest link, run over 1989-96 (SQ-41). Reads Scripts 01, 03, 39, 48m and 48n. Opt-in diagnostic", "X", "optin"),
    Step("48w_weather_level.py", "Open-dune level on the weather alone, from 1931 (SQ-42). Reads Scripts 01, 03 and 48. Opt-in diagnostic", "X", "optin"),
    Step("48x_benchmark_scores.py", "The drainage models scored against a levelled TLM and the usual level (SQ-43). Reads Scripts 01, 03, 08, 39 and 48. Opt-in diagnostic", "X", "optin"),
    Step("31c_tree_order.py", "How firm the first split of the cluster tree is (SQ-44). Reads Scripts 01 and 02. Opt-in diagnostic", "X", "optin"),
    Step("48y_spring_level.py", "Can a short record predict a well's mean spring level (SQ-45). Reads Scripts 01, 03 and 39. Opt-in diagnostic", "X", "optin"),
    Step("48z_ceiling_ahead.py", "Does the fitted level's ceiling matter in a drier climate (SQ-46). Reads Scripts 48m and 48n. Opt-in diagnostic", "X", "optin"),
    Step("57_level_past_periods.py", "Did the fitted level stand lower in 1989-96 and higher in 2005-09 (SQ-47). Reads Scripts 39, 39b and 48m. Opt-in diagnostic", "X", "optin"),
    Step("58_lake_gauge.py", "Do the wells near Llyn Rhos-Ddu stand above the lake, and where is the divide to its south (SQ-48). Reads Scripts 01, 01b and 48e. Opt-in diagnostic", "X", "optin"),
]

PHASE_20 = [
    Step("51_cluster_gap_fill.py",  "Filling gaps in the record from cluster-mates (D-275): the CCW wells clustered on 1989\u201396 alone against the modern clusters; a hold-out test of five donor rules (nearest, best-correlated, nearest cluster-mate, cluster median, and Model A as reference) over an early and a late window, with the rule adopted by a rule fixed before the run; and every well's gaps filled by it, flagged reconstructed and kept out of every other step. Opt-in diagnostic", "X", "optin"),
]

PHASE_21 = [
    Step("53_ccw_forest_drift.py",  "Did the water table near the forest fall through the CCW epoch? (E14): the Script 39 hindcast rebuilt on both coefficient bases, each admitted well's 1989-96 residual slope against its distance to the forest edge, judged by a rule fixed before the run (rank correlation, near against far, leave one out, second basis). Opt-in diagnostic", "X", "optin"),
    Step("54_dry_year_hysteresis.py",  "Does a dry year prime the warren? (E15): the record's dry-to-wet sequences and ordinary wet years, chosen from the climate alone, and the E13 single store's response after each, judged by a rule fixed before the run (replication of the 2006-08 excess after 2022, and sequences against controls). Opt-in diagnostic", "X", "optin"),
    Step("56_forest_warren_divergence.py",  "Forest against warren (J-36, D-359): in which water years one group responded and the other did not - the forest relative to the warren (R1b) and against its own Model B weather prediction (R3), with the Western Dune's forest and open wells as the land-cover control and the wettest windows of P - PET; every number a field (fw_*). Reads Script 22. Opt-in diagnostic", "X", "optin"),
]

PHASE_22 = [
    Step("55_water_balance_drainage.py",  "The water-balance residual analysis: a fourth reading of the loss split (spec NRG_spec_water_balance_diagnostic_2026-11-04). Rainfall less PET with the storage change taken as the water table through Script 18's FIXED per-well Sy, so the remainder is drainage; that residual regressed on head as a line and as a threshold; the winter law used to back ET out of every month and read the drainage share of the annual loss - the Paper M \u00a77.1 basis - with a Sy bracket from a winter joint fit that borrows no Sy at all. Two-pass: reads Scripts 18, 48 and 39. Opt-in diagnostic", "X", "optin"),
]

ALL_PHASES = [
    ("PHASE 1  — Core LCSC Chain and the Water Table",          PHASE_1),
    ("PHASE 2  — Pearson Membership Audit",                     PHASE_2),
    ("PHASE 3  — Model Diagnostics and Intervention Analysis",  PHASE_3),
    ("PHASE 4  — Climate Projections and Figure Generation",    PHASE_4),
    ("PHASE 5  — Depth-Dependent PET Analysis",                 PHASE_5),
    ("PHASE 6  — WTF Cluster Sy Estimation",                    PHASE_6),
    ("PHASE 7  — Water Balance Decomposition",                  PHASE_7),
    ("PHASE 8  — WTF Spatial Analysis and Sy Mapping",          PHASE_8),
    ("PHASE 9  — Spatial Groundwater Analysis",                 PHASE_9),
    ("PHASE 10 — Forestry Scenario Analysis",                   PHASE_10),
    ("PHASE 11 \u2014 Coastal-Retreat Gradient Analysis (Script 25)", PHASE_11),
    ("PHASE 12 \u2014 Supplementary Diagnostics (Scripts 22\u201324)",   PHASE_12),
    ("PHASE 13 \u2014 Van Willegen MSL Analyses (Scripts 26, 26b, 26c)",    PHASE_13),
    ("PHASE 14 \u2014 Cluster Framework Diagnostics (Scripts 28\u201330)",   PHASE_14),
    ("PHASE 15 \u2014 Observed Differential Change, Envelope, and Driver Validation (Scripts 32, 33, 35, 36, 37, 37b)", PHASE_15),
    ("PHASE 16 \u2014 Window Sensitivity, Coastal Transect, and Supplementary Cluster Diagnostics (Scripts 34, 38 default; 24b, 31, 31b opt-in)", PHASE_16),
    ("PHASE 17 \u2014 Synthesis Figures, Greyscale Conversion, and the Ranwell 1951\u201353 Record (Scripts 09f, 09g, 27, 43, 44)",  PHASE_17),
    ("PHASE 18 \u2014 Sentinel Wet-Area Model (Scripts 45, 46; film 47 on demand)",  PHASE_18),
    ("PHASE 19 \u2014 Independent Checks of the Per-Well SSM (Scripts 48, 50)",  PHASE_19),
    ("PHASE 20 \u2014 Filling Gaps from Cluster-Mates (Script 51)",  PHASE_20),
    ("PHASE 21 \u2014 Testing the Departures from the Climate Model (Scripts 53, 54, 56)",  PHASE_21),
    ("PHASE 22 \u2014 The Water-Balance Residual Analysis (Script 55)",  PHASE_22),
]

# Phase number = 1-based position in ALL_PHASES (the orchestrator phase order).
# The single derived source for each step's phase, emitted into the manifest below.
_PHASE_NUM = {label: i for i, (label, _entries) in enumerate(ALL_PHASES, start=1)}

# ── Document-drift guard ─────────────────────────────────────────────────────
# NOTHING here feeds an output. Every count in the manifest is computed from
# ALL_PHASES in build_manifest(). This table records only what the report,
# Methods Supplement, readme.md, PIPELINE_README.md and index.html currently
# STATE, so that changing the step table warns which documents now need
# re-editing, naming the field that moved.
#
# Design note: there is deliberately no single hand-maintained "analytical
# headline" constant. Earlier revisions declared one and it drifted from the
# step table in two ways at once — it was carried across a redefinition of the
# tier categories without re-derivation, and it collided numerically with an
# unrelated count on a different axis, so document sentences mixing the two
# read plausibly and were wrong. Every count below is checked against a value
# recomputed from ALL_PHASES. Documents cite manifest fields; the short-form
# headline is the total registered count.
# 2026-08-21: Script 39 registered (Phase 16, tier A, default). This is a
# DELIBERATE change to the analytical core, so analytical_toplevel and the
# registered total both move; the guard below is what makes that visible rather
# than silent. Script 39 is the first out-of-sample validation of the SSM in
# this pipeline and is cited in the report, which is what puts it in tier A
# rather than among the opt-in diagnostics.
_DOCUMENTED_COUNTS = {
    "total_registered":            105,
    "total_phases":                22,
    "by_tier.analytical_toplevel": 46,
    "by_tier.display_utility":     10,
    "by_tier.optin_diagnostic":    49,
    "by_exec.default":             57,
    "by_exec.optin":                45,
    "by_exec.ondemand":             3,
    "analytical_phases":           18,   # phases carrying >=1 tier-A step; emitted
                                         # for completeness, NOT cited in any document
}

RenderedStep = namedtuple(
    "RenderedStep",
    "index total script desc tier exec n_substeps phase_label extra_args label"
)


def _substep_count(script: str) -> int:
    """Constituent-module count for the two sub-runner suites, read from
    their own MODULES / SUBSCRIPTS registries rather than typed here."""
    try:
        if str(SRC_DIR) not in sys.path:
            sys.path.insert(0, str(SRC_DIR))
        if script == "run_09_scraping.py":
            import run_09_scraping
            return len(run_09_scraping.MODULES)
        if script == "run_10_clearfell.py":
            import run_10_clearfell
            return len(run_10_clearfell.SUBSCRIPTS)
    except Exception:
        pass
    return 1


def _build_all_steps() -> list:
    """Flatten ALL_PHASES into RenderedStep records with runtime-computed
    index/total/label — the single place step numbering is derived."""
    flat = []
    for _phase_label, _phase_entries in ALL_PHASES:
        for _st in _phase_entries:
            flat.append((_phase_label, _st))
    total = len(flat)
    width = len(str(total))
    out = []
    for i, (_phase_label, _st) in enumerate(flat, start=1):
        n_sub = _st.n_substeps
        if _st.script in ("run_09_scraping.py", "run_10_clearfell.py") and n_sub == 1:
            n_sub = _substep_count(_st.script)
        label = f"{i:>{width}}/{total}  {_st.desc}"
        out.append(RenderedStep(i, total, _st.script, _st.desc, _st.tier, _st.exec,
                                 n_sub, _phase_label, list(_st.extra_args), label))
    return out


_ALL_STEPS: list = _build_all_steps()

# Legacy-compatible {index: (script, label, extra_args)} lookup — kept in
# this exact shape because utils/pipeline_deps.py and the menu_run_from() /
# menu_run_single() helpers below consume it directly.
_STEP_MAP: dict[int, tuple[str, str, list]] = {
    rs.index: (rs.script, rs.label, rs.extra_args) for rs in _ALL_STEPS
}
_STEP_BY_SCRIPT: dict[str, "RenderedStep"] = {rs.script: rs for rs in _ALL_STEPS}
_STEPS_BY_PHASE: dict[str, list] = {}
for _rs in _ALL_STEPS:
    _STEPS_BY_PHASE.setdefault(_rs.phase_label, []).append(_rs)


def _compress_ranges(indices: list) -> str:
    """Compress a sorted-or-not list of ints into 'a–b, c, d–e' form."""
    if not indices:
        return ""
    idx = sorted(indices)
    ranges = []
    start = prev = idx[0]
    for n in idx[1:]:
        if n == prev + 1:
            prev = n
            continue
        ranges.append((start, prev))
        start = prev = n
    ranges.append((start, prev))
    return ", ".join(f"{a}" if a == b else f"{a}\u2013{b}" for a, b in ranges)


def _ver_tuple(v: str) -> tuple:
    """Dotted version as a comparable tuple; unparseable parts sort as 0."""
    out = []
    for part in str(v).split("."):
        digits = "".join(ch for ch in part if ch.isdigit())
        out.append(int(digits) if digits else 0)
    return tuple(out)


def _capture_input_provenance() -> dict:
    """SHA-256 + byte length of each authoritative raw input (REQUIRED_DATA),
    keyed by repo-relative path. Recorded on a real from-the-top run so that a
    later edit of the raw record under a corpus of committed outputs is
    detectable (W132). Recorded IN pipeline_manifest.json so it survives a
    checkout, which rewrites mtimes."""
    prov = {}
    for name in REQUIRED_DATA:
        rel = f"data/{name}"
        try:
            b = (DATA_DIR / name).read_bytes()
            prov[rel] = {"sha256": hashlib.sha256(b).hexdigest(), "bytes": len(b)}
        except OSError:
            prov[rel] = {"sha256": None, "bytes": None, "missing": True}
    return prov


def build_manifest(write: bool = True, record_inputs: bool = False) -> dict:
    """Build (and, by default, write) outputs/pipeline_manifest.json — the
    committed, machine-readable source of truth for step/phase totals and
    per-step tags. Also runs the analytical-count drift guard."""
    by_tier = {"analytical_toplevel": 0, "display_utility": 0, "optin_diagnostic": 0}
    by_exec = {"default": 0, "optin": 0, "ondemand": 0}
    steps_out = []
    for rs in _ALL_STEPS:
        if rs.tier == "A":
            by_tier["analytical_toplevel"] += 1
        elif rs.tier == "D":
            by_tier["display_utility"] += 1
        elif rs.tier == "X":
            by_tier["optin_diagnostic"] += 1
        by_exec[rs.exec] = by_exec.get(rs.exec, 0) + 1
        steps_out.append({
            "index": rs.index, "total": rs.total, "script": rs.script,
            "desc": rs.desc, "tier": rs.tier, "exec": rs.exec,
            "phase": _PHASE_NUM[rs.phase_label],
        })
    # Phase counts, derived. total_phases is the citable figure; analytical_phases
    # counts phases carrying at least one tier-"A" step (Phase 14 is all tier X and
    # Phase 17 all tier D, so it is not the same as total_phases).
    analytical_phases = sum(
        1 for _label, _steps in ALL_PHASES if any(s.tier == "A" for s in _steps)
    )
    manifest = {
        "pipeline_version": __version__,
        **_release_fields(),
        "total_registered": len(_ALL_STEPS),
        "total_phases": len(ALL_PHASES),
        "by_tier": by_tier,
        "by_exec": by_exec,
        "analytical_phases": analytical_phases,
        "scraping_substeps": _STEP_BY_SCRIPT["run_09_scraping.py"].n_substeps,
        "clearfell_substeps": _STEP_BY_SCRIPT["run_10_clearfell.py"].n_substeps,
        "generated": datetime.datetime.now().isoformat(timespec="seconds"),
        "steps": steps_out,
    }
    # W132: input-provenance certification. A real from-the-top run records the
    # SHA-256 of each raw input it consumed; every other manifest write (
    # --manifest-only, a --from N>1 resume) carries the prior run's hashes
    # forward, so a registry rewrite neither loses nor falsifies the record.
    if record_inputs:
        manifest["input_provenance"] = _capture_input_provenance()
    else:
        try:
            _prior_ip = json.loads(OUT_MANIFEST.read_text(encoding="utf-8"))
            if "input_provenance" in _prior_ip:
                manifest["input_provenance"] = _prior_ip["input_provenance"]
        except Exception:
            pass
    if write:
        # Refuse to downgrade SILENTLY. A run from a tree older than the one that
        # last wrote this file reverted it to 50 steps on 2026-08-29, dropping a
        # registered script, and nothing noticed until a git status looked odd.
        try:
            prior = json.loads(OUT_MANIFEST.read_text(encoding="utf-8"))
            pv = str(prior.get("pipeline_version", ""))
            if pv and _ver_tuple(pv) > _ver_tuple(__version__):
                print(f"  [WARNING] the manifest on disk was written by orchestrator "
                      f"{pv}, which is NEWER than this one ({__version__}). Writing "
                      f"it anyway would be a DOWNGRADE — check you are on the "
                      f"current tree before trusting the result.")
            elif pv and _ver_tuple(pv) == _ver_tuple(__version__) and \
                    prior.get("total_registered") != manifest["total_registered"]:
                print(f"  [WARNING] same orchestrator version ({pv}) but the step "
                      f"count moved {prior.get('total_registered')} -> "
                      f"{manifest['total_registered']}. Bump __version__ when the "
                      f"registry changes, or a stale manifest cannot be told from "
                      f"a current one.")
        except Exception:
            pass
        OUT_DIR.mkdir(exist_ok=True)
        with open(OUT_MANIFEST, "w", encoding="utf-8") as fh:
            json.dump(manifest, fh, indent=2)
    _check_documented_counts(manifest)
    _check_version_guard()
    _check_ms_chapters(manifest)
    return manifest


def _check_ms_chapters(manifest: dict) -> None:
    """D-144 §4: refuse to register a step the Methods Supplement does not document.

    A pipeline step exists for the reader through its Supplement chapter and its
    SCRIPT_LEDGER row; a step without either is code nobody can trace. This was a
    prose rule and it failed twice (Scripts 40 and 43). The check is derived — the
    chapter map is parsed from the Supplement mirror's headings by
    tools/ms_chapters.py, the same module check_all runs — so a heading renumber
    cannot desynchronise it, and the ledger rule is ledger_lint's own."""
    tools_dir = ROOT_DIR / "tools"
    if str(tools_dir) not in sys.path:
        sys.path.insert(0, str(tools_dir))
    try:
        from ms_chapters import unmapped_steps
    except ImportError as exc:                     # tools/ absent: say so, do not guess
        say_warn(f"ms_chapters unavailable ({exc}); registration not checked against the Supplement")
        return
    faults = unmapped_steps([s["script"] for s in manifest["steps"]])
    if not faults:
        return
    say_err(f"REFUSED: {len(faults)} registered step(s) are undocumented (D-144 §4):")
    for script, why in faults:
        say_info(f"    {script}: {why}")
    say_info("    Write the Methods Supplement chapter and the SCRIPT_LEDGER row, then re-run. "
             "python3 tools/ms_chapters.py shows the same list.")
    sys.exit(2)


def _check_version_guard() -> None:
    """Report the pipeline release this run belongs to.

    The release string in utils.config is a RELEASE identifier and moves only at
    a release; every script, this orchestrator included, carries its own module
    __version__ and bumps on any edit — adding an output to one script bumps that
    script and nothing else. A module version ahead of the release string is
    therefore the normal state between releases and is not reported as a fault.
    Lazy import keeps the orchestrator runnable standalone if utils is
    unavailable.
    """
    try:
        if str(SRC_DIR) not in sys.path:
            sys.path.insert(0, str(SRC_DIR))
        from utils.config import PIPELINE_VERSION as _rel
        from utils.config import PIPELINE_RELEASE_DATE as _rel_date
    except Exception:
        return
    say_info(f"pipeline release {_rel} ({_rel_date}); "
             f"orchestrator module v{__version__}")


def _release_fields() -> dict:
    """2.23.2 (D-228): the release string and its date, from config, for the manifest. Until now
    config.py said build_manifest() stamped them and it did not; the manifest carried only the
    orchestrator's own version."""
    try:
        if str(SRC_DIR) not in sys.path:
            sys.path.insert(0, str(SRC_DIR))
        from utils.config import PIPELINE_VERSION as _rel
        from utils.config import PIPELINE_RELEASE_DATE as _rel_date
        return {"pipeline_release": _rel, "pipeline_release_date": _rel_date}
    except Exception:
        return {}


def _manifest_field(manifest: dict, dotted: str):
    """Fetch a manifest value by dotted key ('by_tier.display_utility')."""
    value = manifest
    for part in dotted.split("."):
        value = value[part]
    return value


def _check_documented_counts(manifest: dict) -> None:
    """Warn for every manifest count that has drifted from what the documents
    currently state (see _DOCUMENTED_COUNTS). Recomputed from the step table on
    every build — no count is ever taken from the table below."""
    drifted = []
    for key, stated in _DOCUMENTED_COUNTS.items():
        try:
            actual = _manifest_field(manifest, key)
        except (KeyError, TypeError):
            drifted.append(f"{key}: no longer present in the manifest")
            continue
        if actual != stated:
            drifted.append(f"{key}: documents say {stated}, manifest now {actual}")
    if not drifted:
        return
    say_warn(
        f"Pipeline counts have drifted from the documents ({len(drifted)} field"
        f"{'s' if len(drifted) != 1 else ''}) \u2014 update the documents and "
        "_DOCUMENTED_COUNTS together:"
    )
    for line in drifted:
        say_info(f"    {line}")
    say_info("    cite outputs/pipeline_manifest.json; never add the tier and "
             "exec breakdowns together.")

# ── Down-pipeline dependency audit (optional helper) ─────────────────────────
# A *down-pipeline* (backward) dependency is a script that READS an output
# produced by a script running at a LATER execution step. On a fresh first
# pass that output does not yet exist, so the reader either falls back (if
# guarded) or fails. The static auditor lives in utils/pipeline_deps.py; the
# hooks below surface it via --deps and via per-step notes in run_script().
# Everything degrades silently if that helper module is not present, so the
# orchestrator runs unchanged without it.

_DEPS_FUNCS = None        # (build, print, notes) once imported, or False if absent
_DEPS_CACHE = None        # cached list of dependency records (built once per run)


def _load_deps_funcs():
    """Lazily import utils.pipeline_deps; return its 3 functions, or None."""
    global _DEPS_FUNCS
    if _DEPS_FUNCS is None:
        try:
            if str(SRC_DIR) not in sys.path:
                sys.path.insert(0, str(SRC_DIR))
            from utils.pipeline_deps import (
                build_dependencies, print_audit, notes_for_step)
            _DEPS_FUNCS = (build_dependencies, print_audit, notes_for_step)
        except Exception:
            _DEPS_FUNCS = False
    return _DEPS_FUNCS or None


def _dependencies():
    """Build (once) and cache the down-pipeline dependency list."""
    global _DEPS_CACHE
    if _DEPS_CACHE is None:
        funcs = _load_deps_funcs()
        if not funcs:
            _DEPS_CACHE = []
        else:
            try:
                # _STEP_MAP is {step: (script, label, extra)} — the auditor
                # accepts it directly, so the report uses true execution-step
                # order rather than script-file numbering.
                _DEPS_CACHE = funcs[0](SRC_DIR, step_map=_STEP_MAP)
            except Exception as exc:
                say_warn(f"dependency audit unavailable: {exc}")
                _DEPS_CACHE = []
    return _DEPS_CACHE


def show_dependency_audit() -> None:
    """Print the full down-pipeline dependency report (used by --deps / menu 'd')."""
    _banner("DOWN-PIPELINE DEPENDENCY AUDIT")
    funcs = _load_deps_funcs()
    if not funcs:
        say_warn("utils/pipeline_deps.py not found — cannot run the audit.")
        say_info("Place pipeline_deps.py in src/utils/ to enable this report.")
        print()
        return
    print()
    funcs[1](_dependencies())   # print_audit
    print()


def _emit_step_dep_notes(label: str) -> None:
    """Emit any down-pipeline dependency warnings relevant to this step."""
    funcs = _load_deps_funcs()
    if not funcs:
        return
    try:
        step = int(label.strip().split("/")[0])
    except (ValueError, IndexError):
        return
    for msg in funcs[2](step, _dependencies()):   # notes_for_step
        say_warn(msg)


# ── Validation checkpoints ────────────────────────────────────────────────────

REQUIRED_DATA = [
    "Newborough_Cleaned_For_Model.csv",
    "RAF_Valley_Climate.csv",
    "well_metadata.csv",          # consolidated; replaced Well_locations_height.csv + well_distance_to_coast.csv
    # The Sentinel wet-area line's committed inputs (T-40, D-178). Externally
    # derived — a re-runner regenerates the scene products from Copernicus via
    # tools/sentinel_wet_floor.py; well_fit / hindcast_monthly are phase-27
    # products. input_provenance hashes all five so a later edit is detectable.
    "sentinel/two_class_series.csv",
    "sentinel/cell_thresholds.npz",
    "sentinel/sentinel_scene_manifest.csv",
    "sentinel/well_fit.csv",
    "sentinel/hindcast_monthly.csv",
]
REQUIRED_PHASE1_OUTPUTS = [
    "01_wells_reference.csv",
    "01_wells_extended.csv",
    "02_cluster_stats.csv",
]
REQUIRED_PHASE3_OUTPUTS = [
    "03_master_data.csv",
    "10_clearfell_baci/10a_01_ancova_comparison_table.csv",
]
REQUIRED_PHASE9_OUTPUTS = [
    "19_spatial_groundwater/scenario_viewer.html",
    "19_spatial_groundwater/19_scenario_summary.csv",
]
REQUIRED_PHASE10_OUTPUTS = [
    "21_forestry_scenarios/21_forestry_01_hydrograph.png",
    "21_forestry_scenarios/21_forestry_02_distributions.png",
    "21_forestry_scenarios/21_forestry_03_scraping_eras.png",
    "21_forestry_scenarios/21_forestry_04_baci_zone_violin.png",
]

# ── Upstream dependency map ──────────────────────────────────────────────────
# Each entry: (step_threshold, required_files, phase_label)
# If the user selects a step >= step_threshold and any required_files are
# missing, a warning is printed before proceeding. This catches the most
# common case: running a mid-pipeline script before the upstream phases
# have produced the intermediate CSVs it needs.

_UPSTREAM_DEPS = [
    (_STEP_BY_SCRIPT["04_cluster_visualisations.py"].index + 1, REQUIRED_PHASE1_OUTPUTS,
     f"Phase 1 (steps {_compress_ranges([rs.index for rs in _STEPS_BY_PHASE[ALL_PHASES[0][0]]])})"),
    (_STEP_BY_SCRIPT["run_10_clearfell.py"].index + 1, REQUIRED_PHASE3_OUTPUTS,
     f"Phase 3 (steps {_compress_ranges([rs.index for rs in _STEPS_BY_PHASE[ALL_PHASES[2][0]]])})"),
]

# Core intermediate: 01_climate.csv is needed by almost every script from
# step 2 onwards. It's the single most common import-time failure when
# running a script before the pipeline has run at all.
_CORE_INTERMEDIATES = [
    "01_climate.csv",
    "01_wells_clean.csv",
]

# Viewer is now generated directly by script 19 — no separate runner needed.
# Kept as a separate menu option to allow rebuilding the viewer without
# re-running the full pipeline (useful after parameter changes in script 19).
VIEWER_SCRIPT = "19_spatial_groundwater.py"
VIEWER_OUTPUT = OUT_DIR / "19_spatial_groundwater" / "scenario_viewer.html"

# ── Low-level helpers ─────────────────────────────────────────────────────────

def _hr(char="─", width=70, colour=None):
    print(paint(char * width, colour) if colour else char * width)

def _banner(title: str, colour: str = None):
    colour = colour or _Ansi.BCYAN
    bar = "═" * 70
    print(paint(bar, colour))
    print("  " + paint(title, colour, _Ansi.BOLD))
    print(paint(bar, colour))

def ensure_paths() -> None:
    if not SRC_DIR.exists():
        raise FileNotFoundError(f"Missing src/ directory: {SRC_DIR}")
    if not DATA_DIR.exists():
        raise FileNotFoundError(f"Missing data/ directory: {DATA_DIR}")
    OUT_DIR.mkdir(exist_ok=True)
    missing = [n for n in REQUIRED_DATA if not (DATA_DIR / n).exists()]
    if missing:
        raise FileNotFoundError("Missing required data files: " + ", ".join(missing))

# ── Console logging (full-pipeline runs) ──────────────────────────────────────
# When enabled, all console output for a full pipeline run is mirrored to a
# log file. The orchestrator's own prints are teed via sys.stdout/sys.stderr;
# child-script output (which writes straight to the terminal file descriptor
# and bypasses a sys.stdout tee) is captured by running each step through
# _run_subprocess(), which pipes the child and re-emits it line-by-line.

_LOG_FH = None
_REAL_STDOUT = None
_REAL_STDERR = None


class _Tee:
    """Write-through stream that mirrors to several underlying streams."""

    def __init__(self, *streams):
        self._streams = streams

    def write(self, data):
        for s in self._streams:
            try:
                s.write(data)
            except Exception:
                pass
        return len(data)

    def flush(self):
        for s in self._streams:
            try:
                s.flush()
            except Exception:
                pass

    def isatty(self):
        return getattr(self._streams[0], "isatty", lambda: False)()

    @property
    def encoding(self):
        return getattr(self._streams[0], "encoding", "utf-8")


_ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")


class _AnsiStripper:
    """Adapter that strips ANSI colour codes before writing to a stream.

    Wrapped around the log file handle so the console can stay colourful
    while the saved log remains plain text.
    """

    def __init__(self, stream):
        self._s = stream

    def write(self, data):
        self._s.write(_ANSI_RE.sub("", data))
        return len(data)

    def flush(self):
        self._s.flush()


def start_logging(path=None):
    """Begin mirroring console output to a log file. Returns the log path."""
    global _LOG_FH, _REAL_STDOUT, _REAL_STDERR
    if _LOG_FH is not None:
        return Path(_LOG_FH.name)
    if path in (None, "AUTO"):
        log_dir = OUT_DIR / "logs"
        log_dir.mkdir(parents=True, exist_ok=True)
        stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        path = log_dir / f"run_{stamp}.log"
    else:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
    _LOG_FH = open(path, "w", encoding="utf-8")
    _REAL_STDOUT, _REAL_STDERR = sys.stdout, sys.stderr
    _log_sink = _AnsiStripper(_LOG_FH)
    sys.stdout = _Tee(_REAL_STDOUT, _log_sink)
    sys.stderr = _Tee(_REAL_STDERR, _log_sink)
    _LOG_FH.write(
        "# Newborough Warren pipeline run log\n"
        f"# Started: {datetime.datetime.now().isoformat(timespec='seconds')}\n"
        f"# Command: {' '.join(sys.argv)}\n\n"
    )
    _LOG_FH.flush()
    print("  " + paint(f"{GLYPH_INFO} Recording console output to: {path}", _Ansi.CYAN))
    return path


def stop_logging():
    """Stop mirroring and close the log file."""
    global _LOG_FH, _REAL_STDOUT, _REAL_STDERR
    if _LOG_FH is None:
        return
    path = Path(_LOG_FH.name)
    print("\n  " + paint(f"{GLYPH_INFO} Console output saved to: {path}", _Ansi.CYAN))
    sys.stdout, sys.stderr = _REAL_STDOUT, _REAL_STDERR
    try:
        _LOG_FH.flush()
        _LOG_FH.close()
    finally:
        _LOG_FH = None
        _REAL_STDOUT = None
        _REAL_STDERR = None


def _prompt_logging():
    """Ask whether to record this full run. Returns log path or None."""
    if _LOG_FH is not None:
        return Path(_LOG_FH.name)
    ans = input("\n  Record full console output to a log file? [y/N] ").strip().lower()
    if ans != "y":
        return None
    custom = input(
        "  Log path (Enter for default outputs/logs/run_<timestamp>.log): "
    ).strip()
    return start_logging(custom or None)


def _run_subprocess(cmd, cwd):
    """Run a child process, teeing its output to the log file when active.

    When logging is off this is identical to the previous
    subprocess.run(..., check=True) behaviour (the child inherits the
    terminal directly). When logging is on, the child is piped and its
    output is re-emitted line-by-line through sys.stdout (the tee), so it
    appears live on screen AND in the log file.
    """
    if _LOG_FH is None:
        subprocess.run(cmd, cwd=cwd, check=True)
        return
    proc = subprocess.Popen(
        cmd, cwd=cwd,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True, bufsize=1,
    )
    assert proc.stdout is not None
    for line in proc.stdout:
        sys.stdout.write(line)
        sys.stdout.flush()
    proc.stdout.close()
    ret = proc.wait()
    if ret != 0:
        raise subprocess.CalledProcessError(ret, cmd)


def _record_run(script_name: str, status: str, seconds: float, label: str) -> None:
    """Append one step's outcome to outputs/pipeline_run_log.json.

    Written AS EACH STEP FINISHES, not at the end, so a run that dies at step 30
    still records the twenty-nine that completed — which is the whole difference
    between this and the manifest's single `generated` stamp.

    Records `status`, so a script that ran and failed is distinguishable from one
    that ran and succeeded. `tools/output_lag.py` needs exactly that: a failed
    step has not produced current outputs however recently it executed.

    Wrapped so that nothing here can stop a pipeline run. A run record is a
    convenience; losing it must never cost an hour of compute.
    """
    try:
        import json as _json
        from datetime import datetime as _dt
        log = {}
        if OUT_RUN_LOG.exists():
            try:
                log = _json.loads(OUT_RUN_LOG.read_text(encoding="utf8"))
            except (ValueError, OSError):
                log = {}
        log.setdefault("scripts", {})[script_name] = {
            "last_run": _dt.now().isoformat(timespec="seconds"),
            "status":   status,
            "seconds":  round(float(seconds), 1),
            "step":     label,
        }
        log["updated"] = _dt.now().isoformat(timespec="seconds")
        OUT_RUN_LOG.parent.mkdir(parents=True, exist_ok=True)
        OUT_RUN_LOG.write_text(_json.dumps(log, indent=1, sort_keys=True) + "\n",
                               encoding="utf8")
    except Exception:                                     # noqa: BLE001
        pass


# ── Inter-step provenance (2.15.0) ───────────────────────────────────────────
# Observed at the orchestrator, not inside the 74 scripts: paths.py is a name
# registry, not an I/O layer, and instrumenting 331 read_csv calls would touch
# every script. Around each step: hash the declared inputs, stat outputs/, run,
# re-stat, hash what changed. Cost is one hash per changed file per step.

def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _snapshot_outputs() -> dict:
    """{repo-relative path: (mtime_ns, size)} for every file under outputs/,
    excluding the run scratch and the three registry/log files."""
    snap = {}
    if not OUT_DIR.is_dir():
        return snap
    for p in OUT_DIR.rglob("*"):
        if not p.is_file() or RUN_SCRATCH in p.parents or p.name in _PROV_EXCLUDE:
            continue
        try:
            st = p.stat()
        except OSError:
            continue
        snap[p.relative_to(ROOT_DIR).as_posix()] = (st.st_mtime_ns, st.st_size)
    return snap


_LEDGER_ROWS_CACHE = None


def _ledger_rows():
    """SCRIPT_LEDGER rows through ledger_lint's own parser (one parser, D-143)."""
    global _LEDGER_ROWS_CACHE
    if _LEDGER_ROWS_CACHE is None:
        try:
            tools_dir = ROOT_DIR / "tools"
            if str(tools_dir) not in sys.path:
                sys.path.insert(0, str(tools_dir))
            from ledger_lint import rows as _rows, LEDGER as _LEDGER
            _LEDGER_ROWS_CACHE = _rows(_LEDGER.read_text(encoding="utf-8"))
        except Exception:
            _LEDGER_ROWS_CACHE = []
    return _LEDGER_ROWS_CACHE


_FILE_TOKEN = re.compile(r"[\w./*?-]+\.(?:csv|json|geojson|kml|kmz|tif|tiff|png|jpg|txt|parquet|xlsx)(?:\.gz)?\b")


def _declared_inputs(script_name: str) -> tuple[dict, list]:
    """Hash the files the ledger says this step consumes. A sub-runner
    (run_NN_*) consumes the union of its NN[a-z] scripts' rows. Returns
    ({repo-relative path: sha256}, [names that resolved nowhere]).
    2.38.0: a token with a directory and a wildcard (data/midas_weather/valley_01145/hourly_weather/*qcv-1_*.csv.gz)
    is a repo-relative glob, and every file it matches is recorded; a gzipped name (.csv.gz) resolves as itself."""
    m = re.match(r"(?:run_)?(\d{1,2})([a-z]?)_", script_name)
    key_num = m.group(1) if m else None
    is_runner = script_name.startswith("run_")
    names, globs = set(), set()
    for r in _ledger_rows():
        rm = re.match(r"(\d{1,2})([a-z]?)_", r["script"])
        if not rm:
            continue
        same = (r["script"] == script_name) or (is_runner and rm.group(1) == key_num and rm.group(2))
        if same and len(r["cells"]) > 3:
            for t in _FILE_TOKEN.findall(r["cells"][3]):
                t = t.strip("*")                    # markdown bold round a name is not a wildcard
                if "/" in t and any(c in t for c in "*?"):
                    globs.add(t)
                else:
                    names.add(Path(t).name)
    found, unresolved = {}, []
    for pat in sorted(globs):
        hits = sorted(p for p in ROOT_DIR.glob(pat) if p.is_file() and RUN_SCRATCH not in p.parents)
        if not hits:
            unresolved.append(pat)
        for p in hits:
            try:
                found[p.relative_to(ROOT_DIR).as_posix()] = _sha256(p)
            except OSError:
                pass
    for name in sorted(names):
        hits = [p for base in (OUT_DIR, DATA_DIR) for p in base.rglob(name)
                if p.is_file() and RUN_SCRATCH not in p.parents]
        if not hits:
            unresolved.append(name)
            continue
        for p in hits[:3]:                          # a name that exists in two places: record both
            try:
                found[p.relative_to(ROOT_DIR).as_posix()] = _sha256(p)
            except OSError:
                pass
    return found, unresolved


def _script_version(script_name: str) -> str | None:
    try:
        m = re.search(r'^__version__\s*=\s*["\']([^"\']+)["\']', (SRC_DIR / script_name).read_text(encoding="utf-8"), re.M)
        return m.group(1) if m else None
    except OSError:
        return None


def _fallback_offset() -> int:
    try:
        return FALLBACK_LOG.stat().st_size if FALLBACK_LOG.exists() else 0
    except OSError:
        return 0


def _fallbacks_since(offset: int) -> list:
    try:
        if not FALLBACK_LOG.exists():
            return []
        with FALLBACK_LOG.open("rb") as fh:
            fh.seek(offset)
            lines = fh.read().decode("utf-8", errors="replace").splitlines()
        out = []
        for ln in lines:
            ln = ln.strip()
            if ln:
                try:
                    out.append(json.loads(ln))
                except ValueError:
                    pass
        return out
    except OSError:
        return []


def _reset_fallback_log() -> None:
    try:
        RUN_SCRATCH.mkdir(parents=True, exist_ok=True)
        FALLBACK_LOG.write_text("", encoding="utf-8")
    except OSError:
        pass


def _record_provenance(script_name: str, record: dict) -> None:
    """Merge one step's record into outputs/pipeline_provenance.json (carrying
    every other step forward). Wrapped: losing the record must never cost a run."""
    try:
        prov = {}
        if OUT_PROVENANCE.exists():
            try:
                prov = json.loads(OUT_PROVENANCE.read_text(encoding="utf-8"))
            except (ValueError, OSError):
                prov = {}
        prov["orchestrator"] = __version__
        prov["generated"] = datetime.datetime.now().isoformat(timespec="seconds")
        prov.setdefault("steps", {})[script_name] = record
        # 2.33.1: a record for a script that no longer exists is history, not provenance
        for _gone in [k for k in prov["steps"] if k.endswith(".py") and not (SRC_DIR / k).exists()]:
            del prov["steps"][_gone]
        OUT_DIR.mkdir(exist_ok=True)
        OUT_PROVENANCE.write_text(json.dumps(prov, indent=1, sort_keys=True), encoding="utf-8")
    except Exception as exc:                        # noqa: BLE001 — never block a run
        say_warn(f"provenance not recorded for {script_name}: {exc}")


def run_script(script_name: str, label: str, extra_args: list = None) -> None:
    script_path = SRC_DIR / script_name
    if not script_path.exists():
        raise FileNotFoundError(f"Script not found: {script_path}")
    step_txt = label.strip()
    print()
    print("  " + paint(f"{GLYPH_RUN} STEP {step_txt}", _Ansi.BBLUE, _Ansi.BOLD))
    print("  " + paint(f"    script: {script_path.name}", _Ansi.GREY))
    print("  " + paint("─" * 66, _Ansi.GREY))
    _emit_step_dep_notes(label)
    cmd = [sys.executable, str(script_path)] + (extra_args or [])
    # provenance: what the step is about to read, and the state of outputs/
    try:
        inputs, unresolved = _declared_inputs(script_name)
        snap0 = _snapshot_outputs()
    except Exception as exc:                        # noqa: BLE001
        say_warn(f"provenance pre-snapshot failed ({exc}); step runs unrecorded")
        inputs, unresolved, snap0 = {}, [], None
    fb0 = _fallback_offset()
    started = datetime.datetime.now().isoformat(timespec="seconds")
    t0 = time.time()
    try:
        _run_subprocess(cmd, cwd=str(ROOT_DIR))
    except Exception:
        print("  " + paint(f"{GLYPH_FAIL} FAILED", _Ansi.BRED, _Ansi.BOLD)
              + paint(f"  ({script_path.name})", _Ansi.GREY))
        _record_run(script_name, "failed", time.time() - t0, step_txt)
        raise
    dt = time.time() - t0
    _record_run(script_name, "ok", dt, step_txt)
    if snap0 is not None:
        try:
            snap1 = _snapshot_outputs()
            changed = [p for p, sig in snap1.items() if snap0.get(p) != sig]
            emitted = {}
            for rel in changed:
                try:
                    emitted[rel] = _sha256(ROOT_DIR / rel)
                except OSError:
                    pass
            fallbacks = _fallbacks_since(fb0)
            _record_provenance(script_name, {
                "version": _script_version(script_name), "started": started,
                "seconds": round(dt, 1), "inputs": inputs, "inputs_unresolved": unresolved,
                "emitted": emitted,
                "fallbacks": [{"key": f.get("key"), "source": f.get("source"),
                               "script": f.get("script")} for f in fallbacks],
            })
            # 2.32.0: the code that ran, so output_lag judges staleness by code rather than clocks (Fable review)
            try:
                sys.path.insert(0, str(ROOT_DIR / "tools"))
                import code_signature
                code_signature.record([script_name])
            except Exception as exc:                # noqa: BLE001 - never block a run
                say_warn(f"code signature not recorded for {script_name}: {exc}")
            note = f"  provenance: {len(inputs)} input(s) hashed, {len(emitted)} file(s) emitted"
            if fallbacks:
                note += paint(f", {len(fallbacks)} FALLBACK(s) served", _Ansi.YELLOW)
            print("  " + paint(note, _Ansi.GREY))
        except Exception as exc:                    # noqa: BLE001
            say_warn(f"provenance post-snapshot failed for {script_name}: {exc}")
    print("  " + paint(f"{GLYPH_OK} done", _Ansi.BGREEN, _Ansi.BOLD)
          + paint(f"  ({dt:0.1f}s)", _Ansi.GREY))

def validate_outputs(required: list, phase_name: str) -> None:
    missing = [n for n in required if not (OUT_DIR / n).exists()]
    if missing:
        raise FileNotFoundError(f"{phase_name} outputs missing: " + ", ".join(missing))
    print()
    say_ok(f"{phase_name} validation passed.")


def warn_missing_upstream(step: int, interactive: bool = True) -> bool:
    """Check for upstream intermediate files and warn if missing.

    Parameters
    ----------
    step : int
        The pipeline step number to check dependencies for.
    interactive : bool
        If True (menu mode), prompt the user to confirm. If False (CLI
        mode), print the warning and return True (proceed with warning).

    Returns True if the user confirms they want to proceed despite warnings,
    or if no warnings are needed. Returns False if the user aborts.
    """
    warnings = []

    # Core intermediates — needed by almost every script from step 2 onwards
    if step >= 2:
        missing_core = [f for f in _CORE_INTERMEDIATES if not (OUT_DIR / f).exists()]
        if missing_core:
            warnings.append(
                f"  Core pipeline intermediates not found:\n"
                f"    {', '.join(missing_core)}\n"
                f"  These are produced by step 1 (01_data_prep.py) and are\n"
                f"  required by nearly every downstream script."
            )

    # Phase-level dependencies
    for threshold, required, phase_label in _UPSTREAM_DEPS:
        if step >= threshold:
            missing = [f for f in required if not (OUT_DIR / f).exists()]
            if missing:
                warnings.append(
                    f"  {phase_label} outputs not found:\n"
                    f"    {', '.join(missing)}"
                )

    if not warnings:
        return True

    _hr("!")
    print("  WARNING: Upstream pipeline outputs are missing.\n")
    for w in warnings:
        print(w)
    print()
    print("  This step depends on these files and will likely fail.")
    print("  If this is your first run on this dataset, run the FULL")
    print("  pipeline first using option 1 of the main menu (or")
    print("  --full from the CLI). Partial runs only work once all")
    print("  upstream phases have completed at least once.")
    _hr("!")

    if not interactive:
        # CLI mode: warn but proceed
        print("  (Proceeding — use --full for a clean run if this fails.)\n")
        return True

    ans = input("\n  Proceed anyway? [y/N] ").strip().lower()
    return ans == "y"

def run_phase(phase_label: str, from_step: int = 1, include_optin: bool = False,
              exclude_scripts: tuple = ()) -> None:
    """Run every registered step in a phase, in enumeration order.

    A step is skipped (with a console note) if: its index is below
    from_step; its exec=="optin" and include_optin is False; or its script
    is named in exclude_scripts (used for Script 27, which never auto-runs
    even though it's tier D like Script 09f — see run_full_pipeline()).
    """
    steps = _STEPS_BY_PHASE.get(phase_label, [])
    print()
    print(paint("━" * 70, _Ansi.CYAN))
    print("  " + paint(phase_label, _Ansi.BCYAN, _Ansi.BOLD))
    print(paint("━" * 70, _Ansi.CYAN))
    for rs in steps:
        if rs.script in exclude_scripts:
            continue
        if rs.exec == "ondemand":
            _od_flag = {"47_hindcast_film.py": "--hindcast-film",
                        "14b_year_of_crossing.py": "--step 14b"}.get(rs.script, "--greyscale")   # 2.29.0
            print("  " + paint(
                f"{GLYPH_SKIP} skip step {rs.label.strip()}  (on demand — use {_od_flag})",
                _Ansi.GREY))
            continue
        if rs.exec == "optin" and not include_optin:
            print("  " + paint(
                f"{GLYPH_SKIP} skip step {rs.label.strip()}  (opt-in — use --with-supplementary)",
                _Ansi.GREY))
            continue
        if rs.index < from_step:
            print("  " + paint(f"{GLYPH_SKIP} skip step {rs.label.strip()}", _Ansi.GREY))
            continue
        run_script(rs.script, rs.label, rs.extra_args)

# ── Pipeline runners ──────────────────────────────────────────────────────────

def _warn_if_stale() -> None:
    """Best-effort, NEVER blocking: warn when this checkout is behind its remote,
    so a run does not silently produce committed outputs from stale pipeline code.
    On 2026-09-05 a run under an out-of-date run_analysis wrote a manifest a
    version behind HEAD and the input_provenance recording (W132) was missed. A
    short quiet fetch refreshes the remote view; anything that fails here
    (offline, no upstream, not a work tree, no git) is ignored."""
    import subprocess
    def _git(*a, timeout=10):
        return subprocess.run(["git", "-C", str(ROOT_DIR), *a],
                              capture_output=True, text=True, timeout=timeout)
    try:
        if _git("rev-parse", "--is-inside-work-tree").stdout.strip() != "true":
            return
        try:
            _git("fetch", "--quiet", timeout=12)
        except Exception:
            pass
        up = _git("rev-parse", "--abbrev-ref", "--symbolic-full-name",
                  "@{u}").stdout.strip()
        if not up:
            return
        behind = _git("rev-list", "--count", "HEAD..%s" % up).stdout.strip()
        if behind.isdigit() and int(behind) > 0:
            say_warn("this checkout is %s commit(s) BEHIND %s - pull before a run "
                     "you intend to commit, or the outputs and manifest will be "
                     "produced from stale code (running run_analysis %s)."
                     % (behind, up, __version__))
    except Exception:
        pass


SETTLE_MAX_PASSES = 2   # re-run passes after the main pass; a third would be a design fault, not a settle


def _settle(t_start: float) -> None:
    """The settle pass (2.22.0, D-212). Some steps read files that a LATER step of the
    same pass rewrites (10a reads Script 20's report numbers through a guarded fallback,
    09/10 consolidate after 10a wrote); their outputs were computed from the previous
    run's copy, and provenance_lint gates on exactly that. Rather than a second full run
    by hand, the run reads the provenance it just wrote, re-runs the steps of THIS pass
    whose single-writer inputs have since changed — in pipeline order, under the same
    run token — and repeats until nothing is stale or SETTLE_MAX_PASSES is spent. On a
    normal day nothing is stale and this prints one line. The test is
    provenance_lint.stale_steps(), so the run and the gate cannot disagree."""
    try:
        sys.path.insert(0, str(ROOT_DIR / "tools"))
        import provenance_lint as _pl  # noqa: E402
    except Exception as exc:                        # noqa: BLE001
        say_warn(f"settle pass skipped: provenance_lint not importable ({exc})")
        return
    ran_this_pass = {rs.script for rs in _ALL_STEPS}
    started_after = datetime.datetime.fromtimestamp(t_start).isoformat(timespec="seconds")
    for n in range(1, SETTLE_MAX_PASSES + 1):
        try:
            prov = json.loads(OUT_PROVENANCE.read_text(encoding="utf-8"))
        except Exception as exc:                    # noqa: BLE001
            say_warn(f"settle pass skipped: cannot read {OUT_PROVENANCE.name} ({exc})")
            return
        this_pass = {sc for sc, rec in prov.get("steps", {}).items()
                     if sc in ran_this_pass and str(rec.get("started", "")) >= started_after}
        stale = _pl.stale_steps(prov, lambda rel: _sha256(ROOT_DIR / rel) if (ROOT_DIR / rel).exists() else None,
                                only=this_pass)
        if not stale:
            print()
            say_ok(f"settle pass {n}: every step's inputs are as it read them — nothing to re-run")
            return
        order = [rs for rs in _ALL_STEPS if rs.script in stale]
        print()
        _banner(f"SETTLE PASS {n}  \u00b7  {len(order)} step(s) read a file a later step rewrote", _Ansi.BCYAN)
        for rs in order:
            say_info(f"{rs.script}: " + ", ".join(Path(r).name for r in stale[rs.script]))
        for rs in order:
            run_script(rs.script, rs.label, rs.extra_args)
    prov = json.loads(OUT_PROVENANCE.read_text(encoding="utf-8"))
    left = _pl.stale_steps(prov, lambda rel: _sha256(ROOT_DIR / rel) if (ROOT_DIR / rel).exists() else None,
                           only=this_pass)
    if left:
        say_warn(f"still stale after {SETTLE_MAX_PASSES} settle pass(es) — a cycle the settle cannot "
                 f"close, provenance_lint will say which: {', '.join(sorted(left))}")
    else:
        say_ok(f"settled after {SETTLE_MAX_PASSES} pass(es)")


def run_full_pipeline(from_step: int = 1, include_supplementary: bool = False) -> None:
    _warn_if_stale()
    ensure_paths()
    _reset_fallback_log()
    build_manifest(write=True, record_inputs=(from_step == 1))
    _t_start = time.time()

    _PHASE17_LABEL = ALL_PHASES[-1][0]
    for phase_label, _phase_entries in ALL_PHASES:
        if phase_label == _PHASE17_LABEL:
            continue  # handled below — 09f auto-runs, greyscale never does
        run_phase(phase_label, from_step, include_optin=include_supplementary)
        # Post-phase validation checkpoints, keyed off a specific step's
        # script name (not a typed step number) so they track automatically
        # if a phase's step range shifts.
        if phase_label == ALL_PHASES[0][0] and from_step <= _STEP_BY_SCRIPT["04_cluster_visualisations.py"].index:
            validate_outputs(REQUIRED_PHASE1_OUTPUTS, "Phase 1")
        if phase_label == ALL_PHASES[2][0] and from_step <= _STEP_BY_SCRIPT["run_10_clearfell.py"].index:
            validate_outputs(REQUIRED_PHASE3_OUTPUTS, "Phase 3")
        if phase_label == ALL_PHASES[8][0] and from_step <= _STEP_BY_SCRIPT["20_spatial_figures.py"].index:
            # Derived from the step table rather than hard-typed, so it
            # survives phase reordering.
            validate_outputs(REQUIRED_PHASE9_OUTPUTS, "Phase 9")
        if phase_label == ALL_PHASES[9][0]:
            validate_outputs(REQUIRED_PHASE10_OUTPUTS, "Phase 10")

    # Phase 17 — the synthesis figure (Script 09f) auto-runs as part of a
    # normal full run (its upstream inputs already exist by this point in
    # the pass); greyscale (Script 27) never auto-runs — it's invoked on
    # demand via run_greyscale() (menu option 6 / --greyscale).
    run_phase(_PHASE17_LABEL, from_step, include_optin=include_supplementary,
              exclude_scripts=("27_greyscale_figures.py",))
    _settle(_t_start)

    executed = [rs.index for rs in _ALL_STEPS
                if rs.index >= from_step
                and rs.script != "27_greyscale_figures.py"
                and (rs.exec == "default" or include_supplementary)]
    last_step = max(executed) if executed else from_step - 1

    _elapsed = (time.time() - _t_start) / 60.0
    print()
    _banner(f"PIPELINE COMPLETE  \u00b7  steps 1\u2013{last_step} written to outputs/", _Ansi.BGREEN)
    optin_steps = [rs for rs in _ALL_STEPS if rs.exec == "optin"]
    if not include_supplementary and optin_steps:
        idx_range = _compress_ranges([rs.index for rs in optin_steps])
        scripts = ", ".join(rs.script for rs in optin_steps)
        say_info(f"opt-in diagnostics (steps {idx_range}: {scripts}) NOT run "
                 "\u2014 add --with-supplementary (or choose it in menu option 1) to include them")
    _grey = _STEP_BY_SCRIPT["27_greyscale_figures.py"]
    say_info(f"greyscale (step {_grey.index}) runs separately (menu option 6 / --greyscale)")
    say_info(f"pipeline_manifest.json written to {OUT_MANIFEST}")
    say_info(f"total run time: {_elapsed:0.1f} min")

def _paper_keys() -> list[str]:
    """2.39.0 (D-383 Note 2026-12-24): the papers that have a route are tools/paper_route.py's PAPERS table, in series
    order (D-384) - one row there is one more paper here; nothing is listed in this file."""
    sys.path.insert(0, str(ROOT_DIR / "tools"))
    import paper_route as _pr  # noqa: E402
    return list(_pr.SERIES)


def run_paper_route(key: str, dry_run: bool = False) -> None:
    """2.37.0 (D-383 (2)): run only the steps a paper needs. The list comes from tools/paper_route.py, which derives it
    from the paper's fields, figures and tables and the recorded provenance (their writers, then those steps' upstream
    closure through their declared inputs); nothing is listed here. Steps run in pipeline order through run_script, so
    provenance and code signatures are recorded as in a full run, then the settle pass re-runs any route step that read
    a file a later route step rewrote. A reviewer's route: the run-scoped checks still want a full run (CLAUDE.md 4d)."""
    sys.path.insert(0, str(ROOT_DIR / "tools"))
    import paper_route as _pr  # noqa: E402
    tr = _pr.trace(key)
    if tr["faults"]:
        for x in tr["faults"]:
            say_err(f"paper route: {x}")
        raise RuntimeError(f"the Paper {key} route is incomplete (python3 tools/paper_route.py --paper {key} --list)")
    unknown = [s for s in tr["route"] if s not in _STEP_BY_SCRIPT]
    if unknown:
        raise RuntimeError(f"paper route names unregistered step(s): {', '.join(unknown)}")
    order = sorted((_STEP_BY_SCRIPT[s] for s in tr["route"]), key=lambda rs: rs.index)
    _banner(f"PAPER {key} ROUTE  \u00b7  {len(order)} of {len(_ALL_STEPS)} registered steps "
            f"({' + '.join(d.name for d in tr.get('docs', [tr['doc']]))})")
    for rs in order:
        d = tr["direct"].get(rs.script)
        why = (f"{d['fields']} field(s) " + " ".join(d["figures"] + d["tables"])).strip() if d else "upstream"
        print(f"  {rs.index:>3}  {rs.script:40s} {why}")
    if dry_run:
        say_info("--dry-run: nothing was run")
        return
    say_warn("a reviewer's route: a ship still runs --full --with-supplementary (D-383 (2))")
    ensure_paths()
    _reset_fallback_log()
    _t_start = time.time()
    for rs in order:
        run_script(rs.script, rs.label, rs.extra_args)
    _settle(_t_start)
    say_ok(f"Paper {key} route complete ({(time.time() - _t_start) / 60.0:0.1f} min); "
           f"check it with: python3 tools/paper_route.py --paper {key} --verify")


def build_viewer() -> None:
    """Run script 19 to generate the self-contained scenario viewer HTML."""
    print()
    _hr()
    print("  Hydrological Scenario Viewer")
    _hr()
    print()

    script_path = SRC_DIR / VIEWER_SCRIPT
    status = "found" if script_path.exists() else "NOT FOUND"
    print(f"  This will run: {VIEWER_SCRIPT}  [{status}]")
    print()

    if not script_path.exists():
        say_err(f"Script not found: {script_path}")
        return

    # Script 19 needs all upstream Phase 1-8 outputs to exist.
    if not warn_missing_upstream(_STEP_BY_SCRIPT[VIEWER_SCRIPT].index):
        print("  Aborted.")
        return

    print(f"  Running {VIEWER_SCRIPT} ...")
    subprocess.run(
        [sys.executable, str(script_path)],
        cwd=str(ROOT_DIR), check=True,
    )

    if VIEWER_OUTPUT.exists():
        size_kb = VIEWER_OUTPUT.stat().st_size / 1024
        say_ok(f"Viewer ready: {VIEWER_OUTPUT}")
        print(paint(f"       File size: {size_kb:.1f} KB", _Ansi.GREY))
        print(paint("       Open in any browser — no server required.", _Ansi.GREY))
    else:
        say_warn(f"Viewer not found at expected path: {VIEWER_OUTPUT}")

# ── Interactive menu ──────────────────────────────────────────────────────────

def _intro_block() -> str:
    lines = [
        "88-dipwell network · Newborough Warren NNR (Isle of Anglesey SAC)",
        "Monitoring 2005–2026 · State-space model (β₁ recharge, β₂ draw, β₃ drainage)",
        "Five hydrogeological clusters C1–C5 · Ward's-linkage hierarchical clustering",
        "Hollingham (2026)",
    ]
    return "\n".join("  " + ln for ln in lines)


def render_menu() -> str:
    num  = lambda s: paint(s, _Ansi.BCYAN, _Ansi.BOLD)
    grp  = lambda s: paint(s, _Ansi.BOLD)
    hint = lambda s: s
    rule = "─" * 70
    _default_idx = [rs.index for rs in _ALL_STEPS if rs.exec == "default"
                     and rs.script != "27_greyscale_figures.py"]
    _optin_idx   = [rs.index for rs in _ALL_STEPS if rs.exec == "optin"]
    _phase12_idx = [rs.index for rs in _STEPS_BY_PHASE[ALL_PHASES[11][0]]]
    out = [
        "",
        hint("  First run / new dataset → option 1 (full pipeline). For canonical"),
        hint("  scenario figures, run the full pipeline twice. Options 2–6 require the"),
        hint("  full pipeline to have completed at least once."),
        "",
        "  " + rule,
        "  " + grp("RUN"),
        f"    {num('1')}   Full pipeline             " + hint(
            f"steps {_compress_ranges(_default_idx)} "
            f"(+{_compress_ranges(_optin_idx)} opt-in) · run twice for new data"),
        f"    {num('2')}   Resume from a step        " + hint("pick up mid-pipeline"),
        f"    {num('3')}   Run a single step",
        "",
        "  " + grp("TOOLS"),
        f"    {num('4')}   Build scenario viewer     " + hint("standalone HTML"),
        f"    {num('5')}   Supplementary diagnostics " + hint(
            f"steps {_compress_ranges(_phase12_idx)} (Scripts 22–24)"),
        f"    {num('6')}   Greyscale figures         " + hint("6a quick · 6b full B&W · 6h help"),
        "",
        "  " + grp("INFO"),
        f"    {num('7')}   Show pipeline step list",
        f"    {num('d')}   Dependency audit          " + hint("backward (down-pipeline) reads"),
        f"    {num('h')}   Help — explain the pipeline & options",
        f"    {num('q')}   Quit",
        "  " + rule,
    ]
    return "\n".join(out)

_SCRIPT_KEY_RE = re.compile(r"^(?:run_)?(\d{1,2}[a-z]?)_")


def _script_key(script: str) -> str:
    """'17_wtf_specific_yield.py' -> '17'; '10a_ancova_baci.py' -> '10a'; sub-runners by number."""
    m = _SCRIPT_KEY_RE.match(script)
    return m.group(1) if m else script


def show_step_list(compact: bool = True) -> None:
    """The registered steps. Compact (default) prints `step:script-key` in
    columns so the whole list fits one screen — in a tmux pane without
    scrollback the one-per-line form pushed the prompt off the top."""
    print()
    _banner("Pipeline Step List", _Ansi.CYAN)
    if not compact:
        for phase_label, _phase_entries in ALL_PHASES:
            print("\n  " + paint(phase_label, _Ansi.BCYAN, _Ansi.BOLD))
            for rs in _STEPS_BY_PHASE.get(phase_label, []):
                present = (SRC_DIR / rs.script).exists()
                tag = paint(GLYPH_OK, _Ansi.GREEN) if present else paint(GLYPH_FAIL, _Ansi.BRED)
                optin_tag = paint(" [opt-in]", _Ansi.YELLOW) if rs.exec == "optin" else ""
                print(f"    {tag}  " + paint(f"step {rs.index:>2}", _Ansi.BOLD)
                      + f"  {rs.script}{optin_tag}")
        print()
        return
    cells = []
    for rs in _ALL_STEPS:
        present = (SRC_DIR / rs.script).exists()
        tag = paint(GLYPH_OK, _Ansi.GREEN) if present else paint(GLYPH_FAIL, _Ansi.BRED)
        key = _script_key(rs.script) + ("*" if rs.exec == "optin" else " ")
        cells.append(f"{tag} s{rs.index:>2} \u2192 {key:<5}")
    ncol = 4
    rows = (len(cells) + ncol - 1) // ncol
    for r in range(rows):
        print("   " + "   ".join(cells[r + rows * c] for c in range(ncol) if r + rows * c < len(cells)))
    print("\n   sNN = step index; the number after \u2192 is the SCRIPT number (* = opt-in).")
    print("   Enter a script number (17, 10a, 43), a step index (s21), or a filename fragment (17_wtf).")
    print()


def resolve_step(raw: str) -> tuple[int | None, str]:
    """Resolve what the user typed to a step index. Returns (index, message).

    Order of resolution, most specific first: 'sNN' is a step index; an exact
    script key ('17', '10a', '09f') is that script; a bare integer with no script
    of that number is a step index; anything else is a filename fragment that
    must match exactly one script."""
    raw = raw.strip().lower()
    if not raw:
        return None, "nothing entered"
    m = re.fullmatch(r"s(\d{1,2})", raw)
    if m:
        n = int(m.group(1))
        return (n, f"step {n}") if n in _STEP_MAP else (None, f"step index {n} not registered")
    by_key = {_script_key(rs.script): rs for rs in _ALL_STEPS}
    key = raw
    m = re.fullmatch(r"(\d{1,2})([a-z]?)", raw)
    if m:
        key = f"{int(m.group(1)):02d}{m.group(2)}"           # '9f' -> '09f', '9' -> '09'
        if key not in by_key and m.group(1) in by_key:          # '10a' -> the 10 sub-runner
            rs = by_key[m.group(1)]
            return rs.index, f"script {key} runs inside step {rs.index} ({rs.script})"
    if key in by_key:
        rs = by_key[key]
        return rs.index, f"script {key} = step {rs.index}"
    if raw.isdigit() and int(raw) in _STEP_MAP:
        return int(raw), f"step {int(raw)} (no script numbered {raw})"
    hits = [rs for rs in _ALL_STEPS if raw in rs.script.lower()]
    if len(hits) == 1:
        return hits[0].index, f"{hits[0].script} = step {hits[0].index}"
    if len(hits) > 1:
        return None, "ambiguous: " + ", ".join(h.script for h in hits[:6])
    return None, f"{raw!r} matches no script"


def _prompt_step(prompt: str) -> int | None:
    show_step_list()
    raw = input(f"  {prompt}: ").strip()
    n, why = resolve_step(raw)
    if n is None:
        print(f"  {why} — returning to menu.")
        return None
    print(f"  ({why})")
    return n

def menu_run_from() -> None:
    n = _prompt_step("Enter step number to resume from")
    if n is None:
        return
    script, label, _ = _STEP_MAP[n]
    print(f"\n  Resume from step {n}: {script}")
    if not warn_missing_upstream(n):
        print("  Aborted.")
        return
    ans = input("  Confirm? [y/N] ").strip().lower()
    if ans == "y":
        run_full_pipeline(from_step=n)

def menu_run_single() -> None:
    n = _prompt_step("Enter step number to run")
    if n is None:
        return
    script, label, extra = _STEP_MAP[n]
    print(f"\n  Run step {n}: {script}")
    if not warn_missing_upstream(n):
        print("  Aborted.")
        return
    bw = input("  Run in B&W mode? [y/N] ").strip().lower() == "y"
    ans = input("  Confirm? [y/N] ").strip().lower()
    if ans == "y":
        import os
        if bw:
            os.environ["NRG_BW_MODE"] = "1"
            print("  [BW] Running with BW_MODE=True")
        ensure_paths()
        try:
            run_script(script, label, extra)
        finally:
            if bw:
                os.environ.pop("NRG_BW_MODE", None)
        print(f"\n  [OK] Step {n} complete.")
        if bw:
            print("  [BW] Copying figures to outputs_bw/ ...")
            run_script(_STEP_BY_SCRIPT["27_greyscale_figures.py"].script, _STEP_BY_SCRIPT["27_greyscale_figures.py"].label)
            bw_dir = ROOT_DIR / "outputs_bw"
            if bw_dir.exists():
                n_figs = len(list(bw_dir.rglob("*.png"))) + len(list(bw_dir.rglob("*.jpg")))
                print(f"  [OK] {n_figs} figures in outputs_bw/")

def run_supplementary() -> None:
    """Run supplementary diagnostic scripts 22–24."""
    ensure_paths()
    _phase12_label = ALL_PHASES[11][0]
    _first_idx = _STEPS_BY_PHASE[_phase12_label][0].index
    if not warn_missing_upstream(_first_idx):
        print("  Aborted.")
        return
    run_phase(_phase12_label)
    print()
    say_ok("Supplementary diagnostics complete.")

def run_greyscale(full_rerun: bool = False) -> None:
    """Run greyscale figure generation.

    Parameters
    ----------
    full_rerun : bool
        If True, re-run the figure-producing pipeline (steps 1-37) with
        BW_MODE=True (native B&W rendering with hatching, line styles,
        hillshade DEMs); no separate greyscale sweep is required.
        If False, just run Script 27 pixel conversion on existing outputs.
    """
    print()
    _hr()
    print("  Greyscale Figure Generation")
    _hr()
    print()

    script_path = SRC_DIR / "27_greyscale_figures.py"
    if not script_path.exists():
        say_err(f"Script not found: {script_path}")
        return

    # Check that outputs/ exists and has figures
    if not OUT_DIR.exists() or not list(OUT_DIR.rglob("*.png")):
        say_err("No figures found in outputs/. Run the full pipeline first.")
        return

    if full_rerun:
        print("  Mode: Full B&W pipeline re-run")
        _n_bw = len([rs for rs in _ALL_STEPS
                     if rs.exec == "default"
                     and rs.script != "27_greyscale_figures.py"])
        print(f"  This will re-run all {_n_bw} steps with BW_MODE=True,")
        print("  producing native greyscale figures with hatching, distinct")
        print("  line styles, and hillshade DEMs. No separate greyscale")
        print("  sweep is needed — every figure is rendered greyscale-native.")
        print()
        # Set env var so all subprocess scripts pick up BW_MODE=True
        import os
        os.environ["NRG_BW_MODE"] = "1"
        print(f"\n  [BW] NRG_BW_MODE set to: {os.environ.get('NRG_BW_MODE')}")
        print("  [BW] Child processes will inherit BW_MODE=True\n")
        try:
            run_full_pipeline(from_step=1)
        finally:
            os.environ.pop("NRG_BW_MODE", None)
        # In BW mode the figure steps (1-35) rendered natively in greyscale,
        # so the separate step-36 greyscale conversion (Script 27) is not needed.
    else:
        print("  Mode: Pixel conversion only (Script 27)")
        print("  This converts existing colour figures to greyscale using")
        print("  perceptual luminance weighting. Quick but some figures")
        print("  may be suboptimal — use 'Full B&W re-run' for best results.")
        print()
        run_script(_STEP_BY_SCRIPT["27_greyscale_figures.py"].script, _STEP_BY_SCRIPT["27_greyscale_figures.py"].label)

    bw_dir = ROOT_DIR / "outputs_bw"
    if bw_dir.exists():
        n_figs = len(list(bw_dir.rglob("*.png"))) + len(list(bw_dir.rglob("*.jpg")))
        print()
        say_ok(f"{n_figs} greyscale figures in: {bw_dir}/")
    print()


def run_hindcast_film(lang: str = "en") -> None:
    """Render the century hindcast film (Script 47, on demand — T-39, D-178).

    Reads only committed inputs and the wet-area feed (Steps 45/46). Renders a
    frame per month of the climate record and needs the ffmpeg binary
    (imageio-ffmpeg; see MACHINE_SETUP.md), which is why it is not part of --full.
    """
    rs = _STEP_BY_SCRIPT["47_hindcast_film.py"]
    say_info(f"Rendering the century hindcast film (step {rs.index}, language {lang}); needs ffmpeg.")
    run_script(rs.script, rs.label, ["--lang", lang])


def show_help() -> None:
    """Print a structured, colour-coded explanation of the pipeline and menu."""
    H = lambda s: paint(s, _Ansi.BCYAN, _Ansi.BOLD)
    K = lambda s: paint(s, _Ansi.BOLD)
    D = lambda s: paint(s, _Ansi.GREY)

    print()
    _banner("HELP  ·  Newborough Warren Pipeline", _Ansi.BCYAN)

    print("\n" + H("  What this does"))
    print("  Runs the Hollingham (2026) groundwater analysis end to end — data")
    print("  preparation, behavioural clustering, the state-space model, BACI")
    print("  intervention analyses, spatial mapping, climate projections and")
    print("  journal figures for the 88-dipwell Newborough Warren network.")

    print("\n" + H("  Pipeline structure")
          + D(f"   ({len(_ALL_STEPS)} steps registered across {len(ALL_PHASES)} phases; "
              f"see outputs/pipeline_manifest.json)"))
    for phase_label, _phase_entries in ALL_PHASES:
        idxs = [rs.index for rs in _STEPS_BY_PHASE.get(phase_label, [])]
        rng = f"step {idxs[0]}" if len(idxs) == 1 else f"steps {idxs[0]}\u2013{idxs[-1]}" if idxs else ""
        print("    " + paint(phase_label, _Ansi.CYAN) + D(f"   ({rng})"))
    _default_idx = [rs.index for rs in _ALL_STEPS if rs.exec == "default"
                     and rs.script != "27_greyscale_figures.py"]
    _optin_idx   = [rs.index for rs in _ALL_STEPS if rs.exec == "optin"]
    _grey_idx    = _STEP_BY_SCRIPT["27_greyscale_figures.py"].index
    print(D(f"\n  A full run executes steps {_compress_ranges(_default_idx)}. The opt-in"))
    print(D(f"  diagnostic tier (steps {_compress_ranges(_optin_idx)}) runs only with"))
    print(D("  --with-supplementary or the option 1 prompt; greyscale (step "
            f"{_grey_idx}) runs separately via option 6 / --greyscale."))

    print("\n" + H("  Menu options"))
    opts = [
        ("1", "Full pipeline", f"runs steps {_compress_ranges(_default_idx)} (opt-in diagnostics available); offers to save a console log"),
        ("2", "Resume from a step", "re-run from step N onward (after one full run)"),
        ("3", "Run a single step", "run one script; optional B&W mode"),
        ("4", "Build scenario viewer", "regenerate the standalone HTML viewer (Script 19)"),
        ("5", "Supplementary diagnostics", "Scripts 22–24 — residual lag, ridge recharge, seasonality"),
        ("6", "Greyscale figures", "6a quick convert · 6b full B&W re-run · 6h detail"),
        ("7", "Show step list", "list every step and whether its script is present"),
        ("h", "Help", "this page"),
        ("q", "Quit", ""),
    ]
    for key, name, desc in opts:
        print("    " + paint(f"{key:>2}", _Ansi.BCYAN, _Ansi.BOLD) + "  "
              + K(f"{name:<26}") + D(desc))

    print("\n" + H("  Two-pass run (new datasets)"))
    print("  Scripts 09b/09d in Phase 3 use Specific-Yield values produced later")
    print("  by Scripts 17/18 (see pipeline_manifest.json for their current step")
    print("  indices). On a first pass they fall back to documented Newborough")
    print("  defaults (0.20 cluster, 0.30 CEH36) with warnings — results are")
    print("  unaffected. For canonical scenario figures, run again from the scraping")
    print("  suite's step (Script run_09_scraping.py, which contains 09b/09d):")
    idx9 = _STEP_BY_SCRIPT["run_09_scraping.py"].index
    print(D(f"     pass 1: option 1     pass 2: option 2 \u2192 step {idx9}"))

    print("\n" + H("  Console logging"))
    print("  Option 1 (and --full --log) can mirror everything printed — the")
    print("  orchestrator and every child script — to a timestamped log:")
    print(D("     outputs/logs/run_<YYYYMMDD_HHMMSS>.log"))

    print("\n" + H("  Command line"))
    cli = [
        (f"--full [--log [PATH]]", f"run steps {_compress_ranges(_default_idx)} (optionally log to file)"),
        ("--with-supplementary", f"with --full/--from: also run the opt-in diagnostic tier (steps {_compress_ranges(_optin_idx)})"),
        ("--clusters N", "clustering target K for the partition (default 5)"),
        ("--from N", "resume from step N"),
        ("--viewer", "build the scenario viewer only"),
        ("--supplementary", "run Scripts 22–24 only"),
        ("--greyscale", "quick pixel greyscale convert"),
        ("--greyscale-full", "full B&W pipeline re-run (best quality)"),
        ("--manifest-only", "write outputs/pipeline_manifest.json without running any steps"),
        ("--no-colour", "disable coloured output"),
        ("--deps", "audit down-pipeline (backward) dependencies"),
        ("--explain", "print this help page and exit"),
    ]
    for flag, desc in cli:
        print("    " + paint(f"{flag:<24}", _Ansi.BOLD) + D(desc))

    print("\n" + H("  Where outputs go"))
    print("    " + K("outputs/      ") + D("colour figures, tables, CSVs"))
    print("    " + K("outputs_bw/   ") + D("greyscale (journal-print) figures"))
    print("    " + K("outputs/logs/ ") + D("saved console logs"))
    print()


def interactive_menu() -> None:
    _banner("NEWBOROUGH WARREN GROUNDWATER ANALYSIS PIPELINE")
    print()
    print(_intro_block())

    while True:
        print(render_menu())
        choice = input("\n  " + paint("Enter choice:", _Ansi.BOLD) + " ").strip().lower()

        if choice == "1":
            _idx17 = _STEP_BY_SCRIPT["17_wtf_specific_yield.py"].index
            _idx18 = _STEP_BY_SCRIPT["18_wtf_spatial.py"].index
            _idx9  = _STEP_BY_SCRIPT["run_09_scraping.py"].index
            print(
                "\n  NOTE: Two scripts in Phase 3 (09b, 09d) read Sy values\n"
                f"  produced later in the pipeline (steps {_idx17} and {_idx18}). On a fresh\n"
                "  first-pass run they will use documented fallbacks with\n"
                "  console warnings — this does not break the pipeline.\n\n"
                "  For canonical scenario figures on a new dataset, run twice:\n"
                "    pass 1: this option (full pipeline)\n"
                f"    pass 2: option 2, resume from step {_idx9}\n"
                "  See module docstring for details."
            )
            _default_idx = [rs.index for rs in _ALL_STEPS if rs.exec == "default"
                             and rs.script != "27_greyscale_figures.py"]
            ans = input(f"\n  Run the full pipeline (steps {_compress_ranges(_default_idx)}) "
                        "from the beginning? [y/N] ").strip().lower()
            if ans == "y":
                kc = input(
                    "  Clustering target k for the partition [5]\n"
                    "  (fixed at 5 by default; silhouette's trivial k=2 peak is not used): "
                ).strip()
                if kc:
                    try:
                        kc_n = int(kc)
                        if kc_n < 2:
                            raise ValueError
                        os.environ["NRG_N_CLUSTERS"] = str(kc_n)
                        say_info(f"Clustering target set to k={kc_n} for this run")
                    except ValueError:
                        say_warn("Not a valid integer >= 2 — using the default k (pipeline_params.REQUESTED_N_CLUSTERS, 4 under D-348)")
                _optin_idx = [rs.index for rs in _ALL_STEPS if rs.exec == "optin"]
                _optin_scripts = ", ".join(rs.script for rs in _ALL_STEPS if rs.exec == "optin")
                supp = input(
                    "  Also run the opt-in diagnostic tier\n"
                    f"  (steps {_compress_ranges(_optin_idx)}: {_optin_scripts})? [y/N] "
                ).strip().lower() == "y"
                log_path = _prompt_logging()
                try:
                    run_full_pipeline(from_step=1, include_supplementary=supp)
                finally:
                    if log_path is not None:
                        stop_logging()

        elif choice == "2":
            menu_run_from()

        elif choice == "3":
            menu_run_single()

        elif choice == "4":
            build_viewer()

        elif choice == "5":
            run_supplementary()

        elif choice in ("6", "6a"):
            run_greyscale(full_rerun=False)

        elif choice == "6b":
            print(
                "\n  ┌─────────────────────────────────────────────────────────┐"
                "\n  │  WARNING: This will OVERWRITE your colour figures in   │"
                "\n  │  outputs/ with greyscale versions. To restore colour   │"
                "\n  │  figures afterwards, run option 1 again.               │"
                "\n  │                                                        │"
                "\n  │  Recommended workflow:                                 │"
                "\n  │    1. Run option 6b  → B&W figures in outputs/         │"
                "\n  │       Script 27 copies them to outputs_bw/             │"
                "\n  │    2. Run option 1   → colour figures restored in      │"
                "\n  │       outputs/                                         │"
                "\n  │                                                        │"
                "\n  │  After both runs you have:                             │"
                "\n  │    outputs/    → colour figures (screen/web)           │"
                "\n  │    outputs_bw/ → greyscale figures (journal print)     │"
                "\n  └─────────────────────────────────────────────────────────┘"
            )
            ans = input("\n  Proceed with B&W pipeline run? [y/N] ").strip().lower()
            if ans == "y":
                run_greyscale(full_rerun=True)

        elif choice == "6h":
            print(
                "\n  ── Greyscale / B&W Figure Help ──────────────────────────"
                "\n"
                "\n  The pipeline produces two sets of figures:"
                "\n"
                "\n    COLOUR (default)  — for screen, web, presentations."
                "\n      Generated by option 1 (full pipeline)."
                "\n      Stored in: outputs/"
                "\n"
                "\n    GREYSCALE (B&W)   — for journal print submission."
                "\n      Generated by option 6b (full B&W pipeline re-run)."
                "\n      Uses hatched bars, distinct line styles, hillshade"
                "\n      DEM basemaps, and linear grey colourscales."
                "\n      Stored in: outputs_bw/"
                "\n"
                "\n  Option 6a / 6  — Quick pixel conversion only. Converts"
                "\n    existing colour figures to greyscale without re-rendering."
                "\n    Fast but some figures may be suboptimal."
                "\n"
                "\n  Option 6b — Full B&W re-run. Re-runs the entire pipeline"
                "\n    with BW_MODE=True so scripts produce native B&W figures."
                "\n    Best quality. OVERWRITES outputs/ — run option 1 after"
                "\n    to restore colour figures."
                "\n"
                "\n  Recommended workflow for journal submission:"
                "\n    1. Run option 1   (colour pipeline)"
                "\n    2. Run option 6b  (B&W pipeline → outputs_bw/)"
                "\n    3. Run option 1   (restore colour figures)"
                "\n"
                "\n  CLI equivalents:"
                "\n    python run_analysis.py --full            # colour"
                "\n    python run_analysis.py --greyscale-full  # B&W"
                "\n    python run_analysis.py --full            # restore colour"
                "\n"
            )

        elif choice == "7":
            show_step_list()

        elif choice in ("d", "deps"):
            show_dependency_audit()

        elif choice in ("h", "?", "help"):
            show_help()

        elif choice in ("q", "quit", "exit"):
            print("\n  Exiting.\n")
            break

        else:
            say_warn("Unrecognised option.")

# ── Entry point ───────────────────────────────────────────────────────────────

def _pipeline_claim_gate(args) -> None:
    """2.24.0: refuse while another chat holds the `pipeline` claim (tools/doc_lock.py)."""
    if args.no_claim:
        if args.full or args.from_step is not None or args.greyscale_full or (args.paper and not args.dry_run):
            say_err("--no-claim is for one read-only --step, not a full, resumed or paper run"); sys.exit(1)
        return
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent / "tools"))
        import doc_lock
        holder = doc_lock.holder_of("pipeline")
    except Exception as e:                       # the check must never be the reason a run dies
        say_warn(f"pipeline claim not checked ({e})")
        return
    me = doc_lock.chat_id()
    if holder and holder != me:
        say_err(f"chat {holder!r} holds the `pipeline` claim "
                f"(python3 tools/doc_lock.py status). Two chats running the pipeline in one tree "
                f"produce outputs that match neither chat's scripts. Ask that chat, or set NRG_CHAT "
                f"if this IS that chat.")
        sys.exit(1)
    doc_lock.touch("pipeline")        # D-300 R4: activity, so a long run is not flagged STALE


def main() -> None:
    import argparse
    _default_idx = [rs.index for rs in _ALL_STEPS if rs.exec == "default"
                     and rs.script != "27_greyscale_figures.py"]
    _optin_idx   = [rs.index for rs in _ALL_STEPS if rs.exec == "optin"]
    _optin_scripts = ", ".join(rs.script for rs in _ALL_STEPS if rs.exec == "optin")
    parser = argparse.ArgumentParser(
        description="Newborough Warren analysis pipeline",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent("""\
            Run without arguments for the interactive menu.
            Use --full, --from, --viewer, --supplementary, or --greyscale for non-interactive execution.
            Add --log to a --full run to record all console output to a log file.
            --manifest-only writes outputs/pipeline_manifest.json without running any steps.
            --explain prints the in-app help page; --no-colour disables coloured output.
            --deps prints the down-pipeline (backward) dependency audit and exits.
        """)
    )
    parser.add_argument("--full",   action="store_true",
                        help=f"Run all {len(_default_idx)} default-tier steps "
                             f"(steps {_compress_ranges(_default_idx)}) non-interactively")
    parser.add_argument("--with-supplementary", dest="with_supplementary",
                        action="store_true",
                        help="With --full/--from: also run every opt-in "
                             f"diagnostic step (steps {_compress_ranges(_optin_idx)}: "
                             f"{_optin_scripts})")
    parser.add_argument("--clusters", dest="clusters", type=int, metavar="N",
                        default=None,
                        help="Clustering target K for the partition (Script 02). "
                             "Default 5 (analyst-fixed; silhouette's trivial k=2 "
                             "peak is not used). Sets NRG_N_CLUSTERS for the run.")
    parser.add_argument("--log", nargs="?", const="AUTO", default=None, metavar="PATH",
                        help="With --full: record all console output to a log file "
                             "(optional PATH; default outputs/logs/run_<timestamp>.log)")
    parser.add_argument("--step", dest="single_step", metavar="KEY",
                        help="run ONE step, non-interactively, by script number "
                             "(17, 10a, 43), step index (s21) or filename fragment")
    parser.add_argument("--from",   dest="from_step", type=int, metavar="N",
                        help="Resume from step N non-interactively")
    parser.add_argument("--viewer", action="store_true",
                        help="Build the scenario viewer only")
    parser.add_argument("--supplementary", action="store_true",
                        help="Run supplementary diagnostics (scripts 22–24) only")
    parser.add_argument("--greyscale", action="store_true",
                        help="Convert existing figures to greyscale (Script 27 only)")
    parser.add_argument("--greyscale-full", action="store_true",
                        help="Re-run full pipeline in B&W mode then convert (best quality)")
    parser.add_argument("--hindcast-film", dest="hindcast_film", action="store_true",
                        help="Render the century hindcast film (Script 47 only; needs ffmpeg)")
    parser.add_argument("--film-lang", dest="film_lang", default="en",
                        choices=["en", "cy", "pl", "all"],
                        help="With --hindcast-film: the film's language, or all three in turn (2.25.0)")
    parser.add_argument("--manifest-only", dest="manifest_only", action="store_true",
                        help="Write outputs/pipeline_manifest.json and exit "
                             "(no steps are run)")
    parser.add_argument("--no-colour", "--no-color", dest="no_colour",
                        action="store_true", help="Disable coloured console output")
    parser.add_argument("--explain", action="store_true",
                        help="Print the in-app help page and exit")
    parser.add_argument("--deps", action="store_true",
                        help="Print the down-pipeline dependency audit and exit")
    parser.add_argument("--paper", dest="paper", metavar="KEY", choices=_paper_keys(),
                        help="Run only the steps the paper's fields, figures and tables need, in pipeline order "
                             f"(D-383, D-384; one of {', '.join(_paper_keys())}; the route is derived by "
                             "tools/paper_route.py). A reviewer's route: a ship still runs --full --with-supplementary")
    parser.add_argument("--dry-run", dest="dry_run", action="store_true",
                        help="With --paper: print the route and exit without running a step")
    parser.add_argument("--no-claim", dest="no_claim", action="store_true",
                        help="Skip the pipeline-claim check (one --step only; refused with --full/--from)")
    args = parser.parse_args()

    _init_colour(disable=args.no_colour)
    if args.dry_run and not args.paper:
        say_err("--dry-run goes with --paper"); sys.exit(2)
    if not (args.explain or args.deps or (args.paper and args.dry_run)):
        _pipeline_claim_gate(args)

    # ONE token per pass, set before anything is launched so every child
    # inherits it (steps run as subprocesses via _run_subprocess, and the
    # sub-runners' own children inherit in turn). Idiomatic here: NRG_N_CLUSTERS
    # below and NRG_BW_MODE already travel the same way.
    #
    # It is set unconditionally, including on the paths that return early
    # without running a step (--manifest-only, --explain, --deps) and on the
    # interactive menu, because the menu runs steps too and a token set only on
    # --full would leave interactive runs looking standalone.
    #
    # THE POINT IS WHERE IT COMES FROM. utils/site_observations.py reads this
    # from the environment and never from the file it is writing. A script run
    # on its own inherits no token, so its row is marked standalone and both the
    # console warning and tools/pipeline_lint.py --check runid can see it. If
    # producers took the token from the existing file instead, a standalone run
    # would copy the previous pass's token forward and the pollution would be
    # invisible — which is exactly the failure this guards (D-101).
    # 2.33.0 (D-340 draft): tools/run_scope.py runs several --step invocations as ONE pass and hands its token
    # down as NRG_RUN_SCOPE_ID. Only that variable is honoured - NRG_RUN_ID itself is still always minted here, so
    # a producer can never inherit a stale token from the shell (D-101).
    _scope = os.environ.get("NRG_RUN_SCOPE_ID", "")
    os.environ["NRG_RUN_ID"] = (_scope if _scope.startswith("run:") else
        f"run:{datetime.datetime.now().strftime('%Y%m%dT%H%M%S')}"
        f"-{uuid.uuid4().hex[:6]}")

    if args.manifest_only:
        _manifest = build_manifest(write=True)
        say_ok(f"Wrote {OUT_MANIFEST} "
               f"({_manifest['total_registered']} steps registered)")
        return

    # Clustering target K is a run parameter consumed by Script 02 (and the
    # cluster-validation diagnostics) via NRG_N_CLUSTERS. Setting it here means
    # every subprocess this run launches inherits it.
    if args.clusters is not None:
        if args.clusters < 2:
            say_err("--clusters must be >= 2"); sys.exit(1)
        os.environ["NRG_N_CLUSTERS"] = str(args.clusters)
        say_info(f"Clustering target set to k={args.clusters} for this run "
                 "(NRG_N_CLUSTERS)")

    if args.explain:
        show_help()
        return

    if args.deps:
        show_dependency_audit()
        return

    if args.log is not None and not args.full:
        say_warn("--log only applies to --full runs; ignoring.")

    try:
        if args.viewer:
            build_viewer()
        elif args.greyscale_full:
            _banner("NEWBOROUGH WARREN GROUNDWATER ANALYSIS PIPELINE")
            run_greyscale(full_rerun=True)
        elif args.greyscale:
            _banner("NEWBOROUGH WARREN GROUNDWATER ANALYSIS PIPELINE")
            run_greyscale(full_rerun=False)
        elif args.hindcast_film:
            _banner("NEWBOROUGH WARREN GROUNDWATER ANALYSIS PIPELINE")
            run_hindcast_film(args.film_lang)
        elif args.paper:
            run_paper_route(args.paper, dry_run=args.dry_run)
        elif args.supplementary:
            _banner("NEWBOROUGH WARREN GROUNDWATER ANALYSIS PIPELINE")
            run_supplementary()
        elif args.full:
            _banner("NEWBOROUGH WARREN GROUNDWATER ANALYSIS PIPELINE")
            log_active = False
            if args.log is not None:
                start_logging(None if args.log == "AUTO" else args.log)
                log_active = True
            try:
                run_full_pipeline(from_step=1,
                                  include_supplementary=args.with_supplementary)
            finally:
                if log_active:
                    stop_logging()
        elif args.single_step is not None:
            _banner("NEWBOROUGH WARREN GROUNDWATER ANALYSIS PIPELINE")
            n, why = resolve_step(args.single_step)
            if n is None:
                say_err(f"--step {args.single_step}: {why}")
                sys.exit(2)
            script, label, extra = _STEP_MAP[n]
            say_info(f"--step {args.single_step}: {why} ({script})")
            # 2.22.1: a bare number is a SCRIPT key; when it is also a different
            # step's index, say so - "--step 38" ran 38_coastal_transect.py on
            # 2026-09-29 when step 38 (33_envelope_amplification.py) was meant.
            _raw = args.single_step.strip()
            if _raw.isdigit() and int(_raw) in _STEP_MAP and int(_raw) != n:
                say_info(f"  (note: step index {int(_raw)} is {_STEP_MAP[int(_raw)][0]}; "
                         f"spell it s{int(_raw)} to run that one)")
            warn_missing_upstream(n, interactive=False)
            ensure_paths()
            run_script(script, label, extra)
        elif args.from_step is not None:
            _banner("NEWBOROUGH WARREN GROUNDWATER ANALYSIS PIPELINE")
            warn_missing_upstream(args.from_step, interactive=False)
            run_full_pipeline(from_step=args.from_step,
                              include_supplementary=args.with_supplementary)
        else:
            interactive_menu()
    except KeyboardInterrupt:
        print("\n\n  Interrupted.\n")
        sys.exit(0)
    except Exception as exc:
        print()
        say_err(str(exc))
        sys.exit(1)


if __name__ == "__main__":
    main()
