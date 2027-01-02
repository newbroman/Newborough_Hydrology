#!/usr/bin/env python3
"""
51_cluster_gap_fill.py — filling gaps in the record from cluster-mates
======================================================================
WHAT THIS IS
  Clustering says which wells move together; a straight-line regression over the months two wells
  were both read carries one well's measured record into the other's missing months. This step
  tests that idea and, by a rule fixed before the run, adopts a donor rule and fills the network's
  gaps with it (D-275; spec working/updates/NRG_spec_cluster_gap_filling_2026-10-24.md, Martin
  2026-10-24 21:40 and 22:47).

  Part 1, cross-decade grouping. Is "which wells move together" a property of the ground or only of
  the years the clusters were built from? The CCW wells read in 1989-96 that are now in the network
  are clustered on 1989-96 alone, by Script 02's own method (Ward's linkage on 1 - Pearson r), cut
  at the number of modern clusters they span, and compared with the modern assignment (adjusted
  Rand index against a permutation null; the share of same-cluster pairs that stay together).
  Martin's own chart groups of the CCW wells (data/ccw_similarity_groups_martin.csv, from his
  workbook) are reported beside it. A control, added after the first run and outside the rule, clusters the
  same wells by the same method on their modern record: if that recovers the modern partition, a low
  1989-96 agreement is a property of the 1989-96 record and not of the test. Two sensitivities, also outside
  the rule (Martin: the early readings are often at the foot of the pipe), keep the pipe-base readings at the
  pipe-base value, and leave out the most-censored wells.

  Part 2, the hold-out test. At every well read through a window, the window is hidden and filled
  from a donor, under six rules (four donor rules and two SSM references):
      nearest          nearest well with r >= DONOR_MIN_R over the overlap
      best_r           best-correlated well, any distance
      nearest_cluster  nearest well of the same cluster with r >= DONOR_MIN_R
      cluster_median   the median of the target's cluster-mates (target excluded)
      ssm_model_b      Model B (free intercept; D-332) fitted outside the window and run freely through it
                       with its intercept (reference only)
      ssm_model_a      the same with Model A, no intercept, DRAINAGE_DATUM (reference only, kept beside it)
  Two windows of GAPFILL_HOLDOUT_MONTHS: one from GAPFILL_EARLY_START (it holds the 2006-08 excess,
  D-231, and is the late-starting wells' own gap) and the last before REFERENCE_CUTOFF_DATE.
  Cluster membership never sees the hidden months: reference wells keep the committed partition
  (stated, not hidden), and each extended well's best match is recomputed against the reference
  centroids over the months outside the window. Twins (donor within DONOR_TWIN_EXCLUDE_M) are
  excluded from the headline and reported separately.

  The rule is chosen by the run, by the rule fixed before it: the lowest median absolute error of
  the window's spring level (MSL), twins excluded, both windows pooled; where another rule's median
  lies inside the best one's bootstrap 95% interval, the simpler is taken (cluster_median, then
  nearest_cluster, then nearest, then best_r). The SSM is a reference and is never adopted.

  Part 3, the products. Every well's missing months between RECORD_START_DISPLAY and
  REFERENCE_CUTOFF_DATE are filled gap by gap with the adopted rule, as the hold-out fills a window: the
  donor must have been read through enough of the gap, the line is fitted outside it, and only months the
  donor was read are filled. Two products (Martin, 2026-10-24 23:05, "do both"): "tested", where the donor
  covers GAPFILL_MIN_WINDOW_COVER of the gap (the hold-out's own rule, the headline); and "partial", where
  it covers GAPFILL_PRODUCT_PARTIAL_COVER, a separately stated rule the hold-out did not test. Every filled
  month is flagged reconstructed, and flagged again when the donor stood outside the range it was fitted over.

WHAT IT DOES NOT DO
  Reconstructed levels go only to this step's own files. They never feed 01_wells_*, clustering or
  any SSM fit, and no other step reads them (D-275).

INPUTS — committed
  01_wells_reference.csv, 01_wells_extended.csv, 01_climate.csv, 06_pear_membership_audit_sitewide.csv,
  data/well_metadata.csv (coordinates); the CCW 1989-96 depths and code map (as Scripts 39 and 50 read
  them, via utils/hindcast_utils.load_ccw); data/ccw_similarity_groups_martin.csv (a register
  transcribed from Martin's workbook, sheet "CCW chart ex"; a documented raw-input exception, as the
  CCW files are for Script 39). Part 1 is skipped cleanly when the CCW files are absent.

OUTPUTS (outputs/51_cluster_gap_fill/)
  51_01_ccw_cross_decade.csv         per CCW well: code, modern well, modern and 1989-96 cluster
  51_02_ccw_martin_groups.csv        per chart of Martin's: members, their modern and 1989-96 clusters
  51_03_gapfill_holdout.csv          per window x target x rule x twins: donor, distance, r, metrics
  51_04_gapfill_scores.csv           per window (and pooled) x rule x twins: medians, bootstrap CI, n
  51_05_gapfill_reconstructed_monthly.csv  well, month, level, source, donor, rule, extrapolated
  51_06_gapfill_pairs.csv            per well x gap: donor, distance, r, slope, intercept, overlap, months filled, share extrapolated
  51_08_gapfill_reconstructed_monthly_partial.csv, 51_09_gapfill_pairs_partial.csv   the "partial" product
  51_07_cluster_gap_fill.png         held-out error by rule and window; error against donor distance;
                                     the 1989-96 grouping against the modern clusters
  51_10_gap_fill_nearest.png         Paper M's copy of 51_07 (a) and (b), without the cluster rules
  51_11_gap_fill_example.png, .csv   a worked example: one target per window, its hidden months filled (1.10.0)
  51_report_numbers.csv

Registered in run_analysis.py, Phase 20, tier X, opt-in (--with-supplementary).
Run directly:  python3 src/51_cluster_gap_fill.py [--no-fig]
"""
from __future__ import annotations

__version__ = "1.15.3"  # 2026-12-31 (changelog 2026-12-31j; D-400): the text it writes says "fitted level", not "balance level"; earlier: 2026-12-30 (changelog 2026-12-30b; D-393, D-397): chart labels say "balance-level model" (was "fitted-floor model"). Labels only; no value moves. Was "1.15.1"  # 2026-12-30 (changelog 2026-12-30b; SQ-27): the fixed floor's depth in every label is read from DRAINAGE_DATUM, to one decimal, so that Script 48l can run this script at 3.0 m. No value moves. Was "1.15.0"  # 2026-12-30 (changelog 2026-12-29e; Martin: "we should also say how well forecasting and record filling go in the forest compared to the open dune"): the hold-out medians over the ten main-forest and five coastal-forest wells, *_mainforest10 and *_coastalforest5. Additive. Was "1.14.0"  # 2026-12-29 (changelog 2026-12-29b; D-392 (2), (5); Martin 2026-12-29: "I approve"). WHY: Paper M is defined on the open set config.OPEN_SET_NAME (utils/well_sets.open_set_wells(): open dune, first read in 2010 or before; 43 wells); its gap-fill misses were medians over every target (88 wells, all covers). report_numbers() adds the hold-out medians over the targets in the open set: per window, rule and twins (gapfill_{window}_{rule}_{twins}_msl_abs_err_median_open43 and _n_open43, no bootstrap interval, so no existing draw moves) and the paired medians (gapfill_{window}_paired_{set}_*_open43). The rule adopted, every existing key, CSV and figure are unchanged. Was "1.13.0"  # 2026-12-28 (changelog 2026-12-28g; D-389; Martin asked the tidying of the external review of PaperM_JoH v1_19 be done and reported, item 4c): in the paper figure 51_10 (Paper M Figure 11(a)) the count printed under each bar sat on the lowest data point (the blue 71 under "best-correlated well"). plot(paper=True) now sets the log axis floor to the smallest miss drawn divided by PAPER_N_LABEL_CLEARANCE (2.5), so the counts, still at 2 % of the axis height, sit below every point. Figure only; no CSV or key moves. Was "1.12.0"  # 2026-12-28 (changelog 2026-12-28b; D-389; Martin's card on the external review of PaperM_JoH v1_14, item 23): gapfill_distance_n, the number of misses the donor-distance Spearman rho is taken over (nearest-well and best-correlated methods pooled, both stretches), so Paper M can state the rho's subset. A count the step already makes (its note carried it); no value moves. Was "1.11.0"  # 2026-12-27 (changelog 2026-12-27h; coordinator, Gemini review of the Paper M JoH version, item B3: Figure 12a's bars are medians over different wells, 19 / 23 / 10 in the early stretch, so a comparison between them needs the paired medians, and every number quoted must be emitted first): report keys gapfill_<early|late|pooled>_paired_<donor|all>_n and gapfill_<w>_paired_<set>_<rule>_msl_abs_err_median - the median spring miss of each rule over the targets every rule of the set scored (donor: nearest and best-correlated; all: those two and both models), neighbours under DONOR_TWIN_EXCLUDE_M left out, read from 51_03. Additive: every existing output, key and value unchanged. Was "1.10.2"  # 2026-12-25 (T-229, D-342; Martin asked for the report's out-of-date figures to be fixed): 51_07_cluster_gap_fill.png panel (a) names the two SSM rules "fitted-floor (SSM)" and "fixed-floor (SSM)", not "ssm model b" / "ssm model a". Figure labels only; every CSV, key and value unchanged. Was "1.10.1"  # 2026-12-23 (Martin approved the Paper M v1_132 caption, which quotes the misses in metres): 51_11_gap_fill_example.png panel titles give the spring miss and the stretch median in m at 3 dp, as the caption does, not mm. Figure only; every CSV, key and value unchanged. Was "1.10.0"  # 2026-12-23 (Martin, Paper M review page, Section 3.6: "i wonder if an example of a filled record using neighbouring values should be shown in the results"): 51_11_gap_fill_example.png and .csv, a worked example of the hold-out test - per window, the target (among those scored by the nearest well, the best-correlated well and the fitted-floor model, neighbours under DONOR_TWIN_EXCLUDE_M left out) whose nearest-well spring miss lies closest to the window's median, ties to the longest read record; its observed level with the hidden months shaded, the three fills over the hidden months (rebuilt as holdout() made them and checked against 51_03), and the hidden springs' means, observed and from the nearest well. Report keys gapfill_example_<early|late>_* (target and donors as text keys, as gapfill_adopted_rule). Additive: every existing output, key and value unchanged. Was "1.9.0"  # 2026-12-20 (Martin, Gemini on Paper M v1_108 Figure 8): 51_10 adds the fixed-floor bar (ssm_model_a, which Section 4.5 quotes), the number of wells under each bar, "absolute miss" on both axes, and panel (b) shades the neighbours under DONOR_TWIN_EXCLUDE_M as context only; report keys gapfill_n_dist_over_1km_<rule> and _window. Figure 51_07 and every existing number unchanged. Was "1.8.1"  # 2026-12-10 (Martin, Paper M Figure 8: "I think it would be better in centimeters"): 51_10 in cm on plain-number log axes, its windows named before / after 2018 with their dates, the model rule named "fitted-floor model" (D-342). 51_07 and every number unchanged. Was "1.8.0"  # 2026-12-10 (D-373; Martin on the plain guide's Figure 8: "shouldn't you say stretch from March 2006, and then for the second one ... from January 2018? That would be clearer"): report numbers gapfill_window_{early,late}_{first,last}_month, the two hold-out stretches as dates, so the captions can name both. Additive. Was "1.7.0"  # 2026-12-03 (J-40, D-362; Martin: "just to adopt the nearest well anyway"): the tested product is also built with the nearest-well rule (no cluster), keys gapfill_nearest_wells_filled / _months_filled / _gaps_unfilled; 51_10_gap_fill_nearest.png is panels (a) and (b) without the cluster rules, for Paper M. The adopted rule, its product and every existing key are unchanged. Was "1.6.0"  # 2026-11-27 (D-349 A10): the CCW test and its control scored against Hydro_Cluster; the control on the modern record from RECORD_FIT_START; extended wells matched to the cluster centroids and given the group of that cluster and their land cover; the SSM rule fits from RECORD_FIT_START. Was "1.5.0"  # 2026-11-27 (D-348): the reference centroids the extended wells are matched to, and the cluster-median donor series, from cluster-level members; every well keeps its membership and is still filled. Was "1.4.1"  # 2026-11-27: Ward on sqrt(2(1 - r)), as Script 02 1.21.0. Was "1.4.0"  # Hollingham (2026) - 2026-11-24 (Paper 1 review). Figure 51_07 panel (c) names the wells in its
#   cells (Martin: "might be better to put the well names in the table cells"); the grey still carries the count.
# "1.3.0"  # Hollingham (2026) - 2026-11-24 (T-220, D-334). Figure 51_07 panel (a) draws the Model B
#   SSM run and no longer the Model A fixed-floor column; Model A stays in the CSV and report numbers as reference.
# "1.2.0"  # Hollingham (2026) - 2026-11-12 (D-332, J-9 phase 2b). The SSM reference is Model B: a sixth
#   rule ssm_model_b (fit_ssm intercept=True, beta_3 bounded below, run freely with its alpha) beside ssm_model_a,
#   which is kept unchanged because report10 / Paper M compare the adopted rule against it. New keys
#   gapfill_*_ssm_model_b_* and gapfill_<pooled|early|late>_adopted_to_model_b_msl_err_ratio; no existing key moves
#   (neither SSM rule can be adopted). Figure panel (a) gains the ssm model b column.
# 1.1.0  # Hollingham (2026) - 2026-10-25. Two claims made in prose had no key to
#   bind (owed by 2026-10-25a): "less than half as much as Model A" (report10, Paper M) and the
#   "two-thirds" pair-share threshold (report8). Emitted now, from values already computed:
#   gapfill_<pooled|early|late>_adopted_to_model_a_msl_err_ratio (adopted rule's median |MSL
#   error| over Model A's, twins excluded) and gapfill_ccw_pair_share_threshold
#   (GAPFILL_DURABLE_PAIR_SHARE). Martin 2026-10-25 06:52 "build the ratio claim". No method
#   change; every existing key and output is unchanged.
# 1.0.0  # Hollingham (2026) - 2026-10-24 (D-275; Martin 21:32 "clustering suggests a way of filling
#   in missing records", 21:40 the spec's calls, 22:47 "proceed", the Paper 1 split; spec
#   NRG_spec_cluster_gap_filling_2026-10-24). First issue; the CCW pipe-base sensitivities added on Martin's 23:18 note.

import argparse
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
if str(REPO / "src") not in sys.path:
    sys.path.insert(0, str(REPO / "src"))

import numpy as np                                            # noqa: E402
import pandas as pd                                           # noqa: E402

from utils import paths                                       # noqa: E402
from utils.paths import (                                     # noqa: E402
    DIR_51, OUT_51_CCW_CROSS, OUT_51_CCW_MARTIN, OUT_51_HOLDOUT, OUT_51_SCORES, OUT_51_RECON,
    OUT_51_PAIRS, OUT_51_RECON_PARTIAL, OUT_51_PAIRS_PARTIAL, OUT_51_FIG, OUT_51_FIG_NEAREST, OUT_51_REPORT_NUMBERS, INT_WELLS_REFERENCE, INT_WELLS_EXTENDED,
    INT_CLIMATE, INT_PEAR_AUDIT_SITEWIDE, DATA_WELL_METADATA, DATA_CCW_SIMILARITY_MARTIN,
)
from utils.config import (                                    # noqa: E402
    MODEL_AB_SPLIT_DATE,
    DONOR_MIN_R, DONOR_TWIN_EXCLUDE_M, DONOR_MIN_OVERLAP_MONTHS, GAPFILL_HOLDOUT_MONTHS,
    GAPFILL_EARLY_START, GAPFILL_MIN_WINDOW_COVER, GAPFILL_MIN_CLUSTER_MEMBERS, GAPFILL_N_BOOT,
    GAPFILL_N_PERM, GAPFILL_SEED, GAPFILL_DURABLE_PAIR_SHARE, GAPFILL_CCW_MAX_CENSORED_SHARE, GAPFILL_RULE_ORDER, GAPFILL_PRODUCT_PARTIAL_COVER, E8E_P,
    REFERENCE_CUTOFF_DATE, RECORD_START_DISPLAY, MSL_SPRING_MONTHS, MSL_MIN_MONTHS_PER_SPRING,
    SUMMER_MINIMUM_MONTHS, WINTER_RECHARGE_MONTHS, CLUSTER_LABELS, CLUSTER_COLOURS,
    HYDRO_CLUSTER_LABELS, RECORD_FIT_START, DRAINAGE_DATUM,
)
from utils.data_utils import normalize_well_name              # noqa: E402
from utils.config import OPEN_SET_NAME, WELLSET_MAIN_FOREST_10, WELLSET_COASTAL_FOREST                         # noqa: E402  (1.14.0, D-392)
from utils.well_sets import open_set_wells                     # noqa: E402  (1.14.0, D-392)
from utils.model_utils import fit_ssm, simulate_ssm           # noqa: E402
from utils.hindcast_utils import load_ccw                     # noqa: E402
from utils.render_utils import MPL_DEFAULTS                   # noqa: E402
from utils.report_numbers_utils import ReportNumbers          # noqa: E402
from utils.console_utils import banner, done, info, phase, result, saved, step, warn   # noqa: E402

RULES = ("nearest", "best_r", "nearest_cluster", "cluster_median", "ssm_model_b", "ssm_model_a")
DONOR_RULES = ("nearest", "best_r", "nearest_cluster")
# 1.3.0 (T-220, D-334): the figure draws Model B's run only; Model A (the fixed floor) stays computed and written to the
# CSV and report numbers as reference, but no longer stands beside Model B in a figure.
FIG_RULES = tuple(r for r in RULES if r != "ssm_model_a")
TWINS = ("excluded", "allowed")


# ──────────────────────────────────────────────────────────────────────────────
# Inputs
# ──────────────────────────────────────────────────────────────────────────────
def load_inputs():
    ref = pd.read_csv(INT_WELLS_REFERENCE, index_col=0, parse_dates=True)
    ext = pd.read_csv(INT_WELLS_EXTENDED, index_col=0, parse_dates=True)
    ref.columns = [normalize_well_name(c) for c in ref.columns]
    ext.columns = [normalize_well_name(c) for c in ext.columns]
    W = pd.concat([ref, ext], axis=1).loc[RECORD_START_DISPLAY:REFERENCE_CUTOFF_DATE]
    aud = pd.read_csv(INT_PEAR_AUDIT_SITEWIDE)
    aud["_n"] = aud["Well_Normalised"].apply(normalize_well_name)
    aud = aud.set_index("_n")
    meta = pd.read_csv(DATA_WELL_METADATA)
    meta["_n"] = meta["Name"].apply(normalize_well_name)
    xy = meta.drop_duplicates("_n").set_index("_n")[["E", "N"]]
    cl = pd.read_csv(INT_CLIMATE, index_col=0, parse_dates=True)[["P_m", "PET"]]
    return W, list(ref.columns), list(ext.columns), aud, xy, cl


def _dist(xy, a, b) -> float:
    if a not in xy.index or b not in xy.index:
        return float("nan")
    return float(np.hypot(*(xy.loc[a].values - xy.loc[b].values)))


# ──────────────────────────────────────────────────────────────────────────────
# Part 1: the CCW wells, 1989-96 against the modern clusters
# ──────────────────────────────────────────────────────────────────────────────
def _ward_clusters(df: pd.DataFrame, k: int) -> pd.Series:
    """Script 02's clustering: Ward's linkage on sqrt(2(1 - Pearson r)) (its _correlation_distance; 1.4.1, 2026-11-27,
    was 1 - r, as Script 02 before 1.21.0)."""
    from scipy.cluster.hierarchy import fcluster, linkage
    from scipy.spatial.distance import squareform
    corr = df.corr().fillna(0).values
    sq = np.sqrt(2.0 * np.clip(1.0 - corr, 0.0, None))
    np.fill_diagonal(sq, 0.0)
    sq = (sq + sq.T) / 2.0
    lab = fcluster(linkage(squareform(sq, checks=False), method="ward"), k, criterion="maxclust")
    return pd.Series(lab, index=df.columns)


def cross_decade(aud, W):
    if not (paths.CCW_DEPTHS.exists() and paths.CCW_CODE_MAP.exists()):
        return None, None, {}
    from sklearn.metrics import adjusted_rand_score
    obs, cmap = load_ccw()
    lev_all = obs.pivot_table(index="month", columns="code", values="depth_m_bg")   # pipe-base readings kept
    cen_share = obs.groupby("code")["censored_at_pipe_base"].mean()
    obs = obs[~obs["censored_at_pipe_base"]]
    lev = obs.pivot_table(index="month", columns="code", values="depth_m_bg")
    cm = cmap.set_index("code")
    rows = []
    for code in lev.columns:
        w = cm.loc[code, "well"] if code in cm.index else ""
        w = normalize_well_name(w) if isinstance(w, str) and w else ""
        mod = np.nan
        if w and w in aud.index:
            # 1.6.0 (D-349 A10): the test is of the HYDROGEOLOGICAL partition, so the modern label is the well's
            # cluster (Hydro_Cluster), not its land-cover group: C3o and C3f are one cluster split by the canopy
            r = aud.loc[w]
            mod = (r["Original_Hydro_Cluster"] if pd.notna(r["Original_Hydro_Cluster"])
                   else r["Best_Match_Hydro_Cluster"])
        rows.append(dict(code=code, well=w, status=cm.loc[code, "status"] if code in cm.index else "",
                         modern_cluster=mod, n_readings=int(lev[code].notna().sum())))
    t = pd.DataFrame(rows)
    scored = t[t["modern_cluster"].notna() & (t["status"] == "confirmed")]
    k = int(scored["modern_cluster"].nunique())
    lab = _ward_clusters(lev, k)
    t["ccw_cluster"] = t["code"].map(lab)
    s = t.set_index("code").loc[scored["code"]]
    a, b = s["modern_cluster"].astype(int).values, s["ccw_cluster"].astype(int).values
    ari = float(adjusted_rand_score(a, b))
    rng = np.random.default_rng(GAPFILL_SEED)
    perm = np.array([adjusted_rand_score(rng.permutation(a), b) for _ in range(GAPFILL_N_PERM)])
    p = float((np.sum(perm >= ari) + 1) / (GAPFILL_N_PERM + 1))
    same = [(i, j) for i in range(len(a)) for j in range(i + 1, len(a)) if a[i] == a[j]]
    kept = sum(1 for i, j in same if b[i] == b[j])
    share = kept / len(same) if same else float("nan")
    durable = bool(p < E8E_P and share >= GAPFILL_DURABLE_PAIR_SHARE)
    # CONTROL (added after the first run, 2026-10-24, to check the test can discriminate; outside the rule):
    # the same wells, the same method and k, on their MODERN record. A high value means twelve wells are enough
    # to recover the modern partition, so a low 1989-96 value is about the 1989-96 record, not the test.
    # 1.6.0 (D-349 A10): on D-347's window, the record the modern partition was formed on (from 2005 the control
    # mixed in the 2005-09 high stand and stopped discriminating)
    W_mod = W.loc[pd.Timestamp(RECORD_FIT_START):]
    mw = [w for w in s["well"] if w in W_mod.columns]
    ctrl = _ward_clusters(W_mod[mw], k)
    control_ari = float(adjusted_rand_score(s.set_index("well").loc[mw, "modern_cluster"].astype(int).values,
                                            ctrl.loc[mw].values))
    t["modern_record_group"] = t["well"].map(ctrl)
    # SENSITIVITY (Martin 2026-10-24 23:18: the early CCW readings are often at the foot of the pipe; outside the
    # rule): readings held at the pipe base are dropped above, which removes summer lows unevenly between wells.
    # (a) keep them at the pipe-base value; (b) leave out the wells with more than GAPFILL_CCW_MAX_CENSORED_SHARE of
    # their readings held there.
    def _ari(df, codes):
        mm = s.loc[codes, "modern_cluster"].astype(int)
        g = _ward_clusters(df[codes], int(mm.nunique()))
        return float(adjusted_rand_score(mm.values, g.loc[codes].values))
    codes_all = list(s.index)
    codes_low = [c for c in codes_all if cen_share.get(c, 0.0) <= GAPFILL_CCW_MAX_CENSORED_SHARE]
    sens_kept = _ari(lev_all, codes_all)
    sens_low = _ari(lev, codes_low)
    t["censored_share"] = t["code"].map(cen_share)
    # Martin's charts
    mg = pd.read_csv(DATA_CCW_SIMILARITY_MARTIN)
    tt = t.set_index("code")
    g_rows = []
    for (chart, title, sim), g in mg.groupby(["chart", "title", "similar"], sort=False):
        codes = list(g["code"])
        mods = [tt.loc[c, "modern_cluster"] if c in tt.index else np.nan for c in codes]
        ccws = [tt.loc[c, "ccw_cluster"] if c in tt.index else np.nan for c in codes]
        mods_k = [int(m) for m in mods if pd.notna(m)]
        g_rows.append(dict(chart=chart, title=title, similar=sim, codes=" ".join(codes),
                           wells=" ".join((tt.loc[c, "well"] or "?") if c in tt.index else "?" for c in codes),
                           modern_clusters=" ".join(str(m) for m in mods_k),
                           ccw_clusters=" ".join(str(int(c)) for c in ccws if pd.notna(c)),
                           one_modern_cluster=len(set(mods_k)) == 1 and len(mods_k) == len(codes)))
    groups = pd.DataFrame(g_rows)
    summ = dict(k=k, n_scored=len(scored), control_span=f"{W_mod.index.min():%Y-%m} to {W_mod.index.max():%Y-%m}", ari=ari, p=p, pair_share=share, n_pairs=len(same), control_ari=control_ari,
                sens_ari_censored_kept=sens_kept, sens_ari_low_censored=sens_low, sens_n_low_censored=len(codes_low),
                durable=durable, span=f"{lev.index.min():%Y-%m} to {lev.index.max():%Y-%m}",
                martin_similar_one_cluster=int(groups[groups["similar"] == "yes"]["one_modern_cluster"].sum()),
                martin_similar_n=int((groups["similar"] == "yes").sum()))
    return t, groups, summ


# ──────────────────────────────────────────────────────────────────────────────
# Part 2: the hold-out test
# ──────────────────────────────────────────────────────────────────────────────
def windows() -> dict:
    early = pd.date_range(GAPFILL_EARLY_START, periods=GAPFILL_HOLDOUT_MONTHS, freq="MS")
    late = pd.date_range(end=REFERENCE_CUTOFF_DATE, periods=GAPFILL_HOLDOUT_MONTHS, freq="MS")
    return {"early": early, "late": late}


_LVL_CACHE: set | None = None


def _off_cluster_level() -> set:
    """D-348: the reference wells (normalised) held out of cluster series - In_Cluster_Level false in
    02_cluster_stats (the boundary wells and the set-aside WMC3). Extended wells are not in it."""
    global _LVL_CACHE
    if _LVL_CACHE is None:
        from utils.cluster_series import in_cluster_level
        cs = pd.read_csv(paths.INT_CLUSTER_STATS)
        _LVL_CACHE = set(cs.loc[~in_cluster_level(cs), "Match_ID"].map(normalize_well_name))
    return _LVL_CACHE


def membership(W, ref_cols, ext_cols, aud, hide=None) -> dict:
    """Reference wells: the committed partition (their groups). Extended wells: best Pearson match to the reference
    CLUSTER centroids over the months NOT hidden (so the hidden window never informs the donor choice), then the
    group of that cluster and the well's land cover.

    1.6.0 (D-349 A10): as Script 06 assigns them. The match was to the five group centroids, so an extended well
    was placed in C3o or C3f by its hydrograph, when those two groups differ only by the canopy polygon."""
    from utils.cluster_series import group_of, land_cover_lookup
    mem = {w: int(aud.loc[w, "Original_Cluster"]) for w in ref_cols
           if w in aud.index and pd.notna(aud.loc[w, "Original_Cluster"])}
    hyd = {w: int(aud.loc[w, "Original_Hydro_Cluster"]) for w in mem
           if pd.notna(aud.loc[w, "Original_Hydro_Cluster"])}
    vis = W if hide is None else W.drop(index=W.index.intersection(hide))
    off = _off_cluster_level()                         # D-348: the centroids from cluster-level members
    cents = {c: vis[[w for w, k in hyd.items() if k == c and w not in off]].mean(axis=1)
             for c in sorted(set(hyd.values()))}
    lc = land_cover_lookup()
    for w in ext_cols:
        s = vis[w]
        rs = {c: s.corr(cv) for c, cv in cents.items() if (s.notna() & cv.notna()).sum() >= DONOR_MIN_OVERLAP_MONTHS}
        rs = {c: r for c, r in rs.items() if pd.notna(r)}
        if rs:
            mem[w] = group_of(max(rs, key=rs.get), lc.get(str(w).lower(), "open"))
    return mem


def _fit_line(x: pd.Series, y: pd.Series):
    b, a = np.polyfit(x.values, y.values, 1)
    return float(a), float(b)


def _candidates(W, t, win, xy, cover_min):
    """Donor candidates for target t: read through the window, enough overlap outside it."""
    out = []
    tv = W[t].drop(index=W.index.intersection(win)) if win is not None else W[t]
    for d in W.columns:
        if d == t:
            continue
        if win is not None and W[d].reindex(win).notna().mean() < cover_min:
            continue
        dv = W[d].drop(index=W.index.intersection(win)) if win is not None else W[d]
        ok = tv.notna() & dv.notna()
        if ok.sum() < DONOR_MIN_OVERLAP_MONTHS:
            continue
        r = float(np.corrcoef(tv[ok], dv[ok])[0, 1])
        out.append(dict(donor=d, r=r, dist=_dist(xy, t, d), n_overlap=int(ok.sum())))
    return pd.DataFrame(out)


def _pick(cands: pd.DataFrame, rule: str, twins: str, mem: dict, t: str):
    if cands.empty:
        return None
    c = cands.copy()
    if twins == "excluded":
        c = c[~(c["dist"] < DONOR_TWIN_EXCLUDE_M)]
    if rule == "best_r":
        return None if c.empty else c.sort_values("r", ascending=False).iloc[0]
    c = c[c["r"] >= DONOR_MIN_R]
    if rule == "nearest_cluster":
        c = c[c["donor"].map(mem.get) == mem.get(t)] if t in mem else c.iloc[0:0]
    c = c[c["dist"].notna()]
    return None if c.empty else c.sort_values("dist").iloc[0]


def _cluster_median(W, t, mem, exclude=()):
    if t not in mem:
        return None
    off = _off_cluster_level()                         # D-348: the cluster median over cluster-level mates
    mates = [w for w, k in mem.items() if k == mem[t] and w != t and w not in exclude and w in W.columns
             and w not in off]
    if len(mates) < GAPFILL_MIN_CLUSTER_MEMBERS:
        return None
    m = W[mates]
    return m.median(axis=1).where(m.notna().sum(axis=1) >= GAPFILL_MIN_CLUSTER_MEMBERS)


def _transfer(target: pd.Series, donor: pd.Series, fit_mask: pd.Series):
    ok = fit_mask & target.notna() & donor.notna()
    if ok.sum() < DONOR_MIN_OVERLAP_MONTHS:
        return None
    a, b = _fit_line(donor[ok], target[ok])
    lo, hi = float(donor[ok].min()), float(donor[ok].max())
    return dict(a=a, b=b, lo=lo, hi=hi, n=int(ok.sum()), r=float(np.corrcoef(donor[ok], target[ok])[0, 1]))


def _season_errors(obs: pd.Series, rec: pd.Series) -> dict:
    """Errors (reconstructed - observed) in the seasonal quantities the project reports."""
    both = pd.DataFrame({"o": obs, "r": rec}).dropna()
    out = {}
    sp = both[both.index.month.isin(MSL_SPRING_MONTHS)]
    g = sp.groupby(sp.index.year)
    sp_ok = g.size() >= MSL_MIN_MONTHS_PER_SPRING
    e_msl = (g["r"].mean() - g["o"].mean())[sp_ok]
    out["msl_abs_err"] = float(e_msl.abs().mean()) if len(e_msl) else np.nan
    out["msl_bias"] = float(e_msl.mean()) if len(e_msl) else np.nan
    out["n_springs"] = int(len(e_msl))
    su = both[both.index.month.isin(SUMMER_MINIMUM_MONTHS)]
    g = su.groupby(su.index.year)
    s_ok = g.size() == len(SUMMER_MINIMUM_MONTHS)
    e_min = (g["r"].min() - g["o"].min())[s_ok]
    out["summer_min_abs_err"] = float(e_min.abs().mean()) if len(e_min) else np.nan
    wi = both[both.index.month.isin(WINTER_RECHARGE_MONTHS)]
    first = min(WINTER_RECHARGE_MONTHS[0], 13)
    hy = np.where(wi.index.month >= first, wi.index.year + 1, wi.index.year)
    g = wi.groupby(hy)
    w_ok = g.size() == len(WINTER_RECHARGE_MONTHS)
    e_max = (g["r"].max() - g["o"].max())[w_ok]
    out["winter_max_abs_err"] = float(e_max.abs().mean()) if len(e_max) else np.nan
    d = both["r"] - both["o"]
    out["rmse"] = float(np.sqrt((d ** 2).mean())) if len(d) else np.nan
    out["bias"] = float(d.mean()) if len(d) else np.nan
    out["n_months"] = int(len(d))
    return out


def holdout(W, ref_cols, ext_cols, aud, xy, cl):
    rows = []
    for wname, win in windows().items():
        mem = membership(W, ref_cols, ext_cols, aud, hide=win)
        targets = [t for t in W.columns
                   if W[t].reindex(win).notna().mean() >= GAPFILL_MIN_WINDOW_COVER
                   and W[t].drop(index=W.index.intersection(win)).notna().sum() >= DONOR_MIN_OVERLAP_MONTHS]
        info(f"{wname} window {win[0]:%Y-%m} to {win[-1]:%Y-%m}: {len(targets)} targets")
        fit_mask = ~W.index.isin(win)
        fit_mask = pd.Series(fit_mask, index=W.index)
        for t in targets:
            obs = W[t].reindex(win)
            cands = _candidates(W, t, win, xy, GAPFILL_MIN_WINDOW_COVER)
            for rule in RULES:
                for twins in (TWINS if rule in DONOR_RULES else ("excluded",)):
                    rec, row = None, dict(window=wname, target=t, cluster=mem.get(t), rule=rule, twins=twins)
                    if rule in DONOR_RULES:
                        pick = _pick(cands, rule, twins, mem, t)
                        if pick is None:
                            rows.append(row); continue
                        tr = _transfer(W[t], W[pick["donor"]], fit_mask)
                        if tr is None:
                            rows.append(row); continue
                        dwin = W[pick["donor"]].reindex(win)
                        rec = tr["a"] + tr["b"] * dwin
                        row.update(donor=pick["donor"], donor_cluster=mem.get(pick["donor"]), dist_m=pick["dist"],
                                   r=tr["r"], n_overlap=tr["n"], slope=tr["b"], intercept=tr["a"],
                                   extrap_share=float(((dwin < tr["lo"]) | (dwin > tr["hi"]))[dwin.notna()].mean()))
                    elif rule == "cluster_median":
                        med = _cluster_median(W, t, mem)
                        if med is None:
                            rows.append(row); continue
                        tr = _transfer(W[t], med, fit_mask)
                        if tr is None:
                            rows.append(row); continue
                        mwin = med.reindex(win)
                        rec = tr["a"] + tr["b"] * mwin
                        row.update(donor=f"C{mem[t]} median", donor_cluster=mem[t], r=tr["r"], n_overlap=tr["n"],
                                   slope=tr["b"], intercept=tr["a"],
                                   extrap_share=float(((mwin < tr["lo"]) | (mwin > tr["hi"]))[mwin.notna()].mean()))
                    else:   # ssm_model_b / ssm_model_a: fitted outside the window, run freely through it from
                        #         the month before; Model B carries its intercept alpha (1.2.0, D-332)
                        h = W[t].where(fit_mask)
                        # 1.6.0 (D-349 (1)): the SSM rule is D-347's fit, from RECORD_FIT_START
                        f = fit_ssm(h, cl, intercept=(rule == "ssm_model_b"), start=RECORD_FIT_START)
                        before = W[t].loc[:win[0]].iloc[:-1].dropna()
                        if f is None or before.empty or before.index[-1] != win[0] - pd.DateOffset(months=1):
                            rows.append(row); continue
                        c = cl.reindex(win)
                        if c.isna().any().any():
                            rows.append(row); continue
                        _al = float(f.get("alpha", 0.0) or 0.0) if rule == "ssm_model_b" else 0.0
                        rec = pd.Series(simulate_ssm(float(before.iloc[-1]), c["P_m"].values, c["PET"].values,
                                                     f["beta_1_recharge"], f["beta_2_atmospheric_draw"],
                                                     f["beta_3_drainage"], alpha=_al), index=win)
                        row.update(donor="SSM Model B" if rule == "ssm_model_b" else "SSM Model A")
                    row.update(_season_errors(obs, rec))
                    rows.append(row)
    return pd.DataFrame(rows)


def _boot_ci(x: np.ndarray, rng) -> tuple[float, float]:
    if len(x) < 2:
        return float("nan"), float("nan")
    meds = [np.median(rng.choice(x, len(x), replace=True)) for _ in range(GAPFILL_N_BOOT)]
    return float(np.percentile(meds, 2.5)), float(np.percentile(meds, 97.5))


def scores(ho: pd.DataFrame):
    rng = np.random.default_rng(GAPFILL_SEED)
    # 1.2.0: ssm_model_b draws from its own generator, after the rest, so the rules scored before it
    # keep their bootstrap draws (and intervals) exactly
    rng_b = np.random.default_rng(GAPFILL_SEED)
    rows = []
    _groups = list(ho.groupby(["window", "rule", "twins"])) + \
        [(("pooled", r, tw), g) for (r, tw), g in ho.groupby(["rule", "twins"])]
    _groups = ([k for k in _groups if k[0][1] != "ssm_model_b"]
               + [k for k in _groups if k[0][1] == "ssm_model_b"])
    for (wname, rule, twins), g in _groups:
        x = g["msl_abs_err"].dropna().values
        lo, hi = _boot_ci(x, rng_b if rule == "ssm_model_b" else rng)
        rows.append(dict(window=wname, rule=rule, twins=twins, n_targets=int(g["target"].nunique()),
                         n_scored=int(len(x)), msl_abs_err_median=float(np.median(x)) if len(x) else np.nan,
                         msl_ci_lo=lo, msl_ci_hi=hi,
                         msl_bias_median=float(g["msl_bias"].median()),
                         rmse_median=float(g["rmse"].median()), bias_median=float(g["bias"].median()),
                         summer_min_abs_err_median=float(g["summer_min_abs_err"].median()),
                         winter_max_abs_err_median=float(g["winter_max_abs_err"].median()),
                         extrap_share_median=float(g["extrap_share"].median()) if "extrap_share" in g else np.nan,
                         same_cluster_share=float((g["donor_cluster"] == g["cluster"]).mean())
                         if rule in DONOR_RULES else np.nan))
    sc = pd.DataFrame(rows)
    # the choice, by the rule fixed before the run
    pool = sc[(sc["window"] == "pooled") & (sc["twins"] == "excluded") & sc["rule"].isin(GAPFILL_RULE_ORDER)]
    pool = pool.dropna(subset=["msl_abs_err_median"])
    best = pool.loc[pool["msl_abs_err_median"].idxmin()]
    within = pool[pool["msl_abs_err_median"] <= best["msl_ci_hi"]]
    adopted = next(r for r in GAPFILL_RULE_ORDER if r in set(within["rule"]))
    return sc, adopted, best["rule"]


def distance_relation(ho: pd.DataFrame) -> dict:
    from scipy.stats import spearmanr
    g = ho[ho["rule"].isin(["nearest", "best_r"]) & (ho["twins"] == "allowed")].dropna(subset=["dist_m", "msl_abs_err"])
    if len(g) < 5:
        return dict(rho=np.nan, p=np.nan, n=len(g))
    r = spearmanr(g["dist_m"], g["msl_abs_err"])
    return dict(rho=float(r.statistic), p=float(r.pvalue), n=len(g))


# ──────────────────────────────────────────────────────────────────────────────
# Part 3: the product
# ──────────────────────────────────────────────────────────────────────────────
def _gap_blocks(miss: pd.Series) -> list:
    """Contiguous runs of missing months, each as a DatetimeIndex."""
    blocks, cur = [], []
    for m, v in miss.items():
        if v:
            cur.append(m)
        elif cur:
            blocks.append(pd.DatetimeIndex(cur)); cur = []
    if cur:
        blocks.append(pd.DatetimeIndex(cur))
    return blocks


def reconstruct(W, ref_cols, ext_cols, aud, xy, rule: str, cover: float, product: str):
    """Each contiguous gap of each well is filled as the hold-out test fills a window: the donor must have
    been read through at least `cover` of the gap, and the line is fitted on the months outside it; only the
    months the donor was read are filled. Cluster membership is the committed one (nothing is hidden here).
    `product` is "tested" (cover = GAPFILL_MIN_WINDOW_COVER, the hold-out's own rule) or "partial" (cover =
    GAPFILL_PRODUCT_PARTIAL_COVER, Martin 2026-10-24 23:05; a separately stated rule the hold-out did not test)."""
    mem = membership(W, ref_cols, ext_cols, aud)
    recs, pairs = [], []
    for t in W.columns:
        if W[t].notna().sum() < DONOR_MIN_OVERLAP_MONTHS:
            continue
        for m, v in W[t].dropna().items():
            recs.append(dict(well=t, month=f"{m:%Y-%m}", level_m=v, source="measured", donor="", rule="",
                             product=product, extrapolated=False))
        for blk in _gap_blocks(W[t].isna()):
            fit_mask = pd.Series(~W.index.isin(blk), index=W.index)
            if rule == "cluster_median":
                src = _cluster_median(W, t, mem)
                label, dist = (f"C{mem[t]} median" if t in mem else None), np.nan
                if src is not None and src.reindex(blk).notna().mean() < cover:
                    src = None
            else:
                cands = _candidates(W, t, blk, xy, cover)
                pick = _pick(cands, rule, "excluded", mem, t)
                src = None if pick is None else W[pick["donor"]]
                label, dist = (None, np.nan) if pick is None else (pick["donor"], pick["dist"])
            if src is None:
                pairs.append(dict(well=t, cluster=mem.get(t), gap_start=f"{blk[0]:%Y-%m}", gap_end=f"{blk[-1]:%Y-%m}",
                                  gap_months=len(blk), rule=rule, product=product, donor=None, n_filled=0))
                continue
            tr = _transfer(W[t], src, fit_mask)
            if tr is None:
                continue
            sb = src.reindex(blk)
            fill = (tr["a"] + tr["b"] * sb).dropna()
            ex = ((sb < tr["lo"]) | (sb > tr["hi"]))
            pairs.append(dict(well=t, cluster=mem.get(t), gap_start=f"{blk[0]:%Y-%m}", gap_end=f"{blk[-1]:%Y-%m}",
                              gap_months=len(blk), rule=rule, product=product, donor=label, dist_m=dist, r=tr["r"],
                              slope=tr["b"],
                              intercept=tr["a"], n_overlap=tr["n"], n_filled=len(fill),
                              share_extrapolated=float(ex[fill.index].mean()) if len(fill) else np.nan))
            for m, v in fill.items():
                recs.append(dict(well=t, month=f"{m:%Y-%m}", level_m=v, source="reconstructed", donor=label,
                                 rule=rule, product=product, gap_start=f"{blk[0]:%Y-%m}", extrapolated=bool(ex.loc[m])))
    return pd.DataFrame(recs).sort_values(["well", "month"]), pd.DataFrame(pairs)


# ──────────────────────────────────────────────────────────────────────────────
# Report and figure
# ──────────────────────────────────────────────────────────────────────────────
def report_numbers(cd, sc, adopted, best_rule, dr, pairs, recon, pairs_p, recon_p, ho=None) -> ReportNumbers:
    rr = ReportNumbers()
    for wname, win in windows().items():    # 1.8.0 (D-373): the two hidden stretches, for Paper M's Figure 8 caption
        rr.add(f"gapfill_window_{wname}_first_month", f"{win[0]:%Y-%m-%d}", unit="date",
               note=f"first month of the {wname} hold-out window ({GAPFILL_HOLDOUT_MONTHS} months)")
        rr.add(f"gapfill_window_{wname}_last_month", f"{win[-1]:%Y-%m-%d}", unit="date",
               note=f"last month of the {wname} hold-out window")
    if cd:
        for k in ("k", "n_scored", "ari", "p", "pair_share", "n_pairs", "control_ari", "sens_ari_censored_kept",
                  "sens_ari_low_censored", "sens_n_low_censored", "martin_similar_one_cluster", "martin_similar_n"):
            rr.add(f"gapfill_ccw_{k}", cd[k], unit="" if k in ("ari", "pair_share", "control_ari", "sens_ari_censored_kept",
                                                            "sens_ari_low_censored") else ("p" if k == "p" else "count"),
                   note=f"CCW wells, {cd['span']}, clustered as Script 02 and compared with the modern clusters (D-275)")
        rr.add("gapfill_ccw_pair_share_threshold", float(GAPFILL_DURABLE_PAIR_SHARE), unit="fraction",
               note="GAPFILL_DURABLE_PAIR_SHARE: the pair share the durability rule requires (D-275)")
        rr.add("gapfill_ccw_durable", "durable" if cd["durable"] else "not shown", unit="text",
               note="the rule fixed before the run: p < E8E_P and pair share >= GAPFILL_DURABLE_PAIR_SHARE (D-275)")
    for r in sc.itertuples():
        key = f"gapfill_{r.window}_{r.rule}_{r.twins}"
        rr.add(f"{key}_msl_abs_err_median", r.msl_abs_err_median, note=f"median |MSL error|, {r.n_scored} targets (D-275)")
        rr.add(f"{key}_msl_ci_hi", r.msl_ci_hi, note="bootstrap 95% upper (D-275)")
        rr.add(f"{key}_msl_ci_lo", r.msl_ci_lo, note="bootstrap 95% lower (D-275)")
        rr.add(f"{key}_rmse_median", r.rmse_median, note="median monthly RMSE (D-275)")
        rr.add(f"{key}_bias_median", r.bias_median, note="median monthly bias (D-275)")
        rr.add(f"{key}_n", r.n_scored, unit="wells", note="targets scored (D-275)")
        if pd.notna(r.same_cluster_share):
            rr.add(f"{key}_same_cluster_share", r.same_cluster_share, unit="fraction",
                   note="share of chosen donors in the target's cluster (D-275)")
    rr.add("gapfill_adopted_rule", adopted, unit="text", note="adopted by the rule fixed before the run (D-275)")
    # 1.1.0: the adopted rule's error as a share of Model A's, per window (twins excluded), so
    # "less than half as much" and its early/late comparison bind to a committed value.
    ex = sc[sc["twins"] == "excluded"].set_index(["window", "rule"])["msl_abs_err_median"]
    # 1.2.0 (D-332): the same against Model B, the SSM the project now uses.
    for w in ("pooled", "early", "late"):
        for form in ("model_b", "model_a"):
            a, m = ex.get((w, adopted), np.nan), ex.get((w, f"ssm_{form}"), np.nan)
            if pd.notna(a) and pd.notna(m) and m > 0:
                rr.add(f"gapfill_{w}_adopted_to_{form}_msl_err_ratio", float(a / m), unit="ratio",
                       note=f"median |MSL error|, {adopted} over ssm_{form}, twins excluded (D-275)")
    rr.add("gapfill_best_rule", best_rule, unit="text", note="lowest pooled median |MSL error| (D-275)")
    rr.add("gapfill_distance_rho", dr["rho"], unit="rho", note=f"Spearman, |MSL error| against donor distance, n {dr['n']} (D-275)")
    rr.add("gapfill_distance_p", dr["p"], unit="p", note="(D-275)")
    rr.add("gapfill_distance_n", float(dr["n"]), unit="misses",   # 1.12.0 (D-389)
           note="misses the donor-distance Spearman rho is taken over: nearest-well and best-correlated methods, "
                "both stretches, twins allowed (D-275)")
    # 1.9.0 (Martin 2026-12-20, Gemini on Paper M Figure 8b): the far donors -- more than 1 km from their target --
    # per rule, and how many of them fall in the early window, for the caption
    _far = pd.DataFrame(columns=["rule", "window"]) if ho is None else ho[ho["rule"].isin(["nearest", "best_r"]) & (ho["twins"] == "allowed") & (ho["dist_m"] > 1000.0)]
    for _rule in ("nearest", "best_r"):
        _f = _far[_far["rule"] == _rule]
        rr.add(f"gapfill_n_dist_over_1km_{_rule}", float(len(_f)), unit="targets",
               note=f"{_rule}, neighbours allowed: targets whose donor is more than 1 km away (Figure 51_10b)")
        rr.add(f"gapfill_n_dist_over_1km_{_rule}_early", float((_f["window"] == "early").sum()), unit="targets",
               note=f"{_rule}: of those, in the early window")
    # 1.11.0 (coordinator, Gemini review of the JoH version, item B3): Figure 51_10a's bars are medians over DIFFERENT
    # wells (early stretch: 19 nearest, 23 best-correlated, 10 model). The paired medians, over the wells every rule in
    # a set scored (neighbours under DONOR_TWIN_EXCLUDE_M left out), so a caption can compare like with like.
    if ho is not None and len(ho):
        _ex = ho[ho["twins"] == "excluded"]
        for _set, _rules in (("donor", ("nearest", "best_r")), ("all", ("nearest", "best_r", "ssm_model_b", "ssm_model_a"))):
            for _w in ("early", "late", "pooled"):
                _h = _ex if _w == "pooled" else _ex[_ex["window"] == _w]
                _p = _h.pivot_table(index=["window", "target"], columns="rule", values="msl_abs_err")
                _p = _p.reindex(columns=list(_rules)).dropna()
                rr.add(f"gapfill_{_w}_paired_{_set}_n", float(len(_p)), unit="wells",
                       note=f"{_w}: targets scored by every rule of {'/'.join(_rules)}, neighbours under DONOR_TWIN_EXCLUDE_M left out (51_03)")
                for _r in _rules:
                    rr.add(f"gapfill_{_w}_paired_{_set}_{_r}_msl_abs_err_median",
                           float(_p[_r].median()) if len(_p) else np.nan,
                           note=f"{_w}: median |MSL error| of {_r} over those same targets (51_03)")
    # 1.14.0 (D-392 (2)): the hold-out medians over the targets in the open set (additive; no bootstrap, no rule change)
    if ho is not None and len(ho):
        # 1.15.0: and over Paper M's two forest sets, ten main-forest wells and five coastal (D-393)
        for _S, _o43 in ((OPEN_SET_NAME, set(open_set_wells())), ("mainforest10", set(WELLSET_MAIN_FOREST_10)),
                         ("coastalforest5", set(WELLSET_COASTAL_FOREST))):
            h43 = ho[ho["target"].astype(str).map(normalize_well_name).isin(_o43)]
            _g43 = list(h43.groupby(["window", "rule", "twins"])) + \
                [(("pooled", r_, tw_), g_) for (r_, tw_), g_ in h43.groupby(["rule", "twins"])]
            for (wname, rule, twins), g_ in _g43:
                x = g_["msl_abs_err"].dropna()
                key = f"gapfill_{wname}_{rule}_{twins}"
                rr.add(f"{key}_msl_abs_err_median_{_S}", float(x.median()) if len(x) else np.nan,
                       note=f"median |MSL error|, {len(x)} targets in the set {_S} (D-392; D-275)")
                rr.add(f"{key}_n_{_S}", int(len(x)), unit="wells", note=f"targets of the set {_S} scored (D-392)")
            _ex = h43[h43["twins"] == "excluded"]
            for _set, _rules in (("donor", ("nearest", "best_r")), ("all", ("nearest", "best_r", "ssm_model_b", "ssm_model_a"))):
                for _w in ("early", "late", "pooled"):
                    _h = _ex if _w == "pooled" else _ex[_ex["window"] == _w]
                    _p = _h.pivot_table(index=["window", "target"], columns="rule", values="msl_abs_err")
                    _p = _p.reindex(columns=list(_rules)).dropna()
                    rr.add(f"gapfill_{_w}_paired_{_set}_n_{_S}", float(len(_p)), unit="wells",
                           note=f"{_w}: {_S} targets scored by every rule of {'/'.join(_rules)}, neighbours under "
                                f"DONOR_TWIN_EXCLUDE_M left out (51_03; D-392)")
                    for _r in _rules:
                        rr.add(f"gapfill_{_w}_paired_{_set}_{_r}_msl_abs_err_median_{_S}",
                               float(_p[_r].median()) if len(_p) else np.nan,
                               note=f"{_w}: median |MSL error| of {_r} over those same {_S} targets (51_03; D-392)")
    rr.add("gapfill_wells_filled", int(pairs[pairs["n_filled"] > 0]["well"].nunique()) if len(pairs) else 0, unit="wells",
           note="wells with at least one month filled (D-275)")
    rr.add("gapfill_gaps_unfilled", int((pairs["n_filled"] == 0).sum()) if len(pairs) else 0, unit="gaps",
           note="gaps with no qualifying donor, left empty (D-275)")
    rr.add("gapfill_months_filled", int((recon["source"] == "reconstructed").sum()) if len(recon) else 0,
           unit="months", note="(D-275)")
    rr.add("gapfill_partial_wells_filled", int(pairs_p[pairs_p["n_filled"] > 0]["well"].nunique()) if len(pairs_p) else 0,
           unit="wells", note="partial product: donor read in at least GAPFILL_PRODUCT_PARTIAL_COVER of the gap; untested (D-275)")
    rr.add("gapfill_partial_months_filled", int((recon_p["source"] == "reconstructed").sum()) if len(recon_p) else 0,
           unit="months", note="partial product (D-275)")
    rr.add("gapfill_partial_gaps_unfilled", int((pairs_p["n_filled"] == 0).sum()) if len(pairs_p) else 0, unit="gaps",
           note="partial product (D-275)")
    rr.add("gapfill_share_extrapolated_median", float(pairs["share_extrapolated"].median()) if len(pairs) else np.nan,
           unit="fraction", note="median over filled wells of the share of filled months outside the fitted range (D-275)")
    return rr


# 1.13.0: in 51_10 the log axis floor is the smallest miss drawn divided by this, so the count under each bar (at 2 %
# of the axis height) sits below every point: 2.5 leaves about 0.4 of a decade, several label heights.
PAPER_N_LABEL_CLEARANCE = 2.5


def plot(ho, cdt, cd, rules=None, out=None, panel_c=True, paper=False) -> None:
    """1.7.0 (D-362): rules / out / panel_c let the same figure be drawn without the cluster rules or panel (c).
    1.8.1 (Martin 2026-12-10, Paper M Figure 8: "it's in millimeters. I think it would be better in centimeters"):
    paper=True draws the errors in cm on plain-number log axes, names the windows by their dates either side of 2018
    and the model rule as D-342 does (fitted-floor model). 51_07 is unchanged."""
    rules = FIG_RULES if rules is None else rules
    out = OUT_51_FIG if out is None else out
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update(MPL_DEFAULTS)
    if panel_c:
        fig, ax = plt.subplots(1, 3, figsize=(14, 4.8), dpi=160, gridspec_kw={"width_ratios": [1.6, 1, 0.9]})
    else:
        fig, ax = plt.subplots(1, 2, figsize=(10, 4.8), dpi=160, gridspec_kw={"width_ratios": [1.3, 1]})
    import matplotlib.ticker as mticker
    k_, u_ = (100, "cm") if paper else (1000, "mm")
    wlab = {}
    for wname, win in windows().items():
        wlab[wname] = (f"{'before' if win[-1] < pd.Timestamp(MODEL_AB_SPLIT_DATE) else 'after'} "
                       f"{pd.Timestamp(MODEL_AB_SPLIT_DATE):%Y} ({win[0]:%b %Y} to {win[-1]:%b %Y})") if paper else f"{wname} window"
    rlab = (lambda r: {"ssm_model_b": "fitted-level model", "best_r": "best-correlated well",
                       "nearest": "nearest well",
                       "ssm_model_a": f"fixed-floor model ({DRAINAGE_DATUM:.1f} m)"}.get(r, r.replace("_", " "))) \
        if paper else (lambda r: {"ssm_model_b": "fitted-level (SSM)",          # 1.10.2 (T-229, D-342)
                                  "ssm_model_a": "fixed-floor (SSM)"}.get(r, r.replace("_", " ")))

    def _plain(axis, log=True):
        if paper:
            if log:
                axis.set_major_locator(mticker.FixedLocator([0.5, 1, 2, 5, 10, 20, 50]))
                axis.set_minor_formatter(mticker.NullFormatter())
            axis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{v:g}"))
    a = ax[0]
    h = ho[ho["twins"] == "excluded"]
    for j, (wname, col) in enumerate((("early", "#b2182b"), ("late", "#2166ac"))):
        for i, rule in enumerate(rules):
            v = h[(h["window"] == wname) & (h["rule"] == rule)]["msl_abs_err"].dropna() * k_
            x = i + (j - 0.5) * 0.3
            a.plot(np.full(len(v), x), v, "o", ms=2.5, color=col, alpha=0.4)
            if len(v):
                a.plot([x - 0.12, x + 0.12], [v.median()] * 2, color=col, lw=2,
                       label=wlab[wname] if i == 0 else None)
            if paper:   # 1.9.0: the number of wells scored under each bar
                a.text(x, 0.02, f"{len(v)}", transform=a.get_xaxis_transform(), ha="center", va="bottom",
                       fontsize=6.5, color=col)
    a.set_xticks(range(len(rules)))
    a.set_xticklabels([rlab(r) for r in rules], rotation=20, ha="right", fontsize=7)
    a.set_ylabel(f"held-out spring level (MSL) error, |{u_}|" if not paper else f"absolute miss in the spring level ({u_})")
    a.set_yscale("log")
    _plain(a.yaxis)
    if paper:   # 1.13.0 (D-389, review of v1_19 item 4c): the counts sat on the lowest point; the floor drops below it
        _all = h[h["rule"].isin(rules)]["msl_abs_err"].dropna() * k_
        _all = _all[_all > 0]
        if len(_all):
            a.set_ylim(bottom=float(_all.min()) / PAPER_N_LABEL_CLEARANCE)
    a.set_title("(a) each rule, both windows, twins excluded; bars are medians" if not paper else
                f"(a) each method; bars are medians, n under each; neighbours under {DONOR_TWIN_EXCLUDE_M:g} m left out",
                loc="left", fontsize=8)
    a.legend(fontsize=7)
    a = ax[1]
    g = ho[ho["rule"].isin(["nearest", "best_r"]) & (ho["twins"] == "allowed")].dropna(subset=["dist_m", "msl_abs_err"])
    for rule, mk in (("nearest", "o"), ("best_r", "s")):
        s = g[g["rule"] == rule]
        a.plot(s["dist_m"], s["msl_abs_err"] * k_, mk, ms=3, alpha=0.6, label=rlab(rule))
    a.axvline(DONOR_TWIN_EXCLUDE_M, color="0.6", lw=0.7, ls="--")
    if paper:   # 1.9.0: the neighbours (a) leaves out, shown for context only
        a.axvspan(max(float(g["dist_m"].min()) * 0.8, 0.1), DONOR_TWIN_EXCLUDE_M, color="0.92", zorder=0, lw=0)
        a.text(0.02, 0.97, f"under {DONOR_TWIN_EXCLUDE_M:g} m: context only,\nleft out of (a)", transform=a.transAxes,
               ha="left", va="top", fontsize=6.5, color="0.35")
    a.set_xscale("log")
    a.set_xlabel("donor distance (m)" if not paper else "distance to the neighbour (m)")
    a.set_ylabel(f"|MSL error| ({u_})" if not paper else f"absolute miss in the spring level ({u_})")
    if paper:
        a.xaxis.set_major_locator(mticker.FixedLocator([1, 10, 100, 1000]))
    _plain(a.xaxis, log=False); _plain(a.yaxis, log=False)
    a.set_title("(b) error against donor distance" if not paper else "(b) the miss against the distance to the neighbour",
                loc="left", fontsize=8)
    a.legend(fontsize=7)
    if not panel_c:
        fig.tight_layout()
        fig.savefig(out, dpi=160)
        from utils.render_utils import balance_level_names   # 1.15.0: Paper M's copy
        balance_level_names(fig)
        for a_ in fig.axes:                              # the tick labels carry the names too
            if any("floor model" in t_.get_text() for t_ in a_.get_xticklabels()):
                a_.set_xticks(a_.get_xticks(), [t_.get_text().replace("fitted-floor", "fitted-level") for t_ in a_.get_xticklabels()], rotation=20, ha="right")
        fig.savefig(out.with_name(f"{out.stem}_open43{out.suffix}"), dpi=160)
        from utils.render_utils import balance_level_names   # 1.15.0: Paper M's copy
        balance_level_names(fig)
        for a_ in fig.axes:                              # the tick labels carry the names too
            if any("floor model" in t_.get_text() for t_ in a_.get_xticklabels()):
                a_.set_xticks(a_.get_xticks(), [t_.get_text().replace("fitted-floor", "fitted-level") for t_ in a_.get_xticklabels()], rotation=20, ha="right")
        fig.savefig(out.with_name(f"{out.stem}_open43{out.suffix}"), dpi=160)
        plt.close(fig)
        saved(out.name)
        return
    a = ax[2]
    if cdt is not None:
        s = cdt[cdt["modern_cluster"].notna()]
        ct = pd.crosstab(s["modern_cluster"].astype(int), s["ccw_cluster"].astype(int))
        a.imshow(ct.values, cmap="Greys", aspect="auto", vmin=0, vmax=max(2 * ct.values.max(), 1))
        # 1.4.0 (Martin 2026-11-24, Paper 1 review): the cells name their wells; the grey carries the count, kept light
        # (vmax at twice the largest count) so the names stay legible
        names = s.assign(mc=s["modern_cluster"].astype(int), gc=s["ccw_cluster"].astype(int)) \
                 .groupby(["mc", "gc"])["well"].apply(lambda w: "\n".join(sorted(str(x).upper() for x in w)))
        for (i, j), v in np.ndenumerate(ct.values):
            if v:
                a.text(j, i, names.get((ct.index[i], ct.columns[j]), str(v)), ha="center", va="center",
                       fontsize=6.5, color="k", linespacing=1.1)
        a.set_yticks(range(len(ct.index)))
        a.set_yticklabels([HYDRO_CLUSTER_LABELS.get(int(c), f"C{c}") for c in ct.index], fontsize=7)   # 1.6.0
        a.set_xticks(range(len(ct.columns)))
        a.set_xticklabels([f"G{c}" for c in ct.columns], fontsize=7)
        a.set_xlabel("1989-96 group (Ward, sqrt(2(1 - r)))")
        a.set_title(f"(c) CCW wells: ARI {cd['ari']:.2f}, p {cd['p']:.3f}", loc="left", fontsize=8)
    else:
        a.axis("off")
    fig.tight_layout()
    fig.savefig(out, dpi=160)
    if out.name in ("51_10_gap_fill_nearest.png", "51_11_gap_fill_example.png"):   # 1.15.0: Paper M's copy
        from utils.render_utils import balance_level_names
        balance_level_names(fig)
        for a_ in fig.axes:
            a_.set_title(a_.get_title(loc="left").split(" (median of the stretch")[0], loc="left", fontsize=a_._left_title.get_fontsize())
        fig.savefig(out.with_name(f"{out.stem}_open43{out.suffix}"), dpi=160)
    plt.close(fig)
    saved(out.name)


# ──────────────────────────────────────────────────────────────────────────────
# 1.10.0: a worked example of a filled record (Martin, Paper M review, Section 3.6)
# ──────────────────────────────────────────────────────────────────────────────
EXAMPLE_RULES = ("nearest", "best_r", "ssm_model_b")
EXAMPLE_PAD_MONTHS = 18          # context drawn either side of the hidden stretch (figure only)


def _example_fill(W, cl, win, row) -> pd.Series | None:
    """Rebuild one hold-out fill exactly as holdout() made it: a donor rule from its stored line, the fitted-floor
    model (ssm_model_b) refitted outside the window and run freely through it. Nothing here feeds a score."""
    t = row["target"]
    if row["rule"] in DONOR_RULES:
        return row["intercept"] + row["slope"] * W[row["donor"]].reindex(win)
    fit_mask = pd.Series(~W.index.isin(win), index=W.index)
    f = fit_ssm(W[t].where(fit_mask), cl, intercept=True, start=RECORD_FIT_START)
    before = W[t].loc[:win[0]].iloc[:-1].dropna()
    if f is None or before.empty or before.index[-1] != win[0] - pd.DateOffset(months=1):
        return None
    c = cl.reindex(win)
    if c.isna().any().any():
        return None
    return pd.Series(simulate_ssm(float(before.iloc[-1]), c["P_m"].values, c["PET"].values, f["beta_1_recharge"],
                                  f["beta_2_atmospheric_draw"], f["beta_3_drainage"],
                                  alpha=float(f.get("alpha", 0.0) or 0.0)), index=win)


def _spring_means(obs: pd.Series, rec: pd.Series) -> pd.DataFrame:
    """Per hidden year, the spring mean of the observed level and of a fill, on the months _season_errors scores."""
    both = pd.DataFrame({"o": obs, "r": rec}).dropna()
    sp = both[both.index.month.isin(MSL_SPRING_MONTHS)]
    g = sp.groupby(sp.index.year)
    ok = g.size() >= MSL_MIN_MONTHS_PER_SPRING
    out = pd.DataFrame({"observed": g["o"].mean(), "filled": g["r"].mean(),
                        "mid": g.apply(lambda d: d.index.mean())})[ok]
    return out


def gap_fill_example(W, cl, ho) -> tuple[pd.DataFrame, dict]:
    """One target per hold-out window, chosen by a rule stated here: among the window's targets scored by all three
    methods drawn (nearest well, best-correlated well, fitted-floor model; neighbours under DONOR_TWIN_EXCLUDE_M left
    out, as the headline), the one whose nearest-well spring miss lies closest to the median nearest-well miss of
    every target scored in that window; ties go to the well with the longest read record. Returns the monthly
    series and spring means (CSV) and, per window, what a caption quotes."""
    h = ho[ho["twins"] == "excluded"]
    rows, meta = [], {}
    for wname, win in windows().items():
        hw = h[h["window"] == wname]
        near = hw[hw["rule"] == "nearest"].dropna(subset=["msl_abs_err"]).set_index("target")
        med = float(near["msl_abs_err"].median())
        scored = {t for t in near.index
                  if all(hw[(hw["target"] == t) & (hw["rule"] == r)]["msl_abs_err"].notna().any() for r in EXAMPLE_RULES)}
        cand = near.loc[sorted(scored)].assign(_d=lambda x: (x["msl_abs_err"] - med).abs(),
                                              _n=lambda x: [int(W[t].notna().sum()) for t in x.index])
        cand = cand.sort_values(["_d", "_n"], ascending=[True, False], kind="mergesort")
        t = cand.index[0]
        obs = W[t].reindex(win)
        fills, info_ = {}, {}
        for rule in EXAMPLE_RULES:
            r = hw[(hw["target"] == t) & (hw["rule"] == rule)].iloc[0]
            rec = _example_fill(W, cl, win, r)
            chk = _season_errors(obs, rec)["msl_abs_err"]
            if not np.isclose(chk, r["msl_abs_err"], rtol=0, atol=1e-12):
                warn(f"example {wname} {t} {rule}: rebuilt spring miss {chk:.6f} differs from the hold-out's "
                     f"{r['msl_abs_err']:.6f}")
            fills[rule], info_[rule] = rec, r
        sp = _spring_means(obs, fills["nearest"])
        lo = max(win[0] - pd.DateOffset(months=EXAMPLE_PAD_MONTHS), W.index[0])
        hi = min(win[-1] + pd.DateOffset(months=EXAMPLE_PAD_MONTHS), W.index[-1])
        months = W.loc[lo:hi].index
        for m in months:
            hid = m in win
            rows.append(dict(window=wname, record="month", target=t, month=f"{m:%Y-%m}",
                             observed_m=W.at[m, t], hidden=hid,
                             fill_nearest_m=fills["nearest"].get(m, np.nan) if hid else np.nan,
                             fill_best_r_m=fills["best_r"].get(m, np.nan) if hid else np.nan,
                             fill_model_b_m=fills["ssm_model_b"].get(m, np.nan) if hid else np.nan))
        for y, s in sp.iterrows():
            rows.append(dict(window=wname, record="spring_mean", target=t, month=f"{s['mid']:%Y-%m}",
                             spring_year=int(y), observed_m=s["observed"], hidden=True, fill_nearest_m=s["filled"],
                             spring_miss_m=s["filled"] - s["observed"]))
        n_, b_ = info_["nearest"], info_["best_r"]
        meta[wname] = dict(target=t, donor_nearest=n_["donor"], dist_nearest=float(n_["dist_m"]), r_nearest=float(n_["r"]),
                           donor_best_r=b_["donor"], dist_best_r=float(b_["dist_m"]), r_best_r=float(b_["r"]),
                           miss_nearest=float(n_["msl_abs_err"]), miss_best_r=float(b_["msl_abs_err"]),
                           miss_model_b=float(info_["ssm_model_b"]["msl_abs_err"]), median_nearest=med,
                           n_targets=int(len(near)), n_candidates=int(len(cand)),
                           n_hidden_read=int(obs.notna().sum()), n_springs=int(len(sp)),
                           n_hidden_filled=int((obs.notna() & fills["nearest"].notna()).sum()),
                           spring_max_abs_miss=float((sp["filled"] - sp["observed"]).abs().max()),
                           n_read=int(W[t].notna().sum()), win=win, lo=lo, hi=hi)
        info(f"example, {wname} window: {t.upper()} from {str(n_['donor']).upper()} ({n_['dist_m']:.0f} m, r {n_['r']:.3f}), "
             f"spring miss {n_['msl_abs_err'] * 1000:.1f} mm against the window median {med * 1000:.1f} mm "
             f"({len(cand)} of {len(near)} targets scored by all three methods)")
    df = pd.DataFrame(rows)
    df["spring_year"] = df["spring_year"].astype("Int64")
    df = df[["window", "record", "target", "month", "spring_year", "observed_m", "hidden", "fill_nearest_m",
             "fill_best_r_m", "fill_model_b_m", "spring_miss_m"]]
    for wname, m in meta.items():    # the donors and scores, repeated on every row of the window, so the CSV stands alone
        for k in ("donor_nearest", "dist_nearest", "r_nearest", "donor_best_r", "dist_best_r", "r_best_r",
                  "miss_nearest", "miss_best_r", "miss_model_b", "median_nearest"):
            df.loc[df["window"] == wname, k] = m[k]
    return df, meta


def example_report_numbers(rr: ReportNumbers, meta: dict) -> None:
    """Report keys for the worked example (Figure 51_11), in the gapfill_ key style; well ids as text keys, as
    gapfill_adopted_rule is."""
    rule_note = ("the target, among those scored by all three methods with neighbours under "
                 f"{DONOR_TWIN_EXCLUDE_M:g} m left out, whose nearest-well spring miss lies closest to the window's "
                 "median; ties to the longest read record (Figure 51_11)")
    for w, m in meta.items():
        k = f"gapfill_example_{w}"
        rr.add(f"{k}_target", m["target"].upper(), unit="text", note=f"{w} window: {rule_note}")
        rr.add(f"{k}_donor_nearest", str(m["donor_nearest"]).upper(), unit="text", note="its nearest well with r >= DONOR_MIN_R")
        rr.add(f"{k}_donor_best_r", str(m["donor_best_r"]).upper(), unit="text", note="its best-correlated well")
        rr.add(f"{k}_dist_m_nearest", m["dist_nearest"], unit="m", note="distance from the target to its nearest-well donor")
        rr.add(f"{k}_r_nearest", m["r_nearest"], unit="r", note="Pearson r, target and nearest-well donor, months outside the window")
        rr.add(f"{k}_dist_m_best_r", m["dist_best_r"], unit="m", note="distance from the target to its best-correlated donor")
        rr.add(f"{k}_r_best_r", m["r_best_r"], unit="r", note="Pearson r, target and best-correlated donor, months outside the window")
        rr.add(f"{k}_msl_abs_err_nearest", m["miss_nearest"], note="the target's |spring level error|, nearest well (51_03)")
        rr.add(f"{k}_msl_abs_err_best_r", m["miss_best_r"], note="the target's |spring level error|, best-correlated well (51_03)")
        rr.add(f"{k}_msl_abs_err_model_b", m["miss_model_b"], note="the target's |spring level error|, fitted-floor model on the weather (51_03)")
        rr.add(f"{k}_spring_max_abs_err_nearest", m["spring_max_abs_miss"], note="the largest single hidden spring's |error|, nearest well")
        rr.add(f"{k}_n_hidden_months_read", float(m["n_hidden_read"]), unit="months", note="months of the hidden window the target was read")
        rr.add(f"{k}_n_hidden_months_filled", float(m["n_hidden_filled"]), unit="months",
               note="hidden months read and filled from the nearest well (its donor read too); 51_03 n_months")
        rr.add(f"{k}_n_springs", float(m["n_springs"]), unit="springs", note="hidden springs scored")
        rr.add(f"{k}_n_candidates", float(m["n_candidates"]), unit="wells", note="targets scored by all three methods (the rule's pool)")
        rr.add(f"{k}_n_targets", float(m["n_targets"]), unit="wells", note="targets scored by the nearest well (the median's pool)")


def plot_example(meta: dict, df: pd.DataFrame, out=None) -> None:
    out = paths.OUT_51_FIG_EXAMPLE if out is None else out
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates
    plt.rcParams.update(MPL_DEFAULTS)
    c_near, c_best, c_model = "#1f77b4", "#ff7f0e", "#1f7a4d"    # panel (b) of 51_10 draws nearest / best_r in C0 / C1
    fig, axes = plt.subplots(2, 1, figsize=(10, 7.6), dpi=160)
    split = pd.Timestamp(MODEL_AB_SPLIT_DATE)
    for a, (letter, (w, m)) in zip(axes, zip("ab", meta.items())):
        d = df[(df["window"] == w) & (df["record"] == "month")].assign(_m=lambda x: pd.to_datetime(x["month"]))
        s = df[(df["window"] == w) & (df["record"] == "spring_mean")].assign(_m=lambda x: pd.to_datetime(x["month"]))
        win = m["win"]
        a.axvspan(win[0] - pd.Timedelta(days=15), win[-1] + pd.Timedelta(days=15), color="0.92", lw=0, zorder=0,
                  label="hidden months")
        a.plot(d["_m"], d["observed_m"], "-", color="k", lw=1.1, marker="o", ms=1.8, zorder=3, label="observed level")
        h = d[d["hidden"]]
        same = str(m["donor_best_r"]) == str(m["donor_nearest"])
        a.plot(h["_m"], h["fill_model_b_m"], "-", color=c_model, lw=1.2, zorder=4,
               label="fitted-level model, run on the weather")
        a.plot(h["_m"], h["fill_best_r_m"], "--", color=c_best, lw=1.3, zorder=5,
               label=f"best-correlated well ({str(m['donor_best_r']).upper()}"
                     + (", the same well)" if same else f", {m['dist_best_r']:.0f} m)"))
        a.plot(h["_m"], h["fill_nearest_m"], "-", color=c_near, lw=1.4, zorder=6,
               label=f"nearest well ({str(m['donor_nearest']).upper()}, {m['dist_nearest']:.0f} m)")
        for _, r in s.iterrows():
            a.plot([r["_m"]] * 2, [r["observed_m"], r["fill_nearest_m"]], color="0.3", lw=0.8, zorder=7)
        a.plot(s["_m"], s["observed_m"], "o", ms=6.5, mfc="white", mec="k", mew=1.3, zorder=8,
               label="spring level, observed")
        a.plot(s["_m"], s["fill_nearest_m"], "D", ms=5, color=c_near, mec="white", mew=0.6, zorder=9,
               label="spring level, from the nearest well")
        a.set_xlim(m["lo"] - pd.Timedelta(days=20), m["hi"] + pd.Timedelta(days=20))
        a.xaxis.set_major_locator(mdates.YearLocator())
        a.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
        a.tick_params(labelsize=8)
        a.set_ylabel("water table (m; 0 = ground)", fontsize=8.5)
        side = "before" if win[-1] < split else "after"
        a.set_title(f"({letter}) {side} {split:%Y}, hidden {win[0]:%b %Y} to {win[-1]:%b %Y}: "
                    f"{m['target'].upper()} filled from {str(m['donor_nearest']).upper()}, {m['dist_nearest']:.0f} m away, "
                    f"r = {m['r_nearest']:.3f}; spring miss {m['miss_nearest']:.3f} m "
                    f"(median of the stretch {m['median_nearest']:.3f} m)", loc="left", fontsize=8.5)
        hd, lb = a.get_legend_handles_labels()
        order = [0, 1, 4, 3, 2, 5, 6]      # hidden, observed, nearest, best-correlated, model, the two spring marks
        a.legend([hd[i] for i in order], [lb[i] for i in order], fontsize=7, loc="upper left",
                 bbox_to_anchor=(1.005, 1.0), frameon=False, borderaxespad=0)
    fig.tight_layout()
    fig.savefig(out, dpi=160)
    if out.name in ("51_10_gap_fill_nearest.png", "51_11_gap_fill_example.png"):   # 1.15.0: Paper M's copy
        from utils.render_utils import balance_level_names
        balance_level_names(fig)
        for a_ in fig.axes:
            a_.set_title(a_.get_title(loc="left").split(" (median of the stretch")[0], loc="left", fontsize=a_._left_title.get_fontsize())
        fig.savefig(out.with_name(f"{out.stem}_open43{out.suffix}"), dpi=160)
    plt.close(fig)
    saved(out.name)


def main(no_fig: bool = False) -> int:
    banner("51", "Filling gaps in the record from cluster-mates", version=__version__)
    DIR_51.mkdir(parents=True, exist_ok=True)
    phase(1, "Inputs")
    W, ref_cols, ext_cols, aud, xy, cl = load_inputs()
    info(f"{len(ref_cols)} reference and {len(ext_cols)} extended wells, {W.index[0]:%Y-%m} to {W.index[-1]:%Y-%m}")

    phase(2, "The CCW wells, 1989-96 against the modern clusters")
    cdt, groups, cd = cross_decade(aud, W)
    if cd:
        step(f"{cd['n_scored']} wells, k {cd['k']}: ARI {cd['ari']:.3f} (p {cd['p']:.4f}); "
             f"same-cluster pairs kept together {cd['pair_share']:.2f} of {cd['n_pairs']}")
        step(f"Martin's 'similar' charts within one modern cluster: {cd['martin_similar_one_cluster']} of {cd['martin_similar_n']}")
        step(f"control (outside the rule): the same wells on their modern record ({cd['control_span']}), "
             f"ARI {cd['control_ari']:.3f}")
        step(f"sensitivity (outside the rule): pipe-base readings kept, ARI {cd['sens_ari_censored_kept']:.3f}; "
             f"the {cd['sens_n_low_censored']} least-censored wells only, ARI {cd['sens_ari_low_censored']:.3f}")
        result("cross-decade grouping", "durable" if cd["durable"] else "not shown")
        cdt.to_csv(OUT_51_CCW_CROSS, index=False); saved(OUT_51_CCW_CROSS.name)
        groups.to_csv(OUT_51_CCW_MARTIN, index=False); saved(OUT_51_CCW_MARTIN.name)
    else:
        warn("CCW files absent: Part 1 skipped")

    phase(3, "The hold-out test")
    ho = holdout(W, ref_cols, ext_cols, aud, xy, cl)
    sc, adopted, best_rule = scores(ho)
    for r in sc[(sc["window"] == "pooled") & (sc["twins"] == "excluded")].itertuples():
        step(f"{r.rule:16s} median |MSL error| {r.msl_abs_err_median * 1000:6.1f} mm "
             f"[{r.msl_ci_lo * 1000:.1f}, {r.msl_ci_hi * 1000:.1f}], n {r.n_scored}")
    dr = distance_relation(ho)
    step(f"error against donor distance: Spearman {dr['rho']:+.3f} (p {dr['p']:.4f}, n {dr['n']})")
    result("adopted rule", f"{adopted} (lowest: {best_rule})")
    ho.to_csv(OUT_51_HOLDOUT, index=False); saved(f"{OUT_51_HOLDOUT.name} ({len(ho)} rows)")
    sc.to_csv(OUT_51_SCORES, index=False); saved(f"{OUT_51_SCORES.name} ({len(sc)} rows)")

    phase(4, "The products: every well's gaps filled by the adopted rule")
    recon, pairs = reconstruct(W, ref_cols, ext_cols, aud, xy, adopted, GAPFILL_MIN_WINDOW_COVER, "tested")
    recon_p, pairs_p = reconstruct(W, ref_cols, ext_cols, aud, xy, adopted, GAPFILL_PRODUCT_PARTIAL_COVER, "partial")
    # The partial product is the tested product PLUS half-cover fills of the gaps the tested rule left empty;
    # it never replaces a tested fill (a lower cover can make a different, less complete donor the nearest).
    tested_filled = set(zip(pairs.loc[pairs["n_filled"] > 0, "well"], pairs.loc[pairs["n_filled"] > 0, "gap_start"]))
    keep_p = ~pd.Series(list(zip(pairs_p["well"], pairs_p["gap_start"]))).isin(tested_filled).values
    pairs_p = pd.concat([pairs[pairs["n_filled"] > 0], pairs_p[keep_p]], ignore_index=True)
    add = recon_p[(recon_p["source"] == "reconstructed")
                  & ~pd.Series(list(zip(recon_p["well"], recon_p["gap_start"]))).isin(tested_filled).values]
    recon_p = pd.concat([recon, add], ignore_index=True).sort_values(["well", "month"])
    for rc in (recon, recon_p):
        rc.loc[rc["source"] == "measured", "product"] = "measured"
    for lab, rc, pr in (("tested", recon, pairs), ("partial", recon_p, pairs_p)):
        step(f"{lab}: {pr[pr['n_filled'] > 0]['well'].nunique()} wells, {int((rc['source'] == 'reconstructed').sum())} "
             f"months filled, {int((pr['n_filled'] == 0).sum())} gaps left empty")
    recon.to_csv(OUT_51_RECON, index=False); saved(f"{OUT_51_RECON.name} ({len(recon)} rows)")
    pairs.to_csv(OUT_51_PAIRS, index=False); saved(f"{OUT_51_PAIRS.name} ({len(pairs)} rows)")
    recon_p.to_csv(OUT_51_RECON_PARTIAL, index=False); saved(f"{OUT_51_RECON_PARTIAL.name} ({len(recon_p)} rows)")
    pairs_p.to_csv(OUT_51_PAIRS_PARTIAL, index=False); saved(f"{OUT_51_PAIRS_PARTIAL.name} ({len(pairs_p)} rows)")

    # 1.7.0 (D-362): the tested product again with the nearest-well rule, which uses no cluster (Paper M)
    recon_n, pairs_n = reconstruct(W, ref_cols, ext_cols, aud, xy, "nearest", GAPFILL_MIN_WINDOW_COVER, "tested")
    step(f"nearest (D-362): {pairs_n[pairs_n['n_filled'] > 0]['well'].nunique()} wells, "
         f"{int((recon_n['source'] == 'reconstructed').sum())} months filled, {int((pairs_n['n_filled'] == 0).sum())} gaps left empty")

    phase(5, "Outputs")
    rr = report_numbers(cd, sc, adopted, best_rule, dr, pairs, recon, pairs_p, recon_p, ho=ho)
    rr.add("gapfill_nearest_wells_filled", int(pairs_n[pairs_n["n_filled"] > 0]["well"].nunique()) if len(pairs_n) else 0,
           unit="wells", note="the tested product with the nearest-well rule (no cluster): wells with a month filled (D-362)")
    rr.add("gapfill_nearest_months_filled", int((recon_n["source"] == "reconstructed").sum()) if len(recon_n) else 0,
           unit="months", note="the tested product with the nearest-well rule (D-362)")
    rr.add("gapfill_nearest_gaps_unfilled", int((pairs_n["n_filled"] == 0).sum()) if len(pairs_n) else 0,
           unit="gaps", note="the tested product with the nearest-well rule: gaps with no qualifying donor (D-362)")
    # 1.10.0: the worked example (Figure 51_11); its keys follow every existing one
    ex_df, ex_meta = gap_fill_example(W, cl, ho)
    ex_df.to_csv(paths.OUT_51_EXAMPLE, index=False); saved(f"{paths.OUT_51_EXAMPLE.name} ({len(ex_df)} rows)")
    example_report_numbers(rr, ex_meta)
    rr.save(OUT_51_REPORT_NUMBERS); saved(f"{OUT_51_REPORT_NUMBERS.name} ({len(rr.rows)} rows)")
    if not no_fig:
        plot(ho, cdt, cd)
        plot(ho, cdt, cd, rules=("nearest", "best_r", "ssm_model_b", "ssm_model_a"), out=OUT_51_FIG_NEAREST,
             panel_c=False, paper=True)   # 1.7.0; 1.9.0 the fixed-floor bar, which Paper M's Section 4.5 quotes
        plot_example(ex_meta, ex_df)   # 1.10.0
    done("51")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Filling gaps in the record from cluster-mates")
    ap.add_argument("--no-fig", action="store_true", help="write the CSVs only, no figure")
    sys.exit(main(no_fig=ap.parse_args().no_fig))
