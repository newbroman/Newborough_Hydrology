<!-- GENERATED MIRROR of docs/papers/paper_U/PaperU_v1_7.odt — do not edit. source-sha256=d9be8af88df0883c pandoc=3.1.3 -->
<!--      Regenerate with: python3 tools/refresh_mirrors.py -->

Mapping a sand-dune aquifer with hydrographs: units of water-table behaviour at Newborough Warren

M. Hollingham

Draft --- 2026

# Abstract

**Study region:** Newborough Warren, Anglesey, Wales: a coastal dune aquifer read monthly at 88 manual dipwells since 2005.

**Study focus:** Dune-slack vegetation depends on water-table depth within a few tens of centimetres, yet distributed flow models need conductivity and thickness fields that are poorly constrained. We ask how much of a dune aquifer\'s architecture routine dipwell records can resolve. Hierarchical clustering of hydrograph dynamics is coupled to a three-term state-space model of recharge, atmospheric draw and head-dependent drainage, fitted at each well from monthly rainfall and temperature, without coring, hydraulic testing or flow-model calibration.

**New hydrological insights for the region:** The records from 2010 resolve four units of water-table behaviour: a lake edge, an eastern dune, a western dune and a forest. They are a cut of a continuum: 14 of 66 reference wells lie on a boundary. They hold across the two halves of the record, but not back to 1989--96. Their fitted coefficients alone return 84--97 % of wells to their own cluster, at every boundary-well cutoff tested.

**Keywords:** coastal dune aquifer; dune slack; state-space model; apparent specific yield; groundwater characterization

Highlights

-   Hydrograph analysis resolves four aquifer units, one split by vegetation cover
-   Fitted model coefficients alone return 84--97 % of wells to their own cluster
-   Hand-read dipwells and public weather records suffice: no coring or flow model

# 1. Introduction

[]{#introduction}Coastal dune slacks are among the most hydrologically sensitive habitats in north-west Europe. They are defined by a water table that fluctuates seasonally within a narrow envelope. The wet- and dry-slack vegetation communities of conservation interest occupy a band of summer-minimum depth only a few tens of centimetres wide (Davy et al., 2006; Curreli et al., 2013). Groundwater, not surface management, sets that envelope. Understanding the conservation status of a dune system therefore needs a quantitative account of how its aquifer fills, stores and releases water: how recharge reaches the water table, how evaporative demand and lateral drainage remove it, and how these processes vary across the site\'s geomorphological range.

Conventional hydrogeological methods struggle to characterize that architecture in dunes. Distributed groundwater models of the MODFLOW family need hydraulic conductivity fields, aquifer-thickness surfaces and boundary fluxes, which are expensive to measure and poorly constrained in unconsolidated, rapidly transmissive dune sand. An earlier distributed model of Newborough Warren met exactly these calibration difficulties (Betson et al., 2002). Slug and pumping tests sample only the ground immediately around a borehole, and interpolating a parameter field across several square kilometres of dunes needs dense borehole networks that are rarely available.

Yet many dune sites are monitored, often for decades, with low-cost instruments that distributed models cannot use directly: manual dipwells read monthly, and a nearby meteorological station. This paper asks a methodological question. Can that routine record, on its own, resolve some of the hydrogeological architecture of a dune aquifer --- its storage, recharge sensitivity and drainage behaviour? And can it do so in enough spatial detail to support conservation interpretation, without coring, hydraulic testing or calibrated continuous-flow modelling?

This paper develops such a framework. At its core is the fitted-level model of Hollingham (2026c): a three-term monthly state-space model (SSM), fitted separately at each well. It splits the monthly change in water-table position into three terms. Recharge is proportional to rainfall. Atmospheric draw is proportional to potential evapotranspiration. Head-dependent drainage is proportional to the height of the water table above a level, the fitted level, which is estimated with the other coefficients rather than fixed in advance. That paper sets out the model and tests its forecasts. Here the model is a characterization tool. Each of its three fitted coefficients can be interpreted: recharge sensitivity, atmospheric draw, and the rate at which the water table returns to its own mean. The only forcing they need is monthly rainfall and temperature from public weather records.

Around this core we build several characterizations that check one another. First, before any model is fitted, hierarchical clustering of hydrograph *dynamics* divides the network into spatially coherent units of water-table behaviour. Its correlation-based distance separates temporal behaviour from absolute water-table elevation. The clusters are then tested three ways: on each half of the record alone, against readings from 1989--96, and against the fitted coefficients, which never see the cluster labels. A pattern-matching affinity analysis extends the classification to wells with shorter records.

The site is Newborough Warren, a coastal dune system on Anglesey, north-west Wales. Its 88 dipwells have been read monthly since 2005, and they span the site from lake-margin and open-dune slacks to a mature conifer plantation on the landward flank. The analysis uses the record from January 2010 (Section 3.1). The network is dense enough to test whether the framework recovers structure that is visible in the raw hydrographs, and varied enough to span a shallow, fast-cycling open dune and a slower-draining forest.

The objectives of this paper are therefore: (i) to apply the state-space model of Hollingham (2026c) as a characterization framework; (ii) to test whether hydrograph-dynamics clustering and mechanistic SSM coefficients agree on one picture of the units of water-table behaviour; and (iii) to assess the framework\'s transferability to other dune systems monitored by routine dipwell networks.

# []{#anchor}2. Study site

Newborough Warren occupies the south-western tip of the Isle of Anglesey in north-west Wales (Figure 1). The modern dune system is a late-Holocene feature. The present dunes developed over previously cleared agricultural land following storms in 1330 (Ranwell, 1958; Rhind et al., 2001). The site has no perennial surface drainage. Flow lines shown on later figures are DEM-derived flow-accumulation paths, included for spatial reference.

Weakly permeable glacial till underlies the dune field and forms the effective base of the sand aquifer. A bedrock ridge, demarked by the 20 m AOD contour, trends south-south-west to north-north-east. It forms the northern boundary of the study area and outcrops within the northern plantation. The hydrological study area is defined by the extent of the DEM-derived flow network and covers approximately 865 ha. The dipwell network spans a core zone of roughly 720 ha within it, lying entirely on the south-eastern flank of the ridge. Dune terrain on the north-western flank drains toward the Malltraeth estuary. It is hydrologically separate and is not considered here.

The substrate divides the aquifer south-east of the ridge into two contrasting blocks (Stratford et al., 2007). In the east, shallow sand over till and estuarine deposits constrains storage and produces a responsive, flashy water-table regime. In the west, deep aeolian sand has built up over a broader platform, allowing substantial groundwater storage and strongly buffered seasonal fluctuations. The present data do not resolve the cause of this east--west contrast (Section 5.1). It may reflect two distinct substrate bodies, or a single estuarine-clay base that crops out on the higher eastern and southern ground and dips beneath the surface toward Caernarfon Bay, thinning the sand column in the east and thickening it toward the south-west.

The aquifer discharges principally across the south-western foreshore of Caernarfon Bay and the southern and eastern coast of the Menai Strait. Llyn Rhos-Ddu, a small lake within the warren, acts as a near-fixed-head body. Its level is managed: a sluice on its outflow is maintained to counteract the deepening of the river below it (NRW, 2022), and drainage works are carried out periodically in the Pen-lôn area, towards the Afon Braint. The lake is part of the water table, where it comes to the surface on a slope: groundwater enters it from the higher ground to the south and south-west, and it drains on through its outflow. So it is connected to the groundwater and is also a drain for it, the dominant one for the immediately adjacent wells. Its level stays below that of the groundwater around it (Stratford et al., 2007): of the six wells nearest the gauge, all but one stood above the lake in every month from November 2010 to February 2026, and CEH6, the closest, fell below it only in a few dry-season months, by at most 0.09 m.

The north of the study area is managed plantation, mostly mature Corsican pine. It enters this analysis only as a land-cover boundary condition: its canopy intercepts part of the rainfall before it reaches the ground. Each well is classed once, as open or forest, by the plantation boundary, and keeps that class throughout. This is an approximation: the compartments replanted in 2002 grew from near-open ground to closed canopy during the record. The dune-slack communities of the open system are classified under the National Vegetation Classification as SD15b (wet slack) and SD16 (dry slack). Their community-mean water-table levels (Curreli et al., 2013) give the ecological reference frame for the site but are not used analytically in this paper.

![](Pictures/1000000000000640000005955E7F5B3D.jpg){width="16.073cm" height="14.355cm"}

**Figure 1.** Site topography, geology and monitoring network at Newborough Warren. (Digital elevation model with rock ridge, forest boundary and watershed boundary. No perennial surface streams are present on site. LiDAR data: © NRW & OS.)

# 3. Data and methods

## 3.1 Groundwater and climate records

[]{#groundwater-and-climate-records}The main dataset is a network of manually read dipwells. Water-table elevation is read roughly monthly, at the end of each month, and represents the level for the month just ended. By field convention, a reading on or before the fifteenth is assigned to the previous month and a later reading to the same month. Every monthly series is therefore indexed by the month the reading belongs to, not the day it was taken. Wells with long enough records form the reference network used for model fitting. The remaining wells, with shorter records, form an extended network classified by pattern matching (Section 3.3). Water levels are expressed in metres above ordnance datum and, for the state-space model, as depth below the ground surface at each well. Ground level at each well is the 2010 differential-GPS (DGPS) survey at 78 wells and the LiDAR terrain model at the other 21, so the terrain model\'s own error reaches only those wells and the quantities read from the raster. Sampled at the DGPS wells, the Welsh Government LiDAR terrain model (10 m, flown 2021--2022) reads high, with a vertical RMSE of 0.82 m: consistently on open dune (+0.37 m, SD 0.19 m), for a reason not established (low vegetation classified as ground, ground change in the 11--12 years since the survey, or a datum difference; not the pipe upstand), and erratically under the plantation (RMSE 1.49 m), where every well more than 1 m out lies. A single missed month between two readings is bridged by linear interpolation; longer gaps are left empty. The wells have been read since 2005. Levels in 2005--2009 stood high, and from 2010 they stood lower, by most near the coast. The clusters and every model fit therefore use the record from January 2010 to February 2026, and the earlier years are reported only as that high stand (Figure 4b).

Climate forcing comes from two public weather records. From July 1991 to December 2025 the monthly rainfall is that of the gauge at Llanfaglan, 6 km away across the Menai Strait; before and after, it is RAF Valley\'s, 16 km away. Both are scaled to the total that a gauge in Newborough Forest caught over 1961--76, 1.16 times RAF Valley\'s. The timing of the wet and dry months decides how well the model follows a well; the total sets only the size of β₁. Potential evapotranspiration (PET) is computed by the Thornthwaite method from RAF Valley\'s monthly mean temperature and latitude, with the heat index summed over the trailing twelve months rather than the calendar year so that it is defined for a record that does not end in December. Thornthwaite PET is an empirical index of atmospheric evaporative demand. Unlike Penman--Monteith, it defines no specific reference surface, which affects how the atmospheric-draw coefficient is read (Hollingham, 2026c, Section 5.2). Rainfall and PET are totals for the same calendar month as the water-table change they are paired with. Consistent with the end-of-month readings, no rainfall lag is applied.

## 3.2 Hierarchical clustering of hydrograph dynamics

[]{#anchor}Agglomerative hierarchical clustering with Ward\'s minimum-variance linkage (Ward, 1963) divides the reference network into hydrogeologically distinct zones. Each well\'s hydrograph, from January 2010 to February 2026, is standardized, and the distance between two wells is √(2(1 − r)), where r is the Pearson correlation of their series. This is the Euclidean distance between standardized series, which Ward\'s linkage requires. It compares the *shape* of seasonal and inter-annual water-table change and discards absolute elevation, so two wells that rise and fall together count as similar whatever their mean depth. The clustering therefore separates the dynamic hydrogeological signature --- the timing and relative amplitude of filling and draining --- from the topographic offset between wells.

Three measures are computed for every number of clusters k from 2 to 10: the mean silhouette coefficient (Rousseeuw, 1987), the Calinski--Harabasz index, and the height at which Ward\'s linkage makes each merge. The silhouette is highest at two clusters and the Calinski--Harabasz index at three, and neither is taken as the choice: the wells form a continuum, not separate groups. The ratio of one merge height to the next does not settle it either, because it moves between two, three and four clusters when the record is resampled. Four are taken, for how well each cluster holds together when the wells are resampled and for what each corresponds to on the ground (Section 4.2). The record is also resampled in whole years. To test the top of the tree, it is redrawn on 1,000 resamples of the record in blocks of 12 months.

Membership is then checked by resampling. The clustering is repeated on 10,000 resamples of the record, drawn in whole years, and each well\'s margin is the share of resamples in which it sits with its own cluster, less the share in which it sits with the nearest other cluster. A well with a negative margin is placed in the other cluster. A margin is only as firm as the years behind it, so each is given a standard error by leaving out one year at a time and repeating the resampling. A well is a boundary well when its margin is not significantly above zero: when it is no more than 1.645 standard errors, the one-sided 95% level. On this record the boundary wells\' margins lie at most 0.95 standard errors above zero and the members\' at least 2.11, so no well sits near the line. Boundary wells are kept on every map and in every per-well analysis, but cluster-level quantities --- the mean hydrographs, the coefficients, the water balance and the cluster storage estimates --- are computed without them.

The clusters describe hydrogeology. Land cover is a second level, set from the plantation boundary and not by the clustering. Only one cluster holds both covers, and its cluster-level quantities are given for its open wells and its forest wells separately. A well inside the December 2017 clearfell or the 1995 broadleaf restock, or within 50 m of either, is an edge well and is left out of that open--forest comparison.

Each cluster is then described by its seasonal amplitude: the range between the 10th and 90th percentiles of each well\'s monthly water level from January 2010, with the median taken over the cluster\'s wells (Figure 4). Amplitude plays no part in forming the clusters or in choosing their number: the correlation distance discards it. Section 3.4 repeats the clustering on parts of the record, to test whether the clusters hold in time.

## 3.3 Network extension by Pearson affinity analysis

[]{#anchor-1}Pearson affinity analysis extends the classification from the reference network to the wells with shorter records. Unlike the mechanistic models, it works on the raw observed series, with no model fitted. Each well\'s hydrograph is correlated with every cluster centroid, and the well joins the cluster it correlates with most strongly. The extended-network wells are classified for spatial completeness and are not used in the cluster-level mechanistic fits.

## 3.4 Tests of the clusters

Three tests ask whether the clusters are a property of the ground, or of the years in which it was read and the method that formed them.

First, the record was split at January 2018, the month after the clearfell. The record runs from January 2010 to February 2026; the first half is 96 months, to December 2017, and the second 98 months. The clustering of Section 3.2 was repeated on each half alone, including its placement by the bootstrap consensus. A well entered a half only with at least two full seasonal cycles in it, and all 66 reference wells did. The two partitions were compared with each other, and each with the partition of the record from 2010, by the adjusted Rand index (0 for chance, 1 for identical). Significance came from 1,000 random relabellings. The agreement was also set against what two random halves of the record give: each half is made of whole twelve-month blocks drawn at random, so that a season is never split.

Second, we asked whether the clusters held in the past. The Countryside Council for Wales (CCW) read some of today\'s wells from 1989 to 1996. We grouped those wells on their 1989--96 readings alone, by the method of Section 3.2, and compared the groups with today\'s clusters. Agreement was scored by the adjusted Rand index and checked against random groupings. By a rule set before the test, the clusters count as having held only if agreement beats chance (p \< 0.05) and at least two-thirds of the pairs of wells that share a cluster today were grouped together then. As a check on the method, the same wells were also grouped on their modern readings.

Third, each well\'s fitted coefficients were compared with its cluster\'s. The three per-well coefficients of the fitted-level model (Hollingham, 2026c, Section 3.3), β₁, β₂ and β₃, were standardized across the wells, so that each counts equally. Each well was then left out in turn; each cluster\'s centre was taken as the mean coefficients of its remaining wells, and the well was assigned to the cluster whose centre lay nearest on the three coefficients together. The share of wells returned to their own cluster is set against the share that random relabellings of the clusters return. Each coefficient was also tested on its own, by the share of its variance that lies between the clusters (η²), against the same relabellings. The centres come from the per-well fits, not from fits to the cluster-mean hydrographs, so that a well is compared with wells fitted over the same months and a centre can be formed without the well under test. The coefficients never see the cluster labels, but they come from the same hydrographs: the test is independent of the labels, not of the data. It is scored on the cluster-level wells, and repeated with the boundary wells defined at every distinct consensus-margin cutoff from 0 to the network median (30 cutoffs; Script 07), so that no coefficient result rests on the cutoff. The wells were also clustered on their coefficients alone, by Ward\'s linkage into four groups; that grouping did not hold steady across the cutoffs (adjusted Rand index 0.28 to 0.80) and is not the measure reported.

## 3.5 Computational implementation

[]{#data-and-methods}[]{#computational-implementation}All pre-processing, statistical modelling and spatial mapping run as a numbered, sequential Python pipeline, using pandas and NumPy for time series and statsmodels for model fitting. Spatial interpolation and rendering use a LiDAR DEM. The state-space alignment and the drainage term are written once, in a shared model-utilities module that every SSM-fitting script calls, so all downstream analyses are consistent with the cluster-level fits. Running the published scripts in sequence reproduces the pipeline and its outputs.

# []{#anchor-2}4. Results

## []{#anchor-2}4.1 Well-network characterization

The reference network comprises 66 wells with monthly water-table records; their median record is 192 months. It is supplemented by 22 extended-network wells with shorter records, 19 of which share enough record with the reference wells to be classified by pattern matching (Section 4.3). This gives the spatial density needed to distinguish cluster-scale behaviour from site-wide climate forcing.

## []{#anchor-3}4.2 Units of water-table behaviour

Clustering the standardized hydrograph dynamics by Ward\'s linkage on the correlation distance resolves four spatially coherent units (Figure 2). They are a lake-margin unit (C1 Lake Edge, 7 wells), an open-dune unit (C2 Dune, 26), a western unit on deeper sand (C3 Western Dune, 24) and a unit beneath the pine plantation on the elevated ridge flank (C4 Main Forest, 9) (Figure 3). The wells form a continuum, not four separate populations: the silhouette is highest at two clusters (0.42) and low at every cut (0.28 at four). The divisions that give four clusters are made at linkage heights of 2.34, 1.75 and 1.13 (Figure 2). A fifth cluster would split off at 0.87 and a sixth at 0.69. The fifth only divides the Western Dune, and one of its two parts holds together less well when the wells are resampled (median co-assignment 0.61) than the whole (0.74), so four are taken.

The two upper divisions of the tree are close to a tie. One separates the Main Forest from the other 57 wells (linkage distance 2.34), the other the Western Dune from the east, C1 and C2 (1.75). On the full record the forest separates first; on records resampled in 12-month blocks the first split lies nearer east against west in two trees of three (66 %). We do not interpret the order. The east--west division recovers the broad substrate contrast between the responsive, storage-limited east and the buffered, deeper-sand south-west (Stratford et al., 2007). The Lake Edge separates from the Dune at 1.13. The Western Dune is the only cluster under more than one land cover: 17 of its wells are in the open and 7 under forest. The forest wells on the low coastal fringe therefore group with the open western dune, not with the Main Forest, though they share its pine canopy. Where a quantity depends on the cover, the Western Dune is reported as its open wells (C3o) and its forest wells (C3f); these are two groups of one cluster, not a fifth cluster. 14 wells lie close to a cluster margin by the rule of Section 3.2. They are called boundary wells, are marked on every map, and are left out of the cluster-level fits. Figure 4 shows the cluster-mean hydrographs and seasonal amplitudes. Figure 5 shows each well\'s record beside its group\'s mean. Most C2 wells follow the mean closely; the two that sit about 1 m lower, CEH10 and L7, differ in level, not in timing. The median seasonal amplitude is 0.94 m at C1, 0.98 m at C2, 0.91 m at the Western Dune\'s open wells, 0.78 m at its forest wells, and 1.09 m at C4. Wells within a group differ: from 2018 the largest amplitude in a group is 1.4 to 2.0 times the smallest.

![](Pictures/NRG_02_01_dendrogram.jpg){width="16.242cm" height="8.771cm"}![](Pictures/10000000000006400000023BAAACB04C.jpg){width="16.54cm" height="4.3107cm"}

**Figure 2.** Hierarchical clustering of hydrograph dynamics: Ward\'s dendrogram (upper) and, for 2 to 10 clusters, the Ward merge height, the silhouette coefficient and the Calinski--Harabasz index (lower). The dashed line marks the four clusters taken. Branches and names are coloured by Ward\'s cut; CEH10, D9, D38 and T41A, which the bootstrap consensus places in C2 (Section 3.2), are starred and named in C2\'s colour.

![](Pictures/NRG_02_17_membership_margin_map.jpg){width="15.84cm" height="12.494cm"}

**Figure 3.** Cluster membership by consensus margin, reference network (66 wells). Colour is the unit of water-table behaviour. A well\'s margin is the share of year-block resamples in which it falls with its own cluster, less the share in which it falls with the nearest other cluster (Section 3.2). Filled circles: members. Hollow circles: boundary wells (margin not significantly above zero, no more than 1.645 standard errors, or placed in their cluster by the resampling), named with their margin. Black rings: edge wells, within 50 m of the clearfell or the broadleaf restock.

![](Pictures/NRG_02_03_cluster_hydrographs_wb.jpg){width="15.96cm" height="10.001cm"}

**Figure 4.** (a) The levelled cumulative water balance, P − PET, and its 12-month mean; (b) the cluster-mean hydrographs, March 2005 -- December 2025. Each line is the mean of a group\'s cluster-level wells; the Western Dune is shown as its open and its forest wells. The vertical line marks January 2010, where the clustering and the model fits begin; the cluster mean levels quoted in the text are over January 2010 -- December 2025.

![](Pictures/NRG_02_03b_cluster_spaghetti.jpg){width="15.96cm" height="16.183cm"}

**Figure 5.** Water level at every reference well by group, January 2010 -- December 2025. Thin lines: single wells; dark dashed lines: boundary wells. Bold line: the mean of the group\'s cluster-level wells. Levels are relative to ground. Membership is set by the timing of each hydrograph, not its level, so a well can sit below its group\'s mean and still belong to it (L7 in C2, CEH17 in C3f).

## 4.3 Membership and coefficient checks of the cluster structure

[]{#anchor-4}Of the 66 reference wells, 52 are members of their clusters and 14 are boundary wells (Figure 3). All but one of the boundary wells lie between C2 Dune and the Western Dune; the other, CEH11, lies between C1 Lake Edge and C2 Dune. That is consistent with gradational, not sharp, boundaries in a contiguous, highly transmissive sand aquifer (Rao and Srinivas, 2006). Of the 22 extended-network wells, 19 share enough record with the reference wells to be assigned by their correlation with the cluster means.

The fitted coefficients give a second check, the third test of Section 3.4. It is independent of the cluster labels though not of the data. Compared on β₁, β₂ and β₃ together, a left-out well\'s coefficients lie nearest its own cluster\'s in 88 % of cases among the 51 cluster-level wells, against 25 % by chance (p \< 0.001). Taken one at a time, each coefficient separates the clusters beyond chance: the share of its variance that lies between the clusters is 0.50 for β₁, 0.53 for β₂ and 0.91 for β₃, against at most 0.06 by chance (p \< 0.001 for each). Drainage separates them most. With the boundary wells defined at any of the 30 cutoffs the left-out share is 84--97 %, and the groups\' mean coefficients keep their order where the groups differ: the pairs that swap are the forest groups C4 and C3f on β₁, C2 and C4 on β₂, and C3o and C3f on β₃, the last two pairs being close. Other orders change only at the highest cutoffs, which remove most of a group\'s wells.

The clusters also serve to fill gaps (Script 51). A well\'s missing months are filled from its nearest cluster-mate whose record correlates with its own at r ≥ 0.95. A straight line is fitted between the two wells over the months both were read, and it carries the donor\'s measured levels into the target\'s missing months. A run of missing months is filled as one gap, only where the donor was read through at least 80 % of it, and every filled month is flagged as reconstructed. Tested by hiding 54-month stretches at wells read through them, donors within 50 m left out, the rule recovered the hidden spring level with a median error of 0.04 m, against 0.12 m for the SSM run on climate alone through the same months. Filled levels enter no fit in this paper.

## 4.4 Stability of the clusters in time

Two of the three tests of Section 3.4 ask whether the clusters hold in time. The third, on the fitted coefficients, is reported in Section 4.3.

The clusters hold either side of the clearfell date. The record from January 2010 was cut at January 2018 into halves of 96 and 98 months (January 2010 -- December 2017 and January 2018 -- February 2026), and each half was clustered alone and placed by the bootstrap consensus, as the partition of the record from 2010 is (Section 3.2). Before that placement, the two halves\' Ward cuts agree with each other at an adjusted Rand index of 0.68, within the range two random halves of the record give (0.37--0.77), so the clearfell moves the partition no more than a different choice of months would. After it, the two partitions of the 66 reference wells agree at 0.54 (p = 0.001), and each agrees with the partition from 2010 (0.73 before 2018, 0.76 after) (Figure 6).

Every well that changes cluster in either half is a boundary well by the rule of Section 3.2: 6 before 2018 and 5 from 2018. C4 Main Forest is identical in both halves. C1 Lake Edge keeps 6 of its 7 wells before 2018 and all 7 from 2018; the well it loses, CEH11, joins C2 Dune. The rest of the movement is across the boundary between C2 and C3, and it runs in opposite directions in the two halves. Before 2018, C2 keeps 21 of its 26 wells; CEH10, CEH40, CEH41, D9 and D15 join the Western Dune. From 2018, C2 keeps all 26, and the Western Dune keeps 19 of its 24; the northern group, NW1, NW2, NW11, NW13 and WMC4, joins the Dune. All four clusters are kept, and the C2/C3 boundary is the least secure of them.

![](Pictures/NRG_02_16_period_split_map.png){width="15.84cm" height="6.217cm"}

**Figure 6.** The clusters fitted on each half of the record: (a) the record from January 2010, (b) January 2010 -- December 2017 and (c) January 2018 -- February 2026, each placed by the bootstrap consensus (Section 3.2). Each well is coloured by its cluster in that partition, the clusters of each half matched to those of (a) by shared membership. Wells outside their cluster in (a) are outlined and named; all are boundary wells.

The clusters did not hold in 1989--96 by the rule. Grouped on their 1989--96 readings alone, the 11 CCW wells that have a cluster today agree with today\'s clusters no better than chance (adjusted Rand index 0.06, p = 0.30). Only 48 % of the 29 pairs that share a cluster today were grouped together then; the rule asks for two-thirds. Grouped on their readings from 2010, the same wells match today\'s clusters well (adjusted Rand index 0.71), so the small number of wells is not the reason.

Cut, like today\'s partition, into as many groups as the clusters these wells span today (three), the 1989--96 readings put the eleven wells into two; the third group held only NW12, which has no cluster today:

**Table 1.** The eleven CCW wells that have a cluster today, grouped on their 1989--96 readings alone into three groups, as many as the clusters they span today, beside their cluster on the record from January 2010 (Section 3.2), the Western Dune shown as its open (C3o) and forest (C3f) wells. The third 1989--96 group held only NW12, which has no cluster today. Groups from Script 51.

  ---------------- ----------------- --------------------------
  1989--96 group   wells             cluster today
  1                NW3, NW4          C2 Dune
  1                NW5, NW6, WMC2    C3o Western Dune, open
  2                NW8, NW13         C3o Western Dune, open
  2                NW9, NW11, WMC3   C3f Western Dune, forest
  2                NW10              C4 Main Forest
  ---------------- ----------------- --------------------------

The difference lies with the three warren wells nearest the sea, NW5, NW6 and WMC2. In 1989--96 they moved with NW3 and NW4, which are in the Dune today. Today they move with the rest of the Western Dune. NW10, the one Main Forest well, did not stand apart from the western group in 1989--96.

Many early readings sit at the bottom of the pipe, below which the water table cannot be read, and the test leaves them out. With those readings kept, the adjusted Rand index is −0.04. With only the 9 least-affected wells it is 0.02. Neither passes the rule. The test therefore does not show that the clusters held. With eleven wells over seven years it cannot show that they changed either.

# 5. Discussion

## 5.1 Geology, land cover and the cluster structure

The four clusters map onto the documented geological structure of the site. One of the two upper divisions of the dendrogram is between the responsive eastern open dune (C1 Lake Edge and C2 Dune) and the buffered Western Dune (C3); the other sets C4 Main Forest apart from the rest. C1 Lake Edge leaves the Dune at the third. The east--west contrast reflects the difference in subsurface stratigraphy described by Stratford et al. (2007): in the east, shallow sand over till and estuarine deposits constrains storage and drives flashy water-table responses, while in the south-west a deeper sand column supports a more buffered aquifer.

The gradient also bears on how best to read C3. It is the least tightly bound cluster in the network: its wells stay together in 0.74 of resampled partitions, against 0.98 or more for C1, C2 and C4. Its boundary with C2 Dune is the least secure in the partition (Section 4.4): all but one of the fourteen boundary wells lie on it, in C2 or in C3. The other, CEH11, lies between C1 and C2, and none lies on a boundary with C4. C3 is also the cluster closest to both the plantation margin and the eroding Caernarfon Bay shoreline, and it holds open ground and forest alike. It is therefore better read as the transitional, more strongly buffered south-western continuation of the open dune than as a discrete western block. Its centre has a coherent signature (the longest open-dune mean-reversion time and the most buffered open-dune response), but its edge grades into the Dune.

[]{#anchor-5}The clustering (Figures 2 and 3) and the fitted coefficients (Section 4.3) show the same structure. Grouped on their fitted coefficients alone, a left-out cluster-level well is placed nearest its own cluster's centre in 84--97 % of cases, at every cutoff tested for the boundary wells. The test is independent of the cluster labels, though not of the data. It is consistent with a partition that reflects the aquifer rather than the linkage method. The fitted-level model's recovery time orders the clusters the same way: C1 Lake Edge recovers fastest, a median of 2.0 months, and the Main Forest slowest, though how slowly is not measured. A recession fitted without the state-space model gives the Main Forest a median e-folding time of 28.7 months, slower at every well than any open-dune well. The forest wells of C3 recover at the pace of the open wells around them (11.0 against 10.1 months under the SSM), not at the pace of the Main Forest, with which they share a canopy.

## 5.2 Transferability

The framework requires only four fitted parameters per well, and monthly rainfall and temperature from public weather records. It needs no hydraulic-conductivity measurements, aquifer-thickness surfaces or lateral-flow modelling: precisely the inputs whose scarcity produced calibration difficulties for an earlier distributed model at this site (Betson et al., 2002).

The fitted level is what makes this possible: no drainage base has to be chosen at a new site or transferred between sites, and where the record does not identify drainage, as in the Main Forest, the fit says so (Hollingham, 2026c, Sections 2.2 and 5.3). Any coastal dune aquifer with a manual dipwell network and monthly rainfall and temperature from a nearby station can be parameterized in the same way. The diagnostic syntheses demonstrated here (the mean-reversion time and Sₐ together, the coefficient atlas, the residual field) follow directly from that parameterization. How well the model forecasts is the subject of Hollingham (2026c).

## 5.3 Framework limitations

The clusters describe the modern record. Grouped on their 1989--96 readings, the CCW wells did not reproduce them (Section 4.4). The difference lies with the warren wells near the sea: then they moved with the inland warren; today they move with wells on their landward side, near the forest edge. That could mean the ground changed between the two periods, or it could reflect a short early record with many readings at the bottom of the pipe, and the record cannot say which. The clusters are therefore not applied to 1989--96.

# 6. Conclusions

This study maps the units of water-table behaviour of a coastal dune aquifer from routine monitoring data. It demonstrates the framework on 88 dipwells at Newborough Warren, read monthly for 21 years and analysed from January 2010. The principal conclusions are:

1.  **Four units of water-table behaviour describe the site. **They are a cut of a continuum, taken for how well the clusters hold together and for what they correspond to on the ground (Section 4.2). By the consensus margin, 52 of the 66 reference wells are members of their clusters and 14 are boundary wells (Section 4.3), and the wells\' fitted coefficients alone return 84--97 % of them to their own cluster, at every cutoff tested for the boundary wells. The units are a responsive eastern open dune (C1 Lake Edge, C2 Dune), a buffered C3 Western Dune that holds open ground and the coastal part of the plantation alike, and C4 Main Forest on the elevated ridge flank, whose drainage the record does not identify.
2.  **The clusters hold across the modern record and are not carried back before it. Formed separately on January 2010 -- December 2017 and on January 2018 -- February 2026, the two partitions agree (adjusted Rand index 0.54, p = 0.001), and every well that changes cluster in either half is a boundary well. C4 is identical in both halves; the movement is across the boundary between C2 and C3, which shifts east before 2018 and west after it.** Grouped on their 1989--96 readings, the 11 CCW wells that can be scored matched today\'s clusters no better than chance (adjusted Rand index 0.06, p = 0.30), so the clusters are not applied to that period (Section 4.4). Within the modern record a well\'s nearest cluster-mate fills its missing months, with a median error in the spring level of 0.04 m against 0.12 m for the SSM (Script 51).
3.  **The framework is transferable.** It characterizes aquifer architecture (storage, recharge sensitivity, storage decay and flow structure) from manual dipwell records and public weather records, without coring, hydraulic testing or calibrated continuous-flow modelling. Its principal limitation is the converse of this strength: as a geometric aggregator of point responses, it cannot resolve cluster-to-cluster hydraulic coupling, which would need a calibrated flow model and the hydraulic-conductivity and aquifer-thickness measurements it requires.

# Source data

For review only --- every figure and table below traces to a committed file in the project repository (paths relative to outputs/, or to config.py / data/ where noted). This block lets reviewers verify each value against its producing artefact and is to be removed at production.

  -------------------------------------------------------------------- -----------------------------------------------------------------------------------------------------
  Item                                                                 Committed source
  Table 1 --- CCW wells, 1989--96 groups and cluster today             51_cluster_gap_fill/51_01_ccw_cross_decade.csv; 02_cluster_stats.csv; 01_locations.csv (land cover)
  Figure 1 --- site topography, geology and monitoring network         01_locations.csv (+ DEM/KML in data/geo/)
  Figure 2 --- Ward\'s dendrogram and the measures of cluster number   02_clustering/02_07_cluster_membership_k4.csv; 02_clustering/02_06_k_sweep_validation.csv
  Figure 3 --- cluster membership by consensus margin                  02_cluster_stats.csv (+ 01_locations.csv)
  Figure 4 --- cluster-mean hydrographs and amplitudes                 02_clustering/02_09_cluster_amplitude_summary.csv
  Figure 5 --- every well\'s level by group                            01_wells_clean.csv; 02_cluster_stats.csv
  Figure 6 --- the clusters on 2010--2017 and from January 2018        02_clustering/02_14_period_split.csv; 02_clustering/02_15_period_split_by_cluster.csv
  -------------------------------------------------------------------- -----------------------------------------------------------------------------------------------------

# Declaration of generative AI and AI-assisted technologies in the manuscript preparation process

During the preparation of this work the author used Anthropic's Claude (successive Claude Opus and Claude Fable models, accessed through the Claude desktop application) for substantial drafting and editing of the manuscript text: composing prose from the author's analytical outputs and decisions, structuring and restructuring sections, and correcting the text against the study's committed analytical outputs. The conception and design of the study, the twenty-one-year manual dipwell record on which it rests, the analytical decisions, and the interpretation of the results are the author's own. Numerical values in the manuscript were verified against the committed outputs of the analysis pipeline, and a decision log records the methodological and editorial calls made by the author during the work. After using this tool the author reviewed and edited the content as needed and takes full responsibility for the content of the published article.

# Acknowledgements

The author thanks the Centre for Ecology & Hydrology (CEH) for providing the materials for the initial installation of the dipwell network. The weather records are the Met Office\'s: RAF Valley\'s from its Historic Station Data, and the rainfall at Llanfaglan and Newborough Forest from MIDAS Open, via the Centre for Environmental Data Analysis. Both are used under the Open Government Licence v3.0. The study was otherwise conducted as an independent research project.

# []{#anchor-6}References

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

> Hollingham, M. (2026c) One model for a dune water table: what a monthly linear-reservoir model fitted to dipwell levels can forecast, and how far to trust it. *In preparation.*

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
