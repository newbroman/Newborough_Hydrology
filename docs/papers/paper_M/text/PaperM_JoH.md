<!-- GENERATED MIRROR of docs/papers/paper_M/PaperM_JoH_v1_34.odt — do not edit. source-sha256=99a9dc46c715192a pandoc=3.1.3 -->
<!--      Regenerate with: python3 tools/refresh_mirrors.py -->

Choosing a head-only groundwater model by its forecast, not its fit: split-sample and historical tests of the drainage floor

M. Hollingham

Independent researcher, Newborough, UK

E-mail: martin.hollingham@gmail.com

ORCID: https://orcid.org/0000-0003-0253-9301

Draft --- 2026

# []{#anchor}Abstract

Head-only models fitted to monthly dipwell records forecast wetland water tables, and are usually chosen by their fit. Four are compared by how well they forecast unseen months, each adding one assumption about drainage: a water budget, with none; the traditional linear model (TLM), which drains a constant amount; a model draining to a fixed floor; and one that fits its floor, as in Pastas. The tests use 66 dipwells in a Welsh coastal dune aquifer and two historical records. Run freely across a January 2018 split, the TLM fails (median Nash--Sutcliffe efficiency −0.66 forward, −0.17 reverse). The fitted-floor model forecasts best (0.77 and 0.79, against 0.60 and 0.69 with the floor fixed at 3.7 m) and scores 0.71 from two years of record. Of the historical records, Ranwell's 1951--53 readings at three sites are matched best by the fitted-floor model when each site is paired with its nearest modern well (0.83 against 0.46), but not when every well in the same basin is used. Run back over the drier 1989--96 it puts the open-ground water table 0.14 m too high, and over the wetter 2005--09 0.27 m too low, further out each time than over any modern span. No model forecasts under the main pine forest. A neighbour's coefficients serve nearly as well as a well's own on the open dune (r² 0.82 against 0.83). With Thornthwaite PET, its heat index kept as recorded, the model projects UKCP18 RCP8.5 summer falls of 0.18 m (2050s) and 0.37 m (2080s), as Penman--Monteith does here, though for offsetting reasons; Oudin's formula gives two-thirds. A head-only model's forecast should be tested against a climate it was not fitted on.

**Keywords:** groundwater forecasting; model selection; differential split-sample test; hindcast; drainage base; linear reservoir; Pastas

# []{#anchor}Highlights

-   Choose a model by how it forecasts held-back years, not by how well it fits
-   Fitting the drainage floor forecasts best; fixing it too deep harms the forecast
-   Two years of record give a usable forecast; a neighbour's fit serves a new well
-   A drier past period tests the forecast; no model forecasts under the main forest
-   PET method sets the projected fall: Oudin gives two-thirds of Penman--Monteith's

# []{#anchor}1. Introduction

Head-only models simulate a groundwater level from the weather alone. They are fitted to a well's observed heads, with no recharge, drainage or evapotranspiration measured, and then run forward. They are used to forecast and repair head records wherever those fluxes go unmeasured, from wetland monitoring networks to regional drought analysis (Brakkee et al., 2022; Marchant et al., 2022). Transfer-function-noise models represent the level as the convolution of each driver with an impulse response, the simplest being the exponential response of a single linear reservoir (von Asmuth et al., 2002; Knotters and Bierkens, 2000). They are implemented in open software, notably Pastas (Collenteur et al., 2019) and HydroSight (Peterson and Western, 2014), and have been applied to shallow unconfined aquifers in a range of settings (Obergfell et al., 2019; Bakker and Schaars, 2019). State-space or difference-equation forms write the same reservoir directly as a monthly balance, with a drainage loss proportional to the head above a base (Knotters and van Walsum, 1997; Peters et al., 2003). Their appeal is that they need only what a monitoring programme already holds: heads read about once a month, and the rainfall and temperature recorded at a nearby weather station.

Such models are usually chosen, and judged, by how well they fit the record. Comparisons between them are scored inside the climate the models were fitted on. In a recent challenge of fifteen teams, lumped models with a handful of parameters forecast heads as well as machine-learning models, but on test periods within the recorded climate (Collenteur et al., 2024). A good fit does not settle which model forecasts best. A model with one more coefficient fits better whether or not it forecasts better. And a model that fits well can carry a structural assumption that shows only when the climate moves outside what it was fitted on: conceptual models whose stores return within a season cannot follow multiyear declines (Fowler et al., 2020).

One such assumption is the drainage base. A linear reservoir drains towards a base level. In a head-only model that base is a constant: either fitted with the other coefficients, or set by the modeller at a level judged physical, such as a drain, the sea or a fixed depth below ground. The choice is commonly made on physical grounds or for convenience, and its effect on forecasts is seldom tested. The two options are not equivalent. Setting the base also sets how fast the water table returns towards equilibrium, the response time on which a projection's carry-over from one dry summer to the next depends. The traditional linear model (TLM), which drains a constant amount whatever the level, has no equilibrium at all. A floor chosen for its fit or its physical plausibility can therefore build into a projection a bias that the fit does not reveal.

A forecast cannot be checked until the future arrives. What can be checked before then is how a model behaves on months it has not seen. Those can be recent years held back from the fit, or records from a past climate unlike the one the model was fitted on. The second is the differential split-sample test of Klemeš (1986). It has long been recommended as the nearer stand-in for a changed climate (Refsgaard et al., 2014; Thirel et al., 2015), and in catchment modelling it has shown that models fitted in one climate are biased in another (Coron et al., 2012). For head-only groundwater models it is rarely applied. It needs readings from before the modern monitoring network, in a different climate, at wells that are still read.

This paper applies both tests to four head-only models that differ in one thing only, how the water table drains: a water budget, with no drainage; the TLM, which drains a constant amount; a model draining to a floor set in advance; and a model that fits its floor, the monthly form of the exponential response used by Pastas. The test bed is Newborough Warren, a coastal dune aquifer in Wales. Its value lies in assets that are rare together:

-   a network of 88 dipwells read by hand each month, 66 of which form a reference network read from January 2010 to February 2026;
-   a single climate station whose temperature record begins in 1930;
-   two independent historical epochs: monthly readings from 1989 to 96 at 9 wells the network still reads, in a period 110 mm a year drier in rainfall less PET than the modern record, and Ranwell's seasons of 1951--53;
-   a block of forest clear-felled in December 2017, a month before the split of the modern record, which lets a change in the land be told apart from an error in the model.

The data are those a site manager can readily obtain, so the tests can be repeated wherever such a record exists.

Four general questions are asked. (1) Does choosing a model by its forecast, rather than its fit, change which model is chosen, or how far it can be trusted? (2) Does fitting the drainage floor, rather than fixing it, change the forecast and the response time a projection depends on? (3) How much record does a forecast need, and can a neighbouring well's coefficients stand in for a new well's own? (4) What does a record from a different climate reveal that a split of the modern record does not?

The answer expected to carry beyond this site is a procedure, not a set of coefficients. Fit the floor rather than fixing it. Do not trust a model whose drainage is constant to forecast: run freely, it has no level to return to. Before a model's forecast is relied on, test it against a climate it was not fitted on, with its fitting basis declared. Section 2 describes the site, the record and the fitting bases; Section 3 the models and the tests; Section 4 the results; and Section 5 how the chosen model is used, where it falls short, how the results compare with published work and how the tests can be applied elsewhere. Section 6 concludes.

# []{#anchor}2. Site, record and fitting bases

## []{#anchor}2.1 Study site and dipwell network

Newborough Warren (Anglesey, Wales) is a coastal dune system of 865 ha (Figure 1). Its monitoring network has 88 dipwells, read at the end of each month. The records used, their periods and where each enters the paper are listed in Table 1.

**Table 1.** The records used in this paper. Periods are calendar years. Wells: the wells or sites each record covers; the ground elevations are counted among the reference wells.

  ------------------------------------------------------------------------ ------------------------------------------------------------------------------------------------------------------ -------------- --------------------------------------- -----------------------------------------------------------------------------------------------------------------------------------------------------
  Dipwell network                                                          Water levels, read at the end of each month                                                                        2005--26       88 wells; 66 in the reference network   Every fit, from January 2010, and every test; the 2005--09 readings serve the gap-fill test (Section 3.7) and the 2005--09 hindcast (Section 4.7.1)
  RAF Valley (Met Office)                                                  Monthly rainfall and temperature; Thornthwaite PET                                                                 1930--2026     one station                             The forcing of every model and both hindcasts
  RAF Valley, MIDAS Open hourly weather (Met Office)                       Wind, humidity and radiation; Penman--Monteith PET                                                                 1957--2023     one station                             The check on the PET method (Section 4.7); the PET panel of Figure 4; the Penman--Monteith projections (Section 4.8, Figure 14)
  Countryside Council for Wales                                            Monthly water levels at wells the network still reads                                                              1989--96       9 wells                                 The drier-period hindcast (Sections 3.6 and 4.4)
  Ranwell (1959)                                                           Monthly water levels at slack sites, positions approximate                                                         1951--53       3 sites                                 The seasons hindcast, at 11 pairings with modern wells (Sections 3.6 and 4.4)
  Differential-GPS survey                                                  Ground elevation at the wells                                                                                      2010           59 of the 66 reference wells            The floor at mean high water (Section 3.2)
  LiDAR terrain model (Natural Resources Wales and the Welsh Government)   Ground elevation at the other wells; the site hillshade                                                            2021--22       7 of the 66 reference wells             The floor at mean high water, the site map and the LiDAR check (Sections 3.2 and 4.7)
  UKCP18 probabilistic projections (Met Office Hadley Centre, 2018)        Seasonal changes in rainfall and temperature, RCP8.5; humidity and radiation for the Penman--Monteith comparison   2050s, 2080s   Wales                                   The projections (Sections 3.8 and 4.8)
  ------------------------------------------------------------------------ ------------------------------------------------------------------------------------------------------------------ -------------- --------------------------------------- -----------------------------------------------------------------------------------------------------------------------------------------------------

A reference network of 66 wells is used: wells with at least 100 months of record that were still being read in February 2026. Each well's record here runs from January 2010 to February 2026, the 194 months on which every full-record fit is made; the wells were read in a median of 189 of those months (range 140--194). The wells entered the record over five years: 30 wells were first read by January 2010, 29 later in 2010 and 7 after that, the last 3 in July 2014 (Figure 2). Before the January 2018 split the records are therefore of uneven length: a median of 91.5 of the 96 months, and as few as 42.

The network was first read in 2005, but only 30 of the 66 wells were read before 2010, 7 of them from the first year, and the 2005--09 levels stand higher than any since, ending in a drop across the site in 2009 that a fit spanning it would build into its coefficients. Every fit therefore starts in January 2010, on records of more even length. The earlier readings serve the gap-fill test (Section 3.7) and a hindcast of 2005--09 (Section 4.7.1).

Every result is a per-well fit, reported as the median and range over wells. Where results need grouping they are grouped by land cover, open dune or pine forest, or for a set of wells named by location: the main forest (NW10, CEH2, CEH13, CEH14, CEH20, CEH30, CEH32, CEH33 and CEH34) and the coastal forest (NW9, CEH16, CEH17, CEH19 and CEH31). Figure 1 maps the wells by group.

![](Pictures/NRG_v1_166_48_08_site_map.png){width="468.00pt" height="430.5600pt"}

Figure 1. The reference wells by well group: the open dune, the coastal forest, the main forest and the two other forest wells. Also shown are the forest boundary and the block clear-felled in December 2017. Ringed: the 9 wells read in 1989--96 (Section 4.4). Triangles: Ranwell's three headline sites of 1951--53. Labelled: every reference well; in bold, the well Figures 4 and 5 plot and the wells whose runs Sections 4.4, 4.6 and 4.7 discuss by name; wells whose markers overlap share a label. Hillshade of the site's elevation model; Ordnance Survey grid.

![](Pictures/NRG_v1_153_48_11_well_records.png){width="386.51pt" height="560.0000pt"}

Figure 2. Each reference well's record, January 2010 to February 2026, by well group, with wells ordered by first reading. Coloured: read; dark grey: dry, below the dipwell's base; light grey: flooded, inaccessible or lost; white: not read. Dashed: the January 2018 split.

## []{#anchor}2.2 Meteorological forcing and PET

Monthly rainfall and Thornthwaite PET (Thornthwaite, 1948) come from a single station, RAF Valley, 16 km away. Thornthwaite's method is used because it needs temperature alone, which the station records from 1930, when the hindcasts begin. Thornthwaite's formula uses a heat index worked out from temperature. Here it is recalculated each month from the twelve months ending with it, so it keeps pace with the warming in the record. The station's record begins in December 1930, and PET and the runs from 1930 begin with it; for its first eleven months, which have fewer than twelve months behind them, the heat index is taken from the first full twelve. The projections instead hold each month's recorded heat index fixed (Section 3.8). Oudin's formula (Oudin et al., 2005) also needs temperature alone; Section 4.8 sets it beside Thornthwaite's. Other PET formulas need inputs the station records only from 1941 (those of Hargreaves and Samani, 1985, Priestley and Taylor, 1972, and Makkink, 1957) or from 1957 (Penman--Monteith, in the FAO-56 form of Allen et al., 1998, which needs wind and humidity), so none could drive the hindcasts, and Penman--Monteith could not score Ranwell's 1951--53 readings; Section 4.7 compares it with Thornthwaite over 1989--96. Each reading is bucketed to the month it describes, and rainfall and PET enter for the same month, with no lag. Rainfall is the gross rainfall at the station, at every well. Under the pine, the canopy intercepts about 24 % of it (Freeman, 2008), and that water evaporates from the canopy before it reaches the ground. No allowance is made for interception. A constant share lost to the canopy would be absorbed into the fitted β₁, but the canopy is a store that fills in a storm and dries between storms, so it takes more of small rains than of large ones; the model does not represent that, and it could bias β₁, β₂ or the floor at the forest wells (Section 5.2). Either way it changes the fitted coefficients, not the levels the model simulates.

## []{#anchor}2.3 Fitting windows and dry-spell rules

The coefficients a study reports belong to the record they were fitted on, and in a network installed progressively the record is not one thing. Every fit is per well, either on the well's full record, from January 2010, or on a common comparison window, the same 98 calendar months at every well, January 2018 to February 2026, so that wells are compared under the same climate. The hindcasts and the projections are made on the comparison window: each well's coefficients from January 2018 to February 2026 are run back over the decades before and forward under the changed climate. A one-month gap in the readings, whether a missed visit or a one-month dry spell, is filled by a straight line between the neighbouring readings; the fits read the filled months, a longer dry spell enters the floor models only as a level below the pipe bottom, and no filled month is scored. The traditional linear model and the water budget leave a longer dry spell out, as do the split-sample tests, which must be scored on levels; each well is fitted on one side of January 2018 and tested on the other.

# []{#anchor}3. The models and how they are tested

Each model adds one assumption about drainage to the one before (Section 1): the water budget and the traditional linear model (TLM) are described in Section 3.1, the fixed-floor model in Section 3.2, and the fitted-floor model in Section 3.3; Section 3.4 gives the rules by which both drainage models are fitted. Every model is scored the same way, by the Nash--Sutcliffe efficiency (NSE; Nash and Sutcliffe, 1970) of the level it simulates from the weather alone (Section 3.5). An NSE of 1 is a perfect run, 0 is no better than quoting the well's mean level, and below 0 is worse than that mean.

## []{#anchor-1}3.1 The water budget and the TLM

The simplest model of how a water table responds to climate is a water budget. Each month's change in level is what the month's rain adds, less what its evaporative demand takes:

Δh(t) = β₁·P(t) − β₂·PET(t). (1)

Δh(t) is the change in level over month t, in metres, with the level h measured from the ground surface and negative below it. P(t) is the month's rainfall and PET(t) its potential evapotranspiration, from Thornthwaite's method (Section 2), both in metres of water. β₁ is the rise in the water table per unit depth of rainfall, and β₂ the fall per unit depth of evaporative demand; both are dimensionless, and both are fitted to each well's record by least squares. Nothing drains, so the level keeps every month's surplus: after a year with more rain than demand it stands higher, and nothing brings it back.

The traditional linear model (TLM) adds a constant monthly change, α₀, to Equation (1):

Δh(t) = α₀ + β₁·P(t) − β₂·PET(t). (2)

α₀ acts as a constant drainage: the same amount is removed every month, whatever the level. It assumes the store is unchanged on average, so that over the record it is fitted to, α₀ balances the mean surplus of rain over demand. The three numbers are fitted to each well's record by least squares. In a wetter or drier decade the constant no longer balances the surplus, and the difference is carried into every later month: nothing in the model depends on the level, so nothing pulls it back.

## []{#anchor-2}3.2 The fixed-floor model

The physical step is to let drainage depend on the level. The further the water table stands above a base level, *d*, the faster it drains:

Δh(t) = β₁·P(t) − β₂·PET(t) − β₃·(h(t−1) − *d*). (3)

*d* is the level, the base at which drainage is zero: above it the water table drains, and below it the term would return water. β₃ is the share of the water table's height above *d* that drains away in a month. The drainage term uses last month's level, h(t−1), so that the month's change is not explained by its own end-point. Written out, β₃·*d* is a constant: this is the TLM, Equation (2), with a term in the level added, its constant α₀ now β₃·*d*, and its drainage rising and falling with the water table. β₃ is identified where its least-squares estimate differs from zero at p \< 0.05. Where a forecast depends on it (the projections, Section 3.8), the response time must also be no longer than 0.5 times the record fitted, and β₃'s standard error no more than 0.5 times its value.

An example shows what β₃ means. In months when rain and evaporation balance, only drainage acts. A water table 1 m above its base then loses the share β₃ of that metre in the first month, the same share of what is left in the second, and so on. The time it takes to fall to about a third of its starting height (0.37 m) is the response time, *a*; in the fitted-floor model it is 6.4 months at the median well on the full record. A large β₃ means a short response time: the water table forgets a wet or dry spell quickly. The observed levels have a response time of their own, measured without any model. Each month's level is taken less the mean for its calendar month, which removes the seasons; how closely each month's departure follows the last one's (the lag-1 autocorrelation, *r*) gives the time a departure takes to fall to about a third if it decays at a steady rate, −1/ln *r*, which at the median well on the full record is 5.4 months.

A free-draining dune aquifer loses water, so the physical choice sets *d* in advance, below the lowest water table, where drainage only ever runs outward and β₃ cannot be pushed negative by a water level recorded below *d*. The fixed-floor model does this. It fits β₁, β₂ and β₃ to each well by least squares, three numbers as the TLM fits. Two floors are tested:

-   At 3.7 m below ground at every well. No survey measures the bottom of the aquifer there, but the depth is not arbitrary: it is chosen to lie below the range the water table moves through, where the drainage the model computes hardly changes with the depth chosen. It is not the depth that fits best: refitted at every depth from 0.5 to 8.0 m, the floor with the best median NSE, 1.7 m, lies close to the fitted-floor model's own median zero-drainage level, 1.7 m (Figure 3).

![](Pictures/NRG_v1_153_48_14_floor_depth.png){width="468.00pt" height="468.0000pt"}

Figure 3. The fixed-floor model refitted at each of the 66 reference wells with its floor at every depth from 0.5 to 8.0 m below ground, on the comparison window, January 2018 to February 2026; each panel shows the median over the wells, with the interquartile range shaded grey. (a) NSE; the best median is with the floor at 1.7 m. (b) The drainage the fixed-floor model computes, as a fall in level a month, which changes little once the floor is below the levels read. Orange, dotted: the traditional linear model's constant drainage, the limit of a floor infinitely deep. Green: the fitted-floor model, the median of each well's drainage at its own fitted floor (median depth 1.7 m), so it need not lie on the curve. Blue: the levels read, at the median well (dark, to 1.29 m) and at any well (light, to 2.57 m). Dashed: the fixed floor at 3.7 m.

Fixing the floor deep changes what the drainage term does. With the floor at 3.7 m most of the drainage the model computes is the constant part, β₃·*d*, and only a small part rises and falls with the level. On the open dune β₃ is 0.070, against 0.158 for the fitted floor, so a departure from equilibrium takes 13.7 months to lose about two-thirds of itself rather than 5.8 (Table 2). The model drains more each month (Figure 3b: about 206 against 112 mm) but answers the level less, and in that it moves towards the TLM. Its response time and the size of its drainage therefore depend on the depth chosen, not on the aquifer alone. That matters wherever a water table's loss is split between drainage and evaporation; this paper does not make that split.

-   At each well's depth to the sea at mean high water (1.88 m above Ordnance Datum). The sea is the one physical outlet that can be named. A well's depth to it is its ground level, from the 2010 differential-GPS survey at 59 of the 66 wells and the LiDAR terrain model at the other 7, less 1.88 m, and it ranges from 1.7 to 12.5 m below ground.

**Table 2.** The three models' coefficients at Newborough, by well set (Section 2), each fitted per well on the comparison window. Each value is the median over the set's wells, except under the main forest, where it is the range over the wells. There the fitted floor's β₃, its response time and N~β3~ (the length of record needed for a stable β₃, and so a stable response time) are not quoted (Section 5.2), nor the fixed floor's response time, which has no value where β₃ is negative. β₁ and β₂ are dimensionless; β₃ is per month; α₀ is the TLM's constant monthly change in level, in mm. The fixed floor is at 3.7 m. Without a level-dependent drainage term the TLM's constant must offset the mean of its rainfall and evaporation terms, so its α₀ is large and negative on the open dune and in the coastal forest, while under the main forest it takes either sign, and its β₁ and β₂ take different values from the drainage models'. Response time (Sections 3.2 and 3.3): computed at each well and then the median taken over the set's wells. N~β3~, record for a stable β₃ (Sections 3.6 and 4.3): the median over the wells that reach it within the lengths tested.

  -------------------------------------- ------- ------- ----------------- -------
  Fitted floor: β₁                       3.569   2.031   1.661 to 3.581    3.295
  Fitted floor: β₂                       2.381   1.369   2.099 to 4.210    2.338
  Fitted floor: β₃                       0.158   0.100   ---               0.136
  Fitted floor: response time (months)   5.8     9.5     ---               6.9
  Fitted floor: N~β3~ (months)           60      60      ---               60
  Fixed floor: β₁                        4.248   2.209   2.103 to 3.446    3.892
  Fixed floor: β₂                        1.494   1.144   2.054 to 3.882    1.567
  Fixed floor: β₃                        0.070   0.045   −0.024 to 0.039   0.064
  Fixed floor: response time (months)    13.7    21.9    ---               15.2
  TLM: β₁                                4.421   2.265   1.834 to 3.761    3.900
  TLM: β₂                                1.075   1.030   1.961 to 4.183    1.226
  TLM: α₀ (mm)                           −250    −122    −146 to 107       −229
  -------------------------------------- ------- ------- ----------------- -------

## []{#anchor-3}3.3 The fitted-floor model

The fitted-floor model fits *d* by least squares. It is Equation (3), with *d* fitted rather than set. Nothing about where the water goes is assumed, so its floor is a fitted level, not a measured one. It lies below the well's mean level, a median 1.7 m below ground on the comparison window, deeper than the median well's lowest reading (1.29 m), and below the deepest reading at more than half the wells (Figure 3; Section 4.7). Below it the drainage term runs backwards and returns water, which a free-draining dune aquifer does only if water rises from beneath.

This is, written one month at a time, the exponential-response model of Pastas (Collenteur et al., 2019), widely used open-source software for groundwater records, which is usually run daily. Pastas's response time *a* is the response time of Section 3.2, so β₃ = 1 − exp(−1/*a*); its gain and PET weight are combinations of β₁, β₂ and β₃ (Appendix B). Run at every well on the RAF Valley weather, the two forms give identical levels.

Fitted independently to the same wells on the full record, Pastas agrees with the fitted-floor model well by well (Figure B1): Spearman ρ is 1.00 for β₁, 0.97 for β₂ and 0.98 for β₃, on the 63 wells whose response time Pastas identifies. Pastas was written and tested independently of this study, so the agreement in order supports the fitting. It checks the fitting, not the model: two correct fits of the same model to the same record agree whether or not the model describes the aquifer. The values are offset, not only scattered: at the median well Pastas's β₃ is 0.84 times the fitted-floor model's and its response time 1.21 times as long. That is consistent with the difference in what is fitted: Pastas fits the levels, with an autoregressive noise model, while the fitted-floor model is fitted to the monthly changes.

The two fits weigh errors differently. The fitted-floor model is fitted one month at a time, each month starting from the level read the month before, so it minimises the error of a one-month step. Pastas fits the whole simulated run, with an autoregressive model for what the run leaves unexplained, so a departure that lasts several months counts for more. Which of the two returns the coefficients that made a record was tested on records simulated from known coefficients: five values of β₃ spanning the 56 wells where it is identified (Section 3.8), 0.09 to 0.26 a month, with those wells' own unexplained month-to-month error (0.10 m, lag-one correlation −0.17), readings rounded to 0.01 m and 100 records at each value, each fitted both ways. On a record of the comparison window's length, least squares on the monthly changes returns 1.20 times the true β₃ at the median value, and a response time 0.82 times the true one; Pastas returns 1.01 and 0.99 times. On 193 monthly changes, the full record's length, least squares returns 1.16 times the true β₃ and Pastas 1.01. Record by record, on the comparison window's length, Pastas's β₃ is 0.87 times least squares' (the median of each record's own ratio), against 0.82 on the record's comparison window (Section 4.7.4), so the two estimators' own behaviour accounts for most of the offset (about 71 %). Section 4.7.4 shows that the offset changes none of the paper's conclusions.

## []{#anchor-4}3.4 Fitting the drainage models

Both drainage models, the fixed floor and the fitted floor, are fitted by the same rules. A fit here is one estimate of a model's coefficients from one well's record over one stretch of months. It is a least-squares fit to the monthly changes, except where the well was found dry for longer than a month in that stretch: there the model is fitted by maximum likelihood, each such dry month entering only as a level below the bottom of the dipwell, and the reading after a dry spell predicted from the last reading before it rather than from the month before. The split-sample tests fit the months read and the filled months, by least squares, and score only the months read. Under the fitted floor, 15 of the 66 reference wells are fitted by maximum likelihood on the comparison window, and 16 on the full record. Fitting the split tests the same way, with dry months entered below the pipe, changes the fitted-floor model's median NSE from 0.77 to 0.76 forward and from 0.79 to 0.80 in reverse, and reverses no ordering.

Two rules are the fitted floor's alone. Its *d* enters the least-squares fit through an intercept, α~B~ = β₃·*d*, and is recovered from it. Its β₃ is held to at least 0.0001 a month; where the least-squares estimate falls below that, the well is refitted with β₃ at the bound, and β₃ is given no standard error. A fit held at the bound means the record does not identify the drainage there; the value is a limit, not a measurement. The fixed floor's β₃ is left free, and can come out negative (Section 4.6). No well reaches the bound on the comparison window, the full record or the 1989--96 hindcast. In Section 4.3 every well is refitted on shorter records, from 24 months to the full record, both to score a forecast from each length and to test whether β₃ is stable: 375 forecasts across the split, 379 within-record hindcasts (each a fit on the months after the split, run back over the months before it) and 1,526 fits for the stability test. Of those 2,280 fits, 47 reach the bound, none on a record longer than 80 months, and 42 of them at 9 main-forest wells. Only one of them forecasts usefully, a 24-month within-record hindcast at CEH32 (NSE 0.52); the rest of those that are run score an NSE of at most −0.75.

## []{#anchor-4}3.5 Free runs, starting levels and skill

Every test below is scored for the TLM, the fixed floor at 3.7 m and at mean high water, and the fitted floor. The water budget is set aside: nothing in it drains (Section 3.1), and the start of Section 4 shows where that leads. Each model is fitted to the same months at the same wells and run under the same rules. Every result is a free run. The coefficients are fitted to a record of weather and water levels. The model is then taken back to the start and run forward on the weather alone, each month from its own previous level. The observed level never enters again. Every run is scored by the NSE of the simulated level against the levels read. No free run is capped at the ground surface, except in the Ranwell test (Section 3.6).

A free run needs a level to start from. Runs over the modern record start from the well's first reading on the side being scored. Runs from 1930 start each drainage model at its steady level, h\* (Equation 4): the level at which, under the mean rainfall and PET of the whole climate record (December 1930 to February 2026, 71.5 mm and 53.0 mm a month), drainage would remove exactly what rain adds, less what evaporation takes, so that storage neither rises nor falls, with P and PET at those means:

h\* = *d* + (β₁·P − β₂·PET)/β₃. (4)

With β₃ at a median 0.100 a month at the 1989--96 wells, the start is forgotten within a few years: started 1 m higher or lower, the 1989--96 run does not change, so no other starting level would give a different result. The water budget and the TLM have no such level. Each starts from the well's mean observed level over the months it was fitted on, and its start is never forgotten. No other starting level would hold the TLM near the record: a different start moves its whole run by the same amount, and the run drifts metres from the readings whichever level it starts from.

## []{#anchor-5}3.6 Out-of-sample tests

Three tests take the model outside the months it was fitted on, and a fourth asks how much record it needs. The first splits the modern record at January 2018: the model is fitted on one side and run freely across the other, both ways, each run starting from the first reading on the side it is scored on.

The second and third reach back before the modern network. Both run each well's coefficients fitted on the comparison window, January 2018 to February 2026, as the projections do (Section 3.8), and both run the model from 1930, so the level it starts from is forgotten long before the scored years. The second is the Countryside Council for Wales record of 1989--96, read before the modern network existed, at 9 wells the network still reads, in seven years drier than any the fits contain. It is scored on whether the level is in the right place. Of those wells, 5 stood on open ground then and still do, and these are the open-ground wells of Section 4; NW11 and WMC3 were under forest, NW9 was open then and is under canopy now, and NW13 is open but 57 m from the forest edge. For 1989--96 all three models are also run from each well's first reading in that period, so that no result rests on where a run starts in 1930.

The third is Ranwell's readings of 1951--53 (Ranwell, 1959) at three sites whose positions are known only approximately. Each site is paired with modern wells in the same slack basin, so the model runs at a modern well, not at the pipe Ranwell read, and the two need not stand at the same level. The nearest of them to each site's placed position is its headline pairing, chosen by distance before any run; all 11 same-basin pairings are also scored. Each hindcast's mean offset, the mean difference between the run and his readings over the months when the water stood at least 0.05 m below the surface, is therefore removed. A flooded slack reads at the ground, so the run is then capped at the ground, and the test is scored on the seasonal swing.

The fourth asks how much record each model needs. Each well's β₃ was refitted on every non-overlapping placement of each length; its stable length is the shortest record from which the median departure from the full-record β₃ stays within 20 % at every longer length.

A last run measures the model's own error within the modern record (Section 4.7.1). One fitted-floor model, the open-dune rule, is fitted to the median level of the 37 open-dune wells that a grouping of the network's hydrographs by their similarity places clearly with the open dune, leaving out those on a boundary between groups or beside the forest edge, and is run freely from 1930.

## []{#anchor-5}3.7 Neighbouring wells

A gap in a well's record can be filled from its neighbours. Where two wells were both read, a straight line relating one to the other is fitted, and the line turns the donor's reading in a missing month into an estimate for the target. To test this, months that had been read were hidden and put back, twice, for two stretches of 54 months: one starting in March 2006, near the start of the record, and one ending in February 2026, the last month of the record. Every well of the 88 read in at least 80 % of a stretch was a target. Its hidden months were filled three ways: from the nearest well that correlates with it at r ≥ 0.95; from the best-correlated well; and from the fitted-floor model run on the weather, with the fixed-floor model run beside it. Each line was fitted only on months outside the hidden stretch (at least 48), and donors within 50 m of their target were left out as near-twins. Each method was scored by how far it missed the mean spring (March--May) level of each hidden year. The method was chosen by a rule set before the test: the smallest median miss over both stretches.

The direct test of transfer runs one well's fitted-floor coefficients, fitted before 2018 with their fitted floor borrowed with them, at its nearest neighbour (median distance 123 m), scored on the neighbour's record after 2018 against tolerances fixed in advance: 0.05 in r² and 0.05 m in median absolute bias.

## []{#anchor-6}3.8 Climate scenario

The projections take the UKCP18 probabilistic projections for Wales under the high-emissions scenario (RCP8.5; Met Office Hadley Centre, 2018): 3,000 joint samples of the change from 1981--2010. Each sample's changes are applied as winter (November--March) and summer (May--September) multipliers to the mean rainfall and PET of each calendar month of the record; April and October, between the two seasons, take the mean of the winter and summer multipliers. Rainfall takes the sample's own change. For the 2080s, summer rainfall changes by −24 % at the 50th percentile.

UKCP18 gives no PET, so its multiplier is made from temperature. Each month of the RAF Valley record from April 2005 to February 2026 is warmed by the sample's change in temperature for that calendar month, and its PET is worked out again by Thornthwaite's method. Each month keeps the heat index it had in the record; it is not recalculated from the warmer temperatures. The sample's PET multiplier for a season is the season's warmed PET, summed over the record, divided by its recorded PET. At the 50th percentile it raises PET in the 2080s by +34 % in summer and +44 % in winter. A manager can repeat this with a temperature record alone. Recalculated from the warmer temperatures, the larger heat index would damp the rise: it divides the temperature in the formula, and that outweighs the higher exponent it also gives (Section 4.8).

The change in level is worked out at each well from its fitted coefficients, without refitting. The sustained change in each calendar month is the level the model settles to once the changed climate has held for long enough, and the summer fall is its mean over May to September. For calendar month *m* (Appendix D.1):

Δh(*m*) = Σ (1 − β₃)*ᵏ*·Δ*q*(*m* − *k*) / \[1 − (1 − β₃)¹²\], *k* = 0, ..., 11. (5)

Three other PET methods are computed from the same samples for comparison: Thornthwaite with its heat index recomputed; Oudin's formula, which also needs temperature alone; and Penman--Monteith, from projected temperature, humidity and radiation, with wind held at today's. Projections are quoted at the 50th percentile of the samples, with the 10th to 90th. They are used with comparison-window fits (Table 2) at the 56 wells where β₃ is identified under both the fitted floor and the fixed floor at 3.7 m (55 of them for the floor at mean high water) (Section 3.2). They assume the coefficients hold under a climate the record has not seen.

# []{#anchor-6}4. Results

The water budget is set aside first. With no drainage, it keeps whatever surplus its fitted rain and evaporation coefficients leave. At one open-dune well, CEH18, fitted on the comparison window and run freely from its first reading, it drifts from the record (Figure 4). Run from 1930, it rises above the ground there (Figure 5); by 1989--96, at the 5 open-ground wells then read, it is 12.80 m too high (NSE −1,872). Over a few years from a measured level it can look adequate, but only because what its rain adds and its evaporation removes nearly balance over a short run; it is not tested further. The TLM, whose drainage is the same every month, also drifts there and falls metres below the record from 1930, while the fixed and fitted floors follow it (Figures 4 and 5). The tests then take the three models in-sample (Section 4.1), across the 2018 split (Section 4.2), on shorter records (Section 4.3), in the hindcasts (Section 4.4) and at neighbouring wells (Section 4.5).

![](Pictures/NRG_v1_153_48_12_water_budget.png){width="468.00pt" height="389.2028pt"}

Figure 4. The four models at CEH18, open dune. Top: monthly rainfall at RAF Valley, and PET by Thornthwaite's method (the models' forcing), Oudin's and Penman--Monteith's (to December 2023, where the hourly weather ends). Below: the observed level and each model's free run, fitted on the comparison window, January 2018 to February 2026 (shaded), and started at the first reading. The NSE in the legend is over every reading from the first; over the comparison window alone the two floors score 0.80 and 0.83, as in Figure 5. The water budget drifts from the record and the TLM runs below it; the fixed and fitted floors follow it.

![](Pictures/NRG_v1_153_48_13_open_dune_mean_1930.png){width="468.00pt" height="244.3272pt"}

Figure 5. The four models at CEH18, open dune, run from December 1930 on the RAF Valley weather. Each is fitted at the well on the comparison window, January 2018 to February 2026 (shaded); the two floors start at equilibrium (Section 3.5), the water budget and the TLM at their mean level over the fitting period. The water budget, without drainage, rises to 16.87 m above the ground; the TLM, draining the same amount every month, falls to 11.48 m below it; both floors stay with the observed level (black), with NSE 0.80 for the fixed floor at 3.7 m and 0.83 for the fitted floor over the comparison window.

## []{#anchor-6}4.1 In-sample: what the drainage term adds

At each reference well the three models were fitted on the comparison window. Each was then run freely over the same months from the first observed level (Table 3, Figure 6). The test is in-sample: it asks whether a model that has seen the months can reproduce their trajectory without being corrected by them.

**Table 3.** Free-running skill of the three models (the fixed floor at both its depths), each fitted per well on the reference well's 98-month comparison window and scored over the same months. Median NSE; NSE \> 0 is the number of wells with NSE above zero. The coastal and main forest are the named sets of Section 2; the two other forest wells count in All wells only, so the rows do not sum. The fixed floor is at 3.7 m below ground (depth) or at each well's depth to the sea at mean high water (MHW). CEH28 and D25, both on the open dune, have fewer than 80 fitted months in the window and are left out, so the table has 64 wells, not the 66 of the other tests.

  ---------------- ---- ------- ------- ------- ------- ---- ---- ---- ----
  Open dune        48   0.364   0.769   0.706   0.836   40   48   48   48
  Coastal forest   5    0.538   0.821   0.816   0.810   5    5    5    5
  Main forest      9    0.437   0.644   0.549   0.692   9    8    9    9
  All wells        64   0.387   0.762   0.696   0.827   56   63   64   64
  ---------------- ---- ------- ------- ------- ------- ---- ---- ---- ----

![](Pictures/NRG_v1_153_08_lcsc_07_wellset_mean_free_run.png){width="425.19pt" height="480.0000pt"}

Figure 6. The runs Table 3 scores, by well set: the mean observed level (black) against the mean of each model's free run. Each model is fitted per well on the comparison window, January 2018 to February 2026, and run once, without a break, from the first observed level through any gap in the record, scored on every month read; months in which a well was found dry are not scored. Means are over the wells read each month: open dune 48 wells, at least 43 read; coastal forest 5, at least 4; main forest 9, at least 6. Fitted-floor model in green, fixed-floor model at 3.7 m in grey (dashed), TLM in orange (dotted); each legend gives the set's median NSE.

Run freely, the TLM drifts (Figure 4). Across the 64 wells its median NSE is 0.39, and it is negative at 8 wells, where a constant at the observed mean would do better. The constant is doing the work a drainage term should: it removes, on average, the surplus that the budget would otherwise keep. Letting drainage depend on the level raises the median to 0.76 with the floor fixed at 3.7 m and 0.70 at mean high water; fitting the floor raises it to 0.83. No model represents what the trees do to the water, and the main forest is not predicted (Section 5.2). The large step is the drainage term, which pulls the level back towards its mean. Between the floors the difference is small, and in-sample part of it is the fitted floor's extra coefficient: the TLM and the fixed-floor model each fit three numbers, the fitted-floor model four. Which floor forecasts better is decided on the months a model has not seen (Sections 4.2 to 4.4). The coefficients each model fits, by well set, are given in Table 2.

## []{#anchor-6}4.2 Across the 2018 split

Fitted before January 2018 and run freely over the years after, the fitted-floor model's median NSE is 0.77. Fitted after and run back over the years before, it is 0.79 (Figure 7; every well in Appendix A). The fixed-floor model scores 0.60 and 0.69 with the floor at 3.7 m, and 0.45 and 0.52 at mean high water; the fitted-floor model is the better of the two at 95 % of wells forward and 79 % in reverse. A single shallower floor comes close: fixed at 1.7 m at every well, the median fitted floor's depth, the fixed-floor model scores 0.74 and 0.78. It is the depth of the floor, not fixing it, that costs the forecast at 3.7 m. That depth was read from fits on the comparison window, which is the forward test's side of the split, so it is not a wholly out-of-sample choice. The TLM fails out of sample: −0.66 forward and −0.17 in reverse, and it is negative at 39 of 66 wells forward and 40 in reverse. Starting each run instead at the model's own equilibrium in 1930, as the hindcasts are run (Section 4.4), so that the model must find the level for itself, moves none of these medians by more than 0.03: the fitted-floor model scores 0.77 and 0.79, the fixed-floor model 0.57 and 0.66, and the fitted-floor model is the better of the two at 94 % of wells forward and 83 % in reverse. The split scores do not depend on starting each run from a known level.

![](Pictures/NRG_v1_166_50_56_split_model_b.png){width="468.00pt" height="470.5080pt"}

Figure 7. The split-sample test at January 2018, across every well. Rows: the open dune (50 wells), the coastal forest (5) and the main forest (9). Left: each model fitted to the years before the split and run forward over the years after; centre: fitted to the years after and run back over the years before. Each line is, month by month, the median over the set's wells of the model's level less the level read (m; above zero, the model is too high); months filled in a record are not counted. The fitted-floor model (green) and the TLM (orange) are drawn with the band holding the middle 80 % of wells (10th to 90th percentile); the fixed-floor model of Section 3.2 is drawn as its median only, with the floor at 3.7 m (grey, dashed) and at mean high water (dark grey, dashed). One vertical scale throughout; a break in a line is a month no well was read. Right: each well's NSE forward against its NSE in reverse, one marker per well and model (a point on the diagonal scores the same both ways); an NSE below −1.5 is drawn at −1.5, and the number of such points is given under each panel. Every well's own run is in Appendix A.

On the open dune the fitted-floor model scores 0.79 and 0.80, and in the coastal forest 0.78 and 0.79. Under the main forest every model fails: the fitted-floor model scores 0.13 forward and 0.22 in reverse, and the TLM −2.15 and 0.03. The split at January 2018 falls a month after the December 2017 clearfell beside the main forest, felled in winter when the trees draw little water, so at the felled well and the wells beside it the forecast runs across a change the model does not know about. That touches a handful of wells, not the main forest as a whole, and it cannot explain the main forest's failure, which is the same running back, from coefficients fitted after the felling.

## []{#anchor-6}4.3 How much record each model needs

The fitted-floor model needs less record for a forecast than might be expected. Fitted on only 24 months before 2018, its median forward NSE is already 0.71, against 0.77 from all of it (Figure 8a). On the same 24 months the fixed-floor model falls to −0.09 with its floor at 3.7 m and to −0.97 at mean high water, and the TLM to −6.1. With its floor at 3.7 m the fixed-floor model first reaches a median of 0.5 on 80 months, and 0.60 on the whole record before 2018; at mean high water it stays at or below 0.45 at every length tested. The TLM is negative at every record length tested, and at its full length it is the −0.66 of Section 4.2.

The drainage coefficient settles more slowly than the forecast. For a stable β₃ (Section 3.6), the fitted-floor model needs 60 months at the median well (63 of the 66 wells; under the main forest CEH13 and CEH14 do not settle within the lengths tested; N~β3~ in Table 2; Figure 8b, drawn over all 66), and β₃ is identified on only 50 % of 24-month placements. The fixed-floor model needs 36 with its floor at 3.7 m and 36 at mean high water: a set floor cannot trade against β₃, so β₃ is pinned on less record. Under the main forest the fitted-floor model's β₃ settles at only 7 wells, at a median of 144 months.

A short record therefore gives the fitted-floor model a forecast before it gives a settled coefficient. The fixed-floor model gives the reverse.

The hindcasts of Section 3.6 ask the same of a short record. On Ranwell's 1951--53 seasons, 24 months of a well's record give, at the three headline pairings, 0.80 from the end of the record and 0.81 from its start, against 0.83 from the comparison window (Section 4.4). Over the drier period of 1989--96, fitted on shorter records, from 24 months up and from either end of the modern record, the fitted-floor model puts the open-ground water table between 0.12 m too low and 0.21 m too high at the median well; the highest on 36 months from the end. The last 24 months alone put it 0.02 m too high, at the 3 of the 5 open-ground wells with enough readings for a fit; NW3 and NW6 were dry in part of those months. Of the 16 medians, one for each length at each end, 15 lie within the model's largest error over any 84-month span of the modern record, 0.19 m (Section 4.7.1), compared at full precision rather than at the two decimals quoted.

![](Pictures/NRG_v1_153_50_06_record_length_paper.png){width="468.00pt" height="216.1547pt"}

Figure 8. How much record each model needs. (a) The median NSE of the forward split-sample forecast (Section 4.2) against the months fitted before January 2018, for the TLM (orange, dotted), the fixed-floor model with its floor at 3.7 m (grey, squares, dashed) and at mean high water (grey, diamonds, dash-dot) and the fitted-floor model (green); the last point is the whole record before the split. TLM medians below the axis are marked at its foot with their values. (b) For the three drainage models, the median over the wells of each well's median departure of β₃, refitted on every non-overlapping placement of each length, from its full-record value; dotted: the 20 % tolerance of Section 3.6. Each well's stable length is found well by well, so N~β3~ (Table 2) need not lie where a median curve crosses the line.

## []{#anchor-6}4.4 The hindcasts

In the hindcasts each well free-runs from 1930 on its own present-day coefficients, and its levels over 1989--96 and 1951--53 are scored against readings that no fit has seen. The run is long so that the starting level is forgotten before the scored years: the 1989--96 levels do not depend on it. The coefficients are those of today's aquifer, so the test asks whether today's aquifer, given that era's weather, reproduces the levels then recorded; it is not a reconstruction of the aquifer as it was. These hindcasts carry the out-of-sample evidence of this section and of Section 4.7.

Over 1989--96, with each well's coefficients fitted to its last 98 months of record up to February 2026, the models are compared at the 5 wells on open ground (Figure 9); the wells under forest, and NW13, open but 57 m from the forest edge, are reported separately, because none of the three models represents what the trees do to the water, and under forest all three fail. On open ground the fitted-floor model puts the water table 0.14 m too high at the median well, with NSE 0.44. The fixed-floor model at 3.7 m is 0.30 m too low, with NSE −0.17, and at mean high water 0.37 m too low, with NSE −0.66. The green band in Figure 9 reruns the fitted-floor model with β₁ raised by up to 10 %, a range set before the run because the rainfall response fell beside the felling and at the coastal controls (Appendix D.2), so β₁ was plausibly larger in 1989--96 than now.

Under forest the order reverses (every forest well in Appendix E). At NW11, forest throughout, and WMC3, forest in 1989--96 and clear-felled in December 2017, the fixed-floor model at mean high water scores −0.08 and −0.18, and the fitted-floor model −3.78 and −8.98, 0.51 m and 0.52 m too high. NW9, open in 1989 and under canopy now, and NW13, beside the forest edge, are also too high under the fitted floor, and across the open wells, NW13 included, its score rises with distance from the forest edge (Spearman ρ = 0.94, p = 0.017). At the 4 wells with a forest history both fixed floors come nearer the readings than the fitted floor, which is 0.35 to 0.52 m too high there (Figure 9, last panel), but 3 of them read at the bottom of the dipwell at times, WMC3 for most of the period, so the comparison there is less certain. The fixed floors run lower than the fitted floor at every well, so they land nearer where the water stood lower than the modern record puts it, as under the trees; on open ground the fitted floor is the nearest at 4 of the 5 wells. Pooled over all 9 wells, the fixed-floor model at 3.7 m is only 0.02 m out at the median, but that is wells too dry on open ground balanced by wells too wet under forest.

![](Pictures/NRG_v1_167_39_04_hindcast.png){width="396.66pt" height="440.0000pt"}

Figure 9. The per-well hindcast of 1989--96. Each well free-runs from 1930 on fitted-floor coefficients fitted to its last 98 months of record, which do not overlap the period, and is compared with the Countryside Council for Wales readings. The panels are grouped by land cover: open ground; NW13, open ground beside the forest edge; forest in 1989 (NW11, forest now, and WMC3, clear-felled in December 2017); and NW9, open in 1989 and under canopy now (Section 4.4). The grey lines are the fixed-floor model of Section 3.2, with the floor at 3.7 m (dashed) and at each well's depth to mean high water (dash-dot). They are the other candidate's answer in a drier climate (Section 4.8); it is not the forecast this paper recommends. The green band is the fitted-floor model with β₁ raised by up to 10 %, allowing for a stronger response to rain in 1989--96 than now. Flat stretches at the foot of a well are readings at the bottom of the dipwell: the water was lower still. The last panel gives each well's mean error over 1989--96, the model less the readings, so a positive error is a model too high: the fitted-floor model (green dots) and the fixed-floor model at 3.7 m (open squares) and at mean high water (open triangles), with the open-ground wells above the dotted line. The grey band is the range of the fitted-floor model's error at the median open-ground well over the 14 spans of 84 months in the modern record (Section 4.7.1).

Run from each well's first reading in 1989--96 rather than from 1930, the fitted-floor model's results barely move: it scores 0.44 on open ground. The fixed-floor model's score moves, from −0.17 to 0.07, close to zero but still below it. The TLM, run the same way, is 1.47 m too low, with NSE −35, and at the 2 forest wells its median NSE is −25. Run from 1930, as the other models are, it is 6.29 m too low, with NSE −552: its constant, fitted to 2018--2026, removes more each year than the weather of the decades before supplied, and the difference accumulates.

On Ranwell's seasons the fitted-floor model does well at the headline sites (Figure 10). With each hindcast's mean offset removed, its median NSE is 0.83 at the three headline pairings, against 0.46 for the fixed-floor model at 3.7 m and 0.58 at mean high water. The lead in the median holds on those three pairings only: over all 11 (Table C1), the fitted-floor model scores 0.67, the fixed-floor model 0.57 at 3.7 m and 0.73 at mean high water. The seasonal timing is reproduced at all three sites. The 1951 summer draw-down is under-predicted at two of them, and the 1953 recession over-predicted.

![](Pictures/NRG_v1_138_44_07c_hindcast_paper.png){width="468.00pt" height="424.2700pt"}

Figure 10. Ranwell's 1951--53 monthly mean levels at the three headline sites (black) against the free run at the paired well of the fitted-floor model (green) and of the fixed-floor model, with its floor at 3.7 m (grey, dashed) and at mean high water (grey, dash-dot), each on coefficients fitted to the last 98 months of the well's record. Each run's own mean offset, Ranwell's mean level less the run's over the months he read the water at least 0.05 m below the surface, is added to it, so the figure scores the seasonal swing, not the level, and each run is capped at the ground surface (dotted). Lines break where a month has no reading. Site 8 was read in 1951 only, in 10 months.

The two results do not conflict: the seasons test scores the swing about the mean, and the drier period scores the mean itself. Section 4.7 sets that error beside the model's error over spans of the same length in the modern record.

## []{#neighbouring-wells}4.5 Neighbouring wells

Copying from the nearest well did best, and was adopted (Figure 11a; Figure 12 shows one well from each stretch, hidden and refilled). Over both stretches it missed the hidden spring levels by a median 0.041 m, against 0.091 m for the fitted-floor model run on the weather and 0.143 m for the fixed-floor model at 3.7 m; the best-correlated well did almost as well (0.043 m). These medians are each over the wells a method could fill. Over the wells all four methods could fill, the early stretch, which holds the high water levels of 2006--08, was the harder: at its 10 wells the nearest well missed by 0.084 m and the fitted-floor model by 0.207 m, against 0.037 and 0.082 m at the late stretch's 69. The further the donor, the larger the miss (Figure 11b; Spearman ρ = +0.61 over the 182 misses of both neighbour methods in both stretches). With the adopted method, 72 of the 88 wells gain 4,721 filled months, and 28 gaps have no suitable donor and stay empty. No fit in this paper uses them: this tests the repair of a record, not prediction.

![](Pictures/NRG_v1_164_51_10_gap_fill_nearest.png){width="468.00pt" height="224.6400pt"}

Figure 11. Filling gaps from neighbouring wells (Section 4.5). (a) How far each method missed the hidden spring level, in a stretch before 2018 (red: March 2006 to August 2010) and one after it (blue: September 2021 to February 2026), with donors within 50 m of their target left out; bars are medians, on a log scale, with the number of wells under each. The bars are taken over different wells; over the 19 wells both neighbour methods could fill in the early stretch, each missed by a median 0.075 m, and over the 10 wells all four methods could fill, by 0.084 m (nearest well), 0.078 m (best-correlated), 0.207 m (fitted-floor model) and 0.183 m (fixed-floor model at 3.7 m). The model bars are the fitted-floor model and the fixed-floor model at 3.7 m, run on the weather. (b) The same misses against the distance from donor to target, for the nearest-well and best-correlated methods; the dashed line is the 50 m cut-off. Neighbours under 50 m (shaded) are shown for context and are left out of (a). The donors more than 1 km away are all in the early stretch, when fewer wells were read.

![](Pictures/NRG_v1_153_51_11_gap_fill_example.png){width="468.00pt" height="355.6800pt"}

Figure 12. What a filled record looks like: one well from each test stretch of Figure 11, its readings hidden and refilled as the test does. Each panel shows the well whose miss with the adopted method, copying from the nearest well, is closest to its stretch's median miss, among the wells all four methods could fill. (a) NW7, readings hidden from March 2006 to August 2010 (shaded), filled from its nearest well, CEH9, 314 m away (blue), and from its best-correlated well, CEH1, 402 m away (orange, dashed). (b) CEH16, hidden from September 2021 to February 2026, filled from NW9, 70 m away, which is both its nearest and its best-correlated well, so the two fills are one line. Green: the fitted-floor model run on the weather. Black: the readings, shown through the hidden stretch for comparison. Circles are the observed spring means, diamonds the nearest-well fill's. Averaged over the hidden springs, the nearest well missed by 0.083 m at NW7 and 0.037 m at CEH16. At NW7 the best-correlated well missed by 0.116 m, although its line follows the 2007--08 peaks more closely, and the fitted-floor model by 0.245 m. At CEH16 the fitted-floor model missed by 0.060 m. The stretch medians are 0.075 and 0.037 m (Figure 11a).

Transfer holds across the open dune: median r² 0.82 against 0.83 on the wells' own coefficients, and median absolute bias 0.10 m against 0.07 m. In the forest the shape transfers (0.68 against 0.69) and the level holds, narrowly: median absolute bias 0.22 m against 0.18 m, a difference of 0.045 m inside the 0.05 m tolerance. Over the drier period of 1989--96, on open ground, a neighbour's coefficients put the level a median 0.04 m too high, and 0.12 m out in absolute terms against 0.14 m on each well's own (NSE 0.46 against 0.44; median distance 210 m).

## []{#anchor-7}4.6 Where the fixed floor does better

The fixed-floor model does better than the fitted-floor model on two things: its β₃ settles on a shorter record, 36 months at the median well against 60; and its β₃ is identified at 3 of the 9 main-forest wells, where the fitted-floor model's β₃ is identified at none. Both come from fixing the floor: a set floor cannot trade against β₃ (Section 4.7.2).

It did not, however, deliver the physics it was built for. At one main-forest well, CEH14, the 3.7 m floor still returns a negative β₃ and the free run diverges: the fit needs water from beyond the rain on the well, which may come from the dune ridge beside it, but the record cannot show that. NSE −10.95, against 0.06 with the floor at mean high water, 0.39 for the TLM and 0.50 for the fitted-floor model. Its closer median on the drier period does not survive separating the open ground from the forest (Section 4.4).

## []{#anchor-7}4.7 Diagnostic checks

### []{#anchor-7}4.7.1 The drier-period bias

The model puts the 1989--96 water table 0.14 m too high at the median open-ground well (Section 4.4). That is higher than any modern span put it: over those spans the model was at most 0.05 m too high. To measure the error over a modern span, the model was run the same way at the same wells over each 84-month span of the modern record that ends before the fit window, 84 months being the length of the 1989--96 record: 6 spans, starting each May from 2005 to 2010 and so overlapping, the last ending in April 2017. In those spans the rainfall less PET was within 46 mm a year of the modern record's mean, and the model was between 0.19 m too low and 0.05 m too high at the median well. 1989--96 was 110 mm a year drier, and the model runs higher there than over any of the 14 spans the modern record holds, starting each May from 2005 to 2018, those that overlap the fit window included. Yet the driest of the 6 earlier spans put it 0.19 m too low, and the driest span of all, which overlaps the fit window, 0.01 m out. The years before the fit window test the other side. Over 2005--09, when the levels were the highest on record, the model run the same way put the water table 0.27 m too low at the median of the 16 open-ground wells read then, lower than over any modern span, and too low at every one of them; started from each well's first reading it was still 0.17 m too low. Its cause is not resolved. Other estimates of evaporative demand, among them a Penman--Monteith built from the station's hourly wind, humidity and radiation, do not account for it, and each well's own model, run forward on the weather, reproduces only part of the fall that ended it. A lake level, the maturing canopy and grazing remain untested, for want of records from those years.

The model's own error shows within the modern record, where the warren changed little. Run freely from 1930, the open-dune rule (Section 3.6) matches the median level of the 37 open-dune wells it is fitted on to within 0.01 m over 2010--26, but sits above it by 0.11 m over 2012 and 0.12 m over 2019 (Figure 13; its coefficients are fitted to those wells, so the agreement shows the fit, not the model's skill), years in which neither the vegetation nor the coast changed enough to account for it. The departure is at most weakly larger after a drier year (Spearman ρ = −0.14 against the preceding twelve months' rainfall less PET): not every dry year shows it, and over spans the length of the 1989--96 record the driest modern spans do not.

![](Pictures/NRG_v1_153_47_06b_free_run_vs_wells_paper.png){width="468.00pt" height="209.3684pt"}

Figure 13. The open-dune rule (Section 3.6) run freely from 1930 on the RAF Valley weather (green), against the median of the 37 open-dune wells the rule is fitted on, in months with at least 20 of them read (black), over the years the wells were read. The rule's coefficients are fitted to these wells, so the figure shows the fit, not out-of-sample skill. The rule is not capped at the ground surface, so it rises above it in the wettest winters (2013, 2016). Water table relative to the ground surface.

Three other explanations were checked, and none is shown to account for the bias (Appendix D.2). A change in the coefficients since then was tested at 17 wells fitted either side of the December 2017 clearfell. Where felling reached a well it would set the hindcast too high, the direction of the bias, but the open-ground wells are all at least 275 m from the forest. The rainfall response also fell, by 13 % on average, at the 2 coastal controls, CEH17 and CEH19, away from the felling (p = 0.11, not significant), so the coefficients are not shown to hold everywhere. Penman--Monteith in place of Thornthwaite would raise the modelled level further, by about a tenth of the bias. The retreat of the coast would leave the model too low nearest the sea, but its error shows no trend with distance from the coast (Spearman ρ = 0.17, p = 0.68).

### []{#anchor-8}4.7.2 What the fitted floor is

The fitted-floor model's β₃ and its floor *d* trade against each other: on the full record their least-squares estimates correlate at 0.79 at the median well (*d* is a level, negative below ground, so a larger *d* is a shallower floor), and positively at 65 of the 66 wells. The readings lie mostly near each well's mean level, so the record fixes how fast the water drains at that level, β₃·(h − *d*), but not β₃ and *d* separately: a larger β₃ with a shallower floor fits almost as well as a smaller β₃ with a deeper one. The floor, and with it the intercept α~B~ = β₃·*d* through which it is fitted (Section 3.4), is therefore fitted rather than physical. It lies below most of the readings, a median 1.7 m below ground on the comparison window, against a lowest reading of 1.29 m at the median well.

Sampled at the surveyed wells, the LiDAR terrain model from Natural Resources Wales and the Welsh Government reads a mean 0.37 m high on open dune; moving the floor by 0.50 m, more than that bias, changes the fixed-floor model's median split NSE by 0.02 and its response time by 1.9 months.

### []{#anchor-8}4.7.3 The main forest

Away from CEH13 and CEH14, the two models agree on β₃ under the main forest: 0.010 to 0.039 with the floor fixed at 3.7 m and 0.011 to 0.037 with it fitted, and they score alike across the split (median NSE 0.22 and 0.25 forward and back, against 0.23 and 0.25).

The split test's largest disagreement is in the main forest. Run back over 2010--2017 on coefficients fitted after the split, the fitted-floor model puts its wells a median 0.26 m too high, and run forward it puts them 0.28 m too low, against no more than 0.09 m on the open dune and 0.04 m in the coastal forest. All 9 main-forest wells are too low going forward under every model, and 8 of the 9 too high going back. The main forest therefore stood lower for its weather before 2018 than after, and the gap widened through the earlier years, from 0.12 m in 2010 to 0.68 m in 2017. It is not the December 2017 clearfell. The offset is the same at the 2 main-forest wells beside the felling (0.27 m) as at the 5 unfelled forest controls (0.24 m); CEH13 and CEH14 are not among the clearfell test's wells, and the clearfell test (Section 4.7.1; Appendix D.2) finds the rainfall response unchanged at those controls. Its cause is not identified here, and the record cannot separate four explanations, each of which records this paper does not use could test: a change in the canopy's interception or transpiration, through thinning, windthrow or age, where the model holds a fixed share (Section 2); a change in drainage within the forest, such as ditches cleared or blocked; movement of the dipwells or of the levels they are read from; and storage that carries over several years, below the water table or at the forest's boundaries, longer than one store can represent. The long response times Pastas fits there (Section 4.7.4) are consistent with the last. For the model, it means that a fit made on one side of a shift in the forest's base level misplaces the other side by about that much.

### []{#anchor-8}4.7.4 With Pastas's own coefficients

Section 3.3 shows that Pastas fits the same model with different values. On the comparison window, at the median of the 50 wells it identifies, its β₃ is 0.82 times the fitted-floor model's, its response time is 1.24 times as long and its gain is 1.26 times as large. So the three out-of-sample tests were repeated with Pastas's own coefficients. Pastas was fitted afresh on each window, with its autoregressive noise model. It was scored on its simulation without the noise model, on the same wells, months and scoring as the fitted-floor model.

On the wells both models identify, the median NSE of the split test moves by 0.000 forward and 0.001 in reverse. Forward, Pastas scores 0.77 and the fitted-floor model 0.77, on 60 wells; in reverse, Pastas scores 0.81 and the fitted-floor model 0.81, on 50 wells. Over all 66 wells, Pastas scores 0.77 and 0.79. In the 1989--96 hindcast on open ground, Pastas scores NSE 0.45, against 0.44, and puts the water table +0.11 m too high, against +0.14 m. Pastas puts the median summer fall in the 2080s at 0.39 m on the 50 wells it identifies, and 0.40 m on all 56 wells of the projections; the fitted-floor model gives 0.37 m. In the 2050s Pastas gives 0.19 m, against 0.18 m.

Two values move by about 0.03 m: the 1989--96 bias and the 2080s fall. Both move the way Pastas's slower drainage predicts, and neither crosses the fixed-floor model. Of the 14 orderings and signs the paper's conclusions rest on, none is reversed (Table B1). These include the fitted floor beating the fixed floor across the split, a positive bias on open ground, the fixed floor at mean high water doing better under forest, and a smaller summer fall than the fixed floor's. A reader who fits Pastas instead of the fitted-floor model reaches the same conclusions.

The one difference is under the main forest. There Pastas scores 0.44 forward and 0.45 in reverse, against the fitted-floor model's 0.13 and 0.22 (Section 4.2). Pastas does not resolve these wells, however. It identifies only 3 of the 9 wells forward, and 0 in reverse; Pastas's forward response times at the 9 wells run from 20 to 329 months, most of them longer than the record can determine. Memory that long partly follows the multi-year shift in the forest's base level described above. It is not evidence that the main forest can be forecast. The forest wells are not projected (Section 4.8).

## []{#anchor-9}4.8 Projected summer levels

Under the scenario of Section 3.8, in the 2050s the median sustained fall of the summer level is 0.18 m (0.03 to 0.33 m from the 10th to the 90th percentile). The 2050s scenario lowers the annual water balance (rainfall less PET) by 117 mm a year. That is about as much as the drier period of 1989--96 fell below the modern record (110 mm a year), so this projection sits inside the range the hindcast has tested, and carries its error. In the 2080s the median fall is 0.37 m (0.13 to 0.60 m), under a scenario that lowers the annual water balance by 238 mm a year. That is the whole of the modern surplus of rainfall over PET (238 mm a year, 2005--26), and beyond anything in the record.

The record cannot say whether these falls are too small: the one drier period puts the model too high, by less than its largest error over any modern span of that length but higher than over any of them (Section 4.7.1). The fixed-floor model, the other candidate, puts them at 0.23 and 0.47 m, and at mean high water at 0.29 and 0.58 m. These are the falls under each scenario's central change (Table 4); Figure 14 shows the median over its samples instead, and at mean high water the two differ by up to 0.03 m. Its smaller β₃ makes a lasting change in rain or evaporation move its settled level further, and its slower return carries a summer deficit forward. It is quoted beside every projection as the other candidate's answer; it is not the forecast this paper recommends. The main forest is not projected.

The PET method moves the projection as much as the choice of model does (Figure 14). Penman--Monteith, which also follows humidity and sunshine, gives falls of 0.17 m in the 2050s and 0.37 m in the 2080s: about the same as Thornthwaite with its heat index kept as recorded. The agreement is in the fall, not in the evaporative demand. At the 50th percentile, in the 2080s, Thornthwaite with its heat index kept as recorded raises PET by +34 % in summer and +44 % in winter; Penman--Monteith raises it by +40 % and +17 %. Thornthwaite leaves out the drier air and stronger sunshine of the projected summers, and keeping its heat index lets temperature raise PET more than a recomputed index would. Here, on this ensemble, the two cancel in the summer fall; at another site or under another ensemble they need not. The two temperature formulas left to follow the warming give less: Oudin about two-thirds of the fall (0.67 and 0.67 times), 0.12 and 0.24 m, and Thornthwaite with its heat index recomputed a little over half (0.54 and 0.59 times), 0.10 and 0.22 m.

Oudin's formula serves the fits as well as Thornthwaite's: with it, the fitted-floor model scores 0.78 and 0.80 across the split on the open dune, against 0.79 and 0.80 with Thornthwaite's, and since it is drawn from the same temperatures it is a check, not an independent forcing. Its PET grows only in proportion to the temperature plus 5 °C, so it does not see the drier air and stronger sunshine that UKCP18 projects for summer. Recomputing Thornthwaite's heat index damps its own response: the warmer the record, the larger the index that divides each month's temperature, and that outweighs the higher exponent the index also gives.

![](Pictures/NRG_v1_153_50_61_projection_by_pet_method.png){width="468.00pt" height="222.9409pt"}

Figure 14. The projected summer fall of the water table under UKCP18 RCP8.5, in the 2050s (left) and the 2080s (right), with PET worked out four ways: by Thornthwaite's method with its heat index kept as recorded (the method of Section 3.8), by Penman--Monteith, by Oudin's formula, and by Thornthwaite's method with its heat index recomputed. Each marker is the 50th percentile over the 3,000 UKCP18 samples of the median fall over the 56 wells where β₃ is identified under the fitted floor and the fixed floor at 3.7 m (55 of them for the floor at mean high water), and the bar runs from the 10th to the 90th percentile. These are medians over the sampled changes, while Table 4 applies the central change, so the two can differ, by up to 0.03 m at mean high water. Green: the fitted-floor model; grey: the fixed-floor model with its floor at 3.7 m (squares, dashed) and at mean high water (diamonds, dash-dot).

Table 4 sets the three models side by side on every test in this paper.

**Table 4.** The three models (the fixed floor at both its depths) on every test in this paper. Medians over the reference wells unless stated. Free-run NSE: in-sample over the comparison window (Section 4.1). Split-sample NSE: fitted on one side of January 2018 and run freely across the other (Section 4.2). Ranwell: NSE after each hindcast's mean offset is removed, the nearest pairing at each of the three sites, and over all 11 same-basin pairings (Section 4.4). 1989--96 bias: modelled less observed level, + = too wet (Section 4.4); open-ground and forest wells reported separately. Record for a stable β₃ (N~β3~, as in Table 2): Section 4.3. Summer fall: UKCP18 RCP8.5, at the 56 wells where β₃ is identified under the fitted floor and the fixed floor at 3.7 m (55 of them at mean high water; Section 4.8). ---: not computed. The TLM is not run on Ranwell's seasons: those runs start from a steady level in 1930, and the TLM has none to start a free run from. The record for a stable β₃ at mean high water is on the same test as Section 4.3. The TLM's three 1989--96 entries are from runs started at each well's first reading; run from 1930 it drifts metres (Section 4.4).

  ------------------------------------------------------------------- ------------- ------------- ------------- ------- --------------------------------
  Free-run NSE, comparison window                                     0.83          0.76          0.70          0.39    Fitted
  Split-sample NSE, forward                                           0.77          0.60          0.45          −0.66   Fitted
  Split-sample NSE, reverse                                           0.79          0.69          0.52          −0.17   Fitted
  Forward NSE from two years of record                                0.71          −0.09         −0.97         −6.1    Fitted
  Ranwell 1951--53 seasons, nearest pairing at each of 3 sites, NSE   0.83          0.46          0.58          ---     Fitted
  Ranwell 1951--53, all 11 pairings, NSE                              0.67          0.57          0.73          ---     MHW
  1989--96 NSE, 5 open-ground wells                                   0.44          −0.17         −0.66         −35     Fitted
  1989--96 level bias (m), 5 open-ground wells                        +0.14         −0.30         −0.37         −1.47   Fitted
  1989--96 NSE, 2 forest wells (NW11, WMC3)                           −6.38         −2.48         −0.13         −25     None forecasts; MHW least bad
  CEH14 free-run NSE                                                  0.50          −10.95        0.06          0.39    Fitted
  Record for a stable β₃, N~β3~ (months)                              60            36            36            ---     Fixed
  Summer fall, 2050s / 2080s (m)                                      0.18 / 0.37   0.23 / 0.47   0.29 / 0.58   ---     quoted beside the fitted floor
  ------------------------------------------------------------------- ------------- ------------- ------------- ------- --------------------------------

# []{#anchor-9}5. Discussion

## []{#anchor-9}5.1 Which model to use, and why

The fitted-floor model is the one to use. It forecast best on every test within the recorded climate, from the full record and from two years of it, and it reproduced the seasons of another climate best, taken over the pairings nearest Ranwell's sites, though not at every pairing. It was closest on the drier period on open ground. A model without a level-dependent drainage term drifts on every free run, so a forecast needs one. What a short record does not give is a settled drainage coefficient, and with it the response time that decides how far a dry summer carries into the next year; that needs several times as much record.

The fixed floor's advantages are narrower than they look. It settles its drainage coefficient on less record, and identifies it at a few main-forest wells, only because its floor is set by rule; the coefficient it settles on makes the water table answer too slowly, and where it comes closer on the drier period, it does so only on average, by putting open ground too low and forest too high. Fixed at the depth the fitted floors take, it forecasts nearly as well, so what harms it is a floor set too deep, not the fixing; but that depth comes from the record being forecast. Its one remaining use is as the other candidate's answer in a drier climate.

## []{#anchor-9}5.2 Limits of the fitted-floor model

The model describes the warren as it is now. Its coefficients are fitted to the modern record, so a hindcast asks how today's warren would have responded to an earlier climate, not how the warren of that time did. The warren has changed since: the forest has grown, been thinned and been felled, the coast has retreated, slacks have been scraped, and the climate is warmer. Where a hindcast departs from the old readings, part of the departure may be the warren's change rather than the model's error. The forest wells of 1989--96 show it most clearly (Section 4.4): NW9 was open ground in 1989 and now stands under poplar and birch, regenerated naturally in a clearing not planted with pine, and WMC3 was felled in 2017. The model also does not represent the canopy as a store that fills and empties, or trees drawing water from the water table, and either could explain why the wells under forest in 1989--96 hindcast too high; neither is tested here. Within the modern record, where the warren changed little, the model's own error is of the same order (Section 4.7).

If a drier climate does pull the model too high (Section 4.7), the cause would be its single time scale. The fitted-floor model returns quickly to a base learned from the modern record. Under a lasting drier shift, such as 1989--96, its level would therefore fall less than the observed water table fell, and it would stand too high. Testing that needs a drier span than the modern record holds.

Under the main forest β₃ is not identified on the record using the fitted-floor model, and the split-sample forecast fails (Section 4.2). Those wells are therefore withheld from projection, no drainage coefficient is quoted there, and their coefficients are reported as a range, never as a median. The two floors agree on the forest's drainage rate away from CEH13 and CEH14 (Section 4.7.3), so it does not depend on which floor is assumed. Whether the forest's slow response is real, or a forcing that misrepresents the forest's evapotranspiration, the record does not resolve. The coastal forest is mainly pine too, and it does not behave like the main forest, which points to the main forest's own ground rather than its canopy.

The fitted-floor model pays for its fit. Its floor and β₃ trade against each other (Section 4.7.2), so the level its drainage refers to is fitted rather than physical. It restates the water level rather than measuring a floor, and its drainage coefficient is not a conductivity: the model has one store per well, with no lateral flow between wells. Nor does a well drain in one direction. The warren is a lobe bounded by the sea on its western and southern sides and by the Afon Braint and the warren's eastern edge on the third, so a well's drainage rate reflects its distance to all of them, and one coefficient cannot be read as a property of the sand beneath that well.

The forcing comes from one climate station outside the site, at monthly resolution. Thornthwaite PET is an index of demand rather than a measured flux, so β₂ is an effective coefficient. The model is linear, one-dimensional and time-invariant; changes in land cover over the record are handled elsewhere, by before--after designs. The water levels are measured from each well's own ground surface and need no terrain model; only the floor at mean high water rests on ground elevations, from the 2010 differential-GPS survey at 59 of the 66 wells and the LiDAR terrain model at the other 7. Errors in the ground elevations move the fixed floor but barely change its skill (Section 4.7). The independent tests of a lasting shift rest on 5 open-ground wells in one period of seven years, and the seasons test on three approximately placed sites in another.

## []{#anchor-9}5.3 Using the chosen model

There are two choices in using the fitted-floor model: whose coefficients, a well's own or its nearest neighbour's, and how much record, the full record or only a few years (Figure 15). On the coming years each serves: a well's own coefficients give 0.77 on the full record and 0.71 on 24 months, and a neighbour's forecast the open dune nearly as well as the well's own (Sections 4.3 and 4.5). This is the result a manager with a new dipwell can use. On another climate's seasons, 24 months of a well's record serve about as well as its comparison window (Section 4.3). Over a lasting drier shift, on open ground, neither choice takes the median error beyond the model's largest error over any modern span of that length at all but one (15 of 16) of the shorter records, and a neighbour's coefficients put the 1989--96 level about as close as a well's own (Sections 4.3 and 4.5). A shorter record adds little, and part of the error may be the warren's own change since.

![](Pictures/PaperM_JoH_fig15-generic.png){width="468.00pt" height="433.40pt"}

Figure 15. What the model lets you predict (Section 5.3). Each path from a well's record ends in the fitted-floor model's skill on the coming years (the forecast beyond 2018), on another climate's seasons (Ranwell's 1951--53 readings) and over a lasting drier shift (the 1989--96 level). The drier shift is over the open-ground wells. Ticks mark the neighbour test against each well's own coefficients, on a rule fixed before the run, and, on the drier shift, a well's own coefficients against the model's largest error over any modern span that long (0.19 m, Section 4.7.1), and no test failed, so no cross is drawn; where a well's drainage is not identified, as under the main forest here, the model is not used for prediction. Own coefficients over about eight years are fitted on the record before 2018 for the forecast, and on the comparison window, 2018--26, for the other two. On the drier shift, the 24-month median is over the 3 of the 5 open-ground wells that have a fit; 15 of the 16 shorter fits lie within that error, and none is consistently better. Every value is one that Sections 4.2 to 4.5 give, and that error is the one of Section 4.7.1.

Free-base transfer-function models, of which Pastas is the reference implementation, are the right form for forecasting within the recorded climate, and the comparison here supports that use. What transfer-function practice does not usually do is test a forecast against a different climate. At this site that test finds the model's main limitation, and it needed records older than the network. The two practices are complementary: the fit says what the record supports, and the old records say how far it carries. Under a high-emissions climate, the summer fall the fitted-floor model projects (Section 4.8) is a property of today's warren, to be judged alongside the warren's own changes.

## []{#anchor-9}5.4 Comparison with published work

Few-parameter response-function models forecast heads within the recorded climate as well as more complex methods: in a recent comparison of fifteen teams, lumped models with a handful of parameters did as well as machine-learning models at most of the wells (Collenteur et al., 2024). That comparison, like most, was scored inside the climate the models were fitted on. A good fit does not settle a model's internal quantities either: three lumped models fitted heads equally well across Europe yet gave different recharge (Seidenfaden et al., 2023), and the trade-off between the fitted-floor model's floor and β₃ (Section 4.7.2) is an instance of what Beven (2006) calls equifinality: different sets of parameter values that fit the record equally well. Record length has been found to matter more than the number of readings for this class of model (van der Spek and Bakker, 2017); here a short record gives a forecast well before it gives a settled β₃ (Section 4.3).

The 1989--96 hindcast is a differential split-sample test in the sense of Klemeš (1986): the model is tested on a climate unlike the one it was fitted on. Such tests have long been recommended for any model used to project a changed climate (Refsgaard et al., 2014), and protocols for applying them to hydrological models have been set out (Thirel et al., 2015). Across 216 catchments, models fitted in a wetter climate than the one they were tested in were biased towards too much water (Coron et al., 2012), the direction of the bias found here. Conceptual models whose stores return within a season have been found unable to follow multiyear declines, for the same reason Section 5.2 gives (Fowler et al., 2020), and a catchment's response can itself shift after a long dry spell (Peterson et al., 2021), which a model with fixed coefficients cannot follow.

Thornthwaite's method was chosen because it needs temperature alone (Section 2). Over Britain, Oudin's temperature-based formula matched the Met Office's gridded potential evaporation better than Penman--Monteith did. Under projected climate, though, the two changed differently, Oudin's rising more evenly through the year (Kay and Davies, 2008). Here too Oudin's summer rise is the smaller, and it gives about two-thirds of the projected fall (Section 4.8). Thornthwaite gives a little over half if its heat index is recomputed from the warmer climate. Kept as recorded, the heat index gives about the Penman--Monteith fall from temperature alone. Over Great Britain, Thornthwaite's formula gave among the smallest projected rises of twelve PET formulas, and Penman--Monteith's lay within their range (Prudhomme and Williamson, 2013). Across France, Oudin's and five other formulas projected similar rises, Hamon's (Hamon, 1961) the largest, and Penman--Monteith's sat near the mean of all seven (Lemaitre-Basset et al., 2022).

A manager with only a temperature record can therefore project a Penman--Monteith-like fall by holding the heat index fixed, and would understate the fall by recomputing it or by using Oudin's formula. That agreement is found here, on one ensemble with wind held at today's, and is not a general rule. None of the four methods includes the closing of leaf pores as CO₂ rises, and potential-evaporation formulas that leave it out overstate drying under warming (Milly and Dunne, 2016); formulas that treat evaporative demand as independent of rainfall overstate it further (Kim and Choi, 2026). The falls of Section 4.8 may therefore be too large, more so for the 2080s. UKCP18 has been carried to groundwater levels nationally with an ensemble and a lumped model (Hannaford et al., 2023); the seasonal scaling used here is simpler.

Published gap-filling methods are mostly model-based, from transfer-function models with kriged residuals (Peterson and Western, 2018) to mixed models on weather and trend terms (Marchant et al., 2022). Simulated fills can bias local extremes (Brakkee et al., 2022), which is consistent with the nearest well's copy beating the model fill here (Section 4.5). Scoring the fills on the mean spring level matches what the vegetation responds to. In dune slacks, the mean spring level of the preceding five years was the best predictor of the vegetation's moisture response among the metrics tested (van Willegen et al., 2025). The wettest and driest slack communities were separated by about 0.4 m of mean annual minimum level, averaged over four years (Curreli et al., 2013), a scale against which the projected falls can be read.

## []{#anchor-9}5.5 Open questions

Two questions remain, each with the measurement or test that would settle it. Where is the drainage base? No survey measures it at the wells, but it lies deeper than 3.7 m: at boreholes NH1 and NH2, on the western dune, the sand continues to at least 6.5 m below the ground, 5.4 m or more below the water table, without reaching a base (Betson et al., 2002; Bristow, 2003). Knowing it would not by itself improve a forecast: the deeper the fixed floor, the slower the model's response (Figure 3b), 15 months at 3.7 m and 29 at mean high water against 5.4 in the observed levels, on the full record, and the lower its split-sample score (Section 4.2). A mapped till surface or an estuary outlet level would give the fixed-floor model a floor set independently of the fit; it would replace the fitted floor only if it did as well on the tests of Section 4. What quantity matters ecologically? The model gives monthly level, depth below ground, seasonal range and recovery time; if what matters for the vegetation is the duration above a threshold, the timing of the spring maximum or the months within reach of the roots, the model should be scored on that.

## 5.6 Applying the test elsewhere

The tests need only what a monitored aquifer usually has, with one exception. A manager with a monthly head record and a climate station nearby can repeat them in four steps. Each fit should declare its window.

\(1\) Split the record. Fit each candidate on one side of a date and run it freely across the other, both ways. A model that fits but does not forecast shows here, as the TLM did (−0.66 forward). (2) Shorten the fit. Refit on shorter stretches before the split, to find how much record gives a usable forecast and how much gives a settled drainage coefficient. Here they were 24 and 60 months. (3) Run back into another climate. Where older readings exist from a climate unlike the fitting window, run the present-day coefficients from the start of the climate record. Score them against those readings, and set the error beside the model's error over spans of the same length in the modern record. Such records are the exception, and this was the test that found this model's main limitation. (4) Borrow a neighbour's coefficients. Run each well on its nearest neighbour's coefficients, to learn whether a new well can be forecast at once.

Some findings rest on this site. The aquifer is dune sand, the water table shallow and unconfined, and the response time short (6.4 months at the median well under the fitted floor, on the full record). The record a forecast needs, the distance over which a neighbour's coefficients serve and the size of the drier-period error may all differ elsewhere. So may the agreement between Thornthwaite with its heat index as recorded and Penman--Monteith (Section 5.4). The failure under the main forest belongs to this forest, and its cause is not known.

Two findings follow from the form of the models rather than from the site, and are expected to carry over.

-   A model whose drainage is constant, as in the TLM, has no level to return to, so on a free run it accumulates any difference between the climate it was fitted on and the climate it is run over.
-   A floor set in advance fixes the response time with it. A floor set too deep slows the modelled response, harms the forecast and enlarges a projected fall (Sections 4.2 and 4.8); the deeper it is set, the closer the model comes to the TLM, whose drainage is constant. A shallow floor can do nearly as well as a fitted one, but its depth has to come from the record.

Both should still be checked at the next site, not assumed.

The tests do not apply where the models do not. Examples are:

-   confined aquifers, whose head answers to recharge and pressure far from the well;
-   wells dominated by abstraction, or by drainage works that change over the record;
-   records shorter than about 24 months, the shortest on which a forecast was tested here.

# []{#anchor-9}6. Conclusions

A head-only model chosen by its fit can fail as a forecast, and the failure shows only on months the model has not seen. Of four models that differ only in how the water table drains, the one whose drainage is constant fitted the record but could not forecast it: with no level to return to, a free run carries forward any difference between the climate it was fitted on and the climate it is run over.

Letting the drainage depend on the level is what makes a forecast possible; fitting the floor, rather than fixing it, is what makes the forecast good. A floor fixed in advance fixes the response time with it, and a floor fixed too deep slows the modelled response, harms the forecast and enlarges a projected fall. The fitted floor forecast from two years of record, and on the open dune a new well could borrow its neighbour's coefficients. What it gives up is a physical floor: the floor and the drainage coefficient trade against each other, so neither is a measurement of the aquifer.

Only a record from another climate could test what a split of the modern record cannot. Run back over a drier period that no fit had seen, the model put the open-ground water table too high, and over the wetter years before the fit window too low, further out each time than over any modern span. Two periods are still few, and part of each departure may be the site's own change since. The projections therefore show how today's site would respond to a changed climate. No model forecast under the main forest, and those wells are not projected.

For a manager with only a temperature record, Thornthwaite's method with its heat index held as recorded gave, at this site and on this ensemble, the summer fall that Penman--Monteith gave; recomputing the index, or using Oudin's formula, gave less.

What carries to another aquifer is a procedure, not a set of coefficients. Before a head-only model's forecast is trusted, it should be tested against a climate it was not fitted on, with its fitting basis declared.

# []{#anchor-9}Data availability

The dipwell record, the analysis code and every output from which this paper's numbers, tables and figures are set are archived at Zenodo (doi:10.5281/zenodo.19567643) and maintained at https://github.com/newbroman/Newborough_Hydrology. The record and outputs are released under CC BY 4.0 and the code under the MIT licence. Each number in the text is read from a named output file. A single command, run_analysis.py \--paper M, reruns only the steps this paper uses, and a page in the repository traces each number to its file and the script that writes it; the test of the two estimators on simulated records (Section 3.3) is Script 48c. Third-party inputs: RAF Valley monthly rainfall and temperature (Met Office Historic Station Data) and hourly weather (Met Office MIDAS Open, via CEDA), both under the Open Government Licence; the LiDAR terrain model (Natural Resources Wales / Welsh Government, Open Government Licence); the Countryside Council for Wales readings of 1989--96 (Open Government Licence), published in the repository; the UKCP18 probabilistic projections (Met Office Hadley Centre, Open Government Licence, via CEDA), for which the derived factors and the scripts that make them are in the repository, with the archive addresses and checksums of the source files; and Ranwell's 1951--53 readings, transcribed from Ranwell (1959).

# []{#anchor-9}CRediT authorship contribution statement

M. Hollingham: Conceptualization, Methodology, Software, Formal analysis, Investigation, Data curation, Writing -- original draft, Writing -- review & editing, Visualization.

# []{#anchor-9}Declaration of competing interest

The author declares no known competing financial interests or personal relationships that could have appeared to influence the work reported in this paper.

# []{#anchor-9}Funding

This research did not receive any specific grant from funding agencies in the public, commercial, or not-for-profit sectors.

# []{#anchor-9}Acknowledgements

The author thanks the Centre for Ecology & Hydrology (CEH) for providing the materials for the initial installation of the dipwell network, and the Countryside Council for Wales for the 1989--96 water-level record. Weather data for RAF Valley are from the Met Office (Historic Station Data; the hourly weather from MIDAS Open, via the Centre for Environmental Data Analysis), and the UKCP18 projections from the Met Office Hadley Centre; all are © Crown copyright. The LiDAR terrain model is from Natural Resources Wales and the Welsh Government. These datasets and the Countryside Council for Wales readings are used under the Open Government Licence v3.0. The study was otherwise conducted as an independent research project.

# []{#anchor-9}Declaration of generative AI and AI-assisted technologies in the manuscript preparation process

During the preparation of this work the author used Anthropic's Claude (successive Claude Opus and Claude Fable models, accessed through the Claude desktop application) for substantial drafting and editing of the manuscript text: composing prose from the author's analytical outputs and decisions, structuring and restructuring sections, and correcting the text against the study's committed analytical outputs. The conception and design of the study, the twenty-one-year manual dipwell record on which it rests, the analytical decisions, and the interpretation of the results are the author's own. Numerical values in the manuscript are set from the committed outputs of the analysis pipeline, and a decision log records the methodological and editorial calls made by the author during the work. After using this tool the author reviewed and edited the content as needed and takes full responsibility for the content of the published article.

# []{#anchor-9}References

Allen, R.G., Pereira, L.S., Raes, D. and Smith, M., 1998. Crop evapotranspiration: guidelines for computing crop water requirements. *FAO Irrigation and Drainage Paper* 56. FAO, Rome.

Bakker, M. and Schaars, F., 2019. Solving groundwater flow problems with time series analysis: you may not even need another model. *Groundwater* 57 (6), 826--833. https://doi.org/10.1111/gwat.12927.

Betson, M., Connell, L. and Bristow, C., 2002. Groundwater modelling of Newborough Warren. In: Bristow, C. (Ed.), The Impact of Forestry on Coastal Geomorphology at Newborough Warren/Ynys Llanddwyn NNR, SSSI, pSAC. Volume 5: Hydrogeology. Report to the Countryside Council for Wales, Contract FC 73-05-18. Department of Geological Sciences, UCL, and School of Earth Sciences, Birkbeck, University of London.

Beven, K., 2006. A manifesto for the equifinality thesis. *Journal of Hydrology* 320 (1--2), 18--36. https://doi.org/10.1016/j.jhydrol.2005.07.007.

Brakkee, E., van Huijgevoort, M.H.J. and Bartholomeus, R.P., 2022. Improved understanding of regional groundwater drought development through time series modelling: the 2018--2019 drought in the Netherlands. *Hydrology and Earth System Sciences* 26 (3), 551--569. https://doi.org/10.5194/hess-26-551-2022.

Bristow, C.S., 2003. The Impact of Forestry on Coastal Geomorphology at Newborough Warren/Ynys Llanddwyn NNR, SSSI, pSAC. Volume 4: Boreholes. Report to the Countryside Council for Wales, Contract FC 73-05-18. Birkbeck, University of London.

Collenteur, R.A., Bakker, M., Caljé, R., Klop, S.A. and Schaars, F., 2019. Pastas: open source software for the analysis of groundwater time series. *Groundwater* 57 (6), 877--885. https://doi.org/10.1111/gwat.12925.

Collenteur, R.A., Haaf, E., Bakker, M., Liesch, T., Wunsch, A., Soonthornrangsan, J., White, J., Martin, N., Hugman, R., de Sousa, E., Vanden Berghe, D., Fan, X., Peterson, T.J., Bikše, J., Di Ciacca, A., Wang, X., Zheng, Y., Nölscher, M., Koch, J., Schneider, R., Benavides Höglund, N., Krishna Reddy Chidepudi, S., Henriot, A., Massei, N., Jardani, A., Rudolph, M.G., Rouhani, A., Gómez-Hernández, J.J., Jomaa, S., Pölz, A., Franken, T., Behbooei, M., Lin, J. and Meysami, R., 2024. Data-driven modelling of hydraulic-head time series: results and lessons learned from the 2022 Groundwater Time Series Modelling Challenge. *Hydrology and Earth System Sciences* 28 (23), 5193--5208. https://doi.org/10.5194/hess-28-5193-2024.

Coron, L., Andréassian, V., Perrin, C., Lerat, J., Vaze, J., Bourqui, M. and Hendrickx, F., 2012. Crash testing hydrological models in contrasted climate conditions: an experiment on 216 Australian catchments. *Water Resources Research* 48 (5), W05552. https://doi.org/10.1029/2011WR011721.

Curreli, A., Wallace, H., Freeman, C., Hollingham, M., Stratford, C., Johnson, H. and Jones, L., 2013. Eco-hydrological requirements of dune slack vegetation and the implications of climate change. *Science of the Total Environment* 443, 910--919. https://doi.org/10.1016/j.scitotenv.2012.11.035.

Fowler, K., Knoben, W., Peel, M., Peterson, T., Ryu, D., Saft, M., Seo, K.-W. and Western, A., 2020. Many commonly used rainfall-runoff models lack long, slow dynamics: implications for runoff projections. *Water Resources Research* 56 (5), e2019WR025286. https://doi.org/10.1029/2019WR025286.

Freeman, S., 2008. The hydrological impact of Corsican pine plantation on the dune system at Newborough Warren, Anglesey. Unpublished BSc Honours dissertation, University of Wales, Bangor.

Hamon, W.R., 1961. Estimating potential evapotranspiration. *Journal of the Hydraulics Division* 87 (3), 107--120. https://doi.org/10.1061/JYCEAJ.0000599.

Hannaford, J., Mackay, J.D., Ascott, M., Bell, V.A., Chitson, T., Cole, S., Counsell, C., Durant, M., Jackson, C.R., Kay, A.L., Lane, R.A., Mansour, M., Moore, R., Parry, S., Rudd, A.C., Simpson, M., Facer-Childs, K., Turner, S., Wallbank, J.R., Wells, S. and Wilcox, A., 2023. The enhanced future Flows and Groundwater dataset: development and evaluation of nationally consistent hydrological projections based on UKCP18. *Earth System Science Data* 15 (6), 2391--2415. https://doi.org/10.5194/essd-15-2391-2023.

Hargreaves, G.H. and Samani, Z.A., 1985. Reference crop evapotranspiration from temperature. *Applied Engineering in Agriculture* 1 (2), 96--99. https://doi.org/10.13031/2013.26773.

Kay, A.L. and Davies, H.N., 2008. Calculating potential evaporation from climate model data: a source of uncertainty for hydrological climate change impacts. *Journal of Hydrology* 358 (3--4), 221--239. https://doi.org/10.1016/j.jhydrol.2008.06.005.

Kim, D. and Choi, M., 2026. A structural correction to atmospheric evaporative demand narrows the gap between offline aridity diagnostics and Earth system model projections. *npj Climate and Atmospheric Science* 9, 34. https://doi.org/10.1038/s41612-025-01306-3.

Klemeš, V., 1986. Operational testing of hydrological simulation models. *Hydrological Sciences Journal* 31 (1), 13--24. https://doi.org/10.1080/02626668609491024.

Knotters, M. and Bierkens, M.F.P., 2000. Physical basis of time series models for water table depths. *Water Resources Research* 36 (1), 181--188. https://doi.org/10.1029/1999WR900288.

Knotters, M. and van Walsum, P.E.V., 1997. Estimating fluctuation quantities from time series of water-table depths using models with a stochastic component. *Journal of Hydrology* 197 (1--4), 25--46. https://doi.org/10.1016/S0022-1694(96)03278-7.

Lemaitre-Basset, T., Oudin, L., Thirel, G. and Collet, L., 2022. Unraveling the contribution of potential evaporation formulation to uncertainty under climate change. *Hydrology and Earth System Sciences* 26 (8), 2147--2159. https://doi.org/10.5194/hess-26-2147-2022.

Makkink, G.F., 1957. Testing the Penman formula by means of lysimeters. *Journal of the Institution of Water Engineers* 11, 277--288.

Marchant, B.P., Cuba, D., Brauns, B. and Bloomfield, J.P., 2022. Temporal interpolation of groundwater level hydrographs for regional drought analysis using mixed models. *Hydrogeology Journal* 30 (6), 1801--1817. https://doi.org/10.1007/s10040-022-02528-y.

Met Office Hadley Centre, 2018. UKCP18 Probabilistic Projections by UK Countries for 1961--2100. Centre for Environmental Data Analysis, accessed 20 December 2026. https://catalogue.ceda.ac.uk/uuid/3d63c07922fd482b9d43394e02c9d3a8.

Milly, P.C.D. and Dunne, K.A., 2016. Potential evapotranspiration and continental drying. *Nature Climate Change* 6 (10), 946--949. https://doi.org/10.1038/nclimate3046.

Nash, J.E. and Sutcliffe, J.V., 1970. River flow forecasting through conceptual models. Part I --- A discussion of principles. *Journal of Hydrology* 10 (3), 282--290. https://doi.org/10.1016/0022-1694(70)90255-6.

Obergfell, C., Bakker, M. and Maas, K., 2019. Identification and explanation of a change in the groundwater regime using time series analysis. *Groundwater* 57 (6), 886--894. https://doi.org/10.1111/gwat.12891.

Oudin, L., Hervieu, F., Michel, C., Perrin, C., Andréassian, V., Anctil, F. and Loumagne, C., 2005. Which potential evapotranspiration input for a lumped rainfall--runoff model? Part 2 --- Towards a simple and efficient potential evapotranspiration model for rainfall--runoff modelling. *Journal of Hydrology* 303 (1--4), 290--306. https://doi.org/10.1016/j.jhydrol.2004.08.026.

Peters, E., Torfs, P.J.J.F., van Lanen, H.A.J. and Bier, G., 2003. Propagation of drought through groundwater --- a new approach using linear reservoir theory. *Hydrological Processes* 17 (15), 3023--3040. https://doi.org/10.1002/hyp.1274.

Peterson, T.J. and Western, A.W., 2014. Nonlinear time-series modeling of unconfined groundwater head. *Water Resources Research* 50 (10), 8330--8355. https://doi.org/10.1002/2013WR014800.

Peterson, T.J. and Western, A.W., 2018. Statistical interpolation of groundwater hydrographs. *Water Resources Research* 54 (7), 4663--4680. https://doi.org/10.1029/2017WR021838.

Peterson, T.J., Saft, M., Peel, M.C. and John, A., 2021. Watersheds may not recover from drought. *Science* 372 (6543), 745--749. https://doi.org/10.1126/science.abd5085.

Priestley, C.H.B. and Taylor, R.J., 1972. On the assessment of surface heat flux and evaporation using large-scale parameters. *Monthly Weather Review* 100 (2), 81--92. https://doi.org/10.1175/1520-0493(1972)100\<0081:OTAOSH\>2.3.CO;2.

Prudhomme, C. and Williamson, J., 2013. Derivation of RCM-driven potential evapotranspiration for hydrological climate change impact analysis in Great Britain: a comparison of methods and associated uncertainty in future projections. *Hydrology and Earth System Sciences* 17 (4), 1365--1377. https://doi.org/10.5194/hess-17-1365-2013.

Ranwell, D.S., 1959. Newborough Warren, Anglesey. I. The dune system and dune slack habitat. *Journal of Ecology* 47 (3), 571--601. https://doi.org/10.2307/2257291.

Refsgaard, J.C., Madsen, H., Andréassian, V., Arnbjerg-Nielsen, K., Davidson, T.A., Drews, M., Hamilton, D.P., Jeppesen, E., Kjellström, E., Olesen, J.E., Sonnenborg, T.O., Trolle, D., Willems, P. and Christensen, J.H., 2014. A framework for testing the ability of models to project climate change and its impacts. *Climatic Change* 122 (1--2), 271--282. https://doi.org/10.1007/s10584-013-0990-2.

Seidenfaden, I.K., Mansour, M., Bessiere, H., Pulido-Velazquez, D., Højberg, A., Atanaskovic Samolov, K., Baena-Ruiz, L., Bishop, H., Dessì, B., Hinsby, K., Hunter Williams, N.H., Larva, O., Martarelli, L., Mowbray, R., Nielsen, A.J., Öhman, J., Petrovic Pantic, T., Stroj, A., van der Keur, P. and Zaadnoordijk, W.J., 2023. Evaluating recharge estimates based on groundwater head from different lumped models in Europe. *Journal of Hydrology: Regional Studies* 47, 101399. https://doi.org/10.1016/j.ejrh.2023.101399.

Thirel, G., Andréassian, V., Perrin, C., Audouy, J.-N., Berthet, L., Edwards, P., Folton, N., Furusho, C., Kuentz, A., Lerat, J., Lindström, G., Martin, E., Mathevet, T., Merz, R., Parajka, J., Ruelland, D. and Vaze, J., 2015. Hydrology under change: an evaluation protocol to investigate how hydrological models deal with changing catchments. *Hydrological Sciences Journal* 60 (7--8), 1184--1199. https://doi.org/10.1080/02626667.2014.967248.

Thornthwaite, C.W., 1948. An approach toward a rational classification of climate. *Geographical Review* 38 (1), 55--94. https://doi.org/10.2307/210739.

van der Spek, J.E. and Bakker, M., 2017. The influence of the length of the calibration period and observation frequency on predictive uncertainty in time series modeling of groundwater dynamics. *Water Resources Research* 53 (3), 2294--2311. https://doi.org/10.1002/2016WR019704.

van Willegen, L., Wallace, H.L., Curreli, A., Dwyer, C., Ratcliffe, J., Jones, D.L., Williams, G., Hollingham, M. and Jones, L., 2025. Five-year carry-over effects in dune slack vegetation response to hydrology. *Ecological Indicators* 170, 113016. https://doi.org/10.1016/j.ecolind.2024.113016.

von Asmuth, J.R., Bierkens, M.F.P. and Maas, K., 2002. Transfer function-noise modeling in continuous time using predefined impulse response functions. *Water Resources Research* 38 (12), 1287. https://doi.org/10.1029/2001WR001136.

# []{#anchor-9}Appendix A. Every well either side of January 2018

Each well's free run under the fitted-floor model, forward over the years after January 2018 on coefficients fitted to the years before (left) and back over the years before on coefficients fitted to the years after (right), against its readings (black), with its NSE. The wells are grouped as in Section 4.2; lines break where the record has a gap. Wells installed after January 2010 are drawn over their own months. Levels above zero are standing water over the ground surface (e.g. CEH42).

![](Pictures/NRG_v1_153_50_57_split_every_well_open_dune_part1.png){width="334.09pt" height="560.0000pt"}

Figure A1. Open dune, part 1 of 6.

![](Pictures/NRG_v1_153_50_57_split_every_well_open_dune_part2.png){width="334.09pt" height="560.0000pt"}

Figure A2. Open dune, part 2 of 6.

![](Pictures/NRG_v1_153_50_57_split_every_well_open_dune_part3.png){width="334.09pt" height="560.0000pt"}

Figure A3. Open dune, part 3 of 6.

![](Pictures/NRG_v1_153_50_57_split_every_well_open_dune_part4.png){width="334.09pt" height="560.0000pt"}

Figure A4. Open dune, part 4 of 6.

![](Pictures/NRG_v1_153_50_57_split_every_well_open_dune_part5.png){width="334.09pt" height="560.0000pt"}

Figure A5. Open dune, part 5 of 6.

![](Pictures/NRG_v1_153_50_57_split_every_well_open_dune_part6.png){width="468.00pt" height="459.6744pt"}

Figure A6. Open dune, part 6 of 6.

![](Pictures/NRG_v1_153_50_57_split_every_well_coastal_forest.png){width="468.00pt" height="460.1705pt"}

Figure A7. Coastal forest.

![](Pictures/NRG_v1_153_50_57_split_every_well_main_forest.png){width="334.09pt" height="560.0000pt"}

Figure A8. Main forest.

![](Pictures/NRG_v1_153_50_57_split_every_well_pine_forest_other.png){width="468.00pt" height="219.6787pt"}

Figure A9. Other pine-forest wells.

# []{#anchor-10}Appendix B. Pastas and the fitted-floor model

The fitted-floor model is, written one month at a time, the model used by Pastas (Collenteur et al., 2019), which is usually run daily. Pastas reports the same model with three different numbers, each a combination of ours. Its response time *a* is the one defined in Section 3.2, the time a departure from the base takes to fall to about a third, so β₃ = 1 − exp(−1/*a*). Its gain *A* is how far a month's rain would raise the level once the water table had settled to it: held steady, the fitted-floor model settles where drainage balances the inputs, β₃·(h − *d*) = β₁·P − β₂·PET, so 1 mm of rain held every month raises the settled level by β₁/β₃, and 1 mm of PET lowers it by β₂/β₃. Pastas's gain *A* is the first of these, *A* = β₁/β₃, and it carries PET through *f*, the weight of PET against rain, *f* = −β₂/β₁, negative because PET lowers the level, so that *A*·*f* = −β₂/β₃. Each of Pastas's numbers carries β₃ because its gain describes the settled level, which depends on how fast the water drains as well as on what rain adds; going back, β₁ = *A*·β₃ and β₂ = −*f*·*A*·β₃, and those are the values compared in Figure B1. Pastas writes the model the other way round, as rain and PET combined into one input, P + *f*·PET, whose effect builds up towards *A* times that input over a response time *a*, because it is designed for daily and irregular records; on monthly data the two are one equation. Run at every well on the RAF Valley weather, the two forms give identical levels.

Figure B1 sets each well's coefficients as Pastas fits them beside the fitted-floor model's, both fitted to the full record (Section 3.3). Pastas reports a gain *A*, a response time *a*, a PET weight *f* and a base level; the top row turns them back into β₁ = *A*·β₃, β₂ = −*f*·*A*·β₃ and β₃ = 1 − exp(−1/*a*), and the lower rows show Pastas's own numbers. The two fits agree in rank, not in value: Pastas's drainage is slower at most wells (Section 3.3), which is consistent with its fitting the levels with a noise model where the fitted-floor model fits the monthly changes. What to look for is whether the points keep their order along the dashed 1:1 line; the crosses are main-forest wells whose response time Pastas does not identify, and they are left out of each panel's ρ.

**Table B1.** The 14 orderings and signs the paper's conclusions rest on, each tested with Pastas's own coefficients in place of the fitted-floor model's (Section 4.7.4). Split: median NSE over the wells both models identify; hindcast: 1989--96, the median NSE or level bias (m) over the 5 open-ground wells, or a named well's own; projection: the median summer fall (m) at the 56 wells of the projections, as the 50th percentile over the UKCP18 samples (Figure 14), not under the central change of Table 4. Compared with, and its value: the model Pastas is set against; for the sign of a bias, the fitted-floor model's bias (m). The fixed floor is at 3.7 m, or at mean high water (MHW). ---: no value.

  -------------------------------------------------------------------------- ------------------ ------- ------- -----
  Split, forward: Pastas's NSE above the fixed floor's                       Fixed floor        0.61    0.77    yes
  Split, reverse: Pastas's NSE above the fixed floor's                       Fixed floor        0.71    0.81    yes
  Hindcast, open ground: Pastas's bias positive (too high)                   ---                ---     0.11    yes
  Hindcast, open ground: Pastas's NSE positive                               ---                ---     0.45    yes
  Hindcast, open ground: Pastas's NSE above the fixed floor's                Fixed floor        −0.17   0.45    yes
  Hindcast, NW11: the fixed floor at MHW scores above Pastas                 Fixed floor, MHW   −0.08   −2.61   yes
  Hindcast, NW11: sign of the bias unchanged                                 Fitted floor       0.51    0.43    yes
  Hindcast, NW13: sign of the bias unchanged                                 Fitted floor       0.44    0.40    yes
  Hindcast, NW9: sign of the bias unchanged                                  Fitted floor       0.35    0.28    yes
  Hindcast, WMC3: the fixed floor at MHW scores above Pastas                 Fixed floor, MHW   −0.18   −5.69   yes
  Hindcast, WMC3: sign of the bias unchanged                                 Fitted floor       0.52    0.42    yes
  Projection, 2050s: Pastas's summer fall below the fixed floor's            Fixed floor        0.22    0.19    yes
  Projection, 2080s: Pastas's summer fall below the fixed floor's            Fixed floor        0.46    0.40    yes
  Projection: summer fall positive, and larger in the 2080s than the 2050s   ---                ---     ---     yes
  -------------------------------------------------------------------------- ------------------ ------- ------- -----

![](Pictures/NRG_v1_153_48_01_pastas_vs_ssm.png){width="349.99pt" height="630.0000pt"}

Figure B1. Each well's coefficients as fitted by Pastas, with its autoregressive noise model, against the fitted-floor model's, on the full record, January 2010 to February 2026, coloured by well group. Top: β₁, β₂ and β₃, recovered from Pastas's parameters; below: Pastas's own gain, response time, PET weight *f* and base level. Crosses: main-forest wells whose Pastas response time is not identified, being longer than 0.5 times the months fitted or with a standard error more than 0.5 times its value; they are left out of each panel's ρ. Dashed: 1:1.

# []{#anchor-11}Appendix C. Ranwell's seasons at every pairing

**Table C1.** Ranwell's 1951--53 seasons at every same-basin pairing: the NSE of each model's free run at the modern well, on coefficients fitted to the comparison window, after the hindcast's mean offset is removed (Sections 3.6 and 4.4). Site: Ranwell's site number and slack. Distance: from the site's placed position to the well. Headline: the nearest pairing at each site. The fixed floor is at 3.7 m, or at mean high water (MHW). The medians are 0.83, 0.46 and 0.58 at the headline pairings, and 0.67, 0.57 and 0.73 over all 11.

  ---------------------- ------- ----- ----- ------ ------ ------
  1, Penlon slack        CEH25   93    yes   0.86   0.32   0.17
  1, Penlon slack        CEH5    135         0.83   0.48   0.50
  1, Penlon slack        CEH6    146         0.82   0.34   0.24
  1, Penlon slack        L7      293         0.61   0.56   0.59
  4, Clwt Gwlyb          CEH27   133   yes   0.83   0.46   0.58
  4, Clwt Gwlyb          WMC4    173         0.63   0.57   0.73
  4, Clwt Gwlyb          NW13    173         0.65   0.57   0.73
  4, Clwt Gwlyb          NW11    199         0.63   0.64   0.77
  4, Clwt Gwlyb          NW1     228         0.67   0.63   0.76
  4, Clwt Gwlyb          NW2     262         0.63   0.61   0.75
  8, the coastal slack   NW5     118   yes   0.75   0.78   0.78
  ---------------------- ------- ----- ----- ------ ------ ------

The headline pairing was chosen by distance before any run. Away from it the fitted floor's lead holds at Penlon slack's next two wells but not at Clwt Gwlyb, where the fixed floor at mean high water scores higher at every other well; that is why Section 4.4 quotes both medians.

# Appendix D. Supporting details of the tests and projections

## D.1 The projected sustained change

Each calendar month's mean rainfall and PET over the record from April 2005 to February 2026 are multiplied by the sample's multipliers. The month's change in forcing, Δ*q*, is then β₁ times the change in its rainfall less β₂ times the change in its PET. Repeated every year, that change moves the level until drainage takes it up. The sustained change in each calendar month, Equation (5), is the sum of the last twelve months' changes in forcing, each weighted by (1 − β₃) raised to its age in months, divided by 1 − (1 − β₃)¹². The month index *m* − *k* wraps modulo 12, so that the month before January is December.

## D.2 Three other explanations of the drier-period bias

The clearfell test fitted 17 wells separately before and after the December 2017 clearfell: the felled well, 4 beside the felling, and 5 forest, 5 climate and 2 coastal control wells. Across all of them the rainfall response, β₁, fell by 4.7 %. It fell by 13 % beside the felling (p = 0.060), changed by −0.8 % and −0.3 % at the forest and climate controls (p = 0.99 and 0.94), and fell by 13 % at the coastal controls. Penman--Monteith, computed from the station's full weather record, puts the demand of 1989--96 lower relative to the fitting window than Thornthwaite does. The 9 wells of the hindcast lie 0.4 to 1.5 km from the coast.

# Appendix E. The forest wells in the 1989--96 hindcast

At NW11 and WMC3 the fixed-floor model at 3.7 m scores −2.61 and −2.35. WMC3's coefficients are fitted to its record after the felling, so its hindcast runs a felled well back over a forested one. Fitted instead to its record before the felling, the fitted-floor model scores −4.02 at WMC3 and is 0.35 m too high, and the fixed-floor model at 3.7 m scores 0.26 and is 0.03 m out. NW9, in the coastal forest, was open ground in 1989 and stands under poplar and birch today, so its coefficients come from a record under trees run back over an open one. There the fitted-floor model scores −2.57, 0.35 m too high, and the fixed-floor model at 3.7 m −0.25, although across the January 2018 split the coastal forest forecasts as well as the open dune (Section 4.2). Canopy now over ground open then would be expected to put the hindcast too low, not too high, so the growth of the canopy does not explain this error, and its cause is not known. NW13 behaves as the forest wells do: the fitted-floor model scores −1.51 there and is 0.44 m too high. The nearest of the five open-ground wells to the forest, NW6, is 275 m from its edge.
