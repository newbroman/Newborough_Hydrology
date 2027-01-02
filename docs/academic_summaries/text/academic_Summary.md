<!-- GENERATED MIRROR of docs/academic_summaries/academic_Summary_v1_64.odt — do not edit. source-sha256=5011cf42db011b4e pandoc=3.1.3 -->
<!--      Regenerate with: python3 tools/refresh_mirrors.py -->

Newborough Warren Groundwater Study

Evidence Summary --- Hydrogeological Dynamics, Behavioural Clustering and Management Intervention Analysis

Hollingham, M. (2026) \| Draft \| Summarised for researchers, evidence reviewers and dune system managers

Full report, methods supplement and data: github.com/newbroman/Newborough_Hydrology \| Contact: martin.hollingham+nrg@gmail.com \| ORCID: 0000-0003-0253-9301

Study design and methods

A 21-year dipwell monitoring dataset (2005--2026) covering 88 wells (66 reference, 22 extended) across Newborough Warren SAC was analysed using a 104-step reproducible Python pipeline. Monthly water levels were combined with a monthly climate record: rainfall from the gauge at Llanfaglan, 6 km away, and from RAF Valley before July 1991, scaled to the warren\'s total, and Thornthwaite PET from RAF Valley\'s temperature. The core analytical tool is a state-space model (SSM) fitted independently to each well, estimating three physical coefficients: recharge sensitivity (β₁), atmospheric draw (β₂) and drainage (β₃). SSM performance was benchmarked against a traditional linear model (TLM) lacking the drainage term; the SSM achieved positive Nash--Sutcliffe efficiency in iterative forecast mode at 64 of 64 fitted reference wells (vs 62 for the traditional linear model).

Cluster analysis (hierarchical Ward, k=4) partitioned the reference network into four clusters; the Western Dune is reported by land cover, as open (C3o) and forest (C3f), which gives five hydrogeological zones. Management interventions were assessed via ANCOVA-BACI with five-tier experimental design and three independent control groups. Climate projections used UKCP18 RCP8.5 50th-percentile forcing. Community water levels follow Curreli et al. (2013): wet slack (SD15b) −0.61 m and dry slack (SD16) −0.98 m on the four-year mean annual minimum, applied at the surveyed van Willegen quadrats. Spring baseline change was assessed using the van Willegen et al. (2025) MSL5 metric.

![](Pictures/10000000000007600000065963A870F2.png){width="14cm" height="11.174cm"}

Figure 1. The five hydrogeological zones: four clusters (hierarchical Ward, k=4), the Western Dune divided by land cover. C1 Lake Edge (blue, n=7), C2 Dune (green, n=26), C3o Western Dune, open (red, n=17), C4 Main Forest (purple, n=9), C3f Western Dune, forest (brown, n=7). Forest boundary magenta; 2017 clearfell zone orange.

Aquifer characterisation

The partition yields five zones with distinct SSM coefficient profiles (Table 1). The two forest zones carry the lowest recharge sensitivity, consistent with pine interception. The Main Forest (C4) has an elevated atmospheric draw, third in the network after the two eastern open-dune zones, on the ridge flank over thin substrate and irregular bedrock. The Lake Edge (C1) has the highest recharge sensitivity and fastest drainage, buffered by the adjacent lake. The Western Dune's forest wells (C3f) show the steepest summer minimum decline of all zones. Ground elevation explains 92% of the variance in β₂ within the forested area, indicating topographic position, and the substrate inferred to underlie it, as the major control on summer drawdown intensity.

  --------------------- ---- ------------- -------------- ------------- -------
  Zone                  n    β₁ recharge   β₂ atm. draw   β₃ drainage   LCSC
  C1 Lake Edge          6    3.381         2.929          0.362         0.296
  C2 Dune               19   3.166         2.378          0.175         0.316
  C3o W. Dune, open     12   2.871         1.718          0.079         0.348
  C4 Main Forest        9    2.264         2.319          0.007         0.442
  C3f W. Dune, forest   5    2.167         1.128          0.072         0.461
  --------------------- ---- ------------- -------------- ------------- -------

Table 1. SSM mechanistic coefficients by cluster (cluster-centroid fits; n, the wells in each centroid). β₁, β₂ dimensionless; β₃ month⁻¹. LCSC = Lumped Catchment Storage Coefficient (1/β₁), the reciprocal of recharge sensitivity.

Climate forcing and threshold analysis

Summer maximum temperatures at RAF Valley have trended upward at +0.014°C yr⁻¹ (p \< 0.001) over the full record (1931--2025), with a step increase of +0.94°C above baseline since 2013. Trend analysis of summer minimum water-table depth yields statistically significant declining trends over the full record in C1, C2, C3o and C3f (p = 0.025, 0.033, 0.016 and 0.004); C4 is not significant (p = 0.36). The decline is concentrated before 2011: refitted from 2011, no cluster shows a significant trend. At the van Willegen quadrats, where the slack floor is surveyed, the four-year mean annual minimum is deeper than during Curreli et al.\'s survey years at all 47 quadrats read in both windows (median 0.19 m); none now lies above the SD15b level (−0.61 m), against 10 in 2007--10.

The van Willegen et al. (2025) finding that a five-year mean spring level (MSL5) best explains dune slack vegetation response reflects an ecological carry-over: plant communities integrate hydrological conditions over roughly five years. Whether the five spring readings within an MSL5 window are independent depends on how quickly the water table returns to its own mean. It is short: on the fitted-level model the e-folding time is about half a year (median 6.5 months), from about 2 months at C1 Lake Edge to about 11 months at C3f, the Western Dune\'s forest wells. The observed autocorrelation of the deseasonalized level, which uses no model, gives 2.0 months at C1, 4.3 at C2, 7.6 at C3o, 7.9 at C3f and 15.5 at C4 Main Forest (median well 5.4). The year-to-year spring persistence this implies is small, from 0.01 at C1 to 0.33 at C3f (median 0.14 across wells), and the observed lag-1 autocorrelation of annual spring level is approximately zero at every cluster (median −0.11). The readings within an MSL5 window are therefore close to independent across the network, and MSL5 behaves as a genuine five-year average. Window sensitivity is real and graded, but as a matter of amplitude rather than persistence: it is greatest at C4 Main Forest, whose spring levels swing furthest, and the interannual spread of spring level follows how slowly a well drains rather than its atmospheric-draw coefficient β₂ (partial r = 0.72 against 0.22). C4\'s drainage coefficient is not identified on the record.

UKCP18 RCP8.5 50th-percentile projections were evaluated as the sustained change in water level, per well with the fitted-level model, which measures drainage from a level fitted to each well's own record; C4 Main Forest is not projected, its drainage coefficient not being identified on the record. The site-wide mean annual level falls by 0.142 m by the 2050s and 0.290 m by the 2080s. Summer carries most of the change: summer levels fall by 0.185 and 0.377 m site-wide, reaching 0.465 m at C3o by the 2080s, and winter levels fall too (0.095 and 0.198 m), though hardly at all at C1. The spring baseline moves far less in the open dune: by the 2080s MSL5 changes by +18 mm at C1 and −70 mm at C2, against summer falls of 293 and 352 mm. At C3o and C3f it falls by about half as much as the summer level (−251 against −465 mm, and −134 against −282 mm), the longer mean-reversion time there carrying a summer deficit into the following spring. Critical rainfall multipliers (m_P) classify 59 of 84 mapped wells as achievable (m_P \< 1.5), most of them in the open dune, and 3, all in the Western Dune\'s forest, as structurally unreachable (m_P ≥ 2.5).

![](Pictures/100000000000076200000446097E6DF6.png){width="14cm" height="8.1cm"}

Figure 2. Summer minimum trajectory for all five zones, 2005--2025, with OLS trends. Source: 14_climate_trajectory_summer.png.

![](Pictures/10000000000006B2000004D245961E36.png){width="14cm" height="13.5728cm"}

Figure 3. Projected sustained shift in the five-year mean spring water level (MSL5, blue) and in the summer water level (orange), by zone, under UKCP18 RCP8.5 forcing for the 2050s and 2080s, under the fitted-level model. C4 is not projected (its drainage coefficient is not identified). Negative is deeper. The spring metric moves far less than the summer level in the open dune (C1, C2), and about half as much at C3o and C3f. Source: fig_msl5_vs_summer_min_projection.png.

Management intervention analysis

Dune scraping --- CEH36 (April 2015) and CEH18/CEH21 (October 2023)

CEH36: Three independent estimators yield consistent scraping effects --- raw paired BACI +128 mm, synthetic control +141 mm, SSM forward-residual +120 mm. The headline figure is the paired summer minimum BACI shift: +194 mm (p = 0.004) relative to the unscraped control CEH4. This represents a permanent geometric benefit: the ground surface is closer to the water table, so the relative water-table depth is shallower regardless of absolute level. CEH36 predates the MSL5 comparison windows (2013--2017 vs 2019--2023); its initial rise does not appear in Figure 4.

CEH18/CEH21 (October 2023): Both showed limited responses that did not survive correction for background drift. Both sites occupy more seaward positions where the coastal-retreat gradient is a confounding factor. No significant post-scraping signal is detectable at either well against the backdrop of year-to-year variability.

Clearfell BACI --- December 2017 (4.2 ha)

Five-tier ANCOVA-BACI design: 17 wells, three independent control definitions (Forest, Climate, Combined). Against the Forest control (WMC3 impact well) the clearfell is an inconclusive trial: the annual step lies between −0.034 and +0.057 m across the drift and climate models, and at the upper value it is not significant once autocorrelation is allowed for (p = 0.27, CI −0.045 to 0.158; Newey--West errors throughout). The October--March step, +0.065 m (p = 0.139, CI −0.021 to 0.152), is not significant either, and nor is the June--September one. Forest Edge: −0.031 m (p = 0.39), not significant. Synthetic extension (10h, WMC3 + FE2 centroid): +0.041 m (p = 0.34). Summer-only ANCOVA (Jun--Sep subset): −0.078 m (p = 0.13) --- not significant. The step is not stationary: +74 mm to December 2020 (p 0.010) and none detectable thereafter (−25 mm, p = 0.30), with the compartment held clear by grazing (Script 10a).

The felled well itself shows no rise in recharge sensitivity after felling (β₁ 0.98 of its pre-felling value, net of the climate controls) and no change in atmospheric draw beyond that of the climate controls, over the year or in the canopy-on months. Any rise is in the mean monthly level, not the summer level. A network-mean decline in recharge sensitivity (β₁ −4.4% across the 17 BACI wells) is a candidate mechanism for summer minimum deterioration, but it is uneven between the unfelled controls (−3.4% at the Climate Control tier, +1.0% at the Forest Control tier, neither significant), so its independence of management is not established.

Forestry scenarios are anchored to the step observed at the felled well (WMC3) after the December 2017 clearfell. That step lies between −0.034 and +0.057 m across the drift and climate models, a trial the record leaves inconclusive. The felled well's recharge sensitivity did not rise. Under the fitted-level model, evaluated well by well, a clearfell raises the sustained water table under the forest of the Western Dune (C3f) by +0.066 m. A thinning gives a share in proportion to the canopy removed: with 50% removed, +0.033 m. Broadleaf conversion ranges from a slight fall (0.018 m) without an interception gain to a rise (+0.184 m) with one. These are the lower end of the clearfell range: the 4.2 ha compartment is narrower than the drawdown reach (about 196 m), so a recharge gain there would spread into the surrounding forest; the interception form marks the upper end for a wider felling, bounded by an open-dune end state of 0.4--0.5 m. No level is given for the Main Forest (C4), whose drainage coefficient is not identified. Removing the canopy entirely is bounded by an open-dune end state, +0.542 m at C3f and +0.441 m at C4. The scenarios carry no flow between wells and cannot show whether a change in the forest reaches the open dune. By the 2080s UKCP18 lowers C3f's sustained annual level by 0.241 m, more than either forestry scenario raises it.

Observed spring baseline change and spatial structure

MSL5 comparison (window-end 2017 vs window-end 2023): site-mean deepening −105 mm (network-mean MSL5 from 467 to 572 mm below ground). Of 59 wells with valid data in both windows, 58 deepened \>25 mm; 0 became shallower \>25 mm. Largest declines at the south-western coastal margin (CEH22: −233 mm); smallest at the eastern Lake Edge. Clearfell zone shows no distinguishable signal.

![](Pictures/10000001000009EE00000967C79BE1C0.png){width="13cm" height="9.377cm"}

Figure 4. MSL5 change 2017→2023. n=59 wells; 58 deepened \>25 mm, 0 shallower \>25 mm. Source: 20_msl5_change_2017_2023.png; Report Figure 73.

Differential spring movement analysis (Script 32, 2011--2025) reveals divergent within-network trends. C4 Main Forest is uniformly positive (+6.9 to +18.9 mm yr⁻¹ relative to site mean, cluster mean +13.7 mm yr⁻¹); none individually significant after AR(1) correction. This reflects two reinforcing mechanisms: (1) the forest occupies the hydraulic high of the aquifer, furthest from any constant-head boundary (lake to the east, Menai Strait to the south-east, coast to the south-west), giving the water table maximum freedom to rise in wet years and fall in dry ones; (2) the low-specific-yield substrate (thin sand over bedrock) concentrates recharge into larger head changes. Recent wet springs (2021, 2024) have amplified C4 relative to the network. C1 Lake Edge declines at −4.6 mm yr⁻¹ (CEH11, outside the zone-level mean, significant) and C3f, the Western Dune's forest wells, at −8.5 mm yr⁻¹ (NW9, CEH17 and CEH19 significant), the latter consistent with the coastal-retreat boundary signal. C2 Dune is near-neutral on average.

![](Pictures/100000010000075D0000047A9BEF99AE.png){width="14.986cm" height="11.4741cm"}

Figure 5. Differential spring movement 2011--2025. C4 uniformly positive (amplified wet-year response + hydraulic-high position); C3f uniformly negative (coastal boundary effect) and C1 mostly negative. C2/C3o broadly neutral. Filled = significant (AR-corrected p \< 0.05).

Coastal retreat signal

A network-scale regression of per-well trends against distance to the eroding shoreline resolves a real coastal-retreat gradient affecting the western margin. Independently, a two-well transect of coastal control wells deteriorates in a pattern consistent with progressive boundary-condition lowering. Since 2010 the trend is −17.5 mm yr⁻¹ at 150 m from the shore and fades to the far-field rate about 478 m inland. Of the 13 C3o wells in the fit, 7 lie within that reach, and there the gradient is as large as the whole observed decline; no share is given for C3f, which has too few wells in the forest-free fit. Groundwater propagation lags mean current data partly reflect historical erosion; if erosion is accelerating, the worst effects have not yet reached interior wells. CEH22 (outside the reference network, SW coastal margin) is declining at −27.8 mm yr⁻¹ (p \< 0.001), the fastest in the network.

The scale of observed change in context

The management interventions studied to date have produced measurable effects at the local scale: the scraping benefit at CEH36 is statistically robust and ecologically significant, and the clearfell is an inconclusive trial: across the drift and climate models the annual step at the felled well lies between −34 and +57 mm, with no significant step in winter or in summer. However, the site-wide spring baseline deepened by 105 mm between the 2017 and 2023 comparison windows --- a change affecting 58 of 59 monitored wells simultaneously and driven by forces operating at the scale of the whole aquifer. Summer temperatures have trended upward at +0.014°C yr⁻¹ since 1931, with a step increase of +0.94°C above baseline since 2013. The coastal-retreat signal extends to about 478 m inland. Against these signals, the scraping benefit at a single well (+194 mm) and the clearfell step in the monthly mean (at most +57 mm relative to unfelled forest, not significant) represent localised responses that do not alter the direction of the network-wide trend. The UKCP18 projections indicate a further fall in summer water level of about 0.38 m site-wide by the 2080s (0.28 to 0.46 m across the projected zones; C4 not projected), on top of the 105 mm of spring-baseline deepening already measured between the 2017 and 2023 comparison windows, and substantially exceeding any management effect observed in this record.

Key quantitative findings

  --------------------------------------------------------------------------------- ------------------------------ ----------------
  Finding                                                                           Value                          Source
  Scraping step CEH36 (paired BACI)                                                 +194 mm p = 0.004              Script 09c
  Clearfell step vs Forest control (monthly mean)                                   \+ 57 mm p = 0.27              Script 10a
  Clearfell step vs Forest control (summer only)                                    −78 mm p = 0.13 (n.s.)         Script 10a
  Clearfell annual step, range across drift and climate models                      −34 to +57 mm (inconclusive)   Script 10a
  MSL5 change 2017→2023 (site mean)                                                 − 105 mm                       Script 26 / 20
  Wells deepened \>25 mm (of 59 valid)                                              58 (98%)                       Script 20
  C4 differential trend 2011--2025                                                  \+ 13.7 mm/yr (mean)           Script 32
  C3f differential trend 2011--2025                                                 − 8.5 mm/yr (mean)             Script 32
  C4 amplification coefficient (canonical)                                          1.66× site mean                Script 33/35
  C1 amplification coefficient                                                      0.64× site mean                Script 33/35
  CEH22 (coastal margin) trend                                                      − 27.8 mm/yr p \< 0.001        Script 32
  Van Willegen quadrats deeper than in Curreli\'s survey years (4-yr min, median)   0.19 m (47 of 47)              Script 26
  UKCP18 2080s summer level fall, site-wide (C4 not projected)                      376 mm (282--465 by zone)      Script 19
  UKCP18 2080s MSL5 change, C1 / C2 / C3o / C3f                                     +18 / −70 / −251 / −134 mm     Script 19
  --------------------------------------------------------------------------------- ------------------------------ ----------------

Table 2. Headline quantitative results. All figures from committed pipeline CSVs on GitHub main branch.

Conclusions

> • The summer minimum water table is the ecologically binding variable. MSL5 is a better-measured proxy that tracks slower system drift but understates the amplitude of the ecological risk, most of all in the open dune (C1, C2), where projected spring levels move little while summer levels fall by about 0.3 m or more by the 2080s.

> • Dune scraping at well-chosen inland sites is the most effective available direct intervention but does not address the underlying drivers. Benefits erode against the background climate trend.

> • The 2017 clearfell is an inconclusive trial: the annual step at the felled well lies between −34 and +57 mm across the drift and climate models. The winter step is not significant, there is no detectable summer minimum improvement, with the cumulative water balance the gain is confined to the years to December 2020 (+74 mm; −25 mm thereafter), and the felled well shows no rise in recharge.

> • A network-wide decline in recharge sensitivity is a candidate mechanism for summer minimum deterioration; its independence of management is not established.

> • The coastal-retreat boundary signal is a distinct, lagged, and currently unmanageable threat to the western margin. Interior wells have not yet experienced the full effect of recent accelerated erosion.

> • The hydraulic position of the forest (topographic and aquifer high, no nearby constant-head boundary) makes it a strong amplifier of year-to-year climate variability, not a recovery signal.

> • Climate and coastal forces are operating at a magnitude that swamps the localised management interventions observed to date.
