"""
48r_transfer_distance.py - borrowed balance-level coefficients against the distance to the donor
================================================================================================

A step of its own (CLAUDE.md section 1). SQ-37. Martin, NRG coordinator thread, 2026-12-31: 16:21 UTC "In the neighboring well analysis,
shouldn't we also have an analysis by distance?"; 18:54 UTC "Add the neighbors by distance step."

METHOD
  Script 50c's neighbour test, with every open-dune well as a donor for every other instead of the nearest alone. The balance-level model is
  fitted at each well before config.MODEL_AB_SPLIT_DATE and its coefficients are run at another well from that well's first later reading.
    raw        the donor's balance level is taken over as it stands, a depth below the ground
    corrected  it is first moved by the difference between the two wells' depths to water in one month when both were read: the first such month
               after the split. (Martin, 19:05 and 19:10 UTC: correct for the difference in levels, and compare the raw levels with that.)
  Raw, corrected and own runs are all scored on the same months, those after the config.TRANSFER_CORRECTION_MONTHS[-1]-th shared month, so that no
  month used for a correction is scored: r2 (shape), the mean error's size (level) and NSE. Corrections from more months are run beside it, and at
  each well's nearest donor (Script 50c's, any land cover) the single reading is also taken in each of the first twelve shared months in turn, to
  show how much the choice of month matters.
  Bands of distance (config.TRANSFER_DISTANCE_BANDS_M): the median donor of each well in a band, then the median over the wells, so that a well
  with many donors counts once. Within each well, the rank correlation of each raw score with distance over all its donors.

LIMITS
  Added after trials had shown the result: a description, no verdict; Script 50c's rule, set for raw coefficients, stands. The pairs are not
  independent (43 wells, each used many times), so no p-value is given over pairs. The wells of one band are not those of the next. The correction
  needs the donor to be read still, and carries the misreading of a single visit.

READS   01_climate.csv, 01_wells_clean.csv, 01_locations.csv, 03_03 (as Script 50c loads them), 50_50_neighbour_transfer.csv (the check)
OUTPUTS (outputs/48r_transfer_distance/, paths.DIR_48R; --out writes elsewhere, for a trial)
  48r_01_pairs.csv, 48r_02_by_distance.csv, 48r_03_transfer_distance.png, 48r_04_nearest_donor.csv, 48r_05_decision_tree.png, 48r_report_numbers.csv (transferdist_*)
"""
from __future__ import annotations

__version__ = "1.2.0"  # 2027-01-01 (changelog 2027-01-01zg; Martin, NRG coordinator thread, 21:45 UTC: "the graph G3 seems to be a bit of a mess"): the distance figure is one panel, the level only, medians and the middle half of the wells; 48r_02 gains those quartiles. Was "1.1.0"  # 2026-12-31 (changelog 2026-12-31j; Martin, NRG coordinator thread, 19:32 UTC): Paper M's decision tree with three outcomes. Was "1.0.0"  # Hollingham (2026) - 2026-12-31 (changelog 2026-12-31h; SQ-37; Martin, NRG coordinator thread, 16:21 and 18:54 UTC). First issue.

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
from scipy.stats import spearmanr                             # noqa: E402

from utils import config, paths                               # noqa: E402
from utils.console_utils import banner, done, phase, result, saved  # noqa: E402
from utils.data_utils import normalize_well_name              # noqa: E402
from utils.render_utils import apply_house_style, render_figure  # noqa: E402
from utils.report_numbers_utils import ReportNumbers          # noqa: E402
from utils.config import OPEN_SET_NAME as OPEN                   # noqa: E402
from utils.well_sets import open_set_wells                    # noqa: E402

SCRIPT_ID = "48r"
SCORES = {"r2": "r2", "abs_bias_m": "size of the mean error", "nse": "NSE"}
FAR_OFF_M = 0.5                                               # a well whose median donor misses its level by more than this borrows badly
MONTHS = config.TRANSFER_CORRECTION_MONTHS
STILL = 1e-6                                                  # own and nearest runs must repeat Script 50c's
RAW, BORROWED = "#b8a07e", "#2b6ca3"


def script_50c():
    spec = importlib.util.spec_from_file_location("_s50c_for_48r", REPO / "src" / "50c_transfer.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def score(run: pd.Series, obs: pd.Series) -> dict:
    e = run.reindex(obs.index) - obs
    return dict(n=len(obs), r2=float(np.corrcoef(obs, run.reindex(obs.index))[0, 1] ** 2), bias_m=float(e.mean()), abs_bias_m=abs(float(e.mean())),
                nse=float(1 - (e ** 2).sum() / ((obs - obs.mean()) ** 2).sum()))


class Runs:
    """One fit before the split per well, and any well run on any other's coefficients."""

    def __init__(self, m):
        self.m = m
        lev, cols, self.cl, master = m.load_inputs()
        self.split = pd.Timestamp(config.MODEL_AB_SPLIT_DATE)
        loc = pd.read_csv(paths.INT_LOCATIONS)
        self.xy = {normalize_well_name(r.Name): (float(r.E), float(r.N)) for r in loc.itertuples()}
        self.fits, self.late, self.obs = {}, {}, {}
        for w in master["_n"]:
            h = lev[cols[w]].dropna()
            f = m.fit_frame(m.build_ssm_frame(h[h.index < self.split], self.cl, lag=m.HEADLINE_LAG, drainage_datum=m.DRAINAGE_DATUM), True)
            t = h[h.index >= self.split]
            if f is None or len(t) < 2:
                continue
            k = normalize_well_name(w)
            self.fits[k], self.late[k] = f, t
            self.obs[k] = m.drop_filled(t.iloc[1:], w)        # D-387: a filled month is neither scored nor used for a correction

    def run(self, k: str, d: str, shift: float = 0.0) -> pd.Series:
        m, f, t = self.m, self.fits[d], self.late[k]
        ix = pd.date_range(t.index[0], t.index[-1], freq="MS")
        c = self.cl.reindex(ix)
        return pd.Series(m.simulate_ssm(float(t.iloc[0]), c["P_m"].values[1:], c["PET"].values[1:], f["beta_1_recharge"], f["beta_2_atmospheric_draw"],
                                        f["beta_3_drainage"], drainage_datum=m.run_datum(f, True, m.DRAINAGE_DATUM) + shift), index=ix[1:])

    def pair(self, k: str, d: str, each_month: bool = False) -> dict:
        o = self.obs[k]
        row = dict(well=k, donor=d, distance_m=float(np.hypot(self.xy[k][0] - self.xy[d][0], self.xy[k][1] - self.xy[d][1])))
        raw = self.run(k, d)
        row.update({f"all_{q}": v for q, v in score(raw, o).items()})
        both = o.index.intersection(self.obs[d].index)
        if len(both) <= MONTHS[-1]:
            raise SystemExit(f"48r: {k} and {d} share too few months after the split")
        o = o[o.index > both[MONTHS[-1] - 1]]
        gap = self.obs[d][both] - self.obs[k][both]           # how much higher the water stands below ground at the donor: the level goes down by it
        row.update({f"raw_{q}": v for q, v in score(raw, o).items()})
        for j in MONTHS:
            row.update({f"corr{j}_{q}": v for q, v in score(self.run(k, d, float(gap.iloc[:j].mean())), o).items() if q != "n"})
        if each_month:
            z = [score(self.run(k, d, float(gap.iloc[j])), o) for j in range(12)]
            row.update(any_month_abs_bias_m=float(np.median([q["abs_bias_m"] for q in z])), worst_month_abs_bias_m=max(q["abs_bias_m"] for q in z),
                       any_month_nse=float(np.median([q["nse"] for q in z])), worst_month_nse=min(q["nse"] for q in z))
        return row


def nearest_50c() -> pd.DataFrame:
    ref = pd.read_csv(paths.OUT_50_NEIGHBOUR)
    ref = ref[(ref["form"] == "B") & ref["source"].isin(["own", "neighbour"])].assign(well=lambda d: d["well"].map(normalize_well_name))
    ref["donor"] = np.where(ref["source"] == "own", ref["well"], ref["neighbour"].map(normalize_well_name, na_action="ignore"))
    return ref


def repeats_50c(T: pd.DataFrame, ref: pd.DataFrame, need: int) -> None:
    j = T.merge(ref[["well", "donor", "source", "r2", "bias_m", "nse"]], on=["well", "donor"])
    if len(j) < need:
        raise SystemExit(f"48r: only {len(j)} of the runs are held by Script 50c, {need} expected")
    gap = max(float((j[f"all_{c}"] - j[c]).abs().max()) for c in ("r2", "bias_m", "nse"))
    if not gap <= STILL:
        raise SystemExit(f"48r: the runs do not repeat Script 50c's (largest gap {gap:.2g})")
    result("Repeats Script 50c", f"{len(j)} runs, largest gap {gap:.1g}")


def label(lo: float, hi: float) -> str:
    if hi == config.TRANSFER_DISTANCE_BANDS_M[-1]:
        return f"over {lo:g}"
    return f"under {hi:g}" if lo == 0 else f"{lo:g}\u2013{hi:g}"


def figure(per: pd.DataFrame, own: pd.DataFrame, B: pd.DataFrame, out: Path) -> None:
    """One question, one panel: how far out is the borrowed level, by distance? The r2, which hardly changes, is in 48r_02."""
    apply_house_style()
    fig, ax = plt.subplots(figsize=(6.6, 3.7))
    for how, colour, lab, dx in (("raw", RAW, "neighbour's level as it stands", -0.1), ("corr1", BORROWED, "level corrected by one shared reading", 0.1)):
        x, y = np.arange(len(B)) + dx, B[f"{how}_abs_bias_m"].to_numpy()
        ax.vlines(x, B[f"{how}_abs_bias_q25_m"], B[f"{how}_abs_bias_q75_m"], color=colour, lw=6, alpha=0.35, zorder=2)
        ax.plot(x, y, "o-", color=colour, ms=7, lw=1.6, zorder=4, label=lab)
    m = float(own["raw_abs_bias_m"].median())
    ax.axhline(m, color="black", lw=1.1, ls="--", zorder=3, label=f"the well's own coefficients ({m:.2f} m)")
    ax.set_xticks(range(len(B)), [f"{b}\n({n})" for b, n in zip(B["band"], B["n_wells"])], fontsize=8.5)
    ax.set_xlabel("distance to the neighbour (m); wells in brackets", fontsize=9)
    ax.set_ylabel("how far out the level is (m)", fontsize=9)
    ax.set_ylim(0.0, 1.4 * float(B["raw_abs_bias_q75_m"].max()))
    ax.tick_params(axis="y", labelsize=8.5)
    ax.legend(fontsize=8.5, loc="upper left", frameon=False)
    fig.tight_layout()
    render_figure(fig, out / paths.OUT_48R_FIG.name)
    plt.close(fig)


def tree_figure(nums: dict, out: Path) -> dict:
    """Paper M's decision tree (Martin, 2026-12-31 19:32 UTC: a drier-shift row past its limit and "drainage not
    identified" read as one conclusion). Three outcomes, not a tick and a cross: usable; usable with an allowance; no
    projection. The neighbour's column takes the level corrected by one shared reading, the method since SQ-37."""
    from matplotlib.patches import FancyBboxPatch
    def table(q):
        t = pd.read_csv(q)
        return dict(zip(t["Parameter"].astype(str), pd.to_numeric(t["Value"], errors="coerce")))
    r39, r48, r50 = table(paths.OUT_39_REPORT_NUMBERS), table(paths.OUT_48_REPORT_NUMBERS), {**table(paths.OUT_50A_REPORT_NUMBERS), **table(paths.OUT_50B_REPORT_NUMBERS), **table(paths.OUT_50C_REPORT_NUMBERS)}
    f = pd.read_csv(paths.OUT_48G_PER_WELL)
    f = f[(f["group"] == "main forest") & ~f["beta3_identified_balance_window"].astype(bool)]
    nf, n_f = float(f["nse_balance_fwd"].median()), len(f)
    L = f"L{config.RECLEN_MIN_FIT_MONTHS}"
    own, short = r39["ccw_1930_open_bias_m_median_B"], r50[f"reclen_ccw_bias_m_B_median_{L}_end_open"]
    nb, lim = r50["transfer_ccw_B_median_bias_m_neighbour_open"], r39["ccw_modern_window_oos_abs_bias_max_m"]
    allow = f"allow about {max(own, short, nb):.1f} m"
    hi = lambda x: f"{abs(x):.2f} m too {'high' if x > 0 else 'low'}"
    over = {3: "All", 2: "Two", 1: "One", 0: "None"}[sum(abs(x) > lim for x in (own, short, nb))]
    INK, MUTED = "#1b1b1b", "#6b7280"
    GO, WARN, STOP, PLAIN = ("#e7f5ec", "#1a7f37"), ("#fff4db", "#b7791f"), ("#fdecea", "#b42318"), ("#f4f6f8", "#9aa4ae")
    X, W = [12.5, 37.5, 62.5, 87.5], 22.5
    cols = ["Own coefficients", "Own coefficients,\nabout eight years", f"Own coefficients,\n{config.RECLEN_MIN_FIT_MONTHS} months",
            "Neighbour's,\nlevel corrected by\none shared reading"]
    rows = [("The coming years", [(f"NSE {nf:.2f}\n(median of {n_f}\nmain-forest wells)", GO), (f"NSE {r48['modelab_nse_fwd_B_median_' + OPEN]:.2f}", GO),
                                  (f"NSE {r50[f'reclen_nse_fwd_B_median_{L}_' + OPEN]:.2f}", GO),
                                  (f"NSE {nums['nearest_open_corr1_nse']:.2f}\n(own {nums['nearest_open_own_nse']:.2f}, same months)", GO)]),
            ("Another climate's seasons (Ranwell, 1951–53)", [("not tested", PLAIN), (f"NSE {r50['ranwell_nse_median_model_b']:.2f}", GO),
                                  (f"NSE {r50[f'reclen_ranwell_nse_B_median_{L}_end']:.2f}, last {config.RECLEN_MIN_FIT_MONTHS} months\nNSE {r50[f'reclen_ranwell_nse_B_median_{L}_start']:.2f}, first {config.RECLEN_MIN_FIT_MONTHS} months", GO), ("in effect the same test:\nold sites, modern wells", PLAIN)]),
            ("A lasting drier climate (tested on 1989–96)", [("no projection: the record\ndoes not say what level\nit would settle at", STOP), (f"{hi(own)}:\n{allow}", WARN),
                                  (f"{hi(short)}:\n{allow}", WARN), (f"{hi(nb)}\n(level not corrected):\n{allow}", WARN)])]
    fig, ax = plt.subplots(figsize=(7.5, 6.3)); ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")
    def box(x, y, w, h, t, c, bold=False, fs=7.4):
        ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.4,rounding_size=1.2", fc=c[0], ec=c[1], lw=0.9))
        ax.text(x, y, t, ha="center", va="center", fontsize=fs, color=INK, weight="bold" if bold else "normal")
    def arrow(a, b, c, d):
        ax.annotate("", xy=(c, d), xytext=(a, b), arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=0.9, shrinkA=0, shrinkB=0))
    white = ("#ffffff", "#9aa4ae")
    box(50, 96, 50, 5, "Does the well's record identify its drainage?", PLAIN, True, 7.8)
    box(X[0], 83, W, 7, "No\n(e.g. most wells under\nthe main forest)", PLAIN, True, 7.2); box(62.5, 84, 18, 5, "Yes", PLAIN, True)
    arrow(40, 93, X[0], 87.3); arrow(54, 93, 62.5, 87.2)
    for x, h in zip(X, cols):
        box(x, 69, W, 8.5, h, white, True, 7)
        arrow(*((x, 79) if x == X[0] else (62.5, 81.1)), x, 73.9)
    for k, (name, cells) in enumerate(rows):
        y = 54 - 17 * k
        ax.text(X[0] - W / 2, y + 7.2, name, ha="left", va="center", fontsize=7.4, color=MUTED, style="italic")
        for x, (t, c) in zip(X, cells):
            box(x, y, W, 9, t, c, fs=7)
    for x, c, t in ((14, GO, "usable"), (35, WARN, "usable with an allowance"), (72, STOP, "no projection")):
        ax.add_patch(FancyBboxPatch((x, 7.2), 3, 2.2, boxstyle="round,pad=0.1,rounding_size=0.5", fc=c[0], ec=c[1], lw=0.9)); ax.text(x + 4.5, 8.3, t, va="center", fontsize=7)
    ax.text(50, 2.4, f"{over} of the three 1989–96 errors exceed the model's largest error over any modern span as long before the years fitted ({lim:.2f} m).\n"
                     "The fitted-level model, medians: the open-dune wells for the coming years, three sites for 1951–53, open-ground wells for 1989–96.",
            ha="center", va="center", fontsize=6.4, color=MUTED)
    render_figure(fig, out / paths.OUT_48R_TREE_FIG.name); plt.close(fig)
    return {"n": n_f, "nse": nf}


def main(out: str | None = None) -> int:
    banner(SCRIPT_ID, "Borrowed coefficients against distance (SQ-37)", __version__)
    out = Path(out) if out else paths.DIR_48R
    out.mkdir(parents=True, exist_ok=True)

    phase(1, "Every open-dune well on every other's coefficients")
    R = Runs(script_50c())
    wells = sorted(map(normalize_well_name, open_set_wells()))
    if set(wells) - set(R.fits):
        raise SystemExit(f"48r: open-dune wells without a fit: {sorted(set(wells) - set(R.fits))}")
    T = pd.DataFrame([R.pair(k, d) for k in wells for d in wells])
    ref = nearest_50c()
    repeats_50c(T, ref, len(wells))
    T.to_csv(out / paths.OUT_48R_PAIRS.name, index=False, float_format="%.6g")
    own = T[T["well"] == T["donor"]].set_index("well")
    X = T[T["well"] != T["donor"]].copy()

    phase(2, "By distance")
    edges = list(config.TRANSFER_DISTANCE_BANDS_M)
    if X["distance_m"].max() > edges[-1]:
        raise SystemExit("48r: a pair lies beyond the last band")
    labs = [label(a, b) for a, b in zip(edges, edges[1:])]
    X["band"] = pd.cut(X["distance_m"], edges, labels=labs).astype(str)
    cols = [f"{how}_{c}" for how in ("raw", "corr1") for c in SCORES]
    per = X.groupby(["band", "well"])[cols].median().reset_index()
    B = per.groupby("band")[cols].median().reindex(labs)
    B["n_wells"], B["n_pairs"] = per.groupby("band").size(), X.groupby("band").size()
    for how in ("raw", "corr1"):                                   # the middle half of the wells, for the figure
        for q in (25, 75):
            B[f"{how}_abs_bias_q{q}_m"] = per.groupby("band")[f"{how}_abs_bias_m"].quantile(q / 100)
    B = B.reset_index()
    B.to_csv(out / paths.OUT_48R_BANDS.name, index=False, float_format="%.5g")
    figure(per, own, B, out)

    rr = ReportNumbers()
    rr.add("transferdist_n_wells", len(own), unit="wells", note="open-dune wells, each a target and a donor")
    rr.add("transferdist_n_pairs", len(X), unit="pairs", note="well and donor pairs, a well with itself left out")
    names = {"raw": "the donor's level as it stands", "corr1": "the donor's level corrected by one shared reading"}
    for c, what in SCORES.items():
        u = "m" if c == "abs_bias_m" else "-"
        rr.add(f"transferdist_own_{c}", float(own[f"raw_{c}"].median()), unit=u, note=f"median {what}, each open-dune well on its own coefficients, over the months the borrowed runs are scored on")
        for how, lab in names.items():
            for i, r in B.iterrows():
                rr.add(f"transferdist_{how}_band{i + 1}_{c}", float(r[f"{how}_{c}"]), unit=u, note=f"{lab}: median over {r['n_wells']} wells of the median {what} over the donors {r['band']} m away")
            result(f"{what}, {how}", f"own {own[f'raw_{c}'].median():.3f}; " + "; ".join(f"{r['band']} {r[f'{how}_{c}']:.3f}" for _, r in B.iterrows()))
        q = pd.Series({w: spearmanr(d["distance_m"], d[f"raw_{c}"]).statistic for w, d in X.groupby("well")})
        worse = int((q > 0).sum() if c == "abs_bias_m" else (q < 0).sum())
        rr.add(f"transferdist_within_worse_{c}", worse, unit="wells", note=f"wells where the raw {what} worsens with distance (sign of the rank correlation), of {len(q)}")
    for i, r in B.iterrows():
        rr.add(f"transferdist_band{i + 1}_n_wells", int(r["n_wells"]), unit="wells", note=f"wells with a donor {r['band']} m away")
    off = X.groupby("well")[["raw_abs_bias_m", "corr1_abs_bias_m"]].median()
    off = off[off["raw_abs_bias_m"] > FAR_OFF_M].sort_values("raw_abs_bias_m")
    rr.add("transferdist_n_wells_off", len(off), unit="wells", note=f"wells whose median donor misses the level by more than {FAR_OFF_M:g} m uncorrected: {', '.join(w.upper() for w in off.index)}")
    rr.add("transferdist_wells_off_corrected_max_m", float(off["corr1_abs_bias_m"].max()), unit="m", note="the largest median miss of those wells once corrected by one reading")
    result("Off uncorrected", off.round(2).to_dict("index"))
    P = X.set_index(["well", "donor"])
    for a, b in (("nw1", "nw2"), ("nw2", "nw1")):
        for how in names:
            rr.add(f"transferdist_{a}_on_{b}_{how}_abs_bias_m", float(P.loc[(a, b), f"{how}_abs_bias_m"]), unit="m", note=f"{a.upper()} on {b.upper()}'s coefficients, {names[how]}")
    rr.add("transferdist_nw1_nw2_distance_m", float(P.loc[("nw1", "nw2"), "distance_m"]), unit="m", note="distance from NW1 to NW2")

    phase(3, "The nearest donor, with the forest wells")
    near = ref[(ref["source"] == "neighbour") & ref["well"].isin(R.fits) & ref["donor"].isin(R.fits)]
    N = pd.DataFrame([R.pair(r.well, r.donor, each_month=True) for r in near.itertuples()])
    repeats_50c(N, ref, len(N))
    groups = {"open": set(wells), "coastal": set(map(normalize_well_name, config.WELLSET_COASTAL_FOREST)), "main": set(map(normalize_well_name, config.WELLSET_MAIN_FOREST_10))}
    N["group"] = N["well"].map(lambda w: next((g for g, v in groups.items() if w in v), "other"))
    O = pd.DataFrame([R.pair(w, w) for w in N["well"]]).set_index("well")
    for c in SCORES:
        N[f"own_{c}"] = N["well"].map(O[f"raw_{c}"])
    N.to_csv(out / paths.OUT_48R_NEAREST.name, index=False, float_format="%.6g")
    for g in groups:
        z = N[N["group"] == g]
        rr.add(f"transferdist_nearest_{g}_n", len(z), unit="wells", note=f"{g}: wells run on their nearest donor")
        for how, lab in (("own", "own coefficients"), ("raw", names["raw"]), *((f"corr{j}", f"the donor's level corrected by {j} shared reading{'s' if j > 1 else ''}") for j in MONTHS)):
            for c, what in SCORES.items():
                rr.add(f"transferdist_nearest_{g}_{how}_{c}", float(z[f"{how}_{c}"].median()), unit="m" if c == "abs_bias_m" else "-", note=f"{g}, nearest donor, {lab}: median {what} over {len(z)} wells")
        rr.add(f"transferdist_nearest_{g}_n_corrected_better", int((z["corr1_abs_bias_m"] < z["raw_abs_bias_m"]).sum()), unit="wells", note=f"{g}: wells whose level is nearer once corrected by one reading, of {len(z)}")
        rr.add(f"transferdist_nearest_{g}_any_month_abs_bias_m", float(z["any_month_abs_bias_m"].median()), unit="m", note=f"{g}: median miss with the one reading taken in a typical one of the first twelve shared months")
        rr.add(f"transferdist_nearest_{g}_worst_month_abs_bias_m", float(z["worst_month_abs_bias_m"].median()), unit="m", note=f"{g}: median miss with the one reading taken in the worst of the first twelve shared months")
        result(f"{g} ({len(z)})", "; ".join(f"{h} {z[h + '_r2'].median():.2f}/{z[h + '_abs_bias_m'].median():.3f}/{z[h + '_nse'].median():.2f}" for h in ("own", "raw", *(f"corr{j}" for j in MONTHS)))
               + f"; any month {z['any_month_abs_bias_m'].median():.3f}, worst {z['worst_month_abs_bias_m'].median():.3f}; corrected nearer at {(z['corr1_abs_bias_m'] < z['raw_abs_bias_m']).sum()}")
    d = N[N["group"] == "open"]
    tr = tree_figure({"nearest_open_corr1_nse": float(d["corr1_nse"].median()), "nearest_open_own_nse": float(d["own_nse"].median())}, out)
    rr.add("transferdist_main_unidentified_n", tr["n"], unit="wells", note="main-forest wells whose beta_3 the comparison window does not identify (Script 48g)")
    rr.add("transferdist_main_unidentified_nse_fwd", tr["nse"], unit="-", note="their median NSE forecast past January 2018, own coefficients (Script 48g)")
    rr.save(out / paths.OUT_48R_REPORT_NUMBERS.name)
    saved(f"{out.name}: 3 tables, 2 figures, report numbers")
    done(SCRIPT_ID)
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--out", help="write here instead of outputs/ (a trial)")
    raise SystemExit(main(ap.parse_args().out))
