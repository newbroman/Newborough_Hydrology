"""
48e_balance_level.py - Is the fitted floor a base, or the level where water in balances water out?
===================================================================================================

A pipeline step of its own (CLAUDE.md section 1). Martin, NRG coordinator thread, 2026-12-29: the fitted floor is called
the "balance level"; then "Yes, build the one pipeline step covering the one-way flow and the vapor transpiration and
lake checks". The questions and their rules are SQ-14 to SQ-17 in notes/reference/QUESTION_REGISTER.md, each written
there before its test was first run; the constants are config.BALANCE_*.

QUESTION
  At some open wells the water sometimes stands below the fitted floor, and there the model's drainage term returns
  water instead of removing it. Four tests, at the 43 open wells of D-392:
  1. One-way floor: does the model lose skill if drainage simply stops below the floor? (reported, no rule)
  2. SQ-14: is the return evapotranspiration charged at full rate when the water is deep? A, can it be: PET fading
     with depth, exp(-depth/L_E), at each cluster's L_E (Script 15). B, is it: in the months starting below the floor,
     the unexplained rise regressed on the depth below it, e, and on e x PET / mean PET.
  3. SQ-15: do the wells with more returned water lie in hollows, or where the mapped water table converges?
     SQ-16: does Llyn Rhos-Ddu feed the lake-edge wells, or act as their base? CEH11 is a C1 well by behaviour only,
     2.1 km away on the other side of the warren (Martin), and is left out by config.BALANCE_LAKE_MAX_DIST_M.
  4. SQ-17: does a groundwater dome stretch from the lake back into the warren?

METHOD
  The frames, fits, free run and split are Script 50b's (utils/reclen_common, utils/model_utils); a month Script 01
  filled is never scored (D-387). The fitted floor and the PET-fading form are fitted by least squares; the one-way
  floor by least squares at each depth of BALANCE_GRID_M, the best kept.

OUTPUTS (outputs/48e_balance_level/, paths.DIR_48E; --out writes elsewhere, for a trial)
  48e_01_balance_per_well.csv, 48e_02_lake_wells.csv, 48e_03_lake_transect.csv, 48e_04_transect_wells.csv,
  48e_05_balance_level.png, 48e_report_numbers.csv (balance_*)
"""
from __future__ import annotations

__version__ = "1.1.1"  # 2026-12-31 (changelog 2026-12-31j; D-400): the text it writes says "fitted level", not "balance level"; earlier: 2026-12-30 (changelog 2026-12-29e; Martin 2026-12-29: the map of the dome "which showed the positions of the wells around the lake and how they fit the surface", and "the map needs to draw the KMLs of the lake"): 48e_06, the dome with each open well's balance level, and balance_line_* keys. No existing number moves. Was "1.0.0"  # Hollingham (2026) - 2026-12-29 (changelog 2026-12-29d; SQ-14 to SQ-17; Martin, NRG coordinator thread: "Yes, build the one pipeline step"). First issue.

import argparse
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
if str(REPO / "src") not in sys.path:
    sys.path.insert(0, str(REPO / "src"))

import numpy as np                                            # noqa: E402
import pandas as pd                                           # noqa: E402
import rasterio                                               # noqa: E402
import matplotlib                                             # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt                               # noqa: E402
from scipy import stats                                       # noqa: E402

from utils import config, paths                               # noqa: E402
from utils.paths import (DIR_48E, OUT_48E_REPORT_NUMBERS, OUT_48E_PER_WELL, OUT_48E_LAKE,  # noqa: E402
                         OUT_48E_TRANSECT, OUT_48E_TRANSECT_WELLS, OUT_48E_FIG)
from utils.config import HEADLINE_LAG, MODEL_AB_SPLIT_DATE, MODEL_B_BETA3_MIN, OPEN_SET_NAME  # noqa: E402
from utils.data_utils import normalize_well_name              # noqa: E402
from utils.model_utils import build_ssm_frame, drop_filled    # noqa: E402
from utils.reclen_common import load_inputs, fit_frame, run_datum  # noqa: E402
from utils.well_sets import open_set_wells                    # noqa: E402
from utils.render_utils import apply_house_style, render_figure  # noqa: E402
from utils.report_numbers_utils import ReportNumbers          # noqa: E402
from utils.console_utils import banner, phase, done, step, info, saved, result  # noqa: E402

SCRIPT_ID = "48e"
LAKE = "llyn rhos"
FORMS = {"fitted": "the fitted floor", "oneway": "the one-way floor (no drainage below it)",
         "pet": "the fitted floor with PET fading with depth", "pet_oneway": "the one-way floor with PET fading with depth"}
GREEN, GREY, BLUE = "#1f7a4d", "#6e6e6e", "#2b6ca3"


def lstsq(x, y):
    return np.linalg.lstsq(np.asarray(x, float), np.asarray(y, float), rcond=None)[0]


def depth_grid() -> np.ndarray:
    a, b, s = config.BALANCE_GRID_M
    return np.round(np.arange(a, b + s / 2, s), 6)


def fit_form(fr: pd.DataFrame, form: str, k: float) -> tuple:
    """(beta_1, beta_2, beta_3, floor depth, PET fading rate 1/L_E, one-way) for one form on one frame."""
    if form == "fitted":
        f = fit_frame(fr, True)
        return f["beta_1_recharge"], f["beta_2_atmospheric_draw"], f["beta_3_drainage"], run_datum(f, True), 0.0, False
    k = k if form.startswith("pet") else 0.0
    pet = -fr["PET"].to_numpy() * np.exp(-k * np.maximum(-fr["h_prev"].to_numpy(), 0.0))
    p, h, y = fr["P"].to_numpy(), fr["h_prev"].to_numpy(), fr["Delta_h"].to_numpy()
    if form == "pet":
        b = lstsq(np.c_[p, pet, -h, np.ones(len(y))], y)
        if b[2] < MODEL_B_BETA3_MIN:                       # the fitted floor's own bound (D-332)
            c = lstsq(np.c_[p, pet, np.ones(len(y))], y + MODEL_B_BETA3_MIN * h)
            b = np.array([c[0], c[1], MODEL_B_BETA3_MIN, c[2]])
        return b[0], b[1], b[2], -b[3] / b[2], k, False
    best = None
    for d in depth_grid():
        x = np.c_[p, pet, -np.maximum(0.0, h + d)]
        b = lstsq(x, y)
        s = float(((y - x @ b) ** 2).sum())
        if b[2] > 0 and (best is None or s < best[0]):
            best = (s, b[0], b[1], b[2], float(d))
    return (*best[1:], k, True)


def free_run(h: pd.Series, cl: pd.DataFrame, fit: tuple) -> pd.Series:
    b1, b2, b3, d, k, oneway = fit
    m = pd.date_range(h.index[0], h.index[-1], freq="MS")
    c = cl.reindex(m)
    x = [float(h.iloc[0])]
    for p, e in zip(c["P_m"].to_numpy()[1:], c["PET"].to_numpy()[1:]):
        g = x[-1] + d
        if oneway:
            g = max(0.0, g)
        x.append(x[-1] + b1 * p - b2 * e * np.exp(-k * max(-x[-1], 0.0)) - b3 * g)
    return pd.Series(x[1:], index=m[1:])


def split_nse(tr, te, cl, form, k, col) -> float:
    s = free_run(te, cl, fit_form(build_ssm_frame(tr, cl, lag=HEADLINE_LAG), form, k))
    o = drop_filled(te.iloc[1:], col)
    s = s.reindex(o.index)
    ok = s.notna()
    o, s = o[ok], s[ok]
    return 1.0 - float(((o - s) ** 2).sum()) / float(((o - o.mean()) ** 2).sum())


def raster(path):
    r = rasterio.open(path)
    z = r.read(1).astype(float)
    z[z == r.nodata] = np.nan
    return r, z


def sample(r, z, x, y) -> float:
    i, j = r.index(x, y)
    return float(z[i, j]) if 0 <= i < z.shape[0] and 0 <= j < z.shape[1] else np.nan


def partial_rho(x, y, z):
    """Spearman correlation of x and y with z held fixed; two-sided p."""
    ok = x.notna() & y.notna() & z.notna()
    x, y, z = (stats.rankdata(v[ok]) for v in (x, y, z))
    rx, ry = (v - np.polyval(np.polyfit(z, v, 1), z) for v in (x, y))
    r, n = float(np.corrcoef(rx, ry)[0, 1]), int(ok.sum())
    t = r * np.sqrt((n - 3) / (1 - r * r))
    return r, float(2 * stats.t.sf(abs(t), n - 3)), n


def test_b(pool: pd.DataFrame):
    """SQ-14 B: coefficients on e and e x PET / mean PET, with 95 % intervals over draws of whole calendar months."""
    def co(q):
        return lstsq(np.c_[q["e"], q["e_pet"]], q["rise"])
    groups = [g for _, g in pool.groupby("month")]
    rng = np.random.default_rng(config.BALANCE_BOOT_SEED)
    b = np.array([co(pd.concat([groups[i] for i in rng.integers(0, len(groups), len(groups))]))
                  for _ in range(config.BALANCE_BOOT_N)])
    lo, hi = np.percentile(b, [2.5, 97.5], axis=0)
    inflow, pet = bool(lo[0] > 0), bool(lo[1] > 0)
    v = {(True, False): "inflow", (False, True): "evapotranspiration", (True, True): "both"}.get(
        (inflow, pet), "cannot be told apart")
    return co(pool), lo, hi, float(np.corrcoef(b.T)[0, 1]), len(groups), v


def dome_verdict(rows: dict) -> str:
    up = all(r["rise"] >= config.BALANCE_DOME_RISE_M for r in rows.values())
    down = all(r["fall"] >= config.BALANCE_DOME_RISE_M for r in rows.values())
    if up and down:
        return "a dome: the water table rises from the lake to a crest and falls again beyond it, in both states"
    if up:
        return "one side of a larger mound: the water table rises from the lake but does not fall again on this line in both states"
    return "no dome: the water table does not rise from the lake on this line in both states"


def plot(t, lk, tr, tw, edge, fig_path) -> None:
    apply_house_style()
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(10.4, 4.2), gridspec_kw={"width_ratios": [1, 1.5]})
    med = [[t[f"nse_{f}_{d}"].median() for d in ("fwd", "rev")] for f in FORMS]
    x = np.arange(2)
    for i, (f, c) in enumerate(zip(FORMS, (GREEN, GREY, "#8fc3a5", "#bdbdbd"))):
        ax.bar(x + (i - 1.5) * 0.2, med[i], 0.19, color=c, label=FORMS[f])
    ax.set_xticks(x, ["forward", "backward"])
    ax.set_ylim(0, 1.25)
    ax.set_ylabel(f"median NSE, {len(t)} open wells", fontsize=8.5)
    ax.set_title("(a) The January 2018 split", fontsize=9, loc="left")
    ax.legend(fontsize=6.8, frameon=False, loc="upper left")
    for s, c, lab in (("mean", BLUE, "water table, mean"), ("dry", "#b8860b", "water table, dry state")):
        q = tr[tr["state"] == s]
        bx.plot(q["distance_m"], q["head_mOD"], color=c, lw=1.4, label=lab)
    bx.plot(tw["along_m"], tw["mean_head_mOD"], "o", ms=3.5, mfc="white", mec="#444444", label="wells near the line, mean head")
    e = lk.loc[edge].assign(along_m=tw.set_index("well")["along_m"])
    bx.plot(e["along_m"], e["balance_level_mOD"], "v", color=GREEN, ms=5, label="lake-edge wells, fitted level")
    for w, r in e.iterrows():
        bx.annotate(w.upper(), (r["along_m"], r["balance_level_mOD"]), fontsize=6, xytext=(2, -9), textcoords="offset points")
    bx.set_xlabel("distance along the line from the lake gauge (m)", fontsize=8.5)
    bx.set_ylabel("m OD", fontsize=8.5)
    bx.set_title("(b) From Llyn Rhos-Ddu into the warren", fontsize=9, loc="left")
    bx.legend(fontsize=6.8, frameon=False)
    fig.tight_layout()
    render_figure(fig, fig_path)
    plt.close(fig)


def _dome_crest(r_, z_, tr_mean, crest_m):
    """The crest of the mean water table, by eye-free search: at every 40 m along the normal to the section line through its
    highest point, the highest surface value within 500 m parallel to the line. Returns the smoothed line and where it leaves
    the wells (north-westward it is drawn dashed). For the figure only."""
    a, b = tr_mean.iloc[0], tr_mean.iloc[-1]
    u = np.array([b.E - a.E, b.N - a.N], float)
    u /= np.hypot(*u)
    v = np.array([u[1], -u[0]])
    v *= np.sign(v[1])
    c = tr_mean.loc[(tr_mean["distance_m"] - crest_m).abs().idxmin(), ["E", "N"]].to_numpy(float)
    rows = []
    for s in range(-1100, 1000, 40):
        pr = [(sample(r_, z_, *(c + s * v + k * u)), k) for k in range(-500, 501, 20)]
        pr = [q for q in pr if np.isfinite(q[0])]
        if pr:
            k = max(pr)[1]
            rows.append((s, *(c + s * v + k * u)))
    q = pd.DataFrame(rows, columns=["s", "E", "N"])
    sm = q[["E", "N"]].rolling(7, center=True, min_periods=1).mean()
    solid = sm[q["s"] <= 360]
    far = q[(q["s"] >= 360) & (q["s"] <= 900)]
    slope = np.polyfit(far["N"] - far["N"].iloc[0], far["E"], 1)
    n_ = np.array([solid["N"].iloc[-1], 364950.0])
    e_ = np.array([solid["E"].iloc[-1], np.polyval(slope, n_[1] - far["N"].iloc[0])])
    return solid, e_, n_


def plot_dome(lk, tr, tw, maod, loc, lake_name, dome_mean, fig_path) -> None:
    """Paper M (Martin, 2026-12-29): (a) the kriged mean water table with its crest, the flow, the wells and the lake from its
    outline in Features.kml; (b) the section from the lake over the crest to the shore with each open well's balance level.
    Values come in; nothing is computed here but the crest line and the arrows."""
    import json
    import geopandas as gpd
    import matplotlib.patheffects as pe
    from matplotlib.colors import LightSource
    from rasterio.enums import Resampling
    apply_house_style()
    e0, e1, n0, n1 = 240800, 243500, 362500, 365250
    navy, red, halo = "#123f66", "#b00020", [pe.withStroke(linewidth=2.2, foreground="white")]
    r_, z_ = raster(paths.out_01b_surface("mean"))
    z = np.where(np.isfinite(z_), z_, np.nan).astype(float)
    dx = r_.res[0]
    x = r_.bounds.left + dx * (np.arange(z.shape[1]) + 0.5)
    y = r_.bounds.top - dx * (np.arange(z.shape[0]) + 0.5)
    fig, (ax, bx) = plt.subplots(2, 1, figsize=(7.4, 10.2), gridspec_kw={"height_ratios": [2.35, 1]})
    with rasterio.open(paths.DATA_DEM) as d:
        w = rasterio.windows.from_bounds(max(e0, d.bounds.left), max(n0, d.bounds.bottom), min(e1, d.bounds.right), min(n1, d.bounds.top), d.transform)
        f = d.res[0] / 5.0
        hh = d.read(1, window=w, out_shape=(int(w.height * f), int(w.width * f)), resampling=Resampling.average).astype(float)
        hb = rasterio.windows.bounds(w, d.transform)
    hh[hh < -50] = np.nan
    ax.imshow(LightSource(315, 40).hillshade(np.nan_to_num(hh), vert_exag=3, dx=5, dy=5), extent=(hb[0], hb[2], hb[1], hb[3]), cmap="gray", alpha=0.45, vmin=0, vmax=1)
    cf = ax.contourf(x, y, z, levels=np.arange(1, 14.1, 0.5), cmap="YlGnBu", alpha=0.55, extend="both")
    c1 = ax.contour(x, y, z, levels=np.arange(1, 25, 1), colors=navy, linewidths=1.2)
    ax.contour(x, y, z, levels=np.arange(1.5, 14, 1), colors=navy, linewidths=0.45)
    for q in ax.clabel(c1, fmt="%g", fontsize=8):
        q.set_path_effects(halo)
    forest = gpd.read_file(paths.DATA_FOREST_BOUNDARY)
    forest = forest.set_crs(4326, allow_override=True) if abs(forest.total_bounds).max() < 200 else forest.set_crs(27700, allow_override=True)
    forest.to_crs(27700).boundary.plot(ax=ax, color="#2e6b2e", lw=1.8, zorder=3)
    ax.plot([], [], color="#2e6b2e", lw=1.8, label="forest boundary")
    feat = gpd.read_file(paths.DATA_KML_FEATURES).to_crs(27700)
    feat[feat["Name"].fillna("").str.contains("rhos", case=False)].plot(ax=ax, facecolor="#1c6fd0", edgecolor="#0d4a94", linewidth=1.0, alpha=0.9, zorder=6)
    g = loc.loc[lake_name]
    ax.plot(g["E"], g["N"], "+", ms=6, mew=1.3, color="white", zorder=8)
    ax.annotate(f"Llyn Rhos-Ddu\n{maod[lake_name].mean():.1f} m (gauge: +)", (242600, 364900), xytext=(10, 6), textcoords="offset points", fontsize=8, weight="bold", color="#0d4a94", path_effects=halo, zorder=8)
    named = {"ceh6": (5, 3), "ceh25": (5, 3), "ceh5": (5, 3), "ceh23": (-52, 6), "ceh26": (7, -4), "ceh27": (-24, 8), "ceh9": (5, 3), "nw5": (5, 3), "nw6": (5, 3), "ceh21": (5, 3),
             "nw11": (5, 3), "nw13": (7, -3), "ceh28": (5, 3), "d6": (5, 3), "d15": (5, -9), "nw3": (5, 3)}
    edge = list(lk.index[lk["lake_edge"]])
    for w_ in maod.columns:
        if w_ == lake_name or w_ not in loc.index or maod[w_].notna().sum() < 12:
            continue
        a_, b_ = loc.loc[w_, "E"], loc.loc[w_, "N"]
        if not (e0 < a_ < e1 and n0 < b_ < n1):
            continue
        near = w_ in edge
        ax.plot(a_, b_, "o", ms=6 if near else 4, mfc="#e07b00" if near else "white", mec="k", mew=0.8, zorder=6)
        if w_ in named:
            ax.annotate(f"{w_.upper()} {maod[w_].mean():.1f}", (a_, b_), xytext=named[w_], textcoords="offset points", fontsize=6.8, path_effects=halo, zorder=7, weight="bold" if near else None)
    m, dr = tr[tr["state"] == "mean"].reset_index(drop=True), tr[tr["state"] == "dry"]
    ax.plot(m["E"], m["N"], "--", color=red, lw=1.4, label="section line from the lake", zorder=5)
    solid, e_, n_ = _dome_crest(r_, z_, m, dome_mean["crest_m"])
    ax.plot(solid["E"], solid["N"], color=red, lw=3.2, alpha=0.85, label="crest (groundwater divide), between wells", zorder=5)
    ax.plot(e_, n_, color=red, lw=2.8, ls=(0, (1.6, 1.2)), alpha=0.85, label="crest northward: inferred, no wells there", zorder=5)
    gy, gx = np.gradient(z, -dx, dx)
    mg = np.hypot(gx, gy)
    mg[mg == 0] = np.nan
    xx, yy = np.meshgrid(x, y)
    st = slice(None, None, 9)
    ax.quiver(xx[st, st], yy[st, st], (-gx / mg)[st, st], (-gy / mg)[st, st], color="#333333", alpha=0.55, scale=42, width=0.0017, zorder=4)
    ax.plot([], [], "o", mfc="#e07b00", mec="k", label=f"the {len(edge)} wells nearest the lake")
    ax.plot([], [], "o", ms=4, mfc="white", mec="k", label="other wells")
    ax.plot([242950, 243450], [362600] * 2, "k-", lw=3)
    ax.text(243200, 362630, "500 m", ha="center", fontsize=8, path_effects=halo)
    ax.set_xlim(e0, e1)
    ax.set_ylim(n0, n1)
    ax.set_aspect("equal")
    ax.ticklabel_format(style="plain", useOffset=False)
    ax.tick_params(labelsize=7)
    ax.set_xlabel("")
    ax.set_ylabel("")
    ax.set_title("(a) Mean water table (m above Ordnance Datum), January 2010 to February 2026; arrows: direction of flow", fontsize=8.5, loc="left")
    ax.legend(fontsize=7, loc="lower left", framealpha=0.92)
    fig.colorbar(cf, ax=ax, shrink=0.7, pad=0.015).set_label("water table, m OD", fontsize=8)
    rn1 = pd.read_csv(paths.OUT_01B_REPORT_NUMBERS)
    mhw = float(rn1.loc[rn1["Parameter"] == "tide_mhw_m", "Value"].iloc[0])
    j = tw.merge(lk["balance_level_mOD"].reset_index(), on="well", how="inner")
    bx.plot(m["distance_m"], m["head_mOD"], color="#2a6fa8", lw=1.7, label="water table along the line, mean")
    bx.plot(dr["distance_m"], dr["head_mOD"], color="#c08a1e", lw=1.2, label="the same, dry state")
    bx.vlines(j["along_m"], j["balance_level_mOD"], j["mean_head_mOD"], color="#777777", lw=0.8)
    bx.plot(j["along_m"], j["mean_head_mOD"], "o", ms=4.5, mfc="white", mec="k", label=f"open-dune wells within {config.BALANCE_DOME_CORRIDOR_M:g} m of the line, mean level")
    bx.plot(j["along_m"], j["balance_level_mOD"], "v", ms=6, color=GREEN, label="their fitted level")
    bx.axhline(mhw, color="#555555", lw=1, ls=(0, (5, 2, 1, 2)), label="mean high water at the shore")
    off = {"ceh23": (3, -11), "ceh26": (-6, -13), "ceh27": (-12, -21), "ceh28": (9, -9), "d6": (-1, -11), "nw3": (4, 7), "d5": (-10, -11), "d15": (6, -5)}
    for q in j.itertuples():
        bx.annotate(q.well.upper(), (q.along_m, q.mean_head_mOD if q.well == "nw3" else q.balance_level_mOD), xytext=off.get(q.well, (5, -9)), textcoords="offset points", fontsize=6.5, path_effects=halo)
    lake = float(maod[lake_name].mean())
    bx.plot(0, lake, "s", ms=8, mfc="#1c6fd0", mec="#0d4a94", zorder=7)
    bx.annotate("Llyn\nRhos-Ddu", (0, lake), xytext=(-4, -26), textcoords="offset points", fontsize=7, color="#0d4a94", weight="bold")
    bx.set_xlim(-60, float(m["distance_m"].max()) + 50)
    bx.set_ylim(1, 11.6)
    bx.set_xlabel("distance along the line from the lake (m)", fontsize=8.5)
    bx.set_ylabel("m above Ordnance Datum", fontsize=8.5)
    bx.tick_params(labelsize=7.5)
    bx.set_title("(b) Section along the dashed line", fontsize=8.5, loc="left")
    bx.legend(fontsize=7, loc="lower left", bbox_to_anchor=(0.12, 0.03), framealpha=0.9)
    fig.tight_layout(h_pad=0.4)
    render_figure(fig, fig_path)
    plt.close(fig)


def main(out_dir: Path | None = None, no_fig: bool = False) -> int:
    banner(SCRIPT_ID, "The fitted floor as a fitted level (SQ-14 to SQ-17)", __version__)
    out = Path(out_dir) if out_dir else DIR_48E
    out.mkdir(parents=True, exist_ok=True)
    f_well, f_lake, f_tr, f_tw, f_fig, f_rn = (out / p.name for p in (
        OUT_48E_PER_WELL, OUT_48E_LAKE, OUT_48E_TRANSECT, OUT_48E_TRANSECT_WELLS, OUT_48E_FIG, OUT_48E_REPORT_NUMBERS))

    phase(1, "Inputs")
    lev, cols, cl, master = load_inputs()
    cluster = master.set_index("_n")["Cluster"].astype(int)
    split = pd.Timestamp(MODEL_AB_SPLIT_DATE)
    w0, w1 = pd.Timestamp(config.COMPARISON_WINDOW_START), pd.Timestamp(config.REFERENCE_CUTOFF_DATE)
    ddp = pd.read_csv(paths.OUT_15_DDP_PER_WELL)
    ddp = ddp[ddp["basis"].eq("comparison_window") & ddp["level"].eq("well")].set_index("well")["inv_L_E"]
    loc = pd.read_csv(paths.INT_WELL_ELEVATIONS)
    loc.index = loc["Name"].map(normalize_well_name)
    maod = pd.read_csv(paths.INT_WELLS_CLEAN_MAOD, index_col=0, parse_dates=True)
    maod.columns = [normalize_well_name(c) for c in maod.columns]
    maod = maod.loc[pd.Timestamp(config.RECORD_FIT_START):]
    lake_name = normalize_well_name(LAKE)
    gauge, g_loc = maod[lake_name], loc.loc[lake_name]
    wells = list(open_set_wells())
    info(f"{len(wells)} open wells ({OPEN_SET_NAME}); lake gauge read in {int(gauge.notna().sum())} months")

    phase(2, "One-way floor and PET fading with depth: the split, and the months below the floor")
    pet_mean = float(cl["PET"].loc[w0:w1].mean())
    rows, pool = [], []
    for w in wells:
        h = lev[cols[w]].dropna()
        k = float(ddp[w])
        cw = build_ssm_frame(h, cl, lag=HEADLINE_LAG)
        cw = cw.loc[w0:w1]
        fb, fe = fit_form(cw, "fitted", k), fit_form(cw, "pet", k)
        gap = cw["h_prev"] + fb[3]
        low = gap < 0
        r = dict(well=w, cluster=int(cluster[w]), n_months=len(cw), balance_depth_m=fb[3], beta_3=fb[2],
                 mean_depth_m=float(-cw["h_prev"].mean()), months_below=int(low.sum()), share_below=float(low.mean()),
                 months_below_since_2010=int((-h > fb[3]).sum()),
                 returned_pct_of_drained=float(100 * -gap[low].sum() / gap[~low].sum()),
                 pet_inv_L_E=k, pet_balance_depth_m=fe[3], pet_beta_3=fe[2],
                 pet_months_below=int((cw["h_prev"] + fe[3] < 0).sum()))
        pre, post = h[h.index < split], h[h.index >= split]
        for d, tr, te in (("fwd", pre, post), ("rev", post, pre)):
            for f in FORMS:
                r[f"nse_{f}_{d}"] = split_nse(tr, te, cl, f, k, cols[w])
        if low.any():
            up, lo_ = cw[~low], cw[low]
            b = lstsq(np.c_[up["P"], -up["PET"], -(up["h_prev"] + fb[3])], up["Delta_h"])
            pool.append(pd.DataFrame(dict(well=w, month=lo_.index, e=-gap[low],
                                          rise=lo_["Delta_h"] - b[0] * lo_["P"] + b[1] * lo_["PET"],
                                          e_pet=-gap[low] * lo_["PET"] / pet_mean)))
        rows.append(r)
    t = pd.DataFrame(rows).set_index("well")
    med = {(f, d): float(t[f"nse_{f}_{d}"].median()) for f in FORMS for d in ("fwd", "rev")}
    for f in FORMS:
        step(f"{FORMS[f]}: split medians {med[f, 'fwd']:.3f} forward, {med[f, 'rev']:.3f} backward")
    n_b, n_e = int(t["months_below"].sum()), int(t["pet_months_below"].sum())
    a1 = n_e <= config.BALANCE_HALVE * n_b
    a2 = all(med["pet", d] >= med["fitted", d] - config.BALANCE_NSE_TOL for d in ("fwd", "rev"))
    a3 = all(med["pet_oneway", d] >= med["fitted", d] - config.BALANCE_NSE_TOL for d in ("fwd", "rev"))
    v14a = "can explain it" if a1 and a2 and a3 else "cannot explain it"
    pool = pd.concat(pool, ignore_index=True)
    cf, lo, hi, corr, n_m, v14b = test_b(pool)
    step(f"SQ-14 A: months below the floor {n_b} -> {n_e}; {v14a}. B: {v14b}")

    phase(3, "The ground and the mapped water table at each well (SQ-15)")
    r_wt, z_wt = raster(paths.out_01b_surface("mean"))
    a = config.BALANCE_CURV_STEP_M
    t["E"], t["N"] = loc["E"].reindex(t.index), loc["N"].reindex(t.index)
    t["wt_curvature_per_km"] = [1e3 * (sum(sample(r_wt, z_wt, x + dx, y + dy) for dx, dy in ((a, 0), (-a, 0), (0, a), (0, -a)))
                                       - 4 * sample(r_wt, z_wt, x, y)) / a ** 2 for x, y in zip(t["E"], t["N"])]
    rel = []
    with rasterio.open(paths.DATA_DEM) as dem:
        s = int(round(config.BALANCE_HOLLOW_RADIUS_M / dem.res[0]))
        yy, xx = np.mgrid[-s:s + 1, -s:s + 1]
        disc = xx ** 2 + yy ** 2 <= s * s
        for x, y in zip(t["E"], t["N"]):
            i, j = dem.index(x, y)
            q = dem.read(1, window=((i - s, i + s + 1), (j - s, j + s + 1)), boundless=True,
                         fill_value=dem.nodata if dem.nodata is not None else -9999).astype(float)
            q[(q == dem.nodata) | (q < -50)] = np.nan
            rel.append(float(np.nanmedian(q[s - 1:s + 2, s - 1:s + 2]) - np.nanmean(q[disc])))
    t["ground_rel_m"] = rel
    pr = {c: partial_rho(t["share_below"], t[c], t["mean_depth_m"]) for c in ("ground_rel_m", "wt_curvature_per_km")}
    gather = {"ground_rel_m": -1, "wt_curvature_per_km": 1}
    v15 = "supported" if any(np.sign(pr[c][0]) == gather[c] and pr[c][1] < config.BALANCE_MAP_P for c in pr) else "not supported"
    t.to_csv(f_well, float_format="%.6g")
    saved(f"{f_well.name} ({len(t)} rows)")
    step(f"SQ-15: {v15}")

    phase(4, "Llyn Rhos-Ddu and the lake-edge wells (SQ-16)")
    lk = []
    for w in wells:
        ground = float(loc.loc[w, "ground_elev_m"])
        cw = build_ssm_frame(lev[cols[w]].dropna(), cl, lag=HEADLINE_LAG).loc[w0:w1]
        lag = gauge.shift(1, freq="MS").reindex(cw.index)
        c = cw[lag.notna()]
        y, one = c["Delta_h"], np.ones(len(c))
        x_b = np.c_[c["P"], -c["PET"], -c["h_prev"], one]
        x_l = np.c_[c["P"], -c["PET"], -(c["h_prev"] + ground - lag[lag.notna()]), one]
        sse = [float(((y - x @ lstsq(x, y)) ** 2).sum()) for x in (x_b, x_l)]
        j = pd.concat([maod[w], gauge], axis=1, keys=["w", "l"]).dropna()
        df = j["l"] - j["w"]
        level = ground - t.loc[w, "balance_depth_m"]
        low = j["w"] < level
        lk.append(dict(well=w, cluster=int(cluster[w]), distance_m=float(np.hypot(loc.loc[w, "E"] - g_loc["E"], loc.loc[w, "N"] - g_loc["N"])),
                       ground_mOD=ground, balance_level_mOD=level, mean_head_mOD=float(j["w"].mean()), lowest_head_mOD=float(j["w"].min()),
                       n_common=len(j), months_lake_higher=int((df > config.BALANCE_LAKE_LEVEL_TOL_M).sum()),
                       months_lake_level=int((df.abs() <= config.BALANCE_LAKE_LEVEL_TOL_M).sum()), lake_minus_well_max_m=float(df.max()),
                       months_below=int(low.sum()), months_below_lake_higher=int((low & (df > config.BALANCE_LAKE_LEVEL_TOL_M)).sum()),
                       months_below_lake_level=int((low & (df.abs() <= config.BALANCE_LAKE_LEVEL_TOL_M)).sum()),
                       lake_base_error_fall_pct=100 * (1 - sse[1] / sse[0])))
    lk = pd.DataFrame(lk).set_index("well")
    edge = list(lk[(lk["cluster"] == config.BALANCE_LAKE_CLUSTER) & (lk["distance_m"] <= config.BALANCE_LAKE_MAX_DIST_M)].sort_values("distance_m").index)
    lk["lake_edge"] = lk.index.isin(edge)
    e = lk.loc[edge]
    rest = lk[(lk["cluster"] != config.BALANCE_LAKE_CLUSTER)]
    v16a = "supported" if e["months_below_lake_higher"].sum() >= 0.5 * e["months_below"].sum() else "not supported"
    better = int((e["lake_base_error_fall_pct"] > 0).sum())
    v16b = "supported" if (better >= config.BALANCE_LAKE_MIN_WELLS and e["lake_base_error_fall_pct"].median()
                           > rest["lake_base_error_fall_pct"].median()) else "not supported"
    lk.to_csv(f_lake, float_format="%.6g")
    saved(f"{f_lake.name} ({len(lk)} rows)")
    step(f"SQ-16 at {', '.join(x.upper() for x in edge)}: the lake feeds them, {v16a}; the lake's level as their base, {v16b}")

    phase(5, "From the lake into the warren (SQ-17)")
    o = np.array([g_loc["E"], g_loc["N"]], float)
    u = loc.loc[edge, ["E", "N"]].mean().to_numpy(float) - o
    u /= np.hypot(*u)
    tr, dome = [], {}
    for s in ("mean", "dry"):
        r_, z_ = raster(paths.out_01b_surface(s))
        q = []
        for d in np.arange(0.0, 1e4, config.BALANCE_DOME_STEP_M):
            v = sample(r_, z_, *(o + d * u))
            if not np.isfinite(v):
                if q:
                    break
                continue
            q.append(dict(state=s, distance_m=d, E=o[0] + d * u[0], N=o[1] + d * u[1], head_mOD=v))
        q = pd.DataFrame(q)
        i = int(q["head_mOD"].idxmax())
        dome[s] = dict(crest_m=float(q.loc[i, "distance_m"]), crest_head=float(q.loc[i, "head_mOD"]),
                       rise=float(q.loc[i, "head_mOD"] - gauge.mean()), fall=float(q.loc[i, "head_mOD"] - q.loc[i:, "head_mOD"].min()),
                       end_m=float(q["distance_m"].iloc[-1]))
        # across the line at its crest (added after the first run; reported, not part of the rule)
        c0, v_ = q.loc[i, ["E", "N"]].to_numpy(float), np.array([-u[1], u[0]])
        for side, sg in (("nw", 1.0), ("se", -1.0)):
            z1 = [sample(r_, z_, *(c0 + sg * np.sign(v_[1]) * d * v_))
                  for d in np.arange(0.0, config.BALANCE_DOME_CROSS_M + 1, config.BALANCE_DOME_STEP_M)]
            dome[s][side] = float(z1[-1] - z1[0])
        tr.append(q)
    tr = pd.concat(tr, ignore_index=True)
    tr.to_csv(f_tr, index=False, float_format="%.6g")
    saved(f"{f_tr.name} ({len(tr)} rows)")
    tw = []
    for w in maod.columns:
        if w == lake_name or w not in loc.index or not maod[w].notna().any():
            continue
        p = loc.loc[w, ["E", "N"]].to_numpy(float) - o
        al, off = float(p @ u), float(p[1] * u[0] - p[0] * u[1])
        if 0 <= al <= dome["mean"]["end_m"] and abs(off) <= config.BALANCE_DOME_CORRIDOR_M:
            tw.append(dict(well=w, along_m=al, off_line_m=off, n_months=int(maod[w].notna().sum()), mean_head_mOD=float(maod[w].mean())))
    tw = pd.DataFrame(tw).sort_values("along_m")
    tw.to_csv(f_tw, index=False, float_format="%.6g")
    saved(f"{f_tw.name} ({len(tw)} rows)")
    v17 = dome_verdict(dome)
    flank = bool(e["mean_head_mOD"].is_monotonic_increasing)
    step(f"SQ-17: {v17}; head rises from well to well away from the lake: {flank}")
    if not no_fig:
        plot(t, lk, tr, tw, edge, f_fig)
        saved(f_fig.name)
        plot_dome(lk, tr, tw, maod, loc, lake_name, dome["mean"], out / paths.OUT_48E_DOME_FIG.name)
        saved(paths.OUT_48E_DOME_FIG.name)

    phase(6, "Report numbers")
    rn = ReportNumbers()

    def add(k_, v, u_, n_):
        rn.add(f"balance_{k_}", v, unit=u_, note=n_)
    below = t[t["months_below"] > 0]
    add("n_wells", len(t), "wells", f"open wells tested (D-392, {OPEN_SET_NAME})")
    add("n_wells_below", int((t["months_below"] > 0).sum()), "wells", "wells with a comparison-window month starting below the fitted level")
    add("n_wells_below_since_2010", int((t["months_below_since_2010"] > 0).sum()), "wells", "wells with a reading below the fitted level since January 2010")
    add("returned_pct_median", float(below["returned_pct_of_drained"].median()), "%", "water returned below the fitted level against water drained above it, median affected well")
    add("returned_pct_max", float(below["returned_pct_of_drained"].max()), "%", f"the same, the largest ({below['returned_pct_of_drained'].idxmax().upper()})")
    for (f, d), v in med.items():
        add(f"nse_{d}_median_{f}", v, "", f"median split NSE, {'fitted before January 2018, scored after' if d == 'fwd' else 'fitted after, scored before'}: {FORMS[f]}")
    add("months_below", n_b, "months", "well-months starting below the fitted level, comparison window")
    add("months_below_pet", n_e, "months", "the same with PET fading with depth (Script 15's cluster L_E)")
    add("n_wells_below_pet", int((t["pet_months_below"] > 0).sum()), "wells", "wells with such a month, PET fading with depth")
    add("months_below_pet_c1", int(t.loc[t["cluster"] == 1, "pet_months_below"].sum()), "months", "of those months, at C1, where Script 15's best fit has no fading")
    add("sq14a_verdict", v14a, "text", "SQ-14 A: whether evapotranspiration can explain the returned water")
    add("sq14b_n_calendar_months", n_m, "months", "calendar months in SQ-14 B's pooled regression")
    for i, (nm, n_) in enumerate((("inflow", "the depth below the fitted level"), ("pet", "that depth times PET over its mean"))):
        add(f"sq14b_coef_{nm}", float(cf[i]), "", f"SQ-14 B: the unexplained rise on {n_}")
        add(f"sq14b_coef_{nm}_lo", float(lo[i]), "", "95 % interval, low")
        add(f"sq14b_coef_{nm}_hi", float(hi[i]), "", "95 % interval, high")
    add("sq14b_coef_corr", corr, "", "correlation of the two estimates over the bootstrap")
    add("sq14b_verdict", v14b, "text", "SQ-14 B: which of the two the record shows")
    for c, nm in (("ground_rel_m", "ground"), ("wt_curvature_per_km", "curvature")):
        add(f"sq15_rho_{nm}", pr[c][0], "", f"SQ-15: partial Spearman, share of months below against {c}, mean depth held fixed")
        add(f"sq15_p_{nm}", pr[c][1], "", "its two-sided p")
    add("sq15_verdict", v15, "text", "SQ-15: whether the returned water lies where water should gather")
    add("lake_mean_mOD", float(gauge.mean()), "m OD", "Llyn Rhos-Ddu gauge, mean since January 2010")
    add("lake_sd_m", float(gauge.std()), "m", "its standard deviation")
    add("lake_n_months", int(gauge.notna().sum()), "months", "months read")
    add("lake_n_wells", len(edge), "wells", f"C1 wells within {config.BALANCE_LAKE_MAX_DIST_M:g} m of the gauge")
    add("lake_minus_well_max_m", float(e["lake_minus_well_max_m"].max()), "m", "the most the gauge ever stood above any of them in the same month")
    add("lake_months_higher", int(e["months_lake_higher"].sum()), "months", f"well-months with the gauge more than {config.BALANCE_LAKE_LEVEL_TOL_M:g} m above the well")
    add("sq16a_verdict", v16a, "text", "SQ-16 A: whether the lake can feed the lake-edge wells")
    add("lake_base_n_better", better, "wells", "lake-edge wells whose one-month error falls with the gauge's level as the base")
    add("lake_base_error_fall_pct_median", float(e["lake_base_error_fall_pct"].median()), "%", "median fall in that error at the lake-edge wells (negative: it rises)")
    add("sq16b_verdict", v16b, "text", "SQ-16 B: whether the gauge's level serves better as their base than a constant")
    for w, r in e.iterrows():
        add(f"level_mOD_{w}", float(r["balance_level_mOD"]), "m OD", f"{w.upper()}'s fitted level")
        add(f"lake_distance_m_{w}", float(r["distance_m"]), "m", f"{w.upper()} to the lake gauge")
    for s, r in dome.items():
        add(f"dome_crest_distance_m_{s}", r["crest_m"], "m", f"SQ-17, {s} state: distance from the gauge to the highest point on the line")
        add(f"dome_crest_mOD_{s}", r["crest_head"], "m OD", f"SQ-17, {s} state: its level")
        add(f"dome_rise_m_{s}", r["rise"], "m", f"SQ-17, {s} state: above the lake's mean")
        add(f"dome_fall_m_{s}", r["fall"], "m", f"SQ-17, {s} state: the fall beyond it, to the lowest point before the surface ends")
        for side, nm in (("nw", "north-west"), ("se", "south-east")):
            add(f"dome_cross_{side}_change_m_{s}", r[side], "m", f"SQ-17, {s} state, reported beside the rule: the change in level {config.BALANCE_DOME_CROSS_M:g} m to the {nm} of the crest, across the line")
        add(f"dome_line_end_m_{s}", r["end_m"], "m", f"SQ-17, {s} state: where the surface ends")
    _j = tw.set_index("well").join(lk["balance_level_mOD"], how="inner")
    _g = _j["mean_head_mOD"] - _j["balance_level_mOD"]
    for _k, _v, _u, _nt in (("line_n_wells", len(_j), "wells", "open wells within the corridor of the line"), ("line_level_max_mOD", _j["balance_level_mOD"].max(), "m OD", "their highest fitted level"),
                            ("line_level_min_mOD", _j["balance_level_mOD"].min(), "m OD", "their lowest fitted level"), ("line_gap_min_m", _g.min(), "m", "least depth of the fitted level below the well's own mean head"),
                            ("line_gap_max_m", _g.max(), "m", "greatest such depth"), ("line_gap_median_m", _g.median(), "m", "median such depth")):
        add(_k, float(_v), _u, _nt)
    add("lake_edge_head_rises", str(flank), "text", "SQ-17: the measured mean head rises from each lake-edge well to the next away from the lake")
    add("sq17_verdict", v17, "text", "SQ-17: whether a dome stretches from the lake into the warren")
    rn.save(f_rn)
    saved(f"{f_rn.name} ({len(rn.rows)} rows)")
    for k_, v in (("SQ-14 A", v14a), ("SQ-14 B", v14b), ("SQ-15", v15), ("SQ-16 A", v16a), ("SQ-16 B", v16b), ("SQ-17", v17)):
        result(k_, v)
    done(SCRIPT_ID)
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="The fitted floor as a fitted level (SQ-14 to SQ-17)")
    ap.add_argument("--out", type=Path, default=None, help="write here instead of DIR_48E (a trial)")
    ap.add_argument("--no-fig", action="store_true", help="write the CSVs only, no figure")
    args = ap.parse_args()
    raise SystemExit(main(out_dir=args.out, no_fig=args.no_fig))
