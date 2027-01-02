<!-- GENERATED MIRROR of docs/papers/paper_M/PaperM_v1_180.odt — do not edit. source-sha256=430963394c623164 pandoc=3.1.3 -->
<!--      Regenerate with: python3 tools/refresh_mirrors.py -->

Forecasting a dune water table from monthly dipwell records: why the drainage level should be fitted

M. Hollingham

Independent researcher, Newborough, UK

E-mail: martin.hollingham@gmail.com

ORCID: https://orcid.org/0000-0003-0253-9301

Draft --- 2026

# []{#anchor}Abstract

**Study region:** Newborough Warren, a coastal dune aquifer in Anglesey, Wales, partly under pine forest.

**Study focus:** Wetland managers need water-table forecasts, often from monthly dipwell readings and public weather records, but models are commonly chosen by how well they fit. Here four models, differing only in drainage (none, constant, towards a fixed level, or towards one fitted to the record), are compared by forecasting withheld months. Tests used 43 open-dune wells and three earlier periods; the best model was then applied to the forest.

**New hydrological insights for the region:** The deeper a fixed level was set, the worse the forecast, so wells do not simply drain to a base below. Fixed at 3.0 m, just below the deepest reading, it came close to the fitted level on eight years of record (median Nash--Sutcliffe efficiency 0.85 against 0.87), but not on two (0.77 against 0.86) or on the seasons of 1951--53; in 1989--96 it did better. Most main-forest wells could be forecast (median 0.72), but not projected into another climate. The fitted level is where groundwater arriving matches groundwater leaving, not a fixed base, so a drier climate may lower that level itself. Open-dune summer levels could then fall 0.64 to 0.83 m by the 2080s (UKCP18 RCP8.5), against 0.35 m if it stays where it is.

**Keywords:** groundwater forecasting; model selection; hindcast; linear reservoir; drainage base; dune slack

# []{#anchor}Highlights

-   From two years of record, fitting the level beat fixing it (median NSE 0.86 v 0.77)
-   The deeper a fixed level, the worse the forecast: wells do not just drain downwards
-   The fitted level is where groundwater in equals groundwater out, not a drainage base
-   Most main-forest wells could be forecast, but not projected into another climate
-   If the fitted level sinks too, the 2080s fall could be 0.64 to 0.83 m, not 0.35 m

# []{#anchor}1. Introduction

Shallow groundwater governs the condition of dune slacks, fens, wet heaths and other groundwater-dependent wetlands. In most places the record on which their management rests is a network of dipwells read by hand about once a month. What managers most want from it is a forecast: how the water table will respond to the coming years, and to a changing climate. Recharge, drainage and evapotranspiration are rarely measured at such sites, so the forecast comes from a model fitted to the levels themselves. This paper keeps to data a site manager can readily obtain: monthly dipwell readings, and the rainfall and temperature that the national weather service publishes.

Head-only models of this kind are in common use. Transfer-function-noise models represent the level as the convolution of each driver with an impulse response, the simplest being the exponential response of a single linear reservoir (Knotters and Bierkens, 2000; von Asmuth et al., 2002). They are implemented in open software, notably Pastas (Collenteur et al., 2019) and HydroSight (Peterson and Western, 2014), and have been applied to shallow unconfined aquifers in a range of settings (Bakker and Schaars, 2019; Obergfell et al., 2019). The same reservoir can be written as a monthly account, in which the level changes with rainfall, evaporative demand and a drainage loss proportional to the head above a base (Knotters and van Walsum, 1997; Peters et al., 2003). Four forms are compared here, and they differ only in how the water table drains. The first, a water budget, has no drainage; the second, called here the traditional linear model, drains a constant amount each month. In the other two, drainage depends on the level: the third drains to a floor set in advance, at a drain, the sea or a fixed depth, and the fourth fits the floor along with the rest of the model.

What that floor represents is easily mistaken. The drainage term looks like Darcy's law, so the floor is naturally read as the drainage base, and set at a level that seems physical. Knotters and Bierkens (1998) derived the same linear model from a water balance and found otherwise: the level it returns to is the drainage level plus an amount set by the regional groundwater flow into the soil column. Where water arrives from higher ground, the two are different levels. This paper asks what it costs a forecast to treat them as one.

Such models are usually judged by how well they fit the record. A forecast cannot be checked until the future arrives, but the model can be checked on months it has not seen: recent years held back from the fit, and records from a past climate that differs from the one it was fitted on. The second test is the nearer stand-in for a changed future, and it is rarely available.

This paper uses both tests to choose among the four forms at a coastal dune aquifer with records from earlier periods. Two models learnt from the data are set beside them, to see what stating the drainage gains or costs: a regression of the level on past weather, and the average of a set of regression trees with the fitted-level model. Section 2 describes the site and the record, and Section 3 the models and the tests. Section 4 compares the models on the open dune, Section 5 applies them to the pine forest beside it, Section 6 says which model to use and where it falls short, and Section 7 concludes. Checks and detail that the argument does not need are in the appendices.

# []{#anchor}2. Site, records and fitting windows

## []{#anchor}2.1 Study site and dipwell network

Newborough Warren (Anglesey, Wales) is a coastal dune system of 865 ha (Figure 1). Its monitoring network has 88 dipwells, read at the end of each month. The records used, their periods and where each enters the paper are listed in Table 1.

**Table 1.** The records used in this paper. Periods are calendar years. Wells: the wells or sites each record covers; the ground elevations are counted among the reference wells. Three smaller records are described where they are used: the tide tables (Section 3.2), and Ranwell's own rain gauge and the author's roof station (Appendix D).

  ------------------------------------------------------------------------ ------------------------------------------------------------------------------------------------------------------ -------------- --------------------------------------- ------------------------------------------------------------------------------------------------------------------------------------------------------------
  Dipwell network                                                          Water levels, read at the end of each month                                                                        2005--26       88 wells; 66 in the reference network   Every fit, from January 2010, and every test; the 2005--09 readings serve the gap-fill test (Section 3.7) and the 2005--09 hindcast (Sections 3.6 and 4.5)
  RAF Valley (Met Office)                                                  Monthly temperature, for Thornthwaite PET; monthly rainfall, scaled to the warren                                  1930--2026     one station, 16 km away                 The PET of every model; the rain before July 1991 and after December 2025; the comparison of rain records (Section 4.7)
  Llanfaglan, MIDAS Open daily rainfall (Met Office)                       Monthly rainfall                                                                                                   1991--2025     one gauge, 6 km away                    The rain of every model from July 1991 to December 2025 (Section 2.2)
  Newborough Forest, MIDAS Open daily rainfall (Met Office)                Monthly rainfall                                                                                                   1961--83       one gauge, 3 km away                    The total the rain is scaled to (Section 2.2, Appendix D)
  RAF Valley, MIDAS Open hourly weather (Met Office)                       Wind, humidity and radiation; Penman--Monteith PET                                                                 1957--2023     one station                             The check on the PET method (Section 4.8); the PET panel of Figure 5; the Penman--Monteith projections (Section 4.9, Figure 14)
  Countryside Council for Wales                                            Monthly water levels at wells the network still reads                                                              1989--96       9 wells                                 The drier-period hindcast (Sections 3.6 and 4.5)
  Ranwell (1959)                                                           Monthly water levels at slack sites, positions approximate                                                         1951--53       3 sites                                 The seasons hindcast, at 10 pairings with modern wells (Sections 3.6 and 4.5)
  Differential-GPS survey                                                  Ground elevation at the wells                                                                                      2010           59 of the 66 reference wells            The floor at mean high water (Section 3.2)
  LiDAR terrain model (Natural Resources Wales and the Welsh Government)   Ground elevation at the other wells; the site hillshade                                                            2021--22       7 of the 66 reference wells             The floor at mean high water, the site map and the LiDAR check (Section 3.2, Appendix H)
  UKCP18 probabilistic projections (Met Office Hadley Centre, 2018)        Seasonal changes in rainfall and temperature, RCP8.5; humidity and radiation for the Penman--Monteith comparison   2050s, 2080s   Wales                                   The projections (Sections 3.8 and 4.9)
  ------------------------------------------------------------------------ ------------------------------------------------------------------------------------------------------------------ -------------- --------------------------------------- ------------------------------------------------------------------------------------------------------------------------------------------------------------

A reference network of 66 wells is used: wells with at least 100 months of record that were still being read in February 2026. Fourteen wells do not meet that rule, and eight that do are also left out. FE1 to FE4 and LIS1 stand in or beside the block felled in December 2017 and were first read between July 2015 and November 2017, so they were read for at most 29 months before the felling; Appendix I gives what the model does there since. CEH3 and CEH22, low-lying wells near the shore, behave unlike any other group, as wells reached by the tide would. NW8B replaced an older well, NW8, in 2015. Every full-record fit runs from January 2010 to February 2026, 194 months, of which the wells were read in a median of 189. The network was first read in March 2005, but only 30 of the 66 wells were read before 2010, and the levels of 2005--08 stand high, ending in a drop across the site in 2009 that a fit spanning it would build into its coefficients. The earlier readings are used only as tests (Table 1).

Every result is a per-well fit, reported as the median and range over wells. The models are compared on the open dune, at 43 wells: every reference well on open dune whose record starts in 2010 or earlier. The other 7 open-dune wells were first read between 2011 and 2014 and are left out, so that the wells are compared on records of nearly equal length: in the 96 months before the January 2018 split they were read in a median of 93, and at least 75 (Figure 2). After the split the window is the same 98 months at every well (Section 2.3). One of those seven, NW13, is kept in the tests of 1951--53 and 1989--96, where the model is fitted on the comparison window alone.

The other 16 reference wells stand in the forest, and Section 5 applies the models to them. Ten are in the main forest (NW10, NW11, CEH2, CEH13, CEH14, CEH20, CEH30, CEH32, CEH33 and CEH34) and five in the coastal forest (NW9, CEH16, CEH17, CEH19 and CEH31). WMC3 was clear-felled in December 2017 and is reported by name. Figure 1 maps the wells by group.

![](Pictures/NRG_179_48_08_site_map_open43.png){width="468.00pt" height="480.48pt"}

Figure 1. The reference wells by group: the 43 open-dune wells the models are compared on, the 7 open-dune wells first read after 2010, the main forest, the coastal forest and WMC3, felled in December 2017. Also shown are the forest boundary, the block clear-felled in December 2017, and the compartments felled in 1993 and since replanted. Ringed: the 9 wells read in 1989--96 (Sections 4.5 and 5.3). Triangles: Ranwell's three headline sites of 1951--53, R1, R4 and R8 (Penlon slack, Clwt Gwlyb and the coastal slack: Sites 1, 4 and 8). Diamond: CEH12, on the bedrock ridge, not a reference well (Appendix I). In bold: the forest wells and the other wells discussed by name. Inset: the site and the RAF Valley weather station; the rain gauges are mapped in Figure D1. Blue: the sea, Llyn Rhos-Ddu and the channel that drains it to the tidal Afon Braint, traced on the elevation model. Grey-blue: tidal flats, below mean high water of spring tides. Pale tint: ground height, over a hillshade of the same elevation model; Ordnance Survey grid.

![](Pictures/NRG_179_48_11_well_records_open43.png){width="361.39pt" height="560.00pt"}

Figure 2. Each reference well's modern record, from the network's first reading in March 2005 to February 2026, by well group, with wells ordered by first reading, and below them the five wells in or beside the felled block (FE1 to FE4 and LIS1), which are not in the reference network. Bars above: the periods the models are fitted on or tested against. Dashed: January 2010, where every full-record fit starts, and the January 2018 split. Coloured: read; dark grey: dry, below the dipwell's base; light grey: flooded, inaccessible or lost; white: not read. Table 1 gives the sources of the readings of 1951--53 and 1989--96.

## []{#anchor}2.2 Meteorological forcing and PET

Potential evapotranspiration (PET) is worked out by Thornthwaite's method (Thornthwaite, 1948) from the temperature at RAF Valley, 16 km away. The method is used because it needs temperature alone, which the station records from December 1930, when the hindcasts begin. Its heat index is recalculated each month from the twelve months ending with it, so it keeps pace with the warming in the record. Penman--Monteith (Allen et al., 1998) and most other formulas need inputs the station records only from 1941 or 1957, so they could not drive the hindcasts; Appendix J compares four methods.

Rain differs more from place to place than temperature does, so it is taken from nearer the warren. The timing, which month was wet and which was dry, comes from Llanfaglan, the nearest gauge read through the modern record: 6 km away, with 411 of the 414 months from July 1991 to December 2025. The total is scaled to that of Newborough Forest, 3 km away, the one long record beside the warren, which caught 1.16 times RAF Valley's rain (95 % interval 1.12 to 1.21) over 1961--76. Llanfaglan caught 1.27 times RAF Valley's, so its months are multiplied by 0.92 (1.16 ÷ 1.27). In the months Llanfaglan has no reading, RAF Valley's are multiplied by 1.16. The joined series is called the warren rain record. Its mean over the full climate record is 995 mm a year. The total sets the size of β₁ but changes no forecast; the timing decides the forecasts, because no coefficient can put back a wet month that the gauge did not see. Appendix D compares the gauges.

Rainfall and PET enter for the month a reading describes, with no lag; a reading taken in the first days of a month describes the month before. The rainfall is the same at every well, with no allowance for what a forest canopy intercepts (Section 6.2).

## []{#anchor}2.3 Fitting windows and dry-spell rules

Every fit is per well, either on the well's full record, from January 2010, or on a common comparison window, the same 98 calendar months at every well, January 2018 to February 2026, so that wells are compared under the same climate. A one-month gap in the readings is filled by a straight line between its neighbours, for the fits only; no filled month is scored. Longer dry spells are treated as Appendix F describes.

# []{#anchor}3. The models and how they are tested

Each model adds one assumption about drainage to the one before. Every model is scored the same way, by the Nash--Sutcliffe efficiency (NSE; Nash and Sutcliffe, 1970) of the level it simulates from the weather alone (Section 3.5). An NSE of 1 is a perfect run, 0 is no better than quoting the well's mean level, and below 0 is worse than that mean.

## []{#anchor}3.1 The water budget and the TLM

The simplest model is a water budget. Each month's change in level is what the month's rain adds, less what its evaporative demand takes:

Δh(t) = β₁·P(t) − β₂·PET(t). (1)

Δh(t) is the change in level over month t, in metres, with the level h measured from the ground surface and negative below it. P(t) is the month's rainfall and PET(t) its potential evapotranspiration, both in metres of water. β₁ is the rise in the water table per unit depth of rainfall, and β₂ the fall per unit depth of evaporative demand; both are dimensionless, and both are fitted to each well's record by least squares. Nothing drains, so the level keeps every month's surplus.

The traditional linear model (TLM), this paper's name for a constant-drainage baseline, adds a constant monthly change, α₀, to Equation (1):

Δh(t) = α₀ + β₁·P(t) − β₂·PET(t). (2)

α₀ acts as a constant drainage: it lowers the water table by the same distance every month, whatever the level. Over the record it is fitted to, it balances the mean surplus of rain over demand. In a wetter or drier decade it no longer does, and the difference is carried into every later month, because nothing in the model pulls the level back.

## []{#anchor}3.2 The fixed-floor model

The physical step is to let drainage depend on the level. The further the water table stands above a level, *d*, the faster it drains:

Δh(t) = β₁·P(t) − β₂·PET(t) − β₃·(h(t−1) − *d*). (3)

*d*, the floor, is the level at which the drainage term is zero: above it the water table loses water, and below it the term returns water. β₃ is the share of the water table's height above *d* that drains away in a month. Written out, β₃·*d* is a constant, so this is the TLM with a term in the level added. β₃ is called identified where its estimate differs from zero at p \< 0.05; that is the rule behind the numbers of identified wells given below. For the projections (Section 3.8) the response time must also be no longer than 0.5 times the record fitted, and the standard error of β₃ no more than 0.5 times its value.

The term resembles Darcy's law, a flow in proportion to a difference in level, so it is natural to read *d* as the drainage base, the level the water finally runs down to, and to set it deep. But a well stands on a sloping water table, where groundwater arrives from higher ground as well as leaving for lower, and the term is the difference between the two. *d* is the level where they are equal, as the derivation of Knotters and Bierkens (1998) implies. Where the record is left to place it, it is called here the *fitted level*. It is a property of the well, not a simulated water level. Section 4.8.2 maps it. The drainage base, whether the sea, the river or the lake, may lie many metres below it.

The time a departure from *d* takes to fall to about a third (0.37) of its size, when rain and evaporation balance, is the response time, *t*~R~. It follows from β₃ alone, as *t*~R~ = −1/ln(1 − β₃) months. A large β₃ means a short response time: the water table forgets a wet or dry spell quickly. The readings give a response time of their own, without a drainage model. Each month's level is taken less the mean for its calendar month, and how closely each departure follows the last one's (the lag-1 autocorrelation, *r*) gives −1/ln *r* months.

The fixed-floor model sets *d* in advance, below the lowest water table, and so assumes that water only ever drains away. If wells did simply drain to a base below them, a floor set deep should forecast as well as one set shallow, which is tested by setting it at every depth from 0.5 to 8.0 m (Sections 4.2 and 4.3). The model fits β₁, β₂ and β₃ to each well by least squares. Two floors are followed through every test:

-   At 3.0 m below ground at every well, dune and forest alike. The depth is set by the readings, not by a score: it lies just below the deepest level read at any reference well since January 2010, 2.87 m, under the forest (CEH32, June 2012). On the open dune the deepest is 2.43 m. A floor chosen for the dune alone would stand at about 2.7 m; Section 4.3 gives its scores.

```{=html}
<!-- -->
```
-   At each well's depth to the sea at mean high water (1.88 m above Ordnance Datum, from the Admiralty tables for Caernarfon Bar). The sea is the one physical outlet that can be named. Across the 43 open-dune wells it lies 1.7 to 10.5 m below ground.

## []{#anchor}3.3 The fitted-level model

The fitted-level model is Equation (3) with *d* fitted rather than set, so the record places the fitted level at each well. Some of the code and outputs archived with this paper call it the fitted-floor or the balance-level model. It must lie below a well's mean level wherever rain adds more over the years than evapotranspiration takes, because drainage has to carry the difference away.

In a dry summer the water table can fall below the fitted level, and the drainage term then returns water. Section 4.8.2 asks whether that water is real. That section also tests a form in which β₂ weakens with depth, fitted to the mean record of each group of similar wells.

Written one month at a time, this is the model used by Pastas (Collenteur et al., 2019), widely used open-source software for groundwater records. Pastas reports it with different numbers, a gain, a response time and a base level, and that base level is the same fitted level: it should not be read as a drainage base. It is also fitted differently, to the levels where the fitted-level model is fitted to the monthly changes. Appendix B sets out the two forms, and Section 4.8.3 compares their results.

## []{#anchor}3.4 Fitting the drainage models

Both drainage models are fitted by the same rules: least squares on the monthly changes, or maximum likelihood at a well found dry for longer than a month, where each dry month enters only as the probability that the level lay below the bottom of the dipwell. The split-sample tests are fitted by least squares throughout, and fitting them by maximum likelihood instead reverses no ordering. Appendix F gives the rules in full.

## []{#anchor}3.5 Free runs, starting levels and skill

Every result is a free run. The model is taken back to the start and run forward on the weather alone, each month from its own previous level; the observed level never enters again. Each model is fitted to the same months at the same wells and run under the same rules, and no run is capped at the ground surface, except in the Ranwell test (Section 3.6).

The first comparison is in-sample: each model is fitted on the comparison window and run freely over the same months, which asks whether a model that has seen the months can reproduce their course without being corrected by them. It is made at the 41 wells with at least 80 fitted months in the window, so CEH28 and D25 are left out. The other tests are out of sample (Section 3.6).

The NSE, the main score throughout, judges a model's errors against the spread of the readings it is tested on. Appendix H judges the two drainage models against two other yardsticks, neither of which sees those readings: the TLM held level over the whole climate record, and each well's usual level for the month.

Runs over the modern record start from the well's first reading in the months being scored. Runs over the earlier records start each drainage model in 1930 at its steady level, h\*, the level at which drainage would remove exactly what the mean monthly rainfall and PET of the whole climate record, P and PET in metres, leave:

h\* = *d* + (β₁·P − β₂·PET)/β₃. (4)

The start is forgotten within a few years: started 1 m higher or lower, the 1989--96 run does not change. The water budget and the TLM have no such level, so each starts from the well's mean observed level over the months it was fitted on, and never forgets it. The steady level is not the fitted level. Drainage at h\* also carries away what average rain adds beyond average evapotranspiration, so h\* stands higher.

## []{#anchor}3.6 Out-of-sample tests

Six tests follow. Four take the model outside the months it was fitted on, into the other half of the modern record and three earlier periods; the fifth asks how much record it needs; and the sixth is a forecast of 2026. The first splits the modern record at January 2018: the model is fitted on one side and run freely across the other, both ways, each run starting from the first reading on the side it is scored on.

The other three reach back before January 2010, the first month any fit uses. All three tests run each well's coefficients fitted on the comparison window, as the projections do (Section 3.8), except at WMC3, and all run the model from 1930, so the level it starts from is forgotten long before the scored years. They ask whether today's aquifer, given that era's weather, reproduces the levels then recorded; they do not reconstruct the aquifer as it was. The second is the record of 1989--96 (Table 1), seven years drier than the record the fits are made on. It is scored on whether the level is in the right place. Of its 9 wells, 5 stood on open ground then and still do; NW11 and WMC3 were under forest, NW9 was open then and is under canopy now, and NW13 is open but 57 m from the forest edge. WMC3 was felled in December 2017, so its coefficients are fitted on the record from before that, January 2010 to December 2017, when it still stood under trees as it did in 1989--96. Those four are left to the forest results (Section 5.3).

The third is the modern network's own first years, March 2005 to December 2009, scored the same way, at the 16 wells on open ground with at least 24 monthly readings in the period. Seven forest wells were also read then (Section 5.3).

The fourth is Ranwell's readings of 1951--53 (Table 1). Where his pipes stood is not known exactly: his site sketch is not to scale, so each of the three sites can be placed in its slack but not at a point within it. Each is paired with modern wells in the same slack basin; the nearest is its headline pairing, chosen by distance before any run, and all 10 pairings, nine on open ground and NW11 under the forest, are also scored. The levels themselves therefore cannot be compared. The model runs at a modern well, at the headline pairings 93 to 133 m from where the site is placed, and the ground and the water table there need not stand as they did at his pipe. So each run's mean offset from his readings is removed, over the months when the water stood at least 0.05 m below the surface, and the test scores only the seasonal rise and fall. The run is capped at the ground.

The fifth asks how much record each model needs. The forecast across the split is repeated on shorter records, and each well's β₃ is refitted on every non-overlapping placement of each length; its stable length, N~β3~, is the shortest record from which the median departure from the full-record β₃ stays within 20 % at every longer length.

The last test is a forecast in the ordinary sense. The analysis ends at February 2026 and no fit uses a later month. With the models fixed there, each well was run from its February 2026 reading on the weather that followed, March to November 2026 (the warren rain record, which from January 2026 is RAF Valley's rain multiplied by 1.16, because the Llanfaglan readings used here end in December 2025; the PET is from RAF Valley's temperatures, and the station's months are still provisional). The forecasts and the marks they had to meet were written down before the readings of those months were opened. There were three marks for the fitted-level model: a smaller root-mean-square error than both the well's own usual level for the month and its reading in the same month of the year before; a mean error within the range of ordinary years, −0.13 to +0.11 m over the same months of 2018 to 2025, from fits made before 2018; and a root-mean-square error no more than 0.03 m larger than that of the floor at 3.0 m. The fixed floors and the TLM are run over the same months. So, for comparison only, are the two models learnt from the data, whose marks are separate (Section 3.9).

Two further runs are checks. To see whether an error in a past period is unusual, the fitted-level model is run the same way, at the same 5 open-ground wells, over every span of the modern record as long as the 1989--96 record, 84 months (Section 4.8.1). And the main tests are repeated, with every coefficient fitted afresh, on the rain of RAF Valley, the station the PET comes from, to show whether a result belongs to the gauge (Section 4.7).

## []{#anchor}3.7 Neighbouring wells

Two uses of a neighbouring well are tested. The first fills a gap in a record from the readings of another well, by a straight line fitted between the two; months that had been read were hidden and put back, and the misses compared with those of the models run on the weather (Appendix G). The second forecasts one well on another's coefficients: a well's fitted-level coefficients, fitted before 2018, are run at its nearest neighbour (median distance 136 m) and scored on the neighbour's record after 2018. The fitted level is a depth below the ground at its own well, so it cannot be carried to another as it stands. It is first moved by the difference between the two wells' depths to water in one month when both were read, the first such month after 2018. For comparison the raw level is run too. Both are scored on the same months, starting after the first twelve that both wells were read. The reading used for the correction is therefore never scored, and each of the twelve can be tried in its place (Appendix G). The correction was added after the raw test, which had tolerances fixed in advance (0.05 in r² and 0.05 m in median absolute bias); Appendix G gives that test, and the effect of distance.

## []{#anchor}3.8 Climate scenario

The projections take the UKCP18 probabilistic projections for Wales under the high-emissions scenario (RCP8.5; Met Office Hadley Centre, 2018): 3,000 joint samples of the change from 1981--2010. The 2050s are the 30 years 2040--2069, and the 2080s 2070--2099. Each sample's changes are applied as winter (November--March) and summer (May--September) multipliers to the mean rainfall and PET of each calendar month of the record from April 2005 to February 2026; April and October take the mean of the two. For the 2080s, summer rainfall changes by −24 % at the 50th percentile.

UKCP18 gives no PET, so its multiplier is made from temperature: each month of the weather record is warmed by the sample's change, and its PET worked out again by Thornthwaite's method, with the heat index it had in the record. At the 50th percentile that raises PET in the 2080s by +34 % in summer and +44 % in winter. Three other PET methods are computed from the same samples for comparison: Thornthwaite with its heat index recomputed; Oudin's formula (Oudin et al., 2005), which also needs temperature alone; and Penman--Monteith.

The projection compares two runs of the model at each well, on its fitted coefficients, without refitting: one on the mean year of April 2005 to February 2026, twelve monthly means of rainfall and PET repeated year after year, and one on the same year with the scenario's changes applied. Each run settles into a yearly cycle that no longer depends on the level it started from, and the projection is the difference between the two cycles, month by month. The starting level and the fitted level are the same in both runs, so neither affects the difference.

The difference can be written down without making the runs. Let Δ*q* be a month's change in forcing: β₁ times the change in its rainfall, less β₂ times the change in its PET. Of the change made in any month, a share 1 − β₃ is left after one month, (1 − β₃)² after two, and so on. The settled change in level, Δh, in a given calendar month therefore adds up that month's own change, Δ*q*₀, what is left of the change made one month before, Δ*q*₁, and so on back through the year to the change made eleven months before, Δ*q*₁₁:

Δh = \[Δ*q*₀ + (1 − β₃)·Δ*q*₁ + (1 − β₃)²·Δ*q*₂ + \... + (1 − β₃)¹¹·Δ*q*₁₁\] / \[1 − (1 − β₃)¹²\]. (5)

The divisor adds what is left from all the years before, in which the same changes were made. The summer fall is the mean of Δh over May to September. A negative Δh is a fall; Section 4.9 quotes falls as positive depths, at the 50th percentile of the samples, with the 10th to 90th. That range is the spread of the climate projections alone, for Wales as a whole; it leaves out the uncertainty of each well's fitted coefficients. The projections also assume that the coefficients hold under a climate the record has not seen, and that the fitted level stays where it is. If a drier climate also lowered it, the fall would be larger (Section 4.9).

## []{#anchor}3.9 Models learnt from the data

The models of Sections 3.1 to 3.3 state how the water drains. A model can instead be told nothing of drainage and learn the level from the weather and the readings. Two such models are used here, one on its own and one averaged with the fitted-level model. They are a check on the fitted-level model, not a fifth form: if it stated the drainage badly, they should forecast better.

The first is a regression, fitted at each well. The level is regressed on the rain and PET of the month and of the month before, on their averages over the months before that, weighted so that the weight halves every 1, 2, 4, 8, 16 or 32 months, and on the season (a sine and a cosine of the calendar month). The coefficients are held small by a penalty (ridge regression), chosen inside the fitting years. The second is the average of two forecasts: the fitted-level model's, and that of 200 randomized regression trees trained on all the wells of a group together, on the same weather. The regression is given no starting level; the fitted-level half of the average starts as that model does in each test (Section 3.5). Appendix K gives the settings.

Both are fitted on the same months as the fitted-level model and scored on the same tests (Section 3.6). They were picked from eight kinds after a look at the split, the short records, 1989--96 and 2005--09, so their scores there do not count as a test. Three tests were kept for judging them, and the marks were written down first: to count as better, a learnt model had to cut the error of the 2026 forecast by a tenth, and do no worse than the fitted-level model on Ranwell's seasons and under the main forest.

Whether a learnt model can be used in another climate is tested on an answer that is known. The regression is trained on the fitted-level model's own run in place of the readings, and given the climate of the 2080s (Section 3.8). The fall it returns should be the fitted-level model's. Trees are not taken to the 2080s, because a regression tree cannot return a level lower than those it was trained on.

## []{#anchor}3.10 Computer code and the use of AI

The analysis runs as one sequence of Python programs, archived with the data. The programs were written and revised with the help of Claude, a family of large language models developed by Anthropic, working to the author's instructions: Claude Opus 4.8, 5, 5.5 and 5.6, Claude Fable 5.1 and Claude Sonnet 5.5, between August and December 2026. Claude was also used to suggest checks on the results and to run them. It did not supply any data or numerical result: every number, table and plot is computed from the measured records by the archived programs, which give the same results each time they are run, and automatic checks compare the numbers in the text with the programs' output. The author chose the questions, the tests and the rules for judging them, and decided what the results mean.

# []{#anchor}4. Results on the open dune

## []{#anchor}4.1 The weather of the test periods

The record of rain and evapotranspiration runs from 1930, and the readings fall in five parts of it (Table 2, Figures 3 and 4). Over the whole of it the warren received 995 mm of rain a year on average against 637 mm of PET, a surplus of 357 mm. The surplus is made in winter: from May to September the average is a deficit of 75 mm. Single years run from a surplus of 32 mm in 1945 to 693 mm in 2000. PET has risen by 3 mm a decade (p \< 0.001); neither rainfall (p = 0.69) nor the surplus (p = 0.81) shows a trend.

The two sides of the 2018 split had much the same weather, with a surplus of 346 mm a year before it and 367 mm after it, both close to the long-term mean, although the later summers were somewhat drier. The split therefore tests a forecast into years the model has not seen, but not into a different climate.

The 1989--96 record does test that. Its surplus was 276 mm a year, 81 mm below the long-term mean, and nearly all of the shortfall came in summer: May to September brought 287 mm of rain against 357 mm, while winter rainfall was close to its mean. Four of the eight driest summers in 94 years fell in this period (1989, 1990, 1991 and 1995). Drier summers are also what the projections bring (Section 3.8), so of the test periods this is the closest to them. The water table shows it: at NW3 the yearly mean of the readings fell to about 1.2 m below ground in the early 1990s, against a lowest of about 0.7 m in the readings since 2005 (Figure 4b).

The network's first years, 2005--09, were wetter than average, with a surplus of 416 mm, and the readings stood high. Ranwell's years were close to average.

**Table 2.** The weather of the periods the models are fitted on and tested against, in mm a year: the warren rain record and Thornthwaite PET. Each figure is the sum of the period's mean for each calendar month. Winter is November to March and summer is May to September.

  ---------------------------------------------- ------ ----- ----- ----- ----- ------
  1951--53                                       984    635   348   460   382   −56
  1989--96                                       916    641   276   457   287   −150
  2005--09, from March 2005                      1065   649   416   485   379   −62
  2010--17                                       991    645   346   478   367   −69
  2018--26, to February 2026                     1030   662   367   503   346   −103
  Whole record, December 1930 to February 2026   995    637   357   469   357   −75
  ---------------------------------------------- ------ ----- ----- ----- ----- ------

![](Pictures/NRG_179_48p_03_weather.png){width="468.00pt" height="325.63pt"}

Figure 3. The weather behind the readings: rainfall less PET in each year, 1931--2025, (a) over the whole year and (b) from May to September. Bars start at the long-term mean: blue, wetter than the mean; brown, drier. Shaded: the periods of Table 2, in the colours of Figure 4; black bars: each period's mean. 1941 is left out, because one month's rain is missing.

![](Pictures/NRG_179_39b_05_long_record.png){width="468.00pt" height="375.71pt"}

Figure 4. The long record and the periods this paper uses. Shaded: Ranwell's readings of 1951--53; the Countryside Council for Wales (CCW) readings of 1989--96; the wet years 1998--2000, when no dipwell was read; the network's first years, 2005--09; and the comparison window, January 2018 to February 2026, on which the models are fitted. (a) The four models at CEH18, open dune, run from December 1930, with the readings from January 2010 in black. The fixed-floor and fitted-level models start at their steady levels (Section 3.5), the water budget and the TLM at their mean level over the fitting period. The water budget, without drainage, rises to 19.9 m above the ground; the TLM, draining the same amount every month, falls to 9.2 m below it; the two whose drainage depends on the level stay with the readings, with NSE 0.88 for the fixed floor at 3.0 m and 0.89 for the fitted-level model over the comparison window. (b) NW3, one of the 4 wells read in both 1989--96 and 2005--09: the fitted-level model run from 1930 and the readings, each as the mean of the last twelve months. The model runs above the readings through much of 1989--96 and below them in 2005--09, and close to them from 2010.

## []{#anchor}4.2 In-sample: what the drainage term adds

Table 3 gives the coefficients fitted on the comparison window. The fitted level stands at a median 1.3 m below ground, close to the median well's lowest reading, 1.21 m, and below the mean level at every well, by a median 0.82 m. The water table fell below it in dry spells at 15 of the 43 wells, where the drainage term returned a median 2.6 % of the water drained, and 19 % at most. The response time of the fitted-level model is 5.1 months at the median well, and 5.3 on the full record. The readings alone give 4.5 months on the full record, or 4.3 to 5.8 with a trend removed or reading error allowed for. That is close to the fitted-level model's 5.3 and less than half the 10.9 of the fixed floor at 3.0 m; 39 of the 43 wells are nearer the fitted level.

**Table 3.** The three models' coefficients on the open dune, each fitted per well on the comparison window: the median over the 43 wells, and the range. A negative β₂ would have evaporation raise the water table. The fitted level gives none; the TLM gives six, and the floor at 3.0 m one, at CEH6, whose water table stays within 0.91 m of the ground. There β₂ is positive only with the floor at about 2.2 m or shallower, above the deepest level read on the open dune. β₁ and β₂ are dimensionless; β₃ is per month; α₀ is the TLM's constant change, in mm of water level a month. It is not mm of water: in this model 1 mm of rain raises the level by about 4 mm. It balances the model's average, and should not be read as a measured drainage. The fixed floor is at 3.0 m. Without a level-dependent drainage term the TLM's constant must offset the mean of its rainfall and evaporation terms, so α₀ is large and negative. *t*~R~, the response time (Section 3.2): computed at each well and then the median taken. N~β3~: the length of record needed for a stable β₃ (Sections 3.6 and 4.4). The forest wells' coefficients are in Table 6.

  -------------------- ---------------------------------- ------- -----------------
  Fitted level         β₁                                 3.327   2.087 to 4.553
                       β₂                                 2.360   1.112 to 3.418
                       β₃                                 0.178   0.059 to 0.439
                       *t*~R~ (months)                    5.1     1.7 to 16.4
                       N~β3~ (months)                     48      ---
  Fixed floor, 3.0 m   β₁                                 3.822   2.144 to 5.602
                       β₂                                 1.499   −0.344 to 2.695
                       β₃                                 0.095   0.051 to 0.175
                       *t*~R~ (months)                    10.1    5.2 to 19.3
                       N~β3~ (months)                     24      ---
  TLM                  β₁                                 4.062   2.280 to 5.843
                       β₂                                 0.940   −1.460 to 1.908
                       α₀, change in level (mm a month)   −279    −560 to −140
  -------------------- ---------------------------------- ------- -----------------

The water budget can be set aside first. With no drainage it keeps whatever surplus its fitted rain and evaporation coefficients leave: at CEH18 it drifts from the record (Figure 5), and run from 1930 it rises above the ground there (Figure 4). By 1989--96, at the 5 open-ground wells then read, it is 15.1 m too high. The TLM, whose drainage is the same every month, also drifts there and falls metres below the record from 1930, while both drainage models follow it.

![](Pictures/NRG_179_48_12_water_budget_balance.png){width="468.00pt" height="389.20pt"}

Figure 5. The four models at CEH18, open dune. Top: monthly rainfall, from the warren rain record (Section 2.2), and PET by Thornthwaite's method (the models' forcing), Oudin's and Penman--Monteith's (to December 2023, where the hourly weather ends). Below: the observed level and each model's free run, fitted on the comparison window, January 2018 to February 2026 (shaded), and started at the first reading. The NSE in the legend is over every reading from the first; over the comparison window alone the two drainage models score 0.88 and 0.89, as in Figure 4. The water budget drifts from the record and the TLM runs below it; both drainage models follow it.

Run over the months it was fitted on, the TLM drifts, with a median NSE of 0.40 (Table 4, Figure 6). Letting drainage depend on the level raises that to 0.87 with the floor fixed at 3.0 m and 0.80 at mean high water, and fitting the level raises it to 0.90. The large step is the drainage term, which pulls the water table back when it departs. The step from a fixed floor to a fitted level is small, and part of it comes from fitting four numbers instead of three. Which model forecasts better is decided on months it has not seen (Section 4.3).

**Table 4.** Free-running skill of the TLM, the fixed floor at both its depths and the fitted level on the open dune, each fitted per well on the comparison window and scored over the same months, at the 41 wells with at least 80 fitted months. The fixed floor is at 3.0 m below ground, or at each well's depth to the sea at mean high water.

  ------------------------------ ------- ----
  TLM                            0.402   39
  Fixed floor, 3.0 m             0.866   41
  Fixed floor, mean high water   0.798   41
  Fitted level                   0.897   41
  ------------------------------ ------- ----

![](Pictures/NRG_179_08_lcsc_07_wellset_mean_free_run_open43.png){width="468.00pt" height="171.15pt"}

Figure 6. The runs Table 4 scores: the mean observed level (black) against the mean of each model's free run, over the 41 open-dune wells. Each model is fitted per well on the comparison window, January 2018 to February 2026, and run once, without a break, from the first observed level through any gap in the record, scored on every month read; months in which a well was found dry are not scored. Means are over the wells read each month, at least 36. Fitted-level model in green, fixed-floor model at 3.0 m in grey (dashed), TLM in orange (dotted); the legend gives each median NSE.

How well a fixed floor fits depends on where it is set (Figure 7). The median NSE is highest, 0.89, with the floor at 2.1 m, within the range of levels read on the open dune. Set deeper, the floor fits worse: 0.86 at 3.0 m and 0.70 at 8.0 m, while the drainage it computes approaches the TLM's constant.

![](Pictures/NRG_179_48_14_floor_depth_open43.png){width="468.00pt" height="468.00pt"}

Figure 7. At each floor depth from 0.5 to 8.0 m below ground, the fixed-floor model is fitted separately to each of the 43 open-dune wells, on the comparison window, January 2018 to February 2026. The black line is the median of the 43 results, and the grey band holds the middle half of them. (a) NSE; the best median is with the floor at 2.1 m. (b) The drainage the fixed-floor model computes, as a fall in level a month, which changes little once the floor is below the levels read. Orange, dotted: the traditional linear model's constant drainage, the limit of a floor infinitely deep. Green: the fitted-level model, the median of each well's drainage at its own fitted level (median depth 1.3 m), so it need not lie on the curve. Blue shading: the levels read on the open dune, at the median well (dark, to 1.21 m) and at any of the 43 (light, to 2.43 m, dotted line). Blue dash-dotted line: the deepest level read at any reference well since January 2010, 2.87 m, under the forest; the fixed floor, dashed, lies just below it at 3.0 m.

## []{#anchor}4.3 Across the 2018 split

Fitted before January 2018 and run freely over the years after, the fitted-level model has a median NSE of 0.87. Fitted after and run back over the years before, it has 0.82 (Figure 8; every well in Appendix A), and it scores at least 0.60 at every well, whichever way it is run. The fixed-floor model scores 0.85 and 0.80 with the floor at 3.0 m, and 0.80 and 0.68 at mean high water. Against the floor at 3.0 m the fitted-level model is the better at 65 % of wells each way, but this carries less weight than 43 separate trials would: the wells share the same weather and stand in the same body of water, so neighbours tend to do well or badly together. It leads at most wells, but its lead is small.

A fixed floor's forecasts depend on its depth in the same way. From about 2 m down, the deeper it is set, the worse it forecasts: 0.86 and 0.82 at 2.7 m, 0.85 and 0.80 at 3.0 m, 0.83 and 0.77 at 3.7 m, and 0.74 and 0.60 at 6.0 m, forward and in reverse. The best single depth for all 43 wells in this test, about 2.2 m (2.1 m in the fits of Figure 7a), scores 0.87 and 0.84, no worse than the fitted level, but that depth was chosen in hindsight, from the scores it is judged by. The deep floor's assumption, that water only drains away, is therefore not supported by the forecasts.

The TLM has no skill out of sample: −0.33 forward and −0.83 in reverse. At most wells the well's mean level would have been the better forecast. So the large step is again from constant drainage to drainage that depends on the level.

![](Pictures/NRG_179_50_56_split_model_b_open43.png){width="468.00pt" height="200.71pt"}

Figure 8. The split-sample test at January 2018, at the 43 open-dune wells. Left: each model fitted to the years before the split and run forward over the years after; centre: fitted to the years after and run back over the years before. Each line is, month by month, the median over the wells of the model's level less the level read (m; above zero, the model is too high); months filled in a record are not counted. The fitted-level model (green) and the TLM (orange) are drawn with the band holding the middle 80 % of wells (10th to 90th percentile); the fixed-floor model of Section 3.2 is drawn as its median only, with the floor at 3.0 m (grey, dashed) and at mean high water (dark grey, dashed). A break in a line is a month no well was read. Right: each well's NSE forward against its NSE in reverse, one marker per well and model (a point on the diagonal scores the same both ways); an NSE below −1.5 is drawn at −1.5, and the number of such points is given under the panel. Every well's own run is in Appendix A; the forest wells are in Figure 16.

## []{#anchor}4.4 How much record each model needs

The fitted-level model needs less record for a forecast than might be expected. Fitted on only 24 months before 2018, its median forward NSE is 0.86 at the 39 wells with enough readings in them, against 0.87 from the whole record before 2018 (Figure 9a). Its lead over a fixed floor is wider on so short a record: on the same 24 months the fixed-floor model scores 0.77 with its floor at 3.0 m and 0.63 at mean high water, and in reverse, fitted on the first 24 months after the split, 0.70 and 0.21 against the fitted-level model's 0.83. The TLM scores −1.1 forward.

The drainage coefficient settles more slowly than the forecast. For a stable β₃ the fitted-level model needs 48 months at the median well, and the fixed-floor model 24, because a level that is set cannot trade against β₃. A short record therefore gives the fitted-level model a forecast before it gives a settled coefficient. The fixed-floor model settles its coefficient sooner, but takes longer to forecast as well.

![](Pictures/NRG_179_50_06_record_length_paper_open43.png){width="468.00pt" height="216.15pt"}

Figure 9. How much record each model needs, at the 43 open-dune wells. (a) The median NSE of the forward split-sample forecast (Section 4.3) against the months fitted before January 2018, for the TLM (orange, dotted), the fixed-floor model with its floor at 3.0 m (grey, squares, dashed) and at mean high water (grey, diamonds, dash-dot) and the fitted-level model (green); the last point is the whole record before the split. (b) For the three drainage models, how far β₃ departs from its full-record value when it is refitted on every non-overlapping placement of each length. Each well's median departure is taken first, then the median over the wells. Dotted: the 20 % tolerance of Section 3.6. The longer lengths have few placements in the record (4 at 48 months, 3 at 60, 2 at 80 and 1 from 100 up), each under different weather, so the curves in (b) are not smooth. Each well's stable length is found well by well, so N~β3~ (Table 3) need not lie where a median curve crosses the line.

## []{#anchor}4.5 The hindcasts

Each model is run through three earlier sets of readings: those of the Countryside Council for Wales (CCW), 1989--96; the early years of the modern record, 2005--09, before the years the fits use; and Ranwell's, 1951--53. They are taken one at a time, then together.

### []{#anchor}4.5.1 The CCW set, 1989--96

At the 5 wells on open ground, the fitted-level model puts the water table 0.18 m too high at the median well, with NSE 0.30 (Figure 10). The fixed-floor model at 3.0 m does better here: 0.05 m too low, with NSE 0.70. Its small average error is partly errors cancelling, because it runs too low in 1989--91 and slightly too high in 1992--95, but its month-by-month error is smaller too (RMSE 0.16 m against 0.25 m). At mean high water it is 0.15 m too low, with NSE 0.15.

The model with the smallest mean error is the fitted level at 2 of the 5 wells, the floor at 3.0 m at 2 and the floor at mean high water at 1. With five wells, and a ranking that changes with the rain gauge (Section 4.7), this period does not choose between them.

The fitted-level model's score is the same if each run starts from the first reading instead of in 1930. The TLM started from the first reading is 1.03 m too low, with NSE −16.

![](Pictures/NRG_179_39_04_hindcast_open_ground.png){width="468.00pt" height="377.13pt"}

Figure 10. The per-well hindcast of 1989--96 at the 5 wells on open ground. Each well free-runs from 1930 on fitted-level coefficients fitted on the comparison window, which does not overlap the period, and is compared with the Countryside Council for Wales readings. The 4 wells in or beside the forest are in Figure I2. The grey lines are the fixed-floor model of Section 3.2, with the floor at 3.0 m (dashed) and at each well's depth to mean high water (dash-dot). They are the other candidate's answer in a drier climate. The green band is the fitted-level model with β₁ raised by up to 10 %, allowing for a stronger response to rain in 1989--96 than now. The dotted line is the bottom of the dipwell. The last panel gives each well's mean error over 1989--96, the model less the readings, so a positive error is a model too high: the fitted-level model (green dots) and the fixed-floor model at 3.0 m (open squares) and at mean high water (open triangles). The grey band is the range of the fitted-level model's error at the median open-ground well over the 14 spans of 84 months in the modern record (Section 4.8.1). The 8 latest spans overlap the months the model was fitted on, so for them the error is partly in-sample; the other 6 give −0.13 to +0.02 m.

### []{#anchor-1}4.5.2 The modern record's early set, 2005--09

At 16 open-ground wells the models err the other way, and they agree (Figure 11). The fitted-level model puts the water table 0.13 m too low at the median well, with NSE 0.61; the fixed floor is 0.12 m too low at 3.0 m, with NSE 0.62, and 0.10 m too low at mean high water, with NSE 0.40.

The error is small but general: the fitted-level model is too low at 15 of the 16 wells. It is largest at the start, 0.24 m in 2005 and 0.07 m in 2009. Three wells account for the poorest scores: CEH4, CEH18 and NW7, where the model follows the rises and falls but sits 0.24 to 0.41 m too low. At the other 13 the NSE is 0.34 to 0.86, although 12 of them are still slightly too low.

![](Pictures/NRG_179_39b_04_hindcast_open.png){width="440.00pt" height="552.48pt"}

Figure 11. The per-well hindcast of 2005--09, laid out as Figure 10 is, at the 16 open-ground wells with at least 24 monthly readings in the period. Each well free-runs from 1930 on coefficients fitted on the comparison window: the fitted-level model (green) with β₁ raised by up to 10 % (green band), and the fixed-floor model at 3.0 m (dashed) and at mean high water (dash-dot). Readings are in black, and the dotted line is the ground surface. The last panel gives each well's mean error, the model less the readings, so a negative error is a model too low; its grey band is the range over the 14 modern spans, as in Figure 10.

### []{#anchor-2}4.5.3 Ranwell's set, 1951--53

Ranwell's pipes can be placed only in the slack they stood in, not at a point within it, so the models cannot be asked to match his levels, only their seasonal rise and fall (Section 3.6).

With each run's mean offset removed, the fitted-level model has a median NSE of 0.82 at the three headline pairings, against 0.46 for the fixed floor at 3.0 m and 0.53 at mean high water (Figure 12). Over the 9 same-basin pairings with open-ground wells it still leads: 0.74, against 0.57 and 0.58 (every pairing in Table C1).

Llanfaglan was not read then, so these runs use RAF Valley's months, corrected to the warren (Section 2.2). On the rain Ranwell's own gauge caught, every model scores lower but the fitted level still leads: 0.75 at the headline pairings, against −0.10 for the floor at 3.0 m and −1.45 at mean high water (Table D3). The seasonal timing is reproduced at all three sites; the 1951 summer draw-down is under-predicted at two of them.

![](Pictures/NRG_179_44_07c_hindcast_paper_open43.png){width="468.00pt" height="434.07pt"}

Figure 12. Ranwell's 1951--53 monthly mean levels at the three headline sites (black) against the free run at the paired well of the fitted-level model (green) and of the fixed-floor model, with its floor at 3.0 m (grey, dashed) and at mean high water (grey, dash-dot), each on coefficients fitted on the comparison window. Each run's own mean offset, Ranwell's mean level less the run's over the months he read the water at least 0.05 m below the surface, is added to it, so the figure scores the seasonal swing, not the level, and each run is capped at the ground surface (dotted). Lines break where a month has no reading. Site 8 was read in 1951 only, in 10 months.

### []{#anchor-3}4.5.4 The three periods together

The three periods ask different things. Ranwell's scores the swing about the mean, and there the fitted level leads clearly. The other two score the mean itself, and there it does not: the floor at 3.0 m does better in 1989--96 and as well in 2005--09. In both, each of the two models is nearer the readings at every open-ground well than the well's usual level for the month is (Table H1).

No single change to the rainfall response would mend both 1989--96 and 2005--09, since raising β₁ enough to lift the levels of 2005--09 puts those of 1989--96 further out.

### []{#anchor-3}4.5.5 Running back from a short record

A shorter record can also be run back. On Ranwell's seasons 24 months of a well's record serve: 0.79 from the last 24 months and 0.83 from the first, against 0.82 from the comparison window.

In 1989--96 the result depends on which months are used. Fits on the last 24 to 144 months of the modern record put the water table between 0.13 and 0.25 m too high; fits on the first 24 to 144 months put it between 0.04 m too low and 0.14 m too high, except that on the first 36 months β₃ is not pinned down and the run drifts far outside the levels read.

A short record can serve the coming years and still not be safe in another climate.

## []{#anchor-3}4.6 Neighbouring wells

A gap is best filled from the nearest well, by a straight line fitted between the two. Over both hidden stretches that missed the spring levels by a median 0.041 m, against 0.122 m for the fitted-level model run on the weather. The further the donor, the larger the miss (Appendix G).

A neighbour's coefficients serve a typical open-dune well almost as well as its own, once the fitted level is corrected by one shared reading. The median r² is 0.89, the same as on a well's own coefficients, the median absolute bias is 0.06 m against 0.05 m, and the NSE is 0.81 against 0.86. Taken over raw, the level is 0.08 m out at the median well and the NSE is 0.78, and a few wells are more than 0.5 m out. The corrected level holds to about 1 km, being a median 0.07 to 0.09 m out at any distance up to that and 0.15 m beyond (Figure G3). A borrowed fit is a starting point until the well has its own two years of record.

## []{#anchor-4}4.7 Does the choice of rain gauge change the result?

On the open dune it changes little. With every coefficient fitted afresh on RAF Valley's own rain, the fitted level still leads the fixed floor at 3.0 m across the split, by 0.12 forward and 0.06 in reverse, against 0.02 both ways on the warren record. Appendix D gives every test, and repeats them on a third gauge, where the fixed floor is narrowly ahead in reverse.

Three other results do depend on the gauge. Under the main forest the fitted level scores 0.18 forward and 0.24 in reverse on RAF Valley's rain, against 0.72 and 0.50 on the warren record. In 2005--09 its error is twice as large on RAF Valley's rain, 0.27 m. And in 1989--96 the fixed floor at 3.0 m leads on the warren record and the fitted level on RAF Valley's, although the fitted level's own error changes little, 0.18 and 0.14 m too high.

## []{#anchor-4}4.8 Diagnostic checks

### []{#anchor-4}4.8.1 The error in past climates

Over a modern span as long as the 1989--96 record, the fitted-level model's error is small. Over the 6 spans that end before the fit window it was between 0.13 m too low and 0.02 m too high at the median well, and over all 14 between 0.13 m too low and 0.04 m too high.

Over 1989--96 it was 0.18 m too high, further out than over any modern span. That period was also drier than any of them: its rainfall less PET over the seven years read, May 1989 to April 1996 (Table 2 gives calendar years), was 89 mm a year below the mean since April 2005 (373 mm), where every modern span lay within 35 mm. The 2005--09 error, 0.13 m too low, is at the edge of the modern range.

Four things that might bear on the 1989--96 error were measured (Appendix H). Fitted separately before and after the December 2017 clearfell, the wells' rainfall response fell by 4.4 % across 17 wells (the felled well, 4 beside the felling and 12 controls), which is not significant (p = 0.12). Every open-ground well stands at least 275 m from the forest. With Penman--Monteith evaporation the modelled level is higher still. And the error shows no trend with distance from the retreating shore.

### []{#anchor-4}4.8.2 Where the fitted level lies

The record places the fitted level only loosely, because β₃ and *d* trade against each other: a larger β₃ with a shallower level fits almost as well as a smaller β₃ with a deeper one, and the errors of the two estimates are correlated by 0.80 at the median well.

Placed on the ground, the fitted level rises and falls with the water table (Figure 13). The open dune's water table is a dome. It rises 2.6 m from the lake, Llyn Rhos-Ddu, to a crest about 860 m into the warren and then falls about 8.5 m to the shore. To set the two side by side, a straight section was drawn from the lake over the crest to the shore (the dashed line in Figure 13a). At the 15 open-dune wells within 250 m of that section, the fitted level stands between 9.9 m above Ordnance Datum near the crest and 1.7 m near the shore, 0.2 to 1.8 m below each well's own mean level. Mean high water lies a median 1.5 m below the fitted level at the third of wells nearest the shore, and 6.6 m below it at the third farthest inland.

![](Pictures/NRG_179_dome_balance.png){width="417.36pt" height="560.00pt"}

Figure 13. The water-table dome and the fitted level. (a) The mean water table, January 2010 to February 2026, kriged from the wells, in metres above Ordnance Datum, with the direction of flow (arrows) and the crest from which water moves both ways (red; dashed where no well stands on it). The lake is drawn from its mapped outline; the cross is its gauge. (b) A section along the dashed line in (a), from the lake over the crest to the shore: the water table in its mean and dry states, and the open-dune wells within 250 m of the line, each with its mean level (circle) and its fitted level (triangle). Dash-dot: mean high water.

Below *d* the model returns water to the well. When drainage was made to stop at *d* and never reverse, and the coefficients were fitted again, the median score did not change forward (0.87) but fell in reverse, from 0.82 to 0.75. Letting evapotranspiration weaken with depth did not change this: at the wells that fall below *d*, the best fit had no weakening.

### []{#anchor-4}4.8.3 With Pastas's own coefficients

Fitted independently to the same wells, Pastas ranks them almost identically (Spearman ρ 1.00 for β₁, 0.95 for β₂ and 0.98 for β₃), but its β₃ is a fifth smaller (0.80 times as large) at the median well, mostly because of what it is fitted to (Section 3.3). The main tests were repeated with Pastas's own coefficients, and Pastas gives the same answers (Appendix B). On the open dune it scores 0.88 forward and 0.83 in reverse, against the fitted-level model's 0.87 and 0.82, and it projects a summer fall of 0.37 m in the 2080s, against 0.35 m. Of 14 orderings and signs taken from these tests, 11 hold, two are level, and one does not: the 1989--96 ranking against the fixed floor at 3.0 m, which the fitted-level model loses too. It follows Ranwell's seasons as well, and is too low in 2005--09 as well. A reader who fits Pastas instead reaches the same conclusions. The monthly form is used here because it lets the four models differ in their drainage alone, and because each coefficient reads as a monthly change in level. Where the response time itself is wanted, Pastas is the better estimator (Appendix B).

### []{#anchor-5}4.8.4 Letting the fitted level move

Two further forms of the model were tried, one whose level moves up and down with a modelled dome of groundwater, and one whose level sinks but does not rise (Appendix E). With the dry years 2011--12 left out of the fit, the typical error over them falls from 0.12 m with the level held still to 0.06 and 0.03 m. With the wetter years 2023--24 left out it falls from 0.05 m to 0.02 and 0.03 m, but with the wet years 2015--16 left out it grows, from 0.06 m to 0.11 and 0.09 m. Over 2005--09 it hardly changes: 0.12 m, against 0.12 and 0.11 m. Neither form passed the test on years left out that was set beforehand.

## []{#anchor-5}4.9 Projected summer levels

Under the scenario of Section 3.8, the median sustained fall of the summer level is 0.17 m in the 2050s (0.02 to 0.33 m from the 10th to the 90th percentile) and 0.35 m in the 2080s (0.12 to 0.59 m). The 2050s scenario lowers rainfall less PET by 114 mm a year, somewhat more than the drier period of 1989--96 fell below the mean since April 2005 (89 mm a year), so this projection sits near the edge of what the hindcast has tested, and carries its error. The 2080s scenario lowers it by 233 mm a year, which takes away 62 % of the mean surplus since April 2005 (373 mm) and is drier than any run of four years or more in the record since 1930.

The fixed-floor model gives 0.18 and 0.37 m with its floor at 3.0 m, and 0.21 and 0.44 m at mean high water. The fixed floor's smaller β₃ makes a lasting change in rain or evaporation move its settled level further, and its slower return carries a summer deficit forward.

These falls assume that the fitted level holds still. If it moves with the dome the 2080s fall is 0.64 m, and if it sinks but does not rise 0.83 m, against 0.35 m (Appendix E, whose plain least-squares fits give 0.66, 0.83 and 0.34 m). None of the three is a tested forecast, because that climate is drier for longer than any in the record. They show how far the answer depends on the form of the model, and that the fall with a level held still is more likely to be too small than too large.

The PET method moves the projection more than the choice between a fitted and a fixed level does (Figure 14). Penman--Monteith, which also follows humidity and sunshine, gives falls of 0.17 and 0.35 m, the same as Thornthwaite with its heat index kept as recorded. The match is in the fall, not in the evaporative demand: Penman--Monteith asks for more in summer and less in winter, and here the two differences roughly cancel. At another site or under another ensemble they need not. The two temperature formulas left to follow the warming give less: Oudin 0.11 and 0.23 m, and Thornthwaite with its heat index recomputed 0.09 and 0.21 m (Appendix J).

![](Pictures/NRG_179_50_61_projection_by_pet_method_open43.png){width="468.00pt" height="222.94pt"}

Figure 14. The projected summer fall of the water table on the open dune under UKCP18 RCP8.5, in the 2050s (left) and the 2080s (right), with PET worked out four ways: by Thornthwaite's method with its heat index kept as recorded (the method of Section 3.8), by Penman--Monteith, by Oudin's formula, and by Thornthwaite's method with its heat index recomputed. Each marker is the 50th percentile over the 3,000 UKCP18 samples of the median fall over the 43 open-dune wells, and the bar runs from the 10th to the 90th percentile. These are medians over the sampled changes, and Table 5 gives the same medians. Green: the fitted-level model; grey: the fixed-floor model with its floor at 3.0 m (squares, dashed) and at mean high water (diamonds, dash-dot).

Table 5 sets the three models side by side on every open-dune test in this paper.

**Table 5.** The three model forms, the fixed floor at two depths, on every open-dune test in this paper. Medians over the 43 wells unless stated. Free-run NSE: in-sample over the comparison window (Section 4.2). Split-sample NSE: fitted on one side of January 2018 and run freely across the other (Section 4.3). Ranwell: NSE after each hindcast's mean offset is removed, at the nearest pairing at each of the three sites, and over the 9 same-basin pairings with open-ground wells (Section 4.5). Level error: modelled less observed level, + = too high; 1989--96 at 5 wells and 2005--09 at 16, run from 1930 (Section 4.5). Record for a stable β₃: Section 4.4. Best: scores within 0.01 of each other are counted as equal; None: the models lie too close together to choose. Summer fall: UKCP18 RCP8.5 (Section 4.9). ---: not computed. The TLM is not run on Ranwell's seasons: those runs start from a steady level in 1930, and the TLM has none. Its 1989--96 entries are from runs started at each well's first reading; run from 1930 it drifts metres.

  --------------------------------------------- ------------- ------------- ------------- ------- ------------------------
  Free-run NSE, comparison window (41 wells)    0.90          0.87          0.80          0.40    Fitted level
  Split-sample NSE, forward                     0.87          0.85          0.80          −0.33   Fitted level
  Split-sample NSE, reverse                     0.82          0.80          0.68          −0.83   Fitted level
  Forward NSE from two years of record          0.86          0.77          0.63          −1.1    Fitted level
  Ranwell's seasons, 3 headline pairings, NSE   0.82          0.46          0.53          ---     Fitted level
  Ranwell's seasons, 9 open pairings, NSE       0.74          0.57          0.58          ---     Fitted level
  1989--96 NSE (5 wells)                        0.30          0.70          0.15          −16     Changes with the gauge
  1989--96 level error, m                       +0.18         −0.05         −0.15         −1.03   Changes with the gauge
  2005--09 NSE (16 wells)                       0.61          0.62          0.40          ---     Fitted level and 3.0 m
  2005--09 level error, m                       −0.13         −0.12         −0.10         ---     None
  March--November 2026, RMSE, m (39 wells)      0.11          0.10          0.11          0.14    None
  Record for a stable β₃, months                48            24            24            ---     Fixed floor
  Summer fall, 2050s / 2080s, m                 0.17 / 0.35   0.18 / 0.37   0.21 / 0.44   ---     ---
  --------------------------------------------- ------------- ------------- ------------- ------- ------------------------

## []{#anchor-5}4.10 A forecast of 2026, and two models learnt from the data

March to November 2026 was dry: 533 mm of rain, against 718 mm on average in the same months of 2018 to 2025, with almost none in July. Run through it from the February readings, the fitted-level model had a median root-mean-square error of 0.11 m over the 39 open-dune wells with at least six readings (Figure 15a). A well's usual level for the month would have missed by 0.26 m, and the model came nearer at 38 of the 39 wells; the reading of the same month a year before would have missed by 0.34 m, and the model beat it at all 39. The model's mean error was +0.02 m, inside the range of ordinary years. At each well's lowest reading of the year the median error was −0.04 m, where the usual level stood 0.25 m too high. The model met all three marks. Three more wells went dry, and in 10 of their 13 dry months the model had the water at or below the depth at which they do so (Appendix K). It returned too quickly in the autumn: in November the median well stood 0.22 m lower than forecast. The year does not choose between the drainage models, since the fixed floors missed by 0.10 m (at 3.0 m) and 0.11 m (at mean high water), and the TLM by 0.14 m.

Neither model learnt from the data (Section 3.9) was shown to forecast better. Both did better on Ranwell's seasons and, over the two directions together, under the main forest (the regression only in reverse: 0.79 against 0.50, but 0.65 against 0.72 forward). Neither cut the 2026 error by a tenth: the regression's was 0.112 m and that of the average with trees 0.103 m, against 0.108 m. The regression works from the weather alone, where the fitted-level model starts from the February reading. Within the recorded climate the fitted-level model therefore gives up little to models free to take any form.

Outside that climate the learnt models cannot serve. The regression does not return the known answer. Trained on the fitted-level model's own run, whose fall by the 2080s is known, it gave back the part due to rain correctly, 0.06 m, and nearly three times the part due to evaporation, 0.82 m in place of 0.29 m (Figure 15b). Evaporation has changed so little from year to year that the record cannot teach the regression what a lasting rise would do: the rise projected for the 2080s is 14 times the standard deviation, over the fitting years, of the longest average it was given, the one whose weights halve every 32 months. The regression trained on the readings gives a fall of 0.59 m, which for the same reason is not evidence of a larger fall. The fitted-level model avoids this because it states one response to evaporation, learnt from the seasons and applied to every month. That is an assumption, and no reading yet taken can test it for a climate that warm.

![](Pictures/NRG_179_48u_05_forecast_2026.png){width="468.00pt" height="190.12pt"}

Figure 15. A forecast of 2026, and a learnt model's use in another climate. (a) The median over the 39 open-dune wells scored, each of them read for all nine months from March to November 2026: the readings (black), the fitted-level model run from February 2026 (blue), the regression on past weather (orange) and each well's usual level for the month over 2018 to 2025 (grey, dashed). No fit uses these readings, and the forecasts were fixed before they were opened. (b) The median summer fall by the 2080s that the fitted-level model gives, split into the part due to rain and the part due to evaporation (blue), and the same parts returned by the regression after training on that model's run (orange).

# []{#anchor-5}5. Applying the models to the forest

The fitted-level model was chosen on the open dune. Here the same models are applied, unchanged, to the 16 reference wells in the forest: ten in the main forest, five in the coastal forest, and WMC3, which was clear-felled in December 2017 and is reported by name (Section 2.1, Figure 1). None is among the 43 open-dune wells. No model represents what the trees do to the water (Section 6.2), so this is a test of how far a model defined on open dune carries.

**Table 6.** The three models' coefficients at the forest wells, fitted on the comparison window. Units as in Table 3: the TLM's constant α₀ is a movement of the water table, in mm of level a month, not an amount of water removed. Under the main forest the range over the 10 wells is given, not a median, because the fitted-level model's β₃ is identified only at NW11 (0.11 a month; the other nine, 0.01 to 0.04, cannot be told from zero); its response time there is not quoted, nor the fixed floor's, which has no value where β₃ is negative.

  -------------------- ---------------------------------- ------- -----------------
  Fitted level         β₁                                 1.916   1.762 to 3.845
                       β₂                                 1.276   1.984 to 4.050
                       β₃                                 0.094   0.005 to 0.106
                       *t*~R~ (months)                    10.2    ---
  Fixed floor, 3.0 m   β₁                                 2.011   1.933 to 3.899
                       β₂                                 1.288   2.074 to 3.764
                       β₃                                 0.065   −0.019 to 0.099
                       *t*~R~ (months)                    15.0    ---
  TLM                  β₁                                 2.112   1.858 to 4.299
                       β₂                                 0.926   1.407 to 4.042
                       α₀, change in level (mm a month)   −137    −286 to 77
  -------------------- ---------------------------------- ------- -----------------

**Table 7.** The three models' median skill at the forest wells: in-sample over the comparison window, and across the January 2018 split, as in Tables 4 and 5.

  --------------------------------- ---------------- ------ ------ ------ ------
  Free-run NSE, comparison window   Coastal forest   0.83   0.87   0.88   0.66
                                    Main forest      0.83   0.82   0.80   0.69
  Split-sample NSE, forward         Coastal forest   0.85   0.84   0.88   0.70
                                    Main forest      0.72   0.76   0.70   0.34
  Split-sample NSE, reverse         Coastal forest   0.82   0.82   0.82   0.46
                                    Main forest      0.50   0.50   0.50   0.36
  --------------------------------- ---------------- ------ ------ ------ ------

![](Pictures/NRG_179_50_56_split_model_b_forest.png){width="468.00pt" height="335.11pt"}

Figure 16. As Figure 8, for the main forest (10 wells, top) and the coastal forest (5 wells, bottom).

## []{#anchor-5}5.1 How well it forecasts there

The model works in the forest too, less closely than on the open dune and less evenly from well to well. In the coastal forest the fitted-level model has a median NSE of 0.85 forward and 0.82 in reverse (Table 7, Figure 16), about what it has on the open dune, and β₃ is identified at 4 of the 5 wells.

In the main forest it has 0.72 forward and 0.50 in reverse over the 10 wells. NW11, on the eastern border, does best (0.84 and 0.79). Going forward 8 of the 10 score 0.6 or more, and two fail: CEH13 (−0.30) and CEH14 (−1.13). Five more wells, put in for the felling of December 2017 and outside the reference network, follow the readings of the comparison window as closely as the main forest's do (Table I2), and the record places the fitted level at only one of them (Appendix I). The TLM is much the weakest again, at 0.34 and 0.36.

These scores depend on the rain used (Section 4.7). A likely reason is the slow response of these wells. Where the water table takes years, not months, to forget a wet month, an error in the rain is carried forward and adds up.

## []{#anchor-5}5.2 What fixing the floor does there

On the open dune the fitted-level model is generally the better model. It beats the fixed floor at 3.0 m across the 2018 split, on two years of record and on Ranwell's seasons, about equals it over 2005--09 and in 2026, and loses to it only in 1989--96 (Table 5). In the forest it still beats the TLM clearly, but not the fixed floor: the two forecast about equally well at the median well, and where the fixed floor fails worst, at CEH14, the fitted level fails less badly (−1.1 against −5.4, forward). Under the main forest the fixed floor scores 0.76 forward and 0.50 in reverse, against 0.72 and 0.50 for the fitted level, and in the coastal forest 0.84 and 0.82, against 0.85 and 0.82. The depth of the fixed floor matters less here than on the open dune, provided it is not shallow.

The reason is what each model asks of the record. The fitted-level model needs the record to place both β₃ and the level. On the open dune the water table moves far enough above that level, and returns fast enough, for it to do so at every well. At nine of the main-forest wells it returns slowly: the fitted β₃ is 0.01 to 0.04 a month and cannot be told from zero, so the level, which is found by dividing by β₃, is not placed either. Refitted on the full record in place of the comparison window, it moves by a median 1.9 m over the 10 wells, against 0.11 m on the open dune. Fixing the floor takes that unknown away, and with one number fewer to find, the record identifies β₃ at 6 of the 10 wells, against 1.

The forecasts hold even where the fitted level itself is not placed. When β₃ is small, what the model needs is the product of β₃ and the level, a nearly steady monthly drainage, and the record gives that product well although it cannot divide it. With β₃ near zero the fitted-level model comes close to the TLM, whose drainage is the same every month. What separates them is the weak pull that remains, which takes years to act. Such a well can be forecast within the recorded climate. It has no response time or fitted level that can be quoted, and nothing to say how it would settle in a different climate.

At CEH14 a fixed floor fails altogether, because the fit needs about 0.09 m of rise a month beyond what its rain and evaporation terms supply. The well stands on the flank of the bedrock ridge, below higher ground, and could be receiving water from there; the record does not show that it does (Appendix I).

## []{#anchor-5}5.3 The forest wells in 1989--96 and 2005--09

Only one of the 10 main-forest wells, NW11, was read in 1989--96. With the three others that have a forest link, NW9, WMC3 and NW13, it hindcasts poorly: the fitted-level model puts the water table 0.43 to 0.68 m too high, and both fixed floors come nearer (Figure I2, Table I1). WMC3 is run on its record from before it was felled. The fixed floor's lead here comes from offsetting an error, not from describing the drainage under the trees, since a deeper floor makes the model run lower at every well. The growth of the canopy does not explain the error at NW9, which was open ground in 1989: trees intercept rain and draw on the water, so coefficients fitted under them should put open ground too low, not too high.

Over 2005--09 the seven forest wells read then do not err together. The fitted-level model is about right at NW11 and CEH2, 0.22 and 0.26 m too high at NW10 and CEH13, and 0.29 to 0.48 m too low at the three coastal wells. Trees replanted there in 2002 have since grown and the shore has retreated, and the record cannot separate the two.

## []{#anchor-6}5.4 What is still missed under the main forest

The errors that remain under the main forest have a pattern: for the same weather the wells stood lower before 2018 than after. Run back from the comparison window, the model is 0.07 m too high in 2010 at the median of the nine wells other than NW11, and 0.46 m in 2017, though not every year between was too high (2013 was 0.15 m too low). On the open dune it is 0.05 m too high in 2017. A model with one constant level per well, fitted or fixed, cannot follow that.

The cause is not identified. It is not the December 2017 clearfell, since the offset is about the same beside the felling as at the unfelled forest controls, and it is not regrowth, since young and old crops, and pine and broadleaf, shifted alike. Nor was the drainage of the forest changed, and the dipwells have not moved and are read from the same point as before. The trees replanted in 2002 have grown a good deal since, but a growing canopy would be expected to leave the wells lower in the later years, not higher, and the wells under old trees shifted as much. A model learnt from the weather alone does better here: run back from the later years the regression of Section 4.10 scores a median NSE of 0.79 against the fitted-level model's 0.50, although not when run forward (0.65 against 0.72). Some of what is missed is therefore in the weather of earlier months, which one store does not carry. Two explanations are left: storage that carries over several years, longer than one store can represent, and a canopy that has opened, through thinning, windthrow or disease. Appendix I gives the evidence, and what the 1993 fellings show about how slowly the water table answers the forest.

## []{#anchor-6}5.5 Forecasting and record filling compared

Repairing a gap in a record is easier than forecasting, in the forest as on the open dune (Table 8). A straight line fitted to the nearest well refilled hidden spring levels to a median 0.041 m at 9 of the 10 main-forest wells, against 0.040 m on the open dune. The fitted-level model run on the weather missed by 0.262 m there, more than twice its miss on the open dune. Neighbouring wells rise and fall together, so a line fitted between two of them can carry a change that the weather does not explain. A model run on the weather cannot.

Coefficients can be borrowed in the coastal forest too, but only with the level corrected. Taken over raw, the neighbour's level is 0.59 m out, although the donors stand only 60 to 116 m away; corrected by one shared reading it is 0.04 m out, against 0.01 m on a well's own coefficients, and the correction brings the level closer at all 5 wells. In the main forest the correction brings the miss only from 0.20 to 0.16 m, against 0.13 m on a well's own. It removes the difference between two wells but not an error they share, and here they share one: the corrected level is too low at all 10 wells, because the forest stood higher after 2018 than the earlier years lead the model to expect (Section 5.4).

**Table 8.** What works where: median skill on the open dune and in the forest. Forecast: NSE of the fitted-level model across the January 2018 split (Tables 5 and 7). Borrowed coefficients: the forecast beyond 2018 on a well's own coefficients and on its nearest neighbour's, with the neighbour's fitted level taken over raw and corrected by one shared reading, all scored on the months after the first twelve shared readings. Filling: the miss at the spring level over the late stretch, September 2021 to February 2026, at the wells every method could fill.

  ----------------------------------------------------- -------------------- -------------------- --------------------
  Wells                                                 43                   5                    10
  Forecast NSE, forward / reverse                       0.87 / 0.82          0.85 / 0.82          0.72 / 0.50
  Absolute level error, own / raw / corrected (m)       0.05 / 0.08 / 0.06   0.01 / 0.59 / 0.04   0.13 / 0.20 / 0.16
  r², own / corrected                                   0.89 / 0.89          0.85 / 0.86          0.86 / 0.86
  Wells filled, late stretch                            42                   5                    9
  Filling miss, line fitted to nearest well (m)         0.040                0.030                0.041
  Filling miss, fitted-level model on the weather (m)   0.108                0.087                0.262
  ----------------------------------------------------- -------------------- -------------------- --------------------

# []{#anchor-6}6. Discussion

## []{#anchor-6}6.1 Which model to use, and why

The fitted-level model is the one to use on open dune. It forecast withheld months best in both directions, whether the rain came from the nearer gauge or the more distant station, and its lead was wider where the conditions were poorer: on two years of record, and on rain from the more distant station. With a long record and the nearer gauge a floor fixed just below the deepest reading came close to it, and in the tests of 1989--96 and 2005--09, which score the water level itself, the fitted-level model did not lead. The fitted level's advantage is that nobody has to choose it, and that it loses less when the record is short or the rain comes from farther away. Any single depth is somewhat arbitrary: the readings of the open dune alone would put it at about 2.7 m, the forest's put it at 3.0 m, and a site with deeper water would put it lower.

The fitted level works because a dune well does not simply drain to a base. On a sloping water table it gains groundwater from higher ground as it loses it to lower ground, and the level that governs its drainage is where the two are equal. That level is therefore real in kind, although the record places it only loosely. It stands near the bottom of the range the water table moves through, far above any physical base, and it follows the dome from well to well, so that no single base, the lake, the sea or any other fixed elevation, could be near it everywhere (Section 4.8.2).

Water also seems to return to a well when the water table falls below its fitted level, since a model that stops the drainage there without reversing it does worse in one direction of the split test and no better in the other. Evapotranspiration that weakens with depth could look the same, because the model charges it at the full rate however deep the water lies. When it was allowed to weaken, the fit improved only slightly, and only in the west of the open dune (NSE 0.920 against 0.916), where no well fell below its fitted level. Where wells did fall below it, the best fit had no weakening. Groundwater arriving from higher ground is therefore the likelier source, but a direct test on those months could not tell the two apart.

The models learnt from the data forecast about as well within the recorded climate (Section 4.10). They are no substitute, because what a manager needs is the water table in a climate the record does not hold, and that takes a model whose response to rain, evaporation and level is stated. It can then be carried into another climate, and its assumptions can be seen and argued with.

What harms the fixed-floor model is the depth, not the fixing: a fixed floor set within the range of the readings forecasts about as well as the fitted level (Section 4.3). But that depth comes from the record. It cannot be read from a geological section or a tide table.

Fixing the floor deep changes what the drainage term does (Table 3). Most of the drainage computed is then the constant part, β₃·*d*, and only a small part rises and falls with the level. With the floor at 3.0 m the median β₃ is 0.095 a month, against 0.178 in the fitted-level model, and a departure takes 10.1 months to lose about two-thirds of itself, against 5.1. The model drains more each month (about 237 mm against 156 mm, Figure 7b) but answers the level less, and in that it moves towards the TLM. A projected fall is enlarged for the same reason (Section 4.9). Its response time and its drainage depend on the depth chosen, not on the aquifer alone. The readings themselves side with the shorter time (Section 4.2).

## []{#anchor-6}6.2 Limits of the fitted-level model

The model describes the warren as it is now. The warren has changed since the old readings: the forest has grown, been thinned and been felled, the coast has retreated, slacks have been scraped, and the climate is warmer. Where a hindcast departs from them, part of the departure may be the warren's change rather than the model's error.

The main warning this record gives is the error of 1989--96. It is larger than over any modern span, and it comes from the driest of the periods tested on the level itself (Section 4.8.1), which is what an error that grows in a drier climate would look like. No other explanation checked is shown to account for it. The wells' rainfall response may have changed with the clearfell of December 2017, but the change is not significant and the test has little power. The felling itself cannot explain the error on open ground, which is too far from the forest. Penman--Monteith evaporation would make the error larger, not smaller. And the retreat of the shore would be expected to leave an error that changes towards the coast, which is not seen. The 2005--09 error is ordinary by comparison, but the cause of the high levels of those years is not known.

The models take no account of what the trees do to the water. Under the pine the canopy intercepts about 24 % of the rain (Freeman, 2008). A constant share lost this way would be absorbed into the fitted β₁ and leave the simulated levels unchanged, but a canopy takes more of small rains than of large ones, which could bias the coefficients at the forest wells. Nor do the models represent trees drawing water from the water table. Either could explain why the wells under forest in 1989--96 hindcast too high; neither is tested here. The weather alone can also look like a forest's effect. Run on the recorded weather, with no trees in it, the fitted-level model lowers the open dune by 0.43 m from the wettest five years between the early surveys, 1957--61, to the driest that followed, 1972--76, years over which the plantation was growing up. A fall in those years is therefore not by itself evidence that the forest drew the water down. No readings were taken between 1953 and 1989 against which the modelled fall could be checked.

The model holds the fitted level still, and the record suggests that it moves with the weather, sinking in dry spells and rising in wet ones. With two-year stretches left out of the fit in turn, a level held still puts the water 0.12 m too high in the dry years 2011--12 and 0.04 m too low in the wetter years 2023--24 (the median well's error, with its sign; Section 4.8.4 gives the median size), and one that moves with the dome is nearer in both. The rise is the less certain half. The form that cannot rise above its recent average does about as well in 2023--24, and in the wet years 2015--16 the still level is already too high, so letting it rise makes the error larger. The moving forms are not used here for the main results, because neither passed its test and neither explains the high levels of 2005--09: they remain exploratory. Within the climate of the modern record this matters little, but in a much drier one a level that sinks could roughly double the summer fall. A manager planning for the 2080s should allow for a fall larger than the main figure.

The fitted level is not a measurement of the aquifer's base, and β₃ is not a conductivity. The two trade against each other (Section 4.8.2), and there is one store per well, with no flow between wells. The warren drains to the sea on two sides and to the Afon Braint on a third, so one coefficient cannot be read as a property of the sand beneath a well.

The rain is not measured at the wells, and the forest scores and the size of the 2005--09 miss change with the gauge used (Section 4.7). Before July 1991 it still rests on the distant gauge, as the PET does throughout. Thornthwaite PET is an index of demand rather than a measured flux, so β₂ is an effective coefficient, and β₁ carries any error in the rain's total. The model has no surface runoff, so it overshoots when the slacks flood. The independent tests of a past climate rest on 5 open-ground wells in one period of seven years and 16 in another of five, and the seasons test on three approximately placed sites.

## []{#anchor-6}6.3 Using the chosen model

First, check what the well's record identifies. Where β₃ is identified, and the fitted level lies below the well's mean level and stays near the same depth when a different part of the record is fitted, the fitted-level model can be used for forecasts and for projections. All 43 open-dune wells pass on the first two; the third is a judgement, for which no limit was set here (Section 5.2 gives how far the level moves).

In the main forest β₃ is identified only at NW11. The other nine wells can be forecast within the recorded climate, and there the fixed floor at 3.0 m does as well or a little better, but they should not be projected into a changed climate, because the record does not say what level they would settle at. Gaps in such a well's record can still be filled from a neighbour that follows it closely (Section 5.5). CEH13 and CEH14 show that a few wells will fail any model of this kind, and only a split test finds them.

A well that passes these checks, above all that β₃ is identified, is best forecast with its own coefficients. They give an NSE of 0.87 on the eight years of record before 2018 and 0.86 on 24 months, so two years of readings are enough for forecasting the coming years. A well with less record than that, such as a new dipwell, can borrow the coefficients of its nearest neighbour, if the neighbour passes. Once the level is corrected they do nearly as well (0.81, against 0.86 on the well's own over the same months). Read the new well once in the same month as the neighbour, move the neighbour's fitted level by the difference between the two depths to water, and run the neighbour's coefficients; two or three such readings are safer than one. Change to the well's own coefficients once it has two years of record (Figure 17).

Over a lasting drier shift the model should be used with care. Its largest error over the modern spans that are out of sample is 0.13 m (Section 4.8.1), and over 1989--96 a well's own coefficients exceed it, at 0.18 m. A forecast into a drier climate therefore needs an allowance of about 0.2 m for the model's own error, whatever record it is fitted on. A well whose drainage is not identified should not be projected at all: its record gives no level for the forecast to settle at.

![](Pictures/NRG_179_48r_05_decision_tree.png){width="468.00pt" height="388.32pt"}

Figure 17. What the model lets you predict (Section 6.3). The first question is whether the well's record identifies β₃; at nine of the ten main-forest wells it does not. A new well has no record to ask, and starts with its neighbour's. Below it are the coefficients a manager could use, and how they did on the coming years (the forecast beyond 2018), on another climate's seasons (Ranwell's 1951--53 readings) and over a lasting drier climate (the level of 1989--96, at the open-ground wells). Green: usable. Amber: usable with an allowance of about 0.2 m, because on a well's own coefficients the 1989--96 error is larger than any over the modern spans of the same length that end before the fit window (0.13 m, Section 4.8.1). Red: no projection. The neighbour's level is corrected by one shared reading for the coming years; in 1989--96 it is taken as it stands. Own coefficients over about eight years are fitted on the record before 2018 for the forecast, and on the comparison window, 2018--26, for the other two. In 1989--96 the 24-month median is over only 3 of the 5 open-ground wells (NW4, NW5 and WMC2).

The fitted-level model belongs to a family already in wide use. A transfer-function model describes how the water table responds to a month's rain or evaporation and how that response dies away; the fitted-level model is the simplest of them, written one month at a time, and Pastas fits the same model to the levels instead of the monthly changes (Section 3.3). Run over the same three past periods, Pastas leads to the same conclusions (Appendix B, Table B3). The TLM and the water budget are not of this kind, because in them the effect of a wet month never dies away. What this study adds is therefore not a new model but a harder test. Transfer-function models are usually checked within the climate they were fitted on, where they forecast well here too. Run back into the drier climate of 1989--96, the model put the water table 0.18 m too high. That is its main limitation, and finding it needed records older than the network.

## []{#anchor-6}6.4 Comparison with published work

Section 1 asked what it costs a forecast to treat the level a well returns to as the base it drains to. On the open dune with the level set at 3.0 m, the cost is a median 0.02 of forward NSE from about eight years of record and 0.08 from two, and a larger projected fall.

Few-parameter response-function models forecast heads within the recorded climate as well as more complex methods: in a recent comparison of fifteen teams, lumped models with a handful of parameters did as well as machine-learning models at most of the wells (Collenteur et al., 2024). A good fit does not settle a model's internal quantities, though. Three lumped models fitted heads equally well across Europe yet gave different recharge (Seidenfaden et al., 2023), and the trade-off between the fitted level and β₃ is an instance of what Beven (2006) calls equifinality. Record length has been found to matter more than the number of readings for this class of model (van der Spek and Bakker, 2017); here a short record gives a forecast well before it gives a settled β₃.

The 1989--96 hindcast is a differential split-sample test in the sense of Klemeš (1986): the model is tested on a climate unlike the one it was fitted on. Such tests have long been recommended for any model used to project a changed climate (Refsgaard et al., 2014), and protocols for applying them to hydrological models have been set out (Thirel et al., 2015). Across 216 catchments, models fitted in a wetter climate than the one they were tested in were biased towards too much water (Coron et al., 2012), the direction of the bias found here. Conceptual models whose stores return within a season have been found unable to follow multiyear declines (Fowler et al., 2020; Zhang et al., 2026), and a catchment's response can itself shift after a long dry spell (Peterson et al., 2021), which a model with fixed coefficients cannot follow.

Over Great Britain, Thornthwaite's formula gave among the smallest projected rises of twelve PET formulas, and Penman--Monteith's lay within their range (Prudhomme and Williamson, 2013). Here, at this site and on this ensemble, a manager with only a temperature record can project a Penman--Monteith-like fall by holding the heat index fixed, and would understate it by recomputing the index or by using Oudin's formula. None of the four methods includes the closing of leaf pores as CO₂ rises, and formulas that leave it out overstate drying under warming (Milly and Dunne, 2016), as do those in which the drying of the land itself raises the evaporative demand (Kim and Choi, 2026). For those reasons alone the falls of Section 4.9 may be too large, more so for the 2080s. UKCP18 has been carried to groundwater levels nationally with an ensemble and a lumped model (Hannaford et al., 2023); the seasonal scaling used here is simpler.

The falls can be read against the vegetation. In dune slacks, the mean spring level of the preceding five years was the best predictor of the vegetation's moisture response among the metrics tested (van Willegen et al., 2025), and the wettest and driest slack communities were separated by about 0.4 m of mean annual minimum level, averaged over four years (Curreli et al., 2013).

## []{#anchor-6}6.5 Open questions

Two questions remain. The first is what moves the fitted level, and how far it would sink in a lasting dry climate. Knowing the depth of the aquifer's base would not answer this: at boreholes NH1 and NH2, on the western dune, the sand continues to at least 6.5 m below the ground without reaching a base (Betson et al., 2002; Bristow, 2003), far below any fitted level found here. What would answer it is the slope of the water table around a well through a dry run of years, or the chemistry of the water, which could separate rain that fell on the spot from groundwater that travelled.

The second question is which measure of the water table the forecast should be judged on. The models are scored here on every month alike, but slack vegetation has been related to particular parts of the year: the mean spring level of the preceding five years (van Willegen et al., 2025) and the mean lowest level of the year (Curreli et al., 2013). A model that scores well over all months could still miss either, and the best model for one need not be the best for the other. How long the water stays within reach of the roots may matter too, but monthly readings show that only roughly. Once ecologists have settled which measure a slack community responds to, the tests used here can be repeated with the models scored on that measure alone.

## []{#anchor-6}6.6 Applying the test elsewhere

The tests need only what a monitored aquifer usually has, with one exception. A manager with a monthly head record and public weather records can repeat them in four steps. (1) Split the record: fit each candidate on one side of a date and run it freely across the other, both ways. A model that fits but does not forecast shows here, as the TLM did. (2) Shorten the fit, to find how much record gives a usable forecast and how much a settled drainage coefficient; here they were 24 and 48 months. (3) Run back into another climate, where older readings exist, and set the error beside the model's error over spans of the same length in the modern record. Such records are the exception, and this was the test that found this model's main limitation: in a drier climate it puts the water table too high. (4) Borrow a neighbour's coefficients, with the fitted level corrected by a reading taken at both wells in the same month, to learn whether a new well can be forecast at once. Where a second public gauge lies within reach, repeating the first step on its rain shows whether the result depends on the gauge.

Some findings rest on this site: dune sand, a shallow and unconfined water table, and a short response time (5.3 months at the median open-dune well, on the full record). The record a forecast needs, the distance over which a neighbour's coefficients serve and the size of the drier-period error may all differ elsewhere. Two findings follow from the form of the models and are expected to carry over, though they should still be checked:

-   A model whose drainage is constant, as in the TLM, has no level to return to, so on a free run it accumulates any difference between the climate it was fitted on and the climate it is run over.
-   A level set in advance biases the response time. Taking the drain, the sea or the base of the aquifer as that level sets it too deep wherever groundwater arrives from higher ground. That slows the modelled response, harms a forecast made from a short record and enlarges a projected fall. A shallow level can do nearly as well as a fitted one, but its depth has to come from the record.

The tests do not apply where the models do not: in confined aquifers, at wells dominated by abstraction or by drainage works that change over the record, or on records shorter than about 24 months, the shortest on which a forecast was tested here.

# []{#anchor-6}7. Conclusions

A model of the water table should be chosen by how it forecasts months it has not seen, not by how well it fits. Of four that differ only in how the water table drains, the ones without a level to return to could not forecast the open dune. Letting drainage depend on the level is what makes a forecast possible. It is natural to read that level as the base the aquifer drains to, and to set it deep. Fitted to each well's record, it differs from well to well, from 0.6 to 4.2 m below ground with a median of 1.3 m, and the record places it only loosely at any one of them. At the median well it is close to the lowest water level read. It stands there, far above any base, because it is the level at which the groundwater leaving a well is matched by the groundwater arriving. Below about 2 m, a fixed floor forecast worse the deeper it was set, so these wells do not behave as if they simply drain to a base below them. The model with the fitted level forecast withheld months best, by a little from about eight years of record and by more from two, against a floor fixed just below the deepest reading. Fixed at February 2026, it forecast the dry months that followed with a median root-mean-square error of 0.11 m, against 0.26 m for the usual level of each month. A new open-dune well can start on its neighbour's coefficients, at the cost of a somewhat larger error in level, until it has two years of its own.

The model has two limits. Under the main pine forest the record does not identify the drainage at most wells. They can be forecast within the recorded climate, but not projected into another, and two of the ten defeat every model tried. The second limit is climate. Run back over a drier period the model put the water table 0.18 m too high, further out than over any modern span, and which model does best there depends on the rain gauge. The model also holds the fitted level still, though the record suggests that it sinks in dry years. If it holds still, summer levels on the open dune fall 0.35 m by the 2080s, with Thornthwaite's and with Penman--Monteith's evaporation alike. If it sinks, they could fall by 0.64 to 0.83 m.

For a manager with only a temperature record, Thornthwaite's method with its heat index held as recorded gave, at this site and on this ensemble, the summer fall that Penman--Monteith gave. That is not a general rule.

What carries to another aquifer is a procedure, not a set of coefficients. Test the model on months and climates it was not fitted on, and find the level it drains to from the record rather than assuming it.

# []{#anchor-6}Data availability

The dipwell record, the analysis code and every output from which this paper's numbers, tables and figures are set are archived at Zenodo (doi:10.5281/zenodo.19567643) and maintained at https://github.com/newbroman/Newborough_Hydrology. The record and outputs are released under CC BY 4.0 and the code under the MIT licence. Each number in the text is read from a named output file. A single command, run_analysis.py \--paper M, reruns only the steps this paper uses, and a page in the repository traces each number to its file and the script that writes it; the test of the two estimators on simulated records (Appendix B) is Script 48c. Third-party inputs: RAF Valley monthly rainfall and temperature (Met Office Historic Station Data), daily rainfall at the gauges of Appendix D (Met Office MIDAS Open: UK daily rainfall data, v202607, via CEDA, doi:10.5285/88b5bdf6131e4c1cb7acb8bde984deda) and hourly weather and solar radiation at RAF Valley (Met Office MIDAS Open: UK hourly weather observation data, v202407, doi:10.5285/c50776e4903942cdb329589da70b83fe, and UK hourly solar radiation data, v202407, doi:10.5285/0afba628c2f4462da68b0a81ebf1ff4c, via CEDA), all under the Open Government Licence; the LiDAR terrain model (Natural Resources Wales / Welsh Government, Open Government Licence); the Countryside Council for Wales readings of 1989--96 (Open Government Licence), published in the repository; mean high water at Caernarfon Bar (Admiralty tide tables); the UKCP18 probabilistic projections (Met Office Hadley Centre, Open Government Licence, via CEDA), for which the derived factors and the scripts that make them are in the repository, with the archive addresses and checksums of the source files; and Ranwell's 1951--53 readings, transcribed from Ranwell (1959).

# []{#anchor-6}CRediT authorship contribution statement

M. Hollingham: Conceptualization, Methodology, Software, Formal analysis, Investigation, Data curation, Writing -- original draft, Writing -- review & editing, Visualization.

# []{#anchor-6}Declaration of competing interest

The author declares no known competing financial interests or personal relationships that could have appeared to influence the work reported in this paper.

# []{#anchor-6}Funding

This research did not receive any specific grant from funding agencies in the public, commercial, or not-for-profit sectors.

# []{#anchor-6}Acknowledgements

The author thanks the Centre for Ecology & Hydrology (CEH) for providing the materials for the initial installation of the dipwell network, and the Countryside Council for Wales for the 1989--96 water-level record. Weather data for RAF Valley are from the Met Office (Historic Station Data; the hourly weather, and the daily rainfall at the other gauges, from MIDAS Open, via the Centre for Environmental Data Analysis), and the UKCP18 projections from the Met Office Hadley Centre; all are © Crown copyright. The LiDAR terrain model is from Natural Resources Wales and the Welsh Government. These datasets and the Countryside Council for Wales readings are used under the Open Government Licence v3.0. The study was otherwise conducted as an independent research project.

# []{#anchor-6}Declaration of generative AI and AI-assisted technologies in the manuscript preparation process

During the preparation of this work the author used Claude (Anthropic; Claude Opus 4.8, 5, 5.5 and 5.6, Claude Fable 5.1 and Claude Sonnet 5.5) to draft and edit much of the text from the author's results and decisions, to restructure sections, to check the text against the results, to look for published work and to check the references. Google's Gemini was used to review drafts, and the author decided which of its comments to act on. The use of Claude in writing the analysis code, including the code that draws the figures, is described in Section 3.10. No figure was made by an image generator. The conception of the study, the twenty-one-year manual dipwell record on which it rests, the analytical decisions and the interpretation of the results are the author's own, and a dated log records the decisions made during the work. After using these tools the author reviewed and edited the content as needed and takes full responsibility for the content of the published article.

# []{#anchor-7}References

Allen, R.G., Pereira, L.S., Raes, D. and Smith, M., 1998. Crop evapotranspiration: guidelines for computing crop water requirements. *FAO Irrigation and Drainage Paper* 56. FAO, Rome.

Bakker, M. and Schaars, F., 2019. Solving groundwater flow problems with time series analysis: you may not even need another model. *Groundwater* 57 (6), 826--833. https://doi.org/10.1111/gwat.12927.

Berendrecht, W.L., Heemink, A.W., van Geer, F.C. and Gehrels, J.C., 2004. State-space modeling of water table fluctuations in switching regimes. *Journal of Hydrology* 292 (1--4), 249--261. https://doi.org/10.1016/j.jhydrol.2004.01.001.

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

Kendall, M.G., 1954. Note on bias in the estimation of autocorrelation. *Biometrika* 41 (3--4), 403--404. https://doi.org/10.1093/biomet/41.3-4.403.

Kim, D. and Choi, M., 2026. A structural correction to atmospheric evaporative demand narrows the gap between offline aridity diagnostics and Earth system model projections. *npj Climate and Atmospheric Science* 9, 34. https://doi.org/10.1038/s41612-025-01306-3.

Klemeš, V., 1986. Operational testing of hydrological simulation models. *Hydrological Sciences Journal* 31 (1), 13--24. https://doi.org/10.1080/02626668609491024.

Knotters, M. and Bierkens, M.F.P., 1998. The relationship between time series models for water table depth and physical information. Report 167. DLO Winand Staring Centre, Wageningen. https://edepot.wur.nl/363139.

Knotters, M. and Bierkens, M.F.P., 2000. Physical basis of time series models for water table depths. *Water Resources Research* 36 (1), 181--188. https://doi.org/10.1029/1999WR900288.

Knotters, M. and De Gooijer, J.G., 1999. TARSO modeling of water table depths. *Water Resources Research* 35 (3), 695--705. https://doi.org/10.1029/1998WR900049.

Knotters, M. and van Walsum, P.E.V., 1997. Estimating fluctuation quantities from time series of water-table depths using models with a stochastic component. *Journal of Hydrology* 197 (1--4), 25--46. https://doi.org/10.1016/S0022-1694(96)03278-7.

Lemaitre-Basset, T., Oudin, L., Thirel, G. and Collet, L., 2022. Unraveling the contribution of potential evaporation formulation to uncertainty under climate change. *Hydrology and Earth System Sciences* 26 (8), 2147--2159. https://doi.org/10.5194/hess-26-2147-2022.

Makkink, G.F., 1957. Testing the Penman formula by means of lysimeters. *Journal of the Institution of Water Engineers* 11, 277--288.

Marchant, B.P., Cuba, D., Brauns, B. and Bloomfield, J.P., 2022. Temporal interpolation of groundwater level hydrographs for regional drought analysis using mixed models. *Hydrogeology Journal* 30 (6), 1801--1817. https://doi.org/10.1007/s10040-022-02528-y.

Met Office Hadley Centre, 2018. UKCP18 Probabilistic Projections by UK Countries for 1961--2100. Centre for Environmental Data Analysis, accessed 20 December 2026. https://catalogue.ceda.ac.uk/uuid/3d63c07922fd482b9d43394e02c9d3a8.

Milly, P.C.D. and Dunne, K.A., 2016. Potential evapotranspiration and continental drying. *Nature Climate Change* 6 (10), 946--949. https://doi.org/10.1038/nclimate3046.

Nash, J.E. and Sutcliffe, J.V., 1970. River flow forecasting through conceptual models. Part I --- A discussion of principles. *Journal of Hydrology* 10 (3), 282--290. https://doi.org/10.1016/0022-1694(70)90255-6.

Natural Resources Wales, 2024. Newborough Forest Resource Plan: Map 2, Forest Management and Felling Strategy. https://ymgynghori.cyfoethnaturiol.cymru/forest-planning-cynllunio-coedwig/newborough-forest-resource-plan/ (accessed 30 December 2026).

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

Zhang, Z., Fowler, K. and Peel, M., 2026. Can conceptual rainfall-runoff models capture multi-annual storage dynamics? *Water Resources Research* 62 (3), e2025WR042226. https://doi.org/10.1029/2025WR042226.

# []{#anchor-7}Appendix A. Every well either side of January 2018

Each well's free run under the fitted-level model, forward over the years after January 2018 on coefficients fitted to the years before (left) and back over the years before on coefficients fitted to the years after (right), against its readings (black), with its NSE. The wells are the 43 of the open dune and the 16 of the forest (Section 2.1); lines break where the record has a gap. Levels above zero are standing water over the ground surface.

![](Pictures/NRG_179_50_57b_split_every_well_open_dune_part1.png){width="334.09pt" height="560.00pt"}

Figure A1. Open dune, part 1 of 5.

![](Pictures/NRG_179_50_57b_split_every_well_open_dune_part2.png){width="334.09pt" height="560.00pt"}

Figure A2. Open dune, part 2 of 5.

![](Pictures/NRG_179_50_57b_split_every_well_open_dune_part3.png){width="334.09pt" height="560.00pt"}

Figure A3. Open dune, part 3 of 5.

![](Pictures/NRG_179_50_57b_split_every_well_open_dune_part4.png){width="334.09pt" height="560.00pt"}

Figure A4. Open dune, part 4 of 5.

![](Pictures/NRG_179_50_57b_split_every_well_open_dune_part5.png){width="421.14pt" height="560.00pt"}

Figure A5. Open dune, part 5 of 5.

![](Pictures/NRG_179_50_57b_split_every_well_main_forest_part1.png){width="334.09pt" height="560.00pt"}

Figure A6. Main forest, part 1 of 2.

![](Pictures/NRG_179_50_57b_split_every_well_main_forest_part2.png){width="468.00pt" height="137.59pt"}

Figure A7. Main forest, part 2 of 2.

![](Pictures/NRG_179_50_57b_split_every_well_coastal_forest.png){width="468.00pt" height="460.17pt"}

Figure A8. Coastal forest.

![](Pictures/NRG_179_50_57b_split_every_well_wmc3.png){width="468.00pt" height="137.59pt"}

Figure A9. WMC3, felled in December 2017.

# []{#anchor-8}Appendix B. Pastas and the fitted-level model

Pastas fits the same model as the fitted-level model, written in another form and fitted another way (Section 3.3). This appendix first compares the two: how their numbers correspond (B.1), how far their coefficients agree (B.2), and why Pastas's drainage is slower (B.3). It then repeats the paper's tests with Pastas's own coefficients: the 2018 split and the projections (B.4), and the three past periods (B.5). B.6 sets the results against the paper's orderings. The coefficients differ, but the conclusions do not.

## []{#anchor-9}B.1 The two forms

Pastas combines rain and PET into one input, P + *f*·PET, whose effect builds up towards *A* times that input over a response time *a*. On monthly data this and Equation (3) are one equation: run at every well on the same weather, they give identical levels. Table B1 gives each of Pastas's numbers in the terms of the fitted-level model. Going back, β₃ = 1 − exp(−1/*a*), β₁ = *A*·β₃ and β₂ = −*f*·*A*·β₃.

**Table B1.** Pastas's four numbers and the same quantities in the fitted-level model.

  -------------------- ----------------------------------------------------------------------------------------------- ------------------------
  Gain, *A*            How far steady rain would raise the water table once it had settled, per unit of monthly rain   β₁/β₃
  Response time, *a*   The time a departure from the base level takes to fall to about a third                         *t*~R~ = −1/ln(1 − β₃)
  PET weight, *f*      The weight of PET against rain, negative because PET lowers the water table                     −β₂/β₁
  Base level           The level the water table returns to without rain or PET                                        *d*, the fitted level
  -------------------- ----------------------------------------------------------------------------------------------- ------------------------

## []{#anchor-10}B.2 How far the coefficients agree

Each model was fitted to the same wells on the full record (Figure B1). They put the wells in almost the same order: Spearman ρ is 1.00 for β₁, 0.95 for β₂ and 0.98 for β₃, on the 64 wells whose response time Pastas identifies. Pastas was written and tested independently of this study, so the agreement in order supports the fitting. It checks the fitting, not the model: two correct fits of the same model to the same record agree whether or not the model describes the aquifer.

The values themselves are offset. At the median well, on the full record, Pastas's β₃ is 0.80 times the fitted-level model's and its response time 1.27 times as long. On the comparison window its β₃ is 0.81 times the fitted-level model's, its response time is 1.25 times as long and its gain is 1.25 times as large. Those are medians over the 62 reference wells it identifies there, by the two limits on the response time in Section 3.2. Six of the 62 are forest wells whose β₃ the fitted-level model cannot tell from zero, five in the main forest and CEH16 near the coast.

![](Pictures/NRG_179_48_01_pastas_vs_ssm_open43.png){width="311.11pt" height="560.00pt"}

Figure B1. Each well's coefficients as fitted by Pastas, with its autoregressive noise model, against the fitted-level model's, on the full record, January 2010 to February 2026, coloured by well group. First three panels: β₁, β₂ and β₃, recovered from Pastas's parameters; remaining four: Pastas's own gain, response time, PET weight *f* and base level. Crosses: main-forest wells whose Pastas response time is not identified, being longer than 0.5 times the months fitted or with a standard error more than 0.5 times its value; they are left out of each panel's ρ. Dashed: 1:1.

## []{#anchor-11}B.3 Why Pastas's drainage is slower

The two models give different values of β₃ for the same well, and the readings cannot say which is right. β₃ is a number in the model and cannot be measured at a well, only estimated by fitting. So both methods were tried on invented records, made with a β₃ that was chosen beforehand.

For each record, the fitted-level model was run with the chosen β₃ on the warren's own weather, and errors like those at the real wells were added. Both methods were then fitted to the record, to see whether they gave back the β₃ it was made with. This was done 100 times at each of five values of β₃, spread over the range found at the wells.

Pastas gave back almost the right value, and the fitted-level model one that was 12 to 15 % too high (Table B2).

**Table B2.** The β₃ each method gave back, as a multiple of the β₃ the invented records were made with: 1.00 is exactly right. The median of 100 records at the middle value of β₃, and in brackets the lowest and highest of the medians at the five values. The five run from 0.09 to 0.27 a month, the 10th to the 90th percentile of the 56 reference wells whose β₃ is identified on the comparison window. The errors added have a standard deviation of 0.10 m and a lag-one correlation of −0.19, as at those wells, and readings are rounded to 0.01 m.

  ------------------------------ --------------------- ---------------------
  Comparison window, 98 months   1.15 (1.09 to 1.20)   1.02 (0.99 to 1.03)
  Full record, 193 months        1.12 (1.10 to 1.19)   1.01 (1.00 to 1.05)
  ------------------------------ --------------------- ---------------------

The fitted-level model's drainage is too fast because of how it is fitted. It is fitted to the change from each month's reading to the next. If one reading is too high, the next month's change looks like a quick fall, and the fit takes that for drainage. A short record adds to the error (Kendall, 1954). Pastas is fitted to the whole run of levels at once, so a single wrong reading matters less.

This explains about 62 % of the difference between the two models at the real wells. Where the response time itself is wanted, Pastas is therefore the better estimator. For forecasts it makes little difference, as the next two sections show.

## []{#anchor-12}B.4 The 2018 split and the projections

For these tests Pastas was fitted afresh on each window, with its autoregressive noise model. It was scored on its simulation without the noise model, on the same wells, months and scoring as the fitted-level model.

On the open dune Pastas scores 0.88 forward and 0.83 in reverse, against the fitted-level model's 0.87 and 0.82, and it identifies 43 wells forward and 43 in reverse. At the same 43 wells it projects a summer fall of 0.18 m in the 2050s and 0.37 m in the 2080s, against 0.17 and 0.35 m.

## []{#anchor-13}B.5 The three past periods

Pastas could have been used for the hindcasts from the start, and it leads to the same conclusions (Table B3). It follows Ranwell's seasons of 1951--53 as the fitted-level model does, and stays above both fixed floors. Over 1989--96 it also puts the water table too high. It scores better there than the fitted-level model, but the floor at 3.0 m still scores better than either. Over 2005--09 it is also too low, at 15 of the 16 open-ground wells. The runs for 1951--53 and 2005--09 were added later, on a rule written before the run.

**Table B3.** The three past periods on open ground, run with the fitted-level model, with Pastas and with the floor fixed at 3.0 m, all fitted on the comparison window and run from December 1930: the median NSE and the median bias, model less readings, over the same wells or pairings. Ranwell's levels are scored with each run's mean offset removed, so they have no bias.

  ----------------------------- ------------ ------ ------ ------ ------- ------- -------
  1951--53, Ranwell's seasons   9 pairings   0.74   0.76   0.57   ---     ---     ---
  1951--53, headline pairings   3 pairings   0.82   0.81   0.46   ---     ---     ---
  1989--96                      5 wells      0.30   0.43   0.70   0.18    0.16    −0.05
  2005--09                      16 wells     0.61   0.62   0.62   −0.13   −0.10   −0.12
  ----------------------------- ------------ ------ ------ ------ ------- ------- -------

## []{#anchor-14}B.6 The paper's orderings and signs

Table B4 lists fourteen orderings and signs taken from the 2018 split, the 1989--96 hindcast and the projections, and asks of each whether it still holds with Pastas's coefficients. Eleven hold and two are level. One does not: over 1989--96 Pastas scores below the fixed floor at 3.0 m, as the fitted-level model does too.

**Table B4.** Fourteen orderings and signs, each tested with Pastas's own coefficients in place of the fitted-level model's (Section 4.8.3). Split: median NSE over the 43 open-dune wells; hindcast: 1989--96, the median NSE or level bias (m) over the 5 open-ground wells, or a named well's own (WMC3's here on the comparison window, as Pastas's are); projection: the median summer fall (m) at the 43 open-dune wells, at the 50th percentile of the UKCP18 samples (Figure 14), the measure of Table 5. Compared with, and its value: the model Pastas is set against; for the sign of a bias, the fitted-level model's bias (m). The fixed floor is at 3.0 m, or at mean high water (MHW). Level: the same to two decimals. ---: no value.

  -------------------------------------------------------------------------- ------------------ ------- ------- -------
  Split, forward: Pastas's NSE above the fixed floor's                       Fixed floor        0.85    0.88    yes
  Split, reverse: Pastas's NSE above the fixed floor's                       Fixed floor        0.80    0.83    yes
  Hindcast, open ground: Pastas's bias positive (too high)                   ---                ---     0.16    yes
  Hindcast, open ground: Pastas's NSE positive                               ---                ---     0.43    yes
  Hindcast, open ground: Pastas's NSE above the fixed floor's                Fixed floor        0.70    0.43    no
  Hindcast, NW11: the fixed floor at MHW scores above Pastas                 Fixed floor, MHW   −0.95   −5.44   yes
  Hindcast, NW11: sign of the bias unchanged                                 Fitted level       0.68    0.60    yes
  Hindcast, NW13: sign of the bias unchanged                                 Fitted level       0.57    0.54    yes
  Hindcast, NW9: sign of the bias unchanged                                  Fitted level       0.43    0.34    yes
  Hindcast, WMC3: the fixed floor at MHW scores above Pastas                 Fixed floor, MHW   −4.12   −6.46   yes
  Hindcast, WMC3: sign of the bias unchanged                                 Fitted level       0.57    0.43    yes
  Projection, 2050s: Pastas's summer fall below the fixed floor's            Fixed floor        0.18    0.18    level
  Projection, 2080s: Pastas's summer fall below the fixed floor's            Fixed floor        0.37    0.37    level
  Projection: summer fall positive, and larger in the 2080s than the 2050s   ---                ---     ---     yes
  -------------------------------------------------------------------------- ------------------ ------- ------- -------

# []{#anchor-15}Appendix C. Ranwell's seasons at every pairing

**Table C1.** Ranwell's 1951--53 seasons at every same-basin pairing: the NSE of each model's free run at the modern well, on coefficients fitted to the comparison window, after the hindcast's mean offset is removed (Sections 3.6 and 4.5). Site: Ranwell's site number and slack. Distance: from the site's placed position to the well. Headline: the nearest pairing at each site. The fixed floor is at 3.0 m, or at mean high water (MHW). The medians are 0.82, 0.46, 0.53 at the headline pairings; 0.74, 0.57, 0.58 at the 9 pairings with open-ground wells (all but NW11, under forest); 0.71, 0.57, 0.65 over all 10.

  ---------------------- ------- ----- ----- ------ ------ ------
  1, Penlon slack        CEH25   93    yes   0.84   0.40   0.06
  1, Penlon slack        CEH5    135         0.84   0.50   0.45
  1, Penlon slack        CEH6    146         0.81   0.38   0.18
  1, Penlon slack        L7      293         0.63   0.57   0.58
  4, Clwt Gwlyb          CEH27   133   yes   0.82   0.46   0.53
  4, Clwt Gwlyb          NW13    173         0.68   0.58   0.71
  4, Clwt Gwlyb          NW11    199         0.63   0.62   0.76
  4, Clwt Gwlyb          NW1     228         0.68   0.67   0.75
  4, Clwt Gwlyb          NW2     262         0.64   0.61   0.74
  8, the coastal slack   NW5     118   yes   0.74   0.76   0.76
  ---------------------- ------- ----- ----- ------ ------ ------

The headline pairing was chosen by distance before any run. The pairings are uneven: 4 at Penlon slack, 5 at Clwt Gwlyb and 1 at Site 8. Away from the headline pairing the fitted level's lead holds at Penlon slack's other three wells but not at Clwt Gwlyb, where the fixed floor at mean high water scores higher at every other well; that is why Section 4.5 quotes both medians.

# []{#anchor-16}Appendix D. The rain gauges

## []{#anchor-17}D.1 The gauges compared

The rain record of Section 2.2 rests on a comparison of the public daily gauges around the warren. 79 within 30 km share at least 36 months with RAF Valley, and Figure D1 maps them. Rain rises from the west coast of Anglesey towards the mountains, so the ratio of a gauge's total to RAF Valley's says mostly where it stands.

Newborough Forest is the only long record beside the warren. It is used for 1961--76 alone. From 1977 to its closing in 1983 it reads 3--15 % below what its neighbours imply, which is what a gauge slowly sheltered by growing trees, or moved, would do; which of these happened is not known.

**Table D1.** The gauges used, and those they were checked against. The intervals are from a bootstrap over whole years. Author's roof station: a home weather station, used as a check on the timing only.

  ------------------------------------------- ---------------- ------------ ----- --------------------- ------
  Newborough Forest                           3                1961--1983   254   1.13 (1.09 to 1.17)   0.94
  Newborough Forest, the years used           3                1961--1976   192   1.16 (1.12 to 1.21)   ---
  Llanfaglan                                  6                1991--2025   411   1.27 (1.24 to 1.29)   0.93
  Cefni reservoir                             14               1961--2025   756   1.28 (1.25 to 1.30)   0.94
  Bangor                                      16               1961--1997   441   1.32 (1.29 to 1.35)   0.89
  Author's roof station, Newborough village   in the village   2000--2008   67    1.25 (1.13 to 1.36)   0.91
  ------------------------------------------- ---------------- ------------ ----- --------------------- ------

![](Pictures/NRG_179_48j_06_rain_gauges.png){width="468.00pt" height="523.95pt"}

Figure D1. The public rain gauges around the warren. (a) Every gauge within 30 km that shares enough months with RAF Valley. Colour: its total rain as a multiple of RAF Valley's over the shared months; size: the length of the shared record. Named, with the multiple: the gauges of Table D1. (b) Each year's rain at the four named gauges, less RAF Valley's, after each gauge is scaled to the same total: above zero, the year was wetter there than RAF Valley's record would suggest. 2004 and 2005 stand out at both gauges read then. Coastline: Natural Earth.

## []{#anchor-18}D.2 The tests on other gauges' rain

The total and the timing do different work. The total sets the size of β₁ and every quantity in millimetres, but no forecast: if the rain is a tenth too high at every month, the fitted β₁ comes out a tenth lower and the level it simulates is the same. The timing decides the forecasts, because no coefficient can put back a wet month that the gauge did not see. A home weather station the author ran in Newborough village from 2000 to 2008 gives an independent check of the timing: its months followed Llanfaglan's more closely than RAF Valley's (r = 0.93 against 0.91), and in 2005 it caught 0.97 times Llanfaglan's rain but 1.49 times RAF Valley's. It feeds no model. Table D2 repeats the main tests on RAF Valley's rain alone, and on a third public gauge, at Cefni reservoir, 14 km away, which plays no part in the warren rain record.

**Table D2.** The same tests on three rain records. Each cell gives the fitted-level model, then the fixed floor at 3.0 m. Medians over the wells: 43 on the open dune, 10 in the main forest and 5 in the coastal forest for the split, 5 and 16 open-ground wells for the two past periods. Every row is NSE except the last two, which are the level error in metres, + = too high. RAF Valley: the station's own rain. Warren: Llanfaglan's months, scaled, the record used everywhere else in this paper (Section 2.2). Cefni: Cefni reservoir's months. PET is the same in all three, and every coefficient is fitted afresh on each.

  ------------------------------- --------------- --------------- ---------------
  Open dune, split forward        0.79 / 0.67     0.87 / 0.85     0.88 / 0.82
  Open dune, split reverse        0.81 / 0.75     0.82 / 0.80     0.82 / 0.85
  Main forest, split forward      0.18 / 0.36     0.72 / 0.76     0.45 / 0.76
  Main forest, split reverse      0.24 / 0.26     0.50 / 0.50     0.66 / 0.62
  Coastal forest, split forward   0.78 / 0.78     0.85 / 0.84     0.88 / 0.87
  Coastal forest, split reverse   0.79 / 0.77     0.82 / 0.82     0.73 / 0.78
  1989--96, open ground           0.44 / 0.37     0.30 / 0.70     0.42 / 0.35
  2005--09, open ground           −0.10 / −0.77   0.61 / 0.62     0.50 / 0.45
  1989--96, level error (m)       0.14 / −0.20    0.18 / −0.05    0.15 / −0.19
  2005--09, level error (m)       −0.27 / −0.32   −0.13 / −0.12   −0.14 / −0.14
  ------------------------------- --------------- --------------- ---------------

The comparison on the open dune does not depend on the gauge (Section 4.7), but for the reverse test on Cefni's rain, where the fixed floor scores 0.85 against 0.82. Two other results do. Under the main forest the fitted level scores 0.18 and 0.24 on RAF Valley's rain, against 0.72 and 0.50 on the warren record and 0.45 and 0.66 on Cefni's (Section 5). In 2005--09 the fitted-level model is 0.27 m too low on RAF Valley's rain, 0.13 m on the warren record and 0.14 m on Cefni's. The two nearer gauges, and the author's own station, agree that 2005 was wetter here, compared with other years, than RAF Valley's record shows.

Nor is the 1989--96 ranking settled. The fixed floor at 3.0 m leads there on the warren record (0.70 against 0.30) and the fitted level on the other two (0.42 against 0.35 on Cefni's). The fitted-level model's error is the steadier: 0.14 to 0.18 m too high on all three.

The nearer gauge does not improve everything. On the warren record the open dune's highest winter levels are missed by 0.11 m on average, against 0.09 m on RAF Valley's and 0.08 m on Cefni's. The runs are too high in some winters and too low in others.

## []{#anchor-19}D.3 Ranwell's own rain

Ranwell printed the monthly rain of a gauge at the Parc Mawr forestry nursery, on fixed dune, for 1950 to 1953. It is not used to drive the test of 1951--53, for two reasons. It holds only 48 months, and those had to be read off a printed bar chart. And it drifts against RAF Valley: it caught 1.22 times that station's rain in 1950 and 0.91 times in 1953. Whether the drift is local weather, the gauge or the chart is not known; for 1950 the bars add up to 7 % more than the total printed beside them.

Table D3 gives the scores on his rain all the same. Every model does worse on it, and the fitted level leads by more: it scores above both fixed floors at 8 of the 9 open-ground pairings. Scaling his rain to the total of the record used helps neither the fitted level nor the 3.0 m floor, so it is the pattern of the months that differs, not the amount. Correcting RAF Valley month by month, with a separate ratio to Llanfaglan for each calendar month, changes little. This check was added after its result was known. The corrected RAF Valley record was kept because it was chosen before, not because it scores better.

**Table D3.** The hindcast of 1951--53 on four rain records. Each cell gives the median NSE, with each run's mean offset removed, at the three headline pairings, then over the 9 same-basin pairings with open-ground wells. The coefficients are the same on every rain. Month by month: every month before July 1991 is corrected by its own calendar month's ratio.

  --------------------------------------------------------- ------------- --------------- ---------------
  RAF Valley, corrected (the record used)                   0.82 / 0.74   0.46 / 0.57     0.53 / 0.58
  RAF Valley, corrected month by month                      0.83 / 0.70   0.47 / 0.51     0.55 / 0.55
  Ranwell's gauge, as read                                  0.75 / 0.36   −0.10 / −0.01   −1.45 / −1.26
  Ranwell's gauge, scaled to the total of the record used   0.74 / 0.28   −0.22 / −0.13   −1.03 / −0.58
  --------------------------------------------------------- ------------- --------------- ---------------

# []{#anchor-20}Appendix E. A fitted level that moves

## []{#anchor-21}E.1 Two ways the level could move

The fitted level depends on groundwater arriving from higher ground, so it should stand lower when the dome of groundwater under the warren is low. The dome was modelled along a line from the lake to the shore, with the lake and the sea held at their present levels and rainfall less evapotranspiration as its only supply. Each well's fitted level was then allowed to carry a share of the movement this gives at its place, one share serving every well. The share that fits best on 2010--26 is 0.35. In a second form the level sinks with the dome but does not rise above a ceiling, on the idea that water spills once the slacks flood. Its share and ceiling, again the same at every well, are chosen together: 0.70, and the level's recent average.

Table E1 sets both beside the level held still. The rule written beforehand asked a moving level to do better in six of the seven two-year stretches left out in turn. The first did better in three, and the second in four. That rule took no account of the size of an error. A second rule that did, applied to the 2018 split and Ranwell's seasons with the second form, was met, but it was written after the first had failed, and the ceiling had been suggested by the wet years 2015--16, inside the split. On Ranwell's seasons, the one test the idea had not seen, the first form does as well.

**Table E1.** The fitted-level model with its level held still, moving with the dome, and sinking with the dome without rising above its recent average. Typical error: the median over the wells of the size of the mean error. All are plain least-squares fits, so the falls differ slightly from those of Section 4.9: 0.34 m in place of 0.35 m held still, and 0.66 m in place of 0.64 m moving with the dome.

  ------------------------------------------------------------------ ------------- ------------- -------------
  2018 split, forward / reverse, NSE                                 0.87 / 0.82   0.88 / 0.84   0.89 / 0.86
  Ranwell's seasons, 1951--53, NSE (3 headline pairings)             0.82          0.84          0.84
  1989--96, typical error, m (5 wells)                               0.18          0.08          0.03
  2005--09, typical error, m (16 wells)                              0.12          0.12          0.11
  2011--12 left out, typical error, m                                0.12          0.06          0.03
  2015--16 left out, typical error, m                                0.06          0.11          0.09
  Seven two-year stretches left out, mean of the typical errors, m   0.050         0.049         0.037
  Summer fall by the 2050s / 2080s, m                                0.17 / 0.34   0.32 / 0.66   0.37 / 0.83
  ------------------------------------------------------------------ ------------- ------------- -------------

![](Pictures/NRG_179_48m_07_errors_and_projection.png){width="468.00pt" height="176.69pt"}

Figure E1. A fitted level that moves with the dome. (a) Mean error of the model, run from 1930, in three past periods, with the level held still (grey squares), carrying its share of the dome's movement (green circles) and carrying the same movement at every well (blue diamonds). Small symbols: wells; large: their median. The share was set on 2010--26, which includes 2011--12. (b) The projected summer fall in the 2080s (Section 4.9) at each of the 43 open-dune wells, by its place between the lake and the shore.

![](Pictures/NRG_179_48m_08_dome_2080s.png){width="468.00pt" height="394.73pt"}

Figure E2. The fitted level today and in the 2080s, if it moves with the dome (the first moving form, the middle column of Table E1). (a) Along the section of Figure 13, from the lake to the shore: the yearly mean water table (blue) and the fitted level (green today, red in the 2080s). Wells more than 150 m to one side of the line are drawn but not joined. (b) At each of the 43 open-dune wells, from the lake to the shore, in metres above the ground; open diamonds are the fitted level today from the model that holds it still.

## []{#anchor-22}E.2 What the movement does and does not show

The movement is not made by the method. Of 200 artificial records made with the level held still, with the model's own errors added in runs of one year or of three, none gave a share as large as the real one. But it need not be the dome's. A single slow store shared by every well, which empties by half in 6 to 12 months, does as well (error over the split 0.140 m for both). What the readings show is that the aquifer remembers past rain and evaporation for longer than each well's own store does, and that this longer memory is shared across the warren.

Nor is flooding shown to set the ceiling. In 2015--16 the first form was as far out at the 10 wells that did not flood (0.13 m) as at the 32 that did (0.11 m). Letting each well drain faster near the ground did not mend those years, and a ceiling set at a winter high water lost most of the gain. Models whose regime changes at a drainage level exist (Knotters and De Gooijer, 1999; Berendrecht et al., 2004), but there the level is a drain's. Here the ceiling is the average of the fitted level since 2018, and it may have stood higher in wetter times, such as 2000--01, when no well was read. That matters little to the projections: in the climate of the 2080s the level would seldom rise to it.

How deep the fitted level lies is not settled either. With a level that moves, the median is 0.73 m below the ground instead of 1.30 m, and drainage is faster. The artificial records show that each model is right when its own assumption holds and wrong by about half a metre when the other does. The forecasts are little affected within the climate of the record.

## []{#anchor-23}E.3 The level in 1989--96 and 2005--09

The readings themselves show how far the level may have moved. With each well's coefficients fitted on 2010--26 and held, the monthly change that weather and drainage leave unexplained, averaged over a period and divided by β₃, is the shift in the fitted level that would explain it. In 1989--96, when rainfall less evapotranspiration averaged 276 mm a year against 362 mm in 2010--26, the level stood 0.17 m lower at the median of the five wells read. In 95 of 100 artificial records made with a still level, and with errors shared by all the wells, the median shift lay between −0.11 and +0.09 m. The wells do not agree, however: NW3, NW4 and NW6 stood 0.17 to 0.44 m lower, and NW5 and WMC2 did not move. In the wetter years 2005--09 (407 mm a year) the level stood 0.11 m higher at the median of 16 wells, which errors alone could give.

If the level kept falling in proportion, the 134 mm a year projected for the 2080s would lower it by 0.44 m. Added to the fall of 0.34 m with the level held still, that makes a summer fall of 0.78 m, between those of the two moving forms. It is not independent support for them, because the 1989--96 row of Table E1 uses the same five wells. It also rests on rain estimated from RAF Valley before July 1991, and on a straight line drawn far beyond the driest period measured.

# []{#anchor-24}Appendix F. Fitting rules and starting levels

## []{#anchor-25}F.1 Rules for both drainage models

Both drainage models, the fixed-floor and the fitted-level models, are fitted by the same rules. A fit here is one estimate of a model's coefficients from one well's record over one stretch of months. It is a least-squares fit to the monthly changes, except where the well was found dry for longer than a month in that stretch: there the model is fitted by maximum likelihood, with independent, normally distributed monthly errors, each such dry month entering only as the probability that the level lay below the bottom of the dipwell, and the reading after a dry spell predicted from the last reading before it rather than from the month before. The split-sample tests fit the months read and the one-month gaps filled by a straight line, by least squares, and score only the months read. In the fitted-level model, 15 of the 66 reference wells are fitted by maximum likelihood on the comparison window, and 16 on the full record; 8 of the 43 open-dune wells are among them on both (CEH10, CEH18, CEH28, D7, NW3, NW5, NW6 and NW7). Fitting the split tests the same way, with dry months entered below the pipe, leaves the fitted-level model's median NSE on the open dune at 0.87 forward and 0.82 in reverse, and reverses no ordering.

## []{#anchor-26}F.2 Rules for the fitted-level model alone

Two rules apply to the fitted-level model alone. Its *d* enters the least-squares fit through an intercept, α~B~ = β₃·*d*, and is recovered from it. Its β₃ is held to at least 0.0001 a month; where the least-squares estimate falls below that, the well is refitted with β₃ at the bound, and β₃ is given no standard error. A fit held at the bound means the record does not identify the drainage there; the value is a limit, not a measurement. The fixed floor's β₃ is left free, and can come out negative (Section 5.2). No well reaches the bound on the comparison window or the full record. In Section 4.4 every well is refitted on shorter records, from 24 months to the full record, both to score a forecast from each length and to test whether β₃ is stable: 375 forecasts across the split, 379 within-record hindcasts (each a fit on the months after the split, run back over the months before it) and 1,526 fits for the stability test. Of those 2,280 fits, 83 reach the bound, none on a record longer than 144 months, and 70 of them at 9 of the main-forest wells. Of those that are run, 4 score an NSE above 0.5.

## []{#anchor-27}F.3 Dry spells

A one-month gap in the readings, whether a missed visit or a one-month dry spell, is filled by a straight line between the neighbouring readings, which can put a dry month slightly too high. A longer dry spell enters the floor models only as a level below the pipe bottom. It is left out of the fits of the TLM and the water budget, and out of both the fitting and the scoring of the split-sample tests.

## []{#anchor-28}F.4 Starting levels

The steady level of Equation (4) is worked out from the means of December 1930 to February 2026, 82.9 mm of rain and 53.0 mm of PET a month. Starting each split-sample run there in 1930 moves the fitted-level model's medians by no more than 0.01, and those of the floor at 3.0 m by no more than 0.03. Started from each well's first reading in 2005--09, the fitted-level model is still 0.11 m too low, with NSE 0.71, and the fixed floor at 3.0 m is 0.07 m too low, with NSE 0.74. Started from the first reading, the floor at 3.0 m scores 0.79 in 1989--96. The TLM run from 1930 is 4.50 m too low there: its constant, fitted to 2018--2026, removes more each year than the weather of the decades before supplied, and the difference accumulates.

# []{#anchor-29}Appendix G. Neighbouring wells: filling gaps and borrowing coefficients

A neighbouring well can serve in two ways. Its readings can fill a gap in another well's record (G.1), and its coefficients can forecast a well that has too short a record of its own (G.2 and G.3).

## []{#anchor-30}G.1 Filling gaps

A gap in a well's record can be filled from its neighbours. Where two wells were both read, a straight line relating one to the other is fitted, and the line turns the donor's reading in a missing month into an estimate for the target. To test this, months that had been read were hidden and put back, twice, for two stretches of 54 months: one starting in March 2006, near the start of the record, and one ending in February 2026, the last month of the record. Every well of the 88 read in at least 80 % of a stretch was a target. Its hidden months were filled three ways: from the nearest well that correlates with it at r ≥ 0.95; from the best-correlated well; and from the fitted-level model run on the weather, with the fixed-floor model run beside it. Each line was fitted only on months outside the hidden stretch (at least 48), and donors within 50 m of their target were left out as near-twins. Each method was scored by how far it missed the mean spring (March--May) level of each hidden year. The method was chosen by a rule set before the test: the smallest median miss over both stretches.

The straight line fitted to the nearest well did best, and was adopted (Figure G1a; Figure G2 shows one well from each stretch, hidden and refilled). Over both stretches it missed the hidden spring levels by a median 0.041 m, against 0.122 m for the fitted-level model run on the weather and 0.126 m for the fixed-floor model at 3.0 m; the best-correlated well did almost as well (0.043 m). These medians are each over the wells a method could fill. Over the wells all four methods could fill, the early stretch, which holds the high water levels of 2006--08, was the harder: at its 10 wells the nearest well missed by 0.084 m and the fitted-level model by 0.152 m, against 0.037 and 0.116 m at the late stretch's 69. The further the donor, the larger the miss (Figure G1b; Spearman ρ = +0.61 over the 182 misses of both neighbour methods in both stretches). With the adopted method, 72 of the 88 wells gain 4,721 filled months, and 28 gaps have no suitable donor and stay empty. No fit in this paper uses them: this tests the repair of a record, not prediction.

![](Pictures/NRG_179_51_10_gap_fill_nearest_open43.png){width="468.00pt" height="224.64pt"}

Figure G1. Filling gaps from neighbouring wells (Section 4.6). (a) How far each method missed the hidden spring level, in a stretch before 2018 (red: March 2006 to August 2010) and one after it (blue: September 2021 to February 2026), with donors within 50 m of their target left out; bars are medians, on a log scale, with the number of wells under each. The bars are taken over different wells; over the 19 wells both neighbour methods could fill in the early stretch, each missed by a median 0.075 m, and over the 10 wells all four methods could fill, by 0.084 m (nearest well), 0.078 m (best-correlated), 0.152 m (fitted-level model) and 0.141 m (fixed-floor model at 3.0 m). The model bars are the fitted-level model and the fixed-floor model at 3.0 m, run on the weather. (b) The same misses against the distance from donor to target, for the nearest-well and best-correlated methods; the dashed line is the 50 m cut-off. Neighbours under 50 m (shaded) are shown for context and are left out of (a). The donors more than 1 km away are all in the early stretch, when fewer wells were read.

![](Pictures/NRG_179_51_11_gap_fill_example_open43.png){width="468.00pt" height="355.68pt"}

Figure G2. What a filled record looks like: one well from each test stretch of Figure G1, its readings hidden and refilled as the test does. Each panel shows the well whose miss with the adopted method, the line fitted to the nearest well, is closest to its stretch's median miss, among the wells all four methods could fill. (a) NW7, readings hidden from March 2006 to August 2010 (shaded), filled from its nearest well, CEH9, 314 m away (blue), and from its best-correlated well, CEH1, 402 m away (orange, dashed). (b) CEH16, hidden from September 2021 to February 2026, filled from NW9, 70 m away, which is both its nearest and its best-correlated well, so the two fills are one line. Green: the fitted-level model run on the weather. Black: the readings, shown through the hidden stretch for comparison. Circles are the observed spring means, diamonds the nearest-well fill's. Averaged over the hidden springs, the nearest well missed by 0.083 m at NW7 and 0.037 m at CEH16. At NW7 the best-correlated well missed by 0.116 m, although its line follows the 2007--08 peaks more closely, and the fitted-level model by 0.166 m. At CEH16 the fitted-level model missed by 0.118 m. The stretch medians in the panel headings are 0.075 m, over 19 wells, and 0.037 m (Figure G1a); over the 10 wells all four methods could fill in the early stretch the median is 0.084 m.

Published gap-filling methods are mostly model-based, from transfer-function models with kriged residuals (Peterson and Western, 2018) to mixed models on weather and trend terms (Marchant et al., 2022). Simulated fills can bias local extremes (Brakkee et al., 2022), which is consistent with the nearest well's copy beating the model fill here.

## []{#anchor-31}G.2 Borrowed coefficients

A well without two years of readings can be forecast on a neighbour's coefficients. Three of the four say how the water level responds to rain, to evapotranspiration and to its own height, and they carry over well. The fourth, the fitted level, is a depth below the ground at the neighbour, and it does not. NW1 and NW2 show why. They stand 35 m apart, but the water lies about 0.8 m deeper below the ground at NW1. Run on each other's level, they are 0.73 and 0.86 m out. Moved by the difference between the two wells in a single month, the same coefficients are 0.05 and 0.08 m out.

One shared reading places the level. Each of the 43 open-dune wells was run on its nearest neighbour's coefficients. Reading both wells once, in the same month, and moving the level by the difference cuts the median miss from 0.08 to 0.06 m. The gain is mostly at the few wells that were far out; the level is better placed at 26 of the 43. The month matters somewhat: in the worst of the first twelve the median miss is 0.15 m. Averaging more months does not lower the median. The difference in ground height cannot stand in for the reading, because the water table does not follow the ground.

The test set beforehand used the neighbour's level uncorrected and scored every month after 2018. It allowed a loss of 0.05 in r² and of 0.05 m in the level. The r² passed, at 0.87 against 0.89. The level just failed, at 0.10 m out against 0.04 m. The correction, and the distances of G.3, were added after first looks had shown their results, and no pass mark was set for them.

## []{#anchor-32}G.3 How far away the neighbour can be

Each well was then run on every other well's coefficients (Figure G3). With the level corrected, the median miss is 0.07 to 0.09 m at any distance up to 1 km, and 0.15 m beyond. Uncorrected, it is 0.08 to 0.18 m up to 1 km and 0.24 m beyond, and five wells (NW1, L7, NW7, CEH10 and CEH21) are more than 0.5 m out on a typical neighbour. The rise and fall of the water is followed almost as well at any distance: the median r² is 0.88 to 0.89 within 300 m and 0.85 beyond 1 km, against 0.89 on a well's own coefficients.

![](Pictures/NRG_179_48r_03_transfer_distance.png){width="468.00pt" height="256.44pt"}

Figure G3. How far out a borrowed level is, by the distance to the neighbour it comes from, at the 43 open-dune wells. Sand: the neighbour's fitted level as it stands. Blue: the same level corrected by one reading taken at both wells in the same month. Each circle is the median over the wells that have a neighbour at that distance (number in brackets), and the bar behind it spans the middle half of them. Dashed: the median on a well's own coefficients. Coefficients were fitted before 2018 and run after it.

# []{#anchor-33}Appendix H. Checks on the errors in past climates

## []{#anchor-34}H.1 The errors of 1989--96 and 2005--09

The green band in Figure 10 reruns the fitted-level model with β₁ raised by up to 10 %, a range set before the run because the rainfall response fell beside the felling and at the coastal controls (below), so β₁ was plausibly larger in 1989--96 than now. Raising β₁ by 10 % puts the 2005--09 median 0.08 m too high instead of too low, and takes the open-ground wells in 1989--96 from 0.16 to 0.35 m too high (here the mean over the wells, not the median).

The 2005--09 error is ordinary by comparison: 0.13 m too low, at the edge of the modern range. The wells did stand high in those years. In each year from 2005 to 2008 the median open-ground well stood between a quarter and a third of a metre above its own mean for the same calendar months since 2010. Part of the reason is the weather: rainfall less PET was 407 mm a year, against 373 mm over the record since April 2005. On RAF Valley's rain the same years look no wetter than the rest, which is why the model had seemed to fail there. What is left, about a tenth of a metre, is not explained. A slower second store, recharged by the wet years 1998--2000, narrows it, but it makes the 1989--96 levels worse, so it is not supported. No well was read between 1997 and 2004, so the record cannot show when the levels rose.

## []{#anchor-35}H.2 The model's error from year to year

The model's own error also shows from year to year within the modern record, where the warren changed little. To follow it, one fitted-level model, the open-dune rule, was fitted to the median level of the 37 open-dune wells that a hierarchical clustering of the network's hydrographs (Ward's method) places clearly with the open dune. Run freely from 1930, the open-dune rule matches the median level of the 37 open-dune wells it is fitted on to within 0.01 m over 2010--26, but sits 0.14 m above it over 2012 and 0.14 m below it over 2025 (Figure H1; its coefficients are fitted to those wells, so the agreement shows the fit, not the model's skill). The departure does not follow the weather of the year before (Spearman ρ = −0.07 against the preceding twelve months' rainfall less PET).

![](Pictures/NRG_179_47_06b_free_run_vs_wells_paper_balance.png){width="468.00pt" height="209.37pt"}

Figure H1. The open-dune rule run freely from 1930 (green), against the median of the 37 open-dune wells the rule is fitted on, in months with at least 20 of them read (black), over the years the wells were read. The rule's coefficients are fitted to these wells, so the figure shows the fit, not out-of-sample skill. The rule is not capped at the ground surface, so it rises above it in the wettest winters, most of all in 2016. Water table relative to the ground surface.

## []{#anchor-36}H.3 Other explanations checked

Three other explanations were checked. The hindcast assumes the coefficients were the same then as now. To test that, 17 wells were fitted separately before and after the December 2017 clearfell: the felled well (WMC3); 4 beside the felling (CEH16, CEH20, CEH30 and CEH31); and three sets of controls, 5 wells in the unfelled forest (CEH2, CEH32, CEH33, CEH34 and NW10), 5 on open dune, which follow the climate alone (CEH9, NW5, NW6, NW7 and WMC2), and 2 near the coast (CEH17 and CEH19). Across all of them the rainfall response fell by 4.4 %. At WMC3, the felled well, the change (−5 %) is well within its standard error, so none is shown there. It fell by 11 % at the wells beside the felling (p = 0.058) and by 9 % at the coastal controls, and changed little at the forest and climate controls (+1 % and −3 %). None of these is significant at the 5 % level (two-sided z-test of each group's mean change, on the wells' own standard errors: p = 0.12 over all of them, 0.68 at WMC3, 0.22 at the coastal, 0.76 at the forest and 0.44 at the climate controls). With only 4 wells beside the felling and 2 near the coast, these tests have little power: a real change could pass unseen. Away from the felling, then, the coefficients are not shown to hold everywhere. Felling also raises the water table, so where it reached a well, a fit made after the felling would set the hindcast too high, the direction of the bias. It cannot explain the bias on open ground, where every well is at least 275 m from the forest; NW13, the one nearer it, is reported separately (Section 5.3). The evaporation formula is not the cause either: Penman--Monteith, computed from the station's full weather record, puts demand in 1989--96 lower relative to the fitting window than Thornthwaite does, by 18 mm a year, which would raise the modelled level further, not lower it. Nor is it the retreat of the coast since 1989--96: had that lowered the water table near the shore, the model would be too low at the wells nearest the sea, but across the 9 wells, 0.4 to 1.5 km from the coast, its error shows no trend with distance (Spearman ρ = 0.20, p = 0.61).

Sampled at the surveyed wells, the LiDAR terrain model from Natural Resources Wales and the Welsh Government reads a mean 0.37 m high on open dune. The scores of the floors at 3.0 m and at mean high water, several metres apart at most wells, differ by no more than 0.12 in the split tests, so an error of that size in the ground levels does not matter here.

## []{#anchor-37}H.4 Scores against other yardsticks

The NSE compares a model's errors with the spread of the readings it is tested on, so the same error scores lower at a well whose level moves little. Table H1 uses the same formula with two other yardsticks in place of the mean of those readings. The first is the TLM with its constant set so that the run ends where it begins over the whole climate record, December 1930 to February 2026, and placed at the height of the well's readings in the comparison window. The second is the well's mean level for each calendar month over that window. A score of 1 is perfect, 0 is no better than the yardstick, and below 0 is worse. Both drainage models beat the levelled TLM at every well in every period. That is weak evidence, because the levelled TLM still adds up every wet and dry spell and wanders. The usual level is the harder test. The fitted level beats it at every well in all three periods, and the floor at 3.0 m at every well in the first two and at 40 of the 43 in the third. The order of the two models is the same as on the NSE in 1989--96 and 2010--17; in 2005--09, where the NSE cannot separate them, the fitted level is a little ahead of the floor against the usual level.

**Table H1.** The two drainage models scored against three yardsticks: the NSE, whose yardstick is the mean of the readings tested; the TLM held level over the climate record; and the well's usual level for the month. Medians over the open-dune wells. Both models are fitted on the comparison window and run from 1930, so the scores for 2010--17 differ a little from the reverse split of Section 4.3, whose runs start from a reading. The typical error is the root-mean-square error.

  --------------- -------------------- ------ ------ ------ ------
  1989--96 (5)    Fitted level         0.25   0.30   0.39   0.58
                  Fixed floor, 3.0 m   0.16   0.70   0.74   0.80
                  Levelled TLM         0.36   ---    ---    ---
                  Usual level          0.36   ---    ---    ---
  2005--09 (16)   Fitted level         0.18   0.61   0.95   0.58
                  Fixed floor, 3.0 m   0.19   0.62   0.95   0.50
                  Levelled TLM         0.91   ---    ---    ---
                  Usual level          0.32   ---    ---    ---
  2010--17 (43)   Fitted level         0.15   0.82   0.94   0.70
                  Fixed floor, 3.0 m   0.17   0.78   0.92   0.68
                  Levelled TLM         0.58   ---    ---    ---
                  Usual level          0.27   ---    ---    ---
  --------------- -------------------- ------ ------ ------ ------

# []{#anchor-38}Appendix I. The forest wells in detail

## []{#anchor-39}I.1 Forecasts and the fixed floor

![](Pictures/NRG_179_08_lcsc_07_wellset_mean_free_run_forest.png){width="468.00pt" height="346.07pt"}

Figure I1. As Figure 6, for the main forest (10 wells, at least 7 read each month) and the coastal forest (5 wells, at least 4).

A longer record helps a little. On the full record the fixed floor at 3.0 m identifies β₃ at 8 of the 10 wells and the fitted level at 2 (NW10 and NW11). Fitted on 60, 80 and all the months before 2018, the fitted level's median forward score is 0.53, 0.75 and 0.72.

The depth of the fixed floor matters less here than on the open dune, provided it is not shallow. At 2.6 m the medians are 0.76 forward and 0.48 in reverse; at 1.7 m, within the range the water moves through at some of these wells, they are 0.75 and 0.30.

At CEH14 a fixed floor fails altogether. Over the comparison window the fit needs about 0.09 m of rise a month beyond what its rain and evaporation terms supply. The fitted level provides it only by standing 14 m above the ground, which is no level the water could reach; with the floor at 3.0 m, β₃ turns negative and the run drifts away from the readings (NSE −2.99 over the comparison window). CEH14 stands on the southern flank of the bedrock ridge, where the ground rises from 15 m above Ordnance Datum at the well to about 25 m within 300 m to the north, so it could be receiving water from above. The one dipwell on top of the ridge, CEH12, read in 34 months between 2006 and 2010, always had its water table about 20 m higher above Ordnance Datum than CEH14's, so the slope for such a flow is there, though the record does not show that the ridge and the sand are connected. Evaporation misjudged under pine would look the same in CEH14's record.

## []{#anchor-40}I.2 The hindcasts at wells with a forest link

![](Pictures/NRG_179_39_04_hindcast_forest_link.png){width="468.00pt" height="260.19pt"}

Figure I2. The hindcast of 1989--96 at the 4 wells with a forest link, drawn as Figure 10 is: NW13, open ground 57 m from the forest edge; NW11, forest then and now; WMC3, forest then and clear-felled in December 2017, run on coefficients fitted to January 2010 to December 2017; and NW9, open then and under canopy now. Flat stretches at the dotted line are readings at the bottom of the dipwell: the water was lower still. NW11 also levels off at about 1.87 m, just above the bottom.

**Table I1.** NSE of each model's run at the wells with a forest link read in 1989--96 (4 wells) and in 2005--09 (7 wells), on coefficients fitted to 2018--26 (WMC3: 2010--17, before it was felled), and the fitted-level model's mean error, + = too high. At CEH13 mean high water is 9.4 m below ground and the β₃ of the model with its floor there is only 0.002 a month, so its run started from 1930 is carried 1.8 m above the readings; that is what the −48.61 records. NW13 is not one of the 43 open-dune wells, as its present record starts in 2012.

  ------- ---------- --------------------------------- ---------------------- ------- ------- -------- -------
  NW9     1989--96   open ground                       coastal forest         −4.21   −3.35   −2.99    +0.43
  NW11    1989--96   main forest                       main forest            −6.90   −6.54   −0.95    +0.68
  WMC3    1989--96   forest                            felled December 2017   −6.91   −6.23   −1.13    +0.45
  NW13    1989--96   open, 57 m from the forest edge   the same               −2.85   −2.18   0.30     +0.57
  NW10    2005--09   main forest                       main forest            0.25    0.83    0.13     +0.22
  NW11    2005--09   main forest                       main forest            0.89    0.89    0.58     −0.04
  CEH2    2005--09   main forest                       main forest            0.68    0.69    0.37     −0.03
  CEH13   2005--09   main forest                       main forest            −0.69   −0.65   −48.61   +0.26
  NW9     2005--09   coastal forest                    coastal forest         −2.30   −2.11   −2.04    −0.48
  CEH16   2005--09   coastal forest                    coastal forest         −0.88   −0.86   −0.43    −0.29
  CEH17   2005--09   coastal forest                    coastal forest         −3.05   −3.07   −2.28    −0.45
  ------- ---------- --------------------------------- ---------------------- ------- ------- -------- -------

NW9 was open ground in 1989 and stands under poplar and birch today, so its coefficients come from a record under trees run back over an open one. Canopy now over ground open then would be expected to put the hindcast too low, not too high, so the growth of the canopy does not explain its error, and the cause is not known. Three of the four, NW9 not among them, were read at or close to the bottom of the dipwell at times: WMC3 for most of the period, NW11 for long spells, when its readings level off at about 1.87 m in a 2 m dipwell, and NW13 in a few months. At those times the water may have stood lower than the reading shows, so the model's errors at those three, all too high, are lower limits.

Fitting WMC3 on its years under trees brings the run nearer, but not near. On 2018--26, after the felling, the fitted level scores −11.07 and stands 0.57 m too high; on 2010--17 it scores −6.91 and stands 0.45 m too high. Not all of the difference need come from the felling: NW11, outside the block felled in 2017, also comes nearer on the same change of years, from 0.68 to 0.60 m too high.

## []{#anchor-41}I.3 The errors either side of 2018

On the warren rain record most main-forest wells can be forecast, but the errors that remain have a pattern. For the same weather the wells stood lower before 2018 than after. Run back from the comparison window, the model is 0.07 m too high in 2010 at the median of the nine wells other than NW11, 0.34 m in 2012, 0.15 m too low in 2013, 0.31 m too high in 2015 and 0.46 m in 2017. At NW11 it is 0.04 m too high in 2017, and on the open dune 0.05 m. A model with one constant level per well, fitted or fixed, cannot follow that. The shift is not the December 2017 clearfell: the offset going back is about the same beside the felling (0.21 m, CEH20 and CEH30) as at the unfelled forest controls (0.17 m, 5 wells). Its cause is not identified here. No drainage was changed within the forest in these years, and the dipwells have not moved and are read from the same point as before. The record cannot separate the two explanations left: storage that carries over several years, longer than one store can represent, and a canopy that intercepts or transpires less than it did, through thinning, windthrow or disease, where the model holds a fixed share. Growth of the trees would work the other way.

Pastas's own coefficients do somewhat better at those nine wells, 0.74 forward and 0.62 in reverse against the fitted-level model's 0.70 and 0.50, but Pastas does not resolve their drainage either. It identifies the response time at 2 of the nine forward (24 and 33 months) and 5 in reverse (33 to 45 months). At the others the estimate is too uncertain, or too long for the record; going forward, at CEH13 and CEH14, it runs to the longest value Pastas allows, 329 months.

The canopy above a well does not show how far the forest has changed the water table beneath it, and the forest's effect may take years to change. Four compartments were felled in 1993. The one around NW10, whose boundary comes within 14 m of NW11, was restocked with broadleaf in the mid-1990s. Three more compartments, one holding CEH30 and CEH33, one CEH31 and one CEH32, were replanted with conifers in 2002 (Natural Resources Wales, 2024). Five wells in or beside the forest were read both before and after that felling: NW10, NW11, NW9, WMC3 and NW13, all within about 100 m of a felled compartment. Against the mean of four open-dune wells farther off (NW3, NW4, NW5 and NW6), none had risen by April 1996. NW11, for example, stood 0.73 m lower before July 1993 and 0.90 m lower after it. When readings resumed, all five stood higher against the open dune than before the 1993 felling, NW11 by about 0.4 m. That is what a slow recovery after felling would look like, though nothing was read between April 1996 and 2005 to show when it happened.

The regrowth does not explain the pattern. In the reverse test the error grew from 0.10 m in 2010 to 0.39 m in 2017 at the three wells in the compartments replanted in 2002 (CEH30, CEH32 and CEH33), from 0.08 to 0.58 m at the five under pines planted in the 1950s (CEH2, CEH13, CEH14, CEH20 and CEH34), and from −0.05 to 0.43 m at NW10, under broadleaf. Young and old crops, and pine and broadleaf, shifted alike.

## []{#anchor-42}I.4 The wells in and beside the felled block

FE1 to FE4 and LIS1 were put in for the felling of December 2017. They are not in the reference network and enter no median in this paper, because the felling stands inside their records and they were read for at most 29 months before it. All five were read through the comparison window, so the fitted-level model can be fitted there (Table I2).

It follows the readings about as well as in the main forest (median NSE 0.87), but β₃ is identified only at FE3. So the level the other four would settle at is not known, and they should not be projected into a changed climate. Fitted on the first half of the window and run over the second, the model scores 0.66 at the median of the five, against −0.77 in the main forest and 0.87 on the open dune; the runs that fail are too high. The other way round the medians are 0.86 for the five, 0.81 in the main forest and 0.87 on the open dune. Four years is a short record for wells that answer this slowly, and these scores should not be set beside those of the 2018 split, which rest on eight. All of this is after the felling, so it does not measure what the felling did.

**Table I2.** NSE of the fitted-level model at the wells in and beside the block felled in December 2017, with WMC3, the main forest and the open dune for comparison (medians for the last two). Place: distance from the edge of the block. β₃ is identified at FE3 and WMC3 only.

  ----------------------- -------------- --------------- ------ ------ ------- ------
  FE1                     46 m outside   July 2015       0.03   0.85   0.19    0.90
  FE2                     in the block   July 2015       0.06   0.88   0.81    0.80
  FE3                     36 m outside   March 2017      0.08   0.89   0.88    0.78
  FE4                     in the block   November 2017   0.04   0.87   0.66    0.86
  LIS1                    92 m outside   November 2017   0.04   0.84   0.60    0.86
  WMC3                    in the block   1989            0.09   0.85   0.82    0.70
  Main forest, 10 wells   ---            ---             ---    0.83   −0.77   0.81
  Open dune, 43 wells     ---            ---             ---    0.90   0.87    0.87
  ----------------------- -------------- --------------- ------ ------ ------- ------

# []{#anchor-43}Appendix J. Methods of potential evapotranspiration

## []{#anchor-44}J.1 The inputs each formula needs

The formulas of Hargreaves and Samani (1985), Priestley and Taylor (1972) and Makkink (1957) need inputs that RAF Valley records only from 1941, and Penman--Monteith, in the FAO-56 form of Allen et al. (1998), needs wind and humidity, recorded from 1957. None could drive the hindcasts, and Penman--Monteith could not score Ranwell's readings. June 1941, the one month with no rain reading, is passed over in the runs from 1930, and leaves no trace by the years scored. For the first eleven months of the record, which have fewer than twelve months behind them, Thornthwaite's heat index is taken from the first full twelve.

## []{#anchor-45}J.2 The projections

In the projections, each calendar month keeps the heat index it had in the record. Recalculated from the warmer temperatures, the larger index would damp the rise in PET: it divides the temperature in the formula, and that outweighs the higher exponent it also gives. Penman--Monteith is worked out from projected temperature, humidity and radiation, with wind held at today's.

In the 2080s, at the 50th percentile, Thornthwaite with its heat index kept as recorded raises PET by +34 % in summer and +44 % in winter; Penman--Monteith raises it by +40 % and +17 %. The winter figures look further apart than they are: winter PET is about 114 mm in the five months, against 442 mm in summer, so the two differ by about 30 mm. The match with Penman--Monteith holds at the middle of the ensemble only: from the 10th to the 90th percentile the 2080s fall is 0.01 to 0.69 m under Penman--Monteith and 0.12 to 0.59 m under Thornthwaite.

## []{#anchor-46}J.3 Oudin's formula

Oudin's formula serves the fits as well as Thornthwaite's: with it, the fitted-level model scores 0.87 and 0.82 across the split, against 0.87 and 0.82 with Thornthwaite's, and since it is drawn from the same temperatures it is a check, not an independent forcing. Its PET grows only in proportion to the temperature plus 5 °C, so it does not see the drier air and stronger sunshine that UKCP18 projects for summer. Thornthwaite's formula with its heat index recomputed is damped for the reason given above.

Over Britain, Oudin's formula matched the Met Office's gridded potential evaporation better than Penman--Monteith did, but under projected climate the two changed differently, Oudin's rising more evenly through the year (Kay and Davies, 2008). Across France, Oudin's and five other formulas projected similar rises, Hamon's (Hamon, 1961) the largest, and Penman--Monteith's sat near the mean of all seven (Lemaitre-Basset et al., 2022).

# []{#anchor-47}Appendix K. The forecast of 2026 and the models learnt from the data

## []{#anchor-48}K.1 The readings of 2026

The 43 open-dune wells were visited nine times between 30 March and 2 December 2026, and each reading is taken as the level of the month it stands for, as in the rest of the record. Four wells (D7, D25, NW3 and NW6) have fewer than six readings and are not scored. D25's pipe is blocked, and it has not been read since March. The other three were found dry on the later visits. They had gone dry before, so the depth at which they do so is known. In 10 of their 13 dry months the fitted-level model put the water at or below that depth, and the usual level for the month never did. The three it missed were all in November. All 15 forest wells are scored.

## []{#anchor-49}K.2 The two learnt models

**The regression.** At each well the level is regressed on the month's and the previous month's rain and PET, on their weighted means over the months before, with weights that halve every 1, 2, 4, 8, 16 and 32 months (16 terms), and on the season, as a sine and a cosine of the calendar month (2 terms). With 18 terms and about 90 readings the coefficients are held small by a penalty (ridge regression), one value for all wells, chosen by leaving out two years at a time inside the fitting years.

**The average with trees.** Two hundred extremely randomized regression trees, with no fewer than five readings in a leaf, are trained on all the wells of a group at once, from the same weather and three numbers for each well: the mean, the standard deviation and the tenth percentile of its readings in the fitting years. Their forecast is averaged with the fitted-level model's run.

## []{#anchor-50}K.3 How they were chosen and how they scored

Eight kinds of learnt model were first looked at on the open dune, across the split, from two years of record, and over 1989--96 and 2005--09. The two above were taken forward because they did well over these tests as a set; no kind did best on all of them. Those results are in Table K1 but do not count as a test, because the models were picked on them. The marks were set on three tests that no learnt model had then seen: Ranwell's seasons, the main forest and 2026. The regression sees the weather alone; the fitted-level model, and so its half of the average, starts as in Section 3.5, in the 2026 test from the February reading.

**Table K1.** Median NSE of the fitted-level model and the two learnt models. For Ranwell's seasons the mean offset is removed first. Tests marked \* are those the learnt models were chosen on. Two years of record: the 39 of the 43 wells with enough readings in those two years to fit.

  ----------------------------------------- ---- ------ ------ ------
  Open dune, split, forward \*              43   0.87   0.86   0.90
  Open dune, split, reverse \*              43   0.82   0.85   0.84
  Open dune, from two years of record \*    39   0.86   0.82   0.88
  1989--96 \*                               5    0.30   0.63   0.38
  2005--09 \*                               16   0.61   0.58   0.51
  Ranwell's seasons, open-ground pairings   9    0.74   0.84   0.79
  Main forest, split, forward               10   0.72   0.65   0.77
  Main forest, split, reverse               10   0.50   0.79   0.65
  Coastal forest, split, forward            5    0.85   0.87   0.88
  Coastal forest, split, reverse            5    0.82   0.78   0.81
  Open dune, March to November 2026         39   0.92   0.90   0.93
  Main forest, March to November 2026       10   0.90   0.90   0.94
  Coastal forest, March to November 2026    5    0.89   0.76   0.90
  ----------------------------------------- ---- ------ ------ ------

The learnt models are not better everywhere: the regression scores below the fitted-level model under the main forest going forward, and in the coastal forest in 2026, and both learnt models do in the coastal forest going back. Under the main forest the fitted-level model's 2026 error is small over the year (a median root-mean-square error of 0.13 m), but it stood 0.24 m too high at the lowest reading. The regression's better scores backwards, on Ranwell's seasons, on 1989--96 and in reverse under the main forest, suggest that the water table remembers more of the past weather than one store can hold.
