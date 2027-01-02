# Canopy interception treatment in the SSM water balance

> **Notation (2026-12-08, D-365, T-234).** This note was written before D-365. A bare *I* here
> means canopy interception, which every document now writes Pᵢ. The text is kept as written
> (Martin, 2026-12-08), and `symbol_check` does not sweep this file.

> **Provenance.** First written 2026-04-25 and held in the project's Drive store
> rather than the repository, which is why `config.py` and `DECISION_LOG.md`
> D-022 both pointed at a filename that did not exist here. Recovered and
> extended 2026-08-25. The April text is preserved below wherever it still holds;
> §4–§8 are new, and §3 corrects a description that the code has since outgrown.
>
> The April document already stated the rule that §5 records being broken in
> August. That is the argument for keeping this file *in* the repository.

## 1. Context

The Newborough Warren SSM (state-space model) represents the monthly water table
response as

```
Δh(t) = β₁·P(t−1) − β₂·PET(t) − β₃·|h(t−1)|
```

where P is **gross** rainfall (mm), PET is potential evapotranspiration
(Thornthwaite, mm), and h is water table depth below pipe top (m).

Corsican pine plantation covers C4 (Main Forest) and the Western Dune's forest
wells, C3f (the cluster C5, Coastal Forest, until D-348). Freeman (2008) measured canopy interception at 24 % of incident
rainfall at the Newborough site.

| | | |
|---|---|---|
| `FOREST_INTERCEPTION` | 0.24 | Freeman (2008), throughfall gauge in the coastal forest (C3f's wells; "C5" before D-348), Corsican pine |
| `FOREST_CIDS` | (4, 5) | the groups carrying that canopy: 4 = C4, 5 = C3f (D-348; group 5 was the cluster C5 until then) |
| `BROADLEAF_INTERCEPTION` | 0.15 | Komatsu et al. (2011), deciduous annual mean |

0.24 is a site measurement under one canopy density in one stand, not a generic
pine value. Its uncertainty is not propagated downstream; Methods Supplement
§S.12 records that omission and judges the Sy range itself the dominant term.

## 2. How interception enters the SSM

Thornthwaite PET quantifies the **total atmospheric energy available for
evaporation**. It does not distinguish between

- water evaporated from intercepted rainfall on leaf surfaces,
- transpiration through stomata, or
- direct evaporation from the soil / water table surface.

All three consume the same atmospheric energy budget. PET is the total demand;
the question is how that demand is **partitioned** at the land surface.

Under forest canopy, 24 % of incident rainfall is intercepted and re-evaporated,
consuming part of the available PET energy. The remainder drives transpiration
and direct evaporation from the water table.

**Critically: interception is not additive to PET.** It is a partition of the
same energy budget (D-365 (2): Pᵢ + AET ≤ PET). In the fitted SSM it reduces the
**recharge**, and PET is unaffected. The SSM was fitted on gross rainfall and
above-canopy Thornthwaite PET — Script 03 reads `"P": climate["P_m"]` and no
interception term appears anywhere in it — so the fit takes the interception loss
as a smaller rainfall response: the fitted β₁ at a forest group is smaller
(C3f's β₁ is 0.751 of C3o's, against 1 − F = 0.76), and that is where the loss
sits (D-349 (3)). Rain that the canopy catches never reaches the water table.

> **Amended 2026-12-04** (J-49; Martin, q-2026-12-04-interception-A: "Code is right:
> use the proposed MS sentence, and fix the same reasoning in … INTERCEPTION_TREATMENT §2").
> Until this date the paragraph above said that the β₂ coefficient at a forest cluster
> "*implicitly includes* the interception effect", so that "the fitted β₂ at a forest
> cluster therefore reflects interception re-evaporation **plus** sub-canopy
> evapotranspiration". D-349 (3) (2026-11-27) and D-365 (2) (2026-12-03) withdrew that
> reasoning: interception is not inside the evaporation term of a gross-rain fit. The
> arithmetic that §3 and §5 draw from §2 is unchanged, because both reasonings agree that
> the loss is already in the fitted coefficients and that subtracting it from rainfall
> again counts it twice.

That is D-022 in full. What the decision does not say — and what the rest of
this document exists to supply — is *which* PET, in *which* equation. Two places
in the project invoke "double-counting" to justify opposite arithmetic: Script
16's header reduces PET by I, Methods Supplement §S.12 says PET must not be
reduced. Both are right about their own equation.

## 3. The rule

> **Interception is subtracted from rainfall exactly once, and only where the
> term it would modify was not itself fitted on gross rainfall.**

The test at any new call site is one question: *does the coefficient I am about
to multiply already know about the canopy?* If Script 03 fitted it, it does.

## 4. The four arithmetics

### (a) The fitted-coefficient world — do **not** reduce P

Any use of a fitted β on a **level** — a mean, an annual field, a map of the
modelled state — must use gross P̄. The canopy is inside the coefficient: it is
why C4 and C3f return β₁ of 2.465 and 2.336 against 3.114–3.777 in the open
dune (03_03_cluster_mechanistic_coefficients.csv; values updated 2026-12-04, D-348).
Writing `β₁·P̄·(1 − I)` at a forest well subtracts the canopy a second time.

### (b) Scenario differences — reduce P on both sides; the level cancels

Scripts 19, 21, 09b, 09d, 19b and `utils/scraping_common.py` set
`P_eff = P·(1 − I)` at the baseline, which looks like exactly the error above.
It is not, because none of them report the level. `monthly_perturbation()`
computes

```
Δh_shift(m) = β₁·(P_scen(m) − P_base(m)) − (β₂_scen(m) − β₂_base)·PET(m)
```

— a difference. The spurious `β₁·I·P̄` sits in `P_base` and in every scenario
that retains a canopy, so it cancels. Where the scenario removes the canopy
(`P_cf = monthly_P`, gross), the difference *is* `β₁·I·P̄`, which is the
clearfell recharge gain and the thing being measured.

The same term is the defect in (a) and the signal in (b). **Levels no,
differences yes.**

> **Correction, 2026-10-03 (D-238).** The cancellation above holds when the
> rainfall is the same in both runs. When a scenario also SCALES the rainfall
> (UKCP18), writing `P_scen = sP·P·(1 − I)` multiplies the rainfall *change* by
> `(1 − I)`, and that does not cancel: it subtracts the canopy a second time from
> a coefficient fitted on gross rainfall. Scripts 19 and `utils/scraping_common.py`
> did this on their climate rows until D-238; see §10.

### (c) The WTF estimator — reduce P, leave PET gross

Scripts 17 and 18 estimate specific yield from rising-limb events,
`Sy = R / Δh`, where R is the water that actually arrived at the water table:

```python
df["net_R_forest_corr"] = df["P_m"] * (1 - FOREST_INTERCEPTION) - df["PET"]
```

No β is involved, so nothing here knows about the canopy and the correction must
be explicit. Uncorrected, the method attributes intercepted rainfall to recharge
and inflates apparent Sy: raw forest medians (C4 0.382, C3f 0.401) sit in the
upper part of the open-dune range (C1 0.231 to C3o 0.402; C3f at its top), and
correction lowers them to C4 0.289 and C3f 0.359, either side of C2 (0.327) and
below C3o (0.402).

> **Amended 2026-12-27** (changelog 2026-12-27o; Martin's card "Apply A–D as drafted",
> after the D-387 full run). Until this date the paragraph above said the raw forest
> medians "sit at or above the open-dune range and fall inside it once corrected". At
> the D-387 run neither raw median is above the range (open dune 0.207–0.369, from
> `17_wtf_01_sy_estimates.csv`), so the claim was restated; the values are unchanged.

**PET stays gross.** §S.12 gives the reason: Thornthwaite PET is an energy-based
atmospheric demand computed from temperature and daylength, independent of land
cover. Reducing it too would restore the gross value —
`(P − I) − (PET − I) = P − PET` — and assert the canopy has no effect on
recharge at all.

There is a second reason, and it is why §2's energy identity cannot simply be
applied here. `PET − I` is an **annual-mean** statement. At monthly resolution
over the RAF Valley record it fails outright:

| | Dec | Jan | Feb | Nov |
|---|---|---|---|---|
| PET (mm) | 18.8 | 16.9 | 18.3 | 26.8 |
| I = 0.24·P (mm) | 23.0 | 20.4 | 14.4 | 24.0 |

In December and January the identity returns a **negative** residual demand, and
in the shoulder months it leaves under 4 mm. This is the classic wet-canopy
result — evaporation from a wetted canopy is advection-driven and routinely
exceeds the Penman-family demand of the same period, let alone the Thornthwaite
estimate. The partition is a closure statement about the year, not an operation
available month by month. Scripts 17 and 18 work month by month.

**Two further points, recovered from `wtf_interception_methodology.md`
(2026-04-17) and still current.**

*The accounting has a citation.* Treating intercepted water as a
**pre-infiltration loss** rather than a component of ET follows Healy and Cook
(2002, §3.2). The 0.24·P term is water that never reached the ground and could
never have infiltrated, so it leaves the input side; the PET term on the loss
side goes on describing demand imposed on whatever water *did* reach the soil.
The two terms describe different water and must not be netted against each
other. Reducing P by interception **and** reducing PET by the evaporation of
that same intercepted water would remove the same quantity from both sides —
and that, precisely, is the double-counting to avoid.

*The correction does not simply lower Sy — it changes which events qualify.*
Event-wise, reducing the numerator lowers every individual estimate. But the
event pool is filtered to 0.01 < Sy < 0.50 on plausibility grounds, and under
gross rainfall a forest month with strongly suppressed Δh returns an
implausibly high Sy and is thrown out. The correction pulls those months back
inside the filter. So the corrected pool is *larger* than the uncorrected one —
today 47 events against 31 at C4, 32 against 16 at C3f — and the median moves by
a competition between two effects: downward from the smaller numerator, upward
from the recovered events. In April the recovery won at C4 (0.215 → 0.227);
under the current partition the numerator wins (0.382 → 0.289). Both are the
same mechanism. Which way it resolves depends on how many events sit near the
0.50 clip, which is exactly why C3f — where a majority of rising limbs are
clip-constrained — is reported as only weakly corroborative.

> **Note, 2026-12-04 (D-348).** The Sy figures and event counts in this subsection were measured on the
> k = 5 partition of August 2026, where C5 was the Coastal Forest cluster. Under D-348 those wells are
> C3f, group 5. The values are not recomputed here; the current ones are in `17_wtf_01_sy_estimates.csv`.
>
> **Note, 2026-12-05 (J-51; J-50 FINDINGS §50, the coordinator's card).** The subsection's Sy medians and event counts
> are now the current ones from `17_wtf_01_sy_estimates.csv` (D-348 partition, `Sy_event_median` and `Sy_event_n`,
> uncorrected and corrected rows): C4 0.321 → 0.329 raw (0.256 corrected, unchanged); the former C5 is C3f, 0.364 →
> 0.365 raw and 0.316 → 0.326 corrected; events 63/51 → 52/42 at C4 and 51/36 → 40/27 at C3f. The April figures
> (0.215 → 0.227) are a dated measurement and are left as they were.
>
> **Note, 2026-12-19 (D-378, one-month dry spells).** Re-read from `17_wtf_01_sy_estimates.csv` after the D-378
> record change: C4 0.329 → 0.339 raw and 0.256 → 0.261 corrected (events 52/42 → 53/42); C3f 0.365 → 0.364 raw,
> 0.326 corrected unchanged (events 40/27 → 40/28). The subsection's figures above are these.
>
> **Note, 2026-12-27 (D-387, one-month dry spells filled; changelog 2026-12-27n).** Re-read from
> `17_wtf_01_sy_estimates.csv` after the D-387 full run: C4 0.339 → 0.318 raw and 0.261 → 0.260 corrected (events
> 53/42 → 51/39); C3f unchanged (0.364 raw, 0.326 corrected, events 40/28). The subsection's figures above are these.
> **For Martin:** C4's raw median, 0.318, now lies inside the open-dune range (C1 0.207, C2 0.251, C3o 0.369), so
> "at or above the open-dune range" holds for C3f but no longer for C4; the sentence is left as written.
>
> **Note, 2026-12-30 (D-394, the warren's own rain record; changelog 2026-12-30b).** Re-read from
> `17_wtf_01_sy_estimates.csv` after the full run on the new rain: C4 0.318 → 0.382 raw and 0.260 → 0.289 corrected
> (events 51/39 → 47/31); C3f 0.364 → 0.401 raw and 0.326 → 0.359 corrected (events 40/28 → 32/16); open dune C1 0.231,
> C2 0.327, C3o 0.402. The subsection's figures above are these. Its reading is unchanged.

### (d) The Script 16 figure — two panels, two different treatments

This is where the April text has been overtaken, and the difference matters
because the two panels of one figure do different things.

**Panel (a), head-space decomposition (m/month).** As coded today: the recharge
bar is `β₁·P̄` on **gross** rainfall, and the loss bar is `β₂·PET̄` stacked with
`β₃·h̄_disp`. There is no interception band. This is case (a) above, correctly
applied.

> *April 2026, superseded.* The panel then drew interception as a **visual
> partition** of the `β₂·PET̄` band — losses stacked as drainage `β₃·|h̄|`,
> remaining atmospheric draw `β₂·PET̄ − 0.24·P̄`, and canopy interception
> `0.24·P̄` on top, with the total unchanged at `β₂·PET̄ + β₃·|h̄|`. It changed
> neither the totals, the residual, nor the bar heights; it made visible how much
> of the forest atmospheric draw was attributable to the canopy. The band is gone
> from panel (a) in the current code — `C_INTCP` now appears only in panel (b) —
> but the construction is recorded here because figures drawn before the change
> carry it, and because it is the clearest statement of what "partition, not
> addition" means when drawn rather than written.

**Panel (b), volumetric balance (mm/yr).** Interception is entered explicitly and
appears on **both** bars: it reduces the rainfall input to `P_net = P − I`, and
appears again as a loss, accounting for canopy water returning to the atmosphere
without reaching the water table. The two appearances are identical and cancel in
the net surplus. The ET/drainage split is then applied to `P_net`:

```python
et_mid    = P_net * (1 - df_mid)
drain_mid = P_net * df_mid
```

So interception is subtracted once, from the input, and the balance closes.

## 5. The trap, sprung

Between v1.34.0 and v1.35.0 the residual field in `20_spatial_figures.py`
applied `β₁·P̄·(1 − FOREST_INTERCEPTION)` at forest wells — case (a) treated as
case (c). At C4, β₁ = 2.476, so the spurious addition is `β₁·I·P̄` ≈ 0.59·P̄:
of order 44 mm/month of head at the site mean rainfall, **larger than the entire
forest-versus-open contrast the figure was drawn to display.** The figure was
legible, plausible, and wrong by more than its own signal.

The rule it broke had been written down sixteen months earlier, in §2 of this
document — which was sitting in Drive, outside the repository, unread by anyone
working in the code. The fix is recorded as DEFECT D1 at
`src/20_spatial_figures.py:549`, and the guard is a comment rather than an
assertion because there is no mechanical test: both arithmetics run, both produce
a field, and only the physics distinguishes them.

## 6. Every consumer

| script | what it does with I | case |
|---|---|---|
| 03 state-space model | nothing — fits on gross P | — |
| 07 spatial coefficients | nothing — consumes fitted β | (a) |
| 16 water balance | panel (a) gross; panel (b) `P_net = P − I`, split on `P_net` | (a), (d) |
| 17 WTF Sy | `R_eff = (1−I)·P − PET`, Approaches B and C | (c) |
| 18 WTF spatial | same correction, per well, C4/C3f | (c) |
| 19 spatial scenarios | `sI_c4`/`sI_c5` sliders; baseline `P(1−I)` | (b) |
| 19b scraping simulator | passes I to the browser model | (b) |
| 20 spatial figures | **gross P̄ in the residual field**; broadleaf drawdown scaling | (a), §7 |
| 21 forestry scenarios | `P_base`, `P_thin` (I/2), `P_bl` | (b) |
| 09b scraping propagation | `p_eff = P(1−I)` if forest | (b) |
| 09d scenario comparison | pine / thinning / broadleaf variants | (b) |
| 24b residual climatology | tests whether I is over-estimated | diagnostic |
| `utils/scraping_common.py` | shared scenario engine | (b) |

## 7. The broadleaf variant

The 2005→2025 driver-change map needs a drawdown for the restocked broadleaf
block. It is derived from the pine value rather than measured:

```
H0_BL_full = DRAWDOWN_H0_MM × (BROADLEAF_INTERCEPTION / FOREST_INTERCEPTION)
           = 150 × (0.15 / 0.24) ≈ 94 mm at full canopy
```

with only the canopy-establishment increment over the window entering the map
(`BL_CANOPY_FRACTION_2005 = 0.4` → 0.6 × 94 ≈ 56 mm at source). This is a
proportionality assumption — that steady-state drawdown scales linearly with
interception fraction, other things equal — and it is the least constrained field
on that map. The caption flags the patch as modelled and indicative.

Broadleaf phenology is carried **separately**, in β₂
(`BROADLEAF_B2_SUMMER = 1.0750`, `BROADLEAF_B2_WINTER = 0.8817`), not in the
interception fraction. `BROADLEAF_INTERCEPTION = 0.15` is a flat annual mean
approximating ~25 % leafed and ~0 % leafless, so the seasonality of the *water*
loss is smeared while the seasonality of the *energy* draw is resolved. The two
are not symmetric, and a canopy-phenology interception term is one of the
standing candidates for the C4 semi-annual residual (D-022, Revisit-if).

## 8. What this means for interpretation

*From the April text, and still current, except item 1's middle sentences (amended 2026-12-04 and 2026-12-05, below).*

1. **Forest β₂ is not comparable to open-dune β₂ as a transpiration term.**
   Interception's water loss sits in β₁: the canopy's Pᵢ = 0.24·P never reaches
   the water table (P − Pᵢ does), and a fit on gross rain takes it as the smaller
   β₁; C3f's β₁ is 0.75 of C3o's (D-365 (2), D-349 (3)). Its energy use may also
   sit in β₂: the canopy evaporates intercepted rain with energy that would
   otherwise draw on the water table, and C3f's β₂ is 0.68 of C3o's. The fit does
   not separate that from other causes of a smaller forest β₂ (D-370). Comparing
   β₂ across clusters compares total atmospheric draw, not transpiration.

   > **Amended 2026-12-05 (D-370; Martin: "Adopt the wording above (β₁ carries the water loss, β₂ may carry the
   > energy use)"; card review-2026-12-05-d370, 12:27: "1. Approve D-370 and the §8.1 text as drafted").** The
   > middle sentences of 2026-12-04 read: "Interception is not in β₂: the canopy's Pᵢ = 0.24·P never reaches the
   > water table (P − Pᵢ does), and a fit on gross rain takes it as the smaller β₁ (D-365 (2), D-349 (3)). Forest
   > β₂ is the draw on the water table under that canopy, which differs from the open dune's for reasons the fit
   > does not separate."

   > **Amended 2026-12-04 (D-365; Martin, 22:14: "D-365 stands: keep sentences 1 and 3, and change the
   > middle one…").** The middle sentence read: "Forest β₂ reflects the *total* atmospheric demand
   > including interception." Interception shows in the smaller β₁, not in β₂.

2. **Interception, Pᵢ, is the canopy's hydrological cost.** At C4 and C3f it is
   ~24 % of mean monthly rainfall lost to re-evaporation before it can recharge
   the aquifer — the rainfall "tax" imposed by the canopy.

3. **Clearfell removes the interception term but not the ambiguity.** All of the
   atmospheric draw becomes direct PET on the newly exposed surface. Whether
   total draw rises or falls depends on the relative magnitudes of canopy
   interception loss and increased ground-level evaporation (wind exposure,
   reduced shading). That is the subject of the forestry scenario analysis
   (Script 21), and the BACI record is the observational check on it.

## 9. Open, as of 2026-08-25

1. **Script 16's header states an identity the code does not compute.** It reads
   `ET at WT = PET − I (interception consumes PET energy)`. The code splits
   `P_net` by the drainage fraction and never evaluates `PET − I`; and as §4(c)
   shows, that identity is negative in two months of the year. A correct
   intuition written as an equation it cannot support. Registered as **T-12**.
   **DONE** (marked 2026-12-04, Martin): Script 16's docstring now says the balance is NOT computed as
   `PET − I` and why (0.24·P exceeds Thornthwaite PET in December and January). T-12's check reads 0;
   the date it closed is not recorded.

2. **`FOREST_INTERCEPTION`'s explanatory comment is orphaned in `config.py`.**
   The block ending "See INTERCEPTION_TREATMENT.md" sits at line 207; the whole
   UKCP18 scenario block intervenes; the constant is assigned at line 228.
   Registered as **T-13**.
   **DONE** 2026-08-25 (marked 2026-12-04, Martin): the comment block now sits directly above
   `FOREST_INTERCEPTION = 0.24` in `config.py` ("moved here 2026-08-25 so the value meets its reason").
   T-13's check reads 0.

3. **`wtf_interception_methodology.md` is recovered** (2026-08-25) and now lives
   at `docs/notes/wtf_interception_methodology.md` (moved there 2026-08-27 in the
   root tidy; it sat beside this file until then), carrying a superseded-values
   banner: its numbers predate the
   k = 5 repartition, and its §6 "action required" — restore the correction to
   Script 17 — was discharged long ago. Its §2 and §3 are folded into §4(c) above.
   The standalone DEFECT D1 note (script 20 residual field, 2026-08-06) was
   never committed and was not found in any store — searched under T-10 on
   2026-08-26 and 2026-09-04. **§5 above is now the record of that defect**,
   and the Script 20 code comment points here rather than to the lost note
   (T-10 closed by repoint, 2026-09-04).

---

## References

- Freeman, S. (2008). *Hydrological impact of Corsican pine afforestation at
  Newborough Warren.* MSc thesis, University of Birmingham.
- Komatsu, H., Kume, T. and Otsuki, K. (2011). *Increasing annual runoff —
  broadleaf or coniferous forests?* Hydrological Processes, 25.
- Thornthwaite, C.W. (1948). *An approach toward a rational classification of
  climate.* Geographical Review, 38(1), 55–94.
- Hollingham, M. (2026). *Hydrogeological Dynamics, Behavioural Clustering and
  Management Intervention Analysis at Newborough Warren Coastal Sand Dune
  Aquifer, Wales.* Journal of Hydrology: Regional Studies.

**Sources for the 2026-08-25 revision.** `src/utils/config.py`;
`src/03_state_space_model.py`; `src/16_water_bal.py`; `src/17_wtf_specific_yield.py`;
`src/utils/model_utils.py::monthly_perturbation`; the DEFECT D1 note at
`src/20_spatial_figures.py:549`; Methods Supplement §S.11–S.12. Coefficients from
`outputs/03_state_space_model/03_03_cluster_mechanistic_coefficients.csv`;
Sy from `outputs/17_wtf_specific_yield/17_wtf_01_sy_estimates.csv`; monthly
climatology from `outputs/01_climate.csv`.

## 10. Climate scenarios at forest wells (D-238, 2026-10-03)

Every scenario now forms its forcing change as

```
Δf = β₁·P·[(sP − 1) + sP·(I − I_scen)] − β₂·PET·[m₂·sPET − 1]
```

The rainfall change `β₁·P·(sP − 1)` passes through β₁ unreduced, because β₁ was
fitted on gross rainfall (§2, §3). Only a change *of* canopy adds a term,
`β₁·sP·P·(I − I_scen)`, which is case (b)'s clearfell gain carried into the
scenario climate. At baseline climate (`sP = 1`) this is the old forestry
arithmetic exactly; under climate alone (`I_scen = I`) it is the open-dune
expression at every well.

Where it lives: `model_utils.climate_forcing_change_12` (1.9.0), Script 19's
`_dh_one` and the viewer's `forcing12`/`dhOne` (2.30.0), and
`scraping_common.compute_scenario_bars` (1.11.0). Scripts 26b and 50 already
used the open-dune expression. The effect is confined to climate rows at forest
wells. By the 2080s, C5's summer fall deepens by about 0.02 m under Model B and
0.03 m under Model A, and the site mean moves by about 2 mm.

> **Note, 2026-12-04 (D-348).** "C5" here is the k = 5 Coastal Forest cluster of October 2026; under D-348
> its wells are C3f (group 5). The figures are as measured then.

The other reading of a gross-rainfall β₁ is that it is a throughfall coefficient
scaled by `(1 − I)`. On that reading a clearfell would gain `β₁·I/(1 − I)·P`
rather than `β₁·I·P`. The two readings agree on climate alone. They differ only
on the size of a canopy change, which stays with T-97.

## 11. The forestry scenarios no longer return interception as recharge (D-239, 2026-10-04)

§8.3 left open whether total draw rises or falls when the canopy goes, with "the BACI record [as] the observational check". The check has been made. At the felled well (WMC3) the era fits show no rise in recharge sensitivity after the December 2017 felling, and a fall in draw of about 5 % beyond the climate controls. Case (b)'s clearfell gain β₁·I·P therefore does not appear in the record over eight years. Run as a sustained level it would overshoot the observed step three- to tenfold. The forestry scenarios (Scripts 19 and 21, `scraping_common`) now take the felled well's measured β₂ change with no interception recharge term. §10's formula is unchanged: the scenarios set I_scen = I.

