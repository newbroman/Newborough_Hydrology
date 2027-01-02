#!/usr/bin/env python3
"""
48z_ceiling_ahead.py - Does the fitted level's ceiling matter in a drier climate?
=================================================================================

A pipeline step of its own (CLAUDE.md section 1). Martin, NRG coordinator thread, 2027-01-01 21:19 UTC: "does the ceiling of the
floor matter in 2080 when the water table is going to fall then?"; 21:20 UTC: the water table stood higher in 2000. SQ-46 in
notes/reference/QUESTION_REGISTER.md: a description, with no mark.

METHOD
  Script 48n's second moving form: each open well's fitted level carries k x min(shift, C), where the shift is Script 48m's series,
  k is one share for every well and C one ceiling, in metres of the whole shift above its comparison-window mean. k and C are read
  from Script 48n, not chosen again.
  (1) The share of well-months since January 2010 in which the shift is above C, on the recorded weather and with the shift lowered
      by Script 48m's sustained UKCP18 movement (the recorded weather repeated with the scenario's factors).
  (2) The sustained summer fall with the same share and C raised, or taken away. Each is refitted with its own C; plain least squares.
  (3) The highest monthly shift, median over the wells, in 2000-01 (no well was read) and since January 2010.

OUTPUTS (outputs/48z_ceiling_ahead/, paths.DIR_48Z; --out writes elsewhere, for a trial)
  48z_01_ceiling_ahead.csv, 48z_02_ceiling_ahead.png, 48z_report_numbers.csv (ceilahead_*)
"""
from __future__ import annotations

__version__ = "1.0.0"  # 2027-01-01 (changelog 2027-01-01ze; SQ-46; Martin, NRG coordinator thread, 21:19 and 21:22 UTC). First issue.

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
from utils.data_utils import normalize_well_name              # noqa: E402
from utils.model_utils import scenario_scales_12              # noqa: E402
from utils.render_utils import apply_house_style, render_figure  # noqa: E402
from utils.report_numbers_utils import ReportNumbers          # noqa: E402
from utils.console_utils import banner, phase, done, step, saved  # noqa: E402
from utils.well_sets import open_set_wells                    # noqa: E402

SCRIPT_ID = "48z"
RAISED = (0.0, 0.1, 0.2, 0.4, float("inf"))                   # m of the whole shift added to Script 48n's ceiling; inf: none
WET = ("2000-01", "2001-12")                                  # the wettest stretch without readings
MATCH_TOL = 1e-6


def load_sibling(fname: str, alias: str):
    spec = importlib.util.spec_from_file_location(alias, REPO / "src" / fname)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[alias] = mod
    spec.loader.exec_module(mod)
    return mod


def name(x: float) -> str:
    return "none" if np.isinf(x) else f"plus{round(100 * x):02d}"


def figure(med: pd.Series, c: float, T: pd.DataFrame, path) -> None:
    apply_house_style()
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.2), gridspec_kw=dict(width_ratios=[1.7, 1]))
    m = med["1995":]
    a.plot(m.index, m, color="#1f7a4d", lw=1.2)
    a.axhline(c, color="k", ls="--", lw=1, label="the ceiling")
    a.legend(loc="lower right", frameon=False, fontsize=9)
    a.axvspan(pd.Timestamp("1997-01-01"), pd.Timestamp("2004-12-31"), color="0.9", zorder=0)
    a.text(pd.Timestamp("2000-12-31"), 0.02, "no readings", ha="center", fontsize=9, transform=a.get_xaxis_transform())
    a.set_ylabel("Shift of the level (m)")
    a.set_title("(a) The dome's shift, median well", loc="left", fontsize=11)
    q = T[T["scenario"].eq("2080s")]
    b.bar(range(len(q)), -q["summer_change_m"], color="#8a8a8a")
    b.set_xticks(range(len(q)), ["none" if np.isinf(x) else f"{x:g}" for x in q["raised_m"]])
    b.set_xlabel("Ceiling raised by (m)")
    b.set_ylabel("Summer fall, 2080s (m)")
    b.set_title("(b) The fall, by ceiling", loc="left", fontsize=11)
    fig.tight_layout()
    render_figure(fig, path)


def main(out_dir: Path | None = None) -> int:
    banner(SCRIPT_ID, "Does the fitted level's ceiling matter in a drier climate? (SQ-46)", __version__)
    out = Path(out_dir) if out_dir else paths.DIR_48Z
    out.mkdir(parents=True, exist_ok=True)

    phase(1, "Inputs")
    nw = normalize_well_name
    s48n = load_sibling("48n_level_check.py", "s48n_for_48z")
    lev, cols, cl, _ = load_sibling("48e_balance_level.py", "s48e_for_48z").load_inputs()
    cl = cl.asfreq("MS")
    cl = cl.fillna(cl.groupby(cl.index.month).transform("mean"))          # June 1941, as Scripts 48h, 48m and 48n
    cols = {nw(k): v for k, v in cols.items()}
    wells = [nw(w) for w in open_set_wells()]
    own = pd.read_csv(paths.OUT_48M_SHIFTS, index_col="month", parse_dates=True).reindex(index=cl.index, columns=wells)
    n48 = pd.read_csv(paths.OUT_48N_REPORT_NUMBERS).set_index("Parameter")["Value"]
    k, c0 = float(n48["levelcheck_ceiling_share"]), float(n48["levelcheck_ceiling_m"])
    share_dome = float(pd.read_csv(paths.OUT_48M_REPORT_NUMBERS).set_index("Parameter")["Value"]["dome_share_dome"])
    at = cl.index.get_loc
    S = own.to_numpy().T
    W = s48n.Wells(cl["P_m"].to_numpy(), cl["PET"].to_numpy(), {"dome": list(S)},
                   at(pd.Timestamp(config.COMPARISON_WINDOW_START)), at(pd.Timestamp(config.RECORD_FIT_START)), at(pd.Timestamp(config.REFERENCE_CUTOFF_DATE)) + 1)
    H = [lev[cols[w]].reindex(cl.index).to_numpy(float) for w in wells]
    mo, rec = cl.index.month.to_numpy(), slice(W.first, W.stop)
    inrec = np.zeros(len(cl), bool)
    inrec[rec] = True
    dry = inrec & np.isin(mo, config.SUMMER_DRY_CLIMATE_MONTHS)
    pr = pd.read_csv(paths.OUT_48M_PROJ)
    step(f"share {k:g}, ceiling {c0:g} m, {len(wells)} wells")

    phase(2, "The ceiling on the recorded weather and ahead")
    rn, rows = ReportNumbers(), []
    now = 100 * float((S[:, rec] > c0).mean())
    rn.add("ceilahead_at_ceiling_now_pct", now, unit="%", note="well-months since January 2010 in which the fitted level is at Script 48n's ceiling, 43 open wells, recorded weather")
    for scen, sc in config.UKCP18_SCENARIOS.items():
        sP, sE = (np.asarray(x)[mo - 1] for x in scenario_scales_12(sc))
        X = s48n.Wells(W.P * sP, W.E * sE, W.shifts, W.lo, W.first, W.stop)
        move = pr[pr["scenario"].eq(scen)].set_index("well")["level_shift_m"].reindex(wells).to_numpy() / share_dome
        then = 100 * float(((S + move[:, None])[:, rec] > c0).mean())
        rn.add(f"ceilahead_at_ceiling_{scen}_pct", then, unit="%", note=f"the same with the UKCP18 {scen} factors, sustained")
        for up in RAISED:
            c, v = c0 + up, []
            for h, sh, dz in zip(H, S, move):
                s0, s1 = np.minimum(sh, c), np.minimum(sh + dz, c)
                f = W.fit(h, s0, k)[0]
                v.append(float((X.run(f, s1, k) - W.run(f, s0, k))[dry].mean()))
            rows.append(dict(scenario=scen, raised_m=up, ceiling_m=c, share=k, summer_change_m=float(np.median(v)), at_ceiling_pct=100 * float(((S + move[:, None])[:, rec] > c).mean())))
            rn.add(f"ceilahead_summer_{scen}_{name(up)}_m", rows[-1]["summer_change_m"], unit="m", note=f"UKCP18 {scen}: sustained summer change, the same share, the ceiling " + ("taken away" if np.isinf(up) else f"raised by {up:g} m"))
        gap = abs([r for r in rows if r["scenario"] == scen][0]["summer_change_m"] - float(n48[f"levelcheck_summer_{scen}_ceiling_m"]))
        if gap > MATCH_TOL:
            raise SystemExit(f"48z: the {scen} fall at the unraised ceiling differs from Script 48n's by {gap:.2g} m; run 48m and 48n first")
    T = pd.DataFrame(rows)
    T.to_csv(out / paths.OUT_48Z_TABLE.name, index=False, float_format="%.5g")
    print(T.round(3).to_string(index=False))

    phase(3, "How high the dome stood in 2000-01")
    med = own.median(axis=1)
    for key, v, t in (("wet2000", med[WET[0]:WET[1]], "2000 and 2001, when no well was read"), ("since2010", med.iloc[rec], "January 2010 to the cutoff")):
        rn.add(f"ceilahead_peak_{key}_m", float(v.max()), unit="m", note=f"highest monthly shift of the modelled dome, median over the 43 wells, {t}")
        step(f"{key}: {v.max():.2f} m in {v.idxmax():%B %Y}")
    rn.save(out / paths.OUT_48Z_REPORT_NUMBERS.name)
    figure(med, c0, T, out / paths.OUT_48Z_FIG.name)
    step(f"at the ceiling {now:.0f} % of well-months since 2010")
    saved(f"{out.name}: 1 table, 1 figure, report numbers")
    done(SCRIPT_ID)
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[2])
    ap.add_argument("--out", help="write here instead of outputs/ (a trial)")
    raise SystemExit(main(ap.parse_args().out))
