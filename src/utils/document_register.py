"""document_register.py — the numbers the documents quote that no script computes and config does not hold.

Martin, 2026-11-29: "every number should be a field and traceable ... untracked numbers discarded"; on years, "every
year a field". A historical date, a survey's years, a count of the site that no script emits (and that is not a
literature value, which stays traced by its citation) is registered here, once, with where it is documented, and the
documents bind it as a field like any committed value (tools/cite_check.CONSTANT_SOURCES reads this module).

One constant per number: NAME = value  # where it is documented. No pipeline script imports this module, so a change
here re-runs nothing. Entries are added from the reading pass's `register` decisions
(working/updates/numbers_2026-11-29/*/DECISIONS_*.csv), checked before they land.
"""
__version__ = "1.2.0"  # 2026-12-15 (N12b): REPLANT_2002_YEAR from NRW FRP Map 2. Additive. Was "1.1.0"  # 2026-11-29: filled from the reading pass, wave 1 (Martin: "carry on with the register"); synonyms merged (ALIASES in working/updates/numbers_2026-11-29/register_aliases.csv); held: the first planting year (1947/1948), the dune-system area, four dated frames.

BOREHOLE_SAT_THICKNESS_MAX_M = 12.8  # saturated thickness at the four site boreholes, the largest lower bound ("more than 12.8 m"): Supplementary Material Table S2.1
BOREHOLE_SAT_THICKNESS_MIN_M = 3.65  # saturated thickness at the four site boreholes, minimum: Supplementary Material Table S2.1 (site borehole logs)
BROADLEAF_BLOCK_FELLING_YEAR = 1993  # config.py, broadleaf restock commentary: "The broadleaf restock block (data/geo/broadleaf_restock.kml) was felled 1993, restocked 1995" (D-082, Martin 2026-08-29)
BROADLEAF_RESTOCK_YEAR = 1995  # config.py commentary at BL_CANOPY_FRACTION (restock year 1995, Martin's ruling 2026-08-29, D-082); KML layer Broadleaf_conversion_1995 (data/geo/broadleaf_restock.kml)
CURRELI_SURVEY_FIRST_YEAR = 2007  # Curreli et al. (2013) quadrat survey years 2007-2010; config.CURRELI_WINDOW_END_YEAR (2010) and its comment (hydro years 2007-2010)
DEM_GRID_COLS = 160  # src/19_spatial_groundwater.py: module constant DEM_GRID_COLS = 160
DEM_GRID_ROWS = 110  # src/19_spatial_groundwater.py: module constant DEM_GRID_ROWS = 110
DGPS_SURVEY_YEAR = 2010  # the differential-GPS ground survey by the author and Curreli: 01_report_numbers elev_n_dgps note ("author and Curreli, 2010")
DROUGHT_2006_2012_FIRST_YEAR = 2006  # the 2006–2012 drought of the record (the same span as config ACT_PERIODS["2006_2012"], chosen as the pre-intervention window; the drought itself is not a setting); and the end year
DROUGHT_SUMMER_2018_YEAR = 2018  # the severe 2018 summer drought: a dated event of the record (Section 4.1; Petalophyllum survey cited in the sentence)
ENVELOPE_EXCLUDED_WET_YEAR = 2006  # config.py comment on ENVELOPE_WET_YEARS ("2006 excluded")
FELLING_1998_YEAR = 1998  # the 1998 felling/replant block north of the clearfell: data/geo/felling_1998_*.kml (config E8E_CANOPY_REGION "felling_1998_1"); 01_locations in_1998_replant / dist_1998_replant_m
REPLANT_2002_YEAR = 2002  # the 1993-felled blocks north of the clearfell (data/geo/felling_1998_1/2/3) were replanted in 2002: NRW Newborough Forest Resource Plan Map 2 (2024), sub-compartments b CP 2002, e CP 2002, d SP 2002 (Martin 2026-12-15, N12b: "Follow the map for all three blocks"); CEH16 and NW10 keep FELLING_1998_YEAR
FORECASTER_DOT_R = 10  # src/forecaster_template.html: const DOT_R = 10
FORECASTER_DOT_R_SELECTED = 14  # src/forecaster_template.html: const DOT_R_SELECTED = 14
FORECASTER_GUTTER_PX = 6  # src/forecaster_template.html: .resizer {flex:0 0 6px}
FORECASTER_HILLSHADE_OPACITY = 0.85  # src/forecaster_template.html: the hillshade <image ... opacity="0.85"> in renderMap() (line ~1527)
FORECASTER_MAP_PAD_PX = 30  # src/forecaster_template.html: const MAP_PAD = 30
FORECASTER_MAP_W = 1000  # src/forecaster_template.html: const MAP_W = 1000 (viewBox width)
FORECASTER_MP_SLIDER_MAX = 2.0  # src/forecaster_template.html: rainfall-slider max="2.0"
FORECASTER_MP_SLIDER_MIN = 0.6  # src/forecaster_template.html: <input type="range" id="rainfall-slider" min="0.6" max="2.0" step="0.05">
FORECASTER_PANEL_MIN_PX = 200  # src/forecaster_template.html: setupResizer, Math.max(200, Math.min(900, ...))
FORECASTER_STACK_BREAKPOINT_PX = 960  # src/forecaster_template.html: @media(max-width:960px)
FORECASTER_WEAK_R2 = 0.5  # src/forecaster_template.html: weakCaveat = (r2 < 0.5) in renderForecasts (lines ~2062, 2105)
HILLSHADE_COLS = 1100  # src/19_spatial_groundwater.py: module constant HILLSHADE_COLS = 1100
HILLSHADE_ROWS = 750  # src/19_spatial_groundwater.py: module constant HILLSHADE_ROWS = 750
LIDAR_DTM_RESOLUTION_M = 2  # data/geo/GEO_PROVENANCE.md: newborough_dem.tif, the NRW LiDAR DTM, on a 2 m grid
NETWORK_EXTENSION_YEAR = 2010  # the 2010 expansion of the dipwell network (install dates in the well metadata; clearfell_common PRE_FELL_START = 2011-01 is "the first full year clear of the 2010 install ramp")
NRW_DTM_RMSE_M = 0.15  # NRW stated vertical accuracy of the LiDAR DTM on open ground (product specification; data/geo/GEO_PROVENANCE.md cites the product) - Martin to confirm the source document
NW10_CANOPY_CLOSURE_YEAR = 2022  # field observation of the broadleaf block approaching canopy closure (report11 NW10 limitation); config comment on BL_CANOPY_FRACTION says full canopy by 2025 - Martin to confirm th
OS_1899_SHEET_PUBLISHED_YEAR = 1901  # data/geo/GEO_PROVENANCE.md (same entry; "1901, not 1900, against a revision date of 1899")
OS_1899_SHEET_REVISED_YEAR = 1899  # data/geo/GEO_PROVENANCE.md ("OS Anglesey XXV.NW, revised 1899, published 1901")
RANWELL_LEVELLING_YEAR = 1951  # Ranwell levelled his pipes to Ordnance Datum in 1951 (Ranwell, 1959); a survey year, not a setting
RANWELL_RESURVEY_YEAR = 1953  # the 1953 re-survey of the mobile-dune sites (Ranwell, 1959)
RIDGE_CONTOUR_M_AOD = 20  # the DEM contour that demarcates the bedrock ridge forming the northern boundary of the study area (report7 Study Site; study area drawn on the DEM catchments, D-203)
RIDGE_MASK_THRESHOLD = 1.0  # src/19_spatial_groundwater.py: module constant RIDGE_MASK_THRESHOLD = 1.0 (m)
SCATTER_DIM_ALPHA_PCT = 20  # src/14_climate_projections.py: the other wells take the colour + '33', a hex alpha of 0x33 = 51/255 = 20 %
SCATTER_HIGHLIGHT_RADIUS_PX = 13  # src/14_climate_projections.py: scatter pointRadius 13 for the matched well
SCENARIO_SY_FLOOR_C1 = 0.06  # src/19_spatial_groundwater.py: module constant SY_FLOOR[1] = 0.06
SCENARIO_SY_FLOOR_OTHER = 0.12  # src/19_spatial_groundwater.py: SY_FLOOR[2..5] = 0.12
SCRAPE_BENEFIT_DEEP_M = 0.22  # planning assumption D-201: the benefit of a deeper scrape, SD16_REC - SD16 (config comment on SD16_REC)
SCRAPE_BENEFIT_STANDARD_M = 0.14  # planning assumption D-201: the water-table benefit of a single standard scrape, SD15b_REC - SD15b (config comment on SD15b_REC)
SHORELINE_1899_GEOREF_N_GCP = 27  # data/geo/GEO_PROVENANCE.md ("from 27 ground control points"); config comment above SHORELINE_1899_GEOREF_RMSE_M
SHORELINE_1899_GEOREF_RMSE_TRIMMED_M = 3.27  # data/geo/GEO_PROVENANCE.md ("RMSE 5.95 m - 3.27 m" with two outliers excluded); config comment above SHORELINE_1899_GEOREF_RMSE_M
SHORELINE_EPOCH_2006_YEAR = 2006  # shoreline epoch digitized from dated aerial imagery: data/geo/GEO_PROVENANCE.md (coast lines) and the from_epoch / to_epoch of 40_01_epoch_series.csv
SHORELINE_EPOCH_2009_YEAR = 2009  # data/geo/coast2009.kml
SHORELINE_EPOCH_2017_YEAR = 2017  # shoreline epoch digitized from dated aerial imagery: data/geo/GEO_PROVENANCE.md (coast lines) and the from_epoch / to_epoch of 40_01_epoch_series.csv
SHORELINE_EPOCH_2021_YEAR = 2021  # shoreline epoch digitized from dated aerial imagery: data/geo/GEO_PROVENANCE.md (coast lines) and the from_epoch / to_epoch of 40_01_epoch_series.csv
SHORELINE_EPOCH_2026_YEAR = 2026  # shoreline epoch digitized from dated aerial imagery: data/geo/GEO_PROVENANCE.md (coast lines) and the from_epoch / to_epoch of 40_01_epoch_series.csv
STREAMS_CHANNEL_THRESHOLD_CELLS = 4000  # QGIS 3.34.4 GRASS r.watershed run that made data/streams.kml (SI S14; data/geo/GEO_PROVENANCE.md)
STREAMS_MIN_CONTRIBUTING_AREA_HA = 1.6  # the threshold above on the 2 m DEM: 4000 × 4 m² = 16,000 m² = 1.6 ha (SI S14)
STREAMS_MIN_CONTRIBUTING_AREA_M2 = 16000  # 4000 cells × 4 m² on the 2 m DEM (SI S14)
TRANSECT_TROUGH_YEAR = 2012  # the deep trough of the transect hydrographs, Figure 38(a) (10g_02_clearfell_transect.png); a year read from the record, not held by a script
VIEWER_B2_SLIDER_MIN = 0.5  # src/19_spatial_groundwater.py: sB2_w/sB2_s <input type="range" min="0.5" max="2" step="0.01">
VIEWER_BASEMAP_SLIDER_MAX = 2  # src/19_spatial_groundwater.py: <input type="range" min="0" max="2" step="0.05" id="sBg">
VIEWER_BASEMAP_SLIDER_STEP = 0.05  # src/19_spatial_groundwater.py: the sBg slider, step="0.05"
VIEWER_CANVAS_H_PX = 440  # src/19_spatial_groundwater.py: viewer CSS .mapwrap{... height:440px}
VIEWER_CANVAS_W_PX = 640  # src/19_spatial_groundwater.py: viewer CSS .mapwrap{width:640px; ...}
VIEWER_CLIMATE_SLIDER_MAX = 1.5  # src/19_spatial_groundwater.py: the same sliders, max="1.5"
VIEWER_CLIMATE_SLIDER_MIN = 0.5  # src/19_spatial_groundwater.py: sP_w/sP_s/sPET_w/sPET_s <input type="range" min="0.5" max="1.5" step="0.01">
VIEWER_CLIMATE_SLIDER_STEP = 0.01  # src/19_spatial_groundwater.py: the same sliders, step="0.01"
VIEWER_EMIN = 240200  # src/19_spatial_groundwater.py: module constants VIEWER_EMIN, VIEWER_EMAX = 240200, 243700
VIEWER_HILLSHADE_ALPHA = 0.6  # src/19_spatial_groundwater.py: module constant VIEWER_HILLSHADE_ALPHA = 0.60, the sBg starting value
VIEWER_HILLSHADE_GREY_LEVELS = 64  # src/19_spatial_groundwater.py: module constant VIEWER_HILLSHADE_GREY_LEVELS = 64
VIEWER_IDW_DEXACT_M = 5  # src/19_spatial_groundwater.py: viewer JS idw(), DEXACT = 5
VIEWER_IDW_DMIN_M = 10  # src/19_spatial_groundwater.py: viewer JS idw(), DMIN = 10
VIEWER_IDW_K = 8  # src/19_spatial_groundwater.py: viewer JS idw(), K = Math.min(8, pts.length)
VIEWER_IDW_POWER = 1  # src/19_spatial_groundwater.py: viewer JS idw(), weight w = 1/d (power 1)
VIEWER_NMIN = 362400  # src/19_spatial_groundwater.py: module constants VIEWER_NMIN, VIEWER_NMAX = 362400, 364800
VIEWER_STACK_BREAKPOINT_PX = 640  # src/19_spatial_groundwater.py: viewer CSS @media(max-width:640px)
WG_LIDAR_SURVEY_FIRST_YEAR = 2020  # paths.DATA_DEM_WIDE_10M (data/geo/lidar_wg_2020_22_10m.tif): Welsh Government LiDAR 2020–22, built by tools/build_wide_dem.py

