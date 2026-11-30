<!-- GENERATED MIRROR of docs/papers/paper_C/PaperC_v1_7.odt — do not edit. source-sha256=b15aae8182a65ad9 pandoc=3.1.3 -->
<!--      Regenerate with: python3 tools/refresh_mirrors.py -->

The 2009 fall of a dune water table: a wet period draining and a near-shore excess in a 21-year dipwell record

M. Hollingham

2026

**Abstract**

**Study region:** Newborough Warren, Anglesey, north-west Wales: a coastal sand body with dune-slack habitat of European conservation importance, whose west-facing Caernarfon Bay shoreline is retreating. Its water table has been read monthly by hand at 88 dipwells since 2005.

**Study focus:** The water table fell across the warren in 2009--10, and fell most near the shore. We ask how much of that fall was the aquifer draining a wet period at each well's own rate, and how much was not. Each well's state-space model, fitted on the years after the fall, is run forward over it on the observed weather. What the models cannot reproduce is set against distance from the shore, against shorelines digitized for 2006--2026, and against wind, tide-gauge and wave records.

**New hydrological insights for the region:** Weather acting through each well's own drainage rate reproduces the order in which wells fell, and part of the fall; how large a part depends on the years compared and on whether the fall is measured in the summer minimum or the mean spring level. The rest, on every comparison, was a high stand in 2005--08 that the wells' own models cannot reproduce. It was about 0.4 m at the shoreline and faded over about 2 km, following distance from the shore and not the wells' drainage rates. It drained at nearly the same time everywhere, which rules out a drawdown spreading inland from the retreating shore. It was not a storm, high-sea or clay-layer effect. Where the nearest shore built seaward in 2006--09 and then retreated, the excess tended to be largest, but distance alone explains that as well. After 2011 the coastal signal cannot be separated from the dune scrapes of April 2015.

**Highlights**

-   Part of the 2009--10 fall was a wet-period surplus draining at each well's own rate.
-   The near-shore part of the fall is found on every comparison window and both measures; the drained part's size is not.
-   The rest was a near-shore high stand that faded over about 2 km and drained everywhere at once.
-   Its timing rules out a drawdown spreading inland from the retreating shore; storms and sea level do not explain it.
-   Climate acts the same at every distance from the shore; the near-shore excess did not.

**Keywords:** dune slack; groundwater; groundwater recession; state-space model; coastal erosion; dipwell record

# []{#anchor}1. Introduction

Dune-slack vegetation responds to the summer water table, and a falling summer water table is the commonest reason given for slack degradation (Grootjans et al., 2002; Curreli et al., 2013). A long dipwell record mixes three things that lower it. Climate acts on every well. The rate at which each well drains sets how long it holds a wet or a dry spell: storage delays and lengthens the response of groundwater to rainfall, and that rate varies from place to place with the aquifer (Bloomfield and Marchant, 2013; Van Loon, 2015). And near an eroding coast the seaward drainage boundary moves, lowering the water table behind it (Clarke and Sanitwong Na Ayutthaya, 2010; Robins et al., 2013). Read as one trend, the record folds the three together.

Newborough Warren has all three. Its Caernarfon Bay frontage is retreating, chronically at the southern Twyni Penrhos frontage and in storms (Pye and Blott, 2024). Its dipwell network has been read monthly since 2005. And its water table fell across the network in 2009--10, most near the shore. The aquifer's behavioural clusters and their state-space coefficients are characterized in Hollingham (2026a); the management interventions are assessed in Hollingham (2026b); and what the state-space model can forecast is set out in Hollingham (2026c).

Models fitted to observation-well records are an established way of separating climate from another driver of groundwater level (von Asmuth et al., 2008; Shapoori et al., 2015; Obergfell et al., 2019). Here each well's own model is fitted on the years after the fall, so the fall cannot inform it, and run forward over the fall on the weather. What it reproduces is what the weather and that well's own drainage would have done. What it cannot reproduce is tested for dependence on distance from the shore, for the timing a boundary propagating inland would impose, and against the shoreline, storm, tide and wave records.

# []{#anchor}2. Study site

Newborough Warren is a coastal sand body on the south-west coast of Anglesey, bounded by the Menai Strait to the south-east and Caernarfon Bay to the west. A mature Corsican pine plantation runs parallel to the coast along the ridge and reaches the shore; the open dune to the east holds the dune slacks and the lake Llyn Rhos-Ddu. The groundwater body is unconfined dune sand over glacial till and bedrock, with a bedrock ridge rising above 20 m in the north. The site is a National Nature Reserve and part of a Special Area of Conservation; Ranwell (1959) described its slacks and their seasonal water table.

The Caernarfon Bay shoreline is the only eroding boundary considered. Retreat along it is not uniform: Pye and Blott (2024) record progradation in the north and chronic retreat at the southern frontage. The wells are grouped here by distance from that shoreline (Figure 1), not by cluster: 0--300, 300--600, 600--900, 900--1300 and beyond 1300 m.

# []{#anchor}3. Data and methods

## []{#anchor}3.1 Records and the fall

Monthly water-table levels span March 2005 to February 2026; their preparation is that of Hollingham (2026a). Wells in the 2017 clearfell zone and the 2015 scrape are excluded from the coastal fits because they carry a management forcing (Hollingham, 2026b). Every quantity is indexed by *d*, the distance from a well to the eroding Caernarfon Bay high-water mark.

The fall is measured two ways, and both are reported. The mean spring level is the mean of the readings dated March to May, used only where all three are read (van Willegen et al., 2025); it is complete wherever it is reported. The summer minimum is the lowest reading of April to September; it is missing where a summer month goes unread, and it is the level the slack vegetation meets at its driest (Curreli et al., 2013). Where a well runs dry its summer minimum records only the bottom of the pipe, which lies above the water table. Of the 14 summer-minimum wells that ran dry in a summer of 2005--13, 12 ran dry after the fall, 11 of them for the first time (12 wells in 2011, 8 in 2012), so their later summer minima read too high and the summer-minimum fall is a lower bound. Leaving those wells out would remove the wells that fell furthest, so they are kept on both measures. Instead the fall is also measured on windows in which no well, or only one, was dry (Section 4.1). For each, the fall is its mean over 2005--08 minus its mean over 2010--13, for wells with at least two complete years in each period (23 wells for the spring level, 27 for the summer minimum).

## []{#anchor}3.2 What weather and each well's drainage alone would have done

Each well's water table follows the state-space model of Hollingham (2026a). Each month's change is recharge from rain (β₁), draw by evaporative demand (β₂), and drainage in proportion to how far the water table stands above a fitted floor (β₃). β₃ is the well's drainage rate: a well with a small β₃ drains slowly and holds a wet or a dry spell for longer.

The model is fitted to each well over its comparison window, 2018--2026, eight years after the fall. It is then run forward from the well's first reading (March 2005 for the oldest wells) on the observed rainfall and evaporative demand, never reset to the observations. The simulated fall is what weather and drainage alone would have produced; observed minus simulated is the unexplained fall. The same residual, month by month, gives each well's early excess: its mean over 2006--08 minus its mean over 2012--23. Two wells on the flank of the forest ridge, CEH13 and CEH14, whose free runs fail on their own fit years (β₃ about 0.01), are left out of every regression; the method cannot judge their fall.

## []{#anchor}3.3 Is the unexplained part coastal, or drainage?

The unexplained fall and the early excess are regressed on distance from the shore and on β₃ together. If the fall were the wells' own drainage alone, β₃ would carry it and distance would not.

The coastal panel regression of the earlier analysis is also refitted with a climate term that carries each well's own drainage rate. That regression fits monthly levels with a fixed effect per well and per calendar month, a climate covariate common to all wells (the cumulative water balance, rainfall minus evaporative demand), and a coastal trend that declines linearly with distance from δ₀ at the shoreline to zero at a reach L. Here the common covariate is replaced, well by well, by that well's own model run on climate alone.

## []{#anchor}3.4 Does the excess propagate inland?

A boundary that moves inland reaches a well later the further it is from the shore; the time scales with the square of the distance over the aquifer's diffusivity (Townley, 1995; Rousseau-Gueutin et al., 2013). For each well, the half-way date is the month at which the twelve-month mean of its residual first falls half-way from its 2006--08 level to its 2011--13 level. The half-way date is regressed on distance and set against the delays a propagating front would show: about 1.4 years at 500 m and 4.6 years at 900 m.

## []{#anchor}3.5 Storms, tides, waves and the shoreline

Winter by winter (July to June), the change from autumn to spring in the near-shore minus far-inland residual (wells within 600 m against wells beyond 1300 m) is set against onshore gale days, severe gale days and gale days at high water (Met Office MIDAS, Valley), the largest surge at Holyhead (BODC), and the largest significant wave height and days above its 95th percentile (ERA5). Holyhead's annual mean level is set against the years of the excess. Storm surge and overwash are known to raise and salinize coastal groundwater (Cardenas et al., 2015; Yang et al., 2013).

Shoreline positions were digitized for 2006, 2009, 2017, 2021 and 2026 and compared as signed shore-normal displacements at transects along the frontage, with the checks of Hollingham (2026b). For each well, the retreat at the three transects nearest it is taken for 2006--09 and 2009--17.

## []{#anchor}3.6 Other explanations

A breach of a low-permeability layer at the mapped clay exposure predicts an excess largest near the clay. A store in the sand basins of the rock ridge, draining south-west, predicts an excess largest on the flow paths from the ridge: each well is traced up the 2018--26 mean water-table surface, and a well whose trace passes within 300 m of the 20 m ground contour is counted as ridge-fed.

## []{#anchor}3.7 The coastal gradient before and after the fall

The panel regression (Section 3.3) is fitted from January 2010, the window used for every model fit in this record (Hollingham, 2026a), and on the years from 2012, with the rate quoted at 150 m from the shoreline, near the nearest wells. After 2011 it is fitted again without the wells within 200 m of the three dune scrapes of April 2015. CEH21 and CEH22, the two open-dune wells nearest the shore, are also differenced month by month against six inland open-dune wells (NW1--NW4, NW4b, CEH11), with a step allowed in winter 2014/15; CEH21 is cut before its own October 2023 scrape. To show what the fall does to the fit, it is also refitted on every window that starts between March 2005 and 2014 and ends in February 2026.

# []{#anchor}4. Results

## []{#anchor}4.1 The fall, and what weather and drainage reproduce

Between 2005--08 and 2010--13 the mean spring level fell 0.40 m on average, and the summer minimum 0.39 m (Table 1). Run forward on the weather, the wells' own models reproduce, on these windows, 55% of the summer-minimum fall (per well, median 50%) but only 24% of the spring fall (median 24%), the two ridge-flank wells left out of both. In both they reproduce the order in which wells fell (Spearman ρ 0.66 for the summer minimum, 0.57 for the spring level). The slowest-draining wells, the small-β₃ wells of the western sand and the forest, fell most; wells held near a fixed outlet at the lake edge fell least. The two measures differ because the excess the models cannot hold up sat mostly in the winter and spring, when the water table stood high: the summer minimum, reached after months of drainage, is closer to what each well's drainage rate sets. The summer-minimum fall is also understated where wells ran dry after the fall, which raises the share the models reproduce on that measure.

The models fit their own years well (median R² of level 0.79 over 2018--26) and reproduce the levels of 2010--13 almost without bias (mean +0.04 m). Before 2009 they sit below the observations: the wells stood higher in 2005--08 than their own drainage allows (mean −0.19 m).

**Table 1.** The fall, 2005--08 to 2010--13, by distance from the shore, in the mean spring level and in the summer minimum (m; positive = fell). Simulated: each well's own model run forward on the weather. Unexplained: observed minus simulated.

  --------------- --- ------ ------ ------ ---- ------ ------ ------
  0--300 m        2   0.54   0.10   0.44   2    0.55   0.21   0.34
  300--600 m      4   0.55   0.17   0.38   6    0.52   0.30   0.22
  600--900 m      4   0.40   0.02   0.38   4    0.38   0.12   0.26
  900--1300 m     4   0.49   0.14   0.35   4    0.40   0.27   0.12
  beyond 1300 m   9   0.25   0.00   0.25   11   0.28   0.12   0.17
  --------------- --- ------ ------ ------ ---- ------ ------ ------

The share the models reproduce is not a stable quantity (Table 2). The summers in which every well held water were 2006--08 before the fall and only 2010 after it (1 well was dry in 2013). Compared on those summers, the models reproduce 77% of the summer-minimum fall and 6% of the spring fall; with 2013 or 2014 in the later window the models' spring level ends higher than it began, and most of the observed spring fall goes with it. Those windows are chosen by the weather, since the wells stayed wet in the less dry summers, and 2010 sits on the median half-way date of the fall (Section 4.3), so no one of them is the right one. What does not change is the coastal part: on every window and both measures the unexplained fall is 0.18--0.47 m at the shoreline and declines with distance (p ≤ 0.03).

**Table 2.** The fall measured on other comparison windows (m; positive = fell; degenerate wells out). All wet: the summers in which no summer-minimum well was dry; all wet but one: at most one well dry, its dry summer left out. Unexplained at the shore and per km: the line fitted to each well\'s unexplained fall (observed minus simulated) against its distance from the shore, read at the shoreline and as its change per km.

  ---------------------------------------- -------------- ---- ------ ------- ------ ------- -------
  2005--08 v 2010--13                      spring level   21   0.39   0.09    0.47   −0.16   0.001
  2005--08 v 2010--13                      summer min.    25   0.36   0.20    0.30   −0.13   0.004
  all wet: 2006--08 v 2010                 spring level   21   0.25   0.01    0.40   −0.15   0.005
  all wet: 2006--08 v 2010                 summer min.    25   0.26   0.20    0.18   −0.11   0.009
  all wet but one: 2006--08 v 2010, 2013   spring level   21   0.16   −0.10   0.41   −0.14   0.005
  all wet but one: 2006--08 v 2010, 2013   summer min.    25   0.26   0.20    0.22   −0.16   0.000
  2006--08 v 2013--14                      spring level   21   0.00   −0.24   0.36   −0.11   0.032
  2006--08 v 2013--14                      summer min.    25   0.29   0.15    0.30   −0.16   0.000
  2006--08 v 2010, 2013--14                spring level   21   0.09   −0.15   0.38   −0.13   0.007
  2006--08 v 2010, 2013--14                summer min.    25   0.28   0.17    0.26   −0.14   0.000
  ---------------------------------------- -------------- ---- ------ ------- ------ ------- -------

## []{#anchor}4.2 The part they do not reproduce is coastal

On both measures the unexplained fall declines with distance from the shore. In the mean spring level it is 0.47 m at the shoreline, less 0.16 m per km (p = 0.001, 21 wells); in the summer minimum 0.30 m, less 0.12 m per km (p = 0.006, 25 wells). β₃ adds nothing once distance is included (p = 0.12 and 0.40). That is, once distance from the shore is in the regression, adding each well\'s drainage rate explains none of what is left: wells at the same distance carry the same unexplained fall whether they drain fast or slowly, so the unexplained part is not a slow-draining well still holding the wet period.

The early excess is sharper (Figure 2a). It is about 0.41 m at the shoreline and falls 0.17 m per km inland (Spearman ρ −0.74 with distance, p \< 0.001). β₃ again adds nothing (p = 0.94). The nearest well, CEH3, drains fast and has the largest excess, the opposite of what slow drainage would give.

The coastal gradient survives a climate term with each well's own drainage rate. With the common water balance, the forest-free fit gives δ₀ = −33.2 mm/yr; with each well's own model response in its place, −36.6 ± 4.5 mm/yr, and with the water balance decaying at each well's own β₃, −43.0 mm/yr. The residual sum of squares falls from 499 to 201 m².

## []{#anchor}4.3 The excess drained everywhere at once

The residual reached its half-way point, in decimal years, between 2008.6 and 2011.2 at every well, with a median of 2010.0 (Figure 2b; 20 wells). The date drifts by 0.5 years per km inland (p = 0.17). A front propagating inland would arrive about 1.4 years later at 500 m and 4.6 years later at 900 m. After 2011 it is the wells nearest the shore that keep falling against their own models (Spearman ρ 0.53 between distance and the 2011--19 residual slope; within 600 m, −13 to −30 mm/yr), not the inland wells a propagating front would still be reaching.

## []{#anchor}4.4 Not storms, not the sea, not the clay, not the ridge

**Storms and waves.** Across 18 winters, the change in the near-shore excess shows no relation to onshore gale days (ρ 0.25), severe gales (ρ 0.10), the largest surge (ρ 0.01) or the largest wave height (ρ 0.09). Gale days at high water come closest (ρ 0.41, p = 0.09). The excess grew most in winter 2005/06 (+0.22 m), a quiet winter, and in 2006/07 (+0.16 m), the stormiest of the record (Figure 3).

**Sea level.** Holyhead's annual mean level was 3.26--3.31 m in 2005--08 and 3.28--3.40 m after. The sea was not high when the excess was.

**Clay.** The excess is smaller near the clay exposure, not larger: with distance from the shore included, it rises 0.09 m per km away from the clay (p = 0.014).

**The ridge.** 6 wells are ridge-fed. Against wells at the same distance from the shore their excess differs by +0.02 m (p = 0.91), and their median half-way date (decimal year), 2010.0, is the network's.

## []{#anchor}4.5 The shoreline before and after 2009

Along the whole frontage the shoreline moved little between 2006 and 2009 (1.0 m/yr, median of 131 transects) and retreated 2.5 m/yr between 2009 and 2017 (Figure 1). Within 900 m of the shore, the nearest shore built seaward in 2006--09 at 7 of 11 wells, CEH3 (−4.5 m/yr, then +3.9 m/yr) and NW9 among them. Across all wells the excess is larger where the nearest shore built seaward in 2006--09 (ρ −0.51) and where it then turned to retreat (ρ 0.63). With distance from the shore included, the local shore adds little (p = 0.18; within 900 m, p = 0.53).

## []{#anchor}4.6 The coastal gradient before and after the fall

From 2010 the water table at 150 m from the shoreline deepens 16.1 mm/yr faster than far inland (95% CI 9.3 to 22.9), with a reach of 483 m (95% CI 423 to 543 m). Fitted over the whole record, March 2005 to February 2026, the same model gives a reach of 902 m. The reach shortens as the window's start moves past the fall: across all windows it runs from 455 to 904 m, and every window that starts after 2007 gives about half the whole-record reach. The longer reach is the fall read as a trend. Fitted from 2012, the rate at 150 m is −13.6 ± 2.6 mm/yr with a reach of 524 m. Without the 10 wells within 200 m of the April 2015 scrapes it is −4.0 ± 4.8 mm/yr, indistinguishable from zero. After 2011 the coastal signal cannot be separated from the scrapes.

**Table 3.** The decline by distance from the shore from 2010 (balanced annual mean, mm/yr; negative = falling), in the mean spring level and in the summer minimum, and the coastal term of the fit from 2010. The decline in each band is the slope of one line fitted through the yearly averages of the band's wells; the coastal term is the fitted coastal line read at each well's distance and averaged over the band.

  --------------- ---- ------ ---- ------- -------
  0--300 m        6    −5.1   6    −11.8   −19.2
  300--600 m      11   14.9   11   2.6     −4.2
  600--900 m      8    19.6   8    5.6     0.0
  900--1300 m     6    24.8   6    3.7     0.0
  beyond 1300 m   38   22.6   38   1.7     0.0
  --------------- ---- ------ ---- ------- -------

## []{#anchor}4.7 The two nearest open-dune wells

Along the CEH22--NW4 transect the spring coast-to-inland difference deepened 27.8 mm/yr over 2010--2023 (95% CI 19.3 to 36.1; Figure 4). Against the six inland open-dune wells, CEH22 falls 31.4 ± 4.5 mm/yr, and 26.4 ± 5.4 mm/yr once each well's own model is removed. CEH21 falls 19.7 ± 7.0 mm/yr, and 12.5 ± 9.3 mm/yr on the model residuals. Neither has a step in winter 2014/15: BIC prefers no step in 8 of 8 fits. The shore at the transects nearest CEH22 retreated 1.8 m/yr in 2009--17 and 5.8 m/yr in 2021--26; CEH22's decline did not change after 2021 (+11.2 ± 18.1 mm/yr). Both wells lie within 200 m of an April 2015 scrape.

# []{#anchor}5. Discussion

## []{#anchor}5.1 Two parts of one fall

The 2009--10 fall was not one process. Part of it was the aquifer draining a wet period at each well's own rate. How large that part was depends on which years are compared and on the measure, from little of the spring fall to most of the summer-minimum fall (Table 2), so this record does not fix it. In every comparison, the order in which wells fell is the order of their drainage rates, and models fitted after the fall reproduce it. Groundwater droughts propagate and persist according to aquifer storage in the same way (Bloomfield et al., 2015; Van Loon and Laaha, 2015). The rest was a near-shore high stand that the same models cannot hold up, which collapsed at about the same time across the network; it is found on every window and both measures.

## []{#anchor}5.2 What the near-shore excess was

The excess depends on distance from the eroding shore and on nothing else tested. Its timing rules out a drawdown spreading inland from a retreating boundary. Two readings remain, and this record cannot separate them.

**A boundary change felt quickly.** Where the nearest shore built seaward in 2006--09 and then retreated, the excess was largest, though distance accounts for that as well (Section 4.5). If the near-shore water table in 2005--08 was held up by a frontage that was stable or building, the onset of retreat would lower the outlet, and every well within reach would begin to drain together. The half-way dates measure when each well's excess drained, not when a front arrived, so a simultaneous start is not by itself evidence against the coast. Dune-front erosion steepens the seaward gradient and lowers the dune water table, and accretion does the reverse (Clarke and Sanitwong Na Ayutthaya, 2010).

**A near-shore response to wet years.** A thinner unsaturated zone or a different recharge regime near the shore would make the near-shore wells respond more to wet winters, and models fitted after the fall would under-predict them in any wet period. They do so, briefly: the near-shore excess reaches 0.21 m in the wettest quarter after 2012 and stays high for at most 3 quarters, whereas in 2006--09 it peaked at 0.45 m and stayed high for 12 quarters. A near-shore sensitivity to wet winters exists, but on its own it does not explain a three-year excess.

A monitoring point on the frontage that built in 2006--09, or a model that carries the shoreline position as a boundary condition, would decide between them.

## []{#anchor}5.3 After the fall

The whole-record coastal gradient is mostly the fall read as a trend: its reach of about 900 m halves once the fit starts after the fall. After 2011 a coastal gradient remains in the fit, but it rests on the wells near the April 2015 scrapes and disappears without them. The two open-dune wells nearest the shore fall steadily against inland wells, but they too lie within 200 m of a scrape, and their decline did not follow the local retreat rate on a scale of a few years. A coastal drawdown after 2011 is therefore not established by this record.

## []{#anchor}5.4 Sea level

A rising sea raises the coastal water table, with the rise decaying inland (Masterson and Garabedian, 2007; Werner and Simmons, 2009; Rotzoll and Fletcher, 2013). Holyhead's mean level rose over the record and was lowest in the years of the excess, so sea level did not produce it.

## []{#anchor}5.5 Consequences for treatment effects

A step shared by neighbouring wells cancels in a paired comparison. The scraped well CEH36 and its control CEH4 stepped down together in mid-2012. Started after that step, the scraping benefit of Hollingham (2026b) is 0.12 m on the raw comparison (0.13 m on the full baseline) and 0.16 m by synthetic control (0.14 m). On the summer minimum it is 0.14 m against the full baseline's 0.195 m.

## []{#anchor}5.6 Limitations

Few wells lie within 300 m of the shore. Two ridge wells cannot be judged by the forward-run method. The excess is measured against models fitted on 2018--26, so a change in the aquifer itself between the two periods would appear as excess. The distance coordinate is to mean high water, not necessarily the hydraulic boundary, and the nearest transects to an inland well are 1--2 km from it.

# []{#anchor}6. Conclusions

1.  Part of the water-table fall of 2009--10 at Newborough Warren was a wet-period surplus draining at each well's own rate. Its size depends on the years compared and on the measure, and this record does not fix it. The rest, on every comparison, was a near-shore excess that collapsed.
2.  The near-shore excess faded over about 2 km from the shore. It followed distance from the shore and not the wells' drainage rates.
3.  It drained at nearly the same time everywhere. It was not a drawdown spreading inland from the retreating shore, and not storms, sea level, the clay exposure or the ridge.
4.  It was largest where the nearest shore built seaward in 2006--09 and then retreated, but distance accounts for that too; whether the shore or a near-shore response to wet years held it up is left open.
5.  After 2011 no coastal drawdown can be separated from the dune scrapes of April 2015.

# []{#anchor}Figures

![](Pictures/0.png){width="6.3in" height="3.5079934747145187in"}

**Figure 1.** The shore-normal transects and the digitized coastlines of 2006, 2009, 2017, 2021 and 2026 along the Caernarfon Bay frontage. (Source: 40_08_transect_map.png.)

![](Pictures/1.png){width="6.3in" height="2.471512560128274in"}

**Figure 2.** (a) The early excess of each well (its 2006--08 residual against its own model, less its 2012--23 residual) against distance from the shore, coloured by β₃, with the fitted line. (b) The half-way date of each well's residual against distance, with the delays a boundary propagating inland would show (dashed). (Source: 25_28_fall_excess_and_timing.png.)

![](Pictures/2.png){width="6.3in" height="2.9913183279742763in"}

**Figure 3.** Onshore gale days, surges and wave heights per winter at Valley, Holyhead and the ERA5 frontage point. (Source: 40_11_storm_winters.png.)

![](Pictures/3.jpg){width="5.9in" height="3.659012875536481in"}

**Figure 4.** The spring coast-to-inland head difference (CEH22 minus NW4) against year, with its AR(1)-corrected trend. (Source: 38_coast_inland_difference.jpg.)

# []{#anchor}Declaration of generative AI and AI-assisted technologies in the manuscript preparation process

During the preparation of this work the author used Anthropic's Claude (successive Claude Opus and Claude Fable models) for substantial drafting and editing of the manuscript text: composing prose from the author's analytical outputs and decisions, structuring sections, and correcting the text against the study's committed analytical outputs. The conception and design of the study, the twenty-one-year manual dipwell record on which it rests, the analytical decisions, and the interpretation of the results are the author's own. Numerical values in the manuscript are fields bound to the committed outputs of the analysis pipeline, and a decision log records the methodological and editorial calls made by the author. After using this tool the author reviewed and edited the content as needed and takes full responsibility for the content of the published article.

# []{#anchor}References

Bloomfield, J.P. and Marchant, B.P. (2013) Analysis of groundwater drought building on the standardised precipitation index approach. *Hydrology and Earth System Sciences* 17, 4769--4787. doi:10.5194/hess-17-4769-2013

Bloomfield, J.P., Marchant, B.P., Bricker, S.H. and Morgan, R.B. (2015) Regional analysis of groundwater droughts using hydrograph classification. *Hydrology and Earth System Sciences* 19, 4327--4344. doi:10.5194/hess-19-4327-2015

Cardenas, M.B., Bennett, P.C., Zamora, P.B., Befus, K.M., Rodolfo, R.S. et al. (2015) Devastation of aquifers from tsunami-like storm surge by Supertyphoon Haiyan. *Geophysical Research Letters* 42, 2844--2851. doi:10.1002/2015GL063418

Clarke, D. and Sanitwong Na Ayutthaya, S. (2010) Predicted effects of climate change, vegetation and tree cover on dune slack habitats at Ainsdale on the Sefton Coast, UK. *Journal of Coastal Conservation* 14, 115--125. doi:10.1007/s11852-009-0066-7

Curreli, A., Wallace, H., Freeman, C., Hollingham, M., Stratford, C., Johnson, H. and Jones, L. (2013) Eco-hydrological requirements of dune slack vegetation and the implications of climate change. *Science of the Total Environment* 443, 910--919. doi:10.1016/j.scitotenv.2012.11.035

Grootjans, A.P., Geelen, H.W.T., Jansen, A.J.M. and Lammerts, E.J. (2002) Restoration of coastal dune slacks in the Netherlands. *Hydrobiologia* 478, 181--203. doi:10.1023/A:1021086832201

Hollingham, M. (2026a) Dune-aquifer architecture from manual dipwell records: clusters, coefficients and storage at Newborough Warren. *In preparation.*

Hollingham, M. (2026b) Hydrological response of a coastal dune aquifer to plantation clearfell and dune scraping: a BACI analysis of a 21-year manual record. *In preparation.*

Hollingham, M. (2026c) One model for a dune water table: what a monthly linear-reservoir model fitted to dipwell levels can forecast, and how far to trust it. *In preparation.*

Masterson, J.P. and Garabedian, S.P. (2007) Effects of sea-level rise on ground water flow in a coastal aquifer system. *Ground Water* 45(2), 209--217. doi:10.1111/j.1745-6584.2006.00279.x

Obergfell, C., Bakker, M. and Maas, K. (2019) Identification and explanation of a change in the groundwater regime using time series analysis. *Groundwater* 57(6), 886--894. doi:10.1111/gwat.12891

Pye, K. and Blott, S.J. (2024) *Dune rejuvenation AfterLIFE options for Twyni Penrhos, Newborough.* NRW Evidence Report No. 787. Bangor: Natural Resources Wales.

Ranwell, D.S. (1959) Newborough Warren, Anglesey: I. The dune system and dune slack habitat. *Journal of Ecology* 47(3), 571--601. doi:10.2307/2257291

Robins, N.S., Pye, K. and Wallace, H. (2013) Dynamic coastal dune spit: the impact of morphological change on dune slacks at Whiteford Burrows, South Wales, UK. *Journal of Coastal Conservation* 17(3), 473--482. doi:10.1007/s11852-013-0245-4

Rotzoll, K. and Fletcher, C.H. (2013) Assessment of groundwater inundation as a consequence of sea-level rise. *Nature Climate Change* 3, 477--481. doi:10.1038/nclimate1725

Rousseau-Gueutin, P., Love, A.J., Vasseur, G., Robinson, N.I., Simmons, C.T. and de Marsily, G. (2013) Time to reach near-steady state in large aquifers. *Water Resources Research* 49(10), 6893--6908. doi:10.1002/wrcr.20534

Shapoori, V., Peterson, T.J., Western, A.W. and Costelloe, J.F. (2015) Decomposing groundwater head variations into meteorological and pumping components: a synthetic study. *Hydrogeology Journal* 23, 1431--1448. doi:10.1007/s10040-015-1269-7

Townley, L.R. (1995) The response of aquifers to periodic forcing. *Advances in Water Resources* 18(3), 125--146. doi:10.1016/0309-1708(95)00008-7

Van Loon, A.F. (2015) Hydrological drought explained. *WIREs Water* 2, 359--392. doi:10.1002/wat2.1085

van Willegen, L., Wallace, H., Curreli, A., Dwyer, C., Ratcliffe, J., Jones, D.L., Williams, G., Hollingham, M. and Jones, L. (2025) Five-year carry-over effects in dune slack vegetation response to hydrology. *Ecological Indicators* 170, 113016. doi:10.1016/j.ecolind.2024.113016

Van Loon, A.F. and Laaha, G. (2015) Hydrological drought severity explained by climate and catchment characteristics. *Journal of Hydrology* 526, 3--14. doi:10.1016/j.jhydrol.2014.10.059

von Asmuth, J.R., Maas, K., Bakker, M. and Petersen, J. (2008) Modeling time series of ground water head fluctuations subjected to multiple stresses. *Ground Water* 46(1), 30--40. doi:10.1111/j.1745-6584.2007.00382.x

Werner, A.D. and Simmons, C.T. (2009) Impact of sea-level rise on sea water intrusion in coastal aquifers. *Ground Water* 47(2), 197--204. doi:10.1111/j.1745-6584.2008.00535.x

Yang, J., Graf, T., Herold, M. and Ptak, T. (2013) Modelling the effects of tides and storm surges on coastal aquifers using a coupled surface--subsurface approach. *Journal of Contaminant Hydrology* 149, 61--75. doi:10.1016/j.jconhyd.2013.03.002
