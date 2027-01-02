"""
48g_forest.py - The balance-level and fixed-floor models under the forest
=========================================================================

A pipeline step of its own (CLAUDE.md section 1). Martin, NRG coordinator thread, 2026-12-29: "Yes, the forest needs its
own section. Part of this is about why the fixed floor model works better underneath the forest. It's one of the
findings"; and of NW11, "it's still within the main forest. I don't agree with it being left out" (D-393: ten wells,
config.WELLSET_MAIN_FOREST_10). It gathers, from outputs already written, every number that section quotes. No fit is made.

METHOD
  Wells: the main forest (10) and the coastal forest (5).
  1. The January 2018 split by floor: the balance level (Script 48's fitted-floor model B), fixed floors at
     config.FOREST_FLOOR_DEPTHS_M (Script 50b's 50_07) and the TLM; the median error of each run; the wells at which a
     fixed floor beats the balance level.
  2. Whether the record identifies the drainage: beta_3 > 0 with p < 0.05 on the comparison window (03_master_data) and
     on the full record (Script 50a's 50_01); how far the balance level moves between those fits, and on the open wells.
  3. The forward score by months fitted (50_01), and the reverse run's error year by year, by stand (50_48).
  4. The four wells with a forest link read in 1989-96 (Script 39's 39_10).
  5. SQ-19: the level against four open wells before and after the 1993 felling and since
     (notes/reference/QUESTION_REGISTER.md; constants config.FOREST_*).
  6. CEH12 on the bedrock ridge against CEH14 on its flank.

OUTPUTS (outputs/48g_forest/, paths.DIR_48G; --out writes elsewhere, for a trial)
  48g_01_forest_per_well.csv, 48g_02_reverse_offsets.csv, 48g_03_before_after_1993.csv, 48g_04_forest.png,
  48g_report_numbers.csv (forest_*)
"""
from __future__ import annotations

__version__ = "1.0.2"  # 2026-12-31 (changelog 2026-12-31j; D-400): the text it writes says "fitted level", not "balance level"; earlier: 2026-12-30 (changelog 2026-12-30b; SQ-27): the fixed floor's depth in every label is read from DRAINAGE_DATUM, to one decimal, so that Script 48l can run this script at 3.0 m. No value moves. Was "1.0.0"  # Hollingham (2026) - 2026-12-29 (changelog 2026-12-29e; D-393, SQ-19; Martin, NRG coordinator thread: "Yes, do the full pipeline run."). First issue.

import argparse
import json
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
from shapely.geometry import Point, shape                     # noqa: E402

from utils import config, paths                               # noqa: E402
from utils.paths import (DIR_48G, OUT_48G_REPORT_NUMBERS, OUT_48G_PER_WELL, OUT_48G_OFFSETS, OUT_48G_FELLING,  # noqa: E402
                         OUT_48G_FIG)
from utils.data_utils import normalize_well_name              # noqa: E402
from utils.render_utils import apply_house_style, render_figure  # noqa: E402
from utils.report_numbers_utils import ReportNumbers          # noqa: E402
from utils.console_utils import banner, phase, done, step, info, saved, result  # noqa: E402
from utils.well_sets import open_set_wells                    # noqa: E402

SCRIPT_ID = "48g"
DIRS = {"fwd": "forward", "rev": "backward"}
MAIN, COASTAL = list(config.WELLSET_MAIN_FOREST_10), list(config.WELLSET_COASTAL_FOREST)
STAND_LABELS = {"replanted_2002": "pine replanted 2002", "older_pine": "older pine", "broadleaf": "broadleaf (NW10)", "nw11": "NW11"}
STAND_COLOURS = {"replanted_2002": "#7fb069", "older_pine": "#1f7a4d", "broadleaf": "#c98b2b", "nw11": "#2b6ca3"}
CCW_PAIRS = ("nw9", "nw11", "wmc3", "nw13")
CCW_FORMS = (("B", "balance"), ("A_3.7", "3p7m"), ("A_MHW", "mhw"))      # Script 39's names for the three forms
P_IDENT = 0.05


def read_wells(path) -> pd.DataFrame:
    w = pd.read_csv(path, index_col=0, parse_dates=True)
    w.columns = [normalize_well_name(c) for c in w.columns]
    return w


def by_well(path) -> pd.DataFrame:
    return pd.read_csv(path).assign(well=lambda d: d["well"].map(normalize_well_name))


def dkey(z: float) -> str:
    return f"{z:g}m".replace(".", "p")


def felled_blocks() -> list:
    out = []
    for p in (paths.DATA_FELLING_1998_1, paths.DATA_FELLING_1998_2, paths.DATA_FELLING_1998_3, paths.DATA_BROADLEAF_RESTOCK):
        out += [shape(f["geometry"]) for f in json.loads(Path(p).read_text(encoding="utf-8"))["features"]]
    return out


def before_after(modern: pd.DataFrame) -> tuple[pd.DataFrame, str]:
    """SQ-19. Levels below ground; a constant datum difference between the epochs would shift a well's change by at most
    the offsets the CCW code map gives (0.06 m)."""
    cm = pd.read_csv(paths.CCW_CODE_MAP).dropna(subset=["well"])
    code = {normalize_well_name(w): c for w, c in zip(cm["well"], cm["code"])}
    ccw = pd.read_csv(paths.CCW_DEPTHS)
    ccw = ccw.assign(month=pd.to_datetime(ccw["month"]))
    old = ccw.pivot_table(index="month", columns="code", values="depth_m_bg")
    cens = ccw[ccw["censored_at_pipe_base"].astype(bool)].groupby("code").size()
    ref = list(config.FOREST_FELL_REFERENCE)
    cut = pd.Timestamp(config.FOREST_FELL_AFTER)
    a, b = (pd.Timestamp(x) for x in config.FOREST_MODERN_SPAN)

    def periods(get, against):
        o_, m_ = get(old, True), get(modern, False)
        ro = pd.concat([old[code[r]] for r in against], axis=1).dropna().mean(axis=1)
        rm = pd.concat([modern[r] for r in against], axis=1).dropna().mean(axis=1)
        d, m = (o_ - ro).dropna(), (m_ - rm).dropna()
        return d[d.index < cut], d[d.index >= cut], m[(m.index >= a) & (m.index <= b)]
    rows = []
    for w in (*config.FOREST_FELL_WELLS, config.FOREST_FELL_CONTROL, *ref):
        others = [r for r in ref if r != w]
        pre, post, mod = periods(lambda t, o, w=w: t[code[w]] if o else t[w], others)
        rows.append(dict(well=w, code=code[w], role=("reference (against the other three)" if w in ref else "control"
                                                     if w == config.FOREST_FELL_CONTROL else "beside a felled compartment"),
                         before_m=pre.mean(), after_m=post.mean(), modern_m=mod.mean(), n_before=len(pre), n_after=len(post),
                         n_modern=len(mod), n_at_pipe_base=int(cens.get(code[w], 0)), n_read_1989_96=int(old[code[w]].notna().sum()),
                         modern_first=mod.index.min().strftime("%Y-%m")))
    t = pd.DataFrame(rows).set_index("well")
    t["change_after_m"] = t["after_m"] - t["before_m"]
    t["change_modern_m"] = t["modern_m"] - t["before_m"]
    f = t.loc[list(config.FOREST_FELL_WELLS)]
    spread = float(t.loc[ref, "change_modern_m"].abs().max())
    a_ok = bool((f["change_after_m"] <= 0).all())
    b_ok = bool((f["change_modern_m"] > spread).all())
    v = ("consistent with a slow recovery after felling" if a_ok and b_ok else
         "higher since, timing not shown" if b_ok else "not shown")
    return t, v


def plot(t: pd.DataFrame, sd: pd.DataFrame, off: pd.DataFrame, fig_path) -> None:
    apply_house_style()
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(10.4, 4.2))
    for g, wells, c in (("main forest", MAIN, "#1f7a4d"), ("coastal forest", COASTAL, "#2b6ca3")):
        for d, ls in (("fwd", "-"), ("rev", "--")):
            q = sd[sd["well"].isin(wells) & sd["direction"].eq(d)].groupby("datum_m")["nse"].median()
            q = q[q.index <= 6]
            ax.plot(q.index, q.clip(lower=-0.6), ls=ls, color=c, lw=1.5, label=f"{g} ({len(wells)}), {DIRS[d]}")
            ax.plot([6.45 if d == "fwd" else 6.75], [t.loc[wells, f"nse_balance_{d}"].median()], "o" if d == "fwd" else "s",
                    color=c, mfc=c if d == "fwd" else "white", ms=5.5)
    ax.axvline(config.DRAINAGE_DATUM, color="#8a8a8a", lw=0.9, ls=":")
    ax.text(config.DRAINAGE_DATUM + 0.05, -0.55, f"{config.DRAINAGE_DATUM:.1f} m", fontsize=7, color="#6e6e6e")
    ax.set_xticks([1, 2, 3, 4, 5, 6, 6.6]); ax.set_xticklabels(["1", "2", "3", "4", "5", "6", "fitted\nlevel"])
    ax.set_xlabel("depth of the fixed floor below ground (m)", fontsize=8.5)
    ax.set_ylabel("median NSE, January 2018 split", fontsize=8.5)
    ax.set_ylim(-0.62, 1)
    ax.set_title("(a) No floor forecasts the main forest both ways", fontsize=9, loc="left")
    ax.legend(fontsize=7, frameon=False, loc="lower left", bbox_to_anchor=(0, 0.06))
    for k, lab in STAND_LABELS.items():
        q = off[off["group"].eq(k)]
        bx.plot(q["year"], q["error_m"], "o-", ms=4, lw=1.4, color=STAND_COLOURS[k], label=f"{lab} ({int(q['n_wells'].max())})")
    q = off[off["group"].eq("open")]
    bx.plot(q["year"], q["error_m"], "s--", ms=3.5, lw=1.1, color="#6e6e6e", label=f"open dune ({int(q['n_wells'].max())})")
    bx.axhline(0, color="#8a8a8a", lw=0.8)
    bx.set_ylabel("model less observed, run backward (m)", fontsize=8.5)
    bx.set_xlabel("year", fontsize=8.5)
    bx.set_title("(b) Fitted after 2018, the model runs too high before it", fontsize=9, loc="left")
    bx.legend(fontsize=7, frameon=False, loc="upper left")
    fig.tight_layout()
    render_figure(fig, fig_path)
    plt.close(fig)


def main(out_dir: Path | None = None, no_fig: bool = False) -> int:
    banner(SCRIPT_ID, "The models under the forest (D-393, SQ-19)", __version__)
    out = Path(out_dir) if out_dir else DIR_48G
    out.mkdir(parents=True, exist_ok=True)
    f_well, f_off, f_fell, f_fig, f_rn = (out / p.name for p in (OUT_48G_PER_WELL, OUT_48G_OFFSETS, OUT_48G_FELLING,
                                                                 OUT_48G_FIG, OUT_48G_REPORT_NUMBERS))
    rn = ReportNumbers()

    def add(k, val, u, n):
        rn.add(f"forest_{k}", val, unit=u, note=n)

    phase(1, "The January 2018 split, by floor")
    wells = MAIN + COASTAL
    openw = sorted(open_set_wells())
    ab = by_well(paths.OUT_48_MODEL_AB).set_index("well")
    sd = by_well(paths.OUT_50_SPLIT_DATUM)
    s = by_well(paths.OUT_50_SPLIT_SERIES)
    s = s[~s["filled"].astype(bool)].dropna(subset=["observed_m", "predicted_m"])
    s = s.assign(error=s["predicted_m"] - s["observed_m"], year=pd.to_datetime(s["month"]).dt.year)
    bias = s.groupby(["form", "direction", "well"])["error"].mean()
    t = pd.DataFrame(index=wells)
    t["group"] = ["main forest"] * len(MAIN) + ["coastal forest"] * len(COASTAL)
    for d in DIRS:
        t[f"nse_balance_{d}"] = ab[f"nse_{d}_B"].reindex(wells)
        t[f"nse_tlm_{d}"] = ab[f"nse_{d}_T"].reindex(wells)
        for z in config.FOREST_FLOOR_DEPTHS_M:
            at = config.DRAINAGE_DATUM if z == max(config.FOREST_FLOOR_DEPTHS_M) else z    # the deepest is the project's own floor, or Script 48l's
            q = sd[np.isclose(sd["datum_m"], at) & sd["direction"].eq(d)].set_index("well")["nse"]
            t[f"nse_{dkey(z)}_{d}"] = q.reindex(wells)
        for f, nm in (("B", "balance"), ("A", "3p7m"), ("M", "mhw")):
            t[f"bias_{nm}_{d}_m"] = bias[f, d].reindex(wells)
    floors = [dkey(z) for z in config.FOREST_FLOOR_DEPTHS_M]
    groups = (("main", MAIN, "the main forest"), ("coastal", COASTAL, "the coastal forest"))
    for g, ws, lab in groups:
        add(f"{g}_n", len(ws), "wells", f"wells in {lab} (D-393)" if g == "main" else f"wells in {lab}")
        for d in DIRS:
            for nm in ("balance", "tlm", *floors):
                add(f"{g}_nse_{nm}_{d}", float(t.loc[ws, f"nse_{nm}_{d}"].median()), "", f"{lab}: median split NSE {DIRS[d]}, {'the fitted level' if nm == 'balance' else 'the TLM' if nm == 'tlm' else 'the floor fixed at ' + nm.replace('p', '.').replace('m', ' m')}")
            for nm in floors:
                add(f"{g}_n_{nm}_beats_balance_{d}", int((t.loc[ws, f"nse_{nm}_{d}"] > t.loc[ws, f"nse_balance_{d}"]).sum()), "wells", f"{lab}: wells at which the floor fixed at {nm.replace('p', '.').replace('m', ' m')} scores above the fitted level, {DIRS[d]}")
    rest = [w for w in MAIN if w != "nw11"]
    for d, too in (("fwd", "low"), ("rev", "high")):
        add(f"nw11_nse_balance_{d}", float(t.at["nw11", f"nse_balance_{d}"]), "", f"NW11: split NSE {DIRS[d]}, the fitted level")
        add(f"nw11_nse_3p7m_{d}", float(t.at["nw11", f"nse_3p7m_{d}"]), "", f"NW11: split NSE {DIRS[d]}, the floor at 3.7 m")
        add(f"main_other9_nse_balance_max_{d}", float(t.loc[rest, f"nse_balance_{d}"].max()), "", f"the best of the other nine main-forest wells, split NSE {DIRS[d]}, the fitted level")
        q = t.loc[MAIN, [f"bias_{nm}_{d}_m" for nm in ("balance", "3p7m", "mhw")]]
        q = (q < 0) if too == "low" else (q > 0)
        add(f"main_n_too_{too}_{d}", int(q.all(axis=1).sum()), "wells", f"main-forest wells run too {too} {DIRS[d]} by the fitted level and both fixed floors")
        for g, ws, lab in (("open", openw, "the open wells (D-392)"),):
            fx = sd[np.isclose(sd["datum_m"], config.DRAINAGE_DATUM) & sd["direction"].eq(d)].set_index("well")["nse"].reindex(ws)
            add(f"{g}_share_balance_beats_3p7m_{d}", float((ab[f"nse_{d}_B"].reindex(ws) > fx).mean() * 100), "%", f"{lab}: share at which the fitted level scores above the floor at 3.7 m, {DIRS[d]}")
    step(f"main forest medians: fitted level {t.loc[MAIN, 'nse_balance_fwd'].median():.2f} / {t.loc[MAIN, 'nse_balance_rev'].median():.2f}, "
         f"3.7 m {t.loc[MAIN, 'nse_3p7m_fwd'].median():.2f} / {t.loc[MAIN, 'nse_3p7m_rev'].median():.2f}")

    phase(2, "Whether the record identifies the drainage")
    m = pd.read_csv(paths.INT_MASTER_DATA)
    m.index = m["Name_Original"].map(normalize_well_name)
    rl = by_well(paths.OUT_50_PER_WELL)
    full = rl[rl["experiment"].eq("stability") & rl["placement"].astype(str).eq("all")]
    b3 = {("balance", "window"): (m["beta_3_drainage"], m["pvalue_beta_3"]),
          ("3p7m", "window"): (m["beta_3_drainage_model_a"], m["pvalue_beta_3_model_a"])}
    for f, nm in (("B", "balance"), ("A", "3p7m")):
        q = full[full["form"].eq(f)].set_index("well")
        b3[nm, "full"] = (q["beta_3"], q["p_beta_3"])
    for (nm, bs), (b, p) in b3.items():
        t[f"beta3_{nm}_{bs}"] = b.reindex(wells)
        t[f"beta3_identified_{nm}_{bs}"] = (b.reindex(wells) > 0) & (p.reindex(wells) < P_IDENT)
        for g, ws, lab in groups:
            add(f"{g}_n_beta3_identified_{nm}_{bs}", int(t.loc[ws, f"beta3_identified_{nm}_{bs}"].sum()), "wells", f"{lab}: wells at which beta_3 is above zero with p < {P_IDENT:g}, {'the fitted level' if nm == 'balance' else 'the floor at 3.7 m'}, fitted on {'the comparison window' if bs == 'window' else 'the full record'}")
    shift = (ab["base_depth_B_m"] - m["implied_datum_m"]).abs()
    t["balance_depth_window_m"] = m["implied_datum_m"].reindex(wells)
    t["balance_depth_full_m"] = ab["base_depth_B_m"].reindex(wells)
    t["balance_shift_m"] = shift.reindex(wells)
    add("main_balance_shift_median_m", float(t.loc[MAIN, "balance_shift_m"].median()), "m", "the main forest: median distance the fitted level moves between the comparison-window and full-record fits")
    add("open_balance_shift_median_m", float(shift.reindex(openw).median()), "m", "the open wells (D-392): the same")
    add("main_beta3_balance_window_min", float(t.loc[rest, "beta3_balance_window"].min()), "/month", "the nine main-forest wells other than NW11: lowest beta_3, the fitted level, comparison window")
    add("main_beta3_balance_window_max", float(t.loc[rest, "beta3_balance_window"].max()), "/month", "the nine main-forest wells other than NW11: highest beta_3, the fitted level, comparison window")
    for bs in ("window", "full"):
        add(f"nw11_beta3_balance_{bs}", float(t.at["nw11", f"beta3_balance_{bs}"]), "/month", f"NW11: beta_3, the fitted level, {'comparison window' if bs == 'window' else 'full record'}")
    add("main_identified_balance_full_wells", ", ".join(w.upper() for w in MAIN if t.at[w, "beta3_identified_balance_full"]), "text", "the main-forest wells at which the fitted level identifies beta_3 on the full record")
    add("ceh14_balance_height_above_ground_m", -float(m.at["ceh14", "implied_datum_m"]), "m", "CEH14: height of the fitted level above the ground, comparison window")
    add("ceh14_alpha_m_per_month", float(m.at["ceh14", "alpha"]), "m/month", "CEH14: the constant of the fitted-level fit, the rise a month beyond what its rain, evapotranspiration and drainage terms supply")
    step(f"beta_3 identified in the main forest, fitted level / 3.7 m: window {int(t.loc[MAIN, 'beta3_identified_balance_window'].sum())} / {int(t.loc[MAIN, 'beta3_identified_3p7m_window'].sum())}, "
         f"full record {int(t.loc[MAIN, 'beta3_identified_balance_full'].sum())} / {int(t.loc[MAIN, 'beta3_identified_3p7m_full'].sum())}")

    phase(3, "By months fitted, and year by year")
    fc = rl[rl["experiment"].eq("forecast") & rl["form"].eq("B") & rl["well"].isin(MAIN)]
    for L in config.FOREST_LENGTHS:
        q = fc[fc["length"].astype(str).eq(L)]["nse"].dropna()
        add(f"main_nse_balance_fwd_fit_{L}", float(q.median()), "", f"the main forest: median forward NSE, the fitted level fitted on {'every month' if L == 'full' else L + ' months'} before the split ({len(q)} wells)")
    r = s[s["form"].eq("B") & s["direction"].eq("rev")].groupby(["year", "well"])["error"].mean().unstack()
    gs = {**config.FOREST_STANDS, "main": MAIN, "coastal": COASTAL, "open": openw}
    off = pd.concat([pd.DataFrame({"group": k, "year": r.index, "error_m": r[list(ws)].median(axis=1).to_numpy(),
                                   "n_wells": r[list(ws)].notna().sum(axis=1).to_numpy()}) for k, ws in gs.items()], ignore_index=True)
    y0, y1 = int(r.index.min()), int(r.index.max())
    for k in gs:
        q = off[off["group"].eq(k)].set_index("year")["error_m"]
        for y in (y0, y1):
            add(f"offset_rev_{y}_{k}_m", float(q[y]), "m", f"the fitted-level model run backward: median error (model less observed) in {y}, {STAND_LABELS.get(k, k)}")

    phase(4, "The wells with a forest link in 1989-96")
    tf = by_well(paths.OUT_39_THREE_FORMS)
    for w in CCW_PAIRS:
        q = tf[tf["well"].eq(w)].set_index("form")
        for f, nm in CCW_FORMS:
            add(f"ccw_nse_{nm}_{w}", float(q.at[f, "nse"]), "", f"{w.upper()}: NSE over 1989-96, coefficients of 2018-26, {'the fitted level' if nm == 'balance' else 'the floor at 3.7 m' if nm == '3p7m' else 'the floor at mean high water'}")
        add(f"ccw_bias_balance_{w}_m", float(q.at["B", "bias_m"]), "m", f"{w.upper()}: mean error over 1989-96, the fitted level (model less observed)")

    phase(5, "Before and after the 1993 felling (SQ-19)")
    loc = pd.read_csv(paths.INT_LOCATIONS)
    loc.index = loc["Name"].map(normalize_well_name)
    blocks = felled_blocks()

    def d_block(w):
        p = Point(loc.at[w, "E"], loc.at[w, "N"])
        return min(g.distance(p) for g in blocks)
    t["dist_felled_1993_m"] = [d_block(w) for w in t.index]
    fell, v = before_after(read_wells(paths.INT_WELLS_ALL))
    fell["dist_felled_1993_m"] = [d_block(w) for w in fell.index]
    for w, q in fell.iterrows():
        for c, n in (("before_m", "before July 1993"), ("after_m", "July 1993 to April 1996"), ("modern_m", "January 2010 to November 2017")):
            add(f"fell_{c[:-2]}_{w}_m", float(q[c]), "m", f"{w.upper()}: mean level against {'the other three' if w in config.FOREST_FELL_REFERENCE else 'NW3 to NW6'}, {n}")
        add(f"fell_change_modern_{w}_m", float(q["change_modern_m"]), "m", f"{w.upper()}: rise from before July 1993 to 2010-17 against the open wells")
        add(f"fell_dist_{w}_m", float(q["dist_felled_1993_m"]), "m", f"{w.upper()}: distance to the nearest compartment felled in 1993 (0 = inside)")
    fr = fell.loc[list(config.FOREST_FELL_WELLS), "change_modern_m"]
    add("fell_change_modern_min_m", float(fr.min()), "m", "the smallest rise at the five wells beside a felled compartment")
    add("fell_change_modern_max_m", float(fr.max()), "m", "the largest")
    add("fell_reference_spread_m", float(fell.loc[list(config.FOREST_FELL_REFERENCE), "change_modern_m"].abs().max()), "m", "the most any one reference well moved against the other three over the same years")
    add("fell_dist_max_m", float(fell.loc[list(config.FOREST_FELL_WELLS), "dist_felled_1993_m"].max()), "m", "the farthest of the five from a felled compartment")
    add("fell_nw10_n_at_pipe_base", int(fell.at["nw10", "n_at_pipe_base"]), "months", f"NW10: 1989-96 readings at the pipe base, of {int(fell.at['nw10', 'n_read_1989_96'])}; its rise is a least value")
    add("fell_verdict", v, "text", "SQ-19: whether the level rose beside the 1993 felling, and not at once")
    step(f"SQ-19: {v}")

    phase(6, "The bedrock ridge: CEH12 against CEH14")
    od = read_wells(paths.INT_WELLS_ALL)
    g = pd.read_csv(paths.INT_WELL_ELEVATIONS)
    g.index = g["Name"].map(normalize_well_name)
    dz = ((od["ceh12"] + g.at["ceh12", "ground_elev_m"]) - (od["ceh14"] + g.at["ceh14", "ground_elev_m"])).dropna()
    add("ceh12_n_months", int(od["ceh12"].notna().sum()), "months", "CEH12, on top of the bedrock ridge: months read")
    add("ceh12_above_ceh14_min_m", float(dz.min()), "m", "the least CEH12's water level stood above CEH14's")
    add("ceh12_above_ceh14_max_m", float(dz.max()), "m", "the most")
    add("ceh12_n_months_both", len(dz), "months", "months in which both were read")
    add("ceh12_ceh14_distance_m", float(np.hypot(loc.at["ceh12", "E"] - loc.at["ceh14", "E"], loc.at["ceh12", "N"] - loc.at["ceh14", "N"])), "m", "distance between CEH12 and CEH14")

    miss = t.columns[t.isna().any()].tolist()
    if miss:
        raise SystemExit(f"48g: values missing in {miss}")
    t.rename_axis("well").to_csv(f_well, float_format="%.6g")
    off.to_csv(f_off, index=False, float_format="%.6g")
    fell.to_csv(f_fell, float_format="%.6g")
    for p, n in ((f_well, len(t)), (f_off, len(off)), (f_fell, len(fell))):
        saved(f"{p.name} ({n} rows)")
    if not no_fig:
        plot(t, sd, off, f_fig)
        saved(f_fig.name)
    rn.save(f_rn)
    saved(f"{f_rn.name} ({len(rn.rows)} rows)")
    info(f"{len(MAIN)} main-forest and {len(COASTAL)} coastal-forest wells")
    result("SQ-19", v)
    done(SCRIPT_ID)
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="The models under the forest (D-393, SQ-19)")
    ap.add_argument("--out", type=Path, default=None, help="write here instead of DIR_48G (a trial)")
    ap.add_argument("--no-fig", action="store_true", help="write the CSVs only, no figure")
    args = ap.parse_args()
    raise SystemExit(main(out_dir=args.out, no_fig=args.no_fig))
