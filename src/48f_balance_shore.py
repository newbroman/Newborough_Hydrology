"""
48f_balance_shore.py - Does the sea set the balance level only near the shore?
==============================================================================

A pipeline step of its own (CLAUDE.md section 1). Martin, NRG coordinator thread, 2026-12-29: the balance level "also
explains why the mean high water level doesn't work as well within the interior of the warren, but does work better
towards the coast"; then "Yes, add the new step." The question and its rule are SQ-18 in
notes/reference/QUESTION_REGISTER.md; the constants are config.BALANCE_SHORE_*.

METHOD
  At the 43 open wells of D-392. The balance level is Script 48e's: the fitted floor on the comparison window. The gap
  is how far mean high water lies below it. The shortfall is the fitted floor's January 2018 split NSE (Script 48e) less
  that of the floor at mean high water (Script 50b's 50_41).
  A: Spearman of the gap with the distance from the high-water line.
  B: Spearman of the shortfall with the gap, that distance held fixed, forward and backward.
  p-values are on the effective number of wells, by Script 26d's spatial tests.
  Beside the rule: B with the gap to the mean level read, which no model enters; and the split medians of one fixed
  depth at the median balance level against 3.7 m (Script 50b's 50_07).

OUTPUTS (outputs/48f_balance_shore/, paths.DIR_48F; --out writes elsewhere, for a trial)
  48f_01_balance_shore_per_well.csv, 48f_02_balance_shore.png, 48f_report_numbers.csv (balance_shore_*)
"""
from __future__ import annotations

__version__ = "1.0.1"  # 2026-12-31 (changelog 2026-12-31j; D-400): the text it writes says "fitted level", not "balance level"; earlier: Hollingham (2026) - 2026-12-29 (changelog 2026-12-29d; SQ-18; Martin, NRG coordinator thread: "Yes, add the new step"). First issue.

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
from utils.paths import DIR_48F, OUT_48F_REPORT_NUMBERS, OUT_48F_PER_WELL, OUT_48F_FIG  # noqa: E402
from utils.config import OPEN_SET_NAME                        # noqa: E402
from utils.data_utils import normalize_well_name              # noqa: E402
from utils.render_utils import apply_house_style, render_figure  # noqa: E402
from utils.report_numbers_utils import ReportNumbers          # noqa: E402
from utils.console_utils import banner, phase, done, step, info, saved, result  # noqa: E402

SCRIPT_ID = "48f"
DIRS = {"fwd": "forward", "rev": "backward"}
THIRDS = ("near", "middle", "inland")
GREEN, GREY, BLUE = "#1f7a4d", "#6e6e6e", "#2b6ca3"


def load_sibling(fname: str, alias: str):
    spec = importlib.util.spec_from_file_location(alias, REPO / "src" / fname)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[alias] = mod
    spec.loader.exec_module(mod)
    return mod


def verdict(a_ok: bool, b_ok: list) -> str:
    if a_ok and all(b_ok):
        return "supported"
    return "in part" if a_ok else "not supported"


def plot(t: pd.DataFrame, mhw: float, fig_path) -> None:
    apply_house_style()
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(10.4, 4.2))
    ax.axhline(mhw, color=BLUE, lw=1.3, label=f"mean high water, {mhw:.2f} m OD")
    ax.vlines(t["dist_coast_m"], mhw, t["balance_level_mOD"], color="#cfd8dc", lw=1)
    ax.plot(t["dist_coast_m"], t["mean_level_mOD"], "o", ms=4, mfc="white", mec=GREY, label="mean water level read")
    ax.plot(t["dist_coast_m"], t["balance_level_mOD"], "v", ms=5, color=GREEN, label="fitted level")
    ax.set_ylim(0, None)
    ax.set_xlabel("distance from the high-water line (m)", fontsize=8.5)
    ax.set_ylabel("m OD", fontsize=8.5)
    ax.set_title("(a) The fitted level climbs inland, away from the sea", fontsize=9, loc="left")
    ax.legend(fontsize=7, frameon=False, loc="upper left")
    lo = -0.6
    for d, mk, c in (("fwd", "o", GREEN), ("rev", "s", GREY)):
        y = t[f"nse_mhw_{d}"]
        bx.plot(t["gap_m"], y.clip(lower=lo), mk, ms=4.5, mfc="none", mec=c, label=f"floor at mean high water, {DIRS[d]}")
        bx.axhline(t[f"nse_fitted_{d}"].median(), color=c, lw=1, ls="--", label=f"fitted floor, median, {DIRS[d]}")
    n_off = int((t[["nse_mhw_fwd", "nse_mhw_rev"]] < lo).to_numpy().sum())
    bx.set_ylim(lo - 0.05, 1)
    bx.set_xlabel("depth of mean high water below the fitted level (m)", fontsize=8.5)
    bx.set_ylabel("NSE, January 2018 split", fontsize=8.5)
    bx.set_title("(b) The deeper it lies below, the worse the forecast", fontsize=9, loc="left")
    if n_off:
        bx.text(0.99, 0.97, f"{n_off} below {lo} drawn at {lo}", transform=bx.transAxes, ha="right", va="top", fontsize=6.5)
    bx.legend(fontsize=6.8, frameon=False, loc="lower left", bbox_to_anchor=(0, 0.05))
    fig.tight_layout()
    render_figure(fig, fig_path)
    plt.close(fig)


def main(out_dir: Path | None = None, no_fig: bool = False, per_well: Path | None = None) -> int:
    banner(SCRIPT_ID, "The fitted level from the shore inland (SQ-18)", __version__)
    out = Path(out_dir) if out_dir else DIR_48F
    out.mkdir(parents=True, exist_ok=True)
    f_well, f_fig, f_rn = (out / p.name for p in (OUT_48F_PER_WELL, OUT_48F_FIG, OUT_48F_REPORT_NUMBERS))

    phase(1, "Inputs")
    b = pd.read_csv(per_well or paths.OUT_48E_PER_WELL).set_index("well")
    loc = pd.read_csv(paths.INT_WELL_ELEVATIONS)
    loc.index = loc["Name"].map(normalize_well_name)
    maod = pd.read_csv(paths.INT_WELLS_CLEAN_MAOD, index_col=0, parse_dates=True)
    maod.columns = [normalize_well_name(c) for c in maod.columns]
    e = pd.read_csv(paths.OUT_50_ELEV_DATUM_TESTS)
    e = e[e["datum_kind"].eq("mhw")].assign(well=lambda d: d["well"].map(normalize_well_name))
    sd = pd.read_csv(paths.OUT_50_SPLIT_DATUM).assign(well=lambda d: d["well"].map(normalize_well_name))
    t = pd.DataFrame(index=b.index)
    t["cluster"], t["E"], t["N"] = b["cluster"], loc["E"].reindex(b.index), loc["N"].reindex(b.index)
    t["dist_coast_m"] = loc["dist_coast_m"].reindex(b.index)
    t["ground_mOD"] = loc["ground_elev_m"].reindex(b.index)
    t["balance_level_mOD"] = t["ground_mOD"] - b["balance_depth_m"]
    t["mean_level_mOD"] = [float(maod[w].loc[pd.Timestamp(config.RECORD_FIT_START):].mean()) for w in t.index]
    fit = e[e["test"].eq("fit")].set_index("well")["datum_m"].reindex(t.index)
    mhw = float((t["ground_mOD"] - fit).median())
    t["gap_m"] = t["balance_level_mOD"] - (t["ground_mOD"] - fit)
    t["gap_to_mean_level_m"] = t["mean_level_mOD"] - (t["ground_mOD"] - fit)
    for d in DIRS:
        t[f"nse_fitted_{d}"] = b[f"nse_fitted_{d}"]
        t[f"nse_mhw_{d}"] = e[e["test"].eq(f"split_{d}")].set_index("well")["nse"].reindex(t.index)
        t[f"shortfall_{d}"] = t[f"nse_fitted_{d}"] - t[f"nse_mhw_{d}"]
    t["third"] = pd.qcut(t["dist_coast_m"], 3, labels=THIRDS).astype(str)
    if t.isna().any().any():
        raise SystemExit(f"48f: values missing at {list(t.index[t.isna().any(axis=1)])}")
    info(f"{len(t)} open wells ({OPEN_SET_NAME}); mean high water {mhw:.2f} m OD")

    phase(2, "The gap against the distance from the shore, and the forecast against the gap (SQ-18)")
    s26 = load_sibling("26d_spring_summer_gap.py", "s26d_for_48f")
    x = t.reset_index()
    a = s26.spatial_rank_test(x, "gap_m", "dist_coast_m", group="cluster")
    bt = {(g, d): s26.spatial_partial_test(x, f"shortfall_{d}", g, "dist_coast_m")
          for g in ("gap_m", "gap_to_mean_level_m") for d in DIRS}
    a_ok = a["r"] > 0 and a["p_spatial"] < config.BALANCE_SHORE_P_A
    b_ok = [bt["gap_m", d]["r"] > 0 and bt["gap_m", d]["p_spatial"] < config.BALANCE_SHORE_P_B for d in DIRS]
    v = verdict(a_ok, b_ok)
    step(f"A: rho {a['r']:+.2f}, p {a['p_spatial']:.2g} on {a['neff']:.0f} effective wells")
    for (g, d), r in bt.items():
        step(f"B, {g}, {DIRS[d]}: partial rho {r['r']:+.2f}, p {r['p_spatial']:.2g} on {r['neff']:.0f}")
    step(f"SQ-18: {v}")

    phase(3, "One fixed depth at the median fitted level")
    grid = np.sort(sd["datum_m"].unique())
    bal = float(b["balance_depth_m"].median())
    common = float(grid[np.abs(grid - bal).argmin()])
    fixed = {}
    for nm, dep in (("common", common), ("deep", float(config.DRAINAGE_DATUM))):
        q = sd[np.isclose(sd["datum_m"], dep) & sd["well"].isin(t.index)]
        for d in DIRS:
            fixed[nm, d] = float(q[q["direction"].eq(d)]["nse"].median())
        step(f"floor fixed at {dep:g} m: {fixed[nm, 'fwd']:.2f} forward, {fixed[nm, 'rev']:.2f} backward")
    t.to_csv(f_well, float_format="%.6g")
    saved(f"{f_well.name} ({len(t)} rows)")
    if not no_fig:
        plot(t, mhw, f_fig)
        saved(f_fig.name)

    phase(4, "Report numbers")
    rn = ReportNumbers()

    def add(k, val, u, n):
        rn.add(f"balance_shore_{k}", val, unit=u, note=n)
    add("n_wells", len(t), "wells", f"open wells tested (D-392, {OPEN_SET_NAME})")
    add("mhw_mOD", mhw, "m OD", "mean high water, the floor of Script 50b's elevation form")
    add("a_rho", a["r"], "", "SQ-18 A: Spearman, the depth of mean high water below the fitted level against distance from the high-water line")
    add("a_p", a["p_spatial"], "", "its p on the effective number of wells")
    add("a_neff", a["neff"], "wells", "the effective number of wells")
    for (g, d), r in bt.items():
        k, n = ("b", "the fitted level") if g == "gap_m" else ("b_mean_level", "the mean level read (no model enters)")
        add(f"{k}_rho_{d}", r["r"], "", f"SQ-18 B, {DIRS[d]}: partial Spearman, the shortfall of the floor at mean high water against its depth below {n}, distance held fixed")
        add(f"{k}_p_{d}", r["p_spatial"], "", "its p on the effective number of wells")
    add("verdict", v, "text", "SQ-18: whether the sea sets the fitted level only near the shore, and the floor there fails inland for that reason")
    for th in THIRDS:
        q = t[t["third"].eq(th)]
        nm = {"near": "nearest the shore", "middle": "in the middle", "inland": "farthest inland"}[th]
        add(f"n_{th}", len(q), "wells", f"the third of wells {nm}")
        for c, k, u in (("dist_coast_m", "distance_m", "m"), ("balance_level_mOD", "balance_mOD", "m OD"), ("gap_m", "gap_m", "m"),
                        ("nse_mhw_fwd", "nse_mhw_fwd", ""), ("nse_mhw_rev", "nse_mhw_rev", ""),
                        ("nse_fitted_fwd", "nse_fitted_fwd", ""), ("nse_fitted_rev", "nse_fitted_rev", "")):
            add(f"{k}_{th}", float(q[c].median()), u, f"median of {c}, the third of wells {nm}")
    near = t[t["dist_coast_m"] <= config.BALANCE_SHORE_NEAR_M]
    add("near_n", len(near), "wells", f"wells within {config.BALANCE_SHORE_NEAR_M:g} m of the high-water line")
    for w, r in near.iterrows():
        add(f"level_mOD_{w}", float(r["balance_level_mOD"]), "m OD", f"{w.upper()}'s fitted level, {r['dist_coast_m']:.0f} m from the high-water line")
        for d in DIRS:
            add(f"nse_mhw_{d}_{w}", float(r[f"nse_mhw_{d}"]), "", f"{w.upper()}: split NSE {DIRS[d]}, floor at mean high water")
    add("balance_depth_median_m", bal, "m", "median fitted level, depth below ground")
    add("common_depth_m", common, "m", "the nearest fixed depth Script 50b tested")
    for (nm, d), val in fixed.items():
        add(f"nse_{nm}_{d}", val, "", f"median split NSE {DIRS[d]}, the floor fixed at {'that depth' if nm == 'common' else f'{config.DRAINAGE_DATUM:g} m'} at every open well")
    for d in DIRS:
        add(f"nse_fitted_{d}", float(t[f"nse_fitted_{d}"].median()), "", f"median split NSE {DIRS[d]}, the fitted floor")
    rn.save(f_rn)
    saved(f"{f_rn.name} ({len(rn.rows)} rows)")
    result("SQ-18", v)
    done(SCRIPT_ID)
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="The fitted level from the shore inland (SQ-18)")
    ap.add_argument("--out", type=Path, default=None, help="write here instead of DIR_48F (a trial)")
    ap.add_argument("--per-well", type=Path, default=None, help="Script 48e's per-well table to read, for a trial")
    ap.add_argument("--no-fig", action="store_true", help="write the CSV only, no figure")
    args = ap.parse_args()
    raise SystemExit(main(out_dir=args.out, no_fig=args.no_fig, per_well=args.per_well))
