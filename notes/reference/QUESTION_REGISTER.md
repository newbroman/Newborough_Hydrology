# NRG question register

Draft 2026-12-02, pre-filled in a claude.ai chat from the public repository at
commit `fab1406` (`DECISIONS_PUBLIC.md` to D-355, the Paper C and Paper 2
mirrors) and from Martin's chat of the same day. Placed the same day by an NRG
working session (chat 'Supervisor setup'), which checked every number against
the committed outputs at `fab1406` and corrected three entries; what was checked,
and against which file, is in the last section. The register and its rules are
D-356; the clearfell decision in SQ-04 is D-357 (both Martin, 2026-12-02).

The id prefix `SQ-` is kept (Martin, 2026-12-02). It does not clash: the only
other question ids in the repository are Q1–Q4 inside Script 44.

## Rules

- **Budget:** the first test plus two follow-ups per question, unless Martin
  sets another figure in the entry.
- **Stopping rule:** written before the first test. It says what result ends
  the idea.
- **When the budget is spent:** the question is written up as it stands. It
  reopens only on its "Reopen only if" line: new data or a documented site
  event, not a new method on the same record.
- **Statuses:** `proposed` (no test run) · `open` (within budget) ·
  `finding` (reported with limits) · `suggestive` · `not resolved` ·
  `not supported` · `waiting on a person` (referred, see SUPERVISOR.md §9).
- **Who edits:** the supervisor drafts changes; an NRG working session commits
  them on Martin's yes.

## Entry template

    ### SQ-nn — (the question, in plain words)
    Status:
    Asked by / date:
    Stopping rule:
    Budget (spent / allowed):
    What the record shows:
    Limits:
    Decisions:
    Reopen only if:
    Next action / owner:
    Referred to a person: (who, what was taken to them, date, outcome)

---

## Entries

### SQ-01 — What held the near-shore water table up in 2005–08?
Status: **not resolved**. Closed to further tests on this record.
Asked by / date: Martin; tested from October 2026.
Stopping rule: none was set for the question as a whole. Individual tests had
rules fixed before their runs.
Budget: at least 7 logged tests / 3: over budget; stopping rule recorded retrospectively.
Budget (spent / allowed): exhausted. Tests logged in D-231 (second store),
D-232 (step and surface flow), D-234 (rain-event length), D-235 (1998
fellings), D-273 (evaporation estimates), D-277 (dry-year hysteresis), and
Paper C §4.4–4.5 (storms and waves, sea level, clay, ridge, local shoreline).
What the record shows: an excess of about 0.41 m at the shoreline, fading
0.17 m per km inland. It follows distance from the shore and not each well's
drainage rate (β₃ adds nothing: p = 0.94). It drained at about the same time
everywhere (median half-way date 2010.0). The 1998 fellings fit in place but
fail on timing.
Limits: few wells within 300 m of the shore; the excess is measured against
models fitted on 2018–26; distance is to mean high water, not necessarily the
hydraulic boundary.
Decisions: D-232, D-235, D-353 ("leave both readings of the boundary open").
Two readings remain: a shore that built and then retreated, or a near-shore
response to wet years. Distance and local shore behaviour are confounded.
Reopen only if: SQ-06 or SQ-07 is approved and run; a well is installed on
the frontage; a dated site event in 2005–09 is documented.
Next action / owner: none. Written up in Paper C as open.

### SQ-02 — How much of the 2009–10 fall was each well draining a wet period?
Status: **not resolved** (the share has no fixed value on this record).
Stopping rule: none set.
Budget (spent / allowed): not counted; treat as exhausted.
What the record shows: the models reproduce 77% of the summer-minimum fall
and 6% of the spring fall when compared on the all-wet summers, and the share
changes again with other windows (Paper C Table 2). In every comparison the
order in which wells fell follows their drainage rates.
Limits: the answer depends on the years compared and on the measure.
Decisions: D-353; D-347 (2005–09 reported as the high stand that ended in the
2009 drop).
Reopen only if: a longer pre-2006 level record appears.
Next action / owner: none. Paper C states the range and that the record does
not fix it.

### SQ-03 — Has the coast drawn the water table down since 2011?
Status: **not resolved**.
Stopping rule: none set before testing.
Budget: not counted / 3.
What the record shows: on the January 2010 window the coastal fit has a reach
of 483 m (95% CI 423–543 m) and a rate at 150 m of −16.1 mm/yr (CI −22.9 to
−9.3), against 902 m and −26.4 mm/yr on the whole record. After 2011 the
gradient rests on wells near the April 2015 scrapes and disappears without
them. CEH22 and CEH21 fall steadily against inland wells, but both lie within
200 m of a scrape.
Limits: not separable from the scrapes.
Decisions: D-344 (its question: without the ten wells within 200 m of the
scrapes the after-2011 fit is −4.0 ± 4.8 mm/yr at 150 m), D-353, D-354.
Reopen only if: a near-shore well more than 200 m from any scrape, or several
more years of record at the existing ones.
Next action / owner: none. Reported with that caveat, never as an ongoing
coastal rate on its own.

### SQ-04 — Did the December 2017 clearfell change the water table?
Status: **suggestive**, to be reported as an **inconclusive trial**
(Martin, 2026-12-02; D-357).
Stopping rule: agreed 2026-12-02: no further tests on the present record.
Budget (spent / allowed): exhausted.
What the record shows: against the Forest control the step is 0.108 m with the
drift left free. That is p = 0.003 with ordinary errors but p = 0.10 with
autocorrelation-robust errors (95% CI −0.021 to +0.237 m), which is how Paper 2
reports it. With no drift term the step is 0.016 m; on the 2010 coastal fit the
coastal covariate removes no drift, so it gives the same 0.016 m (D-354). The
range across drift models is therefore 0.016–0.108 m. (D-349 B3's drift-fixed
anchor of 0.077 m no longer exists: D-354 put both tiers beyond the coastal
reach, so the fixed-at-1 sensitivity has no meaning for Forest–Impact.) The
data show a differential trend before the felling (Impact − Forest
−13.3 mm/yr, p = 0.006, autocorrelation-robust). D-141 reads the step as a
front-loaded recovery that is not sustained.
Paper 2 (before this edit) also led with a winter (Oct–Mar) step of +0.128 m, p ≈ 0.05; Jun–Sep −0.001 m. Tests
of this question so far: annual step under several drift models, winter, summer, winter-minus-summer, summer minima
at five tiers, four further methods: more than a dozen against a budget of 3.
Limits (design constraints, to be stated as such in Paper 2):
- the April 2015 scrapes came less than three years earlier, so there is no
  clean baseline;
- about 4.2 ha was felled, inside a much larger plantation;
- one block, no replication; WMC3 is the only Impact well with a full record
  (FE2 is inside the footprint but enters only the backward extension), and
  four wells sit near its edge;
- the block straddles the boundary between the two forest clusters;
- the coastal controls (CEH17, CEH19) stepped in the 2009–10 fall (D-236).
Decisions: D-357 (Martin, 2026-12-02), in this wording:
1. Paper 2 reports the clearfell as an inconclusive trial, the step as a range
   depending on the drift model, with no headline or abstract sentence
   presenting an effect as established; scenario tools carry the same caveat.
2. Paper 2 gains a section, "What a designed trial would need": baseline,
   scale, controls beyond the coastal reach and the scrapes, replication, one
   change at a time, after-care fixed in advance, analysis fixed in advance,
   duration. Baseline length and block size are left for Martin to quantify.
Reopen only if: a larger felling with a clear baseline and unaffected
controls; or several more years of record make the step stable across drift
models.
Next action / owner: an NRG working session edits Paper 2 under D-357 (task
T-232), holding `doc:Paper2`.

### SQ-05 — Did the April 2015 scraping raise the water table at CEH36?
Status: finding for the mean level (0.12–0.16 m, raw and synthetic, after the 2012 step); suggestive for the
summer minimum (0.14 m, two summers before the scrape, p = 0.03; full baseline 0.195 m).
Stopping rule: none set.
Budget: not counted.
What the record shows: started after the mid-2012 step that CEH36 shares with
its control CEH4, the benefit is 0.12 m on the raw comparison (0.13 m on the
full baseline) and 0.16 m by synthetic control (0.14 m). On the summer minimum
it is 0.14 m against the full baseline's 0.195 m (Paper C §5.5); the 0.14 m
rests on two summers before the scrape (2013–14; p = 0.03).
Limits: one treated well and one control; CEH4's own limitations as a control,
including coastal erosion.
Decisions: Paper 2 (Hollingham 2026b); D-200 (no off-site drawdown resolved at
WMC3).
Reopen only if: a second control is identified, or the benefit is seen to
decay.
Next action / owner: none.

### SQ-06 — Do the 1989–96 CCW wells near the shore sit above what the 2010-fitted models predict?
Status: **proposed**. Not approved, not run.
Why it is here: it is the one test on existing data that could separate the
two readings in SQ-01. If the models under-predict near the shore in 1989–96
as well, the high stand was the normal state and something changed around
2009. If they do not, 2005–08 was a one-off.
Stopping rule (draft, for Martin to fix before any run): if fewer than about
five CCW wells with a confirmed modern match lie within the coastal reach, do
not run it. If run, a near-shore offset smaller than the hindcast's own error
at inland wells ends the idea.
Budget (spent / allowed): 0 / 3.
Known so far: Script 53 tested 1989–96 residual slopes against distance to the
forest edge (not supported). No test of the 1989–96 level offset against
distance from the shore was found in the public log; D-344 mentions the fall's
"part in the 1989–96 hindcast offset". Whether enough CCW wells lie near the
shore has NOT been checked.
Next action / owner: Martin decides whether to brief the feasibility count.

### SQ-07 — Could the measured shoreline change physically produce the excess?
Status: **proposed**. Not approved, not run.
Why it is here: Paper C §5.2 names "a model that carries the shoreline
position as a boundary condition" as one of two things that would decide
SQ-01.
Stopping rule (draft): one transect model, parameters taken from the existing
fits and not tuned to the excess. If a boundary change of the measured size
cannot give roughly 0.4 m at the shore with near-simultaneous drainage, the
boundary reading is dropped. If it can, the result is "physically possible",
which does not make it the cause.
Budget (spent / allowed): 0 / 3.
Next action / owner: Martin decides. This is a modelling job of some size and
its result should be checked by a hydrogeologist before it is relied on
(SUPERVISOR.md §9).

### SQ-08 — Is the paper's estimator (least squares on the monthly changes) biased in β₃ and the response time, and is Pastas?
Status: **open** (registered 2026-12-28, before the first run).
Asked by / date: Gemini's review of PaperM_JoH v1_13 (M1), 2026-12-28; Martin's coordinator card Q7, 2026-12-28:
"Add it and build the synthetic test".
Stopping rule: one synthetic test, Script 48c (changelog 2026-12-28a), with every setting and the verdict rule in
`config.ESTSYN_*`, fixed before the first run. Series generated by the fitted-floor model from known coefficients
spanning the network's β₃ (10th to 90th percentile), on the real RAF Valley forcing, with AR(1) model error and
dipwell reading noise, at 24 monthly changes to the full record; fitted by least squares on the changes and by
Pastas (levels + AR(1)). An estimator is biased at a length where its median recovered/true ratio departs from 1 by
more than 0.10. The share of the observed Pastas offset (Script 48b) reproduced at the comparison window is read
against 0.5 / 0.2. Whatever it shows is reported in Paper M §3.3 as fields.
Budget (spent / allowed): 1 / 1. No follow-up without Martin.
What the record shows: see `outputs/48c_estimator_synthetic/48c_report_numbers.csv` (estsyn_*).
Limits: complete synthetic records (no gaps, no dry months); one AR(1) error structure at the network's medians;
it measures the estimators on the fitted-floor model, not which model the dunes follow.
Decisions: the D-number of the 2026-12-28 review round.
Reopen only if: a referee asks for another error structure or estimator.
Next action / owner: done by the run; Martin reads Paper M §3.3.

### SQ-09 — Under forest, does the canopy act as a store, or do the trees draw on the water table, in a way the model leaves out, and does either bias β₃ or the floor?
Status: **proposed**. Not approved, not run. A Paper 1 question.
Asked by / date: Martin, NRG coordinator chat, 2026-12-28: "But are we missing something underneath the forest? Is
there a case that in the forest the canopy is acting as another store, which is interfering with the B3 coefficients,
and it's something that we've not modelled?"; then "As for the forest question, we need to point it out in paper M.
And yes, it becomes a question really for paper 1."
The question in full: under forest, does the canopy act as a store (interception filling in a storm and emptying
between storms, not the fixed fraction of rainfall that β₁ carries), or do the trees draw on the water table (a sink
that grows in dry spells), in a way the one-store model leaves out, and does either bias β₃ or the floor?
Why it is here: in the 1989–96 hindcast (Script 39 1.32.1, `outputs/39_ccw_hindcast/`, run from 1930) the
fitted-floor model is too high at all 4 forest-history wells (NW13, NW11, WMC3, NW9), by 0.35 to 0.52 m
(`ccw_1930_foresthist_bias_m_{min,max}_B`), and both fixed floors come nearer the readings at all 4
(`ccw_1930_foresthist_n_both_fixed_closer`). Both fixed floors run lower than the fitted floor at every well, so this
says where the water stood, not that the fixed floor has skill. Paper 1 already says β₁ beneath the forest carries
the canopy's interception; Paper M §2.2 says a constant share is absorbed into β₁ and only a varying share reaches β₂.
Known so far (39_10, form by form; not quoted in any paper): the fitted-floor β₃ at the 4 forest-history wells
(0.089 to 0.135) lies inside the open-ground range (0.079 to 0.219, 5 wells). Under the fixed floor at 3.7 m, NW11
(0.076) and NW9 (0.051) lie inside the open-ground range (0.048 to 0.071) and WMC3 (0.039) lies below it. So nothing
yet shows β₃ biased under trees.
Limits: 3 of the 4 forest-history wells (NW11, NW13, WMC3) read within 0.1 m of the pipe base in 1989–96
(`ccw_foresthist_n_dry_margin`), WMC3 for most of the period (40 of its 67 readings, and 15 dry months), so the true
level there was lower than recorded. WMC3's coefficients come from its record after the December 2017 felling; NW9
was open in 1989; so only NW11 (under forest) and NW13 (beside it) had the same cover in both periods, and even there
the canopy has grown and been thinned since 1989–96. Appendix E of Paper M: canopy grown over ground open then would put the hindcast too
low, so neither mechanism explains NW9.
Stopping rule (draft, for Martin to fix before any run): one test within Paper 1, on the modern record, where the
canopy is known: add a canopy store (or a level-dependent root sink) to the one-store model at the forest wells and
compare split-sample skill and β₃ with and without it. If neither improves the forest wells' split-sample NSE by more
than the open-ground wells' own spread, or moves β₃ outside its present confidence interval, the idea ends.
Budget (spent / allowed): 0 / 3.
Decisions: none yet. Paper M points the question out without testing it (draft in
`working/updates/drafts/rv14/fig9_dots_draft.md`, second round, 2026-12-28); D-384 bars Paper M from citing Paper 1.
Reopen only if: a measured interception or sap-flow series at the forest wells becomes available.
Next action / owner: Martin fixes the stopping rule when Paper 1 is next opened.

### SQ-10 — Does the fitted-floor model, on the coefficients it is given for 2010–26, reproduce 2005–09 at the wells read then?
Status: **open** (registered 2026-12-28, before the first run; the rule below was written into `config.HC0509_*`
before any 2005–09 score was computed).
Asked by / date: Martin, NRG coordinator chat, 2026-12-28, on the held Paper M §2 sentence about the 2005–09 levels:
"register the 2005–09 hindcast and build it. hold the sentence until the results are in, but we have looked at this
unusually wet period from 2006-5 and tried to find the cause previously, and we've done quite a few tests on it, and
we know what it's not. That fall is actually going to be part of paper 1."
The question in full: Paper M fits every model on January 2010 – February 2026 (D-347) and tests it on years it was
not fitted on. The network was read from 2005. Run from 1930 at equilibrium on the coefficients Script 39 uses for
1989–96, does the fitted-floor model reproduce 2005-01..2009-12 at the wells read then, and how does its error there
compare with the modern 84-month spans and with 1989–96?
Scope: a test of the MODEL over 2005–09, out of sample (every coefficient is fitted on the comparison window, the last
98 months to February 2026, inside 2010–26). It does NOT look for the cause of the high stand or of the 2009 fall;
that is Paper 1's (Script 55 Stage L, Script 25's fall decomposition 25_23..26 and source fit, Script 26d; SQ-01,
SQ-02), and this step neither repeats nor extends it. Its result says how far the model falls short in those years,
not why.
Stopping rule (decision rule, fixed before the first run): Script 39b (changelog 2026-12-28l).
- Wells: those with at least `HC0509_MIN_MONTHS` (24) read months in 2005-01..2009-12 (a month Script 01 filled is
  not counted, D-387; a dry month is not a read month) and a defined fitted-floor model (03_16, implied floor below
  ground). 24 is `RECLEN_MIN_FIT_MONTHS`, the shortest record any fit in the pipeline accepts, two full seasonal
  cycles; and it falls in a gap in the counts (the reference wells read then have 28 or more months, or 21 or fewer),
  so the set does not hinge on a month or two. That gives 16 open-ground wells and 7 under forest.
- Headline: open ground (`in_forest` False, not in `FOREST_EDGE_OPEN_WELLS`), as Script 39's; the forest wells are
  reported separately and never pooled with it.
- Scores, as Script 39 scores 1989–96: per well, NSE and bias (predicted less observed) over the read months, the run
  from 1930 at equilibrium; dry months scored only for the part of the run above the dry bound, never in NSE or bias.
  Reported beside it, not deciding: the run from each well's first reading in the window, the two fixed floors
  (3.7 m and mean high water), the forest wells, 1989–96's open-ground medians, and the spans that do not overlap
  2005–09.
- Verdict, on the open-ground median bias B and median NSE of the fitted floor run from 1930, against the 14 modern
  84-month spans' bias range [`ccw_modern_window_bias_min_m`, `ccw_modern_window_bias_max_m`] (Script 39):
  - B inside the range and NSE > `HC0509_NSE_MIN` (0): **"reproduces 2005–09"**;
  - B inside the range and NSE <= 0: **"reproduces the level, not the swings"**;
  - B outside the range: **"does not reproduce 2005–09"**, with the side (below the range: the model runs too low);
  - fewer than `HC0509_MIN_OPEN_WELLS` (4) open-ground wells: **"not decided"**.
  The five spans starting 2005–09 contain some of these months, which widens the range toward 2005–09's error; that
  leans the test toward "reproduces", and is said here before the run. NSE > 0 asks only that the run beat each well's
  own 2005–09 mean; 1989–96's open-ground median cleared it.
Budget (spent / allowed): 1 / 1. No follow-up without Martin; any follow-up on the cause belongs to Paper 1.
What the record shows: see `outputs/39b_hindcast_2005_09/39b_report_numbers.csv` (`hc0509_*`).
Described further, 2026-12-30 (Martin: "treat it the same as the 89 to 96 dry spell"; "Are you sure it's not down to 1 or 2
wells having unusual readings?"; Script 39b 1.3.0, no new test and no verdict changed): too low at all 16 open-ground and all
7 forest wells; the median without the two worst wells, the error by year, the levels against each well's own calendar-month
means since 2010 and the rainfall less PET of the three years to each December are `hc0509_*` keys.
Limits: 2005–09 is 58 months of record (the network was first read in March 2005), shorter than the 84-month spans;
the comparison window's coefficients are applied unchanged; the forest wells' cover changed in places.
Decisions: none yet; the held Paper M §2 sentence waits on this result (Martin, 2026-12-28).
Reopen only if: Martin asks.
Next action / owner: done by the run; Martin reads the results note and decides on the §2 sentence and §4.7.

### SQ-11 — Do the January 2018 split medians hold at the wells read from January 2010, without the later-starting wells?
Status: **open** (registered 2026-12-28, before the first run; the rule below was written here, and into
`config.SPLITEARLY_*`, before any median over the subset was computed).
Asked by / date: Martin, NRG coordinator chat, 2026-12-28: "Do you think a reviewer is going to ask why we just didn't
simply start the monitoring period or the record from the start of when we had all the wells? Was that somewhere
around 2013? Or why we don't omit the later starting wells for the analysis?"; then "Build the register and check the
January 2018 split medians at the 30 wells with records from January 2010 against all 66."
The question in full: Paper M uses 66 reference wells, which entered the record between March 2005 and July 2014, so
before the January 2018 split their records are of uneven length (a median of 91.5 of 96 months, as few as 42). Are
the split-sample medians the paper quotes a property of the method, or of the mix of record lengths? Computed only at
the wells first read on or before January 2010, which have the whole 96 months before the split to fit or score on,
do the medians and the ordering of the models stay as they are at all 66?
Scope: the split test's existing per-well results (Script 48, `48_04_model_a_b_diagnostics.csv`, `nse_fwd_*`,
`nse_rev_*`), subset and summarised. Nothing is refitted: each well's fit and score are the same in both sets, so the
test isolates which wells are counted. Starting every record in July 2014 is a different design (every well fitted on
42 months before the split); it is not run here, and the record-length test (Script 50a) already speaks to fitting on
a short record.
Stopping rule (decision rule, fixed before the first run): Script 48d (changelog 2026-12-28m).
- Subset: the reference wells whose first reading in the whole record (Script 48's `48_11_well_records.csv`
  `first_month_read`, the rule behind `refnet_n_wells_first_by_fit_start`) is on or before `config.RECORD_FIT_START`
  (January 2010). The count is computed, not assumed, and must equal Script 48's `refnet_n_wells_first_by_fit_start`
  (the paper's 30); the step stops if it does not. No reference well was first read in January 2010 itself, so "by"
  inclusive and exclusive give the same set.
- Quantities: the median split NSE, forward (fitted before January 2018, run after) and reverse, for the TLM, the fixed
  floor at 3.7 m, the fixed floor at mean high water and the fitted floor, over the subset and over all 66 (the
  published medians), with the wells scored in each.
- Materiality (`config.SPLITEARLY_TOL` = 0.02, as `PASTAS_ROBUST_TOL`: one digit beyond the 0.01 rounding rule of
  2026-09-02, at the two decimals these medians are quoted to): a drainage model's subset median (the two fixed floors
  and the fitted floor) that differs from its all-66 median by more than 0.02, in either direction, is MATERIAL.
- Ordering: the order of the four models' medians in each direction must be the same in the subset as at all 66.
- The TLM: the paper's claim is that it fails out of sample, so its subset median must be negative in both
  directions. Its difference from −0.66 / −0.17 is reported but not held to the tolerance (its per-well NSE is
  heavy-tailed, so a median over 30 wells moves with a few wells; the paper does not rest a comparison on its size).
- Outcome: all of the above hold → **"the split result does not depend on the later wells"**; otherwise **"the split
  result depends on the later wells"**, naming each median, ordering or sign that failed.
- Reported beside it, not deciding: the subset's medians under the fitted floor's other start (from 1930,
  `nse1930_*`), the share of wells at which the fitted floor beats the fixed floor at 3.7 m, the 36 later wells' own
  medians, and the subset's months read before the split.
Budget (spent / allowed): 1 / 1. No follow-up without Martin.
What the record shows: see `outputs/48d_split_early_wells/48d_report_numbers.csv` (`splitearly_*`).
Limits: the subset is smaller (30 against 66) and is not a random draw: the early wells are the 2005–09 transects and
the earliest modern installations, so its mix of well groups may differ from the 66; a difference could reflect that
mix as well as record length, and the per-group counts are reported for that reason.
Decisions: none yet; a Paper M §2 sentence waits on this result (Martin, 2026-12-28).
Reopen only if: Martin asks.
Next action / owner: done by the run; Martin reads `working/updates/drafts/rv14/split30_results.md` and decides on the
§2 sentence.

**Addition, 2026-12-29: the same comparison at open ground only (Script 48d 1.1.0, changelog 2026-12-28m).** Recorded
here before any open-ground subset median was computed; nothing above is edited.
- Asked by: Martin, NRG coordinator chat, 2026-12-29: "Well, to make the comparison proper, you would only use the Open
  Gene wells and the 30 wells if we were trying to be thorough." ("Open Gene" is dictation for "open-ground".) The
  reason: land cover confounds the subset. The 30 early wells are 19 open dune and 11 forest (5 main, 4 coastal, 2
  other); the 66 are 50 open dune and 16 forest.
- **This comparison was added AFTER the first result was known** (the all-cover verdict above, "the split result
  depends on the later wells", failing on the fixed floor at mean high water reverse and the TLM reverse sign). It is
  therefore a follow-up chosen in the light of a result, and is to be read as such.
- Sets: the reference wells whose group in `48_11_well_records.csv` is `open_dune` (Script 48's own group label, the
  set `open_dune` of `utils/well_sets.py`, `Land_Cover == "open"`): the early subset is those first read on or before
  `config.RECORD_FIT_START` (19, by the counts above), against all of them (50). The step checks that its all-open
  medians equal Script 48's `wellset_nse_{fwd,rev}_{B,A,T}_open_dune` and stops if not. Script 39's open ground is
  narrower: it also leaves out the open well beside the forest edge (`config.FOREST_EDGE_OPEN_WELLS`, NW13). NW13 was
  first read in 2012, so it is not among the 19; it is among the 50. `open_dune` is used, as Script 48's group label
  gives it; the difference is one well in the reference set and none in the subset.
- **The rule is the one above, unchanged:** `config.SPLITEARLY_TOL` = 0.02 on each drainage model's median (the two
  fixed floors and the fitted floor), in either direction; the order of the four models' medians the same in each
  direction; the TLM's subset median negative in both directions. Outcome wording the same, with "at open ground"
  added. Its own verdict key: `splitearly_open_verdict`.
- Known before this addition, and reported beside the verdict, not changing the rule: Script 48 already gives the TLM's
  median forward split NSE over all 50 open-dune wells as positive (`wellset_nse_fwd_T_open_dune`, about +0.01). A
  failure of the TLM sign forward among the 19 would then hold at all 50 as well, and would not be a property of the
  later wells; the step reports the all-50 TLM sign beside the verdict for that reason.
- **Both verdicts are reported.** The all-cover verdict above stands as it is and is not replaced by this one.
- Budget: this addition is the follow-up Martin asked for (1 of 1 used above; this one is his, by his words). No further
  follow-up without Martin.

### SQ-12 — Is there something in the climate record, which the fitted-floor model does not carry, behind its errors in both extremes: too high over the dry 1989–96 and too low over the wet 2005–09?
Status: **open** (registered 2026-12-29, before the first run; the rule below was written here, and into
`config.EXTREMES_*`, before any number of the step was computed).
Asked by / date: Martin, NRG coordinator chat, 2026-12-29: "I guess it also begs the question, is there something in
the climate record that would point to a larger swing which may affect the extremely wet and extremely dry periods
that we're not picking up? Is there something that's correlated to them?" … "We have already done this work, looking
at the tidal surges, and also it's not concentrated at the lake, it's concentrated just on beyond the forest, somewhere
near about CH1, from my recollection." … "But what we haven't done is look at the 1989 to 96 dry spell along with the
2005 to 2009 wet spell to see what there might be".
The question in full: run freely from 1930 on its comparison-window coefficients, the fitted-floor model puts the
open-ground water table too high over 1989–96 (median bias `ccw_1930_open_bias_m_median_B`, Script 39) and too low
over 2005–09 (`hc0509_1930_open_bias_m_median_B`, Script 39b, SQ-10); both lie outside the 14 modern spans' range
(`ccw_modern_window_bias_min_m`..`_max_m`). The model swings less than the water table did. Taking the two periods
TOGETHER: (A) does a slower store narrow both errors, and (B) does anything in the climate record move with the
error from year to year in both periods?
Scope: a question for **Paper 1**. Paper M may at most say that the extremes were checked. It does not look for the
cause of the 2005–09 high stand or of the 2009–10 fall as such.
Already done, and NOT repeated here:
- evaporation: D-273 (E13; Hargreaves, Priestley–Taylor, Makkink, Penman–Monteith in place of Thornthwaite; not
  supported; the weather of 2006–08 was ordinary on every measure the Valley record holds);
- storms, surges and sea level: Script 40 1.13.0, phase 10 (`40_12` Holyhead annual mean level and surge residual;
  `40_13` the winter-by-winter change in the near-shore excess against gale days, the largest Holyhead surge and ERA5
  wave height; keys `sealevel_*`, `stormexcess_*`; no relation, all p > 0.3), from
  `working/updates/analysis_2026-11-30/FINDINGS.md` row (c), reported in Paper C (D-353). Sea level and surges are left
  out of B for that reason;
- the 2009–10 fall decomposition: Script 25, `25_23`–`25_26` (D-353);
- a second, slower store at the cluster centroids over the modern record: D-231 (E8, Script 50d; "not resolved", the
  slow share went to zero). Part A differs from E8 in three ways: it is per well, it is fitted on the comparison window
  only (as the fitted floor is), and it is scored out of sample on both extremes at once.
Method (Script 39c, `src/39c_hindcast_extremes.py`; Script 39's, 39b's and 50d's machinery imported, never copied):
- Wells: the open-ground wells scored in either period, each scored in the period(s) it was scored in: Script 39's
  five for 1989–96 (`39_10`, `_open`), Script 39b's sixteen for 2005–09 (`39b_01`, group "open ground"). The fitted
  floor's medians over these wells must equal Script 39's and 39b's keys; the step stops if they do not.
- **A.** At each well, Pastas with Script 50d's two-store form (`_ts_model`: `DoubleExponential`, linear recharge,
  `TWO_STORE_*` bounds and starts, no noise model) and, beside it, its single-store form (`Exponential`), fitted on the
  well's comparison window (03_16 `fit_start`..`fit_end`, the window the fitted floor is fitted on), warmed up over the
  climate record from its last gap (1941-07, as E8), and run freely over both periods. Scored as Script 39 scores the
  fitted floor (`three_form_scores`: the read months; a dry month never enters the bias).
- **B.** Calendar years, because both windows are defined in calendar months (1989-05..1996-04 and 2005-01..2009-12)
  and a hydrological year (October–September) would leave a part-year at each end of both. A well-year counts with at
  least `EXTREMES_MIN_MONTHS_PER_YEAR` (6) read months; a year is scored when at least `EXTREMES_MIN_WELLS` (4)
  open-ground wells count in it. The annual error is the median, over those wells, of each well's mean error (fitted
  floor, run from 1930, predicted less observed) over its read months in the year. Candidates, five, fixed now:
  (i) the cumulative departure of Valley rainfall (`01_climate.csv` `P_m`) from the climate record's mean over the
  12, 24 and 36 months ending in December of the year (three candidates; the baseline does not change r);
  (ii) the number of months in the year whose rainfall is at or above the `EXTREMES_HEAVY_MONTH_QUANTILE` (0.90)
  quantile of every month in the climate record;
  (iii) the winter NAO: Hurrell's station-based DJF index (December of the year before to February), new external data,
  held in the private repository with its provenance (`data/NAO_PROVENANCE.md`).
Stopping rule (decision rule, fixed before the first run):
- **A.** A period's error is narrowed when the two-store model's open-ground median bias is smaller in size than the
  fitted floor's, over the same wells, by at least `EXTREMES_NARROW_M` (0.05 m): |B₂| ≤ |B_fitted floor| − 0.05.
  0.05 m is the pipeline's existing tolerance below which two biases are read as the same (`BASIS_TOL_BIAS_M`,
  `TRANSFER_BIAS_TOL_M`). An overshoot to the other side counts only by its size.
  - both periods narrowed: **"a slower store narrows both errors"**;
  - one period: **"a slower store narrows the 1989–96 error only"** / **"… the 2005–09 error only"**;
  - neither: **"a slower store does not narrow the errors"**;
  - fewer than `EXTREMES_MIN_WELLS` (4) wells with a two-store fit in either period: **"not decided"**.
  Reported beside, not deciding: the single-store Pastas medians (if the single store narrows as much, the change
  comes from the model class, not from the slower store; `extremes_a_slow_store_attributable` asks whether the two-store
  model also beats the single store by 0.05 m in both periods), the NSE medians, and the slow store's share and
  e-folding time at each well, with the wells where it is not identified (share below `TWO_STORE_SHARE_MIN`).
- **B.** A candidate is supported when the Pearson r between it and the annual error over all scored years of both
  periods is at least `EXTREMES_R_MIN` (0.7) in size AND the r within each period, computed separately, has the same
  sign as the pooled r. The within-period sign needs at least `EXTREMES_MIN_YEARS_PER_PERIOD` (4) scored years in that
  period; a period with fewer means the candidate cannot be supported.
  - at least one candidate supported: **"a common driver is suggested: <candidates> (a weak test)"**;
  - none: **"no common driver found among the candidates (a weak test)"**;
  - fewer than `EXTREMES_MIN_YEARS_PER_PERIOD` scored years in either period: **"not decided"**.
  **This is a weak test, said here before the run.** About twelve years; five candidates, three of them overlapping
  rainfall windows that are not independent; and the pooled r carries the contrast between a dry period and a wet one,
  so any quantity that differs between the two periods correlates with an error that changes sign between them. The
  within-period sign is the guard against that, on five and about seven years. No p-value decides. The candidate with
  the largest pooled |r| is drawn in the figure, supported or not.
Budget (spent / allowed): 1 / 1. No follow-up without Martin.
What the record shows: see `outputs/39c_hindcast_extremes/39c_report_numbers.csv` (`extremes_*`).
Limits: five open-ground wells in 1989–96 against sixteen in 2005–09, so the two periods' medians rest on different
wells; Pastas is linear in the forcing and the fitted floor is not, so A compares a model class as well as a store;
the Pastas warm-up starts in 1941 and the fitted floor's run in 1930; the NAO and Valley rainfall are not independent
of each other.
Decisions: none.
Reopen only if: Martin asks.
Next action / owner: done by the run; Martin reads `working/updates/drafts/rv14/extremes_results.md`.

### SQ-13 — Did the wet run of 1998–2002, peaking in 2000, leave water in a slow store that held the open-ground water table up into 2005 and had drained by 2009?
Status: **not supported** (2026-12-29, Script 39d 1.0.0, `wet2000_verdict`: "not supported: a slow store set on
1989–96 does not narrow 2005–09"; results note `working/updates/drafts/rv14/sq13_results.md`). Registered 2026-12-29,
before the first run; the rule below was written here before any number of the step was computed, and went into
`config.WET2000_*` unchanged.
Asked by / date: Martin, NRG coordinator chat, 2026-12-29: "I believe there was exceptionally heavy rainfall in 2000."
then "yes, register the 2000 rainfall test and build it".
The question in full: run freely from 1930 on its comparison-window coefficients, the fitted-floor model is too low over
2005–09 at the median open-ground well (`hc0509_1930_open_bias_m_median_B`, Script 39b, SQ-10), and its annual error
shrinks every year from 2005 to 2009 (`extremes_b_error_m_2005`..`_2009`, Script 39c, SQ-12): an offset draining away,
not a climate-driven swing. Valley rainfall was high through 1998–2002 and exceptional in 2000 (by a coordinator's
quick look at the raw Valley file, not a pipeline number: the wettest full calendar year since 1931); there are no
dipwell readings 1997–2004. Does a slow store, its time scale FIXED IN ADVANCE and its gain set WITHOUT 2005–09,
recharged by those wet years and added to the fitted-floor run, reproduce the 2005 offset and its decay, without
spoiling 1989–96 and the modern record?
Scope: a question for **Paper 1**, beside SQ-12. Paper M may at most say it was checked. It tests one candidate
mechanism for the 2005–09 offset; it does not decompose the 2009–10 fall (Script 25) or locate the excess (Paper C).
Why SQ-12's two-store test did not answer it: SQ-12 A fitted Script 50d's slow store per well on the 2018–26
comparison window, which holds no year like 2000; its share went to about zero, and at all 6 wells where it was
identified its time scale sat on a `TWO_STORE_SLOW_BOUNDS_DAYS` bound (`extremes_a_n_slow_at_bound`). A window with no
exceptional year cannot identify a store recharged by one. Here the time scale is not fitted at all, and the gain is set
on the other extreme.
Already done, and NOT repeated here: evaporation (D-273, E13); storms, surges and sea level (Script 40 phase 10, Paper
C, D-353); the 2009–10 fall decomposition (Script 25, `25_23`–`25_26`, D-353); the centroid two-store test (D-231, E8,
fitted on the modern record, slow share to zero); the early excess as a transient with a non-climatic change term
(D-232, E8b: at C5 a relaxing drop from 2007-02, e-fold about 20 months); D-347 (every fit starts January 2010; 2005–09
reported as the high stand). SQ-13 differs from D-231 and SQ-12 A in that nothing is fitted on the modern record, and
from D-232 in that the input is the climate, not a dated step.
**Said before the run: this is a weak test.** There are no readings 1997–2004, so the store is never seen filling; the
whole record contains one exceptional year; and any offset that drained over 2005–09 (D-232's transient, Paper C's
near-shore excess) leaves the same 2005–09 signature. A pass shows the mechanism is CONSISTENT with the record, not that
it is the cause. The time-scale grid below was chosen knowing SQ-12's annual errors (−0.60 m in 2005 to −0.12 m in
2009, an e-folding of a few years) and D-232's 20 months, so the grid is not blind to the decay it is scored on; the
gain is.
Method (Script 39d, `src/39d_hindcast_wet2000.py` once registered in phase 2, drafted meanwhile in
`working/updates/drafts/rv14/sq13/`; Scripts 39, 39b and 39c imported, never copied):
- **Wells.** As SQ-12, unchanged: Script 39's five open-ground wells for 1989–96 (`39_10`, `_open`: `in_forest`
  False and not in `FOREST_EDGE_OPEN_WELLS`, datum offsets as Script 39) and Script 39b's sixteen for 2005–09
  (`39b_01`, group "open ground", at least `HC0509_MIN_MONTHS` read months). Relation to D-392's open set
  (`open43`, `utils/well_sets.open_set_wells()`): 2005–09 can only be scored at wells read then, so the set is
  39b's, not the 43; the step reports how many of the sixteen and of the five are in the 43, computed, not assumed.
  The modern-record guard is scored at the sixteen.
- **The store.** Per well, an exponential reservoir fed by the fitted floor's OWN forcing, F(t) = β₁P(t) − β₂PET(t)
  (the well's 03_16 coefficients, the months and lag `simulate_ssm` uses): S(t) = a·S(t−1) + (1 − a)·F(t),
  a = exp(−1/(12τ)), τ in years, started at the climate record's mean F (as the run starts at equilibrium). Added to the
  fitted-floor run from 1930 (`hindcast_well`, unchanged): h(t) = h_B(t) + (g/β₃)·(S(t) − mean S), where mean S is S's mean over
  the comparison window (`COMPARISON_WINDOW_START`..`REFERENCE_CUTOFF_DATE`, the window the fitted floor is fitted on),
  so the store adds nothing on average there and the level the floor was fitted to is kept. g is dimensionless: the
  store's long-run response to a sustained change in forcing as a multiple of the fitted floor's own (ΔF/β₃). One g for
  all wells; it is a network property, as the five 1989–96 wells cannot carry sixteen per-well values.
- **The time scale, fixed in advance:** τ ∈ {2, 3, 5, 8} years (`WET2000_TAU_YEARS`). Longer than the fitted floor's
  own response (months) and inside SQ-12's slow bounds (600–10,000 days, 1.6–27 years). Four values: a pass at any one
  is four chances, said here.
- **The gain, set on 1989–96 only:** for each τ, g is the value on the grid 0, 0.05, …, 2.0 (`WET2000_GAIN_STEP`,
  `WET2000_GAIN_MAX`) that brings the open-ground median 1989–96 bias (Script 39's scoring, `three_form_scores`) closest
  to zero; ties go to the smaller g. So one extreme predicts the other: the store has to make the dry 1989–96 lower and
  the wet 2005–09 higher with the same gain. g = 0 means 1989–96 does not call for the store (it would push 1989–96 the
  wrong way); g at 2.0 is reported as at the bound. 2018–26 is not used for g because it has no exceptional year (the
  reason SQ-12 A could not identify a slow store); 2005–09 is not used because it is the test. Why not a fixed g: there
  is no physical value to fix it at, and a grid of g would multiply the chances.
Scores (Script 39's `three_form_scores` and Script 39c's annual error, unchanged; predicted less observed):
- **The level score, 2005–09:** the open-ground median bias over the sixteen, store against fitted floor.
- **The decay score:** the annual error (SQ-12's definition: calendar years, a well-year with at least
  `EXTREMES_MIN_MONTHS_PER_YEAR` read months, a year with at least `EXTREMES_MIN_WELLS` wells, the median of each well's
  mean error), its least-squares slope over the scored years 2005–2009, times four: the change from 2005 to 2009 on
  the fitted line (m). At least four scored years, or the decay score is not decided.
- **Guard, 1989–96:** the median per-well RMSE over the read months at the five wells.
- **Guard, the modern record:** (i) Script 39's fourteen 84-month modern spans (`modern_window_bias`, its own wells
  and windows), the largest |span bias|; (ii) the median per-well RMSE at the sixteen over their read months
  `RECORD_FIT_START`..`REFERENCE_CUTOFF_DATE` (D-347's record; a month Script 01 filled is not scored, D-387).
Reproduction check: with g = 0 the step must reproduce, or stop: each well's fitted-floor bias in both periods and both
medians (Scripts 39 and 39b, as Script 39c checks them); the 2005–2009 annual errors (`extremes_b_error_m_<year>`,
Script 39c); and the modern spans' range (`ccw_modern_window_bias_min_m`, `_max_m`, Script 39).
Stopping rule (decision rule, fixed before the first run), with `WET2000_TOL_M` = `EXTREMES_NARROW_M` (0.05 m, the
pipeline's existing tolerance below which two biases are read as the same, `BASIS_TOL_BIAS_M`):
- For each τ, with its g: the level is narrowed when |level score, store| ≤ |level score, fitted floor| − 0.05;
  the decay is narrowed when |decay score, store| ≤ |decay score, fitted floor| − 0.05; spoiled when the 1989–96 RMSE, the largest |modern span bias| or the modern RMSE rises by
  more than 0.05 m over the fitted floor's; material when the store's own term, median over the sixteen wells' 2005–09
  read months, is at least 0.05 m in size.
- Verdict, in this order:
  - fewer than `EXTREMES_MIN_WELLS` (4) wells in either period, or fewer than four scored years in 2005–09:
    **"not decided"**;
  - some τ with g > 0, level and decay both narrowed, not spoiled: **"consistent with a slow store recharged by the wet years
    (τ = …): set on 1989–96, it narrows both the 2005 offset and its decay. A weak test: with no readings 1997–2004 it
    cannot be told apart from any other offset that drained over 2005–09"**;
  - else some τ with g > 0 that narrows the level or the decay, not spoiled: **"partly: a slow store set on 1989–96 narrows the
    2005–09 level only"** / **"… the decay only"** (naming τ);
  - else g = 0 at every τ: **"not supported: 1989–96 does not call for a slow store of this form"**;
  - else the store is not material at any τ with g > 0: **"cannot be told apart: a slow store set on 1989–96 moves
    2005–09 by less than 0.05 m"**;
  - else, a τ that narrows the level or the decay only by spoiling a guard: **"not supported: it narrows 2005–09 only by spoiling
    <1989–96 / the modern record>"**; otherwise **"not supported: a slow store set on 1989–96 does not narrow
    2005–09"**.
- Reported beside, not deciding: every τ's g, level and decay scores, guards and per-well biases; the g that 2005–09 ALONE would ask for
  on the same grid (if it agrees with 1989–96's g, that is the strongest the record can say; it is not a test, because
  it is fitted on the test); the store's term at the median well in each year 1997–2009, the years with no readings
  included, so the run through the gap can be seen; Valley calendar-year rainfall 1997–2004 from the pipeline's climate
  record against its mean; the counts in `open43`.
Budget (spent / allowed): 1 / 1. No follow-up without Martin.
What the record shows: (phase 2) `outputs/39d_hindcast_wet2000/39d_report_numbers.csv` (`wet2000_*`).
Limits: no readings 1997–2004 and one exceptional year (above); five open-ground wells set g and they are partly
different wells from the sixteen it is scored at (four in both, SQ-12); the 1989–96 bias also carries the CCW datum
offsets (Script 39, at most about 0.06 m at the admitted wells), which the gain absorbs; one g for every well; the
store is fed by the fitted floor's own forcing, so it inherits its PET and its β₁; a linear store added outside the
fitted floor's recurrence (as Pastas superposes its stores), not a refit.
Decisions: none.
Reopen only if: Martin asks; or a pre-2005 head record for the open ground is found (D-231's revisit list).
Next action / owner: phase 2 (config, registration, run); Martin reads the results note.
Approved: Martin, NRG coordinator chat, 2026-12-29: "yes, approve the rule as written" (the rule above, unchanged).

---

### SQ-14 — Where the water falls below the fitted floor, is the water the model puts back real, or evapotranspiration charged at full rate when the water table is deep?
Status: **not resolved** (registered 2026-12-29, before the first run).
Asked by / date: Martin, NRG coordinator thread, 2026-12-29: "we also need to do that test to see if it's
evapotranspiration as well."
Known before the run: 23 of the 43 open wells read below their fitted floor at least once since 2010; a one-way floor
(no drainage below it) scores 0.81 / 0.72 (forward / backward split medians) against 0.80 / 0.81 for the fitted floor
(exploratory). Script 15 already fits PET fading with depth, exp(-depth/L_E); its beta_3 is identified at only 22 of 66
wells, so evaporation fading and drainage are hard to tell apart in this record.
Test A (can it?): the 43 open wells, the January 2018 split and Script 50b's procedure. PET fading at the cluster's
L_E (Script 15, comparison window; D-280), against the fitted floor. It CAN explain the return if (i) months below the
floor in the comparison window at least halve, (ii) neither split median falls by more than 0.02, and (iii) with a
one-way floor added, neither split median is more than 0.02 below the fitted floor's. A pass is not proof, because the
two terms overlap.
Test B (does it?): at wells with below-floor months, the coefficients are fitted on the months starting ABOVE the
floor. In the months starting below it, the unexplained rise is regressed on the depth below the floor, e (inflow: does
not depend on PET), and on e x PET / mean PET (evaporation overcharged: grows with PET), pooled, 95 % interval from 2,000 bootstrap
draws of whole calendar months. Only e above zero: inflow. Only e x PET above zero: evapotranspiration. Both: both.
Neither: cannot be told apart.
Stopping rule: B decides; A says only whether evapotranspiration is a possible explanation.
Budget (spent / allowed): 1 / 1. No follow-up without Martin.
Result (2026-12-29, first run in scratch; now Script 48e, `balance_*`): **cannot be told apart** (test B). A: months below
the floor 233 -> 96 (22 -> 7 wells); split medians 0.795 / 0.807 -> 0.811 / 0.821, and 0.816 / 0.790 with a one-way floor
added: evapotranspiration CAN explain the return. All 96 left are at C1, where Script 15 finds no fading
(best 1/L_E = 0, by a small margin: NSE 0.900 against 0.894 at 1). B: e -0.33 (-0.85 to 0.25), e x PET 0.25 (-0.13 to
0.58), 233 well-months in 40 calendar months; the two estimates correlate at -0.96.
Reopen only if: Martin asks; or evaporation or water-chemistry measurements at a slack.

### SQ-15 — Do the wells where the fitted floor returns water lie where the ground or the water table says water should gather?
Status: **not supported** (registered 2026-12-29, before the first run).
Asked by / date: Martin, same message: the fitted floor may "help us identify where recharge from other areas might be
coming from."
Measure: the share of comparison-window months starting below the fitted floor, at the 43 open wells.
Test: Spearman partial correlation, holding the well's mean depth to water fixed (a shallow well has a shallow floor
whatever the cause), with (1) the well's ground less the mean ground within 250 m (negative: a hollow) and (2) the
curvature of Script 01b's kriged mean water table over 200 m (positive: flow converges). Supported if either has the
gathering sign at p < 0.025 (two tests). Beside it, not deciding: whether the ten wells with the largest share sit
closer together than ten drawn at random.
Limits: it shows where, not from where. A source needs a head gradient, water chemistry or tracers. The kriged surface
is built from the same wells.
Stopping rule: neither test passes: the floor is not reported as a map of inflow.
Budget (spent / allowed): 1 / 1. No follow-up without Martin.
Result (2026-12-29, first run in scratch; now Script 48e, `balance_*`): **not supported**. Relative ground: partial rho
+0.37, p 0.016, the OPPOSITE sign to gathering (less water returned in the deeper hollows). Curvature: -0.11, p 0.48.
Beside it: the ten wells sit closer together than chance (mean 680 m against 910 m, p 0.02).
Reopen only if: Martin asks; or head, chemistry or tracer data that can show a source.

---

### SQ-16 — Is Llyn Rhos-Ddu the drainage base of the lake-edge wells, and does it sustain them in dry months?
Status: **not supported** as tested; the lake stays a plausible fixed outlet (registered 2026-12-29, before the first run).
Asked by / date: Martin, NRG coordinator thread, 2026-12-29: "the lake is the obvious drainage base for the wells in
C1. And it could be sustaining them." Follows SQ-15 (asked for by Martin).
Wells: the six C1 wells near the lake (CEH5, 6, 23, 25, 26, 27); CEH11, 2.1 km away, is left out (D-029's outlier). Compared
with the other 36 open wells.
Test A (direction): the well's head and the lake gauge, m OD, in the same month. The lake can feed a well only in months
when it stands higher; a difference under 0.10 m counts as level. "Can sustain" needs the lake higher in at least half
of the well's months below its balance level.
Test B (base): the fitted floor's constant level replaced by the gauge's level the month before plus a fitted offset
(the same number of coefficients), on the comparison window and the same months. The lake is supported as the base if the one-month
error falls at five of the six wells and the median fall is larger than at the other 36.
Stopping rule: A decides "sustains"; B decides "base".
Limits: the lake answers the same weather as the wells, which is why B is judged against wells away from it.
Budget (spent / allowed): 1 / 1. No follow-up without Martin.
Result (2026-12-29, first run in scratch; now Script 48e, `balance_*`): A, **not supported**: over November 2010 to
February 2026 the gauge never stood more than 0.10 m above any of the six wells. CEH6 comes level with it (17 of its 21
months below the balance level); the other five always stood 0.25 to 2.2 m or more above it. B, **not supported**: the
moving lake level raised the one-month error at all six (median 5 %). Weak test of "base": the gauge varies by only
0.08 m (standard deviation), so a lake base and a constant are nearly the same. Beside it, noticed after the run: the balance levels
step up away from the lake, 7.76, 8.22, 8.64, 9.32, 9.79 and 9.90 m OD from 114 to 741 m, CEH6's equal to the gauge's
mean (7.76). The ground rises the same way, so this is consistent with the lake as the outlet, not proof.
Reopen only if: Martin asks; or water chemistry or a lake water balance.

---

### SQ-17 — Is there a groundwater dome stretching from Llyn Rhos-Ddu back into the warren, and do the lake-edge wells sit on its flank?
Status: **finding, on the line tested** (registered 2026-12-29, before the first run).
Asked by / date: Martin, NRG coordinator thread, 2026-12-29: "There probably is a groundwater dome stretching from the
lake back into the warren, and the C1 wells will probably reflect that. Remember to drop CH11".
Method (Script 48e): the line from the lake gauge through the mean position of the six lake-edge wells, carried on to
the edge of Script 01b's kriged water table, sampled every 20 m in the mean and the dry state; and the measured mean
heads of the wells within 250 m of the line.
Rule: a dome on this line if, in both states, the surface rises from the lake to a crest at least 1 m above the lake and
then falls by at least 1 m beyond it. If it rises and never falls that far, it is one side of a larger mound, not a
dome of its own. The lake-edge wells are on its lake-facing side if the measured mean head rises from each well to the
next with distance from the gauge.
Limits: the kriged surface is an interpolation of the same wells, so the wells' own heads are given beside it.
Budget (spent / allowed): 1 / 1. No follow-up without Martin.
Result (Script 48e, `balance_*`): the water table rises 2.6 m (mean state) and 2.1 m (dry state) from the lake to a
crest 860 and 820 m along the line, then falls 8 m or more towards the shore. The six lake-edge wells climb its lake-facing side,
each higher than the last. Beside the rule, and looked at only after the first run: across the line the crest falls to
the south-east but goes on rising to the north-west. Mapped, the crest runs to WMC4 (11.3 m OD) at the forest's eastern
edge, and the ground water to its west, under the forest, is lower (NW10, CEH2). North of WMC4 the kriged surface rises on
to the bedrock ridge, but no well stands on that stretch (kriging error 1.2 to 2 m there), so whether the crest is a
spur of the ridge or a closed dome centred near WMC4 is not settled by the wells; the surface says spur.
Reopen only if: Martin asks; or new heads between the lake and the crest.

### SQ-18 — Does the sea set the balance level only near the shore, and is that why the floor at mean high water forecasts worse inland?
Status: **not supported** by its rule; the pattern is described, not tested (registered 2026-12-29, after a first look and before
the step was built).
Asked by / date: Martin, NRG coordinator thread, 2026-12-29: "it also explains why the mean high water level doesn't work as
well within the interior of the warren, but does work better towards the coast"; then "Yes, add the new step."
Seen before this rule was written: the medians by thirds of distance, and the plain Spearman correlations of the floor's
split NSE with distance and with the gap. So this confirms a pattern already seen. The spatial correction, the
partial correlations and the model-free gap had not been computed.
Wells: the 43 open wells of D-392. Gap: how far mean high water (1.88 m OD) lies below a well's balance level (the
fitted floor on the comparison window). Shortfall: the fitted floor's split NSE less that of the floor at mean high water.
Test A: Spearman of the gap with the distance from the high-water line, p on the effective number of wells (Script 26d's
spatial test).
Test B: Spearman of the shortfall with the gap with the distance held fixed, p the same way, forward and backward.
Rule: "supported" if A is positive with p < 0.05 and B is positive with p < 0.025 in both directions; "in part" if only A
holds, or A and one direction of B; otherwise "not supported".
Beside the rule: B with the gap measured to the well's mean level read, which no model enters; and the split medians of a
common fixed depth at the median balance level against 3.7 m.
Limits: the balance level is fitted on months the split also scores. The sea is one of several outlets.
Budget (spent / allowed): 1 / 1. No follow-up without Martin.
Result (Script 48f, `balance_shore_*`): A, rho +0.66, p 0.24; B, partial rho +0.51 forward (p 0.09) and +0.66 backward
(p 0.12). Neighbouring wells are so alike that 43 wells count as 5 to 13, too few to pass. The pattern itself is plain: from the
third of wells nearest the shore to the third farthest inland the balance level climbs from 3.5 to 8.5 m OD, and the split
median of the floor at mean high water falls from 0.64 to 0.46 forward and 0.76 to 0.11 backward, while the fitted
floor's holds. At CEH21 and CEH4, within 250 m of the high-water line, it is 2.1 and 2.4 m OD and that floor scores 0.85 to 0.88.
Quote it as a description, with no significance. Beside the rule: one fixed depth at the median balance level, 1.2 m, scores
0.78 and 0.79, against 0.62 and 0.70 at 3.7 m and 0.79 and 0.81 fitted.
Reopen only if: Martin asks; or a surveyed drainage base inland.

### SQ-19 — Did the water table rise at the wells beside the compartments felled in 1993, and did the rise take years?
Status: **consistent with a slow recovery after felling, narrowly** (registered 2026-12-29, after a first look and before the step was built).
Asked by / date: Martin, NRG coordinator thread, 2026-12-29: "the effect of the forest is not directly measured by the
canopy. It takes some time for it to affect" the water table, "as shown by NW11"; "There was a compartment that was" felled
"about 34 meters from NW11. It also affects well 1B" (NW10).
Seen before this rule was written: the mean level of each well below against the reference wells in all three periods. So the
rule cannot surprise anyone; it fixes what may be said. The leave-one-out range of the reference wells had not been computed.
Wells: NW10, NW11, NW9, WMC3 and NW13, the five read in 1989-96 and since that stand in or within about 100 m of a compartment
felled in 1993. Level: each month's reading less the mean of NW3, NW4, NW5 and NW6 that month, all four read.
Periods: before (May 1989 to June 1993), after (July 1993 to April 1996), modern (January 2010 to November 2017, before the
second clearfell). CCW readings flagged at the pipe base count at the pipe base.
A: the mean rose by nothing from before to after at every well.
B: the mean rose from before to modern at every well, by more than any one reference well moved against the other three.
Rule: A and B, "consistent with a slow recovery after felling"; B alone, "higher since, timing not shown"; else "not shown".
Never an attribution: nothing was read here from 1996 to 2005, the wells are neighbours, and the pine elsewhere grew on.
Beside the rule: NW8, 157 m from the nearest felled compartment.
Result (Script 48g, `forest_*`): A and B both hold. Against the reference wells the rise from before to modern is 0.40 m at NW10,
0.43 at NW11, 0.24 at NW9, 0.32 at NW13 and 0.20 at WMC3; NW8, beside the rule, 0.01. The margin is thin: the largest movement of
one reference well against the others is 0.199 m, WMC3's rise 0.201 m, and the two records' datums can differ by about 0.06 m.
Budget (spent / allowed): 1 / 1. No follow-up without Martin.
Reopen only if: Martin asks; or readings from 1996 to 2005 are found.

### SQ-20 — Does the balance level move with the weather of the years before, and can that movement be predicted?
Status: **not supported: 2010-26 does not set it** (registered 2026-12-29, before the first run).
Asked by / date: Martin, NRG coordinator thread, 2026-12-29: "this is the heart of our problem in predicting and it's not a
two-store problem, it's about the balance level shifting in wetter and drier climates. And what we need to be able to do
is try and predict that shift if possible."
Seen before this rule was written: Script 39c's yearly errors against trailing sums of rainfall less evapotranspiration over
six windows. Over 1989-95 the balance-level model's error followed the 36-month sum best (r -0.92, seven years); over
2005-09 it ran the other way; over 2010-26 the yearly split errors hardly followed it. So 36 months was chosen with
1989-96 in view, and a pass there is weaker for it. No fit with a moving level had been made.
Relation to earlier tests: SQ-12 A and SQ-13 added a slow store outside the model (SQ-13's gain was set on 1989-96 and
failed on 2005-09). Here the level the drainage term returns to moves, the sensitivity is set on 2010-26, and 1989-96 is the test.
Model: dh = b1 P - b2 PET - b3 (h - d - k W), W the rainfall less evapotranspiration of the 36 months before, as an annual
rate, less its 2010-26 mean. k is one number for every well (m of level per m a year); b1, b2, b3 and d are fitted per well.
Setting k: on 2010-26 only, at the 43 open wells of D-392: the k on a grid from 0 to 5 by 0.1 with the highest median, over
the wells, of the mean of the forward and backward January 2018 split NSE. Ties go to the smaller k.
Test: fitted on the comparison window with that k, run from 1930, at Script 39's five open wells over 1989-96.
Rule: if k is 0, or gains less than 0.01 of NSE over k = 0, "2010-26 does not set it". Otherwise "supported" if the median
error of 1989-96 shrinks by at least 0.05 m and the median RMSE falls; else "not supported".
Beside the rule: 2005-09 at Script 39b's sixteen wells, which cannot fail it; windows of 24 and 60 months; the k that 1989-96
alone would ask for (fitted on the test, so not a test) and what it would add to the projected falls.
Result (Script 48h, `moving_*`): 2010-26 does not set it: k = 0 at 36, 24 and 60 months, and every movement tried lowers the split
scores. 1989-96 alone would ask for k = 1.9, which makes 2005-09 worse (0.27 m too low to 0.33 m).
Explored the same evening at Martin's asking, outside this rule and outside the pipeline (scratch): the level each period asks for,
and whether a well's shift goes with beta_1 / beta_3. Martin, 22:25: "we need to plan this as a full test"; it gets its own number.
Budget (spent / allowed): 1 / 1. No follow-up without Martin.
Reopen only if: Martin asks; or a long record from a drier or wetter period is found.

### SQ-21 — Do beta_1 / beta_3 predict which wells' balance levels shift most, and are past shifts a fair guide to the uncertainty?
Status: **weak: neither test passed** (registered 2026-12-29, before the first run of either test).
Asked by / date: Martin, NRG coordinator thread, 2026-12-29: "the loss from 2005 to 2009 was correlated with the map of the B3
coefficients ... maybe that is something that could be used in the predictions"; "we need to plan this as a full test. Whether it
becomes part of the pipeline or not depends on the strength of the findings". Plan shown to him; decision card, 22:31: "Run it as written".
Seen before this rule was written: the shifts of 1989-96 (5 wells) and 2005-09 (16), their scaling with 1 / beta_3, and the fall after
2005-09 against beta_3 (15 wells). Those periods therefore cannot pass the test. The four modern blocks had not been looked at.
Common: errors are the mean, over the months read, of the level read less the model run freely from 1930. An extra constant water U
over the period, run through the well's own beta_1 and beta_3 from the period's first month, moves that mean by U x g; g is per well.
Test 1. The 43 open wells of D-392; blocks 2010-13, 2014-17, 2018-21, 2022 to February 2026; both models fitted by least squares on the
months of the other three (January 2010 on; filled months left out); wells with 24 or more months read in the block. Each well's error is
predicted from the wells more than 200 m away: (1) none; (2) their median error; (3) a least-squares line on distance from the shore; (4) U =
their median error / g, times the well's g. (4) is judged with the balance-level model; the fixed-floor model's own (1)-(4) stand beside it.
A block counts if the root-mean-square error under (1) is above 0.05 m; fewer than two, "not testable".
Pass: over the counting blocks pooled, (4) has a root-mean-square error at least 20 % below both (2) and (3), and the 95 % interval of
each reduction, wells resampled 5,000 times in clusters linked within 200 m, is above zero.
Beside it, not counted: 2005-09 at the 16 open wells, 1989-96 at the 5, and 2005-09 at the 7 forest wells with U from the 16.
Test 2. U for 1989-96, 2005-09 and the four blocks (median over wells). For a period left out, the band is the largest |U| of the others
times each well's g. For 1951-53, Ranwell's three headline pairings, the largest of all six. Pass: at least 80 % of the errors inside, in
1989-96 and in 1951-53, and the mean half-width no greater than the single half-width that would hold as many wells.
Limit noted beforehand: Ranwell's sites are placed approximately and Paper M removes their mean offset, so his level errors include the
difference between his pipe and the paired well.
Outcome: both pass, "strong": a step of its own, and a band per well on the projections. Test 1 alone, "partial": a step, one paragraph,
one band for all wells. Test 1 failed or not testable, "weak": no step, nothing in the paper.
Result (2026-12-29, one run, outside the pipeline: private `working/updates/drafts/rv15/sq21.py`, `sq21_wells.csv`). Test 1: all four blocks
count; (4) is 9 % better than the same shift everywhere (95 % interval -3 to 21) and 12 % better than distance from the shore (-3 to 27),
against the 20 % asked. With the fixed-floor model, 5 % and 7 %. Beside it: 2005-09, errors 0.28 m with no shift, 0.16 same, 0.10 by the shore, 0.14 by
beta_1 / beta_3; 1989-96, 0.16, 0.20, 0.18, 0.27; the forest wells of 2005-09 0.37 with none and 0.38 with the open wells' U. U is -103 mm a year
in 1989-96, +116 in 2005-09 and -47 to +46 in the four blocks. Test 2: 4 of 5 wells inside in 1989-96, but a mean half-width of 0.24 m against
0.17 m for the single band; 0 of 3 at Ranwell's sites, where the pipe-to-well difference is included. Outcome "weak": no step, nothing in the paper.
Budget (spent / allowed): 1 / 1. No follow-up without Martin.
Reopen only if: Martin asks; or a record from another dry or wet period is found.

### SQ-22 — With Pastas's own coefficients, are the levels of 2005-09 still put too low, and Ranwell's seasons of 1951-53 still followed?
Status: **answered in part** (registered 2026-12-30, before the first run).
Asked by / date: Martin, NRG coordinator thread, 2026-12-30 01:01: "I guess the obvious thing that we haven't done is test the predictions
with pastas"; told that Script 48b had done so for the 2018 split, 1989-96 and the projections but not for these two; 01:03: "Yes, please add them."
Why: Paper M 4.7.1 says the model puts 2005-09 0.27 m too low and 1989-96 too high. If Pastas does the same, the misses belong to this form
of model (one store, drainage to a fixed level), not to the way Paper M fits it.
Seen before this rule was written: the balance-level and fixed-floor results of both periods, and Pastas's 1989-96 result (+0.11 m). Pastas has
not been run on either period here.
Method: Script 48b's Pastas, fitted on the comparison window with its noise model, simulated without it from December 1930. 2005-09: Script 39b's
readings, dry months and scoring, at its open-ground wells. 1951-53: Script 44's readings, pairings and scoring (mean offset removed, capped at the
surface, mid-month level), at the 9 open-ground pairings of Paper M (WMC4 and NW11 left out) and the 3 headline ones.
Rule. (a) 2005-09: the miss belongs to the form if Pastas's median bias over the open-ground wells is also below the lowest modern span
(ccw_modern_window_bias_min_m, -0.19 m); to the fitting if it is inside the modern range. (b) 1951-53: the seasons are followed if Pastas's median NSE
stays above both fixed floors' over the 9 pairings and over the 3 headline ones. (c) A median that differs from the balance-level model's by more
than config.PASTAS_ROBUST_TOL (0.02) is material and is reported as such. Both also on the wells Pastas identifies on the comparison window; if
that changes a verdict, the result is "not resolved".
Result (2026-12-30, Script 48i 1.0.0; `outputs/48i_pastas_past_climates/`). (b) Followed: median NSE 0.79 over the 9 open pairings (balance level 0.75,
fixed floors 0.56 and 0.59) and 0.81 over the 3 headline ones (0.83, 0.46, 0.58); every pairing is identified. (a) Not resolved: over the 16
open-ground wells Pastas is a median 0.31 m too low (balance level 0.27), below the modern range, and too low at 15; at the 13 it identifies,
0.183 m (balance level 0.209), 6 mm inside the range. The side of the miss is shared; whether it is outside the usual error is not settled.
Materiality: both medians differ by more than 0.02 (0.038 m; 0.039 in NSE), and no ordering changes.
Budget (spent / allowed): 1 / 1. No follow-up without Martin.
Reopen only if: Martin asks.

---

## Process items agreed in chat 2026-12-02 (logged as D-356)

- Stopping rules and the two-follow-up budget apply to small follow-ups as
  well as to the registered tests.
- A marginal result (roughly p between 0.01 and 0.10, or one that flips on a
  change of window) is reported as suggestive or not resolved.
- A read-only supervisor session reviews result cards at milestones and may
  refer a question to a person.
- For the headline statistical claims of each paper, a human statistician or
  hydrogeologist is asked to check the method. Which claims, and who, is
  Martin's to decide.

---

## Numbers checked against the pipeline outputs (2026-12-02, at `fab1406`)

Each value was found in a committed output, not in a paper. "derived" means no
output stores it and it was recomputed from stored fit parameters. RN means a
`*_report_numbers.csv`.

| entry | value in the register | output (parameter) | stored value | verdict |
|---|---|---|---|---|
| SQ-01 | 0.41 m at the shoreline | 25 RN `fall_excess_const_m` | 0.4086 | ✓ |
| SQ-01 | 0.17 m per km | 25 RN `fall_excess_slope_m_per_km` | −0.1701 | ✓ |
| SQ-01 | β₃ p = 0.94 | 25 RN `fall_excess_beta3_p` | 0.945 | ✓ |
| SQ-01 | median half-way 2010.0 | 25 RN `fall_thalf_median_decimal` | 2010.0 | ✓ |
| SQ-02 | 77% summer minimum | 25 RN `fall_win_all_wet_smin_sim_share_pct` | 77.43 | ✓ |
| SQ-02 | 6% spring | 25 RN `fall_win_all_wet_msl_sim_share_pct` | 5.92 | ✓ |
| SQ-03 | reach 483 m | 25 RN `Headline_fit_L` | 483.0 | ✓ |
| SQ-03 | CI 423–543 m | 25 RN `L_well_basis_ci_lo_m` / `_hi_m` | 422.7 / 542.9 | ✓ leave-one-out CI (the model CI in `25_01` is 407–558) |
| SQ-03 | −16.1 mm/yr at 150 m | 25 RN `Headline_coastal_rate_at_ref` | −16.10 | ✓ |
| SQ-03 | CI −22.9 to −9.3 | 25 RN `delta_ref_well_basis_ci_lo/hi_mm_yr` | −22.89 / −9.32 | ✓ leave-one-out CI |
| SQ-03 | 902 m whole record | `25_12_window_sweep.csv` forest_free 2005-03–2026-02, `L_m` | 902.4 | ✓ |
| SQ-03 | −26.4 mm/yr whole record | derived: δ₀(1 − 150/L) + c from the same row | −26.38 | ✓ derived (the same formula gives −16.11 for the stored headline) |
| SQ-04 | 0.108 m, p = 0.003 | 10 RN `ANCOVA_Forest_Impact_clearfell_step`, `_p`, `_p_hac` | 0.1082; p 0.0034 ordinary, 0.0996 robust | **corrected**: both p values now given |
| SQ-04 | 0.077 m drift fixed | no Forest–Impact `_s_fixed1` row since D-354 | — | **corrected**: stale (D-349 B3, superseded by D-354) |
| SQ-04 | 0.016 m | 10 RN `Drift_term_cost_impact_step` (no_trend step) | 0.01647 | ✓ (it is the no-drift step) |
| SQ-04 | −13.3 mm/yr, p = 0.006 | 10 RN `SynthDiD_Impact_pretrend` | −0.01325 m/yr, HAC p 0.006 | ✓ |
| SQ-04 | ~4.2 ha | Paper 2 §2 (a site fact, not an output) | — | ✓ as stated in Paper 2 |
| SQ-05 | 0.12 m raw, after 2012 | 09e RN `CEH36_raw_BACI_step_after_2012` | 0.1219 | ✓ |
| SQ-05 | 0.13 m full baseline | 09e RN `CEH36_raw_BACI_step` | 0.1281 | ✓ |
| SQ-05 | 0.16 m synthetic, after 2012 | 09e RN `CEH36_synthetic_control_step_after_2012` | 0.1581 | ✓ |
| SQ-05 | 0.14 m synthetic, full | 09e RN `CEH36_synthetic_control_step` | 0.1414 | ✓ |
| SQ-05 | 0.14 m summer minimum | 09c RN `CEH36_summer_min_paired_shift_after_2012` | 0.1395 (n pre 2, p 0.031) | ✓; n added |
| SQ-05 | 0.195 m full baseline | 09c RN `Summer_min_BACI_shift` CEH36 Paired | 0.1945 (n pre 4, p 0.0045) | ✓ |

Text corrections made at the same time: SQ-03's "D-344 (finding 4)" (D-344 has no
numbered findings; the point is in its question); SQ-04's "only WMC3 lies inside
it" (FE2 is inside the footprint too, Paper 2 §4); SQ-04's "CEH4 is affected by
coastal erosion" moved to SQ-05 (CEH4 is the scrape control and is in no
clearfell control tier, `10a_09_control_well_spread.csv`).

Not checked against an output, because they are not numbers a script writes: the
section references into Paper C (§4.4–4.5, §5.2, §5.5, Table 2 — all present in the
v1_7 mirror), the D-number titles (all present in `DECISIONS_PUBLIC.md` and
consistent with the use made of them), and SQ-06's draft threshold of "about five"
CCW wells.
