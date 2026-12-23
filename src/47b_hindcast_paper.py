#!/usr/bin/env python3
"""
47b_hindcast_paper.py — Script 47's Paper M numbers and figure, without the film (D-383 (7))
==========================================================================================

WHAT THIS IS

  Script 47 (the century hindcast film) is on demand: it renders over a thousand frames and needs ffmpeg, so
  `--full` does not run it. Paper M nonetheless quotes eight of its numbers (the free run's departure from the
  median of the open-dune wells the rule is fitted on: free_run_resid_open_*) and shows one of its figures
  (47_06b_free_run_vs_wells_paper.png). Left on demand they would go stale whenever Script 03 re-ran. This step
  computes exactly those, inside `--full`, and renders nothing for the film. Martin, 2026-12-23: "script 47's
  paper M figures into its own step".

HOW

  By import, not by copy: every function is Script 47's own (load_climate, load_warren, load_wells, load_feed,
  run_recurrence, observed_median, calibrate, decode_cells, areas, plot_free_run_paper, wet_decade_ratio,
  write_report_numbers), called in the order Script 47's main() calls them, so the two cannot disagree. The
  outputs keep their paths and keys, so no field and no picture moves:

    outputs/47_hindcast_film/47_report_numbers.csv        every key Script 47 writes there (the free_run_resid_*
                                                          keys and film_wet_decade_ratio), byte for byte
    outputs/47_hindcast_film/47_06b_free_run_vs_wells_paper.png   Paper M's free-run figure

  The film's own outputs (the MP4s, the stills, 47_01, 47_02, 47_05 and the language charts 47_06) stay Script 47's.
  Script 47, when run on demand, writes the two files above too, from the same functions and inputs.

INPUTS — those of Script 47's phases 1-4: outputs/01_climate.csv, 03_22_warren_open_dune_coefficients.csv,
  03_master_data.csv, 01_wells_reference.csv, 01_wells_clean.csv and living/wet_area_model.json (the curves and the
  floor area, for film_wet_decade_ratio, which shares the file).

USAGE
  python3 run_analysis.py --step 47b      (once registered)
  python3 src/47b_hindcast_paper.py
"""
from __future__ import annotations

__version__ = "1.0.0"  # Hollingham (2026) - 2026-12-23. First issue (changelog 2026-12-23c, D-383 (7); Martin: "script 47's paper M figures into its own step").

import importlib.util
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
if str(REPO / "src") not in sys.path:
    sys.path.insert(0, str(REPO / "src"))

from utils.console_utils import banner, done, phase, result  # noqa: E402


def _film_module():
    """Script 47 as a module (its file name starts with a digit, so it cannot be imported by name)."""
    spec = importlib.util.spec_from_file_location("hindcast_film_47", REPO / "src" / "47_hindcast_film.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main() -> int:
    hf = _film_module()
    banner("47b", "Script 47's Paper M numbers and figure (no film)", version=__version__)
    result("Script 47", hf.__version__)
    phase(1, "Committed inputs")
    clim = hf.load_climate()
    warren = hf.load_warren()
    wells = hf.load_wells()
    feed = hf.load_feed()

    phase(2, "The recurrence, 1930 on — one warren rule, seeded once")
    level = hf.run_recurrence(clim, warren)

    phase(3, "Calibrating to the well period")
    level = level.merge(hf.observed_median(wells), on="month", how="left")
    cal, stats, _qmap = hf.calibrate(level)
    level["median_level_calibrated_m"] = cal

    phase(4, "The figure and the numbers")
    _ow, _wf, floor = hf.decode_cells(feed)
    level = hf.areas(level, feed, float(floor.sum()) * 0.01)
    hf.plot_free_run_paper(level, stats)
    hf.write_report_numbers(hf.wet_decade_ratio(level), level, clim)
    done("47b")
    return 0


if __name__ == "__main__":
    sys.exit(main())
