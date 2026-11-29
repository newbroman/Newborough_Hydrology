<!-- GENERATED MIRROR of docs/papers/paper_1/Paper1_v1_123.odt — do not edit. source-sha256=c46282f36bf4670f pandoc=3.1.3 -->
<!--      Regenerate with: python3 tools/refresh_mirrors.py -->

Dune-aquifer architecture from manual dipwell records: clusters, coefficients and storage at Newborough Warren

M. Hollingham

Draft --- 2026

# Abstract

**Study region:** Newborough Warren, Anglesey, Wales. This is a coastal dune aquifer on the Irish Sea, monitored by 88 manual dipwells over 21 years and one climate station.

**Study focus:** Dune-slack vegetation depends on water-table depth within a band a few tens of centimetres wide. Distributed flow models of dune sand, however, need conductivity and thickness fields that are costly and poorly constrained. We ask whether routine dipwell records alone can resolve dune-aquifer architecture. We couple hierarchical clustering of hydrograph dynamics to a three-term state-space model, with terms for recharge, atmospheric draw and head-dependent drainage towards a level the fit itself sets. The model is fitted at each well from monthly rainfall and temperature, without coring, hydraulic testing or flow-model calibration.

**New hydrological insights for the region:** The data resolve five hydrogeological clusters, each with distinct mechanistic coefficients; hydrograph affinity supports the membership of 60 of the 66 reference wells. Once corrected for canopy interception, apparent storage coefficients converge across the clusters; the coastal forest cluster sits just above the open-dune range. The contrasts in behaviour are therefore consistent with control by the surface and land cover rather than by storage. The fit closes the mean water balance to within 1.7% of losses, a property of the fit, and its residual lies within ±0.01 m/month at 61 of the 65 wells that carry one. Summer minima fell at four of the five clusters over 2005--2026, and the fall lies before 2011. The model's forecasts, and how its loss splits between drainage and evaporation, are tested in a companion paper.

**Keywords:** coastal dune aquifer; dune slack; state-space model; apparent storage coefficient; groundwater characterization

Highlights

-   Dune-aquifer architecture resolved from manual dipwells and one climate station
-   Water balance closes; its drainage--evaporation split is bounded, not identified
-   Summer minima fell at four of five clusters, and the fall lies before 2011
-   Interception-corrected apparent storage is broadly uniform across clusters

# 1. Introduction

[]{#introduction}Coastal dune slacks are among the most hydrologically sensitive habitats in north-west Europe. They are defined by a water table that fluctuates seasonally within a narrow envelope. The wet- and dry-slack vegetation communities of conservation interest occupy a band of summer-minimum depth only a few tens of centimetres wide (Davy et al., 2006; Curreli et al., 2013). Groundwater, not surface management, sets that envelope. Understanding the conservation status of a dune system therefore needs a quantitative account of how its aquifer fills, stores and releases water: how recharge reaches the water table, how evaporative demand and lateral drainage remove it, and how these processes vary across the site\'s geomorphological range.

Conventional hydrogeological methods struggle to characterize that architecture in dunes. Distributed groundwater models of the MODFLOW family need hydraulic conductivity fields, aquifer-thickness surfaces and boundary fluxes, which are expensive to measure and poorly constrained in unconsolidated, rapidly transmissive dune sand. An earlier distributed model of Newborough Warren met exactly these calibration difficulties (Betson et al., 2002). Slug and pumping tests sample only the ground immediately around a borehole, and interpolating a parameter field across several square kilometres of dunes needs dense borehole networks that are rarely available.

Yet many dune sites are monitored, often for decades, with low-cost instruments that distributed models cannot use directly: manual dipwells read monthly, and a nearby meteorological station. This paper asks a methodological question. Can that routine record, on its own, resolve the hydrogeological architecture of a dune aquifer --- its storage, recharge sensitivity and drainage behaviour? And can it do so in enough spatial detail to support conservation interpretation, without coring, hydraulic testing or calibrated continuous-flow modelling?

We develop and demonstrate such a framework. At its core is a three-term state-space model (SSM) fitted separately at each well. It splits the monthly change in water-table position into three terms: recharge, proportional to rainfall; atmospheric draw, proportional to potential evapotranspiration; and head-dependent drainage, proportional to the height of the water table above a base level fitted with the other coefficients. It is the exponential-response model of transfer-function practice, written month by month. A companion methods paper (Hollingham, 2026c) sets out the model and tests how far its forecasts can be trusted, on recent years held back from the fit and on two older records. Here the model is a characterization tool. Each of its three fitted coefficients can be interpreted: recharge sensitivity, atmospheric draw, and the rate at which the water table returns to its own mean. The only forcing they need is monthly rainfall and temperature from a single station.

Around this core we build several independent characterizations that check one another. First, before any model is fitted, hierarchical clustering of hydrograph *dynamics* divides the network into spatially coherent hydrogeological units. Its correlation-based distance separates temporal behaviour from absolute water-table elevation. The mechanistic coefficients must then reproduce this structure independently. A pattern-matching affinity analysis extends the classification to wells with shorter records and picks out the gradational transition zones between units.

Next, the SSM is benchmarked against a traditional linear model under iterative simulation. Where it gains most then becomes a non-invasive diagnostic of where head-dependent drainage governs the aquifer. A water-balance decomposition, built directly from the fitted coefficients, quantifies recharge and loss at each cluster under identical climate forcing. An independent water-table-fluctuation estimate of the apparent storage coefficient, Sₐ (the "apparent specific yield" of Healy and Cook, 2002), tests whether the contrasts in behaviour between units reflect real differences in subsurface storage or boundary conditions at the surface. Finally, interpolating the per-well coefficients gives continuous maps of recharge sensitivity, atmospheric draw and drainage rate. It also gives a mean head surface with its flow field and, at each well, a water-balance residual that shows where the three-term model closes.

Long-term trends near the coast also carry an external forcing. Where a shoreline is eroding, the seaward drainage boundary migrates landward and deepens the nearby water table independently of climate. This paper states how the summer minimum has changed since 2010, from all causes together (Section 4.11). A companion paper separates the coastal part of that change (Hollingham, 2026b).

We demonstrate the framework at Newborough Warren, a coastal dune system on Anglesey, north-west Wales. The site has been monitored for twenty-one years by eighty-eight dipwells (eighty-nine monitoring points, including the Llyn Rhos-Ddu lake gauge). They span its full geomorphological range, from lake-margin and open-dune slacks to a mature coniferous plantation on the elevated landward flank. The density and length of the record make it an unusually good proving ground. It is large enough to test whether the framework recovers structure that is independently visible in the raw hydrographs, and varied enough to span the contrast between a shallow, fast-cycling open dune and a slower-draining forested interior.

The objectives of this paper are therefore: (i) to apply the state-space model of Hollingham (2026c) as a characterization framework; (ii) to demonstrate that hydrograph-dynamics clustering, mechanistic SSM coefficients, model-benchmarking diagnostics, water-balance decomposition and apparent-storage estimation converge on a single, internally consistent picture of aquifer architecture; (iii) to map that architecture continuously across the site and identify where the three-term water balance closes and where it does not; (iv) to state how the summer minima have changed at each cluster; and (v) to assess the framework's transferability to other dune systems monitored by routine dipwell networks.

Two management interventions took place at the site: dune scraping and a partial clearfell of the plantation. A companion paper quantifies their hydrological effects in a before-after-control-impact design (Hollingham, 2026b). They are not treated here; the plantation enters only as a land-cover boundary condition. The intervention dates --- the December 2017 clearfell and the dune-scrape years --- are the author's recollection from monitoring the site. The April 2015 CEH36 scrape is separately documented. No documentary record of the operations has been obtained.

# []{#anchor}2. Study site

Newborough Warren occupies the south-western tip of the Isle of Anglesey in north-west Wales (Figure 1). The modern dune system is a late-Holocene feature. The present dunes developed over previously cleared agricultural land following storms in 1330 (Ranwell, 1958; Rhind et al., 2001). The site has no perennial surface drainage. Flow lines shown on later figures are DEM-derived flow-accumulation paths, included for spatial reference.

Weakly permeable glacial till underlies the dune field and forms the effective base of the sand aquifer. A bedrock ridge, demarked by the 20 m AOD contour, trends south-south-west to north-north-east. It forms the northern boundary of the study area and outcrops within the northern plantation. The hydrological study area is defined by the extent of the DEM-derived flow network and covers approximately 865 ha. The dipwell network spans a core zone of roughly 720 ha within it, lying entirely on the south-eastern flank of the ridge. Dune terrain on the north-western flank drains toward the Malltraeth estuary. It is hydrologically separate and is not considered here.

The substrate divides the aquifer south-east of the ridge into two contrasting blocks (Stratford et al., 2007). In the east, shallow sand over till and estuarine deposits constrains storage and produces a responsive, flashy water-table regime. In the west, deep aeolian sand has built up over a broader platform, allowing substantial groundwater storage and strongly buffered seasonal fluctuations. The present data do not resolve the cause of this east--west contrast (Section 5.1). It may reflect two distinct substrate bodies, or a single estuarine-clay base that crops out on the higher eastern and southern ground and dips beneath the surface toward Caernarfon Bay, thinning the sand column in the east and thickening it toward the south-west.

The aquifer discharges principally across the south-western foreshore of Caernarfon Bay and the southern and eastern coast of the Menai Strait. Llyn Rhos-Ddu, a small lake within the warren, acts as a near-fixed-head body. It is the dominant local drainage sink for the immediately adjacent wells. It receives groundwater throughout the year, because the regional water table maintains its head above the lake surface (Stratford et al., 2007).

The north of the study area is managed plantation, mostly mature Corsican pine. It enters this analysis only as a land-cover boundary condition: its canopy intercepts part of the rainfall before it reaches the ground, and this interception is treated below as a reduction in the surface input to the forested clusters, not as a management variable. The dune-slack communities of the open system are classified under the National Vegetation Classification as SD15b (wet slack) and SD16 (dry slack). Their community-mean water-table levels (Curreli et al., 2013) give the ecological reference frame for the site but are not used analytically in this paper.

![](Pictures/1000000000000640000005955E7F5B3D.jpg){width="16.073cm" height="14.355cm"}

**Figure 1.** Site topography, geology and monitoring network at Newborough Warren. (Digital elevation model with rock ridge, forest boundary and watershed boundary. No perennial surface streams are present on site. LiDAR data: © NRW & OS.)

# 3. Data and methods

## 3.1 Groundwater and climate records

[]{#groundwater-and-climate-records}The main dataset is a network of manually read dipwells. Water-table elevation is read roughly monthly, at the end of each month, and represents the level for the month just ended. By field convention, a reading on or before the fifteenth is assigned to the previous month and a later reading to the same month. Every monthly series is therefore indexed by the month the reading belongs to, not the day it was taken. Wells with long enough records form the reference network used for model fitting. The remaining wells, with shorter records, form an extended network classified by pattern matching (Section 3.3). Water levels are expressed in metres above ordnance datum and, for the state-space model, as depth below the ground surface at each well.

Climate forcing comes from the Royal Air Force Valley station. Monthly precipitation totals are used directly. Potential evapotranspiration (PET) is computed by the Thornthwaite method from monthly mean temperature and station latitude, with the heat index summed over the trailing twelve months rather than the calendar year so that it is defined for a record that does not end in December. Thornthwaite PET is an empirical index of atmospheric evaporative demand. Unlike Penman--Monteith, it defines no specific reference surface, which affects how the atmospheric-draw coefficient is read (Section 5.3). Rainfall and PET are totals for the same calendar month as the water-table change they are paired with. Consistent with the end-of-month readings, no rainfall lag is applied.

## 3.2 Hierarchical clustering of hydrograph dynamics

[]{#anchor}Agglomerative hierarchical clustering with Ward's minimum-variance linkage (Ward, 1963) divides the reference network into hydrogeologically distinct zones. The distance is the Pearson correlation distance between standardized well hydrographs. It compares the *shape* of seasonal and inter-annual water-table change and discards absolute elevation, so two wells that rise and fall together count as similar whatever their mean depth. The clustering therefore separates the dynamic hydrogeological signature --- the timing and relative amplitude of filling and draining --- from the topographic offset between wells.

The number of clusters is selected by a dual-metric approach that combines two measures. The first is the Ward's merge-distance profile, which identifies the partition at which further agglomeration incurs a disproportionate increase in within-cluster variance. The second is the mean silhouette coefficient (Rousseeuw, 1987), computed on the same correlation distance, which favours partitions with well-separated, internally coherent groups.

Each cluster is then described by its seasonal amplitude: the range between the 10th and 90th percentiles of each well's monthly water level, with the median taken over the cluster's wells (Figure 6). Amplitude plays no part in forming the clusters or in choosing their number: the correlation distance discards it.

## 3.3 Network extension by Pearson affinity analysis

[]{#anchor-1}Pearson affinity analysis extends the classification from the reference network to the wells with shorter records. Unlike the mechanistic models, it works on the raw observed series, with no model fitted. Each well's hydrograph is correlated with every cluster centroid, and the well joins the cluster it correlates with most strongly. The correlation delta between that cluster and the next-strongest sorts membership into tiers: core members, with one clear dominant affinity, and wells whose affinities to neighbouring clusters are close. A multi-cluster affinity flag marks wells that several centroids match almost equally well. Where these flags concentrate, they mark the gradational transition zones, in which the boundaries between units are diffuse rather than sharp. The extended-network wells are classified for spatial completeness and are not used in the cluster-level mechanistic fits.

We also asked whether the clusters held in the past. The Countryside Council for Wales (CCW) read some of today's wells from 1989 to 1996. We grouped those wells on their 1989--96 readings alone, by the method of Section 3.2, and compared the groups with today's clusters. Agreement was scored by the adjusted Rand index (0 for chance, 1 for identical) and checked against random groupings. By a rule set before the test, the clusters count as having held only if agreement beats chance (p \< 0.05) and at least two-thirds of the pairs of wells that share a cluster today were grouped together then. As a check on the method, the same wells were also grouped on their modern readings.

## 3.4 State-space model and the displacement formulation

[]{#anchor-2}The mechanistic core of the framework is the monthly linear-reservoir model of Hollingham (2026c), in the form that paper calls the fitted-floor model: the level to which drainage returns is fitted with the other coefficients rather than fixed at a surveyed datum. It relates the monthly change in water-table position to climate forcing and to the antecedent head. For a given well or cluster centroid, the model is

> Δh(t) = α_B + β₁·P(t) − β₂·PET(t) − β₃·h_disp(t−1)

where Δh(t) is the change in water-table position during month t, and P(t) and PET(t) are the month-t precipitation and potential-evapotranspiration totals. The three β coefficients are reported as positive quantities. β₁ (recharge sensitivity) is the water-table rise per unit rainfall. β₂ (atmospheric draw) is the decline per unit PET. β₃ (proportional drainage decay) is the fraction of a departure from the water table\'s own equilibrium level that drainage removes each month. α_B is the fitted intercept.

The drainage term is driven by the displacement above the datum at the start of the month, so the level at the start of a month sets that month's drainage. Using the level at its end, h(t), would regress the change on its own end-point:

> h_disp(t−1) = z₀ + h(t−1)

where h is the water-table position (negative below ground) and z₀ is a fixed reference level, 3.7 m below the ground surface. The model is fitted by ordinary least squares with an intercept. Because α_B absorbs any reference level, z₀ drops out of the fit: the level at which the fitted drainage is zero, z_B = z₀ − α_B/β₃, is fitted rather than assumed, and it lies near each well\'s own mean. A departure from that level shrinks by a factor (1 − β₃) each month, so its e-folding time, −1/ln(1 − β₃), is a mean-reversion time and a property of the record rather than a recession towards a physical floor. β₃ is bounded to keep drainage positive; the record does not identify it everywhere. Hollingham (2026c, Sections 2.2 and 5.3) derives the model as a monthly step of the standard exponential-response model and sets out what the fitted base is and is not. The same paper tests, and does not adopt, a fixed drainage floor at 3.7 m and at mean high water (Section 7 there).

The lumped catchment storage coefficient, LCSC = 100/β₁, summarizes the recharge sensitivity of each unit: it is the depth of rainfall needed to raise the water table by 100 mm, so a lower LCSC means greater recharge sensitivity. LCSC/100 = 1/β₁ is itself an apparent storage coefficient: the rain needed per unit rise, as the water-table-fluctuation Sₐ is the recharge per unit rise (Section 3.8). The fitted coefficients fold together vegetation effects, storage and soil-moisture dynamics. For this reason, in an open-boundary system like this one the recharge term can absorb unmeasured boundary fluxes into β₁ (Young, 2011; Knotters and van Walsum, 1997). The residual analysis (Section 3.9) and the Sₐ estimation (Section 3.8) address this.

A form in which atmospheric draw weakens as the water table deepens was tested at cluster level and not adopted (Supporting Information S13). β₂ is used throughout as a depth-averaged coefficient.

The model is fitted at two scales, each on a stated record. The mechanistic characterization (Table 1) is fitted to each cluster-mean hydrograph over its full record. Averaging suppresses single-well noise and gives one coefficient set per zone, so a cluster coefficient is a centroid, not a property of every member, and it depends on the partition. The per-well coefficients are fitted on the same 98 calendar months at every well, January 2018 to February 2026, so that wells are compared under the same climate. A month in which a well was dry stays in the window as a level at or below the deepest the dipwell can read, not as a gap. These coefficients give the ranges (Table 5), the surfaces (Figures 12--14) and the benchmark (Section 3.5). The per-well drainage timescales (Figure 15) are instead fitted on each well\'s full record, because 98 months do not resolve the slow forest recession. Hollingham (2026c, Section 4.3) reports, cluster by cluster, how much record the drainage coefficient needs before it stabilizes.

## 3.5 Model benchmarking against a traditional linear model

[]{#anchor-3}The drainage term is tested against its absence. The traditional linear model (TLM) is the same model without the drainage term, with a free intercept. Both are fitted at every reference well on the 98-month comparison window and run freely over the same months from the first observed level, so the test is in-sample. Hollingham (2026c) sets out the protocol and the network results. Here the per-well gain in iterative Nash--Sutcliffe efficiency of the SSM over the TLM is mapped (Figure 11). The map shows where the drainage term matters to prediction and where the aquifer behaves as a linear response to climate.

## 3.6 Spatial coefficient mapping and within-forest regression

[]{#anchor-4}The per-well SSM coefficients are interpolated piecewise-linearly, on a Delaunay triangulation of the wells, over a regular grid on a LiDAR-derived digital elevation model, with ridge cells and non-aquifer areas masked. This gives continuous surfaces of recharge sensitivity, atmospheric draw and drainage rate, and a surface of model-fit quality. The surfaces show aquifer behaviour in space, complementing the cluster-level summaries.

Within the forested zone the per-well coefficients span much of the site-wide range. There, they are regressed against elevation, distance from the ridge and easting, and against canopy density measured at each well from the aerial imagery (Section 4.8). The regression asks whether the within-forest variation follows topographic position and water-table depth, or differences in canopy. Because the subsurface beneath the plantation is not cored, elevation and position stand in for substrate, and the regression isolates this topographic control on the mechanistic coefficients beneath a single land cover.

## 3.7 Mean monthly water-balance decomposition

[]{#mean-monthly-water-balance-decomposition}The fitted cluster coefficients split the mean monthly water balance of each cluster into its component fluxes under identical climate forcing. Recharge is β₁ times mean monthly precipitation; atmospheric draw is β₂ times mean monthly PET; drainage is β₃ times the mean height of the water table above the base level the model fits for each cluster (Section 3.4). All terms are in metres of water-table change per month, the natural unit of the state-space model, and are directly comparable between clusters that receive the same climate. The model is fitted on gross rainfall and above-canopy PET, so at the forested clusters the canopy's interception loss (24% of rainfall; Freeman, 2008, a single-plot, single-season measurement and the only site value) is already inside the evaporation term. It is shown as part of the evaporation and never added to the losses. The net monthly balance, recharge minus total losses, is the input an unmeasured boundary source would have to supply to maintain long-run equilibrium.

Alongside the head-space decomposition, an indicative volumetric conversion applies each cluster's head-space split to the full rainfall, so it needs no storage coefficient. Heads alone do not identify the split between evapotranspiration and drainage (Hollingham, 2026c). It is quoted from the SSM, beside the ratio of winter to summer recession rates and the floor that the water balance puts under drainage (Section 4.5).

## 3.8 Apparent storage coefficient by the water-table-fluctuation method

[]{#anchor-5}An independent estimate of storage, the apparent storage coefficient Sₐ, comes from the dipwell record by the water-table-fluctuation method (Healy and Cook, 2002). It is not the specific yield Sy of the sand: it lumps drainable porosity with the state of the capillary fringe and drainage within the month. Here Sₐ is the ratio of net recharge to the water-table rise it causes. The method is applied to the cluster-mean hydrographs. It keeps only months in which the water table rose and net recharge was positive, each above set thresholds, and it limits event-level estimates to a physically plausible range. Monthly data cannot isolate individual storm events, and at this resolution the method is known to conflate gravity drainage with capillary-fringe release. The estimates are therefore read as upper bounds on effective storage, not point estimates (Healy and Cook, 2002; Scanlon et al., 2002).

At the forested clusters, rainfall is corrected for canopy interception before net recharge is computed. Unlike the decomposition of Section 3.7, this method takes rainfall as recharge directly, so interception must be removed from it. The correction reduces only the rainfall input and leaves Thornthwaite PET unchanged. PET is an energy-based index of atmospheric demand, independent of land cover; reducing it for interception would conflate atmospheric demand with realized evapotranspiration and remove the same quantity from both sides of the balance. Comparing the corrected forest estimates with the open-dune range tests whether the attenuated water-table response beneath the canopy reflects the surface boundary condition or a genuinely different subsurface storage. The per-well event-median Sₐ values are also interpolated across the site, to see whether storage is uniform or steps at the cluster margins.

## []{#anchor-6}3.9 Spatial interpolation, flow field and water-balance residual

The mean water-table surface is built by ordinary kriging of each well's mean head with a spherical variogram. Kriging is generally preferred over deterministic interpolators, such as inverse-distance weighting, for mapping groundwater levels from sparse wells (Varouchakis and Hristopulos, 2013; Rao et al., 2022). It can take a drift on the ground surface (Desbarats et al., 2002), but here the drift was tested rather than assumed: three drifts were compared with ordinary kriging by leave-one-well-out error and by a physical test against Sentinel-2 wet-floor extents, and ordinary kriging was selected (Hollingham, 2026d, §3.8). The edges are anchored rather than extrapolated. Seaward, the anchor is the sea along the high-water mark, at a coastal head fitted to the coastal wells between mean tide level and mean high water (UKHO, 2026). Inland, the anchors are the Afon Braint, Llyn Rhos-Ddu and the ridge well CEH12. No elevation mask is applied. Flow arrows show the negative head gradient, one per 100 m square, sized by the gradient. No hydraulic conductivity or aquifer thickness enters them: they describe the flow geometry of the mapped surface, not the output of a calibrated continuous-flow model (Bear, 1972; Freeze and Cherry, 1979).

The water-balance residual measures, at each reference well, how well the three-term SSM closes the long-term water balance. It is the difference between modelled mean losses (atmospheric draw plus drainage) and modelled mean recharge, computed from the fitted coefficients. Gross rainfall is used at every well; interception is already in β₂·PET̄ (Section 3.7). A positive residual means modelled losses exceed modelled recharge, pointing to an inadequacy of the three-term model at that location or, in principle, to an unmodelled input. A near-zero residual means the three-term balance closes adequately. The residual is shown at the wells alone and is not interpolated: left out one well at a time, no interpolator predicts a withheld well's residual appreciably better than the network mean, so no surface is drawn. It is read as a structural diagnostic of where the model's three terms are sufficient, not as a quantified map of lateral inflow, because it also absorbs nonlinear soil-moisture storage dynamics, coefficient sensitivity and any systematic bias in the Thornthwaite PET estimate. Two independent analyses test the mechanistic attribution of the residual pattern: a cross-correlation lag analysis for distance-dependent transport from the ridge, and a seasonal climatology analysis for unmodelled summer evaporative demand.

## 3.10 Computational implementation

[]{#data-and-methods}[]{#computational-implementation}All pre-processing, statistical modelling and spatial mapping run as a numbered, sequential Python pipeline, using pandas and NumPy for time series and statsmodels for model fitting. Spatial interpolation and rendering use a LiDAR DEM. The state-space alignment and the drainage term are written once, in a shared model-utilities module that every SSM-fitting script calls, so all downstream analyses are consistent with the cluster-level fits. Running the published scripts in sequence reproduces the pipeline and its outputs.

# []{#anchor-7}4. Results

## []{#anchor-7}4.1 Climate and well-network characterization

The RAF Valley record shows that Newborough Warren has a persistent annual water surplus. Over the monitoring period, mean annual precipitation was approximately 891 mm and mean annual Thornthwaite PET approximately 652 mm, a P/PET ratio of about 1.36 (Figure 2). The surplus is strongly seasonal: winter rainfall exceeds evaporative demand by a wide margin, while in summer PET exceeds rainfall, so atmospheric demand on the aquifer falls mainly in the months of lowest recharge. Year-to-year variation in the water balance comes almost entirely from precipitation, not evaporative demand. Evaporative demand is strongly seasonal and has a small positive inter-annual trend (1.96 mm/yr over 2007--2025), but it varies by only about 3% about its mean, against about 19% for winter rainfall. The post-2013 summers have been warmer than the earlier baseline (Figure 3), which deepens the summer deficit. Thornthwaite's formula passes only part of a warming into PET, so the demand implied by the temperature record exceeds the demand the model is forced with (Supporting Information S13).

The reference network comprises 66 wells with monthly water-table records over the 2005--2026 monitoring period. It is supplemented by 22 extended-network wells with shorter records, classified by pattern matching (Section 4.3). The median record length is well above a decade. This gives the spatial density needed to distinguish cluster-scale behaviour from site-wide climate forcing.

![](Pictures/1000000100000755000007DC999AED6D.png){width="16.032cm" height="17.1851cm"}

**Figure 2.** Climate forcing over the monitoring period (2005--2026) from RAF Valley: monthly precipitation and Thornthwaite PET, with cumulative water surplus. The full \~95-year station record is not shown here; the long-term warming context is given in Figure 3.

![](Pictures/1000000000000640000002EB86B42986.jpg){width="16.09cm" height="7.512cm"}

**Figure 3.** Summer-temperature record showing the post-2013 warming relative to the earlier baseline.

## []{#anchor-8}4.2 Network clustering and spatial architecture

Clustering the standardized hydrograph dynamics by Pearson correlation distance and Ward's linkage resolves five spatially coherent units under the dual-metric selection of k (Figure 4). They are a lake-margin unit (C1, Lake Edge), an open-dune unit (C2, Dune) and a western unit on deeper sand (C3, Western Residual), and two units beneath the Corsican pine plantation, distinguished by topographic position: C4, Main Forest, on the elevated ridge flank, and C5, Coastal Forest, on the lower coastal fringe (Figure 5). The clusters hold C1 = 7, C2 = 19, C3 = 26, C4 = 9 and C5 = 5 wells.

The five units recover the broad substrate contrast between the responsive, storage-limited east and the buffered, deeper-sand south-west (Stratford et al., 2007). The south-western unit (C3) is gradational toward both the open dune and the forest, rather than a sharply bounded block. The top Ward merge (linkage distance ≈0.99) separates C4 Main Forest from the other 57 wells. The east--west division, C1 and C2 against C3 and C5, follows at ≈0.61. C5 Coastal Forest therefore joins the western group rather than C4, despite sharing the pine canopy. Figure 6 shows the cluster-centroid hydrographs and seasonal amplitudes.

![](Pictures/100000010000076B0000040163C9C874.png){width="16.242cm" height="8.7667cm"}![](Pictures/10000000000006400000023BAAACB04C.jpg){width="16.54cm" height="4.3107cm"}

**Figure 4.** Hierarchical clustering of hydrograph dynamics: Ward's dendrogram (upper) and the dual-metric cluster-number selection (lower).

![](Pictures/1000000000000CEC00000B0C1A478986.jpg){width="15.84cm" height="12.501cm"}

**Figure 5.** Spatial distribution of the five hydrogeological clusters (Pearson affinity validation), reference network (66 wells). Points coloured by assigned cluster (Ward's linkage); circles = Core (Δr \> 0.05), diamonds = Fuzzy (Δr \< 0.05; number inside diamond = secondary cluster), stars = Spy (Pearson best-match ≠ assigned; number inside star = best-match cluster). Hollow overlays = Multi-Cluster Affinity (r \> 0.90 with ≥3 clusters). LiDAR: © NRW & OS.

![](Pictures/1000000000000640000003EA9FB80F41.jpg){width="15.96cm" height="9.996cm"}

**Figure 6.** Cluster-centroid hydrographs and seasonal amplitudes, 2005--2026.

## 4.3 Affinity validation of the cluster structure

[]{#anchor-9}The Pearson affinity analysis supports the primary membership of 60 of the 66 reference wells. Membership tiers follow the correlation delta between the assigned cluster and the next-strongest one. A minority of wells are core members, with one clear dominant affinity; many others have closely competing affinities to neighbouring units. This is consistent with gradational rather than sharp boundaries in a contiguous, highly transmissive sand aquifer (Rao and Srinivas, 2006). Multi-cluster-affinity flags concentrate along the C1/C2/C3 transition and the forest--dune margin, marking the zones where geological and vegetative controls overlap.

The clusters also largely hold either side of the clearfell. Fitted on each half of the record alone, before and from January 2018, the two partitions of the 66 reference wells agree with each other far beyond chance (adjusted Rand index 0.58, p = 0.001), and each agrees with the full-record partition (0.65 before, 0.50 after). That is within the range two random halves of the record give (0.35--0.73), so the clearfell moves the partition no more than a different choice of months would (Figure 7). C4 Main Forest is identical in both halves (9 wells before 2018 and 9 from 2018). C1 Lake Edge keeps 6 of its 7 wells before 2018 and 7 from 2018. The well it loses, CEH11, falls before 2018 into a mixed group with four C2 wells (CEH28, L7, D7 and D43) and four C3 wells (CEH10, CEH42, D38 and T41A); the cluster that group is matched to holds none of its members. C2 Dune keeps 15 of its 19 wells before 2018 and 16 from 2018. The weak boundary is the one between C3 Western Residual and C5 Coastal Forest. Before 2018 the two form one group: C3 keeps 22 of its 26 wells, and none of the 5 C5 wells stands apart from them. From 2018 C5 keeps all 5, and twelve C3 wells join it. They are not only the wells nearest the sea: inland northern wells (NW1, NW2, NW11 and NW13) move with them, so the move is not a coastal signal. C3 keeps 11. All five clusters are kept, and the C3/C5 boundary is the least secure of them.

![](Pictures/NRG_02_16_period_split_map.png){width="15.84cm" height="6.217cm"}

**Figure 7.** The clusters fitted on each half of the record: (a) the full record, (b) before January 2018 and (c) from January 2018. Each well is coloured by its cluster in that partition, the clusters of each half matched to the full-record clusters by shared membership. Grey: the mixed group, whose matched cluster holds none of its members (before 2018, CEH11 with four C2 and four C3 wells). Wells outside their full-record cluster are outlined and named.

Within the modern record, a well's nearest cluster-mate fills its missing months better than the SSM run on climate alone (Hollingham, 2026c).

The clusters did not hold in 1989--96 by the rule (Figure 8). Grouped on their early readings, the 12 CCW wells agree with today's clusters no better than chance (adjusted Rand index 0.03, p = 0.45), and only 28 % of the pairs that share a cluster today were grouped together then. Grouped on their modern readings, the same wells match today's clusters well (0.75), so the small number of wells is not the reason. The difference lies with three warren wells near the sea (NW6, NW5 and WMC2, now in C3). NW3 and NW4 (now C2) keep each other's company in both periods, as do NW11 and NW13 (C3); the three seaward wells moved with the first pair in 1989--96 and with the second today. Many early readings sit at the bottom of the pipe, below which the water table cannot be read. Keeping those readings raises the agreement to 0.20, and using only the 10 least-affected wells gives 0.17; neither passes the rule. The test therefore does not show that the clusters held, but with twelve wells over seven years it cannot show that they changed either.

![](Pictures/NRG12EBB2FA3D6DE9920FE0FEF0.png){width="15.84cm" height="5.431cm"}

**Figure 8.** The twelve CCW wells, counted by today's cluster (rows) and by the group they formed on their 1989--96 readings alone (columns); each cell names the wells in both, and its shade gives their number.

## 4.4 Cluster mechanistic coefficients

The model, fitted to each cluster-centroid hydrograph, characterizes the five clusters mechanistically (Table 1). Every rate coefficient (β₁, β₂, β₃) is significant at p \< 0.001 at every cluster except the drainage coefficient at C4 Main Forest (p = 0.447), which the record does not identify.

**Table 1.** Cluster mechanistic characterization. β₁ = recharge sensitivity (mm rise per mm rainfall); β₂ = atmospheric draw (mm decline per mm PET); −β₃ = proportional drainage decay (the fraction of a departure from the cluster\'s own fitted base level recovered each month); LCSC = 100/β₁, the reciprocal of β₁ (mm of rainfall per 100 mm of water-table rise); R² = one-step diagnostic fit. Every coefficient shown is significant at p \< 0.001 except −β₃ at C4 Main Forest (p = 0.447).

  ---------------------------- --------- ------- ------- ------- ---------- -------
  Cluster                      n wells   β₁      β₂      −β₃     LCSC (%)   R²
  C1 Lake Edge                 7         3.739   3.076   0.349   26.747     0.815
  C2 Dune                      19        3.531   2.601   0.176   28.322     0.819
  C3o (Western Dune, open)     12        3.114   1.945   0.087   32.111     0.832
  C4 Main Forest               9         2.465   2.489   0.013   40.576     0.730
  C3f (Western Dune, forest)   5         2.336   1.318   0.081   42.815     0.776
  ---------------------------- --------- ------- ------- ------- ---------- -------

[]{#cluster-mechanistic-coefficients}Recharge sensitivity β₁ is highest at the Lake Edge (C1: 3.715), with the Western Residual (C3: 3.604) and the Dune (C2: 3.500) close behind, so a millimetre of rainfall raises the water table by a similar amount across the open dune. The two forested clusters have much lower recharge sensitivities (C4: 2.578, C5: 2.463), consistent with canopy interception reducing the rainfall that reaches the water table. As LCSC (100/β₁), 27--29 mm of rainfall raises the water table by 100 mm across the open dune, against 39--41 mm beneath the plantation: roughly 40% more rain for the same rise.

Atmospheric draw β₂ is highest at the Lake Edge (C1: 3.144), where the water table stands shallowest, and lowest at the Coastal Forest (C5: 1.335). The Dune (C2: 2.619) and the forest interior (C4: 2.499) follow, and the Western Residual (C3: 2.126) is lower than either. C5 carries the same pine canopy as C4 yet returns little more than half its atmospheric draw, so the canopy alone does not set the cluster-level contrast. Within the forest, β₂ follows elevation and water-table depth (Section 4.8), which points to topographic position rather than canopy as the dominant control.

The drainage decay −β₃ shows the strongest contrast of the three coefficients. It is highest at C1 (0.354), where rapid lateral exchange with Llyn Rhos-Ddu drives fast recovery. It falls through C2 (0.167) and C3 (0.103) to C5 (0.045). At C4 the centroid fit returns 0.010, but the record does not identify it, so the forest interior is reported as the cluster whose drainage the record cannot resolve rather than as the slowest (Hollingham, 2026c, Section 5.2).

## []{#anchor-10}4.5 Water balance and apparent storage

The head-space water-balance decomposition (Table 2; Figure 9a) closes to within 1.7% of total losses at every cluster, and within 0.6% outside C5. This closure is a property of the fit, not independent evidence: a model fitted to heads alone can be expected to close the mean balance (Hollingham, 2026c). It shows that the three terms are consistent with one another at the cluster mean without an unmeasured boundary term, not that each flux is confirmed. Recharge is highest at C1 (0.276 m/month) and lowest under the plantation (0.183--0.192 m/month), and total losses track recharge closely at every cluster.

How the loss divides between drainage and atmospheric draw is not identified from heads alone (Hollingham, 2026c). It is quoted here from the SSM, which gives every coefficient. Under the SSM, drainage takes 38% of the loss at C1, 45% at C2, 56% at C3 and 61% at C5. At C4 the SSM's drainage coefficient is not significant (p = 0.45), so its share there is not identified; Tables 2 and 3 give it by difference, marked †. Drainage cannot be less than the excess of rainfall over PET, 238 mm/yr, because actual evapotranspiration cannot exceed PET and the mean change in storage over 21 years is negligible. The SSM's drainage lies above that floor at every cluster where it is identified (Table 3). Hollingham (2026c) compares the SSM's split with a water balance that takes storage from outside the fit.

**Table 2.** Mean monthly head-space water balance (m/month), SSM, 2005--2026. Identical climate forcing at every cluster (P̄ ≈ 74.4 mm/month, PET̄ ≈ 54.5 mm/month). Drainage is β₃ times the height above each cluster's fitted base level. The drainage/ET split is not identified from heads alone (Section 4.5). At C4, the SSM's β₃ is not significant (p = 0.45), so its drainage and split (†) are taken by difference, recharge less atmospheric draw, and are not estimates of β₃; its residual is therefore zero by construction and is not shown.

  ---------------------------- ---------- ----------- ---------- ------------ ---------- ----------------
  Cluster                      Recharge   Atm. draw   Drainage   Total loss   Residual   Drain % / ET %
  C1 Lake Edge                 0.276      0.166       0.110      0.277        \<0.001    40 / 60
  C2 Dune                      0.261      0.141       0.119      0.260        +0.001     46 / 54
  C3o (Western Dune, open)     0.230      0.105       0.124      0.229        +0.001     54 / 46
  C4 Main Forest               0.182      0.135       0.048†     0.181        ---†       26 / 74†
  C3f (Western Dune, forest)   0.173      0.071       0.102      0.173        \<0.001    59 / 41
  ---------------------------- ---------- ----------- ---------- ------------ ---------- ----------------

The volumetric conversion (Table 3) places every cluster under the same 891 mm/yr of rainfall, the mean over the complete years of the record. At the forested clusters canopy interception removes 214 mm/yr. Split by the SSM, drainage runs from 339 mm/yr at C1 to 544 mm/yr at C5; at C4 it is not identified. Evapotranspiration after interception runs from 133 mm/yr at C5 to 552 mm/yr at C1. A forest's total evaporative loss is I + ET: 346 mm/yr at C5, against 489 mm/yr at C2. The C5 figures are the least secure in the table. The record fixes C5's base level poorly (its intercept is not significant), its large drainage share follows from that, and a coastal forest that evaporates less than the open dune is therefore not a finding. The split is least certain at C1, where the three estimators of Figure 9b span 38--60% drainage, and most certain at C3 (56--66%).

**Table 3.** Indicative annual volumetric water balance (mm/yr). P is the RAF Valley rainfall averaged over the record, the same at every cluster. I = canopy interception (24% of P; Freeman, 2008), forested clusters only; I is part of the evaporation, not added to it (Section 3.7). ET is the evaporative loss after interception, from throughfall and the water table, so the total evaporative loss is I + ET. It is computed before rounding and can differ by one from the sum of the rounded columns. ET and drainage split the losses by the SSM's head-space ratio (Table 2). Heads alone do not identify the split; Figure 9b shows its range, from the SSM to the recession ratio (Section 4.5). At C4, where the SSM does not identify β₃, the split (†) is taken by difference (Table 2).

  ---------------------------- ----- ----- ------- ------ -------- ----------
  Cluster                      P     I     P_net   ET     I + ET   Drainage
  C1 Lake Edge                 886   0     886     533    533      353
  C2 Dune                      886   0     886     480    480      406
  C3o (Western Dune, open)     886   0     886     407    407      480
  C4 Main Forest               886   213   673     498†   710†     176†
  C3f (Western Dune, forest)   886   213   673     278    490      396
  ---------------------------- ----- ----- ------- ------ -------- ----------

![](Pictures/10000000000005BE00000640EA9072DD.jpg){width="15.983cm" height="12.6342cm"}

**Figure 9.** Water-balance decomposition by cluster: (a) the mean monthly head-space balance under the SSM (recharge against atmospheric draw and drainage); (b) the indicative volumetric partition. In (b), the hatched band spans the ET/drainage split given by the SSM and by the ratio of winter to summer recession rates; it shows how far the split depends on the reading and is not a statistical confidence interval. Forest interception is part of the evaporation, not added to it (Section 3.7).

The WTF estimates of Sₐ (Table 4; Figure 10) test independently whether the cluster contrasts reflect storage architecture or surface boundary conditions. Uncorrected, the forested-cluster event-median Sₐ values sit above the top of the open-dune range (C4: 0.321, against an open-dune maximum of 0.312; C5: 0.364), because gross rainfall overstates the recharge flux beneath the canopy. Correcting the recharge term for canopy interception brings the cluster-level event medians down to 0.256 (C4) and 0.316 (C5). C4 then falls cleanly into the open-dune range (0.210--0.312), while C5 sits just above its upper edge. Taking instead the median of the per-well estimates gives 0.253 and 0.308; the two aggregations are reported separately throughout and are not interchangeable. The β₁ route gives the same reading independently. For the open-dune clusters, LCSC/100 (the lumped catchment storage coefficient of Section 3.4; Table 1) lies inside their WTF range, and at the forested clusters, scaled to throughfall, it falls in that range too.

The correction uses a single literature fraction rather than a fitted one, so the convergence is tested against that fraction directly. The forest clusters' event medians were re-evaluated over interception fractions from 0 to 0.40 (Section 3.8). Both fall within the open-dune range only for fractions between 0.28 and 0.32: C4 for every fraction up to 0.32, C5 only from 0.28. The C4 result therefore does not depend on the particular value 0.24, while C5 sits just outside the range at that value. For C4 this is reassuring: its convergence holds for every fraction up to 0.32, which includes the measured 0.24. C5 converges only if the canopy intercepts more than the measured quarter, so its convergence is not shown. The seasonal residual analysis of Section 5.4 is an independent check, and its cross-cluster ordering is likewise inconsistent with a mis-set fraction.

Across the three open-dune clusters, the per-well Sₐ values are well described by a planar spatial trend (n = 52, R² = 0.610, residual standard deviation 0.031). Sₐ rises by 0.070 per kilometre along an azimuth of 231°, so storage increases steadily toward the south-west. Both components are significant (easting −0.054 per kilometre, northing −0.044 per kilometre, each p \< 0.001). The trend is fitted to, and reported for, the open-dune network only. The forested wells lie outside its spatial domain, and the surface is not extrapolated beneath the plantation.

The C4 result indicates that the attenuated water-table response beneath the plantation reflects the surface canopy boundary condition rather than a fundamentally different substrate. The C5 estimate is the least reliable in the network: a majority of its rising-limb events imply an event-level Sₐ at or above the porosity of dune sand, so its median is constrained by the physical-plausibility limit rather than freely estimated, and it is reported only as a weak corroborator. All Sₐ medians are two to three times the literature specific yield of dune sand (0.08--0.12), the values assumed in Table 4. They are apparent storage, not a property of the sand, and are read as upper bounds (Healy and Cook, 2002; Scanlon et al., 2002).

**Table 4.** Apparent storage coefficient Sₐ by cluster, water-table-fluctuation method, beside the assumed specific yield Sy of the sand. Event-median Sₐ; forested clusters reported uncorrected and interception-corrected.

  --------------------- ------------ ------------------------- ---------------------------
  Cluster               Sy assumed   Sₐ WTF median (uncorr.)   Sₐ WTF median (corrected)
  C1 Lake Edge          0.08         0.210                     ---
  C2 Dune               0.12         0.270                     ---
  C3 Western Residual   0.12         0.312                     ---
  C4 Main Forest        0.12         0.321                     0.256
  C5 Coastal Forest     0.12         0.364                     0.316
  --------------------- ------------ ------------------------- ---------------------------

![](Pictures/100000010000076600000616E444E17A.png){width="16.055cm" height="11.5962cm"}

**Figure 10.** Apparent storage coefficient Sₐ at each reference well, water-table-fluctuation method (the median of the well\'s events); forest wells (C4, C5) interception-corrected. Marker shape gives the cluster and colour Sₐ, over LiDAR elevation. Values change gradually across the network: neighbouring wells either side of a cluster margin differ about as much as neighbours within a cluster, so there is no step at the margins. The values are upper bounds from a lumped-parameter model, not calibrated aquifer properties.

## []{#anchor-11}4.6 Model benchmarking: SSM versus traditional linear model

Run freely over the comparison window, the SSM follows the water table far more closely than the TLM; Hollingham (2026c) gives the network results. The gain is not uniform (Figure 11). It is largest in the lake-proximal C1 Lake Edge, where head-dependent drainage is strongest (cluster median +1.02, against +0.51 at C2 and +0.31 at C3; e.g. CEH6: TLM −1.22 → SSM 0.89), and smallest under the forest (+0.26 at C4 and +0.28 at C5). At one well, in the coastal forest, the SSM scores below the TLM. The spatial pattern of the gain is therefore a non-invasive diagnostic of where head-dependent drainage governs the aquifer.

![](Pictures/10000000000006400000048B7A7A5B76.jpg){width="16.164cm" height="13.0322cm"}**Figure 11.** Iterative Nash--Sutcliffe gain of the SSM over the traditional linear model at each reference well, interpolated across the network and masked over the dune ridges (colour scale capped at 1.5); the models and the free-running protocol are set out in Hollingham (2026c).

## []{#anchor-12}4.7 Spatial coefficient structure and drainage timescales

Interpolating the per-well coefficients gives continuous surfaces (per-well ranges in Table 5; Figures 12--14) whose broad structure follows the cluster boundaries while keeping substantial variation within clusters. Recharge sensitivity β₁ is highest in the north-east around the Lake Edge wells (per-well up to 4.93) and falls across the open dune to its lowest values beneath the forest. Atmospheric draw β₂ peaks in the C4 forest interior and along the northern dune beside the ridge, and is lowest in the Coastal Forest. Drainage rate β₃ has the strongest spatial contrast of any coefficient, from the fast-draining Lake Edge (per-well up to 0.415 per month) to the near-stagnant forest interior. There, one ridge-flank well (CEH14) returns a fitted base above the ground surface, where the model does not capture the boundary condition.

**Table 5.** Per-well SSM coefficient ranges by cluster.

  ---------------------------- -------------- -------------- --------------
  Cluster                      β₁ range       β₂ range       β₃ range
  C1 Lake Edge                 3.229--4.929   2.082--3.455   0.249--0.415
  C2 Dune                      2.692--4.352   2.126--3.162   0.140--0.241
  C3o (Western Dune, open)     2.152--4.482   1.246--2.428   0.057--0.140
  C4 Main Forest               1.661--3.581   2.099--4.210   0.010--0.036
  C3f (Western Dune, forest)   1.743--2.565   1.025--1.820   0.055--0.127
  ---------------------------- -------------- -------------- --------------

![](Pictures/100000010000094B0000077E3B314DC1.png){width="14.774cm" height="11.9111cm"}

**Figure 12. **Spatial SSM coefficient atlas for the 66-well reference network, Newborough Warren: **β₁ recharge sensitivity **(mm water-table rise per mm rainfall). It is highest at the Lake Edge (C1, 3.2--4.9 mm/mm) and drops sharply at the forest boundary, consistent with 24% canopy interception. Per-well coefficients are interpolated piecewise-linearly (Delaunay) over a 2 m LiDAR DEM hillshade, with ridge and non-aquifer areas masked; well markers are coloured by cluster. (*LiDAR data: © NRW & OS)*

![](Pictures/1000000000000640000004BFE6E5DA1E.jpg){width="14.774cm" height="11.9115cm"}**Figure 13. **Spatial SSM coefficient atlas for the 66-well reference network, Newborough Warren: ***β₂ atmospheric draw **(mm water-table decline per mm PET). It is highest in the forest interior (C4, 2.1--4.2 mm/mm) and lowest in the Coastal Forest (C5, 1.0--1.8). *Per-well coefficients are interpolated piecewise-linearly (Delaunay) over a 2 m LiDAR DEM hillshade, with ridge and non-aquifer areas masked; well markers are coloured by cluster. (*LiDAR data: © NRW & OS)*

![](Pictures/1000000000000640000004B4D7FF729F.jpg){width="16.332cm" height="13.2187cm"}**Figure 14. **Spatial SSM coefficient atlas for the 66-well reference network, Newborough Warren: ***β₃ drainage rate** (% of a departure from the fitted base level recovered per month, logarithmic scale). Cluster-mean drainage is eightfold faster at the fast-draining Lake Edge (C1, 27--43% per month) than at the Coastal Forest, and slower still in the forest interior, where the record does not identify drainage (C4, no well above 4.3% per month). CEH14, whose fitted base lies above the ground surface, sits at the ridge flank. *Per-well coefficients are interpolated piecewise-linearly (Delaunay) over a 2 m LiDAR DEM hillshade, with ridge and non-aquifer areas masked; well markers are coloured by cluster. (*LiDAR data: © NRW & OS)*

The drainage coefficient sets how fast a departure from a well\'s own level decays. Figure 15 maps the mean-reversion time 1/β₃ across the network: the number of months over which a departure decays to about a third of its size. The timescale is a property of the record, not a recession towards a physical floor, and the record returns the same timescale without any model at all (Hollingham, 2026c, Section 4.7). It is not a bound on amplitude: over a summer, drainage removes only a small part of a winter excess even where the timescale is short, and the much larger seasonal fall is set by evapotranspiration (the β₂ term).

The spatial pattern follows β₃ (Figure 14). The eastern open dune recovers fastest, the western dune is intermediate, and the forest interior is slowest of all. The drainage coefficient is not identified there, however, either at the centroid or at the wells ringed in Figure 15, so their times are not estimates. C5 Coastal Forest resembles the western dune despite sharing the pine canopy, which reinforces the substrate and elevation control. Hollingham (2026c) tabulates mean-reversion times per cluster, with and without the model.

![](Pictures/100000010000075D0000061E2DE81B46.png){width="15.871cm" height="12.8435cm"}**Figure 15.** Mean-reversion time 1/β₃ (months, log scale) across the reference network, from each well\'s full-record fit under the SSM. C4 Main Forest wells are ringed: the SSM does not identify their drainage coefficient, so their times are not estimates. CEH13 (near-zero β₃) and CEH14 (drainage not defined) are excluded.

## 4.8 Substrate control within the forested zone

Within the forested zone the per-well coefficients span much of the site-wide range, and regression against elevation, distance from the ridge and easting identifies the underlying control (Table 6). Elevation dominates atmospheric draw β₂ (r = 0.964, p \< 0.001; R² = 0.929): wells higher on the ridge return systematically higher β₂. Drainage β₃ falls with elevation (r = −0.818, p \< 0.001). Both also vary with easting (β₂: r = 0.705, p = 0.005; β₃: r = −0.563, p = 0.037), though less strongly than with elevation. Distance from the ridge carries the same signal, correlating with both coefficients, but adds almost nothing to either regression once elevation is included (marginal R² gain 0.005 for β₂ and 0.001 for β₃), so elevation is the predictor these data support. Recharge β₁ has no significant relationship with elevation (p = 0.63), distance from the ridge (r = −0.435, p = 0.12) or easting (r = 0.479, p = 0.083).

β₂ does vary substantially across clusters (Table 1), but the cluster-level contrast is set by substrate, water-table depth and topographic position rather than by canopy maturation. The cleanest evidence is the C4--C5 split, a 2-fold difference in atmospheric draw within the plantation. C4 and C5 form two distinct groups rather than a continuum. They separate completely on β₂ --- C4 at 2.10--4.21, C5 at 1.03--1.82, with no overlap --- and on mean elevation (C4: 10.6 m, C5: 5.6 m; p = 0.0001). This matches the step from the elevated ridge flank, with its deeper water table and unsaturated zone, to the low coastal fringe, where the water table is shallower. The canopy is not uniform. Its density was measured at each forest well from the dated aerial imagery, as a canopy texture index (0 for the texture of open ground, 1 for that of mature conifer; values above 1 occur where understorey adds to the canopy\'s texture) in a 30 m disc around the well, on the frames before the 2017 felling. Across the fourteen wells the index ranges from 0.15 to 1.47, yet it is not significantly related to β₂ (r = 0.26, p = 0.37) or to elevation (r = 0.25, p = 0.39), while β₂ follows elevation (partial r = 0.989 given the canopy index). Holding elevation constant, canopy adds nothing (partial r = 0.09, p = 0.77), and the result is the same with 20 m and 50 m discs. C4 and C5 do not differ in canopy (medians 0.99 and 0.82). The C4--C5 separation therefore tracks elevation and water-table depth rather than canopy. The subsurface beneath the plantation is not cored; on the topographic and coefficient evidence the C4/C5 split is best read as a substrate-and-elevation discontinuity rather than an arbitrary division of a continuous canopy population.

**Table 6.** Within-forest spatial predictors of per-well SSM coefficients (n = 14). Pearson r (p).

  -------------- ------------------ ------------------ ----------------
  β₁ recharge    0.142 (0.627)      −0.435 (0.120)     0.479 (0.083)
  β₂ atm. draw   0.964 (\<0.001)    −0.860 (\<0.001)   0.705 (0.005)
  β₃ drainage    −0.818 (\<0.001)   0.743 (0.002)      −0.561 (0.037)
  -------------- ------------------ ------------------ ----------------

## 4.9 Mean water-table surface and flow field

The water table is a single mound, highest beside the bedrock ridge (mean head 13.32 m AOD at CEH14). It falls to the coastal head along Caernarfon Bay and to the river and lake levels inland (Figure 16). Left out one at a time, the wells are predicted with a median absolute error of 0.14 m in the mean state and almost no bias (−0.005 m). Flow runs outward from the high point. It runs south and south-west to Caernarfon Bay across the west and centre, north towards Llyn Rhos-Ddu from the slacks beside the lake, and east and south-east to the Afon Braint. The pattern barely changes with the state of the aquifer. The median gradient is 0.0071 in the wet state and 0.0062 in the dry, and the median flow direction at the slacks turns 4.7° between the two.

![](Pictures/10000000000006400000045FEDE74D3A.jpg){width="16.08cm" height="14.2656cm"}

**Figure 16.** The water table kriged from the dipwells in (a) the wet state (wettest tenth of months), (b) the mean state and (c) the dry state (driest tenth), with 1 m contours (m OD). Arrows show the negative head gradient, one per 100 m square, sized and coloured by the gradient; arrows more than 500 m from a dipwell are faint, because there the boundaries rather than the wells set them. (d) The change in flow direction from wet to dry. Background: LiDAR hillshade (© NRW & OS).

## []{#anchor-13}4.10 Water-balance residual at the wells

The water-balance residual is modelled losses minus modelled recharge at each well, calculated from the fitted coefficients. It closes tightly and has a small systematic negative offset. Its magnitude carries no spatial structure, but its sign tilts east--west (Figure 17). Residuals span −0.0114 to +0.0206 m/month about a median of −0.0044 m/month. Of the 65 reference wells carrying a residual, 61 lie inside ±0.01 m/month and 49 are negative; CEH14 has no SSM residual (implied base above ground). The cluster medians are negative except at C5 Coastal Forest (+0.0028 m/month), from −0.0030 m/month at C1 Lake Edge to −0.0062 m/month at C2 Dune. Residual magnitude is uncorrelated with position on either axis (Spearman ρ = 0.09 against Easting, p = 0.49; ρ = −0.10 against Northing, p = 0.43). The signed residual falls eastward (ρ = −0.35 against Easting, p = 0.005) but not with Northing (ρ = −0.10, p = 0.45).

Residuals exceed +0.02 m/month at 1 well, NW3 (+0.0206) in C2 Dune, and 16 of the 65 are positive. The next largest are CEH4 (+0.0117) and NW6 (+0.0103), both in C3 Western Residual. All three lie in the open dune rather than at the ridge. No C4 Main Forest well is positive. The largest negative residuals fall at the lake-edge wells CEH25 (−0.0114 m/month) and CEH27 (−0.0095 m/month), both in C1 Lake Edge. Two independent diagnostic tests on the monthly SSM residual returned null results: a cross-correlation lag test for distance-dependent transport from the ridge, and a seasonal climatology test for unmodelled summer evaporative demand. No unmodelled flux is required to close the balance at any cluster.

![](Pictures/100000010000074E000004D901E520C9.png){width="16.177cm" height="10.6318cm"}

**Figure 17.** SSM water-balance residual at the 65 reference wells carrying one (CEH14 has no SSM residual). Positive (red) indicates modelled losses exceeding modelled recharge; negative (blue) indicates over-prediction. The residual closes tightly across the network, with a small systematic negative offset: 61 of 65 wells lie within ±0.01 m/month and 49 are negative. One well exceeds +0.02 m/month, NW3 (+0.0206 m/month). Rainfall is gross, and climate means are taken over the same period as the mean heads. Residuals are shown at the wells alone: no interpolation between wells predicts a withheld well's residual appreciably better than the network mean, so no surface is drawn. The residual is a diagnostic of a lumped-parameter model, not the output of a calibrated continuous-flow simulation.

## 4.11 Change in the summer minimum since 2010

The summer minimum of a year is the lowest monthly level from June to September; the spring level is the mean level from February to April. Each summer minimum is paired with the spring that precedes it, and each well's two series are fitted with a straight line over 2010--2025. A well enters when both are valid in at least 14 of the 16 years (49 wells); a group's row uses its cluster-level wells (Table 7).

Since 2010 neither the spring level nor the summer minimum has a trend that outlasts the ends of the window. Over 2010--2025 the median trend of the summer minimum across the 49 wells is −1.0 mm/yr and that of the spring level +15.3 mm/yr. But the window opens on the dry spring of 2012 and closes on the wet spring of 2024. Without those two years both fall, the spring level by 8.2 mm/yr and the summer minimum by 9.4 mm/yr, and the fall is significant at no more than 2 of the 49 wells. The two move together. The network's median summer minimum has stayed between −1.29 and −0.83 m in every year, and the spring level between −0.97 and +0.01 m. The gap between a spring and the summer that follows it appears to widen over the whole window (+15.3 mm/yr, at all 49 wells). Without 2012 and 2024 it widens at 28 of the 49 (+1.1 mm/yr), no more than chance. Only at C1 Lake Edge does a widening outlast the end years (+6.4 mm/yr, at all 6 of its wells).

The record before 2010 is thinner. At the 17 wells read from 2005, the summer minimum fell over 2005--2025 by 14.4 mm/yr while the spring level did not (+0.2 mm/yr). That fall is a step, not a trend: the 2010--2025 mean lies below the 2005--2009 mean by 0.32 m for the summer minimum and by 0.24 m for the spring level, so the gap between them grew by only 0.08 m.

**Table 7.** Trend in the spring level, the summer minimum that follows it and the gap between them (median per-well OLS slope, mm/yr; positive = rising). The first three trend columns are over 2010--2025; the last three leave out the end years 2012 and 2024. Wells with both valid in at least 14 of the 16 years; group rows use cluster-level wells, so they sum to fewer than the network's 49.

  -------------------------- ------- -------- ------------- ------- -------- ------------- ------
  Group                      Wells   Spring   Summer min.   Gap     Spring   Summer min.   Gap
  C1 Lake Edge               6       +12.6    −8.2          +20.7   +0.1     −6.3          +6.4
  C2 Dune                    16      +15.6    −0.8          +14.9   −3.4     −6.5          −0.8
  C3o Western Dune, open     7       +13.8    −0.6          +14.3   −14.0    −10.0         +1.6
  C4 Main Forest             6       +28.8    +15.0         +12.6   −3.0     −7.5          +2.8
  C3f Western Dune, forest   4       +6.7     −2.2          +8.9    −12.9    −12.9         +0.2
  Network                    49      +15.3    −1.0          +15.3   −8.2     −9.4          +1.1
  -------------------------- ------- -------- ------------- ------- -------- ------------- ------

# 5. Discussion

## 5.1 Geology, land cover and the cluster structure

The five clusters map onto the documented geological structure of the site. In the dendrogram, the top Ward merge (≈0.99) separates C4 Main Forest from the other 57 wells, and the east--west division follows at ≈0.61, separating the responsive eastern open dune (C1 Lake Edge, C2 Dune) from the buffered west (C3 Western Residual with C5 Coastal Forest). That contrast reflects the difference in subsurface stratigraphy described by Stratford et al. (2007): in the east, shallow sand over till and estuarine deposits constrains storage and drives flashy water-table responses, while in the south-west a deeper sand column supports a more buffered aquifer.

The mechanistic coefficients recover this divide independently of the clustering that defined it, and they also resolve a gradient through the open dune rather than a simple binary. At one extreme, C1 Lake Edge has the highest recharge sensitivity in the network (β₁ = 3.715), the fastest drainage (−β₃ = 0.354) and the shortest mean-reversion time in the network under the SSM (2.1 months). It is a fill-and-drain regime, in which a shallow base promotes rapid lateral exchange directly with Llyn Rhos-Ddu. C2 Dune, larger than C1 and the most representative open-dune unit (19 wells), is the archetype between the end-members. Under the SSM it keeps a high recharge sensitivity (β₁ = 3.500), with drainage taking 45% of the mean loss, but its drainage decay is slower (−β₃ = 0.167) and its mean-reversion time longer (4.4 months) than those of the lake-coupled C1, reflecting open dune without a direct lake connection. C3 Western Residual is the buffered opposite. Under the SSM its recharge sensitivity lies between those of the other two open clusters (β₁ = 3.604), and it has the slowest drainage of the open clusters (−β₃ = 0.103) and the longest open-dune mean-reversion time (7.4 months). Here the deep aeolian sand attenuates both the rainfall pulse and its release. Drainage here means the recession of the water table towards its base level, not percolation through the sand: a thin sand column over clay fills and spills quickly, while a deep column stores more and releases it slowly. The forested interior fills slowly and drains most sluggishly of all. C4 Main Forest is the cluster geographically nearest the rock ridge, whose metamorphic bedrock outcrop forms its northern margin. That setting shows in its impeded drainage, which the record does not resolve well enough to quantify, and in its elevated atmospheric-draw coefficient relative to the other forested cluster (Section 5.2); it is revisited in the residual-field discussion (Section 5.4).

The gradient also bears on how best to read C3. Its membership is the most diffuse in the network: the great majority of its wells are gradationally assigned, correlating almost as strongly with the C2 Dune centroid and with the coastal forest as with their own. It is also the open-dune cluster closest to both the plantation margin and the eroding Caernarfon Bay shoreline. C3 is therefore better read as the transitional, more strongly buffered south-western continuation of the open dune than as a discrete western block. Its centre has a coherent signature (the longest open-dune mean-reversion time and the most buffered open-dune response), but its boundaries grade into both the dune and the forest.

The simplest mechanism consistent with the surface geology, though not directly observed here, is a single dipping base. An estuarine-clay base crops out on the higher eastern and southern ground, where a thin overlying sand column produces the flashy C2 response. It dips beneath the surface toward Caernarfon Bay, where a thickening sand column buffers the C3 response. This would make C2 and C3 one dipping system rather than two substrate blocks. That base is unlikely to be smooth. On the Caernarfon Bay foreshore beside the western dunes, four elongated ridges mapped from aerial imagery run north-east to south-west, the form and grain of the Irish Sea till drumlins of southern Anglesey (Hart, 1995). The sand column probably thickens and thins along that grain, so a single dipping base is at best its average shape.

The gradient within C3 is consistent with this. Across the 21 C3 wells that carry a coastal distance, recharge sensitivity β₁ rises inland (r = +0.752, p \< 0.001). The drainage coefficient has the same sign but is not significant (r = +0.338, p = 0.13), and a β₃ gradient here holds only when the drainage base is fixed in advance, so it is not reported as a finding (Hollingham, 2026c, Section 7). Sₐ falls inland, from 0.40 at the south-western margin (CEH21) to 0.22 at the north-east (D38; r = −0.80, p \< 0.001). The response therefore becomes more buffered toward the coast, the opposite of the flashier response a discharge boundary alone would produce, and grades toward the open dune at the cluster's inland edge. Because β₁ is recharge divided by storage, one control accounts for the recharge and storage gradients together: a south-westward rise in near-surface storage (Sₐ).

The storage evidence, independent of the coefficients, points the same way. Within the open dune, the Sₐ values rise on a coherent planar trend toward the south-west (Section 4.5), the direction in which a dipping base would thicken the sand column. But coastal proximity, the plantation margin and the inferred clay dip all covary along the same south-western axis, so this evidence supports the transitional reading without isolating the clay dip as its sole cause. Testing it directly would need a cored or geophysical transect (Section 5.7). The coastal-retreat reach mapped in Hollingham (2026f) takes in the C3 wells, while the C2 wells lie largely beyond it. The inland reach of the plantation's drawdown is estimated in Hollingham (2026b).

[]{#anchor-14}The clustering (Figures 4 and 5) and the mechanistic coefficients (Figures 12--14 and Table 1) show the same structure. This is consistent with a partition that reflects the aquifer rather than the linkage method. The mean-reversion time (Figure 15) orders the clusters the same way. C1 Lake Edge recovers fastest and the forest interior slowest. C5 is distinct from C4 despite sharing the same canopy.

## []{#anchor-15}5.2 Substrate versus surface control: interpreting the coefficients

[]{#anchor-16}The two forested clusters are inferred to share the deep sandy substrate of the western block, and they carry the same Corsican pine canopy. Yet they segregate into distinct units. Resolving why is central to interpreting what the SSM coefficients measure.

Within the forest zone, elevation alone explains 93% of the variance in atmospheric draw (β₂ versus elevation, r = 0.964). C4 and C5 separate completely on this axis and on mean elevation (10.6 m versus 5.6 m). C4, on the elevated ridge flank, has a deeper water table and unsaturated zone, together with weaker drainage. We interpret this deeper profile as permitting stronger atmospheric draw. C5, on the lower coastal fringe, has a shallower water table and faster drainage. The measured contrast in water-table depth and coefficient behaviour is clear.

Independent measurements at this site support that interpretation. Freeman (2008) recorded the water table beneath the Newborough plantation approximately 1.07 m below the open Warren (ANOVA p \< 0.001), with mean volumetric soil moisture there roughly half the open-dune value. She attributed the moisture contrast to the loss of capillary contact between the upper soil layers and the water table where the water table is deeper. The forest zone therefore carries an unsaturated zone that is both thicker and drier, consistent with the coefficient contrast we recover.

The substrate explanation is more secure for one cluster than the other. For C4, the ridge bedrock crops out within the forest, so the rock beneath the cluster is known; its depth and extent beneath C4 are not, without coring. But the impeded drainage there is consistent with a shallow, irregular bedrock base close beneath the wells, an inference supported by the nearby outcropping ridge, and the storage evidence within the plantation supports it directly. Across the fourteen forested wells, Sₐ falls with elevation (r = −0.93, p \< 0.001) and rises with distance from the ridge (r = +0.81, p \< 0.001): the pattern expected where a shallowing bedrock base thins the drainable sand column toward the outcrop. The relationship survives excluding the two anomalous ridge-flank wells (r = +0.79 against ridge distance with both removed). It is present in the uncorrected estimates as well as the corrected ones (r = +0.70, p = 0.005), so it is not an artefact of the canopy correction. For C5, the proposed more-uniform, deeper coastal sand is the weaker inference, resting on the coefficients and topography alone.

On that basis, the split is best read as a substrate-and-topographic-position discontinuity beneath a constant canopy, rather than an arbitrary cut through a continuum of wells.

This finding guards against a misreading of the cluster contrasts. The forested clusters carry the highest LCSC values in the network, which might be read as low aquifer drainability. But LCSC, like Sₐ, is an apparent storage: the fitted β₁ absorbs canopy interception as well as the true storage response. Part of the forest clusters' high LCSC therefore reflects the canopy reducing throughfall, not a difference in the aquifer itself.

The Sₐ estimates bear on this directly. The uncorrected forest medians exceed the open-dune range because the method counts the full rainfall total as recharge, when the canopy intercepts roughly a quarter of it. Once corrected for interception, C4's forest median (0.256) falls within the open-dune range (0.210--0.312). C5's (0.316) sits just above its upper edge, though C5's estimate is constrained by the physical-plausibility limit and is only weakly corroborative. The interpolated Sₐ surface shows no discontinuity at the cluster margins.

The effective storage inferred from the water-table response therefore varies smoothly across the site, with no step at the cluster margins. This is consistent with, though on these data not proof of, a well-mixed aeolian depositional history. The argument that the forest clusters' distinctive coefficient signature derives largely from a surface boundary condition (canopy interception), rather than from a different subsurface architecture, rests on the C4 Sₐ and the continuous Sₐ surface rather than on the ceiling-bound C5 estimate.

A form in which atmospheric draw weakens as the water table deepens was tested and not adopted (Supporting Information S13); β₂ is a depth-averaged coefficient. Lateral-drainage geometry contributes to the within-forest β₂ variation alongside substrate, but topographic position and substrate, not canopy, remain the dominant control on the cluster-level contrast. These comparisons, within and across clusters, rest on the ordering of β₂ rather than on its absolute magnitude: the fitted β₂ values are OLS estimates biased somewhat high in absolute terms, reliable as rankings rather than as quantitative atmospheric-draw rates.

## 5.3 Recharge, loss and the water balance

[]{#recharge-loss-and-the-water-balance}Decomposed under identical climate forcing, the clusters differ markedly in recharge sensitivity, and the decomposition closes the mean balance to within 1.7% of total losses at every cluster. How the loss divides is less certain. Under the SSM drainage takes the larger share at C3 and C5 (56% and 61%), and atmospheric draw at C1 and C2 (62% and 55%). C1's drainage rate, β₃, is nonetheless the largest in the network. This is not a contradiction: β₃ is a rate per metre of head above the base level, and C1's water table stands close to its base, the lake, so a fast rate yields a small flux, while the same shallow water table gives C1 the largest evaporative loss. At C4 the SSM does not identify the drainage term, so the Main Forest's split is not established on this record.

The suppression of recharge beneath the canopy has two components. Interception removes a fraction of rainfall at the crown. In addition, the profile beneath the canopy is measurably drier, so a larger storage deficit must be filled before the remainder reaches the water table; Freeman (2008) recorded roughly half the open-dune volumetric soil moisture beneath the plantation. Her felled clearing plot carried a water table statistically indistinguishable from the open Warren, which indicates that the second component is a consequence of the canopy rather than an independent property of the forest zone.

The SSM holds β₃ positive, and β₃ is significant at four clusters. At C4 it is not (p = 0.45), so the SSM does not identify the Main Forest's drainage, or its share of the loss, on this record.

Two cautions apply to the coefficients. First, the model is fitted to heads alone, and its intercept absorbs any constant offset, so in an open-boundary system the recharge coefficient can absorb unmeasured boundary fluxes (Young, 2011; Knotters and van Walsum, 1997). β₁·P should not be read as a direct measure of local precipitation reaching the water table; this is also why canopy interception is treated separately at the forested clusters (Section 3.7). Second, the atmospheric-draw coefficient is an effective parameter. Thornthwaite PET is an energy-based demand index and, unlike Penman--Monteith, does not define a reference surface. β₂ therefore folds transpiration, interception, storage and depth coupling into a single scaling between atmospheric demand and water-table response, and a formal crop-coefficient decomposition does not apply. Both cautions are consistent with the substrate interpretation above: the coefficients are diagnostic of behaviour, and their physical decomposition requires the independent Sₐ and depth-coupling evidence assembled here.

## 5.4 Boundary conditions and the water-balance residual field

[]{#anchor-17}The water-balance residual is the model's detector of cross-boundary input: where measured rainfall cannot account for the observed level, it turns positive. It is modelled losses minus modelled recharge at each well, from the fitted coefficients, and the near-closure of the balance at the cluster mean also holds in space. It lies within ±0.01 m/month at 61 of the 65 reference wells carrying a residual. Its magnitude carries no gradient across the site, and its sign falls only weakly eastward. Its cluster medians span −0.006 to +0.003 m/month. One well, NW3 in the open dune, carries such a residual above +0.02 m/month. The 16 positive residuals are largest in the open dune (NW3, CEH4, NW6) rather than at the ridge, and no C4 Main Forest well is positive. The largest negative residuals fall at the lake edge (CEH25, CEH27). On this evidence, no ridge-derived lateral input is required to close the balance, and the residual field provides no positive support for one.

Two further, independent diagnostics constrain what the record could have detected had such an input been present, and both returned null results: a cross-correlation lag analysis for distance-dependent transport from the ridge, and a seasonal climatology analysis for unmodelled summer evaporative demand. The cross-correlation null is itself qualified by sampling frequency. Monthly observations are an order of magnitude coarser than the days-to-weeks transit times expected for fracture-flow input from a metamorphic bedrock ridge, so a real ridge-derived lag could be invisible at this resolution. The null result bears on what the present record can resolve, not on whether the mechanism is operative.

The seasonal phase of the residual narrows the field further. The residual peaks in winter and early spring at the great majority of wells, and at none in summer. That is inconsistent with any vertical-flux parameterization error: systematically underestimated summer PET, an incomplete canopy-interception correction, or any under-resolved summer evaporative demand. All of these would peak in summer, when those fluxes are active. The phase is consistent instead with either a winter-phased nonlinear recharge mechanism or ridge-derived lateral input arriving during the months of greatest rainfall.

A cluster-stratified version of the same climatology shows mean winter-minus-summer residual contrasts of +8.6 mm in C3 (p\<0.001), +5.4 mm in C4 (p=0.068, marginal) and −0.3 mm in C5 (not significant). The C3 \> C4 \> C5 ordering and the magnitude of the C3 signal together rule out canopy-interception over-estimation as the sole driver of the winter--summer contrast, since the largest signal sits in a cluster with no canopy.

The residual pattern is real and reproducible, but its mechanistic attribution is unresolved, which is the appropriate stance for a lumped-parameter framework. The residual field is a structural diagnostic of where the three-term balance is insufficient, not a quantified map of lateral flux, because it also absorbs nonlinear soil-moisture dynamics, coefficient sensitivity and any systematic PET bias.

## 5.5 Long-term decline

Since 2010 no trend in the summer minimum outlasts the ends of the window, and the fall that the long-record wells show is a step between 2005--2009 and 2010--2025 (Section 4.11). How far back such a change reaches is bounded. Against Ranwell's levelled 1951--53 readings, and once the climate of the two periods is allowed for, the open slacks he measured stand today within about a decimetre of their mid-century level (−0.10 ± 0.10 m at the six sites beyond the coastal reach, over sixty-six years; Hollingham, 2026d). The step this record resolves is therefore an excursion within a near-stationary century, not the visible part of a longer trend. Near the eroding shore, part of that step is the retreat of the shoreline; Hollingham (2026b) separates that part and discusses what remains.

## 5.6 Benchmarking and transferability

[]{#anchor-18}The benchmark matters here for what it shows about the aquifer; the model's forecasts are tested in Hollingham (2026c). In one-step mode the SSM and the TLM are nearly indistinguishable, because each prediction is corrected by the previous observation. Under iterative simulation they part: the drainage term pulls the level back towards its base, and the TLM, which lacks it, drifts. The gain is largest in the lake-proximal east and smallest in the forest interior (Figure 11), so the map of the gain shows, without any invasive measurement, where head-dependent drainage governs the water table. The same paper finds that the model reproduces the seasons of a mid-century record but sets the water table too high in a drier decade, so under a lastingly drier climate it is likely to understate the fall.

This is the basis for transferability. The framework requires only four fitted parameters per well, and monthly rainfall and temperature from a single climate station. It needs no hydraulic-conductivity measurements, aquifer-thickness surfaces or lateral-flow modelling: precisely the inputs whose scarcity produced calibration difficulties for an earlier distributed model at this site (Betson et al., 2002).

The head-dependent drainage term is the methodological choice that makes this possible. It captures how drainage depends on head without calibrating the drainage geometry. Because the fitted intercept absorbs the reference level, no drainage base has to be chosen at a new site or transferred between sites (Hollingham, 2026c, Sections 2.2 and 5.3). Where the record does not identify the drainage term, as in the forest interior, the fit says so rather than returning a value set by the choice of base. Any coastal dune aquifer with a manual dipwell network and monthly rainfall and temperature from a nearby station can be parameterized in the same way. The diagnostic syntheses demonstrated here (the recession half-life, the ΔNSE gain and Sₐ together, the coefficient atlas, the residual field) follow directly from that parameterization.

## 5.7 Framework limitations

[]{#discussion}[]{#framework-limitations}The framework's strengths and its limits are two sides of the same design choice. It fits a lumped mass balance independently at each well and interpolates the results geometrically, so it does not resolve lateral groundwater flow. Its interpolated coefficient and head surfaces aggregate point responses; they are not a physical flow model. They cannot represent hydraulic coupling between clusters, the lateral redistribution of localized recharge perturbations, or the diffusive response of the aquifer to a change in boundary flux. The affinity analysis and the Darcy field show that the clusters are connected along a continuous downslope drainage pathway. Whether a signal originating in one part of the aquifer propagates to another at magnitudes below the framework's resolution therefore cannot be answered here; that is a question for a calibrated continuous-flow model.

The critical unknowns for such a model are the very quantities the present framework avoids: hydraulic conductivity, currently constrained by a single tracer test (6.0 m/day; Betson et al., 2002), and aquifer thickness, inferred from a handful of borehole logs across the site. None of the framework's outputs (SSM coefficients, WTF Sₐ estimates, the substrate-gradient interpretation and the residual field) depends on K, so a measured K would not change them. The priority field measurements for a flow model are slug tests at representative wells in each cluster and a ground-penetrating-radar survey of aquifer thickness. These would also support an independent vadose-zone test of the canopy-driven recharge-suppression signal.

The same campaign would test the structural interpretation of the C3 transition (Section 5.1). A south-west to north-east transect, carrying the Caernarfon Bay coastal-retreat rate as a covariate, would resolve the depth to the estuarine-clay base. It would establish whether the buffering gradient from east to south-west reflects a single dipping clay base (one thickening sand column) rather than two distinct substrate blocks, and would separate that structural control from the confounded coastal and plantation-margin influences.

Several further limitations qualify specific results. Monthly readings cannot isolate individual storm events, so the Sₐ estimates conflate gravity drainage with capillary-fringe release; they are upper bounds on storage, not point estimates and not the specific yield of the sand (Healy and Cook, 2002; Scanlon et al., 2002). Thornthwaite PET is a temperature-and-daylength index whose absolute magnitude is uncertain. The framework's internal consistency does not depend on it, but absolute flux estimates derived from it do.

The magnitude of the water-balance residual shows no spatial structure at the wells, and its sign only a weak east--west tilt, but its monthly series carries a reproducible winter-phased seasonal pattern. As discussed, the attribution of that pattern between a genuine lateral flux and a modelling artefact is unresolved.

The clusters describe the modern record. Grouped on their 1989--96 readings, the CCW wells did not reproduce them (Section 4.3). The difference lies with the warren wells near the sea: then they moved with the inland warren; today they move with wells on their landward side, near the forest edge. That could mean the ground changed between the two periods, or it could reflect a short early record with many readings at the bottom of the pipe, and the record cannot say which. The clusters are therefore not applied to 1989--96.

Finally, the water table follows the ground closely only once the DEM is smoothed to the scale of the dune ridges (r = 0.92 at 300 m, against 0.76 at native resolution). Topography is therefore a proxy for the regional form of the water table, co-determined with it by the underlying till and bedrock architecture. It is not a proxy for local flow paths, and DEM-derived surface routing is not a guide to groundwater flow direction.

# 6. Conclusions

This study sets out a parameter-sparse state-space framework for characterizing the hydrogeological architecture of a coastal dune aquifer from routine monitoring data. It demonstrates the framework across 88 dipwells and 21 years of monthly records at Newborough Warren. The principal conclusions are:

1.  **Five hydrogeological clusters govern site hydrology. **The Pearson affinity audit of hydrograph similarity independently supports cluster assignment for 91% (60 of 66) of reference-network wells (Section 4.3), and the cluster-level contrasts in SSM coefficients, drainage timescales and apparent storage give it a mechanistic basis. The five units are a responsive eastern block (C1 Lake Edge, C2 Dune), a buffered Western Residual (C3), and two forested clusters distinguished by topographic position and inferred substrate. C4 Main Forest, on the elevated ridge flank, has the higher atmospheric draw of the two forested clusters, and drainage the record does not identify; C5 Coastal Forest lies on the lower coastal ground. Within the forest zone, elevation alone explains 93% of the variance in atmospheric draw, identifying position and elevation, rather than canopy, as the dominant within-forest control.
2.  **The clusters describe the modern record.** Grouped on their 1989--96 readings, the 12 CCW wells matched today's clusters no better than chance (adjusted Rand index 0.03), so the clusters are not carried back to that period (Section 4.3). Within the modern record a well's nearest cluster-mate fills its missing months better than the SSM (Hollingham, 2026c).
3.  **The aquifer's storage varies smoothly, without discontinuity at the cluster margins; the cluster contrasts are surface-mediated.** Once corrected for canopy interception, the C4 forest Sₐ falls within the open-dune range, and the interpolated Sₐ surface shows no step at the margins. The C5 estimate sits just above that range and is the least reliable in the network, so it is treated as weakly corroborative. The forest clusters' distinctive coefficient signature therefore derives largely from a surface boundary condition, canopy interception suppressing recharge, rather than from a different subsurface architecture.
4.  **The model closes the water balance; heads alone do not split it.** The three-term model closes the monthly water balance to within 1.7% of total losses at every cluster, though this is a property of the fit rather than independent evidence. Heads alone do not identify the split between drainage and evapotranspiration (Hollingham, 2026c). The gain of the SSM over a traditional linear model is largest where head-dependent drainage is strongest, so the map of the gain is a non-invasive diagnostic of where that drainage governs the aquifer.
5.  **The water balance closes on average, and the magnitude of its residual shows no spatial structure at the wells.** Residuals lie within ±0.01 m/month at 61 of the 65 reference wells carrying one; their magnitude carries no gradient across the site, and their sign only a weak east--west tilt. One well, NW3 in the open dune, exceeds +0.02 m/month, and the largest positive residuals fall in the open dune rather than in the forest. No unmodelled lateral flux is required to close the balance at any cluster, and a cross-correlation lag test and a seasonal climatology test on the monthly residual likewise return null results for ridge-derived input. The monthly sampling interval is, however, coarse relative to the transit times expected of fracture flow, so the nulls bound what this record can resolve rather than excluding the mechanism. The residual field is a structural diagnostic of model adequacy, not a quantified flux map.
6.  **No trend in the summer minimum since 2010 outlasts the ends of the window.** Over 2010--2025 its median trend is −1.0 mm/yr at 49 wells. Without the dry spring of 2012 and the wet spring of 2024 it falls, with the spring level, by about 9 mm/yr, significantly at no more than 2 wells. The fall the long-record wells show is a step between 2005--2009 and 2010--2025, not a trend (Section 4.11).
7.  **The framework is transferable.** It characterizes aquifer architecture (storage, recharge sensitivity, storage decay and flow structure) from manual dipwell records and a single climate station, without coring, hydraulic testing or calibrated continuous-flow modelling. It needs no site-specific drainage base: the fitted intercept absorbs the reference level, so nothing has to be swept or transferred (Hollingham, 2026c). Its principal limitation is the converse of this strength: as a geometric aggregator of point responses, it cannot resolve cluster-to-cluster hydraulic coupling, which would need a calibrated flow model and the hydraulic-conductivity and aquifer-thickness measurements it requires.

[]{#conclusions}The companion paper (Hollingham, 2026b) quantifies the hydrological consequences of the dune-scraping and plantation-clearfell interventions undertaken at the site, within a before-after-control-impact framework.

# Source data

For review only --- every figure and table below traces to a committed file in the project repository (paths relative to outputs/, or to config.py / data/ where noted). This block lets reviewers verify each value against its producing artefact and is to be removed at production.

  --------------------------------------------------------------------------- ------------------------------------------------------------------------------------------------
  Item                                                                        Committed source
  Table 1 --- cluster mechanistic characterization                            03_state_space_model/03_03_cluster_mechanistic_coefficients.csv
  Table 2 --- mean monthly head-space water balance                           16_water_balance/16_water_bal_table.csv
  Table 3 --- annual volumetric water balance                                 16_water_balance/16_water_bal_vol_table.csv
  Table 4 --- Sₐ by cluster (WTF method)                                      17_wtf_specific_yield/17_wtf_01_sy_estimates.csv
  Table 5 --- per-well SSM coefficient ranges by cluster                      07_spatial_coefficients/07_coeff_05_cluster_ranges.csv
  Table 6 --- within-forest spatial predictors of SSM coefficients            10c_forest_zone_analysis/10c_forest_zone_correlations.csv
  Table 7 --- trend in the annual summer minimum by cluster                   14_climate_projections/14_summer_trend_stats.csv
  Figure 1 --- site topography, geology and monitoring network                01_locations.csv (+ DEM/KML in data/geo/)
  Figure 2 --- climate forcing over the monitoring period                     01_climate.csv
  Figure 3 --- summer-temperature record                                      00_climate_summary/00_03_summer_warming_stats.csv
  Figure 4 --- Ward\'s dendrogram                                             02_clustering/02_07_cluster_membership_k5.csv
  Figure 5 --- spatial cluster distribution (Pearson affinity)                05_pear_membership_audit.csv (+ 01_locations.csv)
  Figure 6 --- cluster-centroid hydrographs and amplitudes                    02_clustering/02_09_cluster_amplitude_summary.csv
  Figure 7 --- the clusters before and from January 2018                      02_clustering/02_14_period_split.csv; 02_clustering/02_15_period_split_by_cluster.csv
  Figure 8 --- the CCW wells by today's cluster and their 1989--96 grouping   51_cluster_gap_fill/51_01_ccw_cross_decade.csv
  Figure 9 --- water-balance decomposition by cluster                         16_water_balance/16_water_bal_table.csv
  Figure 10 --- WTF Sₐ surface                                                18_wtf_spatial/18_wtf_01_well_sy_estimates.csv
  Figure 11 --- SSM-over-TLM Nash--Sutcliffe improvement                      08_model_benchmarking/08_perwell_nse.csv
  Figure 12 --- β₁ recharge-sensitivity surface                               07_spatial_coefficients/07_coeff_maps_data.csv
  Figure 13 --- β₂ atmospheric-draw surface                                   07_spatial_coefficients/07_coeff_maps_data.csv
  Figure 14 --- β₃ drainage-rate surface                                      07_spatial_coefficients/07_coeff_maps_data.csv
  Figure 15 --- mean-reversion time 1/β₃                                      18_wtf_spatial/18_wtf_05_storage_drainage_index.csv
  Figure 16 --- kriged water table and flow arrows                            01b_water_table/01b_01_water_table_flow.png (kriged from the dipwells; 01b_report_numbers.csv)
  Figure 17 --- SSM water-balance residual at the wells                       20_spatial_figures/20_residual_perwell.csv
  --------------------------------------------------------------------------- ------------------------------------------------------------------------------------------------

# Declaration of generative AI and AI-assisted technologies in the manuscript preparation process

During the preparation of this work the author used Anthropic's Claude (successive Claude Opus and Claude Fable models, accessed through the Claude desktop application) for substantial drafting and editing of the manuscript text: composing prose from the author's analytical outputs and decisions, structuring and restructuring sections, and correcting the text against the study's committed analytical outputs. The conception and design of the study, the twenty-one-year manual dipwell record on which it rests, the analytical decisions, and the interpretation of the results are the author's own. Numerical values in the manuscript were verified against the committed outputs of the analysis pipeline, and a decision log records the methodological and editorial calls made by the author during the work. After using this tool the author reviewed and edited the content as needed and takes full responsibility for the content of the published article.

# []{#anchor-19}References

> Akaike, H. (1974) A new look at the statistical model identification. *IEEE Transactions on Automatic Control* 19(6), 716--723. doi:10.1109/TAC.1974.1100705

> Bear, J. (1972) *Dynamics of Fluids in Porous Media.* New York: American Elsevier.

> Betson, M., Connell, L. and Bristow, C. (2002) Groundwater Modelling of Newborough Warren. In: Bristow, C. (ed.) *The Impact of Forestry on Coastal Geomorphology at Newborough Warren/Ynys Llanddwyn NNR, SSSI, pSAC. Volume 5: Hydrogeology.* Report to the Countryside Council for Wales, Contract FC 73-05-18. Department of Geological Sciences, UCL, and School of Earth Sciences, Birkbeck, University of London, July 2002.

> Curreli, A., Wallace, H., Freeman, C., Hollingham, M., Stratford, C., Johnson, H. and Jones, L. (2013) Eco-hydrological requirements of dune slack vegetation and the implications of climate change. *Science of the Total Environment* 443, 910--919. doi:10.1016/j.scitotenv.2012.11.035

> Davy, A.J., Grootjans, A.P., Hiscock, K. and Petersen, J. (2006) *Development of Eco-Hydrological Guidelines for Dune Habitats --- Phase 1.* English Nature Research Reports No. 696. Peterborough: English Nature.

> Desbarats, A.J., Logan, C.E., Hinton, M.J. and Sharpe, D.R. (2002) On the kriging of water table elevations using collateral information from a digital elevation model. *Journal of Hydrology* 255(1--4), 25--38. doi:10.1016/S0022-1694(01)00504-2

> Fetter, C.W. (2001) *Applied Hydrogeology* (4th ed.). Upper Saddle River, NJ: Prentice Hall.

> Forgrave, A. (2020) Dramatic pictures show the beautiful little corner of North Wales that's fast being lost to the sea. *North Wales Live / Daily Post,* 22 January 2020.

> Freeman, S. (2008) *The hydrological impact of Corsican pine plantation on the dune system at Newborough Warren, Anglesey.* Unpublished BSc Honours dissertation, University of Wales, Bangor.

> Freeze, R.A. and Cherry, J.A. (1979) *Groundwater.* Englewood Cliffs, NJ: Prentice-Hall.

> Gerla, P.J. (2019) Monitoring and modeling the effect of agricultural drainage and recent channel incision on adjacent groundwater-dependent ecosystems. *Water* 11(4), 863. doi:10.3390/w11040863

> Hart, J.K. (1995) Drumlin formation in southern Anglesey and Arvon, northwest Wales. *Journal of Quaternary Science* 10(1), 3--14. doi:10.1002/jqs.3390100103

> Healy, R.W. and Cook, P.G. (2002) Using groundwater levels to estimate recharge. *Hydrogeology Journal* 10(1), 91--109. doi:10.1007/s10040-001-0178-0

> Hollingham, M. (2026b) Hydrological response of a coastal dune aquifer to plantation clearfell and dune scraping: a BACI analysis of a 21-year manual record. *In preparation.*

> Hollingham, M. (2026c) One model for a dune water table: what a monthly linear-reservoir model fitted to dipwell levels can forecast, and how far to trust it. *In preparation.*

> Hollingham, M. (2026d) Hydrogeological Dynamics, Behavioural Clustering and Management Intervention Analysis at Newborough Warren Coastal Sand Dune Aquifer, Wales. Technical report, October 2026. https://newbroman.github.io/Newborough_Hydrology/

> Hollingham, M. (2026f) Coastal retreat draws down a dune aquifer: separating shoreline erosion from climate in a 21-year dipwell record. In preparation.

> Knotters, M. and van Walsum, P.E.V. (1997) Estimating fluctuation quantities from time series of water-table depths using models with a stochastic component. *Journal of Hydrology* 197(1--4), 25--46. doi:10.1016/S0022-1694(96)03278-7

> Pye, K. and Blott, S.J. (2024) *Dune rejuvenation AfterLIFE options for Twyni Penrhos, Newborough.* NRW Evidence Report No. 787, 73 pp. Bangor: Natural Resources Wales.

> Ranwell, D.S. (1958) Movement of vegetated sand dunes at Newborough Warren, Anglesey. *Journal of Ecology* 46, 83--100.

> Ranwell, D.S. (1959) Newborough Warren, Anglesey. I. The dune system and dune slack habitat. *Journal of Ecology* 47, 571--601.

> Rao, A.R. and Srinivas, V.V. (2006) Regionalization of watersheds by fuzzy cluster analysis. *Journal of Hydrology* 318(1--4), 57--79.

> Rao, P., Wang, Y., Liu, Y., Wang, X., Hou, Y., Pan, S., Wang, F. and Zhu, D. (2022) A comparison of multiple methods for mapping groundwater levels in the Mu Us Sandy Land, China. *Journal of Hydrology: Regional Studies* 43, 101189. doi:10.1016/j.ejrh.2022.101189

> Rhind, P.M., Blackstock, T.H., Hardy, H.S., Jones, R.E. and Sandison, W. (2001) The evolution of Newborough Warren dune system with particular reference to the past four decades. In: Houston, J.A., Edmondson, S.E. and Rooney, P.J. (eds) *Coastal Dune Management.* Liverpool: Liverpool University Press, pp. 345--379.

> Robins, N.S., Pye, K. and Wallace, H. (2013) Dynamic coastal dune spit: the impact of morphological change on dune slacks at Whiteford Burrows, South Wales, UK. Journal of Coastal Conservation 17(3), 473--482. doi:10.1007/s11852-013-0245-4

> Rousseeuw, P.J. (1987) Silhouettes: a graphical aid to the interpretation and validation of cluster analysis. *Journal of Computational and Applied Mathematics* 20(1), 53--65. doi:10.1016/0377-0427(87)90125-7

> Scanlon, B.R., Healy, R.W. and Cook, P.G. (2002) Choosing appropriate techniques for quantifying groundwater recharge. *Hydrogeology Journal* 10(1), 18--39. doi:10.1007/s10040-001-0176-2

> Stratford, C., Ratcliffe, J., Hughes, A.G., Roberts, J. and Robins, N.S. (2007) Complex interaction between shallow groundwater and changing woodland, surface water, grazing and other influences in partly wooded duneland in Anglesey, Wales. In: Ribeiro, L., Chambel, A. and Condesso de Melo, M.T. (eds) *IAH 35th Congress, Groundwater and Ecosystems,* Lisbon.

> UKHO (2026) *Admiralty Tide Tables, Volume 1B* (NP201B-26). Taunton: United Kingdom Hydrographic Office.

> Varouchakis, E.A. and Hristopulos, D.T. (2013) Comparison of stochastic and deterministic methods for mapping groundwater level spatial variability in sparsely monitored basins. *Environmental Monitoring and Assessment* 185(1), 1--19. doi:10.1007/s10661-012-2527-y

> Ward, J.H. (1963) Hierarchical grouping to optimize an objective function. *Journal of the American Statistical Association* 58(301), 236--244.

> Young, P.C. (2011) *Recursive Estimation and Time-Series Analysis: An Introduction for the Student and Practitioner.* Berlin: Springer.
