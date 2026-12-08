<!-- GENERATED MIRROR of docs/papers/paper_M/PaperM_v1_70.odt — do not edit. source-sha256=7d17400be99ca820 pandoc=3.1.3 -->
<!--      Regenerate with: python3 tools/refresh_mirrors.py -->

One model for a dune water table: what a monthly linear-reservoir model fitted to dipwell levels can forecast, and how far to trust it

M. Hollingham

Draft --- 2026

# []{#anchor}Abstract

**Study region:** Newborough Warren, Anglesey, Wales: a coastal dune aquifer with 66 reference dipwells read monthly and one climate station.

**Study focus:** Monthly dipwell records are often the only long record a wetland manager has, and reservoir models fitted to them are used to forecast the water table, yet are rarely tested outside their fitting months. We run the exponential-response model of Pastas month by month and test it on months it has not seen.

**New hydrological insights for the region:** Fitted on one side of January 2018 and run freely across the other, the model's median Nash--Sutcliffe efficiency is 0.76 forward and 0.79 in reverse; two years of record give 0.71. One well's coefficients, run at its nearest neighbour, forecast the neighbour's water table nearly as well as the neighbour's own on the open dune (r² 0.82 against 0.83), and a gap in a well's record is filled from the nearest measured well (median miss 0.041 m). Run from 1930, the model reproduces Ranwell's seasons (0.83) but puts the water table of the drier decade 0.18 m too high at the median well: its main limitation. Its drainage coefficient measures how fast the water table returns to its own mean (6.4 months at the median well; 5.4 months without a model). Water levels alone do not fix how the loss splits between drainage and evaporation: the model puts drainage at 46 % at the median well, a water balance with an independent storage coefficient at 29 %. A fixed drainage floor forecasts worse and is not adopted; it bounds a drier climate: a 2080s high-emissions summer fall of 0.37 m could reach 0.48 m. We give a procedure for a manager with a monthly record.

**Keywords:** groundwater forecasting; hindcast; linear reservoir; Pastas; mean-reversion time; dune slack

# []{#anchor}Highlights

-   On years it never saw, a monthly Pastas model forecasts at median NSE 0.76
-   Hindcast to 1989--96, it sets the water table 0.18 m high: drier futures understated
-   Its drainage coefficient is a mean-reversion time, matched by a model-free estimate
-   Two years of dipwell record already give a forecast with median NSE 0.71

# []{#anchor}1. Introduction

Shallow groundwater governs the condition of dune slacks, fens, wet heaths and other groundwater-dependent wetlands. In most places, the record on which their management rests is a network of dipwells read by hand about once a month. What managers most want from that record is a forecast: how the water table will respond to the coming years, and to a changing climate. Recharge, drainage and evapotranspiration are rarely measured at such sites, so the forecast comes from a model fitted to the levels themselves. This paper keeps to the data a site manager can readily obtain: monthly dipwell readings, and the rainfall and temperature recorded at a single weather station.

Head-only models of this kind are in common use. Transfer-function-noise models represent the level as the convolution of each driver with an impulse response, the simplest being the exponential response of a single linear reservoir (von Asmuth et al., 2002; Knotters and Bierkens, 2000). They are implemented in open software, notably Pastas (Collenteur et al., 2019) and HydroSight (Peterson and Western, 2014), and have been applied to shallow unconfined aquifers in a range of settings (Obergfell et al., 2019; Bakker and Schaars, 2019). State-space or difference-equation forms write the same reservoir directly as a monthly balance, in which the change in level is driven by rainfall, by evaporative demand and by a drainage loss proportional to the head above a base (Knotters and van Walsum, 1997; Peters et al., 2003).

Such models are usually judged by how well they fit the record. A forecast cannot be checked until the future arrives. What can be checked, before it does, is how the model behaves on months it has not seen: recent years held back from the fit, and records from a past climate that differs from the one the model was fitted on. The second test is the nearer stand-in for a changed future, and it is rarely available.

This paper makes both tests at a coastal dune aquifer with two independent historical epochs, using the standard exponential-response model written month by month (Section 2). It asks four questions. What can the model forecast, and how far can it be trusted (Sections 4 and 5)? Can the model of one well serve its neighbours, and can a neighbour fill a well's gaps (Section 4.5)? How long a record does it need (Section 4.3)? And where does the water go: can water levels alone say how the loss splits between drainage and evaporation (Section 6)? A fixed drainage floor, the obvious physical alternative, was also tested; Section 7 sets it beside the fitted floor on every test, including those on which it does better, and says why the floor is fitted. Section 8 sets the answers out as a procedure that a manager with a monthly record can follow.

# []{#anchor}2. Model and test design

## []{#anchor-1}2.1 The starting point: Pastas

Pastas (Collenteur et al., 2019) is widely used open-source software for fitting a groundwater record against rainfall and evaporation. It models the water level, *h*, as a base level, *d*, plus the response to recharge. Levels are measured from the ground surface and are negative below it. Recharge, R, is the month's rainfall, P, plus a share of the potential evapotranspiration, PET. PET is the evaporative demand of the weather. The share is the evaporation factor, *f*. It is negative, so evaporation takes water away. The response to recharge builds up exponentially:

R(t) = P(t) + *f*·PET(t), θ(t) = *A*·(1 − exp(−t/*a*)),

where θ is the step response, the amount of response that has built up by month *t* under steady recharge. *A* is the long-run gain, how far the response finally goes, and *a* is the response time, how quickly it gets there. If recharge is steady within each month, one monthly step of this response is exactly

h(t) − *d* = exp(−1/*a*)·(h(t−1) − *d*) + *A*·(1 − exp(−1/*a*))·R(t).

The base level is fitted along with the response, so the model never needs to know where the water drains to. The drainage rate is set by the response time alone, and the gain *A* scales the response to rainfall and evaporation.

## []{#anchor-1}2.2 The fitted-floor model: Pastas month by month

Written for one month at a time, the same model predicts the change in level. Rain adds water, evaporation removes it, and drainage removes it at a rate that grows with how high the water table stands. For month *t*,

Δh(t) = α_B + β₁·P(t) − β₂·PET(t) − β₃·(z₀ + h(t−1)).

Here P is the month's rainfall and PET its potential evapotranspiration, from Thornthwaite's method. The coefficients α_B, β₁, β₂ and β₃ are fitted to the record by least squares, and z₀ is a fixed reference level, 3.7 m beneath the ground surface. The term uses the level at the end of the previous month, h(t−1), so that the month's change is not regressed on its own end-point. This is the exponential-response model of Section 2.1, with

β₃ = 1 − exp(−1/*a*), β₁ = *A*·(1 − exp(−1/*a*)), β₂ = −*f*·*A*·(1 − exp(−1/*a*)), *d* = −z_B.

where z_B = z₀ − α_B/β₃ is the level at which the fitted drainage is zero. Because the intercept α_B absorbs any reference level, z₀ drops out of the fit: β₃ is the fraction of a departure from the water table's own equilibrium level that is recovered each month. Under steady weather a departure shrinks by a factor (1 − β₃) each month, so its e-folding time, −1/ln(1 − β₃), is a mean-reversion time, a property of the record rather than of any chosen level. Without a lower limit the fit would make β₃ negative at some wells, which would mean drainage grows as the water table falls; positive drainage is therefore imposed as a bound on β₃. This is called the fitted-floor model below. Section 7 compares it with a fixed-floor model and sets out why the floor is fitted. Pastas works in days; its parameters were converted to months with the mean month length, and the conversion was checked by fitting Pastas to synthetic wells generated from known coefficients. Fitted to the same wells on the full record, Pastas agrees with the fitted-floor model well by well (Figure 1): Spearman ρ is 1.00 for β₁, 0.97 for β₂ and 0.98 for β₃, on the 63 wells whose response time Pastas identifies. That agreement checks the code; it is not evidence for the model.

Setting β₃ = 0 removes drainage:

Δh(t) = α₀ + β₁·P(t) − β₂·PET(t).

This is the traditional linear model (TLM), the usual first model of how a water table responds to climate. Run forward, the TLM has nothing pulling the level back towards a mean, so each month's error is carried into every later month. The drainage term provides that pull.

## []{#anchor-2}2.3 How the model is tested

Every result below is a free run. The coefficients are fitted to a record of weather and water levels, and the model is then taken back to the start and run forward on the weather alone, each month from the model's own previous level; the observed level never enters again. Skill is the Nash--Sutcliffe efficiency of the simulated level (NSE; Nash and Sutcliffe, 1970): 1 is perfect, 0 is no better than quoting the well's mean level, and below 0 is worse than that mean. Three tests take the model outside the months it was fitted on. The first splits the modern record at January 2018: the model is fitted on one side and run freely across the other, both ways. The other two tests reach back before the modern network. For both, the model runs from 1930, so the level it starts from is forgotten long before the scored years. The second is the Countryside Council for Wales record of 1989--96, read before the modern network existed, at 9 wells the network still reads, in a decade drier than any the fits contain; it is scored on whether the level is in the right place. The third is Ranwell's readings of 1951--53 (Ranwell, 1959) at three sites whose positions are approximate, each paired with modern wells in the same slack basin; it is scored on the seasonal swing, with each hindcast's mean offset removed.

# []{#anchor-2}3. Site, record and fitting bases

Newborough Warren (Anglesey, Wales) is a coastal dune system of 865 ha. Its monitoring network has 88 dipwells, read at the end of each month. Monthly rainfall and Thornthwaite PET come from a single station, RAF Valley, 16 km away. Thornthwaite's method is used because it needs temperature alone, which the station records from 1930, when the hindcasts begin. The other methods compared can be computed only from 1941 (Hargreaves, Priestley--Taylor and Makkink) or from 1957 (Penman--Monteith, which needs wind and humidity), so none could drive the hindcasts, and Penman--Monteith could not score Ranwell's 1951--53 readings; Section 5.1 compares it with Thornthwaite over 1989--96. Each reading is bucketed to the month it describes, and rainfall and PET enter for the same month, with no lag.

A reference network of 66 wells is admitted on record length. To be admitted, a well needs at least 100 months of record and must still be reporting at the end of the record. Admitted records are longer than this minimum, with a median of 192 months (range 140--252).

The wells have been grouped by the shape of their records in a companion paper (Hollingham, 2026a); this paper uses none of those groups. Every result is a per-well fit, reported as the median and range over wells. Where results need grouping they are grouped by land cover, open dune or pine forest, or for a set of wells named by location: the main forest (NW10, CEH2, CEH13, CEH14, CEH20, CEH30, CEH32, CEH33 and CEH34) and the coastal forest (NW9, CEH16, CEH17, CEH19 and CEH31).

The coefficients a study reports belong to the record they were fitted on, and in a network installed progressively the record is not one thing. Every fit is per well, either on the well's full record or on a common comparison window, the same 98 calendar months at every well, January 2018 to February 2026, so that wells are compared under the same climate. A month in which a well was found dry stays in the window as a level at or below the deepest the dipwell can read, not as a gap. The split-sample tests fit each well on one side of January 2018 and test it on the other. A register lists, for every analysis, the wells, the record fitted and the record evaluated, and is checked automatically against the fitting call in each script before results are published; every coefficient here carries its basis in its source file.

# []{#anchor-2}4. Results

## []{#anchor-3}4.1 What the drainage term adds

At each reference well the TLM and the fitted-floor model were fitted on the comparison window and each was then run freely over the same months, from the first observed level (Table 1). The test is in-sample: it asks whether a model that has seen the months can reproduce their trajectory without being corrected by them.

**Table 1.** Free-running skill of the traditional linear model (TLM) and the fitted-floor model, each fitted per well on the reference well's 98-month comparison window and scored over the same months. NSE is the Nash--Sutcliffe efficiency of the simulated level; n is the number of wells. The coastal and main forest are the named sets of Section 3; the two other forest wells count in All wells only, so the rows do not sum.

  ---------------- ---- ------- ------- ---- ----
  Open dune        48   0.351   0.839   43   48
  Coastal forest   5    0.530   0.810   5    5
  Main forest      9    0.432   0.643   8    8
  All wells        64   0.385   0.827   58   63
  ---------------- ---- ------- ------- ---- ----

Run freely, the TLM drifts. Across the 64 wells its median NSE is 0.38, and it is negative at 6 wells, where a constant at the observed mean would do better. With the drainage term, the fitted-floor model's median rises to 0.83, and its NSE is positive at all 63 wells. A model without drainage cannot forecast: the drainage term is what pulls the level back towards its mean.

## []{#anchor-3}4.2 Within the recorded climate

Fitted before January 2018 and run freely over the years after, the fitted-floor model's median NSE is 0.76; fitted after and run back over the years before, 0.79 (Figure 2; every well in Appendix A). On the open dune it is 0.79 and 0.80, and in the coastal forest 0.78 and 0.80. Under the main forest it fails, at 0.12 forward and 0.20 in reverse. The split at January 2018 falls a month after the December 2017 clearfell beside the main forest, so at the felled well and the wells beside it the forecast runs across a change the model does not know about. That touches a handful of wells, not the main forest as a whole, and it cannot explain the main forest's failure, which is the same running back, from coefficients fitted after the felling.

## []{#anchor-3}4.3 How much record it needs

Less record than might be expected for a forecast, and more for the drainage coefficient. Fitted on only 24 months before 2018, the fitted-floor model's median forward NSE is already 0.71, against 0.76 from all of it. Its β₃ settles more slowly. Each well's β₃ was refitted on every non-overlapping placement of each length, and its stable length taken as the shortest record on which the median departure from the full-record β₃ is within 20 %. The fitted-floor model's median stable length is 60 months (63 wells), or 7.9 mean-reversion times, and β₃ is identified on only 50 % of 24-month placements at the median well. A record should span several mean-reversion times before the time read from it is trusted. Under the main forest β₃ settles at only 7 wells, and only after 144 months.

## []{#anchor-3}4.4 The two hindcasts

Two kinds of hindcast run from 1930 on the RAF Valley weather, and they do different jobs. The per-well hindcasts test the model; the warren hindcast uses it.

In the per-well hindcasts each well free-runs from 1930 on its own present-day coefficients, and its levels over 1989--96 and 1951--53 are scored against readings that no fit has seen. The run is long so that the starting level is forgotten before the scored years: the 1989--96 levels do not depend on it. The coefficients are those of today's aquifer, so the test asks whether today's aquifer, given that era's weather, reproduces the levels then recorded; it is not a reconstruction of the aquifer as it was. These hindcasts carry the out-of-sample evidence of this section and of Section 5.1.

The warren hindcast (Figure 4) describes the open dune as a whole. Over the years the wells were read, the rule's free run, before any mapping, follows the median of the reference network (Figure 3). Its coefficients are fitted to those wells, so the agreement shows the fit, not the model's skill. One rule for the open dune is run from 1930, quantile-mapped to the observed median of the reference network over the years the wells were read, and passed through two curves that relate that median level to the area of open water and of wet slack floor counted on 43 Sentinel-2 scenes (rank correlations 0.80 and 0.85). It shows how wet the warren would have been under the weather of each month since 1930. Because it is calibrated to the well record, it is not evidence of the model's skill.

On the drier decade, with each well's coefficients fitted to its last 98 months of record, which do not overlap the years being predicted, the fitted-floor model puts the water table 0.18 m too high at the median well (0.17 m with coefficients fitted to the whole record). Here the question is whether the model puts the level in the right place, and it does not. Its median NSE is 0.08, below zero because the monthly errors exceed the spread of the levels about their own 1989--96 mean; on this test the bias, not the NSE, is the measure. The spread matters as well as the median (Figure 5): at most wells the free run tracks the measured record closely over seven years it never saw, and at two it sits well above the readings through the dry middle years, at one of them because the readings there record the bottom of the dipwell, not the water table.

On Ranwell's seasons the fitted-floor model does well (Figure 6). With each hindcast's mean offset removed, its median NSE is 0.83 at the three headline pairings and 0.67 over all eleven. The seasonal timing is reproduced at all three sites. The 1951 summer draw-down is under-predicted at two of them, and the 1953 recession over-predicted.

The two results do not conflict: the seasons test scores the swing about the mean, and the drier decade scores the mean itself. Section 5.1 takes up why the model is too wet there.

## []{#anchor-3}4.5 Neighbouring wells

A gap in a well's record can be filled from its neighbours. Where two wells were both read, a straight line relating one to the other is fitted, and the line turns the donor's reading in a missing month into an estimate for the target. To test this, months that had been read were hidden and put back, twice, for two stretches of 54 months: one starting in March 2006, near the start of the record, and one ending with its last month. Every well read in at least 80 % of a stretch was a target. Its hidden months were filled three ways: from the nearest well that correlates with it at r ≥ 0.95; from the best-correlated well; and from the fitted-floor model run on the weather, with the fixed-floor model run beside it. Each line was fitted only on months outside the hidden stretch (at least 48), and donors within 50 m of their target were left out as near-twins. Each method was scored by how far it missed the mean spring (March--May) level of each hidden year. The method was chosen by a rule set before the test: the smallest median miss over both stretches.

Copying from the nearest well did best, and was adopted (Figure 7a). Over both stretches it missed the hidden spring levels by a median 0.041 m, against 0.091 m for the fitted-floor model run on the weather and 0.143 m for the fixed-floor model. The early stretch, which holds the high water of 2006--08 that the model does not reproduce (Hollingham, 2026d), was harder for both: 0.075 against 0.207 m; the late stretch gave 0.037 against 0.082 m. The best-correlated well did almost as well (0.043 m). The further the donor, the larger the miss (Figure 7b; Spearman ρ = +0.61). With the adopted method, 72 wells gain 4,721 filled months, and 28 gaps have no suitable donor and stay empty. Filled months are marked as such. This tests the repair of a record, not prediction.

The direct test of transfer runs one well's coefficients, fitted before 2018 with the intercept borrowed with them, at its nearest neighbour (median distance 123 m), scored on the neighbour's record after 2018 against tolerances fixed in advance: 0.05 in r² and 0.05 m in median absolute bias. It holds across the open dune: median r² 0.82 against 0.83 on the wells' own coefficients, and median absolute bias 0.10 m against 0.07 m. In the forest the shape transfers (0.68 against 0.70) and the level holds, narrowly: median absolute bias 0.22 m against 0.18 m, a difference of 0.048 m inside the 0.05 m tolerance.

## []{#anchor-3}4.6 What the model lets you predict

There are two choices in using the model: whose coefficients, a well's own or its nearest neighbour's, and how much record, the full record or only a few years (Figure 8). On the coming years each serves: a well's own coefficients give 0.76 on the full record and 0.71 on 24 months, and a neighbour's forecast the open dune nearly as well as the well's own (r² 0.82 against 0.83). This is the result a manager with a new dipwell can use. On another climate's seasons a well's own coefficients serve (0.83). For a lasting drier shift none serves: every combination puts the 1989--96 water table too high, by 0.13--0.23 m on short records, because the error comes from the model, not from the wells or the record.

## []{#anchor-3}4.7 What the drainage coefficient measures

The mean-reversion time can be measured without the model. Take each month's level less the mean for its calendar month. If this is treated as a first-order autoregressive process with lag-1 autocorrelation ρ₁, anomalies decay with the e-folding time −1/ln ρ₁ (Delworth and Manabe, 1988), as level autocorrelation is used to characterize groundwater drought persistence (Bloomfield and Marchant, 2013). The model-free median is 5.4 months, against the fitted-floor model's 6.4. By land cover the fitted-floor model sits with it: 5.3 against 4.6 months on the open dune and 10.1 against 7.9 in the coastal forest. Under the main forest, where the observed time is 15.5 months, β₃ is not identified on the record. Removing a linear trend gives a model-free median of 5.2 months, and correcting ρ₁ for reading error 6.1.

A short mean-reversion time also predicts that spring levels in successive years are close to independent. The drainage term implies an expected lag-1 autocorrelation of spring level of (1 − β₃)¹², which is 0.15 at the median well; the observed value is −0.11. The drainage coefficient is therefore a measure of how quickly the water table recovers from a wet or dry spell, which the record confirms, and not a recession towards a physical floor. The literature calls both readings a memory, the time a groundwater system takes to re-equilibrate with a change in recharge (Cuthbert et al., 2019) and the persistence of level anomalies (Nygren et al., 2022); here it is the second.

# []{#anchor-3}5. Limitations of the model

These limits are stated wherever the model's results are used.

## []{#anchor-4}5.1 A drier climate

The model puts the 1989--96 water table about 0.2 m too high at the median well (Section 4.4). That is larger than the change the record was meant to measure. Any model that fits its own base level learns that level from the modern record, which includes the recent wet years, and the water-balance reading of Section 6 does the same (too wet by 0.28 m over 1989--96). In the fitted-floor model the level returns quickly to that base, and the lasting response to a change in climate is smaller the faster the level returns, so a drier decade pulls the modelled level down less than the real one fell.

The two epochs ask for two time scales, a fast return to the mean and a slow one that holds the level through a drier decade. A single linear store has one.

Two other explanations were checked. The hindcast assumes the coefficients were the same then as now. Fitting 17 wells separately before and after the December 2017 clearfell, the rainfall response fell by 4.7 % across all of them, by 13 % at the wells beside the felling and by under 1 % at the two groups of unfelled control wells (−0.8 % and −0.3 %), so away from felling the assumption holds; and felling raises the water table, so where it reached a well it would make the model look less wet, not more. The evaporation formula is not the cause either: Penman--Monteith, computed from the station's full weather record, puts demand in 1989--96 lower relative to the fitting window than Thornthwaite does, which would raise the modelled level further, and by about a tenth of the bias.

A third possibility is that the site used more water then than now. In the per-well hindcast of Figure 5, the 2 wells under canopy in 1989 rank among the 3 most over-predicted of the 9, a median of 0.48 m too high against 0.14 m at the 7 on open ground. A mature plantation would push the level that way, and so would the heavier vegetation of the years before grazing pressure rose. So few wells cannot carry the explanation: an open well is as far off, a ranking as extreme arises by chance with p = 0.06, and the two causes cannot be told apart in these records.

## []{#anchor-4}5.2 The main forest

Under the main forest β₃ is not identified on the record, and the split-sample forecast fails (Section 4.2). Those wells are therefore withheld from projection, no mean-reversion time is quoted there, and their coefficients are reported as a range, never as a median. Whether the forest's slow response is real, or a forcing that misrepresents the forest's evapotranspiration, the record does not resolve. The coastal forest is pine too and does not behave like the main forest, which points to the main forest's own ground rather than its canopy.

## []{#anchor-4}5.3 The fitted base is not a physical floor

The fitted-floor model pays for its fit. Its intercept and β₃ are almost interchangeable: their estimates correlate at 0.96 at the median well. The level its drainage refers to is therefore fitted rather than physical, and lies near each well's mean, a median 1.5 m below ground. It restates the water level rather than measuring a floor, and its drainage coefficient is not a conductivity: the model has one store per well, with no lateral flow between wells.

## []{#anchor-4}5.4 Projections, with the bound

Take the UKCP18 high-emissions scenario (RCP8.5; Met Office, 2018), applied as seasonal changes to the observed rainfall and PET, with comparison-window fits at the 56 wells where β₃ is identified both by the fitted-floor model and with a fixed floor (Section 7). In the 2050s the median sustained fall of the summer level is 0.20 m. The 2050s scenario lowers the annual water balance (rainfall less PET) by 117 mm a year, about as much as the drier decade of 1989--96 fell below the modern record (110 mm a year), so this projection sits inside the range the hindcast has tested, and carries its bias. In the 2080s the median fall is 0.37 m, under a scenario that lowers the annual water balance by 210 mm a year, beyond anything in the record. Because the model is too wet in a drier climate, these falls are likely to be too small. The bound is the fixed floor of Section 7, whose slower return carries a summer deficit forward: 0.27 m in the 2050s and 0.48 m in the 2080s. It is quoted beside every projection as a bound, not as a second answer. The main forest is not projected.

# []{#anchor-4}6. Partitioning the water balance

## []{#anchor-5}6.1 What heads cannot fix

The water table loses water in two ways: by drainage, and by evapotranspiration. Heads alone cannot say how the loss splits between them, because the split depends on the level drainage is measured from, and the fitted-floor model's level is fitted (Section 5.3). Without an independent measurement of at least one flux (drainage, evapotranspiration or recharge), no head-only model can fix the true split. One bound, however, needs no such measurement. Actual evapotranspiration cannot exceed the potential, and over a long record the mean change in storage is negligible, so the water balance puts drainage at or above the excess of rainfall over PET. That is a floor on drainage, not a split.

## []{#anchor-5}6.2 Three readings of the split

Three readings are reported, each free of something the others need (Table 2). The fitted-floor model's own partition puts drainage at 46 % of the mean annual loss at the median well. It follows from β₁ and β₂, which the fitted-floor model identifies and Pastas reproduces, but its drainage is measured from a fitted base.

The seasonal recession rates read the split without any model. Winter recession, with potential evapotranspiration near zero, is close to drainage alone, and summer recession is drainage and evapotranspiration together, so this recession ratio, of the mean monthly recession rates, is drainage's share of the summer loss, and it needs neither a base nor a storage coefficient: 60 % at the median well (42--81 % between the 10th and 90th percentile wells, over the 64 wells with at least eight falling months in each season). It is a share of summer recession rather than of the mean annual loss; it rests on the months in which the level fell at all, a median of 13 winter months against 46 summer months at a well; and drainage rises with head, which inflates a winter numerator.

A water balance reads the split with the storage coefficient taken from outside the fit. Rainfall less potential evapotranspiration is a monthly surplus; the change in storage is the water-table change multiplied by the well's apparent storage coefficient Sₐ, measured by the water-table fluctuation method (the 'apparent specific yield' of Healy and Cook, 2002) and fixed before the fit; and what the surplus does not account for is taken as drainage and regressed on the previous month's head (Figure 9). Sₐ is two to three times the textbook specific yield of dune sand, because the fluctuation method takes in the moist zone above the water table as well as the sand; it ranks wells reliably but is high in absolute terms. Over 66 wells the water balance books between 0.75 and 1.03 of potential evapotranspiration as actual, between the 10th and 90th percentile wells (Figure 10). Winter months, with evapotranspiration near zero, estimate Sₐ and the drainage law together and borrow nothing from the fluctuation method; both regression directions are fitted, because the rainfall comes from an off-site gauge and the head change carries reading error. With the fluctuation-method Sₐ the water balance puts drainage at 29 % of the annual loss at the median well; with the winter fit's two Sₐ estimates, which lie mostly below it, it puts drainage at 34--55 %. These are two water-balance estimates, not an interval around 29 %. The reading is a diagnostic and not a forecaster: run free on the half of the record it was not fitted to it reaches a median NSE of 0.66 forward and 0.65 in reverse, against the fitted-floor model's 0.76 and 0.79.

**Table 2.** The drainage share of the mean loss, three ways (%): the median over wells, with the 10th and 90th percentile wells in brackets. Fitted floor: each well's fitted-floor partition. Recession ratio: the winter over the summer mean monthly recession rate at each well, with no model, over the 64 wells with at least eight falling months in each season. Water balance: the drainage share of the mean annual loss with Sₐ from the fluctuation method. The water balance counts every loss of the rain, including water that evaporates before it reaches the water table, so its share is not on quite the same footing as the other two.

  ----------------- -------------
  Fitted floor      46 (29--60)
  Recession ratio   60 (42--81)
  Water balance     29 (18--46)
  ----------------- -------------

At the median well the fitted floor puts drainage at 46 % of the loss, the recession ratio at 60 % and the water balance at 29 %. At single wells they do not agree at all, so the split is reported as not identified by heads. Only an independent flux measurement, from tracers, outflow gauging or eddy covariance, can close it.

## []{#anchor-5}6.3 Interception and the forest

Under the pine forest the canopy intercepts a share of the rain, Pᵢ, 24 % of it as measured at Newborough (Freeman, 2008), which evaporates without reaching the ground; the water table receives the rest. Pᵢ draws on the same energy as evaporation from the ground, so the two together cannot exceed potential evapotranspiration beyond a winter allowance for a wet canopy. A scan of the interception fraction closes that budget at 0.18 in the coastal forest, consistent with the adopted fraction, and at 0.15 under the main forest, where the drainage shows no dependence on head at any fraction scanned, so what the scan returns there measures an assumed drainage law as much as a canopy.

# []{#anchor-5}7. Why the floor is fitted: the fixed-floor alternative

The obvious alternative to a fitted floor is to fix the floor in advance, so that drainage runs to a real level and β₃ cannot come out negative. This is the fixed-floor model: the same model without an intercept, with z₀ set at 3.7 m below ground at every well, or at each well's depth to the sea at mean high water (1.88 m above Ordnance Datum, 1.7--12.5 m below ground), the one physical drainage base that can be named. Table 3 sets the two models side by side on every test in this paper, including those on which the fixed floor does better.

**Table 3.** The fitted-floor and fixed-floor models on every test in this paper. Medians over the reference wells unless stated. Free-run NSE: in-sample over the comparison window (Section 4.1); the TLM scores 0.38. Split-sample NSE: fitted on one side of January 2018 and run freely across the other (Section 4.2). Ranwell: NSE after each hindcast's mean offset is removed, three headline pairings (Section 4.4). 1989--96 bias: modelled less observed level, + = too wet (Section 4.4). Record for a stable β₃: Section 4.3. Mean-reversion time: −1/ln(1 − β₃); the model-free value is 5.4 months (Section 4.7). Drainage share: of the mean loss; the water balance gives 29 %, and 34--55 % with the winter fit's Sₐ (Section 6.2). Summer fall: UKCP18 RCP8.5, at the 56 wells where β₃ is identified under both forms (Section 5.4). ---: not computed.

  --------------------------------- ------------- ------------- ------- --------------------
  Free-run NSE, comparison window   0.83          0.76          0.70    fitted
  Split-sample NSE, forward         0.76          0.60          0.45    fitted
  Split-sample NSE, reverse         0.79          0.69          0.52    fitted
  Ranwell 1951--53 seasons, NSE     0.83          0.46          0.58    fitted
  CEH14 free-run NSE                0.28          −3.53         −0.90   fitted
  Mean-reversion time (months)      6.4           15.3          29.2    fitted
  Drainage share (%)                46            68            69      fitted
  1989--96 level bias (m)           +0.18         +0.02         −0.18   fixed, 3.7 m
  Record for a stable β₃ (months)   60            36            36      fixed
  Summer fall, 2050s / 2080s (m)    0.20 / 0.37   0.27 / 0.48   ---     fixed is the bound
  --------------------------------- ------------- ------------- ------- --------------------

The fixed floor was not adopted. It forecast no better: across the 2018 split its median NSE is 0.60 forward at 3.7 m and 0.45 at mean high water, against 0.76 for the fitted-floor model, and on Ranwell's seasons 0.46 and 0.58 against 0.83. Choosing the floor by fit turns it into the fitted-floor model: refitted at every depth from 0.5 to 8.0 m, the best-fitting floor matches the fitted-floor model's own zero-drainage level. Its distinctive results, the drainage share and the size of a lasting shift, are set by where the floor is put, and nothing measured fixes the floor. Its drainage share, 68 % at the median well, lies above both water-balance readings; the fitted floor's 46 % lies inside the second. And it did not deliver the physics it was built for: at one main-forest well, CEH14, the 3.7 m floor still returns a negative β₃ and the free run diverges (NSE −3.53, against 0.00 for the TLM and 0.28 for the fitted-floor model). Positive drainage is imposed directly instead, as the bound on the fitted-floor model's β₃.

The fixed floor does better on three tests. With its slower return, the floor at 3.7 m puts the 1989--96 level within 0.02 m at the median well, where the fitted floor is 0.18 m too high, though by errors that cancel from well to well; the floor at mean high water puts it 0.18 m too low. Its β₃ settles on a shorter record, 36 months at the median well against 60, and it is identified under the main forest, where the fitted floor's is not. All three come from fixing the floor. A set floor does not trade against an intercept (Section 5.3), so β₃ is pinned on less record. And the slow return that holds the drier decade's level is three times the model-free mean-reversion time (15.3 months at the median well, against 5.4), where the fitted floor's is 6.4.

The fixed floor keeps two jobs. It is the robustness check: a result is reported as a finding only if it holds under both forms, in the same direction and, where significance is tested, significant under both. The drainage term's improvement over the TLM passes (0.76 with the fixed floor, 0.83 with the fitted floor), as does the rise of the rainfall response inland among the western-dune open wells. Results that exist only because the floor is fixed do not pass and are not reported: an identified drainage coefficient and recession time under the main forest, an inland gradient of β₃ among the western-dune open wells, a coupling of evaporation to depth at the lake edge, and coefficient effects of forest management, which change sign with the floor. Felling and scraping are detected instead from the observed step at treated wells against untreated controls. And it is the bound in a drier climate: its larger summer fall is quoted with the projections (Section 5.4). What would bring the fixed floor back is a measured drainage base, such as a mapped till surface or an estuary outlet level.

# []{#anchor-6}8. Application: a procedure for managers

The procedure below is for a manager with a monthly water-level record and no measured fluxes, who wants to know what the record can forecast and how far to trust it.

1.  **Fit the model** with a free base level (the fitted-floor model, or Pastas's exponential response), for each well. Keep β₃ positive by a bound.
2.  **Test what the drainage term adds**. Run the model freely from the first observed level and compare it with the same model without drainage. A model that drifts without its drainage term cannot forecast.
3.  **Test forecasts within the record**. Fit on one part of the record and run freely over the other, in both directions.
4.  **Test against a different climate** wherever an older record exists, even a few wells or a few years, and score the level, not only the swing. A sustained shift of the mean level is the nearest test of a changed future; where the model fails it, quote its bias beside every projection, with a bound.
5.  **Check the record is long enough**. Refit on shorter stretches and see when the drainage coefficient stops moving. The record should span several mean-reversion times; slow forest wells need much longer.
6.  **Referee the time scale without a model**. Compare the model's e-folding time with the lag-1 autocorrelation of the deseasonalized level, and report it as how quickly the water table recovers.
7.  **Treat the split of the loss as not identified** by heads. Report the readings that are available, the floor on drainage, and the measurement that would settle it.
8.  **Declare the fitting basis** of every result, lend a new well its nearest neighbour's coefficients, and fill gaps in a well's record from the nearest measured well rather than from the model.

Table 4 sets out what the procedure gives at Newborough.

**Table 4.** The procedure applied at Newborough, by well set (Section 3). Each value is the median over the set's wells of that well's fitted-floor model: the coefficients, the drainage share of the mean loss, and τ_B, the mean-reversion time; τ_obs is the model-free estimate from the level's lag-1 autocorrelation (Section 4.7). L_B, record for a stable β₃: median, over the wells that reach it within the lengths tested, of the shortest record on which the median departure from the full-record β₃ is within 20 % (Section 4.3). n.i.: not identified on the record.

  ---------------- ------- ------- ------- ------ ------------ -----
  Open dune        3.594   2.365   0.155   47     5.3 / 4.6    60
  Coastal forest   2.031   1.382   0.100   58     10.1 / 7.9   60
  Main forest      2.292   2.574   0.023   n.i.   n.i.         144
  All wells        3.349   2.302   0.136   46     6.4 / 5.4    60
  ---------------- ------- ------- ------- ------ ------------ -----

# []{#anchor-7}9. Discussion and open questions

## []{#anchor-7}9.1 What heads alone can and cannot give

The two results a reader of a head-only model most needs are discussed where they are established: what the drainage coefficient measures (Section 4.7), and why water levels alone cannot split the loss (Section 6). A head-only model can always close the mean balance, because the water level records the net of what enters and leaves. What it can be trusted to forecast depends on the test it has passed. Within the recorded climate, the split-sample test, the model-free time scale and the seasons of another climate agree: the fitted-floor model forecasts the water table, from a short record and on borrowed coefficients. Beyond the recorded climate only an independent epoch can say, and here it says the level of a lastingly drier climate is overestimated. A manager forecasting next year's spring level can use the model as it is; one projecting the 2080s should quote it with its bias and its bound. What heads alone cannot give is the split of the loss between evapotranspiration and drainage (Section 6).

## []{#anchor-7}9.2 Relation to transfer-function practice

Free-base transfer-function models, of which Pastas is the reference implementation, are the right form for forecasting within the recorded climate, and their agreement here with the model-free estimate and the split-sample test supports that use. What transfer-function practice does not usually do is test a forecast against a different climate. At this site that test finds the model's main limitation, and it needed records older than the network. The two practices are complementary: the fit says what the record supports, and the old records say how far it carries.

## []{#anchor-7}9.3 Limits

The forcing comes from one climate station outside the site, at monthly resolution. Thornthwaite PET is an index of demand rather than a measured flux, so β₂ is an effective coefficient. The model is linear, one-dimensional and time-invariant; changes in land cover over the record are handled elsewhere, by before--after designs. The depths below ground rest on a 2 m LiDAR terrain model, whose stated vertical accuracy is about ±0.15 m on open ground. The projections scale the observed climate by seasonal factors and assume the coefficients hold under a climate the record has not seen. The independent tests of a lasting shift rest on 9 wells in one decade, and the seasons test on three approximately placed sites in another.

## []{#anchor-7}9.4 Open questions

Three questions remain, each with the measurement or test that would settle it. How does the loss split between drainage and evaporation? A measured flux would settle it. Where is the drainage base? A mapped till surface or an estuary outlet level would fix the floor independently of the fit, and would bring a fixed floor back as a physical model. And what quantity matters ecologically? The model gives monthly level, depth below ground, seasonal range and recovery time; if what matters for the vegetation is the duration above a threshold, the timing of the spring maximum or the months within reach of the roots, the model should be scored on that.

# []{#anchor-7}10. Conclusions

A head-only model fitted to a monthly water-level record, the standard exponential-response model written month by month, forecasts that record's water table: within the recorded climate it does so from two years of record, and a new well can borrow its neighbour's coefficients. Its drainage coefficient measures how fast the water table returns to its mean, which a model-free estimate confirms, not drainage to a physical floor.

Its main limitation is a lastingly drier climate. Against a drier decade that no fit had seen it puts the water table about 0.2 m too high, so its projections of a falling water table are likely to be too small. At Newborough, under a high-emissions climate, it puts the median fall of the summer level at 0.20 m in the 2050s, within the range the hindcast has tested, and 0.37 m in the 2080s, beyond it, with a fixed floor's 0.48 m as the bound. The main forest is withheld, because its drainage coefficient is not identified on the record.

Water levels do not fix the split of the loss between drainage and evaporation. The model and a water balance that fixes Sₐ from outside the fit put drainage at 46 % and 29 % at the median well; readings that do not agree are an argument for a measured flux, not for another reading. A fixed drainage floor, tested as the physical alternative, forecast no better; it holds a drier decade's level more closely and settles on a shorter record, and is kept as a robustness check and a bound. Each of these tests should be repeated at every site, with the fitting basis declared.

# []{#anchor-7}Data availability

The monitoring record, the analysis pipeline and every committed output from which the numbers in this paper are set are available in the project repository (https://github.com/newbroman/Newborough_Hydrology). Each number quoted in the text is read from a named committed output file.

# []{#anchor-7}Declaration of generative AI and AI-assisted technologies in the manuscript preparation process

During the preparation of this work the author used Anthropic's Claude (successive Claude Opus and Claude Fable models, accessed through the Claude desktop application) for substantial drafting and editing of the manuscript text: composing prose from the author's analytical outputs and decisions, structuring and restructuring sections, and correcting the text against the study's committed analytical outputs. The conception and design of the study, the twenty-one-year manual dipwell record on which it rests, the analytical decisions, and the interpretation of the results are the author's own. Numerical values in the manuscript are set from the committed outputs of the analysis pipeline, and a decision log records the methodological and editorial calls made by the author during the work. After using this tool the author reviewed and edited the content as needed and takes full responsibility for the content of the published article.

# []{#anchor-7}Figures

![](Pictures/1.png){width="311.11pt" height="560pt"}

Figure 1. Per-well coefficients of Pastas's exponential-response model against the fitted-floor model on the full record. Crosses mark wells whose response time Pastas does not identify. Dashed: 1:1.

![](Pictures/NRG_50_56_split_model_b.png){width="468.00pt" height="378.58pt"}

Figure 2. The split-sample test at January 2018. For the open dune, the coastal forest and the main forest, the well whose NSE is the median of its set, run forward over the years after the split on coefficients fitted to the years before (left), and back over the years before on coefficients fitted to the years after (right). Observed in black; the fitted-floor model in green; the fixed-floor model of Section 7 in grey, with the floor at 3.7 m (dashed) and at mean high water (dash-dot). Heads are relative to the ground surface (dotted).

![](Pictures/NRG_47_06b_free_run_vs_wells_paper.png){width="468.00pt" height="209.37pt"}

Figure 3. The open-dune rule run freely from 1930 on the RAF Valley weather (green), against the median of the reference network in months with at least 20 wells read (black), over the years the wells were read, before the quantile mapping. The rule's coefficients are fitted to these wells, so the figure shows the fit, not out-of-sample skill. Water table relative to the ground surface.

![](Pictures/NRG_47_04_hindcast_still_2000-12.png){width="468.00pt" height="263.25pt"}

Figure 4. One month of the warren hindcast (December 2000). The open-dune rule, run from 1930 and quantile-mapped to the reference network's observed median over the well years, is shown through the two Sentinel-2 wet-area curves. It uses the model and is calibrated to the well record; it is not a test of skill.

![](Pictures/NRG_39_04_hindcast.png){width="468.00pt" height="600.35pt"}

Figure 5. The per-well hindcast of 1989--96. Each well free-runs from 1930 on fitted-floor coefficients fitted to its last 98 months of record, which do not overlap the decade, and is compared with the Countryside Council for Wales readings. The grey lines are the fixed-floor form of Section 7, with the floor at 3.7 m (dashed) and at each well's depth to mean high water (dash-dot). They illustrate the bound that a drier climate sets on the model (Section 5.4) and are not a second answer.

![](Pictures/NRG_44_07c_hindcast_paper.png){width="468.00pt" height="407.68pt"}

Figure 6. Ranwell's 1951--53 monthly mean levels at the three headline sites (black) against the fitted-floor model's free run at the paired well (green), on coefficients fitted to the last 98 months of each well's record. Each run's mean offset is removed, so the figure scores the seasonal swing, not the level; the model is capped at the ground surface (dotted).

![](Pictures/NRG_51_10_gap_fill_nearest.png){width="468.00pt" height="224.64pt"}

Figure 7. Filling gaps from neighbouring wells (Section 4.5). (a) How far each method missed the hidden spring level, in the stretch from March 2006 (red) and the stretch ending with the record (blue), with donors within 50 m of their target left out; bars are medians, on a log scale. The model bar is the fitted-floor model run on the weather. (b) The same misses against the distance from donor to target, for the nearest-well and best-correlated methods; the dashed line is the 50 m cut-off.

![](Pictures/NRG_50_55_decision_tree_wells.png){width="468.00pt" height="424.13pt"}

Figure 8. What the model lets you predict (Section 4.6). Each path from a well's record ends in the fitted-floor model's skill on the coming years (the forecast beyond 2018), on another climate's seasons (Ranwell's 1951--53 readings) and over a lasting drier shift (the 1989--96 level). Ticks and crosses mark the neighbour test against each well's own coefficients, on a rule fixed before the run; the main forest is not predicted. The values are drawn from the same outputs as the text of Section 4.6.

![](Pictures/NRG_55_19_drainage_law_landcover.png){width="468.00pt" height="176.80pt"}

Figure 9. The residual drainage law. Left: each reference well's drainage rate k above its threshold against the threshold depth h₀, by land cover. Right: the fraction of the wells under each land cover at which the threshold form beats the straight line by more than 2 in BIC.

![](Pictures/NRG_55_20_et_vs_pet_landcover.png){width="468.00pt" height="306.00pt"}

Figure 10. Evapotranspiration inferred from the winter drainage law, as a fraction of potential evapotranspiration: each well's summer fraction against its annual, by land cover. Line: 1:1.

# []{#anchor-7}References

Akaike, H. (1974) A new look at the statistical model identification. *IEEE Transactions on Automatic Control* 19(6), 716--723. doi:10.1109/TAC.1974.1100705

Bakker, M. and Schaars, F. (2019) Solving groundwater flow problems with time series analysis: you may not even need another model. *Groundwater* 57(6), 826--833. doi:10.1111/gwat.12927

Bloomfield, J.P. and Marchant, B.P. (2013) Analysis of groundwater drought building on the standardised precipitation index approach. *Hydrology and Earth System Sciences* 17(12), 4769--4787. doi:10.5194/hess-17-4769-2013

Collenteur, R.A., Bakker, M., Caljé, R., Klop, S.A. and Schaars, F. (2019) Pastas: open source software for the analysis of groundwater time series. *Groundwater* 57(6), 877--885. doi:10.1111/gwat.12925

Cuthbert, M.O., Gleeson, T., Moosdorf, N., Befus, K.M., Schneider, A., Hartmann, J. and Lehner, B. (2019) Global patterns and dynamics of climate--groundwater interactions. *Nature Climate Change* 9(2), 137--141. doi:10.1038/s41558-018-0386-4

Delworth, T.L. and Manabe, S. (1988) The influence of potential evaporation on the variabilities of simulated soil wetness and climate. *Journal of Climate* 1(5), 523--547. doi:10.1175/1520-0442(1988)001\<0523:TIOPEO\>2.0.CO;2

Freeman, S. (2008) The hydrological impact of Corsican pine plantation on the dune system at Newborough Warren, Anglesey. BSc (Hons) dissertation, University of Wales, Bangor.

Healy, R.W. and Cook, P.G. (2002) Using groundwater levels to estimate recharge. Hydrogeology Journal 10(1), 91--109.

Hollingham, M. (2026a) Dune-aquifer architecture from manual dipwell records: clusters, coefficients and storage at Newborough Warren. Companion paper.

Hollingham, M. (2026d) Hydrogeological Dynamics, Behavioural Clustering and Management Intervention Analysis at Newborough Warren Coastal Sand Dune Aquifer, Wales. Technical report. doi:10.5281/zenodo.19567643

Knotters, M. and Bierkens, M.F.P. (2000) Physical basis of time series models for water table depths. *Water Resources Research* 36(1), 181--188. doi:10.1029/1999WR900288

Knotters, M. and van Walsum, P.E.V. (1997) Estimating fluctuation quantities from time series of water-table depths using models with a stochastic component. *Journal of Hydrology* 197(1--4), 25--46. doi:10.1016/S0022-1694(96)03278-7

Met Office (2018) UKCP18 Regional Projections on a 12 km grid over the UK for 1980--2080. Centre for Environmental Data Analysis. Met Office Hadley Centre. Available at: https://catalogue.ceda.ac.uk/uuid/b4d24b3df3754b9d9028447eb3cbd878

Nash, J.E. and Sutcliffe, J.V. (1970) River flow forecasting through conceptual models. Part I --- A discussion of principles. *Journal of Hydrology* 10(3), 282--290.

Nygren, M., Barthel, R., Allen, D.M. and Giese, M. (2022) Exploring groundwater drought responsiveness in lowland post-glacial environments. *Hydrogeology Journal* 30(7), 1937--1961. doi:10.1007/s10040-022-02521-5

Obergfell, C., Bakker, M. and Maas, K. (2019) Identification and explanation of a change in the groundwater regime using time series analysis. *Groundwater* 57(6), 886--894. doi:10.1111/gwat.12891

Peters, E., Torfs, P.J.J.F., van Lanen, H.A.J. and Bier, G. (2003) Propagation of drought through groundwater --- a new approach using linear reservoir theory. *Hydrological Processes* 17(15), 3023--3040.

Peterson, T.J. and Western, A.W. (2014) Nonlinear time-series modeling of unconfined groundwater head. *Water Resources Research* 50(10), 8330--8355. doi:10.1002/2013WR014800

Ranwell, D.S. (1959) Newborough Warren, Anglesey. I. The dune system and dune slack habitat. *Journal of Ecology* 47(3), 571--601.

von Asmuth, J.R., Bierkens, M.F.P. and Maas, K. (2002) Transfer function-noise modelling in continuous time using predefined impulse response functions. *Water Resources Research* 38(12), 1287. doi:10.1029/2001WR001136

# []{#anchor-7}Appendix A. Every well either side of January 2018

Each well's free run under the fitted-floor model, forward over the years after January 2018 on coefficients fitted to the years before (left) and back over the years before on coefficients fitted to the years after (right), against its readings (black), with its NSE. The wells are grouped as in Section 4.2; lines break where the record has a gap.

![](Pictures/NRG_50_57_split_every_well_open_dune_part1.png){width="381.82pt" height="640.00pt"}

Figure A1. Open dune, part 1 of 6.

![](Pictures/NRG_50_57_split_every_well_open_dune_part2.png){width="381.82pt" height="640.00pt"}

Figure A2. Open dune, part 2 of 6.

![](Pictures/NRG_50_57_split_every_well_open_dune_part3.png){width="381.82pt" height="640.00pt"}

Figure A3. Open dune, part 3 of 6.

![](Pictures/NRG_50_57_split_every_well_open_dune_part4.png){width="381.82pt" height="640.00pt"}

Figure A4. Open dune, part 4 of 6.

![](Pictures/NRG_50_57_split_every_well_open_dune_part5.png){width="381.82pt" height="640.00pt"}

Figure A5. Open dune, part 5 of 6.

![](Pictures/NRG_50_57_split_every_well_open_dune_part6.png){width="468.00pt" height="459.67pt"}

Figure A6. Open dune, part 6 of 6.

![](Pictures/NRG_50_57_split_every_well_coastal_forest.png){width="468.00pt" height="460.17pt"}

Figure A7. Coastal forest.

![](Pictures/NRG_50_57_split_every_well_main_forest.png){width="381.82pt" height="640.00pt"}

Figure A8. Main forest.

![](Pictures/NRG_50_57_split_every_well_pine_forest_other.png){width="468.00pt" height="219.68pt"}

Figure A9. Other pine-forest wells.
