r"""

====================================================================================
09c — SEASONAL BACI ANALYSIS (DUAL CONTROL): SUMMER MINIMA + SPRING MEANS
====================================================================================
Purpose
-------
Evaluates the scraping effect on two annual seasonal metrics at CEH36 and
secondary impact wells (CEH18, CEH21), against both climate and paired
control centroids.  Each well's gap (well value − control centroid value)
is compared pre- vs post-scraping via Welch t-test.

  * Summer minimum (Jun–Sep) — the ecologically critical drought low.
  * Spring mean (Mar–May)    — the season the Curreli ecological
                               thresholds are defined on.

Both metrics run through the IDENTICAL code path (``_run_metric``, driven by
``_METRICS``): one value per well per year, same wells, same years, same N.
The spring mean is NOT a replacement for the summer minimum — both are
reported.  Being a three-month mean rather than an extreme-order statistic,
the spring metric is the less noisy of the two.

Mirrors the methodology of Script 10d (clearfell seasonal BACI) but
applied to the scraping intervention timeline.

The ecological question: does scraping improve the critical summer low
(which determines dune slack habitat viability), and does it shift the
spring level that the habitat thresholds are set against?

Outputs
-------
CSVs:
  09c_01_summer_minima.csv           — per-well, per-year summer minima
  09c_02_summer_minima_shifts.csv    — per-well pre/post shift summary
  09c_05_spring_means.csv            — per-well, per-year spring means
  09c_06_spring_means_shifts.csv     — per-well pre/post shift summary
  09c_report_numbers.csv             — all citable values, BOTH metrics
                                       (distinguished by Parameter key)

Figures:
  09c_03_summer_minima_climate_ctrl.png — 3-panel: raw, impact gap, control gap
  09c_04_summer_minima_paired.png       — paired BACI: CEH36 vs CEH4
  09c_07_spring_means_climate_ctrl.png  — spring sibling of 09c_03
  09c_08_spring_means_paired.png        — spring sibling of 09c_04

Note: the spring figures carry no SD15b/SD16 threshold bands — those are the
SUMMER slack viability limits and have no spring equivalent.

References
----------
Hollingham (2026), §4.5.  Part of the Script 09 scraping analysis suite.
====================================================================================
"""

__version__ = "1.11.0"  # Hollingham (2026) - 2026-11-30 (the replacement Paper C; Martin: "we need to examine paper 2 scraping benefit range"): CEH36's summer-minimum shifts (paired, climate centroid) also against the summers after the 2012 step CEH36 and CEH4 share, from the published annual gaps (Welch t); keys CEH36_summer_min_*_after_2012. The published keys are unchanged. Was "1.10.0"  # Hollingham (2026) — 2026-11-24. CEH18 and CEH21 get TWO tests, three eras (J-16 §4.5
#   Q2, Martin: "ceh 18 and 21 weren't scrapped in 2015 ... however the areas near ceh 18 and 21 were scrapped
#   so there may be a detectable" effect). Until now every well was split at the April 2015 CEH36 scrape alone,
#   with 2024-25 (after each well's OWN October 2023 scrape) counted as "post". Now, for a well in
#   SCRAPE_WELLS_CENSORED: (1) the nearby-2015 test, pre-2015 vs 2015 up to its own scrape - the existing rows
#   and keys, censored; (2) the own-scrape test, 2015..own scrape vs after it - new rows, Control
#   "<ctrl> (own scrape)" and Parameter "<param_shift>_own_scrape". _post_year(): a scrape after the season's
#   last month counts from the next year (Oct 2023 -> 2024). CEH36 and every other well: unchanged.
#   The nearby 2015 scrape differs by well (distance to the GPS-traced outlines in data/geo, measured 2026-11-24):
#   CEH18 is 56 m from the CEH36 footprint; CEH21 is 130 m from Scrape A and 188 m from Scrape B (391 m from
#   CEH36's). All three were cut in the one April 2015 campaign (report8), so SCRAPING_DATE serves both wells.
#   Also writes 09c_09_summer_minima_baci_table.csv (report9 §4.5 Table B): the summer shifts, one row per well
#   and test, paired and climate side by side.
# 1.9.0  # Hollingham (2026) — 2026-10-10. Emit-first (spec NRG_spec_emit_first_report9_2026-10-09):
#   report9 quotes the p of the CEH36 paired summer-minimum BACI shift, which lived only inside a
#   Note; new row summer_min_baci_p_ceh36_paired (full-precision Welch p). Emit-only.
# 1.8.0  # Hollingham (2026) — 2026-10-01. Each later era's mean against the well's
#   first era, emitted as {param_era}_change_vs_first (m; positive = shallower), so a "raw
#   improvement" the text quotes is a committed value, not arithmetic on two rows (report9 SS4.5.4
#   CEH36 "198 mm"; reading pass 30 Sep needs_emit; Martin 2026-10-01). Emit-only.
# 1.7.0  # Hollingham (2026) — 2026-09-26. Era means written out (T-84):
#   09c_report_numbers.csv gains, per metric and per well in scraping_common.WELL_ERAS, the
#   mean of the annual values in each management era and its n of seasons
#   (Summer_min_era_mean / _era_n; Spring_mean_era_mean / _era_n). A season belongs to the
#   era in which its first month falls. report9 §4.5.4 quotes the summer rows (CEH36 and
#   CEH4). A new Era column carries the era; existing rows leave it blank. No value moves.
# 1.6.0  # Hollingham (2026) — 2026-08-29. CLEARFELL_DATE rename (T-17).
#   No value changes; verified by re-run against the 2026-08-29 pipeline outputs.
# v1.5.0  # Hollingham (2026) — 2026-08-13 (spring-mean MAM analysis alongside the summer minimum)
#
# 1.5.0 — Added the annual SPRING MEAN (Mar-May) as a second seasonal metric,
#         run through the identical BACI code path as the summer minimum.
#         The per-metric computation (extraction → per-well CSV → pre/post
#         Welch shifts → equilibration → figures) moved into _run_metric(),
#         driven by the _METRICS spec list; main() loads once and loops.
#         The summer path is unchanged and its outputs are byte-identical.
#         Spring metric and its 3-of-3 completeness rule come from
#         clearfell_common (which sources them from config.MSL_SPRING_MONTHS /
#         MSL_MIN_MONTHS_PER_SPRING) — no new local constants.
#         Spring figures omit the SD15b/SD16 bands: those are the SUMMER slack
#         viability limits and have no spring equivalent (Martin, 2026-08-13);
#         drawing them on spring levels would invite a misreading. The spring
#         threshold question is deferred to the open MSL5 exceedance item.
#         Report numbers for both metrics share 09c_report_numbers.csv,
#         distinguished by Parameter key; existing summer rows are unchanged.
#
# Nothing in this module should restate a pipeline result as a literal: model
# inputs come from utils/config.py, pipeline-derived quantities are read live
# from the committed CSVs (falling back to utils/pipeline_params.default_value()
# with a console warning on a first pass).

import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); del _sys, _os

from utils.console_utils import (
    banner, phase, step, info, saved, warn, error, note, done, result,
    hr, skipped,
)

from utils.paths import (
    make_all_dirs,
    OUT_09C_SUMMER_MINIMA, OUT_09C_SUMMER_SHIFTS, OUT_09C_REPORT_NUMBERS, OUT_09C_SUMMER_BACI_TABLE,
    OUT_09C_FIG_CLIMATE, OUT_09C_FIG_PAIRED,
    OUT_09C_SPRING_MEANS, OUT_09C_SPRING_SHIFTS,
    OUT_09C_FIG_SPRING_CLIMATE, OUT_09C_FIG_SPRING_PAIRED,
)
from utils.scraping_common import (
    SCRAPING_DATE, CLEARFELL_DATE, SCRAPING_DATE_2, CLIMATE_CONTROLS, SUMMER_MONTHS,
    TIER1_WELLS, TIER2_WELLS, PAIRED_CONTROLS_MAP, WELL_ERAS, SCRAPE_WELLS_CENSORED,
    MPL_DEFAULTS,
    load_scraping_data, format_p_value, significance_stars,
)
from utils.clearfell_common import (
    annual_summer_minimum, forest_control_centroid_summer_min,
    annual_spring_mean, forest_control_centroid_spring_mean,
    SPRING_MONTHS, SPRING_MIN_MEASURED,
)
from utils.config import (EQUIL_RESIDUAL_WINDOW_YEARS, EQUIL_MIN_FIT_POINTS,
                          SD15b, SD16)
from utils.render_utils import render_figure

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats as sp_stats


def equilibration_stats(gap_by_year, event_year, resid_window, min_pts):
    """Characterise a post-intervention summer-minimum relaxation transient.

    Parameters
    ----------
    gap_by_year : dict {year: gap_m}
        Annual summer-minimum gap (well - control centroid), in metres.
    event_year : int
        Intervention year; the peak is searched strictly after this year.
    resid_window : int
        Residual plateau = mean of the final ``resid_window`` summer years.
    min_pts : int
        Minimum annual points required to report an OLS slope.

    Returns
    -------
    dict or None
        peak / peak_year / residual / resid_start / resid_end / last, plus
        ``from_peak`` and ``from_event`` slope dicts (or None). Each slope dict:
        slope_m_per_yr, p, r2, n, start, end. ``from_peak`` is None when the
        peak is the final year (degenerate — no post-peak decay to fit).
    """
    yrs = sorted(y for y in gap_by_year
                 if gap_by_year[y] == gap_by_year[y])  # drop NaN
    if not yrs:
        return None
    g = {y: gap_by_year[y] for y in yrs}
    last = yrs[-1]
    post_years = [y for y in yrs if y > event_year]
    if not post_years:
        return None
    peak_year = max(post_years, key=lambda y: g[y])
    resid_years = [y for y in yrs if y >= last - resid_window + 1]
    residual = float(np.mean([g[y] for y in resid_years])) if resid_years else float("nan")

    def _slope(start):
        xs = [y for y in yrs if y >= start]
        if len(xs) < min_pts:
            return None
        ys = [g[y] for y in xs]
        r = sp_stats.linregress(xs, ys)
        return {"slope_m_per_yr": float(r.slope), "p": float(r.pvalue),
                "r2": float(r.rvalue ** 2), "n": len(xs),
                "start": int(start), "end": int(last)}

    return {
        "peak": float(g[peak_year]), "peak_year": int(peak_year),
        "residual": residual,
        "resid_start": int(last - resid_window + 1), "resid_end": int(last),
        "last": int(last),
        "from_peak": _slope(peak_year) if peak_year < last else None,
        "from_event": _slope(event_year + 1),
    }


# ============================================================================
# SEASONAL METRIC SPECS
# ============================================================================
# Both metrics reduce a well to one value per year, so they are
# interchangeable as the BACI response variable: same wells, same years,
# same N, no power cost.  The summer minimum is an extreme-order statistic
# (the lowest single Jun-Sep month) and carries the drought-stress
# interpretation; the spring mean averages three MAM months, is less noisy,
# and is the season the Curreli ecological thresholds are defined on.
# Neither replaces the other — both are reported.
_METRICS = [
    {
        "key": "summer_min",
        "name": "summer minimum",
        "title": "Summer Minimum",
        "season": "Jun–Sep",
        "months": SUMMER_MONTHS,
        "metric_fn": annual_summer_minimum,
        "centroid_fn": forest_control_centroid_summer_min,
        "min_measured": 2,
        "value_col": "Summer_min_m",
        "param_shift": "Summer_min_BACI_shift",
        "param_era": "Summer_min_era",
        # Summer equilibration keys are the committed ones — do NOT suffix,
        # the report cites them as they stand.
        "param_suffix": "",
        "out_data": OUT_09C_SUMMER_MINIMA,
        "out_shifts": OUT_09C_SUMMER_SHIFTS,
        "fig_climate": OUT_09C_FIG_CLIMATE,
        "fig_paired": OUT_09C_FIG_PAIRED,
        # SD15b/SD16 are the SUMMER slack viability limits.
        "show_thresholds": True,
    },
    {
        "key": "spring_mean",
        "name": "spring mean",
        "title": "Spring Mean",
        "season": "Mar–May",
        "months": SPRING_MONTHS,
        "metric_fn": annual_spring_mean,
        "centroid_fn": forest_control_centroid_spring_mean,
        "min_measured": SPRING_MIN_MEASURED,
        "value_col": "Spring_mean_m",
        "param_shift": "Spring_mean_BACI_shift",
        "param_era": "Spring_mean_era",
        "param_suffix": "_spring",
        "out_data": OUT_09C_SPRING_MEANS,
        "out_shifts": OUT_09C_SPRING_SHIFTS,
        "fig_climate": OUT_09C_FIG_SPRING_CLIMATE,
        "fig_paired": OUT_09C_FIG_SPRING_PAIRED,
        # No spring equivalent of SD15b/SD16 exists — see the v1.5.0 note.
        "show_thresholds": False,
    },
]


def _post_year(well, months):
    """First post-scrape season year for ``well`` (1.10.0). A well in SCRAPE_WELLS_CENSORED is split at its
    own scrape; every other well at the April 2015 CEH36 scrape, as before. A scrape dated after the season's
    last month falls outside that year's season, so its first post-scrape season is the following year."""
    d = SCRAPE_WELLS_CENSORED.get(well, SCRAPING_DATE)
    return d.year + (1 if d.month > max(months) else 0)


def _write_baci_table(shift_df):
    """report9 §4.5 Table B (1.10.0): one row per well and test, paired and climate side by side. The long
    09c_02 holds the same values; this only lays them out, so a table can be generated from a CSV."""
    rows = []
    for well in ["CEH36", "CEH18", "CEH21", "CEH4"]:
        for suffix, test in [("", "April 2015 scrape"), (" (own scrape)", "October 2023 scrape (own)")]:
            sub = shift_df[(shift_df["Well"] == well) & shift_df["Control"].isin(["Paired" + suffix, "Climate" + suffix])]
            if sub.empty:
                continue
            row = {"Well": well, "Test": test}
            for ctrl in ("Paired", "Climate"):
                r = sub[sub["Control"] == ctrl + suffix]
                row[f"{ctrl}_shift_mm"] = float(r["Shift_mm"].iloc[0]) if len(r) else None
                row[f"{ctrl}_p"] = float(r["p_value"].iloc[0]) if len(r) else None
                if len(r):
                    row["N_pre"], row["N_post"] = int(r["N_pre"].iloc[0]), int(r["N_post"].iloc[0])
            rows.append(row)
    pd.DataFrame(rows).to_csv(OUT_09C_SUMMER_BACI_TABLE, index=False)
    saved(f"{OUT_09C_SUMMER_BACI_TABLE.name} ({len(rows)} rows)")


def main():
    make_all_dirs()
    plt.rcParams.update(MPL_DEFAULTS)

    banner("09c", "SEASONAL BACI ANALYSIS (DUAL CONTROL) — "
                  "SUMMER MINIMA + SPRING MEANS", version=__version__)

    phase(1, "Loading data")
    wells, wells_provenance, climate = load_scraping_data()
    all_wells = sorted(set(TIER1_WELLS + TIER2_WELLS))
    # Year range — annual analyses use 2011+ rather than 2006+.
    # Rationale: 2011 is the first year every scraping-suite well
    # (impacts + paired controls + 5 regional climate controls) has
    # complete observed Jun–Sep coverage.  CEH36 starts 2011-01-01 so
    # its first full summer is 2011; CEH21/CEH22 first full summer is
    # 2010, but CEH36's binding constraint pulls the network start to
    # 2011 if every well is to contribute a balanced summer minimum.
    # This script does NOT use the CEH34 donor-regression hindcast —
    # different well network and different methodological asymmetry
    # (annual extremes don't tolerate hindcasts as well as monthly
    # analyses do; see 10d v1.2.0 changelog).
    first_year = max(2011, wells.index.min().year)
    last_year = min(2025, wells.index.max().year)

    report_rows = []
    for spec in _METRICS:
        report_rows += _run_metric(spec, wells, wells_provenance,
                                   all_wells, first_year, last_year)

    # 1.11.0: CEH36's summer-minimum shift against the summers after the shared 2012 step (sensitivity).
    from scipy import stats as _st
    from utils.config import SCRAPE_SUMMER_BASELINE_AFTER_STEP_FIRST_YEAR as _y0
    _t = pd.read_csv(OUT_09C_SUMMER_MINIMA)
    _t = _t[_t["Well"] == "CEH36"].set_index("Year")
    for _col, _lab in (("Gap_paired_m", "paired"), ("Gap_climate_m", "climate")):
        _pre, _post = _t.loc[_y0:2014, _col].dropna(), _t.loc[2015:last_year, _col].dropna()
        if len(_pre) >= 2 and len(_post) >= 2:
            _tt, _p = _st.ttest_ind(_post, _pre, equal_var=False)
            report_rows += [
                {"Parameter": f"CEH36_summer_min_{_lab}_shift_after_2012", "Well": "CEH36", "Era": "", "Value": float(_post.mean() - _pre.mean()),
                 "Unit": "m", "Note": f"{_lab} gap, 2015-{last_year} minus {_y0}-2014 (the summers after the 2012 step CEH36 and CEH4 share; sensitivity)"},
                {"Parameter": f"CEH36_summer_min_{_lab}_p_after_2012", "Well": "CEH36", "Era": "", "Value": float(_p),
                 "Unit": "p", "Note": f"Welch t, n pre {len(_pre)}, n post {len(_post)}"}]
            print(f"   CEH36 {_lab} shift after the 2012 step: {float(_post.mean() - _pre.mean()):+.3f} m (p {_p:.3f})")

    # ── Report numbers — one registry for both metrics ────────────────────
    phase(6, "Exporting report numbers")
    pd.DataFrame(report_rows).to_csv(OUT_09C_REPORT_NUMBERS, index=False)
    saved(f"{OUT_09C_REPORT_NUMBERS.name} ({len(report_rows)} rows)")
    print("\nDone.")


def _run_metric(spec, wells, wells_provenance, all_wells,
                first_year, last_year):
    """Run the full dual-control BACI analysis for ONE seasonal metric.

    Identical code path for the summer minimum and the spring mean — only
    the extraction function, completeness rule, column/parameter labels,
    output paths and threshold-band flag vary, all supplied by ``spec``
    (see ``_METRICS``).

    Returns
    -------
    list of dict : report-number rows for this metric.
    """
    hr()
    info(f"Metric: {spec['name']} ({spec['season']})")

    phase(2, f"Computing annual {spec['name']}s")
    # Per Defect E fix (scraping_common v1.3.0, 2026-05-19): pass
    # provenance to the extractor so that years with fewer than the
    # required number of measured in-season months for a given well are
    # excluded. For the summer minimum this drops the phantom 2019 values
    # for NW6 and NW7 (both in CLIMATE_CONTROLS) that arose from the old
    # limit=3 interpolation policy.
    well_mins = {}
    n_interpolated_per_well_year = {}
    for w in all_wells:
        if w in wells.columns:
            prov_w = (wells_provenance[w]
                      if w in wells_provenance.columns else None)
            well_mins[w] = spec["metric_fn"](
                wells[w], first_year, last_year,
                provenance=prov_w, min_measured=spec["min_measured"],
            )
            # Diagnostic count of interpolated in-season cells per year
            # (cells that, under limit=1, are still in the cleaned
            # series but are flagged interpolated). They count toward
            # the metric because limit=1 retains them, but reviewers
            # can see them via the n_interpolated column below.
            if prov_w is not None:
                for yr in range(first_year, last_year + 1):
                    mask = ((wells[w].index.year == yr)
                            & (wells[w].index.month.isin(spec["months"])))
                    n_interp = int((prov_w[mask] == 'interpolated').sum())
                    n_interpolated_per_well_year[(w, yr)] = n_interp

    climate_centroid_mins = spec["centroid_fn"](
        wells, CLIMATE_CONTROLS, first_year, last_year,
        wells_provenance=wells_provenance,
        min_measured=spec["min_measured"])
    paired_mins = {}
    for ctrl in sorted(set(PAIRED_CONTROLS_MAP.values())):
        if ctrl in wells.columns:
            prov_ctrl = (wells_provenance[ctrl]
                         if ctrl in wells_provenance.columns else None)
            paired_mins[ctrl] = spec["metric_fn"](
                wells[ctrl], first_year, last_year,
                provenance=prov_ctrl, min_measured=spec["min_measured"],
            )

    print(f"   {len(well_mins)} wells, {len(climate_centroid_mins)} centroid years")

    # ── 3. Export per-well seasonal values ─────────────────────────────────
    phase(3, f"Exporting per-well {spec['name']}s")
    data_rows = []
    for w in all_wells:
        if w not in well_mins:
            continue
        for yr, val in well_mins[w].items():
            row = {
                "Well": w.upper(),
                "Year": yr,
                spec["value_col"]: round(val, 4),
                "n_interpolated": n_interpolated_per_well_year.get((w, yr), 0),
            }
            if yr in climate_centroid_mins:
                row["Climate_ctrl_centroid_m"] = round(climate_centroid_mins[yr], 4)
                row["Gap_climate_m"] = round(val - climate_centroid_mins[yr], 4)
            ctrl = PAIRED_CONTROLS_MAP.get(w)
            if ctrl and ctrl in paired_mins and yr in paired_mins[ctrl]:
                row["Paired_ctrl_m"] = round(paired_mins[ctrl][yr], 4)
                row["Gap_paired_m"] = round(val - paired_mins[ctrl][yr], 4)
            data_rows.append(row)
    data_df = pd.DataFrame(data_rows)
    data_df.to_csv(spec["out_data"], index=False)
    saved(f"{spec['out_data'].name} ({len(data_df)} rows)")

    # ── 4. Compute pre/post shifts ────────────────────────────────────────
    phase(4, "Computing pre/post shifts")
    POST_YEAR = SCRAPING_DATE.year
    shift_rows = []
    report_rows = []

    for w in all_wells:
        if w not in well_mins:
            continue
        for ctrl_label, centroid_mins in [
            ("Climate", climate_centroid_mins),
            ("Paired", paired_mins.get(PAIRED_CONTROLS_MAP.get(w, ""), {})),
        ]:
            if not centroid_mins:
                continue
            own_year = _post_year(w, spec["months"])
            base_year = SCRAPING_DATE.year
            # (suffix, first post year, first excluded year, first included year) - 1.10.0
            tests = [("", base_year, own_year if own_year > base_year else None, None)]
            if own_year > base_year:          # a well with its own, later scrape: test that too
                tests.append((" (own scrape)", own_year, None, base_year))
            for suffix, post_year, stop_year, lo_year in tests:
                gaps_pre, gaps_post = [], []
                for yr, val in well_mins[w].items():
                    if yr not in centroid_mins:
                        continue
                    if (lo_year is not None and yr < lo_year) or (stop_year is not None and yr >= stop_year):
                        continue
                    gap = val - centroid_mins[yr]
                    (gaps_pre if yr < post_year else gaps_post).append(gap)
                if len(gaps_pre) < 2 or len(gaps_post) < 2:
                    continue
                pre_mean = np.mean(gaps_pre)
                post_mean = np.mean(gaps_post)
                shift = post_mean - pre_mean
                t_stat, p_val = sp_stats.ttest_ind(gaps_post, gaps_pre, equal_var=False)
                shift_rows.append({
                    "Well": w.upper(), "Control": ctrl_label + suffix,
                    "N_pre": len(gaps_pre), "N_post": len(gaps_post),
                    "Pre_mean_gap_m": round(pre_mean, 4),
                    "Post_mean_gap_m": round(post_mean, 4),
                    "Post_from_year": post_year,
                    "Shift_m": round(shift, 4), "Shift_mm": round(shift * 1000, 1),
                    "t_stat": round(t_stat, 3), "p_value": p_val,
                    "Sig": significance_stars(p_val),
                })
                note = f"n_pre={len(gaps_pre)}, n_post={len(gaps_post)}, p={format_p_value(p_val)}, split at {post_year}"
                if lo_year is not None:
                    note += f", years from {lo_year}"
                if stop_year is not None:
                    note += f", censored from {stop_year} (own scrape)"
                report_rows.append({
                    "Parameter": spec["param_shift"] + ("_own_scrape" if suffix else ""), "Well": w.upper(),
                    "Control": ctrl_label, "Value": round(shift, 4), "Unit": "m",
                    "Note": note,
                })
                # Emit-first (report9): the p of the CEH36 paired summer-minimum shift as its own value.
                if spec["key"] == "summer_min" and w == "ceh36" and ctrl_label == "Paired" and not suffix:
                    report_rows.append({
                        "Parameter": "summer_min_baci_p_ceh36_paired", "Well": w.upper(),
                        "Control": ctrl_label, "Value": float(p_val), "Unit": "-",
                        "Note": ("two-sided Welch t-test p of the CEH36 summer-minimum BACI shift "
                                 "against its paired control (post- vs pre-scrape annual gaps), "
                                 f"n_pre={len(gaps_pre)}, n_post={len(gaps_post)}"),
                    })

    shift_df = pd.DataFrame(shift_rows)
    shift_df.to_csv(spec["out_shifts"], index=False)
    saved(f"{spec['out_shifts'].name} ({len(shift_df)} rows)")
    if spec["key"] == "summer_min":
        _write_baci_table(shift_df)

    print(f"\n   {spec['name'].capitalize()} shifts (mm):")
    for ctrl_label in ["Climate", "Paired", "Climate (own scrape)", "Paired (own scrape)"]:
        ctrl_shifts = shift_df[shift_df["Control"] == ctrl_label]
        if ctrl_shifts.empty:
            continue
        print(f"\n   {ctrl_label} control:")
        for _, row in ctrl_shifts.iterrows():
            sig = " *" if row["p_value"] < 0.05 else ""
            print(f"     {row['Well']:<8}  shift = {row['Shift_mm']:+6.0f} mm  "
                  f"p = {format_p_value(row['p_value'])}{sig}")

    # ── 4b. Scrape equilibration (decay) characterisation at CEH36 ────────
    # Characterise the summer-minimum-gap relaxation transient: peak, residual
    # plateau, and post-peak / from-scrape OLS decay slopes. Emitted for the
    # climate-corrected gap (headline) and the CEH36-CEH4 paired gap
    # (robustness). Reported soft; windows derive from SCRAPING_DATE, the
    # observed peak, and last_year (no hardcoded years).
    info(f"Characterising scrape equilibration (decay) at CEH36 "
         f"[{spec['name']}]")
    if "ceh36" in well_mins:
        c36 = well_mins["ceh36"]
        equil_specs = [("Climate", climate_centroid_mins)]
        ceh36_paired = PAIRED_CONTROLS_MAP.get("ceh36")
        if ceh36_paired and ceh36_paired in paired_mins:
            equil_specs.append(("Paired", paired_mins[ceh36_paired]))
        for ctrl_label, centroid in equil_specs:
            gap = {yr: c36[yr] - centroid[yr]
                   for yr in c36 if yr in centroid}
            eq = equilibration_stats(gap, SCRAPING_DATE.year,
                                     EQUIL_RESIDUAL_WINDOW_YEARS,
                                     EQUIL_MIN_FIT_POINTS)
            if eq is None:
                warn(f"CEH36 {ctrl_label}: insufficient data for equilibration")
                continue
            no_turnover = eq["peak_year"] >= eq["last"]
            report_rows.append({
                "Parameter": "Scrape_equilibration_peak" + spec["param_suffix"],
                "Well": "CEH36",
                "Control": ctrl_label, "Value": round(eq["peak"], 4), "Unit": "m",
                "Note": (f"year={eq['peak_year']}"
                         + (" (series maximum is the final year \u2014 no turnover)"
                            if no_turnover else "")),
            })
            report_rows.append({
                "Parameter": "Scrape_equilibration_residual" + spec["param_suffix"],
                "Well": "CEH36",
                "Control": ctrl_label, "Value": round(eq["residual"], 4), "Unit": "m",
                "Note": (f"mean {eq['resid_start']}-{eq['resid_end']} "
                         f"(final {EQUIL_RESIDUAL_WINDOW_YEARS} yr)"),
            })
            if eq["from_peak"]:
                fp = eq["from_peak"]
                report_rows.append({
                    "Parameter": ("Scrape_equilibration_slope_from_peak"
                                  + spec["param_suffix"]),
                    "Well": "CEH36", "Control": ctrl_label,
                    "Value": round(fp["slope_m_per_yr"], 5), "Unit": "m/yr",
                    "Note": (f"OLS {fp['start']}-{fp['end']}, "
                             f"p={format_p_value(fp['p'])}, "
                             f"R2={fp['r2']:.2f}, n={fp['n']} (plain OLS, no AR1)"),
                })
            else:
                report_rows.append({
                    "Parameter": ("Scrape_equilibration_slope_from_peak"
                                  + spec["param_suffix"]),
                    "Well": "CEH36", "Control": ctrl_label,
                    "Value": "", "Unit": "m/yr",
                    "Note": "degenerate \u2014 peak at final year (no post-peak decay)",
                })
            if eq["from_event"]:
                fe = eq["from_event"]
                report_rows.append({
                    "Parameter": ("Scrape_equilibration_slope_from_scrape"
                                  + spec["param_suffix"]),
                    "Well": "CEH36", "Control": ctrl_label,
                    "Value": round(fe["slope_m_per_yr"], 5), "Unit": "m/yr",
                    "Note": (f"OLS {fe['start']}-{fe['end']}, "
                             f"p={format_p_value(fe['p'])}, "
                             f"R2={fe['r2']:.2f}, n={fe['n']} (plain OLS, no AR1)"),
                })
            fp_txt = (f"{eq['from_peak']['slope_m_per_yr']*1000:+.1f} mm/yr"
                      if eq["from_peak"] else "n/a (peak at final yr)")
            fe_txt = (f"{eq['from_event']['slope_m_per_yr']*1000:+.1f} mm/yr"
                      if eq["from_event"] else "n/a")
            print(f"     [{ctrl_label}] peak {eq['peak']*1000:+.0f} mm @ "
                  f"{eq['peak_year']}  residual {eq['residual']*1000:+.0f} mm  "
                  f"slope(peak\u2192) {fp_txt}  slope(scrape\u2192) {fe_txt}")
    else:
        warn("CEH36 not in well_mins \u2014 skipping equilibration characterisation")

    # ── 5. Figures ────────────────────────────────────────────────────────
    phase(5, "Generating figures")
    _plot_climate_control(well_mins, climate_centroid_mins, POST_YEAR, spec)
    _plot_paired(well_mins, paired_mins, POST_YEAR, spec)

    # ── Era means (report9 §4.5.4) ────────────────────────────────────
    # A season belongs to the era in which its first month falls; era bounds
    # are scraping_common.WELL_ERAS (start inclusive, end exclusive).
    first_month = min(spec["months"])
    for w in all_wells:
        if w not in well_mins or w not in WELL_ERAS:
            continue
        vals = pd.Series(well_mins[w], dtype=float).dropna()
        first = None   # (era name, mean) of the well's first era with data (1.8.0)
        for era_name, (start, end) in WELL_ERAS[w].items():
            yrs = [yr for yr in vals.index
                   if (start is None or pd.Timestamp(int(yr), first_month, 1) >= start)
                   and (end is None or pd.Timestamp(int(yr), first_month, 1) < end)]
            if not yrs:
                continue
            span = f"{min(yrs)}-{max(yrs)}"
            report_rows.append({
                "Parameter": f"{spec['param_era']}_mean", "Well": w.upper(),
                "Era": era_name, "Value": float(vals.loc[yrs].mean()), "Unit": "m",
                "Note": f"mean of the annual {spec['name']} values ({spec['season']}), {span}",
            })
            report_rows.append({
                "Parameter": f"{spec['param_era']}_n", "Well": w.upper(),
                "Era": era_name, "Value": len(yrs), "Unit": "count",
                "Note": f"{spec['season']} seasons in the era, {span}",
            })
            mean_ = float(vals.loc[yrs].mean())
            if first is None:
                first = (era_name, mean_)
            else:
                report_rows.append({
                    "Parameter": f"{spec['param_era']}_change_vs_first", "Well": w.upper(),
                    "Era": era_name, "Value": mean_ - first[1], "Unit": "m",
                    "Note": f"era mean ({span}) minus the {first[0]} era mean; positive = shallower",
                })

    return report_rows


# ============================================================================
# FIGURES
# ============================================================================

def _plot_climate_control(well_mins, climate_centroid_mins, post_year, spec):
    years = sorted(climate_centroid_mins.keys())
    ctrl_vals = [climate_centroid_mins[yr] for yr in years]
    show_wells = ["ceh36", "ceh4", "ceh18", "ceh21", "ceh22"]
    wc = {"ceh36": "#d62728", "ceh4": "#ff7f0e", "ceh18": "#2ca02c",
          "ceh21": "#1f77b4", "ceh22": "#9467bd"}

    fig, axes = plt.subplots(3, 1, figsize=(14, 14), dpi=300, sharex=True)

    ax = axes[0]
    ax.plot(years, ctrl_vals, "k--", lw=2, alpha=0.6, label="Climate ctrl centroid", zorder=3)
    for w in show_wells:
        if w not in well_mins:
            continue
        wy = sorted(well_mins[w].keys())
        ax.plot(wy, [well_mins[w][yr] for yr in wy], "o-", color=wc.get(w, "#999"),
                lw=1.5, ms=5, alpha=0.8, label=w.upper())
    ax.axvline(post_year - 0.5, color="#DAA520", ls="--", lw=2, alpha=0.7, label="Scraping (Apr 2015)")
    ax.axvline(CLEARFELL_DATE.year + 0.5, color="#1b5e20", ls="-.", lw=2, alpha=0.8, label="Clearfell (Dec 2017)")
    ax.axvline(SCRAPING_DATE_2.year + 0.5, color="#e7298a", ls="-.", lw=2, alpha=0.8, label="Re-scrape (Oct 2023)")
    ax.axhline(-0.61, color="green", ls=":", alpha=0.4, label="Wet slack threshold")
    ax.axhline(-0.98, color="brown", ls=":", alpha=0.4, label="Dry slack threshold")
    ax.set_ylabel(f"{spec['name'].capitalize()} depth (m)")
    ax.set_title(f"(a) Raw annual {spec['name']} ({spec['season']})",
                 loc="left", fontweight="bold")
    ax.legend(fontsize=8, ncol=3, loc="lower left",
              bbox_to_anchor=(CLEARFELL_DATE.year + 0.5, 0.0),
              bbox_transform=ax.get_xaxis_transform(), framealpha=0.9)
    ax.grid(axis="y", alpha=0.25)
    ax.invert_yaxis()

    ax = axes[1]
    for w in ["ceh36", "ceh18", "ceh21"]:
        if w not in well_mins:
            continue
        common = sorted(set(well_mins[w].keys()) & set(climate_centroid_mins.keys()))
        gaps = [well_mins[w][yr] - climate_centroid_mins[yr] for yr in common]
        ax.plot(common, gaps, "o-", color=wc.get(w, "#999"), lw=1.5, ms=5, alpha=0.8, label=w.upper())
        pre = [g for yr, g in zip(common, gaps) if yr < post_year]
        post = [g for yr, g in zip(common, gaps) if yr >= post_year]
        if pre:
            ax.axhline(np.mean(pre), color=wc.get(w, "#999"), ls=":", lw=1, alpha=0.5)
        if post:
            ax.axhline(np.mean(post), color=wc.get(w, "#999"), ls="--", lw=1, alpha=0.5)
    ax.axvline(post_year - 0.5, color="#DAA520", ls="--", lw=2, alpha=0.7)
    ax.axvline(CLEARFELL_DATE.year + 0.5, color="#1b5e20", ls="-.", lw=2, alpha=0.8)
    ax.axvline(SCRAPING_DATE_2.year + 0.5, color="#e7298a", ls="-.", lw=2, alpha=0.8)
    ax.axhline(0, color="black", lw=0.6, alpha=0.5)
    ax.set_ylabel("Gap: well \u2212 climate ctrl (m)")
    ax.set_title("(b) Impact well gaps vs climate control centroid", loc="left", fontweight="bold")
    ax.legend(fontsize=9)
    ax.grid(axis="y", alpha=0.25)

    ax = axes[2]
    for w in ["ceh4", "ceh22"]:
        if w not in well_mins:
            continue
        common = sorted(set(well_mins[w].keys()) & set(climate_centroid_mins.keys()))
        gaps = [well_mins[w][yr] - climate_centroid_mins[yr] for yr in common]
        ax.plot(common, gaps, "o-", color=wc.get(w, "#999"), lw=1.5, ms=5, alpha=0.8, label=w.upper())
    ax.axvline(post_year - 0.5, color="#DAA520", ls="--", lw=2, alpha=0.7)
    ax.axvline(CLEARFELL_DATE.year + 0.5, color="#1b5e20", ls="-.", lw=2, alpha=0.8)
    ax.axvline(SCRAPING_DATE_2.year + 0.5, color="#e7298a", ls="-.", lw=2, alpha=0.8)
    ax.axhline(0, color="black", lw=0.6, alpha=0.5)
    ax.set_xlabel("Year")
    ax.set_ylabel("Gap: well \u2212 climate ctrl (m)")
    ax.set_title("(c) Control well gaps vs climate control centroid", loc="left", fontweight="bold")
    ax.legend(fontsize=9)
    ax.grid(axis="y", alpha=0.25)

    fig.suptitle(f"{spec['title']} Analysis \u2014 Scraping Intervention\n"
                 "Annual Jun\u2013Sep minimum depth vs climate control centroid",
                 fontsize=13, fontweight="bold", y=0.995)
    plt.tight_layout()
    render_figure(plt.gcf(), spec["fig_climate"])
    plt.close()
    saved(f"{spec['fig_climate'].name}")


def _plot_paired(well_mins, paired_mins, post_year, spec):
    if "ceh36" not in well_mins or "ceh4" not in paired_mins:
        warn("CEH36 or CEH4 missing — skipping paired figure")
        return
    ceh4_mins = paired_mins["ceh4"]
    common = sorted(set(well_mins["ceh36"].keys()) & set(ceh4_mins.keys()))
    if len(common) < 5:
        warn("Insufficient overlap for paired figure")
        return
    gap = [well_mins["ceh36"][yr] - ceh4_mins[yr] for yr in common]
    pre_gap = [g for yr, g in zip(common, gap) if yr < post_year]
    post_gap = [g for yr, g in zip(common, gap) if yr >= post_year]

    fig, axes = plt.subplots(2, 1, figsize=(14, 10), dpi=300, sharex=True)
    ax = axes[0]
    ax.plot(common, [well_mins["ceh36"][yr] for yr in common], "o-", color="#d62728", lw=2, ms=7, label="CEH36 (scraped)")
    ax.plot(common, [ceh4_mins[yr] for yr in common], "s-", color="#ff7f0e", lw=2, ms=7, label="CEH4 (paired control)")
    ax.axvline(post_year - 0.5, color="#DAA520", ls="--", lw=2.5, alpha=0.7, label="Scraping (Apr 2015)")
    ax.axvline(CLEARFELL_DATE.year + 0.5, color="#1b5e20", ls="-.", lw=2.5, alpha=0.8, label="Clearfell (Dec 2017)")
    ax.axvline(SCRAPING_DATE_2.year + 0.5, color="#e7298a", ls="-.", lw=2.5, alpha=0.8, label="Re-scrape (Oct 2023)")
    # SD15b/SD16 are the SUMMER slack viability limits; there is no spring
    # equivalent constant, so the spring figure carries no threshold bands
    # rather than reusing summer limits on a spring metric.
    if spec["show_thresholds"]:
        ax.axhline(-SD15b, color="green", ls=":", lw=1.5, alpha=0.4,
                   label=f"Wet slack threshold (\u2212{SD15b:.2f} m)")
        ax.axhline(-SD16, color="brown", ls=":", lw=1.5, alpha=0.4,
                   label=f"Dry slack threshold (\u2212{SD16:.2f} m)")
    ax.set_ylabel(f"{spec['name'].capitalize()} depth (m)")
    ax.set_title(f"(a) Annual {spec['name']}: CEH36 vs CEH4",
                 loc="left", fontweight="bold")
    ax.legend(fontsize=9, ncol=2)
    ax.grid(axis="y", alpha=0.25)
    ax.invert_yaxis()

    ax = axes[1]
    ax.bar(common, gap, color=["#56B4E9" if yr < post_year else "#CC79A7" for yr in common],
           edgecolor="black", lw=0.5, alpha=0.8)
    if pre_gap:
        ax.axhline(np.mean(pre_gap), color="#56B4E9", ls="--", lw=2,
                    label=f"Pre-scraping mean: {np.mean(pre_gap)*1000:+.0f} mm")
    if post_gap:
        ax.axhline(np.mean(post_gap), color="#CC79A7", ls="--", lw=2,
                    label=f"Post-scraping mean: {np.mean(post_gap)*1000:+.0f} mm")
    ax.axvline(post_year - 0.5, color="#DAA520", ls="--", lw=2.5, alpha=0.7)
    ax.axvline(CLEARFELL_DATE.year + 0.5, color="#1b5e20", ls="-.", lw=2.5, alpha=0.8)
    ax.axvline(SCRAPING_DATE_2.year + 0.5, color="#e7298a", ls="-.", lw=2.5, alpha=0.8)
    ax.axhline(0, color="black", lw=0.6, alpha=0.5)
    if len(pre_gap) >= 2 and len(post_gap) >= 2:
        _, p = sp_stats.ttest_ind(post_gap, pre_gap, equal_var=False)
        shift = np.mean(post_gap) - np.mean(pre_gap)
        ax.text(0.98, 0.95, f"BACI shift: {shift*1000:+.0f} mm\np = {format_p_value(p)}",
                transform=ax.transAxes, fontsize=11, fontweight="bold", ha="right", va="top",
                bbox=dict(boxstyle="round,pad=0.4", facecolor="lightyellow", edgecolor="#DAA520", alpha=0.9))
    ax.set_xlabel("Year")
    ax.set_ylabel("Gap: CEH36 \u2212 CEH4 (m)")
    ax.set_title(f"(b) Paired BACI gap ({spec['name']})",
                 loc="left", fontweight="bold")
    ax.legend(fontsize=9)
    ax.grid(axis="y", alpha=0.25)

    fig.suptitle(f"{spec['title']} Paired BACI \u2014 CEH36 (scraped) vs CEH4 (control)\n"
                 "Newborough Warren, annual Jun\u2013Sep minimum depth",
                 fontsize=13, fontweight="bold", y=0.995)
    plt.tight_layout()
    render_figure(plt.gcf(), spec["fig_paired"])
    plt.close()
    saved(f"{spec['fig_paired'].name}")


if __name__ == "__main__":
    main()
