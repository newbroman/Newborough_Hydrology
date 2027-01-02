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
  48d_03_split_open_medians.csv    (1.1.0) the same at open ground only: model x direction x start x open well set

OPEN GROUND (1.1.0; question register SQ-11, addition of 2026-12-29)
  Martin, NRG coordinator chat, 2026-12-29: "Well, to make the comparison proper, you would only use the Open Gene wells
  and the 30 wells if we were trying to be thorough." Land cover confounds the subset (the early wells are more often
  forest than the 66), so the same comparison is made within open ground: the reference wells whose group in 48_11 is
  open_dune (Script 48's own label; utils/well_sets.py open_dune), the early ones against all of them. Added AFTER the
  all-cover result was known; the rule is the same, unchanged (SPLITEARLY_TOL on the drainage medians, the order, the
  TLM's subset median negative both ways), with its own verdict (splitearly_open_verdict). The all-cover keys and
  verdict above are untouched. The all-open medians must equal Script 48's wellset_nse_{fwd,rev}_{B,A,T}_open_dune and
  the all-open count its wellset_n_open_dune; the step stops if not. Reported beside, not deciding: the TLM's sign at
  all open wells (Script 48 gives its forward median there as positive, known before the addition).
"""
from __future__ import annotations

__version__ = "1.2.1"  # 2026-12-30 (changelog 2026-12-30b; SQ-27): the fixed floor's depth in every label is read from DRAINAGE_DATUM, to one decimal, so that Script 48l can run this script at 3.0 m. No value moves. Was "1.2.0"  # 2026-12-29 (changelog 2026-12-29b; D-392 (2), (5); Martin 2026-12-29: "I approve"). WHY: Paper M is defined on the open set config.OPEN_SET_NAME (utils/well_sets.open_set_wells(): open dune, first read in 2010 or before; 43 wells). _open_ground() adds it as a fourth open set, open43, beside open_all, open_early and open_late: its medians for every model and both starts, its difference from all open-dune wells (what dropping the 7 late starters does), its TLM negatives and the share where the fitted floor beats the fixed floor; 48d_03 gains the open43 rows. The 1930-start medians already in 48d_03 are keyed for every open set (splitearly_open_nse1930_*), which the audit of 2026-12-29 found unkeyed. The open43 medians must equal Script 48 1.50.0's wellset_nse_*_open43; the step stops if not. The SQ-11 rule, its checks and both verdicts are untouched (they read open_early and open_all only). Additive. Was "1.1.0"  # 2026-12-29 (changelog 2026-12-28m; SQ-11 addition; Martin 2026-12-29: "Well, to make the comparison proper, you would only use the Open Gene wells and the 30 wells if we were trying to be thorough"): the open-ground comparison, the early open_dune wells against all open_dune wells, under the same rule, with its own verdict; 48d_03_split_open_medians.csv and splitearly_open_* keys. Additive: every 1.0.0 key and value, and 48d_01/48d_02, unchanged. Was "1.0.0"  # Hollingham (2026) - 2026-12-28 (changelog 2026-12-28m; SQ-11; Martin 2026-12-28: "Build the register and check the January 2018 split medians at the 30 wells with records from January 2010 against all 66"). First issue.

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
if str(REPO / "src") not in sys.path:
    sys.path.insert(0, str(REPO / "src"))

import numpy as np                                            # noqa: E402
import pandas as pd                                           # noqa: E402

from utils import config                                      # noqa: E402
from utils.paths import (                                     # noqa: E402
    DIR_48D, OUT_48D_MEDIANS, OUT_48D_WELLS, OUT_48D_REPORT_NUMBERS, OUT_48D_OPEN,
    OUT_48_MODEL_AB, OUT_48_RECORDS, OUT_48_REPORT_NUMBERS,
)
from utils.report_numbers_utils import ReportNumbers          # noqa: E402
from utils.console_utils import banner, phase, done, info, saved, result  # noqa: E402

TOL = float(config.SPLITEARLY_TOL)
MODELS = ("B", "A", "M", "T")                     # fitted floor, fixed floor 3.7 m, fixed floor at MHW, TLM
DRAINAGE = ("B", "A", "M")
MODEL_LABEL = {"B": "fitted floor", "A": f"fixed floor at {config.DRAINAGE_DATUM:.1f} m", "M": "fixed floor at mean high water", "T": "TLM"}
DIRS = ("fwd", "rev")
DIR_LABEL = {"fwd": "fitted before the split, run after", "rev": "fitted after the split, run back"}
SETS = ("all", "early", "late")
SET_LABEL = {"all": "all reference wells", "early": "first read on or before RECORD_FIT_START",
             "late": "first read after RECORD_FIT_START"}
OPEN_GROUP = "open_dune"                          # 1.1.0: Script 48's group label for open ground (48_11 group)
OPEN_SETS = ("open_all", "open_early", "open_late")
OPEN_SET_LABEL = {"open_all": "all open-dune reference wells",
                  "open_early": "open-dune wells first read on or before RECORD_FIT_START",
                  "open_late": "open-dune wells first read after RECORD_FIT_START",
                  config.OPEN_SET_NAME: "the open set (D-392): open-dune wells first read on or before "
                                        "config.OPEN_SET_FIRST_READ_BY"}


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
    open_verdict, open_fails, omed = _open_ground(df, rn48, rr)
    rr.save(OUT_48D_REPORT_NUMBERS); saved(f"{OUT_48D_REPORT_NUMBERS.name} ({len(rr.rows)} rows)")

    for d in DIRS:
        result(f"split {d}", ", ".join(
            f"{m}: {med[('first_reading', d, m, 'early')]:.3f} (subset) / {med[('first_reading', d, m, 'all')]:.3f} (all)"
            for m in MODELS))
    result("verdict", verdict + ("" if not fails else ": " + "; ".join(fails)))
    for d in DIRS:
        result(f"open ground {d}", ", ".join(
            f"{m}: {omed[('first_reading', d, m, 'open_early')]:.3f} (early) / {omed[('first_reading', d, m, 'open_all')]:.3f} (all)"
            for m in MODELS))
    result("open-ground verdict", open_verdict + ("" if not open_fails else ": " + "; ".join(open_fails)))
    done("48d")
    return 0


def _open_ground(df: pd.DataFrame, rn48: pd.Series, rr: ReportNumbers):
    """1.1.0 (SQ-11 addition, 2026-12-29): the same comparison within open ground, under the same rule. Additive keys
    splitearly_open_*; writes 48d_03. Returns (verdict, failures, medians)."""
    phase(4, "Open ground only: the early open-dune wells against all open-dune wells (SQ-11 addition)")
    op = df[df["group"] == OPEN_GROUP]
    osets = {"open_all": op, "open_early": op[op["early"]], "open_late": op[~op["early"]]}
    # 1.2.0 (D-392 (2)): the open set Paper M is defined on, a fourth open set (utils/well_sets.open_set_wells())
    from utils.well_sets import open_set_wells
    osets[config.OPEN_SET_NAME] = df[df["well"].isin(set(open_set_wells()))]
    want_n = int(float(rn48["wellset_n_open_dune"]))
    if len(op) != want_n:
        raise RuntimeError(f"{len(op)} open_dune wells in 48_11, but Script 48's wellset_n_open_dune is {want_n}")
    rows, med = [], {}
    for start, pre in (("first_reading", "nse"), ("1930", "nse1930")):
        for d in DIRS:
            for m in MODELS:
                col = f"{pre}_{d}_{m}"
                if col not in df:
                    continue
                for sname, sub in osets.items():
                    v = pd.to_numeric(sub[col], errors="coerce").dropna()
                    mv = float(v.median()) if len(v) else np.nan
                    med[(start, d, m, sname)] = mv
                    rows.append(dict(start=start, direction=d, model=m, model_label=MODEL_LABEL[m], well_set=sname,
                                     n_wells=int(len(v)), median_nse=mv, n_negative=int((v < 0).sum())))
    out = pd.DataFrame(rows)
    allv = out[out["well_set"] == "open_all"].set_index(["start", "direction", "model"])["median_nse"]
    out["diff_from_open_all"] = [r.median_nse - allv[(r.start, r.direction, r.model)] for r in out.itertuples()]
    out["material"] = [("" if (r.start != "first_reading" or r.model not in DRAINAGE or r.well_set == "open_all")
                        else ("yes" if abs(r.diff_from_open_all) > TOL else "no")) for r in out.itertuples()]
    # the all-open medians are Script 48's published open-dune set medians (no M key there)
    for d in DIRS:
        for m in ("B", "A", "T"):
            k = f"wellset_nse_{d}_{m}_open_dune"
            if k not in rn48.index:
                raise RuntimeError(f"Script 48's {k} is missing")
            if not np.isclose(float(rn48[k]), med[("first_reading", d, m, "open_all")], atol=1e-9):
                raise RuntimeError(f"all-open median {med[('first_reading', d, m, 'open_all')]} != Script 48's {k}")
    # 1.2.0 (D-392): the open set's medians are Script 48's wellset_*_open43 (no M key there)
    S = config.OPEN_SET_NAME
    for d in DIRS:
        for m in ("B", "A", "T"):
            k = f"wellset_nse_{d}_{m}_{S}"
            if k not in rn48.index:
                raise RuntimeError(f"Script 48's {k} is missing (Script 48 1.50.0 emits it)")
            if not np.isclose(float(rn48[k]), med[("first_reading", d, m, S)], atol=1e-9):
                raise RuntimeError(f"open-set median {med[('first_reading', d, m, S)]} != Script 48's {k}")
    out.to_csv(OUT_48D_OPEN, index=False, float_format="%.6g"); saved(f"{OUT_48D_OPEN.name} ({len(out)} rows)")

    fails, order = [], {}
    for d in DIRS:
        for sname in ("open_all", "open_early"):
            order[(d, sname)] = sorted(MODELS, key=lambda m: -med[("first_reading", d, m, sname)])
        if order[(d, "open_early")] != order[(d, "open_all")]:
            fails.append(f"the order of the models {d} ({'>'.join(order[(d, 'open_early')])} against "
                         f"{'>'.join(order[(d, 'open_all')])})")
        for m in DRAINAGE:
            dv = med[("first_reading", d, m, "open_early")] - med[("first_reading", d, m, "open_all")]
            if abs(dv) > TOL:
                fails.append(f"the {MODEL_LABEL[m]} median {d} ({dv:+.3f})")
        if not med[("first_reading", d, "T", "open_early")] < 0:
            fails.append(f"the TLM median {d} is not negative")
    verdict = ("the split result does not depend on the later wells at open ground" if not fails
               else "the split result depends on the later wells at open ground")

    n_all, n_early = len(op), int(op["early"].sum())
    rr.add("splitearly_open_group", OPEN_GROUP, unit="text",
           note="the 48_11 group taken as open ground (Script 48's label; utils/well_sets.py open_dune); SQ-11 addition 2026-12-29")
    rr.add("splitearly_open_n_wells_all", n_all, unit="wells", note="open-dune reference wells; equals Script 48's wellset_n_open_dune")
    rr.add("splitearly_open_n_wells_early", n_early, unit="wells",
           note="open-dune reference wells first read on or before RECORD_FIT_START")
    rr.add("splitearly_open_n_wells_late", n_all - n_early, unit="wells",
           note="open-dune reference wells first read after RECORD_FIT_START")
    for r in out[out["start"] == "first_reading"].itertuples():
        sfx = r.well_set.replace("open_", "")
        rr.add(f"splitearly_open_nse_{r.direction}_{r.model}_median_{sfx}", r.median_nse, unit="NSE",
               note=f"median split NSE, {MODEL_LABEL[r.model]}, {DIR_LABEL[r.direction]}, run from the first reading; "
                    f"{OPEN_SET_LABEL[r.well_set]}, n = {r.n_wells}")
        if r.well_set != "open_all":
            rr.add(f"splitearly_open_nse_{r.direction}_{r.model}_diff_{sfx}", r.diff_from_open_all, unit="NSE",
                   note=f"that median less the all-open-dune median ({OPEN_SET_LABEL[r.well_set]})")
        if r.model == "T":
            rr.add(f"splitearly_open_nse_{r.direction}_T_n_negative_{sfx}", r.n_negative, unit="wells",
                   note=f"wells with negative TLM split NSE, {r.direction}, {OPEN_SET_LABEL[r.well_set]} (of {r.n_wells})")
    # 1.2.0 (audit 2026-12-29; D-392): the 1930-start medians of 48d_03, keyed for every open set (additive)
    for r in out[out["start"] == "1930"].itertuples():
        sfx = r.well_set.replace("open_", "")
        rr.add(f"splitearly_open_nse1930_{r.direction}_{r.model}_median_{sfx}", r.median_nse, unit="NSE",
               note=f"median split NSE, {MODEL_LABEL[r.model]}, {DIR_LABEL[r.direction]}, run from 1930 at equilibrium; "
                    f"{OPEN_SET_LABEL[r.well_set]}, n = {r.n_wells}")
    S = config.OPEN_SET_NAME
    rr.add(f"splitearly_open_n_wells_{S}", int(len(osets[S])), unit="wells",
           note=f"{OPEN_SET_LABEL[S]} with a row in 48_04 (D-392 (2))")
    for d in DIRS:
        for sname, sub in osets.items():
            bb = pd.to_numeric(sub[f"nse_{d}_B"], errors="coerce")
            aa = pd.to_numeric(sub[f"nse_{d}_A"], errors="coerce")
            ok = bb.notna() & aa.notna()
            rr.add(f"splitearly_open_share_B_better_A_{d}_{sname.replace('open_', '')}",
                   float((bb[ok] > aa[ok]).mean()) if ok.any() else np.nan, unit="fraction",
                   note=f"share of wells where the fitted floor's split NSE beats the fixed floor's at 3.7 m, {d}, "
                        f"{OPEN_SET_LABEL[sname]}, n = {int(ok.sum())}; 1.2.0")
        for start, pre in (("first_reading", "nse"), ("1930", "nse1930")):
            ordd = sorted([m for m in MODELS if np.isfinite(med.get((start, d, m, S), np.nan))],
                          key=lambda m: -med[(start, d, m, S)])
            rr.add(f"splitearly_open_order{'' if pre == 'nse' else '1930'}_{d}_{S}", ">".join(ordd), unit="text",
                   note=f"models by median split NSE, {d}, run from {'the first reading' if pre == 'nse' else '1930'}, "
                        f"{OPEN_SET_LABEL[S]} (B fitted floor, A fixed 3.7 m, M fixed MHW, T TLM); D-392")
    for d in DIRS:
        for sname in ("open_all", "open_early"):
            rr.add(f"splitearly_open_order_{d}_{sname.replace('open_', '')}", ">".join(order[(d, sname)]), unit="text",
                   note=f"models by median split NSE, {d}, {OPEN_SET_LABEL[sname]} (B fitted floor, A fixed 3.7 m, M fixed MHW, T TLM)")
        rr.add(f"splitearly_open_order_same_{d}", "yes" if order[(d, "open_early")] == order[(d, "open_all")] else "no",
               unit="text", note=f"the order of the four models' medians, {d}, the same at the early open-dune wells as at all")
        for sname in ("open_early", "open_all"):
            rr.add(f"splitearly_open_T_negative_{d}_{sname.replace('open_', '')}",
                   "yes" if med[("first_reading", d, "T", sname)] < 0 else "no", unit="text",
                   note=f"the TLM's median split NSE negative, {d}, {OPEN_SET_LABEL[sname]}"
                        + (" (the rule's check)" if sname == "open_early" else " (beside the rule, not deciding)"))
    dmax = max(abs(med[("first_reading", d, m, "open_early")] - med[("first_reading", d, m, "open_all")])
               for d in DIRS for m in DRAINAGE)
    rr.add("splitearly_open_drainage_max_abs_diff", dmax, unit="NSE",
           note="largest |early - all| open-dune median split NSE over the two fixed floors and the fitted floor, both directions")
    # counted over the early open set only (the "of 6"); the 1.0.0 splitearly_n_material also counts the late rows
    rr.add("splitearly_open_n_material", int(((out["material"] == "yes") & (out["well_set"] == "open_early")).sum()), unit="count",
           note=f"drainage-model medians (of {len(DRAINAGE) * len(DIRS)}) whose early open-dune value differs by more than SPLITEARLY_TOL")
    rr.add("splitearly_open_failures", "; ".join(fails) if fails else "none", unit="text",
           note="checks that failed under the rule, at open ground")
    rr.add("splitearly_open_verdict", verdict, unit="text",
           note="the SQ-11 rule unchanged, applied within open ground (addition of 2026-12-29, made after the all-cover result was known); the all-cover splitearly_verdict stands beside it")
    return verdict, fails, med


if __name__ == "__main__":
    raise SystemExit(main())
