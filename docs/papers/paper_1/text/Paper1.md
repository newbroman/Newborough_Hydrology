<!-- GENERATED MIRROR of docs/papers/paper_1/Paper1_v1_191.odt — do not edit. source-sha256=6b3068804381dbd4 pandoc=3.1.3 -->
<!--      Regenerate with: python3 tools/refresh_mirrors.py -->

Recharge, interception and storage in a dune aquifer from manual dipwell records at Newborough Warren

M. Hollingham

Draft --- 2026

# Abstract

**Study region:** Newborough Warren, Anglesey, Wales: a coastal dune aquifer read monthly at 88 manual dipwells since 2005.

**Study focus:** Dune-slack vegetation depends on water-table depth within a few tens of centimetres, yet distributed flow models need conductivity and thickness fields that are poorly constrained. A three-term state-space model of recharge, atmospheric draw and head-dependent drainage, fitted at each well from monthly rainfall and temperature, without coring, hydraulic testing or flow-model calibration, and read across the units of water-table behaviour mapped by Hollingham (2026g).

**New hydrological insights for the region:** On the same western sand, forest wells respond to rain at 0.75 of the open rate, as 24% interception predicts: the canopy, not storage, weakens recharge. The fit closes the mean water balance to within 0.6% of losses, a property of the fit; heads alone do not split the loss between drainage and evaporation. Since 2010 neither spring levels nor summer minima show a lasting trend.

**Keywords:** coastal dune aquifer; dune slack; state-space model; apparent specific yield; groundwater characterization

Highlights

-   Recharge, drainage and AET are mapped well by well; the balance closes at 61 of 65
-   No trend since 2010 outlasts its end years; the fall was a step in winter 2009/10
-   Hand-read dipwells and one weather station suffice: no coring or flow model

# 1. Introduction

[]{#introduction}Coastal dune slacks are among the most hydrologically sensitive habitats in north-west Europe. They are defined by a water table that fluctuates seasonally within a narrow envelope. The wet- and dry-slack vegetation communities of conservation interest occupy a band of summer-minimum depth only a few tens of centimetres wide (Davy et al., 2006; Curreli et al., 2013). Groundwater, not surface management, sets that envelope. Understanding the conservation status of a dune system therefore needs a quantitative account of how its aquifer fills, stores and releases water: how recharge reaches the water table, how evaporative demand and lateral drainage remove it, and how these processes vary across the site\'s geomorphological range.

Conventional hydrogeological methods struggle to characterize that architecture in dunes. Distributed groundwater models of the MODFLOW family need hydraulic conductivity fields, aquifer-thickness surfaces and boundary fluxes, which are expensive to measure and poorly constrained in unconsolidated, rapidly transmissive dune sand. An earlier distributed model of Newborough Warren met exactly these calibration difficulties (Betson et al., 2002). Slug and pumping tests sample only the ground immediately around a borehole, and interpolating a parameter field across several square kilometres of dunes needs dense borehole networks that are rarely available.

Yet many dune sites are monitored, often for decades, with low-cost instruments that distributed models cannot use directly: manual dipwells read monthly, and a nearby meteorological station. This paper asks a methodological question. Can that routine record, on its own, resolve some of the hydrogeological architecture of a dune aquifer --- its storage, recharge sensitivity and drainage behaviour? And can it do so in enough spatial detail to support conservation interpretation, without coring, hydraulic testing or calibrated continuous-flow modelling?

This paper develops such a framework. At its core is the fitted-floor model of Hollingham (2026c): a three-term monthly state-space model (SSM), fitted separately at each well. It splits the monthly change in water-table position into three terms. Recharge is proportional to rainfall. Atmospheric draw is proportional to potential evapotranspiration. Head-dependent drainage is proportional to the height of the water table above a base level, the floor, which is fitted with the other coefficients rather than fixed in advance. That paper sets out the model and tests its forecasts. Here the model is a characterization tool. Each of its three fitted coefficients can be interpreted: recharge sensitivity, atmospheric draw, and the rate at which the water table returns to its own mean. The only forcing they need is monthly rainfall and temperature from a single station.

Around this core we build several characterizations that check one another. First, the network\'s units of water-table behaviour are taken from Hollingham (2026g), which maps them from the hydrograph dynamics and tests them.

Next, a water-balance decomposition, built directly from the fitted coefficients, quantifies recharge and loss at each cluster under identical climate forcing. An independent water-table-fluctuation estimate of the apparent specific yield, Sₐ (Healy and Cook, 2002), tests whether the contrasts in behaviour between units reflect real differences in subsurface storage or boundary conditions at the surface. Finally, the per-well coefficients are mapped across the site, and the water table, kriged from the dipwell heads, gives the flow field; a water-balance residual at each well shows where the three-term model closes.

Long-term trends near the coast also carry an external forcing. Where a shoreline is eroding, the seaward drainage boundary migrates landward and deepens the nearby water table independently of climate. This paper states how the summer minimum has changed since 2010, from all causes together (Section 4.9). A companion paper separates the coastal part of that change (Hollingham, 2026f).

The site is Newborough Warren, a coastal dune system on Anglesey, north-west Wales. Its 88 dipwells have been read monthly since 2005, and they span the site from lake-margin and open-dune slacks to a mature conifer plantation on the landward flank. The analysis uses the record from January 2010 (Section 3.1). The network is dense enough to test whether the framework recovers structure that is visible in the raw hydrographs, and varied enough to span a shallow, fast-cycling open dune and a slower-draining forest.

The objectives of this paper are therefore: (i) to apply the state-space model of Hollingham (2026c) as a characterization framework; (ii) to test whether mechanistic SSM coefficients, water-balance decomposition and apparent-storage estimation agree on one picture of aquifer architecture; (iii) to map that architecture across the site and identify where the three-term water balance closes and where it does not; and (iv) to state how the spring level and the summer minimum have changed since 2010.

Two management interventions took place at the site: dune scraping and a partial clearfell of the plantation. The companion paper (Hollingham, 2026b) quantifies their hydrological effects in a before-after-control-impact design. Neither is treated here; the plantation enters only as a land-cover boundary condition. The intervention dates --- the December 2017 clearfell and the dune-scrape years --- are the author\'s recollection from monitoring the site. The April 2015 CEH36 scrape is separately documented. No documentary record of the operations has been obtained. A third management, of the lake level by its sluice (Section 2), runs throughout the record. No record of a change to it has been found; Section 5.5 returns to it.

# []{#anchor}2. Study site

Newborough Warren occupies the south-western tip of the Isle of Anglesey in north-west Wales (Figure 1). The modern dune system is a late-Holocene feature. The present dunes developed over previously cleared agricultural land following storms in 1330 (Ranwell, 1958; Rhind et al., 2001). The site has no perennial surface drainage. Flow lines shown on later figures are DEM-derived flow-accumulation paths, included for spatial reference.

Weakly permeable glacial till underlies the dune field and forms the effective base of the sand aquifer. A bedrock ridge, demarked by the 20 m AOD contour, trends south-south-west to north-north-east. It forms the northern boundary of the study area and outcrops within the northern plantation. The hydrological study area is defined by the extent of the DEM-derived flow network and covers approximately 865 ha. The dipwell network spans a core zone of roughly 720 ha within it, lying entirely on the south-eastern flank of the ridge. Dune terrain on the north-western flank drains toward the Malltraeth estuary. It is hydrologically separate and is not considered here.

The substrate divides the aquifer south-east of the ridge into two contrasting blocks (Stratford et al., 2007). In the east, shallow sand over till and estuarine deposits constrains storage and produces a responsive, flashy water-table regime. In the west, deep aeolian sand has built up over a broader platform, allowing substantial groundwater storage and strongly buffered seasonal fluctuations. The present data do not resolve the cause of this east--west contrast (Section 5.1). It may reflect two distinct substrate bodies, or a single estuarine-clay base that crops out on the higher eastern and southern ground and dips beneath the surface toward Caernarfon Bay, thinning the sand column in the east and thickening it toward the south-west.

The aquifer discharges principally across the south-western foreshore of Caernarfon Bay and the southern and eastern coast of the Menai Strait. Llyn Rhos-Ddu, a small lake within the warren, acts as a near-fixed-head body. Its level is managed: a sluice on its outflow is maintained to counteract the deepening of the river below it (NRW, 2022), and drainage works are carried out periodically in the Pen-lôn area, towards the Afon Braint. It is the dominant local drainage sink for the immediately adjacent wells. It receives groundwater throughout the year, because the regional water table maintains its head above the lake surface (Stratford et al., 2007).

The north of the study area is managed plantation, mostly mature Corsican pine. It enters this analysis only as a land-cover boundary condition: its canopy intercepts part of the rainfall before it reaches the ground. Each well is classed once, as open or forest, by the plantation boundary, and keeps that class throughout. This is an approximation: the compartments replanted in 2002 grew from near-open ground to closed canopy during the record. The dune-slack communities of the open system are classified under the National Vegetation Classification as SD15b (wet slack) and SD16 (dry slack). Their community-mean water-table levels (Curreli et al., 2013) give the ecological reference frame for the site but are not used analytically in this paper.

![](Pictures/1000000000000640000005955E7F5B3D.jpg){width="16.073cm" height="14.355cm"}

**Figure 1.** Site topography, geology and monitoring network at Newborough Warren. (Digital elevation model with rock ridge, forest boundary and watershed boundary. No perennial surface streams are present on site. LiDAR data: © NRW & OS.)

# 3. Data and methods

## 3.1 Groundwater and climate records

[]{#groundwater-and-climate-records}The main dataset is a network of manually read dipwells. Water-table elevation is read roughly monthly, at the end of each month, and represents the level for the month just ended. By field convention, a reading on or before the fifteenth is assigned to the previous month and a later reading to the same month. Every monthly series is therefore indexed by the month the reading belongs to, not the day it was taken. Wells with long enough records form the reference network used for model fitting. The remaining wells, with shorter records, form an extended network classified by pattern matching (Hollingham, 2026g, Section 3.3). Water levels are expressed in metres above ordnance datum and, for the state-space model, as depth below the ground surface at each well. Ground level at each well is the 2010 differential-GPS (DGPS) survey at 78 wells and the LiDAR terrain model at the other 21, so the terrain model\'s own error reaches only those wells and the quantities read from the raster. Sampled at the DGPS wells, the Welsh Government LiDAR terrain model (10 m, flown 2021--2022) reads high, with a vertical RMSE of 0.82 m: consistently on open dune (+0.37 m, SD 0.19 m), for a reason not established (low vegetation classified as ground, ground change in the 11--12 years since the survey, or a datum difference; not the pipe upstand), and erratically under the plantation (RMSE 1.49 m), where every well more than 1 m out lies. A single missed month between two readings is bridged by linear interpolation; longer gaps are left empty. The wells have been read since 2005. Levels in 2005--2009 stood high, and from 2010 they stood lower, by most near the coast. The clusters and every model fit therefore use the record from January 2010 to February 2026, and the earlier years are reported only as that high stand (Section 4.9).

Climate forcing comes from the Royal Air Force Valley station. Monthly precipitation totals are used directly. Potential evapotranspiration (PET) is computed by the Thornthwaite method from monthly mean temperature and station latitude, with the heat index summed over the trailing twelve months rather than the calendar year so that it is defined for a record that does not end in December. Thornthwaite PET is an empirical index of atmospheric evaporative demand. Unlike Penman--Monteith, it defines no specific reference surface, which affects how the atmospheric-draw coefficient is read (Section 5.3). Rainfall and PET are totals for the same calendar month as the water-table change they are paired with. Consistent with the end-of-month readings, no rainfall lag is applied.

## 3.2 The fitted-floor model

The model is the fitted-floor model of Hollingham (2026c). For a well or a cluster centroid,

> Δh(t) = α_B + β₁·P(t) − β₂·PET(t) − β₃·h_disp(t−1)

Here Δh(t) is the change in water-table position during month t. P(t) and PET(t) are the month\'s precipitation and potential evapotranspiration. h_disp(t−1) is the height of the water table at the start of the month above a fixed reference level. The coefficients are reported as positive quantities. β₁ (recharge sensitivity) is the rise per unit rainfall. β₂ (atmospheric draw) is the decline per unit PET. β₃ (drainage) is the fraction of a departure from the water table\'s own equilibrium level that drainage removes each month. α_B, the fitted intercept, sets that level, the floor, with the other coefficients rather than at a surveyed datum. −1/ln(1 − β₃) is then a mean-reversion time, a property of the record rather than of a physical floor. Hollingham (2026c) derives the model, sets out how it is fitted, including at wells with dry months, tests its forecasts and compares it with the fixed-floor model. This paper uses its coefficients.

The lumped catchment storage coefficient, LCSC = 100/β₁, summarizes the recharge sensitivity of each unit: it is the depth of rainfall needed to raise the water table by 100 mm, so a lower LCSC means greater recharge sensitivity. It is related to the apparent specific yield Sₐ of Section 3.6. In a month of rise the water-table-fluctuation method takes Sₐ as net rainfall over the rise,

> Sₐ = (P − PET) / Δh,

and the model gives the same rise as Δh = β₁·P − L, where L is the month\'s atmospheric draw and drainage in head units. Hence

> Sₐ = (1/β₁) · (P − PET) / (P − L/β₁).

The two agree, Sₐ = 1/β₁ = LCSC/100, when the water the model removes during the rise, L/β₁, equals the PET that the fluctuation method removes from the rain. 1/β₁ is the rain needed per unit of rise with the other terms held fixed; Sₐ is the net rain per unit of rise actually observed. Neither is the specific yield of the sand. Beneath the forest the model is fitted on gross rainfall, so β₁ also carries the canopy\'s interception, and (1 − F)/β₁ is the quantity to set beside Sₐ, where F is the fraction of the precipitation intercepted by the canopy. In an open-boundary system like this one the recharge term can also absorb unmeasured boundary fluxes into β₁ (Young, 2011; Knotters and van Walsum, 1997). The residual analysis (Section 3.5) and the Sₐ estimation (Section 3.6) address this.

A form in which atmospheric draw weakens as the water table deepens was not adopted. It raises the free-running Nash--Sutcliffe efficiency by no more than 0.03, and only by taking the place of drainage: both depend on the previous month\'s level, which the monthly record does not hold apart. β₂ is a depth-averaged coefficient.

The model is fitted at two scales, each on a stated record. The mechanistic characterization (Table 1) is fitted to the mean hydrograph of each cluster-level group from January 2010 to February 2026 (193 monthly changes). Averaging suppresses single-well noise and gives one coefficient set per group, so a group\'s coefficient is a centroid, not a property of every member, and it depends on the partition. The per-well coefficients are fitted on the same 98 calendar months at every well, January 2018 to February 2026, so that wells are compared under the same climate. These coefficients give the ranges (Table 5) and the surfaces (Figures 7--9), and they are the coefficients of the third test of Hollingham (2026g, Section 3.4). The per-well drainage timescales (Figure 10) are instead fitted on each well\'s record from January 2010, because 98 months do not resolve the slow forest recession. Hollingham (2026c, Section 4.3) reports how much record the drainage coefficient needs before it stabilizes.

## 3.3 Within-forest regression of the coefficients

Within the forested zone the per-well coefficients span much of the site-wide range. There, they are regressed against elevation, distance from the ridge and easting, and against canopy density measured at each well from the aerial imagery (Section 4.6). The regression asks whether the within-forest variation follows topographic position and water-table depth, or differences in canopy. Because the subsurface beneath the plantation is not cored, elevation and position stand in for substrate, and the regression isolates this topographic control on the mechanistic coefficients beneath a single land cover.

## 3.4 Mean monthly water-balance decomposition

[]{#mean-monthly-water-balance-decomposition}The fitted coefficients of each cluster-level group split its mean monthly water balance into component fluxes under identical climate forcing. Recharge is β₁ times mean monthly precipitation; atmospheric draw is β₂ times mean monthly PET; drainage is β₃ times the mean height of the water table above the base level the model fits for that group (Section 3.2). All terms are in metres of water-table change per month, the natural unit of the state-space model, and are directly comparable between groups that receive the same climate. The model is fitted on gross rainfall. Beneath the forest the canopy intercepts part of that rain (24%; Freeman, 2008, a single-plot, single-season measurement and the only site value), and the fit absorbs the loss in the recharge coefficient: β₁ there is the response to rain multiplied by the share that reaches the ground. Interception is therefore part of the recharge term in head units. It is not added to the losses in head units. PET is the same above every cover, and the canopy does not raise it; interception is part of the evaporation that PET bounds, except that a wet canopy can also draw on heat from the passing air (Stewart, 1977). The net monthly balance, recharge minus total losses, is the input an unmeasured boundary source would have to supply to maintain long-run equilibrium.

Alongside the head-space decomposition, an indicative volumetric conversion applies each group\'s head-space split to the water that reaches the ground: the rainfall in the open, and the throughfall, rainfall less interception, beneath the forest. It needs no storage coefficient. A forest\'s total evaporative loss is then interception plus the evaporative share of the throughfall. Heads alone do not identify the split between evapotranspiration and drainage (Hollingham, 2026c). It is quoted from the SSM, beside the ratio of winter to summer recession rates and the floor that the water balance puts under drainage (Section 4.4).

## 3.5 Per-well water-balance residual

The water-balance residual is computed at each reference well from its fitted coefficients, as the model\'s long-run balance with no change in level: modelled mean losses minus modelled mean recharge. The losses are atmospheric draw, β₂ times mean PET, and drainage, β₃ times the mean height of the water table above the well\'s fitted base (Section 3.2); the recharge is β₁ times mean rainfall. Gross rainfall is used at every well, because the fitted β₁ already carries the canopy\'s interception. A positive residual means modelled losses exceed modelled recharge, pointing to an inadequacy of the three-term model at that well or, in principle, to an unmodelled input. A near-zero residual means the three-term balance closes. The residual is drawn as a point map (Section 3.7; Figure 12). The residual is read as a structural diagnostic of where the model\'s three terms are sufficient, not as a map of lateral inflow, because it also absorbs nonlinear soil-moisture storage, coefficient sensitivity and any systematic bias in the Thornthwaite PET estimate. Two further analyses test what its pattern means: a cross-correlation lag analysis for distance-dependent transport from the ridge, and a seasonal climatology for unmodelled summer evaporative demand.

## 3.6 Apparent specific yield by the water-table-fluctuation method

[]{#anchor}An independent estimate of storage, the apparent specific yield Sₐ, comes from the dipwell record by the water-table-fluctuation method (Healy and Cook, 2002). It is not the specific yield Sy of the sand: it lumps drainable porosity with the state of the capillary fringe and drainage within the month. Here Sₐ is the ratio of net recharge to the water-table rise it causes. The method is applied to the cluster-mean hydrographs. It keeps only months in which the water table rose and net recharge was positive, each above set thresholds, and it limits event-level estimates to a physically plausible range. Monthly data cannot isolate individual storm events, and at this resolution the method is known to conflate gravity drainage with capillary-fringe release. The estimates are therefore read as upper bounds on the drainable storage of the sand, not point estimates (Healy and Cook, 2002; Scanlon et al., 2002).

At the forest groups, rainfall is reduced by the canopy\'s interception before net recharge is computed, as in the volumetric balance of Section 3.4. The correction reduces only the rainfall input and leaves Thornthwaite PET unchanged. Interception lowers what reaches the ground; it does not change the total atmospheric demand. Reducing PET as well would take the same water off both sides of the balance and leave the canopy with no effect on recharge. The correction is tested where the hydrogeology is the same and the cover differs: the Western Dune\'s forest wells against its open wells. The interception fraction is also varied from 0 to 0.40, to see whether the comparison with the open-dune range depends on the value taken. The per-well event-median Sₐ values are interpolated across the site, to see whether storage is uniform or steps at the cluster margins.

## []{#anchor-1}3.7 Maps of the coefficients, the water table and the residual

Three methods draw the maps, each chosen by one test. Each well in turn is left out of the fit, and of the variogram where there is one, and predicted from the rest. A map is drawn as a surface only if it predicts the withheld wells better than the network mean does. One panel is an exception: the winter of 2008/09 in Figure 15, when nothing changed, is drawn as a surface though it does not pass (0.06 m against 0.05 m), so that the four winters can be read side by side; the panel says so.

Five maps are surfaces of a quantity fitted at each reference well: the apparent specific yield Sₐ (Section 3.6; Figure 6), the per-well β₁, β₂ and β₃ (Section 3.2; Figures 7--9) and the mean-reversion time without the model, −1/ln ρ₁ (Section 4.5; Figure 10). Each is interpolated piecewise-linearly on a Delaunay triangulation of the reference wells and carried a short distance beyond the outermost wells at the nearest well\'s value. The linear surface, inverse-distance weighting and ordinary kriging predicted a withheld well about equally well, and none was best for all three coefficients. The linear surface was kept, because it passes through every well\'s value and needs no variogram fitted for each quantity. The surfaces are drawn over the LiDAR elevation model. Cells on the dune ridges between the wells, where the ground rises above the level interpolated from the wells\' own ground, are masked, as is ground outside the aquifer.

Three maps are the water table itself, in a wet, a mean and a dry state (Figure 11). They are head maps, built from heads in metres above datum, not from depths. A well\'s head in a state is its mean over that state\'s months: all months for the mean state, and the wettest and driest tenth of months, ranked by the network\'s median level, for the wet and dry states. Every well with a surveyed ground level enters, reference and extended, and its head is taken over its whole record, from 2005; only the clusters and the model fits are confined to the record from 2010. The heads are interpolated by ordinary kriging on a spherical variogram fitted to the wells, the method generally preferred for mapping groundwater levels from sparse wells (Varouchakis and Hristopulos, 2013; Rao et al., 2022). Because a dune water table partly follows the ground, the ground surface can enter the kriging as an external drift (Desbarats et al., 2002), and three drifts were tested: the raw LiDAR elevation, the elevation smoothed over 300 m, and a lower envelope of the ground that follows the slack floors and ignores the dune crests. None improved on ordinary kriging, which had the smallest leave-one-out error (median 0.14 m, against 0.16 m for the best drift), so no drift is used. The edges are anchored rather than extrapolated. Seaward, the anchor is the sea along the high-water mark, at a coastal head fitted to the coastal wells between mean tide level and mean high water (UKHO, 2026). Inland, the anchors are the Afon Braint at its channel level, Llyn Rhos-Ddu at its gauged level and the ridge well CEH12. Each was kept only because it did not worsen the leave-one-out error at the wells near it. No elevation mask is applied.

The flow field, drawn on each head map, is the negative gradient of the kriged surface, one arrow per 100 m square, sized by the gradient. No hydraulic conductivity or aquifer thickness enters it: it describes the flow geometry of the mapped surface, not the output of a calibrated continuous-flow model (Bear, 1972; Freeze and Cherry, 1979).

The remaining maps are point maps, drawn at the wells alone. The water-balance residual (Section 3.5; Figure 12) is one, because no interpolator predicted a withheld well\'s residual appreciably better than the network mean. The cluster memberships (Figure 4; Hollingham, 2026g, Figure 6) are the others.

## 3.8 Computational implementation

[]{#data-and-methods}[]{#computational-implementation}All pre-processing, statistical modelling and spatial mapping run as a numbered, sequential Python pipeline, using pandas and NumPy for time series and statsmodels for model fitting. Spatial interpolation and rendering use a LiDAR DEM. The state-space alignment and the drainage term are written once, in a shared model-utilities module that every SSM-fitting script calls, so all downstream analyses are consistent with the cluster-level fits. Running the published scripts in sequence reproduces the pipeline and its outputs.

# []{#anchor-2}4. Results

## []{#anchor-2}4.1 Climate and well-network characterization

The RAF Valley record shows that Newborough Warren has a persistent annual water surplus. Over the fit window, the complete years 2010--2025, mean annual precipitation was 886 mm and mean annual Thornthwaite PET 654 mm, an excess of 232 mm/yr (Figure 2). The surplus is strongly seasonal: winter rainfall exceeds evaporative demand by a wide margin, while in summer PET exceeds rainfall, so atmospheric demand on the aquifer falls mainly in the months of lowest recharge. Year-to-year variation in the water balance comes almost entirely from precipitation. Evaporative demand has a small positive trend (1.96 mm/yr over 2007--2025), but it varies by only about 3 % about its mean, against about 19 % for winter rainfall. The post-2013 summers have been warmer than the earlier baseline (Figure 3).

The model is forced with Thornthwaite PET, which needs only temperature. Penman--Monteith PET, computed from the same station\'s hourly weather, gives almost the same annual total (0.99 of Thornthwaite\'s over 1957--2023) but has a seasonal shift: it is 29 % higher from January to April and 16 % lower from July to October. It also carries more of the warming (11.8 against 4.6 mm per decade), so the demand implied by the temperature record exceeds the demand the model is forced with. Over the fit window its annual total is the higher of the two, 669 against 654 mm/yr. Forced with Penman--Monteith instead, the model\'s residual moves the wrong way: its seasonal swing grows, to a median 1.52 times that under Thornthwaite, the wells whose residual peaks in winter rise from 44 to 54 of 57, and its error falls at only 5 of the 57 wells (Script 50e). The model is forced with Thornthwaite throughout; Penman--Monteith is used only to cap the forest\'s evaporation (Section 4.4).

The reference network comprises 66 wells with monthly water-table records; their median record is 192 months. It is supplemented by 22 extended-network wells with shorter records, 19 of which share enough record with the reference wells to be classified by pattern matching (Hollingham, 2026g, Section 4.3). This gives the spatial density needed to distinguish cluster-scale behaviour from site-wide climate forcing.

![](Pictures/1000000100000755000007DC999AED6D.png){width="16.032cm" height="17.1851cm"}

**Figure 2.** Climate forcing over the monitoring period (2005--2026) from RAF Valley: monthly precipitation and Thornthwaite PET, with cumulative water surplus. The full \~95-year station record is not shown here; the long-term warming context is given in Figure 3.

![](Pictures/1000000000000640000002EB86B42986.jpg){width="16.09cm" height="7.512cm"}

**Figure 3.** Summer-temperature record showing the post-2013 warming relative to the earlier baseline.

## []{#anchor-3}4.2 Units of water-table behaviour

The network\'s units of water-table behaviour are mapped from the hydrograph dynamics and tested in Hollingham (2026g). They are a lake-margin unit (C1 Lake Edge, 7 wells), an open-dune unit (C2 Dune, 26), a western unit on deeper sand (C3 Western Dune, 24) and a unit beneath the pine plantation on the elevated ridge flank (C4 Main Forest, 9) (Figure 4).

![](Pictures/NRG_02_17_membership_margin_map.jpg){width="15.84cm" height="12.494cm"}

**Figure 4.** Cluster membership by consensus margin, reference network (66 wells). Colour is the hydrogeological cluster. A well\'s margin is the share of year-block resamples in which it falls with its own cluster, less the share in which it falls with the nearest other cluster (Hollingham, 2026g, Section 3.2). Filled circles: members. Hollow circles: boundary wells (margin not significantly above zero, no more than 1.645 standard errors, or placed in their cluster by the resampling), named with their margin. Black rings: edge wells, within 50 m of the clearfell or the broadleaf restock.

## 4.3 Cluster mechanistic coefficients

The model was fitted to the mean hydrograph of each cluster\'s wells, over January 2010 -- February 2026 (Table 1). The Western Dune holds both open ground and forest, so it is fitted twice: its open wells (C3o) and its forest wells (C3f). Boundary wells are left out of every row. Every rate coefficient (β₁, β₂, β₃) is significant at p \< 0.001 in every row except the drainage coefficient at C4 Main Forest (p = 0.334), which the record does not identify.

**Table 1.** Cluster mechanistic characterization, January 2010 -- February 2026. β₁ = recharge sensitivity (mm rise per mm rainfall); β₂ = atmospheric draw (mm decline per mm PET); −β₃ = proportional drainage decay (the fraction of a departure from the cluster\'s own fitted base level recovered each month); LCSC = 100/β₁ (mm of rainfall per 100 mm of water-table rise); R² = one-step diagnostic fit. n is the number of cluster-level wells. Every coefficient shown is significant at p \< 0.001 except −β₃ at C4 Main Forest (p = 0.334).

  ---------------------------- --------- ------- ------- ------- ---------- -------
  Cluster                      n wells   β₁      β₂      −β₃     LCSC (%)   R²
  C1 Lake Edge                 6         3.791   3.089   0.360   26.377     0.817
  C2 Dune                      19        3.526   2.571   0.178   28.364     0.820
  C3o (Western Dune, open)     12        3.141   1.924   0.086   31.834     0.834
  C4 Main Forest               9         2.429   2.494   0.014   41.170     0.734
  C3f (Western Dune, forest)   5         2.352   1.290   0.081   42.519     0.774
  ---------------------------- --------- ------- ------- ------- ---------- -------

[]{#cluster-mechanistic-coefficients}Recharge sensitivity β₁ is highest at the Lake Edge (C1: 3.791), then the Dune (C2: 3.526) and the Western Dune\'s open wells (C3o: 3.141). The two forest groups are lower still (C4: 2.429; C3f: 2.352). Within the Western Dune the forest wells\' β₁ is 0.75 of the open wells\', on the same sand. A canopy that intercepts 24 % of the rain would give 0.76. As LCSC, 26--32 mm of rainfall raises the water table by 100 mm across the open dune, against 41--43 mm beneath the forest.

Atmospheric draw β₂ is highest at the Lake Edge (C1: 3.089), where the water table stands shallowest. The Dune (C2: 2.571) and the Main Forest (C4: 2.494) follow. The Western Dune is lowest, in the open (C3o: 1.924) and under forest (C3f: 1.290). The Western Dune\'s forest wells carry the same pine canopy as the Main Forest yet return about half its atmospheric draw, so the canopy alone does not set the contrast. Within the forest, β₂ follows elevation and water-table depth (Section 4.6).

The drainage decay −β₃ shows the strongest contrast of the three coefficients. It is highest at C1 (0.360), where rapid lateral exchange with Llyn Rhos-Ddu drives fast recovery. It falls to 0.178 at C2 and to 0.086 and 0.081 in the Western Dune, where the open and the forest wells do not differ. At C4 the fit returns 0.014, but the record does not identify it, so its rate is not identified. That it drains slowest is: every other group's β₃ exceeds the Main Forest's by more than the uncertainty of the difference, least at C3f (by 0.067, z = 2.8, p = 0.002; Script 30), and the record bounds the Main Forest's β₃ below 0.043 at 95 %, under every other group's estimate.

## []{#anchor-4}4.4 Water balance and apparent specific yield

The head-space water-balance decomposition (Table 2; Figure 5a) closes to within 0.6 % of total losses in every row. This closure is a property of the fit, not independent evidence: a model fitted to heads alone can be expected to close the mean balance (Hollingham, 2026c). It shows that the three terms are consistent with one another at the cluster mean without an unmeasured boundary term, not that each flux is confirmed. Recharge is highest at C1 (0.280 m/month) and lowest under the forest (0.174--0.180 m/month), and total losses track recharge closely in every row.

How the loss divides between drainage and atmospheric draw is not identified from heads alone (Hollingham, 2026c). It is quoted here from the SSM, which gives every coefficient. Under the SSM, drainage takes 40 % of the loss at C1, 46 % at C2, 55 % at C3o and 60 % at C3f. At C4 the SSM\'s drainage coefficient is not significant (p = 0.33), so its share there is not identified; Tables 2 and 3 give it by difference, marked †.

The open dune gives a check on the split that does not depend on the model. Over the window, rainfall must leave as evapotranspiration or as drainage, apart from the change in storage. Actual evapotranspiration cannot exceed PET. So the less the dune evaporates below PET, the more it must drain, and drainage cannot be less than rainfall minus PET, 217 mm/yr. The SSM\'s drainage lies above that floor at all three open groups (Table 3). Under the forest the floor is lower. Interception is evaporation too, so Pᵢ + AET is held to PET, except that a wet canopy can evaporate intercepted rain with heat drawn from the passing air (Stewart, 1977; van Dijk et al., 2015). The cap is set by Penman--Monteith PET, 669 mm/yr at RAF Valley, rather than by the Thornthwaite index that forces the model, because Thornthwaite understates winter demand (Section 4.1). Allowing wet-canopy evaporation above it, up to the interception of November to February, puts the forest\'s cap at 754 mm/yr and its drainage floor at 132 mm/yr. Hollingham (2026c) compares the SSM\'s split with a water balance that takes storage from outside the fit.

**Table 2.** Mean monthly head-space water balance (m/month), SSM, January 2010 -- February 2026. Identical climate forcing in every row (mean P ≈ 73.9 mm/month, mean PET ≈ 54.1 mm/month). Drainage is β₃ times the height above each cluster\'s fitted base level. The drainage/AET split is not identified from heads alone (Section 4.4). At C4, the SSM\'s β₃ is not significant (p = 0.33), so its drainage, and with it the total loss and the split (†), are taken by difference, recharge less atmospheric draw, and are not estimates of β₃; its residual is therefore zero by construction and is not shown.

  ---------------------------- ---------- ----------- ---------- ------------ ---------- -----------------
  Cluster                      Recharge   Atm. draw   Drainage   Total loss   Residual   Drain % / AET %
  C1 Lake Edge                 0.280      0.167       0.114      0.281        \<0.001    40 / 60
  C2 Dune                      0.261      0.139       0.120      0.259        +0.001     46 / 54
  C3o (Western Dune, open)     0.232      0.104       0.127      0.231        +0.001     55 / 45
  C4 Main Forest               0.180      0.135       0.045†     0.178        ---†       25 / 75†
  C3f (Western Dune, forest)   0.174      0.070       0.104      0.174        \<0.001    60 / 40
  ---------------------------- ---------- ----------- ---------- ------------ ---------- -----------------

The volumetric conversion (Table 3) places every row under the same 886 mm/yr of gross rainfall, the mean over the complete years from 2010. At the forest groups (C4 and C3f) canopy interception removes 213 mm/yr, and the balance beneath the canopy is struck on the throughfall that remains. Split by the SSM, drainage runs from 359 mm/yr at C1 to 488 mm/yr at C3o; at C4 it is not identified. Evapotranspiration after interception runs from 270 mm/yr at C3f to 528 mm/yr at C1. A forest\'s total evaporative loss is Pᵢ + AET. It is held to Penman--Monteith PET, 669 mm/yr, with the winter allowance: 754 mm/yr. At C4 the split taken by difference needs 719 mm/yr. That is above PET but inside the cap (0.95 of it), and in line with Corsican pine elsewhere in Britain, which evaporates about 1.2 times grass PET (Nisbet, 2005). It is a split the record permits, not one it identifies. In the Western Dune the total is 483 mm/yr under forest, against 399 mm/yr at the open wells on the same sand. The forest figure is the less secure of the two: the record fixes C3f\'s base level poorly (its intercept is not significant, p = 0.079). The split is least certain at C1, where the SSM and the recession ratio span 40--63 % drainage (Figure 5b), and most certain at C2 (46--48 %).

**Table 3.** Indicative annual volumetric water balance (mm/yr). P is the RAF Valley rainfall averaged over the complete years from 2010, the same in every row. Pᵢ = canopy interception (24 % of P; Freeman, 2008), at the forest groups only. It is evaporated from the wet canopy and taken off the rainfall before the split. P_net is the throughfall, P − Pᵢ. AET is the evaporative loss from the ground and the water table. The total evaporative loss, Pᵢ + AET, is held to Penman--Monteith PET (669 mm/yr); at the forest groups the cap is 754 mm/yr, which allows for wet-canopy evaporation in winter (Section 4.4). AET and drainage split P_net by the SSM\'s head-space ratio (Table 2), and Pᵢ + AET + drainage = P. Totals are computed before rounding and can differ by one from the sum of the rounded columns. Heads alone do not identify the split; Figure 5b shows its range, from the SSM to the recession ratio (Section 4.4). At C4, where the SSM does not identify β₃, the split (†) is taken by difference (Table 2).

  ---------------------------- ----- ----- ------- ------ ---------- ----------
  Cluster                      P     Pᵢ    P_net   AET    Pᵢ + AET   Drainage
  C1 Lake Edge                 886   0     886     528    528        359
  C2 Dune                      886   0     886     475    475        411
  C3o (Western Dune, open)     886   0     886     399    399        488
  C4 Main Forest               886   213   673     506†   719†       167†
  C3f (Western Dune, forest)   886   213   673     270    483        404
  ---------------------------- ----- ----- ------- ------ ---------- ----------

![](Pictures/10000000000005BE00000640EA9072DD.jpg){width="15.983cm" height="12.6342cm"}

**Figure 5.** Water-balance decomposition by cluster: (a) the mean monthly head-space balance under the SSM (recharge against atmospheric draw and drainage); (b) the indicative volumetric partition. In (b), the hatched band spans the AET/drainage split given by the SSM and by the ratio of winter to summer recession rates; it shows how far the split depends on the reading and is not a statistical confidence interval. Forest interception is drawn as its own loss: it is taken off the rainfall before the split and counts with AET against the evaporation cap (Section 4.4).

The WTF estimates of Sₐ (Table 4; Figure 6) test independently whether the cluster contrasts reflect storage or the surface. The open groups\' event-median Sₐ runs from 0.207 at C1 to 0.369 at C3o. Uncorrected, the Main Forest (0.339) already lies inside that range. The Western Dune\'s forest wells (0.364) lie just above it. Correcting the recharge term for canopy interception brings the two to 0.261 and 0.326, both inside the open range. In the open groups LCSC/100 is 0.27, 0.29 and 0.32, against event-median Sₐ of 0.21, 0.27 and 0.37: the two measures order the groups alike without being equal (Section 3.2).

The sharper test is within the Western Dune, where the open and the forest wells share one hydrogeological cluster. The event medians are capped at a plausible ceiling, which hides the contrast, so the uncapped medians are compared. Uncorrected, the forest wells give 0.63 against 0.46 in the open. Corrected at 24 %, they give 0.44. The two agree at an interception fraction of 0.22, close to the measured 0.24. The β₁ ratio of Section 4.3 gives the same reading.

The correction uses one literature fraction, not a fitted one. As a check, the forest groups\' event medians were re-evaluated over interception fractions from 0 to 0.40 (Section 3.6). C4 lies inside the open range for every fraction up to 0.34, including zero. C3f lies inside it at the measured 0.24 and at every fraction from 0.14 upward. The sweep therefore shows that the result does not depend on the value 0.24. It cannot measure the fraction, because C4 converges without any correction.

Across the open-dune wells, the per-well Sₐ values are well described by a planar trend (n = 48, R² = 0.618, residual standard deviation 0.031). Sₐ rises by 0.072 per kilometre along an azimuth of 234°, so storage increases steadily toward the south-west. Both components are significant (easting −0.058 per kilometre, northing −0.042 per kilometre, each p \< 0.001). The trend is fitted to the open-dune wells only, and the surface is not extrapolated beneath the forest.

The attenuated water-table response beneath the forest therefore reflects the canopy, not a different substrate. The C3f estimate is the least reliable in the network: uncorrected, 62 % of its qualifying months imply an Sₐ at or above the ceiling, so its capped median is constrained by the ceiling. All Sₐ medians are two to three times the literature specific yield of dune sand (0.08--0.12; Fetter, 2001), the values assumed in Table 4. They are apparent values, not a property of the sand, and are read as upper bounds (Healy and Cook, 2002; Scanlon et al., 2002).

**Table 4.** Apparent specific yield Sₐ by cluster, water-table-fluctuation method, January 2010 -- February 2026, beside the assumed specific yield Sy of the sand. Event-median Sₐ; forest groups reported uncorrected and interception-corrected.

  -------------------------- ------------ ------------------------- ---------------------------
  Cluster                    Sy assumed   Sₐ WTF median (uncorr.)   Sₐ WTF median (corrected)
  C1 Lake Edge               0.08         0.207                     ---
  C2 Dune                    0.12         0.254                     ---
  C3o Western Dune, open     0.12         0.369                     ---
  C4 Main Forest             0.12         0.339                     0.261
  C3f Western Dune, forest   0.12         0.364                     0.326
  -------------------------- ------------ ------------------------- ---------------------------

![](Pictures/NRG_18_wtf_03_sy_contour.jpg){width="16.055cm" height="13.215cm"}

**Figure 6.** Apparent specific yield Sₐ, water-table-fluctuation method, interpolated between the reference wells (Section 3.7). Each well\'s value is the median of its events, labelled beside it; forest wells are interception-corrected. Marker shape gives the cluster. Values change gradually across the network: neighbouring wells either side of a cluster margin differ about as much as neighbours within a cluster, so there is no step at the margins. The values are upper bounds from a lumped-parameter model, not calibrated aquifer properties.

## []{#anchor-5}4.5 Spatial coefficient structure and drainage timescales

Interpolating the per-well coefficients gives continuous surfaces (per-well ranges in Table 5; Figures 7--9) whose broad structure follows the cluster boundaries while keeping substantial variation within clusters. Recharge sensitivity β₁ is highest in the north-east around the Lake Edge wells (per-well up to 4.93) and falls across the open dune to its lowest values beneath the forest. Atmospheric draw β₂ peaks in the Main Forest and along the northern dune beside the ridge, and is lowest at the Western Dune\'s forest wells. The drainage coefficient β₃ has the strongest spatial contrast of any coefficient, from the fast-draining Lake Edge (per-well up to 0.415 per month) to the near-stagnant Main Forest. There, one ridge-flank well (CEH14) returns a fitted base above the ground surface, where the model does not capture the boundary condition.

**Table 5.** Per-well SSM coefficient ranges by cluster, cluster-level wells.

  ---------------------------- -------------- -------------- --------------
  Cluster                      β₁ range       β₂ range       β₃ range
  C1 Lake Edge                 3.229--4.929   2.408--3.455   0.265--0.415
  C2 Dune                      2.692--4.352   2.126--3.355   0.140--0.241
  C3o (Western Dune, open)     2.152--4.482   1.246--2.374   0.057--0.140
  C4 Main Forest               1.661--3.581   2.099--4.210   0.010--0.036
  C3f (Western Dune, forest)   1.743--2.565   1.025--1.820   0.055--0.127
  ---------------------------- -------------- -------------- --------------

![](Pictures/100000010000094B0000077E3B314DC1.png){width="14.774cm" height="11.9111cm"}

**Figure 7. **Spatial SSM coefficient atlas for the 66-well reference network, Newborough Warren: **β₁ recharge sensitivity **(mm water-table rise per mm rainfall). It is highest at the Lake Edge (C1, 3.2--4.9 mm/mm) and drops at the forest boundary, consistent with 24 % canopy interception. Per-well coefficients are interpolated piecewise-linearly (Delaunay) over a 2 m LiDAR DEM hillshade, with ridge and non-aquifer areas masked; well markers are coloured by cluster. (*LiDAR data: © NRW & OS)*

![](Pictures/1000000000000640000004BFE6E5DA1E.jpg){width="14.774cm" height="11.9115cm"}**Figure 8. **As Figure 7: ***β₂ atmospheric draw **(mm water-table decline per mm PET). It is highest in the Main Forest (C4, 2.1--4.2 mm/mm) and lowest at the Western Dune\'s forest wells (C3f, 1.0--1.8).*

![](Pictures/1000000000000640000004B4D7FF729F.jpg){width="16.332cm" height="13.2187cm"}**Figure 9. **As Figure 7: ***β₃ drainage coefficient** (% of a departure from the fitted base level recovered per month, logarithmic scale). The Lake Edge drains fastest (C1, 27--41 % per month; mean 34 %). The Western Dune is slower, alike in the open and under forest (means 9.4 and 9.5 % per month). The Main Forest is slower still, but the record does not identify drainage there (C4, no well above 3.6 % per month). CEH14, whose fitted base lies above the ground surface, sits at the ridge flank.*

The spatial pattern of drainage follows the clusters (Figure 9). The eastern open dune recovers fastest, the Western Dune is intermediate, and the Main Forest is slowest of all, though how slowly it drains is not measured (Section 4.3). The Western Dune\'s forest wells drain like its open wells, not like the Main Forest, though they share the pine canopy. The drainage coefficient therefore follows the substrate and elevation, not the cover.

The drainage coefficient sets how fast a departure from a well\'s own level decays. Figure 10 maps the mean-reversion time across the network, without the model: the number of months over which a departure decays to about a third of its size. The timescale is a property of the record, not a recession towards a physical floor, and the record returns it without the model. Take each month's level less the mean for its calendar month and treat it as a first-order autoregressive process with lag-1 autocorrelation ρ₁: anomalies then decay with the e-folding time −1/ln ρ₁ (Delworth and Manabe, 1988), the persistence measure used for groundwater drought (Bloomfield and Marchant, 2013). The model-free median is 5.4 months, against the SSM's 6.4; 5.2 with a linear trend removed and 6.2 with ρ₁ corrected for reading error. On the open dune, model-free against the SSM, the two are 4.5 and 5.4 months, and at the Western Dune's forest wells 7.9 and 10.1. A short time also predicts that spring levels in successive years are close to independent: the drainage term implies a lag-1 autocorrelation of spring level of (1 − β₃)¹², 0.15 at the median well, and the record gives −0.11. It is not a bound on amplitude: over a summer, drainage removes only a small part of a winter excess even where the timescale is short, and the much larger seasonal fall is set by evapotranspiration (the β₂ term). In the Main Forest the drainage coefficient is not identified, either for the cluster or at 7 of its wells, so the SSM sets only a lower bound on their times, 15--20 months. Without the model, the Main Forest's time is 15.6 months (Figure 10).

![](Pictures/100000010000075D0000061E2DE81B46.png){width="15.871cm" height="12.8435cm"}**Figure 10.** Mean-reversion time without the model (months, log scale) across the reference network, on each well\'s record from January 2010: the e-folding time −1/ln ρ₁ of the calendar-month anomaly, at the 66 wells where 0 \< ρ₁ \< 1; median 4.5 months on the open dune and 15.6 months in the Main Forest.

## 4.6 Substrate control within the forested zone

Within the forested zone the per-well coefficients span much of the site-wide range, and regression against elevation, distance from the ridge and easting identifies the underlying control (Table 6). Elevation dominates atmospheric draw β₂ (r = 0.964, p \< 0.001; R² = 0.929): wells higher on the ridge return systematically higher β₂. Drainage β₃ falls with elevation (r = −0.818, p \< 0.001). Both also vary with easting (β₂: r = 0.705, p = 0.005; β₃: r = −0.561, p = 0.037), though less strongly than with elevation. Distance from the ridge carries the same signal, correlating with both coefficients, but adds almost nothing to either regression once elevation is included (marginal R² gain 0.005 for β₂ and 0.001 for β₃), so elevation is the predictor these data support. Recharge β₁ has no significant relationship with elevation (p = 0.63), distance from the ridge (r = −0.435, p = 0.12) or easting (r = 0.479, p = 0.083).

β₂ does vary substantially between the groups (Table 1), but the contrast is set by substrate, water-table depth and topographic position rather than by canopy maturation. The cleanest evidence lies within the plantation, between the Main Forest wells (C4) and the forest wells of the Western Dune (C3f): a 2-fold difference in atmospheric draw under one canopy. The two sets do not overlap on β₂ --- C4 at 2.10--4.21, C3f at 1.03--1.82 --- or on elevation (means 10.6 m and 5.6 m; p = 0.0001). This matches the step from the elevated ridge flank, with its deeper water table and unsaturated zone, to the low coastal fringe, where the water table is shallower. The canopy is not uniform. Its density was measured at each forest well from the dated aerial imagery, as a canopy texture index (0 for the texture of open ground, 1 for that of mature conifer; values above 1 occur where understorey adds to the canopy\'s texture) in a 30 m disc around the well, on the frames before the 2017 felling. Across the fourteen wells the index ranges from 0.15 to 1.47, yet it is not significantly related to β₂ (r = 0.26, p = 0.37) or to elevation (r = 0.25, p = 0.39), while β₂ follows elevation (partial r = 0.989 given the canopy index). Holding elevation constant, canopy adds nothing (partial r = 0.08, p = 0.80), and the result is the same with 20 m and 50 m discs. The two sets do not differ in canopy (medians 0.99 and 0.82). The contrast therefore tracks elevation and water-table depth rather than canopy. C3f is not a cluster the partition found: it is the forest part of the Western Dune, set by the plantation boundary (Hollingham, 2026g, Section 3.2), and the clustering places its wells with the open dune around them. The subsurface beneath the plantation is not cored; on the topographic and coefficient evidence the difference between the two sets is best read as one of substrate and elevation, not of canopy.

**Table 6.** Within-forest spatial predictors of per-well SSM coefficients: the nine Main Forest wells and the five cluster-level forest wells of the Western Dune (n = 14). Pearson r (p).

  -------------- ------------------ ------------------ ----------------
  β₁ recharge    0.142 (0.627)      −0.435 (0.120)     0.479 (0.083)
  β₂ atm. draw   0.964 (\<0.001)    −0.860 (\<0.001)   0.705 (0.005)
  β₃ drainage    −0.818 (\<0.001)   0.743 (0.002)      −0.561 (0.037)
  -------------- ------------------ ------------------ ----------------

## 4.7 Mean water-table surface and flow field

The water table is a single mound, highest beside the bedrock ridge (mean head 13.32 m AOD at CEH14). It falls to the coastal head along Caernarfon Bay and to the river and lake levels inland (Figure 11). Left out one at a time, the wells are predicted with a median absolute error of 0.14 m in the mean state and almost no bias (−0.006 m). Flow runs outward from the high point. It runs south and south-west to Caernarfon Bay across the west and centre, north towards Llyn Rhos-Ddu from the slacks beside the lake, and east and south-east to the Afon Braint. The pattern barely changes with the state of the aquifer. The median gradient is 0.0071 in the wet state and 0.0062 in the dry, and the median flow direction at the slacks turns 4.6° between the two.

![](Pictures/10000000000006400000045FEDE74D3A.jpg){width="16.08cm" height="14.2656cm"}

**Figure 11.** The water table kriged from the dipwells in (a) the wet state (wettest tenth of months), (b) the mean state and (c) the dry state (driest tenth), with 1 m contours (m OD). Arrows show the negative head gradient, one per 100 m square, sized and coloured by the gradient; arrows more than 500 m from a dipwell are faint, because there the boundaries rather than the wells set them. (d) The change in flow direction from wet to dry. Background: LiDAR hillshade (© NRW & OS).

## []{#anchor-6}4.8 Water-balance residual at the wells

The water-balance residual is modelled losses minus modelled recharge at each well, calculated from the fitted coefficients. It closes tightly and has a small systematic negative offset. Its magnitude carries no spatial structure, but its sign tilts east--west (Figure 12). Residuals span −0.0114 to +0.0214 m/month about a median of −0.0049 m/month. Of the 65 reference wells carrying a residual, 61 lie inside ±0.01 m/month and 49 are negative; CEH14 has no SSM residual (implied base above ground). The group medians are negative in the east and centre: −0.0063 m/month at C2 Dune, −0.0055 at C4 Main Forest and −0.0035 at C1 Lake Edge. In the Western Dune they are close to zero in the open (−0.0008) and positive under forest (+0.0028). Residual magnitude is uncorrelated with position on either axis (Spearman ρ = 0.11 against Easting, p = 0.40; ρ = −0.12 against Northing, p = 0.35). The signed residual falls eastward (ρ = −0.37 against Easting, p = 0.002) but not with Northing (ρ = −0.09, p = 0.48).

Residuals exceed +0.02 m/month at 1 well, NW3 (+0.0214) in C2 Dune, and 16 of the 65 are positive. The next largest are CEH4 (+0.0117) and NW6 (+0.0102), both open wells of C3 Western Dune. All three lie in the open dune, not at the ridge. No C4 Main Forest well is positive. The largest negative residuals fall at the lake-edge wells CEH25 (−0.0114 m/month) and CEH27 (−0.0095 m/month), both in C1 Lake Edge. Two independent diagnostic tests on the monthly SSM residual returned null results: a cross-correlation lag test for distance-dependent transport from the ridge, and a seasonal climatology test for unmodelled summer evaporative demand. No unmodelled flux is required to close the balance at any cluster.

![](Pictures/100000010000074E000004D901E520C9.png){width="16.177cm" height="10.6318cm"}

**Figure 12.** SSM water-balance residual at the 65 reference wells carrying one (CEH14 has no SSM residual). Positive (red) indicates modelled losses exceeding modelled recharge; negative (blue) indicates over-prediction. The residual closes tightly across the network, with a small systematic negative offset: 61 of 65 wells lie within ±0.01 m/month and 49 are negative. One well exceeds +0.02 m/month, NW3 (+0.0214 m/month). Rainfall is gross, and climate means are taken over the same period as the mean heads. Residuals are shown at the wells alone: no interpolation between wells predicts a withheld well\'s residual appreciably better than the network mean, so no surface is drawn. The residual is a diagnostic of a lumped-parameter model, not the output of a calibrated continuous-flow simulation.

## 4.9 Change in the mean spring level and the summer minimum since 2010

The summer minimum of a year is the lowest monthly level from June to September; the spring level is the mean spring level (MSL) of van Willegen et al. (2025): the mean of the three spring readings, taken at the turns of February and March, March and April, and April and May, which close February, March and April. Each summer minimum is paired with the spring that precedes it, and each well\'s two series are fitted with a straight line over 2010--2025. A well enters when both are valid in at least 14 of the 16 years (49 wells); a group\'s row uses its cluster-level wells (Table 7).

Since 2010 neither the spring level nor the summer minimum has a trend that outlasts the ends of the window. Over 2010--2025 the median trend of the summer minimum across the 49 wells is −1.0 mm/yr and that of the spring level +15.3 mm/yr. But the window opens on the dry spring of 2012 and closes on the wet spring of 2024. Without those two years both fall, the spring level by 8.2 mm/yr and the summer minimum by 9.4 mm/yr, and the fall is significant at no more than 2 of the 49 wells. The two move together. The network's median summer minimum has stayed between −1.29 and −0.83 m in every year, and the spring level between −0.97 and +0.01 m. The gap between a spring and the summer that follows it appears to widen over the whole window (+15.3 mm/yr, at all 49 wells). Without 2012 and 2024 it widens at 28 of the 49 (+1.1 mm/yr), no more than chance. Only at C1 Lake Edge does a widening outlast the end years (+7.2 mm/yr, at all 5 of its wells).

The record before 2010 is thinner. At the 17 wells read from 2005, the summer minimum fell over 2005--2025 by 14.4 mm/yr while the spring level did not (+0.2 mm/yr). That fall is a step, not a trend: the 2010--2025 mean lies below the 2005--2009 mean by 0.32 m for the summer minimum and by 0.24 m for the spring level, so the gap between them grew by only 0.08 m.

The fall was not uniform across the site. At the 21 wells with a spring level in both blocks, the mean spring level of 2010--2025 lies below that of 2006--2009 by a median of 0.26 m. The fall is largest in the south-west and smallest in the north-east (Figure 13): 0.34 m at the wells nearer the shore than 1087 m and 0.12 m at those farther away, and the three C1 Lake Edge wells did not fall. It follows easting more closely than distance from the shore (Spearman ρ = 0.87 against 0.76; R² = 0.78 against 0.62, and 0.84 with both), so the gradient runs towards the south-western frontage rather than towards the shore as a whole. The 17 long-record wells show the same gradient, in the spring level (ρ = 0.78) and in the summer minimum (ρ = 0.67).

Year by year, the fall is a drop into the drought of 2012 (Figure 6a) and an incomplete return from it (Figure 14). Both halves fell, by a median of 1.00 m nearer the shore and 0.69 m farther from it by the spring of 2012. After 2012 the farther wells returned to their 2006--2009 level, and since then they have stood a median 0.07 m below it; the nearer wells stand 0.26 m below it. The nearer wells have not stayed low: in the 7 springs after wet winters they stand 0.12 m below their 2006--2009 level and the farther wells 0.02 m, but in the 6 springs after drier winters they fall to 0.47 m below it, against 0.16 m inland. The wells near the south-western shore respond more strongly to winter rainfall than those inland (0.29 against 0.18 m per 100 mm of winter effective rainfall), and it is in dry years that the difference shows.

Winter by winter, the fall came in one winter, and not at the lake (Figure 15). Against each well\'s mean winter peak of 2006/07--2008/09, the peak of 2008/09 was unchanged across the 29 wells read then (median +0.01 m). In 2009/10 the wells of the west fell short: the Main Forest by a median of 0.54 m, the Western Dune\'s forest wells by 0.45 m and its open wells by 0.29 m. The Lake Edge wells stood within 0.03 m of their mean, and the shortfall grew with distance from the lake (Spearman ρ = −0.37, p = 0.045). That winter was the wettest of the period, with 401 mm of October--March P − PET against a mean of 315 mm in the three winters before. The Lake Edge wells fell only in the drier winters that followed, by a median of 0.25 m in 2010/11. Nor did the fall move outward from the lake as a dated step. Fitted with a single break between July 2008 and June 2010 at each of the 27 wells read through 2007--2011 (Script 26d), the month of the step does not follow distance from the lake (Spearman ρ = +0.20, p = 0.32; Figure 16). On the 15 wells whose largest break over the whole record falls in 2009 (Script 25) it did (ρ = +0.80), but that order does not hold on every well read.

The fall centres on the rock ridge and the plantation that covers its south-western end (Script 26d). The ridge is taken as the ground above 20 m on the LiDAR elevation model (356 ha). Part of it drains to Llyn Rhos Ddu: the lake\'s surface catchment, traced on the Welsh Government LiDAR of 2020--22, is 122 ha and takes 44 ha of the ridge, and the two Lake Edge wells nearest the ridge, CEH5 and CEH6, lie inside it. Against distance from the rest of the ridge the 2009/10 shortfall grows towards it (Spearman ρ = +0.61, p \< 0.001), as it grows towards the plantation edge (ρ = +0.71). The two distances move together across these wells (ρ = +0.89). With the plantation edge held fixed the ridge adds nothing (partial ρ = −0.08, p = 0.68); with the ridge held fixed the plantation edge keeps a little (partial ρ = +0.48, p = 0.008). The record does not separate the ridge from the forest above it. What sets the wells apart is how fast each drained before the fall: the drainage coefficient β₃ (Section 3.2), fitted on the record from 2005 to June 2009 (25 wells, 25--51 months each), ranks the wells as the 2009/10 shortfall does (ρ = +0.83, p = 0.002 allowing for the spatial autocorrelation of both maps, on an effective 10 wells; ρ = +0.40 within the clusters, p = 0.05), and the slowest, NW10, CEH2, CEH14 and CEH13 in the Main Forest, fell furthest. At NW10, CEH2 and CEH14 the record before the fall is too short to resolve drainage that slow: β₃ is held at the model's lower bound and given no standard error, a limit, not a measurement. They rank slowest whatever their true values, so ρ is +0.82 to +0.83 in any order among them, and +0.78 without them. The record gives the same ranking without the model. The lag-1 autocorrelation ρ₁ of each well's calendar-month anomaly over the same years, the model-free measure of Section 4.5, agrees with pre-fall β₃ (ρ = −0.93; a high ρ₁ is slow drainage), and ranks the 25 wells as the 2009/10 shortfall does (ρ = −0.83, p = 0.006 on an effective 9 wells; ρ = −0.46 within the clusters, p = 0.02). That is the shortfall as a whole. It does not rank the part of the fall that Hollingham (2026f) finds the wells' own drainage cannot hold up: against that excess the correlation is weaker and does not survive the spatial autocorrelation (ρ = +0.46, p = 0.22, 23 wells; −0.05 within the clusters). β₃ keeps that link with the plantation edge held fixed (partial ρ = +0.70, p = 0.001), while the plantation edge adds little once β₃ is known (partial ρ = +0.36, p = 0.11; both p allowing for spatial autocorrelation): the slow drainage that Figure 9 maps after the fall was there before it.

![](Pictures/NRG_26d_fall_2005_09_map.jpg){width="16.177cm" height="13.002cm"}

**Figure 13.** Change in the mean spring level, the mean of 2010--2025 minus the mean of 2006--2009, at the 21 wells with springs in both blocks, interpolated linearly between the wells; negative is a fall. Marker shape gives the cluster; grey markers are extended-network wells. Section 5.5 weighs the forest as a cause. Background: LiDAR hillshade (© NRW & OS).

![](Pictures/NRG_26d_fall_2005_09_timeline.jpg){width="16.177cm" height="10.090cm"}

**Figure 14.** The spring level of each of the 21 wells of Figure 13, as its departure from the well\'s own 2006--2009 mean (shaded), coloured by distance from the shore; bold lines are the medians of the nearer and the farther half (split at 1087 m). The dotted line marks the lowest spring, 2012.

![](Pictures/NRG_26d_fall_winter_shortfall_map.jpg){width="16.177cm" height="10.707cm"}

**Figure 15.** The fall winter by winter: each well\'s winter peak (its highest level from December to April) against its own mean peak of 2006/07--2008/09, for the winters 2008/09 to 2011/12, at every well read in those winters, interpolated linearly between the wells. The panel title gives the winter\'s October--March P − PET; marker shape gives the group. Each panel is a surface; the surfaces predict a withheld well better than the network mean (in 2009/10 0.07 m against 0.24 m) except in 2008/09, when nothing changed, which is drawn for comparison (Section 3.7). In 2011/12 6 wells (NW3, NW7, NW10, CEH2, CEH13 and CEH14) were found dry, the water table below the pipe, and their peak is shown as an upper bound (▼, ≤); NW6 and CEH7 were not read that winter (×). A dry well enters the surface by its bound; where the surface rests on one it is hatched, and the fall there is at least as deep as drawn. The Section 3.7 test uses the wells read. Background: LiDAR hillshade (© NRW & OS).

![](Pictures/NRG_26d_fall_2009_step_map.jpg){width="16.177cm" height="12.820cm"}

**Figure 16.** The month of a single fitted break, July 2008 -- June 2010, at each well read through 2007--2011 that steps down (colour, interpolated linearly between those wells, with two-monthly contours; labels give the month and size), and the wells that do not (hollow). The surface predicts a withheld well\'s month to 2.0 months, against 3.7 for the mean. The month does not follow distance from the lake (Section 4.9).

**Table 7.** Trend in the spring level, the summer minimum that follows it and the gap between them (median per-well OLS slope, mm/yr; positive = rising). The first three trend columns are over 2010--2025; the last three leave out the end years 2012 and 2024. Wells with both valid in at least 14 of the 16 years; group rows use cluster-level wells, so they sum to fewer than the network's 49.

  -------------------------- ------- -------- ------------- ------- -------- ------------- ------
  Group                      Wells   Spring   Summer min.   Gap     Spring   Summer min.   Gap
  C1 Lake Edge               5       +13.4    −7.9          +21.3   +1.7     −5.8          +7.2
  C2 Dune                    16      +15.6    −0.8          +15.1   −3.4     −6.5          −0.7
  C3o Western Dune, open     7       +13.8    −0.6          +14.3   −14.0    −10.0         +1.6
  C4 Main Forest             6       +28.8    +15.0         +12.6   −3.0     −7.5          +2.8
  C3f Western Dune, forest   4       +6.7     −2.2          +8.9    −12.9    −12.9         +0.2
  Network                    49      +15.3    −1.0          +15.3   −8.2     −9.4          +1.1
  -------------------------- ------- -------- ------------- ------- -------- ------------- ------

# 5. Discussion

## 5.1 Geology, land cover and the cluster structure

The mechanistic coefficients recover this divide, and they resolve a gradient through the open dune rather than a simple binary. At one extreme, C1 Lake Edge has the highest recharge sensitivity in the network (β₁ = 3.791), the largest drainage coefficient (β₃ = 0.360) and the shortest mean-reversion time under the SSM (2.0 months). It is a fill-and-drain regime, in which a shallow base promotes rapid exchange with Llyn Rhos-Ddu. C2 Dune is the largest cluster (26 wells) and the open-dune archetype. Its recharge sensitivity is still high (β₁ = 3.526), but its drainage coefficient is half that of C1 (β₃ = 0.178) and its mean-reversion time under the SSM longer (4.5 months): open dune without a direct lake connection. The open wells of C3 Western Dune (C3o) are the buffered end. Their recharge sensitivity is the lowest of the open groups (β₁ = 3.141), their drainage coefficient the smallest (β₃ = 0.086) and their mean-reversion time under the SSM the longest (9.4 months).

A slow rate in deep sand does not mean that deep sand drains poorly. β₃ is the fraction of the water table\'s height above its base level that drains each month. It is not a permeability. At the Lake Edge the fitted base lies 0.7 m below ground, and the water table stands on average 0.29 m above it, so a fast rate acts on a small head. In the Western Dune the base lies 2.2 m down and the water table stands 1.43 m above it. The volume drained runs the opposite way to the rate: 359 mm/yr at C1, 411 at C2 and 488 at C3o (Table 3). The deep sand passes the most water to drainage and releases it slowly, because it holds more in store. The thin sand over till and clay fills and spills quickly.

The forest wells differ from the open ground around them in recharge, not in drainage. In the Western Dune the forest wells (C3f) drain at the same rate as the open wells (β₃ = 0.081 against 0.086), and their recharge sensitivity is three-quarters of the open wells\' (β₁ = 2.352). C4 Main Forest is the cluster nearest the rock ridge, whose metamorphic bedrock outcrop forms its northern margin. Its drainage coefficient is not distinguishable from zero (p = 0.33), so the record does not quantify its drainage. Its atmospheric draw is revisited in Section 5.2, and the ridge in Section 5.4.

The simplest mechanism consistent with the surface geology, though not directly observed here, is a single dipping base. An estuarine-clay base crops out on the higher eastern and southern ground, where a thin overlying sand column produces the flashy C2 response. It dips beneath the surface toward Caernarfon Bay, where a thickening sand column buffers the C3 response. This would make C2 and C3 one dipping system rather than two substrate blocks. That base is unlikely to be smooth. On the Caernarfon Bay foreshore beside the western dunes, four elongated ridges mapped from aerial imagery run north-east to south-west, the form and grain of the Irish Sea till drumlins of southern Anglesey (Hart, 1995). The sand column probably thickens and thins along that grain, so a single dipping base is at best its average shape. The partition is consistent with one system: the boundary between C2 and C3 is the least secure in the network, and wells cross it when the record is read in halves (Hollingham, 2026g, Section 4.4).

The gradient within C3 is consistent with this. Across the 17 C3 wells that carry a coastal distance, recharge sensitivity β₁ rises inland (r = +0.84, p \< 0.001). The drainage coefficient shows no gradient (r = +0.19, p = 0.46). Sₐ falls inland, from 0.40 at the south-western margin (CEH21) to 0.18 at the north-east (NW11; r = −0.84, p \< 0.001). The 17 wells include forest and boundary wells, and the low end, NW11, is a forest well at a land-cover edge whose Sₐ is interception-corrected. The response therefore becomes more buffered toward the coast, the opposite of the flashier response a discharge boundary alone would produce. Because β₁ varies inversely with Sₐ (Section 3.2), one control accounts for both gradients: a south-westward rise in the apparent specific yield, the direction in which a dipping base would thicken the sand column. Coastal proximity, the plantation margin and the inferred clay dip all run along the same south-western axis, however, so the gradient supports the transitional reading without isolating the clay dip as its cause. Testing it directly would need a cored or geophysical transect (Section 5.6). The coastal-retreat reach mapped in Hollingham (2026f) takes in most of the C3 wells, while the C2 wells lie beyond it. The inland reach of the plantation\'s drawdown is estimated in Hollingham (2026b).

## []{#anchor-7}5.2 Substrate versus surface control: interpreting the coefficients

[]{#anchor-8}The plantation stands on two kinds of ground under one Corsican pine canopy. The clustering, which is not told where the trees are, separates one of them: the wells on the ridge flank form C4 Main Forest. The forest wells of the coastal plain fall into C3 Western Dune with the open wells around them, and are told apart as C3f only by their land cover (Hollingham, 2026g, Section 3.2). Resolving why is central to interpreting what the SSM coefficients measure.

Within the forest zone, elevation alone explains 93% of the variance in atmospheric draw (β₂ against elevation, r = 0.964). The Main Forest wells and the coastal forest wells do not overlap on this axis or on mean elevation (10.6 m against 5.6 m). C4, on the elevated ridge flank, drains slowly. We put that to the rock ridge, not to the thickness of the sand: the bedrock crops out at the cluster\'s northern margin, and ridges of it beneath the plantation would slow the drainage of groundwater. They do not cut the cluster off: in 2009 the Main Forest wells fell at least as far as the open Western Dune, and in step with it (Section 4.9). The water table there stands deeper below the ground, under a thicker unsaturated zone, and we interpret that deeper profile as permitting stronger atmospheric draw. The coastal forest wells, on the plain away from the ridge, have a shallower water table and drain faster.

Independent measurements at this site support that interpretation. Freeman (2008) recorded the water table beneath the Newborough plantation approximately 1.07 m below the open Warren (ANOVA p \< 0.001), with mean volumetric soil moisture there roughly half the open-dune value. She attributed the moisture contrast to the loss of capillary contact between the upper soil layers and the water table where the water table is deeper. The forest zone therefore carries an unsaturated zone that is both thicker and drier, consistent with the coefficient contrast we recover.

The substrate explanation is more secure for one cluster than the other. For C4, the ridge bedrock crops out within the forest, so the rock beneath the cluster is known; its depth and extent beneath C4 are not, without coring. The impeded drainage there is consistent with a shallow, irregular bedrock base close beneath the wells, its ridges slowing the flow, an inference supported by the nearby outcropping ridge, and the storage evidence within the plantation supports it directly. Across the sixteen forested wells, Sₐ falls with elevation (r = −0.91, p \< 0.001) and rises with distance from the ridge (r = +0.88, p \< 0.001): the pattern expected where a shallowing bedrock base thins the drainable sand column toward the outcrop. The relationship survives excluding the two anomalous ridge-flank wells (r = +0.88 against ridge distance with both removed). It is present in the uncorrected estimates as well as the corrected ones (r = +0.74, p = 0.001), so it is not an artefact of the canopy correction. Five of the sixteen stand at a land-cover edge (Hollingham, 2026g, Section 3.2); they are kept here because the comparison is among forest wells, not between forest and open ground. For the forest wells of C3, the proposed more-uniform, deeper coastal sand is the weaker inference, resting on the coefficients and topography alone.

On that basis the Main Forest is set apart by its position and its substrate, not by its canopy. The same canopy stands over the coastal forest wells, and they behave as Western Dune wells. Nor is the Main Forest the Dune under trees. All 9 of its wells lie nearer the Western Dune than the Dune, and its mean hydrograph follows the Western Dune\'s (r = 0.90) more closely than the Dune\'s (r = 0.78). Trees lower recharge and leave drainage as it was, as the Western Dune\'s forest wells show, but the Main Forest drains more slowly than the Dune (by 0.164 in β₃, z = 6.5), though its own rate is not identified. One caution applies. C4 is forest throughout, so on these data its hydrogeology and its canopy cannot be separated within the cluster; the comparison rests on five coastal forest wells.

This finding guards against a misreading of the cluster contrasts. The forest groups carry the highest LCSC values in the network (41 and 43, against 27 to 32 in the open), which might be read as low aquifer drainability. But LCSC, like Sₐ, is an apparent quantity: it comes from the fitted β₁, which absorbs canopy interception as well as the true storage response.

The Western Dune tests this directly, because it holds both covers on one hydrogeology. Uncorrected, its forest wells give an Sₐ of 0.364, just above the open-dune range (0.207 to 0.369). Corrected for an interception of 24%, they give 0.326, inside it. Their recharge sensitivity is 0.75 of the open wells\', close to the 0.76 that interception alone would give. C4\'s estimate does not test the correction: it lies inside the open-dune range before it (0.339) and after it (0.261). The interpolated Sₐ surface shows no discontinuity at the cluster margins.

The apparent specific yield inferred from the water-table response therefore varies smoothly across the site, with no step at the cluster margins. This is consistent with, though on these data not proof of, a well-mixed aeolian depositional history. The forest wells\' distinctive coefficients derive largely from a surface boundary condition, canopy interception, rather than from a different subsurface architecture. The correction rests on a single interception rate measured at this site (Freeman, 2008).

A form in which atmospheric draw weakens as the water table deepens was tested and not adopted (Section 3.2); β₂ is a depth-averaged coefficient. Lateral-drainage geometry contributes to the within-forest β₂ variation alongside substrate, but topographic position and substrate, not canopy, remain the dominant control on the contrast between the Main Forest and the coastal forest wells. These comparisons, within and across clusters, rest on the ordering of β₂ rather than on its absolute magnitude: the fitted β₂ values are OLS estimates biased somewhat high in absolute terms, reliable as rankings rather than as quantitative atmospheric-draw rates.

## 5.3 Recharge, loss and the water balance

[]{#recharge-loss-and-the-water-balance}Decomposed under identical climate forcing, the clusters differ markedly in recharge sensitivity, and the decomposition closes the mean balance to within 0.6% of total losses at every group. How the loss divides is less certain. Under the SSM drainage takes the larger share in the Western Dune (55% at C3o and 60% at C3f), and atmospheric draw at C1 and C2 (60% and 54%). C1\'s drainage coefficient, β₃, is nonetheless the largest in the network. This is not a contradiction. β₃ is not a hydraulic conductivity: it is the fraction of the head above the base level that drains in a month, and C1\'s water table stands only 0.29 m above its fitted base, against 0.68 m at C2 and 1.43 m at C3o. A large coefficient on a small head gives C1 the smallest drainage flux of the open groups (0.114 m/month, against 0.120 and 0.127). The same shallow water table, on average 0.39 m below ground, gives C1 the largest atmospheric draw (0.167 m/month). The drainage coefficient is significant at four of the five groups. At C4 it is not (p = 0.33), so the SSM does not identify the Main Forest\'s drainage, or its share of the loss, on this record.

A water balance reads the split with the storage coefficient taken from outside the fit. Rainfall less potential evapotranspiration is a monthly surplus; the change in storage is the water-table change multiplied by the well's apparent specific yield Sₐ (Section 4.4), fixed before the fit; and what the surplus does not account for is taken as drainage and regressed on the previous month's head (Figure 17). Over 66 wells the balance books between 0.75 and 1.03 of potential evapotranspiration as actual, between the 10th and 90th percentile wells (Figure 18), and puts drainage at 29% of the annual loss at the median well; with the two Sₐ estimates of a winter-only fit, which lie mostly below the fluctuation method's, at 34--55%. These are two water-balance estimates, not an interval around 29%.

![](Pictures/NRG_p1_55_02_drainage_law.png){width="16.500cm" height="6.233cm"}

**Figure 17.** The residual drainage law. Left: each reference well's drainage rate k above its threshold against the threshold depth h₀, by cluster; filled where the threshold form is adopted. Right: the fraction of each cluster's wells at which the threshold form beats the straight line by more than 2 in BIC.

![](Pictures/NRG_p1_55_05_et_vs_pet.png){width="12.000cm" height="7.846cm"}

**Figure 18.** Evapotranspiration inferred from the winter drainage law, as a fraction of potential evapotranspiration: each well's summer fraction against its annual, by cluster. Line: 1:1.

The suppression of recharge beneath the canopy has two components. Interception removes a fraction of rainfall at the crown. In addition, the profile beneath the canopy is measurably drier, so a larger storage deficit must be filled before the remainder reaches the water table; Freeman (2008) recorded roughly half the open-dune volumetric soil moisture beneath the plantation. Her felled clearing plot had a mean depth to the water table that did not differ significantly from the open Warren\'s (0.60 against 0.64 m, with 1.70 m beneath the forest; one dipwell in each plot, autumn 2007), which indicates that the second component is a consequence of the canopy rather than an independent property of the forest zone.

Two cautions apply to the coefficients. First, the model is fitted to heads alone, and its intercept absorbs any constant offset, so in an open-boundary system the recharge coefficient can absorb unmeasured boundary fluxes (Young, 2011; Knotters and van Walsum, 1997). β₁·P should not be read as a direct measure of local precipitation reaching the water table. Beneath the canopy this matters at once: β₁ is fitted on gross rainfall, so it absorbs interception. This is why interception is treated explicitly at the forest groups, C4 and C3f (Section 3.4). Second, the atmospheric-draw coefficient is an effective parameter. Thornthwaite PET is an energy-based demand index and, unlike Penman--Monteith, does not define a reference surface. β₂ therefore folds transpiration, evaporation from the ground, storage and depth coupling into a single scaling between atmospheric demand and water-table response. It does not carry interception, which the fit takes in β₁, and a formal crop-coefficient decomposition does not apply. Both cautions are consistent with the substrate interpretation above: the coefficients are diagnostic of behaviour, and their physical decomposition requires the independent Sₐ and depth-coupling evidence assembled here.

## 5.4 Boundary conditions and the water-balance residual field

[]{#anchor-9}The water-balance residual is the model\'s detector of cross-boundary input: where measured rainfall cannot account for the observed level, it turns positive. It is modelled losses minus modelled recharge at each well, from the fitted coefficients, and the near-closure of the balance at the cluster mean also holds in space. It lies within ±0.01 m/month at 61 of the 65 reference wells carrying a residual. Its magnitude carries no gradient across the site, and its sign falls only weakly eastward. Its group medians span −0.006 to +0.003 m/month. One well, NW3 in the open dune, carries a positive residual above +0.02 m/month. The 16 positive residuals are largest in the open dune (NW3, CEH4, NW6) rather than at the ridge, and no C4 Main Forest well is positive. The largest negative residuals fall at the lake edge (CEH25, CEH27). On this evidence, no ridge-derived lateral input is required to close the balance, and the residual field provides no positive support for one.

Two further, independent diagnostics constrain what the record could have detected had such an input been present, and both returned null results: a cross-correlation lag analysis for distance-dependent transport from the ridge, and a seasonal climatology analysis for unmodelled summer evaporative demand. The cross-correlation null is itself qualified by sampling frequency. Monthly observations are an order of magnitude coarser than the days-to-weeks transit times expected for fracture-flow input from a metamorphic bedrock ridge, so a real ridge-derived lag could be invisible at this resolution. The null result bears on what the present record can resolve, not on whether the mechanism is operative.

The seasonal phase of the residual narrows the field further. The residual peaks in winter and early spring at the great majority of wells, and at none in summer. That is inconsistent with an error in the evaporative terms: systematically underestimated summer PET, or any under-resolved summer evaporative demand. Either would peak in summer, when those fluxes are active. An error in the interception fraction is different. Interception is a share of rainfall, so its error would follow the wet months and could peak in winter. It is tested by land cover in the next paragraph. The phase is consistent instead with either a winter-phased nonlinear recharge mechanism or ridge-derived lateral input arriving during the months of greatest rainfall.

A group-by-group version of the same climatology shows mean winter-minus-summer residual contrasts of +8.9 mm at the open wells of C3 (p \< 0.001), +3.6 mm at C4 (p = 0.116, marginal) and −1.1 mm at the forest wells of C3 (p = 0.042). The largest contrast sits in open ground, and the forest wells of the same cluster show none. Over-estimated canopy interception therefore cannot be the sole driver of the winter--summer contrast.

The residual pattern is real and reproducible, but its mechanistic attribution is unresolved, which is the appropriate stance for a lumped-parameter framework. The residual field is a structural diagnostic of where the three-term balance is insufficient, not a quantified map of lateral flux, because it also absorbs nonlinear soil-moisture dynamics, coefficient sensitivity and any systematic PET bias.

## 5.5 Long-term decline

The level of 2006--2009 is the anomaly, not the level since. The winters of 2006--2009 were no wetter than those since: their winter effective rainfall averaged 338 mm, against 356 mm over 2010--2025. Each well\'s own relation of spring level to winter effective rainfall since 2010 (median R² = 0.72) places its 2006--2009 springs lower than they were observed, by a median of 0.34 m: 0.48 m in the nearer half and 0.19 m in the farther half. For the same rain, the water table stood higher in 2006--2009 than it has since, and more so towards the south-west.

It is not an error of measurement. A fault in a well (a pipe cut, replaced or re-topped, or a wrong datum) shifts that well\'s record by a fixed amount, at one well at a time; the ground level beneath each well is a single surveyed value, applied to its whole record, and cannot make a change through time. The fall is not like that. It appears with the same gradient in two sets of wells installed at different times: in the 12 CEH wells (a median 0.29 m, ρ = 0.78 with easting) and in the 9 NW pipes, installed for the CCW survey of 1989--96 (a median 0.25 m, ρ = 0.90). It does not depend on how the wells were read: from 2007 each month has been one end-of-month reading, and the step measured from 2007 alone is 0.24 m. The Lake Edge wells, read on the same rounds by the same method, did not move. And the difference between the wells nearer and farther from the shore is not fixed, as an offset would be: it is 0.10 m in the springs after wet winters and 0.31 m after dry ones (Figure 19).

What raised it is not known. Each candidate tested so far fails on its timing, its place or its size:

-   **The climate.** Neither the amount of rain, nor rain falling in long events, nor the evaporation formula accounts for it: the alternative PET estimates remove at most 15 % of the excess (Penman--Monteith, at C3). A slow store wound up by the climate since 1941 is not resolved by the data. The forcing is one station for every well, so it could not make a spatial gradient in any case.

```{=html}
<!-- -->
```
-   **A response primed by the dry 2005.** The nearest repeat, the dry 2022 followed by 2023--24, raised C2 by 0.01 m, against 0.34 m after 2005.

```{=html}
<!-- -->
```
-   **The forest: the 1993 felling and its regrowth.** Figure 13 invites this reading, because the fall lies beside the plantation. The excess lies where the felling was (ρ = −0.89 with distance from it, against −0.79 with distance from the coast), but at NW9 it had halved by 2009, while the canopy over the felled block was only half recovered by 2017: the excess ended long before the trees grew back.

```{=html}
<!-- -->
```
-   **Shoreline retreat.** The frontage retreated about 1.0 m/yr over 2006--2009 and 2.6 m/yr over 2009--2017: slowest during the high stand, faster after it. Nor did the drop spread from the shore: it came in one winter across the west, and it was as large at the Main Forest wells, a kilometre inland (0.50--0.77 m in 2009/10), as at the shore. Nor does the sea\'s attack on the shore leave a lasting mark on the water table. The drop came in quiet winters (13 and 8 days of onshore gales, surges of 0.89 and 0.87 m). The winter of 2013/14 brought the most severe gales of the record (8 days, among 17 days of onshore gales) and its largest surge (1.48 m), yet in 4 of the 12 springs after it the wells nearer the shore stood at or above their 2006--2009 level, by up to 0.21 m. Where a second, smaller drop follows it (6 of the 11 coastal wells with a 2009 step, a median 0.16 m, against none of 3 inland), it falls within the clearance of the forest along the shore (May 2012 to March 2017) and cannot be told apart from it.

```{=html}
<!-- -->
```
-   **Lake level and the network.** The Lake Edge wells did not move, and each well\'s fall is measured on its own record, so neither a change at the lake nor a change in which wells were read can make the pattern.

```{=html}
<!-- -->
```
-   **Later works.** The dune scraping (from 2013) and the clearfell (December 2017) came after the fall and raise the water table where they act.

Two causes fit the record, and we offer both as hypotheses. The first is a change in what the rock ridge supplies to the warren beneath the plantation. The fall is centred on the ridge flank under the forest (Section 4.9), and water from the ridge reaches the warren only where the lake does not intercept it: the part of the ridge above the lake drains into it, which would explain why the Lake Edge wells were spared. A store in the fractured rock that spilled into the sand in 2006--2009 and stopped in the winter of 2009/10 would give a fall of this place and timing. The wells that fell furthest were those that drained most slowly before it (Section 4.9): a well that drains slowly holds a change in what feeds it longest, and these wells were still falling in 2012. Whether the plantation's canopy, closing over the compartments replanted in 2002, caused the fall is argued in a companion paper (Hollingham, 2026f), which finds much of the fall to be the aquifer draining a wet period at each well's own rate. The second is a change in what the managed lake passes to the warren. The lake is held by a sluice, maintained to counteract the deepening of the river below it (NRW, 2022), and it acts as a near-fixed head that feeds the dune groundwater in dry periods and gains from it in wet ones (Jones and Cherry, 2021). Drainage works are carried out periodically in the Pen-lôn area, towards the Afon Braint. A change to the sluice, or to the drainage below it, would alter what the lake supplies to the warren while holding the lake, and the Lake Edge wells beside it, at their level. It fits the record less well than the ridge: a change in what the lake supplies would show most near it, and the 2009/10 shortfall grew with distance from the lake (ρ = −0.37). Since 2010 the south-western wells have fallen further in dry winters than in wet ones (Figure 19). We have found no record of a change to the sluice, the drainage below it or the ridge, and the records that would test them, the sluice settings and the drainage works of 2006--2011, are not available to us.

A dated change in level fits the record only in the western forest wells, as a drop beginning in February 2007 that relaxed over the following years: it describes the end of the high stand but names no cause. Untested are grazing and vegetation management, and the sea level at Holyhead in 2005--2012. One piece of evidence bears on vegetation, and it is weak. In the hindcast of 1989--96 from today's coefficients (Hollingham, 2026c), the 2 wells under canopy in 1989 rank among the 3 most over-predicted of the 9, a median of 0.48 m too high against 0.17 m at the 7 on open ground. A mature plantation would push the level that way, and so would the heavier vegetation of the years before grazing pressure rose. So few wells cannot carry it: an open well is as far off, a ranking as extreme arises by chance with p = 0.06, and the two causes cannot be told apart in these records. The wells nearest the south-western shore have also responded more strongly to dry winters since 2010, which would follow from a lower drainage base near that shore; whether that base moved in 2009 is not resolved.

![](Pictures/NRG_26d_fall_2005_09_panels.jpg){width="16.177cm" height="5.460cm"}

**Figure 19.** The fall well by well, each spring level (MSL) as its departure from the well\'s own 2006--2009 mean: (a) the spring of 2012, the lowest; (b) the mean of the springs since; (c) the 2006--2009 level above what each well\'s relation to winter effective rainfall since 2010 predicts. Each panel is interpolated linearly between the wells and has its own colour scale; red is below, blue above. In (a), 4 wells were found dry in the spring of 2012 and enter by their bound (▼, ≤), the mean of each month\'s reading or, where the well was dry, the depth the water table stood below; the surface resting on them is hatched, and the fall there is at least as deep as drawn.

Since 2010 no trend in the summer minimum outlasts the ends of the window, and the fall that the long-record wells show is a step between 2005--2009 and 2010--2025 (Section 4.9). How far back such a change reaches is bounded. Against Ranwell\'s (1959) levelled 1951--53 readings, and once the climate of the two periods is allowed for, the open slacks he measured stand today within about a decimetre of their mid-century level (−0.17 ± 0.09 m at the six sites beyond the coastal reach, over sixty-six years; Hollingham, 2026d). The step this record resolves, in the spring level as in the summer minimum, is therefore an excursion within a near-stationary century, not the visible part of a longer trend. The step did not come from the shore: it came in one winter across the west, as large inland as at the shore. Since 2010 a coastal gradient remains at the wells nearest the eroding shore, and Hollingham (2026f) gives it on both windows.

## 5.6 Framework limitations

[]{#discussion}[]{#framework-limitations}The framework\'s strengths and its limits are two sides of the same design choice. It fits a lumped mass balance independently at each well and interpolates the results geometrically, so it does not resolve lateral groundwater flow. Its interpolated coefficient and head surfaces aggregate point responses; they are not a physical flow model. They cannot represent hydraulic coupling between clusters, the lateral redistribution of localized recharge perturbations, or the diffusive response of the aquifer to a change in boundary flux. The boundary wells and the Darcy field show that the clusters grade into one another along a continuous downslope drainage pathway. Whether a signal originating in one part of the aquifer propagates to another at magnitudes below the framework\'s resolution therefore cannot be answered here; that is a question for a calibrated continuous-flow model.

The critical unknowns for such a model are the very quantities the present framework avoids: hydraulic conductivity, currently constrained by a single tracer test (6.0 m/day; Betson et al., 2002), and aquifer thickness, inferred from a handful of borehole logs across the site. None of the framework's outputs (SSM coefficients, WTF Sₐ estimates, the substrate-gradient interpretation and the residual field) depends on K, so a measured K would not change them. The priority field measurements for a flow model are slug tests at representative wells in each cluster and a ground-penetrating-radar survey of aquifer thickness. These would also support an independent vadose-zone test of the canopy-driven recharge-suppression signal.

The same campaign would test the structural interpretation of the C3 transition (Section 5.1). A south-west to north-east transect, carrying the Caernarfon Bay coastal-retreat rate as a covariate, would resolve the depth to the estuarine-clay base. It would establish whether the buffering gradient from east to south-west reflects a single dipping clay base (one thickening sand column) rather than two distinct substrate blocks, and would separate that structural control from the confounded coastal and plantation-margin influences.

Several further limitations qualify specific results. Monthly readings cannot isolate individual storm events, so the Sₐ estimates conflate gravity drainage with capillary-fringe release; they are upper bounds on storage, not point estimates and not the specific yield of the sand (Healy and Cook, 2002; Scanlon et al., 2002). Thornthwaite PET is a temperature-and-daylength index whose absolute magnitude is uncertain. The framework's internal consistency does not depend on it, but absolute flux estimates derived from it do.

The magnitude of the water-balance residual shows no spatial structure at the wells, and its sign only a weak east--west tilt, but its monthly series carries a reproducible winter-phased seasonal pattern. As discussed, the attribution of that pattern between a genuine lateral flux and a modelling artefact is unresolved.

Finally, the water table follows the ground closely only once the DEM is smoothed to the scale of the dune ridges (r = 0.92 at 300 m, against 0.76 at native resolution). Topography is therefore a proxy for the regional form of the water table, co-determined with it by the underlying till and bedrock architecture. It is not a proxy for local flow paths, and DEM-derived surface routing is not a guide to groundwater flow direction.

# 6. Conclusions

This study sets out a parameter-sparse state-space framework for characterizing the hydrogeological architecture of a coastal dune aquifer from routine monitoring data. It demonstrates the framework on 88 dipwells at Newborough Warren, read monthly for 21 years and analysed from January 2010. The principal conclusions are:

1.  Within the forest zone, elevation alone explains 93% of the variance in atmospheric draw, identifying position and elevation, rather than canopy, as the dominant within-forest control.
2.  **The aquifer\'s storage varies smoothly, without discontinuity at the cluster margins; the forest contrast is surface-mediated.** In the Western Dune, where one cluster holds both covers, the forest wells\' Sₐ falls from 0.364 to 0.326 once canopy interception is allowed for, inside the open-dune range (0.207 to 0.369). C4\'s estimate lies inside that range with or without the correction, and the interpolated Sₐ surface shows no step at the margins. The forest wells\' distinctive coefficients therefore derive largely from a surface boundary condition, canopy interception suppressing recharge, rather than from a different subsurface architecture. The correction rests on one measured interception rate.
3.  **The water balance closes on average, and the magnitude of its residual shows no spatial structure at the wells.** The closure is a property of the fit, and heads alone do not split the loss between drainage and evapotranspiration (Hollingham, 2026c). Residuals lie within ±0.01 m/month at 61 of the 65 reference wells carrying one; their magnitude carries no gradient across the site, and their sign only a weak east--west tilt. One well, NW3 in the open dune, exceeds +0.02 m/month, and the largest positive residuals fall in the open dune rather than in the forest. No unmodelled lateral flux is required to close the balance at any cluster, and a cross-correlation lag test and a seasonal climatology test on the monthly residual likewise return null results for ridge-derived input. The monthly sampling interval is, however, coarse relative to the transit times expected of fracture flow, so the nulls bound what this record can resolve rather than excluding the mechanism. The residual field is a structural diagnostic of model adequacy, not a quantified flux map.
4.  **No trend in the summer minimum since 2010 outlasts the ends of the window.** Over 2010--2025 its median trend is −1.0 mm/yr at 49 wells. Without the dry spring of 2012 and the wet spring of 2024 it falls, with the spring level, by about 9 mm/yr, significantly at no more than 2 wells. The fall the long-record wells show is a step between 2005--2009 and 2010--2025, not a trend (Section 4.9).

[]{#conclusions}The companion paper (Hollingham, 2026b) asks what the dune scraping and the plantation clearfell did to the Warren\'s water table.

# Source data

For review only --- every figure and table below traces to a committed file in the project repository (paths relative to outputs/, or to config.py / data/ where noted). This block lets reviewers verify each value against its producing artefact and is to be removed at production.

  ----------------------------------------------------------------------- -----------------------------------------------------------------------------------------------------------------------------------
  Item                                                                    Committed source
  Table 1 --- cluster mechanistic characterization                        03_state_space_model/03_03_cluster_mechanistic_coefficients.csv; 07_spatial_coefficients/07_coeff_05_cluster_ranges.csv (n wells)
  Table 2 --- mean monthly head-space water balance                       16_water_balance/16_water_bal_table.csv
  Table 3 --- annual volumetric water balance                             16_water_balance/16_water_bal_vol_table.csv
  Table 4 --- Sₐ by cluster (WTF method)                                  17_wtf_specific_yield/17_wtf_01_sy_estimates.csv
  Table 5 --- per-well SSM coefficient ranges by cluster                  07_spatial_coefficients/07_coeff_05_cluster_ranges.csv
  Table 6 --- within-forest spatial predictors of SSM coefficients        10c_forest_zone_analysis/10c_forest_zone_correlations.csv
  Table 7 --- trend in the spring level, the summer minimum and the gap   26d_spring_summer_gap/26d_table.csv
  Figure 1 --- site topography, geology and monitoring network            01_locations.csv (+ DEM/KML in data/geo/)
  Figure 2 --- climate forcing over the monitoring period                 01_climate.csv
  Figure 3 --- summer-temperature record                                  00_climate_summary/00_03_summer_warming_stats.csv
  Figure 4 --- cluster membership by consensus margin                     02_cluster_stats.csv (+ 01_locations.csv)
  Figure 5 --- water-balance decomposition by cluster                     16_water_balance/16_water_bal_table.csv; 16_water_balance/16_water_bal_vol_table.csv
  Figure 6 --- interpolated Sₐ surface                                    18_wtf_spatial/18_wtf_01_well_sy_estimates.csv
  Figure 7 --- β₁ recharge-sensitivity surface                            07_spatial_coefficients/07_coeff_maps_data.csv
  Figure 8 --- β₂ atmospheric-draw surface                                07_spatial_coefficients/07_coeff_maps_data.csv
  Figure 9 --- β₃ drainage-coefficient surface                            07_spatial_coefficients/07_coeff_maps_data.csv
  Figure 10 --- mean-reversion time without the model                     18_wtf_spatial/18_wtf_05_storage_drainage_index.csv
  Figure 11 --- kriged water table and flow arrows                        01b_water_table/01b_01_water_table_flow.png (kriged from the dipwells; 01b_water_table/01b_report_numbers.csv)
  Figure 12 --- SSM water-balance residual at the wells                   20_spatial_figures/20_residual_perwell.csv
  Figure 13 --- change in the mean spring level since 2006--2009 2        6d_spring_summer_gap/26d_fall_2005_09_per_well.csv
  Figure 14 --- the fall year by year                                     26d_spring_summer_gap/26d_fall_2005_09_by_year.csv
  Figure 15 --- the fall winter by winter                                 26d_spring_summer_gap/26d_fall_winter_peaks.csv
  Figure 16 --- the month of a single fitted break                        26d_spring_summer_gap/26d_fall_2009_step_window.csv
  Figure 17 --- the residual drainage law                                 55_water_balance_drainage/55_02_drainage_law_per_well.csv
  Figure 18 --- evapotranspiration from the winter drainage law           55_water_balance_drainage/55_05_winter_law_et.csv
  Figure 19 --- the drop, what remains, the excess over the rain          26d_spring_summer_gap/26d_fall_2005_09_climate.csv
  ----------------------------------------------------------------------- -----------------------------------------------------------------------------------------------------------------------------------

# Declaration of generative AI and AI-assisted technologies in the manuscript preparation process

During the preparation of this work the author used Anthropic's Claude (successive Claude Opus and Claude Fable models, accessed through the Claude desktop application) for substantial drafting and editing of the manuscript text: composing prose from the author's analytical outputs and decisions, structuring and restructuring sections, and correcting the text against the study's committed analytical outputs. The conception and design of the study, the twenty-one-year manual dipwell record on which it rests, the analytical decisions, and the interpretation of the results are the author's own. Numerical values in the manuscript were verified against the committed outputs of the analysis pipeline, and a decision log records the methodological and editorial calls made by the author during the work. After using this tool the author reviewed and edited the content as needed and takes full responsibility for the content of the published article.

# Acknowledgements

The author thanks the Centre for Ecology & Hydrology (CEH) for providing the materials for the initial installation of the dipwell network. The study was otherwise conducted as an independent research project.

# []{#anchor-10}References

> Bear, J. (1972) *Dynamics of Fluids in Porous Media.* New York: American Elsevier.

> Betson, M., Connell, L. and Bristow, C. (2002) Groundwater Modelling of Newborough Warren. In: Bristow, C. (ed.) *The Impact of Forestry on Coastal Geomorphology at Newborough Warren/Ynys Llanddwyn NNR, SSSI, pSAC. Volume 5: Hydrogeology.* Report to the Countryside Council for Wales, Contract FC 73-05-18. Department of Geological Sciences, UCL, and School of Earth Sciences, Birkbeck, University of London, July 2002.

> Bloomfield, J.P. and Marchant, B.P. (2013) Analysis of groundwater drought building on the standardised precipitation index approach. *Hydrology and Earth System Sciences* 17(12), 4769--4787. doi:10.5194/hess-17-4769-2013

> Curreli, A., Wallace, H., Freeman, C., Hollingham, M., Stratford, C., Johnson, H. and Jones, L. (2013) Eco-hydrological requirements of dune slack vegetation and the implications of climate change. *Science of the Total Environment* 443, 910--919. doi:10.1016/j.scitotenv.2012.11.035

> Davy, A.J., Grootjans, A.P., Hiscock, K. and Petersen, J. (2006) *Development of Eco-Hydrological Guidelines for Dune Habitats --- Phase 1.* English Nature Research Reports No. 696. Peterborough: English Nature.

> Delworth, T.L. and Manabe, S. (1988) The influence of potential evaporation on the variabilities of simulated soil wetness and climate. *Journal of Climate* 1(5), 523--547. doi:10.1175/1520-0442(1988)001\<0523:TIOPEO\>2.0.CO;2

> Desbarats, A.J., Logan, C.E., Hinton, M.J. and Sharpe, D.R. (2002) On the kriging of water table elevations using collateral information from a digital elevation model. *Journal of Hydrology* 255(1--4), 25--38. doi:10.1016/S0022-1694(01)00504-2

> Fetter, C.W. (2001) *Applied Hydrogeology* (4th ed.). Upper Saddle River, NJ: Prentice Hall.

> Freeman, S. (2008) *The hydrological impact of Corsican pine plantation on the dune system at Newborough Warren, Anglesey.* Unpublished BSc Honours dissertation, University of Wales, Bangor.

> Freeze, R.A. and Cherry, J.A. (1979) *Groundwater.* Englewood Cliffs, NJ: Prentice-Hall.

> Hart, J.K. (1995) Drumlin formation in southern Anglesey and Arvon, northwest Wales. *Journal of Quaternary Science* 10(1), 3--14. doi:10.1002/jqs.3390100103

> Healy, R.W. and Cook, P.G. (2002) Using groundwater levels to estimate recharge. *Hydrogeology Journal* 10(1), 91--109. doi:10.1007/s10040-001-0178-0

> Hollingham, M. (2026b) Hydrological response of a coastal dune aquifer to plantation clearfell and dune scraping: a BACI analysis of a 21-year manual record. *In preparation.*

> Hollingham, M. (2026c) One model for a dune water table: what a monthly linear-reservoir model fitted to dipwell levels can forecast, and how far to trust it. *In preparation.*

> Hollingham, M. (2026d) Hydrogeological Dynamics, Behavioural Clustering and Management Intervention Analysis at Newborough Warren Coastal Sand Dune Aquifer, Wales. Technical report, October 2026. https://newbroman.github.io/Newborough_Hydrology/

> Hollingham, M. (2026f) A wet period drained and a canopy closed: what lowered a coastal dune water table in 2009--10. *In preparation.*

> Hollingham, M. (2026g) Mapping a sand-dune aquifer with hydrographs: units of water-table behaviour at Newborough Warren. *In preparation.*

> Jones, A. and Cherry, J. (2021) *Sands of LIFE: Hydrology Report.* NRW Evidence Report No. 570. Natural Resources Wales, Cardiff.

> Knotters, M. and van Walsum, P.E.V. (1997) Estimating fluctuation quantities from time series of water-table depths using models with a stochastic component. *Journal of Hydrology* 197(1--4), 25--46. doi:10.1016/S0022-1694(96)03278-7

> Nisbet, T. (2005) *Water Use by Trees.* Forestry Commission Information Note FCIN065. Edinburgh: Forestry Commission.

> NRW (2022) *Core Management Plan including Conservation Objectives for Abermenai to Aberffraw Dunes (WES32), version 3.* Natural Resources Wales.

> Ranwell, D.S. (1958) Movement of vegetated sand dunes at Newborough Warren, Anglesey. *Journal of Ecology* 46, 83--100.

> Ranwell, D.S. (1959) Newborough Warren, Anglesey. I. The dune system and dune slack habitat. *Journal of Ecology* 47, 571--601.

> Rao, A.R. and Srinivas, V.V. (2006) Regionalization of watersheds by fuzzy cluster analysis. *Journal of Hydrology* 318(1--4), 57--79.

> Rao, P., Wang, Y., Liu, Y., Wang, X., Hou, Y., Pan, S., Wang, F. and Zhu, D. (2022) A comparison of multiple methods for mapping groundwater levels in the Mu Us Sandy Land, China. *Journal of Hydrology: Regional Studies* 43, 101189. doi:10.1016/j.ejrh.2022.101189

> Rhind, P.M., Blackstock, T.H., Hardy, H.S., Jones, R.E. and Sandison, W. (2001) The evolution of Newborough Warren dune system with particular reference to the past four decades. In: Houston, J.A., Edmondson, S.E. and Rooney, P.J. (eds) *Coastal Dune Management.* Liverpool: Liverpool University Press, pp. 345--379.

> Rousseeuw, P.J. (1987) Silhouettes: a graphical aid to the interpretation and validation of cluster analysis. *Journal of Computational and Applied Mathematics* 20(1), 53--65. doi:10.1016/0377-0427(87)90125-7

> Scanlon, B.R., Healy, R.W. and Cook, P.G. (2002) Choosing appropriate techniques for quantifying groundwater recharge. *Hydrogeology Journal* 10(1), 18--39. doi:10.1007/s10040-001-0176-2

> Stewart, J.B. (1977) Evaporation from the wet canopy of a pine forest. *Water Resources Research* 13(6), 915--921. doi:10.1029/WR013i006p00915

> Stratford, C., Ratcliffe, J., Hughes, A.G., Roberts, J. and Robins, N.S. (2007) Complex interaction between shallow groundwater and changing woodland, surface water, grazing and other influences in partly wooded duneland in Anglesey, Wales. In: Ribeiro, L., Chambel, A. and Condesso de Melo, M.T. (eds) *IAH 35th Congress, Groundwater and Ecosystems,* Lisbon.

> UKHO (2026) *Admiralty Tide Tables, Volume 1B* (NP201B-26). Taunton: United Kingdom Hydrographic Office.

> van Dijk, A.I.J.M., Gash, J.H., van Gorsel, E., Blanken, P.D., Cescatti, A., Emmel, C., Gielen, B., Harman, I.N., Kiely, G., Merbold, L., Montagnani, L., Moors, E., Sottocornola, M., Varlagin, A., Williams, C.A. and Wohlfahrt, G. (2015) Rainfall interception and the coupled surface water and energy balance. *Agricultural and Forest Meteorology* 214--215, 402--415. doi:10.1016/j.agrformet.2015.09.006

> van Willegen, L., Wallace, H., Curreli, A., Dwyer, C., Ratcliffe, J., Jones, D.L., Williams, G., Hollingham, M. and Jones, L. (2025) Five-year carry-over effects in dune slack vegetation response to hydrology. *Ecological Indicators* 170, 113016. doi:10.1016/j.ecolind.2024.113016

> Varouchakis, E.A. and Hristopulos, D.T. (2013) Comparison of stochastic and deterministic methods for mapping groundwater level spatial variability in sparsely monitored basins. *Environmental Monitoring and Assessment* 185(1), 1--19. doi:10.1007/s10661-012-2527-y

> Ward, J.H. (1963) Hierarchical grouping to optimize an objective function. *Journal of the American Statistical Association* 58(301), 236--244.

> Young, P.C. (2011) *Recursive Estimation and Time-Series Analysis: An Introduction for the Student and Practitioner.* Berlin: Springer.
