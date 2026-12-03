#!/usr/bin/env python3
"""
56_forest_warren_divergence.py — forest against warren: when did one respond and the other not? (J-36)

QUESTION
  Martin, 2026-12-02: "Are there any particular years or times when the forest responded but the warren didn't, and
  vice versa?" The read-only analysis (job J-36, working/updates/NRG_findings_forest_vs_warren_divergence_2026-12-02.md)
  found that the forest's departures from the warren are carried by the Main Forest (C4), not by land cover as such.
  Martin then asked that the finding be a pipeline step: "even if its a sentence, all numbers have to be traceable
  fields". This script is that step; every number it reports is a field in 56_report_numbers.csv.

METHOD (rule fixed before the run; config FW_*)
  Groups are D-348's: 02_cluster_stats.csv, In_Cluster_Level wells only. Forest = FOREST_CIDS (C4, C3f); warren = the
  other groups (C1, C2, C3o); warren_dune = C2 + C3o; forest_noedge drops the edge wells (D-349 (8)), which C4, a
  single-cover cluster, otherwise keeps. Window: D-347, RECORD_FIT_START to REFERENCE_CUTOFF_DATE.
  Anomaly: each well deseasonalised against its own monthly climatology over the window; a group's anomaly is the mean
  over its wells present that month. A water year runs October-September, labelled by its ending year, and counts with
  FW_MIN_MONTHS_PER_YEAR months.
    R1   each group's water-year mean anomaly, in SDs of its own water-year means: does one pass FW_K while the other
         does not (and they differ by FW_K)?
    R1b  group A's monthly anomaly regressed on group B's over the window; the residual is the part of A's movement B
         did not share. Its water-year mean, in SDs of the monthly residual, is the relative excess.
    R3   Model B's residual (Script 22, 22_residuals_wide.csv: one-step error on the monthly change) averaged over each
         group; A minus B summed over the water year is the change the weather did not explain in A and did in B;
         z over the window's water years.
    Events the FW_N_WET_WINDOWS wettest non-overlapping windows of each FW_WET_WINDOW_MONTHS length of P - PET inside the window;
         each group's anomaly the month before and at the end, and the change.
  A year is flagged at FW_K_PRIMARY; FW_K_SENSITIVITY is reported beside it.

OUTPUTS (outputs/56_forest_warren_divergence/)
  56_01_group_series_monthly.csv   month x group: anomaly, n wells, Model B residual; R1b and R3 per pair
  56_02_water_years.csv            pair x water year: R1 z, R1b excess and z, R3 m/yr and z, flags at both k
  56_03_wet_windows.csv            the wet windows and each group's response
  56_04_wells_by_water_year.csv    well x water year: anomaly, R1b excess (forest wells), Model B residual sum
  56_05_forest_warren_divergence.png
  56_report_numbers.csv            fw_*

Run directly:  python3 src/56_forest_warren_divergence.py [--no-fig]
"""
from __future__ import annotations

__version__ = "1.0.0"  # Hollingham (2026) - 2026-12-02. First issue (with the size fields fw_r1b_max_abs_excess_*, fw_r1b_sd_wy_excess_*, fw_r3_max_abs_diff_*, and rank-free wet-window keys fw_wet{3,6}m_YYYYMM_*: a z-score alone hides that C3f against C3o parts by a third of what C4 does) (J-36; Martin: "c4 findings should be a pipeline step even if its a sentence, all numbers have to be traceable fields"). Ports working/updates/J36_forest_warren_2026-12-02/j36_divergence.py (R1b, R3, the wet windows) and reproduces its numbers.

import argparse
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
if str(REPO / "src") not in sys.path:
    sys.path.insert(0, str(REPO / "src"))

import numpy as np                                            # noqa: E402
import pandas as pd                                           # noqa: E402

from utils.paths import (                                     # noqa: E402
    DIR_56, OUT_56_MONTHLY, OUT_56_WATER_YEARS, OUT_56_WET_WINDOWS, OUT_56_WELLS, OUT_56_FIG,
    OUT_56_REPORT_NUMBERS, INT_CLIMATE, INT_WELLS_REFERENCE, INT_CLUSTER_STATS, INT_22_RESIDUALS_WIDE,
)
from utils.config import (                                    # noqa: E402
    RECORD_FIT_START, REFERENCE_CUTOFF_DATE, FOREST_CIDS, CLUSTER_SHORT, CLEARFELL_DATE_ISO, SCRAPING_DATE_ISO,
    FW_K_PRIMARY, FW_K_SENSITIVITY, FW_MIN_MONTHS_PER_YEAR, FW_WET_WINDOW_MONTHS, FW_N_WET_WINDOWS, FW_PAIRS,
)
from utils.console_utils import banner, phase, step, info, warn, saved, result, done  # noqa: E402
from utils.report_numbers_utils import ReportNumbers          # noqa: E402

FIT0, FIT1 = pd.Timestamp(RECORD_FIT_START), pd.Timestamp(REFERENCE_CUTOFF_DATE)
FIRST_FULL_WY = FIT0.year + 1 if FIT0.month <= 10 else FIT0.year + 2   # first water year wholly inside the window
LAST_FULL_WY = FIT1.year if FIT1.month >= 9 else FIT1.year - 1


# ── groups ───────────────────────────────────────────────────────────────────
def groups() -> tuple[dict[str, list[str]], set[str]]:
    st = pd.read_csv(INT_CLUSTER_STATS)
    st = st[st["In_Cluster_Level"].astype(str).str.lower().isin({"true", "1", "1.0"})].copy()
    st["key"] = st["Name_Original"].astype(str).str.lower()
    edge = set(st.loc[st["Edge"].astype(str).str.lower().isin({"true", "1", "1.0"}), "key"])
    by = {int(c): st.loc[st["Cluster"] == c, "key"].tolist() for c in sorted(st["Cluster"].unique())}
    forest = [w for c in FOREST_CIDS for w in by.get(c, [])]
    warren = [w for c, ws in by.items() if c not in FOREST_CIDS for w in ws]
    sets = {"forest": forest, "forest_noedge": [w for w in forest if w not in edge], "warren": warren,
            "warren_dune": [w for c, ws in by.items() if c not in FOREST_CIDS and CLUSTER_SHORT[c] != "C1" for w in ws]}
    for c, ws in by.items():
        sets[CLUSTER_SHORT[c]] = ws
    return sets, edge


def load_wide(path: Path) -> pd.DataFrame:
    d = pd.read_csv(path, index_col=0, parse_dates=True)
    d.columns = [str(c).lower() for c in d.columns]
    return d


def water_year(idx: pd.DatetimeIndex) -> np.ndarray:
    return np.where(idx.month >= 10, idx.year + 1, idx.year)


def wy_mean(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby(water_year(df.index))
    m = g.mean()
    m[g.count() < FW_MIN_MONTHS_PER_YEAR] = np.nan
    return m


def gmean(df: pd.DataFrame, wells: list[str]) -> tuple[pd.Series, pd.Series]:
    w = [x for x in wells if x in df.columns]
    return df[w].mean(axis=1), df[w].notna().sum(axis=1)


def flag(za: float, zb: float, k: float) -> str:
    """'A only', 'B only', 'opposite' or ''. One responds (|z| >= k), the other not, and they differ by >= k."""
    if pd.isna(za) or pd.isna(zb):
        return ""
    if abs(za) >= k and abs(zb) < k and abs(za - zb) >= k:
        return "A only"
    if abs(zb) >= k and abs(za) < k and abs(za - zb) >= k:
        return "B only"
    if abs(za) >= k and abs(zb) >= k and np.sign(za) != np.sign(zb):
        return "opposite"
    return ""


# ── the readings ─────────────────────────────────────────────────────────────
def readings(A: pd.DataFrame, R: pd.DataFrame):
    win = slice(FIT0, FIT1)
    Aw = wy_mean(A)
    rows, monthly, slopes = [], {}, {}
    for key, a, b in FW_PAIRS:
        f = A.loc[win, [a, b]].dropna()
        slope, icpt = np.polyfit(f[b], f[a], 1)
        slopes[key] = (slope, icpt)
        ex = A[a] - (icpt + slope * A[b])
        sd_ex = ex.loc[win].std()
        monthly[f"r1b_{key}"] = ex
        rd = R[a] - R[b]
        monthly[f"r3_{key}"] = rd
        ex_wy = wy_mean(ex.to_frame("x"))["x"]
        rd_wy = wy_mean(rd.to_frame("x"))["x"]
        rd_in = rd_wy.loc[FIRST_FULL_WY:LAST_FULL_WY]
        own = {g: Aw[g].loc[FIRST_FULL_WY:LAST_FULL_WY] for g in (a, b)}
        for y in range(FIRST_FULL_WY, LAST_FULL_WY + 1):
            za = (own[a].get(y) - own[a].mean()) / own[a].std()
            zb = (own[b].get(y) - own[b].mean()) / own[b].std()
            r = {"pair": key, "group_a": a, "group_b": b, "water_year": y,
                 "r1_z_a": za, "r1_z_b": zb,
                 "r1b_excess_m": ex_wy.get(y), "r1b_z": ex_wy.get(y) / sd_ex,
                 "r3_diff_m_per_yr": rd_wy.get(y) * 12.0,
                 "r3_z": (rd_wy.get(y) - rd_in.mean()) / rd_in.std()}
            for k, tag in ((FW_K_PRIMARY, "k1"), (FW_K_SENSITIVITY, "k2")):
                r[f"r1_flag_{tag}"] = flag(za, zb, k)
                r[f"r1b_flag_{tag}"] = "" if pd.isna(r["r1b_z"]) or abs(r["r1b_z"]) < k else ("A high" if r["r1b_z"] > 0 else "A low")
                r[f"r3_flag_{tag}"] = "" if pd.isna(r["r3_z"]) or abs(r["r3_z"]) < k else ("A above weather" if r["r3_z"] > 0 else "A below weather")
            rows.append(r)
    return pd.DataFrame(rows), pd.DataFrame(monthly), slopes


def wet_windows(cl: pd.DataFrame, A: pd.DataFrame) -> pd.DataFrame:
    pe = (cl["P_m"] - cl["PET"]).loc[FIT0:FIT1] * 1000.0
    rows = []
    for months in FW_WET_WINDOW_MONTHS:
        s = pe.rolling(months).sum().dropna()
        s = s[s.index - pd.DateOffset(months=months) >= FIT0 - pd.DateOffset(months=1)]
        chosen = []
        for t in s.sort_values(ascending=False).index:
            if all(abs((t - c).days) > 31 * (months + 2) for c in chosen):
                chosen.append(t)
            if len(chosen) == FW_N_WET_WINDOWS:
                break
        for rank, t in enumerate(chosen, start=1):
            t0 = t - pd.DateOffset(months=months)
            r = {"months": months, "rank": rank, "start": (t0 + pd.DateOffset(months=1)).strftime("%Y-%m"),
                 "end": t.strftime("%Y-%m"), "p_minus_pet_mm": s[t]}
            for g in ("forest", "warren", "C4", "C3f", "C3o", "warren_dune"):
                r[f"{g}_before_m"], r[f"{g}_end_m"] = A[g].get(t0), A[g].get(t)
                r[f"{g}_rise_m"] = A[g].get(t) - A[g].get(t0)
            rows.append(r)
    return pd.DataFrame(rows)


def plot(A, M, wy, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(3, 1, figsize=(13, 11), sharex=True)
    for g, c in (("forest", "#2e7d32"), ("warren", "#c58f00")):
        ax[0].plot(A.index, A[g], color=c, lw=1.2, label=g)
    show = (("forest_warren", "k", 1.4), ("c4_dune", "#7f77dd", 1.0), ("c3f_c3o", "#1b5e20", 1.0))
    for k_, c, lw in show:
        ax[1].plot(M.index, M[f"r1b_{k_}"].rolling(12, min_periods=9, center=True).mean(), color=c, lw=lw, label=k_)
        ax[2].plot(M.index, M[f"r3_{k_}"].cumsum(), color=c, lw=lw, label=k_)
    fw = wy[wy.pair == "forest_warren"]
    for i, col in ((1, "r1b_z"), (2, "r3_z")):
        for r in fw.itertuples():
            z = getattr(r, col)
            if pd.notna(z) and abs(z) >= FW_K_PRIMARY:
                ax[i].axvspan(pd.Timestamp(f"{r.water_year - 1}-10-01"), pd.Timestamp(f"{r.water_year}-09-30"),
                              color="#2e7d32" if z > 0 else "#b71c1c", alpha=0.12)
    for a_ in ax:
        a_.axvspan(A.index.min(), FIT0, color="0.9", zorder=0)
        a_.axhline(0, color="0.5", lw=0.6)
        for d in (SCRAPING_DATE_ISO, CLEARFELL_DATE_ISO):
            a_.axvline(pd.Timestamp(d), color="0.3", ls=":", lw=0.9)
        a_.set_ylabel("m")
        a_.legend(loc="upper right", fontsize=8, ncol=3)
    ax[0].set_title("Mean deseasonalised level: forest and warren (grey: before the D-347 window, context only)")
    ax[1].set_title(f"R1b: level not shared with the other group, 12-month mean; shaded: forest-warren water years "
                    f"beyond {FW_K_PRIMARY:g} SD", fontsize=9)
    ax[2].set_title("R3: cumulative Model B residual difference, the change the weather does not explain; shaded as above",
                    fontsize=9)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


# ── main ─────────────────────────────────────────────────────────────────────
def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-fig", action="store_true")
    args = ap.parse_args()
    banner("56", "Forest against warren: when did one respond and the other not? (J-36)", version=__version__)
    DIR_56.mkdir(parents=True, exist_ok=True)

    phase(1, "Groups and anomalies")
    sets, edge = groups()
    for g in ("forest", "forest_noedge", "warren", "C4", "C3f", "C3o"):
        step(f"{g:14s} {len(sets[g]):3d} wells")
    lev = load_wide(INT_WELLS_REFERENCE)
    res = load_wide(INT_22_RESIDUALS_WIDE)
    cl = pd.read_csv(INT_CLIMATE, index_col=0, parse_dates=True)
    fit = lev.loc[FIT0:FIT1]
    clim = fit.groupby(fit.index.month).mean()
    anom = lev - clim.reindex(lev.index.month).set_index(lev.index)
    A = pd.DataFrame({g: gmean(anom, w)[0] for g, w in sets.items()})
    N = pd.DataFrame({g: gmean(anom, w)[1] for g, w in sets.items()})
    R = pd.DataFrame({g: gmean(res, w)[0] for g, w in sets.items()})
    missing = sorted(set(w for g in ("forest", "warren") for w in sets[g]) - set(res.columns))
    if missing:
        info(f"no Model B residual series (Script 22) for: {', '.join(missing)}")

    phase(2, "Readings R1, R1b, R3")
    wy, M, slopes = readings(A, R)
    monthly = pd.concat([A.add_prefix("anom_"), N.add_prefix("n_"), R.add_prefix("resid_"), M], axis=1)
    monthly.to_csv(OUT_56_MONTHLY, index_label="month"); saved(OUT_56_MONTHLY.name)
    wy.to_csv(OUT_56_WATER_YEARS, index=False); saved(OUT_56_WATER_YEARS.name)
    for key, *_ in FW_PAIRS:
        x = wy[wy.pair == key]
        f1b = ", ".join(f"{r.water_year} {r.r1b_z:+.2f}" for r in x.itertuples() if r.r1b_flag_k1)
        f3 = ", ".join(f"{r.water_year} {r.r3_z:+.2f}" for r in x.itertuples() if r.r3_flag_k1)
        result(f"{key}: R1b years beyond {FW_K_PRIMARY:g} SD", f1b or "none")
        result(f"{key}: R3 years beyond {FW_K_PRIMARY:g} SD", f3 or "none")

    phase(3, "Wet windows")
    ww = wet_windows(cl, A)
    ww.to_csv(OUT_56_WET_WINDOWS, index=False); saved(OUT_56_WET_WINDOWS.name)
    for r in ww.itertuples():
        step(f"{r.months}m  {r.start} to {r.end}  P-PET {r.p_minus_pet_mm:6.1f} mm  forest {r.forest_rise_m:+.3f}  "
             f"warren {r.warren_rise_m:+.3f}  (warren before {r.warren_before_m:+.2f})")

    phase(4, "Wells by water year")
    slope, icpt = slopes["forest_warren"]
    wex = anom[[w for w in sets["forest"] if w in anom.columns]].sub(icpt + slope * A["warren"], axis=0)
    wa, wx = wy_mean(anom), wy_mean(wex)
    rs = res.groupby(water_year(res.index)).sum(min_count=FW_MIN_MONTHS_PER_YEAR)
    group_of = {w: g for g in ("C1", "C2", "C3o", "C3f", "C4") if g in sets for w in sets[g]}
    wl = []
    for w in sorted(group_of):
        for y in range(FIRST_FULL_WY, LAST_FULL_WY + 1):
            wl.append({"well": w, "group": group_of[w], "edge": w in edge, "water_year": y,
                       "anomaly_m": wa[w].get(y) if w in wa.columns else np.nan,
                       "r1b_forest_excess_m": wx[w].get(y) if w in wx.columns else np.nan,
                       "modelB_resid_sum_m": rs[w].get(y) if w in rs.columns else np.nan})
    WL = pd.DataFrame(wl)
    WL.to_csv(OUT_56_WELLS, index=False); saved(OUT_56_WELLS.name)

    if not args.no_fig:
        plot(A, M, wy, OUT_56_FIG); saved(OUT_56_FIG.name)

    phase(5, "Report numbers")
    rr = ReportNumbers()
    W = f"D-347 window {RECORD_FIT_START[:7]} to {REFERENCE_CUTOFF_DATE[:7]}; water years {FIRST_FULL_WY}-{LAST_FULL_WY}"
    for g in ("forest", "forest_noedge", "warren", "warren_dune", "C4", "C3f", "C3o"):
        rr.add(f"fw_n_wells_{g.lower()}", len(sets[g]), unit="count", note="D-348 In_Cluster_Level wells")
    win = slice(FIT0, FIT1)
    rr.add("fw_r_monthly_forest_warren", A.loc[win, ["forest", "warren"]].corr().iloc[0, 1], unit="r", note=f"monthly anomaly; {W}")
    rr.add("fw_r_monthly_c3f_c3o", A.loc[win, ["C3f", "C3o"]].corr().iloc[0, 1], unit="r", note=f"monthly anomaly; {W}")
    Aw = wy_mean(A).loc[FIRST_FULL_WY:LAST_FULL_WY]
    for g in ("forest", "warren", "C4", "C3f", "C3o"):
        rr.add(f"fw_sd_wy_anomaly_{g.lower()}", Aw[g].std(), unit="m", note=f"SD of water-year mean anomaly; {W}")
    for key, a, b in FW_PAIRS:
        x = wy[wy.pair == key]
        rr.add(f"fw_r1b_slope_{key}", slopes[key][0], unit="ratio", note=f"OLS of {a} anomaly on {b}; {W}")
        rr.add(f"fw_r1b_max_abs_excess_{key}", x["r1b_excess_m"].abs().max(), unit="m",
               note=f"largest water-year |R1b excess| of {a} over {b}; the size behind the z-scores; {W}")
        rr.add(f"fw_r1b_sd_wy_excess_{key}", x["r1b_excess_m"].std(), unit="m", note=f"SD of the water-year R1b excess; {W}")
        rr.add(f"fw_r3_max_abs_diff_{key}", x["r3_diff_m_per_yr"].abs().max(), unit="m/yr", note=f"largest water-year |R3 difference|; {W}")
        for tag, k in (("k1", FW_K_PRIMARY), ("k2", FW_K_SENSITIVITY)):
            rr.add(f"fw_r1_n_years_one_only_{key}_{tag}", int(x[f"r1_flag_{tag}"].isin(["A only", "B only"]).sum()),
                   unit="count", note=f"water years one group beyond {k:g} SD of its own, the other not; {W}")
            rr.add(f"fw_r1b_years_{key}_{tag}", " ".join(str(y) for y in x.loc[x[f"r1b_flag_{tag}"] != "", "water_year"]) or "none",
                   unit="text", note=f"R1b |z| >= {k:g}")
            rr.add(f"fw_r3_years_{key}_{tag}", " ".join(str(y) for y in x.loc[x[f"r3_flag_{tag}"] != "", "water_year"]) or "none",
                   unit="text", note=f"R3 |z| >= {k:g}")
        for r in x.itertuples():                                  # every water year, so any later sentence has a field
            y = r.water_year
            rr.add(f"fw_r1b_z_{key}_wy{y}", r.r1b_z, unit="SD", note=f"{a} level not shared with {b}, WY {y - 1}/{y % 100:02d}")
            rr.add(f"fw_r1b_excess_{key}_wy{y}", r.r1b_excess_m, unit="m", note=f"WY {y - 1}/{y % 100:02d}")
            rr.add(f"fw_r3_z_{key}_wy{y}", r.r3_z, unit="SD", note=f"Model B residual {a} minus {b}, WY {y - 1}/{y % 100:02d}")
            rr.add(f"fw_r3_diff_{key}_wy{y}", r.r3_diff_m_per_yr, unit="m/yr", note=f"WY {y - 1}/{y % 100:02d}")
    for g in ("forest", "warren", "C4", "C3f", "C3o"):
        for y in range(FIRST_FULL_WY, LAST_FULL_WY + 1):
            rr.add(f"fw_anomaly_{g.lower()}_wy{y}", Aw[g].get(y), unit="m", note=f"group mean water-year anomaly, WY {y - 1}/{y % 100:02d}")
    # C4's share: how many C4 wells carry each R1b year flagged at k1 in the forest-warren pair, with the same sign
    fwk = wy[(wy.pair == "forest_warren") & (wy.r1b_flag_k1 != "")]
    for r in fwk.itertuples():
        v = WL[(WL.group == "C4") & (WL.water_year == r.water_year)]["r1b_forest_excess_m"].dropna()
        rr.add(f"fw_r1b_c4_same_sign_wy{r.water_year}", int((np.sign(v) == np.sign(r.r1b_z)).sum()), unit="count",
               note=f"of {len(v)} C4 wells, R1b forest excess with the sign of the group's")
    for r in ww.itertuples():
        tag = f"wet{r.months}m{r.rank}"
        rr.add(f"fw_{tag}_window", f"{r.start} to {r.end}", unit="text", note=f"rank {r.rank} of the {r.months}-month P - PET windows in the D-347 window")
        rr.add(f"fw_{tag}_p_minus_pet", r.p_minus_pet_mm, unit="mm", note=f"{r.start} to {r.end}")
        for g in ("forest", "warren", "C4", "C3f", "C3o"):
            rr.add(f"fw_{tag}_rise_{g.lower()}", getattr(r, f"{g}_rise_m"), unit="m", note=f"anomaly change, {r.start} to {r.end}")
            rr.add(f"fw_{tag}_before_{g.lower()}", getattr(r, f"{g}_before_m"), unit="m", note="anomaly the month before the window")
        # rank-free keys, named by the window's first month: a later run that re-ranks the windows cannot point a
        # sentence at a different winter (Martin 2026-12-02: "add rank-free wet window keys"). Start and end are ISO
        # months, so a document can bind them as date fields (field_sync 1.3.0).
        fx = f"wet{r.months}m_{r.start.replace('-', '')}"
        rr.add(f"fw_{fx}_start", r.start, unit="date", note=f"first month of the {r.months}-month window; rank {r.rank}")
        rr.add(f"fw_{fx}_end", r.end, unit="date", note=f"last month of the {r.months}-month window")
        rr.add(f"fw_{fx}_rank", r.rank, unit="rank", note=f"of the {FW_N_WET_WINDOWS} wettest {r.months}-month P - PET windows in the D-347 window")
        rr.add(f"fw_{fx}_p_minus_pet", r.p_minus_pet_mm, unit="mm", note=f"{r.start} to {r.end}")
        for g in ("forest", "warren", "C4", "C3f", "C3o"):
            rr.add(f"fw_{fx}_rise_{g.lower()}", getattr(r, f"{g}_rise_m"), unit="m", note=f"anomaly change, {r.start} to {r.end}")
            rr.add(f"fw_{fx}_before_{g.lower()}", getattr(r, f"{g}_before_m"), unit="m", note="anomaly the month before the window")
    rr.save(OUT_56_REPORT_NUMBERS)
    back = pd.read_csv(OUT_56_REPORT_NUMBERS)
    if len(back) != len(rr.rows) or back["Parameter"].duplicated().any():
        warn("56_report_numbers.csv did not read back cleanly")
        return 1
    saved(f"{OUT_56_REPORT_NUMBERS.name} ({len(rr.rows)} rows, read back)")
    done("56")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
