<!-- GENERATED MIRROR of docs/report/source/odt/report9.odt — do not edit. source-sha256=9419bf9ed98c1313 pandoc=3.1.3 -->
<!--      Regenerate with: python3 tools/refresh_mirrors.py -->

# []{#anchor}Results

## []{#anchor-1}**Climate and Well Network Characterization**

### []{#anchor-2}**Climate Record**

**Over the well record, rainfall comfortably exceeds evaporative demand, and it shows no trend.** The record runs month by month from December 1930 to February 2026: rainfall from Llanfaglan\'s months and RAF Valley\'s, evapotranspiration from RAF Valley\'s temperature (Section 3.1.2).

-   **Well-record period** (April 2005 to February 2026; Table 1): mean annual precipitation 1020 mm; mean annual Thornthwaite PET 653 mm; mean P/PET ratio 1.56.
-   **Wettest years:** 2008 (1,187 mm), then 2012 (1,151 mm).
-   **Driest complete year:** 2010 (839 mm).
-   **Closest to balance:** no complete year fell below 1.3. The lowest ratios were in 2011 (1.30), 2010 (1.37) and 2022 (1.39).
-   **Before and after the felling:** mean annual rainfall barely differs: 1014 mm in 2006--2017 against 1028 mm in 2018--2025.
-   **Over the whole record:** annual rainfall shows no significant trend (1931--2025, p = 0.57).

**The seasons are strongly out of phase** (Figure 4b).

-   Rainfall peaks in October--December (about 119--128 mm/month) and is lowest in April (about 47 mm/month).
-   Thornthwaite (1957) PET peaks in July (about 107 mm/month) and is negligible from November to February.
-   Over the monitoring period, winter rainfall (October--March) is 607 mm a year and summer rainfall (April--September) 412 mm; together they make the 1020 mm annual mean.
-   PET has a small positive trend between years. Its 12-month rolling mean stays between about 49 and 58 mm/month.

**The water table follows the cumulative water balance. This is why the state-space model was built.**

-   The levelled cumulative balance (Figure 4c) is P − PET measured against its study-period mean of 30.86 mm/month.
-   It rises each winter and falls each summer, and it follows the wetter and drier phases that last several years. It does not drift away from its baseline.
-   The network mean water level follows it (Figure 4d). Regressed on the unsmoothed network mean at zero lag, it gives R² = 0.620.
-   That close match is the motivation for the state-space framework (Section 3.4).

**Thornthwaite and Penman--Monteith agree over a year, but not month by month. Using Penman--Monteith did not improve the model.** The comparison uses an FAO-56 Penman--Monteith grass-reference series built from RAF Valley\'s hourly records (Script 50, E13b).

-   **Annual totals, 1957--2023:** they agree within about 1% (Thornthwaite 640 mm, Penman--Monteith 633 mm), and as closely over 2002--2023, when the station measured radiation.
-   **By season:** Penman--Monteith rises earlier in spring and peaks lower. It is about 30% above Thornthwaite from January to April and about 16% below it from July to October.
-   **Trend, 2002--2023:** Penman--Monteith rose by about 25 mm per decade; Thornthwaite by about 7 mm.
-   **Why not further back:** the wind and dew-point records before 2002 contain instrument changes.
-   **In the model:** refitting with Penman--Monteith in place of Thornthwaite made it worse. Forward forecasts were poorer at the clusters that carry the 2006--08 excess, and the month-by-month pattern in the residual (Section 5.2.1) grew larger.

![**Figure : **Climate record summary for the well-monitoring period (April 2005 -- February 2026), with rainfall from Llanfaglan (adjusted RAF Valley where it has none) and PET from RAF Valley temperatures. Panel (a): monthly precipitation (mm) with long-term monthly mean indicated by dashed line and 12-month rolling mean as solid line. Panel (b): monthly Thornthwaite PET (mm) as filled area with 12-month rolling mean overlaid. Panel (c): levelled cumulative water balance (P − PET, mm), corrected by subtracting the long-term mean monthly net balance to centre the series on zero; the dashed orange line shows the 12-month rolling mean of the corrected net balance. The detrending mean is shown inset. Panel (d): network mean monthly water level (m below ground) across the 66-well reference network, with inter-well standard deviation as shaded envelope; the R² inset gives the coefficient of determination from linear regression of the cumulative balance against the unsmoothed network mean at zero lag. The vertical dashed line in all four panels marks the December 2017 clearfell. (Source: 00_01_climate_timeseries_short.png)](Pictures/1000000100000755000007DCD70FC7C0.png "fig:"){width="5.3508in" height="5.7362in"}

  ---------------- ----------------- ------------------- --------------------- -----------------
  **Year**         **Annual P mm**   **Annual PET mm**   **Months complete**   **P PET ratio**
  2005             927.0             612.0               10                    ---
  2006             1097.8            669.8               12                    1.64
  2007             941.7             636.1               12                    1.48
  2008             1186.6            639.1               12                    1.86
  2009             1010.4            653.2               12                    1.55
  2010             839.4             612.4               12                    1.37
  2011             876.7             673.8               12                    1.30
  2012             1151.0            616.0               12                    1.87
  2013             942.3             653.0               12                    1.44
  2014             1089.6            667.8               12                    1.63
  2015             1107.8            623.0               12                    1.78
  2016             936.0             653.0               12                    1.43
  2017             986.4             658.7               12                    1.50
  2018             912.3             655.8               12                    1.39
  2019             957.3             648.1               12                    1.48
  2020             1204.7            658.2               12                    1.83
  2021             1114.5            660.5               12                    1.69
  2022             931.9             671.7               12                    1.39
  2023             1079.4            678.0               12                    1.59
  2024             1033.5            643.1               12                    1.61
  2025             992.7             686.5               12                    1.45
  2026             192.2             36.1                2                     ---
  Long-term mean   1019.6            652.9                                     1.56
  ---------------- ----------------- ------------------- --------------------- -----------------

**Table :** Annual climate summary of the climate record (Llanfaglan rainfall; PET from RAF Valley temperatures) over the well-monitoring period. Annual precipitation (P) and Thornthwaite PET are in mm. P/PET ratio below 1.0 indicates evaporative demand exceeds precipitation. Months_complete gives the number of months with valid data in that year. Partial years (2005: March--December only, ten months; 2026: January--February only) are included for completeness but no annual P/PET ratio is calculated for these years (shown as ---). Long-term mean row is calculated from complete years 2006--2025 only. (Source: 00_01_annual_climate_summary_short.csv).

**Summers at RAF Valley are warming. 2022 joined the hottest summers of the record to a dry year** (Figure 5).

-   **Trend:** mean summer maximum temperature rises over the full 95-year record: +0.014°C yr⁻¹, R² = 0.142, p \< 0.001.
-   **Since 2013:** summers have run 0.94°C above the pre-2013 mean of 17.89°C; six of the thirteen summers from 2013 to 2025 were more than 1°C above it (2013, 2018, 2021, 2022, 2023 and 2025).
-   **Largest anomalies:** 2018 (+2.04°C), 2025 (+1.84°C), 2022 (+1.77°C).
-   **2022** combined the +1.77°C anomaly with only 932 mm of rain. 2018, with a +2.04°C anomaly, was both hotter and drier.

![**Figure : ** Summer maximum temperature anomaly at RAF Valley, 1931--2025, expressed as departure from the pre-2013 mean (17.89°C). Bars coloured by sign: orange = above baseline, blue = below. Solid black line: OLS linear trend (+0.014°C yr⁻¹, p \< 0.001). Dashed orange line: post-2013 mean anomaly (+0.94°C above baseline). (Source: 00_03_summer_warming_trend.png)](Pictures/100000010000074C0000036934F41B39.png "fig:"){width="6.2217in" height="2.9077in"}

### []{#anchor-3}**Well Network**

**The 66-well reference network is long-recorded and spans a wide range of depths** (Section 3.1.1; Figure 6).

-   **Record length:** median 192 months (16.0 years); range 140 to 252 months. Every well clears the 100-month minimum for admission (Figure 6, upper left).
-   **Sign convention:** water levels are given as depth below the ground surface: negative below ground, positive when water stands above it.
-   **Depth** (Figure 6, upper right): the network mean water level, over all wells and months, is 0.77 m below ground; well means range from 0.26 m to 2.07 m below, reflecting the site\'s topographic and hydrogeological diversity.
-   **Seasonal amplitude** (mean August minus mean February): median 0.68 m. The water table is deepest in late summer and shallowest in late winter, the expected cycle for a maritime dune system (Figure 6, lower right).
-   **Spread between wells** (Figure 6, lower left): the network mean shows a clear seasonal cycle throughout. The between-well spread is widest around 2011--2013 and is not visibly wider after the December 2017 clearfell, whose effect on the impact-zone wells is in Section 4.6.

![**Figure :** Well network characterization for the 66-well reference network. Upper left: reference-network selection --- record length (months) against record end for every monitored well, with the 100-month record-length gate (orange dashed) and the record-extends-to-cutoff recency gate (dotted); the 66 reference wells (blue) clear both gates and are reference rather than treatment or extended wells, while the 17 wells failing the length gate (grey) and the 13 excluded on recency or as treatment/extended wells (orange) are shown for context. Upper right: frequency distribution of mean water level across the 66 reference wells (m below ground; positive values indicate water ponded above ground). Lower left: mean monthly water level across the 66 reference wells (m below ground) with inter-well standard deviation as shaded envelope; vertical dashed line marks the December 2017 clearfell intervention. Lower right: seasonal cycle across the 66 reference wells shown as monthly box plots pooling all reference well-month observations; boxes show interquartile range, horizontal line shows median, whiskers extend to 1.5 × IQR, outliers suppressed. (Source: 00_02_well_network_summary_short.png)](Pictures/100000010000075200000539B2385C1C.png "fig:"){width="6.1736in" height="4.4035in"}

**Most wells sit on the dry side of both slack communities. In winter, the answer depends on which guideline is used.** The comparison is against the SD15b / SD16 community-mean depths of Curreli et al. (2013) and the nine-year guideline levels of the Dune Managers Handbook v2 (Denning et al., 2024). A well\'s depth indicates a community only where the well stands on the slack floor (Section 4.8.3).

-   **Summer minima:** the mean annual summer minimum across the 66 wells is −1.18 m, and well values range from −0.71 m to −2.32 m. No well\'s mean summer minimum is shallower than SD15b (−0.61 m). 21 wells lie at or below −1.20 m: beyond the reach of one scraping event in average conditions, on the planning assumption of about 0.22 m of benefit from a deeper scrape.
-   **Winter maxima:** no well reaches the Curreli SD15b winter level of +0.21 m; the highest mean winter maximum is +0.20 m, at CEH6. 11 wells have mean winter maxima above ground.
-   **The two guideline sources** (Table 2): the summer counts barely move; the winter counts do. 5 wells reach the handbook\'s SD15b winter level of +0.09 m (CEH6, CEH24, CEH25, D15 and T41a) against none at Curreli\'s. The two sets of levels are averages over different periods (four years and nine), so they are not interchangeable.
-   These network-wide figures are the baseline for the cluster, intervention and climate sections that follow.

  ---------------- ------------------------ ---- ----
  Summer minimum   shallower than SD15b     0    0
  Summer minimum   between SD15b and SD16   27   25
  Summer minimum   at or deeper than SD16   39   41
  Winter maximum   reaching SD15b           0    5
  Winter maximum   reaching SD16            39   43
  ---------------- ------------------------ ---- ----

**Table : **Reference-network wells (66) by mean summer minimum and mean winter maximum, against the community-mean levels of Curreli et al. (2013) (summer SD15b −0.61 m, SD16 −0.98 m; winter SD15b +0.21 m, SD16 −0.25 m) and the nine-year guideline levels of the Dune Managers Handbook v2 (Denning et al., 2024) (summer SD16 −0.96 m; winter SD15b +0.09 m, SD16 −0.34 m). Depths below ground are negative. The two sources average over four and nine years. (Source: 00_report_numbers.csv).

## []{#anchor-4}Network Clustering and Spatial Architecture

The clustering (Section 3.2) chooses four hydrogeological clusters. The Western Dune cluster (C3) is shown as two groups by land cover, C3o (open) and C3f (forest), so the maps and tables carry five groups.

-   **Choice of k = 4.** The silhouette coefficient is 0.28. Bootstrap stability confirms three of the four clusters (median per-well co-assignment ≥ 0.98). The fourth, the Western Dune, is the least stable (0.74).
-   **The clusters are spatially coherent** (Table 5; Figures 7--9). Their coefficients, including LCSC, are in Section 4.2.2.

The dendrogram (Figure 8) splits the network in this order:

-   **First split** (Ward linkage distance ≈ 2.34): C4 Main Forest against the other 57 wells.
-   **Second split** (≈ 1.75): among those 57, the Western Dune (C3o and C3f) against the east (C1 Lake Edge and C2 Dune).
-   **The order of these two is not settled.** When the record is resampled in 12-month blocks, the first split lies nearer east against west in two trees of three (66 %). The four groups themselves do not depend on it.
-   **The forest wells do not group together.** C3f\'s forest wells sit inside the Western Dune, not with C4.
-   **Where C4 sits.** Its wells are in the north of the site, closest to the rock ridge, at the highest ground in the dune system. Most of C3f is on the coastal edge of the plantation, where canopy and coast both act.

![**Figure :** Cluster validation plots for k = 2--10: Ward\'s merge distance (elbow), silhouette coefficient and Calinski--Harabasz index, with chosen k = 4 indicated. The silhouette coefficient is highest at k = 2 and the Calinski--Harabasz index at k = 3; neither is taken as the choice (Section 3.2). Bootstrap stability confirms three of the four clusters (median per-well co-assignment ≥ 0.98), the Western Dune the least stable (0.74). (Source: 02_02_validation_plots.png).](Pictures/1000000100000755000002979627CF53.png "fig:"){width="5.9799in" height="1.558in"}

![**Figure : **Clustering results: Ward\'s hierarchical clustering dendrogram for the 66-well reference network. Wells are labelled by identifier and coloured by assigned cluster. The top merge, at a Ward linkage distance of approximately 2.34, separates C4 Main Forest from the other wells; the next, at approximately 1.75, separates the Western Dune (C3o, C3f) from the eastern till-influenced clusters (C1, C2). The order of these two is not settled by the record (Section 4.2). C3f, which also carries pine canopy, belongs to the Western Dune rather than C4, so the C4 separation is not canopy alone; it is consistent with the ridge-flank position of the C4 wells as well as their plantation cover. (Source: 02_01_dendrogram.png).](Pictures/100000010000076B00000401971F41BD.png "fig:"){width="6.2217in" height="3.3575in"}

### []{#anchor-5}  Cluster Hydrographs and Seasonal Amplitudes

The cluster-mean hydrographs (Figure 9b) are stacked in depth (Table 3):

-   **C1 Lake Edge** is the shallowest (mean −0.37 m).
-   **C2 Dune** tracks C1 but sits deeper (mean −0.54 m).
-   **C3o (Western Dune, open)** runs about 0.2 m below C2 (mean −0.78 m) at a similar topographic position. This offset is the Eastern/Western Block contrast.
-   **C4 Main Forest** sits about 0.6 m below C3o throughout the record (mean −1.43 m).
-   **C3f (Western Dune, forest)** is nearly as deep as C4 (mean −1.30 m, against −1.43 m), with a damped seasonal signal.
-   **CEH11.** It joins C1 on hydrograph similarity but sits on the south-eastern coast, so its coefficients are not read alongside the lake-edge wells (Section 3.2.3).
-   **C4 before 2010.** Only three of its nine wells (CEH2, CEH13, NW10) were read before 2010. They sit high on the ridge margin, so the high C4 heads of 2006--2008 are a sampling effect. All nine were read from mid-2010.
-   **Climate.** Every cluster follows the levelled cumulative water balance (Figure 9a) throughout the record.

  ---------------------------- ---- ------- ------
  C1 Lake Edge                 6    −0.37   9.36
  C2 Dune                      19   −0.54   7.78
  C3o (Western Dune, open)     12   −0.78   5.44
  C4 Main Forest               9    −1.43   9.22
  C3f (Western Dune, forest)   5    −1.30   4.34
  ---------------------------- ---- ------- ------

**Table : **Cluster-mean water level and water-table elevation. Mean level is the mean of the cluster-mean hydrograph (Figure 9b) from January 2010 to December 2025, in metres relative to the ground surface (negative below); wells is the number of reference wells in the cluster. Mean water-table elevation is the mean, over the cluster's wells, of each well's full-record mean level above the NRW 2 m LiDAR ground surface. (Source: 02_13_cluster_mean_levels.csv; elevations from 03_report_numbers.csv).

**Elevations.** The network mean water table is 7.45 m AOD (water level above each well\'s NRW 2 m LiDAR ground surface; Section 3.1.1).

-   **Range:** 3.02 m AOD at CEH11 (C1) to 13.33 m AOD at CEH14 (C4, ridge flank).
-   **Cluster means** (Table 3): C4 is highest and C3f lowest.
-   **CEH11 again.** It sits near the Menai Strait tidal boundary, not Llyn Rhos-Ddu (Section 3.2.3). Without it the network minimum moves to CEH21 (C3o, 3.10 m AOD).

![**Figure : **Cluster-mean water level hydrographs for the four hydrogeological clusters, with C3 shown as its open and forest types (C3o, C3f), from 2005 to December 2025; clustering and model fits use the record from January 2010 (vertical line). (a) Levelled cumulative water balance (P − PET), detrended at the study-period mean of +30.86 mm/month (December 2004 to December 2025); the 12-month rolling mean of the corrected net balance (orange dashed) shows no long-run directional trend in climate forcing over the monitoring period. (b) Monthly cluster-mean water level relative to ground (m; negative below ground), computed from all wells assigned to each cluster in the 66-well reference network. Cluster labels and colours follow those used in Figure 8. (Source: 02_03_cluster_hydrographs_wb.png)](Pictures/1000000100000637000003E543FE292B.png "fig:"){width="6.1583in" height="3.8591in"}

**Within-cluster spread (Figure 10).**

-   On a shared axis the two forest clusters sit lowest, and every cluster shares the winter-recharge, summer-recession cycle.
-   C1 is the most internally coherent.
-   In C2, L7 sits persistently below the cluster mean.

![**Figure : **Per-well relative water level for the 66 reference wells, shown as one stacked panel per hydrogeological cluster (C3 as its open and forest types), January 2010 to December 2025. Within each panel the thin lines are individual wells, the dark dashed lines are boundary wells, and the bold line is the mean of the cluster-level wells. All panels share a common vertical axis: monthly water level relative to ground (m; negative below ground), as in Figure 9b. Cluster labels and colours follow Figure 9; each panel title gives the number of wells (n) and how many of them enter the mean. (Source: 02_03b_cluster_spaghetti.png)](Pictures/100000010000074900000762A9BC50F3.png "fig:"){width="6.2217in" height="6.3161in"}

**Per-well seasonal amplitude (Table 4).** The inter-decile amplitude (p90 − p10) of each well, over the full record, pre-2018 and post-2018. Table 4 gives the cluster medians.

  ---------------------------- ---- ------ ------ ------ ------
  C1 Lake Edge                 6    0.84   1.00   +19%   +14%
  C2 Dune                      19   1.00   0.97   −3%    −9%
  C3o (Western Dune, open)     12   0.92   0.90   −2%    −3%
  C4 Main Forest               9    1.15   1.09   −6%    −6%
  C3f (Western Dune, forest)   5    0.81   0.73   −11%   −14%
  ---------------------------- ---- ------ ------ ------ ------

**Table :** Negative values indicate amplitude reduction (damping); positive values indicate amplitude amplification. Climate-normalized values exclude empirically-identified drought summers (2005, 2018, 2022) where Jun--Sep rainfall fell ≥1σ below the 1931--2017 baseline. (Source: 02_09_cluster_amplitude_summary.csv)

**

Three patterns:

-   **Open dune (C2, C3o):** raw amplitude stable; climate-normalized amplitude down 9% at C2 and 3% at C3o.
-   **C3f (Western Dune, forest):** the largest fall in the network, 11% raw and 14% climate-normalized. Recharge peaks no longer reach their pre-2018 heights after drought summers are removed (Section 5.7.2).
-   **C1 Lake Edge:** the opposite, up 14--19%.
-   **Spread:** C3o has the widest within-cluster spread (post-2018 max:min ≈ 2.0), near the flagging threshold (Section 3.2.4).

Within most clusters individual amplitudes differ by less than a factor of two. C3o and C4 vary enough to justify the per-well coefficient maps of Section 4.9.

### []{#anchor-6}Cluster Mechanistic Characterization

Each cluster\'s average hydrograph was fitted with the state-space model (Section 3.4.1). Table 5 gives the fitted coefficients on two bases: the full record, which every cluster coefficient elsewhere in this report uses, and the 98-month comparison window used by the per-well analyses. Table 8 gives the spread of the per-well fits on that window, so each cluster value can be read against its own wells.

The coefficients are:

-   **β₁, recharge sensitivity**: the water-table rise (mm) per mm of rainfall.
-   **β₂, atmospheric draw**: the water-table fall (mm) per mm of PET.
-   **−β₃, drainage decay rate**: the fraction of the height above the fitted level (Section 3.4) lost to lateral drainage each month.
-   **LCSC = 100/β₁**: the rainfall (mm) needed to raise the water table by 10 cm.

**Significance and stability**

-   Every cluster coefficient is significant on the full record (p \< 0.01) except the C4 drainage coefficient (p = 0.602).
-   Refitting each cluster from a common 2015 start, when every cluster has its full membership (Section 3.4.1), changes the open-dune coefficients by a few per cent. The ordering between clusters does not change.
-   The exception is drainage at C4: β₃ changes by about 99%, falling to the lower bound of the fit. It is the smallest drainage coefficient in the network and is not identified there. At C3f β₃ changes by about 12%.

**What the coefficients show (Table 5; Script 03)**

-   **Recharge.** β₁ is highest at C1 Lake Edge (3.38), similar at C2 Dune (3.17) and C3o (2.87), and lowest under the two forests (C4 2.26, C3f 2.17).
-   **Atmospheric draw.** β₂ is highest at C1 (2.93), then C2 (2.38), C4 (2.32) and C3o (1.72). It is lowest at C3f (1.13), although C3f carries Corsican pine.
-   **Draw against recharge at C4.** β₂ is slightly larger than β₁ at C4: the Main Forest water table falls at least as much per mm of PET as it rises per mm of rain.
-   **Drainage.** β₃ is highest at C1 (0.362), then C2 (0.175) and C3o (0.079), lower at C3f (0.072) and lowest at C4 (0.007).
-   **Rain needed for 10 cm.** 30--32 mm at Lake Edge and Dune, 35 mm at C3o, and 44--46 mm under the plantation.
-   **Depth-dependent PET.** The diagnostic of Section 3.7.1 finds no depth coupling at C1 and C2, and the strongest at C3f (L_E = 0.95 m) and C3o (1.82 m).

The β coefficients combine vegetation, storage and soil-moisture effects. Separating them needs an independent storage coefficient Sₐ; that is done in Section 5.6.1.

**CEH11 in the Lake Edge cluster**

-   CEH11 joins C1 on hydrograph similarity but sits apart from it: 3.5 m AOD on the south-eastern coast, about 1.7 km from the nearest lake-edge well (Section 3.2.3), with a damped hydrograph (Section 5.1.1).
-   Its β₁ (3.43) and β₃ (0.266) are close to the low end of the C1 wells, and it is not one of the six wells pooled for the C1 fit.
-   Its β₂ (2.09) is below that of every pooled C1 well (Table 8).
-   It stretches the C1 ground-elevation range from 8.5--10.9 m down to 3.5 m. Without CEH11 and CEH6 the other five wells lie in a 9.1--10.9 m band.
-   No C1 well has a negative β₂ (CEH6: +2.60, significant).
-   Per-well spatial analyses within C1 should allow for CEH11 responding to a different boundary condition.

**Spread within the forest zone**

-   Per-well β₂ runs from 0.928 to 4.050 across the 14 C4 and C3f wells.
-   Whether that spread follows topographic position (a proxy for the uncored substrate) or canopy is tested by per-well spatial regression in Section 4.9.4.
-   The depth-dependent extension of the model (Section 3.7.1) bears mainly on the forest β₂; its results are in Section 5.6.1.

  ---------------------------- ---------------------- ------- ------- ------- --------- --------- ---------- -------
  Cluster                      Basis                  n       β₁      β₂      −β₃       p(β₃)     LCSC (%)   R²
  C1 Lake Edge                 full record (193 mo)   6       3.381   2.929   0.362     \<0.001   29.579     0.828
  98-month window (98 mo)      6                      3.742   2.639   0.333   \<0.001   26.724    0.863      
  C2 Dune                      full record (193 mo)   19      3.166   2.378   0.175     \<0.001   31.590     0.837
  98-month window (98 mo)      19                     3.273   2.350   0.174   \<0.001   30.553    0.851      
  C3o (Western Dune, open)     full record (193 mo)   12      2.871   1.718   0.079     \<0.001   34.829     0.871
  98-month window (98 mo)      12                     2.875   1.676   0.079   \<0.001   34.778    0.876      
  C4 Main Forest               full record (193 mo)   9       2.264   2.319   0.007     0.602     44.167     0.773
  98-month window (98 mo)      9                      2.306   2.466   0.005   0.803     43.374    0.791      
  C3f (Western Dune, forest)   full record (193 mo)   5       2.167   1.128   0.072     \<0.001   46.147     0.810
  98-month window (98 mo)      5                      2.048   1.213   0.072   0.010     48.840    0.797      
  ---------------------------- ---------------------- ------- ------- ------- --------- --------- ---------- -------

Table 1.5: Cluster mechanistic characterization derived from the displacement-formulation SSM (Section 3.4). β₁ = recharge sensitivity (mm water table rise per mm rainfall); β₂ = atmospheric draw (mm water table decline per mm PET); β₃ = proportional drainage decay rate (fraction of displacement above the cluster\'s fitted level dissipated per month; the fitted-level model). LCSC = 100/β₁; values express the millimetres of rainfall required to raise the cluster average water table by 10 cm. R² is one-step diagnostic fit. Each cluster is shown on both fitting bases: its full record, which is the basis for every cluster coefficient used elsewhere in this report, and the 98-month comparison window used by the per-well analyses (Section 3.4.3). On the full record every coefficient is significant at p \< 0.01 except C4\'s drainage term (p = 0.602). On the comparison window C4\'s drainage term is not significant either (p = 0.803) --- its standard error is unremarkable, but the coefficient is 13.8 to 64.0 times smaller than any other cluster\'s, so the shorter record cannot resolve it from zero. Every other coefficient is significant on the window. (Source: 03_03_cluster_mechanistic_coefficients.csv; window basis from 03_14_centroid_window_sensitivity.csv).

**C4 drainage: the coefficient cannot be told from zero**

-   C4 has the lowest drainage coefficient in the network, β₃ = 0.007 month⁻¹, and it is not significant (p = 0.584; Script 30, which refits the Table 5 centroid). The value cannot be told from zero, but the ordering can: every other group's centroid β₃ exceeds C4's (C3f by +0.065, z 3.0; C3o +0.072, z 3.7; C2 +0.168, z 7.1; C1 +0.355, z 11.9), and the record's upper 95 % bound on C4's, 0.034 month⁻¹, lies below every other group's estimate.
-   Under the fitted-level model, drainage at the cluster centroid takes 34% of C4\'s losses; atmospheric draw takes the rest. That split depends on where the fitted level stands and on the substrate assumption, and is flagged as modelled and unconfirmed wherever it is used later.

The small coefficient is not caused by the predictors overlapping. Script 30 tested this directly (Table 6):

-   At C4 the drainage predictor is almost independent of PET (variance inflation factor 1.11, correlation −0.05), and C4 has the largest displacement variation in the network (standard deviation 0.45 m). The predictor is well identified; the coefficient is small.
-   Per well, the median variance inflation factor at C4 on the 98-month window is 1.21, the lowest in the network.
-   Across the C4 wells, β₂ and β₃ correlate at −0.50 (all nine wells), −0.30 (without CEH14) and −0.11 (without CEH13 and CEH14).
-   No C4 well has a significant β₃ on the 98-month window; 0 of the nine does on the full record.
-   **Water-balance closure does not locate β₃.** At β₃ = 0.007 the steady-state balance closes to 0.65% of the C4 loss budget (Section 4.2.3). The residual is the same at every trial β₃, because α_B is refitted with it.
-   **Without the ridge-flank wells (Table 7).** Excluding CEH13 and CEH14 raises the fitted-level model\'s β₃ from 0.007 to 0.015 month⁻¹ (neither significant) and shortens the recession time t_R from 136 to 67 months. This is a sensitivity, not the adopted cluster value.

  ---------------------------- ------ ------- ------
  C1 Lake Edge                 1.81   −0.63   0.35
  C2 Dune                      1.38   −0.42   0.36
  C3o (Western Dune, open)     1.23   −0.30   0.36
  C4 Main Forest               1.11   −0.05   0.45
  C3f (Western Dune, forest)   1.24   −0.30   0.27
  ---------------------------- ------ ------- ------

**Table : **Collinearity of the drainage predictor at each cluster centroid (Script 30). VIF is the variance inflation factor of the displacement term on rainfall and PET; a value near 1 means the drainage predictor is independent of the climate predictors. r is the correlation between PET and the displacement term. The displacement standard deviation is the spread the drainage coefficient is fitted across. (Source: 30_c4_identifiability_by_cluster.csv).

  ------------------------- ------- ------- ------- --------------
  C4 centroid fitted on     Wells   β₃      p(β₃)   t_R (months)
  All C4 wells              9       0.007   0.602   142
  Without CEH14             8       0.011   0.422   92
  Without CEH13 and CEH14   7       0.015   0.278   67
  ------------------------- ------- ------- ------- --------------

**Table : **C4 Main Forest centroid refitted without the ridge-flank wells (Script 30). The first row is the Table 5 centroid. β₃ is the drainage coefficient (month⁻¹) and t_R = −1/ln(1 − β₃) the recession time. The exclusions are a sensitivity and are not adopted as the cluster value. (Source: 30_c4_centroid_sensitivity.csv).

What these diagnostics mean is discussed in Section 5.2.3.

### []{#anchor-7} **Recharge and Losses: A Cluster-Level Water Balance**

  ---------------------------- ---- -------------- -------------- --------------
  C1 Lake Edge                 6    3.001--4.553   2.382--3.418   0.276--0.439
  C2 Dune                      19   2.511--3.824   2.100--3.239   0.155--0.242
  C3o (Western Dune, open)     12   2.087--4.058   1.112--2.286   0.059--0.145
  C4 Main Forest               9    1.762--3.338   1.984--4.050   0.005--0.035
  C3f (Western Dune, forest)   5    1.684--2.377   0.928--1.732   0.056--0.123
  ---------------------------- ---- -------------- -------------- --------------

**Table : **Within-cluster range of the per-well SSM coefficients, reference network (Script 07). Each range is the minimum and maximum across that cluster\'s member wells, from the per-well fits on the 98-month comparison window (Section 3.4.3), not the cluster-average hydrographs to which the centroid coefficients of Table 5 are fitted; n wells is the number of reference wells the range spans, so the narrow C3f range rests on 5 wells and the C3o range on 12. No range crosses zero; the narrow C4 β₃ range is discussed in Section 4.2.2 (drainage identifiability). The β₃ ranges at C1 and C4 do not overlap. (Source: 07_coeff_05_cluster_ranges.csv)

The water-balance decomposition of Section 3.7.2 is applied to every cluster. All five receive almost the same climate. Three exhibits show it:

-   **Table 9 and Figure 11a:** the head-space balance, in metres of water-table change per month.
-   **Table 10:** the seasonal-recession partition, a second estimate that does not use the model.
-   **Table 11 and Figure 11b:** an indicative balance in mm/yr.

The storage coefficient Sₐ (the \'apparent specific yield\' of Healy and Cook, 2002) is estimated in Section 4.2.4.

**Head-space balance (Table 9)**

-   **Recharge** (β₁ × mean P) is highest at C1 (0.285 m/month), similar on the open dune (C2 0.267, C3o 0.242) and lowest under the forest (C4 0.191, C3f 0.183).
-   **Losses track recharge** in every cluster. Residuals are below 0.6% of losses.
-   **Drainage share of losses** under the fitted-level model: C1 44%, C2 51%, C3o 61%, C3f 67%. At C4 atmospheric draw dominates and the drainage term is not identified (Section 4.2.2).

  --------- ---------------------- ---------- -------------------- --------------------- -------------------- ---------------------- --------------------
  Cluster   Label                  LCSC (%)   Recharge (m/month)   Atm. Draw (m/month)   Drainage (m/month)   Total Loss (m/month)   Residual (m/month)
  C1        Lake Edge              29.6       0.285                0.158                 0.127                0.285                  −0.000
  C2        Dune                   31.6       0.267                0.129                 0.137                0.265                  +0.001
  C3o       Western Dune, open     34.8       0.242                0.093                 0.148                0.241                  +0.001
  C4        Main Forest            44.2       0.191                0.125                 0.064                0.190                  +0.001
  C3f       Western Dune, forest   46.1       0.183                0.061                 0.122                0.183                  −0.000
  --------- ---------------------- ---------- -------------------- --------------------- -------------------- ---------------------- --------------------

**Table : **Mean monthly head-space water balance decomposition by hydrogeological cluster, Newborough Warren 2005--2026. Recharge (β₁·Pc), atmospheric draw (β₂·PETc) and gravity drainage (β₃·hc_disp − α_B) are expressed as metres of water table change per month (m/month), where hc_disp is the mean displacement above the model's reference depth and α_B is the intercept, so that drainage is β₃ times the mean height above the cluster's fitted level (Section 3.4). Coefficients are the fitted-level model\'s cluster-centroid fits (Table 5), as in Figure 11a. Residuals are at most 0.6% of total losses in all clusters, consistent with the three-term formulation closing the water balance without requiring an unmeasured boundary contribution. All clusters receive nearly identical climate forcing: Pc = 84.3 mm/month, PETc = 54.1 mm/month. Drainage and AET percentages shown below. (Source: 16_water_bal_table.csv).

**A second estimate: the seasonal recession (Table 10)**

-   **Method.** Winter decline (November--February, when PET is small) divided by summer decline (June--September) estimates the drainage fraction of summer losses (Section 3.7.2). Both are head declines, so Sₐ cancels: the estimate does not depend on Section 4.2.4.
-   **Agreement.** Between the fitted-level model and the recession ratio the spread is 3 percentage points at C2, 10 at C3o and 1 at C3f. It widens to 19 at C1 and 14 at C4, where the recession ratio puts more of the loss into drainage than the fitted-level model. The depth-dependent model lies inside this range or within four points of it at every cluster and is kept as a record (Table 10).
-   **C4 matters most.** The fitted-level model makes it the most evapotranspiration-dominated cluster (drainage fraction 0.34); the recession ratio places it lowest of five (0.48).
-   **The recession ratio leans high.** Winter PET is small but not zero, and drainage is faster at the high heads of winter. Both inflate its drainage fraction.
-   **The fitted-level model\'s fractions** (the split is quoted from these): C1 0.44, C2 0.52, C3o 0.61, C4 0.34, C3f 0.67.
-   **What is carried forward.** The range between the fitted-level model and the recession ratio is the partition uncertainty in Table 11 and the hatched band of Figure 11b.

  ---------------------------- --------------------------- --------------------------- ---------------------------------- -------------------------- ------------------------------- ------------------------------------------------------------------
  Cluster                      Winter decline (mm/month)   Summer decline (mm/month)   AET = summer − winter (mm/month)   n months (winter/summer)   Drainage fraction (recession)   Drainage fraction: the fitted-level model; depth-dependent model
  C1 Lake Edge                 98.6                        155.6                       57.0                               22 / 42                    0.63                            0.44; 0.43
  C2 Dune                      80.1                        164.7                       84.5                               13 / 45                    0.49                            0.52; 0.51
  C3o (Western Dune, open)     88.2                        122.8                       34.6                               12 / 50                    0.72                            0.61; 0.65
  C4 Main Forest               60.1                        125.5                       65.5                               12 / 58                    0.48                            0.34; 0.33
  C3f (Western Dune, forest)   57.1                        84.6                        27.6                               17 / 54                    0.67                            0.67; 0.70
  ---------------------------- --------------------------- --------------------------- ---------------------------------- -------------------------- ------------------------------- ------------------------------------------------------------------

**Table : **Seasonal-recession partition of water-table losses by cluster (Section 3.7.2). Winter and summer figures are the mean month-on-month decline of the cluster-mean water table over months in which it fell (Δh \< 0), in the windows November--February and June--September; March is excluded as transitional. n months is the number of falling months behind each mean --- note the asymmetry, 12 to 22 winter months against 42 to 58 summer months. The recession drainage fraction is the winter mean divided by the summer mean; the evapotranspiration fraction is its complement. Both terms are head declines, so specific yield cancels in the ratio and the partition is Sₐ-free. The last column gives the fitted-level model\'s fraction, the one the split is quoted from, then the depth-dependent model\'s; the range of the three estimators (fitted-level model, the depth-dependent model and the recession ratio) is the partition uncertainty in Table 11 and the hatched band of Figure 11b. (Source: 16_water_bal_rec_table.csv).

**Indicative volumes (Table 11; Figure 11b)**

-   **Rainfall** is 1010 mm/yr at every cluster, the mean over the complete years of the record.
-   **Interception** at the forest clusters (C4, C3f) is 242 mm/yr (24%; Freeman, 2008), leaving 767 mm/yr at the ground.
-   **Interception is part of evaporation, not added to it.** The canopy evaporates the intercepted rain with energy from the same PET budget. The model is fitted on gross rainfall, so the water the canopy holds back shows as a smaller recharge coefficient: C3f\'s β₁ is 0.75 of C3o\'s, close to the share of rain that passes the canopy (all but 24%). The energy may also lower β₂ (C3f 1.13 against C3o 1.72), but the fit does not separate that from rooting and water-table depth.
-   **The split is **the fitted-level model\'s, and its range runs from the fitted-level model to the recession ratio (Table 10). At steady state total losses equal rainfall; the hatched band in Figure 11b spans that range.
-   **C4\'s actual evaporative loss** (Pᵢ + AET) under the fitted-level model exceeds the 490 mm/yr at C2. Soil evaporation and transpiration after interception make up 508 mm/yr of it.
-   **C3f\'s evaporative loss** under the fitted-level model is 499 mm/yr, and drainage takes the larger share.
-   **Drainage share, the fitted-level model to the recession ratio:** C1 44--63%, C2 49--51%, C3o 61--72%, C4 34--48%, C3f 67% on both.

+---------+----------------------+----------+--------+---------+---------------------------+-------------------------------+-------------------------------+
| Cluster | Label                | P        | Pᵢ (   | P_net   | AET, fitted-level model ( | Pᵢ + AET, fitted-level model  | Drainage, fitted-level model  |
|         |                      |          |        |         |                           |                               |                               |
|         |                      | (mm/yr)  | mm/yr) | (mm/yr) | mm/yr)                    | (mm/yr)                       | (mm/yr)                       |
+---------+----------------------+----------+--------+---------+---------------------------+-------------------------------+-------------------------------+
| C1      | Lake Edge            | 1010     | 0      | 1010    | 561                       | 561                           | 449                           |
+---------+----------------------+----------+--------+---------+---------------------------+-------------------------------+-------------------------------+
| C2      | Dune                 | 1010     | 0      | 1010    | 490                       | 490                           | 520                           |
+---------+----------------------+----------+--------+---------+---------------------------+-------------------------------+-------------------------------+
| C3o     | Western Dune, open   | 1010     | 0      | 1010    | 390                       | 390                           | 620                           |
+---------+----------------------+----------+--------+---------+---------------------------+-------------------------------+-------------------------------+
| C4      | Main Forest          | 1010     | 242    | 767     | 508                       | 750                           | 260                           |
+---------+----------------------+----------+--------+---------+---------------------------+-------------------------------+-------------------------------+
| C3f     | Western Dune, forest | 1010     | 242    | 767     | 256                       | 499                           | 511                           |
+---------+----------------------+----------+--------+---------+---------------------------+-------------------------------+-------------------------------+

***Table ****: **Indicative annual volumetric water balance by cluster, 2005--2026. At steady state, total losses (Pᵢ + AET + drainage) equal rainfall P at every cluster. Pᵢ is canopy interception, the rain caught by the canopy and evaporated from it (24% of P, measured at Newborough; Freeman, 2008), applied to C4 and C3f only. The water table receives the throughfall, P_net = P − Pᵢ, and AET and drainage split P_net. AET is actual evapotranspiration from net rainfall and the water table. Pᵢ + AET is the total actual evaporative loss. It is bounded by potential evapotranspiration (PET), except that a wet canopy can evaporate winter interception above it. It is computed before rounding, so it can differ by one from the sum of the rounded columns. AET and drainage are split by the fitted-level model; the range across the fitted-level model, the depth-dependent model and the seasonal recession ratio is shown graphically in Figure 11b as a hatched band. In Figure 11b Pᵢ is drawn on the loss bar between AET and drainage. (Source: 16_water_bal_vol_table.csv)*

![](Pictures/1000000100000CC600000DE531708043.png){width="6.2217in" height="6.627in"}**Figure :** Water balance decomposition by hydrogeological cluster, Newborough Warren 2005--2026. (a) the fitted-level model\'s mean monthly head-space decomposition: for each cluster, the left bar shows recharge (β₁ × mean P) and the right bar shows losses decomposed into drainage (β₃ × mean h_disp − α_B) and atmospheric draw (β₂ × mean PET). Drainage and AET percentages are shown below each cluster label. All clusters receive near-identical climate forcing: mean P = 84.3 mm/month, mean PET = 54.1 mm/month. (b) Indicative annual volumetric water balance. All clusters receive P = 1010 mm/yr; for forested clusters (C4, C3f) canopy interception (Pᵢ = 242 mm/yr, 24% of P; Freeman, 2008) is drawn on the input bar and, on the loss bar, between AET and drainage. The bars split the losses by the fitted-level model; the hatched band spans the three estimators (fitted-level model, the depth-dependent model and the seasonal recession ratio). (Source: 16_water_bal_bar_ms.png).

**

**

**

### []{#anchor-8}**Apparent Storage Coefficient Estimation**

WTF event-based median Sₐ estimates for all five groups, derived from 16--50 qualifying monthly rising-limb events per cluster, are presented in Table 12, and the full event-level distribution behind each cluster median in Figure 12. A month qualifies when net recharge exceeds 10 mm, the cluster-mean water table rises by more than 5 mm, and the resulting event-level Sₐ falls within a plausibility window of 0.01--0.50. The spread in event counts is not a sampling imbalance: the net-recharge criterion is met in 118 months at every cluster, as it must be when all clusters share one climate record, and the rise criterion in 75--89, fewer beneath the canopy where recharge is suppressed. What separates the clusters is the plausibility ceiling, which discards 37--78% of the months clearing both criteria --- 78% at C3f, which is why its event count is the lowest in the network; the 0.01 floor removes no events at any cluster. Because the ceiling censors only the upper tail, every event-median is biased low by an amount that scales with the censored fraction: removing the clip raises the medians by +0.11 (C1) to +0.41 (C3f), into a range of 0.34--0.81 that exceeds the drainable porosity of dune sand. The ceiling is therefore doing real work rather than trimming noise, but the correction it applies is not uniform across clusters, and at C3f the unclipped median (0.815) sits above the ceiling itself, so that cluster\'s estimate is set by the limit rather than by its own distribution. Uncorrected median values range from 0.231 (C1 Lake Edge) to 0.402 (C3o), with broad interquartile ranges reflecting the inherent noise in monthly cluster-mean data. The two forested clusters return uncorrected medians (C4: 0.382, C3f: 0.401) in the upper part of the open dune range (0.231--0.402), C3f at its top: the WTF method attributes the full rainfall to recharge when 24% is intercepted, inflating Sₐ. After applying the interception correction of 24% of P (Freeman, 2008), the forested cluster medians fall to 0.289 (C4) and 0.359 (C3f): C4 falls cleanly within the open dune range (0.231--0.402), and C3f lies inside it. The C3f estimate is the least reliable in the network --- a majority of its uncorrected rising-limb events (78%, against 40% after the interception correction) return event-level Sₐ at or above the 0.50 plausibility ceiling (Section 3.7.3), so its median is constrained by that limit rather than freely estimated, and its modest apparent response to the interception correction is partly an artefact of the clip; it is therefore reported as a weak corroborator. Within this corrected dataset, a secondary pattern is visible: C1 (Lake Edge; 0.231), C4 (Main Forest; 0.289) and C2 (Dune; 0.327) return lower corrected Sₐ than C3f (Western Dune, forest; 0.359) and C3o (Western Dune, open; 0.402) (Section 5.1). The pattern recurs in the per-well β₂ regression (Section 4.9.4) where elevation --- reflecting both vadose zone thickness and proximity to buried bedrock --- explains 92% of within-forest β₂ variance (86% leave-one-out).

![](Pictures/1000000100000752000003DDE5BB6087.png){width="6.2217in" height="3.2835in"}

**Figure : **Distribution of event-level apparent storage coefficient (Sₐ) from monthly rising-limb events, by cluster, with the interception-corrected forest variants hatched. Qualifying events satisfy Δh \> 5 mm, net recharge \> 10 mm and the plausibility window 0.01 \< Sₐ \< 0.50; the number of qualifying events (n) and the fraction removed by the 0.50 ceiling are given beneath each cluster. The ceiling censors the upper tail only, so each median is biased low by an amount that scales with the censored fraction --- from 37% at C1 to 78% at C3f, whose distribution is truncated hard against the limit. (Source: 17_wtf_03_event_boxplot.png).

An independent cross-check on these estimates is available from a second WTF method: an ordinary-least-squares regression of winter water-table rise on net recharge, which returns a per-cluster Sₐ from the regression slope (Table 12, OLS-winter column). The OLS estimates run lower than the event-medians at four of the five groups under the fitted-level model (mean ratio 0.94; higher only at C1); because the winter-OLS takes the model\'s drainage flux, it moves with the model. The two methods agree that C3f sits at the high-storage end. They diverge at C3o, which the event-median places next to C3f and the OLS well below them (0.301). The OLS fit is weakest at C4 (R² = 0.88) and next at C1 (0.89). At C4 (Main Forest) the interception-corrected event-median is the estimate carried forward. Across both methods, the event-based median is retained as the primary Sₐ estimate for each cluster; the OLS regression serves as a corroborating check on the spatial pattern.

A third, independent WTF estimator --- the rapid-recharge-event method of Crosbie et al. (2005; Section 3.7.3) --- provides a further check that shares the assumptions of neither the event-median nor the winter-OLS estimate. Selecting only short, sharply-rising episodes in which drainage during the rise is negligible, it returns cluster median Sₐ values of 0.225 (C1, 95% CI \[0.186, 0.246\], n = 17), 0.345 (C2, \[0.286, 0.375\], n = 14), 0.372 (C3o, \[0.254, 0.414\], n = 8), 0.364 (C4, interception-corrected, \[0.293, 0.449\], n = 10) and 0.365 (C3f, interception-corrected, \[0.227, 0.428\], n = 12). At C3o (Western Dune, open) the two drainage-insensitive estimators agree (0.402 and 0.372), while the winter-OLS, which takes the fitted-level model\'s drainage flux, falls below them (0.301); the high-storage placement of the deep-sand cluster therefore rests on the two drainage-insensitive estimators. At C1 (Lake Edge) all three lie low and close together (0.225, 0.231 and 0.268), so the low-storage placement of C1 is now supported by all three. The coarse Sₐ gradient across the network is therefore consistent across three methodologically distinct estimators, while the fine ordering at the high-storage end (C3o versus C3f) remains method-dependent --- the winter-OLS placing C3f highest, the event-median and the rapid-event method placing C3o highest --- and all three, as noted, are upper bounds on effective storage rather than point estimates.

Individual well Sₐ values underlying the spatial mapping of Figure 13 are considered separately below. All five WTF medians exceed the literature specific yields for unconfined dune sand and, at C1, glacial till (C1: 0.08; C2, C3o, C4 and C3f: 0.12; Fetter, 2001) --- benchmark values, not inputs to the Sₐ-free water balance of Section 4.2.3 --- by a factor of two to three, consistent with the known tendency of monthly WTF to conflate gravity drainage with capillary fringe release (Healy and Cook, 2002; Scanlon et al., 2002). The WTF estimates should therefore be interpreted as upper bounds on effective storage. Direct field measurement by slug test or pumping test at representative wells per cluster is identified as a priority for future work.

  ---------------------------------------- -------------- ------- ------------ --------------- ------------- --------------- -----
  C1 Lake Edge                             ****0.08****   0.231   50           ****0.268****   ****51****    ****0.225****   17
  C2 Dune                                  0.12           0.327   44           ****0.297****   ****50****    ****0.345****   14
  C3o (Western Dune, open)                 ****0.12****   0.402   ****32****   ****0.301****   ****51****    ****0.372****   8
  C4 Main Forest                           0.12           0.382   31           ****0.341****   46            ****            
  C3f (Western Dune, forest)               0.12           0.401   16           ****0.393****   50            ****            
  C4 Main Forest (corrected)               0.12           0.289   ****47****   ---             ****---****   ****---****     ---
  C3f (Western Dune, forest) (corrected)   0.12           0.359   32           ---             ---           ****---****     ---
  ---------------------------------------- -------------- ------- ------------ --------------- ------------- --------------- -----

***Table ****:** Apparent storage coefficient (Sₐ) estimates by hydrogeological cluster derived from the water table fluctuation (WTF) method (Healy and Cook, 2002). Event-based median Sₐ computed from monthly rising-limb events satisfying Δh \> 5 mm, net recharge P − PET \> 10 mm, and an event-level Sₐ within the plausibility window 0.01--0.50, over the monitoring period April 2005 to February 2026. For the forested clusters (C4, C3f), two estimates are reported: uncorrected (using gross rainfall) and corrected (net recharge adjusted for 24% canopy interception following Freeman, 2008). The corrected C4 median (0.289) falls within the range of the open dune clusters (0.231--0.402) and the C3f median (0.359) lies inside it; the C3f estimate is constrained by the 0.50 plausibility clip and is treated as weakly corroborative. The C4 result, together with the continuous interpolated Sₐ surface (Figure 13), is consistent with broadly uniform aquifer storage across the site. Monthly WTF estimates are known to overestimate Sₐ through conflation of gravity drainage with capillary fringe release (Healy and Cook, 2002; Scanlon et al., 2002) and should be interpreted as upper bounds rather than point estimates of long-term effective storage. Two further, independent WTF estimators are shown alongside: the drainage-corrected winter OLS regression (Sₐ OLS-winter, Approach A) and the rapid-recharge-event median of Crosbie et al. (2005) (Approach C). Neither is fitted to the separately tabulated interception-corrected forest series, shown as \'---\'; the rapid-event estimate is itself interception-corrected at C4 and C3f. Each estimate is followed by the number of observations it rests on --- qualifying rising-limb events (n events), winter months in the regression (n months) and rapid-recharge episodes (n episodes). Sy assumed is the literature specific yield for unconfined dune sand and, at C1, glacial till (Fetter, 2001), shown as a comparison benchmark; it is not an input to the Sₐ-free water balance of Section 4.2.3. The event-median remains the primary estimate (see text). (Source: 17_wtf_01_sy_estimates.csv).*

**Individual well WTF Sₐ estimates were derived from 12--59 qualifying rising-limb events per well (mean 41 across the 66-well reference network). Per-well cluster-mean values --- C1: 0.240, C2: 0.327, C3o: 0.382, C4: 0.284, C3f: 0.359 --- are consistent with the cluster-aggregate estimates of Table 12. These per-well means are by-products of the spatial interpolation: they describe the inputs to Figure 13 and preserve within-cluster variability, but each per-well Sₐ is noisier than the cluster-aggregate estimate of Table 12, which fits a single median to the smoothed cluster-mean hydrograph and is therefore more robust as an estimate of cluster storage. The well-level analysis is presented here for its spatial content rather than as a competing storage estimate. The spatial distribution of Sₐ, shown in Figure **13, is broadly uniform across the site, with no abrupt discontinuities coinciding with the cluster margins.**

![**Figure :** Interpolated WTF Sₐ surface for the combined reference and extended networks, Newborough Warren 2010--2026. Per-well event-median Sₐ interpolated by piecewise-linear (Delaunay) interpolation over 2 m LiDAR DEM hillshade. Filled markers denote reference-network wells; open markers denote extended-network wells classified by Pearson affinity (Section 4.3, best-match cluster). Forest cluster (C4, C3f) wells are interception-corrected following Freeman (2008). CEH15 (forest slack floor) is excluded from interpolation and marked with a red cross: its Sₐ is anomalous against the surrounding aquifer. CEH12 (ridge/bedrock setting), also excluded, is not drawn: its record ends in November 2010, too short in the fit window for an estimate. Per-well cluster-mean Sₐ values --- C1: 0.240, C2: 0.327, C3o: 0.382, C4: 0.284, C3f: 0.359 --- are consistent with the cluster-aggregate estimates of Table 12. Sₐ rises across the site from about 0.22 at the lake edge and in the northern forest to about 0.40 in the south-west, with no abrupt discontinuities coinciding with cluster margins. (Source: 18_wtf_04_sy_contour_extended.png) LiDAR data: © NRW & OS](Pictures/100000010000076400000615EC999E60.png "fig:"){width="6.1016in" height="5.0217in"}

## []{#anchor-9}Checking the Clusters: Pearson Affinity Analysis

**Most wells keep their cluster.** Of the 66 reference wells, 63 keep their Ward\'s cluster under the Pearson affinity analysis (Section 3.3). Each well is graded by the gap Δr between its correlation with its own cluster centroid and with the next:

-   **Core** (Δr \> 0.05): 31 wells, with one clearly dominant affinity --- the stable anchors of each zone.
-   **Fuzzy** (Δr \< 0.05): 32 wells, with two close affinities --- where one regime grades into the next.
-   **Spy** (best match is not the assigned cluster): three wells, all with \|Δr\| below 0.017, so borderline: NW13 and WMC4 (assigned C3o) match C2 best, and CEH10 (assigned C2) matches C3o best.

**Multi-Cluster Affinity (MCA)** --- three or more centroids at r \> 0.90 --- is flagged at 24 of 66 wells (Figure 15a):

-   20 in the C1/C2/C3 transition of the mid-eastern dune;
-   4 on the C2/C3/C4 boundary.

The count measures how much of each hydrograph the clusters share (the rainfall signal every well carries), not how well they are separated. Separation rests on the shape of the response once that shared signal is removed: the correlation distance of Section 3.2.1, the bootstrap stability of Section 4.2, and the covariate test of Section 3.2.

**Extended network** (Section 3.3.3; Figure 15b). Of the 22 extended wells, all but three (NW12, CEH12 and L1) were classified against the reference centroids: 6 Ext_Core and 13 Ext_Fuzzy. Their records overlap the centroids less, so the margins are compressed and Fuzzy predominates.

**The clearfell wells** sit on the boundary between C4 and the Western Dune\'s forest wells (C3f), and one of them, FE3, carries an MCA flag (Table 13; Figure 14 plots the extended-network wells, not WMC3):

-   FE2 and FE3 match C3f (Western Dune, forest) best, FE2 with C4 a close second; FE1, FE4 and LIS1 match C4 Main Forest best.
-   WMC3, a reference well assigned to C3f, matches C3f best, with C4 a close second.
-   The gaps between best and next are small (Table 13): the clearfell zone sits on the boundary between C3o, C4 and C3f. Forest-range affinities (C4 or C3f) persist despite the December 2017 clearfell (Section 5.1.1).

  ------ ------------ ------- ------ -------
  Well   Best match   r       Next   Δr
  FE1    C4           0.989   C3f    0.046
  LIS1   C4           0.974   C3o    0.026
  FE2    C3f          0.970   C4     0.000
  FE4    C4           0.968   C3f    0.009
  FE3    C3f          0.982   C4     0.059
  WMC3   C3f          0.969   C4     0.025
  ------ ------------ ------- ------ -------

**Table : **Pearson affinity of the clearfell wells to the five group centroids (Script 06). Best match is the centroid the well's z-scored record correlates with most strongly, r that correlation; next is the second-best centroid and Δr the gap between the two. FE1--FE4 and LIS1 are extended-network wells; WMC3 is a reference well assigned to C3f. (Source: 06_pear_membership_audit_sitewide.csv).

![**Figure :** Pearson affinity analysis of selected reference and extended network wells, showing the correlation coefficient (r) between each well\'s z-scored time series and each of the four cluster centroids. Wells are selected to illustrate the range of affinity confidence from strong single-cluster dominance (Core members) to near-equal competing affinities (Fuzzy members), along with wells in or close to the clearfell experiment. (Source: 06_pear_01_affinity_chart_extended.png)](Pictures/100000010000075800000330A7D595E5.png "fig:"){width="6.1752in" height="2.6909in"}

******

******

******

![**Figure a**: Spatial distribution of the four hydrogeological clusters checked by Pearson affinity analysis against the four cluster centroids, reference network (66 wells, records ≥ 100 months to February 2026). Points coloured by group: the cluster, with C3 shown as its open (C3o) and forest (C3f) wells. Symbology denotes Pearson affinity confidence: circles = Core members (Δr \> 0.05), diamonds = Fuzzy members (Δr \< 0.05; number inside diamond = secondary cluster), stars = Spy classifications (Pearson best-match ≠ Ward\'s-assigned cluster; number inside star = best-match cluster). Large hollow overlays identify Multi-Cluster Affinity (MCA) wells: convergence r \> 0.90 with three or more cluster centroids; overlay shape encodes the specific MCA combination. LiDAR: © NRW & OS (Section 11). (Source: 05_pear_01_spatial_confidence_map.png)](Pictures/10000001000006CD0000055E7FBD81AE.png "fig:"){width="6.0693in" height="4.7898in"}******

![](Pictures/10000001000006BC00000560ED699329.png){width="6.0626in" height="4.8388in"}*****Figure ********b.****** Pearson affinity integration map, full 88 well network. Cluster identity encoded by marker shape; fill distinguishes network membership (reference = dark, extended = light grey, Spy = white with bold edge). LiDAR: © NRW & OS (Section 11). (Source: 06_pear_02_integration_map.png)*

**Three further checks** use evidence the Pearson analysis does not (Scripts 28, 29, 31 and 31b).

**1. Is C3o just C2 with a coastal drift? No** (Script 28).

-   Each cluster-level C3o well with a coast distance was de-trended against the coastal-retreat gradient (Section 4.10.2; forest-free linear-capped fit, δ₀ = −33.2 mm yr⁻¹, L_cg ≈ 500 m) and re-classified with Ward\'s correlation distance.
-   Of the 10 testable C3o wells, all but CEH21 matched C3o before de-trending (CEH21 matched C3f). After de-trending all 10 match C3o and none moves to C2 (0).
-   They stay in C3o under four of the five sensitivity variants; under the summer variant CEH21 returns to C3f. Every C2 well keeps its assignment.

**2. What varies within the Western Dune?** (Script 29).

-   A panel regression of nine per-well metrics on five predictors (the exponential coastal predictor of Section 4.10.2, distance to CEH36, distance to the forest edge, ground elevation, depth to water) explains R² = 0.81 of β₁, 0.33 of β₃ and 0.35 of the recession time t_R.
-   The coastal predictor\'s coefficient against per-well slopes is +1.44 on its own and +1.07 in the five-predictor model, where it remains the strongest unique predictor (ΔR² 0.10).
-   Strongest unique predictor: the coastal predictor for β₃, the recession time and the per-well slopes; distance to the forest edge for β₂; depth to water for β₁.
-   Along the south-west to north-east axis β₁ rises inland (r = +0.85, p \< 0.001); under the fitted-level model β₃ rises only weakly (r = +0.28, p = 0.276, not significant); WTF Sₐ falls inland from 0.43 to 0.24 (r = −0.79, p \< 0.001; the 17 Western Dune wells with a coastal distance).
-   At k = 5 the Western Dune is the first cluster to split (into 15 and 10 wells), C2 staying intact; it is the least stable cluster under bootstrap (median co-assignment 0.74).

**3. Is the partition recoverable from evidence the clustering never used? In part** (Scripts 31, 31b).

-   **Spatially compact:** mean within-cluster separation 644 m; same-cluster join-count z = 17.1; Moran\'s I 0.45--0.60 for the five cluster indicators (each p ≤ 0.0001).
-   **Separated by what the clustering did not see:** distance to coast, ground elevation and the hydrograph descriptors that do not depend on the correlation metric (Table 14); the canopy polygon recovers the two forest clusters with κ = 0.66 (0.96 without edge wells).
-   **The SSM coefficients**, fitted after the clustering, separate them too (η² = 0.42 to 0.86, strongest for β₃; LCSC 0.53; WTF Sₐ 0.55).
-   **Other linkages and distances** reproduce the partition in part: adjusted Rand index (ARI) 0.76 (average), 0.72 (complete), 0.81 (Spearman), 0.43 (dynamic time warping), against Ward\'s.
-   **No single descriptor reproduces it** (Table 14). Easting and the forest flag separate the clusters most strongly yet recover little of the partition alone: easting reaches ARI 0.40, the forest flag 0.19 and no other descriptor 0.3.

  ------------------------------------ ------ ------- ------------
  Ground elevation                     0.17   0.06    continuous
  Seasonal amplitude                   0.19   −0.01   continuous
  Dry depth                            0.32   0.07    continuous
  Summer minimum                       0.46   0.24    continuous
  Mean depth to water                  0.48   0.24    continuous
  Distance to coast (Caernarfon Bay)   0.59   0.27    continuous
  Forest (canopy flag)                 0.59   0.19    flag
  Easting                              0.77   0.40    continuous
  ------------------------------------ ------ ------- ------------

**Table : **Separation against recoverability for single descriptors (Script 31b). η² (separation) is the share of the descriptor's variance that lies between the five groups; ARI (recovered alone) is the adjusted Rand index between the five groups and a five-group clustering of the wells on that descriptor alone (1 = the partition recovered, 0 = chance). Kind: a continuous descriptor or a binary flag. (Source: 31b_separation_vs_recoverability.csv).

**Filling gaps from cluster-mates** (Section 3.3.4; Figure 16; Table 15). The nearest cluster-mate is the adopted donor rule.

-   **It beats the climate model (fitted-level model) in both windows**, by most in the early window, which holds the 2006--08 excess the model cannot reproduce (Table 15).
-   **The other donor rules are close behind**; the cluster median is the poorest of them.
-   **Distance matters as well as the cluster:** the error rises with the distance between donor and target (Figure 16b; Spearman ρ = +0.61).

  ------------------------------------ ------- ------- -------
  Nearest cluster-mate (adopted)       0.063   0.038   0.041
  Nearest well                         0.075   0.037   0.041
  Best-correlated well                 0.083   0.037   0.043
  Cluster median                       0.072   0.056   0.061
  Climate model (fitted-level model)   0.152   0.116   0.122
  ------------------------------------ ------- ------- -------

**Table : **Median error (m) in the held-out spring level by donor rule (Script 51), twin wells excluded. The early window runs from March 2006, the late window to the end of the reference record; pooled is both. The climate model is the state-space model (fitted-level model) with no donor. (Source: 51_04_gapfill_scores.csv).

**Coverage.** Filled by the rule, 68 wells gain 4,231 reconstructed months, and 40 gaps have no qualifying donor. Accepting donors read through half the gap gives 74 wells and 4,836 months, with 24 gaps left. In the median filled well no month needed the donor outside the range its line was fitted over.

**The grouping does not carry back to 1989--96** (Figure 16c).

-   The 11 CCW wells clustered on their early record agree with their modern clusters at ARI 0.06 (p = 0.30); only 48% of the pairs that share a modern cluster were grouped together then.
-   Clustered on their modern record, the same wells reproduce the modern partition at 0.71, so the number of wells is not what prevents agreement.
-   The disagreement has a pattern. NW6, NW5 and WMC2 (now C3o) grouped with NW3 and NW4 (now C2); NW10, NW11, NW13 and NW9 grouped together though they now fall in three clusters. The author\'s charts saw the same: 3 of the 3 he marked "similar" drew their wells from one modern cluster.
-   Many early readings sit at the foot of the pipe. Keeping them gives −0.04; using only the 9 least-affected wells gives 0.02, no better than chance. Neither reaches the rule.
-   Durability is therefore not shown --- which is not the same as shown to differ: twelve wells over seven years is a weak test.

![Figure : Filling gaps from cluster-mates. (a) The error in the held-out spring level (MSL) for each donor rule, in the early window (from March 2006, red) and the late window (to the end of the reference record, blue), with twins excluded; bars are medians, on a log scale, and the SSM (fitted-level model) rule is the climate-only reference. (b) The same error against the distance between donor and target, for the nearest-well and best-correlated rules; the dashed line marks the twin distance. (c) The eleven CCW wells with a cluster today: their modern cluster (rows) against their group when clustered on 1989--96 alone (columns). (Source: 51_07_cluster_gap_fill.png)](Pictures/NRG12EBB2FA3D6DE9920FE0FEF0.png "fig:"){width="15.799cm" height="5.417cm"}

## []{#anchor-10}Model Benchmarking: State-Space Model Comparison with Traditional Linear Models

**The two models fit equally well one step ahead; only the SSM stays on track when left to run.** Both were compared as set out in Section 3.4.2 (Table 16):

-   **One step ahead**, with each month corrected by the previous month\'s observed level, the two are almost identical: median R² 0.93 for the traditional linear model (TLM) and 0.93 for the state-space model (SSM).
-   **Run freely for 98 months**, with no correction, the TLM drifts away where head-dependent drainage is strong; the SSM holds, because its drainage term pulls the level back. At CEH6 (C1 Lake Edge) the TLM\'s NSE is 0.08 and the SSM\'s +0.91 (Figure 17).
-   **Across the 64 benchmark wells** the median NSE is 0.88 for the SSM and 0.46 for the TLM, a median gain of +0.41. The SSM\'s NSE is positive at 64 of 64 wells, the TLM\'s at 62. The SSM scores below the TLM at no well.

**The gain is largest in the open dune and smallest in the forest** (Table 17; Figures 18a, 18b).

-   C1 Lake Edge gains most, then C2 and C3o.
-   The two forest clusters gain least. C4 is where β₃ is lowest (0.007; Section 5.2.3), so the drainage term the TLM lacks matters least there.
-   On the maps the largest gains lie in the C1 lake-buffer sector and the eastern dune, and the smallest at the C4 wells on the forest boundary.

**Letting atmospheric draw fade with depth changes little** (Table 18). The depth-dependent PET grid search (Section 3.7.1) tests whether the fixed β₂ term misses part of the atmospheric draw. It lets the PET signal fall off with water table depth over an attenuation length L_E, the depth over which the signal falls by a factor of e.

-   It gains a little at C4, and less at C3f and C3o.
-   It adds nothing at C1 and C2, where the best fit has no attenuation at all.
-   Its interpretation is in Sections 5.2.2 and 5.6.1.

![](Pictures/10000001000007550000053950E3C068.png){width="6.2217in" height="4.4318in"}**Figure : **Dual-model performance comparison at Lake Edge well CEH6. Upper panel: one-step diagnostic fit --- both TLM and SSM track observed water levels closely when corrected with real observations at each step. Lower panel: iterative 98-month autonomous simulation without observational correction --- the TLM (NSE = 0.08) diverges rapidly, while the SSM (NSE = +0.91) maintains physical consistency through its storage decay term. CEH6 improves by +0.82, against a median gain of +0.41 across the 64 benchmark wells. (Source: 08_lcsc_01_ceh6_showdown.png)

  ------------------------------- --------- --------- ---------------
  Metric                          TLM       SSM       Improvement Δ
  Median one-step R²              0.929     0.935     0.0059
  Median iterative R²             0.637     0.879     0.2294
  Median iterative NSE            0.460     0.876     0.4143
  Wells with iterative NSE \> 0   62 / 64   64 / 64   ---
  Max NSE improvement (CEH25)     −0.180    0.897     1.0770
  CEH6 iterative NSE              0.084     0.908     0.8242
  CEH14 iterative NSE             0.291     0.550     0.2591
  ------------------------------- --------- --------- ---------------

**Table : **Model benchmarking summary comparing the Traditional Linear Model (TLM) and State-Space Model (SSM) across the 64 benchmark wells. Performance evaluated over the comparison window (January 2018 to February 2026) at each well. One-step R² uses observed h(t−1) at each step; iterative NSE uses simulated h(t−1) over the full 98-month evaluation window without observational correction. For the median rows, Δ is the median of the per-well improvements (not the difference of the column medians). CEH6, the illustrative C1 Lake Edge well shown in Figure 17, is among the wells with the largest NSE improvement; the SSM returns a negative NSE at 0 wells, and scores below the TLM at no well. (Source: 08_lcsc_04_table3_benchmark_summary.csv).

![**Figure a: **SSM gain over TLM across the 64 benchmark wells. Iterative R² improvement --- largest gains in the Lake Edge sector and eastern dune, smallest in the Main Forest cluster where the TLM already performs adequately. (Source: 08_lcsc_02_r2_improvement_map.png) LiDAR data: © NRW & OS; see Section 11 for full attribution.](Pictures/100000010000079B000005286055A35E.png "fig:"){width="6.1555in" height="4.1728in"}

![](Pictures/100000010000079B00000528C5362B0C.png){width="6.2654in" height="4.2477in"}***Figure ****b:** SSM gain over TLM across the 64 benchmark wells. NSE improvement --- corresponding spatial pattern with the largest gains concentrated in the C1 Lake Edge cluster. The spatial pattern of improvement suggests where subsurface structural boundaries lie, without invasive coring. (Source: 08_lcsc_03_nse_improvement_map.png) LiDAR data: © NRW & OS; see Section 11 for full attribution.*

  -------------------------- ---- ------ ------ ------- ---------
  C1 Lake Edge               7    0.18   0.91   +0.74   6 / 7
  C2 Dune                    25   0.40   0.90   +0.53   24 / 25
  C3o Western Dune, open     16   0.50   0.88   +0.38   16 / 16
  C4 Main Forest             9    0.70   0.82   +0.10   9 / 9
  C3f Western Dune, forest   7    0.63   0.85   +0.21   7 / 7
  -------------------------- ---- ------ ------ ------- ---------

**Table : **Iterative NSE by cluster, traditional linear model (TLM) against the state-space model (SSM, fitted-level model), over the comparison window (January 2018 to February 2026) at each benchmark well. NSE values are medians over the cluster's wells; ΔNSE is the median of the per-well gains, not the difference of the two medians; n is the number of benchmark wells. The SSM's NSE is positive at every well, so the last column gives the TLM's count against the cluster total. (Source: 08_cluster_nse_medians.csv).

  -------------------------- ------- ------- -------- ------
  C1 Lake Edge               0.915   0.915   0.000    none
  C2 Dune                    0.906   0.906   0.000    none
  C3o Western Dune, open     0.916   0.920   +0.004   1.82
  C4 Main Forest             0.764   0.796   +0.032   5.00
  C3f Western Dune, forest   0.870   0.877   +0.007   0.95
  -------------------------- ------- ------- -------- ------

**Table : **Depth-dependent PET grid search by cluster (Script 15, fitted-level model): iterative NSE of the cluster SSM with a fixed β₂ and with the PET term attenuated exponentially with water table depth, the gain ΔNSE, and the best-fit attenuation length L_E, the water table depth over which the PET signal falls by a factor of e. None: the best fit has no attenuation. (Source: 15_03_benchmark_table.csv; L_E from 15_report_numbers.csv).

## []{#anchor-11}Dune Scraping Intervention Analysis

### []{#anchor-12}**Background Environmental Drift**

**Both control wells are deepening on their own, before any scraping effect is looked for.** Three dune-slack dipwells had their ground surface lowered by mechanical scraping:

-   **CEH36**, scraped in April 2015;
-   **CEH18** and **CEH21**, scraped in October 2023.

CEH4 and CEH22 are the paired controls. The analysis has two tiers (Section 3.5): Tier 1 measures each control\'s drift against the regional mean; Tier 2 then compares each treatment well with its control.

Tier 1 result (Section 3.5.3; Figure 19):

-   Both controls show an accelerating negative CUSUM over the monitoring period.
-   By early 2026 the CUSUM reaches −10.61 m at CEH4 and −19.46 m at CEH22.
-   CEH22 is the more severe, accelerating markedly from 2021 onwards.
-   Both deteriorate independently of any management action (Section 5.4.3).
-   CEH4 sits on the eroding coastal margin. Its deepening is consistent with coastal retreat together with the warren-wide decline; the record cannot separate the two, and no felling pulse is resolved at CEH4.

![**Figure : **Tier 1 background environmental drift analysis. CUSUM time series for control wells CEH4 (left) and CEH22 (right) decomposed by management era relative to the regional mean. Upper panels show monthly Δ water level (control well minus regional mean) with era mean levels indicated by dashed horizontal lines. Lower panels show cumulative CUSUM trajectories. A rising CUSUM indicates the well is performing above the regional mean (shallower water table); a falling CUSUM indicates below-average performance (deeper water table). The accelerating negative CUSUM at both control wells is consistent with a system-wide deterioration trend independent of local management interventions. (Source: 09_scrape_05_tier1_background_drift.png)](Pictures/100000010000076A000005D7F202093E.png "fig:"){width="6.2110in" height="4.8922in"}

Any scraping benefit therefore has to be measured after allowing for this background decline.

### []{#anchor-13}Paired BACI and Robustness

**CEH36 in the Pure Scraping era (April 2015 to December 2017) is the only well and era to show a net benefit after Tier 1 correction.** The benefit is modest, and three independent methods all find it (Figure 21c):

-   **Raw BACI against CEH4:** +0.128 m.
-   **Synthetic control** from 11 donor wells: +0.141 m.
-   **SSM forward residual:** +0.120 m. This is an autonomous-forecast estimator and the most conservative of the three.

The two control-differenced methods (the first two) agree closely.

**The Tier 2 CUSUMs, well by well (Figure 20):**

-   **CEH36** rises from April 2015, and more steeply from 2018 onwards as CEH4 deteriorates. The synthetic control separates the scraping signal from CEH4\'s own trajectory (Figure 21).
-   **CEH18** sits consistently negative relative to CEH4 throughout the record, including the pre-scraping baseline. Only a modest recovery is visible after the October 2023 scraping.
-   **CEH21** rises from 2022 onwards, but it is read against CEH22, a control that is itself deteriorating (Section 4.5.1). That inflates the apparent relative improvement, so these results are noted for completeness only.

**After Tier 1 correction, the CEH36 gain is eroded in the Felling Pulse era, and nothing survives at CEH18 or CEH21.**

-   **CEH36, Felling Pulse era:** the net benefit against the CEH21 coastal benchmark reverses to −0.055 m. Against CEH4 the paired step falls to +0.023 m but does not reverse. The deepening at CEH4 (consistent with coastal retreat together with the warren-wide decline) progressively erodes the scraping gain.
-   The raw Tier 2 CUSUM shows CEH36 rising strongly relative to CEH4 through this period. As above, that reflects CEH4\'s own deterioration, not a genuine improvement at CEH36.
-   **CEH18:** no scraping-specific response survives Tier 1 correction; the corrected net benefit after scraping is −0.075 m.
-   **CEH21:** its paired control (CEH22) is itself on a coastal erosion trajectory, so a net benefit cannot be reliably estimated.
-   For both CEH18 and CEH21 the monitoring window is short (two post-scraping summers). The analysis is likely underpowered to detect a benefit the size of CEH36\'s.

**The control CEH4 also deepens in summer.** Figure 23 shows the annual summer minima of all three treatment wells by management era, against the SD15b / SD16 community-mean levels of Curreli et al. (2013). CEH4\'s era mean summer minima are −1.075 m at baseline, −1.053 m in the Pure Scraping era and −1.147 m in the Felling Pulse (Table 20). As at Tier 1, this is consistent with coastal retreat at an eroding-margin well together with the warren-wide decline documented in Section 4.8.1; the record cannot separate the two, and no felling pulse is resolved at CEH4. Management benefit must therefore be assessed against this background trajectory, not in absolute terms.

![**Figure :** Tier 2 paired CUSUM analysis at treatment wells CEH36 (top), CEH18 (centre) and CEH21 (bottom), differenced against matched controls (CEH36 and CEH18 vs CEH4; CEH21 vs CEH22). Left panels: monthly Δ water level relative to control with era means as dashed lines. Right panels: cumulative BACI CUSUM --- rising indicates the treatment well becoming shallower relative to control, falling indicates deepening. CEH36 shows a rising CUSUM from April 2015, steepening from 2018, though this partly reflects the progressive deterioration of CEH4 rather than genuine improvement at CEH36. Neither CEH18 nor CEH21 shows a scraping response that survives Tier 1 correction; CEH21\'s apparent post-2022 rise reflects deterioration of its control (CEH22) through coastal erosion rather than a scraping benefit. (Source: 09_scrape_06_tier2_scraping_signal.png).](Pictures/1000000100000757000009FE336AFF1F.png "fig:"){width="5.5826in" height="7.6000in"}

![**Figure : **Three-method robustness assessment of the scraping signal at CEH36. (a) Raw BACI gap series (CEH36 minus CEH4, brown) and synthetic control gap series (CEH36 minus donor composite, blue), with intervention dates marked. The persistent positive offset after April 2015 is consistent with the scraping step change, and the two gap series stay close together through the post-2018 record. (b) SSM forward residual at CEH36, computed by calibrating the model on the pre-scraping period and running forward iteratively. Green shading indicates periods where CEH36 is shallower than the SSM prediction. The residual is positive in nearly every month of the post-scraping record, indicating that the water table sits systematically above the level predicted by the pre-intervention model --- consistent with a permanent structural benefit from scraping. The residual reaches nearly 0.4 m in 2018, the first year after the clearfell, falls below 0.2 m through 2020--2023 and rises again after October 2023, to a similar height by late 2025; it does not show a lasting further gain from the canopy removal. (c) Pure Scraping era step changes from three independent methods: Raw BACI vs CEH4 (+0.128 m), synthetic control (+0.141 m), and SSM residual (+0.120 m). All three return a positive benefit, with the two control-differenced methods near 0.13 m. (Source: 09_scrape_08_ceh36_robustness.png)](Pictures/1000000100000652000005A1E9964A23.png "fig:"){width="6.2217in" height="5.5409in"}**

### []{#anchor-14}Drainage Coefficient Response

**β₃ rises at the treated well CEH36, but it rises as much at its unscraped control CEH4, so the change is not read as a scraping effect (Table 19; Figure 22).** Era by era:

-   **CEH36** (treatment): 0.107 at baseline → 0.143 in the Pure Scraping era.
-   **CEH4** (its control): 0.098 → 0.162 over the same period, a comparable increase.
-   **CEH18** (treatment): 0.083 at baseline → 0.119 → 0.183 after the October 2023 scraping.
-   **CEH21** (treatment): 0.106 → 0.069 → 0.118, recovering.
-   **CEH22** (CEH21\'s control): flat, at 0.171, 0.192 and 0.190.

The β₃ increase is shared by the unmanipulated CEH4 but not by CEH22. The per-well era estimates, with confidence intervals and p-values, are in Table 19; their reading is in Section 5.4.3.

  ------- ----------- ------------------ ------- ------------------ --------- --------
  Well    Role        Era                β₃      95% CI             p-value   Sig
  CEH36   Treatment   Baseline           0.107   \[0.039, 0.174\]   0.003     \*\*
  CEH36   Treatment   Pure Scraping      0.143   \[0.073, 0.214\]   \<0.001   \*\*\*
  CEH36   Treatment   Felling Pulse      0.134   \[0.078, 0.189\]   \<0.001   \*\*\*
  CEH18   Treatment   Baseline           0.083   \[0.050, 0.116\]   \<0.001   \*\*\*
  CEH18   Treatment   Felling Pulse      0.119   \[0.047, 0.191\]   0.002     \*\*
  CEH18   Treatment   After Scraping     0.183   \[0.048, 0.319\]   0.010     \*\*
  CEH21   Treatment   Baseline           0.106   \[0.056, 0.155\]   \<0.001   \*\*\*
  CEH21   Treatment   Coastal Drawdown   0.069   \[0.021, 0.118\]   0.006     \*\*
  CEH21   Treatment   After Scraping     0.118   \[0.017, 0.219\]   0.023     \*
  CEH4    Control     Baseline           0.098   \[0.053, 0.144\]   \<0.001   \*\*\*
  CEH4    Control     Pure Scraping      0.162   \[0.102, 0.222\]   \<0.001   \*\*\*
  CEH4    Control     Felling Pulse      0.143   \[0.094, 0.193\]   \<0.001   \*\*\*
  CEH22   Control     Baseline           0.171   \[0.123, 0.220\]   \<0.001   \*\*\*
  CEH22   Control     Coastal Drawdown   0.192   \[0.124, 0.259\]   \<0.001   \*\*\*
  CEH22   Control     After Scraping     0.190   \[0.055, 0.324\]   0.008     \*\*
  ------- ----------- ------------------ ------- ------------------ --------- --------

**Table :** Era-specific β₃ storage decay coefficients at scraping treatment and control wells with 95% confidence intervals. Treatment wells (CEH36, CEH18, CEH21) shaded mid-grey; control wells (CEH4, CEH22) shaded light grey. The β₃ changes at the control wells are not read as a scraping effect: CEH4 rises in the Pure Scraping era, before the December 2017 clearfell, and falls again in the Felling Pulse, and CEH22 is flat within its confidence intervals. Treatment-well era-specific β₃ estimates are plotted in Figure 22. Significance: \*\*\* p \< 0.001, \*\* p \< 0.01, \* p \< 0.05. (Source: 09_scrape_04b_beta3_era_summary.csv).

******

![**Figure : ** Era-specific β₃ storage decay coefficients with 95% confidence intervals at scraping treatment wells (CEH36, CEH18, CEH21) and their unscraped controls (CEH4, CEH22). Each symbol represents a management era: Baseline (hollow circle), Pure Scraping (filled square), Felling Pulse (triangle), After Scraping (diamond) and Coastal Drawdown (inverted triangle). Where confidence intervals overlap between eras, β₃ changes are not statistically distinguishable. CEH36 rises from Baseline (0.107) to Pure Scraping (0.143) and eases to 0.134 in the Felling Pulse, though the confidence intervals overlap across all three eras. CEH18 rises from Baseline (0.083) through Felling Pulse (0.119) to 0.183 after the October 2023 scraping; that estimate differs from zero (p = 0.010), but its wide confidence interval \[0.048, 0.319\] overlaps both earlier eras. CEH21\'s Coastal Drawdown estimate (0.069) and After Scraping estimate (0.118) both differ from zero (p \< 0.05). Control wells (CEH4, CEH22) are drawn faded, to the right of the dashed separator; CEH4\'s β₃ rises in the Pure Scraping era and falls in the Felling Pulse as CEH36\'s does, while CEH22\'s is flat, which is why the cross-era changes are not read as a scraping effect (full control values in Table 19). (Source: 09_scrape_07_beta3_confidence.png).](Pictures/1000000100000755000003F79797EDE3.png "fig:"){width="6.2217in" height="3.3646in"}

### []{#anchor-15}**Summer Minima**

**At CEH36 the summer minimum shallowed by 198 mm in the Pure Scraping era; neither 2023 scrape shows a clear summer response yet (Figure 23; Table 20).**

-   **CEH36:** the era mean summer minimum shallows from −1.115 m (pre-scraping, n = 4 summers) to −0.917 m (2015--17, n = 3 summers), a raw improvement of 198 mm. In the post-felling era it is −0.986 m.
-   **CEH18 and CEH21:** no clearly established response to the October 2023 scraping. The post-scraping record is only two summers, with high inter-annual variability, and CEH21\'s apparent improvement does not survive background correction against CEH22.
-   **CEH4** (control) deepens after the Pure Scraping era: −1.075 m pre-scraping, −1.053 m in 2015--17, −1.147 m in the Felling Pulse.

  ------- ------------------ ------------ ------------------------- ---------
  Well    Era                Years        Mean summer minimum (m)   Summers
  CEH36   Baseline           2011--2014   −1.115                    4
  CEH36   Pure Scraping      2015--2017   −0.917                    3
  CEH36   Felling Pulse      2018--2025   −0.986                    8
  CEH4    Baseline           2011--2014   −1.075                    4
  CEH4    Pure Scraping      2015--2017   −1.053                    3
  CEH4    Felling Pulse      2018--2025   −1.147                    8
  CEH18   Baseline           2011--2017   −1.249                    7
  CEH18   Felling Pulse      2018--2023   −1.327                    6
  CEH18   After Scraping     2024--2025   −1.145                    2
  CEH21   Baseline           2011--2017   −1.297                    7
  CEH21   Coastal Drawdown   2018--2023   −1.398                    6
  CEH21   After Scraping     2024--2025   −1.360                    2
  ------- ------------------ ------------ ------------------------- ---------

**Table : **Era mean of the annual summer minimum (June--September) at the scraping treatment wells and the control CEH4, m below ground (negative = below ground). The eras follow each well\'s own management history, as in Table 19; Summers is the number of annual minima in the era. The same era means are plotted in Figure 23. (Source: 09c_report_numbers.csv, Summer_min_era_mean and Summer_min_era_n).

![**Figure :** Annual summer minimum depth below ground surface at scraping treatment wells (CEH36, CEH18, CEH21) and control well (CEH4), partitioned by management era. Each point represents the mean annual summer minimum depth for one year (June--September). Open symbols show era means; vertical bars = ±1 SD. CEH36 was scraped in April 2015 (blue band, 2015--17 Pure Scraping era) and re-scraped in October 2023, to a depth not recorded; CEH18 and CEH21 were scraped in October 2023 (green and purple bands, post-scraping era). Post-scraping era means for CEH18 and CEH21 are based on two summers (2024 and 2025) only. CEH18 and CEH21 were not scraped in 2015 --- their 2015--17 records represent unscraped monitoring. CEH4 (grey) is the unscraped control, plotted uncorrected; it sits on the eroding coastal margin, and its deepening in the Felling Pulse era is consistent with coastal retreat together with the warren-wide decline; the record cannot separate the two, and no felling pulse is resolved at CEH4. Zone colouring is bounded by the SD15b / SD16 community-mean levels of Curreli et al. (2013), 0.61 m and 0.98 m below ground, with a further band to 1.20 m marking the planning depth reachable by a deeper scrape: SD15b wet slack (0--0.61 m), SD16 dry slack (0.61--0.98 m), SD16 recovery (0.98--1.20 m). (Source: 21_forestry_03_scraping_eras.png).](Pictures/10000001000006CB0000046F8FF26229.png "fig:"){width="6.1390in" height="4.0068in"}

**Against its paired control, CEH36\'s summer-minimum gain is statistically significant; no other well\'s is (Table 21; Figures 24 and 25).** The paired BACI summer-minima analysis (Script 09c) tests CEH18 and CEH21 twice: against the nearby April 2015 scrape, using the summers before their own scrape, and against their own October 2023 scrape. The nearby 2015 scrape is CEH36\'s for CEH18 (56 m away) and Scrapes A and B for CEH21 (130 and 188 m); all three were cut in the one 2015 campaign.

-   **CEH36:** +194 mm against the paired control CEH4 (p = 0.004), and +161 mm against the climate control centroid (p = 0.006).
-   **CEH18:** no detectable response to the nearby 2015 scrape (+19 mm, p = 0.55), nor yet to its own (+204 mm, p = 0.35, from two post-scrape summers).
-   **CEH21:** likewise none to the nearby 2015 scrapes (−16 mm, p = 0.78), nor yet to its own (+43 mm, p = 0.36).
-   **CEH4:** −34 mm against the climate centroid (p = 0.33), not significant. CEH4\'s background drying is shown instead by the Tier 1 CUSUM decline and the era-mean progression (Section 4.5.1; Figures 19 and 23), and, in climate-corrected anomaly terms, by the divergence of CEH36 and CEH4 after April 2015 (Figure 26).

  ------- --------------------------- --------------------- ------- ---------------------- ------- ------------------------
  Well    Scrape tested               Paired control (mm)   p       Climate control (mm)   p       Summers before / after
  CEH36   April 2015 scrape           +194                  0.004   +161                   0.006   4 / 11
  CEH18   April 2015 scrape           +19                   0.552   +9                     0.818   4 / 9
  CEH18   October 2023 scrape (own)   +204                  0.350   +72                    0.544   9 / 2
  CEH21   April 2015 scrape           −16                   0.778   −48                    0.492   4 / 9
  CEH21   October 2023 scrape (own)   +43                   0.361   −66                    0.549   9 / 2
  CEH4    April 2015 scrape           --- (the control)     ---     −34                    0.332   4 / 11
  ------- --------------------------- --------------------- ------- ---------------------- ------- ------------------------

**Table : **BACI shift in the annual summer minimum (positive = shallower), against the paired control (CEH4 for CEH36 and CEH18; CEH22 for CEH21) and against the climate control centroid, with Welch t-test p-values. CEH18 and CEH21 are tested against the nearby April 2015 scrape, using the summers before their own scrape, and against their own October 2023 scrape, using the summers from 2015 on. (Source: 09c_09_summer_minima_baci_table.csv).

**The five-year mean spring level (MSL5; Section 4.8.3) shows the same benefit, smaller.**

-   **CEH36:** MSL5 shallows from −0.64 m at window-end 2015 to between −0.42 and −0.55 m (mean −0.49) across window-ends 2017--2023.
-   **CEH4:** between −0.45 and −0.62 m over the same window-ends, recovering slightly in the two latest.
-   **The gap (CEH36 minus CEH4):** a sustained +0.03 to +0.09 m (mean +0.07).

Two things to bear in mind when reading it:

-   MSL5 is a rolling five-year mean, so the scraping signal enters gradually, as post-scrape springs fill the window, not as a step.
-   Part of the 2015--2017 shallowing is shared with CEH4, as the wet springs of that period enter both wells\' windows.

The separation that persists through the post-scrape record matches, in direction though smaller in magnitude, the +194 mm paired summer-minimum benefit (Figure 25) and the +128 mm BACI-corrected monthly benefit (Section 4.5.2).

**So the benefit at CEH36 appears on all three metrics:** the monthly mean, the summer minimum and the five-year spring baseline (Section 5.4.1).

![](Pictures/1000000100000755000007609EBFD31E.png){width="5.4126in" height="5.4425in"}**Figure :** Summer minima analysis for the scraping intervention against the climate control centroid. (a) Raw annual summer minimum (June--September) for treatment and control wells. (b) Impact well gaps vs climate control centroid, pre/post scraping. (c) Control well gaps vs climate control centroid (diagnostic). (Source: 09c_03_summer_minima_climate_ctrl.png)

![](Pictures/10000001000007530000054728F7D34F.png){width="6.2217in" height="4.4819in"}**Figure : **Paired BACI summer minimum analysis: CEH36 (scraped) vs CEH4 (control). (a) Annual summer minimum depth with the SD15b / SD16 community-mean levels of Curreli et al. (2013). (b) BACI gap (CEH36 minus CEH4) by year, with pre- and post-scraping means. BACI shift: +195 mm, p = 0.004. (Source: 09c_04_summer_minima_paired.png).

![](Pictures/1000000000000754000003A7774088BE.jpg){width="6.2217in" height="3.1008in"}**Figure : **Climate-corrected anomaly trajectory at CEH36 (scraped) vs CEH4 (control), showing the divergence following April 2015 scraping and the protection of CEH36 against the deepening visible in CEH4. The two later vertical lines mark the December 2017 clearfell and the October 2023 re-scrape. (Source: 09b_03_ceh36_equilibration.jpg)

### []{#anchor-16}**Scraping Propagation into the Surrounding Aquifer**

**There is no established sign that the CEH36 scrape spread uphill into the drainage coefficient.** A supplementary analysis:

-   compared split-window SSM fits at ten wells between 250 m and 780 m from CEH36;
-   corrected them (BACI) against seven distant Western Dune control wells.

Result under the fitted-level model:

-   None of the eight wells within 575 m returned a positive BACI-corrected change in β₃ (0); across the eight, the mean change is negative (t = −6.62, p \< 0.001).
-   With the level fixed in advance that change cannot be told from zero, so propagation into β₃ is not established.
-   The scrape is detected instead by the paired BACI level step (Section 4.5.2). Its interpretation is in Section 5.4.3.

**The uphill wells also cross drainage-coefficient gradients that were there before the scrape:**

-   The nearer wells lie mostly in the Western Dune (the nearest, CEH31, is C3f). The Western Dune carries a weak internal β₃ gradient along the south-west to north-east axis (β₃ increasing inland), not significant under the fitted-level model (r = +0.28, p = 0.276; Section 4.9.2).
-   The higher uphill wells lie mostly in the C4 forest zone (CEH9 and CEH1 are C3o), where β₃ depends significantly on elevation (r = −0.832, p \< 0.001; Section 4.9.4).

The BACI-corrected Δβ₃ does not decay with distance from CEH36, it cannot be told from zero with the level fixed in advance, and it is not used as evidence.

**The record is too short to see propagation, and the local step fits the depth of the cut:**

-   **Timescale.** The aquifer diffusivity timescale L_B²Sₐ/(Kb) exceeds seven years at a separation of 570 m (Fetter, 2001), against a 31-month post-scraping record.
-   **Depth of cut.** The inferred ground surface lowering at CEH36 is approximately 0.31 m, back-calculated as d_ex = H₀/Sₐ from the measured BACI step H₀ ≈ 0.13 m and CEH36\'s own Sₐ ≈ 0.41, the value the scenarios of Section 4.5.6 also use. This is consistent with field observation of the cut.
-   **Re-equilibration.** The water-table shallowing partially re-equilibrates over approximately two years, leaving +128 mm as the BACI-corrected benefit in the Pure Scraping era (Section 4.5.2).
-   **Lasting effect.** The SSM forward residual (Figure 21b) stays positive through this period (+0.120 m over the Pure Scraping era; Figure 21c), consistent with a lasting lowering of the ground surface.

![**Figure :** Climate-corrected spatial step-change map for the scraping era (April 2015 -- November 2017). Each well\'s step relative to its pre-scraping mean, corrected by subtracting the median step of the western-dune (C3) control wells, +0.020 m. The localized response at CEH36 and absence of a spatial gradient uphill at well distances of 250--780 m within the 31-month observation window are consistent with the scraping effect being either spatially confined or propagating on timescales longer than the available record (Section 5.4.3). (Source: 10b_spatial_scrape_corrected.png)](Pictures/10000001000007240000058047B77BB4.png "fig:"){width="6.2217in" height="4.7922in"}

### []{#anchor-17}**Scenario Contextualization**

**Under summer forcing, the observed scrape raises the water table at CEH36 more than any of the alternatives modelled (Table 22; Figures 28 and 29).** Five alternative interventions were compared at CEH36 under two climate forcings (Script 09d):

-   **Clearfell:** returns as recharge the share of the canopy\'s interception that reproduces the step observed at the felled well (Section 4.13).
-   **50% thinning:** returns a share of it in proportion to the canopy removed (the scenarios assume 50% of the canopy removed).
-   **Broadleaf**, **climate wet** and **climate dry**.

  ---------------------- -------------------- ------------------------------- -------------
  Scenario               Kind                 Sustained storage change (mm)   Summer (mm)
  Scraping               observed             +52.9                           +52.9
  Clearfell              hypothetical         +15.3                           +5.8
  Thinning 50%           hypothetical         +7.6                            +2.9
  Broadleaf              hypothetical         −15.0                           −10.7
  Climate wet            climate projection   +62.4                           +27.0
  Climate dry            climate projection   −113.1                          −50.9
  Scraping, 100 m away   off-site drawdown    −33.4                           −33.4
  Scraping, 250 m away   off-site drawdown    −15.5                           −15.5
  ---------------------- -------------------- ------------------------------- -------------

**Table : **Equilibrium volumetric water-table change at CEH36 by scenario, mm water-equivalent per month, under annual-mean forcing (Figure 28) and summer forcing (Figure 29), from CEH36\'s own SSM coefficients. The two off-site rows are the modelled drawdown the scrape imposes on its neighbours. (Source: 09d_01_scenario_comparison.csv; 09d_02_summer_scenario_comparison.csv).

Reading the table:

-   Under summer forcing scraping exceeds every alternative (+52.9 mm against +27.0 for the wet climate). Under annual-mean forcing the wet climate exceeds it (+62.4 against +52.9); scraping still exceeds every forestry alternative.
-   Both figures report the same equilibrium volumetric quantity, so they are directly comparable.
-   **Scraping raises the slack locally but draws its neighbours down:** the modelled off-site drawdown is −33.4 mm w.e./month at 100 m, decaying to −15.5 at 250 m. The canopy-management scenarios carry no off-site term.
-   The raw level steps at WMC3, the nearest long-record uphill well, are examined in Section 4.6.3, where none is resolved against its month-to-month variability.
-   For reference, the observed paired-BACI summer-minimum shift at CEH36 was +194 mm. The equilibrium framework does not resolve summer minima, so it is not plotted.

![](Pictures/1000000000000704000003E9307F9580.jpg){width="6.2217in" height="3.6109in"}**Figure :** Scenario comparison at CEH36 (scraped site) --- annual-mean forcing. Sustained change in stored water (mm water-equivalent) under each scenario. Observed scraping benefit (+52.9) compared with hypothetical forestry scenarios (clearfell +15.3, thinning +7.6, broadleaf −15.0 --- 'what if CEH36 had pine canopy?') and UKCP18 RCP8.5 climate projections (wet +62.4, dry −113.1). A second scraping bar shows the modelled off-site neighbour drawdown at 100 m (−33.4), with a reference line marking the milder drawdown at 250 m (−15.5), from the drain-cone model of Section 4.11. The clearfell bar returns the share of the interception that reproduces the observed step at the felled well, and thinning half of it; broadleaf applies its seasonal β₂ profile with no interception term. Converting a volumetric bar to a head change requires dividing by an appropriate, uncertain Sₐ and is only approximate. All computed using CEH36's own SSM coefficients (β₁ = 2.21, β₂ = 1.32, β₃ = 0.145) and Sₐ = 0.41. (Source: 09d_01_scenario_comparison.jpg)

![](Pictures/1000000100000704000003E9E9C9F8C2.png){width="6.2217in" height="3.6109in"}**Figure :** Scenario comparison at CEH36 (scraped site) --- summer (June--September) forcing. As Figure 28 but with the change applied each summer (June--September P and PET) and averaged over those months; bars are the same quantity, the sustained change in stored water (mm water-equivalent), and directly comparable to Figure 28. Observed scraping +52.9 (on-site) and −33.4 off-site at 100 m (reference line at 250 m, −15.5); clearfell +5.8, thinning +2.9, broadleaf −10.7, climate dry −50.9, wet +27.0. This is the equilibrium response to summer forcing, not a summer minimum, which the equilibrium framework cannot resolve; for reference, the observed paired-BACI summer-minimum shift at CEH36 was +195 mm. Broadleaf applies the seasonal β₂ adjustment of Section 4.13.2. As Figure 28, converting to a head change requires an appropriate Sₐ and is approximate. (Source: 09d_02_summer_scenario_comparison.png)

## []{#anchor-18}The December 2017 Experimental Clearfell: Monitoring and Retrospective Analysis

### []{#anchor-19}**Interpretive Context**

**Three features of the monitoring record limit how the clearfell results can be read.**

-   **Some wells are left out of the BACI design** (Section 3.5.4). The wells within or at the edge of the clearfell footprint (FE1--FE4, LIS1) and the scraping treatment well CEH36 are excluded, because their pre-felling baselines are too short or confounded.
-   FE1 and FE2 have 29 months of pre-felling record but no pre-scraping baseline. Pooled with WMC3, their late start dates make the impact centroid unstable: the changing well composition introduces spurious level shifts that the ANCOVA conflates with the intervention steps. They are used instead as a robustness check, extended backwards by donor regression, which gives a centroid of stable composition across all three eras (Section 4.6.7).
-   **The effective baseline starts in January 2011.** Every clearfell analysis uses the record from January 2011 onwards, because only three of nine C4 wells were operational before mid-2010, and these are unrepresentative of the cluster (Section 4.2.1).
-   **The April 2015 scraping at CEH36 came 32 months before the clearfell** and produced a significant level shift. The ANCOVA\'s distance-weighted scraping covariate absorbs it, but the post-scraping, pre-felling window (2015--17) holds only three summer minima, which limits baseline power.

### []{#anchor-20}**Climate Sensitivity**

**After felling, the BACI gap responds to the water balance at the same rate as before (Figure 30).**

-   In the Forest-control models the CWB × clearfell interaction is non-significant at the Impact well (p = 0.06) and reaches significance at the Edge tier (p = 0.04), whose wells were not felled.
-   So, modelled as a single linear slope, the rate at which the felled well\'s BACI gap responds to cumulative water balance deficit did not detectably change after felling.
-   In Figure 30 the fitted pre- and post-felling climate-response lines are effectively parallel, offset by the clearfell step (Section 4.6.3).

**A curved version of the model fits better, but it does not isolate the felling.** The buffering hypothesis (Section 5.5.1) is that the response is concentrated at the tails of the water-balance range. To test it, a centred CWB² term and a CWB² × clearfell interaction were added to the full ANCOVA specification.

-   **CWB² × clearfell interaction:** negative at both zones --- the direction a dry-tail buffering effect would produce --- and significant only at Edge: Impact −15.8 mm per (100 mm CWB)², p = 0.08; Edge −16.2 mm per (100 mm CWB)², p = 0.01.
-   **Joint F-test of the two added curvature terms:** significant at Impact (p = 0.02) and at Edge (p \< 0.001), on ordinary errors, which ignore the autocorrelation of the monthly gaps.
-   **AIC:** the curvature model is preferred over the linear one at Impact (ΔAIC −4.1) and strongly at Edge (ΔAIC −20.3). The Edge wells were not felled, so the curvature is no signature of the felling.
-   **CWB² main effect:** non-significant at both zones.
-   **What the sign means:** a negative interaction makes the post-felling response concave in cumulative water balance. The felling-attributable rise in the water table is then larger in dry, low-water-balance conditions than in wet ones.

**This is a preliminary finding, and a sensitivity variant only.**

-   It rests on a single interacted quadratic term and one felling event at one site.
-   The headline clearfell step and the linear ANCOVA model of Section 4.6.3 are unchanged by it.
-   The point estimates place the felling-attributable rise in dry periods. The alternative explanations and the buffering reading are in Section 5.5.1.

**Against the Climate control the interaction is non-significant at the Impact well, and it is not interpreted.**

-   The Climate control is CEH9, NW5, NW6, NW7 and WMC2, all C3o (Western Dune, open) wells, unforested.
-   Its CWB × clearfell interactions: Impact p = 0.21, Edge p = 0.02.
-   The Forest-control comparison is the position-matched test. Its results, linear and non-linear, are the headline findings. The Climate-control interactions are not read as a clearfell-specific change in canopy water-balance physics.

![](Pictures/1000000100000632000002BFE353007F.png){width="6.2217in" height="2.7701in"}**Figure :** Climate sensitivity: cumulative water balance (CWB) vs BACI displacement against the Forest control, pre-felling (circles) and post-felling (crosses), for Impact (left) and Edge (right) zones. Solid and dashed lines are the ANCOVA-fitted climate-response lines for the post- and pre-felling eras respectively; their near-parallel form reflects the non-significant linear CWB × clearfell interaction. (Source: 10a_06_climate_sensitivity.png).

### []{#anchor-21}**ANCOVA-BACI Results**

**Against the unfelled forest, the felled well's step lies between +8 and +57 mm depending on how the drift before felling is modelled, and between −66 and +12 mm depending on how the climate is modelled; the record does not fix its sign (Table 23; Figures 32 and 33).** The ANCOVA-BACI model (Section 3.5.4) was run three times, each with a different control centroid.

**Forest control** (the headline comparison):

-   **Impact:** +57 mm with the drift term fitted freely; 95% CI −45 to +158 mm (p = 0.27). With no drift term the step is +8 mm (p = 0.72). The drift term alone accounts for +48 mm of the headline. With the climate entered as 3- and 12-month weighted means of rainfall less PET, which fit the difference series far better (AIC −383 against −257), the step is −34 mm (p = 0.072): the felled well below the forest (Section 4.6.8).
-   **Edge:** −31 mm; 95% CI −101 to +39 mm (p = 0.39).
-   These intervals use autocorrelation-robust (Newey--West) errors with 12 monthly lags, because the monthly residuals are strongly autocorrelated (lag-1 0.82).
-   Ordinary least-squares errors ignore the autocorrelation and overstate significance. They give p = 0.109 (95% CI −12 to +125 mm) for Impact and p = 0.22 for Edge.

**Climate control:**

-   **Impact:** −43 mm (95% CI −103 to +18 mm, p = 0.16).
-   **Edge:** −126 mm (95% CI −214 to −37 mm, p = 0.005).

**Combined control:**

-   **Impact:** +39 mm (95% CI +4 to +73 mm, p = 0.029).
-   **Edge:** −47 mm (95% CI −87 to −7 mm, p = 0.02).

Why the Forest, Climate and Combined results differ is taken up in Section 5.

  ---------- -------- -------- -------------------- ------- ------ -------- ------- ------- -----
  Forest     Impact   +0.057   \[−0.045, +0.158\]   0.273   ns     +0.159   0.246   0.305   162
  Forest     Edge     −0.031   \[−0.101, +0.039\]   0.390   ns     +0.241   0.177   0.507   156
  Climate    Impact   −0.043   \[−0.103, +0.018\]   0.164   ns     −0.100   0.444   0.182   140
  Climate    Edge     −0.126   \[−0.214, −0.037\]   0.005   \*\*   −0.062   0.896   0.179   136
  Combined   Impact   +0.039   \[+0.004, +0.073\]   0.029   \*     −0.022   0.707   0.312   138
  Combined   Edge     −0.047   \[−0.087, −0.007\]   0.021   \*     +0.057   0.722   0.402   134
  ---------- -------- -------- -------------------- ------- ------ -------- ------- ------- -----

**Table :** Three-counterfactual ANCOVA-BACI results for the December 2017 clearfell. Each row reports the clearfell step estimate from a separate ANCOVA model fitted to the monthly BACI gap (target tier centroid minus control centroid). Covariates: centred cumulative water balance (CWB), distance-weighted scraping dummy (L_s = 300 m), CWB × clearfell interaction, and drift term (easting × time). The Forest control is the most direct test of the clearfell hypothesis: it compares felled wells against unfelled forest sharing the same canopy and substrate, isolating the felling response from the coastal erosion gradient. All comparisons use a record-length-balanced window beginning January 2011 --- the date from which every well in the five-tier comparison network has continuous record. The control centroid is computed on a fixed-membership basis: a month enters the BACI series only when every control-roster well has a reading, so the centroid is not silently re-weighted by control wells going offline mid-record. Sample sizes therefore differ between comparisons. (Source: 10a_01_ancova_comparison_table.csv)

**

**The scraping covariate is large, but it is not a measure of the scraping effect.**

-   In neither Forest-control model is it significant, with autocorrelation-robust errors: +159 mm at Impact (p = 0.246) and +241 mm at Edge (p = 0.177).
-   Across three decay length scales (L_s = 200, 300, 500 m) the clearfell coefficients were consistent, so the scraping and clearfell terms are temporally well-separated.
-   These covariate coefficients index the temporal separation of the two interventions in the model. They are not a physical estimate of the scraping effect on the impact well.
-   In the raw, uncorrected BACI gap the era mean falls at each scraping event. The climate-corrected covariate carries the opposite sign because it is estimated jointly with the cumulative-water-balance and drift terms.
-   Neither raw scraping step is distinguishable from the gap\'s month-to-month variability (next paragraph; Figure 31).

**In the raw gap, no step stands out from the gap\'s own month-to-month variability (Figure 31).** Figure 31 shows the uncorrected WMC3-minus-forest-control gap across all three interventions. The consecutive-era steps:

-   **2015 scraping:** the era mean falls, −46 ± 63 mm; a step at least as large in 73% of positions.
-   **December 2017 clearfell:** +40 ± 57 mm; at least as large in 78% of positions.
-   **2023 re-scraping:** the era mean falls, −53 ± 68 mm; at least as large in 65% of positions.

How to read these:

-   "±" is the autocorrelation-robust standard error; each step lies within one standard error of zero.
-   "Positions": the break date was slid across the record with the same era lengths, and the percentage is the share of positions returning a step at least as large.
-   The raw clearfell step (+40 mm) is the raw counterpart to the +57 mm climate-corrected ANCOVA step. The two differ because the raw step retains the drier-than-average pre-felling climate that the ANCOVA removes.
-   The 2015 step also depends on the baseline era, whose mean is set largely by the 2010--2012 excursion visible in Figure 31b.

What follows from them:

-   The raw steps do not resolve an off-site scraping effect at WMC3, 262 m from CEH36. This agrees with the absence of any distance-decay in the whole-array step map (Figure 27). WMC3\'s BACI-corrected Δβ₃ does not resolve one either: −0.066 month⁻¹, and no change with the level fixed in advance (Script 09b), and no uphill group\'s centroid shift is distinguishable from zero under either model.
-   The clearfell result rests on the climate-corrected ANCOVA, not on the raw step.
-   WMC3 is kept as the sole impact well, and CEH36 and the FE wells are excluded, because WMC3 alone has a pre-2015 record against which the scraping era can be separated from the pre-felling baseline (Section 4.6.1).

![**Figure :** WMC3 (Impact well) and the forest-control mean across the three interventions, in water-table displacement (height above a reference depth). (a) Six-month rolling means (bold) over faint monthly values, with the WMC3-minus-forest-control gap shaded and per-era mean bars; vertical lines mark April 2015 scraping (grey dashed), December 2017 clearfell (black solid) and October 2023 re-scraping (grey dotted). The boxed note reconciles the raw and climate-corrected clearfell steps. (b) The BACI gap (WMC3 minus forest control) as a six-month rolling mean over faint monthly values, with per-era mean bars; annotations give the consecutive-era difference-in-differences steps with their autocorrelation-robust standard errors (−46 ± 63 mm at the 2015 scraping, +40 ± 57 mm at the clearfell, −53 ± 68 mm at the 2023 re-scraping). None is distinguishable from the gap\'s month-to-month variability, so the scraping steps are not evidence of an off-site drawdown (Section 4.6.3). These raw difference-in-differences steps are uncorrected for climate and are not a substitute for the climate-corrected ANCOVA step of Section 4.6.3. (Source: 10m_02_wmc3_baci_dual.png)](Pictures/100000010000063B000003FFAFFEE89D.png "fig:"){width="6.2217in" height="3.9902in"}

![**Figure :** Forest control BACI timeseries and CUSUM for the Impact tier (WMC3). Upper panel: monthly BACI gap (WMC3 minus Forest control centroid) with climate-corrected series and era means. Lower panel: cumulative sum of the climate-corrected series demeaned on the pre-felling baseline; the accumulation after December 2017 does not separate a felling step from the drift against the Forest control that was already present before the felling, so it is shown for completeness, not as evidence of a step. Vertical lines: April 2015 scraping (grey dashed), December 2017 clearfell (black solid), October 2023 re-scraping (grey dotted). (Source: 10a_07_cusum_impact.png).](Pictures/100000010000063A000003E6B8A3B563.png "fig:"){width="6.0102in" height="3.782in"}![**Figure : **Forest control BACI timeseries and CUSUM for the Edge tier (CEH31, CEH20, CEH30, CEH16). Upper panel: monthly BACI gap (Edge centroid minus Forest control centroid) with climate-corrected series and era means. Lower panel: cumulative sum of the climate-corrected series demeaned on the pre-felling baseline; the accumulation after December 2017 does not separate a felling step from the drift against the Forest control that was already present before the felling (the Edge-tier clearfell step is −31 mm \[−101, +39\], p = 0.39, not significant; Table 23), so it is shown for completeness, not as evidence of a step. Vertical lines: April 2015 scraping (grey dashed), December 2017 clearfell (black solid), October 2023 re-scraping (grey dotted). (Source: 10a_08_cusum_edge.png)](Pictures/100000010000063E000003E63FD81EC9.png "fig:fig:"){width="6.0972in" height="3.8075in"}

**The drift covariate stops a steady divergence between felled and control wells being counted as part of the felling step (Table 24).**

-   It absorbs a steady divergence between target and control wells, fitted across the record. Table 24 reports the drift each contrast absorbs.
-   **What it is:** easting × time, a linear drift scaled by each well\'s easting. For a target-minus-control contrast it reduces to one rate times the easting separation between the target and control wells.
-   **Its coefficient ψ** is the drift rate per unit of easting separation; the absorbed drift is ψ times the separation. It carries no assumption about the cause of the drift.
-   **Far-field tier:** Table 24 also carries the far-field control tier (NW4b, WMC1, CEH5, L7, CEH6), which Script 10a fits beside the three counterfactuals of Table 23. Table 24 has no Combined rows.
-   Whether any of the drift is coastal is discussed in Section 5.5. On the coastal profile fitted from 2010 the predicted differential for the Forest--Impact contrast is 0.0 mm yr⁻¹, because both tiers lie beyond the profile\'s reach.

  ----------- -------- ------- ------ ----- ------- -------------
  Forest      Impact   −41     +207   114   0.072   −8.5 ± 4.7
  Forest      Edge     −187    +16    19    0.391   −3.0 ± 3.5
  Climate     Impact   −418    −25    8     0.003   +10.6 ± 3.4
  Climate     Edge     −563    −23    8     0.005   +12.7 ± 4.4
  Far-field   Impact   −1410   −14    6     0.020   +19.8 ± 8.5
  Far-field   Edge     −1555   −13    6     0.039   +19.8 ± 9.5
  ----------- -------- ------- ------ ----- ------- -------------

**Table : ** The drift term fitted in each ANCOVA contrast. The term is easting × time, so for each target-minus-control contrast the drift is ψ times the easting separation between the target and control wells (m; target mean less control mean). ψ is given in mm yr⁻¹ per km of easting separation, with its SE and p. The absorbed drift is ψ × the separation (mm yr⁻¹), ±1 SE. The term fits a steady divergence without attributing it to a cause. The coastal profile of Section 4.10.2 predicts a differential of 0.0 mm yr⁻¹ for the Forest--Impact contrast, and the absorbed drift differs from the profile\'s prediction in the four Climate and Far-field contrasts but not in the two Forest ones. It is a drift control, not a measurement of a spatial gradient. (Source: 25_04_baci_corroboration.csv)

******

**Four-zone pooled-panel cross-check: the felled well does not rise against the forest (Table 25).**

Why a cross-check is needed:

-   The three-counterfactual ANCOVA fits the felling step six times, once per (control, zone) pair.
-   Each fit has its own dependent variable, because the BACI gap is the target centroid minus a control centroid, and the control centroid differs between the Forest, Climate and Combined configurations.
-   So the six steps do not share a covariance matrix and cannot be subtracted from one another.

What was done (Script 10k): four zones were stacked into one long-form panel, and every zone contrast is read off a single, internally consistent joint fit. The four zones:

-   the Forest control;
-   a second western-dune control, **C3/Warren**: CEH1, NW1, NW2 and NW11, Western Dune wells (three open, C3o; NW11 under canopy, C3f) all at least 370 m from the edge of the felled compartment;
-   the Edge tier;
-   the Impact well.

This supplements, and does not replace, the three-counterfactual ANCOVA, which remains the principal clearfell analysis.

The three primary zone-versus-Forest monthly contrasts (joint model R² = 0.891, N = 2492 well-months; Table 25):

-   **Impact−Forest:** +0.003 m (95% CI \[−0.020, +0.025\], p = 0.821).
-   **Edge−Forest:** −0.054 m (p = 0.024).
-   **C3/Warren−Forest:** +0.012 m (p = 0.358, ns).

  ----------- -------- -------------------- ------- ----- -------------- -------
  Impact      +0.003   \[−0.020, +0.025\]   0.821   −7    \[−23, +8\]    0.358
  Edge        −0.054   \[−0.101, −0.007\]   0.024   −29   \[−69, +12\]   0.162
  C3/Warren   +0.012   \[−0.013, +0.037\]   0.358   +12   \[−9, +33\]    0.257
  ----------- -------- -------------------- ------- ----- -------------- -------

**Table : **Four-zone pooled-panel clearfell contrasts against the Forest control: one joint fit across the Forest control, C3/Warren (CEH1, NW1, NW2, NW11), the Edge tier and the Impact well. Monthly mean level (Script 10k; joint model R² = 0.891, N = 2492 well-months) and annual summer minimum (Script 10l; R² = 0.724, N = 181 well-years). 95% confidence intervals in brackets. (Source: 10k_01_four_zone_results.csv; 10l_01_four_zone_summer_results.csv).

How it compares with the principal analysis:

-   The four-zone result is consistent with it: neither estimator finds a step at the felled well that is distinguishable from zero.
-   The joint-fit Impact−Forest step (+0.003 m) is smaller than the three-counterfactual Forest × Impact step (+0.057 m). The two estimators partition climate variance differently: the joint panel estimates climate sensitivity from the full cross-zone monthly record, so part of the monthly variance that the separately fitted ANCOVA attributes to the felling step is attributed to climate in the joint fit.
-   The three-counterfactual Impact step is not significant on its own once autocorrelation is allowed for (p = 0.27), and the magnitude is sensitive to the partitioning choice.
-   Dropping the easting × time covariate moves the joint-fit Impact step only from +0.003 m to +0.002 m; significance is unchanged.

**The felled well sits above the Edge tier: +0.056 m in the joint fit, +0.056 m in an independent estimator.**

-   The Impact−Edge difference of +0.056 m is an exact arithmetic combination of two primary contrasts. Its standard error depends on their covariance and is not comparable to a primary contrast, so it is not cited with a p-value.
-   The two-zone Impact-versus-Edge estimator (Script 10j) returns a monthly Impact−Edge step of +0.056 m (p = 0.0132).
-   The close agreement between the two estimators is the warrant for the contrast.

### []{#anchor-22}**Summer Minima**

**No analysis finds a clearfell effect on the summer minimum.** The quantity is the annual summer minimum depth (June--September), whose four-year mean defines the SD15b and SD16 community-mean levels (Curreli et al. 2013). It was analysed for each of the 22 wells --- the 17-well BACI network and the five far-field control wells --- in four ways:

-   **per-well Welch t-tests** on the annual summer-minimum gap (Table 26);
-   **a mixed-effects model** pooling within tier (Table 27);
-   **a directly fitted Jun--Sep ANCOVA** on monthly observations, using the same three-counterfactual specification as the annual analysis (Section 3.5.4), restricted to the June--September window (Table 28);
-   **a four-zone pooled-panel cross-check** fitted on the annual summer-minimum series (Section 3.5.4; Table 25).

The two ANCOVA-based analyses differ in estimator and in unit of observation:

-   the Jun--Sep ANCOVA estimates the felling step from monthly observations, as a differenced centroid;
-   the four-zone model estimates every zone contrast from a single joint fit on annual summer-minimum well-years --- the annual deepest point rather than the summer-window mean.

**Per-well shifts: none significant (Table 26).** Pre- vs post-felling Welch t-tests on the annual summer-minimum gap (well minus Forest control centroid):

-   **WMC3** (Impact): −7 mm (p = 0.91).
-   **Edge wells:** from −9 mm at CEH30 to −97 mm at CEH16, all non-significant.

  ------- -------- -------- --- --- -------- -------- ----- ------- ----
  WMC3    Impact   Forest   6   7   +0.127   +0.120   −7    0.905   ns
  CEH31   Edge     Forest   7   8   −0.075   −0.132   −56   0.581   ns
  CEH20   Edge     Forest   7   7   +0.122   +0.111   −10   0.739   ns
  CEH30   Edge     Forest   7   8   −0.311   −0.320   −9    0.859   ns
  CEH16   Edge     Forest   7   8   +0.603   +0.506   −97   0.297   ns
  ------- -------- -------- --- --- -------- -------- ----- ------- ----

**Table :** Per-well pre- vs post-felling shifts in annual summer minimum depth gap (well minus Forest control centroid), with Welch t-test. (Source: 10d_02_summer_minima_shifts.csv)

**

**Pooled mixed-effects model: no tier significant (Table 27).** The model has a random intercept per well and fixed effects for post-felling and post-scraping indicators, and is fitted to the same Forest-control centroid gap series. Its clearfell-step estimates are non-significant across all five tiers:

-   **Forest × Edge:** −64 mm (p = 0.12).
-   **Forest × Coastal Control:** −176 mm (p = 0.06), just outside conventional significance.

  -------- -------------- ------------------- -------- ------- ------- ----
  Forest   Impact         OLS (single well)   −0.001   0.078   0.991   13
  Forest   Edge           Mixed-effects       −0.064   0.042   0.123   59
  Forest   Forest Ctrl    Mixed-effects       −0.008   0.016   0.618   72
  Forest   Coastal Ctrl   Mixed-effects       −0.176   0.093   0.059   29
  Forest   Climate Ctrl   Mixed-effects       −0.046   0.058   0.425   69
  -------- -------------- ------------------- -------- ------- ------- ----

**Table :** Mixed-effects model results: pooled clearfell step by tier against Forest control, with random intercept per well, except the single-well Impact tier which is fitted by OLS. (Source: 10d_03_mixed_model_results.csv).

**

**Directly fitted Jun--Sep ANCOVA: no significant step at the Impact tier in either season (Table 28).** The same three-counterfactual specification as the annual analysis (Section 3.5.4) was fitted to June--September observations only (n = 50 months), and, for contrast, to October--March (n = 84 months).

-   **Jun--Sep, full specification:** −78 mm (95% CI \[−179, +23\], p = 0.13), R² = 0.41.
-   **Jun--Sep, CWB covariate and CWB × clearfell interaction dropped** (a sensitivity variant): +91 mm (95% CI \[−35, +218\], p = 0.16, ordinary errors), R² = 0.07. The contrast between this and the full specification is discussed in Section 5.
-   **Oct--Mar, full specification:** +65 mm (95% CI \[−21, +152\], p = 0.139, autocorrelation-robust errors with 6 monthly lags), R² = 0.48.
-   **Winter minus summer:** +144 mm (p = 0.003). The difference comes as much from a lower summer as from a higher winter, and neither season\'s own step is significant.

  ------------------------- ------------------- ----------- --------------- ------- ---------- ------ --------
  Window                    Specification       Step (mm)   95% CI (mm)     p       Errors     R²     Months
  All months                full                +57         \[−45, +158\]   0.273   robust     ---    ---
  Jun--Sep                  full                −78         \[−179, +23\]   0.131   robust     0.41   50
  Jun--Sep                  CWB terms dropped   +91         \[−35, +218\]   0.163   ordinary   0.07   50
  Oct--Mar                  full                +65         \[−21, +152\]   0.139   robust     0.48   84
  Oct--Mar minus Jun--Sep   ---                 +144        ---             0.003   robust     ---    ---
  ------------------------- ------------------- ----------- --------------- ------- ---------- ------ --------

**Table : **The clearfell step by season, Impact tier (WMC3) against the Forest control (Script 10a). The all-months row is the headline step of Table 23. p-values use autocorrelation-robust (Newey--West) errors, with 6 monthly lags in the seasonal windows, except where the Errors column says ordinary. (Source: 10_16_seasonal_step_table.csv, from 10a_report_numbers.csv).

**Distributional view: the felled tiers track the forest (Figure 35).** Figure 35 shows the distribution of summer minima for the five BACI tiers across three phases: the pre-scraping baseline (2011 to April 2015), the 2015--17 era, and post-felling 2018 onwards.

-   **Forest Control:** stable summer minima throughout.
-   **Impact and Edge tiers:** track the Forest Control trajectory across the three phases.
-   **Coastal Control tier** (CEH19, CEH17): progressive deepening across all three phases. The two coastal controls stand 120--180 m from a strip of foreshore pine cleared between October 2014 and March 2015, inside the before period, and the comparison carries that clearance as a confound.

**Four-zone cross-check on the summer minimum: no zone contrast significant (Table 25).** The four-zone pooled-panel model (Section 3.5.4; Script 10l) was refitted on the annual summer-minimum series. The three primary zone-versus-Forest contrasts (joint model R² = 0.724, N = 181 well-years):

-   **Impact−Forest:** −7 mm (95% CI \[−23, +8\], p = 0.36).
-   **Edge−Forest:** −29 mm (p = 0.16).
-   **C3/Warren−Forest:** +12 mm (p = 0.26).

**So the four summer-window analyses agree:** the per-well Welch tests, the pooled mixed-effects model, the directly fitted Jun--Sep ANCOVA and the four-zone cross-check all return non-significant clearfell steps at the Impact tier, and at the Edge tier where it was tested. After the felling there was:

-   a winter rise in the felled compartment\'s water table, not significant (Section 4.6.3);
-   a monthly-mean rise that is not significant on its own once autocorrelation is allowed for (Section 4.6.3);
-   no detectable change at the summer minimum --- the driest point of the year, and the quantity whose four-year mean defines the Curreli SD15b and SD16 community-mean levels.

**The five-year mean spring level shows no felling step either.** The five-year mean spring water level (MSL5; Section 4.8.3) is the baseline metric most directly tied to dune-slack vegetation (van Willegen et al. 2025).

-   **WMC3:** no step at the December 2017 felling. The window-end values deepen through the post-felling years (−1.01 m at window-end 2018, −1.14 m at 2019, between −1.02 and −1.12 m through 2023), then recover to −0.89 m at window-end 2024.
-   **The four Edge wells** (CEH16, CEH20, CEH30, CEH31): the same pattern. They deepen by 0.14--0.17 m at window-end 2019, stay deeper than their 2018 values through 2023, and first recover at window-end 2024.
-   **The 2024 recovery is not clearfell-attributable.** It appears at the same time in the felled wells, the unfelled Forest control and every other cluster in the network (Section 4.8.3, Figure 45); it comes six years after the intervention; and it reflects the 2023--24 hydrological year entering the rolling five-year window, not a delayed canopy-removal response.

**So the ANCOVA rise is confined to the monthly-mean level.** On the baseline metric, as on the summer minimum, the clearfell produced no detectable step against the background climate signal (Figure 34 shows the summer-minimum result by tier). The mean-monthly rise estimated by the ANCOVA (Section 4.6.3) is not expressed in either of the two ecologically referenced metrics --- the summer minimum and the five-year spring baseline --- to which the dune-slack community levels are tied.

![**Figure : **Summer minima analysis against the Forest control. (a) Raw annual summer minimum depth (June--September) by tier. (b) Impact well gap (WMC3 minus Forest control centroid) by year, before and after felling; era means are not drawn. (c) Edge well gaps vs Forest control centroid. No significant clearfell effect on summer minima was detected at the Impact or Edge tier; the mixed-effects Edge estimate (−64 mm, p = 0.12) is non-significant. (Source: 10d_04_summer_minima_forest_ctrl.png).](Pictures/1000000100000659000007EA5028A6FA.png "fig:"){width="5.9602in" height="5.6598in"}******

![](Pictures/100000010000064F000003427A8CE60E.png){width="6.2217in" height="3.2138in"}**Figure :** Summer minimum depth distributions by BACI tier, Newborough Warren 2011--2025. Three phases: pre-scraping baseline, 2015--17 era, post-felling 2018+. Violin width indicates frequency; diamond = mean; bar = median. The Forest Control group shows stable summer minima throughout. Both Impact and Edge tiers track the Forest Control trajectory, with no detectable divergence in summer extremes after felling despite the positive shift in the monthly ANCOVA (+57 mm; +65 mm over October--March, p = 0.139) (Section 4.6.3). The Coastal Control tier shows progressive deepening consistent with coastal erosion. Reference levels are the Curreli et al. (2013) SD15b and SD16 community means. (Source: 21_forestry_04_baci_zone_violin.png).

******

### []{#anchor-23}**Spatial Step-Change Maps**

**The map shows no distance-decay from the felling compartment (Figure 36).**

-   **How each step is computed:** relative to the well\'s own pre-intervention mean, corrected by subtracting the median step of four western C3o (Western Dune, open) wells (NW5, NW6, NW7, CEH1) to remove the background climate signal.
-   **What the correction does not remove:** the coastal erosion gradient, which produces a systematic east--west trend in the corrected steps.
-   **Agreement:** the transect analysis does not detect a distance gradient either (Figure 38).
-   The ANCOVA (Section 4.6.3), which explicitly models the coastal-retreat gradient, gives a cleaner estimate of the clearfell-specific effect.

![**Figure : **Climate-corrected spatial step-change map for the clearfell era (December 2017 -- end of record). Each well\'s step is computed relative to its pre-felling mean, corrected by subtracting the median step of four western C3o (Western Dune, open) wells (NW5, NW6, NW7, CEH1) to remove the background climate signal. Step changes show no gradient consistent with a localized felling response; the most negative steps lie along the south-western coastal margin. The absence of a distance-decay from the felling compartment centroid is supported by the transect analysis, which detects no gradient (Figure 38). Source: 10b_spatial_fell_corrected.png.](Pictures/1000000100000724000005807CE1C78C.png "fig:"){width="6.2217in" height="4.7922in"}

### **Coefficient Decomposition**

**The model coefficients shifted between the before and after windows, but not in a pattern that singles out the clearfell (Table 29; Figure 37).** The SSM was fitted separately to a Before window (record-length-balanced, pre-felling) and an After window (felling to end of record) at each well in the 17-well network, giving per-well shifts Δβ₁, Δβ₂ and Δβ₃ (Script 10e).

-   **What it is for:** a mechanistic diagnostic. It shows which SSM pathway --- recharge, atmospheric draw or drainage --- shifted between eras, and in what direction.
-   **What it is not:** an estimate of the clearfell magnitude. That is the BACI step of Section 4.6.3.
-   The per-era fits use the fitted-level model (Section 3.5), consistent with Script 03 and the master coefficient table.

**β₁ (recharge) fell at most wells, least at the unfelled inland controls.** Mean Δβ₁ by tier (Table 29):

-   Impact −0.12;
-   Edge −0.27 (p = 0.058);
-   Forest Control 0.04;
-   Coastal Control −0.20;
-   Climate Control −0.10.

Across the seventeen-well BACI network the mean shift is Δβ₁ = −0.11, a 4.4% reduction against a pre-felling network mean of 2.53. Under the fitted-level model there is little or no decline at the two unfelled inland control tiers --- Forest Control (+1.0%, three of five wells) and Climate Control (−3.4%, three of five); the decline sits at the Edge, Coastal Control and Impact wells. Whether it explains the network-wide summer-minimum decline is taken up in Section 5.5.

**β₂ (atmospheric draw) rose at every tier, most at the forest controls.**

-   **Forest Control:** increased at four of the five unfelled wells (mean Δβ₂ = +0.28; NW10 fell by 0.11). The rise at the Climate Control and Coastal Control tiers is less than half as large.
-   Refitting β₂ on a common PET support across the two eras leaves the Forest-Control increase positive, while the Climate-Control tier remains negative (Section 5.5).
-   **Impact:** Δβ₂ = 0.10, a single-well estimate within one standard error of zero and not significant on its own. It is nonetheless the only measured response of a felled well at this site. The forest-management scenarios do not take it as their anchor; they are built on the observed step (Section 4.13).
-   **Edge:** rose at all four wells (mean 0.25).

**β₃ (drainage) barely moved:** mean Δβ₃ is between −0.02 and 0.02 at every tier, and negative at nine of the seventeen wells.

**Two Forest Control wells went the other way on β₁, and are kept.** NW10 and CEH2 showed β₁ increases (Δβ₁ = +0.57 and +0.12) against a network of general decline. The per-well era coefficients carry wide confidence intervals (Figure 37), and exclusion would not be justified on physical grounds.

**In sum:** the decomposition finds a recharge decline across the BACI network, small at the Climate Control tier and absent at the Forest Control tier, and an atmospheric-draw rise at the forest controls (consistent with canopy maturation or, in part, with a fitting artefact). It does not by itself isolate a clearfell-specific coefficient signature; the clearfell effect is quantified by the BACI analysis of Section 4.6.3.

![](Pictures/100000010000064700000B412E14D308.png){width="4.2392in" height="7.6000in"}**Figure :** Before- and after-clearfell SSM coefficient estimates with 95% CI for all 17 wells in the BACI network, grouped by tier. (a) β₁ recharge: declined at most wells, only slightly at the Climate Control tier. (b) β₂ atmospheric draw: increased at Forest Control wells, consistent with canopy maturation. (c) β₃ drainage: small, spatially incoherent shifts. (d) Per-tier mean coefficient shift Δβ₁, Δβ₂ and Δβ₃, as a percentage of the before-clearfell value, with the p-value of each tier-mean shift against zero; most shifts are not significantly different from zero. (Source: 10e_03_coefficient_shifts.png).

  ------- -------------- ----------- ---------- -------- ----------- ---------- -------- ----------- ---------- ---------
  Well    Tier           β₁ before   β₁ after   Δβ₁      β₂ before   β₂ after   Δβ₂      β₃ before   β₃ after   Δβ₃
  WMC3    Impact         2.331       2.212      −0.119   1.716       1.819      +0.103   0.0635      0.0865     +0.0230
  CEH31   Edge           2.393       1.690      −0.703   1.309       1.693      +0.384   0.0919      0.1267     +0.0349
  CEH20   Edge           2.360       2.391      +0.031   1.820       1.905      +0.084   0.0204      0.0135     −0.0069
  CEH30   Edge           2.319       2.036      −0.283   1.774       2.045      +0.270   0.0318      0.0347     +0.0029
  CEH16   Edge           2.340       2.209      −0.131   1.102       1.378      +0.276   0.0635      0.0574     −0.0061
  CEH32   Forest Ctrl    2.362       2.252      −0.110   1.956       2.325      +0.369   0.0195      0.0061     −0.0134
  CEH34   Forest Ctrl    2.269       2.139      −0.130   2.102       2.515      +0.413   0.0396      0.0114     −0.0282
  CEH33   Forest Ctrl    2.269       2.048      −0.221   1.720       2.041      +0.320   0.0217      0.0205     −0.0013
  NW10    Forest Ctrl    2.787       3.355      +0.569   2.410       2.296      −0.114   0.0721      0.0272     −0.0449
  CEH2    Forest Ctrl    2.396       2.512      +0.117   2.365       2.760      +0.395   0.0518      0.0304     −0.0214
  CEH19   Coastal Ctrl   2.014       1.915      −0.099   0.950       0.931      −0.019   0.1100      0.0961     −0.0140
  CEH17   Coastal Ctrl   2.108       1.815      −0.293   1.007       1.220      +0.213   0.0883      0.0915     +0.0031
  CEH9    Climate Ctrl   3.062       2.659      −0.404   1.952       2.235      +0.282   0.0537      0.0635     +0.0098
  NW7     Climate Ctrl   2.838       2.838      +0.000   1.976       2.087      +0.110   0.0966      0.0662     −0.0303
  NW6     Climate Ctrl   2.969       3.046      +0.077   1.730       1.780      +0.050   0.1587      0.1718     +0.0131
  NW5     Climate Ctrl   3.117       3.086      −0.031   2.021       2.176      +0.155   0.0865      0.0890     +0.0025
  WMC2    Climate Ctrl   3.013       2.853      −0.160   1.967       2.002      +0.034   0.0962      0.0973     +0.0012
  ------- -------------- ----------- ---------- -------- ----------- ---------- -------- ----------- ---------- ---------

**Table : ** Before- and after-clearfell SSM coefficient estimates for all 17 wells in the BACI network, with per-well shifts Δβ. Before = record-length-balanced pre-felling window; After = felling to end of record. Coefficients are from the fitted-level model (Section 3.5). (Source: 10e_01_coefficient_shifts.csv)

**

### []{#anchor-24}**Robustness**

**None of the four alternative methods finds a clearfell-specific step distinguishable from zero (Table 30).** Each was applied to see whether a clearfell-specific signal could be detected once the ANCOVA assumptions were relaxed.

  ---------------------------------------------- ------------------- --------------- ------- ---------- -------
  Method                                         Impact (WMC3), mm   95% CI (mm)     p       Edge, mm   p
  ANCOVA, WMC3 alone (headline)                  +57                 \[−45, +158\]   0.273   −31        0.390
  SSM residual, minus the Forest Control drift   +11                 ---             ---     ---        ---
  Synthetic control (six donors), gross          +101                ---             0.002   +44        0.273
  Synthetic FE extension, WMC3 + FE2             +41                 \[−42, +123\]   0.337   ---        ---
  Synthetic FE extension, WMC3 + FE1 + FE2       +37                 \[−31, +105\]   0.286   ---        ---
  ---------------------------------------------- ------------------- --------------- ------- ---------- -------

**Table : **The clearfell step under each robustness method, against the Forest control. The SSM-residual row is the Impact step minus the Forest Control mean drift, and the method attaches no uncertainty to it; the synthetic control is the gross step, not normalized against the forest drift. 95% confidence intervals and p-values with autocorrelation-robust errors. (Source: 10_17_robustness_table.csv, from Scripts 10a, 10f and 10h).

**SSM residual normalization: most of the felled well\'s rise is shared by the unfelled forest.**

-   The SSM was calibrated on each well\'s pre-felling record and run forward iteratively into the post-felling era.
-   **WMC3:** a normalized step of +45.2 mm (Newey--West p \< 0.001): the change, across the felling, in how far its water table sits above the SSM prediction.
-   **Forest Control wells:** drifted upward by a mean of +34 mm over the same period.
-   **So, against the Forest-control drift, the Impact-specific component is about +11 mm.** On this method the felled well rose by little more than the unfelled forest controls, and the method attaches no uncertainty to the difference.
-   The residual normalization therefore gives no clearfell signal of any size. The paired BACI step (Section 4.6.3) does not establish one either.

**Synthetic control: a gross step at WMC3, nothing at Edge.**

-   A synthetic counterfactual for WMC3, built from six optimally weighted donor wells, shows an Impact step of +101 mm (p = 0.002 with autocorrelation-robust errors).
-   The corresponding Edge step is +44 mm (p = 0.27), non-significant.
-   The synthetic-control and SSM-residual methods do not agree on WMC3\'s gross post-felling step, +101 mm against +45.2 mm; and neither, after normalization against the unfelled forest controls, resolves a clearfell-specific step distinguishable from zero.

**Clearfell transect: no spatial gradient (Figure 38).**

-   Step changes across a transect from the plantation interior to the felling core show no significant gradient (−0.5 mm per 100 m, p = 0.14).
-   A felling response would be strongest at WMC3 and diminish outward; the observed pattern is statistically uniform.
-   The post-felling spread in the transect hydrographs is wider than in the 2015--17 scraping era, though no wider than in the 2012 trough (Figure 38, panel a). WMC3 sits above the other transect wells in the post-felling troughs but not at the winter peaks (Section 5.5).

**Synthetic FE-well extension: adding the FE wells shrinks the step, and none is significant.** FE1 and FE2 sit inside or at the immediate edge of the clearfell compartment but lack pre-scraping baselines. They were extended backwards by OLS donor regression calibrated on Forest Control wells (calibration R² \> 0.99, RMSE 18--25 mm; Section 3.5.4). Against the Forest control:

-   **WMC3 + FE2:** +41 mm (95% CI \[−42, +123\], p = 0.34, R² = 0.40), consistent with the WMC3-only ANCOVA estimate of +57 mm (Section 4.6.3).
-   **FE2 against its own donor counterfactual:** a post-felling divergence of +29 mm (p = 0.001, ordinary errors), consistent with a within-compartment response.
-   **WMC3 + FE1 + FE2:** +37 mm (95% CI \[−31, +105\], p = 0.29).
-   FE1 sits approximately 46 m outside the felling boundary, in standing forest, so including it attenuates the step: +57 mm (WMC3 alone) → +41 mm (WMC3 + FE2) → +37 mm.
-   None of the three centroids resolves a step that is significant on its own once autocorrelation is allowed for.

![**Figure :** Clearfell transect. (a) Monthly depth anomaly against each well\'s scrape-era mean (rising = shallowing) for the seven transect wells, WMC3 at 45 m to CEH2 at 428 m from the felling-compartment centroid; the shaded bands are the 2015--17 scraping era and the post-felling era, the vertical lines the April 2015 scrape, the December 2017 clearfell and the October 2023 re-scrape. (b) The same anomalies as zone means (Impact, Edge, control/reference) relative to the transect mean, individual wells faint. (c) Post-felling step change against distance from the centroid: gradient −0.5 mm/100 m (p = 0.14, ns) against the control baseline of +0.089 m. No spatial decay consistent with a localized clearfell response; the uniform pattern indicates a common climate signal. (Source: 10g_02_clearfell_transect.png)](Pictures/10000001000006F7000005106F37F833.png "fig:"){width="6.2217in" height="4.5223in"}

### **Temporal decay of the clearfell step and the canopy setting**

**The early rise is not robust to how the climate is modelled (Table 31; Figure 40).** Split at January 2021, with the cumulative water balance:

-   **Impact against the Forest control:** +74 mm in the early era (December 2017 to December 2020), −25 mm in the late era (January 2021 onward; p = 0.53 with autocorrelation-robust errors).
-   **Edge tier against the Forest control:** falls further, from −19 mm to −50 mm, not significant once the errors allow for autocorrelation.
-   **Impact against the Edge tier:** still significantly elevated in both eras (+86 mm early, +39 mm late).

**The drop from the early to the late era does not depend on the drift treatment.** Each contrast was refitted under the four drift treatments of Section 3.5.5. The early step stays above the late step in every case:

-   Impact +74 to −25 with the Script 25 field, which is the no-drift fit here because the coastal differential between these tiers is zero;
-   +74 to −25 with no drift;
-   +80 to −28 with a free per-era slope.

The per-era treatment, the direct test of an accelerating retreat, leaves the gap unchanged rather than closing it.

**It depends on the climate term.** With 12- or 24-month weighted means of rainfall less PET in place of the cumulative balance, the early step is +104 and +85 mm; with 3- and 12-month means together, which fit far better (AIC −383 against −257), it is −13 mm (p = 0.66) and the late step −41 mm. Given its own climate model fitted before felling, each side run forward leaves the felled well 37 mm below the forest in the early era and 21 mm below in the late one. The forest wells swing more with the weather than the felled well (357 against 306 mm, standard deviation of the climate-driven level before felling) and over a shorter memory; a single cumulative term cannot carry both, and the early 'rise' is what it leaves. The Edge tier, which was not felled, moves the same way and further (−67 and −79 mm).

**The size of the step depends partly on which forest wells form the control.**

-   Against only the two control wells outside any 2002 replant block (CEH34 and CEH2) the step is +41 mm, against the +57 mm headline. The two controls inside a replant block therefore account for about a quarter of it.
-   The contrast between the in-block pair (CEH32, CEH33) and the outside pair is significant in the early era (−61 mm) and absent in the late one (−1 mm).

  ----------------------------------------------------------- ----------------------------- ---------------------------------- ----------------------------
  Contrast                                                    Drift treatment               Early, Dec 2017 -- Dec 2020 (mm)   Late, Jan 2021 onward (mm)
  WMC3 − Forest control                                       Script 25 field (published)   +74                                −25
  WMC3 − Forest control                                       No drift                      +74                                −25
  WMC3 − Forest control                                       Free global slope             +47                                −95
  WMC3 − Forest control                                       Free per-era slope            +80                                −28
  Edge − Forest control                                       Script 25 field (published)   −19                                −50
  WMC3 − Edge                                                 Script 25 field (published)   +86                                +39
  In-block pair (CEH32, CEH33) − outside pair (CEH34, CEH2)   Script 25 field (published)   −61                                −1
  ----------------------------------------------------------- ----------------------------- ---------------------------------- ----------------------------

**Table : **The clearfell step before and after January 2021, mm, by contrast and coastal-drift treatment (Section 3.5.5). The Script 25 field is the published drift; the other three treatments are the sensitivity of Figure 40. (Source: 10a_13_era_split.csv).

**The canopy setting (Figure 39; Section 3.5.5).** Two quantities are used. The canopy-texture index places each region between open ground (0) and mature conifer (1), both measured in the same frame. The ratio divides a region\'s index by that of the unfelled conifer control, the forest outside the managed blocks, in the same frame (Script 41).

-   **Across the felling itself** (frame of 22 April 2017 to frame of 28 June 2018), as the index: over the felled compartment 1.243 → 0.130; over the felling experiment 1.248 → 0.123; the unfelled conifer control holds at 1.005.
-   **Felled compartment afterwards**, as the ratio to the conifer control: about 0.13 at felling, held there by grazing --- 0.14 by 2020 and 0.09 by 2026. It does not regenerate.
-   **The three blocks replanted in 2002**, as the ratio: near-bare in 2006 (0.15, 0.36 and −0.05), 0.77 to 0.90 by 2020, 1.01 to 1.30 by 2026 --- a developing canopy across the study window, on a trend present whether or not the isolated 2026 frame is included.
-   **Pooled untouched-forest control** (four plantation patches, a different area from the conifer control), as the ratio: drifts gently from 1.47 in 2006 to about 1.15 and is flat across the BACI window, staying dense and above the conifer control. The control forest was neither felled nor heavily thinned.
-   **Broadleaf restock:** grown in by about 2012.
-   **Vegetated warren:** near zero throughout, the open-dune end of the scale.
-   The replant reads above the conifer control by 2026 because it is unthinned, whereas the control stand has been thinned.

![**Figure : **Canopy-texture trajectories from the dated aerial series, 2006 to 2026, relative to the unfelled mature-conifer canopy. The 2017 clearfell compartment is held clear by grazing; the three 2002 replant blocks develop across the study window; the pooled untouched-forest control stays dense and flat; the broadleaf restock is grown in; and the vegetated warren marks the open-dune end. Solid lines fit the frames before 2026, dotted lines include the isolated 2026 frame; cloud- and shadow-contaminated 2020 frames are withheld. (Source: 41_05_canopy_trajectory.png)](Pictures/1000000100000883000005C2744A7231.png "fig:"){width="6.2201in" height="4.1728in"}

![**Figure : **Early versus late clearfell BACI step against the Forest control, split at January 2021, for the Impact and Edge tiers under four coastal-drift treatments. Filled markers are the published (Script 25) drift with one standard error; open markers are the no-drift, free-global and free-per-era treatments. The step decays in every treatment. (Source: 10a_14_era_split_decay.png)](Pictures/10000001000006A9000004ECCA07641E.png "fig:"){width="5.1181in" height="3.8189in"}

## []{#anchor-25}**Critical Rainfall Threshold Forecasting: Predicting Winter Flooding and Summer Droughts**

### []{#anchor-26}**Mechanistic State-Space Equations**

**The forecasting runs on five groups: the four clusters, with C3 split by land cover.** They are C1 Lake Edge, C2 Dune, C3o (Western Dune, open), C4 Main Forest and C3f (Western Dune, forest). Every table in this section lists them in that order.

**The fitted-level equations fit every group well. Only C4\'s drainage term is not significant.**

-   The equations are fitted with a free intercept (fitted-level model; Section 3.6.1). The coefficients are in Table 5 (Section 4.2.2).
-   β₁, β₂ and β₃ are significant at p \< 0.001 in every group, except C4\'s β₃ (p = 0.602).
-   R² runs from 0.773 at C4 Main Forest, the lowest, to 0.871 at C3o. C3f is 0.810.
-   **Units.** The forecasting tool uses β in m per mm of rainfall. That is one thousand times smaller than the m/m values in Table 5.

### []{#anchor-27}**Seasonal Prediction Equations**

**Winter rainfall and the preceding summer both predict the winter peak, in every group.** One equation per group predicts the winter peak (Table 32) from winter rainfall (P_winter, October--March) and the preceding summer\'s minimum (h_min, April--September of the year before). Table 32 also fits the whole Western Dune cluster, C3o and C3f together.

-   **Winter rainfall** is significant in every group (p \< 0.001).
-   **The preceding summer minimum** is significant in every group too: p = 0.043 at C1 Lake Edge, 0.012 at C2 Dune and 0.007 at C4 Main Forest; p \< 0.001 at C3o, C3f and the whole C3.
-   **Which weighs more** (standardised coefficients): winter rainfall at C1 (0.70 against 0.38), C2 (0.65 against 0.43), C3o (0.77 against 0.51), C4 (0.64 against 0.50) and the whole C3 (0.73 against 0.61); the preceding summer at C3f (0.84 against 0.52).
-   **Fit:** R² runs from 0.513 at C1 Lake Edge to 0.846 at C3f; the whole C3 gives 0.764.
-   What this means for management is discussed in Section 5.2.5.

  ---------------------------- ------------------------------------------------- ------ ---- ------------- ----------
  Block                        Equation                                          R²     n    p(P_winter)   p(h_min)
  C1 Lake Edge                 h_peak = 0.00094·P_winter + 0.407·h_min − 0.141   0.51   20   \<0.001       0.043
  C2 Dune                      h_peak = 0.00124·P_winter + 0.415·h_min − 0.457   0.57   21   \<0.001       0.012
  C3o (Western Dune, open)     h_peak = 0.00225·P_winter + 0.747·h_min − 0.902   0.71   21   \<0.001       0.001
  C4 Main Forest               h_peak = 0.00274·P_winter + 0.633·h_min − 1.562   0.57   20   \<0.001       0.007
  C3f (Western Dune, forest)   h_peak = 0.00211·P_winter + 1.089·h_min − 0.577   0.85   20   \<0.001       \<0.001
  C3 Western Dune (all)        h_peak = 0.00225·P_winter + 0.855·h_min − 0.856   0.76   21   \<0.001       \<0.001
  ---------------------------- ------------------------------------------------- ------ ---- ------------- ----------

**Table :** Winter peak prediction equations, one per group and one for the whole C3 (C3o and C3f together), fitted by hydrological year (October to September; Section 3.6.2). P_winter = total October--March rainfall (mm), the same window for every group. h_min = the preceding summer\'s (April--September) water-table minimum (m relative to ground, negative below). (Source: 11_forecast_winter_transfer_functions.csv)

### []{#anchor-28}Summer Drought Prediction Equations              

**The summer equations fit better than the winter ones at every group.** One equation per group predicts the summer minimum (Table 33) from two things: the preceding winter peak (h_max_winter) and April--September rainfall (P_summer).

-   **Both predictors are significant** (p \< 0.05) in every group except C3f, where P_summer is not (p = 0.179).
-   **Fit, best to worst:** C4 Main Forest, R² 0.940; C3f, 0.874; C3o, 0.820; C2 Dune, 0.645; C1 Lake Edge, 0.600. The whole C3 gives 0.863.

  ---------------------------- ------------------------------------------------------- ------- ------------- ----------
  Block                        Equation                                                R²      p(P_summer)   p(h_max)
  C1 Lake Edge                 h_min = 0.00160·P_summer + 0.467·h_max_winter − 1.533   0.600   \<0.001       0.010
  C2 Dune                      h_min = 0.00226·P_summer + 0.747·h_max_winter − 1.811   0.645   \<0.001       \<0.001
  C3o (Western Dune, open)     h_min = 0.00137·P_summer + 0.622·h_max_winter − 1.437   0.820   \<0.001       \<0.001
  C4 Main Forest               h_min = 0.00135·P_summer + 0.758·h_max_winter − 1.519   0.940   \<0.001       \<0.001
  C3f (Western Dune, forest)   h_min = 0.00046·P_summer + 0.527·h_max_winter − 1.223   0.874   0.179         \<0.001
  C3 Western Dune (all)        h_min = 0.00120·P_summer + 0.649·h_max_winter − 1.368   0.863   0.002         \<0.001
  ---------------------------- ------------------------------------------------------- ------- ------------- ----------

**Table :** Summer drought prediction equations (Section 3.6.2). P_summer = total April--September rainfall (mm); h_max_winter = preceding winter water table peak (m relative to ground surface, negative below). Every coefficient is significant at p \< 0.05 except the C3f P_summer term (p = 0.179). (Source: 11_forecast_summer_transfer_functions.csv).

### []{#anchor-29}**Spatial Distribution of P_flood and Flooding Status Across the Well Network**

**P_flood is the winter rainfall a well needs to bring its water table up to the slack floor** (the ground surface, 0 m), starting from its own mean summer minimum.

-   It comes from the group equations of Section 3.6.3. Each of the 66 reference wells uses its own SSM coefficients. The 22 extended wells use their cluster\'s, assigned by Pearson affinity (Section 3.3).
-   It is given in mm, or as a multiplier, m_P = P_flood / Σ P_clim. Σ P_clim is the long-term mean rainfall over the group\'s recharge horizon: **468 mm for C1 and C2 (October--January), 544 mm for C3o, C4 and C3f (October--February).**
-   m_P = 1.0 means an average winter is enough. Above 1.0, the well needs a wetter-than-average winter.
-   The maps are Figures 41--44.

**Summer minima (Figure 41): the forested groups sit deepest.** Each well is placed in a band by its mean summer minimum below its own ground (Section 3.6.5). The bands are the Curreli et al. (2013) community-mean depths and the two scrape-recovery limits (Section 2):

-   SD15b wet slack: shallower than 0.61 m;
-   SD15b-recoverable: 0.61--0.75 m;
-   SD16 dry slack: 0.75--0.98 m;
-   SD16-recoverable: 0.98--1.20 m;
-   beyond recoverable: deeper than 1.20 m.

**What the map shows:**

-   **The forested groups (C4 and C3f)** are the deepest, all below 0.98 m. Of their 22 wells, 5 are SD16-recoverable and 17 are beyond recoverable.
-   **C1 Lake Edge:** no well is in the SD15b wet-slack band; most are SD16 dry slack (Table 34).
-   **Across the map:** of its 85 wells, 45 have a mean summer minimum (August--September) at or deeper than the SD16 level of 0.98 m; 25 of them are at or deeper than the SD16 recovery limit of 1.20 m.
-   Table 34 gives every group, band by band.

  ---------------------------- ------- ----------------- ------------------- ---------------- ------------------ --------------------
  Group                        Wells   SD15b wet slack   SD15b-recoverable   SD16 dry slack   SD16-recoverable   Beyond recoverable
  C1 Lake Edge                 8       0                 2                   6                0                  0
  C2 Dune                      31      0                 1                   20               8                  2
  C3o (Western Dune, open)     24      1                 2                   8                7                  6
  C4 Main Forest               13      0                 0                   0                2                  11
  C3f (Western Dune, forest)   9       0                 0                   0                3                  6
  All mapped wells             85      1                 5                   34               20                 25
  ---------------------------- ------- ----------------- ------------------- ---------------- ------------------ --------------------

**Table : **Wells by the band of their mean summer minimum (August--September), by group, over every well on the summer-minimum map (Figure 41). Bands are depths below the DEM-corrected ground surface: SD15b wet slack shallower than 0.61 m; SD15b-recoverable 0.61--0.75 m; SD16 dry slack 0.75--0.98 m; SD16-recoverable 0.98--1.20 m; beyond recoverable deeper than 1.20 m. (Source: 11b_07_summer_bands_by_group.csv).

**P_flood (Figure 42): almost every well needs a wetter-than-average winter.** Table 35 gives the group summary.

-   **78 of the 84 mapped wells** need more than their climatological mean winter rainfall. CEH14 is left out of the map: its fitted level lies above ground.
-   **The five that do not** are four lake-edge wells, CEH6 (m_P = 0.89), CEH25 (0.94), CEH27 and CEH5 (just below 1), and P2 (just below 1). An average winter floods them.
-   **Achievable, m_P \< 1.5:** 59 wells (70%), the five above among them.
-   **Marginal, 1.5 ≤ m_P \< 2.5:** 22 wells (26%). They need a wet winter, of varying rarity.
-   **Unreachable, m_P ≥ 2.5:** 3 wells (4%). No winter on record comes close. The wettest October--February in the \~95-year climate record (813 mm, in 1959/60, 1.49× the mean for those months) delivers only 60% of the m_P = 2.5 demand.
-   The window closes group by group: the median m_P rises from C1 to C3f (Table 35).

  ---------------------------- ---- ------------ ------- ------
  C1 Lake Edge                 7    419--501     462     0.99
  C2 Dune                      24   472--916     529     1.13
  C3o (Western Dune, open)     19   615--968     707     1.30
  C4 Main Forest               12   759--1,355   930     1.71
  C3f (Western Dune, forest)   7    847--1,838   1,306   2.40
  ---------------------------- ---- ------------ ------- ------

**Table :** Per-cluster P_flood summary across the 88-well classified network. m_P = P_flood / Σ P_clim; values above 1.0 indicate rainfall above the climatological mean is required. (Source: 11b_06_pflood_cluster_summary.csv; m_P is the cluster median).

**Winter maxima (Figure 43): only the lake edge comes near the surface.**

-   C1 and C2 wells reach the shallowest winter maxima. C3o and the forested groups rarely approach the ground surface, let alone the SD15b community-mean winter level of +0.21 m.
-   Against the handbook\'s SD15b winter level (+0.09 m; Denning et al., 2024), on the DEM-corrected depths of the full map, six wells meet it: CEH6, CEH24, CEH25, CEH27, D15 and T41a. None meets +0.21 m.
-   Four more (NW2, NW11, CEH4 and CEH40) meet the handbook\'s SD16 winter level of −0.34 m.

**Flooding frequency (Figure 44; Table 36): the lake edge floods most years; the forested groups almost never.** Counted over wells with at least five winters, a well floods when its winter maximum reaches the ground surface.

-   **C1:** all 8 wells have flooded, and 7 flood in at least half their winters.
-   **C2:** 19 of 31 flood in at least half their winters.
-   **C3o** floods less often than C1 and C2: 3 of 23 in at least half their winters.
-   **C4 and C3f:** no well floods in even a quarter of its winters. A few have reached the surface at least once (6 of 13 at C4, 2 of 9 at C3f).

  ---------------------------- ---- ---- ---- ----
  C1 Lake Edge                 8    8    7    7
  C2 Dune                      31   24   22   19
  C3o (Western Dune, open)     23   17   12   3
  C4 Main Forest               13   6    0    0
  C3f (Western Dune, forest)   9    2    0    0
  ---------------------------- ---- ---- ---- ----

**Table : **Winter flooding frequency by group: wells whose winter maximum reached or exceeded the ground surface in any monitored winter, and in at least 25% and 50% of them. Wells with at least five winters of record (Figure 44). (Source: 11b_report_numbers.csv, flood_freq rows).

![](Pictures/10000001000007C3000006212DCF2EB3.png){width="6.2217in" height="5.5344in"}**Figure : **Spatial distribution of mean annual summer minimum (August--September) water table depth below ground across the full dipwell network (66 reference wells and 19 extended wells: the three extended wells without 24 months in the fit window, NW12, CEH12 and L1, have no cluster and are not mapped), Newborough Warren 2005--2026. Depth is expressed as metres below the LiDAR ground surface (DEM_Ground_Elev − mean maOD), with positive values indicating the water table lies below the surface. The continuous piecewise-linear (Delaunay) surface is masked across dune ridges (cells where the DEM raster exceeds the interpolated well surface by more than 1 m). Zone boundaries are the SD15b and SD16 community-mean levels of Curreli et al. (2013) and the recovery limits set from them: SD15b wet slack (0.61 m); SD15b recovery limit (0.75 m); SD16 dry slack (0.98 m); SD16 recovery limit (1.20 m). Recovery limits are indicative, a planning assumption of about 0.14 m (one scrape) and 0.22 m (a deeper scrape) of water-table benefit; the measured benefit at CEH36 is +0.128 m (Section 4.5); deeper scraping or repeat interventions may achieve greater uplift. Wells CEH18 and CEH21 use their full record, with DEM corrections of −0.50 m and −0.70 m respectively to account for material removed during scraping. Well symbols are coloured by cluster; circles indicate reference wells, diamonds indicate extended network wells. (LiDAR data: © NRW & OS; see Section 11 for full attribution.) A well\'s class is its depth below its own ground; it indicates a community only where the well stands on the slack floor. A ridge-masked variant of this surface is available in the Newborough Warren Hydrogeological Modelling Suite scenario viewer (Hollingham, 2026). (Source: 11b_01_summer_minima_depth.png).

On these bands, C1 and C2 lie within reach of current scraping practice, C3o at its margin, and the forested groups (C4 and C3f) beyond it (Section 5.8.1).

**

![**Figure :** Spatial distribution of P_flood --- the minimum cumulative winter rainfall (mm) required to raise the water table from its observed mean summer minimum to the local slack floor (h_target = 0 m) --- across 84 wells, Newborough Warren. P_flood is computed at each well using per-well SSM coefficients where available (65 reference wells; CEH14 is left out, its fitted level lying above ground) or cluster-level centroid coefficients assigned via Pearson affinity (19 extended wells), applying the iterated closed-form threshold equation of Section 3.6.3 to that well\'s observed mean summer minimum. The piecewise-linear (Delaunay) surface is masked across dune ridges. Dashed reference lines on the colourbar indicate the cluster-specific climatological rainfall totals: 468 mm for C1 and C2 (October--January, blue) and 544 mm for C3o, C4 and C3f (October--February, red). Wells whose P_flood falls below their cluster\'s reference line are reachable under average winter rainfall. (LiDAR data: © NRW & OS; see Section 11 for full attribution.) (Source: 11b_03_pflood.png).](Pictures/100000010000072A0000062462D5BA7B.png "fig:"){width="6.2217in" height="5.3327in"}****

**** ****

![](Pictures/10000001000006EC000006239493EF06.png){width="6.2217in" height="5.0331in"}**Figure :** Spatial distribution of mean annual winter maximum water table depth below ground across the full dipwell network (66 reference wells and 19 extended wells, as Figure 41), Newborough Warren 2005--2026. Winter maximum is defined as the highest monthly maOD value in October--March of each hydrological year (October start); the mean is taken across all years with at least three October--March readings. Depth is expressed using the same DEM-referenced convention as Figure 41. The piecewise-linear (Delaunay) surface is masked across dune ridges. Contours mark the Curreli et al. (2013) community-mean winter levels: 0.21 m above ground (the SD15b wet slack winter level, the community-mean winter maximum); 0 m (the ground surface); 0.25 m below ground (the SD16 dry slack winter level). No well reaches the SD15b level. A well\'s class is its depth below its own ground; it indicates a community only where the well stands on the slack floor. The spatial contrast between the C1 Lake Edge --- where winter maxima frequently reach or approach the surface --- and C3o, C4 Main Forest and C3f, where winter maxima rarely approach 0 m, reflects the contrasting aquifer storage architectures identified in Section 4.2. (LiDAR data: © NRW & OS; see Section 11 for full attribution.) (Source: 11b_02_winter_maxima_depth.png).

![**Figure :** Winter flooding frequency across the full dipwell network (66 reference wells and 18 extended wells), Newborough Warren 2005--2026, expressed as the percentage of monitored hydrological years in which the winter maximum water table reached or exceeded the local ground surface (DEM ground elevation used as ground surface proxy at each dipwell location). Only wells with at least five years of winter data are included (P1 has fewer). The piecewise-linear (Delaunay) surface is masked across dune ridges. Contours mark the 25% and 50% frequency thresholds. The C1 Lake Edge shows the highest flooding frequency, consistent with the flashy, fill-and-spill dynamics of the shallow till substrate. C3o wells flood less often than C1 and C2, and no C4 or C3f well floods in as many as a quarter of its winters. (LiDAR data: © NRW & OS; see Section 11 for full attribution.) (Source: 11b_04_flood_frequency.png).](Pictures/1000000100000762000006238807383A.png "fig:"){width="6.2217in" height="5.5504in"}

### []{#anchor-30}Critical Rainfall Threshold Equations (P_flood)

**Each group\'s P_flood is a straight line in summer depth: P_flood = A · d_w + B** (Table 37; Section 3.6.3).

-   d_w is the well\'s mean summer minimum, in metres below ground (entered as a positive number).
-   **A** is the extra rainfall needed per extra metre of summer drawdown.
-   **B** is the rainfall needed even by a well already at the surface. It is not zero, because winter PET keeps drawing the water table down through the recharge season.

**How the line is built.** The Table 5 coefficients are carried through the iterated closed form of Section 3.6.3, with the group\'s recharge horizon (October to its historical peak month: four months for C1 and C2, five for C3o, C4 and C3f) and the climate record\'s long-term monthly rainfall and PET. C4\'s horizon end is marginal: its historical mean peak falls between February and March, depending on how partial monitoring years are treated. The shorter, February, horizon is used, as the conservative choice. C2\'s is marginal too: its mean levels in January and February are almost the same, and January, the slightly higher, ends the horizon. The other groups\' horizons are unambiguous.

**The gradient across groups is in both terms.**

-   A rises from 88 mm per metre at C1, through 193 (C2) and 275 (C3o), to 373 (C3f) and 433 (C4).
-   B runs from 299 mm (C4) to 572 mm (C3f).

**Worked example: a well 1.0 m below ground in summer.**

-   **C3o:** P_flood = 274.79 × 1.0 + 449.50 = 724.3 mm over October--February; m_P = 724/544 = 1.33.
-   **C2:** P_flood = 193.40 × 1.0 + 373.76 = 567.2 mm over October--January; m_P = 567/468 = 1.21.
-   The C3o well needs 157 mm more, over a horizon one month longer. **About half of the difference is in the slope A** (275 against 193 mm per metre) and half in the intercept B, where C2 is the lower (374 against 449 mm).
-   Both wells are achievable (m_P \< 1.5), each over its own group\'s horizon.

  --------- ---------------------------- ----------------- ----------------------- ---------------
  Cluster   Label                        Horizon           P_flood equation (mm)   Σ P_clim (mm)
  C1        Lake Edge                    Oct--Jan (4 mo)   87.99·d_w + 400.81      468
  C2        Dune                         Oct--Jan (4 mo)   193.40·d_w + 373.76     468
  C3o       C3o (Western Dune, open)     Oct--Feb (5 mo)   274.79·d_w + 449.50     544
  C4        Main Forest                  Oct--Feb (5 mo)   433.07·d_w + 299.17     544
  C3f       C3f (Western Dune, forest)   Oct--Feb (5 mo)   372.99·d_w + 571.91     544
  --------- ---------------------------- ----------------- ----------------------- ---------------

**Table : **Cluster-specific linear forms derived from the iterated closed-form P_flood solution of Section 3.6.3, reduced by substituting fitted SSM coefficients (β₁, β₂, β₃), cluster recharge horizons (n = 4 for C1 and C2, 5 for C3o, C4 and C3f), and the climate record\'s long-term monthly rainfall and PET climatology (2005--2026). Input variable d_w is the observed mean summer minimum water table depth below ground in metres, entered as a positive number (e.g. d_w = 1.26 for a water table 1.26 m below the surface). Output P_flood is the cumulative rainfall (mm) required over the cluster\'s recharge horizon (October to the historical mean peak month) to raise the water table to the slack floor (h_target = 0 m), assuming monthly rainfall scales uniformly by a multiplier m_P and monthly PET follows climatological means. The rainfall multiplier is m_P = P_flood / Σᵢ mean P(mᵢ); values above 1.0 indicate rainfall above the climatological mean is required. (Source: 11_forecast_pflood_summary.csv).

## []{#anchor-31}**Climate Trajectory**

**What this section does.** It follows each group\'s water level through the 21-year record: the summer trough, the winter peak and the five-year spring baseline, with the direction and rate of change of each and the order of the groups. The groups collect wells by how they respond to rainfall, evaporation and drainage, not by where they stand in the dunes, so the trajectories are read as changes in level and as differences between groups. The maps of mean summer minimum and winter maximum are Figures 41 and 43; what the trajectories mean for the dune-slack communities is in Section 5.8.2.

### []{#anchor-32}**Summer and Winter Trajectories**

**Summer minima fell in every group over the full record, but the fall is almost all before 2011** (Figure 47a; Section 3.6.4; Table 38).

-   **Full record:** every group\'s summer minimum falls, significantly at the 5% level in four: C1 Lake Edge −0.0113 m yr⁻¹ (R² 0.251, p 0.025, n 20); C2 Dune −0.0143 (R² 0.217, p 0.033, n 21); C3o −0.0190 (R² 0.271, p 0.016, n 21); C3f −0.0291 (R² 0.385, p 0.004, n 20).
-   **C4 Main Forest** falls too (−0.0115 m yr⁻¹) but not significantly (p 0.362).
-   **Refitted from 2011, no group has a significant trend:** C1 −0.0048 (p 0.54); C2 +0.0070 (p 0.48); C3o +0.0068 (p 0.52); C4 +0.0200 (p 0.30); C3f +0.0026 (p 0.79). The drying the full record shows happened largely before 2011, and none is detectable in the fifteen years since.
-   Each group series is a fixed-effects centroid, each well held at its own level, so the few wells recording before 2010 do not set the group\'s early level (Section 3.6.4).

**The trend is small against the swing from year to year, and the order of the groups never changes.**

-   C1\'s summer minimum ranges from −0.62 m (2007) to −1.05 m (2018) over its 20 years.
-   In every one of the 20 years in which all five groups are recorded, the forested groups (C4, C3f) lie deeper than every open-dune group (C1, C2, C3o), and C1 or C2 is the shallowest.

**No group\'s winter maximum has a significant trend** (Table 38).

-   C1 +0.0072 m yr⁻¹ (p 0.218); C2 +0.0058 (p 0.450); C3o −0.0101 (p 0.405); C4 −0.0010 (p 0.955).
-   C3f −0.0271 (p 0.056), the steepest winter fall, just short of significance.

**C3f fell fastest, in summer and winter, but only in the early record.**

-   Its full-record summer fall (−0.029 m yr⁻¹) is 2.6 times C1\'s and 1.5 times C3o\'s, the next steepest; its winter fall (−0.027 m yr⁻¹) is the only one close to significance (p 0.056).
-   Like every group\'s, it is concentrated before 2011: from then its summer trend is +0.003 m yr⁻¹ (p 0.79) and its winter trend +0.007 m yr⁻¹ (p 0.60). The anomaly describes the early record, not a fall that has gone on since.
-   The possible explanations are weighed in Section 5.7.2.

**C3f\'s seasonal amplitude has fallen since 2018, the largest fall in the network** (−11% raw, −14% climate-normalised; Section 4.2.1). Winter peaks no longer reach their pre-2018 heights, even after allowing for the dry summers, and C3f\'s CUSUM does not level off before the end of the record.

  ---------------------------- ----------------- ------- ------------------ ------ ----------------- ------- ------------------ -------
  Group                        Summer (m yr⁻¹)   p       Summer from 2011   p      Winter (m yr⁻¹)   p       Winter from 2011   p
  C1 Lake Edge                 −0.0113           0.025   −0.0048            0.54   +0.0072           0.218   +0.0165            0.054
  C2 Dune                      −0.0143           0.033   +0.0070            0.48   +0.0058           0.450   +0.0213            0.098
  C3o (Western Dune, open)     −0.0190           0.016   +0.0068            0.52   −0.0101           0.405   +0.0182            0.323
  C4 Main Forest               −0.0115           0.362   +0.0200            0.30   −0.0010           0.955   +0.0304            0.222
  C3f (Western Dune, forest)   −0.0291           0.004   +0.0026            0.79   −0.0271           0.056   +0.0074            0.603
  ---------------------------- ----------------- ------- ------------------ ------ ----------------- ------- ------------------ -------

**Table : **Linear trend in each group\'s annual summer minimum and winter maximum: the slope (m yr⁻¹) and its p-value, over the full record and refitted from 2011. Fixed-effects group series (Section 3.6.4). (Source: 14_summer_trend_stats.csv; 14_winter_trend_stats.csv).

### []{#anchor-33}**Observed Winter Maximum Flooding Record**

**Flooding is common in the open dune and almost absent under the forest, a difference between places, not a change through time** (Figure 47b; Figure 44; Table 36). A well floods in a winter when its winter maximum reaches the ground at that well.

-   C1: 7 of 8 wells flood in at least half their winters; C2: 19 of 31.
-   C3o: 12 of 23 flood in at least a quarter of their winters, but only 3 in half.
-   C4: 6 of 13 have flooded in some winter; C3f: 2 of 9. No C4 or C3f well floods in as many as a quarter of its winters.
-   The group winter-maximum series carry no significant trend (Section 4.8.1).

### Five-Year Mean Spring Water Level (MSL5)

**Why a second measure.** The summer minimum is a stress measure: one value a year, the deepest. Vegetation responds to the level it lives over for years. The 5-year mean spring water level (MSL5; Section 3.7.5; van Willegen et al., 2025) measures that baseline: the rolling 5-year mean of the group\'s mean March--May water table, taken at the end of each hydrological year. The summer minimum responds to single dry years; MSL5 to the sustained state slack vegetation establishes and persists in.

The group MSL5 trajectories for window-ends 2014--2025 are in Figure 45(a). Figure 45(b) shows the four-year mean annual minimum, the summer-trough counterpart and the measure Curreli et al. (2013) reported their slack communities on; Table 39 gives both at window-end 2025.

**On both measures the open dune stays above the forest, in the same order.**

-   **Four-year mean annual minimum**, window-ends 2014--2025 (Table 39): C1 Lake Edge −0.81 to −0.90 m; C2 Dune −0.97 to −1.07 m; C3o −1.14 to −1.30 m; C4 Main Forest −1.51 to −1.88 m; C3f −1.64 to −1.89 m.

**Where the slack floor is surveyed, every quadrat is now deeper than in Curreli et al.\'s years.** Van Willegen et al.\'s quadrats lie on the slack floor beside their piezometers, and each quadrat\'s ground is known from its datum offset (Supplementary Table S7.2).

-   **Window-end 2010** (Curreli et al.\'s window): of 64 quadrats at 12 piezometers, 11 lay above the SD15b community mean, 42 between SD15b and SD16 and 11 below SD16.
-   **Window-end 2025:** of 72 quadrats at 16 piezometers, none lies above SD15b, 48 lie between the two and 24 below SD16.

```{=html}
<!-- -->
```
-   **The 47 quadrats read in both windows** (eight piezometers): every one is deeper at 2025, by a median of 0.19 m (0.10 to 0.47 m); ten lay above SD15b in 2007--10 and none does now; the number below SD16 has risen from 5 to 20.
-   **The deepening holds against every later window-end** (medians 0.19 to 0.42 m). Between later window-ends the sign of the change depends on the windows chosen, as it does for MSL5 (Section 5.7.5), so this is a difference from the survey years, not a steady trend since.

A change in MSL5 between window-ends needs no floor height, but its size and sign depend on the window-ends chosen, for the five-year mean and the nine-year MSL9 alike (Section 5.7.5; Supplementary Material Note S11).

-   **MSL5 at window-end 2025:** C1 is the wettest, then C2 (−0.198 m), C3o (−0.510 m), C4 (−0.815 m) and C3f (−1.157 m), the driest. The spread from C1 to C3f is 1.04 m on MSL5, against 0.81 m on the four-year mean annual minimum.
-   C3o sits 0.31 m below C2; its two latest window-ends are the two that contain the wet 2023--24 year.

```{=html}
<!-- -->
```
-   **The forested groups sit apart:** C4 0.70 m and C3f 1.04 m below C1 on MSL5; 0.64 and 0.81 m on the four-year mean annual minimum.
-   **Caveats on C3f:** MSL5 is, in the van Willegen framework, mainly an open-dune measure (Section 3.7.5); C3f\'s trajectory rests on 7 wells at window-end 2025, a spatially coherent group in the south-western Corsican-pine block. Read it with its size in mind.

**The MSL5 map** (Figure 46) is a piecewise-linear (Delaunay) surface over 83 wells: the 85 with at least one valid MSL5 window, less CEH13 and CEH14, whose SSM drainage coefficients are unreliable.

-   For 75 of them the latest window ends in 2025; for the rest, gaps in recent spring readings end it earlier (2015--2024), and they are shown at their latest value.
-   The map is the per-well surface at the latest window; Figure 45 is the group means through time.
-   The deepest MSL5 is in the south-western corner, the C3f block, with the surrounding open dune much shallower; C3o\'s western margin appears as the transition zone along the map\'s western edge.

**The 2024 step is one wet year entering the window, not a trend.**

-   Every group steps wetter between window-ends 2023 and 2024, as the 5-year window takes in the wet 2023--24 year in place of a drier one.
-   The step is larger at the displacement-sensitive groups (C4 +202 mm, C3o +150 mm, C3f +138 mm) than at C1 (+84 mm).
-   Window-end 2025 holds the step at every group (C3f −1.171 m at 2024, −1.157 m at 2025); a return to the recent dry pattern would erode it as the wet year leaves the window.

**The early window-ends carry few wells, which is why the trajectory plot starts at 2014.**

-   Window-ends 2011--2014 carry C1 2 wells, C2 3--5, C3o 7--8, C4 1--2 and C3f 1--4; by window-end 2015, C1 6, C2 20, C3o 12, C4 6 and C3f 5, as the 2010 installations complete their first five-year window.
-   With well-to-well differences of 0.2 m (C2), 0.3 m (C3o), 0.4 m (C4) and 0.5 m (C3f) at window-end 2025, a plain mean would jump each time a well joined; the group trajectories are fixed-effects series, each well held at its own level (Section 3.6.4), which equal the plain mean wherever every member reports.
-   Earlier window-ends are computed and stored, but not plotted or discussed.

**In short:** MSL5 orders the groups from the lake edge to C3f and holds that order, with the forested groups 0.7--1.0 m below C1 at window-end 2025; the four-year mean annual minimum keeps the open dune above the forest throughout; the 2024 step is climatic and holds at 2025. The climate trajectory is taken up in Section 4.13.1, and the relation to the summer-minimum reading in Section 5.1.

  ---------------------------- ---- -------- --------
  C1 Lake Edge                 7    −0.118   −0.870
  C2 Dune                      18   −0.198   −0.967
  C3o (Western Dune, open)     12   −0.510   −1.140
  C4 Main Forest               11   −0.815   −1.505
  C3f (Western Dune, forest)   6    −1.157   −1.683
  ---------------------------- ---- -------- --------

**Table : **Cluster five-year mean spring water level (MSL5) and four-year mean annual minimum water level at window-end 2025 (fixed-effects cluster series, Section 3.6.4). n is the number of wells with a valid four-year window at 2025; MSL5\'s own well count is carried in the source file. (Source: 26_curreli_min_cluster_threshold_summary.csv).

![](Pictures/10000001000008B6000006F85B575AB4.png){width="6.2217in" height="5.9387in"}**Figure : **Cluster five-year mean spring water level (MSL5), window-ends 2014--2025, for the five groups of the classified network (a), and the cluster four-year mean annual minimum water level over the same window-ends (b). Both are fixed-effects cluster series (Section 3.6.4); no community level is drawn (Section 5.8.2). The open-dune clusters stand above the forest clusters on both metrics throughout. The synchronous upward step between 2023 and 2024 in both panels is the 2023--24 hydrological year entering the windows. (Source: Script 26c output fig_msl5_trajectory_report.png).

**

![**Figure :** Spatial pattern of the latest available 5-year mean spring water level (MSL5) per well, interpolated piecewise-linearly (Delaunay) across the 83 mapped wells --- the 85 wells of the 88-well classified network carrying at least one valid MSL5 window, less CEH13 and CEH14, which are excluded for unreliable SSM drainage coefficients (75 wells at window-end 2025, eight at earlier latest-valid windows). White circles mark reference and extended-network wells; yellow diamonds mark the twenty van Willegen quadrat-calibrated wells at their seventeen stations where vegetation community has been empirically calibrated against MSL5. The colour scale is centred on the Curreli et al. (2013) SD15b value (−0.61 m) and marks SD16 (−0.98 m) as reference levels only: both are community means of the four-year mean annual minimum, not of spring levels, so a well\'s MSL5 against them is not a threshold crossing (Section 4.8.3). The orange-red zone in the south-western corner covers the C3f (Western Dune, forest) and C4 Main Forest clusters, the deepest MSL5 on the site; the open dune to the east is shallowest, and the C3o block at the western margin lies between them. (Source: 26_msl_5yr_map.png)](Pictures/10000001000007190000057C3CC45131.png "fig:"){width="6.2217in" height="4.8075in"}**

![](Pictures/10000001000007590000069B39AB9B13.png){width="6.2217in" height="5.8098in"}**Figure :** Climate trajectory by cluster for Newborough Warren. Panel (a): observed annual summer minimum water table depth for all five groups, 2005--2025, with OLS linear trend lines and 95% confidence intervals projected to 2035. Panel (b): observed annual winter maximum water table depth for all five groups, with each cluster\'s mean and median. (Source: 14_climate_trajectory_stacked.png)

### Equilibrium Wetness Index and Vegetation Cross-Validation

**MSL5 predicts dune-slack vegetation moisture well between wells** (r = +0.83, n = 18).

-   The vegetation measure is mean Ellenberg-F, the moisture indicator value (scale 1--12; Hill et al., 1999); MSL5 is van Willegen et al.\'s (2025) strongest single hydrological correlate of it at Newborough. The wells are in C1, C2 and C3o; van Willegen placed no quadrats in the forest interior.
-   **This is a processing check, not an independent validation.** Van Willegen\'s per-quadrat spring levels are this network\'s own readings referenced to each quadrat\'s ground; after one constant offset per quadrat the two agree to within millimetres (Supplementary Table S7.2). The offsets span several decimetres, so a level in this report cannot be compared with one referenced to quadrat ground without that quadrat\'s offset.

**The state-space coefficients predict vegetation moisture as well as MSL5 does.**

-   **The equilibrium index (EWI):** set the mean monthly change to zero in the fitted model (Section 3.4) and solve for the level: h_eq = (β₁ × mean P − β₂ × mean PET + α_B) / β₃ − z₀, with z₀ = 3.7 m and the long-term annual-mean climate.
-   Against Ellenberg-F (Figure 48; Table 40) EWI and MSL5 cannot be told apart: their correlation confidence intervals overlap almost entirely, and a Williams test for the difference gives p = 0.59.
-   Well by well, binned by prediction accuracy, the two are broadly comparable; EWI places slightly more wells in the closest band, but also more in the poorest (Table 41).
-   The two are independent predictors (EWI uses only coefficients and climate, and each is regressed on Ellenberg-F separately). No single coefficient comes close (best \|r\| = 0.50, against 0.80 for EWI): the vegetation signal is in the equilibrium level.
-   Eighteen wells give limited power: this is equivalence within the data, not proven identity.

![**Figure :** Between-well prediction of mean Ellenberg-F moisture by three water-table metrics, across the eighteen van Willegen et al. (2025) piezometers carrying a valid state-space fit. (a) Observed five-year mean spring water level (MSL5); (b) equilibrium wetness index on the annual-climate basis; (c) equilibrium wetness index on the spring-climate basis. Points are coloured by hydrogeological cluster (C1 lake-edge, C2 open-dune, C3o Western Dune, open); the dashed line is the ordinary-least-squares fit, with Pearson r and sample size annotated on each panel. The annual-basis index (b, r = +0.80) predicts vegetation moisture almost as well as observed MSL5 (a, r = +0.83). Under the fitted-level model the spring basis does as well (c, r = +0.77). Ellenberg-F from van Willegen et al. (2024); per-well β from Script 03. Source: 26_ebf_prediction_scatter.png.](Pictures/10000001000007530000028329BE07AD.png "fig:"){width="6.2217in" height="2.1311in"}

  -------------------------- ---------------------- ----------------------------
                             MSL5                   Equilibrium wetness index
  r \[95% CI\]               +0.83 \[0.59, 0.93\]   +0.80 \[0.53, 0.92\]
  RMSE (Ellenberg-F units)   0.337 \[0.20, 0.39\]   0.360 \[0.20, 0.45\]
  -------------------------- ---------------------- ----------------------------

**Table : **Between-well prediction of mean Ellenberg-F moisture by observed MSL5 and by the equilibrium wetness index, across the van Willegen et al. (2025) piezometers with a valid state-space fit (n = 18: of the 19 wells at their seventeen stations, T41 counted as its four transect wells, the 18 that carry a valid state-space fit). Pearson r and residual root-mean-square error (in Ellenberg-F units) are given with 95% confidence intervals. The two predictors are statistically indistinguishable (Williams\' test for dependent correlations, p = 0.59; Williams, 1959). Ellenberg-F from van Willegen et al. (2024). Source: 26_ebf_prediction_summary.csv.

  ----------------- ------------------------------------ -------------- -------------
  Match band        Absolute error (Ellenberg-F units)   MSL5 (wells)   EWI (wells)
  A --- excellent   ≤ 0.15                               4              5
  B --- good        0.15--0.30                           7              6
  C --- moderate    0.30--0.50                           5              3
  D --- poor        \> 0.50                              2              4
  ----------------- ------------------------------------ -------------- -------------

**Table :** Ellenberg-F prediction accuracy by match band, MSL5 versus the equilibrium wetness index (n = 18 wells). Each band counts wells by the absolute prediction error \|predicted − observed\| in Ellenberg-F units. The two metrics distribute similarly across bands, corroborating the aggregate equivalence of Table 40. Source: 26_ebf_band_summary.csv.

**EWI also reconstructs MSL5 across the open dune.** The calibration is by ordinary least squares, scoped to C1--C3o (reference and extended wells), since MSL5 is an open-dune measure and the forest coefficients are the least constrained (Section 4.9.2).

-   MSL5 = 0.305 + 0.985 × EWI (n = 60, r = 0.95, RMSE = 92 mm); every open-dune well is reconstructed within 229 mm.
-   It carries beyond the vegetation wells: RMSE 94 mm at the 41 open-dune wells outside van Willegen\'s set, against 88 mm at the 19 wells of their seventeen stations (their T41 station is the four-well T41a--d transect, each quadrat read from its own well).
-   The forest is predicted but held out (C4 and C3f, n = 22, RMSE 144 mm): the coefficients there are too loose to place a well against the SD15b / SD16 levels.
-   On the handbook\'s nine-year mean spring level (MSL9; Supplementary Material Note S11): MSL9 = 0.257 + 1.019 × EWI (n = 56, r = 0.98, RMSE = 60 mm), a closer fit than MSL5 on the same 56 wells (r = 0.96, RMSE = 87 mm); but MSL9 predicts Ellenberg-F no better than MSL5 (r = +0.80 against +0.83, n = 18), so MSL5 stays the calibration target, as van Willegen et al.\'s measure.
-   The per-well reconstruction, with the forest wells flagged, is Supplementary Material Table S7.1.

**Precision of the two indices**

**The two indices are limited by different things, and EWI is the less precise everywhere** (Table 42).

-   MSL5\'s precision is set by how far spring levels swing from year to year; EWI\'s by how well β₃ is identified, because the index divides by it.

  ---------------------------- ---- ----- ----- ------- ------
  C1 Lake Edge                 6    167   75    409     5.5
  C2 Dune                      19   252   113   591     5.2
  C3o (Western Dune, open)     11   311   139   831     6.0
  C4 Main Forest               7    404   181   2,605   14.4
  C3f (Western Dune, forest)   5    291   130   899     6.9
  ---------------------------- ---- ----- ----- ------- ------

**Table : **Precision of the two wetness indices by group, reference network: the median interannual standard deviation of the spring level, the standard error of a 5-year MSL5 window mean, the standard error of the equilibrium wetness index propagated from each well\'s β₃, and their ratio. Wells are those with spring readings. (Source: 26_index_precision_by_cluster.csv).

-   EWI\'s standard error is 5.2 to 14.4 times MSL5\'s at the group medians, and it is more precise at none of the 65 wells where both can be computed.
-   Its advantages lie elsewhere: it needs no five-year spring window, so it works where the spring record is too broken for MSL5, and its precision does not depend measurably on record length (β₃ relative SE against number of observations, Spearman 0.01, p = 0.98, extended network).
-   They degrade at the same wells for opposite reasons (MSL5 where spring levels swing most, EWI where β₃ is weakest), and the forested groups are adverse on both, so under closed canopy both carry a precision caveat.

### Slack-floor wet area: an independent spatial check on the modelled water table

The vegetation cross-validation of Section 4.8.4 tests the modelled water table against an independent ecological record at the wells and quadrats; it does not test whether the modelled level predicts the wetted extent of the slack floor between them. A wholly independent check on that spatial reach is available from the Sentinel-2 satellite archive (Script 45), which images the warren every few days at 10 m resolution in the near-infrared, where standing water and saturated ground read dark. Over 43 cloud-free winter scenes (2016--2026) the open dune-slack floor of the warren --- a 306.97 ha study area of 30,697 cells, the planted forest excluded --- was classified into two near-infrared wetness classes: open water (the darkest cells) and wet floor (dark but not ponded). This is an area measure derived entirely from satellite reflectance; it shares no wells, no data and no model coefficients with the SSM water table.

Closed canopy is excluded from the classification because Band 8 there measures the canopy and not the floor. Scored as a control, the 2002 replant compartments and the leafless broadleaf block read dark at every water-table level, and the 2017 clearfell, the one open floor under the plantation, reads bright at every level, its regrowth indistinguishable from a dry floor; the classification is therefore not extended into the forest. Sentinel-1 C-band radar was tried on the same polygons and resolves neither the floors nor the canopy; flooding beneath the canopy would need L-band. The rides are one 10 m cell wide and edge-contaminated, and are counted but not classified.

Across the 43 scenes each class area rises with the contemporaneous median water level as area = a·exp(b·h), where h is the reference-network median level relative to the slack floor. Open water grows steeply (a = 24.9 ha, b = 4.43; Spearman ρ = +0.80, R² = 0.71) and wet floor more gradually (a = 56.1 ha, b = 0.95; ρ = +0.85, R² = 0.77) over the observed level range −0.80 to +0.03 m (Figure 49). The darkened floor (wet floor plus open water) comprises 11,703 cells (117.0 ha) with a fitted switching level (seen in at least ten scenes), of which 4,483 (44.8 ha) are open-water cells. The fits indicate that satellite-observed slack wetness is a monotonic, well-behaved function of the modelled level --- the precondition for using it as a spatial test.

That test is whether the modelled water table, driven through these fitted curves, reproduces the observed wet-area history it never saw. Passing the SSM monthly level (Section 4.4) through the two curves yields a modelled open-water and wet-floor area for every month of record; comparing these to the satellite-observed areas over the months with adequate well coverage (n = 238 well-months, ≥ 20 reporting wells) tests the model out of sample and in space (Figure 50). Wet-floor area is reproduced closely (R² = 0.78 under the recharge-referenced level, 0.80 under the calibrated level; median modelled:observed area ratio 0.96 in both modes), open water more approximately (R² = 0.62 and 0.64; median ratio 0.84 and 0.81, the model running slightly dry at the ponded extreme).

This is the report\'s only out-of-sample test in space of the water table the model predicts; the tests below are of the water table mapped from the wells. The well hydrographs (Section 4.4) test it through time at points, and the vegetation record (Section 4.8.4) tests it against ecology at points; neither tests whether the modelled level predicts the wetted extent of the slack floor between the wells. The satellite-observed extent is recovered from the model, most strongly for the wet-floor class that carries the dune-slack habitat signal (Section 5.7.6). The check is an aggregate one over the whole warren floor, not a per-slack map (a flooded area read automatically from the aerial images, slack by slack, was withdrawn as unresolvable; the outlines used below were checked by eye), and it is confined to the open warren; the planted forest is not modelled and is excluded. The wet-area model is presented as an illustration of the area--level relationship, not as a flood map. Its implications for the dune-slack habitat area at stake under the climate trajectory are taken up in Section 5.

The same scene stack, read cell by cell, gives the wetted extent a spatial expression the aggregate curves cannot (Figure 51). For each 10 m cell of the slack floor the scenes are ordered by the reference-network median level at their dates, and the cell\'s switching levels are the level at which it first reads wet floor and, separately, the level at which it first reads open water --- each a ground-referenced height of the water table at that cell, resolved at 10 m and independent of the wells. Of the 30,697 floor cells 11,703 have read wet floor and 4,483 open water within the observed range of −0.80 to +0.03 m; the remainder have not wetted in the record. The maps are the floor\'s own answer to where the water table reaches the ground first, and they carry two cautions. They are not the prediction of a digital elevation model plus a uniformly rising water table: the kriged surface of Section 4.9.5 carries relief only at the scale of the well spacing, and a slack's floor is finer than that. And the floor lags the wells on the way down: at the same median level a scene taken while the water table is rising carries 2.2 times the open water of one taken while it is falling (wet floor 1.15 times; the phase term is significant at p = 0.003 and 0.04). Rainfall in the scene month adds no positive term once the level is in the model. The aggregate fits of Figure 49 are level-only by design and absorb this hysteresis into their scatter (Script 45: 45_03_switching_levels_map.png, 45_04_phase_hysteresis.csv).

![**Figure : **Slack-floor wet area against the modelled water table. Near-infrared wet area of the open dune-slack floor of Newborough Warren (306.97 ha study area, forest excluded), from 43 cloud-free winter Sentinel-2 scenes (2016--2026), classified into open water (darkest cells) and wet floor (dark, unponded) and plotted against the reference-network median water level. Fitted curves area = a·exp(b·h): open water a = 24.9 ha, b = 4.43 (Spearman ρ = +0.80, R² = 0.71); wet floor a = 56.1 ha, b = 0.95 (ρ = +0.85, R² = 0.77), over the observed range −0.80 to +0.03 m. (Source: 45_01_wet_area_model.png). Sentinel-2 imagery: © Copernicus.](Pictures/10000001000005500000036034F72F5D.png "fig:"){width="6.2201in" height="3.9516in"}

![**Figure : **Modelled versus satellite-observed slack-floor wet area --- an out-of-sample spatial test of the water table. The SSM monthly level (Section 4.4) driven through the fitted area--level curves of Figure 49 (modelled), against the Sentinel-2 observed area over 238 well-months with ≥ 20 reporting wells, under the recharge-referenced (mode R) and calibrated (mode C) level. Wet floor: R² = 0.78 (R) / 0.80 (C), median area ratio 0.96. Open water: R² = 0.62 (R) / 0.64 (C), median ratio 0.84 / 0.81. (Source: 45_02_ssm_through_nir_curves.png). Sentinel-2 imagery: © Copernicus.](Pictures/10000001000007080000041A361EECE1.png "fig:"){width="6.2201in" height="3.6283in"}

![Figure : Per-cell switching levels of the Newborough Warren slack floor from 43 winter Sentinel-2 scenes (2016--2026). For each 10 m floor cell, the reference-network median water level (m relative to the slack floor, 0 = ground) at which the cell first reads (a) wet floor and (b) open water; floor cells that have not entered the class within the observed range (−0.80 to +0.03 m) in light grey, non-floor cells blank. 11,703 of 30,697 floor cells have read wet floor and 4,483 open water. Black points: the 66 reference dipwells; black line: the study-area boundary. The planted forest is excluded (near-infrared darkness under canopy measures the canopy, not the floor). Switching levels are censored to the observed range of the scene series and are a ground-referenced water-table height at 10 m, independent of the wells; they are not a prediction from the elevation model, and at a given level the floor holds more water on a rising than on a falling water table (Section 4.8.5). Generated by 45_wet_area_model.py. (Source: 45_03_switching_levels_map.png; data/sentinel/cell_thresholds.npz). Sentinel-2 imagery: © Copernicus.](Pictures/1000000100000870000003405295378F.png "fig:"){width="5.5137in" height="7.6000in"}

Read the other way, the switching levels test the kriged water table cell by cell (Script 01b; Figure 52). Each wetted floor cell's switching level implies a water-table height there: the floor, plus the wet-state network level, less the switching level, less the cell-to-well offset measured at the wells (0.32 m). That height is compared with the kriged wet-state surface. Of 11,616 tested cells, 56% agree with the surface to within 0.5 m; 23% have no dipwell within 300 m, so the surface there is set by its boundaries and they are not tested; 17% lie between 0.5 and 1.0 m from it; and 4.2% (488 cells) imply a water table more than 1.0 m above the surface. Most of those 488 are accounted for. 95 lie on north-facing dune faces in cast shadow at the lowest winter sun, where the near-infrared reads dark without water. 180 lie at floors that the nearest well's own wet-state level already reaches. 51 are steep floor-edge pixels mixing dune and floor. The remaining 162 cells (1.4% of those tested) are unexplained. They are treated as error in the check rather than as evidence of perched water, which neither the wells nor the field record support. The shadow class carries one consequence for the switching levels themselves: north-facing faces can read wet early in low-sun scenes, which biases their switching levels low (Script 45 is unchanged).

![](Pictures/NRG8569FFFFE93D7B52C438EE12.png){width="15.800cm" height="15.984cm"}

**Figure : **Sentinel-2 switching levels tested against the kriged water table. Each wetted slack-floor cell is coloured by class: consistent (within 0.5 m of the wet-state surface); untested (no dipwell within 300 m); more than 1.0 m above the surface and explained as terrain shadow at the lowest-sun winter scene, as reached by the nearest well's wet-state level, or as a floor-edge pixel; or unexplained. Cells between 0.5 and 1.0 m are not drawn. Black-edged triangles: dipwells; magenta line: study area; brown lines: wet-state water table, 1 m contours. Generated by 01b_water_table.py. (Source: 01b_04_unexplained_wetness.png; 01b_04_sentinel_check.csv). Sentinel-2 imagery: © Copernicus.

The test above looks only at cells that have read wet. A map of depth to water should also say which cells stay dry. The wettest water table (the average of the wettest tenth of months) was therefore kriged again with every well's level measured from the LiDAR ground, and subtracted from the slack floor of each 10 m cell (Script 47c). Of the 24,552 floor cells within 300 m of a well, 8,979 have read wet at least once in the 43 scenes. The rule for judging the map was written before the comparison was run (Script 47d).

The map separates wet floors from dry ones. The share of cells seen wet falls with every step of depth: 68% where the map puts the water table above the ground, 33% where it lies within 0.5 m of the surface, 20% from 0.5 to 1 m, 4% from 2 to 3 m and none beyond 3 m (Figure 53). A wet cell lies nearer the mapped water table than a never-wet cell 78% of the time (95% interval 74 to 81%; chance is 50%). The ground alone does less well: 63% for a floor's height above the ground around it, and 59% for its height above sea level. So the wells add information that the elevation model does not hold.

The map is weaker on timing. Among the cells that have read wet, those nearer the mapped water table tend to wet first, but only loosely (rank correlation 0.25, 95% interval 0.11 to 0.39). This fell short of the 0.30 set beforehand, so the map is supported in part: it shows which floors are likely to flood, not the order in which they do. A third of the cells it floods have never read wet, and 4% of the wet cells lie where it puts the water more than 1 m down. The map is smooth between wells and averages many months, while each scene is a single day. The two are also not wholly independent, because the water table's method was chosen partly to keep it below floors the satellite never saw wet. Levels taken from the surveyed heights do equally well (78%).

An aerial image taken on 24 March 2021 shows where the map fails. The wet slack floor on it, standing water and saturated ground together, had been outlined and then checked by eye, body by body. That month the wells stood at almost the level the map treats as wettest (a median of 0.02 m above it, 72 wells). This check was made after the result above was known, and it carries no verdict.

Of the cells wet on the image, 90% lie where the map puts the water table within 0.5 m of the floor or above it. The cells that the satellite has seen wet but the map puts deeper divide evenly: 50% were mostly wet on the image, against 78% of those where satellite and map agree, and 2% of those where neither shows water near the surface (Figure 54). The largest such patch covers 194 cells between dipwells NW7 and D17, and 72% of it was wet. The map puts the wettest water table there 0.78 m below the floor, so it is too low by about that much. The nearest well used is 221 m away. The depth map is therefore least reliable where a slack lies far from any well. The outlines were used neither to set the satellite's thresholds nor to draw the depth map.

![](Pictures/NRG_47d_03_depth_against_sentinel.png){width="14.409cm" height="19.500cm"}

**Figure : **Depth to the wettest water table against the slack floors Sentinel-2 has seen wet, Newborough Warren. (a) Each 10 m slack-floor cell, on the LiDAR hillshade, within 300 m of a dipwell, forest excluded, by whether it has read wet in 43 winter scenes (2016--2026) and whether the mapped water table lies within 0.5 m of its floor; circles: dipwells; lines: site features. (b) Share of cells seen wet, and seen as open water, by depth to the wettest water table; the figure above each bar is the number of cells. Generated by 47d_sentinel_depth.py. (Source: 47d_03_depth_against_sentinel.png; 47d_02_wet_share_by_depth.csv). Sentinel-2 imagery: © Copernicus. LiDAR data: © NRW & OS; see Section 11 for full attribution.

![](Pictures/NRG_47d_05_aerial_check.png){width="11.356cm" height="19.500cm"}

**Figure : **Wet slack floor outlined on the image of 24 March 2021 over the classes of Figure 53, Newborough Warren. (a) The open warren; yellow: outlines of wet ground larger than 100 m²; red box: the area in (b). (b) The largest patch the satellite has seen wet where the map puts the water table more than 0.5 m down. Generated by 47d_sentinel_depth.py. (Source: 47d_05_aerial_check.png; 47d_04_aerial_check.csv). Outlines read from Google Earth imagery and checked by the author. Sentinel-2 imagery: © Copernicus. LiDAR data: © NRW & OS; see Section 11 for full attribution.

## []{#anchor-34}**Spatial Groundwater Analysis**

**What this section does.** It maps the per-well SSM across the 88-well classified network: the 66 reference wells with their own coefficients, and 22 extended wells given their cluster\'s by Pearson affinity (Section 3.3). It covers the coefficient structure (Sections 4.9.1--4.9.4), the water table and its flow (Section 4.9.5) and the SSM water-balance residual (Section 4.9.6). These fields feed the scenario projections of Section 4.13; an interactive scenario viewer (Hollingham, 2026) sets them beside the Curreli et al. (2013) SD15b / SD16 community-mean levels.

### []{#anchor-35}Datum Sensitivity 

**The fitted level lies deeper from the lake edge, across the open dune, to the Western Dune** (Figure 55).

-   The fitted level is the level at which a well's fitted drainage is zero (Section 3.4.1). Its medians are 0.8 m below ground at C1 (Lake Edge), 1.2 m at C2 (Dune), 2.0 m at C3o and 2.4 m at C3f, and 1.7 m across the 66 reference wells, on the comparison window.
-   At C4 (Main Forest) the record does not fix it. The fitted values there run from above ground (CEH14, left off the map) to 11 m down, below anything the wells have read.
-   β₃ and the fitted level trade against each other in the fit, so the map shows the pattern across the site better than the value at any one well.

**The coefficient maps follow the cluster boundaries broadly, with real variation inside each group** (Figure 56). β₁, β₂ and β₃ are interpolated (piecewise-linear, Delaunay) to a 50 m grid, with dune-ridge cells masked where the DEM stands more than 1 m above the surface (Section 3.8). R² is shown at the wells only: no interpolation predicts a withheld well\'s R² better than the network mean, so a surface would draw a pattern the wells do not support.

![**Figure : ** The fitted level of each reference well, Newborough Warren: the depth below ground at which its fitted drainage is zero (Section 3.4.1), on the comparison window. The colour scale is capped at 5 m. CEH14 is left off, its fitted level lying above ground; at the other C4 wells the drainage term is not identified and the depth is not a measurement. (Source: 07_coeff_06_balance_level.png) Well markers over 2 m LiDAR DEM hillshade; no surface is interpolated for this map, with ridge and non-aquifer areas masked. Marker fill shows the value; marker shape shows cluster assignment. LiDAR data: © NRW & OS; see Section 11 for full attribution.](Pictures/10000001000010E400000C9FCB995E1A.png "fig:"){width="6.2217in" height="4.9690in"}**

**

### []{#anchor-36}Spatial Coefficient Structure

**Fit is good across the open dune and lower in the forest** (Figure 56a). The model explains 72--84% of monthly water-table variance at most open-dune wells (10th--90th percentile of per-well R², 50 wells), falling toward the forest (C4 and C3f mean 0.72) and at some south-eastern edge wells.

**The three coefficient maps tell one story: the east fills, drains and resets each season; the west and the forest fill slowly and hold water** (Figure 56b--d).

-   **Recharge (β₁)** is highest in the north-east, at the C1 wells nearest Llyn Rhos-Ddu (3.0--4.6 mm/mm), about 2--4 mm/mm across the open dune and 2--3 mm/mm west of the forest boundary.
-   **Atmospheric draw (β₂)** is high at C1 (mean 2.83 mm/mm, above the C4 mean) and lowest at C3f (mean 1.29).
-   **Drainage (β₃, log scale)** has the strongest contrast of any coefficient: 52 wells drain faster than 8% of displacement a month, none of them in C4; the forest interior drains slowest (C4 mean 1.8%); C3f lies between (mean 9.1%).
-   **C4\'s drainage is not resolved under the fitted-level model:** no C4 well has a significant β₃ on the 98-month window these maps are built from, and 0 of the nine does on the full record; CEH14\'s β₃ is positive but not significant (0.5%), and its fitted level lies above ground.

**Inside the Western Dune, the coefficients change along the line inland from the eroding south-west coast.** Against distance from the coast, across the 17 Western Dune wells that carry one (Script 29): β₁ rises inland (r = +0.85, p \< 0.001); β₃ rises only weakly, not significantly under the fitted-level model (r = +0.28, p = 0.276); WTF Sₐ falls inland, from 0.43 at the south-west margin (CEH21) to 0.24 in the north-east (D38) (r = −0.79, p \< 0.001). The reading of this gradient is in Section 5.1.1.

**In short:** the eastern margin fills quickly, loses water quickly and resets each season; the west and the forest fill slowly, hold water against evaporative demand and drain sluggishly: the cluster-level "shallow pan" and "deep sponge" of Section 4.2.

**

**

**

**

![**Figure : **Spatial SSM coefficient atlas for the 66-well reference network, Newborough Warren. Per-well coefficients interpolated by piecewise-linear (Delaunay) interpolation over 2 m LiDAR DEM hillshade, with ridge and non-aquifer areas masked. Well markers coloured by cluster assignment in panels (b)--(d). (a) R² one-step model fit quality, shown at the wells alone (marker fill = R², marker shape = cluster), since R² has no spatial structure a surface could carry --- the SSM explains most of the monthly water table variance across the open dune and less in the forest interior (C4). (Source: 07_coeff_04_r2_quality.png). (b) β₁ recharge sensitivity (mm water-table rise per mm rainfall) --- highest at the Lake Edge (C1, 3.0--4.6 mm/mm), with a sharp drop at the forest boundary consistent with 24% canopy interception. Generated by 07_spatial_coefficients.py. (07_coeff_01--04\_\*.png) LiDAR data: © NRW & OS; see Section 11 for full attribution.](Pictures/100000010000094B0000077EA027979D.png "fig:"){width="5.6646in" height="4.5665in"}![](Pictures/100000010000094B0000077E0D75B104.png){width="5.7047in" height="4.5992in"}

![](Pictures/10000001000009490000076B640861A0.png){width="277.38pt" height="223.63pt"}![](Pictures/100000010000094B0000077EE85737BF.png){width="273.89pt" height="220.82pt"}***Figure ** Spatial SSM coefficient atlas for the 66-well reference network, Newborough Warren. Per-well coefficients interpolated by piecewise-linear (Delaunay) interpolation over 2 m LiDAR DEM hillshade, with ridge and non-aquifer areas masked. Well markers coloured by cluster assignment. (c) β₂ atmospheric draw (mm water-table decline per mm PET) --- high at the Lake Edge (C1) and in the forest interior (C4, 2.0--4.0 mm/mm), lowest at C3f (Western Dune, forest). (d) β₃ drainage rate (% displacement drained per month, logarithmic scale) --- a contrast of about twenty-fold in cluster-mean drainage rate, from the fast-draining Lake Edge (C1, 28--44% per month, mean 35%) to the near-stagnant forest interior (C4, mean 1.8% and no well above 3.5% per month). CEH14, whose fitted level lies above ground under the fitted-level model, sits at the ridge flank. Generated by 07_spatial_coefficients.py. (07_coeff_01--04\_\*.png) LiDAR data: © NRW & OS; see Section 11 for full attribution.*

### []{#anchor-37}**Drainage Decay Half-Life**

**Excess storage drains in a season at the lake edge and takes years in the forest.** The half-life t½ = −ln(2)/ln(1 − β₃) is the time for storage above the fitted level to fall by half (Figure 57; Section 3.4.5; Table 43); it comes from β₃ alone. The same contrast appears without the model: the e-folding time of each well\'s own monthly anomaly has a median of 4.6 months on the open dune and 15.5 months in the Main Forest (Figure 58).

-   C1 Lake Edge 1.0--2.0 months (mean 1.5): excess storage is mostly gone within one season. C2 Dune 2.5--3.9 (mean 3.3). C3o 4.4--12.3 (mean 7.4). C3f 6.6--11.6 (mean 8.1), comparable to C3o despite its pine canopy. C4 Main Forest 24.1--62.8 (mean 35.6), the longest: at the top of the range excess storage lasts over five years before draining by half.
-   These are each well\'s full record (Section 3.4.5). On the 98-month comparison window the C4 recessions are about as long as the window itself and are not identified there (Section 3.4); the window values are longer still, 19--108 months (mean 45) at C4, against 24.1--62.8 (mean 36) on the full record.
-   The C4 hotspot lies on the elevated plateau, where β₃ is lowest (Section 5.2.3); the wide range inside C4 shows the forest block is not hydraulically uniform.
-   CEH14 (fitted level above ground) and CEH13 (β₃ near zero) are left out: ridge-flank wells where β₃ is not reliably identified, and t½ cannot be formed from a negative or near-zero β₃.
-   Sₐ and t_R are barely correlated (r = −0.10, p = 0.42, n = 64), and the storage--drainage index τ = Sₐ/β₃ follows the half-life almost exactly (r = 0.99), so the two maps carry much the same pattern.

  ---------------------------- ---- ------ ------ ------
  C1 Lake Edge                 6    1.0    1.4    2.0
  C2 Dune                      19   2.5    3.5    3.9
  C3o (Western Dune, open)     12   4.4    7.0    12.3
  C4 Main Forest               7    24.1   29.6   62.8
  C3f (Western Dune, forest)   5    6.6    7.6    11.6
  ---------------------------- ---- ------ ------ ------

**Table : **Drainage decay half-life t½ = −ln(2)/ln(1 − β₃) by group, per-well values on each well\'s full record (Section 3.4.5): the shortest, median and longest. CEH13 and CEH14 are left out (β₃ not reliably identified). (Source: 18_wtf_08_cluster_half_life_summary.csv).

**The SSM\'s advantage over the TLM is largest where drainage is fastest.** The iterative NSE gain of the SSM over the traditional linear model (ΔNSE; Section 4.4; Figure 18) tracks β₃ strongly (r = 0.79, p \< 0.001) and β₂ weakly (r = 0.35, p = 0.005). The TLM fails most at C1 Lake Edge, where β₃ is highest (median ΔNSE +0.74, median TLM NSE +0.18), and least at C4 Main Forest (+0.10, TLM NSE +0.70) and C3f (+0.21) (Section 5.2.4).

![**Figure :** the fitted-level model's drainage decay half-life (t½ = −ln(2)/ln(1 − β₃), months) across the 66-well reference network (CEH 13 and 14 excluded), Newborough Warren 2010--2026. The half-life is the time for excess groundwater storage above the well's fitted level (Section 3.4.1) to drain to half its initial value through natural discharge alone, derived from the per-well SSM drainage coefficient β₃ fitted on each well\'s full record (Section 3.4.5). Low values (blue) indicate rapid aquifer turnover; high values (red) indicate persistent storage following recharge. The eastern open dune contrasts sharply with the forest interior: Under the fitted-level model, C1 Lake Edge (t½ = 1--2 months) drains within a season; C4 Main Forest's per-well half-lives are the longest on the map (t½ = 24--63 months, mean 36 months), with a hotspot on the elevated plateau where β₃ is lowest; and C4 drains the slowest of the groups (its centroid β₃ lies below every other group's, one-sided p ≤ 0.002, Script 30; its Pastas recession e-folding time, a median 29 months, is longer than at every open-dune well, Script 48), but how slowly is not measured: the cluster fit's β₃ cannot be told from zero. The wide within-C4 range reflects the progressive thinning of the sandy aquifer over the underlying bedrock ridge. Under the fitted-level model, C3f (t½ = 7--12 months) resembles C3o (t½ = 4--12 months) despite carrying pine canopy, consistent with an elevation and substrate control (Section 4.9.4). Two wells are excluded: CEH14 (fitted level above ground) and CEH13 (β₃ not significantly different from zero on the full record), both ridge-flank settings where the displacement formulation does not apply; shown as red crosses. Piecewise-linear (Delaunay) interpolation over 2 m LiDAR DEM hillshade, site boundary clipped. Well markers coloured by cluster; hatched markers indicate forest interception correction applied to Sₐ. LiDAR data: NRW and OS; see Section 11 for full attribution. (Source: 18_wtf_05_halflife_map.png)](Pictures/100000010000075A0000061C2DF62AF3.png "fig:"){width="5.672in" height="4.7138in"}

![**Figure : **Mean-reversion time without the model (months, log scale) across the reference network, on each well\'s record from 2010. Each month\'s level, less the mean for its calendar month, is treated as a first-order autoregressive series with lag-1 autocorrelation ρ₁; the map shows its e-folding time −1/ln ρ₁ at the 66 wells where 0 \< ρ₁ \< 1. No model coefficient enters it. The median is 4.6 months on the open dune and 15.5 months in the Main Forest. (Source: 18_wtf_06_mean_reversion_atlas.png)](Pictures/NRG132AB531508BF7F166548936.png "fig:"){width="14.410cm" height="11.680cm"}

****

### []{#anchor-38} Per-Well Forest Zone Analysis

**Inside the forest, elevation predicts the coefficients, and C4 and C3f are two separate groups.** The C4 and C3f wells span nearly the whole site range of β₂ under the same Corsican pine; to see whether that follows topographic position (a stand-in for the uncored substrate) or the canopy, the coefficients of the 14 forest-zone wells (9 C4, 5 C3f) were regressed on elevation, distance from the ridge and easting (Section 3.4.4).

-   **β₂, atmospheric draw** (Table 44), tracks elevation strongly (r = 0.958, p \< 0.001; R² = 0.917; leave-one-out predicted R² = 0.861, the out-of-sample check for n = 14): higher wells, on the ridge, draw more. Distance from the ridge adds almost nothing (R² 0.926).
-   **β₃, drainage**, tracks elevation more weakly but significantly (r = −0.832, p \< 0.001; R² = 0.693); distance adds almost nothing under the fitted-level model (R² 0.694). Lower wells, further from the ridge, drain faster.
-   **β₁, recharge**, does not track elevation (r = 0.246, p = 0.396); easting is its best single predictor (r = 0.568, p = 0.034) and explains about a third of the variance.
-   The elevation--drainage link shows in the fitted-level half-life map: up to 63 months at C4, against 6.6--11.6 at C3f.

**C4 and C3f separate cleanly**: on β₂, 2.0--4.0 at C4 against 0.9--1.7 at C3f, with no overlap; on elevation, mean 10.6 m at C4 and 5.6 m at C3f (p \< 0.001), with no well between 6.3 m and 8.6 m (Source: 10c_forest_zone_cluster_summary.csv). The gap is the step from the ridge and plateau to the low coastal fringe. Both carry Corsican pine; C4 sits on the flank of the bedrock ridge, which outcrops in the forest, and C3f on the lower coastal sand (Section 5.6.1).

-   **CEH14**, the highest forest well (14.4 m), has the highest β₂ in the network (4.050), on the elevation line. Its drainage term is not identified: β₃ = 0.005, p = 0.84, and its fitted level lies above ground. Its R² is 0.631. No C4 well has a significant β₃ on the window under the fitted-level model (Section 5.2.3).
-   **NW10**, the broadleaf-block well, has the highest β₁ in the forest zone (3.338, 2.3 SD above the C4 mean); its β₃ (0.023) is near the C4 median (0.021), and the highest C4 β₃ is CEH30\'s (0.035). Its reading is in Section 5.6.3.

  ---------------- -------------------- ---------------------- ------------------
  Coefficient      vs Elevation r (p)   vs Dist. ridge r (p)   vs Easting r (p)
  β₁ (recharge)    0.246 (0.396)        −0.535 (0.049)         0.568 (0.034)
  β₂ (atm. draw)   0.958 (\<0.001)      −0.845 (\<0.001)       0.691 (0.006)
  β₃ (drainage)    −0.832 (\<0.001)     0.751 (0.002)          −0.561 (0.037)
  ---------------- -------------------- ---------------------- ------------------

**Table : **Per-well spatial predictors of SSM coefficient variation within the forest zone (C4 Main Forest and C3f (Western Dune, forest), n = 14). Pearson correlation coefficients and p-values for three spatial variables. Elevation dominates β₂ (R² = 0.917); β₁ shows no significant elevation dependence. (Source: 10c_forest_zone_correlations.csv).

**

The split between C4 and C3f falls at an elevation step; what that means mechanistically, and for forest management, is developed in Section 5.6.1.

### Mean Water Table Surface and Groundwater Flow Direction

The water table was kriged from the dipwells in a wet, a mean and a dry state of the network (Figure 59; Section 3.8). The drift test chose ordinary kriging, with no ground-surface drift. Left out one at a time, the 83 wells are predicted with a median absolute error of 0.14 m in the mean state and almost no bias (−0.005 m). One well in ten misses by more than 0.68 m. The largest miss is CEH15, at the forest-slack edge (2.26 m). The coastal head fitted to the coastal wells is 1.87 m OD, at the top of its range and within 0.01 m of mean high water. All three landward boundary parts were kept: the Afon Braint, Llyn Rhos-Ddu and CEH12. Without CEH12, the surface under-predicts the ridge well by 25 m. The surface is a single mound. It stands highest at CEH14, 14.1 m OD in the wet state, beside the bedrock ridge. It falls to the coastal head along Caernarfon Bay and to the river and lake levels on the landward side. Flow follows the mound outward: west of the network the slacks drain south and south-west to Caernarfon Bay; in the centre mainly south, but a northern group drains north and north-east towards Llyn Rhos-Ddu; in the east, east and south-east towards the Afon Braint. The pattern hardly changes with the state of the aquifer. The median gradient falls from 0.0071 in the wet state to 0.0062 in the dry. The median slack turns 4.8° between the two states, and only 7 of 116 slacks turn more than 20°. Of the choices tested, only the drift moves the pattern. Setting the coastal head anywhere from 0 m to mean high water changes the median direction by less than 1°. Removing every landward boundary changes it by 2°. The runner-up drift, the DEM smoothed to 300 m, changes it by 19° and turns a fifth of the slacks.

The transects (Figure 61) cut the mound along four coast-normal lines and a fan of radials from CEH14. Together they carry 45 of the 83 wells, and they show the water table in all three states against the ground. In the south-west, the wet-to-dry range narrows towards the sea: 0.70 m at CEH22, 145 m from the high-water mark, against 1.42 m at CEH14, 1.4 km inland (Spearman ρ = 0.80; ρ = 0.62 with ground height held constant). No such damping is seen in the east, where the nearest well stands 524 m from the shore.

![](Pictures/100000010000074E0000051986B7C6C4.png){width="6.2217in" height="5.5204in"}**Figure :** The water table of Newborough Warren kriged from the dipwells in (a) the wet state (the wettest tenth of months by the network-median level), (b) the mean state (all months) and (c) the dry state (the driest tenth), with 1 m contours (m OD). Ordinary kriging with a spherical variogram, chosen by leave-one-well-out error and a physical test over three ground-surface drifts; sea anchors along the high-water mark at the fitted coastal head (1.87 m OD), and the Afon Braint at channel elevation, Llyn Rhos-Ddu at its gauged level and the ridge well CEH12 at its measured depth as landward boundaries. Arrows are the negative head gradient, one per 100 m square, sized and coloured by the gradient; arrows more than 500 m from a dipwell (dotted limit) are faint, because there the boundaries rather than the wells set them. No hydraulic conductivity or aquifer thickness enters the arrows. (d) The change in flow direction from the wet to the dry state; dot size is the ratio of dry to wet gradient. Surface routing (streams.kml) is drawn faintly as context only. Background: LiDAR hillshade (LiDAR data: © NRW & OS; see Section 11 for full attribution). Generated by 01b_water_table.py. (Source: 01b_01_water_table_flow.png; 01b_report_numbers.csv)

How closely the water table follows the ground, and at what scale, is measured directly (Figure 60). Regressed on the DEM at native resolution over the 7,939 grid nodes (20 m) inside the reference-network hull, the mean surface has slope 0.66 and r = 0.76. Smoothed to 300 m, the ground gives slope 1.01 and r = 0.92; 300 m is the first width at which the slope reaches 1. The water table is therefore a subdued replica of the topography. It follows the dune mound almost 1:1, but not the ridge-and-slack relief finer than about 300 m. That scale is also near the finest relief the network can resolve (median nearest-well spacing 123 m), so the measurement bounds it from above. At the 66 reference wells, the mean water table tracks the surveyed ground at slope 0.98 (r = 0.99). This is a different relation. Dipwells stand on slack floors, and slack floors are deflation surfaces cut down to the water table (Ranwell, 1959). At the wells, therefore, the ground follows the water table rather than the reverse.

![**Figure : **Mean water table against the ground surface, by DEM smoothing width. (a) The kriged mean-state water table (Figure 59b) against the LiDAR DEM at native resolution, at the 7,939 20 m grid nodes inside the convex hull of the reference network (hexagonal bins, log count; 33 nodes lie beyond the axis limit and are included in the fit); the dashed line is 1:1 and the red line the fitted relation (slope 0.66, r = 0.76). Points are the 66 reference wells, mean water table against surveyed ground, with their own fit (dotted; slope 0.98, r = 0.99): the slack floors on which the wells stand are cut to the water table, so this is the slack-formation relation, not topographic control. (b) The same surface against the DEM smoothed by a 300 m mean filter (slope 1.01, r = 0.92). (c) r and slope against smoothing width; the dashed vertical line is the median nearest-well spacing (123 m), the finest relief the surface can carry. Generated by 01b_water_table.py. (Source: 01b_06_head_vs_dem.png; 01b_14_head_vs_dem.csv; 01b_report_numbers.csv)](Pictures/10000001000007450000025DDD1789A8.png "fig:"){width="6.2201in" height="2.3301in"}

![](Pictures/NRGA34D6E13AE3857EFB612F82C.png){width="15.800cm" height="18.977cm"}

**Figure : **Water-table transects across Newborough Warren. (a) Four coast-normal transects (C1--C4, red), spaced where the dipwells support them, and a fan of radials (R, purple) from the wet-state water-table high at CEH14; C1 merges one radial (C1\*). (b--j) Profiles along each line, measured from its west end: ground (LiDAR DTM, shaded), the kriged water table in the wet (blue), mean (black) and dry (red) states with ± one kriging standard error, dipwell heads in the wet and dry states (triangles), Sentinel-2 wet cells beside the line by class, and the fitted coastal head (1.87 m OD, dashed). 45 of the 83 wells lie on a transect. Generated by 01b_water_table.py. (Source: 01b_02_transects.png; 01b_06_transects.csv; 01b_07_transect_profiles.csv)

### []{#anchor-39}Water Balance Residual Field

**The three-term SSM closes the long-term water balance at almost every well, with no extra input needed** (Figure 62; Section 3.8.1). At each reference well the residual is α_B = (β₂ × mean PET + β₃ × mean h_disp) − β₁ × mean P, the means being long-term monthly means, h_disp the displacement above the model's reference depth and P gross rainfall. The window is the mean-head record itself (March 2005 to February 2026, 252 months; mean P 85.36 mm/month, mean PET 54.39 mm/month), so the climate and the heads describe the same period.

Gross rainfall is used at the forest wells too: Script 03 fits on gross rainfall and above-canopy PET, so the water the canopy intercepts is already inside the fitted β₁ × mean P term, as a smaller β₁, and reducing P as well would subtract it twice. The energy the canopy spends evaporating it may also sit in β₂ × mean PET; it is a share of the atmospheric energy budget, not an extra term (Section 3.8).

**The result.** A positive residual means modelled losses exceed modelled recharge (an unmodelled input); a negative one the reverse.

-   The field closes within ±0.01 m/month at 57 of 65 reference wells; CEH14 has no fitted-level residual (implied base above ground).
-   Residuals run from −0.0129 to +0.0204 m/month, median −0.0055 (mean −0.0037); 50 are negative. Group medians are negative everywhere except C3f (+0.0019 m/month), from −0.0047 (C1) to −0.0076 m/month (C2), all small against the coefficient uncertainties. No DEM-height mask is applied.
-   The residual\'s size has no spatial gradient (against easting ρ = 0.22, p = 0.08; against northing ρ = −0.06, p = 0.66); its sign falls eastward (ρ = −0.42, p = 0.001) but not northward (ρ = −0.10, p = 0.41).

```{=html}
<!-- -->
```
-   Above +0.02 m/month: 1 well, NW3 (+0.0204, C2). 15 of 65 wells are positive, the largest NW3, CEH4 (+0.0128) and NW6 (+0.0113, C3o); no C4 well is positive.
-   Most negative: the lake-edge wells CEH25 (−0.0129) and CEH27 (−0.0109), then T41b (−0.0106, C2); at these, modelled recharge slightly exceeds modelled losses.

**It agrees with the independent water balance.** Script 16 computes the same closure on gross rainfall over each cluster\'s fitted months and agrees within ±7.2 mm/month at every group, the largest gap at C4. The residual field is read in Section 5.2.1. The flow field (Section 4.9.5) describes the site\'s flow geometry and does not bear on the residual, which shows no signal near the ridge.

![](Pictures/100000010000074E000004D9A5642353.png){width="6.2217in" height="3.961in"}**Figure **: SSM water balance residual across the Newborough Warren dune aquifer, 2005--2026. The residual at each reference well is computed from β coefficients only as (β₂ × mean PET + β₃ × mean h_disp) − β₁ × mean P, using gross rainfall, and shown at the wells alone: no interpolation between wells predicts a withheld well\'s residual better than the network mean, so no surface is drawn. Climate means are taken over the same period as the mean heads (March 2005 to February 2026, n = 252 months). Positive values (red) indicate locations where modelled losses exceed modelled recharge; negative values (blue) the converse. The field closes tightly and shows no coherent spatial structure, with a small systematic negative offset: residuals span −0.0129 to +0.0204 m/month about a median of −0.0055 m/month, with 57 of the 65 wells carrying a residual within ±0.01 m/month and 50 negative. One well exceeds +0.02 m/month: NW3 (+0.0204 m/month) in C2 Dune. The largest negative residual is at CEH25 (−0.0129 m/month), with CEH27 (−0.0109 m/month) next. The ridge-flank well CEH14 carries no fitted-level residual: its fitted level is not below ground. White arrows show normalized Darcy flow direction vectors derived from the mean head gradient field (independent of the β coefficient residual calculation). Well symbols are coloured by residual value; circles indicate reference wells, diamonds indicate extended wells. Background: LiDAR greyscale hillshade. (LiDAR data: © NRW & OS; see Section 11 for full attribution.) Generated by 20_spatial_figures.py (Source: 20_residual_ssm.png).

**

## **Coastal erosion and the cross-shore section**

The spatial analysis of Section 4.9 asks how quantities vary in plan view, over easting and northing, and answers by interpolation. This section asks a different question of the same network: how does change vary along a single coordinate, the perpendicular distance to the eroding shoreline, and it answers by fitting a physical decay law. Same wells, same records, different geometry. The change of coordinate is what makes a far field definable at all, and with it the identification problem set out below. This is the boundary-referenced view of the network, not a transect cut through the maps of Section 4.9.

### **The cross-shore coordinate and what it replaces**

Every quantity in this section is indexed by d, the perpendicular distance from a well to the eroding Caernarfon Bay high-water mark. The coordinate is computed within the pipeline from a committed OpenStreetMap mean-high-water polyline (EPSG:27700), restricted to the west-facing Newborough frontage; the Menai Strait and Llanddwyn Island are excluded as non-eroding boundaries, so a well\'s distance is to the shoreline that is actually retreating and not to the nearest water.

That restriction is the substantive part of the definition. An unrestricted distance-to-water would place the eastern lake-edge wells within a few hundred metres of a boundary, and the gradient fitted here would be a fit to the wrong coastline.

The coordinate replaces easting as the spatial variable for questions about coastal forcing. Easting serves that role in the BACI design of Section 4.6, where it absorbs west-to-east divergence between treatment and control wells, and its coefficient is not a measurement of coastal retreat (Section 4.6.3). The reason is visible once the coordinate is stated: easting is a proxy for distance to the shore only to the extent that the shoreline runs north--south, and within the fifteen wells of the clearfell panel that correspondence fails entirely. Distance to the eroding boundary is the variable the physics is written in; easting is a nuisance covariate that happens to correlate with it across the network and not within a compartment of it.

### **Network-scale partition of the summer-minimum decline** 

**The coast-edge water table is falling, and the fall decays inland over about half a kilometre.** The fit is a non-linear panel regression on the full 21-year monthly record against the cross-shore distance d of Section 4.10.1 (Script 25; Figure 63).

-   **The data:** 10,750 observations at 67 wells (the FE wells, scraped CEH36, the BACI clearfell-zone wells and ridge well CEH12 excluded). The headline fit is the forest-free panel, the wells under canopy dropped: 61 wells and 9,905 observations, in a Dupuit--Forchheimer steady-state strip-aquifer form.
-   **The headline rate, at 150 m from the shore** (inside the range of well positions): −17.5 ± 4.1 mm yr⁻¹ (95 % CI −25.5 to −9.5, well basis).
-   **The amplitude at the shoreline**, δ₀ = −33.2 ± 9.6 mm yr⁻¹, is a model parameter, not the headline: no well stands at d = 0, where the two fitted forms disagree most (41.3 mm yr⁻¹ there, against 2.8 at 150 m).
-   **The inland reach:** 478 ± 118 m for the linear-capped strip, against a 141 ± 30 m decay length for the exponential; the record does not separate them firmly. AIC favours the linear-capped form (ΔAIC = +3.4, exponential minus linear-capped), kept as the steady-state solution for a strip aquifer of fixed reach (about 500 m).
-   **No single well dominates:** withholding CEH18, 302 m from the shore, moves δ₀ by −6.3 mm yr⁻¹, 1.1 times the next-largest shift (CEH3, 176 m); the largest shift in the 150 m rate is 2.7 mm yr⁻¹ (CEH3); each well withheld in turn over the 61-well panel (25_16_delta0_leave_one_out.csv).
-   **The uncertainties are on the well basis**, estimated from those refits, because successive months at one well are not independent; the fitted monthly standard errors stay in 25_01_panel_fit_parameters.csv as nominal precision only. On this basis δ₀ is more than three standard errors from zero, and the leverage of CEH18 and CEH3 lies inside the error, a property of a network with few wells inside 300 m.
-   **The far-field constant** c_far is 5.3 ± 0.6 mm yr⁻¹ (well basis); it is not a climate rate and is not quoted as one (Section 4.10.3).
-   **Robustness:** the forest-free fit is itself the forest-exclusion test; the full-network and C3o-only fits move no parameter beyond sampling error.

**By group, the coastal gradient matters only at C3o; elsewhere its term is zero or rounds to zero** (Table 45; Figure 63). The coastal term is computed at each well\'s own distance and averaged over the group, so a group that straddles the reach carries the share of its wells inside it.

-   **C1 Lake Edge and C2 Dune:** no well inside the reach, so no coastal term.
-   **C3o:** its mean distance (489 m) is just beyond the 478 m reach, but 7 of its 13 wells are inside it, and it carries −7.2 mm yr⁻¹: since 2010 larger than its whole observed decline (148 % of its balanced decline; 134--159 % across delete-one-well refits, which move δ₀ and the reach together), with other terms of similar size offsetting it. Unexplained: −8.1 mm yr⁻¹.
-   **C4 Main Forest:** 0 of its 4 wells is inside the reach, and its coastal term rounds to 0 % of its trend; its balanced trend since 2010 is a rise of 21.9 mm yr⁻¹, on four wells of unequal record length, which the record does not resolve.
-   **C3f: not estimable.** Only one of its wells (NW9) is in the forest-free panel, fewer than the three the decomposition needs (Script 25), so no coastal share is given for it.
-   **What is left over** (since 2010, the balanced observed trend less the modelled coastal gradient): C1 −7.3 mm yr⁻¹, C2 +2.1, C3o +2.3, across six, twenty-one and thirteen wells on different substrates and at different distances from the sea: a mean of −0.9 mm yr⁻¹. Outside the coastal reach, only the lake edge still declines once the 2009--10 fall is excluded.
-   **That residual\'s rate is not resolved:** the groups share the same year-to-year weather, so their errors are common-mode; −0.9 lies inside the ±28.5 mm yr⁻¹ minimum detectable rate; the independent site-mean trend over 2005--2025, a window including the 2009--10 fall, is −13.0 mm yr⁻¹ (Section 5.7.5). The mean is carried forward as the unexplained residual decline, applied uniformly by assumption: a central estimate, not a climate rate.
-   **The climate and far-field terms:** the panel\'s climate term is +5.2 mm yr⁻¹, acting against the decline, and the far-field offset 5.3 mm yr⁻¹; together they make +10.4 mm yr⁻¹. The offset depends on the years fitted (Section 4.10.3), so neither is read as a rate of the site.

  -------------------------- ---- -------- ------- -------- ------- --------
  C1 (Lake Edge)             6    1991 m   −7.27   +10.43   0.00    −17.70
  C2 (Dune)                  21   1551 m   2.11    +10.43   0.00    −8.32
  C3o (Western Dune, open)   13   489 m    −4.90   +10.43   −7.23   −8.10
  C4 (Main Forest)           4    889 m    21.92   +10.43   0.00    11.49
  -------------------------- ---- -------- ------- -------- ------- --------

**Table : **Per-cluster decomposition of the observed summer-minimum decline under the forest-free linear-capped panel regression. The observed column is the balanced basis --- the slope of the annual cross-well mean of the per-well summer minima --- and not the cluster-centroid slope, because a mean taken over per-well fits reports the composition of record lengths as though it were a rate. The climate + far-field column is the identified sum of the trend contribution of the panel\'s climate term and its fitted constant, which trade off against one another and are not separately identified. The coastal term is the mean over the cluster's wells of δ₀ · max(0, 1 − dᵢ/L_cg), each evaluated at the well's own perpendicular distance dᵢ to the eroding Caernarfon Bay shoreline, so a cluster that straddles the reach carries the share of its wells inside it; the distance column is the cluster\'s mean, given for orientation. Unexplained is the balanced basis minus the modelled total. All slopes in mm yr⁻¹. Negative = declining water table. The modelled total lies above the observed trend at C1, C2 and C3o, by 8 to 18 mm yr⁻¹; at C4, where the balanced trend is a rise, a rise is left unexplained. Wells within the fitted reach: none at C1 or C2, 7 of 13 at C3o and 0 of 4 at C4. C3f has no row: only one of its wells (NW9) is in the panel, fewer than the three the decomposition needs. (Source: 25_03_cluster_partition.csv).

![**Figure :** Network-scale coastal-retreat gradient. (a) Per-well summer-minimum slope (mm yr⁻¹, error bars = ±1 SE) plotted against perpendicular distance to the Caernarfon Bay High Water Mark, with three linear-with-cutoff fits overlaid: full-network panel (black), forest-free panel after dropping the wells under canopy (green, headline), and C3-only with climate background held to the forest-free value (red, dashed), and a fourth, exponential, forest-free fit (purple, dotted) as a comparator --- the boxed ΔAIC is the exponential form\'s AIC less the linear-with-cutoff form\'s on the same panel (positive favours the linear-with-cutoff form, as it does on all three panels). The three linear-with-cutoff fits are statistically indistinguishable on δ_0 and L_cg. The Western Dune\'s open wells (C3o, red) sit closest to the coast; C1 and C2 lie wholly beyond the fitted reach L_cg ≈ 478 m; seven of the eighteen plotted C3o wells lie inside it, as does one of the two C3f wells (NW9), and none of the four C4 wells does. (b) The observed summer-minimum slope of each cluster at the four-cluster level, the Western Dune as C3 (dark bar, balanced annual mean; clusters ordered coastal to inland) beside its decomposition under the forest-free fit: the coastal-retreat gradient term at the cluster\'s wells, each at its own distance to the coast, averaged (orange), the climate and far-field term (blue --- their sum is identified, the parts are not; Section 4.10.3) and the unexplained remainder (grey). Positive terms stack upward from zero and negative terms downward, so each is drawn at its own size; the black tick is the modelled total, their algebraic sum. (Source: 25_05_fit_diagnostic.jpg)](Pictures/1000000000000755000002E743935BBF.jpg "fig:"){width="6.2217in" height="2.4591in"}**

### **What the fit cannot resolve: the far-field level**

The decay model carries a third parameter, the constant c_far, to which the profile decays inland. On the committed fit it is +5.28 mm yr⁻¹ (SE 0.59, well basis; 95 % CI 4.1 to 6.4), clearly different from zero, against 1.82 on the whole-record fit. That value should not be read as a measurement of the site-wide background rate, and the reason is worth setting out, because it is the same limitation Section 5.7.5 reaches from a different direction.

The constant is separately identified but not stably estimated. Within any one fitting window it is cleanly separable from the climate covariate the panel uses to absorb spatially uniform climate forcing, the water balance with an 8-month memory: its variance inflation factor against that covariate is 1.00 after within-well and month demeaning. (A sum of the raw water balance that never fades would be almost a straight line in time, with a variance inflation of about 153 before the fixed effects are removed.) What moves the constant is the choice of window. Holding the well set (61 wells, 60 from August 2011) and the end of the fit fixed and advancing only the first month of the fit, the constant runs from 1.82 to +14.91 mm yr⁻¹ while the coast-edge amplitude stays negative throughout, but the reach falls from about 900 m to about 500 m once the window starts after April 2008 (431 to 898 m across the sweep). The instability is not sampling error: across fixed-length rolling windows the constant\'s standard deviation is six to sixteen times its own within-window standard error.

The climate covariate does not take up what the constant gives away. Sliding a window of constant length along the record, the constant and the covariate\'s trend contribution correlate at 0.15 to 0.61 depending on window length, so the two do not compensate, and their sum is no better determined than either part. The spread of both narrows as the window lengthens (Figure 64) --- at eighteen years the constant settles to −0.48 mm yr⁻¹ with a standard deviation of 2.62, against 13.03 at ten years.

No far-field rate is therefore quoted anywhere in this work, and the site-wide component of the decline is treated under the recharge-efficiency and seasonal-redistribution account of Section 5 rather than here.

Over the well record potential evapotranspiration at RAF Valley rises by 1.96 mm yr⁻¹ (t = 2.67). That short-window figure should be read against the long record rather than as a secular rate: PET rises by 0.32 mm yr⁻¹ over 1931--2025 (t = 4.51) and by 0.59 over 1960--2025 (t = 5.03), so the trend is real, of long standing, and steepening. It is also the only climate term at this site that separates from zero, and the reason is variability rather than magnitude --- PET varies by about 3% about its mean where winter rainfall varies by about 19%, so PET\'s rise over the well record is close to two standard deviations of its own year-to-year scatter while winter rainfall\'s is under one. The winter trend is the larger of the two in millimetres and the smaller relative to its own noise.

What does not change is the balance. The summer (June--September) water balance trends at −3.91 mm yr⁻¹ and the winter (October--March) balance at +3.34 mm yr⁻¹. Neither is individually distinguishable from zero (t = −1.03 and +0.64), and neither is claimed to be; what matters is that they are of opposite sign and comparable size, so that their sum --- which is what an annual term sees --- is +0.23 mm yr⁻¹ with t = 0.05, which is flat. The far-field constant is fitted against a covariate built from that annual balance (Section 5.7.7).

The rolling-window output should not be read as a climate history. A ten-year water-balance trend at this site is dominated by which extreme years fall inside the window, and the constant inherits that window sensitivity, which is why it is not quoted and why it settles only at window lengths long enough that no single year can dominate.

![**Figure : **Fixed-length rolling-window sensitivity of the cross-shore decay fit. One panel per window length; within a panel the window length is constant and the whole window slides along the record, so the span of midpoints each panel admits is fixed by arithmetic --- a 21-year record allows only three years of slide at an 18-year length. Lines break where fits were rejected for sitting on a parameter bound or returning a reach beyond the panel\'s own wells; rejected fits are drawn as open markers rather than dropped. The far-field constant and the climate term do not offset each other as the window moves, and their spread narrows as the window lengthens. Source: 25_13_rolling_window.png.](Pictures/100000010000074700000B14472513ED.png "fig:"){width="4.3307in" height="6.6138in"}

### **Independent transect estimate of the coastal drawdown rate**

The δ₀ of the panel regression above is cross-checked directly, and without a model, along a single coast-to-inland transect. Taking MAM spring means from the most coastal well (CEH22, at the dune toe) and an inland anchor beyond the fitted reach L_cg (NW4, ≈1.5 km inland), the coast-minus-inland head difference deepens progressively across 2010--2023 at −27.8 mm yr⁻¹ (95 % CI −36.1 to −19.3; n = 14; AR(1)-corrected; Figure 65) --- within error of the network-scale δ₀ of −33.2 mm yr⁻¹, from an entirely independent construction, and robust to any single year (leave-one-out slopes −32.2 to −25.5 mm yr⁻¹). The divergence is shared between its two ends: CEH22 falls at −14.6 mm yr⁻¹ in absolute terms while the inland anchor rises at +13.2 mm yr⁻¹ over the same springs, so the growing gradient combines the interior refilling through the wet springs of the window with the coast dropping. The observed offset trends downward (anchor-referenced coastal-end ordering Spearman ρ = −0.79, against −0.21 for the raw levels), and spring climate water balance does not trend over the window; what the growing offset distinguishes is set out in Section 5.7.3. The estimate remains a single coast-to-inland line whose rate rests on two wells (CEH22 and NW4) over a window opening after drawdown was already underway, so it distinguishes a growing (erosion-like) gradient from a static one rather than resolving erosion from a time-varying substrate effect (Section 5.7.3).

![**Figure :** Independent, model-free estimate of the coastal drawdown rate. The coast-minus-inland MAM head difference (CEH22 at the dune toe minus the inland anchor NW4, ≈1.5 km inland and beyond the fitted reach L_cg) plotted per year over 2010--2023, with the AR(1)-corrected trend (red) and its bootstrap 95% confidence band. The difference deepens at −27.8 mm yr⁻¹ (95% CI −36.1 to −19.3; n = 14), within error of the network-scale δ₀ of −33.2 mm yr⁻¹ from the independent gradient regression (grey annotation). A progressively deepening difference is consistent with a retreating coastal boundary; a static substrate geometry would hold it constant. (Source: 38_coast_inland_difference.jpg.)](Pictures/1000000000000748000004847A01B1CA.jpg "fig:"){width="6.2217in" height="3.8457in"}

### Coastal-Margin Processes and the Easting Gradient

The forest drawdown propagation map (Figure 69) raises a natural comparison: how does the spatial reach of canopy-driven drawdown compare with the coastal-margin processes acting on the same aquifer? Two such processes operate at the western boundary, and because they act in opposing directions, neither can be assessed in isolation. Shoreline retreat lowers the ground surface relative to the water table, raising the displacement head and enhancing seaward drainage --- the same mechanism, in reverse sign of intent, as the dune scraping of Section 4.5. Sea-level rise acts oppositely, raising the water table at the coastal boundary. Mapped as companion fields on the same hillshade base as the forest drawdown figure, constructed as set out in Section 3.8.2, these processes are shown in Figure 66 (erosion drawdown from a single shoreline-retreat event), Figure 67 (the sea-level-rise head response as a finite-window transient), and their cell-by-cell difference in Figure 68.

The net map (Figure 68) shows that the two processes do not cancel but partition spatially. An erosion-dominated band, reaching about 478 m inland to the fitted reach, lies along the dune-toe margin, coincident with the western C3f and western C3o wells; this is flanked by a sea-level-rise--dominated rise at the immediate shore and near-neutral conditions across the dune interior. Over a matched five-year window the erosion contribution is the larger (an edge drawdown of 128 mm from a single retreat event, against a sea-level-rise gain of at most +20 mm), so the western-margin signal is the residual of two opposing processes in which erosion dominates everywhere but the immediate shore.

The drift term carried in the clearfell BACI analysis (Section 4.6.3) is easting × time, so it absorbs a west-to-east deepening of this kind; it carries the net divergence and does not decompose it into its constituent processes (Section 5.5).

These three figures are illustrative constructions on the eroding Caernarfon Bay shore only; they combine a single storm-magnitude retreat event with gradual sea-level rise, and depend on assumed retreat-rate, hydraulic-diffusivity, datum, and window parameters. They illustrate the relative spatial reach of the two processes, not a deterministic forecast or a closed water balance.

![**Figure :** Coastal-erosion drawdown at the western dune margin, Newborough Warren, on the DEM hillshade base. The field shows the water-table drawdown produced by a single shoreline-retreat event, decaying inland from the dune-toe front (the DEM mean-waterline contour offset 100 m landward) following the forest-free linear-capped coastal-retreat gradient fitted in Section 4.10.2. Edge magnitude is set by a single retreat event, the 8.9 m median shore-normal displacement measured across the 2019--20 winter, which included Storm Brendan (Script 40); δ₀ and the characteristic length L_cg are read live from the Script 25 fit. The field is clipped to the study-area outline and references the eroding Caernarfon Bay (south-western) shore only. (Source: 20_coastal_erosion.png).](Pictures/100000010000074F000004F9140F8F25.png "fig:"){width="6.0472in" height="4.1146in"}**

![**Figure :** Sea-level-rise head response at the western dune margin, on the same hillshade base and clip as Figure 66. The field shows the water-table rise produced by gradual sea-level rise over a five-year window, modelled as a boundary perturbation diffusing inland, Δh(d) = ΔSLR · erfc(d / (2√(Dt))), with hydraulic diffusivity D = Kb/Sₐ (K and b from literature; Sₐ the C3-cluster median from the water-table-fluctuation analysis, Section 3.7.3). The boundary is referenced to mean sea level (0 m AOD), distinct from the dune-toe front of the erosion field. (Source: 20_slr_response.png).](Pictures/100000010000074F00000507FBF0B527.png "fig:"){width="6.2217in" height="4.2799in"}**

![**Figure : **Net coastal-margin change at the western dune margin: the cell-by-cell difference between the sea-level-rise head gain (Figure 67) and the erosion drawdown (Figure 66) over a matched five-year window, on a diverging scale with the zero contour emphasized. The two processes partition spatially rather than cancelling: an erosion-dominated band (net deepening, reaching about 478 m inland) along the dune-toe margin, coincident with the western C3f and C3o wells, flanked by a sea-level-rise--dominated rise at the immediate shore and near-neutral conditions across the dune interior. This spatial partition provides a possible physical interpretation of the drift absorbed by the drift term in the clearfell BACI analysis (Section 4.6.3). The figure is an illustrative construction on the Caernarfon Bay shore only, combining an episodic retreat event with gradual sea-level rise under assumed retreat-rate, diffusivity, datum, and window parameters; it depicts relative spatial reach, not a deterministic forecast or a closed water balance. (Source: Script 20 output 20_coastal_net_effect.png).](Pictures/100000010000074E000004E4E089BF4E.png "fig:"){width="6.2217in" height="4.1267in"}**

### **Episodicity, retreat rates and sea-level counteraction**

The gradient fitted above is a rate averaged over twenty-one years, and the process producing it is not steady. Shoreline retreat at this frontage is episodic: the operative constant in the spatial construction is the median retreat of the 2019--20 storm winter, 8.9 m, against the measured 2006--2026 retreat rate E_c = 2.32 m yr⁻¹ (Script 40; Section 3.8.2). Whether the hydraulic boundary has been displaced further than the dune toe over the study window --- the two are not obliged to move together --- is not resolved by this record: the per-driver scale-factor regression returns a coastal scale factor indistinguishable from unity in every window examined, and in the pre-intervention window not distinguishable from zero either (−2.68 \[−6.75, 1.40\], 2006--2012; Section 4.12.1).

Nor is the retreat uniform along the frontage. Pye and Blott (2024) record a north-positive to south-negative gradient, with progradation in the north and chronic retreat concentrated at the southern Twyni Penrhos frontage. A single δ₀ fitted across the network is therefore a frontage average, and the wells nearest the most active section of shoreline are not necessarily those with the smallest d.

Acting against retreat is sea-level rise, which raises the head at the seaward boundary rather than lowering the ground beside it. The two are opposite in sign and differ in inland reach, which is why the fields above partition spatially rather than cancelling: an erosion-dominated band from the dune toe, flanked by a sea-level-rise-dominated rise at the immediate shore.

None of this changes the fitted profile. It bounds how it should be read: as a frontage-averaged, time-averaged rate, whose local and episodic realization the monitoring network is not designed to resolve.

## Management influence on the water table

The spatial reach of forest management perturbations is shown directly by the drawdown propagation analysis (Figure 69), which models the steady-state head perturbation from forest canopy interception as an exponential decay with flow-weighted cost-distance from the forest boundary (λ ≈ 200 m). Estimated drawdown exceeds 50 mm out to about 215 m of flow-weighted cost-distance from the forest edge, decays to 19 mm at CEH23 and 5 mm at CEH6, and is negligible (≤2 mm) at the eastern dune and lake-edge wells CEH24, CEH10 and CEH11. These are steady-state values; the timescale to reach equilibrium is governed by the fitted-level model's drainage decay half-life values mapped in Figure 57, ranging from months in the eastern dune (t½ approximately 1--4 months) to years in the forest interior (C4 mean t½ approximately 36 months)* *(Section 5.4.3). Forest management perturbations are therefore concentrated in the forest zone and its margins and decline steeply eastwards across the six eastern wells of the lake-edge cluster, from 65 mm at CEH27 nearest the forest to 5 mm at CEH6 furthest east (CEH26 36 mm, CEH23 19 mm, CEH25 8 mm and CEH5 7 mm). The seventh lake-edge well, CEH11, lies 1.7--2.0 km south of that group rather than further east, 1600 m from the forest, and carries 0.1 mm --- the smallest modelled drawdown in the cluster.

![**Figure : **Forest drawdown propagation across the Newborough Warren dune aquifer, showing the estimated steady-state head perturbation (mm) attributable to Corsican pine canopy interception. Drawdown at each well is modelled as an exponential decay with flow-weighted cost-distance from the forest boundary, using a characteristic length scale λ ≈ 196 m. The background is the DEM hillshade; the coloured bands are the modelled drawdown (mm) by flow-weighted cost-distance from the forest edge, with the forest boundary, the clearfell zone, paths and Llyn Rhos-Ddu overlaid. Labelled wells show estimated drawdown in parentheses: the signal exceeds 50 mm out to about 215 m of flow-weighted cost-distance from the forest edge (CEH27: 65 mm, CEH26: 36 mm), falls to 28 mm at D15, 19 mm at CEH23 and 5 mm at CEH6, and is ≤2 mm at CEH24, CEH10 and CEH11. With a 150 mm forest-edge deficit decaying at λ ≈ 196 m, the 50 mm contour lies at roughly 215 m of cost-distance from the forest boundary and the 10 mm contour at roughly 530 m. Forest management perturbations are concentrated in the forest zone and its margins and decline steeply eastwards across the six eastern C1 Lake Edge wells, from 65 mm at CEH27 to 5 mm at CEH6; the seventh, CEH11, lies 1.7--2.0 km south of that group rather than further east, 1600 m from the forest, and carries 0.1 mm. Well markers coloured by cluster. LiDAR data: © NRW & OS; see Section 11 for full attribution. (Source: 20_drawdown_propagation_nohead.png).](Pictures/100000010000074F000004F93DEE7E83.png "fig:"){width="6.2217in" height="4.2335in"}****

The dune scraping of Section 4.5 can be placed on the same spatial footing as the forest and coastal fields. Figure 70 renders the April 2015 CEH36 scrape as a steady-state drain, with edge magnitude anchored to the measured CEH36 response (128 mm) and the same leaky-aquifer decay length as the forest field (λ ≈ 200 m). On this anchoring the unsurveyed excavation depth is recovered as an inferred ≈ 0.31 m. Modelled drawdown exceeds 50 mm out to about 180 m from the CEH36 excavation on its own and about 420 m where the fields of all the mapped cuts combine, falling to 10 mm at about 490 m and 710 m respectively. As with the forest field these are steady-state values: the equilibration time at these distances is years to decades (Section 5.4.3), which is why the uphill propagation is not resolved as a distance-decay signal within the 31-month BACI window (Section 4.5).

![**Figure :** Dune-scrape drawdown across all eight mapped cuts, Newborough Warren (Feb 2013, Apr 2015, Oct 2023), on the DEM hillshade base. All cuts are treated as permanent co-active features; the displayed field is the long-term equilibrium superposition Σᵢ H₀,ᵢ · \[exp(−dᵢ/λ) − exp(−dᵢ′/λ)\] where dᵢ is Euclidean distance to cut i\'s footprint, dᵢ′ is distance to its mirror image reflected across the OS High Water Mark coastline (method of images; enforces zero drawdown at the fixed-head sea boundary), and λ≈196 m is the leaky-aquifer decay length (live C3o Sₐ and β₃; K=6 m d−1, Betson & Bristow 2002; b=6.5 m). Edge magnitude H_0,i is the measured BACI response for three monitored cuts (CEH36 +128 mm, CEH21 +81 mm, CEH18 +6 mm; Section 4.5) and assumed equal to the CEH36 value for the five cuts with no record from before they were cut. Scrape interiors are masked --- each cut slack rises (Section 5.4.1) --- so the field shown is the surrounding drawdown, the dipole counterpart of the slack rise. The modelled drawdown reach is not independently resolved: across the ten uphill wells the BACI-corrected change in β₃ shows no decay with distance (r = 0.03, p = 0.93; Script 09b), and its sign within 575 m depends on the model form. Steady-state construction; equilibration over years to decades (Section 5.4.3). Clipped to the study-area outline; well markers coloured by cluster. (Source: 20_scrape_drawdown_nohead.png).](Pictures/10000001000008D200000512689F7357.png "fig:"){width="6.0827in" height="3.4965in"}

## Combined Driver Assessment and Observed Network Change

Figure 71 combines the two non-felling drawdown drivers acting on the clearfell compartment --- the February 2013 and April 2015 scrapes and a Storm-Brendan-scale retreat event --- as a single head-loss field on the pre-fell baseline. The combined drawdown reaches ≈ 290 mm between the 2013 cuts and tapers through the clearfell compartment, with the coastal-erosion term adding a south-western band; the felling step estimated by the BACI ANCOVA (Section 4.6) is the residual once both are accounted for. This is a spatial form of the west-to-east divergence that the drift term of Section 4.6.3 absorbs: the term absorbs the net divergence that this figure decomposes into the scrape drain and the coastal retreat.

![**Figure : **Combined drawdown imposed on the clearfell pre-fell baseline (Oct 2017): the cell-by-cell sum of the Feb 2013 and Apr 2015 dune-scrape cuts (five cuts; H₀ measured at CEH36 +128 mm, assumed = CEH36 for the four cuts with no pre-cut record; Oct 2023 cuts excluded --- they postdate the clearfell by six years) and a single Storm-Brendan-scale coastal-retreat event (Figure 66), both head losses, on the shared sequential drawdown scale. The scrape component uses leaky-aquifer superposition with method-of-images coastal boundary correction (see Figure 70); the coastal-retreat component is illustrative at the Storm Brendan scale. Sea-level rise is excluded; the field is the spatial footprint of the two non-felling drivers the clearfell BACI must separate from the felling signal (Sections 4.6, 5.5), not a coastal mass balance. A first-order superposition, not a closed water-balance solution. Clipped to the study-area outline; well markers coloured by cluster. (Source: 20_clearfell_baseline_drawdown.png).](Pictures/1000000100000771000005127225B69E.png "fig:"){width="6.2217in" height="4.2083in"}

Four further spatial figures are derived from the framework developed in Sections 4.10.5 and 4.11: a measured clearfell step-change map (Figure 72), a parametric net state map superimposing all five active drivers (Figure 73), a modelled 2005--2025 driver-change map (Figure 74) and an empirical MSL5 change map comparing the pre-clearfell and current MSL5 windows (Figure 75). Methods for all four are in Section 3.8.1; interpretation of the comparison between Figures 72 and 73 is in Section 5.7.5.

Measured clearfell spatial response

The clearfell step-change map (Figure 72) shows the difference in mean water-table level between the pre-felling scraping era and the post-felling era at each well (*fell_step_cc*, Script 10b; positive = shallower after felling). The map shows a broadly positive response across the open dune interior (+25 to +100 mm), with the largest gains at the C4 Forest Control wells immediately adjacent to the felled compartment. A zone of −25 to −100 mm appears along the south-western coastal margin at the C3f (Western Dune, forest) and southern C3o wells. The coastal-margin zone coincides with the coastal-retreat gradient of Section 4.10.2 and with the Coastal Control tier of Section 4.6.4; the positive zone coincides with the C4 and immediately adjacent C3o interior. As in Section 4.6.5, the map shows no distance-decay from the felled compartment and resolves no spatial felling footprint; the felled-well signal is the winter rise at WMC3 (+65 mm over October--March, p = 0.139; Section 4.6.3), and the map is read in Section 5.7.5.

![](Pictures/10000001000006F40000068206437F48.png){width="6.2217in" height="4.1047in"}**Figure : **Clearfell step-change map --- climate-corrected mean water-table shift, pre-felling (scraping era) versus post-felling, at each well. Derived from column fell_step_cc (Script 10b; Section 3.5.4). The same per-well values as Figure 36, re-rendered on the driver-group common scale for band-for-band comparison. Positive values (blue) = shallower after felling. Wells excluded where the post-felling record is too short to estimate a stable era mean (\<6 post-felling monthly observations); n = 71 wells retained. Both interpolated surface (piecewise-linear Delaunay interpolation, no distance weighting or smoothing) and well markers use the same discrete diverging colourmap. Forest boundary (green dashed), clearfell zone (orange dash-dot). Generated by 20_spatial_figures.py (Source: 20_clearfell_gain.png).

Parametric net state map

Figure 73 (method: Section 3.8.1) superimposes all five annual-mean driver fields on the site grid. The forest interior carries a large net loss (−30 to over −150 mm) where the standing canopy drawdown dominates. A small net-gain zone sits over the felled compartment where the clearfell interception recovery locally exceeds the surrounding forest loss. The open dune is near-neutral: neither the erosion drawdown nor the SLR head gain reaches the eastern dune interior at meaningful magnitude. Along the southern shoreline, a narrow net-gain band reflects SLR marginally exceeding the Storm Brendan erosion drawdown at the immediate dune toe.

![](Pictures/10000001000007FC00000682764275A4.png){width="6.2217in" height="5.0342in"}**Figure : **Net water-table state --- parametric combination of five simultaneous annual-mean drivers: forest canopy drawdown (H₀ = 150 mm, λ ≈ 196 m), clearfell gain (same H₀, λ), dune-scrape contribution (all eight cuts; H₀ measured at CEH36 +128 mm, CEH21 +81 mm, CEH18 +6 mm; others assumed = CEH36; leaky-aquifer superposition with method-of-images coastal correction; scrape footprints contribute +H₀ rise, surrounding area contributes drawdown), coastal erosion (h₀ = 128 mm), SLR (+20 mm over 5 yr). Net = SLR gain + clearfell gain + scrape rise − forest loss − erosion loss − scrape drawdown. Symmetric ±150 mm diverging scale; bold zero contour. First-order superposition of annual-mean fields; not a closed water balance (caveats: Section 4.10.5). (Source: 20_net_state_map.png).

The 2005→2025 driver-change map

The 2005→2025 driver-change map (Figure 74) re-bases the parametric net-state construction to the study record, differencing each modelled driver field between its 2005 and 2025 states so that the map shows what the drivers imply should have changed over the monitoring window rather than the accumulated state since the forest was planted. Because the standing pine canopy is at equilibrium at both endpoints, its drawdown cancels in the difference and the mature forest interior returns to near zero --- the check that the map is an epoch difference and not a re-drawing of Figure 73. Five fields change over the window and are summed: the clearfell gain, plotted at the upper end of the step's range (+57 mm; Section 4.6.3), a trial the record leaves inconclusive; the dune-scrape response, with all cuts within the window contributing; the chronic coastal drawdown accumulated over the window; sea-level-rise head gain (+20 mm, on its five-year horizon); and a broadleaf-restock field new to this map. The broadleaf-restock block, felled in 1993 and restocked in 1995, was already near closed canopy at the 2005 baseline and reaches full canopy by 2025; only the increment of interception deficit that develops over 2005→2025 enters the map, computed on the same exponential-decay construction as the forest field but scaled by the broadleaf interception fraction (0.15 for broadleaf, Komatsu et al., 2011; 0.24 for pine, Freeman, 2008) and by the canopy-establishment increment, giving of order 56 mm of added drawdown at source. It appears as a drawdown patch of the opposite sign to the clearfell gain --- the atmospheric-draw signature of a canopy returning where the clearfell removed one. The coastal-retreat field is the chronic drawdown accumulated over the twenty-year window at the observed coast-edge decline rate (from the live Script 25 forest-free fit, δ₀ = 33.2 mm yr⁻¹), giving 20 × δ₀ ≈ 664 mm at the dune toe and decaying to zero at the reach L_cg ≈ 480 m --- much the strongest of the five fields at the western coastal margin, and independent of the measured shoreline-retreat rate because it is built from δ₀ alone. A five-year companion map (Script 20, 20_driver_change_2005_2025.png) carries the coastal field at 5 × δ₀ ≈ 166 mm, the horizon of the sea-level-rise field, for a legible comparison of the management drivers. As a first-order superposition of single-mechanism fields the map is illustrative and not a closed water balance; the broadleaf and coastal fields in particular are modelled quantities the dipwell record cannot fully resolve, and are presented as indicative. The map is the modelled companion to the observed climate-removed trend map (Figure 77, Section 3.8) over the same 2005→2025 window: the two are built from different data by different methods and are expected to agree in broad direction rather than in detail, so their agreement where it occurs supports the attribution and their divergence flags a driver the model does not capture.

![**Figure :** Modelled water-table change across Newborough Warren, 2005--2025 --- full-window (20-year) coastal horizon, logarithmic scale. The companion to the five-year driver-change map, showing the same modelled drivers but with the coastal field accumulated over the full study window. The map is the epoch difference of the modelled driver fields (2025 minus 2005): the standing pine canopy cancels between the epochs, so the forest interior shows only the coastal drawdown and the broadleaf increment, not the standing-forest drawdown. The drivers that change over the window are the December 2017 clearfell (interception deficit removed → head gain, plotted at the upper end of the inconclusive step range, +57 mm), the broadleaf restock (canopy interception added → head loss, an indicative +56 mm increment as the block approached closed canopy), the 2013, 2015 and 2023 dune scrapes (slack rises with surrounding drawdown cones), sea-level rise (+20 mm), and the coastal chronic decline. The coastal field here is the full-window accumulation of the fitted coast-edge trend (20 × δ₀ ≈ 664 mm at the dune toe, decaying to zero at the reach L_cg ≈ 480 m); the five-year companion instead shows the near-term chronic value (≈ 166 mm) for a legible comparison of the management drivers. Because the coastal drawdown (of order several hundred millimetres) is far larger than the management effects (of order one hundred millimetres), the colour scale is logarithmic so both read on one map: deep red marks the strongest coastal drying at the toe, fading through amber to white where change is negligible, and blue marks head gain. The fields are combined by linear superposition; where they overlap the map shows their sum, which is a first-order upper bound and may over-state the true combined drawdown. The map is a modelled prediction surface --- at each well it predicts a 2005--2025 change that can be tested against the observed record (a per-well validation is reported separately); the coastal and broadleaf fields are the least record-constrained and are flagged as modelled. Inland propagation of the coastal signal toward the reach is diffusive and develops over years to decades; the magnitudes shown are the accumulated end-of-window values, not the present-day resolved field. (Source: 20_driver_change_20yr.png)](Pictures/100000010000070D0000058BC19742D0.png "fig:"){width="6.2217in" height="4.8912in"}**

[]{#anchor-40}**Observed network change **

Figure 75 presents the conventional two-window reading of observed network change \-\-- checked on its own terms (Section 5.7.5) but, as set out below, limited in what a two-window difference can establish about absolute change.

The MSL5 change map (Figure 75; method: Section 3.8.1) compares window end 2017 (springs 2013--2017, pre-clearfell, network mean −467 mm below ground) with window end 2023 (springs 2019--2023, network mean −572 mm). The raw 2023-minus-2017 difference exceeds the ±25 mm display threshold at 58 of 59 wells, every one of them deepening; no well shallows. Set against the five-year window standard error (75--181 mm by cluster, above), no single well\'s difference is resolved; it is the coherence of sign across the network that carries the signal. The map shows a broadly deeper aquifer in the current window, the deepening intensifying from the eastern dune interior toward the forest and the western half of the site. Because the figure differences two five-year windows, every time-invariant driver cancels --- in particular the constant drawdown of the 60-year standing forest, which is present in both windows and contributes nothing to the difference --- so the surviving pattern reflects only drivers that progressed across the study period (Section 5.7.5).

Since 2010, how far a well fell between 2017 and 2023 does not predict its 2010--2026 summer-minimum trend (Section 4.10.2; Pearson r = 0.16, p = 0.285; Spearman ρ = 0.05, p = 0.759; n = 46). On the 2005--2026 slopes the two agreed (r = 0.43, p = 0.003), but the 2009--10 fall drove that agreement. The record does not separate a secular coastal decline from that step; the cause of the step itself is argued in a companion paper (Hollingham, in preparation). The two metrics are independent: the slope is a per-well linear regression over 14 to 16 years (median 16) of annual April--September minima (hydrological-year indexed), the change a difference of two five-year means of the readings dated March--May.

The eastern C1/C2 dune wells deepen least (CEH25 −11, D10 −29, L7 −31 mm), CEH25 alone within the ±25 mm near-neutral band. The clearfell Impact well WMC3 (−90 mm) and the scrape well CEH36 (−97 mm) deepen broadly in line with the −105 mm site-wide mean, showing no intervention-specific departure from the surrounding network. The most strongly negative zone is the south-western coastal margin: CEH22 (−233 mm), CEH21 (−213 mm), CEH18 (−145 mm), and the C3f coastal members CEH19, CEH17, NW9 (−164 to −172 mm). These wells lie nearest the eroding coast (Section 4.10.2).

The C4 Forest Control wells deepen by −138 mm (cluster mean), more than the −105 mm site-wide average. These are unfelled controls, and the map applies no climate correction; the excess is read in Section 5.7.5 against the climate-response envelope of Figure 78.

The interannual standard deviation of annual spring level differs widely across the network, from about 167 mm at C1 to 404 mm at C4 (Section 4.8.4). Under the fitted-level model, controlling for β₂, this standard deviation correlates with the drainage recession time at partial rank r = +0.72 (p \< 0.0001); controlling for the recession time, its association with β₂ is not significant (partial r = +0.22, p = 0.08). The two parameters are themselves correlated across wells (Spearman −0.47). Across the 65 wells with at least twelve valid spring years, the lag-1 autocorrelation of annual spring level is approximately zero at every cluster, with cluster means between −0.12 and +0.01, against an expectation, from the fitted-level model's drainage coefficient, fitted on the comparison window, of 0.01 at C1 to 0.31 at C3o (median 0.14 across wells; C4\'s coefficient is not identified). The observed autocorrelation is uncorrelated with the recession time (Spearman +0.13, p = 0.31), and the site-mean spring series over 20 years gives −0.03.

These results are robust within the two-window method: the spring-gap and independent-metric checks of Section 5.7.5 indicate the 2017→2023 deepening is not an artefact of window length or spring-record gaps. Their limitation is comparative rather than internal. Because the amplitude of interannual variation differs so widely across the network, the absolute magnitude of a two-window difference --- and at some wells its sign --- depends on which two windows are compared, even between windows matched for antecedent rainfall; the matched-window sensitivity analysis of Section 5.7.5 yields site-mean changes spanning −0.16 to +0.23 m and changing sign across all admissible window pairs (17 of 55 falling, 38 rising) --- the −105 mm comparison being one interior point and the wet-2024 windows the +0.23 m extreme --- which is why absolute site-wide change is not rested on this two-window method (Script 34). The −105 mm site-wide figure is therefore specific to the 2017/2023 comparison, not a robust estimate of secular change. The two figures that follow remove this dependence: Figure 76 maps the differential movement with the common climate signal removed, and Figure 78 the climate-response envelope --- the latter quantifying directly the forested clusters' climate response.

![**Figure :** Observed MSL5 change: window end 2017 (springs 2013--2017, pre-clearfell) vs window end 2023 (springs 2019--2023). Raw difference in mm (positive = shallower); no climate correction or common-mode normalization. Network mean −467 mm (2017) to −572 mm (2023), below ground. Changes \< ±25 mm (display threshold) not coloured; 58 of 59 wells exceed it and all deepen; the five-year window standard error is 75--181 mm by cluster (Section 4.8.4). n = 59 wells. IDW power 2.0, Gaussian σ = 50 m; well markers use same discrete banded colourmap as surface. Window end 2025 (springs 2021--2025) was examined but not adopted: it contains the two wettest springs of the record, and the resulting Forest Control excess is not separable from window composition (Section 5.7.5). The two C4 wells CEH13 and CEH14 are excluded separately, on a near-zero and a negative SSM drainage coefficient respectively, which makes their five-year window values unreliable. As a window-to-window difference, the map cancels time-invariant drivers --- including the standing-forest drawdown of Figure 69; the forested zone\'s appearance is a climate-response artefact, not a canopy signal (Section 4.12). (Source: 20_msl5_change_2017_2023.png).](Pictures/10000001000006F400000690973730B4.png "fig:"){width="6.0098in" height="4.3134in"}

[]{#anchor-41}Secular differential movement

Figure 76 shows the secular differential movement of the spring water table across Newborough Warren: with the common climate signal removed, the forest mound holds its position while the lake-edge and coastal margins decline relative to the site as a whole. The quantity mapped is, for each well, the linear trend through its spring anomaly --- the well's mean-spring level minus the site-mean spring level in the same year --- over 2011--2025. Subtracting the site mean each year removes the shared climate forcing that dominates the raw record, so what remains is the rate at which each well is gaining or losing ground against the rest of the Warren. Because it is built from a per-well trend rather than a two-window difference, the map is insensitive to the window-selection problem of Figure 75; it agrees closely with a two-window difference taken across the same 2011--2025 span, but not with the pre- and post-clearfell windows of Figure 75, whose fragility it therefore does not inherit.

The differential signal is spatially coherent but statistically uneven. Of the 74 wells mapped over 2011--2025, 13 reach individual significance under an AR(1)-corrected trend test cross-checked by a moving-block bootstrap; these are eight sinkers (CEH22, CEH21, CEH19, CEH17, CEH18, CEH4 and NW9 on the coastal margin, and CEH11 at the lake edge) and five risers in the western Western Dune (NW1, NW2, NW13 and WMC4 of C3o, and NW11 of C3f). The forest-interior rise is coherent across neighbouring wells but individually sub-significant --- each forest well is rising slowly against a noisy background --- and remains individually sub-significant over the longer 2005--2025 window, in which none of the 12 significant wells of 77 is a C4 well. None of the coastal C3f wells holds up in the same way: they decline against the site (−14.0 to −5.0 mm yr⁻¹, least at CEH16), so the inland C4 forest mound holds while the coastal C3f wells nearer the eroding coast decline with their open-dune neighbours (Section 5.7.5).

![**Figure :** Secular differential movement of the spring (March, April, May) water table, 2011--2025. For each well the map shows the linear trend (mm yr⁻¹) of its spring anomaly, defined as the well's mean-spring level minus the site-mean spring level in the same year, so that the common climate signal is removed and only movement relative to the site remains. Read as a management diagnostic, it shows the direction and rate at which the spring water table is moving across the site over the study period --- which areas are holding or gaining ground relative to the Warren as a whole, and which are losing it --- the differential complement to the site-wide drying trend. Solid markers are significant under an AR(1)-corrected trend test corroborated by a moving-block bootstrap; hollow markers are not individually significant. Cool (blue) colours hold up relative to the site, warm (red) colours sink. CEH13 and CEH14 (SSM outliers) and the Llyn Rhos-Ddu lake gauge are excluded. (Source: 32_differential_movement_2011_2025.png)](Pictures/100000010000064D000004D3E5D5C57C.png "fig:"){width="6.2217in" height="4.7637in"}

*****Absolute movement with the climate signal removed *****

Figure 76 measures each well against the network mean, and over a wet-spring-lifted window that referencing can invert the plain reading: a well that is holding steady while the site mean rises appears to decline, and a slow-draining well reads as rising while falling more slowly than the rest. Figure 77 removes that ambiguity by mapping the absolute secular trend at each well --- the shared climate signal taken out by regression against an external climatic-water-balance index, but with no re-referencing to the network mean, so red marks ground where the water table is falling once the weather is removed and blue where it is holding or rising. The construction and window are described in Section 3.8.1; the trend is fitted over 2005--2025, the longer window being primary here because the shorter window is dominated by wells whose records begin only after 2011.

The absolute map is more spatially specific than the differential one, although no well\'s trend reaches individual significance over 2005--2025 (none of the 30 mapped wells; Script 36), so its pattern rests on coherence across neighbouring wells. Once the weather is removed, much of the Warren is close to holding its position --- the lake-edge and dune clusters sit within about 1.5 mm per year of zero (cluster means C1 +0.3, C2 −1.5 mm yr⁻¹; C1 on two wells) and the main forest falls slowly (C4 −5.8 mm yr⁻¹) --- and the largest weather-independent losses are at the western and coastal margins. The coastal-forest cluster carries much the most negative trend (C3f ≈ −19.6 mm yr⁻¹), and the open Western Dune is also negative (C3o ≈ −13.7 mm yr⁻¹); the strongest individual driers are the western and coastal wells (NW9 −28.8, CEH3 −29.5, CEH4 −25.2 mm yr⁻¹). This is, in absolute terms, the coastal-margin decline that Figure 76 identifies as the fastest-losing part of the network: the forest interior is falling slowly, not recovering. Figure 76 answers which part of the Warren is gaining or losing ground against the rest and Figure 77 where the water table is rising or falling; the two agree on the coastal margin (Section 5.7.5).

![](Pictures/1000000100000633000004D393698DED.png){width="6.2217in" height="4.8417in"}**Figure :** Absolute climate-removed secular trend of the spring (March, April, May) water table, 2005--2025. For each well the spring level is regressed jointly on an external spring climatic-water-balance index (the climate record) and a linear time term, and the fitted time coefficient is the secular trend in mm yr⁻¹, with the climate signal removed but without re-referencing to the network mean. Blue = rising or holding; red = falling. Solid markers would mark individual significance (AR(1)-corrected, bootstrap cross-checked); none of the 30 mapped wells reaches it, so all are hollow. Wells lacking a genuine pre-window record are excluded (Section 3.8.1). The coastal and western margins carry the largest secular losses; the interior open dune is close to holding once the weather is removed, and the main forest falls slowly. (Source: 36_absolute_climate_trend_2005_2025.png.)

[]{#anchor-42}The climate-response envelope

Where Figure 76 measures slow secular change, Figure 78 measures climate sensitivity: how far each part of the network moves between the driest and wettest springs the record contains, and Figure 79 how close the dry-year water table already lies to the SD15b / SD16 community-mean levels. The amplification map (Figure 78) addresses the first. Between its antecedent-dry and antecedent-wet spring extremes the site-mean water table swings approximately 0.77 m; expressing each well's swing as a ratio to that network-mean swing, with the common-mode removed, gives a relative amplification field independent of window choice, because it compares true end-members rather than adjacent windows. The forest interior amplifies the shared swing to about 1.7×, while the lake edge damps it to about 0.6×, with the open dune close to unity. This is the behaviour behind the C4 deepening of Figure 75 (Section 5.7.5). Under the fitted-level model the amplification is unrelated to β₂ (r = +0.10, n = 66); with the drainage level fixed in advance it tracked β₂ instead, so which coefficient carries it is not established.

The second map (Figure 79) maps the dry-year spring water-table depth --- the mean spring level across the dry extreme years (2011, 2012, 2019). Spring is used in preference to the summer minimum because the spring record is near-complete whereas summer-minimum readings are sparse; the choice is deliberately conservative, since spring is the seasonal high and therefore the shallowest the water table reaches in those years. On this map the Curreli et al. (2013) SD15b (wet slack, 0.61 m) and SD16 (dry slack, 0.98 m) community-mean levels are contoured as reference levels only: they are means of the four-year mean annual minimum, not of a spring level, so a well beyond them is not a threshold crossing. Because the summer minimum lies deeper still than the spring high, where the forest interior and western dune sit beyond SD16 even in spring the water table lies deeper than the dry-slack community mean for the whole of those dry years. Together the two maps separate the two questions that the single two-window map of Figure 75 conflated --- how sensitive each area is to climate, and how close it already sits to the slack community-mean levels in dry years --- neither of which depends on an arbitrary choice of comparison window.

![](Pictures/1000000100000626000004EF869435E5.png){width="6.2217in" height="4.6902in"}**Figure : **The climate-response envelope of the spring water table. Relative amplification field --- each well's dry-to-wet spring swing as a ratio to the network-mean swing (≈0.77 m), with the common-mode removed; values above one amplify the shared climate swing, below one damp it. Wells with full dry-extreme coverage build the interpolated surface; a well below the confidence threshold would be drawn off-surface as an open triangle, and none is in this partition. The Llyn Rhos-Ddu gauge excluded. (Source: 33_amplification_field.png).

![](Pictures/1000000100000636000004EF4D9ECC2C.png){width="6.2217in" height="4.1937in"}

**Figure :** The climate-response envelope of the spring water table: Dry-year spring water-table depth --- mean spring level across the dry extreme years (2011, 2012, 2019), with the Curreli et al. (2013) SD15b (0.61 m, wet slack) and SD16 (0.98 m, dry slack) community-mean levels contoured for reference. CEH13, CEH14 and the Llyn Rhos-Ddu gauge excluded. The single raised inter-slack well (CEH10), sited on high ground between slacks and flooding only when the neighbouring slack overtops, registers the deep slack-edge drawdown directly; it is shown as a slack-edge marker but excluded from the slack-floor surface, which would otherwise smear its raised ground depth across the adjacent slacks. (Source: 33_dry_spring_depth.png).

[]{#anchor-43}Summary of pattern

Figure 73 predicts a large net loss across the forest interior under the parametric annual-mean drivers, and the 2017/2023 window comparison (Figure 75) shows a broadly deeper aquifer with the largest declines at the south-western coastal margin; but the absolute site-wide deepening is specific to that window pair (Section 5.7.5). Figure 76 shows, with the common climate signal removed, the coastal-margin decline as the largest secular movement and the forest interior holding its position relative to the rest of the Warren. The per-cluster rates quantify this split: C4 Main Forest rises at a cluster mean of +13.7 mm yr*⁻¹* relative to the site (range +6.9 to +18.9 mm yr*⁻¹* across the seven mapped C4 wells; none individually significant after AR(1) correction); C1 Lake Edge declines at −4.6 mm yr*⁻¹* (CEH11 significant, p = 0.048); C3f (Western Dune, forest) at −8.5 mm yr*⁻¹* (NW9, CEH17 and CEH19 significant, p = 0.017, 0.046 and 0.020); and C2 Dune is approximately neutral (−0.6 mm yr*⁻¹*). CEH22, at the south-western coastal margin, is the most rapidly declining well in the network at −27.8 mm yr*⁻¹* (p \< 0.001). The site-mean spring trend over 2011--2025 is +19.8 mm yr*⁻¹* (AR-corrected p = 0.284; bootstrap CI −3.4 to +43.2 mm yr*⁻¹*), with the exceptionally wet springs of 2021 and 2024 in the window; Figure 76 shows the forest rising relative to the network, not in absolute terms.

Figure 78 shows the forest amplifying the dry-to-wet climate swing more strongly than any other zone (C4 mean 1.66×, range 1.31--2.32×, the upper end being CEH14; 1.56× with CEH13 and CEH14 excluded; C1 lake edge 0.64×; open dune near unity). Under the fitted-level model the amplification is unrelated to β₂ (r = +0.10, n = 66), and the per-well climate-sensitivity coefficient of Script 35, on a co-temporal normalization, tracks β₃ (r = −0.73, p \< 0.001, n = 64) and not significantly β₂ (r = −0.19, p = 0.12). With the drainage level fixed in advance the pairing runs the other way, so which coefficient carries amplification is not established (Section 5.7.5).

The felled well FE2 (inside the December 2017 clearfell boundary) registers a spring differential trend of +8.8 mm yr*⁻¹* (Figure 76) and a co-temporal amplification of 1.21× (Figure 78). Both values lie notably below the unfelled C4 interior mean (+13.7 mm yr*⁻¹*; 1.66×). FE2\'s wet-year spring depth (−1.00 m) rises less than the surrounding unfelled C4 reference wells (mean wet-year depth −0.54 m), and its swing (763 mm) is substantially smaller than the C4 mean (1,135 mm). The spring drought floor at FE2 (−1.77 m in dry years) is slightly deeper than the C4 reference mean (−1.67 m). FE1, approximately 46 m outside the felled boundary, matches the unfelled interior on the differential trend (+15.3 mm yr*⁻¹*) and sits just below it on amplification (1.54×). Their reading against the clearfell result of Section 4.6 is in Section 5.5.1.

The reconciliation of the parametric prediction with the observed change --- the window-sensitivity of the absolute deepening, the differential movement of Figure 76, and the climate amplification of Figure 78 --- is taken up in Section 5.7.5.

### Driver validation and comparative footing

The differential pattern above identifies where the network is moving, but not how much of that movement each modelled driver accounts for. Two diagnostics address this, and their shared conclusion is cautious: the network can bound the drivers\' relative footing, but cannot independently confirm the coastal-retreat amplitude from the monitoring record alone.

A per-driver scale-factor regression (Section 3.8.1) fits the climate-corrected per-well change against the modelled coastal and clearfell fields as separate regressors, together with a free spatially uniform intercept that absorbs the site-wide background decline present even at unfelled control wells. The scale factors are largely indeterminate. The clearfell factor excludes neither zero nor unity over 2018--2025 (s_cf 3.67 \[−0.77, 8.10\]); nor does the coastal factor exclude zero in its own window (s_coast −2.68 \[−6.75, 1.40\], 2006--2012) or over the full record (0.70 \[−0.10, 1.51\]), because on the 2010 fit few wells sit within the field\'s reach. Over the full 2005--2025 record the clearfell factor, −4.17 (−6.97 to −1.36), takes the opposite sign, which a field of the felling\'s own gain cannot explain, so it is picking up another pattern. The uniform intercept is consistently well-determined and large --- a decline of 636 mm over 2006--2012 (95% CI −702 to −571) and a rise of 244 mm over 2018--2025 (201 to 287) --- so the dominant secular movement in the network remains common-mode rather than spatially structured by any single modelled driver. The regression explains little of the between-well variance in the two shorter windows (R² 0.03 and 0.12) and more over the full record (0.61); the broadleaf-covariate variant gives 0.38. In that variant the broadleaf-restock covariate is −4.70 (−7.87 to −1.54), and the clearfell factor, 3.65 (0.33 to 6.97), keeps its footing when the covariate is carried. The full-record window is fitted on 20 wells against 40 in the two shorter windows, because it requires a well to carry a trend across the whole span.

The intervals are wide, and the coastal signature is collinear with easting (r = +0.54 to +0.55 across the three windows); what limits the test is discussed in Section 5.7.5.

A complementary analysis (Section 3.8.1) places the drivers on a common footing over the 2005--2025 horizon, using observed BACI anchors where available (clearfell +56.5 mm, the free-drift step (+8 mm with none); on-site scraping +128.1 mm) and modelled fields elsewhere. The off-site scrape peak, in particular, is taken from the modelled drain cone at the distance of the nearest uphill long-record well, because the raw WMC3 step there is not resolved (Section 4.6.3). The unexplained residual decline of Section 4.10.2 is carried on the same footing at −0.9 mm yr⁻¹, applied uniformly to every well by assumption and as a central estimate the record does not resolve: the open-dune residuals it averages are −7.3 mm yr⁻¹ at C1 and +2.1 and +2.3 mm yr⁻¹ at C2 and C3o, so on this decomposition only the lake-edge cluster still declines once the 2009--10 fall is excluded. The panel\'s fitted constant is not used for it: that quantity depends on the years fitted (Section 4.10.3). Expressed as a local water-table depth change, the coastal driver is the largest of the spatially structured terms: a lowering of up to approximately 664 mm at the dune toe over the twenty-year horizon, tapering inland over a reach of roughly 480 m; its depth-against-distance profile, alongside those of the forest and scraping drivers, is shown in Figure 86 --- which draws only terms that vary with distance. On the area-integrated volume (Figure 81) the coastal drawdown is also the largest single term: confined to the western dune field but deep there, it outweighs the unexplained residual decline, which is applied across the whole site by assumption but at a small rate, and is second. On the SD15b / SD16 crossing measure the order differs: the residual decline leads, moving two wells toward the drier level, while the coastal drawdown moves none across either level. The residual\'s place on both measures rests on a central estimate, applied uniformly, not on a resolved rate, and is stated on that footing. Dune scraping produces a net site-wide loss because its off-site drainage cone draws down the water table across the area surrounding each cut by more than the on-site slack rise recovers; integrated across the site, the net scraping effect is of order 40% of the coastal drawdown in magnitude (Section 5.4.3). Sea-level rise, evaluated on the near-term five-year projection rather than the twenty-year horizon of the other terms, is indicative only and small by comparison. Both diagnostics are first-order and do not close a water budget; the modelled coastal drawdown remains a projection anchored on the observed δ₀ and unconfirmed spatially by the network, while the off-site scrape drawdown, and with it the net scraping loss, is modelled throughout: no off-site effect of scraping is resolved in the record (Section 4.6.3). The ranking on the two footings is taken up in Section 5.8.2. The expanding-window trajectory of the implied coastal decline rate --- the one genuinely independent test of the coastal signal --- is shown in Figure 80, and the comparative footing of all drivers in Figure 81.

![**Figure : **Independent test of the chronic coastal-drying assumption: implied coastal decline rate δ₀ from the coast-only scale-factor regression re-run on expanding windows (2005--2010 through 2005--2025). For each window the implied δ₀ is the fitted coastal scale factor multiplied by the assumed rate (the Section 4.10.2 headline δ₀, dashed line). A trajectory that stays above zero throughout is the signature a steadily propagating erosional drawdown would produce --- the coast-to-inland gradient steepening year on year; the value relative to the 33.2 mm yr⁻¹ line then indicates whether that drawdown is proceeding at, above, or below the assumed chronic rate. A dip to zero indicates no detectable coastal signal on this line (a flat head difference, consistent with static substrate geometry rather than a moving erosional boundary), and a value below zero would indicate a reversing gradient that refutes chronic coastal drawdown --- though in the short early windows a near-zero value more likely reflects insufficient statistical power to resolve the signal than a genuine absence of it. The three fully pre-clearfell windows (ending 2010, 2013, 2016) are the only clean coast-only reads but are individually too noisy --- the earliest falls within the 2006--2012 drought --- to establish a stable rate; the windows ending 2019 or later, ringed in orange, span the December 2017 clearfell without a term to absorb its recovery signal, so their implied δ₀ is an upper bound on the coastal contribution rather than a direct estimate. The test is therefore inconclusive on the amplitude: it neither confirms nor refutes the modelled coastal rate, and the windowed scale-factor regression in the text does not separate the coastal factor from zero in the pre-intervention window either (s_coast −2.68 \[−6.75, 1.40\]). (Source: 37_implied_delta0_trajectory.png)](Pictures/10000001000007D8000004F745899D65.png "fig:"){width="4.8528in" height="3.0717in"}

![**Figure : **Comparative footing of the drivers over the 2005--2025 horizon, on three common measures --- peak local head change (top, mm), area-integrated volume (middle, m³; the head field integrated over each footprint with a representative Sₐ), and crossings of the slack community-mean levels (bottom; wells moved across the Curreli et al. (2013) SD15b wet-slack and SD16 dry-slack community-mean levels). Amplitudes are the observed BACI anchors (clearfell and on-site scraping), the modelled Script 20 fields (coastal drawdown and sea-level rise, the off-site scrape cone, whose peak is read at the nearest uphill well\'s distance, and broadleaf restock), and the unexplained residual decline, applied uniformly by assumption and carried at the −0.9 mm yr⁻¹ central estimate rather than a resolved rate. Coastal drawdown is modelled and spatially unconfirmed by the network; the off-site scrape drain is modelled throughout (Section 4.12.1), the raw step at WMC3 being unresolved (Section 4.6.3). The residual term is shown apart from the spatially structured drivers (hatched, above the separator) as the background decline not attributed to a single mechanism. Fields are superposed linearly, an upper bound in overlap zones that does not close a water budget. (Source: 37b_driver_footing.png)](Pictures/1000000100000968000009CDD6955212.png "fig:"){width="5.7492in" height="6.288in"}

  ----------------------- ------------------------------------- ----------------------------- -----------------
  Driver                  Equivalent depth (site-mean, 20 yr)   Relative to coastal retreat   Character
  Unexplained (uniform)   −19 mm                                43%                           assumed uniform
  Coastal retreat         −44 mm                                100%                          progressive
  Dune scrape (net)       −18 mm                                40%                           redistributive
  Clearfell (relief)      +3 mm                                 +6%                           step
  Broadleaf restock       −3 mm                                 8%                            progressive
  ----------------------- ------------------------------------- ----------------------------- -----------------

Table : Site-wide footing of each water-table driver. Equivalent depth averaged over the 949 ha site at a common twenty-year horizon, expressed as a percentage of the coastal-retreat term --- the reference because it is the largest term and is fitted to the record. The unexplained residual row is the balanced observed decline less the modelled coastal gradient, averaged over the three open-dune clusters, at −0.9 mm yr⁻¹ over the horizon and applied uniformly to every well by assumption; it is a central estimate and not a resolved rate, and the percentage against it should be read as an order of magnitude rather than a ratio. Character is the mechanism type carried in the source: assumed uniform, progressive (accumulating), step (settling to an equilibrium) or redistributive (an on-site gain against an off-site loss). Of the terms ranked, the coastal drawdown and the off-site scrape drawdown are modelled, the clearfell step and the on-site scrape rise are observed, and the residual term is applied uniformly by assumption. (Source: 37b_driver_footing.csv)

## []{#anchor-44}**Scenario Analysis**

The per-well SSM coefficients derived in Section 4.9 were used to project equilibrium water table responses under prescribed climate and forest management perturbations, following the framework of Section 3.8. Six scenarios were evaluated: baseline; UKCP18 2050s and 2080s climate trajectories; full clearfell; 50% thinning; and broadleaf conversion. Scenario difference maps were computed as Δh = h(scenario) − h(baseline) for each well, season and cluster. The full per-scenario, per-season, per-cluster Δh output is available through the Newborough Warren Hydrogeological Modelling Suite (Hollingham, 2026), an interactive web-based scenario viewer that renders the per-well Δh field across the site using IDW interpolation, with a complementary depth-below-surface view masked to hydrologically meaningful slack positions and overlaid with the Curreli et al. (2013) SD15b / SD16 community-mean levels. The cluster-level results are summarized below.

### []{#anchor-45}Climate Scenario Projections

Climate scenario responses are reported as the sustained change in water level (Section 3.7.5). Under UKCP18 2050s forcing the site-wide mean annual level falls by 0.142 m, from 0.077 m at C1 to 0.198 m at C3o; under the 2080s forcing by 0.290 m, from 0.158 m at C1 to 0.406 m at C3o. C4 is not projected: its drainage coefficient is not identified on the record. The response is dominated by summer: site-wide summer levels fall by 0.185 m (2050s) and 0.377 m (2080s), reaching 0.465 m at C3o. Winter levels fall too, by 0.095 and 0.198 m site-wide, at every projected cluster; C1, where the water table returns to its mean fastest, falls least (0.006 and 0.016 m). The summer deficit, carried forward by the slow return of the water table to its mean, outlasts the extra winter rain under RCP8.5. The 2080s change in the annual water balance lies beyond the observed record; the 2050s change is somewhat larger than that of the 1989--96 dry stretch (Section 4.14). The summer-dominated signature is discussed with the observed record in Section 5.7.1.

The same projection, applied to the five-year mean spring water level (MSL5; Section 4.8.3), gives a smaller response than the summer level wherever it is projected, by a margin that depends on the mean-reversion time. It is small at C1 and moderate at C2: +11 and −33 mm by the 2050s, +18 and −70 mm by the 2080s, against summer falls of 144--173 and 293--352 mm. At C3o and C3f, where the mean-reversion time is longer, a summer deficit reaches the following spring: −120 and −64 mm by the 2050s, −251 and −133 mm by the 2080s, about half of the summer response at both (Figure 82). No reference value is defined for a spring mean (Section 4.8.3), so the projected MSL5 shifts are read against the metric\'s own structure. In the open dune they are smaller than the spacing between clusters on MSL5; at C3o and C3f by the 2080s they are comparable to it. The summer-level deterioration is read against the reference values directly (Section 4.8.1). The implication for the binding ecological constraint is taken up in Section 5.2.5.

![**Figure :** Projected sustained shift in the five-year mean spring water level (ΔMSL5, blue) and in the summer water level (orange), by cluster, under UKCP18 RCP8.5 forcing: 2050s (upper panel) and 2080s (lower panel). Both are the mean, over the same wells, of the per-well sustained level response, under the fitted-level model; C4 is not projected (n.i.: its drainage coefficient is not identified). Negative is deeper. Under the fitted-level model the spring metric barely moves at C1, moves about a fifth as much as the summer level at C2 and about half as much at C3o and C3f, where the longer mean-reversion time carries a summer deficit into the following spring. (Source: fig_msl5_vs_summer_min_projection.png)](Pictures/100000010000074D00000543C2BB1DA7.png "fig:"){width="6.2217in" height="4.4797in"}**

### []{#anchor-46}Forest Management Scenarios

Forest management scenarios act on the forested wells, C4 and C3f (which includes NW11 and WMC3), and are anchored to the one felling the record observed, the December 2017 clearfell at WMC3. The felled well's own fits before and after the felling (Script 10e) show no rise in recharge sensitivity (β₁ 2.33 → 2.21) and a change in atmospheric draw (β₂ 1.72 → 1.82) that, net of the climate controls, is no change (β₂ multiplier 0.994). With the level fixed in advance the multiplier is 0.905, a fall, and a clearfell scenario built from those coefficients changes sign, so the scenarios are built instead on what the felling did to the water table: a step of +0.065 m at the felled well over October--March against the unfelled forest wells (95% CI −0.021 to +0.152 m), and none taken over June--September (Section 4.6). That step is not significant: across the drift and climate models the annual step lies between −0.066 and +0.057 m, a trial the record leaves inconclusive, and every scenario built on it inherits that uncertainty. As a sensitivity, the clearfell returns as recharge the share of the canopy's interception that reproduces that winter step in the felled well\'s cluster: about an eighth (0.12; 0.000 to 0.28 across the interval of the step). A thinning returns a share of it in proportion to the canopy removed; the scenarios assume 50% of the canopy removed. The record cannot test it: after thinning the remaining trees and the understorey take up part of the water the felled trees used, so the saving, though large in the first year, shrinks as the stand recovers (Gebhardt et al., 2014). Broadleaf conversion is modelled as the seasonal β₂ profile of Section 3.8, lower in the leafless months and higher in full leaf, with no interception term. Each scenario is reported as the sustained change in water level (Section 3.7.5), under the fitted-level model, at C3f only: the fitted-level model does not identify a drainage coefficient at C4, so no level is given there. On that basis a clearfell raises C3f's sustained water table by +0.066 m, the mean of the own responses of the four cluster-level C3f wells with a scenario response (CEH17, CEH19, CEH31 and NW9; +0.04 to +0.09 m), and 50% thinning by +0.033 m. Run once on the cluster's averaged coefficients the same scenario gives +0.10 m; the well average is the result quoted, because a mean of responses is not the response of mean coefficients.

The measured result at WMC3 is a step of between +0.008 and +0.057 m against the Forest control, depending on the drift model (+0.057 m with free drift, 95% CI −0.045 to +0.158 m with autocorrelation-robust errors; Section 4.6.3), which already carries the 2015 scrape. Site-wide means are small, because only 16 of the 66 reference wells lie in the two forest clusters. The scenarios are evaluated well by well and carry no flow between wells, so they cannot show whether a change in the forest reaches the open dune. The drawdown the canopy imposes on its surroundings has an e-folding length of about 196 m beyond the forest edge (Section 3.8.2), which sets the scale over which such a change could travel.

Broadleaf conversion is reported as a range, because no conversion has been observed here and the felling cannot test a broadleaf canopy's interception. Without an interception gain, the higher draw of a canopy in full leaf in summer outweighs its lower draw in the leafless months, and the water table at C3f falls by 0.018 m. If the lower interception of a broadleaf canopy (15% of rainfall, against 24% under pine) were returned as recharge, it would rise instead, by 0.184 m. C4 is not projected, because its drainage term is not identified. Catchment modelling finds that replacing conifers with broadleaves raises recharge and groundwater levels, most of all on sandy soils (Sonnenborg et al., 2017), which places the outcome toward the upper end of the range; neither end is tested on this record.

Earlier versions of this report returned the 24% of rainfall the pine intercepts (Freeman, 2008) as recharge when the canopy was removed. Run as a sustained change, that form would raise WMC3 by +0.678 m under the fitted-level model, about twelve times the largest step in Table 23. The felled well's recharge did not rise: its β₁ after felling was 0.98 of its value before, net of the climate controls (standard error 0.13), where a full local return of the intercepted rain would raise it to 1.32. The size of the felling accounts for this. The compartment covers 4.2 ha, a disc of radius 115 m, narrower than the drawdown reach, so extra recharge inside it spreads into the forest around it. At WMC3 a disc of that size keeps about 17% of a full local gain (9--35% across the range of conductivity), a rise in β₁ of about 5% that the record cannot distinguish from none (Script 20). The Edge wells beside the compartment would receive about half that share, and their step was −31 mm, not significant (Section 4.6.3). The record therefore rules out a full local gain but is consistent with a gain that has dispersed. Grazing kept the felled compartment open, so regrowth does not explain the difference. And if felling had exposed the ground to drying, draw in the canopy-on months (May--October) should have risen after felling; at WMC3 it fell by 0.6% net of the climate controls (Script 10e). On one felled well, the record does not support a loss of the canopy's shielding.

A felling wider than the drawdown reach would keep the gain the compartment lost. Returning all the interception raises C3f's sustained water table by +0.540 m, and the open-dune end state set out below bounds what removing the canopy can do. Field studies of clearcutting report larger rises than the measured step: 0.13 m on wet mineral soils, where interception fell from 31% to 10% of rainfall (Roy et al., 2000), and 0.29 m in pine flatwood uplands when the whole area was harvested, with no significant upland rise when only the wetlands within it were cut (Sun et al., 2000). The +0.057 m at WMC3 lies below that range.

Felling has not undone the plantation's long-run effect. If each forest cluster took the coefficients of the open dune it resembles, C4 those of C2 (the high ground) and C3f those of C3o (the low coastal ground), its equilibrium level would stand +0.441 m (C4) and +0.542 m (C3f) higher under the fitted-level model. This is a bound, not a prediction: a cluster's equilibrium carries its position and topography as well as its canopy. It is of the same order as the 0.5--0.7 m by which forest floors stand further above the modern water table than open-dune floors (Section 5.7.9), a contrast that has not reversed at the wells felled in 1993. Eight years after the 2017 felling the recovery at the felled well is at most about 0.06 m and is not established; the drawdown the plantation imposed is several times that and, on this record, returns slowly if at all.

## Out-of-sample tests against earlier records

Every result in this study is fitted to the 2005--2026 record and tested inside it. Two earlier observations of this aquifer exist: a dipwell record held by Natural Resources Wales for 1989--96 at nine wells of the present network, and Ranwell\'s 1951--53 readings. Both are run as hindcasts from the modern per-well coefficients with no refitting (Scripts 39 and 44); what each can and cannot establish is set out in Sections 5.7.8 and 5.7.9.

### The 1989--96 record

The Natural Resources Wales record covers nine wells of the present network between May 1989 and April 1996, eighty-two monthly observations per well, ending nine years before the modern record opens. Data provenance and permission: the records were supplied for this study; access is covered by the Environmental Information Regulations 2004, and re-use and republication are governed by the Open Government Licence v3.0, under which Natural Resources Wales has confirmed these records may be reproduced with the attribution "Contains Natural Resources Wales information © Natural Resources Wales and database right. All rights reserved." The derived results below are this study\'s own; the underlying records are not.

The test uses each well\'s own coefficients from the modern per-well fit, driven by the climate record for 1989--96, with no refitting and no parameter free to absorb the difference between the epochs. Historic depths are reduced to the present ground surface through each well\'s measured upstand, so the two epochs sit on one datum. Simulation begins from an equilibrium head and the initial condition is immaterial: the spin-up is long enough that varying the starting level across the probed range changes no well\'s result at four decimal places. Of the thirteen historic well codes, twelve are matched to present wells and one remains unidentified and is excluded; at one well, fifteen of eighty-two months sit at the pipe base and are treated as left-censored.

The reduction can be checked against a published figure that the analysis did not use. The annual range of water-table elevation at Newborough over 1989--95 has been reported independently as 0.75 m, with a standard deviation of 0.27 m (Davy et al., 2010); the series reduced here returns 0.710 m with a standard deviation of 0.236 m across fifty-one well-years, an agreement to 0.040 m on a quantity neither study derived from the other.

Across the nine wells the correlation between observed and predicted monthly levels has a median of 0.765 and runs from 0.552 to 0.930. Nash--Sutcliffe efficiency is negative at six of the nine wells, while the bias-removed efficiency runs from −0.61 to 0.84 at eight wells and is −0.46 at the well under forest in both epochs. The mean residual --- observed level less predicted --- is −0.337 m across the nine wells and −0.157 m across the five cleanest: the climate-only prediction lies above the record at eight of the nine wells. The fitted-level model carries the dynamics but not the drier decade\'s level, which is its stated limit (with the level fixed at 3.0 m below ground the same residuals are −0.241 m and −0.024 m).

The same nine wells test whether a correction fitted on the modern record carries to the earlier decade. At each well a quantile map was fitted between the hindcast and the well\'s own 2005--2026 readings, then applied unchanged to 1989--96 (Script 50, E18). By a rule fixed before the run, the correction transfers if the median RMSE falls by at least 0.05 m, the map improves a majority of wells, and the median absolute bias does not grow. On each well\'s own coefficients the median RMSE rises from 0.27 to 0.31 m, though the map improves 6 of the 9 wells: it helps where the hindcast is furthest off and hurts where it is already close. On cluster coefficients it improves 6 wells, and the median RMSE again does not fall. By that rule the correction does not transfer. The months at the pipe base are left out, so the test does not reach the driest levels.

The epoch shift compares each well\'s mean over 1989--96 with its mean over the modern record. All nine are negative, from −0.135 m to −0.835 m with a median of −0.597 m: the water table of the early 1990s stood lower than it stands today at every well. Six of the nine wells were open ground in 1989 and are open ground now. Five of them, all 275 m or more from the forest edge, carry the cleanest signal: a median correlation of 0.818, a median bias-removed efficiency of 0.668, and a median epoch shift of −0.260 m. The sixth, NW13, 57 m from the edge, fits and shifts as the forest wells do (epoch shift −0.70 m), and across the six the fit improves with distance from the forest (Spearman ρ = 0.94, p = 0.017). The remaining three have all changed canopy state or sat under canopy throughout, and both their fits and their shifts are worse; the well that has been forest across both epochs has the largest shift in the set and its second-poorest fit, after the felled well WMC3.

The comparison window is among the driest sustained stretches in the ninety-five-year climate record: rainfall averages 0.926 m yr⁻¹ over 1989--96 against 1.024 m yr⁻¹ over the modern record, and the surplus of rainfall over potential evapotranspiration is +0.283 m yr⁻¹ against +0.372 m yr⁻¹. What is left over at the five open-ground wells is −0.157 m (observed less predicted) against a contrast of −0.260 m: the hindcast, which knows nothing but the climate, produces about two-fifths of the contrast, and the rest is the model\'s wet bias in a drier climate. The reading of the epoch shift, and what it does not resolve, is in Section 5.7.8.

### The 1951--53 record

The only observation of this aquifer older than the 1989--96 record is Ranwell\'s. Between February 1951 and August 1953 he read seventeen galvanized pipes across the open slacks of the Warren at least fortnightly, levelled each to Ordnance Datum in 1951 and re-surveyed the mobile-dune sites in 1953, and published the result as a seasonal range of 70--100 cm and a set of figures (Ranwell, 1959). He printed no table. Three of the series survive as plotted points (his Sites 1, 4 and 8) and seven as monthly ranges (Sites 1, 4, 11, 12, 13, 16 and 18; Sites 1 and 4 are in both forms, so eight sites are covered), and these were recovered from the published figures to about a centimetre; the two figures are independent digitizations of the same readings and agree at the sites they share. The pipes stood in the Penlon and Clwt Gwlyb slacks and in the coastal slack south of them; none stood under the plantation, which was then being planted, and none stood in the slack of his Sites 2--15 for which he printed no series. Where the pipes stood is known to the slack and, on sloping ground, to a few metres: his site sketch is not metric, but his levelled heights agree with the modern terrain model to within the scatter of the placement (median offset 0.16 m, spread 0.14 m), and every site falls in the terrain basin the sketch draws it in.

Two tests follow. The first is the 1989--96 test taken thirty-eight years further back. Each of Ranwell\'s plotted sites is paired with the modern wells that share its terrain basin and lie within 300 m of it, and each paired well\'s own coefficients from the modern fit are driven by the climate record from 1930, with no refitting. Because the pipe and the well are not at the same point, the comparison is made after removing the mean level difference between them, and because a flooded slack reads at the ground, the modelled level is capped at the surface. What remains is a test of the dynamics alone (Script 44; Figure 83): at the nearest paired well the correlation between Ranwell\'s monthly means and the hindcast is 0.92, 0.91 and 0.94 at the three sites, the seasonal range is reproduced to within a tenth of a metre at each, and the month of the 1951 minimum is the same in the observations and the model at all three. Across every same-basin pairing the correlation runs from 0.83 to 0.94 and the bias-removed efficiency from 0.63 to 0.84, the lower values belonging to the more distant pairings: every well beyond about 170 m from its pipe is below 0.70. The forcing can be checked over exactly these years, because Ranwell also published the rainfall at the Parc Mawr nursery: over his reading span it totals 0.83 of the climate record\'s figure, with a monthly correlation of 0.92.

![Figure : Ranwell\'s 1951--53 water-table readings against the SSM hindcast, at the three sites whose series he published. Points are the monthly means of his fortnightly readings at Sites 1 (Penlon slack), 4 (Clwt Gwlyb) and 8 (the coastal slack); the line is the modern per-well model at the nearest dipwell in the same terrain basin (CEH25, CEH27, NW5), driven by the climate record from 1930 with the coefficients fitted to 2005--2026, shifted by the mean level difference between pipe and well and capped at the ground surface (dotted), which is where a flooded slack reads. Correlations and bias-removed efficiencies are given in the text (Script 44). (Source: 44_07b_hindcast_report.png)](Pictures/100000010000074E00000620E62A0442.png "fig:"){width="6.2201in" height="5.5083in"}

The second test asks whether the level has moved. Ranwell's mean level at each of the eight printed sites is taken in metres above Ordnance Datum, through his own levelling. It is set against the modern mean water table kriged to that point (Section 4.9.5), less the difference the climate of the two periods would produce on its own: the hindcast's own 1951--53 mean against its modern mean at the paired well, which is within 0.07 m of zero at every site. The comparison is not point to point, and its error budget says so. Four terms are combined in quadrature: the kriged surface's leave-one-out error at the six modern wells nearest the site; the surface gradient times the positional uncertainty of the pipe; the difference between a reading mean and a mid-range mean; and the spread of Ranwell's datum against the terrain model. The per-site uncertainties are 0.18 to 0.31 m in the Clwt Gwlyb and Penlon slacks, 0.37 and 0.45 m at the two coastal-slack sites, and 0.78 m at Penlon Site 1, where the surface misses its nearby wells by 0.75 m and the site is treated as unconstrained. Six of the eight sites stand within 0.3 m of their 1951--53 level and a seventh, Site 18, 0.41 m lower; none of the seven is more than 1.4 standard errors from it. Site 8 stands 1.09 ± 0.37 m lower (2.9 standard errors). It lies at the seaward end of the coastal slack, 489 m from the eroding shoreline, just beyond the reach of the coastal-retreat gradient fitted in Section 4.10 (478 m), as are all eight sites. That gradient's modern rate therefore predicts no fall there (0.00 m) or at Site 18 (0.00 m; observed 0.41 ± 0.45 m lower). The reach is itself uncertain by more than a hundred metres, the 2005--2026 fit does not cover the sixty-six years between the readings, and the shoreline's retreat since 1899 need not have been steady; Site 8's fall is therefore not explained by the fitted gradient, and its cause is not established. Weighted by their uncertainties, the eight sites give a change of −0.18 ± 0.09 m over the sixty-six years between the midpoints of the two records, and the seven with a constrained modern surface give −0.18 ± 0.09 m. All eight sites lie beyond the coastal reach, and their scatter is somewhat larger than the error budget allows (χ² per degree of freedom 1.4). No combined estimate differs from zero at two standard errors. The reading of these bounds is in Section 5.7.9.

The slack floors can be read against the water table directly, each reference well against the lowest ground within 100 m of it, the definition that best reproduces Ranwell\'s levelled heights, and Ranwell\'s pipes against his own floors (Figure 84). Across the 31 open-dune wells beyond the coastal reach the floor stands a median 0.20 m above the spring water table, 0.41 m above the record mean and 0.89 m (median absolute deviation 0.07 m) above the annual minimum. Ranwell's 1951--53 readings give the same relation from his own floors: mean depths of 0.34--0.50 m and deepest readings of 0.78--1.08 m at Sites 1, 4 and 8, and with each site's modern floor taken as the lowest ground within 100 m of its placed position, the definition that reproduces his levelled heights best (Script 43), the six inland sites show a floor a median 0.15 m lower than his (median absolute deviation 0.15 m) and a mean water table a median 0.12 m deeper below it (0.17 m), the scatter of a comparison that cannot place a pipe closer than a slack. Of the six open-dune wells within the coastal reach, two stand 0.4--0.5 m further above the annual minimum than the inland baseline, more than twice the standard error of the 1951--53 comparison (0.19 m), and four do not. Under the forest the floors stand further above the water table: a median 0.94 m above the spring level and 1.59 m above the annual minimum at C4, and 0.87 and 1.22 m at C3f, an excess over the open-dune baseline of 0.70 m at C4 and 0.33 m at C3f on the annual minimum (Script 44).

Under the plantation the floors stand further above the water table than the open-dune baseline and the modelled retreat response together account for. At the nine C4 wells the residual is 0.49--1.34 m (median 0.70 m), or 0.50 m once the litter that lies on the mineral floor under the canopy, up to 0.20 m, is allowed for; the modelled canopy drawdown at every forest well is 0.15 m, four times smaller. Across the forest wells of both clusters, the residual does not differ between the wells clearfelled in 1993 and since replanted (median 0.87 m over four, 0.30 to 1.34 m) and those under unfelled canopy (0.58 m over eight, −0.17 to 1.05 m). The one drainage channel in the plantation, which follows the road between CEH14 and CEH13, has its bed above the floor at every forest well but CEH14, and the two wells on ground recorded as ploughed before planting, CEH2 and CEH16, lie within the spread of their clusters. At C3f too the excess exceeds the modelled retreat response (median 0.30 m), less than at C4 (0.70 m). Nor does the climate of the planting years account for it: the wells\' own fitted responses driven by the climate record put the water table of 1953--1960 within 0.15 m of its level over the modern record at the C4 wells (annual minimum 0.03 m, mean +0.14 m, medians), and the shoreline has retreated 79--127 m since then depending on whether the 1899--2006 loss is spread evenly over its years or the modern rate is carried back, which leaves a median 0.67 m at C4 unaccounted for on either basis, or 0.2 m less once the litter is allowed for. Ten forest wells are hindcast with their cluster\'s coefficients because their own drainage term is not identified (Script 44).

![Figure : The slack floor against the water table, by distance from the eroding shoreline. For each reference well, the median annual minimum below its slack floor (positive down) against its distance to the eroding shoreline, coloured by cluster. The grey band is the inland baseline: the median and median absolute deviation over the open-dune cluster-level wells (C1, C2 and C3o) at or beyond the coastal reach L_cg (dotted line). The solid line adds to that baseline the modelled response to the 1899--2026 shoreline retreat, the coastal response per metre of Section 4.10 shaped by the same capped form as the coastal expectation of the level comparison; the dashed line is an exponential sensitivity, not quoted. Stars are Ranwell's 1951--53 sites at the deepest reading below his own floor (Script 44). (Source: 44_09_slack_floor_datum.png)](Pictures/NRG00570A1C097266FF6081D20C.png "fig:"){width="15.799cm" height="8.777cm"}
