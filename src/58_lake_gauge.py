#!/usr/bin/env python3
"""
58_lake_gauge.py - Do the wells near Llyn Rhos-Ddu stand above the lake, and where is the divide to its south?
===============================================================================================================

A pipeline step of its own (CLAUDE.md section 1), for Paper 1's lake paragraph. Martin, Paper 1 editor chat, 2027-01-02: "Tell the
coordinator to build a comparison step". SQ-48 in notes/reference/QUESTION_REGISTER.md: a description, with no mark. It adds to
Script 48e (SQ-16, SQ-17) every well near the lake, whatever its cluster, the months below the lake, and the wet state.

METHOD
  Wells: every dipwell within NEAR_M of the gauge. Each month's head (m OD) less the gauge's in the same month, from the first
  month the gauge was read to the record's cutoff. A month is below the lake when the difference is negative.
  Divide: on Script 01b's water-table maps for the wet, mean and dry states, a straight line is run from the gauge on each bearing
  that spans the wells, FAN_STEP apart. The crest is the highest head on the line before it falls DIVIDE_FALL_M. Its distance and
  its height above the lake in the same state are taken on each line, and on the line through the mean position of the
  lake-edge wells (Script 48e's line).
  Limits: the maps are interpolated from the same wells and the gauge. No well stands on the lake's northern or eastern side.

OUTPUTS (outputs/58_lake_gauge/, paths.DIR_58; --out writes elsewhere, for a trial)
  58_01_wells_against_lake.csv, 58_02_divide.csv, 58_03_wells_against_lake.png, 58_04_months_below_lake.csv,
  58_report_numbers.csv (lakegauge_*)
"""
from __future__ import annotations

__version__ = "1.1.0"  # 2027-01-02 (changelog 2027-01-02g; J-66; Martin, Paper 1 editor chat: "Yes, please include the dates"): 58_04 lists the months
# the nearest well stood below the lake, with four date keys. Was "1.0.0" (changelog 2027-01-02d; SQ-48): first issue.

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
from utils.render_utils import apply_house_style, render_figure  # noqa: E402
from utils.report_numbers_utils import ReportNumbers          # noqa: E402
from utils.console_utils import banner, phase, done, step, saved  # noqa: E402

SCRIPT_ID = "58"
NEAR_M, FAN_STEP, DIVIDE_FALL_M, LINE_STEP_M = 750.0, 10, 1.0, 10.0
SUMMER = (6, 7, 8, 9)                                         # June to September
STATES = ("wet", "mean", "dry")


def load_sibling(fname: str, alias: str):
    spec = importlib.util.spec_from_file_location(alias, REPO / "src" / fname)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[alias] = mod
    spec.loader.exec_module(mod)
    return mod


def crest(sample, r, z, o, bearing: float):
    """(distance, head) of the crest: the highest head before the line has fallen DIVIDE_FALL_M below it; None if it never does."""
    u = np.array([np.sin(np.radians(bearing)), np.cos(np.radians(bearing))])
    top = (0.0, -np.inf)
    for d in np.arange(0.0, 5000.0, LINE_STEP_M):
        v = sample(r, z, *(o + d * u))
        if not np.isfinite(v):
            if np.isfinite(top[1]):
                return None                                   # the map ends before the fall
            continue
        if v > top[1]:
            top = (float(d), float(v))
        elif v <= top[1] - DIVIDE_FALL_M:
            return top
    return None


def figure(diff: pd.DataFrame, t: pd.DataFrame, path) -> None:
    apply_house_style()
    fig, ax = plt.subplots(figsize=(7.6, 4.4))
    ax.boxplot([diff[w].dropna() for w in t.index], positions=np.arange(len(t)), widths=0.6, whis=(0, 100), patch_artist=True,
               boxprops=dict(facecolor="#cfe0ee", edgecolor="#2a6ca8"), medianprops=dict(color="#0d4a94"))
    ax.axhline(0, color="k", lw=1)
    ax.text(len(t) - 0.5, 0.04, "lake level", ha="right", va="bottom", fontsize=9)
    ax.set_xticks(np.arange(len(t)), [f"{w.upper()}\n{d:.0f} m" for w, d in t["distance_m"].items()], fontsize=8.5)
    ax.set_xlabel("Well, and its distance from the lake gauge")
    ax.set_ylabel("Water level above the lake (m)")
    fig.tight_layout()
    render_figure(fig, path)


def main(out_dir: Path | None = None) -> int:
    banner(SCRIPT_ID, "The wells near Llyn Rhos-Ddu against its gauge, and the divide to its south (SQ-48)", __version__)
    out = Path(out_dir) if out_dir else paths.DIR_58
    out.mkdir(parents=True, exist_ok=True)
    s48e = load_sibling("48e_balance_level.py", "s48e_for_58")
    lake = normalize_well_name(s48e.LAKE)

    phase(1, f"Every well within {NEAR_M:g} m of the gauge, month by month")
    loc = pd.read_csv(paths.INT_WELL_ELEVATIONS)
    loc.index = loc["Name"].map(normalize_well_name)
    m = pd.read_csv(paths.INT_WELLS_CLEAN_MAOD, index_col=0, parse_dates=True)
    m.columns = [normalize_well_name(c) for c in m.columns]
    gauge = m.loc[:pd.Timestamp(config.REFERENCE_CUTOFF_DATE), lake].dropna()
    o = loc.loc[lake, ["E", "N"]].to_numpy(float)
    dE, dN = loc["E"] - o[0], loc["N"] - o[1]
    dist, brg = np.hypot(dE, dN), np.degrees(np.arctan2(dE, dN)) % 360
    near = [w for w in dist.sort_values().index if w in m.columns and w != lake and dist[w] <= NEAR_M]
    diff = m[near].reindex(gauge.index).sub(gauge, axis=0)
    dry = diff.index.month.isin(SUMMER)
    t = pd.DataFrame({w: dict(distance_m=dist[w], bearing_deg=brg[w], months=int(diff[w].notna().sum()), lowest_above_lake_m=diff[w].min(),
                              mean_above_lake_m=diff[w].mean(), months_below=int((diff[w] < 0).sum()),
                              months_below_jun_sep=int((diff[w] < 0)[dry].sum())) for w in near}).T.rename_axis("well")
    print(t.round(3).to_string())

    phase(2, "The divide on each bearing, in the wet, mean and dry states")
    k = pd.read_csv(paths.OUT_48E_LAKE, index_col=0)
    edge = list(k.index[k["lake_edge"].astype(bool)])
    c = loc.loc[edge, ["E", "N"]].mean().to_numpy(float) - o
    line = float(np.degrees(np.arctan2(*c)) % 360)
    fan = [float(b) for b in range(int(np.ceil(t["bearing_deg"].min() / FAN_STEP)) * FAN_STEP, int(t["bearing_deg"].max()) + 1, FAN_STEP)]
    lev = pd.read_csv(paths.DIR_01B / "01b_report_numbers.csv").set_index("Parameter")["Value"]
    rows = []
    for s in STATES:
        r, z = s48e.raster(paths.out_01b_surface(s))
        for b in [line] + fan:
            q = crest(s48e.sample, r, z, o, b)
            rows.append(dict(state=s, bearing_deg=b, edge_line=b == line, crest_m=q[0] if q else np.nan, crest_mOD=q[1] if q else np.nan,
                             above_lake_m=q[1] - float(lev[f"lake_level_{s}_m"]) if q else np.nan))
    d = pd.DataFrame(rows)
    print(d.pivot(index="bearing_deg", columns="state", values=["crest_m", "above_lake_m"]).round(2).to_string())

    phase(3, "Outputs")
    rn, n = ReportNumbers(), t.iloc[0]
    w0, rest = t.index[0], t.iloc[1:]
    for key, v, unit, note in (
        ("lakegauge_n_months", len(gauge), "months", f"months the gauge was read, {gauge.index[0]:%B %Y} to {gauge.index[-1]:%B %Y}"),
        ("lakegauge_radius_m", NEAR_M, "m", "how near the gauge a well must be"),
        ("lakegauge_n_wells", len(t), "wells", "dipwells of any cluster within that distance"),
        ("lakegauge_n_always_above", int((t["months_below"] == 0).sum()), "wells", "those above the lake in every month both were read"),
        ("lakegauge_always_above_lowest_m", float(t.loc[t["months_below"] == 0, "lowest_above_lake_m"].min()), "m", "the least any of those ever stood above it"),
        ("lakegauge_bearing_min_deg", float(t["bearing_deg"].min()), "deg", "bearing of the wells from the gauge, lowest"),
        ("lakegauge_bearing_max_deg", float(t["bearing_deg"].max()), "deg", "bearing of the wells from the gauge, highest"),
        ("lakegauge_nearest_distance_m", float(n["distance_m"]), "m", f"the nearest well, {w0.upper()}"),
        ("lakegauge_nearest_months_below", int(n["months_below"]), "months", f"{w0.upper()}: months below the lake"),
        ("lakegauge_nearest_months_below_jun_sep", int(n["months_below_jun_sep"]), "months", "those of them in June to September"),
        ("lakegauge_nearest_deficit_max_m", float(-n["lowest_above_lake_m"]), "m", f"{w0.upper()}: the most it stood below the lake"),
        ("lakegauge_edge_n_wells", len(edge), "wells", "lake-edge wells (cluster C1) among them"),
        ("lakegauge_divide_n_lines", len(fan), "lines", f"bearings {fan[0]:g} to {fan[-1]:g} degrees"),
    ):
        rn.add(key, float(v), unit=unit, note=note)
    below = -diff.loc[diff[w0] < 0, w0]                          # the months of lakegauge_nearest_months_below, as depths
    for key, v, unit, note in (
        ("lakegauge_nearest_below_first", str(below.index.min().date()), "", f"{w0.upper()}: first month below the lake"),
        ("lakegauge_nearest_below_last", str(below.index.max().date()), "", f"{w0.upper()}: last month below the lake"),
        ("lakegauge_nearest_below_n_summers", int(below.index.year.nunique()), "years", "calendar years with such a month"),
        ("lakegauge_nearest_deficit_max_month", str(below.idxmax().date()), "", f"{w0.upper()}: the month it stood furthest below the lake"),
    ):
        rn.add(key, v, unit=unit, note=note)
    for s in STATES:
        q = d[d["state"].eq(s)]
        e, f = q[q["edge_line"]].iloc[0], q[~q["edge_line"]]
        rn.add(f"lakegauge_divide_{s}_m", float(e["crest_m"]), unit="m", note=f"{s} state: gauge to the divide on the line through the lake-edge wells")
        rn.add(f"lakegauge_divide_{s}_above_lake_m", float(e["above_lake_m"]), unit="m", note=f"{s} state: the divide above the lake's level in that state, same line")
        rn.add(f"lakegauge_divide_{s}_above_lake_min_m", float(f["above_lake_m"].min()), unit="m", note=f"{s} state: lowest over the fan of bearings")
        rn.add(f"lakegauge_divide_{s}_n_found", float(f["crest_m"].notna().sum()), unit="lines", note=f"{s} state: bearings on which the line reaches a divide")
    p = d[~d["edge_line"]].pivot(index="bearing_deg", columns="state", values="crest_m")
    mv = (p["mean"] - p["dry"]).dropna()
    rn.add("lakegauge_divide_dry_shift_m", float(d.loc[d["edge_line"] & d["state"].eq("mean"), "crest_m"].iloc[0] - d.loc[d["edge_line"] & d["state"].eq("dry"), "crest_m"].iloc[0]), unit="m", note="how much nearer the lake the divide is in the dry state than the mean, lake-edge line")
    rn.add("lakegauge_divide_dry_shift_wet_m", float(d.loc[d["edge_line"] & d["state"].eq("wet"), "crest_m"].iloc[0] - d.loc[d["edge_line"] & d["state"].eq("dry"), "crest_m"].iloc[0]), unit="m", note="the same, dry against wet")
    rn.add("lakegauge_divide_dry_shift_min_m", float(mv.min()), unit="m", note="dry against mean: least over the fan (negative: farther from the lake)")
    rn.add("lakegauge_divide_dry_shift_max_m", float(mv.max()), unit="m", note="dry against mean: most over the fan")
    rn.add("lakegauge_divide_dry_shift_n_nearer", float((mv > 0).sum()), unit="lines", note=f"of {len(mv)} bearings, those on which the divide is nearer the lake in the dry state than in the mean")
    t.to_csv(out / paths.OUT_58_PER_WELL.name, float_format="%.6g")
    d.to_csv(out / paths.OUT_58_DIVIDE.name, index=False, float_format="%.6g")
    pd.DataFrame({"well": w0, "month": below.index.strftime("%Y-%m-%d"), "below_lake_m": below.to_numpy()}).to_csv(
        out / paths.OUT_58_MONTHS_BELOW.name, index=False, float_format="%.6g")
    rn.save(out / paths.OUT_58_REPORT_NUMBERS.name)
    figure(diff, t, out / paths.OUT_58_FIG.name)
    step(f"{int((t['months_below'] == 0).sum())} of {len(t)} wells above the lake in every month; {w0.upper()} below it in {int(n['months_below'])}")
    saved(f"{out.name}: 3 tables, 1 figure, report numbers")
    done(SCRIPT_ID)
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[2])
    ap.add_argument("--out", help="write here instead of outputs/ (a trial)")
    raise SystemExit(main(ap.parse_args().out))
