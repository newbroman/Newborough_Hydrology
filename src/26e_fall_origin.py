"""
26e_fall_origin.py - Did the 2009 fall of the water table start from one place, and does the 2008 erosion explain it?
====================================================================================================================

A pipeline step of its own (CLAUDE.md section 1). Martin, NRG coordinator thread, 2026-12-30: "it doesn't spread from the
shore, it spreads from a point just outside the forest"; "there was some coastal erosion in 2008 ... I don't think the
forest edge was actually cleared till about 2012. So it should be a proper test." The question and its rules are SQ-26 in
notes/reference/QUESTION_REGISTER.md, written before this script; the constants are config.FALL_ORIGIN_*.

METHOD
  A. Place: each well's fall (Script 26d) on the log of its distance from the shore, the forest edge, the lake, the ridge
     that feeds the warren, and a free centre on a grid, by leave-one-well-out error, the centre found again each time.
     Three versions of the fall: as read; with each well's own rain relation taken off (26d); and that relation on
     Penman-Monteith's evapotranspiration.
     Follow-up: the centre confined to the site, and a straight-line shape beside the log.
  B. Order: the month each well fell, on its distance from A's centre and from the shore together, by ranks. Three datings:
     26d's step search over 2008-07 to 2010-06, Script 25's search of the whole record, and the first month of a lasting fall.
  C. The 2008 erosion: the retreat of 2006 to April 2009 (Script 40's shorelines) beside the centre, the storms, the wells
     between the centre and the shore, and the fall a sudden retreat of that size could cause, by one-dimensional drainage.
  D. The forest edge, cleared after May 2012 (Script 50d's imagery): whether the falls came first.

OUTPUTS (outputs/26e_fall_origin/, paths.DIR_26E; --out writes elsewhere, for a trial)
  26e_01_falls_per_well.csv, 26e_02_place.csv, 26e_03_order.csv, 26e_04_shore_retreat.csv, 26e_05_fall_origin.png,
  26e_report_numbers.csv (fall_origin_*)
"""
from __future__ import annotations

__version__ = "1.0.0"  # Hollingham (2026) - 2026-12-30 (changelog 2026-12-30b; SQ-26; Martin, NRG coordinator thread: "it should be a proper test"). First issue.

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
from shapely.geometry import Point                            # noqa: E402
from scipy.special import erfc                                # noqa: E402
from scipy.stats import rankdata, spearmanr, t as tdist       # noqa: E402

from utils import config, paths                               # noqa: E402
from utils.data_utils import normalize_well_name              # noqa: E402
from utils.reclen_common import _e16_mhw                   # noqa: E402
from utils.pet_alternatives import midas_monthly_pm, midas_span           # noqa: E402
from utils.map_utils import load_site_outline                # noqa: E402
from utils.render_utils import apply_house_style, render_figure  # noqa: E402
from utils.report_numbers_utils import ReportNumbers          # noqa: E402
from utils.console_utils import banner, phase, done, step, info, saved, result  # noqa: E402

SCRIPT_ID = "26e"
LINES = {"shore": "dist_coast_m", "forest edge": "d_forest_edge_m", "lake": "dist_lake_m", "ridge": "d_ridge_feed_m"}
FALLS = {"read": "as read", "climate": "climate taken off, Thornthwaite", "climate_pm": "climate taken off, Penman-Monteith"}
GREEN, GREY, BLUE, RED = "#1f7a4d", "#6e6e6e", "#2b6ca3", "#b2182b"


def load_sibling(fname: str, alias: str):
    spec = importlib.util.spec_from_file_location(alias, REPO / "src" / fname)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[alias] = mod
    spec.loader.exec_module(mod)
    return mod


def logd(d) -> np.ndarray:
    return np.log(np.maximum(np.abs(np.asarray(d, float)), config.FALL_ORIGIN_MIN_DIST_M))


def line_sse(X: np.ndarray, y: np.ndarray):
    """OLS of y on each row of X (one predictor each): slope, intercept, SSE."""
    xm, ym = X.mean(1, keepdims=True), y.mean()
    b = ((X - xm) * (y - ym)).sum(1) / ((X - xm) ** 2).sum(1)
    a = ym - b * xm[:, 0]
    return b, a, ((y - a[:, None] - b[:, None] * X) ** 2).sum(1)


def grid():
    g, (e0, e1, n0, n1) = config.FALL_ORIGIN_GRID_M, config.FALL_ORIGIN_GRID_BOX
    return np.array([(x, y) for x in np.arange(e0, e1 + 1, g) for y in np.arange(n0, n1 + 1, g)], float)


def centre_predictors(G, E, N, shape="log"):
    d = np.hypot(E[None, :] - G[:, :1], N[None, :] - G[:, 1:])
    return logd(d) if shape == "log" else d


def best_centre(XG, y):
    """The grid point whose log-distance fits best, among those the fall shrinks away from (y negative = a fall)."""
    b, a, sse = line_sse(XG, y)
    sse = np.where(b > 0, sse, np.inf)
    i = int(sse.argmin())
    return i, b[i], a[i]


def loo(X, y, free: bool) -> np.ndarray:
    e = np.empty(len(y))
    for k in range(len(y)):
        m = np.arange(len(y)) != k
        if free:
            i, b, a = best_centre(X[:, m], y[m])
            e[k] = y[k] - (a + b * X[i, k])
        else:
            b, a, _ = line_sse(X[:, m], y[m])
            e[k] = y[k] - (a[0] + b[0] * X[0, k])
    return e


def climate_off(springs: pd.DataFrame, er: pd.Series, y0: int) -> pd.Series:
    """26d's fall_climate, sign as a fall: the springs before y0 as the later springs' rain relation predicts them, less as read."""
    out = {}
    for w in springs:
        g = pd.DataFrame({"h": springs[w], "er": er}).dropna()
        post, pre = g[g.index >= y0], g[g.index < y0]
        if len(post) < config.FALL_ORIGIN_MIN_POST_SPRINGS or pre.empty:
            continue
        b, a = np.polyfit(post["er"], post["h"], 1)
        out[w] = float((a + b * pre["er"]).mean() - pre["h"].mean())
    return pd.Series(out)


def lasting_fall_month(h: pd.Series):
    """First month from which six readings running lie FALL_ORIGIN_LASTING_M below the well's 2006-08 mean for that month."""
    base = h.loc["2006-01":"2008-06"]
    an = (h - h.index.month.map(base.groupby(base.index.month).mean()).to_numpy()).loc["2008-07":"2011-06"].dropna()
    low = (an < -config.FALL_ORIGIN_LASTING_M).to_numpy()
    n = config.FALL_ORIGIN_LASTING_N
    for i in range(len(low) - n + 1):
        if low[i:i + n].all():
            d = an.index[i]
            return d.year + (d.month - 0.5) / 12
    return np.nan


def rank_two(y, x1, x2):
    """Rank regression of y on x1 and x2 together: each standardized slope with its two-sided p."""
    z = lambda v: (rankdata(v) - np.mean(rankdata(v))) / np.std(rankdata(v))
    X, r = np.column_stack([np.ones(len(y)), z(x1), z(x2)]), z(y)
    b, *_ = np.linalg.lstsq(X, r, rcond=None)
    df = len(y) - 3
    s2 = ((r - X @ b) ** 2).sum() / df
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    p = 2 * tdist.sf(np.abs(b / se), df)
    return b[1], p[1], b[2], p[2]


def retreat_2006_2009() -> pd.DataFrame:
    """Script 40's shore-normal retreat of 2006 to April 2009, transect by transect, in OSGB."""
    s40 = load_sibling("40_shoreline_retreat.py", "s40")
    raw = {n: s40._read_kml(p) for n, p, _ in s40.EPOCHS}
    lat0, lon0 = s40._projection_origin([a for n, v in raw.items() if n in s40.ORIGIN_EPOCHS for a in v])
    line = {n: s40._to_local_m(raw[n][0], lat0, lon0) for n in ("2006", "2009")}
    c = s40.load_site_outline().centroid
    lon, lat = s40.Transformer.from_crs("EPSG:27700", "EPSG:4326", always_xy=True).transform(c.x, c.y)
    inland = s40._to_local_m(np.array([[lon, lat]]), lat0, lon0)[0]
    lo, hi = s40._common_extent([line["2006"], line["2009"]], s40.SPACING_M)
    m = s40._measure(line["2006"], line["2009"], 3.3, inland, lo, hi)
    en = s40._local_to_osgb(m["_S"][m["_ok"]], lat0, lon0)
    return pd.DataFrame(dict(E=en[:, 0], N=en[:, 1], retreat_m=m["_ray"][m["_ok"]]))


def plot(t, G, sse, cen, boot, r, shore, fig_path) -> None:
    apply_house_style()
    fig = plt.figure(figsize=(9.6, 8.6)); gs = fig.add_gridspec(2, 2, height_ratios=[1.25, 1])
    ax, bx, cx = fig.add_subplot(gs[0, :]), fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[1, 1])
    ax.scatter(boot[:, 0], boot[:, 1], s=14, color="#e8a0a0", alpha=0.15, lw=0); ax.plot([], [], "o", ms=4, color="#e8a0a0", label="centre when the wells are resampled")
    sc = ax.scatter(t["E"], t["N"], c=t["fall_read"], cmap="viridis", s=42, ec="k", lw=0.5, zorder=4)
    ax.plot(*cen, "*", ms=12, color=RED, mec="k", zorder=5, label="best centre")
    c3 = t.loc[config.FALL_ORIGIN_NAMED_WELL]
    ax.annotate(config.FALL_ORIGIN_NAMED_WELL.upper(), (c3["E"], c3["N"]), xytext=(-34, -22), textcoords="offset points", fontsize=8.5, zorder=6, arrowprops=dict(arrowstyle="-", lw=0.6))
    ax.scatter(r["E"], r["N"], c=np.where(r["retreat_m"] >= r["retreat_m"].quantile(0.75), RED, BLUE), s=7, zorder=3)
    ax.plot([], [], "o", ms=4, color=BLUE, label="shore, April 2009")
    ax.plot([], [], "o", ms=4, color=RED, label="its quarter of largest retreat since 2006")
    ax.set_aspect("equal"); ax.ticklabel_format(useOffset=False, style="plain"); ax.tick_params(labelsize=7)
    fig.colorbar(sc, ax=ax, shrink=0.7).set_label("change in the spring level (m)", fontsize=8)
    ax.legend(fontsize=7.5, loc="center left", bbox_to_anchor=(1.28, 0.5)); ax.set_title("(a) Where the fall is centred", fontsize=9, loc="left")
    for x_, a_, lab in ((np.hypot(t["E"] - cen[0], t["N"] - cen[1]), bx, "the best centre"), (t["dist_coast_m"], cx, "the shore")):
        a_.plot(x_, t["fall_read"], "o", ms=5, color=GREY, mec="k", mew=0.4, label="as read")
        a_.plot(x_, t["fall_climate"], "^", ms=5, mfc="none", mec=GREEN, label="climate taken off")
        a_.axhline(0, color="k", lw=0.6); a_.set_xlabel(f"distance from {lab} (m)", fontsize=8.5)
        a_.set_ylabel("change in the spring level (m)", fontsize=8.5); a_.legend(fontsize=7, loc="lower right")
    bx.set_title("(b) Against distance from the centre", fontsize=9, loc="left")
    cx.set_title("(c) Against distance from the shore", fontsize=9, loc="left")
    fig.tight_layout(); render_figure(fig, fig_path); plt.close(fig)


def main(out_dir: Path | None = None, no_fig: bool = False) -> int:
    banner(SCRIPT_ID, "Where the 2009 fall started, and the 2008 erosion (SQ-26)", __version__)
    out = Path(out_dir) if out_dir else paths.DIR_26E
    out.mkdir(parents=True, exist_ok=True)
    f = {k: out / p.name for k, p in dict(w=paths.OUT_26E_FALLS, a=paths.OUT_26E_PLACE, b=paths.OUT_26E_ORDER, c=paths.OUT_26E_RETREAT,
                                          fig=paths.OUT_26E_FIG, rn=paths.OUT_26E_REPORT_NUMBERS).items()}
    rn = ReportNumbers()

    def add(k, v, unit, note):
        rn.add(f"fall_origin_{k}", v, unit=unit, note=note)

    phase(1, "The falls")
    d26 = paths.DIR_26D
    t = pd.read_csv(d26 / "26d_fall_2005_09_per_well.csv").set_index("well")
    rd = pd.read_csv(d26 / "26d_fall_ridge_distances.csv").set_index("well")
    t = t.join(rd[["d_ridge_feed_m", "d_forest_edge_m", "dist_lake_m"]])
    t["fall_read"] = t["step_m"]
    t["fall_climate"] = -pd.read_csv(d26 / "26d_fall_2005_09_climate.csv").set_index("well")["excess_m"]
    lev = pd.read_csv(paths.INT_WELLS_CLEAN, index_col=0, parse_dates=True)
    lev.columns = [normalize_well_name(c) for c in lev.columns]
    sp = lev[lev.index.month.isin(config.MSL_SPRING_MONTHS)]
    ok_ = sp.groupby(sp.index.year).count() == len(config.MSL_SPRING_MONTHS)
    sp = sp.groupby(sp.index.year).mean().where(ok_).loc[2007:2025, [w for w in t.index if w in lev]]
    cl = pd.read_csv(paths.INT_CLIMATE, index_col=0, parse_dates=True)
    pm_span = midas_span(paths.MIDAS_WEATHER_DIR)
    pm, n_fill = midas_monthly_pm(paths.MIDAS_WEATHER_DIR, config.RAF_VALLEY_LAT_DEG, cl["PET"].loc[slice(*pm_span)])
    y0 = config.FALL_ORIGIN_POST_YEAR

    def winter(pet):
        x = (cl["P_m"] - pet).dropna()
        x = x[x.index.month.isin(config.WINTER_RECHARGE_MONTHS)]
        yr = x.index.year + (x.index.month >= 9)
        g = x.groupby(yr)
        return (g.sum() * 1000)[g.size() == len(config.WINTER_RECHARGE_MONTHS)]

    chk = climate_off(sp, winter(cl["PET"]), y0)
    info(f"own Thornthwaite version against 26d's: largest difference {(chk - t['fall_climate']).abs().max():.3f} m over {chk.index.isin(t.index).sum()} wells")
    t["fall_climate_pm"] = climate_off(sp, winter(pm["pm"]), y0)
    add("n_wells", len(t), "wells", "wells with springs before and after the fall (26d)")
    add("pm_span", " to ".join(str(x)[:7] for x in pm_span), "text", f"months Penman-Monteith is worked out over; {n_fill} filled")

    phase(2, "A: place or line")
    G, rows, cen = grid(), [], {}
    rng = np.random.default_rng(config.FALL_ORIGIN_SEED)
    for v, lab in FALLS.items():
        x = t.dropna(subset=[f"fall_{v}", *LINES.values()])
        y = x[f"fall_{v}"].to_numpy()
        XG = centre_predictors(G, x["E"].to_numpy(), x["N"].to_numpy())
        rm = {"mean only": float(np.sqrt(np.mean([(y[k] - np.delete(y, k).mean()) ** 2 for k in range(len(y))])))}
        for nm, c in LINES.items():
            rm[nm] = float(np.sqrt((loo(logd(x[c])[None, :], y, False) ** 2).mean()))
        rm["free centre"] = float(np.sqrt((loo(XG, y, True) ** 2).mean()))
        i, _, _ = best_centre(XG, y)
        cen[v] = G[i]
        best_line = min((rm[n], n) for n in LINES)
        gain = 1 - rm["free centre"] / best_line[0]
        rows += [dict(fall=lab, source=n, n_wells=len(y), loo_rmse_m=q, centre_E=G[i][0] if n == "free centre" else np.nan,
                      centre_N=G[i][1] if n == "free centre" else np.nan) for n, q in rm.items()]
        add(f"loo_centre_{v}_m", rm["free centre"], "m", f"left-out error of the free centre; {lab}, {len(y)} wells")
        add(f"loo_best_line_{v}_m", best_line[0], "m", f"left-out error of the best line source; {lab}")
        add(f"best_line_{v}", best_line[1], "text", f"which line that is; {lab}")
        add(f"loo_shore_{v}_m", rm["shore"], "m", f"left-out error of distance from the shore; {lab}")
        add(f"centre_gain_{v}", gain, "fraction", f"how much smaller the free centre's left-out error is than the best line's; {lab}")
        add(f"centre_E_{v}", float(G[i][0]), "m", f"best centre, easting (OSGB36); {lab}")
        add(f"centre_N_{v}", float(G[i][1]), "m", f"best centre, northing (OSGB36); {lab}")
        step(f"{lab}: " + ", ".join(f"{n} {q:.3f}" for n, q in rm.items()) + f"; centre E{G[i][0]:.0f} N{G[i][1]:.0f}")
    gains = [1 - r_["loo_rmse_m"] / min(q["loo_rmse_m"] for q in rows if q["fall"] == r_["fall"] and q["source"] in LINES)
             for r_ in rows if r_["source"] == "free centre" and r_["fall"] != FALLS["climate_pm"]]
    vA = ("from a place" if all(g >= config.FALL_ORIGIN_GAIN for g in gains)
          else "from a line" if all(g < config.FALL_ORIGIN_GAIN for g in gains) else "not resolved")
    add("a_verdict", vA, "text", "SQ-26 A: the fall centred on a place, on a line, or not resolved (the two versions of the rule)")
    # Follow-up (SQ-26, 2026-12-30): the first run's centre ran to the grid's western edge, out at sea, where no well stands.
    # The centre is confined to the site, and a straight-line shape is run beside the log.
    site = load_site_outline()
    GS = np.array([p for p in G if site.contains(Point(*p))])
    cs, gains_s = {}, []
    for v, lab in FALLS.items():
        x = t.dropna(subset=[f"fall_{v}", *LINES.values()])
        y = x[f"fall_{v}"].to_numpy()
        for sh in ("log", "straight"):
            fn = logd if sh == "log" else (lambda d: np.abs(np.asarray(d, float)))
            XS = centre_predictors(GS, x["E"].to_numpy(), x["N"].to_numpy(), sh)
            i, _, _ = best_centre(XS, y)
            e = float(np.sqrt((loo(XS, y, True) ** 2).mean()))
            bl = min(float(np.sqrt((loo(fn(x[c])[None, :], y, False) ** 2).mean())) for c in LINES.values())
            cs[v, sh] = GS[i]
            gains_s.append(1 - e / bl)
            rows.append(dict(fall=lab, source=f"free centre on the site, {sh}", n_wells=len(y), loo_rmse_m=e, centre_E=GS[i][0], centre_N=GS[i][1]))
            for k_, val, u in (("loo", e, "m"), ("best_line_loo", bl, "m"), ("gain", 1 - e / bl, "fraction"), ("E", float(GS[i][0]), "m"), ("N", float(GS[i][1]), "m")):
                add(f"site_{v}_{sh}_{k_}", val, u, f"follow-up, centre confined to the site, {sh} distance: {k_}; {lab}")
            step(f"on the site, {sh}, {lab}: {e:.3f} against {bl:.3f} for the best line; centre E{GS[i][0]:.0f} N{GS[i][1]:.0f}")
    gs = gains_s
    add("site_n_beats", int(sum(g >= config.FALL_ORIGIN_GAIN for g in gs)), "fits", f"of the {len(gs)} follow-up fits, those where the centre beats the best line by the rule's margin")
    x = t.dropna(subset=["fall_read"])
    G = GS
    XG, y = centre_predictors(G, x["E"].to_numpy(), x["N"].to_numpy(), "straight"), x["fall_read"].to_numpy()
    boot = []
    for _ in range(config.FALL_ORIGIN_BOOT):
        k = rng.integers(0, len(y), len(y))
        if len(set(k)) >= 6:
            boot.append(G[best_centre(XG[:, k], y[k])[0]])
    boot = np.array(boot)
    for q in (5, 95):
        add(f"centre_E_p{q}", float(np.percentile(boot[:, 0], q)), "m", f"{q}th percentile of the centre's easting over {len(boot)} resamples of the wells; on the site, straight-line distance")
        add(f"centre_N_p{q}", float(np.percentile(boot[:, 1], q)), "m", f"{q}th percentile of the centre's northing over the same")
    pd.DataFrame(rows).round(4).to_csv(f["a"], index=False); saved(f["a"])
    C0, C = cen["read"], cs["read", "straight"]      # B and C use the follow-up's centre: the first lies out at sea
    named = t.loc[config.FALL_ORIGIN_NAMED_WELL]
    add("centre_to_named_m", float(np.hypot(C[0] - named["E"], C[1] - named["N"])), "m", f"the follow-up centre (as read) to {config.FALL_ORIGIN_NAMED_WELL.upper()}")
    result("A", vA)

    phase(3, "B: order")
    t["d_centre_m"] = np.hypot(t["E"] - C[0], t["N"] - C[1])
    win = pd.read_csv(d26 / "26d_fall_2009_step_window.csv").set_index("well")
    win = win[(win["step"].astype(str) == "True") & (win["step_size_mm"] < 0)]
    who = pd.read_csv(d26 / "26d_fall_2009_step_order.csv").set_index("well")
    loc = pd.read_csv(paths.INT_WELL_ELEVATIONS); loc.index = loc["Name"].map(normalize_well_name)
    dates = {"window": win["step_date_decimal"], "whole": who["step_date_decimal"],
             "lasting": pd.Series({w: lasting_fall_month(lev[w]) for w in t.index if w in lev}).dropna()}
    lab = {"window": "step searched 2008-07 to 2010-06 (26d)", "whole": "step searched over the whole record (Script 25)",
           "lasting": f"first of six readings {config.FALL_ORIGIN_LASTING_M:g} m below 2006-08"}
    rb, okB = [], {}
    coast = t["dist_coast_m"].combine_first(win["dist_coast_m"]).combine_first(who["dist_coast_m"])
    for k, s in dates.items():
        g = pd.DataFrame({"date": s, "shore": coast.reindex(s.index)})
        E_ = t["E"].combine_first(win["E"]).reindex(s.index).fillna(loc["E"].reindex(s.index)) if "E" in loc else t["E"].combine_first(win["E"]).reindex(s.index)
        N_ = t["N"].combine_first(win["N"]).reindex(s.index).fillna(loc["N"].reindex(s.index)) if "N" in loc else t["N"].combine_first(win["N"]).reindex(s.index)
        g["centre"] = np.hypot(E_ - C[0], N_ - C[1])
        g = g.dropna()
        rc, rs = spearmanr(g["date"], g["centre"]), spearmanr(g["date"], g["shore"])
        two = rank_two(g["date"], g["centre"], g["shore"]) if len(g) >= config.FALL_ORIGIN_MIN_DATES else (np.nan,) * 4
        okB[k] = bool(two[1] < 0.05 and two[0] > 0)
        rb.append(dict(dating=lab[k], n_wells=len(g), first=g["date"].min(), first_wells=" ".join(g.index[g["date"] == g["date"].min()]), last=g["date"].max(),
                       rho_centre=rc[0], p_centre=rc[1], rho_shore=rs[0], p_shore=rs[1], b_centre=two[0], p_centre_given_shore=two[1], b_shore=two[2], p_shore_given_centre=two[3]))
        for nm, val in (("n", len(g)), ("rho_centre", rc[0]), ("p_centre", rc[1]), ("rho_shore", rs[0]), ("p_shore", rs[1]), ("p_centre_given_shore", two[1]), ("p_shore_given_centre", two[3])):
            add(f"date_{k}_{nm}", float(val), "wells" if nm == "n" else "", f"{nm.replace('_', ' ')}; dates by {lab[k]}")
        step(f"{lab[k]}: n {len(g)}, rho centre {rc[0]:.2f} (p {rc[1]:.3f}), shore {rs[0]:.2f} (p {rs[1]:.3f}); together p {two[1]:.3f} and {two[3]:.3f}; first {rb[-1]['first_wells']}")
        t[f"date_{k}"] = s
    vB = "spreads from the centre" if okB["window"] else "not shown"
    add("b_verdict", vB, "text", "SQ-26 B: dates rise from the centre with the shore's distance held (26d's dating)")
    add("b_n_datings", int(sum(okB.values())), "datings", "of the three, those that show it")
    pd.DataFrame(rb).round(4).to_csv(f["b"], index=False); saved(f["b"])
    result("B", vB)

    phase(4, "C: the 2008 erosion")
    r = retreat_2006_2009()
    near = r.iloc[int(np.hypot(r["E"] - C[0], r["N"] - C[1]).to_numpy().argmin())]
    dn = np.hypot(r["E"] - near["E"], r["N"] - near["N"])
    loc_r = float(r.loc[dn <= config.FALL_ORIGIN_SHORE_HALF_M, "retreat_m"].median())
    pct = float((r["retreat_m"] < loc_r).mean())
    c1 = pct >= 0.75
    ev = pd.read_csv(paths.OUT_40_STORM_EVENTS, parse_dates=["date"])
    e8 = ev[ev["date"].dt.year == 2008]
    s1 = e8["date"].min(); big = e8.loc[e8["hs_max_m"].idxmax()]
    first_fall = float(dates["window"].min())
    c2 = first_fall >= s1.year + (s1.month - 0.5) / 12
    d_c = float(np.hypot(near["E"] - C[0], near["N"] - C[1]))
    between = t[(t["dist_coast_m"] < d_c) & (t["d_centre_m"] <= config.FALL_ORIGIN_BETWEEN_M)]
    at = t.nsmallest(3, "d_centre_m")
    c3 = bool(len(between) and between["fall_read"].median() <= at["fall_read"].median())
    maod = pd.read_csv(paths.INT_WELLS_CLEAN_MAOD, index_col=0, parse_dates=True)
    maod.columns = [normalize_well_name(c) for c in maod.columns]
    nw = config.FALL_ORIGIN_NAMED_WELL
    x_, fall_ = float(named["dist_coast_m"]), -float(named["fall_read"])
    slope = float((maod[nw].loc["2006":"2008-06"].mean() - _e16_mhw()) / x_) if nw in maod else np.nan
    D = float(pd.read_csv(paths.OUT_20_REPORT_NUMBERS).set_index("Parameter").loc["drawdown_diffusivity_m2_per_day", "Value"])
    tt = (pd.Timestamp(config.FALL_ORIGIN_SEEN_BY) - big["date"]).days
    frac = float(erfc(x_ / (2 * np.sqrt(D * tt))))
    top = float(r["retreat_m"].max())
    made, made_top = loc_r * slope * frac, top * slope * frac
    c4 = made >= 0.5 * fall_
    vC = "consistent with erosion" if all((c1, c2, c3, c4)) else "not the erosion alone" if not (c1 and c4) else "in part"
    for k, v, u, n in (("shore_dist_m", d_c, "m", "the centre to the nearest shore point"), ("retreat_near_m", loc_r, "m", f"median retreat 2006 to April 2009 within {config.FALL_ORIGIN_SHORE_HALF_M:g} m of that point"),
                       ("retreat_near_pct", pct, "fraction", "share of the frontage's transects that retreated less"), ("retreat_median_m", float(r["retreat_m"].median()), "m", "the frontage's median, the same span"),
                       ("retreat_max_m", top, "m", "its largest"), ("retreat_max_to_centre_m", float(np.hypot(*(r.loc[r["retreat_m"].idxmax(), ["E", "N"]].to_numpy(float) - C))), "m", "that transect to the centre"),
                       ("storm_first_2008", str(s1.date()), "date", "the first storm day of 2008 (40_10)"), ("storm_largest_2008", str(big["date"].date()), "date", "2008's highest waves (40_10)"),
                       ("first_step", first_fall, "yr", "the earliest step, 26d's dating"), ("n_between", len(between), "wells", "wells nearer the shore than the centre and near it: " + ", ".join(between.index)),
                       ("fall_between_m", float(between["fall_read"].median()) if len(between) else np.nan, "m", "their median fall"), ("fall_at_centre_m", float(at["fall_read"].median()), "m", "the three wells nearest the centre: " + ", ".join(at.index)),
                       ("shore_slope", slope, "m/m", f"water-table slope from {nw.upper()} to mean high water, 2006 to June 2008"), ("reach_fraction", frac, "fraction", f"of a sudden fall at the shore, the part reaching {nw.upper()} by {config.FALL_ORIGIN_SEEN_BY} (D {D:g} m2/day)"),
                       ("erosion_fall_m", made, "m", f"fall at {nw.upper()} the retreat beside the centre could cause by then"), ("erosion_fall_max_m", made_top, "m", "the same for the frontage's largest retreat"),
                       ("named_fall_m", fall_, "m", f"{nw.upper()}'s fall, springs of 2007-09 less those of 2010-25"), ("c1", int(c1), "flag", "retreat beside the centre in the top quarter"), ("c2", int(c2), "flag", "no step before the first 2008 storm"),
                       ("c3", int(c3), "flag", "wells between the centre and the shore fell as far"), ("c4", int(c4), "flag", "such a retreat makes at least half the fall"), ("c_verdict", vC, "text", "SQ-26 C")):
        add(k, v, u, n)
        step(f"{k}: {v if isinstance(v, str) else round(float(v), 4)}")
    r.round(2).to_csv(f["c"], index=False); saved(f["c"])
    result("C", vC)

    phase(5, "D: the forest edge")
    cut = pd.Timestamp(config.FALL_ORIGIN_CLEARED_FROM); cut = cut.year + (cut.month - 0.5) / 12
    share = float((dates["window"] < cut).mean()); share_l = float((dates["lasting"] < cut).mean())
    vD = "excluded" if share >= 0.75 else "not excluded"
    add("share_before_clearing", share, "fraction", "wells that step down before the forest edge could have been cleared (May 2012); by construction 1 in 26d's window")
    add("share_before_clearing_lasting", share_l, "fraction", "the same by the first lasting fall, searched to June 2011")
    add("d_verdict", vD, "text", "SQ-26 D"); result("D", vD)

    t.round(4).to_csv(f["w"]); saved(f["w"])
    rn.save(f["rn"]) if hasattr(rn, "save") else rn.write(f["rn"])
    saved(f["rn"])
    if not no_fig:
        plot(t, G, None, C, boot, r, None, f["fig"]); saved(f["fig"])
    done(SCRIPT_ID)
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--out"); ap.add_argument("--no-fig", action="store_true")
    a = ap.parse_args()
    sys.exit(main(a.out, a.no_fig))
