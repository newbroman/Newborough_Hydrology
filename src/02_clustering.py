"""
02_clustering.py — Groups the reference network's wells into the core hydrogeological clusters by Ward's variance minimisation.
Purpose: Performs Ward's Variance Minimisation on the 2026 Reference Network
to establish the core hydrogeological clusters.

Inputs:
    01_wells_reference.csv

Outputs (intermediate):
    02_cluster_stats.csv

Outputs (final — outputs/02_clustering/):
    02_01_dendrogram.png
    02_02_validation_plots.png
"""

__version__ = "1.34.0"  # 2027-01-01 (changelog 2027-01-01g): the dendrogram labels a block only where one merge joins exactly its wells, and its note moves under the legend; the clustering frame is a function, clustering_frame(), which Script 31c reads too. No number changes. Was "1.33.0"  # 2026-12-27 (D-387; Martin, 27 Dec: "I prefer to actually interpolate the values across the 1 month dry gap ... Otherwise, I approve of your recommendations"): Script 01 now fills a one-month dry spell and marks it interpolated, so the clustering frame blanks the spells D-378 recorded as dry by name, from 01_dry_one_month.csv (d378_test "dry, capped"), with the dry_recorded and dry_inferred months as before: the frame, and the partition, are those of 1.32.0. Blanking every filled month (missed visits too) dissolved the Western Dune cluster into the Dune group and Ward's anchors collided; that reading of D-387 rule 4 is left to Martin. Was "1.32.0"  # 2026-12-24 (Paper 1 plain guide refresh, J2; Martin approved the refresh: "then build the Paper 1 plain guide refresh"): 02_report_numbers.csv gains boundary_n_wells per hydrogeological cluster (Well = the cluster label; C1 1, C2 7, C3 6, C4 0 on today's outputs), so the plain guide's "7 of them are in the Dune and 6 in the Western Dune" are fields. The unqualified boundary_n_wells row is unchanged. Additive: no existing value moves. Was "1.31.0"  # 2026-12-19 (D-379; Martin: "approve D-379, run it"): a boundary well is one whose consensus margin is not significantly above zero - margin / its leave-one-year-out jackknife SE at or below the one-sided BOUNDARY_ONE_SIDED_LEVEL quantile of the normal (95%). D-352's largest-gap rule chose between gaps 0.015 apart and moved up to seven wells at once on a few hundredths of margin; tested on four data states, this rule gives the same 14 boundary wells in each. New columns Consensus_Margin_SE and Consensus_Z; new keys boundary_z_max, member_z_min, boundary_z_line; boundary_gap_lo / _hi stay as information. Was "1.30.0"  # 2026-12-18 (D-378; Martin: "Option 2"): the partition is formed on readings only - a dry month (dry_recorded or dry_inferred in 01_observation_states) is blank in the clustering frame, since its value is a bound at the pipe bottom, not a reading. Membership at k = 4-7 is unchanged from 1.29.0 (tested 2026-12-18). Was "1.29.0"  # 2026-12-05 (J-49; Martin 2026-12-05 on the push card: "Let's turn them into fields"): report keys for the values the Methods Supplement quoted as text - height_ratio_k{k} (merge height that ends the k-partition over the one that starts it, 02_06 column height_ratio), mojena_k_c1p25 / mojena_k_c2p75 (Mojena's upper-tail rule on the 2010 tree, sample sd), cluster_min_size at the chosen k, and <C>_k{k}_subgroup_size_{j} for the next-cut split sizes. Additive: no existing value moves. Was "1.28.0"  # 2026-11-29 (Martin: "fix the CEH10 placement"): consensus placement is repeated until no well has a negative margin (was one pass: a well tested while mis-cut neighbours still shared its Ward group kept its place, CEH10 from 2018). Was "1.27.0"  # 2026-11-29 (Martin's Paper 1 notes on the v18 page): the period split places each half by bootstrap consensus, as the 2010-2025 partition is (raw Ward cut kept beside it; new keys cluster_period_ari_*_full_ward, cluster_period_n_moved_*[_boundary]); the dendrogram colours by Ward's cut and stars consensus-placed wells (D9); 02_03 panel (b) draws from the first reading with a line at the 2010 start; boundary wells in the spaghetti figure are drawn dark and dashed. Was "1.26.0"  # 2026-11-29 (D-352; Martin: "I approve D-352"): the boundary wells are those whose consensus margin lies below the largest gap in the sorted margins (boundary_gap(), searched at or below config.BOUNDARY_GAP_BELOW_QUANTILE); no cutoff is typed; boundary_gap_lo / _hi replace boundary_margin; the core/weak tiers leave the membership map (member or boundary). Was "1.25.0"  # 2026-11-28 (Martin: "Redraw figure 5 markers on the consensus margin, and add the spaghetti plot to paper 1"; BOUNDARY_MARGIN 0.40): new 02_17_membership_margin_map.png, every well marked core / weak / boundary by its consensus margin, edge wells ringed (Paper 1 Figure 5); the spaghetti figure states its own window and quantity, and draws boundary wells dashed (Paper 1 Figure 7, beside 02_03 as Figure 6); _water_balance_panel_series() is 02_03 panel (a)'s series, moved into a function, unchanged. Was "1.24.0"  # 2026-11-27 (D-349 A11): 02_13 and the cluster_mean_level rows carry the group labels (C3o, C3f) and count In_Cluster_Level members. Was "1.23.0"  # 2026-11-27 (D-349): the Edge flag (50 m from the clearfell or broadleaf restock) and its rule for mixed clusters; consensus-placed wells are boundary wells; silhouette key named for the chosen k. Was "1.22.0"  # 2026-11-27 (D-348): k = 4 (pipeline_params), anchors for four clusters, membership by bootstrap consensus, the Boundary flag, land cover and the cluster-level groups (C3o, C3f), the k = 7 sub-group. Was "1.21.0"  # 2026-11-27: Ward on sqrt(2(1 - r)), the Euclidean distance between standardized series, not 1 - r (Fable review; Martin: "decide after a full test"). Was "1.20.0"  # Hollingham (2026) — 2026-11-26 (D-347): the partition and every diagnostic is
#   formed on config.RECORD_FIT_START onward (January 2010); the C3 anchor was ceh10 then (ceh18 and ceh4 since D-348; nw1 joins C2 on that record);
#   C3 is named Western Dune (config). The period split now reads 2010-17 against 2018-26.
# 1.19.0  # Hollingham (2026) — 2026-11-25 (D-343; Martin: "I want to see the pre 2018 cluster results and
#   map"; "I think we need to include the new clustering results in paper 1"). The period split gains a per-cluster
#   table (02_15_period_split_by_cluster.csv: how many of each full-record cluster stay together before and from
#   2018, and where the rest go) and a three-panel map (02_16_period_split_map.png). A split group whose matched
#   cluster holds none of its members is drawn as "mixed" (before 2018: CEH11 with four C2 and four C3 wells).
# "1.18.0"  # Hollingham (2026) — 2026-11-24 (Paper 1 review). New: the partition fitted before and
#   after MODEL_AB_SPLIT_DATE (the December 2017 clearfell) separately, compared by ARI with a permutation p-value
#   (02_14_period_split.csv; cluster_period_* report numbers). Martin: "shouldnt we run the clustering on pre and
#   post dec 2017 to see if the clusters hold?"
# 1.17.0  # Hollingham (2026) — 2026-11-24 (T-178, D-317). The house style: render_utils.apply_house_style()
#   replaces this script's inline rcParams dict, so MPL_DEFAULTS (fonts, T-176's hinting pins) reaches its figures;
#   only the keys where it departs from the house are set after it. Figures move on the next run.
# "1.16.0"  # Hollingham (2026) - 2026-11-23 (J-31 follow-up). DETREND_START / DETREND_END come from config
#   (1.131.0) instead of being typed here; values unchanged, no output moves.
# 1.15.0  # Hollingham (2026) - 2026-11-23 (J-31). Emit-only: 02_report_numbers.csv gains
#   cluster_hydro_window_start / _end, ISO dates (config CLUSTER_HYDRO_WINDOW_START / _END), so the documents'
#   "December 2006 to December 2025" are date fields (field_sync 1.3.0). No other output moves.
# 1.14.0  # Hollingham (2026) - 2026-11-19 (J-16). Writes 02_13_cluster_mean_levels.csv: one row per cluster with
#   its reference-well count, months and mean level over the plotted window - the values cluster_mean_level_m already emits,
#   as a table report9 §4.2.1 can carry (Martin, 2026-11-19: "make a table output running from a script"). No value changes.
# 1.13.2  # Hollingham (2026) - 2026-11-11. Docstring only: its first line now says what the script does, for pipeline_index.html (T-197 follow-up). No code change.
# 1.13.1  # Hollingham (2026) — 2026-10-25. The console banner said "k-Means Clustering"; the
#   method is Ward's hierarchical clustering (linkage method="ward" throughout). Banner text only.
# 1.13.0  # Hollingham (2026) — 2026-10-10. Emit-first (spec NRG_spec_emit_first_report9_2026-10-09):
#   report9 quotes the bootstrap stability bound ("four of the five clusters ... >= X") and C5's raw and
#   climate-normalised amplitude change; new rows cluster_stability_median_min_stable_k<NUM_CLUSTERS> (lowest
#   median co-assignment once the least stable cluster is set aside; config has no stability threshold) and
#   c<id>_amp_change_pct / c<id>_amp_change_climnorm_pct per cluster (02_09's damping, unrounded) in
#   02_report_numbers.csv. Emit-only; no other output moves.
# 1.12.0  # Hollingham (2026) — 2026-09-29. T-96 emit list: 02_report_numbers.csv gains
#   cluster_n_wells (per cluster) and forest_clusters_n_wells (config.FOREST_CIDS; report8 §3.4.4,
#   report10 §5.7.2 "14 forest zone wells"), ward_top_merge_distance (report9 §4.2 "approximately 1.0"),
#   cluster_mean_level_offset_m for every cluster pair (report9 §4.2.1 "0.3 m", "0.6 m deeper") and
#   post2018_p90_p10_max_min_ratio per cluster (report9 §4.2.1 "ratio max:min ~ 2.1", from the
#   unrounded per-well amplitudes; compute_cluster_amplitude_descriptors now returns them). Emit-only.
# 1.11.0  # Hollingham (2026) — 2026-09-28. 02_02_validation_plots.png gains a
#   Calinski–Harabasz panel beside the elbow and silhouette panels, and all three now read
#   k_sweep_validation() — the computation behind 02_06_k_sweep_validation.csv — instead of a
#   second inline loop (Martin, proofread: the caption named a CH panel the figure lacked).
#   Display only; no partition, CSV or report number moves.
# 1.10.0  # Hollingham (2026) — 2026-09-28. T-91: run_stability_diagnostics()
#   emits <label>_k{k}_n_subgroups at k = NUM_CLUSTERS+1 — how many of that finer
#   partition's raw clusters each canonical cluster's members fall into (1 = intact)
#   plus the split sizes in the note, e.g. C3's report10 S.19.2 "13+13 split, C2 intact".
#   Computed from membership already built in the k-sweep loop. No existing output moves.
# 1.9.0  Hollingham (2026) — 2026-09-25. Emits cluster_mean_level_m, one row
#   per canonical cluster: the mean over the plotted window of the cluster-mean hydrograph that
#   02_03_cluster_hydrographs_wb.png panel (b) draws (the mean of the member wells each month, in m relative to ground,
#   negative below). report9 §4.2 quoted these (C1 -0.38 ... C5 -1.25) from no output at all
#   (Martin, 2026-09-25: "make scripts to emit the C4 depths and the C5 depths"). The window's
#   two typed dates move to config (CLUSTER_HYDRO_WINDOW_START / _END, values unchanged), and
#   make_cluster_hydrograph_wb_figure() returns the frame it plots so the numbers are the line
#   on the figure. No existing output moves.
# 1.8.0  # Hollingham (2026) — 2026-09-21. The partition diagnostics report8
#   §3.2.3 quotes now trace: the k-sweep range, the bootstrap k set and the resample
#   count are config constants (CLUSTER_K_SWEEP_MIN/MAX, CLUSTER_BOOT_K_RANGE,
#   CLUSTER_BOOT_N — values unchanged); 02_04_bootstrap_stability_summary.csv gains
#   cluster_canonical / cluster_label columns (canonical at the chosen k, marked
#   non-canonical elsewhere — the raw fcluster ids were the only key, and the
#   proof copy matched "Main Forest 1.00" to the wrong raw cluster); the chosen-k
#   medians, the resample count and the k set join 02_report_numbers.csv, and
#   calinski_harabasz_peak_k joins silhouette_peak_k. Per-cluster geography rows
#   (elevation range, the most isolated member, its nearest-member distance and
#   elevation, and the range without it) are emitted after the canonical
#   assignment — the CEH11 passage's 8.5-10.9 m, 3.5 m and 1.7 km were read off
#   01_locations.csv by hand. No analytical output moves.
# 1.7.0  # Hollingham (2026) — 2026-09-21. MIN_RECORD_MONTHS is imported
#   from config (shared with Scripts 00 and 01) instead of typed here (E32). No output moves.
# 1.6.0  # Hollingham (2026) — 2026-08-19. Three fixes to the
#        month-wise stability block, all following from the finding that the
#        two published statistics diverge because median co-assignment cannot
#        see whole-cluster merging. (a) The split-half start grid was pinned to
#        row 0, so the remainder rows the block-aligned grid cannot cover - the
#        newest months of the record - were excluded from EVERY replicate. The
#        grid phase is now redrawn per replicate, so the uncovered remainder
#        moves and the whole record is eligible; ARI values move accordingly.
#        (b) The old guard fired only when the month-wise median fell below the
#        well-wise one, which the degeneracy makes impossible; it is replaced
#        by one that fires on the gap between the two statistics, thresholded
#        by CLUSTER_MONTH_DEGENERACY_GAP. (c) The merge behaviour itself is now
#        emitted - per-cluster intact and merge rates in the CSV, two summary
#        keys in the report numbers - so the gap between the two published
#        figures can be explained from the outputs rather than from prose.
#
# 1.5.1 (2026-08-19) — The split-half ARI
#        replicates were computed and consumed (three report-number keys and
#        the diagnostic figure) but never written out, so the distribution
#        behind cluster_splithalf_ari_p05/p95 could not be re-derived from the
#        outputs — the dropped-artefact failure mode. They are now carried in
#        02_11_month_stability.csv as a second block of rows, discriminated by
#        a new leading `record` column. No computed value changes.
#
# 1.5.0 (2026-08-16) — Adds month-wise
#        partition stability (D-030): a 12-month moving-block bootstrap over
#        MONTHS alongside the existing bootstrap over WELLS, plus a disjoint
#        split-half ARI. The published bootstrap answers "does the partition
#        depend on which wells are in it?" (median 0.938 — no). Nothing
#        answered "does it depend on which months?", which is much weaker.
#        New: 02_11_month_stability.csv, 02_12_month_stability_diagnostic.png
#        (diagnostic tier, NOT a report figure), a stability_months column on
#        the k=NUM_CLUSTERS membership CSV, and four report-numbers keys.
#        The partition itself is unchanged — this measures it, nothing more.
#
# 1.4.2 (2026-08-12) — Cluster hydrograph and per-well spaghetti y-axes
#        relabelled "Water level (m, below ground)": the series is the
#        master's ground-referenced `depth from surface`, and the bare
#        "Relative water level" label left the frame unstated. Values
#        unchanged; labelling only.
#
# Nothing in this module should restate a pipeline result as a literal: model
# inputs come from utils/config.py, pipeline-derived quantities are read live
# from the committed CSVs (falling back to utils/pipeline_params.default_value()
# with a console warning on a first pass).

import sys as _sys
import os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))

from utils.console_utils import (
    banner, phase, step, info, saved, warn, error, note, done, result,
    hr, skipped,
)
from utils.render_utils import apply_house_style  # noqa: E402  (T-178)
del _sys, _os

import sys
import pandas as pd
import numpy as np
from scipy.stats import norm as _std_normal
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import matplotlib.dates as mdates
from matplotlib.gridspec import GridSpec
from scipy.cluster.hierarchy import dendrogram, linkage, fcluster
from scipy.spatial.distance import pdist, squareform
from sklearn.metrics import (silhouette_score, calinski_harabasz_score,
                             adjusted_rand_score)

from utils.config import (
    CLUSTER_COLOURS, CLUSTER_COLOURS_BW,
    HYDRO_CLUSTER_LABELS as CLUSTER_LABELS,   # 1.22.0 (D-348): every label in this script is a hydrogeological cluster
    CLUSTER_LABELS as GROUP_LABELS,           #   ... and the cluster-level groups only where the membership is written
    CLUSTER_SHORT,                            # 1.24.0 (D-349 A11): the groups' short labels (C3o, C3f)
    GROUP_HYDRO_CLUSTER, BOUNDARY_GAP_BELOW_QUANTILE, BOUNDARY_ONE_SIDED_LEVEL, CONSENSUS_JACK_N_BOOT, CONSENSUS_JACK_SEED, CONSENSUS_SEEDS, CONSENSUS_N_BOOT, CONSENSUS_MAX_PLACEMENTS, CLUSTER_SUBGROUP_K,
    LANDCOVER_EDGE_M,
    REFERENCE_CUTOFF_DATE, BW_MODE, BW_LINESTYLES, MIN_RECORD_MONTHS,
    CLUSTER_K_SWEEP_MIN, CLUSTER_K_SWEEP_MAX, CLUSTER_BOOT_K_RANGE, CLUSTER_BOOT_N,
    CLUSTER_BOOT_SEED,
    CLUSTER_MONTH_BOOT_N, CLUSTER_MONTH_BLOCK_MONTHS,
    CLUSTER_MONTH_SPLIT_N, CLUSTER_MONTH_BOOT_SEED,
    CLUSTER_MONTH_DEGENERACY_GAP,
    CLUSTER_HYDRO_WINDOW_START, CLUSTER_HYDRO_WINDOW_END,
    FOREST_CIDS, MODEL_AB_SPLIT_DATE,
)
from utils.data_utils import normalize_well_name
from utils.cluster_series import cluster_level_members, in_cluster_level, edge_lookup   # 1.22.0 (D-348); 1.23.0
from utils.paths import (
    make_all_dirs,
    INT_CLIMATE, INT_WELLS_CLEAN, INT_CLUSTER_STATS, INT_LOCATIONS,
    INT_WELLS_REFERENCE, INT_OBSERVATION_STATES, INT_DRY_ONE_MONTH,
    OUT_02_DENDROGRAM, OUT_02_VALIDATION, OUT_02_CLUSTER_HYDRO_WB,
    OUT_02_SPAGHETTI,
    OUT_02_VALIDATION_EXTENDED, OUT_02_STABILITY_SUMMARY,
    OUT_02_STABILITY_PER_WELL, OUT_02_COASSIGN_HEATMAP,
    OUT_02_MEMBERSHIP_SWEEP,
    OUT_02_AMP_PER_WELL, OUT_02_AMP_SUMMARY, OUT_02_AMP_BOXPLOT,
    OUT_02_K_SWEEP, OUT_02_REPORT_NUMBERS,
    OUT_02_MONTH_STABILITY, OUT_02_MONTH_STABILITY_FIG,
    OUT_02_CLUSTER_MEAN_LEVELS, DIR_02,
)
from utils.report_numbers_utils import ReportNumbers
from utils.pipeline_params import get_requested_n_clusters
from utils.render_utils import render_figure

# The clustering target K is a run parameter (utils.pipeline_params), not a
# literal: the dendrogram cannot discover it because silhouette peaks at the
# trivial k=2 split. It is analyst-fixed at 5 (default), overridable per run via
# run_analysis.py --clusters N (which sets NRG_N_CLUSTERS). Everything DOWNSTREAM
# reads the realised partition back via pipeline_params.get_cluster_ids().
NUM_CLUSTERS = get_requested_n_clusters()
# Ward's k equals the final cluster count: no manual overrides. See the
# CLUSTER_PARTITIONING_CONFIG comment block below for the audit trail of
# how this partition was arrived at.
WARDS_K = NUM_CLUSTERS
REFERENCE_CUTOFF = pd.Timestamp(REFERENCE_CUTOFF_DATE)
from utils.config import DETREND_START as _DETREND_START_ISO, DETREND_END as _DETREND_END_ISO  # 1.16.0
DETREND_START = pd.Timestamp(_DETREND_START_ISO)
DETREND_END = pd.Timestamp(_DETREND_END_ISO)

# ──────────────────────────────────────────────────────────────────────────────
# CLIMATE NORMALISATION for the amplitude descriptors (Section 4.2).
#
# The post-2018 window is disproportionately drought-weighted relative to the
# pre-window, which inflates raw p90-p10 estimates. These three study-period
# summers were identified empirically from RAF Valley Jun-Sep rainfall totals
# against the 1931-2017 long-term mean (260 mm, sigma 70 mm) using a
# one-sigma-below-mean threshold (~190 mm). They are hard-coded here so
# Script 02 does not need to reparse raw RAF Valley data, and so the
# normalisation is auditable: only change if the RAF Valley data itself is
# updated and the underlying thresholding recomputed.
# ──────────────────────────────────────────────────────────────────────────────
DROUGHT_SUMMERS = (2005, 2018, 2022)

# Amplitude descriptor windows and thresholds.
AMP_SPLIT_DATE        = pd.Timestamp("2018-01-01")
AMP_MIN_OBS_PER_WIN   = 24          # months required for a window stat
AMP_SUMMER_MONTHS     = (6, 7, 8, 9)


# ──────────────────────────────────────────────────────────────────────────────
# CLUSTER PARTITIONING — Ward's k=5 on the 66-well reference network
#
# The reference network is defined in 01_data_prep.py. Four groups of wells
# are excluded from that network on physical grounds (detailed rationale in
# 01_data_prep.py):
#
#   - FE1-4 and LIS1          — post-2017 clearfell non-stationarity
#   - Llyn Rhos               — lake surface, not a water-table response
#   - CEH3 and CEH22          — tidal-signal contamination (Ward's
#                               consistently identifies them as singleton
#                               outliers, resistant to grouping at every k)
#
# Ward's variance-minimisation on (1 - Pearson correlation) distance on the
# resulting 66-well network produces five behaviourally coherent clusters
# that also map onto clean spatial groupings at the site:
#
#   1. Lake              (n=7)   — wells around the eastern lake system
#   2. Dune              (n=24)  — central-east mature dune system
#   3. Western Residual  (n=21)  — mid-west open ground + coastal-adjacent
#   4. Main Forest       (n=9)   — mature inland forest block
#   5. Coastal Forest    (n=5)   — coastal-edge forest strip
#
# Counts corrected 2026-08-25 against 02_07_cluster_membership_k5.csv. They had
# read 26 and 19 — the PRE-blacklist membership. The v1.3.0 `pdfs` exclusion
# moved two wells from Dune to Western Residual at re-clustering and this block
# was not updated. Both versions sum to 66, so no total ever flagged it.
# See PARTITION_HISTORY.md.
#
# The Western Residual cluster contains two geographically distinguishable
# sub-populations (the low-ground southern coastal fringe including ceh4,
# ceh18, ceh21, ceh36, ceh42; and the west-side open dune wells including
# nw1, nw2, nw5-7, nw11, nw13). Ward's on the cleaned pipeline data does
# NOT separate these at any k from 5 to 9 — they share a common behavioural
# signature at the resolution the algorithm achieves. This is noted as a
# landscape/behaviour distinction in the methods section (Section 3.2).
#
# Silhouette at k=5 = 0.39 on this network; Calinski-Harabasz and merge
# distance confirm the five-cluster solution. Bootstrap stability at k=5
# shows high within-cluster co-assignment for the four tight groups (Main
# Forest, Lake, Dune, Coastal Forest — all median stability >= 0.95) with
# moderate stability for the Western Residual (~0.43) reflecting its
# landscape heterogeneity.
#
# Methods note: CEH11 is the weakest member of the Lake cluster (bootstrap
# co-assignment ~0.71); this is flagged in the report as a borderline
# membership.
#
# Cluster IDs are deterministically re-numbered after Ward's by anchor-well
# identity, so the integer IDs are stable across re-runs regardless of the
# arbitrary order fcluster assigns them. The numbering below MUST agree with
# utils/config.CLUSTER_LABELS — the guard immediately after this dict
# asserts that on import.
#
#   Cluster 1 = Lake               (anchors: ceh5, ceh11)
#   Cluster 2 = Dune               (anchors: d10)
#   Cluster 3 = Western Dune       (anchors: ceh18, ceh4; D-348, k = 4: was ceh10 under D-347, which is a D-348
#                                   boundary well in C2)
#   Cluster 4 = Main Forest        (anchors: ceh2)
#   (D-348: no Cluster 5. The cluster-level group 5, C3f, is the Western Dune's forest wells, set from land cover
#    after the partition, not by Ward's.)
#
# Human-readable labels are defined in utils/config.CLUSTER_LABELS.
# ──────────────────────────────────────────────────────────────────────────────
CLUSTER_ID_ANCHORS: dict[int, tuple[str, ...]] = {
    1: ("ceh5", "ceh11"),      # Lake (ceh11 weakest member, flag in methods)
    2: ("d10",),               # Dune
    3: ("ceh18", "ceh4"),      # Western Dune (D-348: core wells, consensus margin > 0.5 in every seed)
    4: ("ceh2",),              # Main Forest
}

# Guard: anchors and config labels must describe the same cluster IDs.
# This catches the failure mode where one is updated without the other —
# the previous head-of-file comment block disagreed with config.py for an
# entire run cycle before being noticed downstream.
_anchor_ids = set(CLUSTER_ID_ANCHORS.keys())
_label_ids  = set(CLUSTER_LABELS.keys())
if _anchor_ids != _label_ids:
    raise RuntimeError(
        f"CLUSTER_ID_ANCHORS keys {sorted(_anchor_ids)} disagree with "
        f"utils.config.CLUSTER_LABELS keys {sorted(_label_ids)}. "
        f"One has been updated without the other."
    )
del _anchor_ids, _label_ids

# ──────────────────────────────────────────────────────────────────────────────
# STABILITY DIAGNOSTICS CONFIG
#
# Bootstrap resampling estimates how sensitive cluster assignments are to the
# particular set of wells observed. For each k in K_RANGE_BOOTSTRAP we resample
# the reference wells with replacement N_BOOTSTRAP times, recluster, and
# accumulate co-assignment frequencies. Per-well stability is then the fraction
# of bootstraps in which the well co-assigns with its majority cluster.
#
# N_BOOTSTRAP = 1000 is the value called out in the rebuild handover. Runtime
# with 66 wells, k=4..7, and Ward's on a 66×66 distance matrix is a couple of
# minutes on a typical laptop. Reduce N_BOOTSTRAP for faster iteration; reduce
# K_RANGE_BOOTSTRAP if only interested in a specific k.
# ──────────────────────────────────────────────────────────────────────────────
N_BOOTSTRAP = CLUSTER_BOOT_N                 # config (2026-09-21); value unchanged
K_RANGE_BOOTSTRAP = CLUSTER_BOOT_K_RANGE     # config (2026-09-21); value unchanged
BOOTSTRAP_SEED = CLUSTER_BOOT_SEED   # canonical seed lives in utils.config (value unchanged: 20260424)

# Local styling for cluster hydrograph panel. Colours and labels come from
# utils/config.py (CLUSTER_COLOURS, CLUSTER_LABELS); line styles and widths
# are specific to this script's hydrograph figure.
LINES = {1: "-", 2: "-", 3: "-", 4: "--", 5: ":", 6: "-."}
LW    = {1: 1.8, 2: 1.8, 3: 1.8, 4: 1.8, 5: 1.5, 6: 1.5}

apply_house_style()  # T-178: render_utils.MPL_DEFAULTS, then this script's own departures


def cluster_id_from_value(value) -> int | None:
    text = str(value).strip()
    if text.startswith("C") and len(text) > 1 and text[1].isdigit():
        digits = "".join(ch for ch in text[1:] if ch.isdigit())
        return int(digits) if digits else None
    if text.isdigit():
        return int(text)
    try:
        return int(float(text))
    except Exception:
        return None


def _remap_cluster_ids_by_anchor(
    raw_labels: np.ndarray,
    well_names: list[str],
    anchors: dict[int, tuple[str, ...]],
) -> dict[int, int]:
    """
    Map fcluster's arbitrary integer IDs to the canonical IDs defined by
    CLUSTER_ID_ANCHORS. For each canonical ID, locate its anchor wells in
    the raw labelling and confirm they share a single raw cluster — that raw
    cluster is mapped to the canonical ID.

    Any raw cluster that doesn't match an anchor is assigned to the one
    canonical ID not already claimed (this is the residual cluster).

    Returns a dict {raw_id: canonical_id}. Raises ValueError if anchor wells
    land in different raw clusters (clustering has changed enough that the
    anchor assumptions are violated — the partition needs re-examining).
    """
    raw_by_well = dict(zip(well_names, raw_labels))
    name_to_norm = {w: normalize_well_name(w) for w in well_names}
    norm_to_raw = {name_to_norm[w]: raw for w, raw in raw_by_well.items()}

    raw_to_canonical: dict[int, int] = {}
    claimed_canonical: set[int] = set()
    for canonical_id, anchor_list in anchors.items():
        raw_ids_for_anchors = set()
        missing_anchors = []
        for anchor in anchor_list:
            anchor_norm = normalize_well_name(anchor)
            if anchor_norm not in norm_to_raw:
                missing_anchors.append(anchor)
                continue
            raw_ids_for_anchors.add(int(norm_to_raw[anchor_norm]))
        if missing_anchors:
            raise ValueError(
                f"Anchor wells {missing_anchors} for canonical cluster "
                f"{canonical_id} not found in the reference network. "
                f"Check the whitelist in 01_data_prep.py."
            )
        if len(raw_ids_for_anchors) != 1:
            raise ValueError(
                f"Anchor wells {anchor_list} for canonical cluster "
                f"{canonical_id} landed in different Ward's clusters "
                f"{raw_ids_for_anchors}. The partition assumptions in "
                f"CLUSTER_ID_ANCHORS may need re-examining."
            )
        raw_id = raw_ids_for_anchors.pop()
        if raw_id in raw_to_canonical:
            raise ValueError(
                f"Raw Ward's cluster {raw_id} already claimed by canonical "
                f"{raw_to_canonical[raw_id]}, cannot also be {canonical_id}. "
                f"Check CLUSTER_ID_ANCHORS for conflicting anchors."
            )
        raw_to_canonical[raw_id] = canonical_id
        claimed_canonical.add(canonical_id)

    # Unclaimed raw clusters -> unclaimed canonical IDs
    all_raw = set(int(x) for x in raw_labels)
    unclaimed_raw = sorted(all_raw - set(raw_to_canonical.keys()))
    all_canonical = set(anchors.keys())
    unclaimed_canonical = sorted(all_canonical - claimed_canonical)
    if len(unclaimed_raw) != len(unclaimed_canonical):
        raise ValueError(
            f"Cannot assign remaining raw clusters {unclaimed_raw} to "
            f"canonical IDs {unclaimed_canonical} — counts differ. This "
            f"means Ward's produced a different number of clusters than "
            f"expected, or the anchor set is inconsistent."
        )
    for raw_id, canonical_id in zip(unclaimed_raw, unclaimed_canonical):
        raw_to_canonical[raw_id] = canonical_id

    return raw_to_canonical


def _correlation_distance(wells: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    """Return (condensed distance vector, square distance matrix): sqrt(2(1 - r)).

    1.21.0 (2026-11-27, the Fable review of the window test): Ward's linkage assumes a Euclidean distance, and 1 - r is
    not one. sqrt(2(1 - r)) is the Euclidean distance between two standardized series (z-scores over their common
    months, divided by sqrt(n - 1)), so Ward's merge criterion is then the within-cluster variance it claims to be.
    The ordering of pairs is unchanged; the linkage is not. Before 1.21.0 this returned 1 - r.
    fillna(0) stays for subsamples (bootstrap, split halves) in which a pair can share no months; on the reference
    network every pair shares at least 111 months (measured 2026-11-27), so it never fires there."""
    corr = wells.corr().fillna(0).values
    square = 1.0 - corr
    # Guard against tiny numerical negatives on the diagonal / near-identical series.
    square = np.sqrt(2.0 * np.clip(square, 0.0, None))
    np.fill_diagonal(square, 0.0)
    # Force symmetry (pandas.corr should already be symmetric to machine precision).
    square = (square + square.T) / 2.0
    condensed = squareform(square, checks=False)
    return condensed, square


def consensus_membership(wells_ref: pd.DataFrame, labels: np.ndarray, k: int) -> pd.DataFrame:
    """D-348 (3)-(4): membership by bootstrap consensus, and the boundary flag.

    Year-block bootstrap of the clustering window: whole calendar years drawn with replacement, Ward on Script 02's
    distance at the same k, CONSENSUS_N_BOOT replicates for each seed in CONSENSUS_SEEDS. For each well, the margin is
    its mean co-assignment with the other members of its own cluster minus that with its nearest other cluster,
    averaged over the seeds.
      - margin < 0: the well co-assigns more with another cluster, and is placed there (D-348 (3)); the margin is then
        recomputed against the new membership.
      - a boundary well (D-379, replacing D-352's largest gap): margin not significantly above zero, i.e. margin / its
        leave-one-year-out jackknife SE at or below the one-sided BOUNDARY_ONE_SIDED_LEVEL normal quantile.
    Returns one row per well: Ward_Cluster, Cluster (after placement), Consensus_Margin, Boundary; the gap's ends are
    in the frame's attrs ("boundary_gap").
    """
    years = sorted(set(wells_ref.index.year))
    by_year = {y: wells_ref[wells_ref.index.year == y] for y in years}
    n = wells_ref.shape[1]

    def coassign(pool: list, rng, n_boot: int) -> np.ndarray:
        """Share of n_boot year-block replicates (years drawn with replacement from pool) in which each pair of wells
        falls in one Ward group at k."""
        c = np.zeros((n, n))
        for _ in range(n_boot):
            d = pd.concat([by_year[y] for y in rng.choice(pool, len(pool))])
            d.index = pd.RangeIndex(len(d))
            _, sq = _correlation_distance(d)
            b = fcluster(linkage(squareform(sq, checks=False), method="ward"), t=k, criterion="maxclust")
            c += b[:, None] == b[None, :]
        return c / n_boot

    co = np.stack([coassign(years, np.random.default_rng(seed), CONSENSUS_N_BOOT) for seed in CONSENSUS_SEEDS])

    def margin_of(c: np.ndarray, lab: np.ndarray) -> np.ndarray:
        """Each well's mean co-assignment with its own cluster less that with its nearest other cluster, on one
        co-assignment matrix (the definition margins() averages over the seeds)."""
        m = np.zeros(n)
        for i in range(n):
            own = (lab == lab[i]); own[i] = False
            m[i] = (c[i, own].mean() if own.any() else 1.0) - max(c[i, lab == g].mean() for g in np.unique(lab)
                                                                   if g != lab[i])
        return m

    def margins(lab: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        m = np.zeros((len(CONSENSUS_SEEDS), n)); best = np.zeros(n, dtype=int)
        for si in range(len(CONSENSUS_SEEDS)):
            for i in range(n):
                own = (lab == lab[i]); own[i] = False
                others = {g: co[si, i, lab == g].mean() for g in np.unique(lab) if g != lab[i]}
                g2 = max(others, key=others.get)
                m[si, i] = (co[si, i, own].mean() if own.any() else 1.0) - others[g2]
                if si == 0: best[i] = g2
        return m.mean(axis=0), best

    ward = np.asarray(labels).copy()
    # 1.28.0: placement to a fixed point. One pass tested every well against the Ward cut, so a well whose Ward group
    # held mis-cut neighbours (from 2018: CEH10 beside six Dune wells that the same pass sent back to C2) kept its place
    # on a margin those neighbours supplied, and was never re-tested. Repeat until no margin is negative; a state seen
    # before (a cycle) or CONSENSUS_MAX_PLACEMENTS passes stops it, and the attrs record how it ended.
    placed = ward.copy()
    seen = {placed.tobytes()}
    n_pass, ended = 0, "fixed point"
    while True:
        marg, best = margins(placed)
        if not (marg < 0).any():
            break
        n_pass += 1
        nxt = np.where(marg < 0, best, placed)
        if nxt.tobytes() in seen:
            ended = "cycle"; placed = nxt; marg, _ = margins(placed); break
        seen.add(nxt.tobytes()); placed = nxt
        if n_pass >= CONSENSUS_MAX_PLACEMENTS:
            ended = "pass cap"; marg, _ = margins(placed); break
    # D-379 (2026-12-19): is the margin significantly above zero? Zero is the line placement already uses (D-348 (3)).
    # Leave-one-year-out jackknife: the consensus is rerun with each year left out (CONSENSUS_JACK_N_BOOT replicates,
    # seed CONSENSUS_JACK_SEED + year), on the placed labels, and the margin's SE is the jackknife SE of those J margins.
    # A boundary well is one whose margin / SE is at or below the one-sided BOUNDARY_ONE_SIDED_LEVEL normal quantile.
    # Each well is judged on its own margin and its own SE, so one well's change cannot carry another across the line.
    jack = np.stack([margin_of(coassign([x for x in years if x != y], np.random.default_rng(CONSENSUS_JACK_SEED + y),
                                        CONSENSUS_JACK_N_BOOT), placed) for y in years])
    J = len(jack)
    se = np.sqrt((J - 1) / J * ((jack - jack.mean(axis=0)) ** 2).sum(axis=0))
    z = np.divide(marg, se, out=np.full(n, np.inf), where=se > 0)
    z_line = float(_std_normal.ppf(BOUNDARY_ONE_SIDED_LEVEL))
    lo, hi = boundary_gap(marg)   # D-352's gap, kept as information only since D-379
    out = pd.DataFrame({"Ward_Cluster": ward, "Cluster": placed, "Consensus_Margin": marg,
                        "Consensus_Margin_SE": se, "Consensus_Z": z, "Boundary": z <= z_line},
                       index=wells_ref.columns)
    out.attrs["boundary_gap"] = (lo, hi)
    out.attrs["boundary_z"] = (z_line, float(z[z <= z_line].max()) if (z <= z_line).any() else float("nan"),
                               float(z[z > z_line].min()) if (z > z_line).any() else float("nan"))
    out.attrs["placement"] = (n_pass, ended)
    if ended != "fixed point":
        print(f"  consensus placement ended by {ended} after {n_pass} pass(es); a negative margin may remain")
    return out


def boundary_gap(marg: np.ndarray) -> tuple[float, float]:
    """D-352: the largest gap in the sorted consensus margins at or below the BOUNDARY_GAP_BELOW_QUANTILE quantile of
    the network's margins. Returns its ends (lo, hi): a well with margin <= lo is a boundary well. The line therefore
    never sits on a well, and a rerun that nudges one margin cannot carry a well across it."""
    m = np.sort(np.asarray(marg, float))
    low = m[m <= np.quantile(m, BOUNDARY_GAP_BELOW_QUANTILE)]
    if len(low) < 2:
        raise ValueError("boundary_gap: fewer than two margins below the search limit")
    i = int(np.argmax(np.diff(low)))
    return float(low[i]), float(low[i + 1])


def k_sweep_validation(wells_ref: pd.DataFrame, k_values: range) -> pd.DataFrame:
    """
    Evaluate silhouette, Calinski-Harabasz, and Ward merge-distance at every k
    in k_values. Returns a DataFrame indexed by k.

    Silhouette works on the precomputed correlation-distance matrix; Calinski-
    Harabasz works on the raw time-series matrix (wells-as-samples, months-as-
    features). The two metrics can disagree — if they do, that is informative
    about how well the chosen k separates the data.
    """
    _, dist_square = _correlation_distance(wells_ref)
    Z = linkage(squareform(dist_square, checks=False), method="ward")

    # Transpose so rows = wells (samples), columns = months (features). Fill
    # gaps with each well's mean so CH has a dense matrix to work with; this
    # is a diagnostic approximation, not used for clustering itself.
    features = wells_ref.T
    features = features.apply(lambda col: col.fillna(col.mean()), axis=1)
    features_array = features.values

    rows = []
    for k in k_values:
        labels = fcluster(Z, t=k, criterion="maxclust")
        sil = silhouette_score(dist_square, labels, metric="precomputed")
        # Calinski-Harabasz requires at least 2 clusters and more than k samples.
        try:
            ch = calinski_harabasz_score(features_array, labels)
        except ValueError:
            ch = np.nan
        merge_dist = Z[-k, 2] if k <= len(Z) else np.nan
        # 1.29.0: the height ratio - the merge that ends the k-partition (k -> k-1) over the one that starts it
        merge_above = Z[-(k - 1), 2] if 2 <= k <= len(Z) + 1 else np.nan
        n_per_cluster = pd.Series(labels).value_counts().sort_index().to_list()
        rows.append({
            "k": k,
            "silhouette": sil,
            "calinski_harabasz": ch,
            "merge_distance": merge_dist,
            "height_ratio": merge_above / merge_dist if merge_dist else np.nan,
            "min_cluster_size": min(n_per_cluster),
            "max_cluster_size": max(n_per_cluster),
            "n_singletons": sum(1 for n in n_per_cluster if n == 1),
        })
    out = pd.DataFrame(rows).set_index("k")
    out.attrs["merge_heights"] = Z[:, 2].copy()   # 1.29.0: every merge height of the tree, for Mojena's rule
    return out


def mojena_k(heights, c: float) -> int:
    """Mojena's (1977) upper-tail rule: cut at the first merge whose height exceeds mean + c * sd of all merge
    heights (sample sd); k = 1 + the number of merges above that threshold."""
    h = np.asarray(heights, dtype=float)
    thr = h.mean() + c * h.std(ddof=1)
    return int((h > thr).sum() + 1)


def bootstrap_cluster_stability(
    wells_ref: pd.DataFrame,
    k: int,
    n_boot: int = N_BOOTSTRAP,
    seed: int = BOOTSTRAP_SEED,
) -> tuple[pd.Series, pd.DataFrame]:
    """
    Bootstrap-resample the columns of wells_ref n_boot times, re-cluster at k,
    accumulate pairwise co-assignment counts, and return:

      per_well_stability : pd.Series indexed by well name, value = fraction of
          bootstraps in which the well was co-assigned with its modal partner
          set (a well's stability is 1.0 if it always groups with the same
          neighbours; lower if its assignment depends on which wells were
          resampled).

      coassign_prob : pd.DataFrame (wells × wells) of pairwise co-assignment
          probability. Diagonal = 1. Off-diagonal in [0, 1].

    Implementation notes:
      - Resampling is with replacement over well columns. Each bootstrap fits
        Ward's on the resampled distance matrix.
      - A well may appear 0, 1, or more times in a given bootstrap. When
        accumulating co-assignment, we count the pair (i,j) each time both
        appear in the bootstrap (denominator) and count co-assignment when
        they land in the same cluster (numerator).
      - Per-well stability is the median of the well's off-diagonal co-
        assignment probabilities with members of its cluster in the reference
        (full-sample) fit. This is the "does this well stick with its
        neighbours" interpretation from the handover.
    """
    rng = np.random.default_rng(seed)
    wells = wells_ref.columns.tolist()
    n_wells = len(wells)
    well_idx = {w: i for i, w in enumerate(wells)}

    # Reference clustering on the full sample — used to label the 'final' cluster
    # for each well, against which stability is judged.
    _, dist_full = _correlation_distance(wells_ref)
    Z_full = linkage(squareform(dist_full, checks=False), method="ward")
    labels_full = fcluster(Z_full, t=k, criterion="maxclust")
    ref_labels = pd.Series(labels_full, index=wells)

    # Accumulators: numerator = #bootstraps where both wells i,j appear and land
    # in the same cluster; denominator = #bootstraps where both appear.
    coassign_num = np.zeros((n_wells, n_wells), dtype=np.int64)
    coassign_den = np.zeros((n_wells, n_wells), dtype=np.int64)

    for b in range(n_boot):
        sample_idx = rng.integers(0, n_wells, size=n_wells)
        sample_wells = [wells[i] for i in sample_idx]
        sample_df = wells_ref.iloc[:, sample_idx]
        # Duplicate column names from resampling with replacement — deduplicate
        # for correlation but remember mapping back to original well indices.
        sample_df = sample_df.copy()
        sample_df.columns = [f"{w}__{j}" for j, w in enumerate(sample_wells)]

        try:
            _, d_square = _correlation_distance(sample_df)
            Z_b = linkage(squareform(d_square, checks=False), method="ward")
            labels_b = fcluster(Z_b, t=k, criterion="maxclust")
        except Exception:
            # Degenerate bootstrap (e.g. all columns identical) — skip.
            continue

        # Map bootstrap column position -> original well index -> cluster label.
        orig_indices = [well_idx[w] for w in sample_wells]
        # Build per-original-well cluster assignments for this bootstrap.
        # If a well was resampled multiple times we take its first appearance;
        # this is the standard treatment and doesn't bias the pairwise counts.
        seen: dict[int, int] = {}
        for pos, oi in enumerate(orig_indices):
            if oi not in seen:
                seen[oi] = labels_b[pos]
        present = list(seen.keys())
        for a_i, a in enumerate(present):
            for b_i in range(a_i, len(present)):
                bwell = present[b_i]
                coassign_den[a, bwell] += 1
                coassign_den[bwell, a] += 1
                if seen[a] == seen[bwell]:
                    coassign_num[a, bwell] += 1
                    coassign_num[bwell, a] += 1

    with np.errstate(invalid="ignore", divide="ignore"):
        coassign_prob = np.where(coassign_den > 0, coassign_num / coassign_den, np.nan)
    # Diagonal should be 1 where the well ever appeared.
    np.fill_diagonal(coassign_prob, 1.0)

    coassign_df = pd.DataFrame(coassign_prob, index=wells, columns=wells)

    # Per-well stability: median co-assignment probability with its reference-fit
    # cluster-mates (excluding itself). If a well is alone in its reference
    # cluster, stability is NaN.
    stability_scores = {}
    for well in wells:
        mates = ref_labels.index[(ref_labels == ref_labels.loc[well]) & (ref_labels.index != well)]
        if len(mates) == 0:
            stability_scores[well] = np.nan
        else:
            stability_scores[well] = coassign_df.loc[well, mates].median()
    per_well_stability = pd.Series(stability_scores, name="stability")

    return per_well_stability, coassign_df


def plot_coassignment_heatmap(coassign_df: pd.DataFrame, ref_labels: pd.Series,
                              k: int, out_path) -> None:
    """Heatmap of pairwise co-assignment, ordered by reference cluster."""
    order = ref_labels.sort_values().index.tolist()
    M = coassign_df.loc[order, order].values

    fig, ax = plt.subplots(figsize=(9, 8), dpi=200)
    im = ax.imshow(M, cmap="RdYlGn", vmin=0, vmax=1, aspect="equal")
    # Cluster boundaries as black lines between groups.
    ordered_labels = ref_labels.loc[order].values
    boundaries = np.where(np.diff(ordered_labels) != 0)[0] + 1
    for bnd in boundaries:
        ax.axhline(bnd - 0.5, color="black", lw=0.8)
        ax.axvline(bnd - 0.5, color="black", lw=0.8)
    ax.set_title(f"Bootstrap co-assignment probability, k={k}\n"
                 f"({N_BOOTSTRAP} resamples; rows/cols ordered by reference cluster)",
                 fontsize=10)
    ax.set_xticks(range(len(order)))
    ax.set_yticks(range(len(order)))
    ax.set_xticklabels(order, rotation=90, fontsize=5)
    ax.set_yticklabels(order, fontsize=5)
    cbar = fig.colorbar(im, ax=ax, shrink=0.8)
    cbar.set_label("co-assignment prob.", fontsize=9)
    plt.tight_layout()
    render_figure(plt.gcf(), out_path, facecolor="white")
    plt.close(fig)


# ──────────────────────────────────────────────────────────────────────────────
# MONTH-WISE STABILITY (D-030)
#
# bootstrap_cluster_stability() above resamples WELLS: it asks whether the
# partition survives a different membership. It does — median 0.938.
#
# This asks the question nobody had measured: does the partition survive a
# different PERIOD of record? Measured on the committed panel it is much
# weaker, which is why it is now emitted rather than left to a session probe.
#
# Months are resampled in contiguous blocks. An i.i.d. month resample would
# break the seasonal cycle that dominates these series, inflating apparent
# reproducibility; a 12-month block keeps one full cycle intact. The block
# length is CLUSTER_MONTH_BLOCK_MONTHS in config.py, not a literal here.
# ──────────────────────────────────────────────────────────────────────────────

def _block_sample(n_rows: int, block: int, rng, n_blocks: int | None = None):
    """Row indices for one moving-block sample of length ~n_rows."""
    if n_blocks is None:
        n_blocks = int(np.ceil(n_rows / block))
    starts = rng.integers(0, max(1, n_rows - block + 1), size=n_blocks)
    idx = np.concatenate([np.arange(s, min(s + block, n_rows)) for s in starts])
    return idx[:n_rows]


def clustering_frame() -> pd.DataFrame:
    """1.34.0: the frame the partition is formed on (month x reference well), read by main() and by Script 31c."""
    wells_ref = pd.read_csv(INT_WELLS_REFERENCE, index_col=0, parse_dates=True)
    wells_ref = wells_ref.apply(pd.to_numeric, errors="coerce").dropna(axis=1, how="all")
    # D-378 (2026-12-18): cluster on readings. A dry month holds a bound (capped at the pipe bottom) or a bridge, never
    # a reading, and a bound correlates as if it were one; blank it here. Without this, capping 21 one-month dry
    # spells moved five boundary wells (NW1, NW2, NW11, NW13, WMC4) from C4 to C2.
    _states = pd.read_csv(INT_OBSERVATION_STATES, index_col=0, parse_dates=True)
    # 1.33.0 (D-387): Script 01 now fills a one-month dry spell (state "interpolated"); the partition still reads the
    # frame it read under D-378, so the spells D-378 recorded as dry (01_dry_one_month.csv, d378_test "dry, capped")
    # stay blank, and a missed visit's fill is read, as it always was. Blanking EVERY filled month (the first reading
    # of D-387 rule 4, run 2026-12-27) dissolved the Western Dune cluster into the Dune group (10 reference wells,
    # C3o and C3f, moved) and Ward's anchors collided: a change of the published partition, left to Martin.
    _d1 = pd.read_csv(INT_DRY_ONE_MONTH, dtype=str)
    _d1 = _d1[_d1["d378_test"] == "dry, capped"]
    _d1_months = {}
    for _w, _m in zip(_d1["well"], _d1["month"]):
        _d1_months.setdefault(_w, []).append(pd.Period(_m, freq="M").to_timestamp())
    for _c in wells_ref.columns.intersection(_states.columns):
        _dry = _states.index[_states[_c].isin(("dry_recorded", "dry_inferred"))].intersection(wells_ref.index)
        _one = pd.DatetimeIndex(_d1_months.get(_c, [])).intersection(wells_ref.index)
        wells_ref.loc[_dry.union(_one), _c] = np.nan
    # D-347 (2026-11-26): the partition is formed on config.RECORD_FIT_START onward (January 2010). 2005-09 is the
    # high stand that ended in the 2009 drop, and a shared step makes the wells carrying it correlate. Every
    # diagnostic below (k sweep, bootstrap, month blocks, the period split at MODEL_AB_SPLIT_DATE, which now gives
    # 2010-17 against 2018-26) reads this same frame.
    from utils.config import RECORD_FIT_START
    wells_ref = wells_ref[wells_ref.index >= pd.Timestamp(RECORD_FIT_START)].dropna(axis=1, how="all")
    return wells_ref


def month_bootstrap_stability(
    wells_ref: pd.DataFrame,
    k: int,
    n_boot: int = CLUSTER_MONTH_BOOT_N,
    n_split: int = CLUSTER_MONTH_SPLIT_N,
    block: int = CLUSTER_MONTH_BLOCK_MONTHS,
    seed: int = CLUSTER_MONTH_BOOT_SEED,
) -> tuple[pd.Series, pd.DataFrame, np.ndarray]:
    """
    Month-wise counterpart of bootstrap_cluster_stability().

    Returns
    -------
    per_well_stability : median co-assignment probability with the well's
        reference-partition cluster-mates. IDENTICAL statistic and scale to the
        well-wise column, so the two are directly comparable.
    coassign_df        : wells x wells co-assignment probability.
    splithalf_ari      : ARI between partitions fitted to two DISJOINT block
        samples of the record. This is the reproducibility number — free of the
        overlap artefact that inflates any comparison against the full-record
        partition, which shares most of its months with any sub-sample.
    merge_df           : one row per reference cluster, giving the fraction of
        replicates in which it stayed intact (all members in one replicate
        cluster) and the fraction in which it shared a replicate cluster with
        another reference cluster. This is what explains a high co-assignment
        sitting beside a low ARI: merging leaves every within-cluster pair
        co-assigned, so the median cannot see it and the ARI can.
    merge_summary      : replicate-level rates derived from the same pass —
        how often ANY two reference clusters collapsed together, and the mean
        number of reference clusters surviving both intact and unmerged.
    """
    rng = np.random.default_rng(seed)
    wells = wells_ref.columns.tolist()
    n_wells, n_rows = len(wells), len(wells_ref)

    _, dist_full = _correlation_distance(wells_ref)
    Z_full = linkage(squareform(dist_full, checks=False), method="ward")
    ref_labels = pd.Series(fcluster(Z_full, t=k, criterion="maxclust"), index=wells)

    def _partition(rows):
        sub = wells_ref.iloc[rows]
        # A block sample can leave a well with too few observations to correlate
        # against its neighbours; corr() returns NaN there and _correlation_distance
        # maps that to distance 1.0, which is the honest treatment (unknown =
        # maximally distant) and the same one the full-record path uses.
        _, d = _correlation_distance(sub)
        return fcluster(linkage(squareform(d, checks=False), method="ward"),
                        t=k, criterion="maxclust")

    ref_ids = np.asarray(sorted(ref_labels.unique()))
    ref_arr = ref_labels.values
    intact_counts = np.zeros(len(ref_ids), dtype=np.int64)
    merged_counts = np.zeros(len(ref_ids), dtype=np.int64)
    surviving, any_merge = [], 0

    coassign = np.zeros((n_wells, n_wells), dtype=np.int64)
    n_ok = 0
    for _ in range(n_boot):
        try:
            lab = _partition(_block_sample(n_rows, block, rng))
        except Exception:
            continue
        same = (lab[:, None] == lab[None, :])
        coassign += same.astype(np.int64)
        n_ok += 1
        # Merge bookkeeping on the same replicate. A reference cluster is
        # INTACT when all its members land in one replicate cluster, and MERGED
        # when a replicate cluster it occupies also holds a member of a
        # different reference cluster. Merging is the case median co-assignment
        # is blind to, so it is counted rather than inferred.
        n_surviving, replicate_merged = 0, False
        for ci, cid in enumerate(ref_ids):
            member = ref_arr == cid
            occupied = np.unique(lab[member])
            is_intact = len(occupied) == 1
            shares = bool(np.isin(lab[~member], occupied).any())
            intact_counts[ci] += int(is_intact)
            merged_counts[ci] += int(shares)
            replicate_merged = replicate_merged or shares
            n_surviving += int(is_intact and not shares)
        surviving.append(n_surviving)
        any_merge += int(replicate_merged)
    coassign_df = pd.DataFrame(coassign / max(n_ok, 1), index=wells, columns=wells)

    merge_df = pd.DataFrame({
        "cluster": ref_ids,
        "n_wells": [int((ref_arr == cid).sum()) for cid in ref_ids],
        "intact_rate": intact_counts / max(n_ok, 1),
        "merge_rate": merged_counts / max(n_ok, 1),
    })
    merge_summary = {
        "merge_rate_any": any_merge / max(n_ok, 1),
        "clusters_surviving_mean": float(np.mean(surviving)) if surviving else np.nan,
    }

    stability = {}
    for well in wells:
        mates = ref_labels.index[(ref_labels == ref_labels.loc[well])
                                 & (ref_labels.index != well)]
        stability[well] = np.nan if len(mates) == 0 else coassign_df.loc[well, mates].median()
    per_well = pd.Series(stability, name="stability_months")

    # Split-half: two disjoint block samples, no shared months.
    #
    # The grid is block-aligned, so it tiles n_rows // block whole blocks and
    # leaves a remainder of n_rows % block rows uncovered. Pinning the grid to
    # row 0 leaves the SAME remainder uncovered in every replicate, and because
    # the grid is built from the start of the record that remainder is its most
    # recent months — the newest year of data excluded from the statistic by an
    # accident of arithmetic. The phase is therefore redrawn per replicate, so
    # the uncovered remainder moves and every row is eligible. The alternative,
    # a short final block, was rejected: a partial block does not carry the full
    # seasonal cycle that CLUSTER_MONTH_BLOCK_MONTHS exists to keep intact, and
    # would make the halves unequal in length as well as in phase.
    n_grid = n_rows // block
    max_offset = n_rows - block * n_grid
    n_blocks = n_grid // 2
    aris = []
    for _ in range(n_split):
        try:
            offset = int(rng.integers(0, max_offset + 1))
            starts = rng.permutation(offset + np.arange(n_grid) * block)
            a = np.concatenate([np.arange(s, s + block) for s in starts[:n_blocks]])
            b = np.concatenate([np.arange(s, s + block) for s in starts[n_blocks:2 * n_blocks]])
            aris.append(adjusted_rand_score(_partition(np.sort(a)), _partition(np.sort(b))))
        except Exception:
            continue
    return (per_well, coassign_df, np.asarray(aris, dtype=float),
            merge_df, merge_summary)


def plot_month_stability(well_stab: pd.Series, month_stab: pd.Series,
                         ref_labels: pd.Series, aris: np.ndarray, out_path) -> None:
    """
    Diagnostic figure — NOT a report figure (D-030).

    Left: every well's stability under well-resampling against the same well's
    stability under month-resampling. Points below the 1:1 line are wells whose
    membership is firm against who else is measured but soft against when.
    Right: the distribution of split-half ARI, i.e. how well two disjoint halves
    of the record agree with each other about the whole partition.
    """
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.5), dpi=200)

    for cid in sorted(ref_labels.unique()):
        members = ref_labels.index[ref_labels == cid]
        ax1.scatter(well_stab.reindex(members), month_stab.reindex(members),
                    s=42, alpha=0.85, edgecolor="black", linewidth=0.4,
                    color=CLUSTER_COLOURS.get(int(cid), "#777777"),
                    label=CLUSTER_LABELS.get(int(cid), f"C{int(cid)}"))
    ax1.plot([0, 1], [0, 1], ls="--", color="black", lw=0.9, alpha=0.6)
    ax1.set_xlim(0, 1.02); ax1.set_ylim(0, 1.02)
    ax1.set_xlabel("stability to WHICH WELLS are included\n(bootstrap over wells)")
    ax1.set_ylabel("stability to WHICH MONTHS are included\n(moving-block bootstrap over months)")
    ax1.set_title("Two stabilities, same statistic", fontweight="bold", fontsize=11)
    ax1.grid(alpha=0.35, ls="--")
    ax1.legend(fontsize=7, loc="lower right")

    if len(aris):
        ax2.hist(aris, bins=24, color="#0072B2", alpha=0.85, edgecolor="white")
        ax2.axvline(float(np.mean(aris)), color="red", ls="--", lw=1.4,
                    label=f"mean {np.mean(aris):.2f}")
        ax2.legend(fontsize=9)
    ax2.set_xlabel("adjusted Rand index between two disjoint halves of the record")
    ax2.set_ylabel("replicates")
    ax2.set_title("Does the partition reproduce on another period?",
                  fontweight="bold", fontsize=11)
    ax2.grid(alpha=0.35, ls="--")

    fig.suptitle("Cluster stability diagnostic — diagnostic tier, not a report figure",
                 fontsize=9, y=0.005)
    plt.tight_layout()
    render_figure(plt.gcf(), out_path, facecolor="white")
    plt.close(fig)



# 1.18.0 (Martin 2026-11-24, Paper 1 review: "shouldnt we run the clustering on pre and post dec 2017 to see if the
# clusters hold?"). The path is built from DIR_02 here, not added to utils/paths.py: every pipeline script imports
# paths, so a constant there would move every step's code signature for one file only this script writes.
OUT_02_PERIOD_SPLIT = DIR_02 / "02_14_period_split.csv"
OUT_02_PERIOD_SPLIT_BY_CLUSTER = DIR_02 / "02_15_period_split_by_cluster.csv"   # 1.19.0
OUT_02_PERIOD_SPLIT_MAP = DIR_02 / "02_16_period_split_map.png"                 # 1.19.0
OUT_02_MARGIN_MAP = DIR_02 / "02_17_membership_margin_map.png"                   # 1.25.0


def period_split_by_cluster(rows: pd.DataFrame) -> pd.DataFrame:
    """1.19.0: per full-record cluster, how many wells stay together in each half and where the others go."""
    mixed = {h: {grp for grp, g in rows.groupby(f"{h}_group_raw") if not (g["full_cluster"] == g[f"{h}_cluster"]).any()}
             for h in ("pre", "post")}
    out = []
    for cid, g in rows.groupby("full_cluster"):
        rec = {"Cluster": int(cid), "Cluster_Label": CLUSTER_LABELS.get(int(cid), f"C{int(cid)}"), "n_wells": len(g)}
        for h in ("pre", "post"):
            rec[f"kept_{h}"] = int(g[f"same_{h}"].sum())
            moved = g[~g[f"same_{h}"]]
            rec[f"moved_{h}"] = "; ".join(
                f"{w.upper()}->" + ("mixed" if grp in mixed[h] else f"C{int(c)}")
                for w, c, grp in zip(moved["well"], moved[f"{h}_cluster"], moved[f"{h}_group_raw"]))
        out.append(rec)
    return pd.DataFrame(out)


def plot_period_split_map(rows: pd.DataFrame, out_path) -> None:
    """1.19.0: the full-record partition beside the partitions fitted before and from the split, on the well map.
    Each split group takes the colour of the full-record cluster it was matched to; a group whose matched cluster
    holds none of its members is grey ("mixed"). Wells outside their full-record cluster are outlined and named."""
    loc = pd.read_csv(INT_LOCATIONS)
    loc["k"] = loc["Name"].map(normalize_well_name)
    m = rows.assign(k=rows["well"].map(normalize_well_name)).merge(loc[["k", "E", "N"]], on="k", how="left")
    def colour_of(h):
        lab = m[f"{h}_cluster"]
        mixed = {grp for grp, g in m.groupby(f"{h}_group_raw") if not (g["full_cluster"] == g[f"{h}_cluster"]).any()}
        return [("#9a9a9a" if r[f"{h}_group_raw"] in mixed else CLUSTER_COLOURS.get(int(c), "#777777"))
                for (_, r), c in zip(m.iterrows(), lab)]
    split = pd.Timestamp(MODEL_AB_SPLIT_DATE)
    from utils.config import RECORD_FIT_START
    _w0 = pd.Timestamp(RECORD_FIT_START)   # 1.27.0: "(a) Full record" read as from 2005 (Martin, 2026-11-29)
    panels = [(f"(a) From {_w0:%B %Y}", [CLUSTER_COLOURS.get(int(c), "#777777") for c in m["full_cluster"]], None),
              (f"(b) Before {split:%B %Y}", colour_of("pre"), "pre"),
              (f"(c) From {split:%B %Y}", colour_of("post"), "post")]
    fig, axes = plt.subplots(1, 3, figsize=(11, 4.6), sharex=True, sharey=True)
    for ax, (title, cols, h) in zip(axes, panels):
        moved = np.zeros(len(m), bool) if h is None else ~m[f"same_{h}"].to_numpy(bool)
        ax.scatter(m["E"][~moved], m["N"][~moved], s=55, c=np.array(cols, dtype=object)[~moved], edgecolors="white",
                   linewidths=0.6, zorder=3)
        ax.scatter(m["E"][moved], m["N"][moved], s=70, c=np.array(cols, dtype=object)[moved], edgecolors="black",
                   linewidths=1.5, zorder=4)
        for _, r in m[moved].iterrows():
            ax.annotate(str(r["well"]).upper(), (r["E"], r["N"]), xytext=(4, 3), textcoords="offset points", fontsize=8)
        ax.set_title(title, loc="left"); ax.set_aspect("equal"); ax.grid(alpha=0.25)
        ax.set_xlabel("Easting (m)")
    axes[0].set_ylabel("Northing (m)")
    from matplotlib.lines import Line2D
    handles = [Line2D([], [], marker="o", ls="", mfc=CLUSTER_COLOURS[c], mec="white", ms=8, label=CLUSTER_LABELS[c])
               for c in sorted(CLUSTER_LABELS) if c in CLUSTER_COLOURS]
    handles += [Line2D([], [], marker="o", ls="", mfc="#9a9a9a", mec="white", ms=8, label="mixed group"),
                Line2D([], [], marker="o", ls="", mfc="white", mec="black", mew=1.5, ms=8,
                       label=f"outside its cluster in (a)")]
    fig.legend(handles=handles, loc="lower center", ncol=4, frameon=False)
    plt.tight_layout(rect=(0, 0.09, 1, 1))
    render_figure(fig, out_path, facecolor="white")
    plt.close(fig)


def plot_membership_margin_map(cluster_df: pd.DataFrame, out_path) -> None:
    """1.25.0: every reference well on the site map, coloured by its hydrogeological cluster and marked by its consensus
    margin: a member (filled circle) or a boundary well (hollow circle: margin not significantly above zero, D-379,
    or placed by consensus; D-352 which retired the core/weak tiers). Edge wells (D-349 (8)) are ringed in
    black. Boundary wells are named with their margin. Replaces Script 05's Core/Fuzzy/Spy markers as Paper 1's Figure 5: those
    test a well's correlation with the cluster means, which C2 and C3o share, not how firmly it belongs."""
    import geopandas as gpd
    from matplotlib.lines import Line2D
    from utils.map_utils import load_dem_layer, add_kml_features, add_osm_basemap, add_en_axes
    from utils.paths import DATA_DIR
    loc = pd.read_csv(INT_LOCATIONS)
    loc["k"] = loc["Name"].map(normalize_well_name)
    m = cluster_df.assign(k=cluster_df["Name_Original"].map(normalize_well_name)).merge(
        loc[["k", "E", "N"]], on="k", how="left").dropna(subset=["E", "N"])
    marg = m["Consensus_Margin"].astype(float)
    bnd = m["Boundary"].astype(bool)
    cls = np.where(bnd, "boundary", "member")
    fig, ax = plt.subplots(figsize=(12, 10))
    dem_layer, dem_loaded = load_dem_layer(ax, DATA_DIR)
    if not dem_loaded:
        add_osm_basemap(ax, gpd.GeoDataFrame(m, geometry=gpd.points_from_xy(m["E"], m["N"]), crs="EPSG:27700"))
    add_en_axes(ax)
    if dem_layer is not None and not BW_MODE:
        fig.colorbar(dem_layer, ax=ax, shrink=0.55, pad=0.02, extend="both").set_label(
            "Elevation (m AOD)", rotation=270, labelpad=18)
    feats = add_kml_features(ax, DATA_DIR, include_scrapes=False)
    cols = np.array([CLUSTER_COLOURS.get(int(h), "#777777") for h in m["Hydro_Cluster"]], dtype=object)
    mem = cls == "member"
    ax.scatter(m["E"][mem], m["N"][mem], s=110, c=cols[mem], marker="o", edgecolors="black", linewidths=0.6, zorder=5)
    b = cls == "boundary"
    ax.scatter(m["E"][b], m["N"][b], s=120, facecolors="white", edgecolors=cols[b], marker="o", linewidths=2.2, zorder=5)
    edge = m["Edge"].astype(bool).to_numpy()
    ax.scatter(m["E"][edge], m["N"][edge], s=300, facecolors="none", edgecolors="black", marker="o", linewidths=1.1,
               zorder=4)
    from adjustText import adjust_text
    from utils.config import LABEL_ADJUST_ITER_LIM
    lab = m[cls == "boundary"]
    texts = [ax.text(r["E"], r["N"], f"{str(r['Name_Original']).upper()} {float(r['Consensus_Margin']):.2f}",
                     fontsize=10, zorder=7, bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.8))
             for _, r in lab.iterrows()]
    if texts:
        adjust_text(texts, x=m["E"].to_numpy(dtype=float), y=m["N"].to_numpy(dtype=float), ax=ax,
                    expand=(1.2, 1.4), force_text=(0.4, 0.8), force_static=(0.3, 0.6), min_arrow_len=3,
                    iter_lim=LABEL_ADJUST_ITER_LIM, arrowprops=dict(arrowstyle="-", color="gray", lw=0.6))
    ax.set_title("Cluster membership by consensus margin, reference network", fontweight="bold")
    ax.grid(True, linestyle="--", alpha=0.4)
    n = {c: int((cls == c).sum()) for c in ("member", "boundary")}
    status = [Line2D([], [], marker="o", ls="", mfc="grey", mec="black", ms=9, label=f"member ({n['member']})"),
              Line2D([], [], marker="o", ls="", mfc="white", mec="grey", mew=2.2, ms=9,
                     label=f"boundary: margin not significantly above zero, or placed by consensus ({n['boundary']}; "
                           "named, with margin)"),
              Line2D([], [], marker="o", ls="", mfc="none", mec="black", mew=1.1, ms=15,
                     label=f"edge well, within {LANDCOVER_EDGE_M:g} m of the clearfell or restock")]
    l1 = ax.legend(handles=status, title="Membership", loc="upper left", frameon=True); ax.add_artist(l1)
    hcl = [Line2D([], [], marker="o", ls="", mfc=CLUSTER_COLOURS[c], mec="black", ms=9, label=CLUSTER_LABELS[c])
           for c in sorted(CLUSTER_LABELS) if c in CLUSTER_COLOURS]
    l2 = ax.legend(handles=hcl, title="Cluster", loc="lower right", frameon=True); ax.add_artist(l2)
    if feats:
        dedup = {h.get_label(): h for h in feats}
        ax.legend(handles=list(dedup.values()), title="Site Features", loc="lower left", frameon=True)
    plt.tight_layout()
    render_figure(fig, out_path, facecolor="white")
    plt.close(fig)


def period_split_stability(wells_ref: pd.DataFrame, full_labels: pd.Series, k: int,
                           full_boundary: pd.Series | None = None) -> tuple[pd.DataFrame, dict]:
    """Cluster the record before and after MODEL_AB_SPLIT_DATE separately and compare the partitions.

    The same method as the main partition (Ward's on sqrt(2(1 - r)), k clusters, then placement by bootstrap
    consensus, D-348 (3); the consensus step since 1.27.0), run on each half of the record alone:
    'pre' is every month before MODEL_AB_SPLIT_DATE (to December 2017, the clearfell month), 'post' every month
    from it. A well enters a half only with two full seasonal cycles there (2 x CLUSTER_MONTH_BLOCK_MONTHS
    months). Agreement is the adjusted Rand index (label-free): each half against the full-record partition, and
    the halves against each other on the wells both carry, with a permutation p-value (CLUSTER_BOOT_N shuffles of
    one half's labels, seed CLUSTER_BOOT_SEED). For reading per well, each half's arbitrary cluster ids are matched
    to the canonical ids by the assignment that maximises shared members (Hungarian), so `same_*` says whether a
    well sits in the cluster of the same name.
    """
    from scipy.optimize import linear_sum_assignment
    split = pd.Timestamp(MODEL_AB_SPLIT_DATE)
    min_months = 2 * CLUSTER_MONTH_BLOCK_MONTHS
    halves = {"pre": wells_ref[wells_ref.index < split], "post": wells_ref[wells_ref.index >= split]}
    labels, n_months = {}, {}
    for h, d in halves.items():
        keep = [c for c in d.columns if d[c].notna().sum() >= min_months]
        d = d[keep]
        n_months[h] = int(len(d.index))
        _, sq = _correlation_distance(d)
        ward = fcluster(linkage(squareform(sq, checks=False), method="ward"), t=k, criterion="maxclust")
        # 1.27.0 (Martin, 2026-11-29: "wells that are in c2 in the full record and c3 in both halves. that cant be
        # right"): the full-record partition is Ward's cut placed by bootstrap consensus (D-348 (3)), so each half is
        # placed the same way. Before 1.27.0 the halves were the raw Ward cut, and wells that correlate more with C2
        # than with C3 in both halves (D9, D38, T41A) were read as having moved.
        cons = consensus_membership(d, ward, k)
        raw = pd.Series(cons["Cluster"].values, index=d.columns)
        ct = pd.crosstab(full_labels.reindex(raw.index), raw)
        r_idx, c_idx = linear_sum_assignment(-ct.values)
        to_canon = {ct.columns[c]: ct.index[r] for r, c in zip(r_idx, c_idx)}
        labels[h] = raw.map(lambda v: to_canon.get(v, np.nan))
        labels[h + "_raw"] = raw
        ctw = pd.crosstab(full_labels.reindex(d.columns), ward)
        rw, cw = linear_sum_assignment(-ctw.values)
        to_w = {ctw.columns[c]: ctw.index[r] for r, c in zip(rw, cw)}
        labels[h + "_ward"] = pd.Series(ward, index=d.columns).map(lambda v: to_w.get(v, np.nan))
        labels[h + "_margin"] = cons["Consensus_Margin"]
    rows = pd.DataFrame({"well": full_labels.index, "full_cluster": full_labels.values})
    if full_boundary is not None:
        rows["full_boundary"] = rows["well"].map(full_boundary).astype(bool)
    for h in ("pre", "post"):
        rows[f"{h}_cluster"] = rows["well"].map(labels[h])
        rows[f"{h}_group_raw"] = rows["well"].map(labels[h + "_raw"])
        rows[f"same_{h}"] = rows[f"{h}_cluster"] == rows["full_cluster"]
        rows[f"{h}_ward_cluster"] = rows["well"].map(labels[h + "_ward"])
        rows[f"{h}_margin"] = rows["well"].map(labels[h + "_margin"])
    stats = {}
    for h in ("pre", "post"):
        w = labels[h + "_raw"].index
        stats[f"ari_{h}_full"] = float(adjusted_rand_score(full_labels.reindex(w).values, labels[h + "_raw"].values))
        stats[f"n_wells_{h}"] = int(len(w))
        stats[f"n_months_{h}"] = n_months[h]
        stats[f"same_share_{h}"] = float(rows.loc[rows["well"].isin(w), f"same_{h}"].mean())
        stats[f"ari_{h}_full_ward"] = float(adjusted_rand_score(full_labels.reindex(w).values,
                                                                labels[h + "_ward"].reindex(w).values))
        mv = rows[rows["well"].isin(w) & ~rows[f"same_{h}"]]
        stats[f"n_moved_{h}"] = int(len(mv))
        if full_boundary is not None:
            stats[f"n_moved_{h}_boundary"] = int(mv["full_boundary"].sum())
    both = labels["pre_raw"].index.intersection(labels["post_raw"].index)
    a_, b_ = labels["pre_raw"].reindex(both).values, labels["post_raw"].reindex(both).values
    ari = float(adjusted_rand_score(a_, b_))
    rng = np.random.default_rng(CLUSTER_BOOT_SEED)
    null = np.array([adjusted_rand_score(a_, rng.permutation(b_)) for _ in range(CLUSTER_BOOT_N)])
    # 1.27.0: the halves' raw Ward cuts against each other, the like-for-like comparison with the random-halves null
    # (split_half_ari, which forms each half by Ward's cut alone)
    stats["ari_pre_post_ward"] = float(adjusted_rand_score(labels["pre_ward"].reindex(both).values,
                                                           labels["post_ward"].reindex(both).values))
    stats.update(ari_pre_post=ari, ari_pre_post_p=float((1 + (null >= ari).sum()) / (1 + len(null))),
                 n_wells_both=int(len(both)),
                 same_share_both=float((rows.set_index("well").reindex(both)[["same_pre", "same_post"]].all(axis=1)).mean()))
    return rows, stats

def run_stability_diagnostics(wells_ref: pd.DataFrame) -> ReportNumbers:
    """
    Runs the full stability-diagnostics block:

      1. k-sweep (silhouette, Calinski-Harabasz, merge distance) over k=2..10
      2. Bootstrap stability at each k in K_RANGE_BOOTSTRAP
      3. Writes per-well stability CSV, per-k membership CSVs, summary CSV,
         and a co-assignment heatmap per k
      4. Prints cluster memberships at each candidate k so forest-wells-
         aggregation can be inspected

    Outputs land in outputs/02_clustering/.
    """
    print("\n--- Cluster Stability Diagnostics ---")

    # 1. k-sweep
    step(f"k-sweep validation (k={CLUSTER_K_SWEEP_MIN}..{CLUSTER_K_SWEEP_MAX})...")
    sweep = k_sweep_validation(wells_ref, range(CLUSTER_K_SWEEP_MIN, CLUSTER_K_SWEEP_MAX + 1))
    print(sweep.round(3).to_string())
    best_sil_k = int(sweep["silhouette"].idxmax())
    best_ch_k  = int(sweep["calinski_harabasz"].idxmax())
    print(f"    Silhouette favours k = {best_sil_k}")
    print(f"    Calinski-Harabasz favours k = {best_ch_k}")

    # --- §4.2 traceable Fig 6 validation metrics ---------------------------
    sweep_out = sweep.reset_index().rename(columns={"index": "k"})
    if "k" not in sweep_out.columns:
        sweep_out.insert(0, "k", sweep.index)
    sweep_out.to_csv(OUT_02_K_SWEEP, index=False)
    step(f"Saved k-sweep validation: {OUT_02_K_SWEEP.name}")
    rr = ReportNumbers()
    # 1.15.0 (J-31): the cluster-mean hydrograph window as ISO dates, for the documents' date fields
    rr.add("cluster_hydro_window_start", CLUSTER_HYDRO_WINDOW_START, unit="date",
           note="first month of the cluster-mean hydrographs (config.CLUSTER_HYDRO_WINDOW_START)")
    rr.add("cluster_hydro_window_end", CLUSTER_HYDRO_WINDOW_END, unit="date",
           note="last month of the cluster-mean hydrographs (config.CLUSTER_HYDRO_WINDOW_END)")
    rr.add(f"silhouette_k{NUM_CLUSTERS}", float(sweep.loc[NUM_CLUSTERS, "silhouette"]), unit="",   # 1.23.0: was "_k5"
           era=f"k={NUM_CLUSTERS}", note="silhouette at chosen k on the 66-well reference network")
    rr.add("calinski_harabasz_k5", float(sweep.loc[NUM_CLUSTERS, "calinski_harabasz"]), unit="",
           era=f"k={NUM_CLUSTERS}", note="Calinski-Harabasz at chosen k")
    rr.add("merge_distance_k5", float(sweep.loc[NUM_CLUSTERS, "merge_distance"]), unit="",
           era=f"k={NUM_CLUSTERS}", note="Ward merge distance at chosen k")
    rr.add("silhouette_peak_k", best_sil_k, unit="",
           note=f"k maximising silhouette (={float(sweep['silhouette'].max()):.3f})")
    rr.add("calinski_harabasz_peak_k", best_ch_k, unit="",
           note=f"k maximising Calinski-Harabasz (={float(sweep['calinski_harabasz'].max()):.2f})")
    for _k in sweep.index:
        if _k == NUM_CLUSTERS:
            continue                                   # the chosen k's key is the row above; one key, one row
        rr.add(f"silhouette_k{_k}", float(sweep.loc[_k, "silhouette"]), unit="",
               era=f"k={_k}", note="per-k silhouette (Fig 6 series)")
    # 1.29.0 (J-49): the height ratio for every k of the sweep, Mojena's rule, and the smallest cluster at the chosen k
    for _k in sweep.index:
        _hr = sweep.loc[_k, "height_ratio"]
        if np.isfinite(_hr):
            rr.add(f"height_ratio_k{_k}", float(_hr), unit="", era=f"k={_k}",
                   note="Ward merge height that ends the k-partition (k to k-1 clusters) over the one that starts it "
                        "(k+1 to k); 02_06 height_ratio; D-348 chooses k by the largest")
    _mh = sweep.attrs.get("merge_heights")
    if _mh is not None and len(_mh) > 2:
        for _c, _tag in ((1.25, "c1p25"), (2.75, "c2p75")):
            rr.add(f"mojena_k_{_tag}", mojena_k(_mh, _c), unit="", era=f"c={_c}",
                   note=f"Mojena's upper-tail rule on the reference tree (clustering window, sample sd of all merge "
                        f"heights): k at c = {_c}")
    rr.add("cluster_min_size", int(sweep.loc[NUM_CLUSTERS, "min_cluster_size"]), unit="wells",
           era=f"k={NUM_CLUSTERS}", note="smallest Ward cluster at the chosen k (02_06 min_cluster_size)")
    # --- month-wise stability (D-030) ---------------------------------------
    # Runs at the chosen k only: it is the partition the report uses, and the
    # k-sweep below already covers the shape of the alternatives.
    step(f"Month-wise stability at k={NUM_CLUSTERS} "
         f"({CLUSTER_MONTH_BOOT_N} block resamples, "
         f"{CLUSTER_MONTH_BLOCK_MONTHS}-month blocks)...")
    _, dist_ref = _correlation_distance(wells_ref)
    ref_labels_k = pd.Series(
        fcluster(linkage(squareform(dist_ref, checks=False), method="ward"),
                 t=NUM_CLUSTERS, criterion="maxclust"),
        index=wells_ref.columns)
    (month_stab, _month_coassign, splithalf,
     merge_df, merge_summary) = month_bootstrap_stability(wells_ref, k=NUM_CLUSTERS)
    well_stab_k, _ = bootstrap_cluster_stability(wells_ref, k=NUM_CLUSTERS)

    month_df = pd.DataFrame({
        "record": "well",
        "well": wells_ref.columns,
        "cluster": ref_labels_k.reindex(wells_ref.columns).values,
        "stability_wells": well_stab_k.reindex(wells_ref.columns).values,
        "stability_months": month_stab.reindex(wells_ref.columns).values,
    }).sort_values(["cluster", "well"])
    # The split-half replicates belong in the artefact, not only in the summary
    # keys: without them the distribution behind cluster_splithalf_ari_p05/p95
    # cannot be re-derived from the outputs. There are CLUSTER_MONTH_SPLIT_N of
    # them against one row per well, so they are carried as a second block of
    # rows rather than a column, discriminated by `record`.
    ari_df = pd.DataFrame({
        "record": "splithalf_replicate",
        "replicate": np.arange(len(splithalf)),
        "splithalf_ari": splithalf,
    })
    # Third block: why the two statistics differ. Median co-assignment stays
    # high when whole reference clusters collapse together, because every
    # within-cluster pair is still co-assigned; the ARI does not. Publishing
    # both statistics without the merge rates would leave that gap unexplainable
    # from the outputs.
    merge_block = merge_df.assign(record="cluster_merge")
    month_df = pd.concat([month_df, ari_df, merge_block], ignore_index=True)
    # The three blocks carry different columns, so concatenation leaves gaps and
    # would upcast the counting columns to float - a cluster written as 1.0.
    # Nullable Int64 keeps them integral with blanks. This is a dtype choice,
    # not rounding: no value is altered.
    for _col in ("cluster", "replicate", "n_wells"):
        month_df[_col] = month_df[_col].astype("Int64")
    month_df.to_csv(OUT_02_MONTH_STABILITY, index=False)
    step(f"Saved month-wise stability: {OUT_02_MONTH_STABILITY.name}")

    plot_month_stability(well_stab_k, month_stab, ref_labels_k, splithalf,
                         OUT_02_MONTH_STABILITY_FIG)
    saved(f"{OUT_02_MONTH_STABILITY_FIG.name}")

    info(f"  stability to which WELLS : median "
         f"{float(np.nanmedian(well_stab_k)):.3f}")
    info(f"  stability to which MONTHS: median "
         f"{float(np.nanmedian(month_stab)):.3f}")
    if len(splithalf):
        info(f"  split-half ARI: mean {float(np.mean(splithalf)):.3f} "
             f"(5-95th pct {float(np.percentile(splithalf, 5)):.3f}-"
             f"{float(np.percentile(splithalf, 95)):.3f}, "
             f"{len(splithalf)} replicates)")
    info(f"  reference clusters surviving intact and unmerged: "
         f"{merge_summary['clusters_surviving_mean']:.3f} of {NUM_CLUSTERS} "
         f"(>=2 clusters collapsed together in "
         f"{merge_summary['merge_rate_any']:.3f} of replicates)")

    # The two statistics answer different questions and both are published, so
    # the guard is on their DIVERGENCE, not on their order. The old guard fired
    # only when the month-wise median fell below the well-wise one, which the
    # merge degeneracy makes essentially impossible: merging drives the median
    # UP. A wide gap means the co-assignment figure is being carried by merging
    # and must not be quoted as reproducibility on its own.
    if len(splithalf):
        gap = float(np.nanmedian(month_stab)) - float(np.mean(splithalf))
        if gap > CLUSTER_MONTH_DEGENERACY_GAP:
            warn(f"  month-wise co-assignment {float(np.nanmedian(month_stab)):.3f} "
                 f"exceeds split-half ARI {float(np.mean(splithalf)):.3f} by "
                 f"{gap:.3f}, over the {CLUSTER_MONTH_DEGENERACY_GAP} alert gap: "
                 f"co-assignment is inflated by whole-cluster merging "
                 f"(merge rate {merge_summary['merge_rate_any']:.3f}) and is not "
                 "a reproducibility statistic - quote both (D-030)")

    rr.add("cluster_stability_wells_median", float(np.nanmedian(well_stab_k)),
           unit="", era=f"k={NUM_CLUSTERS}",
           note="median per-well co-assignment, bootstrap over wells")
    rr.add("cluster_stability_months_median", float(np.nanmedian(month_stab)),
           unit="", era=f"k={NUM_CLUSTERS}",
           note=f"median per-well co-assignment, {CLUSTER_MONTH_BLOCK_MONTHS}-month "
                "moving-block bootstrap over months")
    if len(splithalf):
        rr.add("cluster_splithalf_ari_mean", float(np.mean(splithalf)), unit="",
               era=f"k={NUM_CLUSTERS}",
               note="ARI between partitions from two disjoint block samples of the record")
        rr.add("cluster_splithalf_ari_p05", float(np.percentile(splithalf, 5)), unit="",
               era=f"k={NUM_CLUSTERS}", note="5th percentile of the split-half ARI")
        rr.add("cluster_splithalf_ari_p95", float(np.percentile(splithalf, 95)), unit="",
               era=f"k={NUM_CLUSTERS}", note="95th percentile of the split-half ARI")
    rr.add("cluster_month_merge_rate", float(merge_summary["merge_rate_any"]), unit="",
           era=f"k={NUM_CLUSTERS}",
           note="fraction of month-bootstrap replicates in which two or more reference "
                "clusters collapsed into one; median co-assignment is blind to this")
    rr.add("cluster_month_clusters_surviving_mean",
           float(merge_summary["clusters_surviving_mean"]), unit="",
           era=f"k={NUM_CLUSTERS}",
           note="mean count of reference clusters surviving a month-bootstrap replicate "
                "both intact and unmerged")

    n_saved = rr.save(OUT_02_REPORT_NUMBERS)
    step(f"Saved report numbers: {OUT_02_REPORT_NUMBERS.name} ({n_saved} rows)")

    # Extended validation plot: silhouette, CH, merge distance
    fig, axes = plt.subplots(1, 3, figsize=(16, 4.5), dpi=200)
    axes[0].plot(sweep.index, sweep["silhouette"], marker="o", color="#D55E00")
    axes[0].axvline(NUM_CLUSTERS, color="red", ls="--", alpha=0.6, label=f"current k={NUM_CLUSTERS}")
    axes[0].axvline(best_sil_k, color="green", ls=":", alpha=0.8, label=f"peak k={best_sil_k}")
    axes[0].set_title("Silhouette (higher = better)", fontweight="bold")
    axes[0].set_xlabel("k"); axes[0].set_ylabel("Silhouette"); axes[0].legend(fontsize=8)
    axes[0].grid(alpha=0.4, ls="--")

    axes[1].plot(sweep.index, sweep["calinski_harabasz"], marker="s", color="#0072B2")
    axes[1].axvline(NUM_CLUSTERS, color="red", ls="--", alpha=0.6)
    axes[1].axvline(best_ch_k, color="green", ls=":", alpha=0.8, label=f"peak k={best_ch_k}")
    axes[1].set_title("Calinski-Harabasz (higher = better)", fontweight="bold")
    axes[1].set_xlabel("k"); axes[1].set_ylabel("CH score"); axes[1].legend(fontsize=8)
    axes[1].grid(alpha=0.4, ls="--")

    axes[2].plot(sweep.index, sweep["merge_distance"], marker="^", color="#009E73")
    axes[2].axvline(NUM_CLUSTERS, color="red", ls="--", alpha=0.6)
    axes[2].set_title("Ward merge distance (elbow)", fontweight="bold")
    axes[2].set_xlabel("k"); axes[2].set_ylabel("Merge distance")
    axes[2].grid(alpha=0.4, ls="--")

    plt.tight_layout()
    render_figure(plt.gcf(), OUT_02_VALIDATION_EXTENDED, facecolor="white")
    plt.close(fig)
    saved(f"{OUT_02_VALIDATION_EXTENDED.name}")

    # 2. Bootstrap stability across candidate k values
    summary_rows = []
    per_well_by_k = {}
    for k in K_RANGE_BOOTSTRAP:
        step(f"Bootstrap stability at k={k} ({N_BOOTSTRAP} resamples)...")
        stability, coassign = bootstrap_cluster_stability(wells_ref, k=k)
        per_well_by_k[k] = stability

        # Reference fit at this k, used for membership table and heatmap ordering.
        _, dist_square = _correlation_distance(wells_ref)
        Z = linkage(squareform(dist_square, checks=False), method="ward")
        ref_labels = pd.Series(fcluster(Z, t=k, criterion="maxclust"),
                               index=wells_ref.columns, name=f"cluster_k{k}")

        # Membership CSV so the forest-wells question can be inspected directly.
        membership = pd.DataFrame({
            "well": wells_ref.columns,
            f"cluster_k{k}": ref_labels.values,
            "stability": stability.reindex(wells_ref.columns).values,
        })
        # At the chosen k only, carry the month-wise column alongside. `stability`
        # keeps its name and meaning (bootstrap over WELLS) so existing consumers
        # - Scripts 20, 26, 30, 33 - are untouched (D-030).
        if k == NUM_CLUSTERS:
            membership["stability_months"] = month_stab.reindex(wells_ref.columns).values
        membership = membership.sort_values([f"cluster_k{k}", "well"])
        mem_path = str(OUT_02_MEMBERSHIP_SWEEP).format(k=k)
        membership.to_csv(mem_path, index=False)
        print(f"    Saved membership: {mem_path}")

        # Co-assignment heatmap at this k.
        hm_path = str(OUT_02_COASSIGN_HEATMAP).format(k=k)
        plot_coassignment_heatmap(coassign, ref_labels, k, hm_path)
        print(f"    Saved heatmap:    {hm_path}")

        # Per-cluster summary stats. At the chosen k the raw fcluster ids are
        # remapped to the canonical ids and labelled from config.CLUSTER_LABELS, so
        # the summary can be cited by name (report8 §3.2.3 quotes it per cluster);
        # at any other k there is no canonical partition and the label says so.
        if k == NUM_CLUSTERS:
            _raw2can = _remap_cluster_ids_by_anchor(ref_labels.values, wells_ref.columns.tolist(), CLUSTER_ID_ANCHORS)
            # T-91: canonical (k=NUM_CLUSTERS) cluster of each reference well,
            # kept for the k=NUM_CLUSTERS+1 split-check below — K_RANGE_BOOTSTRAP
            # is ascending, so this is populated before that k is reached.
            _canonical_by_well = {w: _raw2can[int(rid)]
                                   for w, rid in zip(wells_ref.columns, ref_labels.values)}
        for cid, grp in membership.groupby(f"cluster_k{k}"):
            median_stab = grp["stability"].median()
            min_stab    = grp["stability"].min()
            canon = _raw2can[int(cid)] if k == NUM_CLUSTERS else None
            summary_rows.append({
                "k": k,
                "cluster": int(cid),
                "cluster_canonical": canon if canon is not None else "",
                "cluster_label": CLUSTER_LABELS.get(canon, f"C{canon}") if canon is not None else f"k{k} raw {int(cid)} (non-canonical)",
                "n_wells": len(grp),
                "median_stability": median_stab,
                "min_stability": min_stab,
                "members": ",".join(grp["well"].tolist()),
            })

        # Print a compact membership view for eyeballing.
        print(f"    Memberships at k={k}:")
        for cid, grp in membership.groupby(f"cluster_k{k}"):
            names = ", ".join(grp["well"].tolist())
            print(f"      C{int(cid)} (n={len(grp)}, median stab="
                  f"{grp['stability'].median():.2f}): {names}")

        # T-91: report10 §5.1 (S.19.2) cites how each canonical cluster
        # fragments at the next finer partition (k = NUM_CLUSTERS + 1) — whether
        # it splits (and into what sizes) or stays intact. Computed from
        # membership (this k's raw fit) against _canonical_by_well (the
        # k=NUM_CLUSTERS fit captured above), both already in memory.
        if k == NUM_CLUSTERS + 1 and '_canonical_by_well' in dir():
            _canon_series = pd.Series(_canonical_by_well)
            _fine_series = membership.set_index("well")[f"cluster_k{k}"]
            for _canon_cid in sorted(set(_canonical_by_well.values())):
                _canon_label = CLUSTER_LABELS.get(_canon_cid, f"C{_canon_cid}")
                _members = _canon_series[_canon_series == _canon_cid].index
                _fine_groups = _fine_series.reindex(_members).value_counts().sort_index()
                _sizes = "+".join(str(int(v)) for v in sorted(_fine_groups.values, reverse=True))
                rr.add(f"{_canon_label.split()[0]}_k{k}_n_subgroups", int(len(_fine_groups)),
                       unit="count", era=f"k={k}",
                       note=f"number of k={k} raw clusters that {_canon_label}'s "
                            f"{len(_members)} k={NUM_CLUSTERS} members fall into "
                            f"(1 = stays intact); split sizes {_sizes}")
                # 1.29.0 (J-49): the split sizes as numbers, largest first
                for _j, _n in enumerate(sorted(_fine_groups.values, reverse=True), start=1):
                    rr.add(f"{_canon_label.split()[0]}_k{k}_subgroup_size_{_j}", int(_n), unit="wells",
                           era=f"k={k}", note=f"size of the {_j}. largest k={k} raw cluster among "
                                              f"{_canon_label}'s k={NUM_CLUSTERS} members")
            n_saved_split = rr.save(OUT_02_REPORT_NUMBERS)
            step(f"Saved report numbers: {OUT_02_REPORT_NUMBERS.name} "
                 f"({n_saved_split} rows, with the k={k} split check)")

    # 3. Summary CSV (all k values, per cluster)
    summary = pd.DataFrame(summary_rows)
    summary.to_csv(OUT_02_STABILITY_SUMMARY, index=False)
    step(f"Saved stability summary: {OUT_02_STABILITY_SUMMARY.name}")
    # the per-cluster medians report8 §3.2.3 quotes, by canonical label
    for _, r in summary[summary["k"] == NUM_CLUSTERS].iterrows():
        rr.add("cluster_stability_median", float(r["median_stability"]), well=str(r["cluster_label"]),
               era=f"k={NUM_CLUSTERS}", unit="",
               note=f"median per-well co-assignment over {N_BOOTSTRAP} well resamples; n = {int(r['n_wells'])}")
    # 1.13.0 (emit-first, report9 §4.2): "four of the five clusters ... median per-well co-assignment
    # >= X" — the lowest cluster median once the least stable cluster is set aside (no stability
    # threshold is defined in config, so the excluded cluster is the weakest, not one below a cut)
    _meds = summary.loc[summary["k"] == NUM_CLUSTERS, "median_stability"].astype(float).sort_values()
    if len(_meds) > 1:
        rr.add(f"cluster_stability_median_min_stable_k{NUM_CLUSTERS}", float(_meds.iloc[1]), unit="",
               era=f"k={NUM_CLUSTERS}",
               note=f"lowest per-cluster median co-assignment among the {len(_meds) - 1} most stable of the "
                    f"{len(_meds)} k={NUM_CLUSTERS} clusters (least stable set aside), {N_BOOTSTRAP} resamples. "
                    f"report9 §4.2 stability bound")
    rr.add("bootstrap_n_resamples", N_BOOTSTRAP, unit="count", note="config.CLUSTER_BOOT_N")
    rr.add("bootstrap_k_min", min(K_RANGE_BOOTSTRAP), unit="", note="config.CLUSTER_BOOT_K_RANGE")
    rr.add("bootstrap_k_max", max(K_RANGE_BOOTSTRAP), unit="", note="config.CLUSTER_BOOT_K_RANGE")
    n_saved = rr.save(OUT_02_REPORT_NUMBERS)          # rewritten with the bootstrap rows added
    step(f"Saved report numbers: {OUT_02_REPORT_NUMBERS.name} ({n_saved} rows, with the bootstrap medians)")

    # 4. Per-well stability across k (long form)
    per_well_long = pd.concat(
        [s.rename("stability").to_frame().assign(k=k).reset_index().rename(columns={"index": "well"})
         for k, s in per_well_by_k.items()],
        ignore_index=True,
    )
    per_well_long.to_csv(OUT_02_STABILITY_PER_WELL, index=False)
    step(f"Saved per-well stability: {OUT_02_STABILITY_PER_WELL.name}")

    # 5. Quick-look conclusions
    print("\n--- Stability diagnostics: quick look ---")
    for k in K_RANGE_BOOTSTRAP:
        s = per_well_by_k[k].dropna()
        frac_robust    = (s >= 0.9).mean()
        frac_borderline = ((s >= 0.7) & (s < 0.9)).mean()
        frac_fragile   = (s < 0.7).mean()
        print(f"  k={k}: median stab={s.median():.2f}  "
              f"robust (>=0.9): {frac_robust:.0%}  "
              f"borderline (0.7-0.9): {frac_borderline:.0%}  "
              f"fragile (<0.7): {frac_fragile:.0%}")
    print("-----------------------------------------\n")
    return rr


def add_cluster_geography_numbers(rr: ReportNumbers, cluster_df: pd.DataFrame) -> None:
    """
    Emit, per canonical cluster, the ground-elevation range of its members and
    the member that sits furthest from any other member of the same cluster —
    its distance to that nearest member, its elevation, and the elevation range
    of the cluster without it.

    Why: report8 §3.2.3 describes CEH11 as C1's geographically isolated member
    ("8.5--10.9 m AOD ... 3.5 m AOD ... approximately 1.7 km from the nearest
    C1 well"), and none of those figures was emitted by any script — they were
    read off 01_locations.csv by hand. The partition is behavioural, so the
    geography is a property to REPORT about each cluster, not an input to it;
    computing it for every cluster keeps the passage honest if a rerun moves
    the isolated member. Distances are planar (E, N in metres); elevations are
    ground_elev_m from Script 01 (DGPS where surveyed).
    """
    loc = pd.read_csv(INT_LOCATIONS)
    loc = loc.set_index(loc["Match_ID"].map(normalize_well_name))
    for cid, grp in cluster_df.groupby("Cluster"):
        label = CLUSTER_LABELS.get(int(cid), f"C{int(cid)}")
        members = [normalize_well_name(m) for m in grp["Match_ID"]]
        sub = loc.reindex(members)
        missing = sub.index[sub["E"].isna() | sub["ground_elev_m"].isna()].tolist()
        if missing:
            warn(f"  {label}: no location or elevation for {missing}; geography rows skip them")
            sub = sub.dropna(subset=["E", "N", "ground_elev_m"])
        if len(sub) < 2:
            continue
        rr.add("cluster_ground_elev_min_m", float(sub["ground_elev_m"].min()), unit="m AOD", well=label,
               note=f"lowest member: {sub['ground_elev_m'].idxmin()} (01_locations.csv ground_elev_m)")
        rr.add("cluster_ground_elev_max_m", float(sub["ground_elev_m"].max()), unit="m AOD", well=label,
               note=f"highest member: {sub['ground_elev_m'].idxmax()}")
        e, n = sub["E"].to_numpy(), sub["N"].to_numpy()
        d = np.hypot(e[:, None] - e[None, :], n[:, None] - n[None, :])
        np.fill_diagonal(d, np.inf)
        nearest = d.min(axis=1)
        i = int(np.argmax(nearest))
        iso, near = sub.index[i], sub.index[int(np.argmin(d[i]))]
        rest = sub.drop(index=iso)
        rr.add("cluster_isolated_well", iso, unit="", well=label,
               note="member furthest from any other member of the same cluster (planar E/N)")
        # the two rows ABOUT the isolated well carry its name as the Well and the
        # cluster as the Era, so a sentence naming "CEH11" reaches them
        rr.add("cluster_isolated_nearest_dist_m", float(nearest[i]), unit="m", well=iso, era=label,
               note=f"{iso} to its nearest {label} member, {near}")
        rr.add("cluster_isolated_ground_elev_m", float(sub.loc[iso, "ground_elev_m"]), unit="m AOD",
               well=iso, era=label, note=f"ground elevation of {iso}, {label}'s most isolated member")
        rr.add("cluster_others_ground_elev_min_m", float(rest["ground_elev_m"].min()), unit="m AOD",
               well=label, note=f"the cluster without {iso}")
        rr.add("cluster_others_ground_elev_max_m", float(rest["ground_elev_m"].max()), unit="m AOD",
               well=label, note=f"the cluster without {iso}")
        info(f"  {label}: elevations {sub['ground_elev_m'].min():.3f}-{sub['ground_elev_m'].max():.3f} m AOD; "
             f"most isolated {iso} ({nearest[i]:.0f} m from {near})")


def _water_balance_panel_series():
    """1.25.0: the leveled cumulative P - PET and its 12-month rolling mean, as Script 00's short water-balance panel
    draws them. Shared by 02_03 panel (a) and the spaghetti figure's top panel, so the two cannot drift.
    Returns (climate_clip, cum_balance_corrected, net_roll_12_plot, detrend_mean)."""
    climate = pd.read_csv(INT_CLIMATE, index_col=0, parse_dates=True).sort_index()
    wells = pd.read_csv(INT_WELLS_CLEAN, index_col=0, parse_dates=True).sort_index()
    wells = wells.apply(pd.to_numeric, errors="coerce")

    # Match script 00 short-profile well selection and overlap window exactly.
    subset = wells.loc[wells.index <= REFERENCE_CUTOFF].copy()
    valid_counts = subset.notna().sum(axis=0)
    keep = valid_counts[valid_counts >= MIN_RECORD_MONTHS].index.tolist()
    wells_short = wells[keep].copy()
    row_has_any_obs = wells_short.notna().any(axis=1)
    if not row_has_any_obs.any():
        raise ValueError("No valid well observations found for short-profile overlap window.")

    overlap_idx = wells_short.index[row_has_any_obs]
    analysis_start = overlap_idx.min()
    analysis_end = overlap_idx.max()

    climate_clip = climate.loc[(climate.index >= analysis_start) & (climate.index <= analysis_end)].copy()
    climate_clip["P_mm"] = climate_clip["P_m"] * 1000.0
    climate_clip["PET_mm"] = climate_clip["PET"] * 1000.0

    # Match script 00 short-profile detrending baseline.
    full_balance = (climate["P_m"] * 1000.0) - (climate["PET"] * 1000.0)
    detrend_window = full_balance.loc[(full_balance.index >= DETREND_START) & (full_balance.index <= DETREND_END)]
    if detrend_window.empty:
        raise ValueError("No climate rows in detrending window Dec 2004-Dec 2025.")
    detrend_mean = float(detrend_window.mean(skipna=True))

    net_balance = climate_clip["P_mm"] - climate_clip["PET_mm"]
    net_corrected = net_balance - detrend_mean
    cum_balance_corrected = net_corrected.fillna(0).cumsum()
    net_roll_12 = net_corrected.rolling(12, min_periods=6).mean()

    # Suppress 12-month trend in first 12 months, same as script 00 short.
    if len(climate_clip.index) >= 12:
        trend_mask = np.arange(len(climate_clip.index)) >= 12
        net_roll_12_plot = net_roll_12.where(trend_mask, np.nan)
    else:
        net_roll_12_plot = net_roll_12 * np.nan

    return climate_clip, cum_balance_corrected, net_roll_12_plot, detrend_mean


def make_cluster_hydrograph_wb_figure() -> pd.DataFrame:
    """Create 02_03 with top panel matching script 00 short water-balance panel.

    Returns the panel (b) frame: one column per canonical cluster ("C1".."C5"),
    the monthly mean of the member wells over CLUSTER_HYDRO_WINDOW_START/_END,
    in m relative to ground (negative below). add_cluster_mean_level_numbers()
    emits its column means, so the numbers are the lines the figure draws."""
    climate_clip, cum_balance_corrected, net_roll_12_plot, detrend_mean = _water_balance_panel_series()

    # Build cluster hydrographs directly from wells_clean and cluster assignments
    # so this figure is self-contained and independent of script 03 output.
    # Uses raw depth-to-water (not mAOD) so the y-axis reflects actual water
    # table depth below ground surface.
    cluster_df_local = pd.read_csv(INT_CLUSTER_STATS)
    wells_all = pd.read_csv(INT_WELLS_CLEAN, index_col=0, parse_dates=True)
    wells_all = wells_all.apply(pd.to_numeric, errors="coerce")

    regional = pd.DataFrame(index=wells_all.index)
    # 1.22.0 (D-348): one column per cluster-level GROUP, from its cluster-level members only
    for cid in sorted(pd.to_numeric(cluster_df_local["Cluster"], errors="coerce").dropna().astype(int).unique()):
        members = cluster_level_members(cluster_df_local, cid)
        available = [c for c in members if c in wells_all.columns]
        if available:
            regional[f"C{cid}"] = wells_all[available].mean(axis=1)

    # 1.27.0 (Martin, 2026-11-29: "we should show the well records from 2005 - we just need to add a line to indicate
    # the 2010 start of the clustering"): panel (b) draws every month from the first reading to the window's end,
    # with a line at CLUSTER_HYDRO_WINDOW_START; the returned frame, and the means quoted from it, keep the window.
    regional_plot = regional.loc[regional.index <= CLUSTER_HYDRO_WINDOW_END].dropna(how="all")
    regional = regional.loc[
        (regional.index >= CLUSTER_HYDRO_WINDOW_START)
        & (regional.index <= CLUSTER_HYDRO_WINDOW_END)
    ]

    dates = climate_clip.index
    print(
        f"Long-term mean P-PET ({DETREND_START.date()} to {DETREND_END.date()}): "
        f"{detrend_mean:.2f} mm/month"
    )
    print(
        f"Study period: {dates.min().date()} to {dates.max().date()} "
        f"({len(dates)} months)"
    )
    print(
        f"Cumulative anomaly range: {cum_balance_corrected.min():.1f} to "
        f"{cum_balance_corrected.max():.1f} mm"
    )

    fig = plt.figure(figsize=(13, 8), dpi=300)
    gs = GridSpec(2, 1, height_ratios=[1, 2.8], hspace=0.08)

    ax_wb = fig.add_subplot(gs[0])
    ax_h = fig.add_subplot(gs[1], sharex=ax_wb)

    # Panel (a): copied styling/logic from script 00 short water-balance panel.
    ax_wb.plot(dates, cum_balance_corrected, color="#0072B2", linewidth=2.2, label="Leveled cumulative (P-PET)")
    ax_wb.plot(
        dates,
        net_roll_12_plot,
        color="#D55E00",
        linewidth=1.5,
        linestyle="--",
        label="12-month rolling mean (corrected net)",
    )
    ax_wb.axhline(0, color="black", linestyle=":", linewidth=1.0, alpha=0.7)
    ax_wb.set_ylabel("Water balance (mm)", fontsize=9)
    ax_wb.grid(axis="y", linestyle=":", alpha=0.35)
    ax_wb.legend(loc="upper left", frameon=False, ncol=1, fontsize=8)
    ax_wb.tick_params(labelbottom=False, bottom=False)
    ax_wb.set_title("(a)", fontsize=9, loc="left", pad=3)
    ax_wb.xaxis.set_major_locator(mdates.YearLocator(5))
    ax_wb.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax_wb.tick_params(axis="x", rotation=45)
    ax_wb.text(
        0.99,
        0.96,
        f"Detrending mean (Dec 2004-Dec 2025): {detrend_mean:+.2f} mm/month",
        transform=ax_wb.transAxes,
        ha="right",
        va="top",
        fontsize=9,
        bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.7, "pad": 2.0},
    )

    # Panel (b): cluster hydrographs.
    # Iterate only over clusters that actually have data in `regional` — the
    # final partition has 5 clusters (llyn rhos is excluded in Script 01), so
    # C6 will be absent. Guarding here rather than hard-coding range(1, 6) so
    # the figure remains correct if the partition changes.
    for cid in sorted(int(c[1:]) for c in regional.columns if c.startswith("C")):
        ax_h.plot(
            regional_plot.index,
            regional_plot[f"C{cid}"].values,
            color=CLUSTER_COLOURS[cid],
            label=GROUP_LABELS[cid],
            lw=LW.get(cid, 1.6),
            ls=LINES.get(cid, "-"),
            alpha=0.92,
        )

    ax_h.axhline(0, color="black", lw=0.7, ls=":", alpha=0.35)
    _w0 = pd.Timestamp(CLUSTER_HYDRO_WINDOW_START)
    for _a in (ax_wb, ax_h):
        _a.axvline(_w0, color="black", lw=1.1, ls="-", alpha=0.7, zorder=6)
    ax_h.annotate(f"clustering and model fits from {_w0:%B %Y}", xy=(_w0, 1.0), xycoords=("data", "axes fraction"),
                  xytext=(5, -4), textcoords="offset points", ha="left", va="top", fontsize=8.5)
    ax_h.set_ylabel("Water level (m, below ground)", fontsize=9)
    ax_h.set_xlabel("Date", fontsize=9)
    ax_h.yaxis.set_major_locator(ticker.MultipleLocator(0.25))
    ax_h.legend(fontsize=7.8, loc="lower right", framealpha=0.92, ncol=2)
    ax_h.set_title("(b)", fontsize=9, loc="left", pad=3)
    for sp in ["top", "right"]:
        ax_h.spines[sp].set_visible(False)
    ax_h.grid(True, axis="y", lw=0.4, ls="--", alpha=0.4)
    ax_h.xaxis.set_major_locator(mdates.YearLocator(2))
    ax_h.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    plt.setp(ax_h.xaxis.get_majorticklabels(), rotation=0, ha="center", fontsize=8)

    render_figure(plt.gcf(), OUT_02_CLUSTER_HYDRO_WB, facecolor="white")
    plt.close(fig)
    saved(f"{OUT_02_CLUSTER_HYDRO_WB.name}")
    return regional


def add_cluster_membership_numbers(rr: ReportNumbers, cluster_df: pd.DataFrame,
                                   Z: np.ndarray) -> None:
    """
    Emit the partition's own counts and the top of the tree (1.12.0, T-96):
    cluster_n_wells per canonical cluster, forest_clusters_n_wells (the members
    of config.FOREST_CIDS together; report8 §3.4.4 and report10 §5.7.2 quote
    "14 forest zone wells (9 in C4, 5 in C5)"), and ward_top_merge_distance, the
    height of the final Ward merge (report9 §4.2 "a Ward linkage distance of
    approximately 1.0"); the k-sweep starts at k = 2, whose merge is Z[-2].
    """
    counts = cluster_df.groupby("Cluster").size()
    for cid, n in counts.items():
        rr.add("cluster_n_wells", int(n), unit="wells", well=CLUSTER_LABELS.get(int(cid), f"C{int(cid)}"),
               note="members of the canonical cluster (02_cluster_stats.csv)")
    # 1.22.0 (D-348): the forest GROUPS (C4 and C3f, config.FOREST_CIDS), by land cover, every well
    _g = pd.to_numeric(cluster_df.get("Group", cluster_df["Cluster"]), errors="coerce")
    n_forest = int(_g.isin(list(FOREST_CIDS)).sum())
    rr.add("forest_clusters_n_wells", n_forest, unit="wells",
           well=" + ".join(GROUP_LABELS.get(int(c), f"C{int(c)}") for c in FOREST_CIDS),
           note=f"wells of the forest groups (config.FOREST_CIDS: C4 and C3f, D-348) of the {len(cluster_df)}-well "
                f"reference network, boundary wells included")
    rr.add("ward_top_merge_distance", float(Z[-1, 2]), unit="",
           note="height of the final (top) Ward merge of the reference dendrogram, sqrt(2(1 - r)) correlation "
                "distance (02_01_dendrogram.png); the primary binary division")


def add_cluster_mean_level_offsets(rr: ReportNumbers, regional: pd.DataFrame) -> None:
    """
    Emit cluster_mean_level_offset_m for every pair of canonical clusters: the
    later cluster's mean level minus the earlier one's, over the same window as
    cluster_mean_level_m (1.12.0, T-96). report9 §4.2.1 quotes C3 "approximately
    0.3 m deeper" than C1/C2 and C4 "0.6 m deeper than adjacent C3"; negative =
    the later cluster sits deeper.
    """
    start = pd.Timestamp(CLUSTER_HYDRO_WINDOW_START)
    end = pd.Timestamp(CLUSTER_HYDRO_WINDOW_END)
    era = f"{start:%Y-%m} to {end:%Y-%m}"
    means = {}
    for col in sorted(c for c in regional.columns if c.startswith("C")):
        series = pd.to_numeric(regional[col], errors="coerce").dropna()
        if not series.empty:
            means[int(col[1:])] = float(series.mean())
    ids = sorted(means)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            # 1.24.0 (D-349 A11): the columns are cluster-level GROUPS, so their labels are GROUP_LABELS
            sa, sb = CLUSTER_SHORT.get(a, f"C{a}"), CLUSTER_SHORT.get(b, f"C{b}")
            rr.add("cluster_mean_level_offset_m", means[b] - means[a], unit="m",
                   well=f"{sb} minus {sa}", era=era,
                   note=f"cluster_mean_level_m of {GROUP_LABELS.get(b, f'C{b}')} minus that of "
                        f"{GROUP_LABELS.get(a, f'C{a}')}; negative = {sb} deeper")


def add_cluster_mean_level_numbers(rr: ReportNumbers, regional: pd.DataFrame) -> None:
    """
    Emit cluster_mean_level_m per canonical cluster: the mean, over the plotted
    window, of the cluster-mean hydrograph in 02_03 panel (b). report9 §4.2
    quotes these and the offsets between clusters; before 1.9.0 no output carried
    them. Units are m relative to ground, negative below.
    """
    start = pd.Timestamp(CLUSTER_HYDRO_WINDOW_START)
    end = pd.Timestamp(CLUSTER_HYDRO_WINDOW_END)
    era = f"{start:%Y-%m} to {end:%Y-%m}"
    for col in sorted(c for c in regional.columns if c.startswith("C")):
        cid = int(col[1:])
        series = pd.to_numeric(regional[col], errors="coerce").dropna()
        if series.empty:
            continue
        rr.add("cluster_mean_level_m", float(series.mean()), unit="m",
               well=GROUP_LABELS.get(cid, col), era=era,   # 1.24.0 (D-349 A11): a group column
               note=f"mean of the cluster-mean hydrograph (member wells averaged each month), "
                    f"02_03_cluster_hydrographs_wb.png panel (b), {len(series)} months; negative = below ground")


def write_cluster_mean_level_table(regional: pd.DataFrame) -> None:
    """
    Write OUT_02_CLUSTER_MEAN_LEVELS (1.14.0): one row per canonical cluster - its reference
    wells, the months behind its mean, and the mean of its cluster-mean hydrograph over the
    plotted window (the same value cluster_mean_level_m emits). report9 §4.2.1 tabulates it.
    Units are m relative to ground, negative below.
    """
    cluster_df_local = pd.read_csv(INT_CLUSTER_STATS)
    wells_cols = set(pd.read_csv(INT_WELLS_CLEAN, index_col=0, nrows=1).columns)
    rows = []
    for col in sorted(c for c in regional.columns if c.startswith("C")):
        cid = int(col[1:])
        series = pd.to_numeric(regional[col], errors="coerce").dropna()
        if series.empty:
            continue
        # 1.24.0 (D-349 A11): the column is a cluster-level group built from its In_Cluster_Level members
        # (regional, above), so it carries the group's label and counts those members only
        members = cluster_level_members(cluster_df_local, cid)
        rows.append({
            "Cluster": cid,
            "Cluster_Label": GROUP_LABELS.get(cid, col),
            "n_wells": sum(1 for m in members if m in wells_cols),
            "n_months": len(series),
            "mean_level_m": float(series.mean()),
            "window_start": f"{pd.Timestamp(CLUSTER_HYDRO_WINDOW_START):%Y-%m}",
            "window_end": f"{pd.Timestamp(CLUSTER_HYDRO_WINDOW_END):%Y-%m}",
        })
    pd.DataFrame(rows).to_csv(OUT_02_CLUSTER_MEAN_LEVELS, index=False)
    saved(OUT_02_CLUSTER_MEAN_LEVELS.name)


def make_cluster_spaghetti_figure() -> None:
    """Companion to the 02_03 cluster-mean hydrograph: one stacked panel per
    cluster, each showing that cluster's reference wells as thin lines with the
    cluster mean overlaid in bold, on a shared axis so the between-cluster
    stratification and the within-cluster spread are both legible. Same quantity
    and axis as 02_03 panel (b) (raw depth-to-water, m)."""
    wells_all = pd.read_csv(INT_WELLS_CLEAN, index_col=0, parse_dates=True)
    wells_all = wells_all.apply(pd.to_numeric, errors="coerce")
    cluster_df_local = pd.read_csv(INT_CLUSTER_STATS)
    wells_all = wells_all.loc[
        (wells_all.index >= CLUSTER_HYDRO_WINDOW_START)
        & (wells_all.index <= CLUSTER_HYDRO_WINDOW_END)
    ]

    cids = sorted(
        pd.to_numeric(cluster_df_local["Cluster"], errors="coerce")
        .dropna().astype(int).unique()
    )
    n_wells = 0
    # A well is labelled where its mean level sits more than THRESH_M from its
    # cluster mean. This divergence is in absolute level only (each well's local
    # ground/pipe-top elevation); membership is set by temporal pattern, and all
    # labelled wells still correlate r>0.9 with their cluster mean.
    THRESH_M = 0.30      # |mean offset from cluster mean| to label a well (m)
    GAP_M = 0.16         # min vertical spacing between adjacent labels (m)
    GUTTER_DAYS = 760    # right-hand margin reserved for the labels (days)

    fig, axes = plt.subplots(len(cids), 1, figsize=(12, 12), sharex=True, sharey=True, dpi=300)
    if len(cids) == 1:
        axes = [axes]
    axes = list(axes)

    for ax, cid in zip(axes, cids):
        members = cluster_df_local[
            pd.to_numeric(cluster_df_local["Cluster"], errors="coerce") == cid
        ]["Name_Original"].astype(str).values
        avail = [c for c in members if c in wells_all.columns]
        if not avail:
            continue
        # 1.22.0 (D-348): thin lines for every well of the group; the bold mean from its cluster-level members
        _lvl = [c for c in cluster_level_members(cluster_df_local, cid) if c in wells_all.columns] or avail
        cm = wells_all[_lvl].mean(axis=1)
        _bnd = set(cluster_df_local.loc[cluster_df_local["Boundary"].astype(bool), "Name_Original"].astype(str))
        for wl in avail:   # 1.25.0: boundary wells dashed
            # 1.27.0 (Martin, 2026-11-29: "I cant see any dashed lines here"): at 0.6 pt and 45 % opacity under the
            # other wells a dash did not show. A boundary well is drawn dark, heavier, on top, with a longer dash.
            if wl in _bnd:
                ax.plot(wells_all.index, wells_all[wl].values, color="#222222", lw=1.0, alpha=0.9, zorder=4,
                        ls=(0, (5, 3)))
            else:
                ax.plot(wells_all.index, wells_all[wl].values, color=CLUSTER_COLOURS[cid], lw=0.6, alpha=0.45,
                        zorder=2)
        ax.plot(wells_all.index, cm.values,
                color=CLUSTER_COLOURS[cid], lw=2.2, alpha=0.98, zorder=5)
        n_wells += len(avail)
        ax.axhline(0, color="black", lw=0.6, ls=":", alpha=0.4)
        ax.set_title(f"{GROUP_LABELS[cid]}  (n={len(avail)}; mean of {len(_lvl)})", fontsize=10,
                     loc="left", color=CLUSTER_COLOURS[cid], fontweight="bold",
                     pad=2)
        ax.yaxis.set_major_locator(ticker.MultipleLocator(0.5))
        ax.grid(True, axis="y", lw=0.4, ls="--", alpha=0.4)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        ax.margins(x=0.005)

        # right-edge labels for wells diverging in level from the cluster mean
        diverg = []
        for wl in avail:
            if abs((wells_all[wl] - cm).mean()) > THRESH_M:
                diverg.append((wells_all[wl].iloc[-36:].mean(), wl))
        diverg.sort()
        last_y = -1e9
        for y, wl in diverg:
            y = y if y > last_y + GAP_M else last_y + GAP_M
            last_y = y
            ax.annotate(wl, xy=(wells_all.index[-1], y),
                        xytext=(6, 0), textcoords="offset points",
                        fontsize=7, va="center", ha="left",
                        color=CLUSTER_COLOURS[cid], annotation_clip=False)

    axes[-1].set_xlim(right=wells_all.index[-1] + pd.Timedelta(days=GUTTER_DAYS))
    axes[-1].xaxis.set_major_locator(mdates.YearLocator(2))
    axes[-1].xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    axes[-1].set_xlabel("Date", fontsize=10)
    for a_ in axes:
        a_.set_ylabel("Level (m)", fontsize=9)
    fig.text(0.005, 0.5, "Water level relative to ground (m; negative = below ground)", rotation=90, va="center",
             fontsize=11)
    _w0, _w1 = wells_all.dropna(how="all").index[[0, -1]]   # 1.25.0: the window the figure draws, not a typed one
    fig.suptitle(
        f"Per-well water level by cluster \u2014 {n_wells} reference "
        f"wells, {_w0:%b %Y} \u2013 {_w1:%b %Y}\n"
        "(thin = individual wells, dark dashed = boundary wells, bold = mean of the cluster-level wells)",
        fontsize=11.5, y=0.995)
    for a_ in axes[:-1]:
        a_.tick_params(labelbottom=False)
    fig.subplots_adjust(left=0.08, right=0.97, top=0.93, bottom=0.05, hspace=0.3)
    render_figure(plt.gcf(), OUT_02_SPAGHETTI, facecolor="white")
    plt.close(fig)
    saved(f"{OUT_02_SPAGHETTI.name}")


# =============================================================================
# Cluster amplitude descriptors (Section 4.2).
#
# Pattern-based clustering (Ward's on 1 - Pearson r) is orthogonal to response
# magnitude. This function characterises amplitude as a secondary descriptor
# per cluster, without proposing any change to the k=5 partition. It also
# produces climate-normalised variants in which the four monthly observations
# from each DROUGHT_SUMMERS year's Jun-Sep are excluded from the relevant
# window before p90-p10 is recomputed. The aggregation is median-of-medians
# across wells within each cluster (NOT aggregation on a cluster-mean
# hydrograph — the per-well-then-median approach is the agreed method).
# =============================================================================
def _amp_p90_p10(series: pd.Series, min_obs: int = AMP_MIN_OBS_PER_WIN) -> float:
    """p90 - p10 of a series, NaN if fewer than min_obs non-NA observations."""
    s = series.dropna()
    if len(s) < min_obs:
        return np.nan
    p10, p90 = np.percentile(s, [10, 90])
    return float(p90 - p10)


def _amp_drop_drought_summers(
    series: pd.Series, drought_years: tuple[int, ...]
) -> pd.Series:
    """Remove Jun-Sep monthly values from the listed drought years."""
    idx = series.index
    mask = ~(idx.year.isin(drought_years) & idx.month.isin(AMP_SUMMER_MONTHS))
    return series.loc[mask]


def compute_cluster_amplitude_descriptors(
    wells_ref: pd.DataFrame,
    cluster_df: pd.DataFrame,
) -> pd.DataFrame:
    """
    Compute per-well and per-cluster amplitude descriptors, write three
    output files, and print a compact quick-look summary.

    Parameters
    ----------
    wells_ref : DataFrame
        Monthly well series, DatetimeIndex rows x well-name columns.
        Values are depth-below-pipe (negative); p90 - p10 is the positive
        seasonal range in metres.
    cluster_df : DataFrame
        Must contain columns 'Name_Original' (matching wells_ref column names)
        and 'Cluster' (canonical integer IDs as defined by CLUSTER_ID_ANCHORS,
        already mapped via _remap_cluster_ids_by_anchor before being passed
        in). The function asserts this so the output files cannot drift away
        from the canonical numbering.

    Outputs
    -------
    OUT_02_AMP_PER_WELL  — one row per well, raw and climate-normalised stats
    OUT_02_AMP_SUMMARY   — one row per cluster, median-of-medians aggregation
    OUT_02_AMP_BOXPLOT   — post-2018 p90-p10 distribution by cluster
    """
    print("\n--- Cluster Amplitude Descriptors ---")

    # Defensive check: cluster_df must already be in canonical numbering.
    # The amplitude file is consumed by Script 03 and should match the IDs
    # in 02_cluster_stats.csv exactly. If a caller skips the remap, fail
    # loudly here rather than write a file with raw fcluster IDs.
    cluster_ids_seen = set(int(c) for c in cluster_df["Cluster"].dropna().unique())
    canonical_ids    = set(GROUP_LABELS.keys())     # 1.22.0 (D-348): the cluster-level groups
    if not cluster_ids_seen.issubset(canonical_ids):
        raise RuntimeError(
            f"compute_cluster_amplitude_descriptors received cluster IDs "
            f"{sorted(cluster_ids_seen)} which include values outside the "
            f"canonical set {sorted(canonical_ids)}. The cluster_df must be "
            f"remapped via _remap_cluster_ids_by_anchor before being passed "
            f"to this function. See section F.4 of the Methods Supplement "
            f"(docs/report/Supplementary_Material_Methods.pdf) for the "
            f"partition history and the identity-vs-integer keying principle."
        )

    # Window split for drought-summer filtering (drought years above vs below
    # the 2018 split).
    drought_pre  = tuple(y for y in DROUGHT_SUMMERS if y <  AMP_SPLIT_DATE.year)
    drought_post = tuple(y for y in DROUGHT_SUMMERS if y >= AMP_SPLIT_DATE.year)

    # Map: Name_Original -> canonical cluster ID. Using Name_Original (not
    # Match_ID) because it matches wells_ref column names exactly.
    name_to_cluster = dict(zip(cluster_df["Name_Original"], cluster_df["Cluster"]))

    step(f"Computing per-well amplitude stats ({len(wells_ref.columns)} wells)...")
    rows = []
    for well in wells_ref.columns:
        cid = name_to_cluster.get(well)
        if cid is None:
            # Well in reference CSV but not in cluster_df. Skip with a note;
            # this shouldn't happen in a clean pipeline run.
            skipped(f"no cluster assignment for well: {well!r}")
            continue

        s = wells_ref[well]
        pre  = s.loc[s.index <  AMP_SPLIT_DATE]
        post = s.loc[s.index >= AMP_SPLIT_DATE]

        # Climate-normalised variants
        pre_cn  = _amp_drop_drought_summers(pre,  drought_pre)
        post_cn = _amp_drop_drought_summers(post, drought_post)

        # Summer minimum in post-window: most-negative Jun-Sep depth value.
        post_summer = post[post.index.month.isin(AMP_SUMMER_MONTHS)].dropna()
        summer_min_post = float(post_summer.min()) if len(post_summer) >= 6 else np.nan

        rows.append({
            "well":                    well,
            "cluster":                 int(cid),
            "n_months_pre":            int(pre.dropna().shape[0]),
            "n_months_post":           int(post.dropna().shape[0]),
            "p90_p10_full":            _amp_p90_p10(s),
            "p90_p10_pre2018":         _amp_p90_p10(pre),
            "p90_p10_post2018":        _amp_p90_p10(post),
            "p90_p10_pre2018_climnorm":  _amp_p90_p10(pre_cn),
            "p90_p10_post2018_climnorm": _amp_p90_p10(post_cn),
            "std_full":                float(s.dropna().std(ddof=1))
                                         if s.dropna().shape[0] >= AMP_MIN_OBS_PER_WIN
                                         else np.nan,
            "summer_min_post2018":     summer_min_post,
        })

    per_well = pd.DataFrame(rows).sort_values(["cluster", "well"]).reset_index(drop=True)
    per_well.to_csv(OUT_02_AMP_PER_WELL, index=False)
    saved(f"{OUT_02_AMP_PER_WELL.name}")

    # Per-cluster aggregation — median across wells within each cluster.
    print(f" -> Aggregating to {per_well['cluster'].nunique()} clusters...")
    print(f" -> Drought summers (climate normalisation): "
          f"{', '.join(str(y) for y in DROUGHT_SUMMERS)}")

    def _cluster_agg(g: pd.DataFrame) -> pd.Series:
        med_pre       = g["p90_p10_pre2018"].median()
        med_post      = g["p90_p10_post2018"].median()
        med_pre_cn    = g["p90_p10_pre2018_climnorm"].median()
        med_post_cn   = g["p90_p10_post2018_climnorm"].median()
        post_vals     = g["p90_p10_post2018"].dropna()
        damping = (100.0 * (med_pre - med_post) / med_pre
                   if pd.notna(med_pre) and pd.notna(med_post) and med_pre > 0
                   else np.nan)
        damping_cn = (100.0 * (med_pre_cn - med_post_cn) / med_pre_cn
                      if pd.notna(med_pre_cn) and pd.notna(med_post_cn) and med_pre_cn > 0
                      else np.nan)
        return pd.Series({
            "n_wells":                       len(g),
            "median_p90_p10_full":           g["p90_p10_full"].median(),
            "median_p90_p10_pre2018":        med_pre,
            "median_p90_p10_post2018":       med_post,
            "median_p90_p10_pre2018_climnorm":  med_pre_cn,
            "median_p90_p10_post2018_climnorm": med_post_cn,
            "median_std_full":               g["std_full"].median(),
            "median_summer_min_post2018":    g["summer_min_post2018"].median(),
            "amplitude_damping_pct":         damping,
            "amplitude_damping_pct_climnorm": damping_cn,
            "post2018_p90_p10_min":          post_vals.min() if len(post_vals) else np.nan,
            "post2018_p90_p10_max":          post_vals.max() if len(post_vals) else np.nan,
            "post2018_p90_p10_range":        (post_vals.max() - post_vals.min())
                                             if len(post_vals) else np.nan,
        })

    # 1.22.0 (D-348): the per-cluster summary from each group's cluster-level members
    _lvl = set(cluster_df.loc[in_cluster_level(cluster_df), "Name_Original"].astype(str))
    per_well["in_cluster_level"] = per_well["well"].astype(str).isin(_lvl)
    summary = per_well[per_well["in_cluster_level"]].groupby("cluster").apply(_cluster_agg).reset_index()
    summary.insert(1, "cluster_name",
                   summary["cluster"].map(lambda c: GROUP_LABELS.get(int(c), f"C{int(c)}")))
    summary = summary.rename(columns={"cluster": "cluster_id"})

    # 1.13.0: the unrounded per-cluster summary rides on the returned frame for
    # add_amplitude_damping_numbers (the CSV below is rounded for display)
    per_well.attrs["cluster_summary"] = summary.copy()

    # Round numeric columns for readability; keep n_wells as int.
    num_cols = [c for c in summary.columns
                if c not in ("cluster_id", "cluster_name", "n_wells")]
    summary[num_cols] = summary[num_cols].astype(float).round(3)
    summary.to_csv(OUT_02_AMP_SUMMARY, index=False)
    saved(f"{OUT_02_AMP_SUMMARY.name}")

    # Boxplot: post-2018 p90-p10 distribution by cluster.
    order = sorted(per_well["cluster"].unique().tolist())
    data_by_cluster = [
        per_well.loc[per_well["cluster"] == cid, "p90_p10_post2018"].dropna().values
        for cid in order
    ]
    positions = np.arange(len(order))

    fig, ax = plt.subplots(figsize=(9, 5), dpi=200)
    bp = ax.boxplot(
        data_by_cluster,
        positions=positions,
        widths=0.55,
        patch_artist=True,
        medianprops=dict(color="black", linewidth=1.4),
        whiskerprops=dict(color="#555"),
        capprops=dict(color="#555"),
        flierprops=dict(marker="", markersize=0),
        zorder=2,
    )
    for patch, cid in zip(bp["boxes"], order):
        patch.set_facecolor(CLUSTER_COLOURS.get(cid, "#BBBBBB"))
        patch.set_alpha(0.35)
        patch.set_edgecolor(CLUSTER_COLOURS.get(cid, "#555555"))

    # Overlay individual wells (strip with deterministic jitter)
    rng = np.random.default_rng(0)
    for i, (cid, vals) in enumerate(zip(order, data_by_cluster)):
        jitter = rng.uniform(-0.12, 0.12, size=len(vals))
        ax.scatter(
            np.full_like(vals, i, dtype=float) + jitter,
            vals,
            s=32, color=CLUSTER_COLOURS.get(cid, "#444444"),
            edgecolor="black", linewidth=0.6, alpha=0.9, zorder=3,
        )

    xtick_labels = []
    for i, cid in enumerate(order):
        label_full = GROUP_LABELS.get(int(cid), f"C{int(cid)}")
        # "C1 (Lake)" -> two-line "C1\nLake"
        if "(" in label_full and label_full.endswith(")"):
            ctag, cname = label_full.split("(", 1)
            ctag = ctag.strip()
            cname = cname.rstrip(")").strip()
        else:
            ctag = f"C{int(cid)}"
            cname = label_full
        xtick_labels.append(f"{ctag}\n{cname}\n(n={len(data_by_cluster[i])})")

    ax.set_xticks(positions)
    ax.set_xticklabels(xtick_labels, fontsize=9)
    ax.set_ylabel("Seasonal amplitude, p90 − p10 (m)")
    ax.set_title("Post-2018 seasonal amplitude by cluster", fontsize=11, fontweight="bold")
    ax.grid(axis="y", linestyle=":", alpha=0.5)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_ylim(bottom=0)
    plt.tight_layout()
    render_figure(plt.gcf(), OUT_02_AMP_BOXPLOT, facecolor="white")
    plt.close(fig)
    saved(f"{OUT_02_AMP_BOXPLOT.name}")

    # Quick-look table.
    print("\n--- Amplitude quick look (post-2018) ---")
    for _, row in summary.iterrows():
        cid       = int(row["cluster_id"])
        name      = GROUP_LABELS.get(cid, f"C{cid}")
        n         = int(row["n_wells"])
        med_post  = row["median_p90_p10_post2018"]
        lo        = row["post2018_p90_p10_min"]
        hi        = row["post2018_p90_p10_max"]
        damp      = row["amplitude_damping_pct"]
        damp_cn   = row["amplitude_damping_pct_climnorm"]
        # Sign convention: positive damping = attenuation; negative = enlargement.
        def _fmt(d):
            if pd.isna(d):
                return "n/a"
            sign = "+" if d > 0 else "−"
            return f"{sign}{abs(d):.1f}%"
        print(f"  {name:20s} (n={n}):  median {med_post:.2f}m  "
              f"range {lo:.2f}–{hi:.2f}  "
              f"Δpre/post(raw) {_fmt(damp)}  (climnorm {_fmt(damp_cn)})")
    print("----------------------------------------\n")
    return per_well


def add_amplitude_ratio_numbers(rr: ReportNumbers, per_well: pd.DataFrame) -> None:
    """
    Emit post2018_p90_p10_max_min_ratio per canonical cluster: the largest over
    the smallest member's post-2018 p90-p10 amplitude (1.12.0, T-96). report9
    §4.2.1 quotes C3's "post-2018 ratio max:min ~ 2.1"; 02_09 carries the two
    ends only, rounded to 3 dp, so the ratio is taken here from the unrounded
    per-well values that 02_08 holds.
    """
    for cid, g in per_well.groupby("cluster"):
        vals = pd.to_numeric(g["p90_p10_post2018"], errors="coerce").dropna()
        if len(vals) < 2 or vals.min() <= 0:
            continue
        rr.add("post2018_p90_p10_max_min_ratio", float(vals.max() / vals.min()), unit="",
               well=GROUP_LABELS.get(int(cid), f"C{int(cid)}"),
               note=f"largest / smallest member post-2018 p90-p10 amplitude, n={len(vals)} wells "
                    f"(02_08_cluster_amplitude_per_well.csv)")


def add_amplitude_damping_numbers(rr: ReportNumbers, per_well: pd.DataFrame) -> None:
    """
    Emit c<id>_amp_change_pct and c<id>_amp_change_climnorm_pct per canonical
    cluster (1.13.0, emit-first): the pre- to post-2018 change in the cluster
    median p90-p10 amplitude, raw and climate-normalised, as 02_09 carries them
    (amplitude_damping_pct / _climnorm) but unrounded. report9 quotes C5's.
    """
    summ = per_well.attrs.get("cluster_summary")
    if summ is None:
        warn("amplitude summary not attached; c<id>_amp_change rows not emitted")
        return
    for _, r in summ.iterrows():
        cid = int(r["cluster_id"])
        lab = GROUP_LABELS.get(cid, f"C{cid}")
        rr.add(f"c{cid}_amp_change_pct", float(r["amplitude_damping_pct"]), unit="%", well=lab,
               note=f"{lab}: fall in cluster-median post-2018 p90-p10 amplitude against pre-2018, % of "
                    f"pre-2018 (positive = damping), raw levels, n={int(r['n_wells'])} wells "
                    f"(02_09 amplitude_damping_pct)")
        rr.add(f"c{cid}_amp_change_climnorm_pct", float(r["amplitude_damping_pct_climnorm"]), unit="%",
               well=lab,
               note=f"{lab}: the same amplitude change with drought summers climate-normalised, "
                    f"% of pre-2018 (positive = damping) (02_09 amplitude_damping_pct_climnorm)")


if __name__ == "__main__":
    banner("02", "Hierarchical clustering & partition (Ward)", version=__version__)
    make_all_dirs()
    print("--- Starting 02: Reference Clustering ---")

    if not INT_WELLS_REFERENCE.exists():
        print(f"Reference data not found: {INT_WELLS_REFERENCE}. Run 01 first.")
        sys.exit(1)

    wells_ref = clustering_frame()
    from utils.config import RECORD_FIT_START
    step(f"Clustering {len(wells_ref.columns)} reference wells from {RECORD_FIT_START[:7]}...")

    # Build the correlation-distance matrix via the shared helper. The previous
    # version of this block used pdist(1 - corr_matrix), which misinterprets
    # the (1 - r) matrix as an observation-by-feature matrix and computes
    # pairwise Euclidean distances between rows — a completely different
    # distance from correlation distance. The stability diagnostics use
    # _correlation_distance() and so did the old dendrogram's colouring, so
    # the two disagreed on the tree. Using the helper here ensures the main
    # partition, the dendrogram, the validation plots, and the stability
    # diagnostics all agree on Ward's output.
    dist_array, dist_square = _correlation_distance(wells_ref)
    Z = linkage(dist_array, method="ward")

    # Validation plots
    step("Generating Cluster Validation Plots...")
    # 1.11.0: the three panels read one k-sweep (k_sweep_validation, the same
    # computation behind 02_06_k_sweep_validation.csv), so the figure and the CSV
    # cannot disagree; the Calinski-Harabasz panel joins elbow and silhouette,
    # the three measures the Methods name.
    cluster_range = range(2, 11)
    sweep = k_sweep_validation(wells_ref, cluster_range)
    ks = sweep.index.to_numpy()   # k_sweep_validation() returns the sweep indexed by k

    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(19, 5), dpi=300)
    panels = [
        (ax1, "merge_distance", "o", "#0072B2", "Elbow Method (Ward's Distance)", "Merge Distance"),
        (ax2, "silhouette", "s", "#D55E00", "Silhouette Score Validation", "Silhouette Coefficient"),
        (ax3, "calinski_harabasz", "^", "#009E73", "Calinski–Harabasz Index", "Calinski–Harabasz Index"),
    ]
    for ax, col, mk, colour, title, ylab in panels:
        ax.plot(ks, sweep[col].to_numpy(), marker=mk, color=colour)
        ax.axvline(x=NUM_CLUSTERS, color="red", linestyle="--", label=f"Chosen k={NUM_CLUSTERS}")
        ax.set_title(title, fontweight="bold")
        ax.set_xlabel("Number of Clusters (k)"); ax.set_ylabel(ylab)
        ax.grid(True, linestyle="--", alpha=0.6); ax.legend()
    plt.tight_layout()
    render_figure(plt.gcf(), OUT_02_VALIDATION)
    plt.close()
    saved(f"{OUT_02_VALIDATION.name}")

    # --- Cluster stability diagnostics (Phase 1 validation) ---------------
    # Added per rebuild plan: bootstrap stability across candidate k values,
    # plus extended k-sweep (silhouette + Calinski-Harabasz + merge distance).
    # Runs once per invocation; figures and tables land in outputs/02_clustering/.
    rr = run_stability_diagnostics(wells_ref)

    # --- Cluster assignments -----------------------------------------------
    # Run Ward's at WARDS_K. fcluster returns arbitrary integer IDs; we then
    # remap them to the canonical CLUSTER_ID_ANCHORS numbering so downstream
    # scripts get stable IDs across re-runs. Every canonical ID has at least
    # one anchor well, so under a stable partition all five raw clusters are
    # claimed by anchors directly. The fallback (unanchored raw cluster ->
    # unclaimed canonical ID) only fires if Ward's produces a partition where
    # an anchor well's home cluster picks up additional members beyond what
    # the partition expects — defensive only, not part of normal flow.
    note(f"Partition target k={WARDS_K} (analyst-fixed run parameter; silhouette "
         f"peaks at the trivial k=2 and is NOT used to select k)")
    sub_clusters_raw = fcluster(Z, t=WARDS_K, criterion="maxclust")

    raw_to_canonical = _remap_cluster_ids_by_anchor(
        sub_clusters_raw, wells_ref.columns.tolist(), CLUSTER_ID_ANCHORS,
    )
    sub_clusters = np.array([raw_to_canonical[c] for c in sub_clusters_raw])

    # 1.22.0 (D-348 (3)): membership by bootstrap consensus. A well that co-assigns more with another cluster than
    # with its Ward cluster is placed there (at present D9 -> C2); the margin then flags the boundary wells (D-348 (4)).
    _cons = consensus_membership(wells_ref, sub_clusters, WARDS_K)
    _moved = _cons.index[_cons["Ward_Cluster"] != _cons["Cluster"]]
    for _w in _moved:
        note(f"consensus placement (D-348 (3)): {_w} Ward C{int(_cons.at[_w, 'Ward_Cluster'])} -> "
             f"C{int(_cons.at[_w, 'Cluster'])}")
    sub_clusters_ward = sub_clusters
    sub_clusters = _cons["Cluster"].values.astype(int)
    _sub7 = fcluster(Z, t=CLUSTER_SUBGROUP_K, criterion="maxclust")     # D-348 (6): reported, never fitted

    # D-348 (5): land cover per well from the forest polygon (01_locations.in_forest); the set-aside wells
    # (config.LANDCOVER_SET_ASIDE_WELLS, WMC3) are in no land-cover group. Group = cluster x land cover: the
    # Western Dune's forest wells are group 5 (C3f); every other well keeps its cluster's id.
    _loc = pd.read_csv(INT_LOCATIONS)
    _forest = dict(zip(_loc["Name"].astype(str).map(lambda x: normalize_well_name(x).lower()),
                       _loc["in_forest"].astype(bool)))
    _norm = [normalize_well_name(col).lower() for col in wells_ref.columns]
    # 1.23.0 (D-349 (8)): land cover is open / forest by the polygon; the EDGE flag marks wells within
    # config.LANDCOVER_EDGE_M of a management boundary (the 2017 clearfell, the 1995 broadleaf restock).
    _land = ["forest" if _forest.get(n, False) else "open" for n in _norm]
    _edist = edge_lookup()
    _edge = [_edist.get(n, float("inf")) <= LANDCOVER_EDGE_M for n in _norm]
    _c3f = [k for k, h in GROUP_HYDRO_CLUSTER.items() if h == 3 and k != 3][0]
    _group = [(_c3f if (h == 3 and lc == "forest") else int(h)) for h, lc in zip(sub_clusters, _land)]

    cluster_df = pd.DataFrame({
        "Match_ID":      [normalize_well_name(col) for col in wells_ref.columns],
        "Name_Original": [str(col) for col in wells_ref.columns],
        "Cluster":       _group,                       # the cluster-level GROUP id (D-348 Note); config.CLUSTER_LABELS
        "Hydro_Cluster": sub_clusters,                 # the hydrogeological cluster (1-4)
        "Ward_Cluster":  sub_clusters_ward,            # Ward's own assignment, before the consensus placement
        "Land_Cover":    _land,
        "Edge":          _edge,
        "Consensus_Margin": _cons["Consensus_Margin"].values,
        # 1.23.0 (D-349 (10)): a well placed by consensus is always a boundary well
        "Boundary":      _cons["Boundary"].values | (_cons["Ward_Cluster"].values != _cons["Cluster"].values),
        "Subgroup_k7":   _sub7,
    })
    # 1.23.0 (D-349 (8)): an edge well leaves the land-cover groups of a MIXED cluster (one whose wells are not all one
    # cover: C3); single-cover clusters keep it
    _mixed = {h for h, g in cluster_df.groupby("Hydro_Cluster") if g["Land_Cover"].nunique() > 1}
    cluster_df["In_Cluster_Level"] = (~cluster_df["Boundary"].astype(bool)
                                      & ~(cluster_df["Edge"].astype(bool) & cluster_df["Hydro_Cluster"].isin(_mixed)))
    cluster_df["Cluster_Label"] = cluster_df["Cluster"].map(GROUP_LABELS).fillna(
        cluster_df["Cluster"].apply(lambda c: f"C{int(c)}")
    )
    cluster_df["Hydro_Cluster_Label"] = cluster_df["Hydro_Cluster"].map(CLUSTER_LABELS)
    cluster_df.to_csv(INT_CLUSTER_STATS, index=False)
    for _c, _g in cluster_df.groupby("Cluster"):
        note(f"  group {GROUP_LABELS.get(int(_c))}: {len(_g)} wells, {int(_g['In_Cluster_Level'].sum())} at cluster level")
    _gap = _cons.attrs["boundary_gap"]
    note(f"  boundary wells (margin not significantly above zero, z <= {_cons.attrs['boundary_z'][0]:.3f}, D-379): {', '.join(cluster_df.loc[cluster_df['Boundary'], 'Name_Original'])}")
    step(f"Saved cluster stats: {INT_CLUSTER_STATS.name}")
    # 1.18.0: does the partition hold either side of MODEL_AB_SPLIT_DATE (the December 2017 clearfell)?
    _full = pd.Series(sub_clusters, index=wells_ref.columns)
    _ps_rows, _ps = period_split_stability(wells_ref, _full, WARDS_K,
                                           pd.Series(_cons["Boundary"].values, index=wells_ref.columns))
    _ps_rows.to_csv(OUT_02_PERIOD_SPLIT, index=False)
    _ps_by = period_split_by_cluster(_ps_rows)   # 1.19.0
    _ps_by.to_csv(OUT_02_PERIOD_SPLIT_BY_CLUSTER, index=False)
    plot_period_split_map(_ps_rows, OUT_02_PERIOD_SPLIT_MAP)
    plot_membership_margin_map(cluster_df, OUT_02_MARGIN_MAP)   # 1.25.0
    step(f"Saved {OUT_02_MARGIN_MAP.name}")
    step(f"Saved {OUT_02_PERIOD_SPLIT_BY_CLUSTER.name} and {OUT_02_PERIOD_SPLIT_MAP.name}")
    for _, _r in _ps_by.iterrows():
        for _h in ("pre", "post"):
            rr.add(f"cluster_period_kept_{_h}_C{int(_r['Cluster'])}", int(_r[f"kept_{_h}"]), unit="count",
                   era=f"split {MODEL_AB_SPLIT_DATE}",
                   note=f"wells of full-record {_r['Cluster_Label']} (n={int(_r['n_wells'])}) placed together in "
                        f"the cluster of the same name in the {_h}-split partition")
    step(f"Saved period split: {OUT_02_PERIOD_SPLIT.name} - ARI pre/post {_ps['ari_pre_post']:.2f} "
         f"(p {_ps['ari_pre_post_p']:.3f}), pre/full {_ps['ari_pre_full']:.2f}, post/full {_ps['ari_post_full']:.2f}")
    _per = f"split {MODEL_AB_SPLIT_DATE}"
    rr.add("cluster_period_split_date", MODEL_AB_SPLIT_DATE, unit="date",
           note="first month of the second half in the pre/post clustering test (config.MODEL_AB_SPLIT_DATE)")
    rr.add("cluster_period_ari_pre_post", _ps["ari_pre_post"], unit="", era=_per,
           note=f"adjusted Rand index between Ward k={WARDS_K} partitions fitted before and after the split, on the "
                f"{_ps['n_wells_both']} wells both halves carry")
    rr.add("cluster_period_ari_pre_post_p", _ps["ari_pre_post_p"], unit="", era=_per,
           note=f"permutation p-value of that ARI ({CLUSTER_BOOT_N} shuffles of one half's labels)")
    rr.add("cluster_period_ari_pre_full", _ps["ari_pre_full"], unit="", era=_per,
           note="ARI of the partition fitted before the split against the full-record partition")
    rr.add("cluster_period_ari_post_full", _ps["ari_post_full"], unit="", era=_per,
           note="ARI of the partition fitted from the split against the full-record partition")
    for _h in ("pre", "post"):
        rr.add(f"cluster_period_n_wells_{_h}", _ps[f"n_wells_{_h}"], unit="count", era=_per,
               note=f"wells with at least two seasonal cycles in the {_h}-split half")
        rr.add(f"cluster_period_n_months_{_h}", _ps[f"n_months_{_h}"], unit="count", era=_per,
               note=f"calendar months in the {_h}-split half")
        rr.add(f"cluster_period_same_share_{_h}", _ps[f"same_share_{_h}"], unit="fraction", era=_per,
               note=f"share of wells the {_h}-split partition places in the cluster of the same name (ids matched by "
                    f"maximum shared membership)")
    rr.add("cluster_period_n_wells_both", _ps["n_wells_both"], unit="count", era=_per,
           note="wells carried by both halves")
    rr.add("cluster_period_same_share_both", _ps["same_share_both"], unit="fraction", era=_per,
           note="share of the wells both halves carry that sit in their full-record cluster in both")
    rr.add("cluster_period_ari_pre_post_ward", _ps["ari_pre_post_ward"], unit="", era=_per,
           note="ARI between the two halves' raw Ward cuts (before consensus placement): the like-for-like comparison "
                "with cluster_splithalf_ari_p05/_p95, whose random halves are formed by Ward's cut alone")
    for _h in ("pre", "post"):   # 1.27.0: the raw Ward cut beside the consensus placement, and who moved
        rr.add(f"cluster_period_ari_{_h}_full_ward", _ps[f"ari_{_h}_full_ward"], unit="", era=_per,
               note=f"ARI of the {_h}-split half's raw Ward cut (before consensus placement) against the 2010-2025 "
                    "partition; for comparison only, the reported halves are placed by consensus as the whole is")
        rr.add(f"cluster_period_n_moved_{_h}", _ps[f"n_moved_{_h}"], unit="count", era=_per,
               note=f"wells the {_h}-split partition places outside their 2010-2025 cluster")
        rr.add(f"cluster_period_n_moved_{_h}_boundary", _ps[f"n_moved_{_h}_boundary"], unit="count", era=_per,
               note=f"of those, boundary wells on the 2010-2025 record (D-352)")
    # 1.22.0 (D-348): Script 02's own numbers describe the hydrogeological clusters; the groups are counted beside them
    _hyd = cluster_df.assign(Group=cluster_df["Cluster"], Cluster=cluster_df["Hydro_Cluster"])
    add_cluster_geography_numbers(rr, _hyd)
    add_cluster_membership_numbers(rr, _hyd, Z)
    for _c, _g in cluster_df.groupby("Cluster"):
        rr.add("group_n_wells", int(len(_g)), unit="wells", well=GROUP_LABELS.get(int(_c), f"C{int(_c)}"),
               note="wells of the cluster-level group (cluster x land cover, D-348 Note), boundary wells included")
        rr.add("group_n_wells_cluster_level", int(_g["In_Cluster_Level"].sum()), unit="wells",
               well=GROUP_LABELS.get(int(_c), f"C{int(_c)}"),
               note="wells the group's cluster-level quantities use: boundary and set-aside wells left out (D-348)")
    rr.add("boundary_n_wells", int(cluster_df["Boundary"].sum()), unit="wells",
           note="wells whose consensus margin is not significantly above zero (D-379), or placed by consensus")
    for _hc in sorted(CLUSTER_LABELS):   # 1.32.0: the boundary wells counted per hydrogeological cluster
        rr.add("boundary_n_wells", int(cluster_df.loc[cluster_df["Hydro_Cluster"] == _hc, "Boundary"].sum()),
               unit="wells", well=CLUSTER_LABELS[_hc],
               note="boundary wells (D-379) of this hydrogeological cluster, of the network total in the unqualified "
                    "boundary_n_wells row")
    rr.add("consensus_placed_n_wells", int(len(_moved)), unit="wells",
           note="wells placed by consensus in another cluster than Ward's (D-348 (3)): " + (", ".join(_moved) or "none"))
    _gap = _cons.attrs["boundary_gap"]
    rr.add("boundary_gap_lo", _gap[0], unit="", note="information since D-379 (was D-352's line): lower end of the "
           f"largest gap in the sorted consensus margins at or below their {BOUNDARY_GAP_BELOW_QUANTILE:g} quantile")
    rr.add("boundary_gap_hi", _gap[1], unit="", note="information since D-379: upper end of that gap")
    _zl, _zb, _zm = _cons.attrs["boundary_z"]
    rr.add("boundary_z_line", _zl, unit="", note=f"D-379: one-sided {BOUNDARY_ONE_SIDED_LEVEL:g} normal quantile; a "
           "well whose margin / jackknife SE is at or below it is a boundary well")
    rr.add("boundary_z_max", _zb, unit="", note="D-379: highest margin / SE among wells the rule makes boundary wells")
    rr.add("member_z_min", _zm, unit="", note="D-379: lowest margin / SE among members (the separation is "
           "boundary_z_max to member_z_min)")
    rr.add("consensus_jack_n_boot", CONSENSUS_JACK_N_BOOT, unit="replicates",
           note="D-379: year-block replicates per left-out year in the margin's jackknife")
    rr.add("consensus_n_boot", CONSENSUS_N_BOOT * len(CONSENSUS_SEEDS), unit="replicates",
           note=f"year-block bootstrap replicates of the consensus ({len(CONSENSUS_SEEDS)} seeds x {CONSENSUS_N_BOOT})")
    rr.add("amplitude_min_obs_per_window", AMP_MIN_OBS_PER_WIN, unit="count",
           note="months a well needs in a window for its p90-p10 amplitude: two annual cycles")
    n_saved = rr.save(OUT_02_REPORT_NUMBERS)          # rewritten with the cluster geography rows
    step(f"Saved report numbers: {OUT_02_REPORT_NUMBERS.name} ({n_saved} rows, with the cluster geography)")
    print("     Cluster sizes (canonical IDs):")
    for cid, grp in cluster_df.groupby("Hydro_Cluster"):
        print(f"       {CLUSTER_LABELS.get(int(cid), f'C{int(cid)}'):30s} n={len(grp)}")

    # --- Dendrogram --------------------------------------------------------
    step("Generating Dendrogram...")
    fig, ax = plt.subplots(figsize=(15, 8), dpi=300)
    ax.set_title(f"Reference network behavioural clustering (Ward's, k={WARDS_K})",
                 fontsize=14, fontweight="bold")

    _clr = CLUSTER_COLOURS_BW if BW_MODE else CLUSTER_COLOURS

    # 1.27.0: every link takes the colour of Ward's cluster when all the leaves under it share one, grey above.
    # Before, color_threshold=Z[-WARDS_K, 2] (the merge INSIDE a cluster that takes k + 1 to k) left that cluster's top
    # link grey, and scipy's own palette coloured the internal links (orange, red, purple, brown) under the overlay.
    _n = len(wells_ref.columns)
    _wc = {normalize_well_name(r["Name_Original"]): int(r["Ward_Cluster"]) for _, r in cluster_df.iterrows()}
    _leaf_c = [_wc.get(normalize_well_name(c)) for c in wells_ref.columns]
    _link_c, _under = {}, {k: {k} for k in range(_n)}
    for _i, (_a, _b) in enumerate(Z[:, :2].astype(int)):
        _ca = _leaf_c[_a] if _a < _n else _link_c[_a]
        _cb = _leaf_c[_b] if _b < _n else _link_c[_b]
        _link_c[_n + _i] = _ca if (_ca == _cb and _ca is not None) else None
        _under[_n + _i] = _under[_a] | _under[_b]
    dendro = dendrogram(
        Z, labels=wells_ref.columns, leaf_rotation=90.0, leaf_font_size=8.0,
        link_color_func=lambda i: _clr.get(_link_c.get(i), "#BBBBBB"),
        ax=ax,
    )
    # 1.27.0 (Martin, 2026-11-29: "why is D9 green in the dendrogram? the c2 label is in the wrong place"): the tree is
    # Ward's, so its branches, leaves and cluster labels follow Ward's cut. A well that consensus places in another
    # cluster (D-348 (3)) is starred and its name takes the colour of the cluster it is placed in. Before 1.27.0 every
    # leaf took its consensus colour, so D9 (Ward C3, placed in C2) drew green on a C3 branch and stretched C2's span,
    # which moved the C2 label onto a C3 merge.
    label_to_cluster, placed_in = {}, {}
    for _, row in cluster_df.iterrows():
        _k = normalize_well_name(row["Name_Original"])
        label_to_cluster[_k] = int(row["Ward_Cluster"])
        if int(row["Ward_Cluster"]) != int(row["Hydro_Cluster"]):
            placed_in[_k] = int(row["Hydro_Cluster"])

    # Colour tick labels by cluster; star a consensus-placed well and colour it by the cluster it is placed in
    _ticks = ax.get_xmajorticklabels()
    for tick in _ticks:
        _k = normalize_well_name(tick.get_text())
        cid = placed_in.get(_k, label_to_cluster.get(_k))
        if _k in placed_in:
            tick.set_text(tick.get_text() + "*")
            tick.set_fontweight("bold")
        if cid in _clr:
            tick.set_color(_clr[cid])
            if BW_MODE:
                tick.set_fontweight("bold")
    ax.set_xticks(ax.get_xticks(), [t.get_text() for t in _ticks])
    for tick, _old in zip(ax.get_xmajorticklabels(), _ticks):
        tick.set_color(_old.get_color()); tick.set_fontweight(_old.get_fontweight())
        tick.set_rotation(90); tick.set_fontsize(8)
    if placed_in:
        ax.text(0.99, 0.76, "* placed by bootstrap consensus in\n" + "; ".join(
            f"C{c}: " + ", ".join(w.upper() for w, k in sorted(placed_in.items()) if k == c) for c in sorted(set(placed_in.values())))
            + "\n(its branch shows Ward's cut)", transform=ax.transAxes, ha="right", va="top", fontsize=9)

    leaf_clusters = [label_to_cluster.get(normalize_well_name(lbl), None) for lbl in dendro["ivl"]]
    leaf_idx_to_cluster = {i: cid for i, cid in enumerate(leaf_clusters) if cid is not None}

    # BW line style mapping for branches
    _bw_ls = {cid: BW_LINESTYLES[i % len(BW_LINESTYLES)] for i, cid in enumerate(sorted(CLUSTER_LABELS.keys()))}

    for xs, ys in zip(dendro["icoord"], dendro["dcoord"]):
        leaf_xs = [int(round(x)) for x in xs if x % 10 == 5]
        if not leaf_xs:
            continue
        leaf_idx = (min(leaf_xs) - 5) // 10
        cid = leaf_idx_to_cluster.get(leaf_idx, None)
        if BW_MODE and cid in _bw_ls:
            ax.plot(xs, ys, color=_clr.get(cid, "#BBBBBB"), zorder=2,
                    **_bw_ls[cid])
    # 1.27.0: the colour comes from link_color_func; only the weight is set here (the old overlay recoloured links that
    # touch a leaf by their leftmost leaf, and left the others in scipy's palette)
    if not BW_MODE:
        for _coll in ax.collections:
            _coll.set_linewidth(2.0)

    # --- Cluster labels on their branch horizontal lines ---
    cluster_leaf_xs = {}
    for i, cid in enumerate(leaf_clusters):
        if cid is not None:
            cluster_leaf_xs.setdefault(cid, []).append(i * 10 + 5)

    # For each cluster, find the highest internal merge (the horizontal line
    # at the top of that cluster's sub-tree) and place the label there.
    for cid in sorted(CLUSTER_LABELS.keys()):
        if cid not in cluster_leaf_xs:
            continue
        xs = cluster_leaf_xs[cid]
        x_min_c = min(xs) - 5
        x_max_c = max(xs) + 5
        # Find the highest merge whose span is within this cluster's leaves
        best_y = 0
        best_x_mid = (min(xs) + max(xs)) / 2
        for ixs, iys in zip(dendro["icoord"], dendro["dcoord"]):
            span_min = min(ixs)
            span_max = max(ixs)
            top_y = max(iys)
            if span_min >= x_min_c and span_max <= x_max_c:
                if top_y > best_y:
                    best_y = top_y
                    # The horizontal segment is at top_y; its x-midpoint
                    best_x_mid = (ixs[1] + ixs[2]) / 2

        short_label = f"C{cid}"
        ax.annotate(
            short_label,
            xy=(best_x_mid, best_y),
            fontsize=10, fontweight="bold",
            color="#333333",
            ha="center", va="bottom",
            xytext=(0, 4), textcoords="offset points",
            bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#666666", alpha=0.85),
            zorder=10,
        )

    # --- Eastern/Western block labels on the main branch lines ---
    _blocks = {
        "Eastern block": [1, 2],
        "Western block": [3, 4, 5],
    }

    for block_name, cids_in_block in _blocks.items():
        all_xs = []
        for cid in cids_in_block:
            if cid in cluster_leaf_xs:
                all_xs.extend(cluster_leaf_xs[cid])
        if not all_xs:
            continue
        # The merge that joins exactly this block's wells. When one of its clusters leaves the tree on its own (the Main
        # Forest, since D17's January 2021 reading was corrected) there is none, and the block gets no label.
        want = {k for k, c in enumerate(_leaf_c) if c in cids_in_block}
        best_y = next((float(Z[k, 2]) for k in range(len(Z)) if _under[_n + k] == want), 0)
        best_x_left = next((xs_[0] for xs_, ys_ in zip(dendro["icoord"], dendro["dcoord"]) if max(ys_) == best_y), min(all_xs))
        if best_y == 0:
            continue

        ax.annotate(
            block_name,
            xy=(best_x_left, best_y),
            fontsize=9, fontstyle="italic", fontweight="bold",
            ha="left", va="center",
            xytext=(8, 0), textcoords="offset points",
            color="#333333",
            bbox=dict(boxstyle="round,pad=0.3", fc="#f0f0f0", ec="#999999",
                      alpha=0.9, lw=0.8),
            zorder=10,
        )

    ax.legend(
        handles=[plt.Line2D([0], [0], color=_clr[c], lw=3,
                            label=CLUSTER_LABELS.get(c, f"C{c}"))
                 for c in sorted(CLUSTER_LABELS.keys()) if c in _clr],
        title="Cluster Assignments", loc="upper right", frameon=True,
    )
    ax.set_ylabel("Ward Linkage Distance", fontsize=12)
    fig.tight_layout()
    render_figure(fig, OUT_02_DENDROGRAM, autoscale_fonts=True, min_placed_pt=5.0)
    plt.close(fig)

    step("Generating Cluster Hydrograph + Water-Balance Figure...")
    regional_means = make_cluster_hydrograph_wb_figure()
    add_cluster_mean_level_numbers(rr, regional_means)
    add_cluster_mean_level_offsets(rr, regional_means)
    write_cluster_mean_level_table(regional_means)
    n_saved = rr.save(OUT_02_REPORT_NUMBERS)          # rewritten with the cluster mean levels
    step(f"Saved report numbers: {OUT_02_REPORT_NUMBERS.name} ({n_saved} rows, with the cluster mean levels)")

    step("Generating Per-Well Spaghetti Figure...")
    make_cluster_spaghetti_figure()

    amp_per_well = compute_cluster_amplitude_descriptors(wells_ref, cluster_df)
    add_amplitude_ratio_numbers(rr, amp_per_well)
    add_amplitude_damping_numbers(rr, amp_per_well)
    n_saved = rr.save(OUT_02_REPORT_NUMBERS)          # rewritten with the amplitude spread ratios
    step(f"Saved report numbers: {OUT_02_REPORT_NUMBERS.name} ({n_saved} rows, with the amplitude ratios)")

    step("Clustering Complete.")
