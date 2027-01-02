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

### SQ-23 — Does the rain that fell near the warren, and not at Valley, explain 2005-09 and the peaks the model misses since 2010?
Status: **answered** (registered 2026-12-30, before the first run).
Asked by / date: Martin, NRG coordinator thread, 2026-12-30 01:41: "we may actually have evidence of this and it might be that there was actually
more rainfall there than there was measured"; 08:48: "if you were to include that wet period in 2005 compared to Valley's rainfall, would it resolve
the error and the dry spell there? Would the model then trend downwards? And also in the other parts of the modern record where the model fails to
track the peaks shown by the observed record, is it to do with the rainfall record?"
Why: D-278 kept Valley's rain because no gauge near the warren held 2005-09, and said to look again if one was found. Llanfaglan (MIDAS 11423, about
6.5 km from the middle of the warren; Valley is 16 km) holds 1991-2025.
Seen before this rule was written: the gauges against Valley by period and year (Llanfaglan 1.31 in 2005-09 and 1.25 in 2018-25; 1.49 in 2005), the
model's 2005-09 errors by year on Valley's rain, and that beta_1 +10% takes the median error from -0.27 to -0.04 m. The model has not been run on
any other gauge's rain for these years.
Method: rain near the warren = the gauge's monthly rain divided by its own ratio to Valley over the comparison window (January 2018 to February
2026), so the fitted coefficients keep their meaning; a month the gauge lacks takes Valley's. PET unchanged. The balance-level model, coefficients as
fitted on Valley's rain (primary), and refitted on the gauge's (check). Llanfaglan is primary (nearest); Cefni reservoir is the check gauge; the mean of
the two is reported. Part A: Script 39b's wells, readings, dry months and scores, run from 1930. Part B: the 43 open-dune wells, free run from 1930,
January 2010 to February 2026; each winter's peak (the highest reading, October to March) against the run in the same month, median over wells.
Rule. A: "explains the miss" if the median error over the open wells is inside the modern spans' range (above -0.19 m) with Llanfaglan, with Cefni, and
with refitted coefficients on Llanfaglan; "explains part of it" if not, but both gauges shrink the error by at least a quarter; otherwise "does not
explain it". The fall: the change of the yearly mean from 2005 to 2009 at the wells read in both years, readings against each run, reported without a rule.
B: "the rain record explains the missed peaks" if both gauges cut the mean absolute error of the winter peaks by at least a fifth; "part" if Llanfaglan
does and Cefni does not worsen it; otherwise "it does not". Reported beside it: the same for 2010-17 alone (before the fit), and the correlation of the
month-to-month error with the rain Valley missed, intervals by resampling whole years.
Result (2026-12-30, run once by a trial script that is not a pipeline step: SQ-25's decision overtook it, and Script 48k now compares the rains). A: explains the miss, by the rule: median error at the 16 open wells -0.27 m on
Valley's rain, -0.13 on Llanfaglan's, -0.14 on Cefni's, -0.13 with refitted coefficients; median NSE -0.10, 0.60, 0.49. The error is halved, not
removed: still too low at 15 of 16 wells, and by 0.25 m in 2005 (0.54 on Valley's). The fall: readings -0.19 m from 2005 to 2009 (7 wells); the run
rises 0.33 m on Valley's rain and 0.07 on Llanfaglan's. B: it does not: mean absolute error of the winter peaks 0.087 m on Valley's rain, 0.112 on
Llanfaglan's, 0.082 on Cefni's. Beside it: the month-to-month error follows the rain Valley missed (r 0.44, 95% 0.26 to 0.59; Cefni 0.42), and the
2010-26 free-run error falls from 0.149 to 0.134 m (Cefni 0.130).
Budget (spent / allowed): 1 / 1. No follow-up without Martin.
Reopen only if: Martin asks, or a gauge on the warren with 2005-09 rain is found.

### SQ-24 — How far does the rain at the warren depart from RAF Valley's?
Status: **answered** (registered 2026-12-30, before the analysis was run).
Asked by / date: Martin, NRG coordinator thread, 2026-12-30 08:59: "I suppose this is more for the regional studies paper, but really we should do a full
rain gauge analysis, so including Banger's gauge as well, and comparing the records with REF Valley, so even the Newborough Warrant one, so we can see
what the variations might have been. Of course, yes, a gauge in Newborough would be best."
Why: the model runs on RAF Valley's rain, 16 km from the warren. SQ-23 showed that a gauge near the warren halves the 2005-09 miss.
Seen before this was written: the station list (names, places, years); for Newborough Forest and Cefni the ratio to Valley over 1961-83 (1.13, 1.23);
for Llanfaglan, Cefni, Llangoed, Llyn Alaw and Parc Menai the ratios of 2005-25 (SQ-23). No other gauge's readings had been looked at.
Data: every daily gauge of MIDAS Open v202607 within 30 km of the middle of the warren with three years of record or more. Newborough Forest (11446,
1961-83, on the warren) is the one record of rain at the site; Bangor is Pen-y-Ffridd (01165, 1961-97) and the Town Hall (11471, 1961-77).
Method. Months a gauge holds whole (SQ-23's rule), against Valley's monthly record; a gauge's rain is scaled by its own ratio to Valley's.
(a) Each gauge's ratio to Valley over the months both hold, 95% by resampling whole years, against distance from the warren and height; and by period
(1961-83, 1989-96, 1998-2000, 2005-09, 2010-17, 2018-25) at gauges holding two-thirds of the period.
(b) At Newborough Forest, 1961-83: how far a month's and a year's rain departs from Valley's scaled rain (root-mean-square, mm and per cent), and the same
for each other gauge that shares 60 months or more with it, on the same months as Valley. The ratio is taken with the scored year left out.
(c) What that is in water level: the balance-level model run at the 43 open-dune wells over 1961-83 on Valley's rain and on Newborough Forest's scaled
rain (Valley's where it lacks a month). The difference between the two runs, median over the wells: its root-mean-square, and its largest yearly mean.
No reading enters it.
Rule for (b) only: a gauge "stands in for the warren better than Valley" if its monthly error is at least a tenth smaller than Valley's on the same months
and the 95% interval of the difference (whole years resampled) excludes zero. The rest is description and carries no verdict.
Result (2026-12-30, Script 48j 1.0.0; `outputs/48j_rain_gauges/`; 79 gauges). (a) The gauges catch more than Valley, least on the west coast and most inland:
Newborough Forest 1.13 (95% 1.09 to 1.17), Llanfaglan 1.27, Cefni 1.28, Bangor 1.32, over 2 in the mountains. (b) At Newborough Forest a month departs from
Valley's scaled rain by 14 mm and a year by 89 mm (9.6%; 19 full years; largest 208 mm, 1979). Three of 36 gauges stand in for it better by the rule, all
inland Anglesey (Cefni, Llwydiarth Esgob, Llyn Alaw), by about a seventh; Bangor does not. Caution: from 1977 the forest gauge reads lower against all six
of the neighbours that can be compared, by 5 to 16%, so part of the late departures may be the gauge. (c) That is worth 0.13 m of water level (root-mean-square, median of
the 43 open-dune wells), and 0.29 m in the worst year (1980).
Correction (2026-12-30, same day): "the one record of rain at the site" above is wrong. Two more were already in the project: Ranwell's gauge at Parc Mawr
nursery (1950-53: 1.02 of Valley's, 95% 0.92 to 1.15; 48 months) and the author's station IANGLESE3 (2012-20: 1.04, 0.90 to 1.18; 92 months; D-278). The forest
gauge is the longest and the steadiest. Script 48j reports all three. The total scales the rainfall coefficient and the amounts in millimetres, not the forecasts.
Budget (spent / allowed): 1 / 1.

### SQ-25 — Does Paper M stand on Llanfaglan's rain in place of RAF Valley's?
Status: **answered** (registered 2026-12-30, before the trial was run).
Asked by / date: Martin, NRG coordinator thread, 2026-12-30 09:03: "what will reviewers say? And I think that we should use REF Valley in paper M for
evapotranspiration figures, and we should use the Clan-Faglan rainfall as it is available readily. We should perhaps then compare it to the REF Valley
figures, and just point out in the paper that Clan-Faglan's rainfall may differ from Newborough's ... So really it needs a new pipeline run with
Clan-Faglan's rainfalls over REF valleys, and then going ahead we see where the errors come."
Seen before this was written: SQ-23's and SQ-24's results (both on coefficients scaled to Valley's total, or refitted at the 2005-09 wells only).
Method: a trial in a copy of the project, the results tree untouched. Rain is Llanfaglan's month (July 1991 to December 2025, 411 of 414 months) and, where
the gauge has none, Valley's times the gauges' ratio over all shared months: so everything before July 1991 (the run-up, Ranwell's seasons, the first two
years of the 1989-96 record) and January and February 2026 still rest on Valley. PET is Valley's. The clusters and well sets stay as published. Scripts 03,
39, 39b, 39c, 44, 48 and its lettered steps, 50a, 50b and 51 are re-run, every coefficient refitted.
Reported, Valley beside Llanfaglan, balance-level and fixed-floor models: the split tests forward and in reverse (43 open-dune wells and the main forest), the
2005-09 and 1989-96 hindcasts, the winter peaks and free run since 2010, Ranwell's seasons, how many wells have beta_3 identified, and the coefficients.
Rule: "supports the change" if neither split median (balance-level model, open dune) falls by more than 0.02 and the 2005-09 median error shrinks by at least a
quarter; "against it" if either split median falls by more than 0.05; otherwise "mixed". Whether Paper M changes its rain is Martin's decision, either way.
Result (2026-12-30, trial trees; Script 48k repeats the comparison in the pipeline): supports the change. Median NSE, Valley, Llanfaglan, Cefni (check). Open dune,
balance level: 0.79, 0.87, 0.88 forward and 0.81, 0.82, 0.82 in reverse; fixed floor at 3.7 m: 0.62, 0.83, 0.77 and 0.70, 0.77, 0.84. Main forest, balance
level: 0.18, 0.72, 0.45 and 0.24, 0.50, 0.66. 2005-09, open wells: -0.10, 0.61, 0.50. 1989-96, open wells: 0.44, 0.30, 0.42 (balance level) and -0.17, 0.56,
-0.03 (fixed floor), so the fixed floor's gain there is not seen on the check gauge. Winter peaks since 2010 are not improved (0.09 to 0.11 m).
Decision (Martin, 2026-12-30 09:31): "I think we need to use the clan, faglan rainfall throughout the corpus", with "the RAF record" corrected "based on the
clan faglan data" where Llanfaglan has none. The record is `src/utils/warren_rain.py`: Llanfaglan's months at the total of Newborough Forest's gauge (1961-76;
its later years read low against every neighbour), RAF Valley corrected elsewhere.
Budget (spent / allowed): 1 / 1.

### SQ-26 — Did the 2009 fall of the water table start from one place just outside the forest, and does the 2008 coastal erosion explain it?
Status: **answered in part** (registered 2026-12-30, before the step was written).
Asked by / date: Martin, NRG coordinator thread, 2026-12-30 14:44: "it doesn't spread from the shore, it spreads from a point just outside the forest. We need to discuss that further"; 15:32: "looking at the
cause, there was some coastal erosion in 2008. We'd have to look at the tidal records, but I don't think the forest edge was actually cleared till about 2012. So it should be a proper test."
Seen before this was written (so A and B confirm, they do not discover): an exploratory look at 26d's per-well falls and step dates on 2026-12-30. Size falls with distance from CEH3 (rho 0.90) more closely than from the shore
(0.76) or the forest edge (0.72); the best centre is near E 240,550 N 363,450; dates fit distance from the shore (0.64) and from CEH3 (0.54) alike, on 15 wells. Also the storm table: 12 March 2008 is the largest onshore storm of
2007/08, whose event days (4) are fewer than 2006/07's (8). And the frontage's median retreat of 3.3 m from 2006 to April 2009. Also Script 25's 25_31 (since 2026-08), which fits the ARRIVAL of the fall from five sources: none, a free point included, beats a fall everywhere at once by 10 BIC. The step dates themselves depend on the method: CEH3's is August 2008 where the search opens in July 2008 (26d_fall_2009_step_window.csv) and August 2009 in Script 25's search of the whole record, so B is run on both and on the first month each well fell 0.2 m below its own 2006-08 seasonal mean and stayed there for six readings. NOT seen: retreat transect by transect beside CEH3, and any fit that holds distance from the shore and from a centre together.
Unit: the well. Data: 26d_fall_2005_09_per_well.csv (every well, the climate left in), the same falls with the climate model's own change taken off, 26d_fall_2009_step_window.csv (the wells that step), the shoreline epochs of Script 40, its storm table.
A. Place. Each well's fall is regressed on the log of its distance from (i) the shore, (ii) the forest edge, (iii) the lake, (iv) the ridge above 20 m, (v) a free centre on a 150 m grid (two more parameters). Leave-one-well-out error decides, the centre re-found
   each time. "From a place" if (v) beats every line by at least 10 % in both versions of the falls; "from a line" if one of (i) to (iv) is within 10 % of (v) or better; otherwise "not resolved". The region the centre lies in is given by a bootstrap over wells.
B. Order. The step dates on distance from A's centre and from the shore, both in one rank regression, 15 wells. "Spreads from the centre" only if the centre's term has p < 0.05 with the shore's in the model. Expected power is low; no significance is read as no evidence either way.
C. The erosion. If the 2008 erosion caused it: (1) the retreat of 2006 to April 2009 nearest the centre is in the top quarter of the frontage's transects; (2) no well's step is earlier than the first 2008 storm; (3) the wells between the centre and the shore fell at least as far as those at the
   centre; (4) a sudden retreat of that size, by the one-dimensional drainage solution with the published K and Sy, lowers the water at CEH3's distance by at least half the fall seen. All four: "consistent with erosion". (1) or (4) failing: "not the erosion alone".
D. The forest edge. The clearance is dated from the imagery (Script 50d: between May 2012 and March 2017; Martin: about 2012). A cause cannot follow its effect, so it is excluded if the falls' dates lie before May 2012 at three quarters of the wells that step.
Reported whatever comes: every number above, the wells used, and the falls on the evapotranspiration of Penman-Monteith as well as Thornthwaite.
Result (2026-12-30; run once, with its one follow-up, by the script that becomes the pipeline step 26e). A: from a place. The free centre's left-out error is 0.075 m against 0.112 m for the best line (the shore), and as much better with the climate taken off.
But that centre ran to the grid's western edge, out at sea, so the follow-up confined it to the site and added a straight-line shape beside the log: the centre beats the best line by the margin in all six fits, and lies at E 240,700 N 363,450 as read, 75 m from CEH3
(E 240,100 with the climate taken off: no well stands west of CEH3, so the western side is open). B: not shown. By 26d's dating the shore does as well as the centre; only the first lasting fall spreads from the centre, and that dating favours the wells that fell most.
C: not the erosion alone. The shore beside the centre advanced by 9 m from January 2006 to April 2009; the frontage's largest retreat, 24 m, lies 0.9 km away and would lower CEH3 by 0.18 m if it had been beside it, against 0.52 m. D: excluded, by its date.
Budget (spent / allowed): 2 / 2.

### SQ-27 — Does a fixed floor set just below the lowest reading do as well as the fitted level?
Status: **answered** (registered 2026-12-30, before the tests listed as unseen were run).
Asked by / date: Martin, NRG coordinator thread, 2026-12-30 17:46: "I think a reviewer is going to ask, why have we set the fixed floor so deep? Surely we've just set it at such a depth now that it's bound to fail. And really, we should be using somewhere like 2.7 meters."
Seen before this was written, at the 43 open-dune wells on the warren's rain (Script 50b's sweep, medians): split 0.86 forward and 0.82 in reverse at 2.7 m, against 0.83 and 0.77 at 3.7 m and 0.87 and 0.82 for the fitted level; 1989-96, 5 wells, NSE 0.73 and -0.02 m at 2.7 m, against 0.30
and +0.18 m for the fitted level; forest, 2.7 m within 0.04 of 3.7 m. So for these the step describes; it does not test. NOT seen at 2.7 m: the forecast from 24 months of record, the 2005-09 hindcast, Ranwell's seasons, the projections, and any of the tests on RAF Valley's or Cefni's rain except the 2.6 m split on RAF Valley's (0.70, 0.79).
The floor and its rule: 2.7 m below ground at every well, the first tenth of a metre at least 0.25 m below the deepest open-dune reading (2.43 m). Set from the readings, not from a score; Martin's figure. 3.7 m is kept as the deep floor. No other depth will be tried in its place.
Method: the published scripts (03, 39, 39b, 44, 48, 50a) run in a working copy with the floor's depth changed and nothing else; every coefficient refitted.
Rule, over the four unseen comparisons on the warren's rain (24-month forecast NSE; 2005-09 absolute median level error; Ranwell's three headline pairings, NSE; Ranwell's nine open-ground pairings, NSE): the two are "level" on one where they differ by no more than 0.03 in NSE or 0.03 m; otherwise the better is named.
"Fitting has an advantage" if the fitted level is better on two or more and worse on none; "the shallow fixed floor does as well" if it is level or better on three or more; otherwise "mixed". The projections and the other rains are reported, not scored.
Amended 2026-12-30 17:55 UTC, before any of the unseen tests was run at any depth: Martin, 17:52, "isn't 2.7 meters deeper than the bottom of the forest water levels" (it is not: CEH32 was read to 2.87 m in 2012), and 17:53, "Let's use 3 meters instead of 3.7 meters." The floor is therefore 3.0 m at every well, dune and
forest, below the deepest reading at any reference well since 2010 (2.87 m). Seen at 3.0 m (Script 50b): split 0.85 and 0.80 on the open dune, 0.76 and 0.50 in the main forest, 0.84 and 0.82 in the coastal forest. The method and the rule stand, with 3.0 m for 2.7 m; 3.7 m and 2.7 m are reported from Script 50b's sweep where it has them.
Result (2026-12-30, trial copy, before any pipeline step): fitting has an advantage. Fitted level against 3.0 m: 24-month forecast 0.85 against 0.77 (in reverse 0.83 against 0.70), fitted better; Ranwell's three headline pairings 0.82 against 0.46 and the nine open-ground pairings 0.74 against 0.57, fitted better on both; 2005-09, 16 open wells,
median level error -0.13 against -0.12 m, level (NSE 0.61 and 0.62). Better on three, level on one, worse on none. Beside the comparisons already seen: 1989-96 (5 wells) goes to the fixed floor, 0.70 against 0.30, and the split is close, 0.87 and 0.82 against 0.85 and 0.80. The projections follow.
Budget (spent / allowed): 1 / 1.

### SQ-28 — Does each well's balance level rise and fall with the groundwater dome, and does a model of the dome predict the shift?
Status: **not supported** (registered 2026-12-30, before the first run).
Asked by / date: Martin, project chat, 2026-12-30 20:58 UTC: "the balance level is bound to move with drier and wetter decades as it reflects the shape of the small dome. All we need to do is find a way of modeling that shift."; 21:00 the 2011-12 drought; 21:01 fits to 24 months; 21:02 windows of four years; 21:03 "Yes, please run both."
Plan, as Martin read it: the dome test plan of 2026-12-30 in the project's files. Its pass marks are repeated here.
Seen before this was written: the errors of 1989-96 (+0.18 m) and 2005-09 (-0.13 m) with the level held still; SQ-20 on the new rain; the yearly errors of Script 47's median line over 2010-26 (+0.22 m in 2011, +0.25 in 2012, +0.08 in 2013, +0.26 in 2019, -0.11 in 2021). Worked out on paper, not run: a parabola from the lake (7.76 m) to mean high water (1.88 m) 2,400 m away with its crest where the map has it, 860 m, stands 10.4 m high there, as the map does; the open dune's median recharge then gives a slowest response time of about 28 months, and a rise at the crest for a lasting change in recharge about five times what a well's own fitted model gives. So an overshoot is expected if the missed part is large.
The dome: dH/dt = D H'' + q on a line of 2,400 m, H = the lake's mean at one end and mean high water at the other, q = b1 P - b2 PET with the 43 open wells' median coefficients (comparison window), run from 1930. D is the one number, set on the mean levels of 2018-26 at the open wells within Script 48e's corridor of the section line. A well's place on the line is 2,400 m times its distance to the lake over the sum of its distances to the lake and to the coast.
The shift, judged: the balance-level model is fitted to the dome's own series at that place over the comparison window, all four coefficients free, and run from 1930; what it gets wrong, turned into the movement of its level that would put it right, is the well's shift. The well's own model is then refitted with that shift in place.
Beside it, reported and not judged: the same with b3 held at the well's own value, because the dome alone has no fast local drainage and a free fit may take up its slow response whole; the same mean shift at every well; the raw dome.
Tests: (0) the dome within 0.5 m of the section wells' mean levels at the median well; if it fails, nothing else is run. (1) 1989-96, 5 wells: median error 0.10 m or less, better at 4 or more. (2) 2005-09, 16 wells: median error 0.07 m or less in size, better at 11 or more. (3) Ranwell's three headline pairings: median NSE 0.80 or more. (4) The 2018 split, 43 wells: neither median more than 0.01 lower.
(5) January 2011 to December 2012, open wells with 18 or more readings, run from 1930 on comparison-window coefficients: the size of the mean error falls by a third or more at the median well and at two wells in three; and the wells' own shifts (level refitted on those months, coefficients held) go with the dome's, rank correlation 0.5 or more. (6) The 24-month track at the crest wells (the third with the largest place x (2,400 - place)): eight separate blocks, 2010-11 to 2024-25, coefficients held from 2018-26 before 2018 and from 2010-17 after; group median against the dome's shift, rank correlation 0.7 or more, and the two wettest blocks above the two driest.
Rule: all seven pass, and the median errors of (1), (2) and (5) are smaller than with the same shift everywhere: "supported"; it becomes a pipeline step. Test 0 fails: "the section is too simple". Otherwise "in part" if 1, 2 and 5 pass, else "not supported".
Four-year blocks (2010-13, 2014-17, 2018-21, 2022-25), all coefficients free: a cross-check without a mark. If they put the movement in b3 and not in the level, that is reported as evidence against.
Result (2026-12-30, scratch/sq28, one run): not supported. D = 23,600 m2 a month (response time 25 months); test 0 passes (0.37 m at 17 wells). Judged shift, against the level held still: 1989-96 +0.17 m against +0.18 (2 of 5 better); 2005-09 -0.10 against -0.13 (12 of 16 better); split 0.81 and 0.73 against 0.87 and 0.82; 2011-12 -0.02 against +0.12 at the median but a third better at 15 of 39 only, and the wells' own shifts against the dome's rho -0.57; track -0.05.
Test 3 is not settled: 0.75 against 0.74, scored with four flooded months the published 0.82 leaves out. Beside the rule, b3 held at the well's own value: the pattern across the wells is right in the drought (rho 0.61) but the shift about four times too large (-0.39 m against the wells' own -0.09), so 1989-96 and 2011-12 overshoot.
The wells' own shift in 2011-12: down at 29 of 39, median 0.09 m; 0.12 m at the crest third, 0.09 on the slope, 0.03 at the edges (rank correlation with place -0.57, and -0.61 with b3 allowed for; neighbouring wells are not independent, so no p is given). Eight two-year blocks at the crest against rainfall less PET: rho 0.60, suggestive only.
Four-year blocks, all free: b3 0.14, 0.21, 0.17, 0.21 and the level 1.75, 1.03, 1.58, 1.12 m move together; four years does not separate them.
Budget (spent / allowed): 1 / 1. No follow-up without Martin.

### SQ-29 — Is the balance level's shift the dome's, scaled down by one number?
Status: **supported, weakly for (2) and (3)** (registered 2026-12-30, before the run).
Asked by / date: Martin, 2026-12-30 21:13 UTC: "is it a scaling problem, theres a shift but it is relative"; 21:23 "yes please do", to a scaled-dome test with its factor set on 2010-26 only and its pass marks written first.
Seen before this was written, so NOT blind: from SQ-28's saved scores, with a quarter of the b3-held shift added by arithmetic, the median error is 0.00 m in 1989-96 (4 of 5 wells closer), -0.11 m in 2005-09 (12 of 16 closer) and 0.03 m in 2011-12. The quarter came from the drought. Tests 2 and 3 below can therefore fail, but passing them is weak evidence. Not seen: the factor the whole record gives, the two halves' factors, Ranwell's seasons and the 2018 split with a scaled shift, and any comparison with the same shift everywhere at its own best factor.
Method: SQ-28's dome and its b3-held shift for each well, unchanged (D is not refitted). One number k, the same at every well, multiplies the shift. For each k from 0 to 1.5 by 0.05 the level carries k times the shift, the model is refitted on the comparison window and run from 1930; k is the value with the smallest mean, over the 43 open wells, of the mean squared error of that run over January 2010 to February 2026. "Same everywhere" is the mean shift of the 43 wells given to every well, with its own k found the same way.
Tests:
(1) The number is stable: k set on 2010-17 alone and on 2018-26 alone (model fitted and scored within each half) both lie between half and twice the k of the whole record, and all three are above 0.
(2) 1989-96, 5 wells: median size of the mean error 0.10 m or less, closer than the still level at 4 or more.
(3) 2005-09, 16 wells: closer at 11 or more, and the median size of the error smaller.
(4) Ranwell's three headline pairings, scored as Script 44 scores them (own offset removed, capped at the surface): median NSE 0.80 or more. The still level must first give Script 44's 0.82.
(5) The 2018 split, 43 wells, each direction with the k set on its own fitting half: neither median NSE more than 0.01 lower than with the still level.
(6) Place matters, not only weather: the scaled dome's median size of error is smaller than "same everywhere" in both 1989-96 and 2005-09.
Rule: all six pass: "supported, weakly for (2) and (3)"; it becomes a pipeline step and Paper M may show it as a way to carry the level into another climate. (2), (4) and (5) pass but (1), (3) or (6) fails: "in part"; the paper says the level moves and gives the size as an uncertainty, no forecast changes. Otherwise "not supported".
Result (2026-12-30 21:33 UTC, scratch/sq29, one run): all six pass. k = 0.35 on the whole record, 0.35 on 2010-17, 0.35 on 2018-26 (same everywhere: 0.35, 0.30, 0.40). Still / scaled dome / same everywhere: 1989-96 median size 0.179 / 0.081 / 0.112 m, closer at 4 of 5; 2005-09 0.129 / 0.121 / 0.124 m, closer at 12 of 16; Ranwell 0.82 / 0.84 / 0.83; split 0.869 and 0.821 / 0.885 and 0.838 / 0.889 and 0.832. 2011-12, which helped set k: 0.121 / 0.052 / 0.069 m.
Reading: (6) passes by 0.031 m at five wells and 0.003 m at sixteen, and forward in the split the same shift everywhere is level or better, so most of the gain is a slow memory of the weather shared by all the wells; the dome's shape adds little that can be shown. 2005-09 is not explained. The gain in fit is small (root mean square error 0.143 to 0.137 m).
Budget (spent / allowed): 1 / 1. It becomes a pipeline step under its rule.

### SQ-30 — Can the record tell a balance level that moves from one held still?
Status: **the level moves: supported; its depth: not settled** (registered 2026-12-30, before the step's run); parts (1) and (2) were seen first in a scratch trial, part (3) was not.
Asked by / date: Martin, 2026-12-30 21:48 UTC: "We shouldn't be hiding weaknesses, we should be exploring them"; 21:50 "it's something that we really need to cover". The weakness: with SQ-29's moving level the fitted level is 0.74 m below ground at the median open well, against 1.32 m held still.
Method: artificial records at the 43 open wells, 200 for each case, on the real rainfall and evapotranspiration and with a reading only where the well has one. Each is made by the balance-level model with the coefficients of the real fit in that case, plus the model's own one-month errors, drawn at random in runs of 12 months, and again of 36 months, the same months at every well. Cases: the level held still; the level carrying SQ-29's share of the dome's shift; the same shift at every well. SQ-29's share is then found again on each record as it was on the real one.
Seen before this was written: a trial with another seed gave a share of 0.35 or more in 2 of 200 still records (12 months) and 1 of 200 (36 months); in moving records the still model put the level 1.26-1.32 m deep and drainage at 0.18-0.19 a month, as it does on the real record.
Tests: (1) At most 5 % of the still records give a share as large as the real record's, with both run lengths: the movement is not made by the method. (2) In the moving records the still model's median level and beta_3 bracket the real fit's (5th to 95th percentile), and in the still records the moving model's level is not as shallow as the real record's in at least 95 %: the half-metre difference is what holding a moving level still would do. (3) Dome or same everywhere: the difference between their best errors, against its spread in the records made each way; the record tells them apart only if the real difference lies outside the 5th to 95th percentile of one case and inside the other's.
Rule: (1) passes: Paper M may say the record shows the level moving. (1) and (2): it may say its own levels are probably too deep. (3) decides only whether the dome may be named as the shape. No forecast changes. The artificial errors repeat the model's own, so an error slower than three years is not ruled out.
Result (2026-12-30, Script 48n, 200 records a case): (1) passes: 0 of 200 still records reach the real share, 0.35, with either run length. (2) FAILS: the moving records' still fits bracket the real fit, but 51 of 200 (12 months) and 44 of 200 (36 months) still records put the moving model's level as shallow as the real record's, where 5 % was allowed. (3) The dome is told apart from the same movement everywhere: the real difference, 0.35 mm, lies inside the dome's 5-95 % and outside the other's, with both run lengths.
Reading: the moving model puts the level about 0.37 m shallower than the still one even where the level is truly still, so most of the 0.57 m between the two on the real record is the method's own. By the rule the paper may say the level moves; it may NOT say that its own levels are probably too deep, only that they would be if the level moves.
Budget (spent / allowed): 1 / 1.

### SQ-31 — Does a moving balance level predict years left out of the modern record?
Status: **not supported** (registered 2026-12-30 21:55 UTC, before any run; nothing of it seen, except that the 2011-12 error shrinks when those years are part of the record, SQ-29).
Asked by / date: Martin, 2026-12-30 21:53 UTC: "we have enough of a record and hindcasts to surely be able to test the moving bounce level".
Method: the modern record, January 2011 to December 2024, in seven two-year blocks, so that the 2011-12 drought is one of them. Each block in turn is left out: the wells' coefficients and the one share are set on all the other months from January 2010 to February 2026, the models are run from 1930, and each well's mean error (model less observed) is taken over the block's months, where it has at least 18 readings. Three forms: level held still; the share of the dome's shift; the same shift at every well with its own share. SQ-30's plain fit is used. The block's error is the median over its wells of the size of the mean error.
Rule: "supported" if the moving level has the smaller block error in at least 6 of the 7 blocks (chance alone: 0.06) and a smaller median over the blocks; "in part" if only in 2011-12 or only the median; otherwise "not supported". The shares found with a block left out are reported with their range. Neighbouring blocks share weather, so this is a pattern and carries no p value.
Result (2026-12-30, Script 48n, one run): **not supported**. Better in 4 of 7 blocks; median block error 0.050 against 0.047 m (same shift at every well: 4 of 7, 0.042 m). It halves the error in the drought left out (2011-12: 0.060 against 0.121 m, closer at 35 of 39 wells) and in 2023-24 (0.023 against 0.047), and is worse in 2015-16 (0.113 against 0.064, closer at 3 of 42) and 2021-22 (0.050 against 0.024). Shares found: 0.25 to 0.40.
Reading: after the event, the gain is in dry years and the loss in wet ones, where the moving level is too high. A dome that can fall freely but spills once the slacks flood would do that; not tested.
Budget (spent / allowed): 1 / 1.

### SQ-32 — A balance level that sinks with the dome but stops rising once the slacks flood
Status: **not supported by its rule; much the best in dry years** (registered 2026-12-30 22:25 UTC, before any run).
Asked by / date: Martin, 2026-12-30 22:23 UTC: "Write down the rule ... that a level sinks with the dome but can't rise once the slacks flood, and run the test."
Seen before this was written, so NOT blind: SQ-31's blocks. The free dome shift is too high in 2015-16 (0.113 against 0.064 m) and 2021-22 (0.050 against 0.024), both wetter; the ceiling was thought of because of them. Not seen: the height of any ceiling, how many blocks a level with one does better in, and 1989-96 and 2005-09 with one.
Method: as SQ-31, with one more number. Each well's level carries k x min(shift, C): the dome's shift as before, but never above a ceiling C, in metres of the whole shift relative to its mean over the comparison window. k (0 to 1.5 by 0.05) and C (0 to 1.0 m by 0.1, and none) are the same at every well and are chosen together, as the pair with the smallest mean squared error of the runs from 1930 over the months kept. "None" is SQ-31's model, so the ceiling is used only if the kept months ask for it.
Tests:
(1) The seven two-year blocks of SQ-31, each left out of everything: a smaller block error than the still level in at least 6 of 7, and a smaller median over the blocks.
(2) 2015-16 left out: block error at most 0.01 m above the still level's; 2011-12 left out: smaller than the still level's.
(3) The past periods, with k and C set on 2010-26: 1989-96 (5 wells) median size of the mean error 0.10 m or less; 2005-09 (16 wells), which stood high, median size no more than 0.01 m above the still level's.
Description, not a test: whether the ceiling is reached in the months when more of the open wells are read at or above the ground.
Rule: all three pass: "supported", though weakly for (2). (2) and (3) pass and (1) fails: "in part". Otherwise "not supported". The marks are not moved afterwards. Fits are SQ-30's plain ones; coefficients on the kept months since 2010 for (1) and (2) and on the comparison window for (3), as SQ-29.
Result (2026-12-30 22:25 UTC, scratch/sq32, one run): **not supported by its rule**: (1) fails, 4 of 7 blocks, though the median block error is much smaller (0.029 against 0.047 m; free dome 0.050); (2) fails, 2015-16 at 0.085 against 0.064 m (free dome 0.113), while 2011-12 falls to 0.029 against 0.121; (3) passes, 1989-96 0.026 against 0.179 m, 2005-09 0.112 against 0.116. Set on 2010-26: k 0.70 and C 0.0 m, the lowest ceiling tried, so the record asks for a level that sinks below its recent average by more than SQ-29's share and does not rise above it. RMSE 0.148 still, 0.139 free, 0.133 with the ceiling. At least half the wells' shifts are at the ceiling in 94 of 194 months; in those 22 % of the wells read stand at or above the ground, against 3 % in the others.
Consequence, not tested, by a trial calculation: 2080s summer fall 0.83 m (0.66 free, 0.34 still, same calculation); 2050s 0.37 m (0.32, 0.17).
Budget (spent / allowed): 1 / 1.

### SQ-33 — Does the level that sinks but stops rising hold on data it has not seen?
Status: **supported on data not seen** (registered 2026-12-30, before any run), with the reservation below.
Asked by / date: Martin, 2026-12-30 22:41 UTC: "Are we being too strict by imposing the rule that you wrote down first, being as it has improved the model greatly?" SQ-32's verdict stands; its rule counted blocks and took no account of how large a gain or a loss was. This is a new test on data not looked at with a ceiling.
Not seen: Ranwell's seasons and the January 2018 split with a ceiling. Seen: everything in SQ-32; and with no ceiling both tests came out a little above the still level (SQ-29), so a pass by a hair says little.
Method: SQ-32's model. Ranwell: share and ceiling set on 2010-26, coefficients on the comparison window, scored as Script 44 scores its three headline pairings (own offset removed, capped at the surface) as SQ-29 did. Split: coefficients, share and ceiling all set on the fitting side of January 2018, the run started at the first reading of the other side and scored there; forward and in reverse, 43 wells.
Tests, against the level held still:
(1) Ranwell's median NSE is no more than 0.01 lower.
(2) Split, both ways: the median NSE is no more than 0.01 lower, and the root mean square error pooled over all wells and months of both directions is smaller by at least 2 %.
(3) Split, both ways: the median over the wells of the size of the mean error is no more than 0.01 m larger.
Rule: all three pass: "supported on data not seen", and Paper M may give this model beside the still one as the better guide to dry years. (1) passes and one of (2), (3) fails: "in part". Otherwise "not supported". SQ-32's free dome is reported beside it.
Result (2026-12-30, scratch/sq32/run33.py, one run): all three pass. (1) Ranwell 0.839 against 0.823 (free dome 0.840). (2) Split 0.893 and 0.861 against 0.869 and 0.821 (free 0.885, 0.838); pooled error 0.133 against 0.148 m, 10 % smaller (free 0.140). (3) Median size of the mean error 0.035 and 0.046 against 0.041 and 0.057 m. Set on each side alone: share 0.65 and 0.60, ceiling 0.0 both times.
Reservation (raised by the project's coordinator session as the run ended, added after it): the split is out of sample for the share, the ceiling's height and the coefficients, which were fitted on one side alone, but the idea of a ceiling came from 2015-16, inside the record, so that test is not blind to it. Ranwell's 1951-53 is the cleaner test; it scores the seasons and not the level, on three wells, and its gain is small.
Budget (spent / allowed): 1 / 1.

### SQ-34 — Is it the dome or a slow shared store, and does the spill belong at the well?
Status: **(A) passes, (B) and (C) fail** (registered 2026-12-30 23:05 UTC, before any run).
Asked by / date: Gemini's review of the moving-level summary, sent by Martin 2026-12-30 23:03 UTC, its suggested tests 1 to 5.
Seen before this was written: SQ-28 to SQ-33 in full, so this chooses between explanations; it is not a blind test of a moving level.
Method: SQ-32's fits, months and scores. Two new forms. STORE: no dome; the same slow store for every well, the open wells' median b1 P - b2 PET (less its mean) smoothed exponentially, scaled to the spread of the dome's mean shift over 2010-26; its half-life (6, 12, 18, 24, 36, 48 or 72 months) and one share k are chosen together. SPILL: an extra drainage at each well, bs x (height above a shallow threshold), bs fitted at the well and not negative, the threshold z below ground (0 to 0.5 m by 0.1) one number for every well; fitted with the level still and with the dome's shift (z and k together).
Tests:
(A) The dome's name: STORE's mean error over the seven left-out blocks is no more than 0.005 m above the dome's, and its pooled error over the 2018 split no more than 2 % larger. Pass: the paper calls it a slow store shared by the wells and says the dome's shape is not shown.
(B) The place of the spill: dome + SPILL has a 2015-16 error no more than 0.01 m above the still level's, a 2011-12 error no more than 0.01 m above the dome's, and a mean over the blocks no larger than the ceiling's + 0.005 m. Pass: the spill belongs at the well, and the ceiling is dropped. Fail: neither is offered as the mechanism.
Shown, no verdict: the still model's residual against the dome's anomaly (is it bent, and where); the 2015-16 overshoot of the dome form against how near the ground each well stood; the lag 1, 6 and 12 autocorrelation of the residuals; the median coefficients of each form; signed errors and wells improved.
Result (2026-12-30, scratch/sq32/run34.py, one run). (A) PASSES: STORE's mean block error 0.049 m against the dome's 0.049, pooled split error 0.140 against 0.140 m. Its half-life is 6 or 12 months, 6 being the shortest offered, so the memory is about a year or less and not of several years. (B) FAILS: dome + SPILL 2015-16 0.106 m (still 0.064, dome 0.113), 2011-12 0.051, mean 0.049 against the ceiling's 0.037; SPILL alone 0.060, 0.127 and 0.053.
Shown: the still model's residual IS bent against the dome's anomaly (monthly median over the wells): slope 0.26 below today's mean and -0.16 above, difference 0.42 (95 % 0.19 to 0.60, years resampled whole; 0.17 to 0.60 in Script 48o, whose draw is the one quoted); in the driest eighth of the months the wells stood 0.14 m below the model. The record that chose the ceiling is in it. The dome form's 2015-16 error is the same at the 32 wells that flooded (0.110 m) and the 10 that did not (0.125), rho 0.03: flooding is not shown to cause it. Autocorrelation at lags 1, 6 and 12: still 0.72, 0.13, -0.19; dome 0.69, 0.11, -0.16; ceiling 0.67, 0.11, -0.16: little of it goes. Median b3 0.18 (still), 0.29 (dome), 0.28 (ceiling); level 1.30, 0.73, 0.68 m deep: the level rises because the drainage quickens.
Budget (spent / allowed): 1 / 1.
Second part (registered 2026-12-30 23:12 UTC, before any run; Martin 23:09 UTC: "Didn't Jim recommend some new tests?", read as Gemini; the parts of its tests 1 and 3 not yet run).
(C) A ceiling at high water. The ceiling is not chosen: it is the 90th percentile of the dome's mean shift over January 2010 to February 2026, a winter high water; only the share is set. Pass: a mean over the left-out blocks no more than 0.005 m above the chosen ceiling's, and 2015-16 no more than 0.01 m above it. Then a physical high-water ceiling will do. Fail: the ceiling at the recent average is a description only. Beside it, no verdict: whether the balance level itself, moving both ways, ever reaches a well's ground or its own 95th percentile reading.
(D) No verdict: where 1989-96 and 2005-09 lie on the plot of the still model's error against the dome's anomaly, and what the two lines fitted since 2010 give for them.
Result (2026-12-30, Script 48o, one run). (C) FAILS: the high-water ceiling is 0.40 m of the whole shift; mean block error 0.048 against 0.037 m, 2015-16 0.103 against 0.085. Moving both ways, the balance level never reaches the ground, nor the well's own 95th percentile reading, at any of the 43 wells, so a physical ceiling there would never act. (D) 1989-96: observed less model -0.17 m, the lines give -0.04; 2005-09: +0.13 m, the lines give 0.00. The bend seen since 2010 does not account for either.
Budget for this part (spent / allowed): 1 / 1.

### SQ-35 — Does the depth to the wettest water table, on LiDAR heights, say which slack floors the satellite sees wet?
Status: **in part** (registered 2026-12-31, before the run).
Asked by / date: Martin, 2026-12-31 07:38 UTC ("it is useful to compare them to the Sentinel maps") and 07:39 UTC: "Well, let's run that analysis and put it in the report."
Seen before this was written: the depth maps themselves (Script 47c), and Script 01b's check that each wetted cell's switching level fits the kriged surface on surveyed heights (56 % within 0.5 m). Not seen: any score of depth against wet and never-wet cells. Not fully independent: Script 01b chose its drift partly by keeping the surface below floors the satellite never saw wet; the wells' levels and the terrain do not come from the satellite.
Data: the slack-floor cells of the Sentinel wet-area model (10 m, forest excluded), seen in at least 10 of the 43 winter scenes, within 300 m of a well used by Script 47c. A cell is "wet" if it has ever read wet floor or open water (it has a wet-floor switching level). Depth: the cell's slack floor (10th percentile of its 2 m ground) less the wettest water table on LiDAR heights.
Rivals, using the ground alone: the floor's height above the mean ground within 300 m, and its height above sea level (a flat water table).
Score: the area under the ROC curve (AUC), the chance that a wet cell lies nearer the water table than a never-wet one. Intervals: 250 m squares drawn whole, 1,000 draws.
Tests:
(A) Depth separates the two: AUC at least 0.70, its lower 95 % bound above 0.60.
(B) The water table adds to the ground: depth's AUC is above each rival's, the 95 % interval of each difference above zero.
(C) Among the wet cells, those nearer the water table are the first to wet: rank correlation of depth with the switching level at least 0.30, its interval above zero.
Rule: all three: "supported". (A) and one other: "in part". Otherwise "not supported". One run; the marks are not moved.
Shown, no verdict: the share seen wet by depth class; the same scores with the surveyed heights; how the cells with the water table above the ground compare with open water; the driest map against the cells already wet in the driest scenes.
Result (2026-12-31 07:41 UTC, Script 47d, one run): **in part**. 24,552 cells, 8,979 seen wet. (A) PASSES: AUC 0.78 (0.74 to 0.81). (B) PASSES: 0.63 for the height above the ground around and 0.59 for height above sea level; depth is better by 0.15 (0.09 to 0.20) and 0.18 (0.13 to 0.23). (C) FAILS: rank correlation with the switching level 0.25 (0.11 to 0.39), the right sign and above zero but under the mark.
Shown: the share seen wet falls with every step of depth, 68 % where the map puts the water table above the ground, 33 % at 0 to 0.5 m, 20 % at 0.5 to 1 m, 4 % at 2 to 3 m, none beyond 3 m. The surveyed heights do as well (0.78). Of the cells the map floods, 34 % have been seen as open water, 8 % of the others. Of the wet cells, 4 % lie where the map puts the water over 1 m down. Cells already wet in the driest scene have the driest water table at 0.84 m, never-wet cells at 1.61 m.
Added after the result was known (Martin, 2026-12-31 10:07 and 10:12 UTC; no verdict, the scores above do not change): the four classes on the map against the wet slack floor vetted on the 24 March 2021 imagery (D-169), a month when the median well stood 0.02 m from the wettest state. Mostly wet on the image: 78 % of the cells seen wet with the mapped water within 0.5 m, 50 % of those seen wet with it deeper, 16 % and 2 % of the never-wet cells. Of the cells wet on the image, 10 % lie where the map puts the water over 0.5 m down. The largest such patch (194 cells, 220 m from the nearest well) was 72 % wet, so the map is about 0.8 m too low there. The outlines enter neither the satellite's thresholds (D-178) nor the depth map.
Budget (spent / allowed): 1 / 1.

### SQ-36 — Does the balance level still lead on Ranwell's seasons when the model is run on Ranwell's own rain?
Status: **yes, but every score is lower** (registered 2026-12-31 AFTER a trial had shown the answer: a check, not a blind test).
Asked by / date: Martin, 2026-12-31 16:06 UTC ("why aren't we using Ranwell's rainfall records?"); 16:10 UTC: "Yes, add the Ranwell rainfall check in a short passage in Appendix D and one sentence in para 78."
Seen before this was written: the whole result, from a trial copy (`working/updates/drafts/rv15/ranwell_rain_try.py`), on the pairings and scoring of Script 44.
Data: Ranwell's monthly rain at the Parc Mawr nursery, 1950 to 1953, read off his printed bars (Ranwell 1959, Fig. 2).
Method: Script 44's pairings, coefficients, start and scoring; only the rain of 1950 to 1953 (or, for the third record, of every month before July 1991) changes. Records: the warren record; his gauge as read; his gauge scaled to the warren record's total over the 48 months; RAF Valley corrected by Llanfaglan's own ratio for each calendar month instead of one ratio.
Rule: none; the scores are shown side by side and the paper keeps the warren record whatever they say, since choosing the rain that scores best would be choosing by the answer.
Shown: medians at the three headline pairings and at the nine with open-ground wells, for the balance level, the 3.0 m floor and mean high water; his gauge against RAF Valley by year; the bars against his printed yearly totals.
Result: Script 48q (`ranwellrain_*`).
Budget (spent / allowed): 1 / 1.

### SQ-37 — How far away can a well's coefficients be borrowed from?
Status: **with the level corrected by one shared reading, up to about 1 km; raw, the shape carries but the level does not** (registered 2026-12-31 AFTER a trial had shown the answer: a description, not a blind test).
Asked by / date: Martin, 2026-12-31 16:21 UTC ("In the neighboring well analysis, shouldn't we also have an analysis by distance?"); 18:54 UTC: "Add the neighbors by distance step."
Seen before this was written: the whole result, from a trial (`working/updates/drafts/rv15/transfer_by_distance_try.py`).
Data: the 43 open-dune wells, every one a donor for every other (1,806 pairs).
Method: Script 50c's neighbour test (balance-level model fitted before 2018, run on the borrowed coefficients after it), over all donors instead of the nearest.
Rule: none; the neighbour test's own verdict (Script 50c, nearest well only) is unchanged. No p-value over pairs, which share their wells.
Shown: r2, size of the mean error and NSE by band of distance (the median donor of each well, then the median well); the sign of each well's own rank correlation with distance; the near band against the next two at the same wells.
Follow-up (Martin, 19:05 and 19:10 UTC, "let's correct the reading ..."): the borrowed balance level is moved by the difference between the two wells' depths in the first month both were read after the split; raw, corrected and own runs are scored on the months after the twelfth shared one. Seen before it was added: `transfer_readings_try.py` (the correction works) and `transfer_ground_try.py` (correcting by ground height does not). The forest wells' nearest donors are run too.
Result: Script 48r (`transferdist_*`). Nearest donor, median miss own / raw / corrected: open dune 0.05 / 0.08 / 0.06 m (nearer at 26 of 43), coastal forest 0.01 / 0.59 / 0.04 m (5 of 5), main forest 0.13 / 0.20 / 0.16 m (5 of 10).
Budget (spent / allowed): 2 / 2.

### SQ-38 — How does the balance-level model do at the wells in and beside the felled block?
Status: **as in the main forest: it follows the record, but the level is placed at one of the five** (registered 2026-12-31 AFTER a trial had shown the answer: a description, not a blind test).
Asked by / date: Martin, 2026-12-31 19:11 UTC (the FE wells and LIS1 in the forest section); 19:14 UTC, on adding them to the record chart "as well".
Seen before this was written: `working/updates/drafts/rv15/fe_lis_try.py`.
Data: FE1 to FE4 and LIS1, first read July 2015 to November 2017, on the comparison window.
Method: Script 03's window fit and free run; then each half of the window (January 2022) fitted and run over the other, with WMC3, the main forest and the open dune the same way.
Rule: none.
Result: Script 48s (`felledblock_*`).
Budget (spent / allowed): 1 / 1.

### SQ-39 — Do the models, fixed at February 2026, forecast the readings taken since?
Status: **all three marks met; it does not separate the drainage models** (planned 2026-12-31 19:30 UTC, before any reading after February 2026 was read for it; run 19:54 UTC).
Asked by / date: Martin, 2026-12-31 19:14 UTC ("Do we bring in a year post February 2026 into analysis?"); 19:16 UTC, card, "Yes, on the ten months now".
Seen before this was written: no reading after March 2026. The March 2026 readings are in `data/flood_calibration_levels.csv` (D-166), which calibrates a flood map; no model has used them, and their scores have not been looked at.
Data: Martin's rounds of March to December 2026 at the 43 open-dune wells (main), and at the forest and felled-block wells (reported, no mark). They stay out of the pipeline's inputs: every fit still ends at February 2026.
Method: each well's coefficients as the paper has them (comparison window, January 2018 to February 2026), started from the February 2026 reading and run freely on the weather to December 2026. Rain: the record's own rule after December 2025, RAF Valley's months times the site factor. PET: Thornthwaite, heat index as recorded. Models: balance level; fixed floor at 3.0 m and at mean high water; the TLM. Rulers: each well's calendar-month mean over 2018 to 2025, and its reading in the same month of 2025.
Scored: the months read; dry, flooded and filled months are left out; a well needs 6 of the 10. Per well: root-mean-square error, mean error, and the error at the lowest reading of the year.
Marks, all on the balance-level model's median over the open-dune wells:
  1. its RMSE is smaller than both rulers';
  2. its mean error lies within the range the same model gives over March to December of 2018 to 2025, started each February on coefficients fitted before 2018 (range computed and written down before the readings are opened);
  3. its RMSE is no worse than the fixed floor's at 3.0 m by more than 0.03 m.
Reading: all three, the forecast is supported for one year's weather; the first fails, it is not; the second or third alone fails, said so and not explained away. One year is one kind of weather: no result here bears on a changed climate.
Result: Script 48t (`forecast26_*`), March to November, 39 wells. Median RMSE 0.109 m, against 0.264 (calendar-month mean) and 0.336 (same month of 2025); mean error +0.023 m, inside -0.13 to +0.11; floor at 3.0 m 0.098, at mean high water 0.110, TLM 0.138. In November the model stood 0.22 m too high. Added after the scores (Martin, 20:03 UTC, "They were dry."): in 10 of 13 dry months at D7, NW3 and NW6 the forecast lay at or below the depth the well had gone dry at before; the usual level in none. D25, also blank, is blocked (Martin, 20:10 UTC).
Budget (spent / allowed): 1 / 1. The full year (January and February 2027) may be added once, with the same marks.
Added 2026-12-31 19:50 UTC, before the readings were opened: (a) RAF Valley has published to November 2026, so March to November is scored, nine months, and a well needs six of them; the range of mark 2 is taken over the same nine months. (b) The two learnt models of SQ-40 are run beside these. Their forecasts, and these models', are written to a file before the readings are read. (c) The readings come from Martin's workbook `Newborough_well_records.ods` on Drive, the copy saved on 31 December 2026.

Forecasts written 19:51 UTC on 2026-12-31, before the readings were opened: `48t_01_forecasts.csv` (sha256 260dba213c5fbac5) and `48u_02_forecasts_2026.csv` (sha256 f081ba078314e71a). Range of mark 2 at that time: -0.13 to +0.11 m.

### SQ-40 — Does a model learnt from the data forecast better than the fitted-level model?
Status: **not shown to beat it: mark 1 failed, marks 2 and 3 met, by both models** (planned 2026-12-31 19:47 UTC, run 19:50 and, on the readings, 19:54 UTC).
Asked by / date: Martin, 2026-12-31 19:38 UTC ("could claude come up with a machine learnt model which can beat the models described?"); 19:44 UTC, "Yes, test it properly and write it up as a section."
Seen before this was written: a quick look at eight kinds of learnt model on the 43 open-dune wells (`working/updates/drafts/rv15/ml/`): both ways across January 2018, from 24 months of record, over 1989-96 (5 wells) and over 2005-09 (16 wells). Those tests chose the two models below, so they are reported and carry no mark.
Not seen: any learnt model on Ranwell's seasons of 1951-53, on the forest wells, or on the readings since February 2026.
Models, both driven by weather alone:
  L, lagged-weather regression: at each well, ridge regression of the level on the month's and the previous month's rain and PET, on their exponentially weighted means with half-lives of 1, 2, 4, 8, 16 and 32 months, and on the season (sine and cosine). One penalty for all wells, from 3, 10, 30, 100, 300, chosen by leaving out two-year blocks inside the fitting years (one-year blocks where the record is under five years).
  T, the average of the fitted-level model's run and extremely randomized trees (200 trees, no leaf under 5 readings) fitted to all the wells of the group at once, on the same weather and on each well's mean, standard deviation and tenth percentile in the fitting years.
Marks, each model against the fitted-level model on the same months:
  1. March to November 2026, 43 open-dune wells: median root-mean-square error at least 10 % smaller, and smaller at two-thirds of the wells or more. (The fitted-level run starts from the February 2026 reading; the learnt models are given no starting level.)
  2. Ranwell's seasons of 1951-53, the pairings with open-ground wells, scored as Script 44 scores them: median NSE no more than 0.02 lower.
  3. The ten main-forest wells, each side of January 2018 forecast from the other: the mean of the two median NSEs no lower.
Reading: a learnt model beats the fitted-level model only if it meets all three. Mark 1 alone: better in the present climate, not shown elsewhere. Mark 1 failed: not shown to beat it. The coastal forest wells and the retrospective tests are reported without a mark.
Not tested: a changed climate. Trees cannot give a level outside those they were fitted to, so T has no projection to offer.
Added 2026-12-31 20:00 UTC, after the marks were scored (Martin, 19:53 UTC, "We need to be able to predict the future, though."): L is linear, so it can be run on the paper's 2050s and 2080s climates. Its sustained summer change is set beside the fitted-level model's at the open-dune wells, with every penalty in the list. A check of the method goes with it: L is also fitted to the fitted-level model's own run, whose projected change is known, to show how much of a known fall it recovers. A comparison, no mark: neither figure can be tested yet.
Result: Script 48u (`learnt_*`). 2026: L 0.112 m, nearer at 18 of 39 wells; T 0.104 m, 26 of 39; fitted level 0.109. Ranwell, 9 pairings: 0.84, 0.79, against 0.74. Main forest forward / reverse: L 0.65 / 0.79, T 0.77 / 0.65, against 0.72 / 0.50. Projection, 2080s summer: L 0.59 m, against 0.35; trained on the fitted-level run L returns 0.87 for a known 0.35 (rain 0.06 for 0.06, PET 0.82 for 0.29), so its projection is not evidence.
Budget (spent / allowed): 1 / 1.

### SQ-41 — Does a fitted level that moves explain the 1989-96 error under the forest?
Status: **mark 1 not met; mark 2 met, by a hair at WMC3** (planned 2027-01-01 13:35 UTC, run once the same hour).
Asked by / date: Martin, 2027-01-01 13:24 UTC, on WMC3 and NW11 doing better with a floor at mean high water ("Maybe that indicates the effects" of the forest); 13:28 UTC, "Yes, please run that test."
Seen before this was written: the still level's error year by year at the nine wells (too high by 0.15 m in 1989 and 1.00 m in 1993 at NW11; 0.18 and 0.60 m at WMC3; the same pattern, smaller, at the open wells), and the moving forms' results at the five open wells (SQ-29, SQ-32: typical error 0.18 m still, 0.08 and 0.03 m moving). So the build-up is known; what the moving forms do to it at the forest wells is not.
Wells: NW11 and WMC3 (under trees in 1989-96) carry the marks. The five open-dune wells are the comparison. NW13 (open, 57 m from the forest) and NW9 (open then, trees now) are reported.
Forms: the level held still; moving with the dome (Script 48m); sinking with the dome without rising above its recent average (Script 48n). The share and the ceiling are those set on the 43 open-dune wells on 2010-26 (0.35; 0.70 and 0). Nothing is set on a forest well but its own four coefficients: 2018-26, and for WMC3 2010-17, before it was felled.
Measure: the build-up, the mean error over 1992-94 less the mean error over 1989-90, read months only.
Marks:
  1. Movement explains it: the build-up is at least halved at both NW11 and WMC3, in both moving forms.
  2. Something is left that the open dune does not have: what remains at both NW11 and WMC3 is larger than at every one of the five open wells, in both moving forms.
Reading: 1 met and 2 not: slow movement is enough, and no forest effect is shown. 2 met: an extra is left under the trees; it may be the trees, but two wells cannot show that it is. Neither met, or the forms disagree: not resolved.
Limits: NW11 and WMC3 were often read at or near the bottom of the dipwell, so their errors are lower limits. The dome is a line from the lake to the shore; a forest well's place on it is by its distances to both, and the line knows nothing of the bedrock ridge.
Reported, no mark: the mean error and NSE of each run; the same at NW11 and NW9 over 2005-09, where the still level was already right at NW11; every well fitted on 2010-17 as well.
Result: Script 48v (`forestlevel_*`). Build-up still / with the dome / sinking: NW11 0.66 / 0.56 / 0.52 m, WMC3 0.37 / 0.32 / 0.28 m; the moving forms remove 14 to 24 %, not half. The five open wells keep at most 0.31 / 0.28 m (NW3), so NW11 is clear of them and WMC3 only by about 0.01 m; with the level still WMC3's build-up (0.37) is smaller than NW3's (0.40). NW13, in the open, keeps as much as NW11 (0.54 / 0.51 m), so what is left is not shown to belong to the trees overhead. 2005-09 is unchanged at NW11 (-0.04 m, NSE 0.89). The chart was redrawn after the run; no number changed.
Budget (spent / allowed): 1 / 1.

### SQ-42 — What would the weather alone have done to the open dune while the forest grew up?
Status: **described, no mark** (2027-01-01).
Asked by / date: Martin, 2027-01-01 13:53 UTC, that on the rainfall record alone the forest "might have appeared to people" to be draining the water table from about 1955 to 1980 or the 1990s; 13:58 UTC, "make it a pipeline step".
Seen before this was written: the same run at four wells (NW3 to NW6): five-year means of 0.29 m below ground in 1957-61 and 0.74 m in 1972-76. So this is a description and not a test, and it has no mark.
Method: the fitted-level model at the 43 open-dune wells, 2018-26 fits, run from December 1930; between 1951 and 1996 the shallowest mean of five calendar years and the deepest that follows it.
Result: Script 48w (`weatherlevel_*`). 0.36 m below ground in 1957-61, 0.79 m in 1972-76: a fall of 0.43 m (0.18 to 1.06 m over the wells) in fifteen years with no trees in the model; rain less PET 523 and 265 mm a year. The 1980s recovered to 0.58 m, 1990-97 stood at 0.76 m.
Limits: no readings between 1953 and 1989 to check it; rain before July 1991 is RAF Valley's, scaled. It does not show that the forest had no effect.

### SQ-43 — Do the drainage models beat a levelled TLM, and the usual level for the month?
Status: **described, no mark** (2027-01-01).
Asked by / date: Martin, 2027-01-01 14:02 UTC, whether a better score would be "comparing the errors of both models to the TLM, but the TLM set so that it's constant is level across from 1930 through to February 2026"; 14:06 UTC, agreed, the NSE staying the main score.
Seen before this was written: a quick look at the same runs, with the same ordering. So this is a description and not a test, and it has no mark.
Method: one less the ratio of mean square errors, model over yardstick, on the same readings. Yardsticks: the TLM with its constant set so that the run ends where it begins over the climate record, and the well's mean level for the calendar month over the comparison window. Tests 1989-96 (5 open wells), 2005-09 (16), 2010-17 (43); 2018-26 fits run from December 1930.
Result: Script 48x (`benchmark_*`). Both drainage models are nearer the readings than the levelled TLM at every well in every test. Against the usual level the fitted level scores a median 0.58, 0.58 and 0.70 and is nearer at every well.
Limits: the levelled TLM wanders, so beating it is weak evidence.

### SQ-44 — How firm is the first split of the cluster tree?
Status: **described, no mark** (2027-01-01).
Asked by / date: Martin, 2027-01-01 14:25 UTC (card): keep the same groups, and reword the text that reads the first split as east against west.
Seen before this was written: a quick look with 300 redrawn trees (174 east-west, 98 forest first, 28 other, at a tolerance of 8 wells). So this is a description and not a test, and it has no mark.
Method: Script 02's clustering frame redrawn on 12-month blocks (1,000 times), and with each month and each well left out; each first split named for the nearer of the Main Forest against the rest and C1 with C2 against the rest, on the published groups.
Result: Script 31c (`treeorder_*`). Blocks: nearer east-west in 663 of 1,000, forest first in 337. One month left out: forest first in 130 of 194. The height ratio picks two clusters in 486 block trees, three in 283, four in 177.
Limits: how settled the order of the splits is, not whether the groups are real.

### SQ-45 — Can two years of readings predict a well's mean spring level?
Status: **not supported as set** (2027-01-01): near enough, but no nearer than the two springs themselves. Registered before the first run of Script 48y.
Asked by / date: Martin, NRG coordinator thread, 2027-01-01 17:55 UTC: the dune managers' handbook makes the nine-year mean spring level (MSL9, March to May) the key measure for the ecology of the slacks, and "should we do an analysis to see if we can predict that"; 17:59 UTC: "register the MSL9 question and make it a pipeline step, and keep it out of paper M".
Seen before this was written: a quick look at the January 2018 split on about eight years of record (spring_level_try.py): the fitted level's mean over 7 or 8 springs was out by a median 0.05 m forward and 0.07 m in reverse, the past mean by 0.10 m. So the eight-year fits are a description. The fits on 24 months had not been looked at, and they decide.
Deciding test: the 43 open-dune wells. The fitted-level model is fitted on the 24 months before January 2018 and run freely over 2018 to 2026, and fitted on the 24 months from January 2018 and run over 2010 to 2017. At each well, the mean spring level over the run's springs (at least 7 springs, the handbook window's own completeness rule; each spring all three months read) against the readings.
Yardstick: the mean spring level of the same 24 months, which is what a manager with two years of readings would otherwise assume.
Rule: **predictable** if, in both directions, (1) at least 90 % of the wells are within 0.175 m, half the gap between the handbook's two slack communities (SD15b 0.13 m, SD16 0.48 m below ground), and (2) the median error is at least 20 % smaller than the yardstick's. One direction only: partly. Neither: no.
Beside it, no mark: the fits on eight years; the fixed floor at Paper M's depth and the TLM; the error of a single spring; the lowest level of April to November; the springs of 1989-96 and 2005-09.
Limits: the runs use the weather that was measured, so the forecast of the weather is not tested; 7 or 8 springs, not nine; open dune only; a level, not the vegetation.
Budget: 1 run. No follow-up without Martin. (A first start stopped before any 24-month fit was made: 24 readings give 23 monthly changes, one short of the least a fit accepts. The fits are on 24 monthly changes.)
Result: Script 48y (`spring_*`). Mark 1 passed both ways: 41 of 42 wells forward and 39 of 41 in reverse within 0.175 m; median error 0.045 and 0.056 m. Mark 2 failed both ways: the mean of the 24 months' own springs was 0.038 and 0.047 m out. So the model adds nothing to the long-term mean spring level within a steady climate. Beside it: fitted on eight years it was 0.046 and 0.072 m out, against 0.100 and 0.108 m for those years' own mean; in 1989-96 (5 wells) 0.22 against 0.27 m, in 2005-09 (15 wells, 3 springs) 0.14 against 0.17 m; one spring at a time it was 0.12 and 0.14 m out.

### SQ-46 — Does the fitted level's ceiling matter in a drier climate?
Status: **described, no mark** (2027-01-01).
Asked by / date: Martin, NRG coordinator thread, 2027-01-01 21:19 UTC: "does the ceiling of the floor matter in 2080 when the water table is going to fall then?"; 21:20 UTC: the water table stood higher in 2000; 21:22 UTC, yes to the wording and the step.
Seen before this was written: a quick look with the same answer (ceiling_2080s_try.py). So this is a description and not a test, and it has no mark.
Method: Script 48n's second moving form as it stands (share 0.70, ceiling the level's mean over 2018-26). The well-months since January 2010 spent at the ceiling, now and with the UKCP18 factors; the summer fall with the ceiling raised or taken away, the share kept.
Result: Script 48z (`ceilahead_*`). At the ceiling 49 % of well-months now, 12 % in the 2050s, 0.7 % in the 2080s. The 2080s fall is 0.83 m as set, 0.90 m with the ceiling 0.2 m higher and 0.95 m with none. The modelled dome peaked at 0.84 m in December 2000, against 0.74 m at most since 2010; no well was read in 1997-2004.
Limits: the form as given; it is exploratory, and nothing here tests it.

### SQ-47 — Did the fitted level stand lower in 1989-96 and higher in 2005-09?
Status: **described, no mark** (2027-01-01).
Asked by / date: Martin, NRG coordinator thread, 2027-01-01 21:33 UTC: "the object is to see if we can detect shifts big enough to predict the falls in the 2080s. So let's look back at the 2005-09 period"; 21:35 UTC, yes to the step and a paragraph.
Seen before this was written: a quick look with the same answer (level_track_0509_try.py). So this is a description and not a test, and it has no mark.
Method: coefficients fitted on 2010-26 and held; each period's mean unexplained monthly change over beta_3 is the shift of the level; 1,000 invented records with a still level for each of two run lengths of error (12 and 36 months) give what errors alone can show.
Result: Script 57 (`levelperiod_*`). 1989-96: -0.17 m, median of 5 wells (still level -0.11 to +0.09), rainfall less PET 276 mm a year against 362 since 2010; NW3, NW4 and NW6 moved, NW5 and WMC2 did not. 2005-09: +0.11 m, 16 wells (still level -0.12 to +0.12). No later period stands outside its band. Scaled to the 2080s (134 mm a year) the 1989-96 shift is -0.44 m, and the summer fall 0.78 m.
Limits: five wells, the same five and readings as Script 48m's 1989-96 check, so not independent of it; the rain before July 1991 is Valley's, corrected; the 2080s step is a straight line far outside the record; wells' datum offsets for 1989-96 are at most 0.06 m, and WMC2's is not known.

### SQ-48 — Do the wells near Llyn Rhos-Ddu stand above the lake, and does the divide to its south move?
Status: **described, no mark** (2027-01-02).
Asked by / date: Martin, Paper 1 editor chat, 2027-01-02: "Tell the coordinator to build a comparison step and push when ready". For Paper 1's lake paragraph.
Seen before this was written: most of the head comparison, in SQ-16 and SQ-17 (Script 48e) and in the paragraph Martin drafted. So this is a description and not a test, and it has no mark.
Method: every well within 750 m of the gauge, whatever its cluster, against the gauge in the same month; on Script 01b's wet, mean and dry maps, the first crest on lines from the gauge, every 10 degrees across the bearings the wells span, and on Script 48e's line.
Result: Script 58 (`lakegauge_*`). Ten wells, not six: the six lake-edge wells and L7, D7, D10 and CEH28. Nine stood above the lake in every month of November 2010 to February 2026, by 0.25 m at the least (CEH25). CEH6, 114 m off, stood below it in eight of 184 months, all in June to September, by at most 0.09 m. The divide stands 3.2, 2.6 and 2.1 m above the lake on Script 48e's line (wet, mean, dry), and at its lowest bearing 2.2, 1.5 and 1.0 m. Its place hardly changes: on the eight bearings it moves between 20 m away from the lake and 30 m towards it from the mean state to the dry, and is nearer on one. On Script 48e's line the crest is flat, so its 80 m is not a measured move.
Limits: the maps are interpolated from the same wells; 30 m is within what they can place; no well stands north or east of the lake; monthly readings; the wells were read in 153 to 184 of the 184 months.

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
