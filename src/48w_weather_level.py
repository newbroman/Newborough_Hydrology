"""
48w_weather_level.py - The open dune's level on the weather alone, 1931 to the present
======================================================================================

A step of its own (CLAUDE.md section 1). Martin, NRG coordinator thread, 2027-01-01: 13:53 UTC, that on the rainfall record alone the forest "might
have appeared to people" to be draining the water table from the mid-1950s to about 1980 or the 1990s; 13:58 UTC, "make it a pipeline step".
A description, not a test: SQ-42 in notes/reference/QUESTION_REGISTER.md records it, with no mark.

METHOD
  The fitted-level model, each of the 43 open-dune wells on its own coefficients (comparison window), runs from December 1930 on the recorded
  weather. The model has no trees and no other change in it, so whatever its level does is the weather's doing. Levels are averaged over the wells
  and the calendar year. Within config.WEATHER_LEVEL_SPAN (Ranwell's first readings to the CCW survey's last) the step finds the shallowest mean of
  five calendar years and the deepest that follows it, and reports rain less PET for the same spells and for each decade.
  The step stops unless its fits repeat Script 48's.

LIMITS
  Nothing was read between 1953 and 1989, so the modelled fall cannot be checked against readings. Rain before July 1991 is RAF Valley's, scaled to
  the warren. It shows what the weather alone would have done; it says nothing of what the forest added.

READS   Scripts 01 and 03 through 48e; Script 48's per-well fits
OUTPUTS (outputs/48w_weather_level/, paths.DIR_48W; --out writes elsewhere, for a trial)
  48w_01_years.csv, 48w_02_spells.csv, 48w_03_weather_level.png, 48w_report_numbers.csv (weatherlevel_*)
"""
from __future__ import annotations

__version__ = "1.0.0"  # Hollingham (2026) - 2027-01-01 (changelog 2027-01-01e; SQ-42; Martin, NRG coordinator thread, 13:58 UTC). First issue.

import argparse
import importlib.util
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
if str(REPO / "src") not in sys.path:
    sys.path.insert(0, str(REPO / "src"))

import numpy as np                                            # noqa: E402
import pandas as pd                                           # noqa: E402
import matplotlib                                             # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt                               # noqa: E402

from utils import config, paths                               # noqa: E402
from utils import model_utils as mu                           # noqa: E402
from utils.console_utils import banner, done, phase, result, saved   # noqa: E402
from utils.data_utils import normalize_well_name as nw        # noqa: E402
from utils.render_utils import apply_house_style, render_figure   # noqa: E402
from utils.report_numbers_utils import ReportNumbers          # noqa: E402
from utils.well_sets import open_set_wells                    # noqa: E402

SCRIPT_ID = "48w"
MATCH_TOL = 1e-4                                              # per month, on beta_3
N = 5                                                         # years in a spell


def load_sibling(fname: str, alias: str):
    spec = importlib.util.spec_from_file_location(alias, Path(__file__).parent / fname)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[alias] = mod
    spec.loader.exec_module(mod)
    return mod


def plot(y: pd.DataFrame, wet: tuple, dry: tuple, fig_path) -> None:
    apply_house_style()
    fig, ax = plt.subplots(figsize=(7.2, 3.5))
    for (a, b), lab in (((1951, 1953), "Ranwell's\nreadings"), ((1989, 1996), "CCW\nreadings")):
        ax.axvspan(a - 0.5, b + 0.5, color="#e6e6e6", lw=0)
        ax.text((a + b) / 2, 0.02, lab, ha="center", va="top", fontsize=8, color="#444444")
    ax.plot(y.index, y["level_m"], color="#9bbbd8", lw=1, marker="o", ms=2.5, label="each year")
    ax.plot(y.index - (N - 1) / 2, y["level_5yr_m"], color="#1f4e79", lw=2.2, label="mean of five years, at the middle year")
    for (a, b), c, dy in ((wet, "#2b6cb0", 0.05), (dry, "#a6611a", -0.05)):
        v = y.loc[b, "level_5yr_m"]
        ax.plot([a - 0.5, b + 0.5], [v, v], color=c, lw=4, solid_capstyle="butt")
        ax.text(b + 1.5 if dy > 0 else (a + b) / 2, v + dy * (3.6 if dy > 0 else 6), f"{a}–{str(b)[2:]}: {-v:.2f} m below ground", ha="left" if dy > 0 else "center", va="center", fontsize=8, color=c)
    ax.set_ylim(-1.2, 0.05)
    ax.set_xlim(1930, y.index.max() + 1)
    ax.set_ylabel("modelled level (m, ground = 0)", fontsize=9)
    ax.tick_params(labelsize=9)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.3), ncol=2, fontsize=8, frameon=False)
    fig.tight_layout()
    render_figure(fig, fig_path)
    plt.close(fig)


def main(out_dir: str | None = None) -> int:
    banner(SCRIPT_ID, "The open dune's level on the weather alone, from 1931 (SQ-42)", __version__)
    out = Path(out_dir) if out_dir else paths.DIR_48W
    out.mkdir(parents=True, exist_ok=True)

    phase(1, "The 43 open-dune wells, run from 1930")
    H, s48 = load_sibling("48h_moving_level.py", "s48h_for_48w"), load_sibling("48e_balance_level.py", "s48e_for_48w")
    lev, cols, cl, _ = s48.load_inputs()
    cl = cl.asfreq("MS")
    cl = cl.fillna(cl.groupby(cl.index.month).transform("mean"))          # June 1941, as Script 48m
    cols = {nw(k): v for k, v in cols.items()}
    zero = pd.Series(0.0, index=cl.index)
    cw0, cw1 = pd.Timestamp(config.COMPARISON_WINDOW_START), pd.Timestamp(config.REFERENCE_CUTOFF_DATE)
    ref = pd.read_csv(paths.OUT_48_PER_WELL)
    ref = ref[ref["basis"].eq("comparison_window")]
    ref = ref.set_index(ref["well"].map(nw))
    runs = {}
    for w in (nw(x) for x in open_set_wells()):
        f = H.fit_window(lev[cols[w]].dropna(), cl, mu.dry_bounds(cols[w]), zero, 0.0, cw0, cw1, None)
        if abs(f[2] - float(ref.at[w, "ssmB_beta_3_drainage"])) > MATCH_TOL:
            raise SystemExit(f"48w: {w}'s beta_3 {f[2]:.5f} does not repeat Script 48's")
        h0 = (f[0] * cl["P_m"].mean() - f[1] * cl["PET"].mean()) / f[2] + f[3]
        runs[w] = H.run(h0, cl.index, cl, zero, f, 0.0)
    L = pd.DataFrame(runs)
    full = lambda s: s.groupby(s.index.year).mean()[lambda v: s.groupby(s.index.year).size().reindex(v.index).eq(12)]
    per = L.groupby(L.index.year).mean().loc[full(L.mean(axis=1)).index]
    wy = (1000 * cl.groupby(cl.index.year).sum()).loc[per.index]
    y = pd.DataFrame({"rain_mm": wy["P_m"], "pet_mm": wy["PET"], "balance_mm": wy["P_m"] - wy["PET"], "level_m": per.mean(axis=1)})
    y.index.name = "year"
    y["level_5yr_m"] = y["level_m"].rolling(N).mean()

    phase(2, "The wettest and the driest five years between the early readings")
    a, b = config.WEATHER_LEVEL_SPAN
    in_ = y["level_5yr_m"].loc[a + N - 1:b]
    w_end = int(in_.idxmax())
    d_end = int(in_.loc[w_end + N:].idxmin())
    wet, dry, last = (w_end - N + 1, w_end), (d_end - N + 1, d_end), (b - N + 1, b)
    fall = per.loc[wet[0]:wet[1]].mean() - per.loc[dry[0]:dry[1]].mean()
    spells = {"wettest five years": wet, "driest five years after": dry, "1955-64": (1955, 1964), "1965-69": (1965, 1969), "1970-79": (1970, 1979), "1980-89": (1980, 1989),
              "1990-97": (1990, 1997), "1998-2009": (1998, 2009), "2010-25": (2010, 2025), "all years": (int(y.index[0]), int(y.index[-1]))}
    S = pd.DataFrame([dict(spell=k, first_year=i, last_year=j, **y.loc[i:j, ["rain_mm", "pet_mm", "balance_mm", "level_m"]].mean()) for k, (i, j) in spells.items()])
    print(S.round(2).to_string(index=False))
    result("fall between them", f"{fall.mean():.2f} m on average, {fall.min():.2f} to {fall.max():.2f} m over the {len(fall)} wells")

    y.to_csv(out / paths.OUT_48W_YEARS.name, float_format="%.5g")
    S.to_csv(out / paths.OUT_48W_SPELLS.name, index=False, float_format="%.5g")
    plot(y, wet, dry, out / paths.OUT_48W_FIG.name)
    rn = ReportNumbers()
    add = lambda k, v, u, n: rn.add(f"weatherlevel_{k}", float(v), unit=u, note=n)
    add("n_wells", len(fall), "", "open-dune wells whose modelled levels are averaged")
    for k, (i, j) in (("wet", wet), ("dry", dry)):
        add(f"{k}_first_year", i, "", f"first of the {'shallowest' if k == 'wet' else 'deepest following'} five years between {a} and {b}")
        add(f"{k}_last_year", j, "", "last of the same five years")
        add(f"{k}_depth_m", -y.loc[i:j, "level_m"].mean(), "m", "their mean modelled level, metres below ground, fitted-level model on the weather alone")
        add(f"{k}_balance_mm", y.loc[i:j, "balance_mm"].mean(), "mm/yr", "their mean rain less PET")
    add("fall_m", fall.mean(), "m", "the fall from the wet five years to the dry five, mean of the wells")
    add("fall_min_m", fall.min(), "m", "the same, smallest of the wells")
    add("fall_max_m", fall.max(), "m", "the same, largest of the wells")
    add("fall_years", (dry[0] + dry[1] - wet[0] - wet[1]) / 2, "years", "between the middle years of the two spells")
    add("all_years_depth_m", -y["level_m"].mean(), "m", "the mean modelled level over every whole year, metres below ground")
    for i, j in ((1970, 1979), (1980, 1989), (1990, 1997)):
        add(f"{i}_{j}_depth_m", -y.loc[i:j, "level_m"].mean(), "m", f"mean modelled level of {i}-{j}, metres below ground")
        add(f"{i}_{j}_balance_mm", y.loc[i:j, "balance_mm"].mean(), "mm/yr", f"mean rain less PET of {i}-{j}")
    rn.save(out / paths.OUT_48W_REPORT_NUMBERS.name)
    saved(f"{out.name}: 2 tables, 1 figure, report numbers")
    done(SCRIPT_ID)
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--out", help="write here instead of outputs/ (a trial)")
    raise SystemExit(main(ap.parse_args().out))
