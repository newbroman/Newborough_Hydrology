<!-- GENERATED MIRROR of docs/report/source/odt/report.odm — do not edit. source-sha256=bb5313e0a5d6da7d pandoc=3.1.3 -->
<!--      Regenerate with: python3 tools/refresh_mirrors.py -->

**State-Space Groundwater Modelling of a Coastal Sand Dune Aquifer: Management Intervention, Coastal Retreat and Climate Impacts at Newborough Warren, Wales**

*A twenty-one-year analysis of recharge, atmospheric draw and drainage across a clustered dipwell network, with intervention assessment, ecohydrological indices and critical rainfall forecasting*

M. Hollingham

ORCID: 0000-0003-0253-9301

Contact: [**martin.hollingham+nrg@gmail.com**](mailto:martin.hollingham+nrg@gmail.com)

**Abstract**

Coastal sand dune aquifers are ecologically sensitive systems whose groundwater regimes determine the persistence of legally protected dune slack habitats. Newborough Warren, a Special Area of Conservation (SAC) on the Isle of Anglesey, Wales, is widely held to have suffered a sustained water table decline since afforestation, threatening the humid dune slack communities for which the site is designated. Its summer minima have fallen at the coastal margin and in the early part of the monitored record, while inland, at the open slacks Ranwell measured, levels remain close to those of 1951--53 once climate is allowed for. This study presents a low-cost, reproducible, data-driven analytical pipeline of 73 steps, requiring only monthly dipwell readings and publicly available climate data from the nearest meteorological station. The pipeline is applied to 88 wells (66 reference and 22 extended) monitored over 2005--2026. It integrates hierarchical clustering, Pearson affinity analysis, a three-term state-space model (SSM) of recharge, atmospheric draw and head-dependent drainage, fitted with a free drainage floor (the fitted-floor model) and checked against a fixed one (the fixed-floor model), comparative model benchmarking, water table fluctuation (WTF) estimation of the apparent storage coefficient Sₐ (the 'apparent specific yield' of Healy and Cook, 2002), dune scraping and clearfell BACI analysis with three-counterfactual ANCOVA climate correction, cluster-level water balance decomposition, per-well coefficient mapping, a coastal-retreat gradient regression, critical rainfall threshold (P_flood) forecasting, seasonal prediction equations, vegetation and satellite cross-checks, and a per-well scenario framework for climate and forest management. The approach is designed for replication at comparable coastal dune sites with minimal equipment and no specialist modelling infrastructure.

Hierarchical clustering (Ward's linkage) chooses four hydrogeological clusters, three of them confirmed by bootstrap stability analysis: C1 Lake Edge, C2 Dune, C3 Western Dune and C4 Main Forest. The Western Dune, the least stable, is reported by land cover as two groups, C3o (open) and C3f (forest). The eastern open dune (C1, C2) responds rapidly to rainfall: 26--28 mm of rain raises the cluster water table by 10 cm (the Lumped Catchment Storage Coefficient, LCSC = 100/β₁), and drainage is fastest at the lake-coupled C1 (β₃ = 0.360 month⁻¹) and slower at the larger C2 (0.178). C3o needs 32 mm and the two plantation groups 42--43 mm, reflecting canopy interception of about 24% of rainfall (Freeman, 2008). The two forested groups differ in setting. C4 sits on the highest ground, beside the rock ridge, and its atmospheric draw coefficient (β₂ = 2.48) lies inside the open-dune range (1.92--3.09). C3f, on the coastal edge of the plantation, has the lowest β₂ in the network (1.29), below that range, under the same Corsican pine. Within the forest, elevation alone explains 93% of the variance in per-well β₂ (88% leave-one-out), so topographic position, and the substrate inferred to underlie it, is the major control on β₂. C4's drainage coefficient is not identified (β₃ = 0.014 month⁻¹, p = 0.32), but its rank is identified: the upper 95% bound on it (0.043 month⁻¹) lies below every other group's estimate, and an independent recession model (Pastas) gives C4 a median e-folding time of 17 months (Script 48). C4 is also the most climate-volatile zone on the site, its mean spring swing between canonical dry and wet years 1.66 times the network mean against 0.64 at the lake edge. Thin saturated thickness over irregular bedrock, and the forest's position at the hydraulic high, furthest from any lateral discharge boundary, account for this without a canopy effect. Whether the canopy suppresses summer atmospheric draw is unresolved on the present evidence; the stronger canopy evidence remains the recharge suppression captured in the lower β₁ of both forested groups. Once corrected for interception, C4's WTF-derived Sₐ (0.260) falls within the open-dune range (0.207--0.369) and the interpolated Sₐ surface shows no discontinuity at the cluster margins; C3f's (0.326) also lies inside it, but is set by the plausibility clip and is treated as weakly corroborative. On this evidence the plantation's distinctive coefficient signature derives largely from canopy boundary conditions at the surface rather than from differences in subsurface storage.

The SSM and the traditional linear model (TLM) fit equally well one step ahead. Run freely, only the SSM stays on track: across 64 wells the median iterative NSE is 0.83 against 0.39, a median gain of +0.43, and the SSM's NSE is positive at 64 of 64 wells against 56 for the TLM. Explicit head-dependent drainage is therefore essential for long-range prediction in this aquifer. The framework needs only monthly rainfall and temperature from a single climate station and is operationally transferable to other coastal dune aquifers. Under the fitted-floor model the water balance closes to within 0.6% of losses at every cluster. Seasonal prediction equations show that winter rainfall and the preceding summer minimum together predict the winter peak in every group, winter rainfall carrying more weight in the open dune (C1, C2, C3o) and the Main Forest (C4), and the preceding summer at C3f. The ecological margin is narrow: the SD15b wet-slack and SD16 dry-slack community means of Curreli et al. (2013) lie only 37 cm apart on the four-year mean annual minimum water level, so every management intervention must be evaluated on its summer effect.

Dune scraping at CEH36 produced a paired summer minimum shift of +194 mm against its control (p = 0.004), more than half the SD15b--SD16 gradient, and a level gain found by three independent methods (raw BACI +0.128 m, synthetic control +0.141 m, SSM forward residual +0.106 m). The benefit persisted through the post-felling period while the paired control deteriorated, and it appears in the five-year mean spring level as well as the summer minimum. CEH18 and CEH21, scraped in October 2023, show no detectable response yet on two post-scrape summers (p = 0.35 and 0.36); CEH21's control is itself on a coastal-erosion trajectory. No off-site drawdown is resolved: the raw steps at WMC3, the nearest long-record uphill well, 262 m away, lie within its month-to-month variability; the change in drainage coefficient at the uphill wells does not decay with distance and reverses sign with a fixed drainage floor; and the neighbour drawdown the relief-drainage mechanism predicts (−29.7 mm water equivalent per month at 100 m) remains a modelled scenario. Because scraping operates through the same physical mechanism as coastal erosion, lowering the ground to steepen the drainage gradient, its placement determines whether it complements or exacerbates the existing coastal drainage regime.

A five-tier, 17-well BACI design with three counterfactual controls tested the December 2017 clearfell of 4.2 ha of Corsican pine. Against the Forest control, unfelled forest sharing the felled well's canopy and substrate, the single in-compartment Impact well WMC3 rose +128 mm over October--March after felling (95% CI +1 to +254 mm, p = 0.048) and not at all over June--September (−1 mm). The annual-mean step is +108 mm with the pre-felling drift fitted freely and +16 mm with none; neither is significant on its own with autocorrelation-robust (Newey--West) errors (free drift: 95% CI −21 to +237 mm, p = 0.10), and the Edge-tier step of +31 mm was not significant (p = 0.50). None of these steps is robust to how the climate is modelled: with a climate response that has a short memory as well as a long one, which fits the record far better, the felled well lies 90 mm below the forest, so the record cannot tell the sign of a felling effect. Summer minima at the felled wells show no clearfell signal: felled and unfelled wells tracked each other. Net of the climate controls the felled well's recharge sensitivity did not rise (0.92 of its pre-felling value) and its atmospheric draw did not fall (it rose by 6.5%). The winter rise matches the return of about a fifth (0.30) of the intercepted rain, consistent with the share (17%) that a compartment narrower than the drawdown reach is expected to keep; a recharge gain that disperses into the surrounding forest is consistent with the record but not established. The coefficient decomposition shows a network-mean decline in recharge sensitivity (β₁) of 4.7% across the BACI network, a candidate mechanism for the summer minimum deterioration; it is negligible at both unfelled inland control tiers (Forest Control −0.8%, Climate Control −0.3%), so its independence of management is not established.

The scenario framework is evaluated well by well under the fitted-floor model, at C3f only: the record does not identify a drainage coefficient at C4, so no level is projected there. The clearfell and thinning scenarios are built on the observed October--March step at the felled well. A clearfell raises C3f's sustained water table by +0.144 m and 50% thinning by +0.072 m; a thinning's effect depends on the canopy removed. Broadleaf conversion ranges from a slight fall of 0.019 m without an interception gain to a rise of 0.161 m with one; the record tests neither end. Removing the canopy entirely is bounded by an open-dune end state: +0.535 m at C3f and +0.820 m at C4. The scenarios carry no flow between wells and cannot show whether forest management reaches the open dune, where ecological need is greatest; the drawdown the canopy imposes on its surroundings has an e-folding length of about 198 m beyond the forest edge. Under UKCP18 the sustained annual level falls by the 2080s by 0.320 m site-wide, 0.459 m at C3o and 0.257 m at C3f, more than a clearfell or broadleaf conversion raises C3f.

Summer minimum depths fell in all five groups over the full record, significantly at C1, C2, C3o and C3f and not at C4 (p = 0.362). The fall is concentrated before 2011; refitted from 2011, no group shows a significant trend. Much of the 2009--10 fall was the aquifer draining a wet period, in the order of the wells' drainage rates; its cause is argued in a companion paper (Hollingham, in preparation). C3f shows the steepest full-record decline in both seasons (−0.029 m yr⁻¹ in summer, p = 0.004; −0.027 m yr⁻¹ in winter, p = 0.056, just short of significance). A network-scale gradient regression against perpendicular distance to the eroding Caernarfon Bay shoreline gives a coast-edge water table trend of −16.1 mm yr⁻¹ at 150 m from the shoreline, over an inland reach of about 500 m. Averaged over each group's wells, the gradient matters only in the open western dune (C3o), 7 of whose 13 wells lie within the reach: there it is as large as the whole observed decline since 2010 (150 % of the balanced trend; 140--161 % across delete-one-well refits), with other terms of similar size offsetting it. C1 and C2 carry none. At C4, 1 of its 4 wells in the fit lies within the reach and its component rounds to 0 % of a balanced trend that since 2010 is a rise of 21.9 mm yr⁻¹, which the record does not resolve. C3f cannot be divided between the coast and everything else on that fit: only 1 of its wells is in the forest-free panel.

The summer deterioration is consistent with rising evaporative demand. Summers since 2013 have run 0.94 °C above the pre-2013 mean summer maximum temperature at RAF Valley, and monthly PET shows significant increases in May (+0.068 mm month⁻¹ yr⁻¹, p = 0.002), June (+0.048, p = 0.033) and July (+0.063, p = 0.010), when the water table is falling from its spring peak. The annual water balance shows no trend over the well record (+1.10 mm yr⁻¹, t = 0.27): drier summers and wetter winters offset. Climate is the leading candidate for the decline that the coastal gradient leaves unexplained, but the record does not isolate it as a driver. Where the slack floor is surveyed, at van Willegen et al.'s quadrats, every one of the 47 quadrats read in both windows has a deeper four-year mean annual minimum than during Curreli et al.'s survey years (median 0.19 m), and none now lies above the SD15b community mean.

The two ecologically referenced metrics differ in their climate exposure. Under the 2080s projection the five-year mean spring water level (MSL5; van Willegen et al., 2025), which describes the baseline within which dune-slack vegetation establishes, moves far less than the summer level in the open dune (+3 and −101 mm at C1 and C2, against summer falls of 298 and 371 mm), and less at C3o and C3f (−309 and −154 mm, against 514 and 297 mm). The summer minimum, the binding ecological constraint, is where the projected climate bites. On the four-year mean annual minimum, the quantity on which Curreli et al. (2013) reported the communities, the open-dune groups stay above the forested groups throughout. The scraping benefit is expressed on MSL5 as well as on the summer minimum; the clearfell rise is expressed on neither. Between window-ends 2017 and 2023, MSL5 deepened by 105 mm site-wide, a difference between two windows rather than a secular rate, most at the south-western coastal margin (CEH22 −233 mm). Against a five-year window standard error of 75--181 mm by cluster, no single well's change is resolved, and no signal distinct to the scraping or the clearfell appears.

MSL5 as implemented predicts the co-located Ellenberg-F vegetation moisture of van Willegen et al. (2025) between wells (r = +0.83, n = 18); because their spring levels are this network's own readings, this is a processing check rather than an independent validation. An equilibrium wetness index (EWI), derived from the state-space coefficients and climate alone, predicts Ellenberg-F as well (r = 0.80); the two cannot be told apart (Williams p = 0.61), an equivalence within 18 wells rather than a proven identity. Calibrated onto the MSL5 scale, EWI reconstructs open-dune spring levels to 93 mm RMSE, and to 92 mm at wells outside the vegetation set, indicating that dynamics-only coefficients encode ecohydrological state. It is scoped to the open dune (the forest is held out, RMSE 125 mm), and its practical advantage is a shorter required record. The modelled water table is also tested in space against the Sentinel-2 archive: over 43 cloud-free winter scenes (2016--2026) the near-infrared wetted area of the open slack floor (306.97 ha, forest excluded) rises monotonically with the modelled median level (wet floor R² = 0.77, open water R² = 0.71), and the SSM level driven through these area--level curves reproduces the observed wet-floor history out of sample (n = 238 months; R² = 0.80, median modelled:observed ratio 0.96). It is the study's only spatial, out-of-sample test of the water table, and an aggregate one over the warren floor rather than a per-slack map.

The P_flood threshold equations, seasonal prediction equations and scenario framework, together with live EWI and MSL5 monitoring, are implemented as interactive tools hosted on the Newborough Warren Groundwater Research project page. The monitoring evidence places the clearfell rise in the winter months at the felled well, and in its first three years, not in the summer months or in summer minimum depth, where felled and unfelled wells track each other. The operational domain for direct hydrological intervention lies in targeted scraping in the C1/C2 zone, where P_flood thresholds remain achievable (rainfall multiplier m_P \< 1.5), against a climate trajectory that is the binding constraint on all outcomes. The intervention window is measured in one to two decades.

<div>

# 

# 

# 

# 

# 

# 

# 

# 

</div>

<div>

</div>

<div>

</div>

<div>

</div>

<div>

</div>

<div>

</div>

<div>

</div>

<div>

</div>

<div>

</div>

<div>

</div>

<div>

</div>
