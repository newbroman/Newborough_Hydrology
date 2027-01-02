# Decisions

Analytical decisions taken in the course of this study, in the order they were
numbered. Each entry records what was decided, when, and whether it still
stands. They are cited by number from the Methods Supplement and the pipeline
documentation.

A decision appears here because a choice existed and one option was taken:
which wells enter a control tier, what a fitted constant may and may not be
read as, where a boundary between an input and a result falls. Several record
that a quantity the data appear to offer is not one the record can support, and
those are decisions too — the useful output of an analysis includes what it
declines to claim.

This is a distillation. The working record behind it carries, for each entry,
the question that prompted it, the reasoning, the alternatives weighed and any
later correction. Only the settled decision is reproduced here.

*Generated from the working record by `tools/build_public_decisions.py`. Do not
edit by hand.*

---

## Citations written before 2026-08-16

`ledgers/DECISION_LOG.md` was a second decision log whose D-numbers meant
different things. It is retired. Anything written before 2026-08-16 that cites a
D-id may be using the ledger numbering — translate it here first.

| Was | Is now | |
|---|---|---|
| ledger D-001 | **D-019** | imported verbatim on merge |
| ledger D-002 | **D-007** | already recorded here under a different number |
| ledger D-003 | **D-001** | already recorded here under a different number |
| ledger D-004 | **D-005** | already recorded here under a different number |
| ledger D-005 | **D-002** | already recorded here under a different number |
| ledger D-006 | **D-010** | already recorded here under a different number |
| ledger D-007 | **D-009** | already recorded here under a different number |
| ledger D-008 | **D-020** | imported verbatim on merge |
| ledger D-009 | **D-008** | already recorded here under a different number |
| ledger D-010 | **D-021** | imported verbatim on merge |
| ledger D-011 | **D-022** | imported verbatim on merge |
| ledger D-012 | **D-023** | imported verbatim on merge |
| ledger D-013 | **D-024** | imported verbatim on merge |
| ledger D-014 | **D-025** | imported verbatim on merge |
| ledger D-015 | **D-026** | imported verbatim on merge |
| ledger D-016 | **D-027** | imported verbatim on merge |
| ledger D-017 | **D-028** | imported verbatim on merge |

---

---

### D-001 — C4 β₃ triangulation retired

*2026-07-24*

The triangulation is retired. The direct centroid fit stands as the cluster coefficient.

**Revisit if** the C4 centroid VIF rises materially relative to the rest of the network on a future data vintage. The open-dune anchor (0.058 month⁻¹) is retained in report9 §5.2.3 as a conservative bound only — it opens the closure residual well beyond the fitted value.

### D-002 — SSM fitting-window policy — the 100-month window is a comparison window, not a cap

*2026-08-16*

The pipeline is **not re-cut**. The published per-well coefficients keep the comparison window. The improvement available on full records is **reported as a cited sensitivity** (D-005) rather than adopted.

**Revisit if** a future analysis needs per-well coefficients pooled or ranked across wells on a fit-quality metric — that needs an equal window and should use the existing comparison constant, not a new one. Full audit and evidence: `NRG_window_policy_spec_2026-08-14.md`.

### D-003 — Panel balance does not require an equal window

*2026-08-16*

Full-record fits do not unbalance the per-well comparisons. The imbalance is measurable and benign. The real composition imbalance is in the cluster centroids, and is disclosed rather than removed (D-004).

**Revisit if** a future vintage introduces wells whose record length correlates with cluster, which would reconnect epoch to the contrasts.

### D-004 — Cluster centroids keep growing membership; the disclosure is corrected

*2026-08-16*

The published coefficients stand. The **§3.4.1 sensitivity statement is corrected** so the disclosure matches the data, and the check is emitted to a committed CSV.

**Revisit if** a cluster's membership changes, or the composition sensitivity at any cluster exceeds the C4 figure — at which point fixed-membership centroids (the fix `clearfell_common` v1.7.0 already applies in the BACI suite) should be specced properly.

### D-005 — CEH13/CEH14 exclusion is reported, not adopted

*2026-08-16*

Not adopted. The published C4 centroid remains the nine-member fit. The exclusion is **reported as a sensitivity** in report9 §5.2.3.

**Revisit if** the report is restructured such that C4's headline is regenerating anyway, or a reviewer requires the exclusion in the headline. If adopted, scope it to the **coefficient fit only** — the two wells are anomalous in dynamics, not level, and must stay in `03_regional_averages.csv`.

### D-006 — Editorial principle: published numbers stand, improvements are cited as sensitivities

*2026-08-16*

**Keep the published numbers; report the improvement as a cited sensitivity, traceable to a committed CSV.** Re-cut only when the published number is *wrong*, not when it is merely improvable.

**Revisit if** a published number is found to be wrong rather than superseded, or sensitivities accumulate to the point that the headline is no longer the best available estimate.

### D-007 — Drainage datum fixed at 3.7 m on a Darcy regime argument

*2026-08-13 rationale confirmed 2026-08-16*

`DRAINAGE_DATUM = 3.7 m`, uniform, justified on the deeper-datum Darcy argument recorded in SI Note S9.

**Revisit if** any cluster returns a negative β₃ at the uniform datum — the project rule is that a negative β₃ means the datum is wrong.

### D-008 — HEADLINE_LAG = 0 after the bucketing fix

*rationale confirmed 2026-08-16*

Rainfall enters the SSM without a lag: `HEADLINE_LAG = 0`.

**Revisit if** the measurement protocol changes.

### D-009 — Two Approach-B specific-yield aggregations, and which consumes which

*rationale confirmed 2026-08-16*

Supersedes the other — they are different aggregations and are not interchangeable. The cluster-level event median (C3 = 0.3255) is reported in Paper 1 Table 4; the median of per-well event estimates (C3 = 0.3057) is consumed by Scripts 09d/20/29/30/31/37b and is the value behind λ.

**Revisit if** a consumer is added — it must state which aggregation it takes. Note λ is referred to **by name, never by number**; there is no single correct value.

### D-010 — τ = Sy/β₃ retired as a timescale

*rationale confirmed 2026-08-16*

It is the storage–drainage index, a diagnostic. The Sy-free recession time is 1/β₃ and the reported half-life is t½ = ln(2)/β₃.

**Revisit if** never, on current understanding — this is a definitional correction, not a modelling choice.

### D-011 — No asserted results in code

*2026-08-16*

Results, rankings and superlatives are **derived at run time** from the script's own outputs, or they are not stated in code at all.

**Revisit if** never. If a finding is worth stating, it is worth deriving.

### D-012 — Mirrors are generated; claims are registered

*2026-08-16*

Markdown mirrors are **generated** from the ODTs by `tools/refresh_mirrors.py` and never hand-edited; the lints read the mirrors. `tools/cite_check.py` runs a **standing** comparison of every published value against the corpus, and evaluates `tools/claims_register.csv` for the assertions that carry no number.

**Revisit if** the editing surface changes (e.g. markdown becomes canonical and the ODTs are generated), which would invert the direction but not the principle.

### D-013 — Map extent retained at 365800 in Scripts 07, 11b and 20

*2026-08-16*

The three scripts keep 365800. A comment at each site records that this is deliberate and names this entry; no behaviour changes.

**Revisit if** the report's figures are re-laid-out and a uniform extent becomes worth the re-render, or a new script needs the extent — in which case it imports from config and joins the 365500 group, widening a split that is currently three scripts plus 11c.

### D-014 — 09d's specific-yield fallbacks aligned on default_value("Sy")

*2026-08-16*

Both now return `pipeline_params.default_value("Sy")`. The row-missing branch moves from **0.30 to 0.25**.

**Revisit if** `_DEFAULTS["Sy"]` is revised, which now moves both branches together — as intended.

### D-015 — Citation index: confirmed rows gate, unreviewed rows advise, rejections do not inherit

*2026-08-16*

Three rules. (1) Only rows a human has **confirmed** gate the build; unreviewed rows are reported as advisory. (2) A **confirmation** is inherited by every other occurrence of the same key — the judgement is made once, the locations follow. (3) A **rejection is not inherited**: it is recorded per location.

**Revisit if** the documents gain explicit citation markers, at which point the index becomes derivable rather than curated and the confirm step goes away.

### D-016 — LCSC_DATA_LIMIT is a config constant, not a per-script local

*2026-08-16*

`config.py` holds the single declaration; `model_utils` re-exports the name so `from utils.model_utils import LCSC_DATA_LIMIT` (Script 30) still resolves. Scripts 03 and 08 import it. Script 03's `MIN_OBS_PER_WELL` likewise becomes an alias of `config.SSM_MIN_OBS`. Values unchanged: 100 and 30. No fit, metric, figure or CSV changes.

**Revisit if** the per-well window is ever changed from 100. It now moves in one edit and propagates to all three consumers, which is the point — but the published per-well coefficients, the benchmark and Script 30's sensitivity all move together, so the change is a re-run of the analysis, not a tweak.

### D-017 — The duplicate top-level utils/ package is removed

*2026-08-16*

Remove. The directory is moved to `_to_delete/utils_stale_package_2026-08-16/`; the six files therefore read as deleted in `git status` and the deletion is staged by the next `git add -A` (nrg_git.sh option 2). Git history is preserved. The `git rm --cached` was **not** run from the bridge deliberately: per the 2026-08-12 ops note, git invoked through the FUSE mount cannot unlink `.git/index.lock` and leaves a stale lock behind. Martin deletes `_to_delete/` on his own machine.

**Revisit if** a second import root is ever wanted deliberately — in which case it needs an `__init__.py`, a distinct package name and a reason, not a copy of an existing name.

### D-018 — cite_check strips only real HTML tags

*2026-08-16*

Tighten to `</?[A-Za-z!][^<>]*>`: a tag must open with a letter or `!` and may not contain a further `<`.

**Revisit if** a mirror ever legitimately contains `<` inside a tag attribute, or the mirrors move to a format that needs real HTML parsing rather than a regex — at which point parse, don't widen the pattern.

### D-019 — Drainage datum geometry: surface-following, not mAOD

*2026-06-08, refined 2026-08-12*

A common **depth below ground** — a surface-following base. The datum enters the model in exactly one place, the β₃ predictor `h_disp_prev = DRAINAGE_DATUM + h_prev`; it cancels from Δh entirely.

**Revisit if** the per-well datum sweep is regenerated and the depth-on-elevation slope moves materially away from ~0.13 (e.g. above ~0.4), or the network is extended into terrain that breaks the surface-following assumption.

### D-020 — k = 5 partition, post-v1.3.0 blacklist, canonical cluster IDs

*undated*

**k = 5**, analyst-fixed (not silhouette-selected), on Ward's linkage over `1 − Pearson` between well hydrographs. Current membership: C1 Lake Edge 7 · C2 Dune 24 · C3 Western Residual 21 · C4 Main Forest 9 · C5 Coastal Forest 5 = 66 reference wells. IDs, labels and colours come **only** from `config.py` `CLUSTER_LABELS` / `CLUSTER_COLOURS` — never from the raw Ward's integers in `02_07_cluster_membership_k5.csv`, which are pre-remap and non-canonical.

**Revisit if** the blacklist changes, the extended network is folded into the clustering input, or a rerun moves the Pearson+Ward reproduction ARI off 1.000.

### D-021 — Script 16 water balance is Sy-free

*undated*

**No.** The partition is derived from SSM headspace ratios and observed recession rates. **No Sy-dependent conversion anywhere in Script 16.**

**Revisit if** a volumetric (m³) product is required that genuinely needs Sy — in which case it is a *separate*, explicitly Sy-dependent output, not a change to the partition.

### D-022 — Forest interception is a partition of the PET budget, not an addition

*undated*

`FOREST_INTERCEPTION` enters the water balance as a **partition of the PET energy budget** — not an additive term on top of PET. Applies to **both C4 and C5**.

**Revisit if** a site-specific interception measurement replaces the literature value, or a canopy-phenology term is introduced (currently one of the open candidates for the C4 semi-annual residual).

### D-023 — No hand-maintained analytical step-count headline

*undated*

**documents cite manifest fields.** There is deliberately **no** single hand-maintained "analytical headline" constant. The short-form headline is the **total registered** count.

**Revisit if** never for the framing. When a step is added or retired, the manifest moves on its own and the guard trips if a documented count no longer matches — that trip is the signal to re-read this entry, not to edit a constant.

### D-024 — λ is referred to by name, never by number

*undated*

The forest-interception drawdown reach `λ = √(Kb/(Sy·β₃))` is referred to **by name**. The render is `20_drawdown_propagation_nohead.png` (Script 20) = report **Figure 50** = Paper 1 **Figure 19**.

**Revisit if** never for the naming rule. The number is retraced on every rerun.

### D-025 — `datum_geometry_test.py` not promoted to a numbered pipeline step

*2026-08-12*

**No.** Instead, state the derivation in the methods, naming the committed CSVs the slopes are read from.

**Revisit if** the diagnostic starts being cited in more than one document, or needs to be rerun routinely rather than once.

### D-026 — Never write ODT files through odfpy

*undated*

**read** and flatten with odfpy if useful; **write** by editing `content.xml` as text and rezipping with `mimetype` stored first.

**Revisit if** never, unless odfpy fixes the round-trip and it is verified byte-identical on a real project document.

### D-027 — Retirement hygiene: a retirement triggers a documented sweep

*2026-08-14*

A retirement is **one Decision Log entry carrying a full removal checklist**, not just a code deletion.

**Revisit if** the checklist proves too heavy in practice — in which case trim it, but keep item (4), which is the one that actually failed.

### D-028 — An observational metric does not inherit SSM-failure exclusions

*2026-06-27*

**No. Blanket-include.** The amplification coefficient excludes the lake gauge only. The *calibration* regression (amplification vs β) separately drops the SSM-unreliable wells, because there β is the untrustworthy axis.

**Revisit if** the amplification coefficient ever acquires an SSM-derived input, at which point the independence argument lapses.

### D-029 — One decision log, at the repo root

*2026-08-16*

This file, at the repo root, is canonical. The ten decisions that existed only in the ledger copy are imported verbatim as D-019 to D-028; the seven that existed in both keep their root ids, with the old ledger ids recorded in the mapping table above. `ledgers/DECISION_LOG.md` is replaced by a stub pointing here, and `tools/decision_lint.py` now fails if a second decision log appears anywhere in the tree.

**Revisit if** the ledger family grows a genuine need for decision records scoped to one ledger — in which case they are sections of this file, not a second file with its own numbering.

### D-030 — The clustering basis stays the full record; month-wise stability is disclosed

*2026-08-16*

The partition stays on the full record. **Month-wise stability is added to the pipeline and reported alongside the existing well-wise bootstrap**, and both month-wise statistics are published.

**Revisit if** a well's *character* is shown to change materially within the record — a genuine regime shift rather than sampling noise. The pre/post halves agree with each other (ARI 0.733) better than either agrees with the full record, which argues against it, but that test is coarse. Also revisit if k is reopened: month-wise reproducibility this flat is consistent with the underlying structure being a gradient with five defensible cuts rather than five natural kinds. Nothing published depends on the clusters being natural kinds, but the question is fair and is better answered before a referee asks.

### D-031 — Cluster membership is not an intervention detector — tested and dropped

*2026-08-16*

Tested, negative, dropped. Do not rebuild it.

**Revisit if** a future intervention is large enough to break the correlation structure rather than shift the level — a hydrological disconnection rather than a canopy or surface change.

### D-032 — The "≥100 months" transferability claim is scoped to fitting, not to the partition

*2026-08-16*

It supports admission and model fitting. It does **not** support a reproducible partition, and the claim is rescoped to say so.

**Revisit if** the partition is re-derived on a basis whose reproducibility is measured rather than assumed — in which case quote that method's own figure, not this one.

### D-033 — One window: cluster coefficients move to the comparison window

*2026-08-16*

*(withdrawn — see above)* Martin's call, 2026-08-16 was **the 100-month comparison window.** Centroid fits move to it, so Table 3, Figure 48 and the benchmark share one basis and the report tells the reader about one window rather than three. The full-record values are **cited as the sensitivity**, explicitly, wherever they change a conclusion.

**Revisit if** a future analysis needs record-average rather than current-state cluster coefficients, or C4's window-basis non-significance proves load-bearing for a conclusion the sensitivity citation cannot carry.

### D-034 — Two bases, both published; scenarios stay single-numbered

*2026-08-16*

**Keep both bases; publish both.** Nothing is re-cut. Table 3 prints the full-record and comparison-window estimates **side by side for all five clusters**, from the new `03_14_centroid_window_sensitivity.csv`. The scenario layer keeps **single** numbers, on the published full-record coefficients; the current-state contrast is reported **once, as a sensitivity**, not as a parallel set of scenario outputs. The window policy is explained in the methods through the record-basis table rather than by making the pipeline uniform.

**Revisit if** the scenario current-state sensitivity comes back material — a measured reason to reopen, rather than the aesthetic one that opened it. Note also that a reader who finds the report leaning on "but on the full record…" repeatedly in the C4 narrative is seeing the same signal.

### D-035 — Stores carry computed precision; rounding is a display step

*2026-08-18*

**No. Stores carry what the pipeline computed; rounding happens where a number is displayed.** The three-decimal convention stands as a display rule, with one rider: **values below 0.1 are shown to three significant figures rather than three decimal places.** Store-time rounding removed from `report_numbers_utils`, `pipeline_params`, and Scripts 17, 18, 09a, 10a and 10h.

**Revisit if** a consumer is found that depends on a stored value being pre-rounded, or the display rider proves ambiguous at a real call site.

### D-036 — Thornthwaite heat index on a trailing 12-month window

*2026-08-18*

Sum `I` over the **trailing 12 months ending at the month being computed** (Martin's proposal). The first eleven months of the record, which have no complete window, are back-filled from the first that does.

**Revisit if** the record is only ever analysed at complete calendar years, in which case the classical form is preferable for citability; or a source of the station's own published PET becomes available, which would supersede computing it at all.

### D-037 — The residual field does not adjudicate CEH14; ridge recharge stays a named candidate

*2026-08-18*

**No on both counts.** The residual field stands as a **network-level** result and is retained as such. It does **not** adjudicate the two wells whose beta_3 is itself anomalous (CEH14, CEH13). Ridge-derived recharge is retained across the corpus as a **named, unconfirmed candidate** at CEH14 specifically — neither asserted as the mechanism nor excluded.

**Revisit if** a fit resolves CEH14's beta_3 positive without adding a term to the three-term SSM (both the full record, -0.0146, and the comparison window, -0.0207, are currently negative and neither is significant); **or** a monitoring point is installed between CEH14 and the ridge toe, which would let the source head be observed rather than inferred and would make the amplitude-ratio question decidable.

### D-038 — One per-well WTF Sy table, named for the script that writes it

*2026-08-19*

Retire the `17_`-named copy. `OUT_18_WELL_SY_TABLE` (`18_wtf_01_well_sy_estimates.csv`) is the single path; all eleven consumers now read it. `INT_WTF_WELL_SY` is **removed** from `paths.py`, not aliased, so a stale importer fails loudly.

**Revisit if** Script 17 is ever changed to produce a per-well table of its own, in which case a `17_`-prefixed file becomes correct and the two aggregations need re-separating; or the 18-series output directory is restructured.

### D-039 — The cluster attribution declares a balanced basis; c is not a climate background

*2026-08-19*

The decomposition is computed against a declared **balanced** observed basis: `observed_balanced_annual_mean_mm_yr`, the OLS slope of the annual cross-well mean of the per-well seasonal metric over the same well-set as 25_02. The basis is named inside the file by a literal `decomposition_basis` column. The centroid slope and the per-well mean are retained as context columns and are no longer subtracted from. `c` is reported as `far_field_offset_mm_yr` — its literal meaning — beside a new `climate_cwb_mm_yr` = 1000·β_cwb·d(CWB)/dt, because **c is not separately identified**. Every column whose meaning or basis changed was renamed rather than reused (`predicted_climate_mm_yr` → `far_field_offset_mm_yr`, `predicted_total_mm_yr` → `modelled_total_mm_yr`, `residual_mm_yr` → `unexplained_mm_yr`, `*_pct_of_observed` → `*_pct_of_basis`), so a stale reader raises a `KeyError` instead of silently reading a different quantity.

**Revisit if** the panel gains a covariate that pins the level independently of the CWB (an absolute-datum or regional-network constraint), in which case `c` becomes identified and the two columns can be collapsed; or the per-well record windows are equalised, in which case the per-well mean and the balanced basis converge and the distinction stops earning its place.

### D-040 — The matched-window refit is reported, not adopted

*2026-08-19*

Not in this change. The refit is emitted to `25_11_matched_window_sensitivity.csv`, marked `status = reported_only_not_adopted`, and nothing downstream reads it. The published δ₀ and L in 25_01 stand.

**Revisit if** the owner decides the far-field constant must be estimated on a common window; or the network gains enough long-record wells that the split stops changing the answer.

### D-041 — A document's in-text version is derived from its filename; the date follows only when the number moves

*2026-08-19*

The filename is authoritative. `tools/doc_version_sync.py` derives the version from the `_v1_9_24` suffix (underscore-separated integers, joined with dots -> 1.9.24) and writes it into the document; the disagreement is a `tools/check_all.sh` gate. The month and year are refreshed from the live file's mtime ONLY when the version number itself changes, and the gate never looks at them. A version-string sync is bookkeeping, not an edit batch, so it edits the live file in place and does not bump the filename.

**Revisit if** documents start carrying a release date distinct from their last edit (a publication date), in which case the parenthesis is no longer a function of the file and must be typed and gated separately; or the repository gains a mechanism that preserves mtime across clones, which would make the date gateable.

### D-042 — The far-field level is drawn as a band, and the coastal/climate crossing is retired

*2026-08-19 · **superseded***

Stop drawing a far-field driver and stop computing a crossing. The coastal reach is unchanged. In its place the panel draws a **band** spanning `identified_sum_mm_yr` (c + β_cwb·d(CWB)/dt) across **every** matched-window specification in `25_11_matched_window_sensitivity.csv`, accumulated over the same horizon as the coastal curve, labelled as a far-field *level* that is not separately identified and whose sign is unresolved. No specification is selected by name: the band is the min and max of that column, so it tracks the table rather than this file. Removed: the flat climate line, the crossing marker and its annotation, the `cross_x` return, the `crossing_m` key on `mechanism_fig_utils.load_reach()`, and the `climate_5yr_head_mm` / `climate_20yr_head_mm` columns of `09f_01_reach_profile.csv` (replaced by `far_field_level_lo_head_mm` / `far_field_level_hi_head_mm`, signed, on the coastal 5-yr basis).

**Revisit if** the far-field level becomes separately identified (a design that breaks the offset/CWB-trend trade-off, or a covariate that carries no trend over the fitted span), in which case a level with a sign can be drawn and a comparison with the coastal term becomes meaningful again; or the owner adopts a matched window (D-040's Revisit-if), which would change what the band spans.

### D-043 — Nothing replaces the flat climate line; panel (a) returns to five curves

*2026-08-19 amended 2026-08-19*

Empty. The band is withdrawn. Panel (a) is five distance-decay curves — scrape dipole, standing pine, thinned forest, 6 m acute storm, 5-year coastal accumulation — plus the measured anchors and the reach-L rule. Script 09g follows *for the band only*: no band is drawn there either, and `load_reach()` emits no `far_field_lo/hi` keys. (Per the amendment above, 09g does still draw the far-field term itself, signed, from 25_01, and its stack and the lay figure keep their three panels.) The two `far_field_level_*` columns of `09f_01_reach_profile.csv` and the four `pipeline_params._DEFAULTS` fallbacks that supported them are retired with it.

**Revisit if** the far-field level becomes separately identified, in which case a term with a sign and a magnitude can be drawn and compared; or a future reviewer asks why the panel shows no site-wide term, which is a caption question, not a figure question, and is answered from 25_11.

### D-044 — The far-field constant is a window statistic, not a rate

*2026-08-20*

`c` is **identified but not interpretable as a rate**. No far-field rate is quoted in any document. Where the site-wide decline needs an account, it is treated under the existing β₁ / seasonal-redistribution argument, not here.

**Revisit if** the record lengthens enough that the far-field series stops being dominated by multi-year excursions, at which point a window-stable asymptote would be a different object from this one and could be re-examined. A single window agreeing with the observed trend is **not** sufficient — the sweep shows agreement occurs by coincidence at some starts.

### D-045 — The coastal panel's well-inclusion policy

*2026-08-20*

Three rules, all in `load_panel` and `apply_scrape_treatment`: (a) extended-network wells take their cluster from the sitewide Pearson audit's `Best_Match_Cluster`; (b) wells installed after their scrape are dropped entirely, wells scraped mid-record are censored at the scrape date; (c) ceh4 is retained in full.

**Revisit if** a further scrape is cut, or a post-install well accumulates enough post-scrape record to support a censored rather than dropped treatment. Any new scrape well is classified by **when it was installed relative to the cut**, not by its distance from the footprint.

### D-046 — Forest-free means not under canopy, not "not in C4/C5"

*2026-08-20*

**Land cover.** `exclude_forested` keys on the `in_forest` flag Script 01 derives from the committed plantation outline. The headline δ₀ moves from −26.42 to **−31.33 ± 1.97** (L = 895 m) on 61 wells. The canopy-controlled full-network fit is reported alongside it, and its agreement is the evidence that the forest is not driving the gradient.

**Revisit if** the plantation outline changes — a clearfell moves the boundary and wells change class — or the network gains near-shore wells that reduce ceh3's leverage. **δ₀'s sensitivity to ceh3 is stated wherever δ₀ is quoted**; a single well carrying 2–4 mm/yr of a headline is a fact about the network, not a defect to be hidden, but it must not go unmentioned.

### D-047 — The headline coast-edge rate is quoted at 150 m, not at d = 0

*2026-08-20*

**Neither question needed answering, because the headline was being quoted in the wrong place.** The headline is now the fitted trend at `config.COASTAL_REFERENCE_DISTANCE_M` = **150 m**, emitted as `Headline_coastal_rate_at_ref`: **−26.18 mm/yr, delta-method SE 1.45, 95 % CI [−29.0, −23.3]** on the forest-free linear-capped fit. δ₀ and L remain in `25_01` as fitted parameters, and δ₀'s note in `25_report_numbers.csv` now labels it an extrapolation and points at the new key.

**Revisit if** the network gains a well closer than 150 m, which would allow the reference to move shoreward and should prompt asking whether it ought to; or the near-shore wells are lost, at which point the guard fires and the constant must move inland. **Do not move the reference distance to make a number look better** — it is set by where the data starts, not by what it yields.

### D-048 — ceh12 leaves the coastal-gradient population

*2026-08-20*

Excluded from **every** coastal-gradient specification via `config.COASTAL_GRADIENT_EXCLUDED_WELLS`, applied in `load_panel()` before the cluster restriction so no fit can pick it up. Martin's ruling, 2026-08-20.

**Revisit if** other wells are identified on the ridge — ceh12 is currently a clean outlier rather than the top of a continuum, which is what makes a single-well exclusion right; a set would want a geometric criterion instead of a name. Also revisit if the ridge is ever shown to be hydraulically connected to the dune aquifer over the study window.

### D-049 — The far-field term leaves the 09g mechanism figures

*2026-08-21*

It is removed from the 09g reach figure, the reach stack and the lay-drivers figure. `uniform_offset_table()`, the `FARF` palette entry and the `far_field_*` keys `load_reach()` emitted are retired with it. The grid's driver count is now **derived from the driver register rather than typed**, so it cannot go stale again; it renders "Three drivers". Martin's ruling.

**Revisit if** the far-field level becomes separately identified *across* windows, not merely within one — which is a different and stronger condition than D-043's revisit clause, and is what D-044's amendment shows is not currently met.

### D-050 — A far-field control tier, and what it revealed about the BACI corroboration

*2026-08-21*

Build `FAR_FIELD_CONTROL_WELLS` = **nw4b, wmc1, ceh5, l7, ceh6** — five open-ground wells beyond 1.6 × the fitted reach, mean 1946 m, contrast 1393 m against WMC3. Admission is a **multiple of the fitted reach**, not a typed distance, so the criterion moves if the reach does. The tier does **not** join the `Combined` control set: folding it in would move a published number for no analytical gain.

**Consequence.** `baci_absorbs_mm_yr` is a **nuisance parameter fitted to absorb whatever the model leaves**, not an independent estimate of the gradient. Comparing it against the gradient model's single prediction is a category error, and the agreement on the Forest tier is as much an artefact of that tier's narrow span as the disagreement elsewhere is of a wide one. **The BACI leg of the coastal-gradient corroboration is withdrawn.** The easting × time term continues to do its actual job in Script 10a — absorbing the easting-correlated trend so it cannot alias into the felling steps — and nothing about the published clearfell results changes.

**Revisit if** the ANCOVA replaces its linear easting × time covariate with a distance-decay term of the same form as the gradient model, at which point the comparison becomes meaningful and the tier becomes the test it was built to be. That is the constructive route out of this, and it is a Script 10 design change.

### D-051 — The CCW 1989–96 block enters the pipeline as a raw input

*2026-08-21*

Script 39 is registered in Phase 16 as an analytical-default step and reads two files that no earlier step produces: `data/ccw_1989_1996_depths.csv` and `data/ccw_1989_1996_code_map.csv`. This is a documented exception to the rule that scripts never read raw inputs unless they are Script 01, in the same class as Scripts 09/10 for the BACI and Script 24 for sunshine hours.

**Revisit if** the historic block is ever extended to a size where it should join the cleaned matrix properly — a second recovered epoch, or the FC well records reduced to the same datum — at which point the right answer is a Script 01 branch with an epoch flag, not a second edge-reading step.

### D-052 — The Paper 1 SI definition of the LCSC

*2026-08-21*

The definition is wrong and is replaced. LCSC is `100/β₁`, and Section S6.4 now says so, gives the dimensional argument, states the *lumped* caveat, and names its source file. The **name is canonical and unchanged**.

**Revisit if** a script is ever added that emits a variance-decomposition statistic for the climate terms. That would be a genuinely new quantity and needs its own name and symbol — it must not reclaim "LCSC", which is in the abstract and four other places.

### D-053 — The forest reach is quoted at 230 m, on the figure as well as in the prose

*2026-08-22*

**230 m everywhere, including the figure.** Twenty-one occurrences across seven documents now read 230, and Script 20 renders the annotation and its console line through `quote_reach_m()`, which rounds to `config.REACH_QUOTE_NEAREST_M`.

**Revisit if** Sy or β₃ moves enough to carry λ across a rounding boundary — past 235 m or below 225 m. At that point the quoted figure changes and every document moves with it, which the SPREAD check (D-054) now makes visible in one run.

### D-054 — The sweep asks two questions, not one

*2026-08-22*

A second check, **SPREAD**, added at `cite_check` v1.9.0. Alongside "does the corpus quote the committed value?" the sweep now asks **"does the corpus quote the same value everywhere?"**, and reports the distinct set of renderings found near a quantity's anchor. Values of magnitude ≥ `LARGE_VALUE_MIN` are also searched at dp = 0 in the same release.

**Revisit if** the registered set grows past a handful of quantities and the per-quantity exclusions start duplicating `symbol_register.csv`. At that point the right move is to read the anchors out of the symbol register rather than maintain two lists, and this entry is the reason not to do it prematurely — the two registers answer different questions and only overlap on the symbols.

### D-055 — The drainage datum becomes z₀, in the equations as well as the prose

*2026-08-22*

The datum becomes **z₀**. Diffusivity keeps D: it is standard in groundwater hydraulics and not ours to reassign. The rename covers **62 prose occurrences across six documents and four embedded equation objects in report8**. `DRAINAGE_DATUM` keeps its name in code.

**Revisit if** a downstream tool is ever built that parses the equations rather than rendering them. z₀ as MathML is `<msub><mi>z</mi><mn>0</mn></msub>`, which a naive parser reads as a subscripted variable rather than a named constant.

### D-056 — Near misses carry a heavier anchor than exact hits

*2026-08-22*

The sweep was finding both real drift and coincidences, and the two are now separated. The anchor test is **permissive for an exact hit and strict for a near miss**: a near miss must sit near a SUBJECT anchor *and* a QUANTITY anchor, where a key naming both is split into the two groups. Triage falls from 195 rows to 119 while recognised citations **rise** from 258 to 267.

**Revisit if** a real drift is ever found to have been hidden by the strict near-miss anchor. The failure mode to watch is a document that reports a number without naming the quantity anywhere near it — in which case the document has a problem the sweep is right not to paper over.

### D-057 — The site-wide climate term leaves the driver ranking

*2026-08-22*

The climate term is **listed but not ranked**. The report no longer states that climate is the largest driver, and no site-wide rate is quoted. Coastal retreat becomes the reference term, at −85 mm site-mean over twenty years. The direction of the climate effect is retained and sourced to the other evidence in the same chapter; only the magnitude goes.

**Revisit if** the panel gains a covariate that pins the level independently of the CWB — the same condition D-039 names — in which case `c` becomes a rate and can be ranked; **or** the record lengthens enough that the site-mean trend clears its detection floor. On the current spread that needs roughly a doubling of the record, which is the same conclusion the record-length analysis reaches for every other rate in this study.

### D-058 — The unexplained uniform decline is quantified and ranked

*2026-08-22*

The site-wide decline is quantified as the **unexplained uniform decline**, at **−11.0 mm yr⁻¹**, ranked first on the site-integrated footing at −220 mm over a twenty-year horizon against coastal retreat's −85 mm — **as a central estimate the record does not resolve**, and stated as such wherever it appears. Script 37b's uniform row is sourced from it instead of from `c`.

**Revisit if** a per-cluster standard error is computed for the balanced basis, which would let the uniform term carry a real interval instead of inheriting the site-mean floor; or the record lengthens enough to clear that floor. Either would turn a central estimate into a rate and the ranking would stop needing its caveat.

### D-059 — The SSM over-predicts head where the water table reaches the surface

*2026-08-22*

It is a property of the model, it is measurable in the committed modern record, and it is recorded as a limitation of the SSM's functional form at wells whose water table reaches their own ground surface. **No published coefficient, step or gradient changes.**

**Revisit if** the residual-versus-level relationship is emitted as a committed artefact rather than a working note, at which point the bias could be quoted per well and a corrected scenario Δh offered for slack wells; or a non-flooding comparison group with data above −0.25 m becomes available, which would separate surface bounding from a general high-level nonlinearity. The non-flooding wells also trend negative toward their own shallowest levels, so that separation is not yet clean.

### D-060 — The long-run coastal retreat rate is measured, and is a quarter of the twenty-year rate

*2026-08-22*

The long-run rate is measurable. From OS Anglesey XXV.NW (revised 1899) against the 2015 DEM, the dune edge retreated a **median 75 m in 116 years = 0.65 m yr⁻¹**, and the high-water line **137 m in 127 years = 1.08 m yr⁻¹**. **The dune-edge figure is the citable one.** Neither committed constant changes.

**Revisit if** the measurement is scripted so it reproduces from committed inputs rather than living in a working note; the MHW definition drift is quantified, which would make the 1.08 m yr⁻¹ tidal figure citable too; or an intermediate epoch (1920s revision, 1940s–50s aerial photography) is added, which would test whether the acceleration is real or an artefact of comparing a long-run mean with a storm-weighted window.

### D-061 — Script 10a is principal for the clearfell step; Script 10k for the zone comparisons

*2026-08-23*

**+113 mm, Script 10a, is the §4.6 headline for the Impact step.** Script 10k is principal for **comparing zones** — Impact against Edge against C3/Warren — where a single coefficient vector and covariance matrix make the zones exactly subtractable. Martin's ruling, 2026-08-22. The 10k docstring's primacy claim is retired under D-011 (10k v1.3.1); no code path, output or committed value changes.

**Revisit if** the Impact zone gains a second well, which would remove ground (2) and make the pooled estimate competitive for the step as well as the comparison; or a normalisation is found that reconciles the paired and pooled estimators on the same contrast, at which point the sign disagreement above becomes a resolvable quantity rather than a stated tension; or Script 10f is changed to form the Impact-minus-control contrast itself, which would make the −21.9 mm a committed value and require the panel description to be rewritten around it.

### D-062 — z is the test statistic, z₀ is the datum, and the register may hand z to nobody

*2026-08-23*

**the bare letter z belongs to the standard-normal test statistic; z₀ belongs to the drainage datum; no register sense may be re-lettered onto either.** `d_depth` is **retired**, not re-lettered, with the replacement `(rewrite as: −h, depth below ground)`. And where a comparison survives at all, **report the difference with its standard error rather than a z ratio** — the difference is the informative quantity and the ratio hides it.

**Revisit if** a second standard-normal statistic enters the corpus under a different name, or a register sense arrives whose conventional glyph genuinely is z — at which point `RESERVED_GLYPHS` needs an owner recorded rather than `None`.

### D-063 — `living/` is a separate lane from the report, and stays one

*2026-08-23*

`living/` remains a **separate operational lane**. It is not a chapter of the report, its outputs are not report artefacts, and it is not run by `run_analysis.py`. `living/forecaster_monthly_update.sh` stays gitignored; `tools/*.sh` is admitted (see below). Nothing here changes what `living/` does.

**Revisit if** the report ever needs to quote a level more recent than the last pipeline rerun. That is the only thing that would make the two lanes want to share a data path, and it should be answered by rerunning the pipeline on a later extract rather than by reading the living hub.

### D-064 — The report is a technical record; Papers 1 and 2 are what gets defended

*2026-08-23*

**develop it as a technical record, alongside the Methods Supplement. Paper 1 and Paper 2 are the outputs that have to be defended.** Nothing is deleted to make the report smaller.

**Consequence.** a Paper 2 methods supplement is a required deliverable, not an improvement. Its contents are a selection from S.6, S.7, S.14, S.15, S.15c, S.18 and S.20, adapted from record voice to paper voice; S.1–S.5 and S.10–S.13 stay deferred to Paper 1's SI, which is what the seventeen cross-references already assume.

**Revisit if** a journal requires the technical record itself as supplementary material at a length it will not accept, which would make the report's size a publication constraint rather than a readability one — a different question from the one settled here.

### D-065 — Paper 2 claims its transferability, and the structured abstract honours D-057 by naming only what the fit identifies

*2026-08-23*

**a new §5.6 that claims the mechanisms and explicitly disclaims the magnitudes; and a 225-word abstract that ranks the interventions only against coastal-retreat drawdown.**

**Revisit if** the target journal changes and the 225-word structured abstract is no longer required, in which case the D-057 caveat should be restored to the abstract in full rather than left to the body — the structural honouring above is a consequence of the word limit, not a preference.

### D-066 — `cite_check` becomes unit-aware for metres quoted in millimetres, and M23 is answered by M31 rather than fixed

*2026-08-23*

**the checker converts, metres to millimetres, gated at three significant digits and behind the strict anchor. The documents are not standardised. M23's rule is not adopted; the tightening it wanted ships inside M31's pass and nowhere else.**

**Revisit if** the millimetre pass's precision falls below about 80% as the corpus grows — in which case the gate goes to four significant digits and the pass admits almost nothing, and the durable answer becomes teaching `build_citation_index.py` to propose millimetre renderings so the rows are confirmed by hand once rather than re-adjudicated on every run.

### D-067 — §4.10 lands by relocation, and the cross-reference re-point is scoped to references that were correct before the move

*2026-08-23*

**the permutation is applied only to references that were demonstrably correct before the move. References that were already wrong are corrected by meaning, one at a time, against a unique text anchor and with the reason recorded (`tools/fix_stale_refs.py`). References in a form the re-pointer cannot read — the § symbol, and abbreviated "Fig 59" — are left alone and raised, because at least some of them are stale on an older baseline and permuting them would replace one wrong number with another.**

**Revisit if** the § audit lands and finds the § references were in fact uniformly pre-move after all — in which case the caution here cost one pass of hand-checking and the permutation could have been trusted. That is the cheap side of the trade; the expensive side is a corpus of confidently wrong numbers that no gate can see.

### D-068 — a reference form the re-pointer cannot read is a gate failure, not a silent skip

*2026-08-23*

**no. The regex is fixed (`(?!\d)(?!\.\d)`), captions are excluded by construction through `_caption_ranges()` rather than by the accident of chapter-prefixed numbering, and the class of references the broken pass could not have touched is repaired through an explicit `--missed-only` switch rather than by re-running the pass. But the durable part is that the reference lints must stop reporting success on a corpus they cannot fully read.**

**Revisit if** `--missed-only` is ever reached for again. It exists to finish one specific broken pass and is a no-op on anything else; a second use would mean the same bug had been reintroduced, and the answer then is the gate, not another repair switch.

### D-069 — a wrong renumber plan is corrected in a second file, and a reference is re-pointed only where evidence says which number it meant

*2026-08-23*

**the plan is not edited. `renumber_plan.csv` records what was applied; the fix is a second file, `renumber_plan_correction.csv`, carrying its own reasons. And a reference is re-pointed only where the corpus itself says which number it meant — the script named beside a figure, the figure cited beside a section — with the unevidenced remainder moved on the strength of a measured agreement rate and said to be an inference.**

**Revisit if** a § reference outside the evidenced 21 is later found pointing at the wrong section. The inference above would then have a counterexample, and the answer is not a better heuristic but more evidence — the cheapest source being a declaration of which section each figure belongs to at the point the figure is placed, rather than recovered afterwards from heading order.

### D-070 — a missing rainfall month is read as missing, the record is not truncated, and the long-record rainfall figures become committed keys

*2026-08-23*

**it is read as missing. The record is NOT truncated: the month is excluded, not the eleven years before it. And the long-record rainfall figures the discussion turns on become committed keys in Script 00, because they were prose.**

**Revisit if** another "---" appears as the record extends. One missing month in 95 years is why the complete-years rule costs almost nothing; a run of them in the recent record would make exclusion expensive and the question would become interpolation, which is a different decision with a different burden of proof.

### D-071 — a tool never names a document version

*2026-08-23*

**no. The version is resolved, never typed. `refresh_mirrors.resolve()` already knows which file is current, and every tool that needs a versioned document now asks it through `repoint_refs._versioned()`.**

**Revisit if** a tool genuinely needs a specific historical version — a comparison against what a document said at v1.9.45, say. That is a different operation from "the current document" and should look nothing like it in the code, so that the two can never be confused.

### D-072 — an embedded figure is checked against the output it declares, and re-embedded by content rather than by position

*2026-08-23*

**each embedded entry is identified through git history — the revision of the declared source whose bytes ARE embedded — never by document order. Where no revision in a file's history is embedded, the figure is NOT replaced and the declaration is treated as suspect.**

**Revisit if** a figure is ever inserted into a document from somewhere other than a committed pipeline output. The whole method rests on the source being tracked, so an image pasted in from a desktop has no history to match against and will read as "declaration probably wrong" forever. If that becomes common the answer is a declared provenance at insertion time, not a cleverer matcher.

### D-073 — a mirror is verified by regenerating it, not by its timestamp — and two reported tool defects were mine, not the tools'

*2026-08-23*

**neither was true, and nothing needed fixing. `cite_check` recognises 19 Script 00 keys including both numbers named. Pandoc 3.1.3 reproduces all 23 committed mirrors byte for byte. What ships instead is `refresh_mirrors --verify`, which regenerates every mirror and compares bytes — the check whose absence let the second claim stand for four hours.**

**Revisit if** `--verify` ever reports DRIFT. It has exactly two causes and the output names both — the source changed since the mirror was written, or this pandoc differs from the one that wrote it — and regenerating separates them: if the content then changes the mirror was stale, and if it does not the two pandocs agree after all.

### D-074 — the driver synthesis follows the mechanisms it weighs; and a figure declaration keyed on position does not survive a reorder

*2026-08-23*

**the section. The synthesis and its comparative-footing subsection move whole, becoming §4.11 and §4.11.1 after the coastal section, and Scenario Analysis becomes §4.12. Every forward reference becomes a backward one and the reader meets each driver before the comparison of drivers.**

**Revisit if** another block moves inside a sub-document. The sub-figure ids shift again, and until `figure_table_sources.csv` is keyed on the source filename the re-keying has to be repeated — with `ref_audit` as the thing that notices if it is forgotten.

### D-075 — inputs live in the constants files and are checked there; fitted results live in report-numbers files and stay out of Methods

*2026-08-23*

**the line is between inputs and results, and it is the same line the report draws between Methods and Results. Inputs live in `config.py` / `pipeline_params.py`, which `cite_check` now reads as value sources. Fitted results live in report-numbers files and are quoted in Results. δ₀ does NOT go into a constants file: it is a fit, and a fitted value written into a constants file is a hard-coded result that can drift from the fit that produced it — the thing `pipeline_lint --check literals` exists to catch.**

**Revisit if** a constants file starts carrying anything that is not an input. The whole arrangement rests on that separation, and the day a fitted value is parked in `config.py` for convenience, `cite_check` will faithfully confirm the prose agrees with a number that no longer agrees with its own fit.

### D-076 — the coastal drift covariate is re-parameterised, not re-fitted: `s_coast` free is canonical, fixed at 1 is the sensitivity

*2026-08-28*

**adopt the re-parameterisation with `s_coast` FREE. Report `s_coast` fixed at 1 as a sensitivity, not as the headline.** Martin, on the recommendation below.

**Revisit if** the BACI ever moves to a pooled per-well design like 10k's. There `easting_x_time` is a genuine spatial interaction rather than a rescaled time trend, the equivalence in this entry does **not** hold, and substituting δ(d_w) is a real design change with a real answer.

### D-077 — a document renders a committed value by rounding half away from zero, never by truncating

*2026-08-28*

**round half away from zero at the precision the document itself uses.** Truncation is a defect, not a house style.

**Revisit if** a document needs a *deliberate* coarser rendering — a public summary rounding to the nearest hundred, say. That is a different act from truncating a millimetre and should say so on the page ("roughly", "about"), as the public summaries already do.

### D-078 — the CWB² × clearfell curvature result is withdrawn

*2026-08-28*

**the prose. The significance claim is withdrawn** from report9 §4.6.2, report10 §4.12 and §5, and the Methods Supplement. Martin, on the recommendation.

**Revisit if** a second felling event, or a longer post-felling record, gives the interaction the power it currently lacks. The estimate's sign is the thing to test again, not the claim.

### D-079 — report §4.2.3 stands on the live identifiability outputs; the constrained-fit sweep is not reconstructed

*2026-08-28*

**Rewrite the paragraphs.** The drainage-share sweep across the β₃ range (24 / 31 / 34 / 56 %) and the closure-residual percentages are dropped. Nothing is reconstructed, and no constrained fit is reinstated.

**Revisit if** a future Script 30 emits a drainage-share sweep as a live output, at which point the fuller paragraph can be restored from it — but on the identifiability framing, not the triangulation one.

### D-080 — the prose record is tiered and queried, not read

*2026-08-28*

**Tier the record by whether it must be read or merely reachable, and make the reachable part queryable at the moment of use.** Tier 0 (read every session, capped at **250 lines of prose** — the one-line-per-decision index is excluded, since it grows with the log and that is the right price; `session_handover.py` measures and reports the figure every time it runs, because a cap nobody measures is a wish): `working/HANDOVER_BOOTSTRAP.md`, the generated `HANDOFF_<date>.md`, and `working/DECISION_INDEX.md`. Tier 1 (never read whole; query): `DECISION_LOG.md` and `NRG_WORK_REGISTER.md`, through `tools/context_for.py`. Tier 2 (reference on demand): everything else. **Nothing joins Tier 0 without something leaving it.**

**Revisit if** Tier 0 creeps past ~250 lines, or `context_for.py` starts returning so many matches per query that the ranking stops discriminating — at which point the fix is a better index, not a longer read.

### D-081 — the historic OS scan stays out of the repository, and its attribution travels with the derived vector

*2026-08-28*

**Yes, it stays out** — but as a choice, not a prohibition. And the attribution it carries is owed by `coast1900.kml` and by everything derived from it, whether or not the scan is ever published.

**Revisit if** the papers move to an open-access venue under a compatible licence, at which point share-alike stops being an obstacle and committing the scan would improve reproducibility.

### D-082 — the broadleaf restock year is 1995, and site_boundary.kml is a stream-network mask

*2026-08-29*

**The restock year is 1995**, used consistently everywhere. **`site_boundary.kml` is the GRASS-derived stream network of the study area** — Martin's own, and used in the pipeline as a mask. (It was also recorded here as the source from which `streams.kml` was made — **corrected 2026-09-27**, below.) The catchment is the unit of study, this being a hydrological study, so a catchment-derived mask is the right object and the filename is a description of its role rather than an error.

**Revisit if** a primary forestry record gives a restocking date other than 1995. (The f_2005 concern is discharged — 0.4 is aerial-photography-anchored at the 2005/2006 baseline, W66/2026-09-04, so the restock year no longer bears on it.)

### D-083 — intervention dates are the author's recollection, and are recorded as such

*2026-08-29*

**Martin's recollection**, stated by him on 2026-08-29, with one exception: `config.py:508` records CEH36 as the *"documented April 2015 dune-scrape site"*, so that one has a source. **This is recorded as a stated limitation, not left implicit**, and belongs in the methods text.

**Revisit if** a felling or scraping record is located that gives a different date — in which case centralise **first**, then change the value once.

### D-084 — intervention dates are centralised in config.py; the clearfell date and the post-felling era boundary are different things

*2026-08-29*

The four intervention dates live in **`config.py` as ISO strings**, and every other module builds from them. `CLEARFELL_DATE` is added as the unambiguous alias; `INTERVENTION_DATE` is kept as the legacy name because twelve modules import it.

**Revisit if** a felling or scraping record gives a different date. Change it in `config.py` and nowhere else — which is the point of this entry, and matters because D-083 records that these dates are recollection and may yet move.

### D-085 — the modern retreat rates are withheld, and the measurement gates its own headline

*2026-08-29*

Three parts. 1. **No modern retreat magnitude is quoted in any document** — not 3.81, not 3.34, not 3.50 — pending resolution of the offset. **The qualitative acceleration survives** and may be stated: the 1899→2006 figure of 0.60 m yr⁻¹ rests on a baseline no modern digitising touches, and is lower than every modern estimate on the table. 2. **The measurement becomes `src/40_shoreline_retreat.py`, and the script withholds its own headline** rather than emitting a rate with a not-citable note beside it. `rate_m_yr` is written as NA with a populated `withheld_reason` while the floor test, the fixed-feature control test or the generalisation test fails. The spec is held in the private working notes. 3. **The estimator is signed shore-normal displacement.** Nearest distance is retained as a labelled comparator column only.

**Revisit if** the fixed-feature control comes back within tolerance *and* the floor test passes, at which point the rate is emitted and the 8.3 re-cut can proceed on a measured basis; or Martin re-digitises the 2006 and 2020 lines against a stated indicator, which would test the indicator-drift reading directly; or a primary NRW/Pye & Blott profile dataset becomes available, which would allow the profile-against-profile comparison the median cannot substitute for.

### D-086 — COAST_RETREAT_EFFECTIVE_M is withdrawn; the hydraulic-versus-physical retreat difference is not resolved by this record

*2026-08-29*

**withdrawn.** The successor disagrees with it: the fitted coastal scale factor over 2005–2025 is **0.51, 95% CI −0.10 to 1.12** (`37_scale_factors_by_window.csv`), which spans both zero and unity, where 105 m against a physical 50 m would require ≈2.1. Its own comment described an n=24 single-parameter SLR-fixed fit that the current script does not perform (the live 2005–2025 row is n=20 and fits `s_coast`, `s_cf` and a constant). `report9 §4.10.6` is rewritten to say what **§4.12.1 already said** — that the scale factors are indistinguishable from zero and unity, "a bounded null rather than a refutation".

**Revisit if** Script 37's scale-factor regression later resolves the coastal factor away from unity on a longer record or a better-identified design, at which point an effective retreat becomes a *fitted result* and belongs in a report-numbers CSV under D-075 — never back in `config.py`.

### D-087 — the coastline series is re-digitised, `coast2020` and `DCoast_2015` leave the record, and the modern acceleration does not survive

*2026-08-29*

**(1) the re-digitised four-epoch series is the measurement basis**, renamed to the imagery-date convention; **(2) `coast2006`, `coast2012` and `coast2020` are withdrawn** to `data/geo/_superseded/`, kept for corroboration and audit, not as inputs; **(3) `DCoast_2015.kml` is DELETED**, Martin: *"its not verifiable. I cant tell you what it represents"*; **(4) the gate's no-progradation condition is dropped.**

**Revisit if** the fixed-feature control is digitised, which would separate registration from interpretation and let both tolerances be set from observation; or a further epoch changes the modern rate materially.

### D-088 — the manifest is gated against the live orchestrator, and registering a step must bump its version

*2026-08-29*

Three parts. **(1)** `run_analysis.__version__` → **2.6.0**, and registering or removing a step must bump it — the bump is part of the guard, not bookkeeping. **(2)** `build_manifest()` warns at the point of write, on a downgrade and on a step-count change without a version bump. **(3)** `tools/manifest_lint.py`, **gated** in `check_all`, compares the committed manifest against what the live orchestrator produces: version, counts, phase total and the step list by name.

**Revisit if** the manifest gains fields that legitimately differ between a full run and `--manifest-only`, which would make an exact comparison wrong.

### D-089 — the control is a blind repeat tracing, the tolerances are set from it, and the retreat rate becomes citable

*2026-08-29*

**a BLIND repeat tracing.** Martin re-traced the 1/1/2006 imagery with the existing line not loaded (`coast2006B_blind.kml`, 53 vertices). Independence verified before use: **zero shared vertices to 1e-9 degrees** against either earlier tracing. Two tracings of one image cannot differ by real shoreline change, so their separation is the digitising-plus-registration error of this process, measured.

**Revisit if** a further blind tracing changes the p95 materially, which would mean one realisation was unrepresentative; or the fixed-feature control is digitised after all, which would separate registration from interpretation and could justify a tighter tolerance.

### D-090 — the δ₀ period mismatch is diagnosed and measured; the fault is entirely in the denominator

*2026-08-29*

**(1)** Script 40 emits `40_06_coastal_sensitivity.csv` carrying δ₀ on both bases, the matched retreat rate, the **window-overlap fraction**, the sensitivity and h₀ — so the period match is **checked on every run** rather than asserted once in a comment, and warns below 90 % overlap. **(2)** No published figure is changed by this entry. Re-pointing Scripts 20 and 09f at the measured rate would triple the coastal drawdown field and is **owed to Martin as a separate ruling**.

**Revisit if** a further coast epoch changes the matched rate materially; or the δ₀ fit window moves, at which point the emitted overlap fraction will say so.

### D-091 — the coastal edge drawdown is re-pointed at the measured retreat rate; h₀ goes 22.65 → 81.00 mm

*2026-08-29*

Scripts 20 and 09f now divide by the **measured** retreat rate, read live, not by `config.COAST_RETREAT_RATE`. **h₀ = 22.65 → 81.00 mm** for the 6 m Storm-Brendan exemplar, and the sensitivity 3.775 → **13.500 mm per metre of retreat**.

**Revisit if** Script 40's gate closes again (the fallback then fires and warns, and the figure reverts to a documented default rather than silently to 8.3); or a further coast epoch moves the matched rate materially.

### D-092 — the D-091 outputs are regenerated by a full pipeline run in a matched environment; and the recorded reference environment is found to be unrunnable

*2026-08-29*

The pipeline was run **twice from `b01b0d0`** in a cloud container rebuilt to match `venv/` exactly (python 3.12.3 and all nineteen packages of `requirements.txt`) — once unmodified, once with the five D-091 sources — and **run 2 was differenced against run 1, not against HEAD**. Only the files that moved between the two runs were carried back.

**Revisit if** Martin rules on the canonical environment (then BOOTSTRAP §1, the `requirements.txt` header and `tools/environment.json` are corrected together, and `env_audit` is re-recorded on the machine that wins); or the container ceases to reproduce run 1 on a later commit, which would mean the match has drifted.

### D-093 — `venv/` is the canonical environment; BOOTSTRAP §1, the requirements.txt header and environment.json are corrected to say so

*2026-08-29*

Martin: *"edit BOOTSTRAP §1, the `requirements.txt` header or `tools/environment.json`."* **`venv/` is the environment.** All three corrected in the same pass.

**Revisit if** the venv is rebuilt at different pins, or a second machine becomes a working copy — in which case `--record` refuses on purpose, and the refusal is the correct behaviour.

### D-094 — the 8.3 m yr⁻¹ narrative is replaced across nine passages; the retreat rate becomes E_c

*2026-08-29*

The nine passages carrying 8.3 m yr⁻¹ are rewritten to the matched-period construction, the retreat rate is given the symbol **E_c**, and no passage carries a retrospective. Martin, on how to rewrite: *"Old arguments that are now wrong should not be presented."* So no passage carries a retrospective. The documents state the matched-period construction; the history stays here.

**Revisit if** a further coast epoch moves E_c materially, or the coast-edge anomaly is refitted over a different window, in which case the 99 per cent overlap Script 40 checks on every run is what should fail first.

### D-095 — three gates for the three things that were checked by comment: defaults, environment capability, and deferral

*2026-08-29*

Three tools. **`tools/defaults_lint.py` + `tools/defaults_basis.csv`** (GATED), **`env_audit --gate`** wired into `check_all` (GATED, narrowly), and **`tools/deferred_report.py`** (REPORTED, and in the handover).

**Revisit if** `LIBRARIES` falls behind what the scripts import (it is hand-maintained and `adjustText` was missing until 2026-08-29 — `import_audit` may be able to derive it); or the deferral markers fall behind the prose.

### D-096 — the forecast-engine feed is emitted by the pipeline, not by a module in the living lane, and its hash is stable across a JSON round-trip

*2026-08-29*

Wired in, with two corrections, and recorded — because **`last_changed` in that file is a provenance claim**: it is offered as the answer to *"has the forecast basis moved?"*, and a date that answers a question is a decision about what the record asserts, not an implementation detail.

**Revisit if** the app needs the well block on a different cadence from the engine constants (then split the feed); or 11b's bundle gains a key that belongs in the engine subset and `ENGINE_KEYS` is not updated with it.

### D-097 — Script 41 — the canopy measure enters the pipeline, registered from the dipwell placemarks and gated on its own registration

*2026-08-29*

**Script 41**, Phase 16 beside Script 40 — both are measurements from imagery. Tier A, default. `run_analysis` v2.7.0; `_DOCUMENTED_COUNTS` moves deliberately, registered **51 → 52**, analytical top-level 41 → 42, default 48 → 49, phases unchanged at 17. The prototype's recommendation is superseded, and recorded here as superseded rather than quietly dropped.

**Revisit if** a second viewpoint is captured (it drops in as another manifest row, no code change); or the imagery moves out of the repository, when `AERIAL_DIR` is the single place that changes.

### D-098 — the 2019/20 storm pair is a DISPLACEMENT in its own registry, and is not named for a storm

*2026-08-30*

All three go the other way. 1. **A separate registry.** `STORM_PAIRS` in `40_shoreline_retreat.py` v1.4.0, feeding neither `EPOCHS` nor `INTERVALS`, with its own output `40_07_storm_pair.csv`. 2. **No rate, ever.** The row carries the displacement and the interval **in days**. `_measure`'s `rate_m_yr`, `min_rate_m_yr` and `years` are dropped by an explicit key list, and `STORM_FORBIDDEN_KEYS` is asserted absent at runtime before the frame is written. 3. **Renamed** to `coast2019-09-11.kml` and `coast2020-03-31.kml`, for their imagery dates.

**Revisit if** (a) a third frame lands inside the winter — imagery between Brendan and Ciara/Dennis would make apportionment possible and the pair could then be named for a storm on evidence; (b) these two frames are traced a second time, blind, which would replace the borrowed 2006 control with an error estimate of their own — **as it stands they are each traced once, by one operator, and the 5.53 m control is imported from a different pair of lines and a different imagery date**; (c) a second storm pair is added, at which point `STORM_PAIRS` carries more than one row and the report-number parameter names, which are currently tagged `storm_pair_2019_20`, need a scheme rather than a tag; (d) anything ever globs `data/geo/coast*.kml` — checked across the repository on 2026-08-30 and nothing does, which is what made the `coast` prefix safe.

### D-099 — the northern break in slope — an emission from Script 12, detected percentile-relative, and NOT an explanation of the partition

*2026-08-30*

1. **Script 12, not a new step.** It already reads the DEM and owns the site topographic overview, so this is an emission from an existing step. No `_DOCUMENTED_COUNTS` move and no manifest-guard trip. It does make Script 12 a **numeric emitter for the first time**, hence a new `12_report_numbers.csv`. 2. **Percentile-relative detection.** Per easting column of the 2 m DEM inside `BREAK_WINDOW_*`, smooth the north-south profile over `BREAK_SMOOTH_SAMPLES` (21 samples = 42 m, edge-padded); take the column's `BREAK_PLAIN_PERCENTILE` (10th percentile) as its plain reference; walking **north to south**, the break is the first sample within `BREAK_RELATIVE_M` (3.0 m) of that reference. Columns with no low ground (`BREAK_MAX_PLAIN_ELEV_M`) or no massif (`BREAK_MIN_RELIEF_M`) are skipped, as are breaks inside `BREAK_MIN_INDEX` of the window edge. Break northings are median filtered across `BREAK_MEDIAN_COLUMNS` (61) columns. 3. **Gated, D-085/D-089 shape** — withheld with a named reason on coverage or on incoherence. 4. **It claims a candidate, and nothing about the partition.**

**Revisit if** (a) a rule is proposed that finds the boundary without a per-column percentile — it must beat sd 1.683 m, not merely look tidier; (b) the window is widened beyond the northern boundary, which changes what the rule is finding and invalidates the coverage floor's reasoning; (c) a DEM at another resolution is adopted, since `BREAK_SMOOTH_SAMPLES` and `BREAK_MEDIAN_COLUMNS` are counts of samples and would change meaning; (d) independent evidence of the aquifer's landward limit arrives, at which point "candidate" can be tested rather than repeated; (e) anyone proposes to emit a cluster-relative column — see the tested-and-rejected finding above.

### D-100 — four winters, named for function rather than season

*2026-08-30*

**four constants in `config.py`, each named for what the window is FOR, and none of them called `WINTER_MONTHS`.**

**Revisit if** (a) **UKCP18 republishes its multipliers against a different window** — then `WINTER_WET_CLIMATE_MONTHS` moves *with* them and the three consumers are re-run, never one without the other; (b) the recession metric is redefined, which is the only ground for touching `WINTER_RECESSION_MONTHS`; (c) **anyone proposes merging two of these four** — that is a methodological change requiring its own entry and evidence that the two questions are the same question, not a tidy-up; (d) Script 29's winter-maximum window is examined on its own merits, at which point it may need Oct-Mar rather than DJF, or a fifth constant, or to be left exactly as it is.

### D-101 — the site-observations ledger is run-scoped, and the run token comes from the environment, never from the file

*2026-08-31*

Every row carries a `run_id` naming the pass that wrote it. 1. **`run_analysis.py` v2.8.0 sets `NRG_RUN_ID`** once, at the top of `main()`, before anything is launched. Steps run as subprocesses, so every child inherits it, and the sub-runners' children inherit in turn. 2. **Both writers in `utils/site_observations.py` v1.4.0 read that token from the ENVIRONMENT and never from the file.** No token in the environment means the row is stamped `standalone:<ISO timestamp>`. 3. **`update_site_observation()` warns and does not refuse** when it is called outside a run. 4. **`tools/pipeline_lint.py --check runid`** gates it, wired into `check_all.sh`.

**Revisit if** (a) `run_analysis.py` ever runs steps by import rather than subprocess, which would still work but for a different reason and should be re-checked rather than assumed; (b) a second Script-01-skipping mode is added beyond `--from N`, which would widen the legitimate-mixture case; (c) the ledger stops being run-scoped — if Script 01 ever stopped resetting it, the whole question dissolves; (d) anyone proposes making the guard refuse instead of warn, which is a change to how the project is worked and not a tightening.

### D-102 — opt-in diagnostics are part of a pre-commit run, and `output_lag` gates rather than advises

*2026-08-31*

The pre-commit run is **`python3 run_analysis.py --full --with-supplementary`**, stated in `CLAUDE.md`, `BOOTSTRAP.md` and `nrg_git.sh`. `tools/output_lag.py` runs in `check_all.sh` as **`--quiet --gate || rc=1`**, no longer `|| true`.

**Revisit if** (a) the opt-in tier grows enough that `--full --with-supplementary` no longer fits the time a person will actually wait, in which case the answer is to make the gate name what is stale rather than to drop it; (b) `output_lag` starts producing false positives often enough that people reach for `git checkout` on outputs to silence it — that is the failure mode the original advisory note predicted, and it would be evidence against this entry rather than a reason to work around it; (c) a mechanism arrives that can compare outputs by content rather than mtime, which would let the gate distinguish a docstring edit from a coefficient change and make the false-positive objection moot.

### D-103 — the BACI step is reported with the trend it has to survive and the floor it has to clear, from the same script

*2026-08-31*

They are measured, and they are emitted **from 09a itself**, in `09_scrape_09_monthly_step_trend.csv` and `09_scrape_10_detectability.csv`. Three fits per pair on the paired monthly difference, HAC (Newey–West) throughout: step only (`d ~ 1 + post`), step with trend (`d ~ 1 + years_since_event + post`), and the trend fitted on the **pre-intervention window alone**. Alongside each, the smallest step the record could have distinguished from zero at α = 0.05, power = 0.80, reported against 0, 2, 5, 10 and 20 further years. Three pairs in a registry (`BACI_DETECT_PAIRS`), so a fourth needs no code.

**Revisit if** (a) **CEH21's post-window passes the point where its floor drops below its observed step** — on the emitted schedule the floor is 115.9 mm now and 69.5 mm after twenty more years, against an observed +23.9 mm, so on the present estimate that point is not reached at any horizon in the table; a larger true step, or a fall in residual scale, would change that and the schedule is emitted so it can be checked rather than assumed; (b) the era boundaries in `scraping_common.WELL_ERAS` change, which would break the run-time contrast assertion by design and must be met by re-deriving the windows, never by loosening `ERA_CONTRAST_TOL_M`; (c) a fourth pair is added, which is a registry row and needs no code — but its window must be checked against `_era_contrast_for`'s comparability test rather than assumed comparable; (d) `BACI_DETECT_MIN_ERA_MONTHS` fires on a real pair, at which point the withheld row and its reason are the output, not an omission.

### D-104 — identity columns come from the union of every window, and a NaN coordinate refuses rather than zeroes

*2026-08-31*

Three changes, and the third is the one that matters most. 1. **Script 36 v1.4.0** builds the identity block (`key, col, Cluster, E, N`) from the **union of every period**, primary first, first non-null per key — not from `ACT_PRIMARY_PERIOD` alone. 2. **Script 37 v3.4.0** fixes the E/N repair block's id-column candidates and makes every patch it performs **loud**. 3. **Script 37 `_build_spatial` REFUSES a non-finite coordinate**, naming the wells, instead of letting it become zero.

**Revisit if** (a) **a window is added to or removed from `ACT_PERIODS`** — the union basis absorbs it automatically, but the empty-diff over Script 36's non-NaN cells must be re-checked, because a new window can introduce wells no existing window has; (b) a well appears in **no** period frame yet is wanted in the CSV, which the union cannot supply and which would need a lookup against `01_locations.csv` keyed on `Name`/`Match_ID`; (c) the `nan_to_num` guards on `coast_unit` and `broadleaf` are revisited — measured 2026-08-31 across all 59 wells at real coordinates, both fields return **zero NaNs**, so the guards currently mask nothing and were kept rather than removed blind; (d) anyone proposes to soften the `_build_spatial` refusal back into a fallback.

### D-105 — `c` is a window-averaged far-field rate; the "record-length composition effect" is a window effect and the name is retired

*2026-08-31*

`c` is a **window-averaged far-field rate**, correctly estimated on every subset, and there is **no composition effect**. The name is retired. `c` is quoted **with the window it was fitted over, or not quoted as a rate at all**. δ₀ and L are untouched and 25_01 is unchanged.

**Revisit if** (a) **a covariate absorbs the oscillation** — a winter-recharge term built on `config.WINTER_RECHARGE_MONTHS` is the obvious candidate given r = 0.511, and if `c` stops moving with the window under it then `c` becomes quotable as a rate and this entry's central claim needs restating; (b) **a well enters the panel whose record does not run to the present**, which breaks the identity *record start = window start* on which the whole finding rests and makes 25_11 mean something different; (c) the net-decline question above is answered, in either direction; (d) the record lengthens enough that a five-year window stops being a large fraction of a cycle.

### D-106 — the panel's memory of climate is about five months; the cumulative water balance is the worst covariate tested, and it is not swapped out on this evidence alone

*2026-08-31*

Two decisions, taken together. 1. **The finding is recorded: the CWB is the wrong memory length.** Scored against the within-well-demeaned panel with month fixed effects and **no trend or decay term**, the CWB reaches out-of-sample R² **0.541** — the worst of every non-degenerate covariate tried. An exponential accumulator of the same series reaches **0.706** at a half-life of **five months**, with a broad plateau from three to six. An undecayed cumulative sum is the t½ → ∞ limit of that curve and the curve is falling long before it. 2. **Nothing is swapped.** Script 25 keeps `load_cwb()`, and `25_01` is unchanged. Adopting a different covariate moves δ₀ from −31.73 to about −28.7 mm yr⁻¹ and **L from 994 m to about 1 230 m**, and those are the published far-field parameters. That is a methodological change to a defended result and is Martin's to make, on a case that includes the unresolved discrepancy in the rationale below — not a consequence of a covariate sweep.

**Revisit if** (a) **the ln2/β₃ ≈ 10 months against ≈ 5 months discrepancy is explained** — the cheap test is a per-well memory fit against each well's own β₃, which needs no pipeline change; if the two reconcile, the β₃-recursion becomes a physically justified covariate and adopting it in Script 25 becomes a live question; (b) **β₃ itself is re-estimated** on a different basis, since the recursion inherits it; (c) anyone proposes adopting a *tuned* accumulator — the five-month half-life is fitted on this record and would be a new free parameter in a model that currently has three.

### D-107 — δ₀ and L are quoted with a specification-inclusive interval; the CWB stays and the reach loses its third significant figure

*2026-08-31*

**Neither. Keep `load_cwb()` unchanged, and widen the stated interval on δ₀ and L to span the choice of climate covariate.** On the **forest-free** fit — the one the corpus actually quotes — that is:

**Revisit if** (a) a covariate is adopted for an independent reason — D-106's Revisit-if (a) resolving in favour of the β₃-recursion would do it — in which case the headline moves and this interval is recomputed, not merely widened; (b) a new panel specification is added whose fit falls **outside** 895–1046 m, which would mean the interval was set on too narrow a family; (c) a reviewer requires the best-fitting covariate as the headline, in which case D-106's measurements are the answer and this entry records why it was not the default.

### D-108 — the Methods Supplement appendices are renumbered S.24 and the gap at S.17 is left standing

*2026-08-31*

**Renumber the appendices to S.24 and leave S.17 unused.** Three substitutions in one batch (v1_9_67 → v1_9_68): the heading, its TOC entry, and the chapter-map sentence, which now also names S.22 and S.23 — it had not been updated when either was added — and states in one clause why there is no S.17. The bookmark name `s.17-appendices` is **not** changed: it is the TOC hyperlink target, invisible to a reader, and renaming it would break the link for no gain.

**Revisit if** a further chapter is added after S.23 — the appendices must then move again, and the same one-batch edit applies; or the supplement is ever renumbered wholesale for another reason, in which case closing the S.17 gap rides along at no extra cost and should.

### D-109 — t½ = ln(2)/β₃ is the drainage term's recession constant at the project datum, not an aquifer memory

*2026-09-01*

It is the recession constant of the fitted drainage term at the project datum. Documents state it as such and do not compare it with a climate memory. Model A and `DRAINAGE_DATUM = 3.7 m` are unchanged, and D-007 is not amended.

**Revisit if** the no-intercept constraint is reopened, or a datum-free estimate of β₃ is adopted as the headline.

### D-110 — Paper 1 Table 7 names the datum range and quotes the ratio drift; only the ranking is datum-independent

*2026-09-01*

The caption names the admissible range explicitly (3.2–4.2 m, ±0.5 m about the project datum), quotes the per-cluster ratio drift over it, and confines the datum-independent claim to the cluster **ranking**.

**Revisit if** the admissible datum range is redefined, or Table 7's basis moves off the comparison-window store.

### D-111 — The BACI coastal-drift covariate is adopted as a distance-decay term with `s_coast` free; fixed-at-1 is reported as the sensitivity

*2026-09-02*

Adopt the re-parameterisation with `s_coast` **free** as the design. Report `s_coast` fixed at 1 as a stated sensitivity, **not** as the headline. Approved by Martin 2026-09-02.

**Revisit if** the free `s_coast` ceases to be indistinguishable from 1 at the Forest controls, or 10k's four-zone design is re-examined — its per-well easting term is a genuine spatial interaction, not a rescaled time trend, so this entry's equivalence does **not** carry over to it.

### D-112 — One season-year convention: van Willegen hydrology year B, and a season named by year takes the both-years form

*2026-09-02*

**Van Willegen hydrology year B is the convention**, and it is already what the pipeline computes. Wherever the corpus names a season by year in prose or in a tag, the **both-years form** is used — `winter2019_20`, "winter 2019/20" — which reads correctly under either convention and so does not depend on the reader holding the right one. Ruled by Martin 2026-09-02.

**Revisit if** a source the project must quote verbatim numbers its seasons from the start of the season-year, in which case the quotation keeps its own form and is marked as quoted.

### D-113 — The 2006 double-tracing IS the `SHORE_CONTROL_TOLERANCE_M` control

*2026-09-02*

**Yes — it is the control.** Ruled by Martin 2026-09-02.

**Revisit if** a fixed-feature control is digitised, which would separate registration from interpretation and let the two be compared — D-087's own Revisit-if, carried forward unchanged.

### D-114 — The 100-month admission threshold: equal-length, current records, so the partition has a fair chance of being valid

*2026-09-02*

The rationale is recorded as Martin's: **admission at 100 months gives every reference well a record of the same length, ending at the same date, so the clustering has a reasonable chance of being valid.** Ruled 2026-09-02.

**Revisit if** the reference network is re-admitted on a different basis, or a partition is fitted on records of deliberately unequal length.

### D-115 — PE and PW were transposed from installation; the reading series are swapped to their true wells

*2026-09-02*

**External evidence now exists and the transposition is confirmed.** A GPS fix taken on the most recent well round *(date to be filled in - MH)* establishes that the hole read as PW is the one standing at the PE coordinates, and the reverse. Martin ruled 2026-09-02 that **the two reading series are swapped to their true wells**: in `data/Newborough_Cleaned_For_Model.csv` the row labelled `pw` is relabelled `pe` and the row labelled `pe` is relabelled `pw`. **Well metadata is deliberately NOT touched.** The coordinates, ground elevations and upstands in `data/well_metadata.csv` were already correct and are corroborated independently by the mapped position of `pw` in Figure 2C of Callaghan et al. (2021), which sits 113 m from `ceh40` and inside the study slack while `pe` is 890 m away. **The error was in which hole the reader stood at, not in where the wells are.**

**Revisit if** the installation record, a site photograph of the well caps, or a second independent GPS fix contradicts the fix relied on here - in which case the swap is reversed by the same two-line relabelling and this entry is superseded rather than edited.

### D-116 — D-087's blanket prohibition on "accelerating" is retired; the century-scale increase is real and citable

*2026-09-02*

**No. The prohibition is dropped** (Martin's ruling, this date). The century-scale increase — **0.64 m yr⁻¹ for 1899→2006 against 2.32 m yr⁻¹ for 2006→2026** — is a real, measured acceleration that reaches into the modern period, and a rule forbidding the word collides with the finding the same entry preserved. The four passages stand as written; **no document edit is owed.**

**Revisit if** a further epoch moves the modern rates materially, or a within-modern trend becomes resolvable — at which point the constraint above is the thing to test, not the retired word.

### D-117 — 25_04 is no longer independent corroboration, report9 Table 8 becomes ξ-only, and the corpus stops calling the covariate "easting × time"

*2026-09-02*

Martin's rulings, this date. **(1)** 25_04 is reported as an internal consistency check, **not as independent corroboration**. **(2)** report9 Table 8 becomes **ξ-only**; the easting columns are removed, not shown alongside. **(3)** D-111's equivalence keeps its own artefact, `10a_02b_drift_design_equivalence.csv`, **cited by no document** — the Methods Supplement was considered as a home and declined. **(4)** The corpus is swept: every BACI-drift mention of "easting × time" is repointed to the coastal design.

**Revisit if** the published design returns to easting, in which case 25_04 recovers its independence and this entry's (1) and (2) both lapse; or a second, genuinely independent estimate of the coastal differential becomes available — a transient boundary-condition model, or a direct measurement of present-day retreat — in which case 25_04 can be re-founded as corroboration against that instead.

### D-118 — Cluster regions are drawn as nearest-well (Voronoi) partitions, and are a rendering of membership rather than a boundary

*2026-09-02*

**nearest-well (Voronoi) cells of the 66 reference wells, clipped to the KML site boundary, then dissolved by cluster.** Ruled by Martin 2026-09-02 from four options (Voronoi, concave hull, convex hull, no polygons). Stored as `data/geo/cluster_regions.kml`, generated by `tools/build_cluster_kml.py`.

**Revisit if** the k=5 partition changes (a re-clustering, a blacklist change, or a change of k), or the reference network changes — in either case the KML is regenerated, never edited; or the layer is wanted for anything quantitative, at which point the scope clause above must be revisited explicitly rather than worked around; or a genuine surveyed boundary for these units becomes available, which would supersede the construction entirely.

### D-119 — The climate covariate's specification range is a pipeline output, the sweep set is fixed in advance, and nothing is adopted

*2026-09-02*

**(1)** the sweep is an additional output of **Script 25**, `25_15_covariate_specification_range.csv`, not a new numbered pipeline step — the fit machinery and the panel are already there, and a new step would move the registered total and trip the manifest guard for a diagnostic. **(2)** The covariate family is **fixed in `config.COVARIATE_SWEEP_HALF_LIVES_MO`** (2, 4, 8, 12, 24 months) plus the SSM's own forward recursion, alongside the published cumulative water balance. **(3)** The result is **reported only**. The cumulative water balance remains the published covariate, and the four endpoints are registered in `25_report_numbers.csv` so the band has a named parameter to trace to.

**Revisit if** the panel's memory optimum is shown to agree with ln2/β₃ (the open question in W103's note §5), at which point the β₃ recursion becomes a covariate with a physical justification rather than a fitted memory and the question of *adopting* it is worth putting; or a document begins quoting the range to the metre, which the band exists to prevent; or the sweep set is changed, which is a change to what "specification range" means and needs its own entry rather than a config edit.

### D-120 — Nine src modules ran on import and rewrote outputs/; the fix is the house main() pattern, not an exemption

*2026-09-03*

**change them.** Each body is wrapped in `main()` with the house guard, matching the other 61 scripts. `tools/apply_main_guards.py` 1.0.0 performs the transform. Found and applied by the daily integrity-check session, 2026-09-03: `10a`, `10d`, `10e`, `10h`, `11c`, `13`, `14b`, `28`, `29`.

**Revisit if** a future script needs work at module level for a legitimate reason — an importable module in `src/` proper rather than a flat pipeline step. That would make **T-18's check wrong rather than the script wrong**, and the check must then be narrowed deliberately rather than the script exempted quietly; or `import_audit` gains an allowlist, which would reopen the question this entry answers.

### D-121 — Per-step locators are guarded against the manifest, not just the headline counts

*undated*

**yes — a script-tied lint keys each locator on the script named beside it and checks its numerator, denominator and phase against the committed manifest.** To make the manifest self-sufficient for this, `run_analysis.py` (v2.9.0) now emits a per-step `phase` field alongside `index`/`total`. The lint is `tools/step_number_lint.py`, gated in `check_all.sh` and registered as T-21. The MS's own **27-chapter analytical walk** ("Step N / 27", which annotates the run_analysis phase in parentheses) is a deliberate, separate editorial scheme and is explicitly **out of scope** — the lint skips it. The already-correct, D-023-compliant front matter (which cites `total_registered` and types no analytical headline) is untouched.

**Revisit if** the 27-chapter walk is retired or renumbered (the lint's WALK exclusion would then need revisiting), or a document begins locating scripts in a form the script-tied regex does not recognise (the lint would fall silent on it rather than false-flag — a gap to close deliberately, as with any narrow check).

### D-122 — T-10's remaining dangling documents are recoverable, not lost — recover, rebuild or repoint each

*2026-09-04*

**None of the non-ledger entries is recorded as lost.** A second exhaustive sweep (desktop trash + all twelve ~/Downloads archives, 2026-09-04) and a trace of every citation established that the substance of each survives: all four scripts they describe (28/35/37/37b) are in the repo, and in-repo successor documents exist. Each is resolved by one of docref_lint's own sanctioned means — **found, written, or repointed**: recovered — NRG_methods_code_audit_2026-08-14 (Claude project store), DIAGNOSTIC_REPORT_script_26_cluster_assignment (desktop trash); rebuilt as labelled 2026-09-04 reconstructions — AUDIT_10series_PRE_FELL_START, HANDOVER_c3_detrend_check, SPEC_script35_per_well_amplification_metric, SPEC_script37_scale_factor_regression; repointed — the script-20 residual-field defect note into INTERCEPTION_TREATMENT sec 5; the 2026-08-08 pipe_top_upstand changelog into GEOMETRY_ARCHITECTURE_SPEC sec 8 / HUB_CORRECTION_NOTE_2026-08-08; retired — BETA2_DECOMPOSITION (superseded by the in-repo _UPDATED); exempted — CHANGELOG.md (generic pointer) and claude/ store-path pointers. The three proposed ledgers remain, to be built as generators (Group A), which takes docref_lint known-missing to 0 and closes T-10.

**Revisit if** an original turns up (e.g. in the pCloud/MEGA/Google-Drive trees not swept here) whose content contradicts a reconstruction — reconcile the reconstruction to it; or a reconstruction is found to misstate the method as built — the code is authority, correct the reconstruction to match.

### D-123 — Lane 2 of the work register gets a Status column, and the count it replaces was reading the "Who" column

*2026-09-04*

**give the lane a real Status column** rather than infer one. Status is appended as the last column of every Lane 2 row, and `scratch/dashboard/nrg_status.py` now locates Status and BLOCKED-BY **by header name** rather than by position.

**Revisit if** the 71 unset rows are adjudicated, at which point `unset` should leave the vocabulary and its *absence* become a check rather than a value; or the five pipe-broken rows are repaired, which changes cell indices in Lane 2 and must be done through the header-name lookup rather than by position, or this entry's defect returns in a new form.

### D-124 — The licensed Google-Earth frames are purged from public history and kept in the private store

*2026-09-04*

**Purge every frame blob from all public history, and keep the frames in the PRIVATE store instead.** `git filter-repo --invert-paths --path-glob 'data/geo/aerial*.png' --path-glob 'data/geo/seabed*.png' --path-glob 'data/geo/site*.png'` rewrote `main` (127 commits, `f18c01b` to tip) and was force-pushed to `origin/main` in four size-staged pushes (the full pack is ~181 MB — dominated by historical `report.pdf` versions — and exceeds GitHub's smart-HTTP upload timeout in one shot). The 45 licensed frames on disk (aerial + seabed + the site series) were force-added to the private store at their canonical `data/geo/` paths (private commit `1e77ec5`), so the imagery is version-controlled precisely where it is never published.

**Revisit if** a licensed frame reappears in public history (a future commit re-adds one past the .gitignore with `-f`); or the private store's frame copies need to move off their `data/geo/` paths; or GitHub is asked to expedite the gc of the orphaned objects, in which case the outcome is recorded here.

### D-125 — The report's running header uses a live date field and a short site title; the title-page byline drops its date

*2026-09-04*

(Martin's call) header title → the short site form **"Newborough Warren Groundwater Analysis"**; the date → a **live date field** (`<text:date text:fixed="false">`, format "Month YYYY") rendering the export month, on BOTH headers; "Draft" dropped; the title-page byline date **removed** (byline now just "M. Hollingham").

**Revisit if** the header date should show a fixed publication date rather than the export date (then it becomes a fixed date or literal, deliberately); or a page-1-vs-later-pages header distinction is wanted again; or the title-page byline should carry a date after all.

### D-126 — Report tables are generated from a per-table config that names the source CSV(s) exactly; the engine finds a table by its ODF name and refuses on a header mismatch

*2026-09-04*

(session's engineering call, within Martin's ruling) 1. **Locate by `table:name`, assert by header.** The table is found by its ODF `table:name` attribute (`Table21`), which LibreOffice keeps stable across edits, and the engine REFUSES unless the header row equals the configured header cell for cell. The typed "Table 1.3" is a caption field that renumbers and is not used for identity. 2. **One config entry per table, data not code.** `tools/table_configs.py` carries, per table: the source CSV(s) by alias, the row source and filter, the header assertion, and one spec per displayed column (CSV column or a keyed lookup into a second CSV; format `text|int|fixed|pvalue|map`; decimal places; an optional regex; rowspan). `tools/table_gen.py` is the one engine. Adding a table means adding an entry, not code. 3. **Cells only.** The engine rewrites the text node of each data cell and nothing else, through `odt_edit.edit_spans`, so the tag sequence, styles, spans and the archive shape are guarded exactly as for a prose edit. A cell that is not a single plain `<text:p>` is refused, not guessed at. 4. **The config is the declaration of record for a generated table.** For Table 1.3 that is `03_14_centroid_window_sensitivity.csv` (both record bases, all nine numeric columns) joined to `03_02_cluster_summary_table.csv` for the well counts; `figure_table_sources.csv` had declared `03_03`, which is the full-record half of 03_14 value for value. The two extra sources are added there as further rows (the file already carries several per table). 5. **Precision reproduces the table as published.** The prototype's job was to prove that generation reproduces the hand-typed table exactly, and it does (85 of 85 data cells byte-identical). Table 1.3 shows LCSC and R² at two decimal places; the project's three-decimal rule is applied to those two columns only when Martin says so — a one-character `dp` change.

**Revisit if** a table's cells are not single plain paragraphs (the engine refuses; the fix is either a cell-content vocabulary or a whole-table regeneration that reproduces LibreOffice's automatic styles); or a table needs a derived quantity its CSV does not carry (then the script emits it — the config never computes); or LibreOffice stops preserving `table:name` across edits.

### D-127 — When a generated table's CSV has moved, the document is rewritten to match — the table and the prose that quotes it

*2026-09-04*

The pipeline (Martin's ruling) is the source of truth; if the numbers change, the rewrite matches. Both tables were regenerated to the current CSV via `table_gen --write`, and **every figure the surrounding prose quotes from them was reconciled in the same pass** — five sentences: the winter p(P_winter) and p(h_min) significance statements, the summer R² fit enumeration, the winter R²/p(h_min) predictor sentence, and the Lake Edge h_min coefficient remark. All qualitative claims survive (every significance verdict and the R² ordering Forest > Coastal > Western > Dune > Lake are unchanged).

**Revisit if** a table is ever deliberately frozen to a specific run rather than tracking live (then its config records the pinned run and this does not apply) — none is today.

### D-128 — A generated table is identified by its source CSV together with its caption number, never by the number alone — the number is not stable across the ODT and the ODM

*2026-09-04*

Identify a table by its SOURCE together with its number; the source is the stable cross-document identity, the number a per-document label. This extends D-126 (which located a table WITHIN a file by its ODF `table:name` and named the source in the config) to cross-document identity: (1) every configured table's `figure_table_sources.csv` row carries a non-blank source, and (2) a new gate `tools/table_source_lint.py` (in `tools/check_all.sh`) asserts, for every configured table whose caption carries a "Table N.M" number, that the config's source CSV is one of the sources `figure_table_sources.csv` declares for that (document, number). Methods Supplement tables, captioned by name rather than a "Table N.M" number, are reported not-cross-checked, not failed — their identity is the ms document plus name, outside the number-shift this gate guards.

**Revisit if** a generated table is intended to have no pipeline source (it carries none and its identity is name + document only); or the "Table N.M" caption convention changes (the lint's parser tracks it); or a document adopts a numbering the lint's (document, number) key cannot express.

### D-129 — The symbol register's status vocabulary: `canonical` is bare-only, `registered` is the accepted-subscripted status, and check_register gates both

*2026-09-04*

(Martin, 2026-09-04) `status` records the outcome of the competition for a BARE glyph, and only bare senses compete. So `canonical` is **bare-only** — the sense that keeps the glyph. An accepted subscripted sense that neither owns a bare glyph nor is being renamed takes a new status, **`registered`** (subscripted- only). `displaced` and `retired` apply to either form. The 8 `ok` rows, plus `beta_ssm` and `E_coast_retreat`, become `registered`; the `subscript` typo is fixed to `subscripted`. β and E_c are unchanged as glyphs — β is correct for the SSM regression coefficients (always subscripted β₁/β₂/β₃; the only bare β, `beta_msl`, was retired to a_P on 2026-09-01) and E_c is the coastal-retreat rate (D-094: E was the only free equation glyph, R having collided with net recharge R and R²). Only the status LABEL changed.

**Revisit if** a bare sense ever needs a "registered"-like accepted-but-not- canonical state (none does — bare senses compete, so one is canonical and the rest are displaced or retired); or a glyph legitimately has no bare sense at all and the register wants to mark its primary subscripted sense (today that is just `registered`).

### D-130 — T14 (a standing numbers gate) is closed: pipeline-first generation supersedes drift detection, and the inverted-index gate is measured noise

*2026-09-04*

(Martin, 2026-09-04) No — close T14. Pipeline-first GENERATION is the better answer and already covers the numbers that most needed it: a table with a `table_configs.py` entry has cells correct by construction and gated by `table_gen --check` (D-126 retired their `citation_index` drift matching), and the prose that quotes them is reconciled by D-127. The hand-typed remainder shrinks every time another table is generated. The inverted-index gate was MEASURED — `number_index.py`'s 25% band emits 63,891 rows, ~55,114 with >1% gap, overwhelmingly coincidence (one committed 0.629 "matches" six unrelated document numbers); a gateable version needs cite_check's anchoring and would detect drift in a shrinking set. The advisory tools stay as-is (`number_index.py`; cite_check's NUMBERS section on demand). The forward action is EXPANDING generation, not building a detector.

**Revisit if** generation stalls so the hand-typed number set stops shrinking, AND a drift in it causes a real error that neither `table_gen` nor the advisory tools caught — then an ANCHORED advisory (short of a gate) is reconsidered, using `number_index.py`'s index plus cite_check's `anchored`.

### D-131 — The Papers and the academic Summary adopt the report's 3-dp house policy; their tables are generated, not preserved at as-published precision

*2026-09-05*

(Martin, 2026-09-05) Adopt 3 dp corpus-wide. The Papers and the academic Summary are generated from their committed source CSVs at the report's 3-dp house policy, the same precision the generated report9 and Supplement tables use. This regenerates the printed values in those documents (e.g. β₁ 4.58 → 4.578); the change is deliberate and the new values are correct-by-construction against the committed CSVs. A Paper cell that disagrees with its CSV beyond the rounding change is a drift finding to raise, not to reformat silently.

**Revisit if** a journal's production requirements fix a paper's table precision at a value other than 3 dp, in which case that paper's tables carry a documented per-document precision exception rather than the corpus default.

### D-132 — report10 Table 1 generated from Script 37b: site-mean equivalent depth and share of coastal retreat, with the relief marked "+" and the Unexplained share corrected 260 → 261

*2026-09-05*

(Martin, 2026-09-05) (1) Equivalent depth (site-mean, 20 yr) = `area_mm_ha / site_area_ha` — the driver's head field integrated over the site mask (no Sy) spread across the whole site (site_area_ha = mask cells × cell area, 949.25 ha on the 2026-09-05 run). "Relative to coastal retreat" = each driver's site-mean depth as a magnitude percentage of coastal retreat's. Script 37b emits both columns; the cross-row ratio to coast is script-side (D-126). (2) The relief keeps its published "+" marker: same-direction losses render unsigned (100/261/26/5) and the clearfell relief "+7%", via a new rendering-only `plus_if` option on `table_gen`'s `fixed` fmt keyed on `gain_or_loss == "gain"`. (3) The Unexplained (uniform) share is corrected to **261%** — the ratio is 260.54%, which rounds to 261; the published 260 was a rounding undershoot. This is the only printed value that changes; every depth reproduces the published table.

**Revisit if** the site mask or grid changes enough to move a rendered dp0 cell, or a reviewer wants the relief shown as a consistent signed "−7%" rather than the "+7%" relief convention.

### D-133 — The pipeline records the raw inputs it consumed, and a gate fails when a committed output no longer matches the committed input

*2026-09-05*

`run_analysis.py` (2.10.0) records the SHA-256 + byte length of each `REQUIRED_DATA` raw input into `outputs/pipeline_manifest.json` under `input_provenance`, on a from-step-1 full run; `--manifest-only` and a `--from N>1` resume carry the prior run's hashes forward unchanged, so a registry rewrite neither loses nor falsifies the record. `tools/input_provenance_lint.py` (1.0.0) recomputes the hashes and FAILS when a raw input has changed since the run that produced the outputs; it gates in `check_all` (1.7.0) beside `output_lag`. Content hash, not mtime, because a checkout rewrites mtimes; the three authoritative `REQUIRED_DATA` CSVs, extensible; a dedicated tool, not an `output_lag` axis. Until a full run records the hashes the manifest carries no key and the gate skips cleanly.

**Revisit if** a raw input outside `REQUIRED_DATA` (a Script 09/10/24 documented exception) becomes load-bearing enough to certify, or the recording moves from the manifest to a dedicated provenance artefact.

### D-134 — δ₀ is a family of fitted values; unqualified "δ₀" denotes the forest-free linear-capped fit and the four other specifications each carry a standing label

*2026-09-05*

Unqualified **δ₀** always denotes the **forest-free linear-capped** fit (`Headline_fit_delta_0` = −31.35 mm yr⁻¹ in `25_report_numbers.csv`; source row `forest_free` / `linear_capped` in `25_01_panel_fit_parameters.csv`). The four other legitimate values each carry a standing qualifier wherever quoted: **full-network δ₀** (−31.72, source `full`), **canopy-controlled δ₀** (−32.40, `Canopy_controlled_delta_0`, source `full_canopy`), **C3-only δ₀** (−29.06, source `c3_only`), and **spring δ₀** (−33.34, source `forest_free_mam`). δ₀ remains the d=0 amplitude and is NOT the coastal headline (D-047): the headline coastal figure is the reference-distance rate `Headline_coastal_rate_at_ref` = −26.19 mm yr⁻¹ at 150 m. A canonical reference note in the Methods Supplement coastal chapter (§S.15) fixes the five labels, their CSV source rows, and the D-047 caveat.

**Revisit if** a sixth specification's δ₀ enters the corpus, or a downstream consumer needs δ₀ machine-readable per-spec beyond the existing CSV `source` column.

### D-135 — Published PDFs are refreshed — text fields and document indexes — at build time, so a published PDF is always internally consistent with its ODT

*2026-09-05*

The per-document export refreshes through UNO before it writes, in the sequence `export_master_pdf.py` already used: load with `UpdateDocMode` FULL_UPDATE, `TextFields.refresh()`, `.update()` every `DocumentIndex`, `TextFields.refresh()` again, `storeToURL(writer_pdf_Export)`. The shared plumbing lives in `tools/uno_pdf.py` (1.0.0); `tools/export_odt_pdf.py` (1.0.0) is the flat-ODT batch entry (one soffice session for the whole document map); `export_master_pdf.py` (1.3.0) is refactored onto `uno_pdf.py` with its `report.pdf` output unchanged (`update_links=True` is the master-only step). `build_pdfs.sh` finds a UNO-capable interpreter and, when python3-uno is not importable, WARNS and falls back to `--convert-to` (unrefreshed) rather than hard-failing; the fallback is counted in the run summary, never silent.

**Revisit if** LibreOffice's headless convert gains a reliable update-on-export, or python3-uno stops being available on the publishing machine (then the fallback becomes the norm and the refresh guarantee is lost).

### D-136 — Corpus-wide symbol disambiguation (W20): d, α and L collisions resolved through the register

*2026-09-06*

The rename is driven by the symbol register (`tools/symbol_register.csv`), applied by `symbol_apply` for prose occurrences and by targeted `odt_edit` for the equation-form occurrences its guards intentionally skip (a bare d before `)`, an L before `²`, and the qualified lag forms d(t−1) / d_{t−1}), so prose and equations move together. - **d** — distance keeps the bare glyph (sense `d_coast`). Depth below ground, in all three of its uses (P_flood input, the depth-dependent PET term d = max(−h,0), and the per-grid-cell viewer depth), collapses to one displaced sense `d_depth → d_w`; the three inventory senses were one physical quantity and register rule #2 forbids three senses sharing a replacement. The lag forms become d_w(t−1) / d_{w,t−1}. "Number of days" in the Thornthwaite PET K-correction K = (N/12)·(d/30) stays bare d (sense `d_days`, canonical): a standard established formula in a disjoint domain, no reader confusion, and the two formula instances live in embedded MathML objects — renaming them would make a standard formula non-standard for no disambiguation gain. report9's equilibrium-level equation, which wrote the datum as a lowercase d ("… /β₃ − d (d = 3.7 m)"), is corrected to z₀, the corpus datum symbol (D-datum precedent). - **α** — significance α (= 0.05) keeps the glyph (`alpha_sig`). The generic OLS intercept of the SECONDARY regressions (well-to-well correlation CEH34~CEH9, the scrape covariate model, the van-Willegen-style MSL model, and the "(α, β)" fit- parameter mention) becomes `alpha_ols_generic → α₀` — distinct from the SSM Model-B intercept, which is and stays α_B. The MS colour-map "visually distinguishable at α = 0.62" was a matplotlib fill-opacity, not a significance level, and is reworded to "a fill opacity of 0.62" so no third sense of α survives. - **L** — the coastal reach is L_cg and the HAC truncation lag keeps bare L; the aquifer/flow-path length in the decadal timescale L²Sy/(Kb) is the existing register sense `L_boussinesq → L_B` (context extended to catch the L²Sy occurrences). This supersedes the W20 addendum's proposed L_aq, which was written without knowledge of the already-committed L_B. - **MCA** — the abbreviation expands as "Multi-Cluster Affinity" (7 corpus uses; and semantically correct — MCA_Count is the number of clusters a well correlates with at r > 0.9, i.e. affinity to *multiple* clusters). The single Methods-Supplement stray "Mean Cluster Affinity" was the error and is corrected. This reverses the W20 addendum H.4, which had the direction backwards. Applied across nine documents (report8, report9, report10, report11, the Methods Supplement → v1_9_112, Supplementary Material → v1_28, Paper 1 → v1_38, and both Web-Tools documents), 49 edits, verified: symbol_check register faults 0, the applied senses clear, distance-d integrity confirmed unchanged, every edited ODT opens in headless LibreOffice.

**Revisit if** a new bare sense of d, α or L enters the corpus and is left unregistered (symbol_check ambiguous is the tripwire); or the Thornthwaite K-correction is ever written in a passage where days-d and distance-d co-occur, at which point d_days would need its own subscript after all.

### D-137 — Notation is a reader-facing report chapter (ch16) plus a complete Methods-Supplement appendix (W20)

*2026-09-06*

Two tables, one instrument. The **report** gains a new final chapter, **ch16 "Notation"** (a chapter, not an appendix, per Martin 2026-09-06), after Data Availability (ch15), linked in `report.odm`; it carries the **reader-facing subset** — every symbol/abbreviation/statistic that occurs in the report's own chapters (the R+A rows) — and points to the complete set. The **Methods Supplement** gains **Appendix C "Notation and abbreviations"** under S.24, carrying the **complete** set (all rows, including supplement-only quantities). Symbol forms are the as-implemented register forms after D-136 (z₀, λ, κ, m_P, L_cg, L_B, c_far, d, d_w, α, α_B, α₀, ρ_h, α_W, φ, φ_F, η, η², D, τ, t½, t_R, …); the significance constant is `DETECTABILITY_ALPHA`; depth-coupling values are κ from `Best_Kappa`; MCA expands "Multi-Cluster Affinity".

**Revisit if** the report's chapter numbering changes (ch16's `../report16.odt` link and the "Notation" chapter position move with it); or a new reader-facing symbol enters the report chapters and is absent from ch16 (the R+A rule then adds it to both tables).

### D-138 — M13's coastal-correction sensitivity is stated as a rate-consistency cross-check, not a lever-arm step

*2026-09-06*

A rate-consistency paragraph added to report10 §5.5.1, immediately after the "two implementations differ" paragraph. It states the paired drift term absorbs −17.0 mm yr⁻¹ against the network gradient's predicted differential of −10.7 mm yr⁻¹ for the 553 m vs 955 m (402 m) Impact-to-Forest contrast — the 1.59 ± 0.44 amplitude already named in the section — consistent within the per-well scatter about the gradient (≈0.7 residual SD) and acting against the felling signal. **Rate form, chosen by Martin over step form, 2026-09-06.**

**Revisit if** the paired-design drift donor changes, or the free `s_coast` ceases to be indistinguishable from one at the Forest controls (the D-111 trigger) — either would force the "within noise / acts against the felling signal" wording to be re-derived.

### D-139 — Paper 2's coastal-confound framing and the retired tau are reconciled to the settled corpus (W32)

*2026-09-06*

Correct now, minimally (v17 -> v18), Martin 2026-09-06. 5.2.1 rewritten to the D-111/D-138 framing: the coastal-drift term absorbs the differential at 1.59 +/- 0.44 times the network amplitude (p = 0.18 vs one, p < 0.001 vs zero), so +0.113 m is measured net of the gradient, and constraining the term to one unit -- which the record does not require -- lowers the step to +0.077 m (p = 0.002), reported as a sensitivity; the network gradient is not applied per-well (wells withheld, under a fifth of variance, per-well departures exceeding the differential). 5.4 *lower bound* -> *measured net ... rather than bounded by it*. Separately, the retired tau = Sy/beta3 "SSM drainage timescale" at 6 -> the recession time 1/beta3 (the corpus's time-like quantity; tau is the storage-drainage index, not a timescale).

**Revisit if** the W31 Paper 2 methods supplement or the W135 full edit reframes the coastal sensitivity (this prose is derived from report10 5.5.1/5.11 and moves with them); or the paired-design drift donor changes (the D-111 trigger).

### D-140 — Ranwell (1959) historical water-table sites are georeferenced as tier-D Script 43, two routes, positions provisional (W95)

*2026-09-06*

A registered **tier-D** pipeline step, Script 43 (Martin: pipeline step, not a one-off). Two independent registration routes; **geometric is the headline, B validates** (Martin). Route A: grid-north-up similarity from Penlon Lake (Features.kml "Llyn Rhos Ddu", the sole hard OSGB point), scale from the 1/4 km scale bar, rotation assumed grid-north-up. Route B: DEM height vs Ranwell's tabulated OD heights, independent of A; per-site A-vs-B residual + a coast2006 shore misfit are the gate. Nearest modern dipwell per site; a modern well counts as having a 1950s analogue within RANWELL_ANALOGUE_RADIUS_M = 100 m. Copyright: the JSTOR scan stays out of both repos (D-081 shape); committed inputs are DERIVED DATA (digitised pixels), plus the output vector and citation.

**Revisit if** precise digitisation replaces the label proxy (sites 2/3/7 added, all positions refined - re-run and the outputs finalise); or the Route-B / shore diagnostics come back large, meaning the grid-north-up assumption or the scale is wrong and rotation must be fitted (e.g. from a shore-line match) rather than assumed.

### D-145 — Ranwell's 1951-53 readings, recovered from his printed figures, are admissible data; the SSM is tested against them out of sample and the slack water table is compared with 1951-53 at basin level with a four-term error (Script 44)

*2026-09-08*

(1) the readings are **digitised from the figures** and committed as raw data (`data/ranwell_1951_53_water_levels.csv`, 146 readings; `ranwell_1951_53_monthly_ranges.csv`, 84 ranges; `ranwell_1950_53_parc_mawr_rain.csv`, 48 months; method, accuracy and the independent Fig. 4/Fig. 7 cross-check in `data/RANWELL_PROVENANCE.md`) - factual data recovered from a published figure, the figure itself staying uncommitted (D-081). (2) A registered **tier-A** step, **Script 44**, after Script 43, asks three questions in decreasing order of what the data bear. **Q1, the hindcast:** each printed site is paired with every modern well sharing its DEM basin (Script 43 Route T) within RANWELL_PAIR_MAX_M; each well's committed Model A coefficients are driven by RAF Valley climate from 1930 (`simulate_ssm`, as Script 39) and set against Ranwell's monthly-mean reading **after removing the mean offset** and **capping the model at the ground** (a flooded slack reads at the surface: the observation is censored there); the nearest paired well is the headline and every pairing is written. **Q2, the level:** Ranwell's site mean (Fig. 4 readings where they exist, else Fig. 7 mid-ranges; the two agree to 0.05 m) against the modern mean water-table surface interpolated to the site (IDW, RANWELL_IDW_*), minus the climate-only expectation from the Q1 hindcast; per-site error = quadrature of the IDW leave-one-out RMSE, the surface gradient times the Route H positional uncertainty, the reading-mean/mid-range sampling difference, and the Route H datum-offset MAD; sites combine by inverse variance with chi2/dof reported; a second combination over the sites whose modern surface is constrained (LOO <= RANWELL_LOO_MAX_M). **Q3, the rate:** delta over the interval between record midpoints, per site and combined, `resolved` = |delta| > 2 sigma. A raw-input exception is recorded here as D-051 did for Script 39; the step skips cleanly without the CSVs.

**Revisit if** Ranwell's field books or a metric survey of his pipes surface (replaces the digitisation, adds nine sites); the Bangor theses (Jennings 1990; Mills 2006) yield a measured series between 1953 and 1989; Script 40 measures a shoreline change at the AS slack that explains Site 8 (the one site more than a metre below Ranwell, on an unconstrained modern surface); or a modern well is installed at a Ranwell position, which converts Q2 at that site from an interpolation to a measurement.

### D-155 — Pipeline outputs are produced by the publishing machine, never through the bridge, and no script silences its warnings

*2026-09-11*

**the publishing machine is the pipeline's environment. Outputs committed to the repo are produced there, by `run_analysis.py`, and not through the bridge.** A bridge run is a diagnostic: it may read, inspect, lint and prove a script parses, but an artefact it writes is not a pipeline artefact and must not be committed as one. **And no script silences its warnings** — the blanket `warnings.filterwarnings('ignore')` is removed from all nine that carried it (10a, 10d, 10e, 10h, 10i, 12, 29, 30, 41), restoring Python's default of one report per unique warning per location.

**Revisit if** the bridge and the publishing machine are brought to a pinned, verified-identical environment, in which case a bridge run could produce committable artefacts and the distinction collapses; or a specific warning proves both unavoidable and uninformative, in which case it is silenced by message and module at the point it is raised, with the reason beside it.

### D-156 — Script 41's region masks are rasterised per constellation group, through that group's own fitted transform and at the frame's own size

*2026-09-11*

**masks are rasterised per constellation group**, through that group's own fitted transform, at the frame's own pixel size, cached on `(group, width, height)` (Script 41 2.10.0, Martin 2026-09-11). The 2.9.0 frame-size guard — withhold a mismatched frame with a stated reason rather than crash — is kept as a defence and can no longer fire.

**Revisit if** two frames in the SAME constellation group are found to need different transforms (the group is then not the right unit — group by fitted transform, not by constellation); or a region's pixel count varies so widely between groups that `CANOPY_MIN_REGION_PX` admits a frame in one group and refuses the same region in another for reasons of viewpoint rather than visibility (the threshold would then need to be a fraction of the region's projected area, not an absolute count); or the index is ever redefined as anything that consumes an absolute pixel count.

### D-157 — The read-modify-write stores are read with a correctly-rounded float parser, and a round-trip gate keeps them that way

*2026-09-11*

**every read and write of a read-modify-write store goes through `utils/store_io`** (`read_store`, which parses with `float_precision="round_trip"`, and `write_store`), and `tools/store_roundtrip_lint.py` gates it: for each store in `tools/roundtrip_stores.csv`, a read followed by a write must be **byte-identical** to the file on disk. Routed: `site_observations.py` 1.5.0 (3 reads, 2 writes) and `pipeline_params.py` 1.12.0 (11 reads, 6 writes).

**Revisit if** a store in `roundtrip_stores.csv` fails the gate because a legitimately new column does not round-trip — a date or a formatted string, not a float (then the registry needs a per-store column exclusion, not a relaxed gate); or pandas' default parser becomes correctly rounded, which `--selftest` will announce rather than hide (the gate still stays — the property is worth asserting whoever provides it); or a third store appears that is written row-at-a-time and is NOT registered here, which is the failure mode the registry itself cannot detect.

### D-158 — `write_initial_site_observations()` fills gaps in the site-observations store; it does not reset it

*2026-09-11*

**no. `write_initial_site_observations()` now fills gaps and resets nothing** (Martin, 2026-09-11; `site_observations.py` 1.6.0). A missing file is created with default rows as before. An existing file keeps **every** row's `value`, `source`, `updated` and `run_id` exactly as found, and gains a default row only for a registered observation it lacks. Each fill is logged by name with its producer and the note that the producer has not run yet.

**Revisit if** a producer legitimately needs its row reset before it runs — then it resets its OWN row and says so, rather than Script 01 resetting everyone's; or the store gains a column that is neither registry-owned nor producer-owned (the two-owner split is what makes "leave it alone" decidable, and a third kind of column breaks it); or a gap fill is found masking a producer that silently stopped running, in which case the fill should fail the pass rather than log it.

### D-159 — W94 becomes a measurement, not a validation: the warren only, the waterline read as a contour, and flood extent scored per slack rather than by area

*2026-09-11*

**no, and the new aim supersedes the old one.** W94 becomes a **measurement**: the frames supply water-surface elevations at ungauged slacks across the warren, and those become observations the network does not otherwise hold. Five rulings, all Martin's, 2026-09-11: 1. **Scope is the warren — the forest is excluded.** Site boundary 861.6 ha, forest union 722.1 ha of which 214.1 ha falls inside the boundary, leaving a **warren of 647.5 ha**, three quarters of the site. The mask is **canopy BY DATE**, not the static `in_forest` flag. 2. **The admission gate is a minimum patch size, not `CANOPY_MAX_GSD_M`.** That constant stays at 2.0 for Script 41. 3. **Replant closure dates come from Script 41's committed restock index**, not from assertion. 4. **Shadow is handled by basin closure** — a candidate patch whose DEM basin does not close is shadow — together with the outline-spread test and the across-frame repeatability of a directional shadow. 5. **Scoring is binary per slack per date, with area secondary and always carrying its sensitivity.**

**Revisit if** the two May negatives show flood patches, which falsifies the method outright and is not fixable by tuning; or the positives resolve only in basins that already hold a flooded well, which would make this a restatement of the dipwells rather than an independent measurement; or the repeat-floor drift test (a slack flooding on two dates must return the same floor from the 2023 DEM) shows drift large enough that pre-2023 frames cannot use it; or a LiDAR capture contemporaneous with the early frames becomes available, which would remove the vintage assumption entirely.

### D-154 — The coastal-retreat fit is not detectably distorted by offshore shelter, and the test that says so could only have found a large effect

*2026-09-11*

**no change to the Script 25 specification.** The fit stands as published — forest-free linear-capped, δ₀ = −31.35 mm/yr, L_cg = 894 m, c = −0.10 mm/yr — and the shelter hypothesis is recorded as tested and not supported, with its detection limit stated rather than implied.

**Revisit if** the bodies are confirmed emergent or substantially shallower than assumed, which would raise the expected shelter above the detection limit; or the monitoring network gains alongshore extent west of the present coverage; or a wave model gives a predicted shelter field to test against rather than a binary sector.

### D-153 — KML is read through `utils/kml_io.py`, never `gpd.read_file`, and the reason is that GDAL driver availability is a property of the machine

*2026-09-11*

**every KML read in the pipeline goes through `src/utils/kml_io.py` `read_kml()`.** No script calls `gpd.read_file` on a `.kml`, with or without `driver=`, and no script registers a driver for itself. `read_kml` tries **KML**, then **LIBKML**, then a **pure-XML route** — ElementTree with pyproj and shapely — that uses no GDAL driver at all, reports which route succeeded, and raises only if all three fail, naming each attempt. Script 41 is migrated at **2.7.0**; Scripts 37, 37b, 13 and 20 still read directly and are owed the same change.

**Revisit if** the pure-XML route is found to mis-parse a KML construction the GDAL drivers handle correctly (nested MultiGeometry, or a file with its own CRS declaration); or geopandas removes the fiona engine entirely, in which case routes 1 and 2 can be dropped and only the XML route kept.

### D-152 — The drawdown-field construction belongs in Spatial Analysis, not in the SSM chapter, and λ is defined once

*2026-09-10*

**§3.4.5 moves wholesale to §3.8.2**, ahead of the Scenario Framework, which becomes §3.8.3. §3.8.1 keeps its number. **λ is defined once**, in the moved §3.8.2, with its constants (K = 6.0 m day⁻¹, b = 5 m, Sy = 0.308, β₃ = 0.0569 month⁻¹ from C3) and its uncertainty range; §3.8.1's net-state paragraph now points there instead of re-typing them. §3.4.6 becomes §3.4.5 and keeps the t½ / t_R / τ definitions and the diagnostic synthesis.

**Revisit if** the §3.4.6 split is taken up, which would move the half-life map to §3.8 and retitle what remains; or a further spatial field is added to §3.4, which would say the boundary this entry draws is not holding.

### D-151 — Each versioned document keeps ten versions — its newest, its oldest, and the eight most recent of the rest; the Methods Supplement resets to v2_0_0

*2026-09-10*

**Ten versions per family**, resolved numerically, not lexicographically: the **newest**, the **oldest**, and the eight most recent of the remainder. `tools/prune_versions.py` applies it — a plan by default, removal only under `--apply`, and it refuses to run at all unless `odt_media verify` is green first. The Methods Supplement is renamed **`v1_9_123` → `v2_0_0`**; the three-field shape is kept and only this document resets (Martin, 2026-09-10). 73 files and 23.5 MB removed on the first pass; `docs/` 242 → 219 MB.

**Revisit if** a family needs a version restored from beyond the window, which would say ten is too few; or a second document resets its major version, at which point the reset should be a stated convention rather than a one-off.

### D-150 — A handover entry may be as long as its session's work warrants; the 40-line per-entry cap becomes advisory and Tier 0's total prose budget is the binding constraint

*2026-09-09*

**No.** `NOTE_MAX_LINES` becomes `NOTE_LONG_ENTRY`, an **advisory** threshold: `--check` prints an entry over 40 lines and does not fail it. Martin's ruling: *"long days get long entries."*

**Revisit if** Tier 0 prose approaches 600 lines and the newest entries are the reason — then the constraint has arrived at the level where it belongs and something leaves Tier 0, per the bootstrap's standing rule; or entries begin carrying reasoning that belongs in a changelog, which is a content problem a line cap would not have fixed either.

### D-149 — Superseded versions of picture-heavy documents keep their images in a shared content-addressed store rather than inside the zip; the current version of every document is never touched, and byte-identical rehydration is a gate

*2026-09-09*

**Outside the document, not inside it.** Superseded versions are stripped to ~112 KB with their images moved to `docs/media_store/<md5><ext>`, content-addressed, plus a committed `.media.json` manifest. **The CURRENT version of every document is never stripped**, so `build_pdfs.sh`, `export_lag`, `doc_version_sync`, `refresh_mirrors` and every editing path go on seeing a whole file and need no change. `tools/odt_media.py verify` rebuilds every stripped document in memory and compares it with the md5 recorded at strip time; it is a gate in `check_all`.

**Revisit if** a LibreOffice release resolves relative `xlink:href` links (the test in the spec is four lines and settles it); or `verify` ever fails, which means an archived version can no longer be reconstituted and the design has given up the only thing it promised; or a document family appears whose archives cannot be rebuilt byte-for-byte — `Supplementary_Material_v1_6.odt` is already one, written with per-entry data descriptors that Python's zip writer will not emit, and it is left whole by design rather than stripped on a weaker guarantee.

### D-148 — CEH13 and CEH14 are excluded from Script 32's mapped differential trends, on their own drainage-coefficient grounds and not by inheriting the MSL5 exclusion; the 2026-06-27 blanket-include is withdrawn

*2026-09-09*

Excluded from the mapped trends. Script 32 1.5.0 filters on its own `config.DIFF_EXCLUDED_WELLS = ("ceh13", "ceh14")`, applied in `per_well_trends()`. Both wells REMAIN in the site-mean reference panel. The caption was right and the code had drifted, so no document edit follows: report9's 72 and 75 become correct as written, and the significance counts are unchanged at 8 and 13 because neither well was individually significant in either window.

**Revisit if** a refit moves either well's drainage coefficient into the range the rest of the network occupies, at which point the disqualification lapses on its own terms; or the figure is re-specified around something other than differential movement within the recession geometry, which is what makes a barely-draining well incomparable here; or the same question is settled differently for Script 33 under W146, in which case the two analyses should be made to agree or the difference argued explicitly.

### D-147 — Coastal-gradient uncertainties (δ₀, the 150 m rate, L_cg) are quoted on the well basis, estimated by refitting with each well withheld in turn; the fitted row-basis standard errors are nominal precision and are not quoted as uncertainties

*2026-09-09*

The uncertainty quoted for δ₀, for the reference-distance rate and for L_cg is the well-basis standard error — √((n−1)/n · Σ(θᵢ − θ̄)²) over the n = 61 refits with each well withheld in turn — and the 95 % intervals quoted are ±1.96 × that error (`25_report_numbers.csv`: `delta0_well_basis_se_mm_yr`, `delta_ref_well_basis_se_mm_yr`, `L_well_basis_se_m`, each with `_ci_lo`/`_ci_hi`). The fitted standard errors remain in `25_01_panel_fit_parameters.csv` as the model's nominal precision, are labelled "fitted" wherever a document compares them (the MAM-refit diagnostic), and are not quoted as uncertainties. Other specifications (full network, canopy-controlled, C3-only, the exponential form) are quoted as point estimates without ±: the LOO is not extended to them, and the comparison across specifications is of point estimates. No point estimate, the specification comparison, the transect corroboration or the cluster partition changes.

**Revisit if** a well-clustered analytical covariance is implemented in `fit_panel` (it then replaces the refit estimate and the two should agree); or the panel gains enough near-shore wells that the refit and fitted errors converge; or the LOO is extended to the other specifications, at which point their ± may return on the same basis.

### D-146 — `MSL5_EXCLUDED_WELLS` is scoped to the MSL5 analysis because MSL5 is an open-dune metric that has not been run for the forest; it is not a network-wide well exclusion

*2026-09-09*

Scoped. `MSL5_EXCLUDED_WELLS` excludes CEH13 and CEH14 from the MSL5 analysis (Script 26's cluster trajectory, latest-per-well and IDW map; Script 20's MSL5 surface) and from nothing else. Clustering, levels, the BACI, the C4 centroid fit (D-005) and the observational amplification metric (D-028) keep both wells. Other scripts may reuse the SET as a named sensitivity, as 30 and 34 do, but must not inherit the EXCLUSION.

**Revisit if** an MSL5 target is defined for wells under canopy (the analysis is then run for the forest and the exclusion needs its own ecological justification there); or a script starts consuming the set as a blacklist outside the MSL5 analysis, which is the misuse this entry exists to prevent.

### D-141 — The +113 mm clearfell step is a front-loaded recovery that is not sustained under a permanently grazed-clear canopy; the decay is drift-robust; the Edge null is a developing-1998-replant-canopy confound (W96)

*2026-09-06*

Martin 2026-09-06. (i) +113 mm stays the D-061 record-mean headline (the 10a_12 guard reproduces it to 1e-9; era-split is a decomposition, not a refit). (ii) The Impact step is presented as FRONT-LOADED and NOT SUSTAINED even though the canopy never returns -- mechanism, both already in the report's physics and neither requiring regeneration: head-dependent drainage (beta3) exporting the recharge surplus toward a lower equilibrium (the scrape relief-drainage relaxation, 5.4.1), plus the site-wide beta1 decline eroding the winter-recharge advantage. The late-era step is reported as not distinguishable from zero. (iii) The Edge null is attributed to the developing 1998 replant canopy at CEH30/CEH16 (with the in-block Forest controls CEH32/CEH33), areas that -- unlike the grazed 2017 compartment -- do regenerate.

**Revisit if** further monitoring resolves the late-era Impact step away from zero (either sign); or the in-block-vs-outside control contrast becomes significant under the fixed_s25 or free_per_era treatments (would make the confound first-order and require the Forest-control baseline itself to be corrected); or the grazing regime on the 2017 compartment changes.

### D-142 — Figure sources are read from the caption Source: marker, not a positional registry; figure_table_sources.csv retired for figures

*2026-09-07*

The figure's own caption marker is the source of record. `figure_map.py` (`caption_source`, v1.1.0) parses it and resolves it on disk, and `figure_map.csv` carries it as a `source` column. `build_figure_ledger.py` (v2.2.0), `ref_audit.py` (v1.3.0) and `reembed_figures.py` (v1.1.0) all read figure sources from there. The 116 Figure rows in `figure_table_sources.csv` are removed; the file stays as the TABLE source-of-record (71 Table rows) that `table_source_lint`/`table_configs` depend on.

**Revisit if** a report figure caption is authored without a resolvable `Source:` marker (the ledger flags it and `ref_audit` stops covering it -- add the marker to the caption); or a non-master document (paper, Supplement, summary) needs its figures tracked here (its captions carry no such marker, so a dedicated route would be needed).

### D-143 — The project's own records are a gate: one entry point, a generated HANDOFF, a rolling 40-line HANDOVER_NOTE, and rules that carry a lifecycle

*2026-09-07*

(1) One entry point: the project box, CLAUDE.md and readme all reduce "start here" to two lines -- read `working/HANDOVER_BOOTSTRAP.md`; run `tools/session_handover.py` -- and CLAUDE.md carries traps and non-negotiables only, no counts or state. (2) The free-form `HANDOVER_cowork_*.md` format is retired. A session ends with `session_handover.py --write` (the generated state), a dated entry of at most 40 lines at the top of the rolling `working/updates/HANDOVER_NOTE.md` (the narrative), and `--check` green. The project store holds a signpost, not copies. (3) `session_handover.py --check` is a `check_all` gate ("records"): DECISION_INDEX count equals the log; the newest HANDOFF is newer than the newest substantive commit on either repo; the note has an entry for the newest commit day, entries are newest-first and within length; every script commit in the last 3 days has a `CHANGELOG_delta` naming it (a 2-day lead allowed); Tier-0 prose within the D-080 budget. (4) Rules have the lifecycle decisions have: a rule that can be checked becomes a lint; a rule that cannot is written as a pointer to where the fact lives, never as the fact; a superseded rule is retired by a dated line in the ledgers README's "Rule retirements" block. First retirement: the NUMBER_LEDGER-row rule.

**Revisit if** the records gate reads red for a reason that is not a missing record (then fix the detector, per its `--selftest`, not the rule); the 40-line cap forces a session to omit something the next session then re-derives (raise the cap, with the D-080 budget re-measured); or a second person joins the project, at which point the day-granularity note check needs a per-session rather than per-day key.

### D-144 — One document family is live at a time; every other document is numbers-only and accepts a prose edit only with a recorded reason; the Methods Supplement follows the pipeline by refusal

*2026-09-07*

(1) Phases, not a static table. Phase 1 (now): the report (report6–16 and `report.odm`) is the live family; the Methods Supplement is live only until its Script 43 chapter lands, then frozen by the changelog that lands it; Paper 1, Paper 1 SI, Paper 2, the Supplementary Material, the academic and public summaries and the web-tools documents are numbers-only. Phase 2 (Martin declares the report settled, one D-entry): the report freezes; Paper 1, its SI and Paper 2 go live and refresh from the settled report; summaries and web-tools get one refresh pass. Phase 3 (submitted): everything numbers-only. (2) "Frozen" means prose: tables regenerate through `table_gen`, numbers move through `repoint_refs` and `doc_version_sync`, symbols through `symbol_apply`, and the claims register and `cite_check` keep watching. A sentence in a frozen document changes only through `odt_edit` with `REASON` set to the D-number or changelog id that requires it, and every such write is logged (`working/doc_tier_log.csv`). If a gate is red the sentence changes now, with its reason; if no gate is red it waits for the next phase's refresh pass. (3) The register is `tools/doc_tier.csv`; `doc_tier_lint` gates it in `check_all`; the refusal lives in `odt_edit._write` (and `edit_entries`, `insert_figure`), the one place a byte reaches an ODT. (4) The Methods Supplement is never frozen against method changes: a new or changed step must change its MS chapter, and — once the Script 43 chapter exists — `run_analysis.py` refuses to register a step without a SCRIPT_LEDGER row and an MS chapter mapping, Script 40 grandfathered by name (W116).

**Revisit if** `doc_tier_log.csv` shows a frozen family needing reasoned prose edits repeatedly between phase transitions (it is live in practice: move it, or split the phase); a co-author needs a live paper while the report is live (two live families are allowed if the D-entry says which two and why); or `doc_version_sync` / `reembed_figures`, which write ODTs through their own zip paths and are exempt by construction, ever gain a prose-editing capability (route them through `odt_edit`).

### D-160 — A regular control net cannot register a frame: the tiles are tied to the vp2 homography by image features

*2026-09-13*

**no, all 81 were wrong, and the cause is the regularity itself.** A 200 m lattice looks the same shifted by 200 m, so the matcher can align detected rings to the wrong nodes, converge, and report a small residual because every ring does sit near *a* grid point. Measured: all 25 candidate offsets for one tile returned **39 matched points at 0.57 px, identical to two decimals**. Each tile chose independently, so two tiles of one date correlated at **0.02–0.09** where two captures of one surface must agree. The dipwell net worked precisely because it is irregular: 88 pipes in no pattern admit exactly one match. The irregularity was the feature. **Registration is now SIFT feature matching against the committed vp2 frames**, whose homography is the only one this project has verified independently (its markers-ON/OFF twins, sampled to the ground grid, agree at r = 0.994): features on tile and reference, ratio-test matching, a RANSAC homography tile→vp2, composed with the vp2 ground transform. 155 of 157 captures registered, agreement r 0.55–0.98, GSD median 1.00 m. **And no fit is accepted on its own residual.** A fit stands only where it agrees on the ground with another capture of the same place (`TILE_AGREE_MIN_R` = 0.50). A residual states how well you fitted the assignment you happened to make; only a second independent capture tests whether the assignment was right. A second route was closed on the way: Google Earth's status bar prints the position **under the pointer**, not the view centre — two captures of the same ground at the same altitude quote coordinates 1.7 km apart — so it cannot serve as a position datum.

**Revisit if** a capture series has no vp2 frame within reach to tie to (ten frames — the two December composites and 2020-04-24 — already tie across dates and are flagged `same_date_reference = False`); or SIFT fails on imagery with too little texture, which the agreement gate will show as a refusal rather than a bad fit.

### D-161 — Coverage is judged by the hollow a date cannot see, not by covered area

*2026-09-13*

**retire the threshold** (Martin, 2026-09-13). Covered-area fraction is the wrong quantity: a gap can only hide flood where there is a hollow to hold it, and a gap over bare ridge costs nothing. Every tile-derived area is reported with `unseen_hollow_ha` — the hollow area inside the gap, which is the most the total can be understated by — so a number reads "88.31 ha, at most +3.20 ha unseen" rather than as a whole-warren claim. One hard exclusion remains for the case where the bound swallows the measurement, at `HOLLOW_UNSEEN_MAX_FRAC` = 0.10.

**Revisit if** a flood read is adopted that measures something other than area inside hollows (the bound is specific to that quantity); or the hollow map itself changes materially, since the bound is computed against it.

### D-162 — The slack-edge classifier: three contrasts combined, cut at the dry controls' 99th percentile

*2026-09-13*

Each slack's floor is compared with **its own rim**, inside one tile, in three channels — luminance `dL`, blue-minus-red `dBR`, saturation `dS` — each in units of the rim's own robust spread. The DEM supplies geometry only and **never promotes a slack**: no contrast means DRY, not unknown, so D-159's direction ("the photographs classify, the DEM names the result") survives and the read stays falsifiable. The three are **combined into one signed score**, `−dL + dBR + dS`, cut at `SLACK_WET_SCORE_MIN` = **2.17** — the 99th percentile of that score over 2,099 slack-dates on the dry controls, so it admits one dry slack in a hundred by construction. Set from the dry dates alone, before any wet date was read; +2.62 (p99.5) was the alternative and was declined because recall has been the scarce commodity in every method tried here. **The glare branch is removed.** It tested for brighter-and-desaturated; measurement says wet slacks are *more* saturated than their rims, so it voted against its own signal. Glare applies to 2021-04-04 alone (Martin, 2026-09-13) and is an exception handled by inspection. **Phase 10 yields a classification, not an area.** A dry control returns 10.53 ha of flagged hollow against 33.90 ha on the wet date — a 3:1 margin, against 33:1 for phase 11 on vp2 — because area is dominated by the largest slacks and one false positive among them costs ten hectares.

**Revisit if** the false-positive rate on **held-out** dry dates departs from the designed 1 % (2010-05-27 and 2019-07-29, which the threshold never saw, return 1 in 70); or a large-slack treatment is built, at which point phase 10's area may become quotable and this entry's last clause is superseded.

### D-163 — `DRAINAGE_DATUM` is a modelling convention, not a measurable quantity — four routes, none of which constrains it

*2026-09-13*

**nothing available constrains it, the reformulation that could is worse than what it would replace, and `DRAINAGE_DATUM` = 3.7 m stands on D-007's grounds** — the shallowest reference depth at which all five clusters return a positive and significant β₃. Four routes were tried, each with its falsification criterion stated before it was run (spec: `working/updates/NRG_spec_W94_phase12_flood_prediction_and_datum.md`):

**Revisit if** an observable is found that depends on the *absolute* head rather than on its changes — a flux measurement, a tracer, or a discharge record at the estuary boundary would all qualify, and none is in the network; or the model gains an intercept as its published form, at which point D-109's account of what the datum does no longer applies.

### D-164 — Flooded extent is water table above the slack floor, measured on merge-tree units against a tidal boundary — and a record-length threshold that gates a FIT must not gate an INTERPOLATION

*2026-09-13*

**flooded extent is the DEM below an interpolated water table, cell by cell, inside a merge-tree slack unit** — not the imagery's wet floor and not its open water, which are two different quantities about the same ground. Four corrections separate the usable construction from the first attempt, each measured rather than tuned: 1. **Merge-tree slack units** in place of the phase 6 hollows, which removes composites and every basin draining to the sea. 2. **The lake gauge is out of the interpolation.** `llyn rhos` is not a dipwell and was the only point at or above ground on both dry controls, so its presence alone made them look wet. 3. **The estuary as a boundary condition** (`ESTUARY_KML`, `ESTUARY_LEVEL_M_AOD`): the aquifer discharges to the Malltraeth estuary, so the water table is pinned near tide level along that margin and IDW has no way to know it. The alternative considered and rejected was a distance cap, which bought its improvement by discarding that flank on EVERY date, including the dates when its flooding is real. 4. **The level frame is the unthresholded one** (`01_wells_all.csv`, Script 01 >= 1.16.0). This is the general point and it is the one worth carrying elsewhere: **`MIN_MONTHS_THRESH` and `MIN_EXTENDED_MONTHS` are admission criteria for the clustering and the SSM, and they are correct for that** — at 17-18 months a record cannot be fitted at all (`SSM_MIN_OBS` = 30). They are wrong for an analysis that interpolates OBSERVED head and fits nothing, and the cost fell in the worst possible place: D31, D33, D34, D39 and D45 are DGPS-surveyed at 2.75-4.61 m AOD in the south-east, exactly where the long-record network has no well and the surface was extrapolating. **A threshold that gates a fit must not be inherited by an interpolation.**

**Revisit if** a dry control returns an area within a factor of two of the wettest date, which would mean the false-positive floor has stopped being a floor; or the slack floors are recalibrated, since the whole construction rests on them and D-163's metre-deep hollow-minimum problem is only avoided, not solved, by the merge-tree units; or a tide-gauge or piezometric record at the Malltraeth margin becomes available, which would replace `z_b` with a measurement instead of a tested choice; or the south-eastern wells are resurveyed or extended, since five short records are currently carrying that flank alone.

### D-165 — The DEM bias is measured from DGPS-surveyed wells only, on a pinned vp2 basis — and the dry controls cannot adjudicate a uniform shift

*2026-09-13*

**only DGPS-surveyed ground contributes a pair (`PHASE9_BIAS_GROUND_SOURCES`), the waterline basis is pinned to vp2 (`PHASE9_WATERLINE_BASIS`), and the level frame stays `01_wells_clean.csv`.** `PHASE9_DEM_BIAS_M` = **0.302 m**, from 29 pairs over two dates at MAD 0.083, read back from `W94_11_waterline_vs_well.csv`. 1. **The circularity.** The measurement is median(DEM along the waterline) − (ground + h). Where ground is itself a DEM read at the well, the raster's bias appears on both sides and largely cancels. The two groups separate cleanly: **DGPS 29 pairs at +0.302, MAD 0.083; LiDAR 6 pairs at −0.038, MAD 0.153** — scattered about zero, which is what a cancelled measurement looks like. Excluding them raises the constant from 0.282 to 0.302 and **tightens the scatter by a quarter**. It is the scraped-well exclusion's own logic, already in the code: a well whose ground has CHANGED since the LiDAR cannot measure the LiDAR, and neither can a well whose ground IS the LiDAR. 2. **The basis, which was being decided by accident.** The docstring and the code took the tile polygons wherever they existed, while the committed constant was the vp2 number — so the next re-run would have moved the bias from +0.282 to +0.220, and every slack floor with it, with nothing recording the change. On DGPS pairs the bases differ by **3.2 cm** (+0.302 vp2, +0.270 tiles), more than any other choice here. Three vp2 dates beat one tile date until more tile dates exist; switching is now an edit. 3. **The frame: tested and rejected.** `01_wells_all.csv` adds **two pairs**, both LiDAR-ground, and widens the MAD from 0.111 to 0.141. The reason so few arrive is structural — a pair needs a well at or above ground ON A READ DATE, and the short-record wells D-164 recovered span none of the four. `wells_all` is right for phase 13 and wrong here: **the basis follows what the analysis does with it**, which is D-164's lesson pointing the other way.

**Revisit if** further tile-resolution flood reads are digitised, at which point the basis should be re-decided on more than one date and the 3.2 cm gap between bases explained rather than averaged over; or any well currently carrying a LiDAR ground elevation is DGPS-surveyed, which would add real pairs where the excluded ones were circular; or the slack floors are recalibrated, which D-164 already names as the condition that can invalidate the extent series and which would supersede this constant's role rather than its value.

### D-166 — Readings collected after the pipeline's inputs are frozen reach the flood work through a separate file, never through the pipeline's raw CSVs

*2026-09-13*

**into `data/flood_calibration_levels.csv` and `data/flood_calibration_climate.csv`, read by `tools/warren_flood_prep.py` alone through `_merge_calibration()`, and never into `Newborough_Cleaned_For_Model.csv` or `RAF_Valley_Climate.csv`** (Martin, 2026-09-13: *"I didn't want the March 2026 data added to the general pipeline. I just wanted it for the calibration of the flooding maps, that's why I wanted it in a separate csv to the one the rest of the project uses"*). No numbered script reads these files, no provenance hash covers them, nothing downstream recomputes when they change, and the merge **never overwrites a month the pipeline already has**, so it can only add.

**Revisit if** the pipeline's raw inputs are refreshed to a date at or beyond the calibration file's latest reading, at which point those rows are redundant and should be dropped rather than left to shadow the pipeline; or a numbered script is ever proposed to read these files, which would make them pipeline inputs in everything but name and requires this entry to be defeated first; or the merge is ever changed to overwrite rather than only add, which removes the property that makes it safe.

### D-167 — The dry frames are a calibration of the CLASSIFIER's false positives — but a FORCED read of one does not measure them

*2026-09-14*

(Martin, 2026-09-14) the wet/dry frame pairs were supplied **so that dark features which look like water — bushes, scrub, shadow — could be digitised on the dry frames as FALSE WET FEATURES** and removed. They are a calibration of the classifier's false-positive field. They are **not** a zero-water gate on a hydrological model; `DRY_CONTROL_MIN_RATIO` applied them that way, and that use was invented in this tool and never asked for. **That half of this entry stands.**

**Revisit if** a false-wet mask is built by applying a wet frame's calibrated threshold to a dry frame, at which point the measurement this entry withdraws can be made properly; or the gate itself is changed, which would alter what `--force-read` means everywhere it has been used (2017-03-24 is the other forced read in the corpus, and its status should be reconsidered at the same time).

### D-168 — W94 is retired: at this imagery's resolution and in these bands, water in a slack and slack vegetation are not separable

*2026-09-14*

(Martin, 2026-09-14) **no, and W94 is retired.** *"almost every polygon is a slack ... while the recent slacks are close we can't really discriminate."*

**Revisit if** imagery carrying a near-infrared band reaches this site at a usable resolution — water is unmistakable in NIR and the whole failure above dissolves, because the two confused surfaces then differ in the band being measured; or a field survey of wet extent on a dated frame provides ground truth at polygon level rather than at 50 point wells; or the question changes from AREA to ORDER, which the z index above can already answer.

### D-169 — Flooded extent from imagery is readmitted as a VETTED product: nadir captures on a random control net, a relative darkness read, and a person's tick on every body

*2026-09-15*

(Martin, 2026-09-15: *"its the rule"*) **Three things.** 1. **`data/geo/flood_extent_2021-03-24_vetted.kml` is the accepted extent for 2021-03-24** (1,646 bodies, 106.47 ha) and is `TRUTH_KML`. It is a VETTED product: read by the tool, accepted, edited or rejected body by body by Martin in Google Earth on the imagery, with the decisions kept in `flood_extent_2021-03-24_review.kml`. The superseded `flood_truth_2021-03-24.kml` (62.57 ha) stays as the record of what phases 22–24 were first scored against. 2. **The automatic read of `warren_flood_prep.py` phase 26 is the method for the series:** captures top-down with Terrain OFF at ~2.1 km eye altitude with `georef_random.kml` drawn on; registration on that net with no prior (80–120 pins per frame, ~0.3 px); luminance read onto a 1.5 m ground grid; the threshold **`NADIR_DARK_BELOW_MEDIAN` = 27 below the frame's own median** inside `warren.kml`; bodies **≥ `NADIR_MIN_BODY_M2` = 25**. Pin-tip offsets are a property of the capture and are recorded per file in `data/geo/nadir_captures.csv`. A date's extent may be quoted from the automatic read WITH the dry-date floor stated beside it, or from a vetted read without. 3. **The union of the dry-date reads is the slack-floor INVENTORY, not a mask.** It is never subtracted from a wet read.

**Revisit if** a vetted read of a second wet date disagrees with the automatic read by more than the ~3 % measured here, which would mean the size rule does not generalise; or the dry-date floor on a further dry capture exceeds the 1.6–4.9 % band by a factor of two, which would mean the relative threshold is not stable across renderings; or NIR imagery arrives, at which point the vet becomes unnecessary and D-168's Revisit-if is met directly.

### D-170 — The Sentinel-2 series is an ORDINAL wetness index, not an area; the hindcast is scored for area against the vetted extents and for rank and timing against Sentinel

*2026-09-15*

(Martin, 2026-09-15: "lets amend phase 27") **Four things.** 1. **`data/geo/flood_extent_2020-03-30_vetted.kml` is the accepted extent for 2020-03-30** — 141 bodies, 17.64 ha, on the 86 % of the warren west of the Google Earth mosaic seam (the tile east of it is 11/9/2019 and is excluded, `seam_x_px` in `nadir_captures.csv`). Martin: what he kept is "surface water and damp ground"; a stricter vet would be smaller. 2. **The Sentinel-2 darkness rule is not an area measurement.** At the fixed ratio it reads 43 ha on the floor for 2020-03-25 against 17 ha vetted (IoU 0.34, recall 0.92, precision 0.35; best ratio on that date 0.71 against 0.86 on 2021); the vetted water lies inside the dark class but is a third of it. The floor mask moves this by three points and SWIR by none: damp slack floor and shallow-flooded floor are alike in every Sentinel band at 10–20 m. The 2021 coincidence (108–115 ha read, 100 vetted, IoU 0.71–0.73) is the flooded end, where the whole wet floor is under water. 3. **Sentinel-2 is kept as an ordinal winter-wetness index and a timing check.** Floor-only (phase 29 mask), haze-gated (tile cloud < 25 %, ≥ 95 % clear), the series ranks winter scenes against the median well level at **rho +0.71** (n 36); the flood winters of 2021 and 2026 sit at the top. `wet_floor_pct_masked` is the column; it is never converted to hectares, and it is never quoted as a flooded area. 4. **Phase 27 is amended.** Area is scored against the two vetted extents — 2021-03-24 at the wet end, 2020-03-30 in the middle, each inside its covered area and each stated as one point. Rank and timing are scored against the Sentinel index across the winter scenes since 2016. The wells remain the monthly judge. The "dry-winter baseline" becomes a baseline of the index, not of hectares. Hindcast outputs are `W94_27_*`; overlays (phase 28) are `W94_28_*` — the spec's `W94_28/29` names are renumbered because `W94_29` is the floor mask.

**Revisit if** a third vetted extent at a wetness between the two agrees with the fixed Sentinel rule to within the 2021 IoU (~0.7), which would reopen the hectare calibration; or imagery at ≤ 2 m with a NIR band arrives for a winter date; or the hindcast's rank correlation with the Sentinel index falls below the wells' own (+0.71), which would mean the spread construction, not the index, is at fault.

### D-171 — `01_climate.csv` is the climate record; `03_regional_averages.csv` is a well-indexed frame that also carries climate, and its join is now outer

*2026-09-16*

(Martin, 2026-09-16, asked whether to fix at source, in the flood tools, or both: **"Both"**.) **Two changes and one rule.** 1. **`export_regional_averages()` joins the climate OUTER** (Script 03 ≥ 1.14.0). The frame is indexed on the cluster CENTROIDS, which exist only for months with a dipwell reading, so a left join dropped the climate of every unmeasured month. The file gains two rows whose cluster columns are NaN — which is what "no observed head that month" should look like. 2. **`_pflood_climate()` reads `INT_CLIMATE` (`01_climate.csv`)** for the actual monthly series (`warren_flood_prep` ≥ 1.40.0). Script 01 writes that file complete and it needs no well to exist. **Its climatology is clipped to the span of the well record** (`01_wells_all.csv`), because `01_climate.csv` begins in 1930 and averaging all of it would silently widen the climatology from ~21 years to ~96 and move phase 18's Mode C constants — which is not what this entry is for. 3. **The rule: `03_regional_averages.csv` is a WELL-INDEXED frame that also carries climate, and must not be read as a climate record.** Anything needing a complete monthly climate series reads `01_climate.csv`.

**Revisit if** the cluster centroids are ever exported separately from the climate, at which point the outer join has nothing to do and item 1 is moot; or Script 01's climate output changes its units or column names, which is what the conversion in `_pflood_climate` depends on; or a month arrives with a dipwell reading and no climate, the mirror image of this fault, which the outer join now admits and no gate yet refuses.

### D-172 — The dry end of phase 27's area gate has two sides: flooding nothing is a failure, not a pass

*2026-09-16*

(Martin, 2026-09-16, offered a symmetric band, a recall floor, or leaving it: **the symmetric band**.) **The dry end gains the missing lower bound**, `HINDCAST_AREA_FAIL_DRY_LOW` = 0.5, the same multiplier the wet end already uses. A mode that floods below half the dry vet on its own covered floor is REJECTED. **On the run of 2026-09-16 this rejects Mode C** (0.000 ha against a bar of 8.490 ha) and leaves Mode R passing (32.974 ha).

**Revisit if** a third vetted extent arrives at an intermediate wetness (D-170's own Revisit-if), which would let the band be set from three points rather than two; or the spread construction is replaced, at which point the band is being applied to a different object.

### D-173 — The two recording breaks are September 2011 and January 2017, they hold 46 % of all interpolation, and the published coefficients do not depend on them

*2026-09-16*

(Martin, 2026-09-16: *"run the exclude_interpolated refit"*, then *"write the D entry"*.) **Four things, three settled and one deferred.** 1. **The breaks are 2011-09 and 2017-01.** In the raw sheet the dated column for each round EXISTS and is EMPTY — `01/10/2011` and `01/02/2017`, zero wells in each — and Script 01 then INTERPOLATED the whole network: **53 and 74 wells** against a background of one to four elsewhere. Martin's count of two was right; this entry records which two. 2. **The canonical cluster coefficient table STANDS, unchanged.** The `exclude_interpolated=True` sensitivity that Methods Supplement §S.3 describes and states it does not run has now been run (`tools/interpolated_sensitivity.py`). Masking the two breaks and nothing else moves every coefficient by **under about 2 % of its own value** — β₁ +0.25 to +0.82 %, β₂ −0.38 to −2.11 %, β₃ +0.89 to +2.06 % — with the β₂ and β₃ rank orders unchanged and every sign preserved. **No published number is corrected by this entry.** 3. **The sensitivity is now a tool, not a paragraph.** It is kept as `tools/interpolated_sensitivity.py`, and it refuses to report unless its rebuilt centroids reproduce `03_regional_averages.csv` and its baseline β reproduce the committed `03_03_cluster_mechanistic_coefficients.csv` — measured at 2.2e-16 m and 1.3e-14 on the first run — so that a future session cannot quote it against the wrong baseline. 4. **DEFERRED, and owed: whether §S.1/§S.3 should NAME the two months.** Not decided here. The Supplement discloses the policy fully — `limit=1`, the provenance file, its totals, and that the canonical fit runs `exclude_interpolated=False` — but **127 of the 275 interpolated cells (46.2 %) are these two months**, and neither is named anywhere in the document corpus. That is a transparency question for Martin, not a correctness one, and the evidence for whatever sentence he wants is in `NRG_interpolated_sensitivity.csv`.

**Revisit if** a further network-wide interpolation appears, which would change the 46.2 % and reopen item 2; or the Methods Supplement leaves its phase-1 freeze (D-144), at which point item 4 can be settled in the ordinary refresh pass rather than as a reasoned exception; or Script 01's interpolation policy changes from `limit=1`, since both breaks are single months and a looser limit would fill different ground; or the two months are ever excluded from a PUBLISHED fit, which would make the table in `NRG_interpolated_sensitivity.csv` the new baseline rather than a sensitivity.

### D-174 — The nearest-hollow spread is retired as phase 27's spatial step and replaced by an interpolated water table; the recurrence, the vets and W94 as a line all stand

*2026-09-16*

**the narrowest of the three readings, and the construction is replaced rather than merely removed.** Settled with Martin, 2026-09-16, on the spec `NRG_spec_phase27_smooth_surface_2026-09-16.md`: *"if we can improve the mapping let's proceed."* 1. **Phase 24 part E's nearest-hollow spread is retired as the spatial step of the hindcast.** It survives in the code as `HINDCAST_SURFACE` = `tiled`, for the self-test and the record, and is not run by default. 2. **Phase 28 stays gated, not closed**, on comparison 2 of the surface that replaces it. The forecaster map layer waits on the same. 3. **Nothing else is retired.** Not the monthly recurrence and its well-level results (comparison 1: RMSE R 0.229 / C 0.366 m; modelled wet floor fraction against the observed share of wells at ground R +0.768 / C +0.630), not the two vetted extents, not the Sentinel index as an ordinal, and not W94 as a line.

**Revisit if** the interpolated surface also fails comparisons 2 and 3 — in which case the surface was never the problem, the spatial line closes on its own evidence rather than on a construction's, and reading 3 of the handover's three becomes the live question; or a vetted extent arrives at an intermediate wetness (D-170's own Revisit-if), which would let the area band be set from three points; or the hollow inventory is re-delineated, since 37.7 % of the 2021 vetted water lies outside every phase-6 hollow (D-169) and the control net is that inventory.

### D-175 — The tidal boundary reads the committed OSM coastline; `moad.kml` is retired as the site's boundary geometry

*2026-09-16*

**yes.** Martin, 2026-09-16: *"use coastline_hwm.geojson instead of moad.kml"*. `COAST_BOUNDARY_SOURCE` = `"coastline_hwm"` and `_estuary_control` reads `DATA_COASTLINE_HWM` — OpenStreetMap `natural=coastline` via Overpass, ODbL, extracted 2026-06-30, reprojected to EPSG:27700 and simplified to 5 m, **Malltraeth estuary excluded**. `moad.kml` stays reachable as `--coast-source moad` so the committed phase 13 figures can be reproduced, and is retired as the adopted geometry.

**Revisit if** the OSM coastline is re-extracted, or its MHW definition is found to drift against the OS MHW used for `dist_coast_m` (D-060 raised exactly that drift for the 1899 comparison), since the boundary would then be moving for a reason outside this decision; or a tide-gauge or piezometric record at the seaward margin becomes available, which would replace `z_b` with a measurement and make the line's exact position matter more than it does at 0 m AOD; or `ESTUARY_REACH_M` is changed, since the 130-against-68 comparison above is specific to 400 m.

### D-176 — The tidal boundary's names say what it is: `_estuary_control` and `ESTUARY_*` become `_tidal_control` and `TIDAL_*`

*2026-09-16*

**renamed throughout `tools/warren_flood_prep.py` (>= 1.42.0), with no behaviour change and one stated exception.** The prefix is **`TIDAL_`**, for two checkable reasons: `COAST_` is already a busy namespace in this project — `COAST_RETREAT_RATE`, `COAST_RETREAT_2005_2025_M`, `COAST_SHORE_LEVEL_M`, `COAST_ANCHOR`, `COAST_DUNE_OFFSET_M`, `COAST_EAST_CUT_E` — all of it about shoreline **retreat** and coastal geometry, and putting a boundary condition there would blur two different things (`COAST_SHORE_LEVEL_M` is already one character of confusion away from a boundary level); and `TIDAL_` was entirely unused, while *"the discharging foreshore is a tidal boundary … a constant-head sea boundary"* is Paper 1's own phrase for this object.

**Revisit if** the boundary ever genuinely includes an estuarine margin — the Braint or the Cefni — at which point `TIDAL_` still holds but the single-line description does not; or `src/` grows its own reference to this boundary, since the rename's safety here rests on the symbols being confined to one file.

### D-177 — The modelled flooded extent closes as a spatial product; the recurrence, the ordinal series and the vetted extents survive

*2026-09-16*

**the modelled flooded EXTENT closes as a spatial product.** Martin, 2026-09-16, having asked for and been given a recommendation: *"close the spatial line, write it up."* This is reading 3 of the three the 2026-09-16 handover set out, and it is the widest of them.

**Revisit if** a third vetted extent arrives at a wetness between the two (D-170's own Revisit-if) — **this is the live one**, since every dry-vet IoU above rests on a single date with 17 ha vetted across 262 ha of covered floor and is close enough to noise that it is the weakest part of the case; or multispectral or NIR imagery becomes available, which D-168 identified as dissolving the spectral failure that put 37.7 % of the water outside the hollows in the first place; or a control net is built that represents water outside mapped hollows, since that is the constraint rather than the interpolation; or a physically based groundwater model replaces the interpolation, which is a different undertaking and not a tuning of this one.

### D-178 — Flooded area is modelled as two Sentinel-2 NIR classes driven by the median well level — a whole-warren AREA model, hands-free; the vetted extents are its ground truth on meaning, not its calibration

*2026-09-16*

(Martin, 2026-09-16: "I think this is good enough"; "fit the model to the NIR dark and dark ring independent of my vets"; "I think we now have the model … let's write it up") **Yes, as an AREA model with two classes, and no more than that.** 1. **Classes.** On the phase 29 floor inside `warren.kml`, per scene, with B8 normalised by its own clear-floor median: **open water** = B8 ≤ `NIR_BLACK_RATIO` (0.5) × median; **wet floor** = 0.5 < B8 ≤ `NIR_DARK_RATIO` (0.8) × median; both scaled to the whole warren by the clear fraction. B8 alone maximises the black class; every blend with B4 or B11 lowers it. 2. **Curves.** Fitted on the 41 usable winter scenes 2016–2026 (haze gate 25 %/95 %; 2016-12-26 excluded as the 12° sun scene), level interpolated to the scene date from the bracketing month-end readings: **open water = 23.0·exp(4.42·h) ha** (ρ +0.81, σ ×/÷ 1.96); **wet floor = 55.5·exp(0.94·h) ha** (ρ +0.85, σ ×/÷ 1.15); h the median well level in metres, 0 at ground; fitted range −0.80 to +0.03. Wetting and drying limbs do not separate (drying 7 % below, wetting 2 % above the common curve). The parameters live in `working/updates/W94_27_wet_area_model.csv`, written by `sentinel_wet_floor.py --two-class`; quote from there, never from this entry. 3. **Drive.** The SSM's monthly median level (phase 27 recurrence) through the two equations, 2005-10 to 2026-03. Against the same curves on the observed level over 238 months: wet floor median ×0.96, 68 % range ×0.85–1.14 (Mode R); open water median ×0.84, ×0.47–1.87 — the open-water curve is steep, so a 0.1 m level error is 55 % of area. Both modes rank the winters against the Sentinel index at +0.75, the wells' own figure and D-170's bar. 4. **The map is an illustration, not a product (D-177 stands).** Each floor cell's switching level for each class is read off the scene stack (`W94_27_cell_thresholds.npz`), so a monthly rendering under the SSM level shows where Sentinel has seen the classes appear at that level. Totals agree with the curves mid-range and are coarse at both ends; sub-cell water is absent; thresholds are known to the scene spacing. 5. **What the vets are for.** `flood_extent_2021-03-24_vetted.kml` and `_2020-03-30_vetted.kml` enter no fit. They say what the classes mean: the vetted extent (surface water AND damp ground, D-170) lies between the two curves on both dates — 20 ha (2020) and 108 ha (2021) against 4 and 23 ha of open water and 36 and 56 ha of wet floor. Open water at 10 m is the pool core of a flood; the ring is shallow flooded and saturated sward; at the wet end Google Earth at 1.5 m sees about a third more water than both classes together.

**Revisit if** a third vetted extent falls outside the band between the two curves at its level; a refit on a later decade moves a parameter by more than its σ; the SSM's level skill changes (the curves inherit it); or a summer pair of curves is needed — the winter curves applied to summer months say what the water table would give, not what Sentinel sees.

### D-179 — The Sentinel wet-area line joins the pipeline as PHASE 18; its scenes are LISTED, not bundled

*2026-09-17*

(Martin, 2026-09-17: *"It should all be part of the pipeline. why hasnt it been included."*; *"we should list the sentinel inputs, others rerunning the analysis will have to pull their own copies from copernicus. building the film is an output step separate."*) **Yes — as a new PHASE 18, all display tier.** 1. **Steps.** `45_wet_area_model.py` fits the two curves from the committed scene series and runs phase 27's SSM level through them; `46_wet_area_feed.py` assembles the curves, the per-cell switching levels and the SSM history into `living/wet_area_model.json`; `47_hindcast_film.py` (the century film, renamed from Script 45 by the Stage-2 renumber so filenames ascend with run order) is a separate display/output step, on demand only (`--hindcast-film`). `total_registered` 54 → 57, `total_phases` 17 → 18. 2. **Inputs, listed not bundled.** The committed input of record is `data/sentinel/sentinel_scene_manifest.csv` — Copernicus scene identifiers plus derived-B8-array checksums — not the scenes. A re-runner pulls their own from Copernicus by STAC id and verifies against the committed derived series (`two_class_series.csv`). Five committed inputs live under `data/sentinel/` (series, cell thresholds, manifest, well_fit, hindcast_monthly) and are hashed by `input_provenance`. No registered step touches the network: the fit reads the committed series. 3. **Tier.** Display, not analytical (D-177: an illustration of the area model on the Sentinel grid, not a flood map), so `by_tier.analytical_toplevel` is unchanged at 43.

**Revisit if** the manifest + checksum reproduction is shown not to reproduce the fit from a clean Copernicus pull.

### D-180 — The wet-area validation is written up as report §4.8.5 and belongs to Paper 1; the GE-ordinal cross-check (RB-18) is not cited

*2026-09-17*

(Martin, 2026-09-17: *"I still think the sentinel analysis belongs with paper 1"*; *"drop rb18, if we include it then it needs to be in the pipeline"*) 1. **Report placement.** A new results subsection **§4.8.5 "Slack-floor wet area: an independent spatial check on the modelled water table"**, immediately after §4.8.4 (the Ellenberg-F vegetation cross-validation), carrying two figures: the area–level fit (Figure 47, `45_01`) and the SSM-through-curves reproduction (Figure 48, `45_02`, R² shown per class per mode). Mid-chapter placement was taken knowing it renumbers figures 47–78 → 49–80; executed by the W96/D-141 two-pass placeholder method (fresh `renumber_plan_wetarea.csv`; `repoint_refs` shifted 275 typed references, 0 left for review). 2. **Framing.** Led as the report's only SPATIAL, out-of-sample validation of the modelled water table — the wells (§3.4.2) validate it in time at points and the vegetation record (§4.8.4) against ecology at points, neither testing the wetted extent between the wells. Aggregate over the warren floor, not per-slack (D-168); warren only, forest excluded; an illustration, not a flood map (D-177). 3. **Paper.** Belongs to **Paper 1**, as the spatial validation of the water table (revising an earlier working assumption of Paper 2 / standalone); the same area curves may be reused for any management framing in Paper 2. 4. **RB-18 not cited.** The Google-Earth ordinal wetness series is NOT included: to be cited it would have to be registered and reproducible in the pipeline, which it is not (ordinal-only, n=14, GE imagery, unadopted). The Sentinel extent check (Figure 48) is the stronger, in-pipeline corroboration and stands alone.

**Revisit if** a per-slack (rather than aggregate) spatial validation becomes resolvable, or RB-18 is ever registered in the pipeline.

### D-181 — The record each analysis uses is STATED in its own methods section and gated — not tabulated in the report

*2026-09-21*

(Martin, 2026-09-21: *"B with a gate is better than A with a table renumber"*) **Option B.** Each methods section states the record its analysis uses, and `tools/record_basis_claims.csv` names, for every register row, the document, the section and the fragment of the statement that must be present; `record_basis_claims_lint` (check_all 1.16.0) fails when a fragment is gone, a register row has no claims row, or a claims row names a departed analysis. Analyses no document presents (the W94 working phases, Script 39's unpresented full-record series) are explicit `doc=none` rows with a reason, so silence is never the default. 21 sections already stated their basis; two clauses were added to report8 (§3.1.1 upstand sensitivity "each refitted on its comparison window"; §3.4.3 the atlas "fits nothing itself and interpolates the per-well store"); the §3.1.1 sentence names the register itself.

**Revisit if** the register grows past what a per-section statement can carry legibly, or the Methods Supplement's F.6 table is made generated and gated, in which case a report table could be generated from the same source.

### D-182 — The DEM-vs-DGPS elevation check is withdrawn; report8 §3.1.2 states the ground rule and the survey's provenance

*2026-09-21*

(Martin, 2026-09-21: *"withdraw the comparison and state the ground rule plainly, the dgps survey was done by myself, and curreli in 2010"*) The comparison is **withdrawn**. In `data/well_metadata.csv` the recorded DEM elevation equals the DGPS elevation plus the upstand at 75 of the 77 DGPS-source wells, and `Pipe_Top_Elev` equals the recorded DEM elevation, so "DGPS minus DEM" was minus the upstand (r = −0.77 across the 81), its RMSE was the RMS upstand, and the three "outliers" were the two tallest upstands (CEH2 0.71 m, NW2 0.59 m) and L1. The metadata holds no LiDAR sample at a surveyed well that is independent of the survey, so there is nothing to compare. §3.1.2 now states the ground rule — differential-GPS survey (the author and Curreli, 2010) at 78 wells, LiDAR DTM at 21, the source recorded per well by Script 01, pipe top = ground + measured upstand — and quotes NRW's stated DTM accuracy (±0.15 m RMSE) for the LiDAR-derived elevations. Script 01 1.19.0 emits only the ground-source counts (`elev_n_dgps`/`elev_n_lidar`/`elev_n_total`); `DGPS_DEM_OUTLIER_M` is retired from config.

**Revisit if** the origin of `DEM_Ground_Elev` at the surveyed wells is established, or an independent DTM sample at those wells (from the product the column came from) is produced — then a genuine accuracy check can be written and emitted.

### D-183 — Figure 1 maps the active network — 89 measuring points, the scrape polygons kept

*2026-09-21*

(Martin, 2026-09-20/21: *"the map option a, unless we are including the other 9 in the spatial analysis, exclude L4, I think I do need the scraping polygons, as otherwise they aren't mapped"*) **Option (a): the active network only.** Script 12 1.8.0 plots the reference and extended columns of `01_wells_reference/extended.csv` plus the lake gauge from `well_metadata.csv` — 89 points; L4 and the nine short-record dipwells that enter no spatial analysis are dropped (`located_points_not_shown` = 10, emitted); the scrape KMLs stay because Figure 1 is their only map. report7 §2 was rewritten to the emitted counts (`site_overview_points_plotted`) and the abstract names WMC3.

**Revisit if** any of the nine short-record dipwells or L4 enters a spatial analysis — then they return to the map and the count follows the emission.

### D-184 — The study area is Martin's `hydrological study area.kml` — 845.6 ha, quoted from Script 12; 1,172 ha and 720 ha are retired as bounding boxes

*2026-09-21*

(Martin, 2026-09-20: *"lets research this, it conflicts with the 1300ha in report 6"* → ruling on 2026-09-20/21: 1,172 → 850 "measured", 3.0 → 3.5, 3.3/2.2 measured, 700 → Stratford 2007) The study area is the polygon Martin drew, committed as `data/geo/hydrological study area.kml` with a `GEO_PROVENANCE.md` row. Script 12 1.8.0 reads it and emits `study_area_ha` (845.6, planar OSGB), `study_area_envelope_e/n_km` (4.29 × 3.53) and `network_envelope_e/n_km` (3.05 × 2.13) to `12_report_numbers.csv`; report7 §2 quotes those (846 ha; 4.3 × 3.5 km; network 3.0 × 2.1 km). The ~700 ha of dune slack and the ~1,300 ha of blown sand are literature figures and cite Stratford et al. (2007). The Sentinel wet-area analysis's 306.97 ha slack-floor mask is a different quantity and is emitted under its own name (`floor_mask_area_ha`, Script 45 1.3.0) after the number-ledger collision check found both under `study_area_ha`.

**Revisit if** the polygon is redrawn (the number follows Script 12), or a published NRW study-area figure is adopted instead.

### D-185 — The report never points at the Methods Supplement; the Supplement keeps the detail, the report names the script or its own section, and the Supplementary Material may carry Supplement material where the report needs a citable home

*2026-09-21*

(Martin, 2026-09-21: *"we dont cite the methods supplement. this is in the project rules"*; *"remove the methods supplement pointers — the only way around is to place references to these in the supplementary methods instead, they would still need to be included in the supplementary methods"*; *"Supplementary methods can include the methods supplement material, the purpose of the methods sup is to give greater detail"*) All 22 pointers are out of the report (reasons 21g, 21r): each names the script or a report section instead, and where the report had relied on the Supplement for a definition it now carries the sentence itself (§3.4.1 gains Model B, so report10 §5.7.5 has something to point at). The two bibliographic mentions in report15 stay — they cite the document, they do not send a reader into it. The **Methods Supplement keeps every method at full detail**; the **Supplementary Material may carry Supplement material** where the report needs a citable home for it; the report may cite Supplementary Notes. `xref_lint` (check_all 1.14.0) fails on any Supplement pointer in a report chapter; `tools/xref_allow.csv` lists the two bibliographic mentions; the Supplement's 128 self-references by chapter are counted, advisory.

**Revisit if** the Methods Supplement becomes a published companion with stable section numbers that a journal expects to be cited — then the rule is re-argued, not quietly relaxed.

### D-186 — The interpolated surfaces are described as the code draws them — piecewise-linear (Delaunay) — and the code is not changed; the five genuine IDW routines keep their wording

*2026-09-21*

(Martin, 2026-09-21: *"re the plotting reword rather than change code"*) **Reword.** Every passage was traced to the function that drew its figure (rule-gate matrix R54; reason 21p): 26 passages that described `add_idw_surface`/`idw_surface` output now say "piecewise-linear (Delaunay) interpolation"; the five that are inverse-distance weighted — Script 20 `plot_msl5_change` (power 2, one-cell Gaussian), Script 32 (`config.DIFF_IDW_POWER`), the Script 19 viewer (power 1, eight neighbours) — keep their wording; Figures 50a/b are marker maps with no interpolated surface and their captions say so; Figure 65's claimed power and blur, which its function never applies, are removed. `retired_phrases` RP-13 (advisory) flags any new "IDW"/"inverse-distance" for a check against the producing function. Paper 1's three and Paper 2's three wordings wait for the papers' pass (T-49). Two passages describe code that does not exist at all — report8 §3.9.2's transmissivity/Dirichlet model with `b` "IDW-interpolated from four borehole constraints" and Figure 54's "IDW aquifer thickness surface" (config: `DRAWDOWN_B_M` is a single assumed scalar, no borehole logs) — and are **T-50/T-51**, not reworded.

**Revisit if** `add_idw_surface` is ever changed to true inverse-distance weighting (then the wording follows the code again, and RP-13 flips), or T-50/T-51 establish that the PDE passage describes an analysis that was run and should be reinstated.

### D-187 — The EWI bootstrap prediction interval is deleted from the Methods Supplement; the calibration RMSE is the stated precision

*2026-09-21*

(Martin, 2026-09-21: *"check the changelogs and decision logs for why this might have been dropped. I think best delete if no mention found"*) Nothing found; **deleted** (MS v2_0_12, reason 21q). The paragraph now says the calibration fit is carried as its slope, intercept, n, r, R² and RMSE (`ewi_msl5_*` keys of `26_report_numbers.csv`), that the RMSE is the precision to quote for an EWI-predicted MSL5 within the open-dune scope, that a well outside that scope is an extrapolation with no stated precision, and that no per-well prediction interval is computed. The two output-table rows and the Tool C sentence that echoed the interval were corrected with it.

**Revisit if** a per-well EWI precision is wanted downstream (the forecaster, Paper 1) — then Script 26 computes and emits one, registered, before any document mentions it.

### D-188 — The abstract compares forestry scenarios with climate projections as comparable magnitudes — neither is read as negligible against the other

*2026-09-21*

(reworded 2026-09-20 under ruling 2a, flagged for confirmation; Martin, 2026-09-21: *"the 2a wording is confirmed"*) The abstract reads: *"The forestry-scenario magnitudes are comparable to the projected climate-driven changes at the same clusters (UKCP18 at C4: −6.2 mm w.e./month by the 2050s, −10.9 mm by the 2080s), so neither canopy management nor climate trajectory can be read as negligible against the other at this site."* The forestry figures are Script 19's annual `19_scenario_summary` row (`we_mean_mm`, season = annual); the climate figures are `09b_04_scenario_comparison`'s UKCP18 annual rows at C4; both are registered and drift-checked. The 09b summer bookends are not set against annual forestry figures anywhere in the report.

**Revisit if** the UKCP18 projection rows or the Script 19 annual scenarios move by more than the quoted precision on a rerun (cite_check will show it), or a projection scenario other than RCP8.5 is adopted as the report's climate reference.

### D-189 — Spring is the readings dated March to May — the bucketed frame's months 2-4 — for every spring quantity in the pipeline

*2026-09-21*

(Martin, 2026-09-21: *"do (b)"* … *"B ii"*) `MSL_SPRING_MONTHS = (2, 3, 4)` — the readings dated March to May — for EVERY consumer of the constant: MSL5 (Scripts 26, 26b, 26c, 19's ΔMSL5 row, the living MSL5 feed via `living/msl_common.py` and `living/newborough_report.py`), the spring transfer functions (11, 14) and the spring-mean robustness analyses (09c/10d/10l via `clearfell_common`, 25, 32, 33, 35, 36, 38, `envelope_metric`). One meaning of spring, the literature's. Curreli et al. (2013) checked (`literature/curreli.pdf`): monthly manual readings, "averages for spring months (March, April, May and June)" — labelled by date, the same convention. Every spring quantity regenerates on the next full run; the documents' spring numbers are refreshed from the committed CSVs afterwards, and "March–May" in prose stays true by reading date while any "end-of-March to end-of-May levels" wording is stale. The reproduction claim leaves the abstract (it was never an independent check); §4.8.3 states what the comparison is, and Supplementary Table S7.2 tabulates the per-quadrat datum offsets so a level here can be set against a quadrat-referenced one.

**Revisit if** Script 01's bucketing convention changes (the month labels move with it, and this tuple must move back); a later vegetation study at the site publishes spring levels under end-of-month labelling; or Curreli's thresholds are shown to rest on a spring definition other than reading-dated months — note her SD15b/SD16 values (−0.61, −0.98 m) are 4-year averages of the annual MINIMUM (her Table 4), which the report applies to summer minima correctly and to MSL5 in §4.8.3 by extension (see the follow-up finding of 2026-09-21).

### D-190 — The Curreli SD15b/SD16 values are applied to the quantity they are means of — the rolling annual minimum — and not to MSL5

*2026-09-21*

(Martin, 2026-09-21: *"rebuild Table 20 and Fig 44 on the annual minimum"*; window: *"Should we do both, does 5 yrs refine?"* → both computed, four presented.) Script 26 (1.13.0) computes the per-well annual minimum over the same hydrological year as MSL (`MSL_HYDRO_YEAR_START_MONTH`), admitted only when every `SUMMER_MINIMUM_MONTHS` month is in the QC record and the well reports the year's closing May level, and rolls it over `config.CURRELI_MIN_WINDOW_YEARS` = 4 (Curreli's own averaging period) with every year required, as MSL5's window is. The thresholds are counted on that series only (`26_curreli_min_cluster_threshold_summary.csv`, Table 20's source); the cluster-mean MSL5 at the same window-end rides along as a reference column with no threshold count. Each length in `CURRELI_MIN_WINDOW_SENSITIVITY_YEARS` (5) is emitted in the same files. Figure 44 becomes two panels (Script 26c 1.2.0): (a) MSL5 with no threshold lines, (b) the four-year mean annual minimum against SD15b/SD16 with the SD16 zone shaded. `MSL5_EXCLUDED_WELLS` is not applied to the minimum series: D-146 scopes it to the MSL5 analysis, and an observed trough is not an SSM product. Table 20's columns: cluster, n wells, MSL5, four-year mean annual minimum, window-ends below SD15b, below SD16.

**Revisit if** a threshold for MSL, or for the five-year MSL, is published for these communities (van Willegen's stated next step) — then MSL5 gets its own reference values and Figure 44(a) its own lines; or Curreli's Table 4 is shown to be something other than four-year means of the annual minimum; or `SUMMER_MINIMUM_MONTHS` changes (the admission rule follows it).

### D-191 — When the pipeline moves a finding, the report's conclusion moves with it — no claim is preserved by wording

*2026-09-22*

(Martin, 2026-09-22: *"If the pipeline says the numbers have changed, then the report has to change to match the conclusions."*) The conclusions follow the committed outputs. The driver-footing passages now read as a bounded confirmation — each driver is separable from zero in the window where it acts, at a scale consistent with unity, without its amplitude resolved; the common-mode intercept remains the larger term in every window. The transect passages will state the decomposition the committed rows give once Script 38 1.7.0's emits (the two anchors' absolute slopes, the leave-one-out range) are run on the L14, and Scripts 32 and 33's new cluster summaries do the same for §4.12. No sentence is kept because it was the earlier finding.

**Revisit if** a later run moves either finding back — the passages follow the file again, in the same way; or a claim is shown to rest on a quantity the pipeline does not emit, in which case the emit is added first (as here for Scripts 32, 33 and 38) and the sentence waits for the committed value.

### D-192 — Per-well recession constants at slow wells are reported on the full record; the comparison window stays for ranking and the atlas

*2026-09-24*

(Martin, 2026-09-24: *"Agree t½ at slow wells go to the full record."*) The split is by what the analysis is for. Quantities that COMPARE or RANK wells — the coefficient atlas (RB-05), the SSM-vs-TLM benchmark (RB-06), the per-well coefficient tables and any pooled or ranked statistic — stay on the comparison window, as D-002 set. Quantities that ask what a well's OWN recession is — t½ = ln(2)/β₃ per well, the identifiability diagnostics, the drawdown reach that consumes a per-well β₃ — are reported on the full record, named as such, with the window value beside it where the document already shows one. The first consumers are §4.9.3 and Figure 53; `record_basis.csv` RB-04 splits into RB-04 (window; comparison) and RB-04b (full record; recession constants).

**Revisit if** an analysis needs per-well t½ ranked across wells — then it uses the window, and says so; or Script 48's identifiability rule is changed, which moves which wells the full-record value is defensible at.

### D-193 — Chapter 4 reports and Chapter 5 interprets: the register is a property of the section, and a result that lives only in the Discussion moves to Results

*2026-09-24*

(Martin, 2026-09-24: *"4.10.3 reads largely as discussion. we need to have a results or discussion prose check too"*; then *"go ahead with all of the proposed edits"*.) A Chapter 4 paragraph states what was measured, fitted, counted or rendered — the number, its sign and uncertainty, what a figure shows, which method produced it — and points ("Section 5.n.m") to where it is read; mechanism, driver-weighing, implication, literature and alternative readings are Chapter 5's. The rule is applied by move, not by deletion: an argument found in §4 goes to the §5 subsection that owns it, transferred where §5 did not already carry it (the C5 anomaly's three candidates to §5.7.2, the far-field constant to §5.7.7, the transect's meaning to §5.7.3, the propagation bound to §5.4.3, the C3 gradient's single control to §5.1.1); a result found only in §5 goes to §4 — the hindcasts into a new §4.14 (with the Ranwell figure), the C4 diagnostic into §4.2.2 with its numbers re-read from Script 30, the crossing year and its figure into §4.8.1/§4.8.3, the footing table into §4.12.1 as Table 25 — and §5 keeps a pointer and its reading. A caveat that bounds a number, a statement of method choice and a pointer to §5 are not interpretation and stay.

**Revisit if** a further pass finds the pointer form leaves a §4 subsection unreadable without §5 — then the section is restructured, not the rule; or a journal's format requires combined Results and Discussion, in which case the split is undone per paper and the report keeps it.

### D-194 — The Methods Supplement and the Supplementary Material are part of the report: the same gates, the same ledgers; papers and summaries wait for the report

*2026-09-25*

(Martin, 2026-09-25: *"the methods supplement and the supplementary methods should also be gated and the values, cross references stored in a ledger just like the report, in fact they should have the same checks, as they are part of the report itself as well as the pipeline docs. Papers and summaries are on hold till the report is finalized"*.) The MS and SM are report documents. Every content gate and ledger that covers the report chapters covers them: values (citation index at the report's confirmed standard), cross-references (their own tables, figures, notes and chapters, and their references into the report), tables (generated where a CSV exists), captions and sources, and the proof. The papers (T-49) and the academic summaries (T-83) are on hold until the report — chapters, MS and SM — is final.

**Revisit if** the MS or SM is split out of the report as a separately published pipeline manual — then the pipeline-documentation half may carry lighter gates, but every number either document states still traces.

### D-195 — A monthly change is one calendar month: the well table is put on the calendar, the bridge fills only lone interior months, and every difference is taken on the calendar

*2026-09-25*

(Martin, 2026-09-25: *"yes as it has to be right"*; *"please build"*.) - Script 01 reindexes the bucketed wells to the complete monthly calendar before cleaning, so a month without a visit is a row. - `clean_well_series` bridges only an interior run of at most `limit` (1) months, with a reading on both sides. - `build_ssm_frame` and every script that differences on its own take the shift on the calendar and drop incomplete months afterwards, so a change across a gap is dropped, never read as one month. - `tools/month_step_lint.py` gates all three in check_all. - Record-length admission (`MIN_RECORD_MONTHS`) keeps counting bridged months as it always has (Martin, 2026-09-25: "Count bridged months"). FE4 and LIS1 then reach exactly 100 months (98 and 99 measured) and enter `01_wells_clean.csv`; the reference and extended networks are unchanged (66 + 22).

**Revisit if** the model moves to a sub-monthly or irregular time step, or the fieldwork convention changes so that one visit can represent more than one month.

### D-196 — The k = 5 partition after D-195: C1 7 · C2 19 · C3 26 · C4 9 · C5 5

*2026-09-25 · **superseded***

(Martin, 2026-09-25: "Accept the new partition".) Membership follows the method on the corrected data. The counts are C1 Lake Edge 7, C2 Dune 19, C3 Western Residual 26, C4 Main Forest 9 and C5 Coastal Forest 5, which is still 66. IDs, labels and colours still come only from `config.py`.

**Revisit if** a later correction to the well record moves membership again, or the five wells' stability is shown to reflect a data defect rather than a genuine boundary position.

### D-197 — After D-195/D-196 the coastal gradient explains about half of C5's decline, and the open-dune residual is not shown to be uniform: the text reports the result as it stands

*2026-09-25*

(Martin, 2026-09-25: "Report as it now stands".) The documents say that the coastal gradient is the largest single contributor to C5's decline, accounting for about half of it (−17.6 mm/yr unexplained), and that the attribution is sensitive to cluster composition. The pre-D-196 figure (−0.7 mm/yr left) is stated as that. The two other candidate mechanisms "retain room for a quantitative role at C5" instead of being "left no separate role". The −11.0 mm/yr open-dune mean is still carried by Script 37b as the unexplained site-wide term, but it is carried as uniform by assumption, with its 7.0 mm/yr spread stated. The claim that the decomposition establishes spatial uniformity is withdrawn.

**Revisit if** extended-well cluster assignment in Script 25 is changed, e.g. restricted to reference wells, or C5's basis gains or loses a well; or a composition-robust basis replaces the balanced annual mean.

### D-198 — The β₁ decline is network-wide in the mean but is not shown to be independent of management: the Climate Control tier no longer carries it

*2026-09-25*

(Martin, 2026-09-25: "Report as it now stands".) The network-mean decline is reported as observed. The Climate Control tier is reported as not showing it. "Site-wide" and "independent of management" are softened to "network-wide in the mean" and "consistent with, but not shown to be, a site-wide trend". The decline stays a candidate mechanism for the summer-minimum deterioration. It is no longer "the strongest candidate", and it is no longer the reason clearfell does not improve summer minima. That reason is now the observation itself: felled and unfelled summer minima track each other, and the Jun–Sep step is −1 mm, p = 0.99.

**Revisit if** a longer post-felling record, or a refit that does not depend on the era split, restores a Climate Control decline; or the NW6/NW7 behaviour is traced to a data defect.

### D-199 — Figure 55 (aquifer diagnostic synthesis) is dropped from the report and is not to be used in Paper 1

*2026-09-25*

(Martin, 2026-09-25: "drop fig 55"; "make a note not to include fig 55 in paper 1".) The figure, its §4.9.3 paragraph, the §5.1 paragraph, the Conclusion 1 sentence and the report8 methods paragraph are removed, and the report8 heading becomes "Drainage Timescales". Figures 56–83 become 55–82 (`tools/renumber_plan_drop55.csv`). Script 18 still draws the figure as a diagnostic output. The Methods Supplement says the report does not use it. Paper 1 (on hold, D-194) must not carry it as Figure 15, nor carry the "third, fully independent diagnostic" sentence that cites it.

**Revisit if** a diagnostic independent of the clustering inputs (not β₃ and not a TLM-relative skill) separates the centroids; Script 18 would then need a spec for a replacement figure.

### D-200 — No off-site scraping drawdown is resolved at WMC3: the raw era steps are within the gap's month-to-month variability

*2026-09-25*

(Martin, 2026-09-25: "I approve the fig 30 edits and the number updates".) No. Script 10m 1.3.0 gives each era step a Newey-West SE (12 lags, eras in quadrature), t and a moving-break placebo share. On the committed record: 2015 −46 ± 63 mm (t −0.73, placebo 0.73), clearfell +40 ± 57 (t 0.70, 0.78), 2023 −53 ± 68 (t −0.78, 0.65). The 2015 step also depends on a baseline set by the 2010–2012 excursion. WMC3's climate-corrected scraping-era step on the whole-array map (10b) is within the array's spread (−106 mm now, −46 before, when it equalled the array median). The report now states that no off-site level effect of scraping is resolved, in agreement with the Δβ₃ null. The neighbour drawdown of the drain-cone model stays a modelled scenario that the record can neither confirm nor exclude. The ANCOVA scraping covariate is kept, on the CEH36 level shift and as a precaution. The 10m legend label "C4 Impact well" is corrected: WMC3 is in C3.

**Revisit if** a longer post-2023 record, or a climate-corrected single-well test at WMC3, gives a step clearly outside its variability; or a second long-record uphill well comes into the design.

### D-201 — The SD15b winter threshold is Curreli's community-mean winter maximum, 0.21 m above ground

*2026-09-26*

(Martin, 2026-09-26: "use a".) SD15b_WINTER = -0.21 (depth convention, so 0.21 m ABOVE ground): Curreli et al. 2013 Table 4, SD15b core (n = 15) average maximum water level +0.21 m (range +0.12 to +0.29). SD15b_REC (0.75) and SD16_REC (1.20) are kept and labelled as project assumptions: each threshold plus a single-scrape excavation depth (0.14 / 0.22 m). All six Curreli-family constants now carry a source line (T-62).

**Consequence.** On the reference network no well's mean winter maximum reaches +0.21 m (before the run: 0 of 66; 11 reach the surface, 25 reached the old -0.10 m). The report's winter statement changes from "25 wells meet the SD15b flooding threshold" to "no well reaches the wet-slack winter regime". Curreli measured at quadrats on slack floors and some dipwells sit off the floor; the summer thresholds carry the same caveat. P_flood is unaffected: its target is the ground surface (0 m), not SD15b.

**Revisit if** the NVC class of each permanent quadrat (T-63) gives a Newborough-specific wet-slack winter level; or a well-by-well slack-floor datum (T-71) shows the dipwell ground surface is not the slack floor the threshold refers to.

### D-202 — Script 14's cluster series is a fixed-effects centroid; trends are reported on the full record with a 2011 robustness basis

*2026-09-26*

(Martin, 2026-09-26: "lets use iii", "i do".) Script 14 1.8.0 builds each cluster's monthly series as a two-way fixed-effects centroid from the reference wells (h = a_w + g_t; series g_t + mean a_w), so a late-joining well moves nothing, and takes every extreme, trend and exceedance count from it. The full record is the primary basis; every trend is repeated from hydrological year 2011 (config.EXTREMES_ROBUSTNESS_START, the clearfell_common PRE_FELL_START precedent). A half-membership rule for the exceedance counts was built and withdrawn unrun: the fixed-effects series removes the same artefact without dropping years.

**Consequence.** Summer-minimum declines hold on the full record (C1 −11.5, C2 −14.3, C5 −29.1 mm/yr) and C3's becomes significant (−17.5, p 0.027); from 2011 no cluster declines, so the drying is concentrated in the early record. C5's winter decline falls to p 0.056 and its spring decline to p 0.067 (was 0.021). C5's 2006/07 winter maximum is +0.120 m, and no C5 winter reaches the SD15b level.

**Revisit if** another consumer of a plain cluster mean shows a result the fixed-effects series does not carry.

### D-203 — The study area is drawn on the DEM's catchments, with the hand-drawn line kept only where the DEM cannot decide

*2026-09-27*

(Martin, 2026-09-27: "northern edge follow the ridge crest…", "the east side should follow the river channel", "west end use my hand drawn line. I then approve it".) `data/geo/study_area.geojson`, written by `tools/make_study_area.py`, 864.764 ha. North: the ridge-crest divides of the GRASS single-flow surface basins of 40 ha and over, the north-west basin excluded. East: the river channel, the single-flow path from where the ridge-foot drain meets the northern divide, down into the estuary. South-east: the hand-drawn edge, unchanged. South-west: the Caernarfon Bay HWM. West: the hand-drawn line west of 240,200 E, where the western basin runs into the DEM's edge.

**Consequence.** the area is reproducible from committed inputs (`--check` rebuilds it to 0.000 m²). No script reads it yet: Script 12 and the E27 study-area emission still read the hand-drawn KML, so no reported figure moves until that switch is made and reviewed.

**Revisit if** a wider DEM becomes available (the west edge and the inland reach of the north-east basin are then decidable), or the DEM or HWM line is replaced (`make_study_area --check` fails).

### D-204 — The site mask outline is one committed polygon, served to every consumer by one loader

*2026-09-27*

(Martin, 2026-09-27: "lets do spec B", "go ahead with spec B".) `tools/make_site_outline.py` writes the exact union as `data/geo/site_outline.geojson`; `map_utils.load_site_outline()` serves it; map_utils, 11b, 19, 20, 40, 41 and 45 read it and keep their own buffer or simplify; 18's unused imports go. `site_boundary.kml` stays the source (not renamed, D-082). `make_site_outline --check` gates in check_all.

**Consequence.** verified old code against new (spec NRG_spec_site_outline_B): map_utils mask identical on a 5 m grid; 19, 20, 41, 45 geometry identical. 11b now masks with the union, not the largest piece's exterior: 2 more cells inside on a 5 m grid. Script 40's inland reference is the outline's true centroid (was the vertex mean of the raster pieces, 61 m away): every 40 CSV byte-identical except the synthetic translation-anchor self-test row (36.969 → 36.970 m recovered of 37.5 m); the D-060 rows and 40_report_numbers are unchanged.

**Revisit if** `site_boundary.kml` is replaced or redrawn (the gate fails until the outline is rebuilt), or a consumer needs the raster pieces themselves rather than the outline.

### D-205 — The flow maps' water table is kriged from the dipwells, with the sea, the river, the lake and the ridge well as tested boundaries; Sentinel wetness is a check

*2026-09-27*

(Martin, 2026-09-27: spec C signed off; "yes please do" to ordinary kriging and the observed-ground physical test; "the ridge should also mark a water table margin"; "fix the eastern boundary to the river elevation"; "extend the water level of the lake"; "keep as is"; "build the shadow flag".) Script 49 (standalone): the water table by kriging, drift chosen by leave-one-well-out and a physical test on Sentinel-observed ground (ordinary kriging selected); sea anchors on the HWM at a coastal head fitted to the coastal wells in [mean tide level, MHW] (NP201B-26); landward boundary parts each kept only if leave-one-out at the wells within SLACK_FLOW_BOUNDARY_TEST_M is not worse beyond the tie: river at channel elevation, Llyn Rhos-Ddu at its gauged level, the ridge well CEH12 at its measured depth — all kept; a ridge line along the D-203 divide at CEH12's depth — dropped. Radial transects from the highest wet-state dipwell; coast-normal transects where wells support them. A Sentinel cell is tested only with a dipwell within SLACK_FLOW_WELL_SUPPORT_M; over-threshold cells are explained, in order, as terrain shadow at the lowest-sun winter scene, reached by the nearest well, or floor edge; the rest are "perched".

**Consequence.** outputs/49_slack_flow/ (numbers in 49_report_numbers.csv; boundary test 49_13; coastal check 49_09-49_11). The south-west coastal wells' seasonal range grows with distance from the sea with ground height partialled out, so the sea, not the foredune, sets their level; the shoreline head itself is not identified by the network and nothing is extrapolated to it. For D-178: low winter sun makes north-facing dune faces read wet, which biases switching levels there; recorded here, Script 45 unchanged.

**Revisit if** a well is installed within 500 m of the east coast or on the ridge foot (the unconstrained strip and the ridge line become testable); a drift passes the physical test with a lower leave-one-out error; or the lake or river boundary fails its test on a rerun.

### D-206 — Maps of per-well statistics use one piecewise-linear surface; a statistic with no spatial skill is drawn as wells alone

*2026-09-28*

- Martin's rulings during the proofread, 2026-09-28: "Keep the linear surface as the house method"; the four no-skill maps drawn as markers only; "Move Script 32 … to the shared linear surface". - The consistency Martin asked for: one method for every per-well statistic, justified by a test, not by habit. - Every map of a per-well statistic uses `map_utils.interpolate_surface`: piecewise-linear over the Delaunay triangulation, filled from the nearest well up to 100 m beyond the hull. It is called directly or through `add_idw_surface`. - A statistic on which no interpolator predicts a left-out well better than the network mean is drawn as wells alone. That covers the scrape step maps (10b), the Script 37 residual map, the water-balance residual map (Script 20) and the R² map (07). - Water levels stay under D-205. - The depth maps (summer minima, winter maxima, MSL5, dry-spring depth) keep their present linear depth surface with the ridge mask. Martin rejected the level-minus-DEM preview for now: "areas are showing wet which shouldnt esp in the forest. I prefer how it was".

**Consequence.** - map_utils 1.9.0 (interpolate_surface); Script 32 1.9.0; Script 20 1.55.0; Scripts 07 1.5.0, 10b 1.8.0 and 37 3.8.0 (wells alone). - The inline IDW routines are gone from Scripts 20 and 32. Script 33's `idw()` and `linear_surface()` are dead code, and its maps already use add_idw_surface. - Captions that describe a removed surface need rewording: report9 Figures 54(a) and 66, and the 10b, 20-residual and 37 captions. - The level-minus-DEM work (water_table.depth_surface 1.2.0, tools/depth_map_preview.py, spec NRG_spec_depth_maps_level_minus_dem_2026-09-28) is kept as an additive, unused function. At the wells the LiDAR DEM sits a median 0.23 m above the pipeline's well ground, and kriging drifts to the mean where there are no wells (the western forest). Both would have to be solved first.

**Revisit if** - a denser network gives a no-skill statistic a positive leave-one-out skill; - kriging beats linear by more than 0.1 on a mapped statistic; - the DEM offset at the wells is resolved and the depth-map preview no longer shows unsupported wet ground.

### D-207 — Van Willegen's T41 is the four transect wells, and the MSL hydrological year is bucketed May to April — the readings dated June to May

*2026-09-28*

(Martin, 2026-09-28: "yes please do" — the four wells as van Willegen wells; "match the hydrological year".) `config.VW_QUADRAT_WELLS` holds all four T41 wells (20 wells for 17 stations) and `VW_LOCATION_ONLY_WELLS` is empty. `config.MSL_HYDRO_YEAR_START_MONTH` = 5 in the bucketed frame; calendar dates map through `MSL_HYDRO_YEAR_START_MONTH_DATED`. Script 11's spring MSL transfer function (Section 5) groups on the same year, and its winter-to-spring climate window runs October to April, not May (Martin, 2026-09-28: "oct to Apr"): spring closes with the reading dated 1 May, the bucketed April level, so May's rain and PET fell after the response they were fitted to explain (Script 11 1.4.0).

**Revisit if** Script 01's bucketing convention changes (as D-189); or a van Willegen update redefines T41 as a single piezometer.

### D-208 — The slack floors are set against the water table as depths below each floor; the inland baseline is the open dune beyond the coastal reach, and the coastal excess is set against the linear-capped retreat response

*2026-09-29*

(Martin, 2026-09-29: "1- a, 2 -median, 3 both, 5- yes a figure, 6 - no dispute".) Script 44 **1.4.0** Q4 writes `44_09_slack_floor_datum.csv`: per classified reference well the floor (`01_locations ground_elev_m`) and the depths below it of the full-record mean, the D-189/D-207 spring level and the annual minimum (Script 26, medians over valid hydrological years); the inland baseline is the **median over `config.SLACK_FLOOR_BASELINE_CLUSTERS` = C1, C2, C3 at or beyond the Script 25 reach L** (L read from the fit, never typed), with its MAD; the excess is depth minus baseline; the retreat expectation is **modelled** — Script 20 `coastal_h0_per_metre` × Script 40's 1899–2026 frontage-median retreat × max(1 − d/L, 0), the same linear-capped form as Q2's coastal expectation — and the exponential form is written as `retreat_expectation_exp_sensitivity_m`, flagged, and **quoted nowhere**. The implied retreat inverts the capped form inside L, is NaN beyond it, and carries its ill-conditioning as `implied_retreat_sigma_m` (baseline MAD over the response). Ranwell's sites carry his own floor, recovered as level + depth from the digitised readings, and the 1951–53 depths below it; each site with a headline well carries the floor-to-floor depth change. Figure `44_09_slack_floor_datum.png`. Nothing already emitted moves. Text reaches the report only through Martin's ruling on the drafted Discussion paragraph (D-144, D-194); the forest wells' excess is written but not interpreted (T-72).

**Revisit if** Script 25's headline fit changes form or `RANWELL_COASTAL_FIT` moves; a pre-planting floor survey or a measured floor-lowering rate surfaces; or Script 40 yields per-normal retreat opposite each well, which replaces the frontage median.

### D-209 — The forest floors' excess is measured against the modelled canopy drawdown, the felling history, the one drainage channel and the floor relief; it is written as a table, and its cause is ruled on before any text

*2026-09-29*

(Martin, 2026-09-29: "there is only one channel … follows the road from the village to the carpark … between ceh14 and ceh 13, well a bit beyond"; "no preplanting maps"; "some parts were ploughed, near ceh 2 and ceh 16"; "script 44 yes a figure".) Script 44 **1.6.0** Q5 writes `44_10_forest_floor_excess.csv`, one row per reference well flagged `in_forest`: the 44_09 excess and residual after the modelled retreat response; the modelled canopy drawdown at the well (Script 20 `dd_mm`, `config.DRAWDOWN_H0_MM` inside the forest) and the ratio; the felling group (`canopy_history.csv`) and the ground preparation Martin recorded (`data/forest_ground_prep.csv`: CEH2 and CEH16 ploughed); the distance to the channel `config.FOREST_CHANNEL_LINES` = Features.kml "Line 23" and the channel bed's height above the well's floor; the floor's microrelief within `FLOOR_RELIEF_RADIUS_M`; and the mean head against the `HEAD_DEM_HEADLINE_SMOOTHING_M`-smoothed ground, **written for the record and stated not to resolve** (open-dune scatter on that quantity is 0.4–1.4 m). Figure `44_10_forest_floor_excess.png` (residual by felling group). No pre-planting source exists, so the pre-planting test is morphometry only and is labelled so. **The cause is not asserted anywhere until Martin rules**; the report's forestry numbers (Conclusions 7–9, report9 §4.9) are the comparison and are not contradicted.

**Revisit if** a metric pre-planting source surfaces (RAF verticals, OS pre-planting sheets, FC compartment records); Script 20's drawdown model is re-specified; the Sentinel classification is extended under the felled blocks (T-78) and gives a floor-wetness reading at the forest wells.

### D-210 — The wet-area rule is applied to the forest polygons the classifier can see the floor of, and a polygon reads water only if its darkness follows the water table; the negative control shows that no canopy does, and the open clearfell does not wet

*2026-09-29*

(Martin, 2026-09-29: the 1998 compartments as the negative control; a 50 m band inside the Forest outline; the report sentence deferred until the results were in; the public feed decided afterwards.) `tools/sentinel_wet_floor.py` **1.13.0** `--forest` scores five polygons with the warren's own rule (`NIR_BLACK_RATIO`, `NIR_DARK_RATIO` against the **warren** clear-floor median of each scene) on the cached B8 scenes of the committed series, fetching each scene's SCL for the whole window because the cached clear mask is warren-only: the 2017 clearfell on scenes from `WET_AREA_FOREST_OPEN_FROM`, the broadleaf restock, the three 1998 compartments (negative control), the rides (counted only, `WET_AREA_RIDE_BUFFER_M`) and a `WET_AREA_EDGE_M` band inside the Forest outline; the phase-29 floor rule re-applied inside them from one copy (`WET_AREA_FLOOR_*`, now shared with `warren_flood_prep.py` 1.45.0). Closed Corsican pine is never scored. Script 45 **1.6.0** reads the two new data files and judges every polygon by one test — does its dark share follow the scene-date network level (Spearman ρ ≥ `WET_AREA_TRACK_RHO_MIN` at p < 0.05)? — writing `45_05_forest_wet_cells.csv`, `45_06_forest_wells.csv` (the forest wells against the scored cells around them and their 44_09 floor depths) and `45_05_forest_wet_cells.png`; report numbers `forest_wet_*`. The warren fit, curves, switching-level maps and the public feed are untouched (the feed is decided on the results, Martin).

**Revisit if** a Sentinel-1 (radar) read of the felled block and the forest floors is built; the clearfell is re-felled or brashed so its floor is bare again; a per-polygon calibration against a vetted extent inside the forest becomes available.

### D-211 — Sentinel-1 C-band backscatter is tried against the wet-area classes and the forest polygons and resolves neither; Sentinel-2 stays the source of the area model, and the canopy exclusion stands on radar as on Band 8

*2026-09-29*

(Martin's rulings on the spec: one descending orbit first; closed pine included and tested; the calibration hands-free on the Sentinel-2 classes of the committed series, the vets as the meaning check only; winter first, then all year.) **No, on all three.** `tools/sentinel1_wet_floor.py` 1.0.0 reads orbit 52 (524 scenes) on `WET_AREA_GRID`; on the 35 scenes coincident with a committed S2 scene the three S2 classes overlap almost completely on every radar measure (best Youden J 0.22; per-pair IoU 0.17 wet floor, 0.01 open water; the vets 0.23/0.33 and 0.02/0.07 against B8's 0.68/0.58), and the calibrated series carries no water-table signal (ρ ≈ 0 on every class, winter or all-year, against S2's +0.80 to +0.85). Only genuinely specular pools below −18 to −19 dB follow the level (winter ρ +0.44 to +0.48), at a median 0.1 ha. In the forest every canopy polygon, the 1998 negative control included, brightens slightly with the level (ρ +0.14 to +0.24: canopy and litter moisture, shown by the control as strongly as by any stand), and the clearfell's relation is with time (ρ −0.85 against date, regrowth), not the water table. Sentinel-2 remains the sole source of the area model (D-178 unchanged); the D-210 exclusion sentence says C-band was tried; the tool and its four `data/sentinel/s1_*.csv` are kept as the record of the test.

**Revisit if** an L-band archive over the site with winter scenes (NISAR provisional products begin 2026-06; the first winter is 2026–27) — the 24 cm wave penetrates canopy and sward where C-band does not; a vetted pond extent to calibrate the −18 dB pond indicator; a different orbit or the ascending look direction if a specific hollow geometry is in question.

### D-212 — The full run settles itself: `run_analysis.py --full` re-runs the steps whose inputs a later step of the same pass rewrote, until the provenance gate is clean

*2026-09-29*

The orchestrator closes the loop itself. After Phase 17, `_settle()` reads `outputs/pipeline_provenance.json` as just written, asks `provenance_lint.stale_steps()` which steps of THIS pass read a single-writer file that has since changed, re-runs exactly those steps in pipeline order under the same `NRG_RUN_ID`, and repeats up to `SETTLE_MAX_PASSES` (2) until nothing is stale. The test is the gate's own function, so a full run ends with a clean provenance gate by construction; on a normal day nothing is stale and the run prints one line saying so. Registry files with several writers stay outside the test, as they are outside the gate (provenance_lint 1.2.0).

**Revisit if** a settle re-run ever changes an analytical result rather than only its provenance hash — then a step is reading something it should receive as an explicit upstream, and the order of the pass, not the settle, is what needs changing; or a run reports two passes routinely, which means a new late writer has been added without its early readers being moved.

### D-213 — The ship rebuilds every derived artefact the gates check, before the gates run; a red gate after that is a person's defect

*2026-09-30*

`working/nrg_git.sh` 1.23.0 `do_ship()` opens with `ship_regenerate()`: every derived artefact a gate checks is rebuilt in dependency order — version stamps → mirrors → published PDFs and the master → index counts → the site outline → the seven ledgers and registers → the public decisions → the section map → the HANDOFF — and only then `check_all`. `tools/ship_regen_lint.py` (a `check_all` gate, 1.23.0) pairs the list with `check_all.sh`: a `--check`/`--gate` line on derived state with no regenerate call fails the lint, as does a stale exemption; the exemptions (environment, pipeline consistency, human-judged tables, the formula log, run-needing lags) are declared in the lint with their reasons. `session_handover.py` 2.2.0 `--write` archives the oldest HANDOVER_NOTE entries verbatim when Tier 0 is over budget (never below six entries), so the budget stays a gate without being a ship-time surprise. Two guards from the same day: `check_divergence()` refuses a ship whose `main` has diverged from `origin/main` and names the amend-after-ship cause; `run_analysis.py` 2.22.1 `--step N` notes when N is also another step's index.

**Revisit if** a regenerate step ever changes a value a gate was right to hold red (then that artefact is not derived and leaves the list, with the exemption reason); or the regenerate step's own time (the PDFs are the only slow part, and only when behind) makes the ship something people learn to interrupt.

### D-215 — The DEM stream network is drawn only where a figure compares it with groundwater flow; the claim that drainage lines track the cluster boundaries is retired

*2026-10-01*

`add_kml_features()` defaults to `include_streams=False` (map_utils 1.10.0); Script 10c drops its explicit request (1.3.1); Script 01b keeps the layer on Figure 1 (water table and -grad h arrows) and drops it from Figure 4, the Sentinel-2 check (1.5.0); Script 20's residual map, which sets it beside head-gradient arrows, keeps it. Captions that described the layer are edited (report7 site description and Figure 1; Paper 1 Figure 1; the Paper 1 SI list of figures). The correlation claim is replaced by what is measured (report9 §4.9.5, `01b_report_numbers.csv` head_dem_*): the water table follows the ground once the DEM is smoothed to the scale of the dune ridges, and the drainage lines are surface routing, not a guide to groundwater flow direction (report11; Paper 1 discussion; Paper 1 SI). Martin chose: remove from Figure 1 with captions edited; remove from Figure 52; rewording as drafted (`claude/NRG_draft_streams_removal_2026-10-01.md`, approved 2026-10-01).

**Revisit if** a committed measurement of drainage-line position against cluster boundaries or head-gradient direction shows agreement, or a figure is added that compares the routing with the flow field (it opts in with `include_streams=True`).

### D-216 — Memory-governed quantities use Model B: the spring-persistence expectation, and climate projections as the sustained LEVEL response, not a one-month rate

*2026-10-01*

(Martin 2026-10-01: "Sustained, Model B"; scope "26, 26b, 19 now; 21 next") (1) Script 26 reads the persistence expectation from Model B (03_16 per-well; extended wells fitted with intercept), keeping Model A's as a diagnostic. (2) Projections are the sustained LEVEL response: the difference between a perturbed and a baseline SSM run, d(t) = (1 − β₃)·d(t−1) + Δf(t), in which the intercept and the datum cancel (model_utils.scenario_delta_series / sustained_monthly_response / climate_forcing_change_12), on Model B coefficients. 26b runs it over the observed climate from the sustained state; Script 19's UKCP18 rows are the per-well sustained response averaged over the season's months; spring is config.MSL_SPRING_MONTHS. (3) A well or centroid whose Model B β₃ fails Script 48's identifiability rule (model_utils.response_identified) is not projected — C4 at every level. (4) Figure 79 takes both bars from Script 19's summary (same wells, same convention).

**Revisit if** Model B fails a split-sample test at a cluster now projected; the Script 21 forestry batch adopts a different convention (then 19's summary is reconciled to one); or C4's Model B β₃ becomes identified on a longer record (it is then projected).

### D-217 — Which form is used where: Model A for the water balance, coefficients, thresholds and hindcasts; Model B for memory-governed quantities — each chosen for what it identifies, and the absolute loss partition is identified by neither

*2026-10-01 · **superseded***

(Martin: "I approve") Model A stays the published form for the cluster coefficients, the water balance, the flooding thresholds and the hindcasts (D-007, D-109; Martin 2026-09-30). Model B is used for the two quantities set by the aquifer's memory — year-to-year persistence and the sustained response to a climate shift (D-216) — and not where its β₃ is unidentified (C4). The case is made on four committed counts, emitted by Script 48 1.4.0 (`48_04_model_a_b_diagnostics.csv`, `modelab_*` report numbers): (1) Model A's β₃ carries the datum (D-109); (2) model-free memory — the e-fold of the observed deseasonalised level's lag-1 autocorrelation sits with Model B's, cluster by cluster, and Model A's is several times longer; (3) the observed spring persistence (Script 26); (4) split-sample skill — fitted on one side of config.MODEL_AB_SPLIT_DATE and free-run over the other, Model B beats Model A at most wells in both directions, C4 excepted. Pastas is NOT cited as independent support: it fits a free base level and shares Model B's structure, so their agreement checks implementation, not truth. Model B's weakness is stated: its intercept and β₃ are near-collinear, so the level its drainage refers to (its fitted base, near each well's mean level and at about the shallowest admissible datum) is not physically identified, and it books more of the mean loss to atmospheric draw. That is why Model B is not used to set the datum: its base is the fitted mean-reversion level, not a drainage base, and adopting it as the datum would make Model A identical to Model B. The water-balance partition depends on the datum (Script 03 1.24.0 `partition_*` report numbers over the admissible datum range): the drainage flux at 3.7 m is close to its deep-datum value, but the drainage share across the admissible range is wide at C4 and C5. The absolute ET/drainage split is identified by neither form from heads alone; the documents state it as conditional on the datum, with the admissible range.

**Revisit if** a direct drainage or ET measurement (flux, tracer, estuary discharge) identifies the partition; Model B loses the split-sample test at a cluster now projected; or the model-free memory moves away from Model B's on a longer record.

### D-218 — "Mean-reversion time", not "the aquifer's memory": the quantity is named for what is measured

*2026-10-01*

The datum-free quantity is the MEAN-REVERSION TIME: the e-folding time −1/ln(1 − β₃) of a departure of the water table from its own mean, on the intercept form (Model B), defined in report8 §3.4.1 "Which form is used where". It is set beside, never confused with, the drainage recession constant at the datum, t½ = ln(2)/β₃ (D-109). "The aquifer's memory" and "aquifer memory" are retired everywhere (RP-04, gate; pattern now matches `\'` and ’); a bare "memory" in the hydrological sense is advisory (RP-16). Older uses meaning dependence on the antecedent state are reworded to say so ("its dependence on its own previous state", "the antecedent state between seasons").

**Revisit if** a reviewer or the literature the report cites uses an established different term for the same quantity (e.g. "response time" in the Pastas sense), in which case adopt it with a definition rather than coin a second.

### D-219 — A pipeline number in a document is a field: one register, set from the committed CSVs by the ship, shared by the report and the papers

*2026-10-01*

A quoted pipeline number is an ODF user field (`text:user-field-decl` + `text:user-field-get`) named in `tools/number_fields.csv` (field, source_csv, key, scale, abs, dp, plus, minus, thousands). `tools/field_sync.py --write` sets every field in every document from the committed CSVs in the ship (before the mirrors) and prints each field that moved with its sentence; `--check` is a check_all gate. `tools/field_convert.py` converts confirmed citation-index rows only where a rendering reproduces the quoted text exactly, the number is one text run outside tables and fields, and the row's words (digits ignored) pick out one occurrence. `refresh_mirrors` unwraps fields before pandoc (pandoc 3.1.3 drops a field's displayed text). Both tools are exempt writers for frozen families, like table_gen. Conversion order: the methods paper born with fields; Papers 1 and 2 (stale list first); the report chapter by chapter, starting with report8 (31 of 88 confirmed citations converted; the rest wait for the proof pass to re-confirm them).

**Revisit if** LibreOffice editing turns fields into plain text in practice (field_sync reports a declaration left with no use in the text, which is what such an edit leaves), in which case fall back to the same register driving bookmarked text.

### D-220 — Paper M, the methods paper, is a versioned document born with number fields; its draft is markdown with keyed tokens

*2026-10-01*

Paper M is the family `PaperM` (`docs/papers/paper_M/PaperM_vN_N.odt`), registered in `tools/doc_tier.csv` as phase 2, frozen like the other papers (a prose edit carries its D-number or changelog id), and mirrored to `docs/papers/paper_M/text/PaperM.md`, which puts it in the drift net. It is built once from markdown in which every pipeline number is a token naming its committed source and key (`⟪alias|key|spec⟫`); `tools/field_md_build.py` renders each token from the committed value, converts with pandoc (fresh reference document), turns each rendered number into a user field and registers it in `tools/number_fields.csv`, reusing any field another document already registers with the same source, key and rendering. After the first build the ODT is the master and edits follow the versioned-document rules. v1_0 is journal-neutral (a full research article). Two results are written without numbers until the pipeline emits them: the elevation-frame regression slope and the elevation-datum results (Section 4.6; T-99), and the per-well comparison-window/full-record β₃ ratio (dropped from Section 6.2; T-103).

**Revisit if** the journal's template requires a format the ODT route cannot produce (LaTeX for HESS, say), in which case the fields' register drives the template's macros instead.

### D-221 — Expected spring persistence is (1 − β₃)¹², the exact lag-12 autocorrelation of the monthly recurrence, not exp(−12·β₃)

*2026-10-01*

Script 26 1.24.0 computes `rho_ar1_expected` (Model B) and `rho_ar1_expected_model_a` as (1 − β₃)¹² — the lag-12 autocorrelation of the discrete monthly process h(t) = (1 − β₃)·h(t−1) + forcing, and exactly exp(−12 / mean-reversion time). exp(−12·β₃) is its continuous-time approximation and always slightly higher.

**Revisit if** a persistence model other than first-order (a second reservoir, a seasonal coefficient) is adopted, in which case the lag-12 autocorrelation is taken from that model.

### D-222 — What the record length decides is measured, not assumed: Script 50, an opt-in experiment on coefficients, forecasting and hindcasting

*2026-10-01*

Script 50 `50_record_length.py` (tier X, exec optin; numbered 50 because 49 is the former name of 01b_water_table.py, still cited as such) refits Model A and Model B at every reference well on records of each length in `RECLEN_LENGTHS_MONTHS` and on the full record, and measures four things: forecast skill after `MODEL_AB_SPLIT_DATE`, within-record hindcast skill before it, the CCW 1989–96 hindcast (fits from the start or end of the modern record), and β₃ stability over every placement, with each well's stable length in months and in Model B mean-reversion times. Script 39's hindcast functions move unchanged to `src/utils/hindcast_utils.py` (Script 39 1.5.1; outputs byte-identical). Two identities run every time and are emitted: the full-length rows reproduce Script 48's split-sample NSE and the published-window CCW hindcast reproduces Script 39 (both to rounding on the first run). The step also emits full-record persistence (1 − β₃)¹² for both forms (D-221) and the per-well window/full-record β₃ ratio (T-103).

**Revisit if** the CCW mapping or offsets change (Script 39), or the split date moves, in which case the experiment reruns and Paper M's §6 is re-read against it.

### D-223 — The report keeps Model A on a 100-month minimum; both forms are reported for what each does, and Script 50 tells short-record sites what is achievable

*2026-10-01 · **superseded***

The report's published specification stays Model A, with the 100-month record (`MIN_RECORD_MONTHS` admission; `LCSC_DATA_LIMIT` comparison window) as its minimum, now justified by measurement rather than assumed. Paper M reports both forms honestly: what each identifies, how much record each needs, and where each forecasts or hindcasts well, with the record-length results presented as guidance for sites with short records.

**Revisit if** the machine run of Script 50 differs materially from the sandbox run, or a longer independent record tests the forms again.

### D-224 — Climate projections are reported under both forms, as a pair on like-for-like wells; the forest is withheld under both

*2026-10-01 · **superseded***

Scripts 19 and 26b compute the sustained level response and the MSL5 shift under both forms with the same functions (`climate_forcing_change_12`, `sustained_monthly_response`). Model B's rows keep their files and keys; Model A's go to separate `_model_a` files and `_model_a` report keys, so no citation moves and no key collides. Model A is projected only where Model B is identified (`response_identified`, three parameters for A, four for B), so the pair is always on the same wells; this withholds C4 under both forms. The documents present the two as a pair, never averaged, and say which form held up against the drier past and which forecasts better inside the modern record. The scenario viewer gains a form toggle carrying the same pairing.

**Revisit if** C4's Model B β₃ is identified on a longer record (both forms then project it); a second independent epoch tests the sustained response and disagrees with CCW; Script 21 (T-97) adopts a different convention.

### D-225 — The drier past chooses the datum for projections: Model A is refitted at every datum and hindcast against CCW 1989-96, by a rule fixed before the run

*2026-10-01*

Script 50 1.1.0 adds three experiments over the Script 03 datum sweep: E5, the CCW hindcast by datum (comparison window and full record); E6, the within-record split test by datum; E7, the 2050s and 2080s sustained response and the room left above the datum, by datum (forest withheld, D-224). The supported datum and band are read by the pre-stated rule; median |bias| and the open-ground subset are reported as checks. The 3.7 m comparison-window row reproduces Script 39 and the split rows reproduce Script 48 (identity checks, emitted).

**Revisit if** the CCW mapping or offsets change (Script 39); the open-ground and all-well results diverge further; a second independent epoch is added.

### D-226 — Coefficients stay at 3.7 m; projections are quoted at the CCW-supported datum beside Model B, with the range over the supported datums; the hindcast film is unchanged

*2026-10-01*

(1) The published coefficients, water balance, thresholds and hindcasts stay on Model A at `DRAINAGE_DATUM` (D-007, D-109, D-223 unchanged). (2) Projections quote Model A at the CCW-supported datum (`datum_ccw_supported_m`) beside Model B, and give Model A's range over the supported datums: from the open-ground check (`datum_ccw_supported_open_ground_m`) to the project datum, read from `50_report_numbers.csv` (`projection_2080s_summer_fall_median_*`). The room left above the datum at the projected summer minimum is quoted with it. (3) The hindcast film stays on Model A at the project datum: it reads wet area, which turns on absolute level, and the project datum is the one that reproduces the drier epoch's level without bias; its caption says so and cites D-225.

**Revisit if** D-225's Revisit-if is met; the level-dependent drainage test shows the drier past is explained by a mechanism the single-reservoir form cannot carry (then the projection basis is reopened); or a moving-datum form is specified.

### D-227 — The pipeline's machine is a pinned environment, not a host: any machine that builds it may run the pipeline, and the cloud becomes a machine of record

*2026-10-02*

The environment of record is Python 3.12.3 (uv-managed), `requirements.txt`, the externals in `tools/environment.json` and a pinned OpenBLAS kernel (`OPENBLAS_CORETYPE`, single-threaded BLAS). Any machine that builds it with `tools/nrg_env.sh` may run the pipeline and ship; env_audit compares the environment, not the hostname. Cloud sessions start with `tools/cloud_setup.sh` (both repositories in the two-git-dirs layout, the environment, the ODTs from Drive, the doc lock). Pushing stays Martin's call each time. Published PDFs are built only where LibreOffice is the recorded version.

**Revisit if** two machines that both pass `env_audit --strict` produce outputs that differ beyond rounding in a way the pins cannot remove; the cloud's LibreOffice or pandoc cannot be held at the recorded versions.

### D-228 — The pipeline is versioned 0.9.x until a paper is submitted; each release is a GitHub release that Zenodo archives, with .zenodo.json metadata

*2026-10-02*

One version string, `config.PIPELINE_VERSION`, on the 0.9.x line until the first paper is submitted (then 1.0.0); the next release is 0.9.1. A release is a tag `v0.9.N` and a GitHub release, which the Zenodo integration archives as a new version of the same record. A `.zenodo.json` at the repository root carries the creator (Hollingham, Martin; ORCID above), title, description, licence and related identifiers; a `CITATION.cff` carries the same for GitHub's "Cite this repository". The papers cite the concept DOI (all versions) and name the version DOI that produced their numbers. Publishing a release is Martin's call each time.

**Revisit if** a paper is submitted (then 1.0.0), or the journal requires a different archive.

### D-229 — Ranwell 1951-53 is the second drier epoch for the datum: Script 50 E9 hindcasts it at every datum, in both forms, by a rule fixed before the run

*2026-10-02*

Script 50 1.2.0 adds E9: Model A refitted at every datum of the Script 03 sweep, and Model B, each on the comparison window and the full record, hindcast from the 1930 spin-up against Ranwell's three series sites (Sites 1, 4, 8; Script 44's pairings within RANWELL_PAIR_MAX_M), scored as Script 44 scores them - NSE after removing the mean offset, readings within RANWELL_SURFACE_CENSOR_M of the ground censored and the model capped there (Script 44's `compare()`, moved to `utils/hindcast_utils.py`, Script 44's outputs unchanged). **The rule, fixed before the run:** the supported Ranwell datum maximizes the median NSE over the three headline pairings (Model A, comparison window), the band is every datum within RECLEN_DATUM_NSE_TOL of it; if the median varies by less than that tolerance over the whole grid the verdict is "does not discriminate"; otherwise the band overlapping the CCW band is "consistent", disjoint "disagrees". Checks, never the rule: all eleven pairings, the dry year 1953 alone (Sites 1 and 4, below the surface, separating a datum signal from D-059's surface bounding), the amplitude ratio, the full-record fits. Model B is reported beside D-217's evidence; no rule chooses between the forms. Paper M: "consistent" puts Ranwell into Section 6 as the second epoch; "disagrees" reopens D-225/D-226 before any projection datum is quoted; "does not discriminate" is a Discussion paragraph beside D-059. No Sentinel-1 or Sentinel-2 material enters Paper M.

**Revisit if** D-145's (Ranwell's field books or a metric survey of his pipes); a third epoch (the Bangor theses, Jennings 1990, Mills 2006); E8 (level-dependent drainage) changes the form being hindcast.

### D-230 — Every forward run - hindcast, projection, film - is Model A at the project datum, Model B beside it; the per-cluster datum is reported as a property, not a second scheme

*2026-10-02 · **superseded***

One form for every forward run: **Model A at `DRAINAGE_DATUM`** for the hindcasts (Script 39, the CCW and Ranwell hindcasts), the UKCP18 projections (Scripts 19/26b, the viewer) and the hindcast film, with **Model B reported beside it** as the fast-reversion bound. The coefficients and water balance stay Model A at the same datum (D-007, D-109), so Paper M's Table 1 (Model A coefficients per cluster at the project datum) and every forward run share one model and one datum. The CCW-supported datum (D-225) becomes the stated sensitivity for projections, not their basis. Each cluster's Model B zero-drainage datum is reported in Paper M and the report as a property of the cluster (with the within-record split-test datum beside it), never as a datum anything is run at. Martin, 2026-10-02 10:04, accepting this and asking to move to the two-store model (E8).

**Revisit if** E8 identifies a two-store form that reproduces both the swings and the CCW level (then the forward runs move to it); a second epoch that tests a sustained level shift disagrees with CCW; D-007's own Revisit-if (a negative cluster beta_3 at the datum).

### D-231 — A second drainage store driven by the climate is not supported: E8's verdict is "not resolved", and the early-record excess is not a slow response to rainfall

*2026-10-02*

Script 50 1.3.0 E8: Pastas Exponential (term for term Model B) against DoubleExponential per cluster centroid, warmed up over the climate record from its last gap (1941-07; June 1941 is missing) so no starting level is fitted, with and without AR(1); the tests and the verdict fixed before the run (config TWO_STORE_*; spec NRG_spec_E8_two_store_2026-10-02). **Verdict: not resolved.** In every cluster the optimizer sends the slow store's share to zero and BIC prefers one store; the split test, the CCW bias (still too wet at the CCW wells) and the 2006-08 residual are unchanged; at NW9 both forms peak about a metre below the observed 2006-07 winter and match the later winters closely. The forward-run basis of D-230 stands.

**Revisit if** a longer pre-2006 head record appears (the Bangor theses; Ranwell is too short); E8b times the change to a documented event; a second store with a non-climatic input is specified.

### D-232 — The early-record excess was a transient that drained around 2007-09, not a lasting higher baseline; one non-climatic term earns its place by the rule only at C5, and surface flow is not supported at any centroid

*2026-10-02*

Script 50 1.4.0 runs both on the cluster centroids by rules fixed before the run (config TWO_STORE_BIC_STRONG, CHANGE_*, SURFACE_*). Two amendments were made before any real fit was read and are recorded in the spec: E8b's split test is forward only (Martin, 13:20, "yes"; the reverse half trains on 2018 onward, after every admissible change date, so it cannot see the change); and the change dates and the threshold transform's level are profiled on a grid, because Pastas returns them at their initial value with a standard error of 0, with 95% profile intervals (AR(1)-adjusted n). **E8b verdict: cluster-specific change** — C5 alone passes (relaxing drop starting 2007-02, interval 2007-01 to 2007-06, e-fold about 20 months; NW9's winters then pass). C2, C3 and C4 improve BIC by 120-160 with steps dated about 2008, but the forward split fails: a step that holds over-predicts 2018 onward by about 0.1 m. C1 needs no term. **E8c verdict: not supported** at any centroid.

**Revisit if** a dated site event in 2006-2009 is documented (drainage, lake or estuary level, management, a wet-2000s cause); a per-well E8b/E8c is specified; a longer pre-2006 record appears.

### D-233 — A ship may run from a claude.ai/code cloud session with the laptop off: the same ship, writing ODTs to Drive, gated on Drive being the last archive

*2026-10-02*

(spec `NRG_spec_cloud_ship_2026-10-02.md`, Martin's answers 17:50: same ship including ODT writes and archive; fired by the chat after "push" or by Martin; refuse when outputs are stale; push `main`; logs kept privately). `tools/cloud_ship.sh` 1.0.0 wraps `nrg_git.sh --ship` with checks that stop the run before anything is written: Drive reachable; Drive matches `working/DRIVE_MANIFEST.json` (written by every archive and pushed privately by every ship, nrg_git 1.26.0) on the remote and in the download; clean tree and the document lock free; no committed mirror differs from what Drive's ODT produces (`refresh_mirrors --verify`, content not mtime); `output_lag --gate`. It holds the lock as "cloud" (doc_lock 1.1.0 `NRG_DOC_LOCK_HOLDER`), and releases it with a note telling the L14 to `drive_pull.sh` before editing. It runs only in a claude.ai/code session on the environment holding `NRG_RCLONE_CONF_B64`: Cowork chats run on `cloud_default`, which carries no custom variables.

**Revisit if** a cloud ship ever archives over newer L14 work; the claude.ai/code environment loses the secret or GitHub push to the private repo; Drive's API changes what `drive.file` can see.

### D-234 — The 2006-08 excess is not explained by how the rain fell: long rain events were not unusual in the flood winters, later wet winters had as many, and a long-event term does not forecast

*2026-10-02*

Script 50 1.5.0 E8d, by the rule fixed before the run, on Met Office MIDAS Open daily rainfall (`data/midas_rain/`: Llyn Alaw 1974-2023 primary, Valley 1961-2008 check; supplied by Martin from CEDA). **Verdict: not supported.** Test 1 fails — of the three winters 2005/06-2007/08 only 2005/06 is in the top fifth of Alaw's 1974-2005 winters for its share of rain in long events (86th percentile; 7 days over 20 mm, 97th); 2006/07, the flood winter, is at the 76th and 2007/08 at the 62nd. Test 2 fails — 2013/14 and 2015/16 had as large a share as 2006/07 or larger. Test 3 fails at C2-C5 — a long-event stress improves BIC by 65-131 and removes 35-61% of the 2006-08 residual, but worsens the forward split test at every one of them (it passes at C1, which has no excess).

**Revisit if** sub-daily rainfall for the site; a documented 2005-09 site or measurement change; a mechanism that would make 2006-08 respond differently from 2013-16 to the same rain.

### D-235 — The 2006-08 excess is largest beside the 1998 fellings and fades with distance from them, but NW9's fall came eight years before the pine closed: consistent in place, timing not resolved

*2026-10-03*

Script 50 1.6.0 E8e, by the rule fixed before the run. The E8 single store is fitted at every well with at least E8E_MIN_EARLY_MONTHS readings in 2006-08, on its full record. **Verdict: consistent in place, timing not resolved.** - **Test 1 (place) passes.** Over 29 wells, the 2006-08 excess falls with distance to the nearest 1998 felling (Spearman ρ −0.89) more strongly than with distance to the coast (−0.79). - **Test 2 (timing) fails.** NW9's residual has halved by 2009, but the canopy index over `felling_1998_1` (Script 41, vp1) is halfway to its highest only in 2017. - **Checks, reported:** the two distances are correlated (ρ 0.64); each keeps a signal with the other held fixed (felling −0.82, coast −0.62); open-dune wells alone show the same gradient (−0.86); open-dune wells beyond E8E_FAR_M have a median excess about a third of the near wells'. - Values: `50_report_numbers.csv` (`e8e_*`).

**Revisit if** a canopy series over the felling before 2006, or one showing closure by about 2009; a pre-2005 level record near NW9; a mechanism that makes a small felling raise the water table across several hundred metres of open dune.

### D-236 — The 2014/15 shore clearance put no step into the clearfell's coastal controls or the scrape control beyond a few centimetres; the rule's literal "step at the controls" is the 2009-10 fall, which its window could not see past

*2026-10-03*

Script 50 1.7.0 E8f. The rule fixed before the run returns **"clearance step at the controls"**: CEH19, CEH17 and CEH4 each carry a drop of 0.15-0.24 m dated October 2014. The placebo wells beyond 1 km pass, with 2 of 42 stepping. Two checks were added after the first exercise showed every near well's step dated at the window's opening edge. Both are reported and are not the rule: 1. **Date left free over 2008-2020.** At every near well with a step, the step moves out of the clearance window, to 2008-11 and mostly October 2009. It is larger (0.37-0.60 m) and fits better. 2. **Second step with the wider step held.** None of the three controls then has a clearance-window step by the rule: drops of 5-7 cm whose interval excludes zero, but BIC gains of −0.4 to +5 against the required 10. Only CEH3, 20 m from the strip (−0.16 m), and CEH15 (thin record after) pass. - **Reading:** the controls are not contaminated by the clearance beyond a few centimetres. The rule's verdict is the 2009-10 fall — the end of the 2006-08 excess (D-232, D-235) — read through a window that cannot see past its own opening edge. - Values: `50_report_numbers.csv` (`e8f_*`), per well `50_24_clearance_step_by_well.csv`.

**Revisit if** a better-resolved record at the coastal controls around 2015; a site record showing the clearance changed the drainage or the ground near CEH19, CEH17 or CEH4; Martin reads the rule's verdict as binding.

### D-237 — report9 Table 6 and Figure 11b carry the admissible-datum range of the SSM drainage share

*2026-10-03*

(Martin, 2026-10-03 11:31: "they do"). - **Table 6:** the SSM column now reads the fraction at DRAINAGE_DATUM, with its value at the shallowest and deepest admissible datum in brackets, e.g. C4 "0.24 (0.04–0.28)". The header and the caption say so. - **Figure 11b:** a black bracket beside each loss bar spans the SSM ET/drainage boundary across that datum range. - **Unchanged:** the hatched SSM-recession band and Table 7's mid-point. - **Source:** Script 16 1.8.0 reads Script 03's committed partition rows into `16_water_bal_rec_table.csv` (`SSM_drain_frac_min_datum`, `_max_datum`, `Datum_min_m`, `Datum_max_m`).

**Revisit if** the admissible datum range changes (D-217, D-225); a ruling that the partition uncertainty should combine both sources in Table 7.

### D-238 — Interception is counted once in every scenario: a rainfall change at a forest well passes through β₁ unreduced, and only a change of canopy adds β₁·P_sc·(I − I_sc)

*2026-10-03*

Δf = β₁·P·[(sP − 1) + sP·(I − I_sc)] − β₂·PET·[m₂·sPET − 1] everywhere (Martin, 20:06: "Two, yes. Let's do the fix"). At baseline climate (sP = 1) it is the old forestry arithmetic to the bit; under climate alone (I_sc = I) it is β₁·P·(sP − 1) at every well. - **Built in:** `model_utils` 1.9.0, Script 19 2.30.0 (sustained rows, `_dh_one`, the viewer's `forcing12`/`dhOne`) and `scraping_common` 1.11.0. - **Re-run:** Steps 19, 21, 09, 26b (bit-identical), 26c and 19b.

**Revisit if** the SSM is refitted on throughfall rather than gross rainfall at forest wells; or the clearfell gain is re-derived as β₁·I/(1 − I)·P (β₁ read as a throughfall coefficient), which would change the forestry rows and is open under T-97.

### D-239 — The forestry scenarios are anchored to what the 2017 felling measured: the felled well's draw change, no interception recharge; the open-dune end state is a bound

*2026-10-04*

The forestry scenarios take the felled well's measured change. - **Clearfell:** β₂ × (Impact ratio − Climate-control ratio + 1), from `10e_01` (currently ×0.952), with no interception recharge term. - **Thinning:** half of it. - **Broadleaf:** its seasonal β₂ profile, likewise with no interception term. - **How they are run:** as sustained levels under both forms (Model A unpaired, so C4 appears). Scripts 19 2.31.0 and 21 1.13.0, `scraping_common` 1.12.0, `clearfell_common.load_clearfell_impact_b2_multiplier()`. - **Open-dune end state:** each forest cluster on its open-dune counterpart's centroid coefficients (`config.END_STATE_OPEN_DUNE_COUNTERPART`: C4 → C2, C5 → C3), reported as a bound, not a scenario. - **Shielding test:** Script 10e 1.14.0 adds it, splitting draw into canopy-on and canopy-off months with β₃ fixed (`10e_04`, `shield_*`).

**Revisit if** a second felled compartment is monitored; a longer post-felling record at WMC3 shows a recharge gain; the SSM is refitted on throughfall at forest wells; the open-dune pairing is revised.

### D-240 — The clearfell BACI is inferred on autocorrelation-robust (Newey–West) errors; the synthesis leads with the winter rise

*2026-10-04*

Every clearfell step from Scripts 10a (1.21.0) and 10h (1.10.0) carries Newey–West (Bartlett) errors. - **Lags:** `config.BACI_HAC_MAXLAGS_MONTHS` (12) for the monthly fits; one year of the subset's own months for the Jun–Sep (4) and Oct–Mar (6) fits. - **New rows:** `_se_hac`, `_p_hac`, `_ci_lo_hac`, `_ci_hi_hac`, plus `ANCOVA_Forest_Impact_clearfell_step_winter_minus_summer` (+ `_se_hac`, `_p_hac`) from one fully interacted Jun–Mar model. - **The documents** quote the robust values as primary. OLS values appear once, in report9's results and the Methods Supplement, beside them. - **The synthesis** leads with the seasonal finding (Martin, 2026-10-04 12:17 and 12:3x: "let's do the autocorrelation robust errors for the clear fell headline"; "Robust primary; lead with winter").

**Revisit if** - a block bootstrap or a GLS / AR(1) error model gives materially different intervals from Newey–West at 12 lags; - the lag window is shown to be too short (residual autocorrelation beyond 12 months); - the other ANCOVA steps in the same models (the scraping covariate, OLS p = 0.005) are moved onto robust errors, at which point their quoted p-values need the same treatment. They are out of scope here.

### D-241 — Phase 2 opens with the report still live: the papers unfreeze and refresh their numbers and findings from the report

*2026-10-06*

(Martin, 2026-10-06 10:22: "It's mainly a proofread of the reports that I need and to make sure all the figures are okay before moving on to paper one. But I think we could go ahead, unfreeze all the papers and update all the numbers and the findings.") Phase 2 begins now. `tools/doc_tier.csv` header moves to `phase=2 set_by=D-241`. - **Live:** Paper 1 (`Paper1`), its SI (`PAPER1_SI_methods`), Paper 2 (`Hollingham_2026_Paper2_amended`) and the methods paper (`PaperM`). - **The report stays live** through phase 2, until its proofread and figure fixes close. This departs from D-144, which froze the report on entering phase 2. Martin will name the point at which it freezes. - **Unchanged:** the Methods Supplement still follows the pipeline by refusal. The Supplementary Material, the academic and public summaries and the two web-tools documents stay numbers-only and take D-144's one refresh pass, with `reason=D-241`. - **The direction of travel stands:** the pipeline → the report → the papers. A paper's number or finding is updated to what the report and its committed CSV say. A finding the report does not carry is brought to Martin, not written into a paper.

**Revisit if** - a correction has to be carried into the report and two or more papers at once, more than occasionally (the fifteen-live-documents cost D-144 was written against has come back); - the report proofread closes — then the report freezes (one line in `doc_tier.csv`, citing this entry); - the papers are submitted (phase 3, everything numbers-only).

### D-242 — The Dune Managers Handbook v2 mean spring levels are the reference on spring-level series; Curreli et al. (2013) stays primary for minima and maxima, with the handbook as a sensitivity check

*2026-10-06*

(Martin, 2026-10-06 22:04 and 22:0x: "adopt the new hand book and MSL levels and sensitivity check on the winter minima"; spec `working/updates/NRG_spec_handbook_levels_2026-10-06.md` "Approved, build it".) The handbook mean spring levels (SD15b −0.13 m, SD16 −0.48 m; `config.HB_SD15b_MSL`, `HB_SD16_MSL`) replace the Curreli minimum lines on the spring-level (MSL5, EWI-on-MSL5) figures, with counts in `26_msl5_handbook_counts.csv`. Curreli stays primary for the summer minima and winter maxima; Scripts 11b and 26 report the counts under both sources (`11b_threshold_source_sensitivity.csv`), naming the wells that change zone. The handbook citation moves from Version 1 (Jones et al., 2021) to Version 2.

**Revisit if** Stratford et al. (2014) shows the handbook minima and maxima share Curreli's basis (then the newer values could replace them); or the sensitivity check moves a stated conclusion — measured at build: in summer 4 of 88 wells change zone (CEH4, CEH36, CEH40, D5 to at or below SD16); in winter 14 of 87, including 6 that meet the SD15b winter level under the handbook and none under Curreli, so winter-maximum statements must carry both sources.

### D-243 — A cluster's coastal-retreat component is the mean over its wells of the capped gradient, not the gradient at its mean distance; the residual decline Script 37b carries is applied uniformly by assumption and is not spatially uniform

*2026-10-07*

(Martin, 2026-10-07: "per-well average, then rerun"; then "Residual, uniform by assumption"; "New values, with the reach range".) The component is the mean over the cluster's wells of the capped profile at each well's own distance — the same averaging as the balanced basis it is set against, and the averaging the BACI covariate (25_14) already used. Script 25 1.33.0; the value at the mean distance and the count of wells inside the reach are kept beside it, and 1.34.0 adds the range under the delete-one-well refits (δ₀ and L_cg moving together), which is the reach range the documents quote. C3 moves from 0 to 93 % of its decline (87–102 %), C4 from 7 % to 74 % (58–91 %) of a decline the record does not resolve, C1 to 5 %; C5 is unchanged (53 %). The open-dune residuals Script 37b averages become C1 −10.4, C2 −14.6, C3 −0.5 mm/yr: mean −8.5 (was −11.0), spread 14.1 (was 7.0). The documents call the term "the unexplained residual decline, applied uniformly by assumption" and say the decomposition indicates it is not spatially uniform; Script 37b 1.10.0 renames its row to match, and `pipeline_params` carries −8.5 as the first-pass default.

**Revisit if** a C3 share outside 50–110 % on a rerun (the claims-register band); the reach is refitted on a different well set; or a spatially resolved model of the residual (a per-cluster 37b term) is specified.

### D-244 — The linear-benchmark comparison moves into Paper M before Paper 1 cites it; Paper 1's water-balance closure is a property of the fit, its split conditional on the datum

*2026-10-08*

(Martin, 2026-10-08: "Add it to Paper M first"; "Keep, but conditioned"; "Keep Figure 10, trim the text"; reframings "Apply all".) The SSM-against-linear-model benchmark is added to Paper M (spec to follow); until then Paper 1's benchmark passages stand unchanged. Paper 1 keeps 1.8% as a property of the fit, not independent evidence, and gives the drainage share's range over the identified datums (C1 73–89 %, C4 4–28 %). Figure 10 stays with a three-sentence §4.7 citing Paper M. The Table 7 caption no longer calls the 3.3 m recession base a corroboration of the datum; §5.5 uses the measured 5.1-month mean-reversion time, not t½, as the response time (D-109); "nonlinear storage dynamics" becomes "head-dependent drainage".

**Revisit if** Paper M is not to carry a linear benchmark after all (then Paper 1 keeps §3.5/§4.6 and says why); or an independent flux measurement fixes the split.

### D-245 — The project chatbot answers only from published documents and committed numbers; papers in preparation or review, the working record and copyrighted literature never enter its corpus

*2026-10-08*

The corpus is one allowlist (`tools/chat_corpus_sources.csv`): the report chapter mirrors, the Methods Supplement, the Supplementary Material, the public and academic summaries (EN/CY/PL), the glossaries, `DECISIONS_PUBLIC.md`, the web-tools manuals, the repository READMEs, the committed report-number CSVs, the figure map, the cluster table and the pipeline manifest. A hard denylist in `tools/build_chat_corpus.py` keeps out everything under `docs/papers/`, any decision log, `working/`, handovers, changelogs and specs, and all of `literature/` except the manifest and `literature/open/`. Literature is cited from the manifest, never contained, except works whose licence permits redistribution (van Willegen et al. 2025, CC BY 4.0), carried in `literature/open/` with attribution. Every number the bot states must come from a committed CSV row and is shown with its file; answers carry the CLAUDE.md framing rules (τ is not a residence time; t½ is not the aquifer's memory; 88 dipwells; no extrapolation; "consistent with"). Welsh and Polish questions are answered in kind; the default model tier is used (Martin, 2026-10-08: "i will go with your recommendations").

**Revisit if** a paper is published (its mirror can then join the allowlist); a literature item's licence is found to permit redistribution; the public stage (Cloudflare Worker + API) is specified; or the eval set (`tools/chat_eval_questions.csv`) shows a trap question answered wrongly.

### D-246 — The public chatbot runs on a locked Cloudflare proxy to Claude Opus 5.5, capped at £10 a month, with every question logged without identifiers for 12 months

*2026-10-08*

The chat page is published on the project's GitHub Pages site at `chat/` and carries the corpus and the searches, as the artifact does. A Cloudflare Worker in a new public repository, `newbroman/Newborough_Hydrology_chat`, holds the Claude API key and fixes the rules, tool definitions, model and limits, which it reads from the site's `chat/chat_config.json` (one source with the artifact: `tools/chat_rules.md`, `tools/chat_tools.json`, `tools/chat_public.json`). Claude Opus 5.5 answers everyone. The Worker meters spend from each response and stops at £10 a month, with a daily share; the Console usage limit is the backstop. Each question is logged with its answer, citations, language, cost and warning flags, and no IP address or other identifier, and deleted after 12 months. Visitors are rate-limited (10 an hour, 30 a day) on a salted IP hash held two days. When written answers are unavailable the page searches in the browser. Martin, 2026-10-08: "log what is asked. I think £10 monthly spending cap, stronger for everyone, keep on the newbroman ... github - perhaps a new repo?"; spec signed off ("I confirm").

**Revisit if** the cap is reached in the first month (then Sonnet 5.5, or a higher cap); the log shows answers flagged uncited or wrongly cited more than occasionally; Anthropic's prices change (update `PRICES` in the Worker); or NRW asks for access beyond the public page.

### D-247 — The public chatbot gives each visitor 10 questions a day, then offers the Claude version on their own account, saying up front that it starts a new conversation

*2026-10-09*

Ten written answers per visitor per day, counted by the Worker on the salted IP hash it already held for rate limiting and resetting at 00:00 UTC (Worker 1.1.0, `RATE_PER_DAY`). The page says so before the first question, shows the count, and at the limit offers the Claude version of the bot (the artifact) on the visitor's own Claude account, stating plainly that it starts a new conversation and will not see what was asked on the site. Searching stays unlimited. The privacy page says the Claude version's questions go through the visitor's own Claude account and are not in the site's log. Martin, 2026-10-09: "go ahead with the turn of day, but also make it plain when the user starts a session that they only have 10 questions and if they want to move on to the Claude bot then, and their own accounts, they're going to lose context."

**Revisit if** the log shows many visitors reaching the limit; NRW or another shared-network user is regularly locked out; or the Claude version cannot be used by people outside Martin's account (then the handover shows search only).

### D-248 — Chatbot feedback is anonymous and stored with the answer it is about; anyone wanting a reply is pointed to the project's GitHub issues

*2026-10-09*

Under each written answer, *Helpful* and *Something's wrong* (with a note up to 1,000 characters); a *Send feedback* box in the footer for general notes. The Worker (1.2.0) stores each as a row with the time, the kind, the note and the question id it concerns, and nothing that identifies the sender; at most 5 per visitor per day on the salted-hash counter; kept 12 months. `export_log.sh` lists answers marked wrong first, beside the question and answer. The form, and the privacy page, say that a visitor who wants a reply or a discussion should open a GitHub issue (public; needs an account). No email or other contact field. Martin, 2026-10-09: "lets go the git hub route".

**Revisit if** the feedback is abused (spam beyond the daily limit), or people repeatedly ask for replies they cannot get without GitHub.

### D-249 — The public chatbot asks visitors to support the unpaid project by starting in Claude; the free route moves to Sonnet 5.5 at 5 questions a day

*2026-10-10*

All three levers, Martin 2026-10-09 23:50 ("lets have a combination of all 3"). (1) The opening notice says the project is unpaid and each answer here is paid for by its author, and asks anyone with a Claude account to start in Claude, which costs the project nothing; *Start in Claude* becomes the main button, asking here the fallback, and one reminder follows a visitor's second answer here (template 1.4.0). (2) The free route uses Claude Sonnet 5.5 instead of Opus 5.5 (`tools/chat_public.json` `model`), half the per-token price on the Anthropic price list (checked 2026-10-09); the Claude version uses whatever the visitor's own account uses. (3) 5 questions a day per visitor instead of 10 (Worker `RATE_PER_DAY`, and `RATE_PER_HOUR` to match; `daily_questions` for display). The £10 monthly cap stays. The page does not promise that free Claude plans can run the Claude version: Anthropic's help page says only that usage counts against the viewer's own plan and they must sign in, so the button says "Needs a Claude account; it uses your own plan's allowance".

**Revisit if** the Sonnet answers fail evaluation questions that Opus passed, or feedback marks them wrong more often; or monthly spend stays well under the cap, so the allowance can rise again.

### D-251 — Paper M carries one worked-example table of the procedure at Newborough, in shares, with no specific yield; volumes and site interpretation stay in Paper 1

*2026-10-10*

Martin 03:58 "add one worked-example table", 04:01 "leave sy out for now in paper M", 12:03 "Create the work example table". New §7.1 and Table 2 (paperM/Table2), generated by `table_gen` 1.12.0 from committed outputs: Model A centroid β₁, β₂, β₃, drainage share and closure residual at the network datum (`16_water_bal_table.csv`); Model B and model-free mean-reversion times (`48_report_numbers.csv`; C4 "n.i."); stable-record lengths for each form (`50_report_numbers.csv`). `table_gen` gains "params" (a report-number key built from the row) so no pipeline script changed.

**Revisit if** the journal or a reviewer asks for volumes or the full water balance in M; Martin lifts "Sy out for now"; Paper 1 is withdrawn or merged.

### D-252 — Paper M addresses the forest and coastal readings of a second store directly: a store drawn down across the open dune is not supported; a plantation-drawn store at C4/C5 is neither shown nor excluded; at C5 a forest-linked or coast-linked change remains possible

*2026-10-10*

The two-store test moves to its own §6.6 ("A second, slower store?"): the problem (two epochs, two time scales), the hypothesis, the test (D-231: slow share to zero at every centroid, BIC prefers one store), then the forest reading stated and tested against D-232. That reading predicts a lasting step; the record shows a transient that drained within a few years, a drier decade not held higher, a change term earning its place only at C5, and no dated felling in the fitted interval. Amended the same day (Martin 12:42, D-254): neither test is a fair test at the forest clusters, because the fits are warmed up from 1941 on today's forest coefficients and the drier-decade check has no wells at C4; the paper now says the fair test (pre-canopy years on C3's coefficients for C4 and C2's for C5, switching at canopy closure) has not been run, and concludes that a store drawn down across the open dune is not supported while one drawn down by the plantation at C4 and C5 is neither shown nor excluded. The coastal reading gets the same test in its own paragraph: progressive retreat predicts a progressive decline, but the C5 change is a fall concentrated in a few years that then settled (the relaxing step beats the ramp by a wide BIC margin, `50_15_two_store_change.csv`); a discrete erosion event or a canopy change could each produce it, and heads alone cannot separate them at one cluster, so a forest-linked or coast-linked change at C5 remains possible. Martin's untested rainfall-duration hypothesis (D-232 note, 17:45) is named as the remaining cause outside the monthly forcing, testable only with daily rainfall. The 17:36 network-settling lead is not used: Martin withdrew it at 17:45 (the NW wells were read by CCW in 1989-96). No new numbers. "Declaring the basis" becomes §6.7; §8.3's reference to the second store becomes §6.6.

**Revisit if** a dated canopy, felling or coastal-erosion event in 2005–2009 is documented; a per-well step test (E8b per well) finds the change beyond C5 or separates canopy from coast at C5; daily rainfall becomes available for the rainfall-duration test (E8d); a longer pre-2006 record appears (D-231, D-232 Revisit-if).

### D-253 — A plain-language summary goes into Paper M and the three public summaries

*2026-10-10*

Paper M v1_8 carries a "Plain-language summary" after the keywords, with every number a field already in the paper (wells, the two e-folding times, the model-free time, the two stable-record lengths). The public summaries EN, CY and PL (frozen, D-144) each gain one numbers-free section before "Further information" on how the model is read: two readings of one number, each used only for the question it answers. The Welsh and Polish paragraphs are Claude drafts awaiting native proof (T-120).

**Revisit if** the journal does not take a plain-language summary (keep it for the website); the native proof changes the Welsh or Polish meaning.

### D-254 — Before the canopy closed, the forest clusters are read as the open dune they then were: C4 as C3, C5 as C2

*2026-10-10*

The ground now under the plantation is modelled on open-dune coefficients for any period before its canopy closed (Ranwell 1951-53, a warm-up through the 1940s-50s, a pre-planting hindcast): the ground now in C4 (Main Forest) on C3's coefficients (Western Residual), and the ground now in C5 (Coastal Forest) on C2's (Dune). Today's C4/C5 coefficients apply only once the canopy has closed. Applied now: Paper M v1_8 §6.6 says the second-store and step tests at C4/C5 were warmed up on forest coefficients and so are not yet a fair test of a plantation-drawn store, and that the fair test (switching at canopy closure) has not been run. Paper M §6.5 is unaffected: Ranwell's three sites match wells now in C1-C3.

**Revisit if** a pre-planting head record at a forest well appears; the canopy-closure date is shown to differ between C4 and C5 compartments; an open-dune analogue other than C3/C2 is shown to fit the pre-canopy record better.

### D-250 — The chatbot log records a follow-up with the previous question of its conversation

*2026-10-10*

The Worker (1.3.0) stores `prev_question` with each question: the visitor's previous question in the same conversation, taken from the plain-text history the page already sends with every request. No identifier, session id or cookie is added; nothing links one conversation to another. The privacy page says so in its "What is recorded" section and table. Questions logged before this have no context; the usage page marks a question asked within 10 minutes of the one before as a possible follow-up. Martin, 2026-10-10: "lets go with your suggestion".

**Revisit if** a visitor objects to the linkage, or a need arises to link more than one previous question.

### D-255 — The model-free reversion time is checked four ways and a wet/dry split; Script 44's pre-planting sensitivity uses the open-dune analogue; a plantation-drawn store is tested on a pre-canopy ramp and is not supported

*2026-10-10*

(1) Script 48 1.6.0 emits, beside the published lag-1 estimate: the estimate after a linear trend is removed (fitted jointly with the calendar-month means); the Yule–Walker noise correction ρ₂/ρ₁ (D-109), alone and detrended; an SGI-style estimate (residual divided by the calendar month's SD; Bloomfield and Marchant 2013); and a threshold AR(1) wet/dry split, fitted only with at least `ASYM_MIN_PAIRS` pairs of each sign and judged at `ASYM_ALPHA` (Martin 17:06: 24 pairs, p < 0.05; linear trend only; no year split, because D-190 and D-216/D-221 settle that; SGI as a fifth estimate). The rule fixed before the run held: every estimate lies nearer Model B than Model A, so §5.2 and D-217 stand. No well's split is significant, and the symmetric model is kept. (2) Script 44 1.12.0 runs C4 wells on C3 and C5 wells on C2 (`PRECANOPY_ANALOGUE`). The C2-for-all version is retired (Martin 17:11, "replace"); the cited own-coefficient keys are unchanged. (3) Script 50 1.8.0 E8g ramps the coefficients along a logistic canopy share. The share is `PRECANOPY_W_TAILS` at planting and at closure, for planting years 1947, 1956 and 1965 and closure ages of 15 and 20 years (Forest Research, Corsican pine). That gives six cases per forest cluster. The ramped effective recharge β₁(t)P − β₂(t)PET is fed to the single and two-store responses, against the same with the forest coefficients throughout. The rule is strict and was fixed before the run (Martin 17:11): supported only if every case's two-store fit beats the better forest-throughout fit by `TWO_STORE_BIC_STRONG`, holds the forward split and shrinks |2006–08 residual|. **Result: not supported at C4 or C5 (0 of 6 cases at each; `precanopy_*` in 50_report_numbers.csv).** At C4, planting in 1956 or 1965 gives a slow store that fits better and cuts the early residual, but its forward split fails badly. At C5, one case comes within the BIC bar and no other case shows a slow store.

**Revisit if** NRW sub-compartment planting dates arrive; Martin's view that closure takes longer than 20 years on the Newborough dunes is to be tested (the C4 1965 cases improve with later closure); a well's wet/dry split becomes significant on a longer record; E8 itself is ever rerun with the multi-start (its single-start two-store rows may be local optima).

### D-256 — Paper M: elevation and depth frames are indistinguishable on fit; depth below ground is preferred because it keeps the drainage term identified

*2026-10-10*

Martin 12:03, "indistinguishable on fit; depth preferred because it keeps β₃ identified", plus one sentence in §4.7 saying the MHW datum is a single elevation and so one point of §4.6's sweep, expressed as a depth at each well. §4.6's last sentence now reads that the frames are indistinguishable on fit and depth is preferred because it keeps the drainage term identified, consistent with a base that follows the topography. Paper M v1_8.

**Revisit if** a borehole or geophysical base is measured; an elevation datum is found at which β₃ stays identified at every well with no loss of fit.

### D-257 — Git holds the files in use: superseded versions of binaries are stripped from history after a full backup, gh-pages keeps no history, and regenerable caches stay out of both repositories

*2026-10-11*

Martin, 2026-10-11, answering the three questions put after the survey, on figures: "Really we should just keep the figures that are in use we don't really need the historic figures but maybe it's nice to keep a backup"; on PDFs: "Really the PDFs are the final published documents the odts are just backups"; on the rewrite: "Yes, prepare it for me to run". So: current figures, published PDFs and the presentation film stay tracked on main (Zenodo snapshots keep including them); superseded versions of binary files are stripped from the public history by `tools/slim_history.sh`, keeping every version in a branch tip, a release tag, or embedded in a current ODT, after writing a verified bundle of the full history; gh-pages is one commit with no parent, replaced on each publish; the regenerable caches listed in `.gitignore` (Sentinel scene cache, animation frames, array caches, trial films) stay on disk and out of the private repository and its history. A slim runs when GitHub reports the public repository over 1.5 GB or the private one over 1 GB.

**Revisit if** a journal or reviewer asks for the version history of a figure or PDF (the bundles hold it); GitHub changes its size guidance; a slim is needed more often than monthly.

### D-258 — Paper M has a plain-language companion, a versioned document whose numbers are the paper's own fields

*2026-10-12*

`docs/papers/paper_M/PaperM_plain_v1_0.odt`, versioned like the paper and held under the same claim (`doc:PaperM` now covers the families PaperM and PaperM_plain). It follows the paper section by section in the voice of the paper's plain-language summary, English only, no equations and no figures, with a glossary. Built by `tools/field_md_build.py` from markdown whose every number is a token resolved to the paper's own field (47 numbers, 40 fields, none new), so the companion and the paper always quote the same value. Registered in `refresh_mirrors` (mirror `text/PaperM_plain.md`), `doc_tier.csv` (phase 2, live) and `doc_lock`. No published PDF while Paper M has none; the public chatbot already excludes `docs/papers/*`.

**Revisit if** Paper M is submitted (the companion becomes the journal's plain-language summary source, or is published beside it); Welsh or Polish versions are wanted (as the public summaries); figures are wanted.

### D-259 — The drainage share is reported with its uncertainty: a range over the plateau, and the fitted-base value beside it

*2026-10-12*

Paper M v1_14 adds Table 3, the drainage share per cluster under each source of uncertainty: the centroid fit at the identification floor, the network datum and the deepest datum swept (Script 03); and, across the cluster's wells on their full records, the median and 10th-90th percentiles under Model A at the network datum, Model A at each well's depth to MHW, and Model B (Script 48 1.7.0, additive emits). The abstract and conclusions state the share as the plateau range (24-89 % across the units) with the fitted-base value beside it (29-60 %); §7.1 says the form is the larger uncertainty and that the no-intercept form on the plateau remains the basis for the partition (§5.7), reported with that condition. Martin, 23:17 "it might need a sperate table, but yes go ahead", 23:19 "lets go ahead", 23:28 "yes please" to option 1 (state Model A's range with its condition and the fitted-base value).

**Revisit if** an independent flux measurement (drainage, evapotranspiration or recharge) at the site; a confidence interval for the share from the coefficients' covariance is computed (not yet, noted in Table 3's caption).

### D-260 — The forest forcing test (E10): whether C4's poor forecasting is the drainage or the forcing is not resolved

*2026-10-14*

Script 50 1.9.0 adds E10. Every C4 and C5 reference well is fitted on its full record, both forms, under F0 (observed), F1 (rainfall less FOREST_INTERCEPTION), F2 (interception scaled by Script 41's canopy index: clearfell region at clearfell_common.EDGE_WELLS, forest_control elsewhere) and F3 (F2 with a post-felling evaporation coefficient at the edge wells). Rule fixed before the run (Martin 22:05 "1- 0.1, 2 agreed, 3 - yes to both. 4 script 50"; 22:08 "f3" for interception scaled by the canopy rather than PET): supported if the best of F1-F3 by summed Model A BIC raises the median forward NSE by FORCING_NSE_GAIN, makes Model B's β₃ identified at a majority and shrinks the summer-minus-winter residual; not supported if no forcing raises it; not resolved otherwise. Result: **not resolved at C4 and C5**. Two variants added after the run at Martin's request (22:18 "b for the forest"), outside the rule and reported as post hoc: F2e (edge wells only) and F2s (the inner wells' canopy replaced by one step at the felling, a placebo). Paper M v1_15 §5.5 and §8.5 and Methods Supplement v2_0_96 S.23f state the test and result (Martin 2026-10-14 03:36 "I approve the edits").

**Revisit if** a measured forest evapotranspiration or interception series at the site; a canopy index whose forest-control variation exceeds imagery noise; a forcing that varies within the year by canopy (seasonal interception) rather than a fraction of the monthly total.

### D-261 — What Ranwell's 1951–53 readings need of the model, and what could supply it (E11): exploration; no documented cause matches

*2026-10-14*

Script 50 1.10.0 adds E11, reported as exploration (its results were seen before it was written; no rule). The need: Script 44's pairings with β₁, β₂, β₃ scaled over RANWELL_NEED_K*_GRID, singly and jointly (`ranwell_need_*`). The candidates: measured (seasonality, the years before, the model's memory, on-site rain, the pipe's foot, the swing then and now, and today's forest: open-ground coefficients beyond its drawdown reach against within it, applied to the pairs within it; Martin 09:53 "We don't seem to have included the forest in that table") and from the literature (`data/ranwell_epoch_candidates.csv`: the open dune's cover, the young plantation, forestry drains, the lake outlet, sea level), each sized against the need (`50_29`). Paper M v1_17 §6.5 (two paragraphs) and §8.5 (one clause); Methods Supplement v2_0_97 S.23f.

**Revisit if** a record of drainage works for the 1947–65 plantation or of Llyn Rhos-Ddu's outlet levels in the 1950s (Forestry Commission or NRW archives); Ranwell's original readings rather than values digitized from his figures; a quantified cover change for the slack floors themselves rather than the mobile dune.

### D-262 — Paper 1 Table 3 shows the total evaporative loss, I + ET, beside ET after interception

*2026-10-14*

Script 16 1.10.0 emits ET_total_mid/lo/hi_mm_yr = I + ET in `16_water_bal_vol_table.csv` (no existing column moves); Paper 1 v1_75 Table 3 gains an "I + ET (mid)" column (`tools/table_configs.py` 1.19.0, paper1/Table3), the caption says what ET excludes and that the total is computed before rounding, and §4.5 states the totals: C4 near PET and well above C2, C5 similar to C2, and C2's mid-point the least certain because the two partitioning methods disagree most there. Martin 21:28 "add the 1 +et column". Paper 1 v1_76 §4.5 adds (Martin 2026-10-15 05:34): at C2 and C4 the recession estimate lies outside the SSM drainage share across the admissible datum (`16_water_bal_rec_table.csv`: Rec_drain_frac against SSM_drain_frac_min_datum/_max_datum), so the split there depends on the method more than on the datum. Extended to the report (Martin 2026-10-15 04:55 "update the report too and ship"): report9 Table 1.7 (report9/Table5) gains "I + ET mid (mm/yr)", its caption the same sentence, and §4.2.3 the same totals as number fields (six new rows in tools/number_fields.csv).

**Revisit if** a measured interception or forest evapotranspiration series at the site (see D-260); a partition method that narrows C2's range.

### D-263 — Canopy measured at the forest wells: within the imagery, β₂ follows elevation and not canopy

*2026-10-15*

Script 41 2.16.0 reads the canopy texture index (0 open ground, 1 mature conifer, in-frame) in a CANOPY_WELL_BUFFER_M (30 m) disc around each C4/C5 well, marker pixels masked and the compartment gates applied, and tests β₂ (Table 7 basis, 07_coeff_maps_data.csv) against canopy and elevation by partial correlation on the pre-felling aerial frames, with sensitivity at 20 and 50 m. Rule fixed before the run (Martin 06:38 "30m, and the prefelling test, fis before the run"): not separable if |r(canopy, elevation)| > WELL_CANOPY_COLLINEAR_R; elevation stands if the partial of β₂ on elevation given canopy has p < WELL_CANOPY_TEST_P and the partial on canopy given elevation does not; canopy contributes if the latter is significant. Result: **elevation stands** at all three radii, on all fourteen wells at 30 and 50 m (twelve at 20 m, where two discs fall under CANOPY_MIN_REGION_PX once the markers are masked).

**Revisit if** a canopy-fraction measurement (LiDAR canopy height or cover) rather than texture; a per-well β₂ basis other than the comparison window giving a different ordering.

### D-264 — Dipwell names are written in capitals in document prose; code literals keep the code's spelling

*2026-10-15*

A dipwell name in document prose is written with its prefix in capitals and any suffix letter in lower case (CEH3, NW8b, T41a, WMC3, D25), as the corpus already mostly did. A name inside a code literal — a config list after "=", "[" or "{" (CLIMATE_CONTROLS = ceh9, nw7 …), a file name, or a script identifier — keeps the code's spelling, because a document that cites code must match the code. A name already written all in capitals (NW8B) is left as written. Applied by text node only, through odt_edit: Paper 1 v1_77/v1_78, its SI v1_30/v1_31, Methods Supplement v2_0_99, Supplementary Material v1_53.

**Revisit if** a style guide of the target journal that sets another convention.

### D-265 — Paper 1 has a plain-language companion, a versioned document whose numbers are typed from the paper

*2026-10-15*

`docs/papers/paper_1/Paper1_plain_v1_0.odt`, versioned like the paper and held under the same claim (`doc:Paper1` covers the families Paper1 and Paper1_plain). It follows the paper's argument in eleven sections and a glossary, in the voice of the paper's plain-language summary, English only, no equations and no figures, and says at the top that where the two seem to differ the paper is right. Built by `tools/field_md_build.py` from markdown with no field tokens: its numbers are typed as the paper types them, because Paper 1 is not yet converted to fields (D-219) and a companion whose fields moved with the pipeline would run ahead of the paper it explains. Registered in `refresh_mirrors` (mirror `text/Paper1_plain.md`, inside the drift net), `doc_tier.csv` (phase 2, live) and `doc_lock`. No published PDF yet. Paper 1 v1_79 corrects the one Methods sentence (3.6) that still called the forest canopy broadly uniform after D-263 measured it.

**Revisit if** Paper 1 is converted to number fields (the companion converts in the same pass, so the two stay in step); Paper 1 is submitted (a published PDF, or the journal's plain-language summary); Welsh or Polish versions, or figures, are wanted.

### D-266 — A two-store fit reports a store's time scale only where the fit identifies it

*2026-10-15*

Script 50 1.11.0. In E8 (50_12) and E8g (50_26), a store carrying less than `TWO_STORE_SHARE_MIN` of the response has its e-folding time (and its SE) emitted as NaN, the fitted value kept in `fast/slow_efold_months_raw` with `fast/slow_identified`; an identified time within `TWO_STORE_BOUND_TOL` of its fitting bound is flagged `fast/slow_at_bound` (lower/upper) and reads as a limit. The `two_store_C*_slow_efold_months` report numbers follow. No fit, share, BIC, split NSE or verdict changes. Factual correction made with it: in all ten E8 fits one store carries the whole response, but under AR(1) at C4 it is the slow store (share 0.99999, about 69 months, close to the one-store 73), so "the fit sent the slow store's share to zero at every cluster" (D-231, Paper M §6.6 to v1_17) is wrong there; Paper M v1_18 says the fit put essentially all of the response through one store.

**Revisit if** a two-store fit with both shares between the threshold and its complement is quoted (then its SEs, not this rule, decide what may be said); pastas changes the DoubleExponential parametrization.

### D-267 — The hindcast film tells one story: its closing slides no longer explain the datum, and the 1960s are "about twice" the other decades

*2026-10-16*

Script 47 1.9.1 (film_text_{en,cy,pl} 1.0.1): the datum paragraph (`more_p4`) is removed, and the 1960s claim reads "about twice". The film still runs Model A at the project datum on the cluster coefficients (D-230 unchanged); model, calibration and frames are unchanged.

**Revisit if** Paper M adopts a datum other than the project datum for forward runs; the film's decade order changes under the published form; a reader needs the datum explained in the film itself.

### D-268 — Hindcast and forecast skill tested on both fitting bases, per well and per cluster centroid (E12)

*2026-10-16*

Script 50 1.12.0, E12. Each of Paper M's three skill tests (the CCW 1989–96 hindcast fitted on the full modern record, the Ranwell 1951–53 hindcast fitted on the comparison window and scored as Script 44 scores it, and Script 48's split-sample test in both directions) runs on each well's own coefficients and on its cluster centroid's, fitted on the same span, both forms at the network datum. A centroid run at a well is shifted by the well–centroid mean difference over the fitted months (as E8 runs a centroid at a well), so the test scores the dynamics rather than the cluster's mean level. Rule fixed before the run, per form: on a test the cluster basis holds if its median score is within `BASIS_TOL_NSE` of the per-well basis or better (CCW: and its median |bias| within `BASIS_TOL_BIAS_M` or smaller; split: in both directions); verdict 2 "cluster better for transfer" (holds on all three and better by more than the tolerance on CCW or Ranwell), 1 "basis-robust", 0 "basis matters". Outputs 50_30_basis_by_test.csv and `basis_*` report numbers; the per-well arm reproduces 48_04 exactly and 44_04 to 1e-6. Factual correction with it: Paper M §3 said the wells cluster "by their per-well coefficients"; Script 02 clusters the monthly level series (Ward's linkage on 1 − Pearson r) before any model is fitted, as Paper 1 and the Methods Supplement say. Paper M v1_19 corrects it.

**Revisit if** the partition changes (D-196 Revisit-if); a centroid built otherwise than as the member mean (weighted, or of anomalies) is proposed; the Ranwell pairings change.

### D-269 — The public chatbot answers in plain language for local visitors

*2026-10-17*

`tools/chat_rules.md` gains a plain-language section: a direct one- or two-sentence answer first, at most three short points, under about 150 words unless the visitor asks for more; no technical terms (Model A/B, beta, datum, specific yield, AOD, BACI, cluster codes) unless the visitor used them, otherwise explained in a few words; only the one or two numbers that matter, rounded, with small level changes in centimetres; uncertainty said plainly; an offer of the detail at the end. Rounding and metres-to-centimetres are the only conversions allowed; the exact value stays behind the citation. Martin, 2026-10-17: "the chat bot needs to give answers in plainer and clearer language".

**Revisit if** feedback marks rounded or simplified answers wrong, or NRW or specialist users ask for the technical form (a separate mode would then be the answer, not a reversal).

### D-270 — Paper 2 has a plain-language companion, as Paper 1 has (D-265)

*2026-10-17*

`docs/papers/paper_2/Paper2_plain_v1_0.odt`, versioned like the paper and held under the same claim (`doc:Paper2` covers Hollingham_2026_Paper2_amended and Paper2_plain). Eleven sections and a glossary following Paper 2 v38 in the voice of Paper 1's companion; no equations or figures; numbers typed as the paper types them (Paper 2 has no fields), every one checked against the v38 mirror. Built by `field_md_build.py` with no tokens; registered in `refresh_mirrors` (mirror `text/Paper2_plain.md`), `doc_tier.csv` (phase 2, live) and `doc_lock`. No published PDF yet.

**Revisit if** Paper 2 is converted to number fields (the companion converts with it); Paper 2 is submitted; Welsh or Polish versions, or figures, are wanted.

### D-271 — The model-free settling time is quoted per cluster, not as the network median

*2026-10-18*

Paper 1 (v1_80, the low-pass-filter paragraph) and its companion (Paper1_plain v1_1, §6) quote the five cluster values as number fields, the network median kept in brackets in Paper 1. Both now name the quantity as the time a departure takes to shrink to about a third (the e-folding time), not "to return to its mean". The companion says the gap to the half-life is widest in the open dune and narrowest in the Coastal Forest. These are Paper 1's first number fields (a declarations block is added to the ODT).

**Revisit if** Script 48's per-cluster medians move materially.

### D-272 — The Ranwell hindcast on the cluster basis is answered by E12 (D-268); T-124 closes

*2026-10-20*

The spec route was taken and delivered. D-268's E12 (Script 50 1.12.0) runs the Ranwell test on both bases and both forms, with a rule fixed before the run, and Paper M v1_20 §6.7 reports it as fields. Under Model A the cluster basis holds (headline pairings 0.49 against 0.46, all 11 pairings 0.70 against 0.57); under Model B it holds too. No separate §6.5 sentence and no Script 44 emit are needed. The exploratory note (`NRG_findings_ranwell_cluster_basis_2026-10-16.md`) stays as the exploration that prompted the test, not as evidence.

**Revisit if** the D-268 Revisit-if conditions (the partition, the centroid construction or the Ranwell pairings change).

### D-273 — E13: no evaporation estimate explains the 2006-08 excess; a beta_1 break is a lead, not supported

*2026-10-23*

Script 50 1.13.0, E13, opt-in tier X like E8–E12. Hargreaves, FAO-56 Priestley–Taylor and Makkink (from the Valley monthly record) on the full climate span, and FAO-56 Penman–Monteith built daily from MIDAS Open hourly weather and radiation (with wind, then vapour pressure, held at their day-of-year means) on the MIDAS span with Thornthwaite re-run there, each replacing Thornthwaite in Model A and Model B at every cluster centroid. The rule, fixed before the first (scratch) run: an estimate explains the excess only if, at C3, C4 and C5 under Model A, it removes at least `E13_EXCESS_SHARE` of the 2006–08 excess, worsens the forward RMSE by no more than `E13_RMSE_TOL`, and does not move the CCW 1989–96 hindcast further from the readings. A beta_1 break, profiled per well over `E13_BREAK_WINDOW`, is supported only if a majority of the wells have a positive pre-break change whose 95% interval excludes zero and the median share removed reaches `E13_EXCESS_SHARE`. A fit with beta_3 <= 0 has no restoring drainage and is flagged unstable and never read (Model B at C4 under every alternative estimate; CEH14 in the break). **Result:** every evaporation estimate is not supported (values in `50_32_e13_pet_by_cluster.csv` and the `e13_*` report numbers); the weather of 2006–08 was ordinary on every measure the Valley record holds (`50_34`). The beta_1 break is not supported by the rule, but the wells where it is resolved are the western, forest-edge and coastal wells nearest the fellings and the shore, the place pattern D-235 found (`50_33`).

**Revisit if** an on-site or nearer weather record for 2005–10 is found; a lake level record before November 2010 is found; the partition changes (D-196); Kath McNulty's forest operation records show work in 2005–09 near the resolved wells (then the break is re-read against them).

### D-274 — Penman-Monteith against Thornthwaite at Valley; it does not resolve the residual seasonality (E13b)

*2026-10-24*

Script 50 1.14.0, E13b, beside E13 (D-273). (1) Each PET series against Thornthwaite over the MIDAS span and over the complete years with measured radiation: annual mean and ratio, each calendar month, correlations, OLS trend, first and last `E13B_WINDOW_YEARS` and the temperature elasticity (`50_36`, figure `50_37`). (2) Script 24's residual-seasonality test re-run with Thornthwaite and with Penman–Monteith on the same span at Script 24's own wells, reproducing Script 24 exactly on the full record (`50_38`); the rule fixed before the formal run: Penman–Monteith resolves the seasonality only if it lowers the median amplitude, leaves no cluster significant where Thornthwaite's is, and does not raise the median residual RMSE. (3) The MIDAS inputs year by year (`50_39`). **Results:** the annual totals agree within about 1% (both bases); the seasonal shape differs (Penman–Monteith about 1.3 x Thornthwaite in January to April and about 0.83 x in July to October); Penman–Monteith does not resolve the residual seasonality, it enlarges it (verdict "does not resolve"). **The Penman–Monteith inputs are not homogeneous before measured radiation** (wind steps about 1964 and 1987; dew point 1973–77 well below the daily minimum), so its trend is read on the measured-radiation years only.

**Revisit if** a homogenized wind and humidity record for Valley is used; an on-site or nearer weather record is found; the report adopts a different reference surface.

### D-275 — Gaps are filled from the nearest cluster-mate, tested against hidden months; the 1989–96 grouping is not shown to be durable (Script 51)

*2026-10-24*

Script 51, registered last (Phase 20, tier X, opt-in; 61 steps, 20 phases). - **Part 1, the cross-decade test.** The CCW wells with a confirmed modern match are clustered on 1989–96 alone by Script 02's method and compared with the modern clusters, with Martin's chart groups (`data/ccw_similarity_groups_martin.csv`) beside them. - **Part 2, the hold-out test.** Two windows are hidden in turn (from `GAPFILL_EARLY_START`, and ending at `REFERENCE_CUTOFF_DATE`) and filled under five rules: nearest, best-correlated, nearest cluster-mate, cluster median, and Model A as reference. Membership never sees the hidden months, and twins are excluded from the headline. The rule is adopted by a rule fixed before the run (`GAPFILL_RULE_ORDER`). - **Part 3, two products.** The tested product: the donor is read in `GAPFILL_MIN_WINDOW_COVER` of the gap. The partial product adds `GAPFILL_PRODUCT_PARTIAL_COVER` donors for gaps the tested rule leaves empty, and never replaces a tested fill. - **Results** (values in `51_report_numbers.csv`): - the nearest cluster-mate is adopted, with the lowest pooled spring-level error; - a measured donor beats the climate model in both windows, the early one included, where the model cannot carry the excess; - error rises with donor distance; - the 1989–96 grouping is not shown to be durable. As run, its agreement with the modern clusters is no better than chance, while the same wells clustered on their modern record recover the partition (a control added after the first run, outside the rule). - Many early CCW readings sit at the foot of the pipe (Martin, 23:18). Keeping those readings at the pipe base, or leaving out the most-censored wells, raises the agreement noticeably but not significantly (sensitivities outside the rule, `gapfill_ccw_sens_*`). With twelve wells the test is weak, so the verdict is "not shown", not "shown to differ". - **Thresholds.** The proposed `DONOR_MIN_R` and the 80% cover were kept after the run showed they leave CEH22, CEH23 and CEH26 unfilled (Martin, 23:05); the partial product fills CEH23 and CEH26. - **Where it goes.** The report carries it in existing chapters (Methods, Results, Discussion, Limitations), and Papers 1 and M follow from the report. Reconstructed levels feed no other step.

**Revisit if** - the hold-out ranking of the rules changes on a longer record; - a reconstructed well's later measured record disagrees with its reconstruction by more than the tested error; - more CCW-era wells are identified; - the partition changes (D-196).

### D-276 — E14: the near-forest drift in the CCW 1989–96 hindcast is not supported (Script 53)

*2026-10-25*

Script 53, by the rule fixed before the run. - **Method.** Each admitted well's residual slope over 1989-05 to 1996-04 is set against its distance to today's forest edge, on both coefficient bases. The headline basis reproduces 39_02 exactly. - **Verdict: not supported.** Values in `53_report_numbers.csv` (`e14_*`). - Test 1 fails: the rank correlation is negative but not significant. - Test 2 fails: the near-minus-far difference is positive but its interval spans zero. - Test 3 fails: the interval clears zero in only 2 of the 9 single-well drops. - Test 4 fails: the full-record basis gives the same. - **Dating.** Run, but carries no report key, because the verdict is not supported.

**Revisit if** - more CCW-era wells near the forest are confirmed; - a dated record of forest operations in 1989–96 (Kath McNulty's records) gives a specific event to test against; - the coefficients change materially (D-196, D-007).

### D-277 — E15: dry-year hysteresis does not explain the 2006–08 excess; the lump does not recur after 2022 (Script 54)

*2026-10-25*

Script 54, by the rule fixed before the run. - **Method.** - Dry-to-wet sequences and control wet years are chosen from the climate alone. - The response model is E13's free-running single store. It reproduces `e13_excess_thornthwaite_full_C*` exactly. - Each window's response is its mean residual against the months in no window. - **Verdict: not supported.** Values in `54_report_numbers.csv` (`e15_*`). - 2022 → 2023–24, a near copy of 2005–07, shows no lump: it reaches half the 2005 response at none of C2–C5. - Test 2 (sequences above controls) passes, but only through the 2005 sequence itself. - **Two classification points, settled before any residual was read and recorded here:** - With 1941 excluded as incomplete, 2011 sits just above the dry cut-off, so 2013 is a control, not a sequence. Counted as a sequence it would also fail (at most 0.34 of the 2005 response, at C4). - 2008 is a control by the rule as approved, though the spec's illustrative list omitted it.

**Revisit if** - a later dry-to-wet sequence in the record shows the lump; - a mechanism is proposed that would act after 2005 but not after 2022; - the E13 single store is replaced as the excess's measure.

### D-278 — Martin's Newborough weather station shows the warren's rain close to RAF Valley's; no rainfall-gradient test is run on it

*2026-10-25*

The station's daily record is committed as `data/wu_ianglese3_daily.csv` (provenance `data/WU_IANGLESE3_PROVENANCE.md`; the raw JSON stays on the L14), and no rule-based rainfall-gradient test is run on it. - **What it shows** (descriptive, `tools/wu_station.py ratio`): - over 2012–2020 (94 complete months) the station has 1.05 times RAF Valley's rain (monthly r 0.75), alike in winter and summer; - Llyn Alaw has 1.27 times Valley's over the same months; - the station's yearly ratio to Valley runs from 0.77 to 1.41.

**Revisit if** - an on-site or nearby gauge with 2005–09 data is found; - the station's archive turns out to hold more than was downloaded; - a test of rain amount, rather than event structure, against Llyn Alaw is proposed.

### D-279 — Paper M is restructured around forecasting, tested by hindcasts; datum, sea level and depth-dependent ET reduced to caveats

*2026-10-26*

Paper M v1_27 follows `claude/NRG_spec_PaperM_restructure_2026-10-26.md`. §4 "Can the record forecast?" is the centre: split-sample skill within the recorded climate, the CCW 1989–96 and Ranwell 1951–53 hindcasts as the test of a different climate, record length, cluster basis, which form to forecast with, and UKCP18 RCP8.5 projections (2050s inside the hindcast-tested range, 2080s reported as a Model A / Model B pair, labelled extrapolation). The datum, physical datum and Model B identification move to a shorter §5. §6 becomes a procedure for managers. - Moved out of the main text, with pointers to the Methods Supplement: the second-store tests (old §6.6, S.23f), the Ranwell cause search beyond one paragraph, the elevation-regression frame test, Table 3 (drainage share under each source of uncertainty) and most of the datum-sweep detail. Three references no longer cited are dropped (Forest Research n.d.; Met Office 2024; Minderman and Leeflang 1968). - New: a groundwater-ET caveat in §2.4 and §7.4 — Model A's drainage share leans high because evaporation from a shallow water table varies with head and is booked to β₃. - The sea-level paragraph proposed for old §4.6 is dropped: old §4.7 (mean high water) already makes the physical-datum case.

**Revisit if** - the journal's limit turns out materially lower or higher than 8,000 words; - a reviewer asks for the partition or second-store analysis in the main text; - the 2050s figures or the "2050s ≈ 1989–96 water balance" statement fail to trace once emitted (owed, below).

### D-280 — The depth-dependent model becomes the third projection form, beside Model A and Model B

*2026-10-27*

- κ per well is its cluster's comparison-window κ (Script 15), not a per-well grid search; β₁–β₃ refitted per well on the comparison window; a set is used only where identified (β₁, β₂ > 0; β₃ by Script 48's rule). - The sustained response, which has no closed form under the nonlinear PET term, is the difference of two periodic steady states (`model_utils.sustained_monthly_response_ddp`); at κ = 0 it equals the closed form (gate: `projection_check_ddp_k0_vs_closed_form`). - The three forms are compared on the wells where all three project (the "trio"); the existing Model A / Model B pair keys are unchanged. - Viewer: a third Response mode, climate scenarios only; forest-management scenarios are withheld under it. - Script 16 carries the depth-dependent drainage share (full record) as an additive third estimator; it does not enter the published midpoint or range.

**Revisit if** a per-well κ becomes identifiable (a longer window); the depth-dependent form is adopted as the operational model; the projections are rerun with a different datum.

### D-281 — The comparison window is a fixed calendar span, and dry months are censored observations

*2026-10-27*

- The window is the last `LCSC_DATA_LIMIT` calendar months ending at the last aligned month (`build_ssm_frame`, `last_calendar_months`); a complete window is unchanged. - A month a well was found dry (`dry_recorded`, `dry_inferred`) is an observation h ≤ c, fitted by censored maximum likelihood (`fit_ssm_censored`: the state equation's Gaussian path, the GHK orthant on fixed Sobol draws); with no dry month the fit is OLS's own. - The bound c is the month's dry depth less the upstand (dry depths are sounded from the pipe top); with no depth recorded, the well's floor, the deeper of its deepest measured reading and its deepest recorded dry depth. - Both bases, full record and comparison window, are censored. Rollout in three tiers: (1) Script 03 per-well and centroid fits and the refits behind the projections and viewer (15, 50, 19); (2) the forecast tests, scored on read months only; (3) diagnostics and Pastas keep excluding dry months, labelled in `tools/record_basis.csv`. - Cluster centroids: a dry member-month is filled before averaging with its censored expected level, centred on its nearest cluster-mate's measured level (the donor rule of Script 51) where one was read that month, otherwise on the well's own censored fit; then the centroid is fitted as now.

**Revisit if** the dipwell base depths are surveyed (the bound would then be the base, not the floor); a censored fit for the depth-dependent model or Pastas becomes available; the identity (no dry month reproduces OLS) fails.

### D-282 — Can a short record place a new well? A pre-registered placement arm in E12

*2026-10-27*

Script 50 1.17.0 E12b. Each reference well is placed from its first `PLACEMENT_LENGTHS_MONTHS` (24, 36, 60) months alone, by its Pearson r with each cluster centroid built from the other members; it is shifted to that centroid over those months only, and run through E12's three tests on the placed cluster's coefficients. The split-sample test places and shifts from the first months of its training side, so no tested month informs the placement. E12's rule against the per-well basis decides.

**Revisit if** the partition changes; the placement rule changes (for example, a placement from location or vegetation instead of the hydrograph); tier 1 of D-281 moves the centroid coefficients.

### D-283 — The ET/drainage partition is estimated by Model B (Pastas-equivalent); Model A, the depth-dependent model and the recession ratio bracket it

*2026-10-27*

The mean loss partition (drainage share of the modelled loss) is quoted from Model B, the free-intercept form, fitted to each cluster centroid. Model A at the network datum, the depth-dependent model (Script 15) and the seasonal recession ratio (Script 16) are carried beside it as the bracket. Model A stays the published form for the coefficients, thresholds, hindcasts and the fixed-datum projection (D-217's other clauses stand). The forest clusters are quoted on the same footing, with interception (`FOREST_INTERCEPTION` of P) added to the evaporation as Script 16 already does.

**Revisit if** a direct drainage or ET measurement at the site; the depth-dependent model or a censored refit moves Model B's split outside the bracket; Model B's β₁ or β₂ loses identification at a cluster.

### D-284 — Every quoted partition, half-life or reversion time names the model form it comes from; form_label_lint enforces it

*2026-10-28*

Each document that quotes a loss partition, a drainage share, t½, an e-fold or a mean-reversion time states once which form each comes from (Model A, the no-intercept form at the network datum, for coefficients, t½, thresholds and projections; Model B, the free-intercept form, for the ET/drainage split, D-283; model-free for the observed reversion time), and every such sentence, table header or caption names its form. The values carry number fields (36 new rows in `tools/number_fields.csv`). Applied: report8, report9, report10, Methods Supplement v2_0_107, Paper 2 v42, Paper M v1_34 (tables v1_35), Paper M plain v1_4; `tools/table_configs.py` 1.20.0 (report9 Tables 1.7 and 1.5 headers and Model B fraction, Paper M Table 2 Model B share; paperM/Table3 retired, moved out by D-279). `tools/form_label_lint.py` 1.0.0 checks every registered partition/half-life field and typed value against a form word in its sentence, table or caption (exemptions in `tools/form_label_exempt.csv`); advisory in `check_all` until Paper 1 and its plain companion are labelled, then a gate.

**Revisit if** a single form is adopted for every quantity; the lint's form vocabulary misses a legitimate label (extend `FORM`, do not exempt).

### D-285 — The cluster characterisations follow Model B's split: C1 is evaporation-led, and C3 drains like C2 rather than more slowly

*2026-10-28*

C1 is characterised as evaporation-led under Model B (Model A, which puts most of the loss into drainage at the network datum, is stated beside it with its label, D-284); C3 is characterised as draining at the same rate as C2, its distinction carried by its lower recharge sensitivity and record, not by slower drainage. Every quoted figure is a number field. To apply: Paper 1 and Paper1_plain (cluster profiles, Table 3 headers), report10's C1 narrative, the Methods Supplement lines held to this answer.

**Revisit if** the full rerun after D-281 (Scripts 07, 08, 18, 20, 30) separates C2 and C3 in β₃ beyond their intervals, or moves C1's Model B drainage share above one half.

### D-286 — Model A(ii), one drainage base in elevation, is tested on the forward tests and not adopted: better on the drier epochs, worse on the within-record split and on beta_3's identification

*2026-10-28*

Script 50 1.19.0 E16 refits Model A with every well referred to one base z0 m AOD (a per-well datum of ground − z0; Script 03's grid, `DATUM_AOD_SWEEP_*`, and mean high water) and scores it on the forward tests on E5, E9 and E6's code paths (CCW 1989-96, Ranwell 1951-53 headline pairings, the within-record split, both directions), against Model A at `DRAINAGE_DATUM` on the same wells. Rule: z0* maximizes the median CCW NSE; A(ii) is adopted only if, at z0*, CCW NSE is at least as high, CCW |bias| no larger, Ranwell and split NSE no lower by more than `RECLEN_DATUM_NSE_TOL`, and no more wells have β₃ ≤ 0. Verdict **not adopted** (`e16_verdict`): A(ii) at `e16_z0_best_m_aod` hindcasts both drier epochs better (`e16_ccw_*`, `e16_ranwell_*`) but forecasts the within-record split worse, beyond the tolerance (`e16_split_nse_median_*`; C4 and C1 lose most), and loses β₃ at one more well (CEH13). The forward runs stay Model A at the depth datum (D-230 stands).

**Revisit if** the full rerun after D-281 or the tier-2 censoring moves the split comparison inside the tolerance; a further drier epoch with more wells; a measured base (borehole, geophysics, estuary discharge).

### D-287 — A drainage base per cluster, chosen from the modern record, is not supported by the drier epochs (E17)

*2026-10-28*

Script 50 1.20.0 E17 gives each cluster one base in elevation, chosen from the modern record only, so the drier epochs test it rather than choose it. Primary candidate S: the base on E16's grid maximizing the cluster's median within-record split NSE. Checks: R (median member-well R²-maximizing datum as an elevation) and B (median member-well Model B zero-drainage level as an elevation). Rule fixed before the run: a testable cluster (C1 by Ranwell; C2, C3, C5 by CCW; C3 also by Ranwell) passes if every well scored at the depth datum is still scored, its median NSE is at least as high and (CCW) its median |bias| no larger; supported if all pass and no more wells lose β₃; not supported if more than half fail. Verdict **not supported** (`e17_verdict`): C1 passes, C2, C3 and C5 fail (`e17_cluster_pass_C*`), and S loses β₃ at two more wells (`e17_n_beta3_nonpositive_*`). The forward runs stay Model A at the depth datum (D-230); Paper M keeps the depth datum's justification.

**Revisit if** a measured base (boreholes, geophysics, estuary discharge); more drier-epoch wells; the full rerun after D-281 or the tier-2 censoring changes a cluster's pass.

### D-288 — The benchmark keeps a well with at least BENCHMARK_MIN_WINDOW_MONTHS fitted months in the fixed comparison window

*2026-10-28*

Script 08 1.8.0 keeps a well with at least `BENCHMARK_MIN_WINDOW_MONTHS` (config 1.118.0) fitted months in the window and fits the TLM, Model A and Model B on the same rows; `Months_Used` records the count. Threshold set at 80 of 100 as proposed: 64 of the 66 reference wells qualify; CEH28 (72) and D25 (75) do not.

**Revisit if** the tier-2 censoring (D-281) reaches Script 08 (dry months then enter as bounds, and the TLM needs the same treatment); a threshold choice changes a cluster median by more than the reporting precision.

### D-289 — The hindcast film runs one rule, the open-dune warren's, fitted to every C1-C3 member well; the forest wells are left out of the run

*2026-10-29*

Script 03 1.29.0 fits Model A at the project datum, `HEADLINE_LAG`, full record, to the mean hydrograph of every member well of `config.FILM_WARREN_CLUSTERS` (C1-C3; each well counted once, from the D-281 dry-filled frame) and writes it with its seed (the mean over years of the centroid's `HINDCAST_SEED_MONTHS` minimum) to `03_22_warren_open_dune_coefficients.csv`, with `warren_open_*` report numbers. Script 47 1.10.0 runs that one rule once from 1930-12, seeded once; the quantile map to the reference network's observed median is unchanged. The wet-decade ratio (winter `FILM_DECADE_MONTHS` open water, spin-up excluded, the `FILM_WET_DECADE` mean over the median of the other decades' means) is emitted as `film_wet_decade_ratio` in `47_report_numbers.csv` and formatted into `says_p1` in all three languages; `m1_p2` gains one sentence naming the rule (film_text 1.0.2).

**Revisit if** the open-dune partition changes (FILM_WARREN_CLUSTERS); the tier-2 censoring (D-281) reaches the centroid fill; a reader needs the forest's own trajectory on the film.

### D-290 — A quantile map fitted on each well's modern record does not transfer to the CCW 1989-96 decade on the per-well basis (E18)

*2026-10-29*

Script 50 1.21.0 E18. Script 39's CCW protocol unchanged (each admitted well's own Model A at the project datum, full modern record, equilibrium seed, censored months dropped), and the same on E12's cluster basis; one continuous run per well; `utils.hindcast_utils.quantile_map` (Script 47's map, moved there unchanged, hindcast_utils 1.2.0) fitted on the run against the well's modern readings and applied unchanged to 1989-96. Rule fixed before the run (config `E18_*`), per basis: "transfers" if the median RMSE falls by at least `E18_RMSE_CUT_M`, the map lowers RMSE at a majority of wells, and the median |bias| is no larger than raw. Verdict on the primary (well) basis: **does not transfer** (`e_qm_transfers`): the median RMSE falls by more than the threshold and the median |bias| falls, but the map helps fewer than half the wells. On the cluster basis it helps a majority but the median RMSE falls by less than the threshold, so that basis fails too (`e_qm_*_cluster`).

**Revisit if** more drier-epoch wells; the tier-2 censoring (D-281) enters the CCW scoring; a map with fewer degrees of freedom (an offset or a linear map) is proposed as a test in its own right.

### D-291 — MSL9, the handbook's nine-year mean spring level, joins Script 26 as a rolling series beside MSL5, set against the whole handbook community table

*2026-10-30*

Script 26 1.27.0 Pass 4b. MSL9(y) is the mean of the valid annual spring levels (readings dated March-May, MSL_SPRING_MONTHS; 3 of 3 months, as MSL5) over hydrology years y-8..y, kept with at least `MSL9_MIN_YEARS_IN_WINDOW` (7) of `MSL9_WINDOW_YEARS` (9); rolling, per well, reference and extended tiers, MSL5_EXCLUDED_WELLS flagged and left out of the cluster and community tables as for MSL5. The whole of the handbook table (Denning et al. 2024 Table 2 = Jones et al. 2021 Table 1, values identical) is `config.HB_COMMUNITY_TABLE`; the SD15b/SD16 constants are asserted against it. Each included well is set against the table at two window ends, the handbook's (`MSL9_HANDBOOK_WINDOW_END`) and the latest in the network: the community whose MSL is nearest and the difference. A band of water regime, not a claim about the vegetation at the well. MSL5 and every other output unchanged.

**Revisit if** Stratford et al. (2014) or Laurence gives the handbook's window or completeness rule; the network before 2010 (few wells) makes the handbook window unrepresentative (its well count is `msl9_handbook_n_wells`).

### D-292 — The film's own correction does not pass E18's rule on CCW 1989-96 (E19); the film keeps its quantile map, caveated as untested before the wells

*2026-11-01*

Script 50 1.22.0 E19 (`--only-e19`; phase 17e in the full run). Script 47's `load_warren`, `run_recurrence`, `observed_median` and `calibrate` read unchanged through importlib, so the test is the film's construction, not a copy. Three arms against the median of the CCW wells Script 39 admits, over the months every one of them reads uncensored: raw, quantile-mapped, and offset only (the modern mean bias over the map's own calibration months). E18's rule, fixed before the run, per corrected arm: kept if the RMSE falls by at least `E18_RMSE_CUT_M`, the arm lowers RMSE in a majority of the D-207 hydrology years with at least `E19_MIN_MONTHS_PER_YEAR` scored months, and |bias| is no larger than raw. Outcome order: the map if it passes, else the offset, else neither. **Outcome: neither** (`e19_outcome`). The map lowers RMSE and |bias| and is better in a majority of years but its RMSE cut is short of the threshold; the offset barely moves anything. So, as agreed (C), the film keeps its map and its caveat says the correction is fitted on the well years and untested before them.

**Revisit if** a wetter independent epoch with readings (the only test of the wet end); a map with fewer degrees of freedom on the wet tail; the film's run changes again (D-289).

### D-293 — MSL9 is set against the handbook as bands, and the handbook's mean spring levels leave the MSL5 trajectories; the MSL9 report section waits for D-294

*2026-11-01 · **superseded***

Script 26 1.28.0. The handbook window stays the springs of 2006-2014 (`MSL9_HANDBOOK_WINDOW_END`). Wells are counted in bands bounded by the SD15b, SD16 and dune-grassland mean spring levels (`config.MSL9_BAND_COMMUNITIES`, levels read from `HB_COMMUNITY_TABLE`), not matched to a nearest community, because the table's community means bunch within a few centimetres; `msl9_*_n_band_*` and `msl9_band_edge_*` report numbers, `band` in `26_msl9_community.csv`. The handbook levels are nine-year means, so they no longer appear on any MSL5 figure (Script 26's MSL5 trajectories; Script 26c 1.6.0 panel a); the `msl5_hb_*` counts are still written and no longer quoted. MSL9 becomes report section 4.8.4 with its own figure, written per well under D-294 after the D-294 batch. A first insertion and renumbering on 2026-11-01 was reverted the same afternoon, unshipped; `tools/renumber_plan_msl9.csv` and `working/updates/T131_msl9_docedit_2026-11-01.py` are kept for the redo.

**Revisit if** the handbook or Laurence gives per-community ranges that separate the bunched communities; a five-year spring reference is published (D-190's Revisit-if).

### D-294 — Community water levels are compared well by well, never with a cluster mean

*2026-11-01 · **superseded***

The rule: (1) a community level is compared only with a single well's level, for the quantity it is a mean of (D-190, D-291); (2) results are per-well band counts, optionally by cluster; (3) cluster series stay for behaviour and change through time and carry no community lines; (4) per-well maps already comply. Built: `utils/community_bands.py` 1.0.0 (one banding rule); Script 14 1.12.0 (each reference well's annual extremes banded, `14_per_well_extremes.csv`, `14_per_well_band_counts.csv`, `14_per_well_summer_bands.png`, `wellband_*`; cluster figures lose bands, lines and the exceedance inset); Script 14b 2.0.0 (per-well summer-minimum OLS trends: wells below SD15b/SD16 at the last year of record and at `CROSSING_HORIZON_YEAR`, with the `CROSSING_CI` interval classing each well against SD16; `crossing_*` in `14b_report_numbers.csv`; `14b_per_well_crossing.png`); Script 26 1.29.0 (each well's four-year mean annual minimum banded per window-end, `26_curreli_min_well_bands.csv`, `curreli_min4_wells_*`); Script 26c 1.7.0 (Figure 45b per well); Script 26b 2.2.0 (no levels on the cluster projection panels). Audited, no change: Script 19's viewer ramp and Script 11b (per well and per cell), `living/newborough_report.py` (per well). The cluster outputs the documents still cite (`summer_min_*_SD*`, `14_winter_exceedance.csv`, the 14b bootstrap files, `26_curreli_min_cluster_threshold_summary.csv`) stay until the document batch rewrites them, then retire.

**Revisit if** the clusters are redefined on level (they would then be level classes and a cluster statement could be one about ground position); a community reference is published for a cluster-scale quantity.

### D-296 — Without surveyed slack floors, the dune-slack community levels are context in the Discussion, not a test in the Results; Section 4.8 reports the clusters' water-level trajectories

*2026-11-02*

(1) Results sections report the clusters' water-level trajectories (summer minimum, winter maximum, MSL5, the four-year mean annual minimum) as change through time and as order between clusters, with no community lines, counts or crossing years. (2) The Curreli et al. (2013) and Dune Managers Handbook v2 levels appear once, in the Discussion, as context: what they are, why this record is not set against them, the direction the trajectories point, the van Willegen quadrat check where the floor is surveyed, and a recommendation for a DGPS survey of the slack floor at each dipwell. (3) MSL9 report work stops: no Section 4.8.4. (4) The per-well banding of D-294, the slack-floor wells of D-295 (never shipped) and the per-well year-of-crossing count (14b 2.0.0) are retired.

**Revisit if** the slack floor is surveyed at the dipwells (DGPS or levelling) to better than about 0.1 m; or a validated floor surface with error well under the SD15b-SD16 spacing becomes available.

### D-297 — D-296 amended: the Curreli community depths stay on the maps as depths, and community statements are made where the floor is surveyed, at the van Willegen quadrats

*2026-11-02*

(1) The per-well maps (Figures 41, 43, 77) keep the Curreli et al. (2013) community-mean depths as class edges, labelled as the depth of each community mean, and keep the scrape-recoverable edges (config SD15b_REC, SD16_REC; D-201) labelled as a planning assumption. Captions state that a well's class is its depth below its own ground and indicates a community only where the well stands on the slack floor. Curreli stays the source for the summer and winter maps; the handbook levels remain the stated sensitivity (11b_threshold_source_sensitivity.csv). (2) In the Results a community statement is made only at the van Willegen quadrats, whose ground is surveyed: each quadrat's four-year mean annual minimum on its own quadrat-referenced level (the pipeline level less the quadrat's datum offset, Table S7.2) against SD15b/SD16 (Script 26). (3) Elsewhere D-296 stands: the clusters are reported as trajectories, and Section 2's "reference frame for all hydrological assessments" becomes the reference where the floor is known and the context elsewhere.

**Revisit if** the floor is surveyed at the other dipwells (D-296's Revisit-if), when the community statement extends to them.

### D-298 — Cloud sessions are the default for working sessions; the L14 is asked for only for what a session's own probe shows it cannot do

*2026-11-03*

D-227 and D-233 already made a cloud session a full machine of record; what was missing was a rule for when to use it. (1) A working session starts in the cloud: claude.ai/code on the environment holding `NRG_RCLONE_CONF_B64` by default, or a claude.ai chat session with both repositories attached with push access. (2) Before asking Martin to run anything on the L14, a session reads `notes/reference/SESSION_MODES.md` and runs its probe; it hands on only the step its session cannot do (in a chat session, an ODT step), never the whole job. (3) The L14 remains the machine for Martin's own LibreOffice review of a document, and a publishing machine while its LibreOffice is the recorded version.

**Revisit if** a chat session gains custom environment variables (it then reaches Drive and can ship); the cloud image's LibreOffice changes from the recorded version; GitHub access for the linked account is withdrawn.

### D-299 — A bridge session takes the document lock under the L14's own name, not the bridge VM's

*2026-11-03*

A bridge session takes the machine lock under the L14's own name (Martin, 2026-11-03 22:53, "yes please" to the proposal). `tools/doc_lock.py` 1.3.0: off the bridge every call records `USER@host` in `.git/nrg_machine` (untracked, inside the connected folder); on the bridge (`HOME` under `/sessions/`) the holder is read from that file, and `take` refuses when it is absent. `status` and `work_board` 1.1.0 flag any `rcw-*@claude` holder as a bridge lock under the wrong name. `NRG_DOC_LOCK_HOLDER` (a cloud ship's "cloud") still overrides.

**Revisit if** the bridge's home moves off `/sessions/`; the bridge gains Drive access (it could then archive itself); a second machine shares the L14's tree.

### D-300 — An unreadable claim is UNKNOWN, never free; staleness is measured from a claim's last activity; and the board is a page Martin can read from anywhere

*2026-11-04*

(1) **R1.** `doc_lock.store_state()` distinguishes three states — `PRESENT`, `ABSENT`, `PRESENT_NO_LOCK` — and an `ABSENT` private store makes every claim read `UNKNOWN`, never free. `take` and `release` refuse, quoting SESSION_MODES.md's two `add_repo` lines; `check_write` **refuses `doc:*`** and **warns but permits `pipeline` and `tools`**, so a deliberately public-only session still runs (`NRG_NO_PRIVATE_STORE=1` declares it, and the board says so in its first line). `PRESENT_NO_LOCK` is kept distinct because it is what a fresh clone of both repositories looks like before anyone has ever locked, and the first-ever `take` must stay possible. (2) **R2.** Freshness is probed with `git ls-remote`, never `git fetch`, and is off for `--gate` and `--json`. (3) **R3.** One block per repository: branch, HEAD, ahead/behind `origin/main`, whether origin has moved, last fetch, and uncommitted files grouped by covering claim; the private half is labelled `records (shared, merged row by row)` rather than given a claim name it can never have. (4) **R4.** Staleness is measured from a claim's **last activity**, not from `since`: every write passing a claim gate refreshes `touched` (`doc_lock.touch()`, throttled 60 s), and a claim is flagged `STALE` after 24 h and `ABANDONED` after 72 h. Flagging never releases anything. (5) **R5.** A claim records the session `mode` (derived) and `link` (given, never required). (6) **R6.** All three views: (b) `work_board --json` carries the board to `working/dashboard/emit_status.py` 1.2.0; (c) `work_board --digest` prints one line at the top of every session start; (a) `tools/board_artifact.py` renders the board as a private claude.ai artifact, and because a script cannot publish, a take or release leaves `working/.board_publish_owed` and `--check` tells the next session the page is behind. (7) **R7.** A forced **take** requires `--by` and is refused without it; a forced **release** defaults `--by` to `NRG_CHAT`; both append to `working/claim_overrides.csv` through `register_io`, append-only.

**Revisit if** the lock moves out of the private repository (the three states would collapse to one); a chat session gains custom environment variables and so always has Drive and the private half; claim metadata is wanted somewhere the public repository tracks (R6's constraint would have to be reopened first).

### D-301 — Every chat registers itself, and a queued job fires on the release that unblocks it

*2026-11-05*

(1) **Registration is compulsory and self-reported.** A chat registers in `working/chat_register.csv` (private, merged row by row through `register_io`) before its first claim or commit: name, kind, claim, mode, link, purpose, status, outcome. A row written for ANOTHER chat records `registered_by` and is marked **SEEDED** — it is not evidence that the chat read the rule, and its `mode` was derived from the registering session. Phase 1 **warns**; the refusal in `doc_lock take` (spec D3) waits until the habit exists, as spec §11 phase 4 says. (2) **A queue of jobs, in `working/job_queue.csv`**, each with a brief file (never a prompt inline), a claim, and conditions of five machine-checkable kinds (`claim_free:`, `job_done:`, `on_main:`, `task_done:`, `held_by_martin`). Four guards: nothing fires without the private store; never into a claim someone holds; one job per claim at a time; and never a brief nobody can read. (3) **A job does not fire itself.** It fires when something is already running — `doc_lock release`, or the HQ pass — so the honest guarantee is "on the release that unblocks it, or by the next morning". (4) **Per-section gate verdicts**: `check_all.sh` 1.34.0's `section` helper prints the same fifty headers and writes `scratch/check_all_summary.json`. (5) **The page** is one private artifact rendering live from its own `db`; its shell carries no data at all, so the public repository holds no claim metadata (D-300's R6 constraint). D7: the separate board page is folded in. (6) **The daily agent is a claude.ai scheduled cloud agent**, not a local scheduled task.

**Revisit if** an ad-hoc scheduled task gains a way to be woken from outside a session (the queue would then fire on its own, and §14's original design returns); a tool appears that can read another chat's state (the agent could then watch rather than audit); registration has run long enough to make the D3 refusal safe (spec §11 phase 4); the HQ page's db grows past what one batch write can carry.

### D-302 — The HQ agent reports and never intervenes, and says what it cannot see

*2026-11-05*

It **reports and never intervenes**. It releases no claim, edits nothing under another chat's claim, and pushes nothing but its own records: its handover entry, its snapshot, and the findings on the page. A serious finding goes to Martin's phone and stays on the page; the page is the durable record, so nothing depends on a notification arriving. And **a run that cannot read the private store writes nothing**: no snapshot, no history, no "all clear". It says which half it is missing and stops.

**Revisit if** Martin asks for a specific intervention (releasing a claim past the abandoned age is the likely first); a finding class becomes exact rather than inferential, in which case acting on that class alone could be reopened.

### D-303 — The water-balance residual analysis is adopted as a diagnostic, not a forecaster, and is never called "TLM"

*2026-11-05*

(1) It is **Script 55**, tier X, opt-in, Phase 22 — a **diagnostic, not a forecaster**. Its drainage share may be quoted as a fourth reading of §7.1's quantity; its free runs are reported to show what the step cannot do, never offered as predictions. (2) In documents it is always "**water-balance residual analysis**", with code prefix `wb_`, and **never bare "TLM"** — that name belongs to Script 08's traditional linear model, which fits free rainfall and PET coefficients and carries no drainage term (Paper 1 §3.5). The methods text states in one sentence that this is that model with its rainfall and PET coefficients set to 1/Sy, and that the residual is what is analysed. (3) The specific yield comes from Script 18's per-well `Sy_median`, fixed from outside the fit; Script 17's cluster values enter as a sensitivity only. There is **no default Sy**: a well without one is skipped, and the stage is skipped when the table is absent. (4) The drainage share is reported with the D-306 Sy bracket beside it.

**Revisit if** a direct specific-yield measurement replaces the fluctuation-method value (the share would stop needing a bracket); the step is given a drainage law that does not tie its level to the modern mean, at which point its standing as a forecaster could be reopened; Script 08's TLM is retired, which would free the name.

### D-304 — The forest interception fraction stays at 0.24, and the closure scan is reported as a test rather than a measurement

*2026-11-05*

**`FOREST_INTERCEPTION` stays at 0.24.** The documents report the closure scan as a test, with its two results and the reason they do not settle a value: C5 closes at **0.196**, consistent with the 0.20–0.24 range and the cluster that contains the measurement site; C4 closes at **0.146**, pointing lower but unresolved, because under the plantation the drainage shows no dependence on head at any fraction scanned, so its drainage law is a constant assumed rather than tested. λ, the Script 18 Sy and Figure 19 are untouched while this holds.

**Revisit if** the forest drainage law becomes testable rather than assumed (C4's closure would then mean something); a second interception measurement is made, at C4 or under a sparser canopy; `INTERCEPTION_TREATMENT.md`'s case (c) treatment is reopened.

### D-305 — C1's evapotranspiration shortfall is read as a receiving position on shallow till, not as a lake-proximity or ponding effect

*2026-11-05*

It is read as **C1's wells standing in receiving positions on shallow till and taking in groundwater**, which a single-column balance has nowhere to book and so books as missing evapotranspiration. The two alternatives are tested and rejected: dropping CEH11, the well nearest the lake, leaves summer ET/PET at **0.712** (`wb_c1_no_ceh11_et_pet_summer`), so the shortfall is shared by the cluster rather than being a lake-proximity effect; and fitting C1's winter law on below-ground months only leaves it at **0.718** (`wb_c1_below_ground_et_pet_summer`), so ponding does not explain it either. The shared C1/C2 drainage threshold — h₀ at **0.603** and **0.635** m below ground against C3's **0.878** — is reported as supporting evidence for the shallow-till eastern block.

**Revisit if** the till surface is mapped under C1 and C2 (the reading becomes testable rather than inferred); a C1 well is instrumented for lateral flux; the summer recession rate at C1 is compared against C3's at matched head, which would test inflow directly.

### D-306 — The winter joint fit gives an independent specific-yield BRACKET, reported beside the fluctuation-method value and never instead of it

*2026-11-05*

It is reported as a **two-direction bracket beside** the fluctuation-method Sy, never as a replacement. Both regression directions are fitted, because the rainfall comes from an off-site gauge and the head change carries reading error, and errors-in-variables pulls the two opposite ways: Δh on rainfall gives 1/Sy and is biased high, rainfall on Δh gives Sy and is biased low. The bracket per cluster is **0.138–0.299** (C1), 0.157–0.253, 0.189–0.262, 0.148–0.247 and 0.184–0.270, with geometric-mean midpoints 0.198, 0.199, 0.219, 0.187 and 0.223. Months at or above ground at either end are excluded, ponded storage being near 1 rather than Sy, and `WINTER_RECESSION_MONTHS` is reused so Script 16 and this step share one winter definition (D10). **`FOREST_INTERCEPTION`, the Script 18 Sy and λ are unchanged**; the drainage share of D-303 is reported across the bracket (0.357 at the high bound to 0.546 at the low).

**Revisit if** a direct specific-yield measurement is made (the bracket becomes a check on it rather than an estimate); a rain gauge is installed on site, which would remove the rainfall-error side of the bracket — Martin's IANGLESE3 station is a candidate; the capillary-fringe reading of the fluctuation-method bias is tested independently.

### D-307 — The Tier 0 prose budget rises to 650, and the measurement that forced it is recorded as the thing still to fix

*2026-11-05*

`TIER0_PROSE_BUDGET` becomes **650** (`session_handover.py` 2.5.0), from 600 under D-150 and 250 under D-080. The constant carries the arithmetic beside it, because the number is only defensible with it. `NOTE_KEEP_ENTRIES` stays at 6 and `NOTE_LONG_ENTRY` stays advisory at 40 — neither is touched. **The measurement defect is not closed by this**: it is written up as **T-140**, to measure the HANDOFF's prose without its repository-status fences.

**Revisit if** T-140 lands, in which case the budget should come back down to what the prose alone needs (577 on the day this was written, so 600 would fit again); the archiver's floor is lowered, which would restore its lever independently; Tier 0 passes 650 without a transient status block in the measurement, which would mean the reading load has genuinely grown and something must leave Tier 0 rather than the cap move again.

### D-308 — `rule_audit`'s window is a watermark that moves with the HQ history, and a first run is bounded to two days

*2026-11-05*

The window is a **watermark** in `working/rule_audit_state.json` (private, like the lock and the registers), holding the last run's time and both repositories' HEADs. With no state — a first run, a fresh clone, a corrupt file — the window is the **last two days** (`SINCE_DAYS = 2`), never the whole history. The watermark **moves in `hq_snapshot`, beside the history append, and nowhere else**: `--no-history` holds both back, and a bare `rule_audit.py` run never writes it, so reading the findings is free of consequence. `--since REV` overrides for a deliberate re-audit. A watermark naming a commit this clone does not have is ignored and the window falls back to the two days.

**Revisit if** the HQ pass runs more than once a day (D4's twice-daily option), which would make a run-to-run window shorter than the overlap it needs; the watermark is wanted per rule rather than per run, which a rule that must look further back than a day would force; `hq_history.json` and the watermark are merged into one file, which would be the simplification this keeps available.

### D-309 — A commit that cannot be attributed to a chat is reported as a gap in the evidence, not as a breach of the claim

*2026-11-05*

The two questions are separated and reported separately. (1) **A commit with no trailer is a serious `session-trailer` finding**, per spec §7, one per commit, bounded by `MAX_PER_RULE = 8` with a summary finding for the remainder. (2) **Its claim coverage is reported as UNKNOWN in a single aggregate `claim-coverage` finding**, note-level, naming the count and the first ten shas — never as a breach, and never as clean. A commit whose chat *is* known and whose files fall under another chat's claim is a serious `claim-coverage` finding as the spec intends. The same split is written into `HQ_DAILY_PASS.md`, so the routine reports "the records do not permit this check" rather than a pile of accusations.

**Revisit if** commits begin carrying a direct chat name (a `Claude-Chat` trailer would make attribution exact and this rule's aggregate half nearly empty); the register's `link` column is populated for the active chats, which is the cheap half of the remedy and would let the serious finding fall away on its own; Martin judges the daily volume of `session-trailer` findings not worth a notification, in which case its seriousness — and not its truth — is what changes.

### D-310 — A rule_audit finding is suppressed only by a written REASON, and writing one is Martin's call

*2026-11-05*

A row in `working/rule_audit_suppress.csv` (private, through `register_io`, merged row by row): `rule,subject,reason,by,when`. **A row with an empty `reason` suppresses nothing** — the field is load-bearing, not documentation. A suppressed finding is not discarded: it is reported in the payload's `suppressed` list with its reason and who gave it, so the exception stays visible. The subject is the finding's own stable subject, so a suppression names one thing and cannot silence a rule. **The HQ routine may not write one**: it reports the finding and says that suppression is available. Writing a row is Martin's, or a build session acting on his written instruction — the seed row cites the brief that authorised it.

**Revisit if** a suppression needs an expiry date, which a seasonal or temporary exception would force (the `when` column is already there to build it on); suppressions accumulate past a handful, at which point the rules they suppress should be re-examined instead; a rule needs suppressing for a whole class of subjects rather than one, which this form deliberately does not allow.

### D-311 — The drainage law's figure separates adopted thresholds from rejected ones, the surface-drainage reading is published on the SELECTED form, and no grouped curve is fitted

*2026-11-05*

(1) **Panel A draws the 37 rejected hinges hollow.** Every well has a fitted h₀, but where the straight line won, that h₀ is a parameter the model rejected, and a uniform scatter of all 66 invited the eye to read a trend partly carried by them. (2) **Drainage at the ground surface is reported, computed on the SELECTED form** — the line's intercept where the line won, `a + c·h₀` where the threshold won — never on the hinge for all 66. It is registered per well and per cluster as `wb_d_surface_*`. (3) **C4 is reported as a RANGE and never as a bare median** (Martin: *"Yes, a range"*), so the quartiles, the full range, the count of negative values and the within-cluster CV are emitted for every cluster and quoted beside every median. (4) **No grouped curve is fitted or published** (Martin: *"don't publish point 3 and the curves"*). The partition stands as evidence in the finding note; no pipeline output, figure or document fits it.

**Revisit if** C4 gains wells or a longer record, which would say whether its scatter is sampling or ground; a direct measurement of drainage at or near the surface is made at any cluster; the till surface is mapped under C1 and C2, which would let the surface rate be read against depth to till rather than against cluster (D-305's reading); Script 07's β₃ ≤ 0 wells are re-identified, which would settle `ceh14` for both methods at once.

### D-312 — The master workbook's PE/PW GEOMETRY is corrected to well_metadata; D-115's swap reaches the last store that was still transposed

*2026-11-06*

(Martin, 2026-11-06: *"lets correct the master PE/PW geometry"*.) **The master's `measured` rows for PE and PW carry each other's elevation triples, and are swapped back to match `data/well_metadata.csv`** — ground, upstand and pipe top, rows 110 and 111. **What was transposed is the GEOMETRY, not the readings:** the master's depths sit on the same labels as the field logger (pe 1.23, pw 1.21 on 03 Nov, identical), so each depth was being computed against the other well's pipe top. The derived sheets are formulas on `$G`/`$F`, so **86 months of PE and 85 of PW in `Absolute Level` corrected themselves in the same pass**; `depth from surface` did not move at all, because both upstands are 0.03. No reading, no other well and no other sheet changed. Delivered as `Newborough_well_records-A_2026-11-03_v4.ods`.

**Revisit if** a DGPS elevation is taken at PE or PW — `DGPS_Ground_Elev` is **empty for both**, so their elevations have never been independently surveyed and the 0.48 m gap between the DEM and metadata at PE is unexplained; or the installation record or a site photograph contradicts the GPS fix D-115 relied on, in which case both the CSV relabelling and this swap are reversed together and this entry is superseded rather than edited.

### D-313 — reportlab joins the pinned environment; the Water Watch PDF is built by the engine, not by a filter

*2026-11-06*

(Martin, 2026-11-06: *"The newsletter toolchain — reportlab-in-the-pin"*.) **`reportlab` is added to `requirements.txt` and to `tools/environment.json`**, so the newsletter PDF is built by the report engine inside the pinned environment like every other pipeline artefact. The alternative — exporting the `.odt` the engine already writes through LibreOffice — is **not** adopted. Implementation is owed and queued: the files are under the `tools`/`pipeline` claims, held by another chat at the time of the ruling.

**Revisit if** Check C cannot be widened without weakening it for the published corpus, which would make the LibreOffice route the lesser evil after all; or `reportlab` cannot be pinned reproducibly across the environments D-227 covers; or the newsletter is decided to stay out of the committed corpus entirely, in which case the Producer question lapses and only the `requirements.txt` half of this entry stands.

### D-314 — A claim is published the moment it is taken: doc_lock pushes the lock itself, and a lock push is exempt from the push gate

*2026-11-06*

(Martin, 2026-11-06, after the three failures below: *"lets make the fix"*, then *"allow pushes for locks"*.) **`doc_lock take` and `release` commit and push the lock record themselves, without asking**, through a `publish=` argument on `_update()` — the single choke point every take and release already passes through. Two halves: (1) the record is pushed the moment it changes, so a claim exists as soon as it is taken; (2) the change is applied **on top of origin's record** — fetch, restore the record files from `origin/main`, then let the tool rewrite its row — **never merged into it**. **Scope is every shared record** — `working/DOCUMENT_LOCK.json`, `working/claim_overrides.csv`, `working/chat_register.csv` and `working/job_queue.csv` (Martin, minutes later: *"to all shared records locks should be automatic"*; this entry was widened before it was ever pushed, rather than appended to, because it is one decision given in two messages). **The two CSVs publish but are NOT rebased on origin**, and the difference is the file format: the lock is one json document with no merge, so a write must land on origin's version or it reverts whoever wrote last, while the CSVs are merged ROW BY ROW by `register_io`, whose writer already keeps rows another writer added and honours removals. It is **never fatal**: a claim that cannot be published is still taken locally and says `LOCAL ONLY` loudly. Off under `NRG_NO_LOCK_PUSH=1` and where no remote is configured. The `touched` refresh is deliberately **not** published. **A lock push is hereby exempt from the push gate of §7.**

**Revisit if** a record is added that is neither a single document nor a row-merged CSV, which would need a third rule rather than one of these two; the automatic push becomes a nuisance on a slow link, which the `NRG_NO_LOCK_PUSH` escape already answers per session; a push from a tool is judged to need a visible prompt after all, in which case the fix becomes a flag rather than a default and the three failures above return.

### D-315 — AUGUST is the Water Watch baseline, by convention, and where it was not the lowest round the report says so

*2026-11-07*

(Martin, 2026-11-07: *"I want the map keyed to August as a state of convention, but I also want it noted in the future Water Watch reports that September 2026 was the minimum. And ... in the future we're going to run and compare August to the month that's currently being monitored."*) **August of the current summer year is the baseline, every year**, and the map runs from it to the month being monitored. Where the summer's lowest round was NOT August, the caption **names that round and the margin** — for 2026: *"the lowest round of summer 2026 was in fact September 2026, 0.02 m below August"* — so the convention never passes itself off as a measurement. With no August round that summer the baseline falls back to the lowest round there was, and the caption says that instead.

**Revisit if** the rounds stop clustering in late August, which would make the fixed month arbitrary rather than typical; a summer's lowest round falls so far from August that the caption's margin stops being a footnote and becomes the finding; or Martin wants the exhibit to carry the measured minimum after all, in which case the convention becomes a flag and this entry's trade reverses.

### D-316 — The PET depth-attenuation parameter is a LENGTH, L_E, not a rate κ

*2026-11-07*

(Martin, 2026-11-07: *"L_E"*.) The parameter becomes **L_E, the attenuation length of evaporative draw, in metres**, and the term becomes **β₂·exp(−d_w/L_E)**. Larger L_E means the evaporative draw persists deeper; L_E unbounded means no attenuation was detected. The fitted quantity is still searched as a RATE internally, `inv_L_E` = 1/L_E in m⁻¹, because the nested null is `inv_L_E = 0` — exactly representable, where L_E = ∞ is not — and κ = 0 recovering the standard SSM exactly is what makes the comparison a nested test. L_E is the published quantity; `inv_L_E` is the machine-readable one that Scripts 19 and 50 consume.

**Revisit if** a direct measurement of capillary rise replaces the fitted attenuation, in which case the parameter stops being a fitted length; or the quantity is ever reported per well rather than per cluster, where the identifiability caveat in Script 15 would need restating.

### D-317 — The pipeline's environment includes matplotlib's own configuration, and the host's is removed

*2026-11-07*

(Martin, 2026-11-07: *"3 both"*.) **Yes, and the host's copy is removed rather than matched.** (1) `run_analysis.py` pops `MATPLOTLIBRC` from the environment at import, before anything imports matplotlib and before any child process inherits it, so no host configuration can reach a committed artefact. (2) `env_audit` records and compares the matplotlib configuration **the pipeline will see** — probed in a child with the variable removed — namely whether the active rc file is matplotlib's own, `text.hinting` and `text.hinting_factor`. The host's own setting is recorded as `host_MATPLOTLIBRC`, reported and deliberately **not** compared.

**Revisit if** another host-settable variable is found to change an artefact (the same shape: outside the repository, invisible to `env_audit`), in which case the removal list becomes a list rather than one name; or matplotlib changes how it resolves its configuration.

### D-318 — An unattended push keeps its confirmation: `--push` commits both repositories and stops, only `--push-confirm` pushes, and one yes covers both repositories

*2026-11-08*

(Martin, 2026-11-08: *"yes to both open decisions"*.) **Yes to both.** (1) `nrg_git.sh` 1.33.0 `--push "message"` runs option 2's preflight, commits BOTH repositories locally, and stops. At a terminal it asks `Push both now? [y/N]`; with no terminal on stdin it pushes nothing, prints both commit ids and exits 10. `--push-confirm <pubsha> <privsha>` is the only new code that pushes, and it refuses unless both HEADs are still the commits shown. One yes covers both repositories. A commit does not rebuild published PDFs unless `--with-pdfs` (`check_published_pdfs` still refuses a stale one). A merge conflict is aborted, never resolved; oversize files are refused and unstaged. (2) Option 2: N to `Push now?` now holds back the private push too (`push_if_ahead` returns 3 on a decline; `do_push` stops).

**Revisit if** Martin wants `--push` to push without a yes; a pty-driven session answers a prompt it should not have; or `--ship` is made to ask, which would make this path redundant.

### D-319 — A censored fit accepts a small-gradient BFGS exit instead of refining it

*2026-11-08*

(Martin, 2026-11-08: *"implement route 1 anyway"*.) **No. The fallback is skipped when BFGS stopped at a gradient below `CENSORED_FALLBACK_GRAD_TOL = 1e-4`, even though it reported `success=False`.** The fallback is kept for exits above that, so a genuinely unconverged fit is still refined.

**Revisit if** a censored fit's reported quantity ever moves by more than its quoted precision (the measurement above is 228 fits on 2026-11-08, not a proof for every future dataset, and a well whose NSE is far below zero amplifies a parameter change that β₃ does not); scipy changes what `OptimizeResult.success` or `.jac` mean on a BFGS exit, which is what the gate reads; or the censored path becomes cheap enough that refining every exit costs nothing worth saving.

### D-320 — The water-table-fluctuation storage estimate is S_a, the apparent storage coefficient; Sy is kept for the specific yield of the sand

*2026-11-08*

(Martin, 2026-11-08: "we have to be correct about the terms"; "we need to do an Sy S_a sweep, there should be a decision log and a task list associated with it"). It is **S_a, the apparent storage coefficient**. Gloss it on first use in each document as the WTF "apparent specific yield" of Healy and Cook (2002). **Sy is reserved for the specific yield of the sand**: the literature value for dune sand (0.08–0.12) and the assumed value in `config.py`. The evidence, already argued in the two-models note: - the canopy-interception correction moves C4 from 0.321 to 0.256 and C5 from 0.364 to 0.316, and a material property cannot depend on what grows above it; - the values measured here (0.21–0.42) are two to four times the literature range; - on the same record at C1, two estimators give 0.346 and 0.180; - Script 55 already calls its version "apparent Sy". What the method returns is R/Δh at monthly event scale. That lumps drainable porosity together with the state of the capillary fringe, concurrent drainage and the recharge estimate fed in. **This is a rename, not a re-estimate: no number changes.** - Prose, captions, figure labels, table headers and the symbol register say S_a. - Formulas that consume it are written with S_a: λ = √(Kb/(S_a·β₃)), D = Kb/S_a, L_B²·S_a/(Kb). - **CSV column names and report-number keys keep their present spelling** (`Sy_median`, `wb_*`), so no citation-index row moves. A header comment in each producing script says the column holds S_a. - Each occurrence is read before it is changed, because some are the material Sy and stay. - The documents are mostly frozen (D-144). This entry is the reason `odt_edit` needs for the prose writes (`ODT_EDIT_REASON=D-320`).

**Revisit if** an independent measurement of drainable porosity (laboratory tests on the cores of Betson et al. 2002, or a pumping test) agrees with the fluctuation-method values, in which case they may be called specific yield again; or the reviewers of Paper 1 or Paper M object to the term, in which case keep the distinction and change only the name.

### D-321 — Which wells stand on a slack floor is recorded as field knowledge, and is not a floor datum; D-296 stands

*2026-11-09*

**No to both, and the knowledge is recorded anyway as what it is.** (Martin, 2026-11-09: *"follow your recommendation for q8b"*.) 1. Membership — *does this well stand on a slack floor* — is recorded in `data/slack_floor_wells.csv` as **field knowledge**, with its source and date per row, and `yes` / `marginal` / `no` / `unknown` as its values. `marginal` exists for the 20 cm case, because a well slightly above the lowest point has no honest binary answer. 2. It is **not a floor datum** and may not stand in for a ground or floor elevation, nor reinstate any MSL comparison D-296 stopped. It may scope the DGPS survey D-296 rule (2) recommends, say which wells the van Willegen quadrat check applies to, and qualify a statement as being about slacks rather than ridges. `data/SLACK_FLOOR_PROVENANCE.md` carries the permitted and forbidden uses. 3. **It is not a pipeline input.** Nothing in `src/` reads it, deliberately. 4. **D-296 stands.** Its `Revisit-if` is unchanged and undischarged.

**Revisit if** D-296's `Revisit-if` is discharged — the floor is surveyed at the dipwells to better than about 0.1 m, or D-159's waterline measurement delivers a validated floor surface with error well under the SD15b-SD16 spacing — in which case the membership becomes a check on that surface rather than a substitute for it; or a use for the membership is proposed that needs an elevation, which this entry forbids and which would need a new decision to allow.

### D-322 — Script 50's CCW hindcasts (record length RB-50b, by datum RB-50d) and E12's own-well fits (RB-50p) are fitted as Script 03 fits: dry months censored, over calendar months; they move from D-281's tier 3 to tier 1

*2026-11-10*

(Martin, 2026-11-10: "option 1"; "approved"). Paper M §4.3 quotes RB-50b's full-record fit as *the* drier-decade result, so it is not a side diagnostic. RB-50b's own check against Script 39 (`reclen_check_vs39_max_abs_nse_diff`) was built to read 0. It has read 0.94 since D-281 moved Script 03 to censored fits, because RB-50b kept dropping the dry months and taking the trailing 100 *valid* rows. At the five CCW wells that go dry (nw3, nw4, nw5, nw6, wmc3), that window reached back to 2016 and never saw the driest months, which made Model B wetter. Script 50 1.24.0 fits each length with `fit_ssm(..., dry_bound=dry_bounds(col))` over calendar months: the last L, or the first L from the record's first month. Tested before the run: the 100-month fit reproduces Script 39 at all nine wells, for both forms, to three decimals.

**Revisit if** the censored fit (`fit_ssm_censored`) changes its treatment of dry months, or D-281 itself is revisited.

### D-323 — The proof tool owns the emit queue and the binding; sessions do not type verdict rows for computed quantities

*2026-11-09*

**the tool owns both ends of that loop.** 1. **The work list is exported, not written.** `proof_copy.py --queue emits.json` takes every denied / stale / unsure verdict whose detail NAMES a computed or located value (`needs emit`, or `label = value [file]`) and exports it with the owning script, the ingredient files, a proposed key / Well / Era in that script's own convention, and a `kind` guess of **derivation / new quantity / description**. A denial that corrects the MATCHER rather than the document owes no emit and is not exported. 2. **The verdict row is written, not typed.** `proof_copy.py --bind emits.json` writes the `confirm` row once the emitted row is committed, and **refuses** — naming the case — when nothing matches, when two rows match, or when the key matches and the value does not. 3. **Arithmetic over committed rows needs no emit at all.** A verdict's `better` may read `derive: A [f] − B [f]`, `derive: 100 · A [f] / B [f]`, `derive: max(A [f], B [f])`, and `_better_cand` evaluates it. Every term must resolve to **one** registered row, so 1.27.0's rule — a `better` paints green only when its row exists in a committed file — holds by construction, and a derivation whose arithmetic does not reproduce the quoted number leaves the denial standing. 4. **A session does not hand-type a verdict row for a computed quantity.** Where `--bind` refuses, the refusal is the work item: a session says which row, in the queue, and binds again. Prose judgements, `literal`, `vetted` and `unsure` verdicts are unaffected — this governs computed quantities only. 5. **The acceptance test is executable and it is T-194's check.** `proof_copy.py --selftest` runs `--queue` against the committed fixture `tools/fixtures/proof_queue/` and compares it with `expected.json` field for field, proves the derivation class comes out true **and** false, checks the live `100·A/B` wiring against two committed rows of `26_report_numbers.csv`, and negative-tests all four `--bind` refusals. 17 cases.

**Revisit if** a reader's detail stops carrying a computed value (then `--queue` has nothing to parse and the queue must come from the painted marks instead); `--bind`'s refusals outnumber its binds on a real pass, which would mean the proposed key is not close enough to the owner's convention to be worth proposing; `proof_reading_verdicts.csv` grows past what an append-only CSV can carry; or the derivation class is found painting a number green that the sentence does not mean — it checks arithmetic, never meaning, exactly as a green mark never did.

### D-324 — A chat commits; one chat pushes. The right to push is the `ship` claim

*2026-11-11*

**No. A chat commits locally and asks the shipper; one chat holds the right to push.** 1. **The right to push is the `ship` claim** in `tools/doc_lock.py`. `push_if_ahead()` in `working/nrg_git.sh` refuses unless `NRG_CHAT` holds it, beside the `main`-branch refusal it already makes, and names the holder and the request route in the refusal. `tools/cloud_ship.sh` takes `ship` in its step 3, beside the documents lock. 2. **No new mechanism.** `doc_lock` already refuses a held claim, publishes its own record (D-314), logs every `--force` to `working/claim_overrides.csv`, measures staleness from last activity, and appears on the work board and the HQ page. A separate shipper token would have to earn all of that again. 3. **Commits are always allowed.** This governs `git push` only. A chat with work in hand commits it, so nothing is ever at risk of being lost for want of the claim. 4. **The request is the order.** A chat asks by filing the ship request that `tools/ship_scope.py` already reads — `{id, requested_at, requested_by, message, chat, claims, paths}` — and the shipper drains them in the order they were filed. The board shows the queue, so "which do I let run first" has an answer that is not a guess. 5. **Two exemptions, neither widened.** D-314's record pushes (`doc_lock`, `chat_register`, `task_register`, `job_queue`) stand: a claim or an id nobody can see is not one, and those tools already refuse a push carrying any other commit (T-175). And Martin pushes by hand whenever he likes; `--ship-all` is already his. 6. **The refusal must be a route.** It prints the command that files the request. A guard that leaves a chat with nowhere to go is a guard that gets routed around.

**Revisit if** draining a request routinely takes more than a few minutes, in which case the shipper is a real bottleneck rather than a visible one and the rule will be routed around — as every gate in this project that cried wolf has been; or chats are given separate worktrees and stop sharing a checkout, which removes the *writing* collisions this rule does not address and may make a weaker form sufficient.

### D-325 — A gate must name its witness, and a check that names none reports rather than gates (Q1)

*2026-11-11*

**Yes.** A gate must compare two things one actor cannot both produce, and must name its witness. There are six admissible witnesses: the **committed content** (`git show HEAD:`), **origin**, a **pinned snapshot**, a **recorded content hash**, an **exhaustive proof** over the input domain, and a **measured quantity with a target**. A check that names none of these is a report: it prints and does not gate.

**Revisit if** a seventh witness is needed that none of the six covers, in which case it is named here rather than used silently; or a gate with a proper witness proves so expensive that the project would rather have the empty one, which is an argument to delete the gate, not to weaken the rule.

### D-326 — The ship shows what its regenerate changed, and refuses on an unexplained change (Q2)

*2026-11-11*

**the regenerate writes to a staging copy, the ship prints the diff of every artefact it rebuilt, and it refuses when a rebuilt artefact changed outside the paths the ship request declares.** A green ship then means what it does not mean today: the committed derived state already was what the tree produces.

**Revisit if** the staging copy makes a ship materially slower, or a legitimate ship routinely carries derived changes it cannot declare in advance — in which case the declaration, not the refusal, is what needs rethinking.

### D-327 — A gate declares the inputs it needs, and may not pass having examined nothing (Q3)

*2026-11-11*

**a gate declares the inputs it requires and reports one of three things** — OK on a stated number of subjects, `SKIP (inputs absent by design)` naming what is missing, as `paper_refs` already does, or FAIL. **Examining zero subjects is a failure, not an OK**, and so is a subject count that falls below the committed floor. No gate may raise an uncaught exception because an input it never declared is absent.

**Revisit if** declaring inputs proves impossible for a gate whose subject set is genuinely dynamic, in which case that gate declares a floor instead and says so.

### D-328 — Deleting a document is decided by the Drive manifest's md5, never by a timestamp (Q4)

*2026-11-11*

**the test is the md5 in `working/DRIVE_MANIFEST.json`**, which every archive has written since `nrg_git.sh` 1.26.0: a version may be moved or removed only when the manifest shows Drive holds that exact content. The same ruling extends to **`drive_pull.sh`**, whose `rclone copy --update` is also an mtime comparison, so a locally-newer document is protected by a timestamp; and its md5 verification, which today *"reports differences but is never fatal"*, gates.

**Revisit if** the Drive manifest is found to be stale against Drive itself, which would make it no better a witness than the clock — in which case the manifest's own freshness is what needs gating first, and `cloud_ship.sh` step 2 already does that for a ship.

### D-329 — One minting service for every identifier, reading origin (Q5)

*2026-11-11*

**`tools/mint.py <kind>` for D, T, J, W and RB.** It reads **origin**, takes the next free number over the union of origin and this tree, writes the stub that takes it — a decision heading, a queue row, a register row — publishes it, and says `LOCAL ONLY` when it could not, in which case the number is not reserved. `decision_lint` gains the three checks it lacks: ids **unique** (it cannot see a duplicate today, because `parse_log` returns a dict), the sequence **contiguous or the gap recorded**, and **every D-number cited anywhere in either repository has an entry**. Burned numbers are recorded in the gap register `working/decision_gaps.csv`, which J-11 built for D-214 and D-295, and `mint.py` never re-issues one.

**Revisit if** origin is routinely unreachable where minting is needed, in which case `LOCAL ONLY` becomes the normal path and the id spaces need a different allocation scheme (per-machine ranges).

### D-330 — CLAUDE.md holds what no gate can; the bridge's environment history moves out (Q6)

*2026-11-11*

**§4 and §4c move to `notes/reference/` behind a one-line pointer**; §4b's mirror paragraph is corrected; every rule the matrix calls `gated` is reduced to **one line naming its gate**, with the history moved to a dated note where it is still evidence. CLAUDE.md keeps what no gate can hold: the judgement calls, the prohibitions with no mechanical form (*no Pye & Blott figure*), and the traps that are properties of a machine rather than of the work.

**Revisit if** a session is found to have broken a rule *because* its history had been moved out, which would mean the history was load-bearing and belongs back in the file.

### D-331 — `Traces to:` is mandatory and gated, and the 33 entries without one are backfilled (Q7)

*2026-11-11*

**`Traces to:` is required and gated** by `decision_lint` for every entry from now on, and the 33 without one are **backfilled in one pass**, each by an appended field naming the files it governs — appended, never rewritten, because they are dated records. An entry whose scope is genuinely the whole project says so explicitly rather than leaving the field out.

**Revisit if** the backfill cannot honestly name what an old entry governs, in which case that entry is marked `Traces to: (not determinable, <date>)` rather than guessed at — a known gap being worth more than a wrong pointer.

### D-332 — Model B is the forecaster; two fixed-floor forms are reported as tested alternatives

*2026-11-12*

(Martin, 2026-11-08). Model A was adopted because it makes more physical sense: a fixed drainage base keeps the drainage coefficient positive. In practice it forecast no better than B on any test, and every route to a physical datum tried (per cluster, best-fit depth, mean high water) gave no advantage, while the best-fit depth reproduces B. Its two distinctive outputs, the drainage share and the size of a lasting level shift, both follow from the datum, which nothing measurable constrains (D-163). Positive drainage is imposed as a bound on β₃ in B. B is used for every coefficient, threshold, hindcast, projection and the film. The water balance is B's partition, stated as not identified, beside the model-free lower bound on drainage. **Two fixed-floor forms are reported as tested alternatives, each with its purpose and its result** (Martin, 2026-11-10): **Model A at 3.7 m**, with its strengths: the drier-past level, coefficients that settle on a shorter record, and drainage identified in the Main Forest (C4); and **Model A at each well's depth to mean high water**, the one nameable physical base, whose results are explained by the depth of that floor. Their 1989–96 level results and A's projection sensitivity are stated as B's limitations, beside B's own: the wet bias in the drier past, coefficients that take longer to settle, and drainage not identified in C4 at any record length tested. The independent reading of the split supports this: the water-balance residual analysis (Script 55, Paper M §5.3) gives 31 % drainage at the median well, 36–55 % across its Sy bracket, which B's 45 % lies inside and A's 68 % outside.

**Revisit if** a measured drainage base (a mapped till surface, an estuary outlet level) fixes z₀ independently; or a second drier epoch that tests the level confirms B's wet bias at more than the 9 CCW wells.

### D-333 — Management and evaporation changes are detected by paired contrasts and attributed by datum-free tests; no model form is the detector

*2026-11-12*

(Martin, 2026-11-12). Neither form detects the felling in its coefficients. At the felled well (WMC3), A's β₂ shift is not significant at any datum from 1.6 to 20 m (t ≈ −0.6), and A has no term that could separate a constant gain from a change in draw. Its residual step after felling (+0.081 m) is matched by the untreated far-field wells (+0.06 to +0.125 m), and its implied level response scales with the datum (C4 clearfell +0.13 m at 1.6 m, +0.64 m at 7 m). B's era refit is equally non-significant (all four shifts together, F-test p = 0.79); its raw Δα is the intercept at 3.7 m below ground, outside the well's range, and is not interpretable while β₃ also varies. **Detection** is the control-differenced BACI step (Scripts 10a/10k): +0.108 m against the Forest controls (HAC CI −0.02 to +0.24 m), +0.066 m against the combined controls, −0.019 m against the Climate controls. **Attribution** comes from the season and the PET or P scaling of the paired step: at WMC3 the gain arrives in October–March (+0.028 m/month, p 0.03–0.07) with none in June–September, and it scales with rainfall, not PET — consistent with reduced interception, not with reduced summer draw, on one felled well and with placebo steps of similar size at untreated controls. The forestry and scraping scenarios are re-anchored to the observed step and its interval, not to β multipliers from era refits; the β-multiplier values (C4 clearfell +0.35 m under A, −0.92 m under B; the 09b/09d scrape bars) are withdrawn pending that rebuild, and C4 propagation is "not quantified", because B's β₃ is not identified there. D-332 stands for forecasting, the coefficient tables and the water balance. The A-form era shifts (3.7 m and MHW) are reported as named sensitivities with their t-values. Script 33's amplification–β₂ correlation is reported as dependent on the model form (r 0.79 under A, 0.03 under B) and therefore not established.

**Revisit if** a second felled compartment with at least two wells and three years of record before felling; throughfall, stemflow or soil-moisture profiles in felled against standing forest; sap-flow or eddy-flux ET; or a measured drainage base or outflow (D-163). Any of these would turn a flux into a level in C4.

### D-334 — Model A is a robustness check and a stated bound, not a second model; its floor-dependent results are not findings

*2026-11-14*

Model A stays, demoted to three jobs (Martin, 2026-11-14). (1) **Tested alternative:** one methods paragraph says a fixed floor was tried at 3.7 m and at each well's depth to mean high water, and why it was not adopted, with CEH14 as the plainest failure. (2) **Robustness rule:** a result is reported as a finding only if its sign holds under a fixed floor; one table lists what passed and what did not (the D-333 reversals among the failures). (3) **Drier-climate bound:** one statement beside the projections and the hindcasts, B's wet bias in the drier past (about +0.2 m at the median well, 1989–96) and A's deeper 2080s summer fall (−0.52 m against −0.37 m). Results that exist only because the floor is fixed (C4 drainage and recession, the C3 inland β₃ gradient, the C1 depth coupling, the forest elevation regressions, the short-record identification) are not findings and are not reported as Model A sensitivities in the running text. Model A values are no longer quoted beside Model B elsewhere. The mean-high-water form is reduced to a clause in the tested-alternative paragraph.

**Revisit if** a measured drainage base (a mapped till surface, an estuary outlet level) fixes the floor independently of the fit (D-163), in which case the fixed-floor results are re-tested at that floor.

### D-335 — Model B's intercept is α_B wherever it is written bare, the defining equation included; "free intercept" no longer names the generic α

*2026-11-18*

All eight become α_B (Martin, 2026-11-18, J-17). The register is corrected to place them: `free intercept` is removed from `alpha_ols_generic`, and `alpha_intercept` gains `implied base`, `fit_ssm` and `β₃·(z₀ + h(t−1))`, three phrases that occur only beside Model B (the TLM's equation has no β₃ term, so W150's separation of the two models stands). The three F.3/output-description occurrences the register still cannot place alone, because a file name or "half-life" puts `alpha_persist`'s cues in the window too, are converted by counted `odt_edit` substitution rather than by weakening `alpha_persist`.

**Revisit if** a generic (non-SSM) regression is described with the words "free intercept" beside a bare α; it would then be ambiguous rather than misplaced, and needs a cue of its own.

### D-336 — Paper M's plain-language summary comes out of the submission version; the plain companion is where that voice lives

*2026-11-22*

**Delete it from the document** (Martin, 2026-11-22: "drop plain summary"). No submission variant is kept: one Paper M, with the section removed at v1_50 under J-27. The plain-language voice is not lost — `PaperM_plain` already carries the whole paper in it, section by section, as a public companion (D-258), and that document is unaffected by this entry.

**Revisit if** the journal asks for a plain-language summary with the submission, in which case it is generated from `PaperM_plain` rather than re-added to the paper; or Paper M is submitted elsewhere with a different house style.

### D-337 — The comparison window is January 2018 to February 2026: 98 calendar months, wholly after the clearfell

*2026-11-22*

- `config.COMPARISON_WINDOW_START` = 2018-01-01; `LCSC_DATA_LIMIT` = 98, the calendar months from that date to `REFERENCE_CUTOFF_DATE` inclusive. An import-time guard refuses a config where the two disagree, or where the window starts in or before the clearfell month (config 1.130.0). - The mechanics of D-281 are unchanged: the last `LCSC_DATA_LIMIT` calendar months ending at the frame's last aligned month (`last_calendar_months`), dry months censored. Every reference well reads to February 2026 (admission's recency gate), so for the reference network the window is exactly January 2018 to February 2026. - The window starts on the split date (`MODEL_AB_SPLIT_DATE` 2018-01-01): the forecast half of the split-sample tests and the comparison window are the same months. - `BENCHMARK_MIN_WINDOW_MONTHS` stays 80, now of 98 (D-288); the count of qualifying wells is reported from the run.

**Revisit if** `REFERENCE_CUTOFF_DATE` moves (the guard then requires `LCSC_DATA_LIMIT` to move with it, by design); a well outside the reference network is fitted on the window and ends before February 2026 (its last 98 months would then reach before 2018).

### D-338 — The single coastal-retreat event is the measured 2019–20 winter displacement, not the 6 m exemplar, everywhere

*2026-11-23*

**Option 2, everywhere** (Martin, 2026-11-23: "option 2"). - The event size is read live from Script 40, `40_report_numbers.csv` `winter2019_20_displacement_median_m`, by `utils.coastal_utils.load_measured_event_retreat()` (1.1.0). `coastal_edge_h0()` uses it by default, with a documented first-pass default in `pipeline_params` (`coast_event_retreat_m`), as the retreat rate already is (D-090, D-091). - Scripts 20, 09f and 09g draw the measured event. 09f_01's column `coastal_6m_storm_head_mm` is renamed `coastal_storm_head_mm`. - `config.COAST_RETREAT_M = 6.0` stays only as Script 40's labelled comparator. - The edge drawdown h₀ = event × (δ₀ ÷ E_c) moves from 81 mm to about 121 mm. The report's and the Methods Supplement's "single 6 m retreat event" and "81 mm" become the measured values.

**Revisit if** Script 40's gate withholds the winter displacement; a later storm pair is digitized and adopted as the event; or a reviewer asks for the single-storm component rather than the winter's.

### D-339 — A ship commits only what it can explain; a shared register is named, never parked (T-145)

*2026-11-24*

**the registers stay unclaimed (CLAUDE.md §4b stands); the ship judges what it commits.** (1) A changed path ships only if it is under a claim the request declares, named in the request's `paths`, or derived — rebuilt by the ship's own regenerate, which `tools/ship_stage.py` judges after it (D-326). (2) That applies to paths under a claim nobody holds, not only to unclaimed ones: unexplained work is HELD, as another chat's is. (3) A changed shared register (`tools/*.csv`) the request does not name STOPS the ship and is never parked — parking is a checkout of a file other chats are writing through `register_io`, which strands their rows; the chat names it in `paths` when every changed row is its own, otherwise ships after the chat that wrote them. (4) `--ship-all` (Martin, by hand) and a claimless ship while nothing is held take the whole tree, as before.

**Revisit if** a register-write journal in `register_io` (chat, time, row) is built — then the stop can name whose rows they are, and a ship could carry its own rows while leaving others'.

### D-340 — A scoped run that passes check_all may stand in for the full run before a commit

*2026-11-24*

**yes, a scoped run may stand in, when check_all then passes; a full run is still required in four cases.** (1) Before a commit, `python3 tools/run_scope.py --run` may replace the full run when `check_all` then passes — `output_lag` (code signatures), step provenance and `runid` judge it as they judge a full run. (2) A full `--full --with-supplementary` run is still required: before a ship that publishes a PDF; when a scoped run would re-run Script 01 or 03 (`run_scope` refuses; `--allow-core` is Martin's word only); when a registered step has no provenance record (the step list changed since the last full run); and whenever Martin asks. (3) A scoped run is every step through `run_analysis.py --step`, in pipeline order, under one pass token (`NRG_RUN_SCOPE_ID`, run_analysis 2.33.0). Seeds are steps whose code signature differs (a runner when a sub-script does), steps with a recorded input changed since they ran, and `--changed`. A step runs when it reads a file a step of the pass actually changed, by hash; byte-identical outputs wake nobody. The pipeline's backward reads settle in further passes only if the file changed, at most `SETTLE_MAX_PASSES`. A file written by several steps is a pass ledger and wakes nothing; an input the recorder could not place wakes its step by file name. On-demand steps are outside it, as they are outside the full run. The record is `scratch/run_scope_<stamp>.json`, named in the commit message beside the check_all verdict.

**Revisit if** a scoped run is followed by a check_all red that a full run clears (a missed read); or the recorder resolves every input, when rule 2's PDF case could be reconsidered.

### D-341 — The year of each of Martin's cited works is a number field, set in one place

*2026-11-24*

**only a year written after "Hollingham": in a reference or citation, and in a byline under "M. Hollingham"** (Martin: "we should only be changing 2026 in references with Hollingham, written before hand. leave The reference wells span April 2005 to February 2026 untouched and by early 2026"; "the two by lines will need updating too"). (1) `src/utils/publication.py` holds one constant per cited work — `PUB_YEAR_PAPER1`, `_PAPER2`, `_PAPERM`, `_REPORT` (also the Methods Supplement's and Supplementary Material's "Hollingham (2026) —" title lines), `_VIEWER` (the modelling suite and project page), `_PAPERC`. It is separate from config.py because every pipeline script imports config.py and `code_signature` hashes it; nothing imports this module, so editing it re-runs nothing. `tools/cite_check.py` lists it in `CONSTANT_SOURCES`. (2) Each such year is a field `PUB_YEAR_*_dp0`; the suffix letter (a Paper 1, b Paper 2, c Paper M, d the report, e the viewer, f Paper C, the same in every document) stays typed, because it depends on which works share a year, and a change of year is then a hand pass over letters and reference order at submission. In "Technical report, October 2026", inside the reference that begins "Hollingham, M., 2026d.", only the year is a field. (3) Nothing else: no date of the record (typed or not: "by early 2026", "April 2005 to February 2026"), other authors' years (UKHO, JNCC), dated history, imagery or survey years, access dates, or a document's own issue date. (4) `tools/year_field_lint.py` (check_all's number-fields section) refuses a document with more bare such years than `tools/year_field_inventory.csv` allows; the held Paper 1 and Paper C families carry their 78 there until the hold lifts, and the inventory is lowered by hand (`--freeze`), never by a ship (ship_regen_lint EXEMPT). (5) A work once published has a fixed year: its citations leave the field and its constant is retired.

**Revisit if** a work is published; Paper 1 or Paper C comes off hold (bind its 78 and lower the inventory); the bibliography style generates the letters.

### D-342 — The two forms are named for where the base level comes from: the fixed-floor and fitted-floor models

*2026-11-25*

**"fixed-floor model" and "fitted-floor model"** (Martin, 2026-11-25: "fixed floor and fitted floor models", approving the draft). (1) In prose and captions, "Model A" becomes the fixed-floor model and "Model B" the fitted-floor model; both remain the same three-term state-space model. (2) A paper that uses only one form calls it **the SSM** and says once, where the model is introduced, that its floor is fitted: Paper 1 (§3.4) and Paper 2. Paper M, which compares the two, and the report, which carries both, use the full names. (3) Not "the Pastas model": Pastas is the separate transfer-function package of Script 48's cross-check. (4) **Code, keys and field names are not renamed** (`*_model_a`, `beta_3_B`, `modelab_*`): identifiers, and D-332's traces depend on them. Figure labels drawn by scripts follow when each script is next changed.

**Revisit if** a third form is introduced.

### D-343 — Four papers, each with one question and its own headline numbers; no standalone clustering paper

*2026-11-25*

(1) **Four papers: M (2026c), 1 (2026a), C (2026f), 2 (2026b); no clustering paper.** Paper 1 owns what the clusters are; Paper M owns what they are good for (gap filling moves there). (2) **One owner per headline result** (the ownership table of the proposal §4): the TLM benchmark, the drainage-share readings, gap filling and the fixed/fitted comparison are Paper M's; Paper 1 cites them. (3) **Paper 1 states the decline and signposts Paper C** in a new §4.11: the per-cluster summer-minimum trends (all causes together) and that the decline lies before 2011 (Q4: yes). Paper C separates the coastal part from it and discusses what is left unexplained (Q5: Paper C, not Paper 1). Paper C quotes Paper 1's decline and reconciles its own "observed" basis once (Q2). (4) **Paper C gives the reach as the range across the window sweep**, not a single 900 m (Q3). (5) **Paper M says why the floor is fitted**: its §7 gains a fixed/fitted table including where the fixed floor does better (Q11: yes). (6) **Paper M and Paper 1 go to JHRS together as declared companions** (Q1); then C, then 2. (7) **Paper 2 moves to the fitted floor** unless its §3.3 fixed-floor values are a named sensitivity (Q7). (8) Paper 1's title leads on the architecture (Q8). (9) Preprints at submission where the journal allows (Q9). (10) The report is already on Zenodo with a DOI; the final version is deposited there before the first submission (Q10). (11) Plain-language summaries are dropped from the submission versions of Papers C and 2, as D-336 did for Paper M (Q12). (12) Four papers stand (Q13). Paper 1 §4.8 (within-forest regressions) is to be examined against D-334 before it is kept or cut (Q6).

**Revisit if** a journal refuses companion submission; a second site is clustered the same way.

### D-344 — Paper C folds into Paper 2 as its coastal section; Paper 1 keeps only a pointer

*2026-11-26*

(Martin, 2026-11-26: "approve" the draft in `working/updates/paper2_restructure_draft_2026-11-26.md`.) Paper C is not submitted on its own. Its coastal analysis becomes one section of Paper 2, which becomes the paper on **what changed the Warren's water table 2005–2026**: management, the coast and the 2006–2010 fall. Paper 1 is not enlarged: it gains one paragraph noting the 2006–2010 fall and its part in the 1989–96 hindcast offset, citing Paper 2. In the coastal section: **distance zones only** (no per-cluster breakdown); the 2006–2010 fall stated as **largely responsible** for the near-shore excess, citing only the decisive tests (the synchronous timing; the post-2010 fit without the scrape-near wells); the **CEH22–NW4 transect kept**, with CEH22's distance to Scrapes A and B stated. Paper 2's clearfell result is stated as uncertain (it depends on the control tier).

**Revisit if** a monitoring point between CEH14 and the ridge toe (D-037), or a post-2015 record free of the scrapes, separates a coastal signal after 2010 — then a stand-alone coastal paper is possible again.

### D-345 — check_all --fix rebuilds the derived text artefacts only where both stores and the ODTs are present; a plain run never rebuilds

*2026-11-26*

(Martin, 2026-11-26: "I approve", then "append D345", on the wording put to him.) - `check_all.sh --fix` (1.49.0) runs the text builders that `ship_regenerate()` runs: the figure, provenance, value-register, doc and number ledgers, the pipeline index, public decisions, the section map, the chat corpus and the value ledger. - It does so only with the private store and the ODTs present. - It shows what it changed (`ship_stage` snapshot and diff, D-326) and leaves it uncommitted. Its verdict is "OK after --fix (N files rewritten, uncommitted)", and the summary JSON records it. - Without both it refuses, and the refusal also stops `--fix`'s ODT version sync and mirror rebuild. - A plain run never rebuilds and stays red on a stale artefact.

**Revisit if** a builder learns to rebuild correctly without the ODTs.

### D-346 — A fifth paper: predicting dune-slack flooding and wetness from dipwell records

*2026-11-26*

(Martin, 2026-11-26: "I think we need a 5th paper", then "append D-346" on the wording put to him.) A fifth paper, Paper F, asks one question: what a manager can predict about flooding and slack wetness from routine dipwells. It cites Paper 1 for the clusters and Paper M for the fitted-floor model.

**Revisit if** the material proves too thin for a paper on its own; then it goes into Paper M §8.

### D-347 — One record window, January 2010 – February 2026, for every partition and every model fit; 2005–2009 is reported as the high stand that ended in the 2009 drop

*2026-11-26*

(Martin, 2026-11-26: "I think we should repartition. we identify 2006-2010 as unusual so I think we should exclude it"; then "approve D-347 … Paper m moves too c3, rename to western dune. 3 yes", on the draft in `working/updates/D347_draft_2026-11-26.md`.) 1. **The partition** (Script 02) is formed on January 2010 – February 2026. The clusters keep their five ids, matched to the present ones by shared membership. C3 goes from 26 wells to 13 and is renamed **C3 Western Dune** (Martin); the other four keep their names. The extended network's Pearson affinity audit (Script 06) is re-run against it. 2. **Every full-record fit starts January 2010** — the cluster-centroid coefficients (Script 03), the per-well full-record recession fits (Figure 15's timescales), the water balance (Script 16), the WTF Sₐ (Script 18) and Paper M's fits and record-length tests (Scripts 50a–e). - **Which window:** one value in `config` (`RECORD_FIT_START = "2010-01-01"`) that every one of these reads, instead of separate dates. It is a new constant, which does not exist yet. - **The per-well 98-month comparison window is unchanged** (January 2018 – February 2026). 3. **The stability test** is the split Martin set: 2010–17 against 2018–26, each against the 2010–26 partition. **The coefficient test joins the cluster checks** (Martin: "3 yes"). The wells are grouped on their fitted-floor coefficients alone and compared with the partition (ARI and leave-one-out), re-run on the new partition; its independence is of the labels, not of the data. 4. **Long-term change in Paper 1** is the annual mean spring level (March–May) by cluster over 2010–2026, with the handbook's MSL9 and MSL5 beside it as levels (D-346 Note). The summer-minimum trend becomes a sentence. 5. **2005–2009 is kept and reported, not dropped.** Wherever it is the subject, the analysis keeps it: Paper 2's shifting-baseline and coastal sections (D-344), the 2009-step tests, and Paper M §5.1's step test. In Paper M §5.1, the fixed floor's offset at NW3–NW5 is stated to be the 2009 step. 6. **The 1989–96 and 1951–53 hindcasts** are run from the 2010 fits, and the CCW cluster test against the 2010 partition.

**Revisit if** the 2005–09 high stand is explained, as a lake level, a canopy or a grazing record (D-273's revisit list); or the 2010 partition fails its own stability test after the run.

### D-348 — Four hydrogeological clusters, from Ward's linkage on the Euclidean correlation distance; land cover a fixed second level; boundary wells flagged by a rule set in advance; the k = 7 sub-structure reported

*2026-11-27*

(Martin, 2026-11-27: "k = 4"; "C3 should be called the Western Dune. The flag well should be called Boundary Wells … Otherwise, I approve D348. Add K7 as you outline".) 1. **The distance.** Ward's linkage on √(2(1 − r)): Script 02 1.21.0, and Scripts 31 and 51 to match. 2. **The partition.** Four clusters, formed on January 2010 – February 2026 (D-347's window). k = 4 is chosen by the height ratio, and reported with Mojena's rule, the silhouette, the consensus per cluster and the window test.

**Revisit if** - a cored or geophysical transect places the boundary wells; - the record from 2010 lengthens enough to settle the 2011 sensitivity; - a land-cover series for every well makes a time-varying classification practical; - the broadleaf restock is tested as the reason the northern group sits apart.

### D-349 — The pipeline review after D-348: every fit states its window; eighteen slips fixed; twelve questions settled

*2026-11-27*

(Martin, 2026-11-27: "otherwise approve d349", after B1–B12 and the edge rule.) 1. **Every fit states its window.** - `fit_ssm` and `fit_ssm_censored` no longer cut at `RECORD_FIT_START` by default. Each caller passes `start=RECORD_FIT_START` or `start=None`, and `model_utils` passes `start` through on every inner path (the censored fit's OLS calls and the Model B bound refit). - D-347's window is unchanged. What changes is that no fit takes it silently. - This mends the empty "before the 2009 step" fits in Script 25 (NW3 and NW4, Paper M §5.1). It also mends the record-length blocks (50a), the reverse split tests (48, 50b, 50c, 50e), E10's BIC frame (50e) and Pastas' period (48). - Scripts 05, 15, 17, 23, 30, 31, 51 and 55 move to D-347's window where it applies. 2. **The eighteen slips (A1–A18 of the consolidated list) are fixed.** They include: - cluster-level numbers from cluster-level wells in Scripts 03, 07 and 20 and in `pipeline_params`; - tests of the partition on the four clusters, not the five groups (07, 31, 51); - Script 55's merge; - the keys and labels of Script 02; - Script 29's C3; - text generated from its own tables (14b, 11c, 16); - the return fraction f calibrated on WMC3's own fit; - Script 08's free run reset at gaps; - Script 21's phases from 2010. A dated Note on D-348 corrects its sensitivity sentence: at a margin of 0.35, D9 joins as well. 3. **B1, the volumetric water balance:** the forest groups are on throughfall (rain less 24 % interception), because interception sits in recharge. C3f's β₁ is 0.751 of C3o's. C4's row is flagged as not identified. 4. **B2, the scenario comparison:** every bar is a sustained level change, as D-239 says. The scraping step, the clearfell and the climate bars are no longer set on one "mm/month" axis. 5. **B3, the clearfell anchor:** carried as a range, drift free (+0.108 m) / drift fixed (+0.077 m, D-076) / drift-free difference-in-differences, through every forest scenario. The papers say the central value depends on the drift model. 6. **B4, Script 31's forest test:** scored on C4 alone, what the clustering found (κ 0.66). C3f is defined by the polygon, so it cannot be tested against it. 7. **B5, the interception sweep:** kept as the robustness check it is. It shows the convergence does not depend on the fraction, and C4 converges even uncorrected. The evidence for interception is C3f against C3o, the same hydrogeology under a different cover: the β₁ ratio, and Sₐ on unclipped event medians. 8. **B6 and B7, wells near a management boundary** (Martin, 2026-11-27: "perhaps nw11, lis and Fe1 and Fe3 could be excluded because they are close to boundaries"; "Fe3 and FE1 are close to the clear fell area so that's what I'm counting as the boundary"). - The boundaries are the land-cover management changes: the December 2017 clearfell and the 1995 broadleaf restock (`data/geo/clearfell.geojson`, `broadleaf_restock.geojson`). - **Rule:** a well inside either polygon, or within `config.LANDCOVER_EDGE_M = 50` m of it, has land cover "edge". The distance is fixed before the list is read. The list (`landcover_boundary_distance.csv`):

**Revisit if** a land-cover series for every well makes a time-varying classification practical; a surveyed clearfell edge moves a well across the 50 m line; or stage 2 of the review (the fields) finds a published number that the fixes here do not explain.

### D-350 — Short-window comparisons fit Model A first, with Model B beside it; shifts are quoted in units with their errors, never as percentages

*2026-11-28*

(Martin, 2026-11-28: "Model A as primary for before-and-after comparisons on periods under about five years, with Model B beside it I think is a good idea"; then "yes approve" to this wording.) 1. **For before-and-after comparisons on eras shorter than about five years, Model A is the primary estimator.** Model B is quoted beside it, each with its standard error. This covers Script 09b's scraping BACI and any other split-window test. 2. **Shifts are quoted in units, not as percentages of the pre-era value.** 3. **09b's scraping result is reported as a non-result.** No uphill group's β₃ shift is distinguishable from zero under either model. Every group is shown, with its error (Martin: "I think we need to quote all the results, as it looks like we might be cherry picking"; "seems all the scraping results are noise").

**Revisit if** Script 10's clearfell eras show the same collinearity. They have not been checked.

### D-351 — Cluster membership is judged by the consensus margin; the Pearson tiers are retired as a membership test; Pearson assigns the extended-network wells

*2026-11-28*

(Martin, 2026-11-28: "I approve your recommendation about the Pearson's analysis"; then "I approve D-351" to this wording.) 1. **Reference wells:** membership is the D-348 consensus margin only. Core is 0.70 or more (config.CORE_MARGIN), weak is 0.40–0.70, and boundary is below 0.40 or placed by the resampling (Script 02, `02_17_membership_margin_map.png`). 2. **The Pearson tiers are retired as a membership test.** This covers Core, Fuzzy and Spy (Δr ≥ / < 0.05 between a well's own cluster mean and the next) and the multi-cluster flag (r > 0.90 with three means). 3. **Extended-network wells:** Pearson assignment stays. Their records are too short to enter the resampled clustering, so each well joins the cluster mean it correlates with best (Script 06). The correlation and its gap to the next cluster are reported as the strength of the assignment, without tier names. 4. **Script 05 stays as a diagnostic,** described in the Methods Supplement as above. - No document quotes its tier counts. - Its map (`05_pear_01_spatial_confidence_map.png`) leaves the report. The consensus-margin map replaces it there, as in Paper 1's Figure 5. - The papers, report, Methods Supplement and Supplementary Material use one wording.

**Revisit if** a membership test is found that discriminates within C2 and C3 better than the consensus margin.

### D-352 — Boundary wells are set at the natural gap in the consensus margins; the coefficient test is stated by the left-out share across every cutoff; the core tier is retired

*2026-11-29 · **superseded***

1. **Boundary wells.** A reference well is a boundary well when its consensus margin lies below the largest gap in the sorted margins, searched between 0 and the well-placed wells. Script 02 finds the gap on every run and records both of its ends. No cutoff is typed. On the run of 2026-11-29 the gap is 0.40–0.52, which gives 14 boundary wells, CEH11 among them. 2. **The coefficient test** is stated by the left-out share: each well is assigned to the nearest cluster centre in coefficient space, with that well left out of the centres. It is reported as its range over every cutoff, with its chance level and permutation p. The Ward-cut adjusted Rand index leaves the headline. If it is kept, it goes in the Supplementary Material as a range, never as one value. 3. **The core tier (margin ≥ 0.70) is retired.** A reference well is a member, with its margin shown, or a boundary well. `config.CORE_MARGIN` and the core/weak counts go. 4. **The sweep is published.** Every cluster-level result is shown against the cutoff in the Supplementary Material and SI, with the statement that no conclusion depends on it. The ranking of C4 against C3f on β₁ is not stated: it is the one order that changes with the cutoff. 5. **The documents describe the method as it stands.** They do not cite the earlier cutoffs (0.25 in D-348, 0.40 in its Note of 2026-11-28). The earlier cutoffs are recorded here and in D-348, and nowhere else.

**Revisit if** the margins lose a clear gap (two gaps within 0.02 of each other), when the rule must choose between them; or a re-run moves the gap's lower end above 0.50.

### D-353 — Paper C is revived as a standalone paper on the 2009–10 fall: aquifer memory against a near-shore excess

*2026-11-30*

(Martin, 2026-11-30: "would incorporating this material into paper 2 make paper 2 to large, if so revive paper c"; earlier the same day, of the draft: "I suppose this is the replacement paper C".) It would: Paper 2 is 10,744 words of body text with no coastal section yet (the D-344 restructure was never applied to it), and the material is about 3,750 words, which takes Paper 2 to about 14,500 — the size at which Paper 1 was judged "rather large again and dense" in D-344. So: 1. **Paper C (Hollingham 2026f) returns as a standalone paper**, rebuilt from `working/updates/analysis_2026-11-30/PAPERC_DRAFT.md` as the next version of the family, every number a field (D-219). Its question is the 2009–10 fall: how much was the aquifer draining a wet period through each well's own memory, and how much a near-shore excess; both readings of the excess's cause are left open (Martin, 2026-11-30: "Leave both readings of the boundary open"). 2. **PaperC is live** in `tools/doc_tier.csv` (phase 2, set by D-353). PaperC_SI stays frozen until the paper's own text settles what its SI carries. 3. **Paper 2 keeps its management question.** It cites Paper C for the coast and the fall, and does not grow a coastal section. 4. **D-344's findings stand inside Paper C:** distance zones only, no per-cluster breakdown; the post-2011 coastal gradient is not separable from the April 2015 scrapes and is reported with that caveat, never as an ongoing coastal rate on its own.

**Revisit if** a journal will not take Paper C as a companion; or Paper 2, after its own restructure, falls well below 10,000 words and the two papers are better read as one.

### D-354 — The headline coastal fit starts in 2010; the BACI drift term returns to easting; the Paper C SI is retired

*2026-11-30*

(Martin, 2026-11-30: "yes move to the 2010 window and retire the SI"; then "option 2" — carry the 2010 fit into the clearfell BACI; then "Easting".) 1. Script 25's headline fits (full, forest-free, C3-only, canopy-controlled) and everything built on them start at `COASTAL_FIT_START` (= `RECORD_FIT_START`). The window sweep, the rolling windows, the before/after-2011 split and the step tests keep the whole record: their subject is the window or the step. On the 2010 window L = 483 m (95% CI 423–543 m) and the rate at 150 m is −16.1 mm/yr (CI −22.9 to −9.3), against 902 m and −26.4 on the whole record. 2. D-111's premise no longer holds. With L = 483 m both the clearfell Impact well (553 m) and the Forest controls (mean 955 m) lie beyond the reach, the coastal differential between them is zero, and the coastal covariate removes no drift (clearfell step 0.016 m against 0.108 m). The data still show a differential pre-fell trend (Impact − Forest −13.3 mm/yr, p = 0.006). `BACI_DRIFT_DESIGN` returns to `easting`, which fits that drift without attributing it to the coast. The headline clearfell step is unchanged (0.108 m, p = 0.003); `s_coast` and the fixed-at-1 sensitivity lose their meaning (0.063 → 0.026 m; the 09d drift-fixed anchors are now empty). 3. The Paper C SI (`PaperC_SI_v1_1`) is retired: it is no longer a mirror source and its mirror is removed; its ODTs stay on Drive as a record. It backed Paper C v1_1, the coastal-gradient paper, and its decomposition rested on L = 902 m and on the C5 cluster that D-348 replaced; Paper C v1_4 cites none of it.

**Revisit if** a coastal fit whose reach again spans the Impact–Forest separation; or Paper 2 needs the drift attributed to a cause.

### D-355 — Job sessions are started by the launcher with a launched prompt that may attach the private repository; one chat name per live job

*2026-12-02*

(Martin, 2026-12-02: "Push and record a decision", on the wording proposed by J-35.) A job session is started by the launcher with create_session on NRG (source_url public) and the job's `--launched` prompt, which permits add_repo for Newborough_Hydrology_working and nothing else; a session a person opens keeps J-17's rule. One chat name per live job: chat_register refuses a second registration. Concretely: every start prompt's first line says it runs in Claude Code (claude.ai/code) on NRG with both repositories selected, not in a claude.ai chat, and the HQ page's start console opens claude.ai/code rather than the claude.ai project; `job_queue.py prompt J-x --launched` emits the launched variant; `chat_register register` refuses a name whose row is not `done` unless the caller's `--link` equals the row's, or it adopts a row another chat seeded.

**Revisit if** create_session gains a way to attach both of an environment's repositories (the launched Setup block then goes); add_repo in a launched session starts to stall or prompt; claude.ai/code gains a link that pre-selects an environment and its repositories (the page should then use it); a legitimate need for two sessions under one chat name appears.

### D-356 — A read-only supervisor session and a question register with stopping rules and a test budget

*2026-12-02*

(Martin, 2026-12-02: "drafted", answering "Do you approve D-356 and D-357 as drafted?") 1. **A supervisor session** is a kind of session, defined by `SUPERVISOR.md` at the repository root. It runs in claude.ai/code on the public repository only, does not run `cloud_setup.sh`, and never runs the pipeline or a test, edits, commits, pushes, claims, locks or queues. It reviews result cards against five checks (visible, bigger than the measurement, survives a nudge, would change anything, two sentences) and gives one of four verdicts: finding, suggestive, not resolved, not supported. Its verdict is advice, not a gate. It may plot a committed output CSV in a scratch directory outside the checkout, as a look and not a test (Martin, 2026-12-02: "I keep the paragraph allowing the supervisor to plot"). `notes/reference/SESSION_MODES.md` describes it. 2. **The question register**, `notes/reference/QUESTION_REGISTER.md`, ids `SQ-nn`. Every scientific question that has had or is about to have a test has one entry, with its stopping rule written before the first test and a budget of the first test plus two follow-ups unless Martin sets another. A question whose budget is spent is written up as it stands and reopens only on its "Reopen only if" line (new data or a documented site event, never a new method on the same record). 3. Stopping rules and the budget apply to small follow-ups as well as registered tests. 4. A marginal result (roughly p 0.01–0.10, or one that flips on a change of window) is reported as suggestive or not resolved, never as established. 5. **Referral to a person** (`SUPERVISOR.md` §9): the supervisor tells Martin to take a question to a statistician, hydrogeologist, NRW or a colleague when the conditions listed there hold; the entry records the referral and the question waits on it. For each paper's headline statistical claims a human statistician or hydrogeologist is asked to check the method; which claims, and who, is Martin's to decide. 6. Only a working session edits the register, on Martin's yes; the supervisor drafts the text.

**Revisit if** the supervisor's reviews are not being read or acted on; the two-follow-up budget proves too tight for a question with genuinely new data each round; a human supervisor or co-author takes the role.

### D-357 — The December 2017 clearfell is reported as an inconclusive trial, with a section on what a designed trial would need

*2026-12-02*

(Martin, 2026-12-02: "drafted", answering "Do you approve D-356 and D-357 as drafted?") No further tests of the clearfell on the present record. 1. Paper 2 reports the clearfell as an **inconclusive trial**: the step as a range depending on the drift model, with no headline or abstract sentence presenting an effect as established. The scenario tools carry the same caveat. 2. Paper 2 gains a section, **"What a designed trial would need"**: baseline, scale, controls beyond the coastal reach and the scrapes, replication, one change at a time, after-care fixed in advance, analysis fixed in advance, duration. Baseline length and block size are left for Martin to quantify. 3. The design constraints are stated as such in Paper 2: the April 2015 scrapes less than three years before (no clean baseline); about 4.2 ha felled inside a much larger plantation; one block, no replication, one Impact well with a full record (WMC3) and four edge wells; the block straddles the boundary between the two forest clusters; the coastal controls stepped in the 2009–10 fall (D-236).

**Revisit if** a larger felling with a clear baseline and unaffected controls; or several more years of record make the step stable across drift models.

### D-358 — Paper 2 is restructured around what the network measured; the confirmed drifts are cleared before the four-cluster pass; CEH36's record is on one zero

*2026-12-02*

(Martin, 2026-12-02: "a - yes the zero was moved later, and all previous levels and upstand were corrected. b - yes, c after"; then "yes push, and write D-355" — D-355 to D-357 had been logged by other chats in the meantime, so this is the next free number.) 1. **CEH36 is on one zero across the April 2015 scrape.** The zero was moved later, and every earlier level and the upstand were corrected to it. The CEH36 − CEH4 step is therefore not a change of datum. The local scrape gain stands as measured on one pair: annual mean gap −0.04 m (2011–14) to +0.11 m after; summer-minimum shift +0.14 to +0.19 m depending on definition (09c/09e give 0.14 and 0.195; register SQ-05). The caveats stay: one pair, four pre-scrape years, and the gap already rising before April 2015. 2. **Paper 2 is restructured around what the network measured.** It leads with the local scrape gain at CEH36. It then reports the felling as a trial that could not be detected (D-357 governs how), and states what the network could and could not detect. Paper 2 no longer ranks the interventions against "coastal-retreat drawdown" as the largest local term: D-354 halved the reach and placed the clearfell wells and the Forest controls beyond it. 3. **Order of work: the 141 confirmed drifts first, then the four-cluster pass.** The confirmed DRIFTED rows in `cite_check` are cleared (each one checked against its table header, CLAUDE.md §5) before Papers 2 and M, the Paper 1 SI and the plain companions are moved onto D-347/348/354 (four clusters, the 2010 window, no C5).

**Revisit if** a second scrape pair, or a re-survey that contradicts the corrected CEH36 zero; or the drift clearance turns out to need cluster-relabelled keys, in which case the two passes merge.

### D-359 — Forest against warren becomes Script 56, an opt-in pipeline step whose every number is a field; the finding is a C4 one, not a land-cover one

*2026-12-02*

(Martin, 2026-12-02: "push it c4 findings Ishould be a pipeline step even if its a senaytnce, all numbers have to be tracable fields"; then, of the options set out: "New Script 56", "R1b + R3 + controls", "Build now".) 1. **Script 56, `56_forest_warren_divergence.py`, opt-in diagnostic (tier X), Phase 21** beside Scripts 53 and 54, which test the departures from the climate model. It reads committed outputs only (`02_cluster_stats.csv`, `01_wells_reference.csv`, `22_residuals_wide.csv`, `01_climate.csv`). 2. **Groups are D-348's**, In_Cluster_Level wells: forest = `FOREST_CIDS` (C4, C3f), warren = the rest; C3f against C3o is the land-cover control within one hydrogeological cluster; the edge wells (D-349 (8)) leave a `forest_noedge` sensitivity. **Window: D-347.** 3. **Readings fixed before the run** (`config.FW_*`): R1 own-variability flags; R1b, group A's anomaly regressed on group B's, the unshared part per water year in SDs; R3, the Model B residual difference summed over the water year (the change the weather did not explain), z over the window's water years; the five wettest 3- and 6-month windows of P − PET and each group's rise across them. Flag at |z| ≥ 1, with 1.5 reported beside it. 4. **Every number is a field** in `56_report_numbers.csv` (`fw_*`), every water year included, so any later sentence cites a key and no typed number.

**Revisit if** the cluster or land-cover assignment of D-348/D-349 changes; Script 22's residual set changes form; or a document cites a quantity Script 56 does not emit (then the key is added, not typed).

### D-360 — The supervisor passes a brief to a named working chat only when Martin says

*2026-12-02*

(Martin, 2026-12-02: "pass to NRG tools setup, let it run the task. In future, if a task comes up pass it to that chat"; "yes, draft the §3 line"; "This chat never queues on its own, only when I say."; "yes to all five, push both", answering D-360/D-361 among five calls.) The supervisor still never runs, claims, locks, edits, commits or pushes, and never sends work on its own initiative. When Martin tells it to, it sends an agreed brief whole to the working chat he names ("NRG tools setup and registration", `session_0121bgnGSZ1m6F1ePr6jUfSA`, registered as 'Supervisor setup', from 2026-12-02) and tells him it was sent; that chat runs it under CLAUDE.md with Martin's approvals as usual. If the chat is gone or archived, the supervisor gives Martin the brief and asks where it goes.

**Revisit if** the named chat is archived; or a brief goes out that Martin did not ask to send.

### D-361 — Paper 2's headlines follow the question register

*2026-12-02*

(Martin, 2026-12-02: "pass the Paper 2 headline fixes to that chat too. create the decision entry."; "yes to all five, push both", answering D-360/D-361 among five calls.) 1. **The clearfell winter step is not a headline.** The October–March step at the felled well (+0.128 m, autocorrelation-robust p = 0.048, 95% CI +0.001 to +0.254 m) is one seasonal slice of an annual step that is not significant under autocorrelation-robust errors, among more than a dozen tests of the clearfell. Under D-356(4) and D-357 it is reported in the body as suggestive, with its interval and the count of tests, and is left out of the Highlights and the abstract. 2. **The scrape at CEH36: the finding is the rise in mean level,** 0.12–0.16 m across the raw and synthetic-control comparisons started after the mid-2012 step. **The summer-minimum gain is suggestive:** 0.14 m after the 2012 step, on two summers before the scrape (p = 0.03). The full-baseline 0.195 m is given beside it, with the reason it differs. Paper 2 and Paper C quote the same pair. 3. **The coastal term is stated as Paper C states it:** before 2011 a near-shore excess with both readings of its cause open; after 2011 not separable from the scrapes (D-344, D-353). It is not called the largest local term unless an output shows that on the record as it now stands. 4. Register entries SQ-01, SQ-03, SQ-04 and SQ-05 are updated to match (budgets and stopping rules recorded; SQ-05's status split into finding / suggestive).

**Revisit if** a statistician's check of Paper 2's headline claims (D-356(5)) says otherwise.

### D-362 — Paper M is cluster-free; the clusters belong to Paper 1 alone

*2026-12-02*

(Martin, 2026-12-02: "Yes, please. Have paper M cluster free."; "yes to 1, 2, 3, 4 and 6", answering the coordinator's list, item 2 being this entry with the D-268 line added, items 3–4 J-40's design questions.) Clustering the water-level records and modelling the water table are separate processes, and Paper M's question is the model. 1. **Paper M carries no cluster.** Every result is reported per well (medians and ranges), by land cover where a grouping is needed, or for a named set of wells defined by location. Paper M cites Paper 1 once, for the grouping of the wells, and uses none of its clusters. 2. **What moves:** fitting to cluster centroids leaves Paper M. Lending a new well coefficients becomes lending a neighbouring well's (already tested in §4.5). Gap filling becomes filling from the nearest measured well (0.041 m for both: 51_04, nearest any 0.0411 m, nearest cluster-mate 0.0407 m). 3. **The main forest**, where the drainage coefficient is not identified, is named as a set of wells by location (the wells of the former C4, listed by name), not as cluster C4; if a number moves, stop. 4. **No clustering paper.** Paper 1 is the clustering paper. 5. This amends D-343(1) ("Paper M owns what the clusters are good for") and D-268 (E12's cluster-centroid basis leaves Paper M; its per-well tests stand), and removes the five-versus-four disagreement with Paper 1 v1_157. 6. Design calls (J-40's survey, `NRG_J40_paperM_cluster_survey_2026-12-02.md`): the drainage share (Table 2, §6.2) is given as the network median and range only; the two-store fit at centroids (§5) is cut; Tables 1 and 4 by land cover get a new emit and CSV, run under the `pipeline` claim once it is free.

**Revisit if** a journal or reviewer asks for the model results by hydrogeological unit; then Paper M cites Paper 1's partition, never its own.

### D-363 — Martin's push approval reaches a working chat through the HQ page

*2026-12-02*

(Martin, 2026-12-02: "you need to be able to pass on my push permissions for the interface and the coordinator role to work"; "yes to 1, 2, 3, 4 and 6", item 1 being this entry as drafted in `NRG_draft_D363_push_approval_relay_2026-12-02.md`.) The approval is still Martin's, every push; only the route changes. 1. A chat ready to push tells the coordinator: repository, branch (`main`), the commit sha(s) and a one-line summary. The coordinator puts a **push card** on the HQ page. 2. Martin answers the card (Push / Not yet / Ask me). The page writes his answer to its `approvals` collection: the card id, his answer and exact wording, the shas, the time, his user id. **Only the page writes `approvals`**; no session writes or edits it (`hq_snapshot` excludes it). 3. The coordinator relays the answer by `send_message`, naming the record. The receiving chat **reads the record itself** from the store and pushes only if it says Push, names the chat's exact HEAD sha(s) for that repository, and is unused; then it marks the record used. One answer, one push of those commits: a new commit is a new card. 4. Martin saying yes in the coordinator chat counts the same way: the coordinator writes it as a card answered with his quoted words, and the chat checks it as above. 5. Unchanged: never force-push, never push off `main`, gh-pages only through `nrg_git.sh` 13). The doc_lock / chat_register / job_queue record pushes stay exempt (D-314).

**Revisit if** a push happens without a matching record; a working chat cannot read the store; a session's harness refuses a push on a relayed approval (then Martin's yes in that window remains the fallback).

### D-364 — The coordinator archives finished jobs' sessions

*2026-12-02*

(Martin, 2026-12-02, in the coordinator chat: "You also need to be able to archive tasks and sessions when they have finished".) The coordinator ('Supervisor setup', D-360's named chat) archives a working session itself, without asking, when ALL of these hold, checked from the records, not from the chat's word: 1. its job is `done` in `working/job_queue.csv` (or, for a chat with no job, Martin has said its work is over); 2. its chat status in the register is `done`, and it holds no claim and no documents lock (`work_board.py`); 3. its commits are on GitHub in both repositories: nothing it reported as unpushed is still unpushed; 4. its handover entry and changelog delta exist (`session_handover --check` green on the pushed tree). If any one fails, the coordinator does not archive: it asks the chat to finish, or puts the item to Martin. After archiving it tells Martin in one line (and on the HQ page once that exists). A task in `tools/task_register.csv` closes on its own check, never by hand; "archiving" a task means the job row is marked `done` (`job_queue.py done`) and, if the task's check passes, nothing more. Archiving is reversible (`unarchive_session`); the coordinator never archives its own session, Martin's own chats, or a session that still holds work Martin has not seen.

**Revisit if** a session is archived with work unpushed or a claim held; Martin wants to see sessions before they close.

### D-365 — Interception loss is written Pᵢ, and it is a share of the PET budget

*2026-12-03*

(Martin, 2026-12-03, in J-40's chat: "Inter ception should be labelled P_I - P subscript I for inmterception to show it is interception. This should be in the decision log."; "IP_I is not on top of PET... pet is the total amount of energy that can evaporate water ET and P_I loss cant be greater than that."; "throughfall or stemflow was measured at Newborough - freeman 24%"; "yes, log D-365 with Pᵢ enter it to the symbol register and amend the rest of the corpus. Freeman should be in theref list".) 1. **Symbol.** The rain caught by the canopy and evaporated from it is **Pᵢ** (P subscript i, U+1D62, as Sₐ and β₃ are written): Pᵢ = F·P, with F = 0.24 the interception fraction Freeman (2008) MEASURED under the Corsican pine at Newborough (forest, clearing and Warren rain gauges and stemflow gauges, 2007; "The interception rate of the forest plot found within this study was 24%"), `config.FOREST_INTERCEPTION`. It is a site measurement, neither fitted nor a literature value; about 214 mm/yr at the site's rainfall. Writing it as a P marks it as rain that never reaches the ground. It replaces a bare *I* wherever a document uses one. Code names and report-number keys keep their names (`interception`, `water_balance_interception_mm_yr`), as D-320 kept `Sy`. 2. **Budget.** Pᵢ is drawn from the same evaporative energy as ET: **ET + Pᵢ ≤ PET**, with D-022's winter wet-canopy allowance (Note, 2026-11-28) the only exception. The water table receives the throughfall, P − Pᵢ. Pᵢ is never added on top of PET, and it is not "inside the evaporation term" of the model: a fit on gross rain takes it as a smaller rainfall response (D-349 (3)). 3. **The corpus follows.** Paper M §6.3's sentence is withdrawn and rewritten in J-40; the other documents that write a bare *I* or say interception is "part of the evaporation" (report9's Figure 11b and volumetric-table captions among them) are amended under their own claims. Freeman (2008) enters the reference list of every document that cites it.

**Revisit if** a new Newborough measurement of throughfall or stemflow changes F; a winter wet-canopy measurement changes D-022's allowance.

### D-366 — A working chat hands its commits to the coordinator through Drive; the coordinator pushes them on Martin's word

*2026-12-03*

(Martin, 2026-12-03, in the coordinator chat: "yes, log D-366 and build it".) `tools/handoff_bundle.sh` (1.0.0): 1. **send**, in the working chat: its unpushed commits in BOTH repositories (origin/main..HEAD) go as git bundles, with a manifest, to `gdrivefile:NRG_handoff/<UTC stamp>_<chat>/` (the Drive client the ODT archive already uses). The chat sends the coordinator the folder and both HEAD shas. Sending pushes nothing. 2. **receive**, in the coordinator: copies the folder down, verifies each bundle, fetches each HEAD into `refs/handoff/<folder>/…`, and refuses unless the shas match what the chat sent; prints log and diffstat. 3. The coordinator shows Martin the change in a few lines and asks; on his word **in the coordinator chat** it runs `land` (merge onto main), `check_all`, pushes both repositories (`origin HEAD:main`), and tells the chat, which then archives its ODTs (if any were not already) and releases its claims. 4. The coordinator pushes another chat's work only through this route, only the shas the chat named, and never edits them on the way; what it cannot explain from the chat's report it puts to Martin before pushing. 5. D-363 stands for the coordinator's own pushes and as the card that names the shas; a chat may still push itself on Martin's word in its own window.

**Revisit if** a bundle's base is not on GitHub (a chat behind origin); the coordinator pushes something the chat did not name; Drive is unreachable from either session.

### D-367 — Every chat is coordinated through the coordinator and its page

*2026-12-03*

(Martin, 2026-12-03, in the coordinator chat: "Really, I want to be coordinating all chats through you and the coordination artifact.") Every working chat sends its questions, design calls, draft approvals and push requests to the coordinator ('Supervisor setup', session_0121bgnGSZ1m6F1ePr6jUfSA) by send_message, not to Martin in its own window. The coordinator puts each on the coordinator page (https://claude.ai/artifact/9mMP2b95yR7APCJ4Zcv5Ke, `tools/coordinator/`) in priority order, with its recommendation, and relays Martin's answer word for word. Pushes go by D-366. A chat may still act on what Martin types in its own window (the latest word stands, as on 2026-12-03 for J-40's §6.3), and tells the coordinator so the page matches. Launch prompts carry this rule.

**Revisit if** the page's answers wait too long for the coordinator to pick them up (it cannot be woken by a click); the coordinator session ends.

### D-368 — NRG HQ is folded into the coordinator page: one page, one store

*2026-12-03*

(Martin, 2026-12-03, coordinator chat: "the coordinator also need the NRG Hq incorporating", "so really these should be on the needs you list"; J-45 built it; Martin logged it: "accept finding 4, chat list only, log D-368".) The coordinator page carries HQ's panels below "Needs you": who holds what (with the chat list and its links), the queue, gates, owed, tasks, findings and dates. HQ's start-a-session console is not carried (Martin: "chat list only"). The HQ pass (`hq_snapshot --db-ops`) writes the coordinator page's store, and HQ's URL is a pointer to it. A queued job whose only unmet condition is Martin's (a push, or `held_by_martin`) is a card on his Needs-you list, made and closed by the pass, never deleted.

**Revisit if** the store outgrows the page (the pass writes ~100 docs a run); Martin wants the start console back.

### D-369 — Paper 1 quotes the fitted-floor model's coefficients and refers to Paper M for the model

*2026-12-03*

(Martin, 2026-12-03 19:29Z, coordinator page, card q-2026-12-03-j34-edits, option "As recommended, without 7"; J-34 proposed it from Martin's 2026-11-26 instruction.) Paper 1 states the model equation and what each coefficient means, and quotes the coefficients. Every property of the model (its fitting, including at dry wells; its forecast tests; the fixed-floor comparison; the water-balance closure as a property of the fit) is Paper M's (Hollingham, 2026c), and Paper 1 refers to Paper M for it. The same answer approved: J-34's edits 1-6 but not edit 7 (the Abstract keeps its closure sentence); not adding D-344's planned Paper 1 paragraph, since D-353 moved the fall to Paper C; and re-pointing Paper 1's three coast citations from Paper 2 (2026b) to Paper C (2026f).

**Revisit if** Paper M is not accepted, or is published after Paper 1, so that Paper 1 cannot cite it for the model.

### D-370 — Interception's water loss sits in β₁; its energy use may also sit in β₂

*2026-12-05*

(Martin, 2026-12-05, coordinator chat: "B2 … will have evaporation included in it as well, as in some water is not being evaporated from the ground because evapotranspiration has been evaporated the interception directly before it reaches the ground … the B2 coefficient in some ways accounts for interception"; then "Adopt the wording above (β₁ carries the water loss, β₂ may carry the energy use)"; "d370 should be cards"; card review-2026-12-05-d370, 12:27:37Z: "1. Approve D-370 and the §8.1 text as drafted".) 1. **β₁ carries the water loss.** Only throughfall, P − Pᵢ = 0.76·P, reaches the water table, so a fit on gross rain returns a smaller β₁ under forest. Evidence: C3f's β₁ is 0.75 of C3o's (03_03, Model B; 2.34 against 3.11), the same dune under the two covers, against the throughfall fraction 0.76. This is D-365 (2) and D-349 (3), unchanged. 2. **β₂ may carry the energy use.** The canopy evaporates Pᵢ with energy from the PET budget, which then cannot drive AET from the ground and the water table. Where wet-canopy evaporation tracks available energy rather than rain, as it can on a frequently wet maritime canopy, a fit puts that competition on the PET coefficient: a smaller β₂ under forest. Evidence: C3f's β₂ is 0.68 of C3o's (1.32 against 1.95). The fit does NOT separate this from other causes of a smaller forest β₂ (rooting depth, depth to water), and C4 (β₂ 2.49, a different cluster on different ground) does not show it; it is stated as "may", never as a measured share. 3. **What is withdrawn:** "Interception is not in β₂" (INTERCEPTION_TREATMENT §8.1, 2026-12-04) and any document sentence saying β₂ is silent on interception. What is NOT revived: "β₂ carries the canopy loss" / "interception cancels in the net surplus" (Script 16 1.15.0 rationale, withdrawn by D-349 (3)) — the water loss is in β₁, and nothing here moves it to β₂. 4. **Numbers do not change.** Pᵢ = 0.24·P (D-365 (1)), the throughfall water balance (D-349 (3)), Pᵢ + AET ≤ PET and every fitted coefficient stand. This is an interpretation of β₂, not a change to any model or output.

**Revisit if** a wet-canopy evaporation measurement at Newborough shows Pᵢ tracking rain, not energy (the β₂ route then falls away); a fit with an explicit forest × PET term separates the canopy's energy use from rooting and depth effects.

### D-371 — Saturated thickness is set per cluster from the boreholes where they lie; the 15–2 m wedge is a labelled sensitivity

*2026-12-06*

(Martin, 2026-12-06, card q-2026-12-06-j55-borehole-b, 00:49:40Z: "1. B: C3 = 6.5 m (NH1/NH2), the per-cluster set above; T-180 wedge along the borehole plane"; then on the decision card, coordinator page, 09:35: "1. Add it as drafted (with your answer quoted); keep the range at 3–8 m for now".) 1. `DRAWDOWN_B_BY_CLUSTER` replaces `DRAWDOWN_B_M`, each value with its basis beside it: C1 Lake Edge **6.5 m** (assigned, no borehole; shallow till/estuarine substrate per S2.2); C2 Dune **3.65 m** (measured: Borehole 3, 19 m from D44); C3 Western Dune **6.5 m** (measured: NH1 and NH2, inside C3o; the median of C3's three boreholes); C4 Main Forest **12.8 m** (assigned, deep aeolian sand; the Water borehole is the nearest; a lower bound). 2. Script 20 reads C3's value wherever it read `DRAWDOWN_B_M`, because λ, D and the drawdown, SLR, clearfell and trial-block constructions are all built from C3o's Sy and β₃. λ moves from 173.2 m to 197.5 m; D scales with b (×1.30), and every timescale built on D shortens by the same factor. `DRAWDOWN_B_M` stays as a derived name (= C3) because report9 and report16 bind it as number fields. 3. `DRAWDOWN_B_PROFILE` (T-180) is a **sensitivity, not a measurement**: a planar wedge from 15 m to 2 m across the monitoring network, along the gradient direction of a plane fitted through the four boreholes (thickest NNW, thinnest SSE), reported as b and λ at each cluster centroid. The fitted plane (b = 9.06 − 3.18·ΔE_km + 6.00·ΔN_km, residuals ≤ 1.1 m) is reported beside it. Neither replaces the per-cluster headline. 4. `DRAWDOWN_B_RANGE_M = (3, 8)` is unchanged (Martin: "keep the range at 3–8 m for now"). Whether the quoted sensitivity range becomes T-180's 2–15 m is left for a later decision.

**Revisit if** a borehole, auger or GPR survey measures the base inside C3o or C1; or the clusters are re-formed so that NH1/NH2 no longer sit in C3; or the Water borehole's true depth is found and the plane is refitted.

### D-372 — The LiDAR-against-DGPS comparison is reinstated as a measurement in report8 §3.1.1 and Paper 1 §3.1; D-182's Revisit-if is met

*2026-12-07*

(Martin, 2026-12-07, review-2026-12-07-t181-drafts, 07:21: "Option three as one but key optional sentence about surveying a few wells"; q-2026-12-07-nrw-dtm-date, 07:24: "The two dtms are the same. The march date is the publish date I believe"; q-2026-12-07-t181-upstand, 07:44: "1. Go ahead as option 3 with the same-DTM rewording, AND add one keyed sentence that the offset is not the upstand (Script 01b 1.8.1 keys the correlation)".) 1. D-182's Revisit-if is **met** by Script 01b 1.8.0 (J-58): the Welsh Government 2021–22 LiDAR DTM (10 m) and its NRW 2 m release, sampled at the 78 DGPS-ground wells, against the DGPS ground; `DEM_Ground_Elev` is never read. 2. report8 §3.1.1 carries the measurement as two paragraphs (J-59 §1a as amended: the waterline clause dropped, the two DTMs written as one survey at two resolutions, the "survey a few open wells" sentence kept, and one keyed sentence that the offset is not the pipe upstand). Its first paragraph's DTM is "flown March 2021 to April 2022 and published March 2023"; the "No check … is made here" sentence and NRW's stated ±0.15 m RMSE are removed. Every number is a field on a Script 01b / Script 01 key. 3. Paper 1 §3.1 carries J-59 §2a, two sentences, with "not the pipe upstand" in the reason clause and no new number for it. 4. Script 01b 1.8.1 keys the upstand check (`lidar_dgps_upstand_*`): open dune, n 59, r = −0.02 (10 m) and +0.10 (2 m) between a well's upstand and its offset; the SD widens 0.19 → 0.22 m and 0.09 → 0.13 m when the upstand is subtracted.

**Revisit if** the cause of the open-ground offset is established (vegetation, ground change or datum), or a newer DTM or a repeat DGPS survey is sampled at the wells.

### D-373 — Paper M is a model-choice paper: TLM, Model A and Model B compared head to head on forecasting skill; D-334 stands everywhere else

*2026-12-08*

(Martin, 2026-12-08, chat: "I think paper M should be just about the modeling. It shouldn't be about partitioning, evaporation and drainage. That is really papers 1's territory. Really, we're just comparing which choice of model to use, whether it's the Pastor's SSM model B or against model A, the old model A, or the TLM, and how good their forecasting abilities are."; then, on the card question-2026-12-08-paperM-structure: "on number 1 and D334, I'll follow your recommendation in leaving it, comparing it head to head in paper M only, and leaving D334 in force everywhere else. The legends on the graphs, this is point 2, mention model B. … Figure 5. … the figures in the paper weren't in order.") 1. Paper M's question is which model to use for forecasting a dune water table: the TLM, Model A (fixed floor at 3.7 m and at mean high water) and Model B (the fitted floor, Pastas month by month), each scored on every test. 2. The partition, evaporation and drainage material (§6 including §6.3, §4.7, §9.1 and the water-balance estimators) leaves Paper M for Paper 1. 3. In Paper M only, Model A is a compared candidate, defined in Methods. Elsewhere D-334 stands unchanged. 4. Paper M's figures name the models as the paper's text does (Figure 5's legend said "Model B"), and are numbered in the order the text first cites them.

**Revisit if** the head-to-head comparison shows Model A beating Model B on the forecasting tests, which would reopen D-332.

### D-374 — An inferred dry month is dropped, not censored; Script 48 blanks every dry-state cell

*2026-12-15*

(Martin, 2026-12-15, chat: "drop inferred dry months, and fix Script 48's interpolated values".) (1) `model_utils.CENSORED_STATES` is `dry_recorded` only: an inferred month is not a reading and leaves the fit like any other missing month. Recorded dry months stay censored, as D-281 holds. (2) Script 48 1.21.0 blanks every dry-state cell (recorded or inferred) of `01_wells_all` before it fits or scores anything, so no interpolated value is read as a level.

**Revisit if** a field record or logger shows the inferred months were in fact dry.

### D-375 — Paper M's 1989–96 hindcast comparison is headed by the open-ground wells; forest is reported separately

*2026-12-16*

(Martin, 2026-12-16, chat: "So in the hindcasting with the 1989 to 1996 worlds, we can see that the forecasting with the models is generally poor within the forest. So we should really be only counting non-forest influenced worlds for our comparison."; card paperM-1989-open-ground, option 1: "Open ground (6) as the headline; forest separate".) Paper M's model comparison on the CCW record quotes the open-ground wells (in_forest False, six wells) as its headline; the forest wells are reported separately, not pooled. Script 39 1.18.0 emits `ccw_{1930,first}_{open,forest}_{nse,bias_m}_median_{B,A37,AMHW,TLM}` and `ccw_{open,forest}_n_wells`.

**Revisit if** a canopy-aware forcing is added to the forms.

### D-376 — The 1989–96 open-ground error is reported against the model's ordinary error; the drier-climate bias is a hypothesis

*2026-12-16*

(Martin, 2026-12-16, chat: "being as the modern record error is similar to what would be seen in 1989 to 1996. So are we making too much of the difference there?"; "yes, make it a pipeline step and draft the rewording"; then "approve 1–8 and D-376, build v1_87".) - Script 39 1.21.0 scores the same open-ground wells, coefficients and free run over every 84-month window of the modern record. The 1989–96 error is reported against that: out-of-sample windows -0.22 to +0.06 m, all within 54 mm/yr of the fit window's rainfall less PET; 1989–96 is +0.13 m at -117 mm/yr; the two driest modern windows give -0.22 and 0.00 m. - Paper M says the error is within the model's ordinary error over a span that long, and that one drier decade cannot show a drier-climate bias. The single-time-scale mechanism is stated as a hypothesis. - Paper M no longer says the projected falls are likely too small. The fixed-floor model stays beside each projection as the slower-return answer.

**Revisit if** a modern span as dry as 1989–96 is recorded, or a second independent drier-decade record is found.

### D-377 — Sentinel-2 wet-area mapping and the warren hindcast leave Paper M for a new Paper S

*2026-12-17*

(Martin, 2026-12-17, on his Paper M v1_91 review note b0079 and then in chat: "Take the Sentinel data out. I don't think it quite fits in paper 1 because it's about influences. Well, maybe it does, but it would make paper 1 quite big. And I think it actually needs explaining, so I think it's its own paper. Does that mean paper S?"; then "approve all three, send me the wording first"; then "approve, build v1_95 and plain v1_22".) - The warren hindcast (Figure 6 and its paragraph) leaves Paper M and its plain guide. Figure 5, the open-dune rule's free run against the network median, stays; §4.4 now defines the rule itself. - The Sentinel-2 wet-area mapping, its two curves, the flooding history and the warren hindcast become **Paper S**, a new document family, not part of Paper 1.

**Revisit if** Paper S is not written, in which case the mapping returns to Paper 1 with its method.

### D-378 — A one-month dry spell is bridged like a missed visit: capped at the pipe bottom, or a missed visit where the dry record is doubtful

*2026-12-18*

(Martin, 2026-12-18: "The pipeline fills gaps of one missing month, dry spells of one month should be treated similarly"; "That suggests that the reading isn't dry just missed if above the pipe bottom"; then "approve, treat the 5 as missed and cap the 24".) - A one-month dry spell carries the one-month bridge, as a missed visit does. - It is then tested. Reaching the pipe bottom needs a dip below the line through the neighbouring readings. Where that dip is deeper than the same well has ever shown in that calendar month (measured months with both neighbours measured), the dry record is doubtful: the month is a missed visit (state `interpolated`, the bridged value kept). On the 2026-12-18 data: NW3 2025-10, CEH7 2009-10, CEH13 2015-11, CEH14 2015-11, D41 2025-08. - Otherwise the dry record stands: the month stays `dry_recorded` (the censored fit still treats it as below the pipe bottom), and the bridged value is capped at the pipe bottom for every plain reader. 24 months.

**Revisit if** the field notes for the five doubtful months show the pipe was found dry (the test would then be too strict), or a dry spell longer than one month is ever bridged.

### D-379 — A boundary well is one whose consensus margin is not significantly above zero (leave-one-year-out jackknife, one-sided 95%); D-352's largest-gap rule is retired

*2026-12-19*

(Martin, 2026-12-19: "approve D-379, run it".) - A reference well is a member of its cluster when its consensus margin is significantly above zero: the margin, divided by its leave-one-year-out jackknife standard error, exceeds the one-sided 95% normal quantile (1.645). Otherwise it is a boundary well. - The jackknife reruns the year-block consensus with each year of the clustering window left out (`CONSENSUS_JACK_N_BOOT` = 1,000 replicates per year, seed `CONSENSUS_JACK_SEED` + year) on the placed labels. - Wells placed by consensus stay boundary wells (D-349 (10)). Boundary wells stay on every map and in every per-well analysis and leave the cluster-level quantities, as before. - Script 02 records each run's separation: `boundary_z_max` (highest z among boundary wells) and `member_z_min` (lowest among members). D-352's gap is still written (`boundary_gap_lo`, `_hi`) as information only.

**Revisit if** a run's `boundary_z_max` and `member_z_min` close to within a few tenths of 1.645, or the clustering window gains or loses years.

### D-380 — The clusters get their own paper, as a map of the site; Paper 1 keeps what the units do

*2026-12-19*

(Martin, 2026-12-19: "Approve the drafts and push".) 1. A mapping paper, Paper U (units; name and citation letter to be confirmed), asks one question: can routine dipwell records map a site whose subsurface geology nobody knows? It owns the clustering and the extension to the other wells; the tests of the clusters (membership, coefficient return, stability across the halves of the record and back to 1989–96); the agreement with what was already known of the site; and transferability. Its units are presented as units of water-table behaviour — a cut of a continuum, with their boundary wells and limits stated — not claimed as geology. 2. Paper 1 keeps what the units do: the model's coefficients by unit and by well, the forest comparison and interception, the water balance and the apparent specific yield, the residual field, and the change since 2010. It cites Paper U for the units and Paper M for the model, and repeats neither. 3. One owner per headline result (D-343 (2)) holds across the split; no result is a headline in both papers. 4. The split moves text; it adds no analysis. No new test, fit or tolerance, and no number changes except by being removed. 5. Order of work: Paper M and Paper U in parallel, either first; then Paper 1; then Paper C; then Paper 2. Papers F and S are placed by a later decision. Each paper goes to the journal when it is ready; the M-and-1 companion submission (D-343 (6)) no longer binds.

**Revisit if** the split leaves either paper too thin to stand alone, or a journal asks for the map and the water balance together.

### D-381 — Papers F and S follow Paper 2

*2026-12-19*

(Martin, 2026-12-19, supervisor chat: "yes, put F and S after paper 2, send it"; then, in the NRG coordinator chat, "approve D-381".) - The publishing order is: 1. Paper M and Paper U, in parallel, either first; 2. Paper 1; 3. Paper C; 4. Paper 2; 5. Paper F (D-346) and Paper S (D-377), in either order. - Each paper goes to the journal when it is ready.

**Revisit if** - Paper F proves too thin to stand alone (D-346's own Revisit-if: it then goes into Paper M §8); - or either paper is ready long before Paper 2 and holding it back gains nothing.

### D-382 — UKCP18 factors re-derived; Thornthwaite at the baseline heat index is the projection's PET

*2026-12-20*

(Martin, 2026-12-20, NRG coordinator chat: "rederive the UKCP figures"; "lets not use Penman as headline. The idea is that thornthwaites is easy to use for those with limited data, penmans is not"; "the idea is that we can see what effect using thornthwaite or oudin would have on future projections"; "let's not recompute the heat index, because that seems to give more like a Penman-like drop, which reserve managers would want if they're unable to calculate Penman … I think that's a valuable finding. I think we need to point out that both temperature methods underestimate the Penman, and the Thornthwaite does if the heat index values are recomputed"; "go ahead with all five"; "the manager advice belongs in the conclusion and also highlights. The abstract should carry the full weight per Monteith finding, and the 10 to 90% range should be quoted.") 1. The factors come from the UKCP18 probabilistic land projections (CEDA land-prob/uk/country/rcp85, Wales, v20220425), baseline 1981–2010, 3,000 joint samples, on the windows the pipeline applies them to (Nov–Mar, May–Sep). `UKCP18_SCENARIOS` holds the 50th percentile of each factor. 2. Rainfall: the samples' precipitation change. 3. PET: Thornthwaite, the pipeline's formula, driven by each sample's projected temperature with the heat index held at its observed series. Oudin, Thornthwaite with the heat index recomputed, and Penman–Monteith (wind held) are computed beside it (Script 50b 1.10.0, `method_pass`, 50_60). 4. The 10–90 % range over the samples is quoted. 5. Paper M states that the temperature-only formulas left to adjust (Oudin, Thornthwaite with the heat index recomputed) give about half the Penman–Monteith fall, while Thornthwaite with the heat index held gives about the same; the advice to managers goes in §5.4, the conclusions and the Highlights; the abstract carries it.

**Revisit if** the agreement with Penman–Monteith fails at a second site or with wind allowed to change; or UKCP18 is superseded.

### D-383 — Paper M's reviewers get a generated view of the one pipeline, not a pipeline of their own

*2026-12-23*

(Martin, 2026-12-23, NRG coordinator chat: "create a decision entry log for the paper-m route and page"; "yes, publish the UKCP 18-factor file and its derivation scripts"; "We do have permission to publish the CCW 1989 to 96 readings. It's under the general government license"; "script 47's paper M figures into its own step"; "reword the data availability paragraph".) 1. **One pipeline.** Paper M has no separate pipeline or repository. Its numbers stay in the registered steps, so that the code a reviewer runs is the code that produced the paper's fields. 2. **`run_analysis.py --paper M`** runs only the steps Paper M's fields need, worked out from the recorded provenance and never listed by hand. It is a reviewer's route; a ship still runs the full pipeline. 3. **A generated Paper M page** traces each number in the paper to its field, its CSV and the script that makes it, and gives the figures, the run order and each input's source and licence. Its `--check` runs in `check_all` from the day it is written (R22). 4. **A reproduction check** reports how many of Paper M's fields a reviewer's run reproduces. 5. **The UKCP18 factor file and its derivation scripts move to the public repository** (Open Government Licence v3). The UKCP18 NetCDF inputs stay out: their CEDA URLs and SHA-256 sums are published with the scripts. This is an exception, by Martin's decision, to keeping third-party data in the private repository. 6. **The CCW 1989–96 readings are published** under the Open Government Licence (Martin: "we do have permission"). 7. **Script 47's Paper M numbers and figure move into a step of their own** inside `--full`, so they regenerate with every run. The hindcast film stays on demand and is never re-rendered by this change. 8. **At submission, a tagged release gets a Zenodo version DOI** (the concept DOI is in CITATION.cff), and Paper M's Data availability statement cites it.

**Revisit if** - the journal or an editor asks for a standalone package (then a generated bundle, built from this route); - or the `--paper M` run differs from the full run on any field.

### D-384 — The papers form a series, M, U, 1, C, 2: a paper cites only those before it, and none cites the report

*2026-12-24*

(Martin, 2026-12-24, NRG coordinator chat: "Paper m is the first paper, paper U second, paper 1 third etc. So paper U can cite paper m, paper 1 - paper m and u... Etc"; "M, U, 1, c, 2, nothing vites the report"; "yes, log it and draft the citation fixes".) 1. **The series order is Paper M, Paper U, Paper 1, Paper C, Paper 2.** 2. **A paper cites only the papers before it in that order.** A companion document (a plain guide, a Supporting Information) follows its paper. 3. **No paper cites the technical report** (Hollingham 2026d). 4. **Each citation that breaks the order is rewritten.** It either cites an earlier paper or states the point directly. Every fix is drafted for Martin's approval before it goes into an ODT. 5. **The citation letters in tools/self_citations.csv are not changed by this decision.** They record the order in which the works were registered (2026a = Paper 1, 2026c = Paper M), not the order of the series.

**Revisit if** the submission order changes, or a journal asks for the papers to be submitted together.

### D-385 — A free run is one continuous run per well: no restart from the observed level after a gap or a dry spell, in every script and document

*2026-12-26*

(Martin, 2026-12-25, coordinator card PM137-fig7-continuous: "Let's not use restarts, and use same model everywhere".) 1. **Each well's free run is ONE continuous run**, from the first observed level of its window to the window's end. The model runs through gaps and recorded-dry months on the weather alone and is never reset to an observed level. 2. **NSE (and RMSE, and the free-run R²) are scored on every month read in that span**, including the month after a gap or a dry spell; a month in which the well was found dry is not scored (it is censored, as before). 3. **The same in every script and document.** Script 08 3.0.0 removes its restart logic; no flag keeps both. The other free runs in the pipeline already run continuously (Script 48's split test and 48_12/48_13, Scripts 39, 44, 47, 50b, 50c, 50e and 54) and are unchanged. 4. One-step (one-month-ahead) series are not runs: each month is still predicted from the observed level of the month before, so they exist only where that month was read.

**Revisit if** a test needs a model re-anchored to observations on purpose (data assimilation); that would be a new method, named as such, not a free run.

### D-386 — Paper M goes to the Journal of Hydrology first, at no open-access fee, with a preprint; a JHRS version is held ready

*2026-12-26*

(Martin, 2026-12-26: "yes, Journal of Hydrology with a preprint, draft the trim … but prepare both a jhrs and a joh version") (1) Paper M is submitted first to the *Journal of Hydrology*, on the subscription route (no open-access fee), with a preprint posted at submission. (2) **Two versions are kept:** the full Paper M line (the JHRS version: structured abstract, full body) carries every fix; a trimmed JoH version (plain abstract, a title that need not name the region, about 2,000 words fewer, detail moved to appendices) is derived from it so that corrections flow into it and only the cuts are its own. (3) The trim is drafted section by section for Martin's approval. (4) Papers U and 1 stay on D-343's JHRS route for now; the cost question returns for them later.

**Revisit if** the Journal of Hydrology rejects Paper M (submit the held JHRS version), its guide sets a length the trim cannot meet, or Papers U and 1 move journal on cost (then decide Paper M's companion status again).

### D-387 — A one-month gap, a missed visit or a one-month dry spell, is filled by the straight line between its neighbours; every fit reads a filled month as a level and no score scores it; the Pastas robustness check is its own pipeline step

*2026-12-27*

(Martin, 2026-12-27, NRG coordinator chat: "I prefer to actually interpolate the values across the 1 month dry gap. And this won't be too much of a stretch as shown by our analysis. Otherwise, I approve of your recommendations."; and, on the Pastas step, "If a script needs a new number, we should not just bury it inside an existing script, because otherwise it becomes difficult to manage. Please separate out the new pasta script from 50E and rerun the checks in the report and the method supplement, the pipeline readme and the readme, and all the other documents that will be affected, like the web page, when the number of steps changes.") 1. **Filling (Script 01).** Every one-month gap, whether a missed visit or a one-month dry spell, takes the straight-line fill between its neighbouring readings, with NO cap at the pipe bottom, and its observation state is `interpolated`. The D-378 "dry, capped" months become interpolated months like D-378's five missed ones. A dry spell longer than one month is unchanged (not filled, censored under D-281). 2. **Fitting.** Every fit, the censored floor models included, reads a filled month as a level; a filled month is not censored. Censoring (D-281) stays for dry spells longer than one month. Script 08's TLM and water budget stop dropping these months, as Scripts 39 and 48 already read them. 3. **Scoring.** No filled month is ever scored, in any forecast or skill score of a well's own record (split tests, free runs, in-sample free-run NSE, the modern-record bias): `model_utils.filled_months` reads the months from `01_observation_states.csv`. Scores against other records (the CCW 1989-96 and Ranwell readings) are not affected; Script 01 does not fill them. 4. **Clustering (Script 02).** The partition is formed on readings only: filled months are blanked in its frame, as dry months already are. 5. **The Pastas robustness check is its own step**, Script 48b (`48b_pastas_robustness.py`), registered at the end of Phase 19 (tier X, opt-in), after Scripts 39, 48 and 50b which it reads; Script 50e loses E20. The step count moves 71 -> 72 (opt-in diagnostics 17 -> 18, opt-in execution 13 -> 14) and every document that states it follows. **A new number gets its own pipeline step** (CLAUDE.md §1).

**Revisit if** a field note shows a one-month dry record was a true trough well below the line (the fill would then sit too high), or a test needs a filled month scored on purpose.

### D-388 — Martin's answers to the Gemini review of PaperM_JoH v1_13: true subscripts in the ODTs (Paper M's L_B becomes N_β3), the estimator synthetic test as its own pipeline step, all four extra PET formulas cited, five models named, the coastal forest's species

*2026-12-28*

(Martin, 2026-12-28, coordinator cards and chat, NRG coordinator session) 1. **Subscripts (Q6).** "Build subscript support." `tools/odt_edit.py` 1.16.0 gains `subscript()`: a literal becomes a base character followed by a true ODF subscript span (automatic text style `NRG_Subscript`), counted and guarded. α_B becomes α with a subscript B. 2. **N_β3 (Q6, the clash).** Martin: "N_B3", then "N with subscript β₃, though the 3 can't be double subscripted". Paper M's L_B (the months of record needed for a stable β₃) becomes N followed by ONE subscript span holding β and a plain 3, never a doubled subscript; in figure labels `$N_{\beta 3}$`. L_B stays the Boussinesq flow-path length (report8, report10, report11, the Methods Supplement; register row `L_boussinesq`). New register row `N_stable_beta3`. No figure printed L_B, so no figure changes. 3. **The estimator synthetic test (Q7)** is a new pipeline step, Script 48c (`48c_estimator_synthetic.py`, Phase 19, tier X, opt-in, after 48b), registered first as SQ-08. Its materiality rule was fixed in `config.py` before the run. Paper M §3.3 quotes the result as fields, whichever way it fell. Step count 72 -> 73 (opt-in diagnostics 18 -> 19, opt-in execution 14 -> 15). 4. **References (Q5).** Cite all four: Hargreaves and Samani (1985), Priestley and Taylor (1972), Makkink (1957) and Hamon (1961), with Thornthwaite (1948) and Allen et al. (1998, FAO-56). Checked against Crossref and OpenAlex. 5. **Five models (Q8).** The paper tests five: the water budget, the TLM, the fixed floor at 3.7 m, the fixed floor at mean high water, and the fitted floor. §3.4 says every test is scored for the last four, the water budget set aside; the TLM is not run on Ranwell's seasons because it has no steady level to start a 1930 free run from. 6. **The coastal forest (Q4).** "the forest is mainly pine, the clearing where nw9 was not planted with pine and poplar/birch naturally regenerated there". §5.2 says so, in its first paragraph and where it compares the two forests; §4.7.3's "The cause lies outside this paper" gives way to four testable explanations the record cannot separate. Also answered on the cards, recorded here and needing no rule: Q1 the abstract says Oudin gives two-thirds; Q2 §4.8 says the Penman–Monteith match is two errors cancelling, and Highlight 5 says "matched"; Q3 the 2080s remove the whole modern annual surplus (no "deficit"). New report keys for these: Script 50b 1.14.0 (P1–P3) and Script 03 1.37.0 (P4).

**Revisit if** a journal's production converts subscripts differently from LibreOffice's export; or Script 48c's verdict changes on a rerun.

### D-389 — Martin's answers to the external review of PaperM_JoH v1_14: the figure well a field and a gate, β₃ against the floor in place of the intercept's 0.96, a shared fitting section, numbered equations, the appendix tables, no frame taller than the page, the ORCID on the title page

*2026-12-28*

(Martin, 2026-12-28, coordinator cards and chat, NRG coordinator session) 1. **The well a figure plots is a field, and a gate checks it (card 1).** The well Figures 4 and 5 plot, and Figure 1 bolds, comes from Script 48's one choice (`wbfig_well`, `mean1930_well`, `site_map_figure_well`); the text and captions name it through a text field (field_sync's `@text`), never typed. `tools/fig_well_lint.py` (R72) fails `check_all` when they disagree. 2. **β₃ against the floor (card 2).** Paper M §4.7.2, report8 and the Methods Supplement quote the median correlation of the fitted-floor model's β₃ and floor estimates (Script 48 1.47.0; 0.79, positive at 65 of 66 wells), not the intercept's 0.96; the old key stays. 3. **One section for the fitting rules (card 6)**, new Paper M §3.4, for both drainage models; the β₃ bound and α_B are the fitted floor's alone. The paper's five core equations are numbered (card 9). 4. **Every row a table summarises is a table (cards 13, 14):** the 11 Ranwell pairings (Table C1, new Appendix C) and the 14 Pastas orderings (Table B1), written by table_gen from their CSVs. The JoH version's own appendices move on a letter (D, E). 5. **No figure taller than the page's text area (cards 18, 25).** `artefact_lint` CHECK D (R71) fails `check_all` on any frame in a live ODT taller than its page's text area; frames are resized keeping their aspect. 6. **The title page (card 21):** "ORCID: https://orcid.org/0000-0003-0253-9301" under the author, as `CITATION.cff` and `.zenodo.json` give it. No affiliation line ("I have no affiliations") and no e-mail address. 7. **§5.1 and §6 (card 11)** are redrafted for Martin's approval, not applied (`working/updates/drafts/joh/rv14_conclusions_draft_2026-12-28.md`). The other cards are edits recorded in changelog 2026-12-28b.

**Revisit if** Script 48 chooses a different open-dune well (the fields follow; the gate checks); or a document uses a page style other than Standard (CHECK D measures against each frame's own page).

### D-390 — No table or figure breaks across a page, and every caption stays with its exhibit, in every document; a gate holds it

*2026-12-28*

(Martin, 2026-12-28, coordinator chat, NRG coordinator session: "Tables are not allowed to break over pages, nor are figures. Captions are to be kept with the tables and the figures." and "the no split rule applies to every document") 1. **Every document** that `tools/doc_tier.csv` lists, at its newest version: no table may break between rows (its style carries `style:may-break-between-rows="false"`, and no `fo:keep-together` other than "always"); a caption keeps with its table or figure on the side the document puts it (`fo:keep-with-next="always"` on a caption above, on the table style or the frame paragraph when it stands below, and on any empty or frame-only paragraph between); a caption paragraph, or a paragraph holding both frame and caption, is kept together. 2. **A gate:** `tools/exhibit_split_lint.py` 1.0.0 (R73) fails `check_all` on any breach; `tools/exhibit_keep.py` 1.1.0 is the remedy, from the gate's own analysis, for any family (MAX_ROWS = 25 retired: every table is unsplittable). A derived family is fixed in its source and rebuilt. 3. An exhibit too tall for one page even with its caption is **listed with its height, never split by design** (LibreOffice still breaks such a table: measured on the Methods Supplement, same words, more pages); a figure that does not fit is scaled down keeping its aspect. 4. Layout properties only: no number, no sentence and no exhibit's size moves. Frozen documents take the change with REASON "D-390".

**Revisit if** a journal's production splits long tables itself; or a document needs a table longer than a page as a table (listed, not split, under point 3).

### D-391 — Figure 7 shows the spread across every well; the figure well fixed as CEH18; Figure 1's bold rule restated

*2026-12-28*

(Martin, 2026-12-28, coordinator chat and cards, NRG coordinator session) 1. **Figure 7 shows the spread of the error across every well** ("yes, errors not levels; make it Figure 7"): Script 50b 1.15.0's 50_56 draws, for each set, the monthly model-less-observed error as a median with a 10-90 % band, plus each well's NSE forward against reverse. The caption is the approved draft (card rv22-01, "Use this caption"), with the well counts as fields. 2. **The figure well is fixed as CEH18** (card rv22-02, "Fix CEH18"). The rule is documented in one place, `src/utils/config.py` FIGURE_WELL_FIXED, which records the tie and the two NSEs (0.785520 and 0.786722 about 0.786121). Script 48 1.49.0 reads it and warns if CEH18 leaves the tie. `tools/fig_well_lint.py` 1.2.0 holds wbfig_well to it. Nothing recomputes the tie. No number in the paper moved. 3. **Figure 1's bold set** (card rv22-03, "Use this set") is the well Figures 4 and 5 plot plus the wells whose runs Sections 4.4, 4.6 and 4.7 discuss by name: CEH13, CEH14, CEH18, NW9, NW11, NW13, WMC3 (CEH17, CEH20, CEH34 and D6 leave it). The caption reads "in bold, the well Figures 4 and 5 plot and the wells whose runs Sections 4.4, 4.6 and 4.7 discuss by name". The set still comes from the pipeline: 48_12's well plus Script 48's documented SITE_MAP_TEXT_WELLS.

**Revisit if** the open dune's split NSEs move so that CEH18 is no longer one of the wells nearest the median (Script 48 warns), or the paper's text changes which runs it discusses by name (SITE_MAP_TEXT_WELLS).

### D-392 — Paper M is defined on the open dune: 43 open wells read from 2010; the forest becomes its own section

*2026-12-29*

1. **Paper M is defined on the open dune.** Its models are tested on the open wells, and the chosen model is then applied to the forest in a section of its own, which says where and why it fails. This applies to Paper M and to PaperM_JoH. 2. **The open set** is the reference wells whose land cover is open dune (Script 48's `open_dune`) and whose record starts in 2010: 43 wells. The 7 that start later are dropped: CEH36 and CEH39 (2011), NW13 and WMC4 (2012), CEH40–42 (July 2014). Martin: "I think we do drop the 7 late starters. I think we've got enough open wells to actually make the analysis work." - The rule is one value in `config` that every step reads, not a list in each script. 3. **Edge wells are kept and marked, not dropped.** What counts as an edge well is left to Martin. Martin: "what is an edge well is a separate question. Let me think about that. I think we end up keeping the edge wells … We just have to highlight that it isn't an edge well if it becomes a problem." 4. **The Ranwell comparison keeps NW13.** That test runs the model back to 1951–53 from each well's 2018–26 fit, so a well's start date does not matter, and NW13 has the whole of 2018–26. The paper says so where Ranwell is described. Martin: "I agree with your treatments of NW13 and the Ramwell comparison." 5. **Pipeline:** each step that lacks an open-set number gains one, as additive keys. No refit is needed: every fit is already per well. The steps are 50a, 48, 48d, 50b, 44, 48b, and 51 if kept. Then a full run, and a "what changes" table on the 43 wells, for Martin, before any text changes. 6. **The document order:** the decision-log entry, the pipeline and its run, the table, then the text (abstract, results, the forest section, conclusions), each stage shown to Martin.

**Revisit if** the edge-well definition removes enough wells to weaken a result; or a result on the 43 wells reverses the model order.

### D-393 — Paper M's fitted model is named the balance-level model; the main forest is ten wells, NW11 included

*2026-12-29*

1. **The name.** Paper M and PaperM_JoH call the fitted model the **balance-level model** throughout. The other stays the **fixed-floor model**. One sentence says that the project's other documents call the first the fitted-floor model. Martin, 21:07: "Keep fitted-floor model"; reversed 22:00: "I think you're right. We do have to go through and change [it] for balance level model throughout." 2. **The main forest is ten wells:** NW10, NW11, CEH2, CEH13, CEH14, CEH20, CEH30, CEH32, CEH33, CEH34 (`config.WELLSET_MAIN_FOREST_10`). Martin on NW11: "it's still within the main forest. I don't agree with it being left out." The coastal forest is NW9, CEH16, CEH17, CEH19, CEH31. WMC3, felled in December 2017, is reported by name. 3. **The forest section** says why the fixed floor does no worse there, as one of the findings. Martin: "Part of this is about why the fixed floor model works better underneath the forest. It's one of the findings." 4. **The fixed floor stays at 3.7 m**, for dune and forest alike (D-007). Martin: "let's leave the fixed floor at 3.7 meters." 5. **Out of the abstract "for now":** Pastas, Ranwell's readings, the neighbour's coefficients and the evaporation formulas. 6. **Order:** the forest step and the relabelled figures, a full run, then one redraft of the whole paper, read by Martin as a review page before any ODT changes; PaperM_JoH follows by `derive_doc`.

**Revisit if** Martin rejects the redraft's grouping or name on reading it.

### D-394 — The rain that drives every model is the warren's: Llanfaglan's months at Newborough's total, RAF Valley corrected elsewhere

*2026-12-30*

1. **Throughout the corpus.** Martin, 2026-12-30 09:31: "I think we need to use the clan, faglan rainfall throughout the corpus, but we do need to sort of reference how well it fits to the RAF Valley rainfall record ... I think the only way forward then is to correct the RAF record based on the clan faglan data." ("clan faglan" is dictation for Llanfaglan.) 2. **The timing** is Llanfaglan's (MIDAS 11423, about 6 km from the middle of the warren): its 411 whole months, July 1991 to December 2025. A month it does not hold is RAF Valley's. 3. **The total** is Newborough Forest's gauge (MIDAS 11446, on the warren), 1.161 times Valley's over 1961-76 (95% 1.12 to 1.20). Martin, 09:36: "So yes, let's use the Newborough scaling." Its years from 1977 are left out, after Martin's concern (09:34) that it was miscounting: it reads 5 to 16% lower against all six neighbours that can be compared. 4. **One multiplier per gauge**, not one a month or a season: in years left out of the fit it does as well. 5. **Evapotranspiration stays RAF Valley's** (Martin, 09:03), and so does the annual rainfall trend, which describes Valley.

**Revisit if** Llanfaglan's 2026 data are released (each July on CEDA) and alter 2026's months materially, or a gauge is set up on the warren.

### D-395 — The coastal fit's climate term is a rain memory that fades, half-life 8 months

*2026-12-30*

The water-balance anomaly with a memory whose half is gone in 8 months replaces the cumulative water balance, whose memory never fades, in every published fit of Script 25 and in Script 26d's step tests, which take their climate term from it. Martin, 2026-12-30 10:33, on a card asking "Change how the coastal trend allows for the weather?": "Yes, use a rain memory that fades".

**Revisit if** the rain record of D-394 is replaced, or a longer record prefers a memory whose range excludes 8 months.

### D-396 — Paper M fixes its floor at 3.0 m, just below the deepest level read; every other document keeps 3.7 m

*2026-12-30*

3.0 m below ground at every well, dune and forest alike, in Paper M and PaperM_JoH. Martin, 2026-12-30 17:46: "why have we set the fixed floor so deep? Surely we've just set it at such a depth now that it's bound to fail"; 17:53: "Let's use 3 meters instead of 3.7 meters."; 17:54: "We can easily defend this as it's the maximum depth of water movement".

**Revisit if** a reference well is read below 3.0 m, or Martin wants one depth throughout.

### D-397 — The corpus uses the fitted level; the report follows Paper M; the fixed floor appears only where it shows something the fitted level cannot

*2026-12-30*

Results come from the balance level fitted at each well. Martin, 2026-12-30 20:46: "In the rest of the corpus we will use the fitted level, unless it lets us map or uncover something"; 20:48: "Really the report should reflect paper M". Read as: the report takes Paper M's argument, its name "balance-level model" and its fixed floor of 3.0 m; paired projections and the case for 3.7 m go. The fixed floor stays for drainage under the main forest and for one-sentence checks on whether a result depends on the model.

**Revisit if** Martin reads the wording otherwise.

### D-398 — t_R is the symbol for the response time, and it is −1/ln(1 − β₃), not 1/β₃

*2026-12-31*

The response time, the months a departure from the balance level takes to fall to 1/e of its size, is written t_R (R a subscript) in every document, and is worked out exactly from the monthly model as −1/ln(1 − β₃). The report, the Methods Supplement and seven scripts used 1/β₃, its approximation for a small β₃. Martin, 2026-12-31 13:40 UTC: "go ahead with T-R on that basis and correct the 1/B3 epoch summations where necessary" (dictation, read as "approximations").

**Revisit if** the model's time step changes.

### D-399 — The half-life t½ is −ln(2)/ln(1 − β₃), not ln(2)/β₃

*2026-12-31*

T½ is worked out exactly from the monthly model, −ln(2)/ln(1 − β₃) = ln(2) × t_R. Martin, 2026-12-31 14:03 UTC: "Yes, apply the correction."

**Revisit if** the model's time step changes.

### D-400 — The balance-level model is renamed the fitted-level model

*2026-12-31*

"fitted-level model" and "the fitted level" in every paper, the report, the Supplement, the charts and the text the scripts write. Each paper says once that inflow equals outflow at that level, and calls a simulated water table the "modelled level", never the fitted level.

**Revisit if** Martin, or a reviewer, reads "fitted level" as a simulated water level.

---

398 decisions. Generated by `tools/build_public_decisions.py`.
