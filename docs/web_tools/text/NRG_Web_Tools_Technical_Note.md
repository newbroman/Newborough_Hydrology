<!-- GENERATED MIRROR of docs/web_tools/NRG_Web_Tools_Technical_Note.odt — do not edit. source-sha256=f6d57c6a689cddf9 pandoc=3.1.3 -->
<!--      Regenerate with: python3 tools/refresh_mirrors.py -->

**Newborough Warren**

Interactive Web Tools

**Technical Note**

*Model Equations · Data Architecture · Rendering*

Hollingham (2026)

October 2026

**Part A**

**Groundwater Flooding Forecaster**

# A1. Overview

Document version --- updated 2026-12-30.

The Groundwater Flooding Forecaster (forecaster.html) is a single-page application built from a Jinja-style template (forecaster_template.html) and a JSON data bundle injected by Script 11b (11b_spatial_thresholds.py, v1.31.0). From the May 2026 simplification onwards, the forecaster presents the report's cluster-block equations (Tables 6, 7, and 10) with inline value substitution. From v1.2.0 it additionally presents an ecohydrology block (EWI, tiered EbF, and live MSL5 --- see A11). The per-well SSM iteration path (ssmIterate, horizonMonths, FORECAST_SOURCE tabs, and per-well SSM/P_flood coefficient exports) has been removed.

# A2. Data Bundle Structure

  ----------------------- -----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
  **Key**                 **Contents**
  cluster_coeffs          Per-cluster: label, peak_month, trough_month, P_flood slope A and intercept B, P_clim_total_mm, horizon_months, monthly_clim (12-month depth climatology). Five cluster groups, keyed C1--C5: C3 holds C3o and C5 holds C3f, the Western Dune's open and forest wells.
  block_tf                Seasonal transfer-function coefficients (b1, b2, c, R²) for each geographic block, split into winter and summer sub-models. Each block lists its member clusters.
  P_clim / PET_clim       Monthly climatological precipitation and PET (mm), keyed 1--12, 2005--2026 means: precipitation from the warren\'s rain record (01_rain_record.csv: Llanfaglan\'s gauge, RAF Valley\'s where Llanfaglan has no reading, both scaled to the warren\'s total) and PET from RAF Valley\'s temperature.
  winter_climatology_mm   Mean Oct--Mar cumulative rainfall in the warren\'s rain record (about 610 mm), the denominator for m_P. The bundle also carries valley_rain_factor (1.16), the ratio of the warren\'s rain to RAF Valley\'s.
  wells                   Array of well objects with: name, display_name, E/N (OSGB), ground_elev, cluster, nearest_cluster_only, default_h_prev, default_h_max, and (from the simplification) monthly_clim (per-well 12-month depth climatology), trough_month, and peak_month.
  base_layer              Map extent (OSGB: E 240100--243900, N 362100--365900 --- a 3800 m × 3800 m square), Base64 hillshade PNG, and KML feature polylines with styling.
  ----------------------- -----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

# A3. Model Equations

The forecaster now presents only three equations: the winter-peak transfer function of Hollingham (2026), Hydrological response of a coastal dune aquifer to plantation clearfell and dune scraping (unpublished), and the summer-minimum transfer function and the P_flood linear form of the technical report on the project site, Hollingham (2026), Hydrogeological Dynamics, Behavioural Clustering and Management Intervention Analysis (unpublished), Tables 7 and 10, which no paper yet carries. Per-well SSM iteration has been removed.

## A3.1 Block transfer functions

Forecast 1 (winter peak; Hollingham (2026), Hydrological response of a coastal dune aquifer to plantation clearfell and dune scraping (unpublished)):

**h_peak = a_P · P_winter + a_h · h_min(summer) + intercept**

Forecast 2 (summer minimum; technical report, Table 7):

**h_min = a_P · P_summer + a_h · h_max(winter) + intercept**

For the summer equation R² ranges from 0.60 (Lake Edge) to 0.94 (Forest); for the winter equation it is lowest at Lake Edge, just above one half. When R² \< 0.50 the forecast card displays a low-explanatory-power caveat. P_winter is the climatological Oct--peak_month total scaled by m_P; P_summer is the climatological Apr--Sep total (always at m_P = 1.00).

## A3.2 P_flood linear form (technical report, Table 10)

Forecast 3 (cumulative rainfall to slack floor):

**P_flood (mm) = A · d_w + B**

where d_w is depth below ground (m, positive), A is slope (mm/m), and B is intercept (mm). The result is normalised as m_P = P_flood / P_clim_total.

# A4. Cluster and Block Mapping

  ------------- ---------------------------- ---------------- ---------- -------------
  **Cluster**   **Label**                    **Block TF**     **Peak**   **Horizon**
  C1            Lake Edge                    Lake_Edge        Jan        4 mo
  C2            Dune                         Eastern_Block    Feb        5 mo
  C3            Western Dune, open (C3o)     Western_Block    Feb        5 mo
  C4            Main Forest                  Forest           Feb        5 mo
  C5            Western Dune, forest (C3f)   Coastal_Forest   Feb        5 mo
  ------------- ---------------------------- ---------------- ---------- -------------

# A5. Per-Well Monthly Climatology

Script 11b reads 01_wells_clean.csv and computes a 12-month depth climatology per well (mean depth below ground for each calendar month). These are injected as monthly_clim, trough_month, and peak_month fields on each well object. The cluster_coeffs also receive their own monthly_clim (cluster-average depths), trough_month, and peak_month. The forecaster's renderWellMeta function renders two stacked tables --- per-well first, then cluster --- each labelled by the entity's own trough and peak months (which may differ).

# A6. Two-Input Architecture

The sidebar contains two separate depth inputs, each driving a distinct forecast. This split resolves an ambiguity in earlier versions where a single "observed depth" field was silently used as both the summer minimum (for Forecast 1) and the current depth (for Forecast 3), which confused users whose today's reading was not their summer minimum.

-   current-depth-input: feeds Forecast 3's d. Default: coeff.monthly_clim\[currentMonth\] (cluster's long-term depth for the current calendar month), falling back to default_h_prev if no monthly climatology.
-   summer-min-input: feeds Forecast 1's h_min. Default: default_h_prev (cluster's long-term summer minimum).

Both inputs fire a shared onDepthInput handler that calls renderForecasts. selectWell() populates both from cluster defaults when the user picks a well. Forecast 2 continues to use default_h_max (cluster-mean winter peak) with no user input.

# A7. Timing Note Logic

Forecast 1 includes an amber timing note when the current calendar month falls before the cluster's trough_month (the month in which the summer minimum is typically reached). The inWinterSeason() function walks the calendar from trough_month towards March; if the current month is reached before March, the minimum has been observed. If not, the note reminds the user when this year's minimum is typically reached and that the summer-min input currently holds the long-term default.

# A8. Live Met Office Integration

On initialisation, loadLiveData() fetches RAF Valley station data and multiplies its monthly rainfall by valley_rain_factor, which puts the live rain on the record the models were fitted to. The parser handles estimated values (asterisk-suffixed) and missing data ("\-\--"). buildLiveBanner() computes Oct--Mar cumulative totals for current and prior hydrological winters, deriving λ = observed / climatological. The display adapts by calendar month (Oct--Dec emphasises the previous winter; Jan--Apr the current; May--Sep the most recently completed).

If the fetch fails, a manual fallback modal accepts pasted valleydata.txt and parses it identically.

# A9. Map Rendering

The map uses a square SVG viewBox (1000 × 1000) matching the square base-layer extent (3800 m × 3800 m, OSGB E 240100--243900, N 362100--365900). The project() function linearly maps OSGB coordinates to SVG space with 30 px padding. preserveAspectRatio is set to xMidYMin meet, top-aligning the content. The legend overlays the top-left corner; the rainfall slider overlays the top-right.

Rendering layers: (1) Base64 hillshade PNG at 85% opacity, (2) KML polylines/polygons clipped to the plot area, (3) well dots (r=10, r=14 when selected) coloured by P_flood category, re-rendered on every slider change.

Note for maintainers: MAP_W and MAP_H control only the SVG viewBox, not the geographic extent. The geographic extent comes from DATA.base_layer.extent. If one changes without the other, project() independently stretches each axis, distorting the hillshade. Keep viewBox aspect = base-layer aspect. Currently both are square (1:1).

# A10. Resizable Panels

The main layout uses CSS flex with 6 px draggable gutters between the sidebar, map, and forecast panel. setupResizer() attaches mouse and touch handlers; dragging sets the adjacent panel's flex-basis within a 200--900 px range. Widths persist via localStorage (keys nb-panel-width-sidebar and nb-panel-width-panel). On screens narrower than 960 px, panels stack vertically and gutters are hidden.

# A11. Ecohydrology Block (EWI, EbF, MSL5)

From forecaster v1.2.0 the well-details panel carries an ecohydrology block alongside the cluster-block forecasts. Three indices are shown when the supporting feeds are present:

Equilibrium Wetness Index (EWI) --- a dynamics-only index of the well\'s equilibrium wetness state (in metres below ground; a higher, shallower value means wetter), reconstructed from the well\'s state-space (SSM) coefficients and independent of MSL5. It is read from forecaster_indices.json and shown as an Equilibrium wetness index (EWI) row. Because it derives from the coefficients alone it needs a shorter record than a measured spring-level series; it is scoped to the open dune and degrades in the forest.

Ellenberg-F (EbF), tiered --- a projected Ellenberg-F moisture value, also from forecaster_indices.json, tagged by tier (measured, projected, or extrapolated) to indicate how far it is inferred beyond the calibrated set.

Five-year mean spring level (MSL5) --- the latest MSL5 for the well, read from the living hub feeds (latest_readings.json, forecaster_msl5.json) with a well → cluster → climatology fallback, and shown with an inline source / as-of label so the currency of the value is visible.

Feeds are optional. If they do not load (for example the standalone file opened offline) the block falls back to climatology exactly as before; when a feed is present the forecast month follows its as_of round (v1.1.1). The per-well row is skipped gracefully for extended-network wells whose records are too short to carry a climatology.

# A12. Build Provenance

Script 11b assembles block transfer-function coefficients (Tables 6/7/10), cluster metadata, per-well monthly climatology (from 01_wells_clean.csv), hillshade, KML features, and the rainfall and PET climatology into a single .html file from the forecaster_template.html template. Google Fonts (Libre Baskerville, Source Sans 3, JetBrains Mono) are the only external resource; the tool degrades gracefully without them.

**Part B**

**Hydrological Scenario Viewer**

# B1. Overview

The Scenario Viewer (scenario_viewer.html) is generated by Script 19 (19_spatial_groundwater.py, v2.45.3). All computation is client-side JavaScript; no server requests are made after the initial page load.

# B2. Physical Constants

  ------------------------------------- ---------------------------------------------------------------------------------------------------------------------------
  **Parameter**                         **Value and source**
  Hydraulic conductivity K              6 m/day (Betson et al. 2002)
  Forest interception (Corsican pine)   24% (Freeman 2008; Hollingham (2026), Recharge, interception and storage in a dune aquifer (unpublished))
  Broadleaf interception (deciduous)    15% annual mean (Komatsu et al. 2011)
  Sy floor (C1 / C2--C5)                6% / 12% (apparent specific yield: Hollingham (2026), Recharge, interception and storage in a dune aquifer (unpublished))
  Ridge mask threshold                  1.0 m
  Excluded wells                        ceh12 (bedrock), ceh15 (forest slack edge)
  ------------------------------------- ---------------------------------------------------------------------------------------------------------------------------

# 

# B3. Δh Model Equation

The Δh model is the fitted-level state-space model of Hollingham (2026), One model for a dune water table (unpublished). For each well, baseline equilibrium net recharge is:

**net₀ = b₁ · P_eff₀ − b₂ · PET₀ − b₃ · \|h\|**

Under a scenario:

**net_sc = b₁ · P_eff_sc − b₂_sc · PET_sc − b₃ · \|h\|**

where P_eff_sc = P × sP + P × sP × (I₀ − I_scenario) at forest wells (a rainfall change applies to gross rainfall, because b₁ was fitted on gross rainfall, D-238; only a change of canopy adds the interception term), PET_sc = PET × sPET, and b₂_sc = b₂ × sB₂ (where sB₂ is now season-specific: sB2_w for winter, sB2_s for summer). The per-well Δh = net_sc − net₀. For the annual season, Δh is the unweighted mean of winter and summer values (each computed with their respective seasonal sB₂). In this one-month form the b₃ drainage term cancels in the difference. The viewer\'s default response is instead the sustained level change, on Model B or Model A: the monthly forcing change (a port of model_utils.climate_forcing_change_12) is passed through each well\'s sustained monthly response on its paired coefficient set, and b₃ sets the equilibrium rather than cancelling.

# B4. Scenario Parameter Sets

The UKCP18 presets follow Hollingham (2026), One model for a dune water table (unpublished); the clearfell, thinning and broadleaf presets and the felled well's β₂ change follow Hollingham (2026), Hydrological response of a coastal dune aquifer to plantation clearfell and dune scraping (unpublished). From v2.6.0, the β₂ scaling is seasonally resolved: separate sB2_w (winter) and sB2_s (summer) multipliers replace the former per-cluster sB2_c4/sB2_c5 controls. Both are applied identically to C4 and C3f.

  -------------- ---------- ---------- ------------ ------------ ------------------ ----------- -----------
  **Scenario**   **sP_w**   **sP_s**   **sPET_w**   **sPET_s**   **I_c4/c5**        **sB2_w**   **sB2_s**
  Baseline       1.00       1.00       1.00         1.00         0.24               1.00        1.00
  UKCP18 2050s   1.10       0.85       1.05         1.20         0.24               1.00        1.00
  UKCP18 2080s   1.20       0.70       1.10         1.35         0.24               1.00        1.00
  Clearfell      1.00       1.00       1.00         1.00         0.24 / per run\*   1.00        1.00
  Broadleaf      1.00       1.00       1.00         1.00         0.24               0.882†      1.075†
  Thinning       1.00       1.00       1.00         1.00         0.24 / per run\*   1.00        1.00
  -------------- ---------- ---------- ------------ ------------ ------------------ ----------- -----------

\** Clearfell and thinning change no β₂. The clearfell returns a share of the canopy's interception as recharge, 12%, the share that reproduces the step observed at the felled well (clearfell_return_fraction() in clearfell_common.py, computed on each run). That step is an inconclusive trial. A thinning returns a share of it in proportion to the canopy removed; the preset assumes 50% of the canopy removed. Both act at C3f wells only: C4's drainage coefficient is not identified, so no level is given there. Exact values vary with each pipeline run.*

*† Broadleaf sB2 values derive from the Script 21 deciduous phenology profile: winter 0.882× reflects reduced transpiration during the leaf-off period, summer 1.075× reflects elevated transpiration during the growing season. This seasonal split is new in v2.6.0.*

# B5. Spatial Interpolation

The map surface uses inverse-distance-weighted (IDW) interpolation with power 1 and k = 8 nearest neighbours. A minimum distance floor of 10 m prevents singularities; points within 5 m of a well return the well's exact value. Interpolation is constrained to the site boundary polygon.

In depth mode, a DEM grid (160 × 110 cells) provides the ground surface. Depth = DEM elevation minus IDW head. Ridge masking suppresses rendering where DEM exceeds the IDW-interpolated DEM surface by \> 1.0 m.

# B6. Data Bundle

-   WELLS: well objects with name, cluster, coordinates, seasonal heads, Sy, DEM ground elevation, and two coefficient sets --- the comparison-window fit (b1, b2, b3, from 03_master_data.csv) and the whole-record fit (b1f, b2f, b3f, from 03_15_per_well_window_sensitivity.csv) --- with the β₃ p-value on each basis (p3w, p3f).
-   POLYS: KML polygons (site boundary, forest, clearfell, broadleaf, lake) and tracks, the eighteen linear features read from Features.kml as {name, pts} records.
-   CLIMATE: seasonal baselines (P/PET), cluster heads, cluster betas, monthly climatology.
-   DEM_GRID: downsampled elevation grid for ridge masking and depth mode.
-   HILLSHADE: Base64 PNG (1100 × 750 px), site-masked, quantised to 64 grey levels and emitted opaque; the viewer blends it at draw time under the Basemap slider.

# B7. Viewer Extent

Fixed at E 240200--243700, N 362400--364800 (OSGB36), covering all 77 wells. Canvas default 640 × 440 px, resizable. A parallel CSV (19_scenario_summary.csv) mirrors the viewer's calculations for the manuscript.

# B8. Build Provenance

Script 19 assembles data from Scripts 01, 02, 03 (both 03_master_data.csv and 03_15_per_well_window_sensitivity.csv) and 18, together with the Script 10e β₂ multipliers loaded through clearfell_common (the felled well\'s Impact-tier multiplier, load_clearfell_impact_b2_multiplier), the Model B and Model A coefficient sets (03_16_model_b_persistence.csv, 03_03_cluster_mechanistic_coefficients.csv) and the site GIS layers --- the DEM and the site boundary, clearfell, broadleaf restock and Features KML files. Script 26b's per-well projection table is read as a cross-check target, not as an input. Constants come from utils/config.py, including the cluster labels and the UKCP18 multipliers; nothing is restated as a literal.

Coefficient-basis toggle. The viewer embeds both coefficient sets per well and switches client-side (D-034). setBasis() sets one BASIS flag read by wB() for the per-well layer and clB() for the cluster layer, so the two cannot disagree --- the mixed state fixed in v2.11.2, where the full-record coefficients never reached the embedded WELLS array. The toggle applies to the one-month response only, where Whole record is the default; the sustained responses use each well\'s comparison-window fit (projection_coefficient_sets) and disable it. Button labels and tooltips are built by basis_labels() from fit_start and fit_end in 03_15 rather than typed, so they cannot drift from the fits; an output directory predating those columns still renders, undated, with a warning. Selecting the recent basis raises a note assembled from CLIMATE.sig_counts, because on that basis several clusters --- C4 above all --- have a drainage term the data cannot distinguish from zero.

Basemap strength. From v2.12.0 the hillshade PNG is emitted opaque and blended at draw time rather than with alpha baked in at encoding, starting at VIEWER_HILLSHADE_ALPHA. The slider (sBg) spans 0 to 2 in steps of 0.05, shown as 0 to 200 per cent. Up to 1 the value is globalAlpha; above 1 the image is drawn again with globalCompositeOperation set to multiply at alpha (value − 1), which darkens the shaded faces without flattening the lit ones. Both globalAlpha and the composite mode are restored afterwards. Quantisation rose from 32 to 64 grey levels at the same time, since banding invisible at low strength shows at full.

Linear features. kml_to_bng already read LineStrings from Features.kml but had nowhere to put them. From v2.13.0 the eighteen linear features are carried as POLYS.tracks and drawn as a separate "Paths and lines" layer, checkbox chkTrk, off by default. They are open polylines and so are drawn directly rather than through dpoly(), which closes its path; the layer is deliberately separate from the KML polygon toggle because the lines are ground reference features, not analysis units.

**Part C**

**Seasonal Extremes Scatter**

# C1. Overview

The seasonal extremes scatter (14_seasonal_extremes_scatter.html) is generated by Script 14 (14_climate_projections.py, v1.18.0). It reads per-well summary statistics from the well network table (00_02_well_network_summary.csv) and cluster assignments from 02_cluster_stats.csv.

# C2. Data Sources

-   Mean_Summer_Min_m: mean of annual summer (Apr--Sep) minimum water-table depths, 2005--2026, per well. Values in metres below ground (negative = below).
-   Mean_Winter_Max_m: mean of annual winter (Oct--Mar) maximum depths, computed identically.
-   Cluster: from 02_cluster_stats.csv. Unmatched wells labelled "UNKNOWN".

# C3. Threshold Definitions

Ecological thresholds from Curreli et al. (2013), imported from utils/config.py:

  ---------------- --------------- ----------------------------------------------------------------------------
  **Constant**     **Value (m)**   **Meaning**
  SD15b (summer)   0.61            Summer minimum viability limit for wet dune slack.
  SD16 (summer)    0.98            Summer minimum viability limit for dry dune slack.
  SD15b_WINTER     −0.21           Winter maximum flooding level for wet slack (negative: above the surface).
  SD16_WINTER      0.25            Winter maximum flooding threshold for dry slack.
  ---------------- --------------- ----------------------------------------------------------------------------

# C4. Chart Implementation

Uses Chart.js 4.4.1 from cdnjs. Well data serialised as JSON point objects. A custom plugin (thresholdPlugin) draws the four threshold lines after the scatter data. The search mechanism rebuilds datasets with modified colours and radii: matched well in orange (#ff6600) at radius 13, others at 33% opacity.

# C5. Cluster Styling

Colours, labels, and markers defined in utils/config.py (CLUSTER_COLOURS, CLUSTER_LABELS, CLUSTER_MARKERS) as the single source of truth. Four clusters under the k = 4 partition (Hollingham (2026), Mapping a sand-dune aquifer with hydrographs (unpublished)), shown as five groups: C1 Lake Edge, C2 Dune, C3o and C3f (the Western Dune's open and forest wells, keyed 3 and 5), C4 Main Forest.

# C6. Build Provenance

Script 14 also produces static PNG figures (summer trajectory, winter flooding, stacked two-panel), a summer trend CSV, annual extremes CSV, and winter exceedance summary. The scatter HTML is an additional interactive output complementing these. tool1

# References

Hollingham, M. (2026) One model for a dune water table: what a monthly linear-reservoir model fitted to dipwell levels can forecast, and how far to trust it. Unpublished.

Hollingham, M. (2026) Mapping a sand-dune aquifer with hydrographs: units of water-table behaviour at Newborough Warren. Unpublished.

Hollingham, M. (2026) Recharge, interception and storage in a dune aquifer from manual dipwell records at Newborough Warren. Unpublished.

Hollingham, M. (2026) A wet period drained and a canopy closed: what lowered a coastal dune water table in 2009--10. Unpublished.

Hollingham, M. (2026) Hydrological response of a coastal dune aquifer to plantation clearfell and dune scraping: a BACI analysis of a 21-year manual record. Unpublished.

Hollingham, M. (2026) Hydrogeological Dynamics, Behavioural Clustering and Management Intervention Analysis at Newborough Warren Coastal Sand Dune Aquifer, Wales. Unpublished.

Betson, M., Connell, L. and Bristow, C. (2002) Groundwater modelling of Newborough Warren. In: Bristow, C. (ed.) The Impact of Forestry on Coastal Geomorphology at Newborough Warren/Ynys Llanddwyn NNR, SSSI, pSAC. Volume 5: Hydrogeology. Report to the Countryside Council for Wales, Contract FC 73-05-18. Department of Geological Sciences, UCL, and School of Earth Sciences, Birkbeck, University of London.

Curreli, A., Wallace, H., Freeman, C., Hollingham, M., Stratford, C., Johnson, H. and Jones, L. (2013) Eco-hydrological requirements of dune slack vegetation and the implications of climate change. Science of the Total Environment 443, 910--919. https://doi.org/10.1016/j.scitotenv.2012.11.035

Freeman, S. (2008) The hydrological impact of Corsican pine plantation on the dune system at Newborough Warren, Anglesey. BSc (Hons) dissertation, University of Wales, Bangor.

Komatsu, H., Kume, T. and Otsuki, K. (2011) Increasing annual runoff --- broadleaf versus coniferous forests: a meta-analytical review. Hydrological Processes.
