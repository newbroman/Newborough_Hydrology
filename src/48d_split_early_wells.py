"""
48d_split_early_wells.py - Do the January 2018 split medians hold at the wells read from January 2010, without the
reference wells that started later?

A pipeline step of its own (CLAUDE.md section 1: a new number gets its own pipeline step). Martin, NRG coordinator
chat, 2026-12-28: "Do you think a reviewer is going to ask why we just didn't simply start the monitoring period or the
record from the start of when we had all the wells? ... Or why we don't omit the later starting wells for the
analysis?"; then "Build the register and check the January 2018 split medians at the 30 wells with records from
January 2010 against all 66." Registered in the question register as SQ-11 (changelog 2026-12-28m). It runs after
Script 48, whose per-well split results it reads, at the end of Phase 19 (tier X, opt-in).

QUESTION
  The 66 reference wells entered the record between March 2005 and July 2014, so before the January 2018 split their
  records are of uneven length. Computed only at the wells first read on or before January 2010 (the whole 96 months
  before the split), do the split-sample medians and the ordering of the models stay as they are at all 66?

METHOD (the rule fixed before the first run: config.SPLITEARLY_*, question register SQ-11)
  Nothing is refitted. Each well's split NSE is Script 48's (48_04_model_a_b_diagnostics.csv, nse_fwd_* / nse_rev_*;
  T the TLM, A the fixed floor at 3.7 m, M the fixed floor at mean high water, B the fitted floor), so a well scores
  the same in both sets and the test isolates which wells are counted.
  - Subset: the reference wells whose first reading in the whole record (48_11_well_records.csv first_month_read,
    the rule behind Script 48's refnet_n_wells_first_by_fit_start) is on or before config.RECORD_FIT_START. Its count
    must equal refnet_n_wells_first_by_fit_start; the step stops if not. The all-66 medians must equal Script 48's
    modelab_nse_*_median_all; the step stops if not.
  - MATERIAL: a drainage model's (A, M, B) subset median differs from its all-66 median by more than
    config.SPLITEARLY_TOL, in either direction.
  - ORDER: the order of the four models' medians in each direction is the same in the subset as at all 66.
  - TLM: its subset median is negative in both directions (the paper's claim is that it fails out of sample); its
    difference is reported, not held to the tolerance.
  - Outcome: every check holds -> "the split result does not depend on the later wells"; otherwise "the split result
    depends on the later wells", naming each failure.
  Reported beside it, not deciding: the runs from 1930 at equilibrium (nse1930_*), the share of wells at which the
  fitted floor beats the fixed floor at 3.7 m, the later wells' own medians, the subset's months read before the
  split and its well groups.

OUTPUTS (outputs/48d_split_early_wells/)
  48d_01_split_subset_medians.csv  model x direction x start x well set: n, median NSE, difference from all wells
  48d_02_subset_wells.csv          each reference well: group, first month read, months before the split, in subset
  48d_report_numbers.csv           the splitearly_* keys
"""
from __future__ import annotations

__version__ = "1.0.0"  # Hollingham (2026) - 2026-12-28 (changelog 2026-12-28m; SQ-11; Martin 2026-12-28: "Build the register and check the January 2018 split medians at the 30 wells with records from January 2010 against all 66"). First issue.

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
if str(REPO / "src") not in sys.path:
    sys.path.insert(0, str(REPO / "src"))

import numpy as np                                            # noqa: E402
import pandas as pd                                           # noqa: E402

from utils import config                                      # noqa: E402
from utils.paths import (                                     # noqa: E402
    DIR_48D, OUT_48D_MEDIANS, OUT_48D_WELLS, OUT_48D_REPORT_NUMBERS,
    OUT_48_MODEL_AB, OUT_48_RECORDS, OUT_48_REPORT_NUMBERS,
)
from utils.report_numbers_utils import ReportNumbers          # noqa: E402
from utils.console_utils import banner, phase, done, info, saved, result  # noqa: E402

TOL = float(config.SPLITEARLY_TOL)
MODELS = ("B", "A", "M", "T")                     # fitted floor, fixed floor 3.7 m, fixed floor at MHW, TLM
DRAINAGE = ("B", "A", "M")
MODEL_LABEL = {"B": "fitted floor", "A": "fixed floor at 3.7 m", "M": "fixed floor at mean high water", "T": "TLM"}
DIRS = ("fwd", "rev")
DIR_LABEL = {"fwd": "fitted before the split, run after", "rev": "fitted after the split, run back"}
SETS = ("all", "early", "late")
SET_LABEL = {"all": "all reference wells", "early": "first read on or before RECORD_FIT_START",
             "late": "first read after RECORD_FIT_START"}


def _rn(path) -> pd.Series:
    return pd.read_csv(path).set_index("Parameter")["Value"]


def main() -> int:
    banner("48d", "The January 2018 split at the wells read from January 2010 (SQ-11)", __version__)
    DIR_48D.mkdir(parents=True, exist_ok=True)

    phase(1, "Inputs: Script 48's per-well split results and well records")
    ab = pd.read_csv(OUT_48_MODEL_AB)
    rec = pd.read_csv(OUT_48_RECORDS)
    rn48 = _rn(OUT_48_REPORT_NUMBERS)
    if set(ab["well"]) != set(rec["well"]):
        raise RuntimeError("48_04 and 48_11 name different wells")
    a = pd.Timestamp(config.RECORD_FIT_START)
    s_ = pd.Timestamp(config.MODEL_AB_SPLIT_DATE)
    rec["first"] = pd.to_datetime(rec["first_month_read"], format="%Y-%m")
    rec["early"] = rec["first"] <= a
    n_early = int(rec["early"].sum())
    n_ref = int(len(rec))
    want = int(float(rn48["refnet_n_wells_first_by_fit_start"]))
    if n_early != want:
        raise RuntimeError(f"subset of {n_early} wells, but Script 48's refnet_n_wells_first_by_fit_start is {want}")
    n_in_month = int((rec["first"] == a).sum())
    info(f"{n_early} of {n_ref} reference wells first read on or before {a:%Y-%m} "
         f"({n_in_month} in {a:%Y-%m} itself, so inclusive and exclusive agree: {n_in_month == 0})")
    df = ab.merge(rec[["well", "group", "first_month_read", "months_read_before_split", "early"]], on="well")
    sets = {"all": df, "early": df[df["early"]], "late": df[~df["early"]]}

    phase(2, "Medians by model, direction, start and well set")
    rows = []
    med = {}
    for start, pre in (("first_reading", "nse"), ("1930", "nse1930")):
        for d in DIRS:
            for m in MODELS:
                col = f"{pre}_{d}_{m}"
                if col not in df:
                    continue
                for sname, sub in sets.items():
                    v = pd.to_numeric(sub[col], errors="coerce").dropna()
                    mv = float(v.median()) if len(v) else np.nan
                    med[(start, d, m, sname)] = mv
                    rows.append(dict(start=start, direction=d, model=m, model_label=MODEL_LABEL[m], well_set=sname,
                                     n_wells=int(len(v)), median_nse=mv, n_negative=int((v < 0).sum())))
    out = pd.DataFrame(rows)
    allv = out[out["well_set"] == "all"].set_index(["start", "direction", "model"])["median_nse"]
    out["diff_from_all"] = [r.median_nse - allv[(r.start, r.direction, r.model)] for r in out.itertuples()]
    out["material"] = [("" if (r.start != "first_reading" or r.model not in DRAINAGE or r.well_set == "all")
                        else ("yes" if abs(r.diff_from_all) > TOL else "no")) for r in out.itertuples()]
    # the all-66 medians are the published ones
    for d in DIRS:
        for m in MODELS:
            k = f"modelab_nse_{d}_{m}_median_all"
            if k in rn48.index and not np.isclose(float(rn48[k]), med[("first_reading", d, m, "all")], atol=1e-9):
                raise RuntimeError(f"all-wells median {med[('first_reading', d, m, 'all')]} != Script 48's {k}")
    out.to_csv(OUT_48D_MEDIANS, index=False, float_format="%.6g"); saved(f"{OUT_48D_MEDIANS.name} ({len(out)} rows)")
    wells = rec[["well", "group", "first_month_read", "months_read_before_split", "early"]].rename(
        columns={"early": "in_subset"}).sort_values(["in_subset", "first_month_read", "well"], ascending=[False, True, True])
    wells.to_csv(OUT_48D_WELLS, index=False); saved(f"{OUT_48D_WELLS.name} ({len(wells)} rows)")

    phase(3, "The rule and the report numbers")
    fails = []
    order = {}
    for d in DIRS:
        for sname in ("all", "early"):
            order[(d, sname)] = sorted(MODELS, key=lambda m: -med[("first_reading", d, m, sname)])
        if order[(d, "early")] != order[(d, "all")]:
            fails.append(f"the order of the models {d} ({'>'.join(order[(d, 'early')])} against "
                         f"{'>'.join(order[(d, 'all')])})")
        for m in DRAINAGE:
            dv = med[("first_reading", d, m, "early")] - med[("first_reading", d, m, "all")]
            if abs(dv) > TOL:
                fails.append(f"the {MODEL_LABEL[m]} median {d} ({dv:+.3f})")
        if not med[("first_reading", d, "T", "early")] < 0:
            fails.append(f"the TLM median {d} is not negative")
    verdict = ("the split result does not depend on the later wells" if not fails
               else "the split result depends on the later wells")

    rr = ReportNumbers()
    rr.add("splitearly_n_ref_wells", n_ref, unit="wells", note="reference wells (Script 48, 48_11)")
    rr.add("splitearly_n_wells", n_early, unit="wells",
           note="reference wells first read on or before RECORD_FIT_START (48_11 first_month_read); equals Script 48's refnet_n_wells_first_by_fit_start")
    rr.add("splitearly_n_wells_late", n_ref - n_early, unit="wells", note="reference wells first read after RECORD_FIT_START")
    rr.add("splitearly_n_wells_first_in_fit_start_month", n_in_month, unit="wells",
           note="wells first read in RECORD_FIT_START's month itself (0: 'by' inclusive and exclusive give the same set)")
    rr.add("splitearly_fit_start", str(a.date()), unit="date", note="config.RECORD_FIT_START")
    rr.add("splitearly_split_date", str(s_.date()), unit="date", note="config.MODEL_AB_SPLIT_DATE")
    rr.add("splitearly_tol", TOL, unit="NSE", note="config.SPLITEARLY_TOL, the materiality tolerance fixed before the run")
    latest = rec["first"].max()
    rr.add("splitearly_presplit_months_if_start_latest", len(pd.date_range(latest, s_, freq="MS", inclusive="left")),
           unit="months", note=f"months before the split if every record started at the latest first reading ({latest:%Y-%m})")
    e = rec[rec["early"]]
    rr.add("splitearly_presplit_months_median", float(e["months_read_before_split"].median()), unit="months",
           note="median months read before the split, subset")
    rr.add("splitearly_presplit_months_min", int(e["months_read_before_split"].min()), unit="months",
           note="fewest months read before the split, subset")
    for g, n in rec.groupby("group")["early"].agg(["sum", "size"]).iterrows():
        rr.add(f"splitearly_n_wells_{g}", int(n["sum"]), unit="wells", note=f"subset wells in group {g} (of {int(n['size'])})")
    for r in out.itertuples():
        pre = "nse" if r.start == "first_reading" else "nse1930"
        rr.add(f"splitearly_{pre}_{r.direction}_{r.model}_median_{r.well_set}", r.median_nse, unit="NSE",
               note=f"median split NSE, {MODEL_LABEL[r.model]}, {DIR_LABEL[r.direction]}, run from "
                    f"{'the first reading' if r.start == 'first_reading' else '1930 at equilibrium'}; "
                    f"{SET_LABEL[r.well_set]}, n = {r.n_wells}")
        if r.well_set != "all":
            rr.add(f"splitearly_{pre}_{r.direction}_{r.model}_diff_{r.well_set}", r.diff_from_all, unit="NSE",
                   note=f"that median less the all-wells median ({SET_LABEL[r.well_set]})")
        if r.model == "T" and r.start == "first_reading":
            rr.add(f"splitearly_nse_{r.direction}_T_n_negative_{r.well_set}", r.n_negative, unit="wells",
                   note=f"wells with negative TLM split NSE, {r.direction}, {SET_LABEL[r.well_set]} (of {r.n_wells})")
    for d in DIRS:
        for sname, sub in sets.items():
            bb = pd.to_numeric(sub[f"nse_{d}_B"], errors="coerce")
            aa = pd.to_numeric(sub[f"nse_{d}_A"], errors="coerce")
            ok = bb.notna() & aa.notna()
            rr.add(f"splitearly_share_B_better_A_{d}_{sname}", float((bb[ok] > aa[ok]).mean()), unit="fraction",
                   note=f"share of wells where the fitted floor's split NSE beats the fixed floor's at 3.7 m, {d}, {SET_LABEL[sname]}")
        for sname in ("all", "early"):
            rr.add(f"splitearly_order_{d}_{sname}", ">".join(order[(d, sname)]), unit="text",
                   note=f"models by median split NSE, {d}, {SET_LABEL[sname]} (B fitted floor, A fixed 3.7 m, M fixed MHW, T TLM)")
        rr.add(f"splitearly_order_same_{d}", "yes" if order[(d, "early")] == order[(d, "all")] else "no", unit="text",
               note=f"the order of the four models' medians, {d}, the same in the subset as at all wells")
    dmax = max(abs(med[("first_reading", d, m, "early")] - med[("first_reading", d, m, "all")])
               for d in DIRS for m in DRAINAGE)
    rr.add("splitearly_drainage_max_abs_diff", dmax, unit="NSE",
           note="largest |subset - all| median split NSE over the two fixed floors and the fitted floor, both directions")
    rr.add("splitearly_n_material", int((out["material"] == "yes").sum()), unit="count",
           note=f"drainage-model medians (of {len(DRAINAGE) * len(DIRS)}) whose subset value differs by more than SPLITEARLY_TOL")
    rr.add("splitearly_failures", "; ".join(fails) if fails else "none", unit="text", note="checks that failed under the rule")
    rr.add("splitearly_verdict", verdict, unit="text", note="the SQ-11 rule, fixed before the run (config.SPLITEARLY_TOL)")
    rr.save(OUT_48D_REPORT_NUMBERS); saved(f"{OUT_48D_REPORT_NUMBERS.name} ({len(rr.rows)} rows)")

    for d in DIRS:
        result(f"split {d}", ", ".join(
            f"{m}: {med[('first_reading', d, m, 'early')]:.3f} (subset) / {med[('first_reading', d, m, 'all')]:.3f} (all)"
            for m in MODELS))
    result("verdict", verdict + ("" if not fails else ": " + "; ".join(fails)))
    done("48d")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
