<!-- GENERATED MIRROR of docs/web_tools/NRG_Web_Tools_User_Manual.odt — do not edit. source-sha256=b9a0920e73db40bf pandoc=3.1.3 -->
<!--      Regenerate with: python3 tools/refresh_mirrors.py -->

2

Newborough Warren

Interactive Web Tools

User Manual

Forecaster · Scenario Viewer · Seasonal Extremes Scatter

Hollingham (2026)

October 2026

Part A

Groundwater Flooding Forecaster

# A1. Introduction

Document version --- updated 2026-10-04.

The Groundwater Flooding Forecaster is a self-contained, single-file HTML tool that provides per-well flood-risk assessments for the Newborough Warren dipwell network. It is designed to be opened in any modern web browser, on desktop or mobile, with no installation required.

The forecaster presents its cluster-block transfer functions and P_flood equations directly: the winter-peak function of Hollingham (2026), Hydrological response of a coastal dune aquifer to plantation clearfell and dune scraping (unpublished), and the summer-minimum function and the P_flood equations of the technical report on the project site, Hollingham (2026), Hydrogeological Dynamics, Behavioural Clustering and Management Intervention Analysis (unpublished), Tables 7 and 10, which no paper yet carries. Each is shown with its coefficients substituted inline so the user can audit each calculation. It answers three linked questions for any selected dipwell:

1.  What winter peak water level is expected, given the current summer minimum and a chosen rainfall scenario? (winter-peak transfer function)
2.  What summer minimum follows from the cluster-mean winter peak? (technical report, Table 7)
3.  How much cumulative rainfall is needed to bring groundwater to the slack floor --- P_flood? (technical report, Table 10)

# A2. Opening the Forecaster

Open forecaster.html in a web browser. The page loads instantly because all well data, map geometry, and model coefficients are bundled into the file. No server or internet connection is required for the core functionality.

On first load the tool will attempt to fetch live rainfall data from the Met Office (see Section A5). This requires an internet connection but is optional; the tool falls back to climatological defaults if the fetch fails.

# A3. Interface Layout

The interface is arranged in three panels beneath a header bar and a live-data banner:

  -------------- -----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
  Panel          Purpose
  Left sidebar   Well selection (dropdown grouped by cluster), observed-depth input, and well details: coordinates, elevation, cluster assignment, per-well and cluster long-term depth tables.
  Centre map     Square SVG plan of Newborough Warren showing every dipwell as a colour-coded dot. A hillshade base layer and KML feature overlays provide spatial context. The rainfall-multiplier slider and map legend overlay the top corners.
  Right panel    Three forecast cards for the selected well with inline equations, value substitutions, ecological badges, and a method note. A "Forecasts as of \<Month\> \<Year\>" timestamp appears at the top.
  -------------- -----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

All three panels are separated by draggable 6 px gutters. Drag a gutter sideways to widen or narrow the adjacent panel; your preferred widths persist between visits (stored in the browser's localStorage). On narrow screens (\< 960 px) the panels stack vertically and the gutters are hidden.

# A4. Selecting a Well and Entering Depths

Wells can be selected in two ways:

-   Dropdown menu (left sidebar): wells are grouped by cluster group (keyed C1--C5: C3 holds the Western Dune's open wells, C3o, and C5 its forest wells, C3f) with descriptive labels and well counts. Wells marked with an asterisk (\*) are nearest-type assignments, meaning they sit outside the SSM operational domain and forecasts should be interpreted with caution.
-   Map click: click any dot on the centre map to select that well. The selected well is highlighted with a larger radius.

When a well is selected, two depth inputs in the sidebar are pre-populated from cluster defaults. Each input drives a different forecast:

  ------------------------ -----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
  Input                    Purpose and default
  Current observed depth   Today's dipwell reading. Drives Forecast 3 (P_flood: rainfall needed to lift the water table from this depth to the slack floor). Default: cluster's long-term mean depth for the current calendar month.
  Summer minimum depth     The annual summer trough. Drives Forecast 1 (next winter peak). Default: cluster's long-term summer minimum. The hint explains three options: this year's observed value if known, last year's if available, or keep the long-term default for a "typical year" projection.
  ------------------------ -----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

Editing either input immediately recalculates the relevant forecast. Forecast 2 (following summer minimum) uses the cluster-mean winter peak and takes no user input.

## A4.1 Well details panel

Below the depth input, a well-details section shows the selected well's coordinates, ground elevation, and cluster assignment. Beneath this, two stacked depth tables appear:

-   Well long-term depths: the selected well's own monthly climatology (from 01_wells_clean.csv), showing this month's long-term mean, the summer minimum (labelled by the well's own trough month), and the winter peak (labelled by the well's own peak month). Omitted if the well lacks sufficient record length.
-   Cluster long-term depths: the cluster-average equivalents, using the cluster's trough and peak months.

This lets you compare the individual well's behaviour against its cluster average. Trough and peak months may differ between the well and cluster (e.g. a well may peak in February while its cluster peaks in March).

# A5. Live Met Office Data

On load, the forecaster fetches the Met Office Historic Station Data file for RAF Valley (valleydata.txt). If the fetch succeeds, a banner below the header shows:

-   Cumulative winter rainfall (Oct--Mar) for the current and/or most recently completed hydrological winter.
-   The observed rainfall expressed as m_P, the ratio of observed to climatological winter total.

Two preset links appear above the slider allowing you to set the rainfall multiplier to the live m_P or to the climatological default (m_P = 1.00).

## A5.1 Manual fallback

If the live fetch fails (CORS restriction, no internet, server down), a Retry button and an Enter rainfall manually button appear. The manual option opens a modal where you can paste the full contents of valleydata.txt copied from a browser tab. The parser extracts the same monthly totals and populates the banner identically.

# A6. The Rainfall Multiplier (m_P)

The slider at the top-right of the map controls the assumed winter rainfall multiplier m_P, ranging from 0.60× (dry winter) to 2.00× (exceptional winter). As you drag it:

-   The map dots re-colour in real time to reflect updated P_flood vulnerability.
-   The forecast panel recalculates all three forecasts.
-   A descriptive label updates: Dry winter, Climatological, Wet winter, Very wet winter, or Exceptional winter.
-   

# A7. Understanding the Forecasts

The right panel displays three forecast cards. Each card shows the general form of the equation and its source, then the same equation with values substituted and the result evaluated. A coloured ecological badge and explanatory text accompany each result.

## A7.1 Forecast 1 --- Next winter peak

Uses the block transfer function to predict winter peak depth from the entered summer minimum and assumed winter rainfall. The equation is displayed inline:

h_peak = a_P · P_winter + a_h · h_min + intercept

An amber timing note appears if the current date is before the cluster's trough month (i.e. this year's summer minimum has not yet been observed). The note explains three options: wait for the observation, enter last summer's known value, or keep the long-term cluster mean as a "typical year" projection.

Ecological badge thresholds:

-   SD15b met (green): peak floods to 0.21 m or more above the surface.
-   SD16 only (amber): peak within 0.25 m of the surface but short of 0.21 m above it.
-   Below SD16 (red): peak remains deeper than 0.25 m.

## A7.2 Forecast 2 --- Following summer minimum (technical report, Table 7)

Projects the deepest summer water-table depth from the cluster-mean winter peak and climatological summer rainfall (Apr--Sep). The equation is displayed inline:

h_min = a_P · P_summer + a_h · h_max(winter) + intercept

Ecological badge thresholds:

-   SD15b viable (green): minimum ≤0.61 m below ground.
-   SD16 only (amber): 0.61--0.98 m.
-   Below SD16 (red): deeper than 0.98 m.

## A7.3 Forecast 3 --- P_flood to slack floor (technical report, Table 10)

Calculates the cumulative rainfall (in mm) over the cluster's horizon period needed to bring groundwater from its current depth to the slack floor (0 m). The equation is displayed inline:

P_flood = A · d_w + B

The result is also expressed as m_P, the multiple of climatological rainfall:

-   Achievable (green): m_P \< 1.5 --- reachable in normal to mildly wet winters.
-   Marginal (amber): m_P 1.5--2.5 --- reachable only in wet winters.
-   Unreachable (red): m_P ≥ 2.5 --- effectively unreachable under the current climate.
-   No estimate (grey): no m_P can be computed for the well. These are the three achievability classes of the technical report on the project site, Hollingham (2026), Hydrogeological Dynamics, Behavioural Clustering and Management Intervention Analysis (unpublished), which no paper yet carries; the Forecaster reads the class edges from the pipeline.

## A7.4 Ecohydrology indices (EWI, EbF, MSL5)

Below the three forecasts, the well panel shows up to three ecohydrology indices. Unlike the forecasts, which answer a specific question about a coming season, these describe the well\'s overall wetness state:

Equilibrium Wetness Index (EWI) --- a model-derived index of the well\'s typical equilibrium wetness, expressed as an equilibrium water-table position in metres below ground (a higher, shallower value means a wetter well). Because it comes from the site model rather than a single reading, it is available even where the measured record is short. It is most meaningful on the open dune.

Ellenberg-F (EbF) --- a projected vegetation-moisture value, labelled measured, projected or extrapolated to show how directly it is supported by data.

Five-year mean spring level (MSL5) --- the most recent five-year mean spring water level for the well, shown with the date it is current to (as of a given round) when a live feed is available.

These values update automatically from the project\'s live feed. If the page is offline or opened as a standalone file they fall back to the long-term climatology and the as-of label is omitted; some extended-network wells with short records will not show these rows.

# A8. Reading the Map

The map uses a square viewBox (1000 × 1000) matching the square base-layer extent (3800 m × 3800 m). Well dots occupy a horizontal strip across the middle of the map reflecting their actual geography. Each dot is coloured by P_flood vulnerability:

  -------- ----------------------------- ---------------------
  Colour   Category                      m_P range
  Green    Achievable                    \< 1.5× climatology
  Amber    Marginal (wet winters only)   1.5--2.5×
  Red      Unreachable                   ≥ 2.5×
  Grey     No estimate                   ---
  -------- ----------------------------- ---------------------

The legend and rainfall slider overlay the top-left and top-right corners of the map respectively. The map content is top-aligned within its container; any spare vertical space appears below as sand-coloured background.

# A9. Nearest-Type Assignments

Some wells are flagged with an asterisk (\*) and display a nearest-type assignment notice. These wells sit outside the SSM operational domain and were assigned to the nearest cluster as a best-available estimate. Forecasts for these wells should be treated as indicative rather than precise.

# A10. Practical Tips

-   After selecting a well, check both depth inputs: the current-depth default is the cluster's long-term mean for this calendar month, and the summer-minimum default is the cluster's long-term trough. Edit either to match your actual observations.
-   Use the live m_P preset when available --- it incorporates the actual current-season rainfall.
-   Compare the per-well long-term depths against the cluster averages in the well-details panel; large differences indicate the well behaves atypically within its cluster.
-   The forecaster works entirely offline after the initial page load; you can save the HTML file to a USB stick or phone for field use.
-   Drag the panel gutters to adjust the sidebar, map, and forecast panel widths to suit your screen.

# A11. The Wet-Area Panel and Cell Layer

## A11.1 What the panel shows

For the scenario you have set --- the starting readings, the rainfall multiplier, and today as the starting month --- the panel gives, for each of the next twelve months, the projected median well level across the whole recorded network and two areas in hectares: open water and wet floor. Under each figure is that curve\'s plus-or-minus one sigma band, which is the fit\'s own scatter rather than a confidence interval on the forecast.

The level is the median over every well the page iterates, not a cluster and not a subset, because the curves were fitted against the recorded network\'s monthly median. Clicking a row moves the map layer to that month.

## A11.2 How the two areas are derived

Both come from Sentinel-2\'s near-infrared band, read directly from the public archive, over every usable winter scene between 2016 and 2026. Within each scene, on the slack floors inside the warren boundary, the near-infrared brightness is compared with that scene\'s own clear-floor median, so nothing depends on an absolute brightness that would not travel between dates: open water is at or below 0.50 times that median, and wet floor lies above 0.50 and at or below 0.80 times it.

Each class is scaled up to the whole warren by the fraction of it the scene sees clearly, then fitted against the median well level at the scene\'s date as an exponential, area equals a times the exponential of b times the level. No human classification enters the fit at any point. The current parameters are published in living/wet_area_model.json and are quoted at the foot of the panel with the hash of the model they came from.

The two hand-vetted flood extents, of 24 March 2021 and 30 March 2020, are not in the fit. They say what the classes mean: the vetted extent, which is surface water and damp ground together, falls between the two curves on both dates. Open water at 10 m resolution is the pool core of a flood; the wet-floor class is the shallow flooded and saturated sward around it.

## A11.3 Where the data applies --- the warren only

Everything in this panel and on this layer is the warren study area and nothing else. The Sentinel-2 classes are counted inside the warren boundary; the forest and the remainder of the site are excluded from the measurement altogether, on the open slack floor of the warren, a fixed 306.97 ha mask of 30,697 cells with the planted forest excluded.

Two consequences are worth stating plainly. Every hectare quoted --- open water, wet floor, the sigma bands --- is a hectare of warren, and none of them is a fraction of the site. And on the map, ground outside the dashed boundary has no data: it is not dry ground, it was never measured. The cell grid is a rectangle with a margin, so without the boundary drawn an unmeasured cell and a dry cell look identical. The boundary appears automatically whenever the cell layer is switched on.

## A11.4 The map layer, and what it is not

Ticking Wet-area cells draws the 10 m floor cells in blue for open water and yellow for wet floor. Each cell carries the level at which Sentinel-2 was actually seen to enter that class over 2016 to 2026, and a cell lights when the level you have chosen reaches it.

It is an illustration of the area model on the Sentinel grid. It shows where these classes have appeared at that level before. It is not a prediction of where water will stand, it does not say how deep anything is, and it is not a flood map. Sub-cell water is invisible to it, and each cell\'s switching level is known only to the spacing of the scenes that saw it.

The layer\'s hectares and the panel\'s hectares are different quantities and will not match exactly: the cells are floor-only and unscaled, the curves are whole-warren totals. A few hectares between them is the scaling, not an error. The readout under the layer control gives both figures side by side for exactly this reason.

## A11.5 Choosing the level: Forecast, History and Level

The layer is a function of the median well level and of nothing else, so there are three ways to give it one. Forecast takes a month from the twelve-month projection and is the default. History takes a month from the modelled record, October 2005 to March 2026. Level lets you type a level in metres directly.

In History you also choose between two hindcast modes. Both run the same monthly recurrence over the same climate record and differ only in what they are started from and how often. Mode R, restarted, begins each hydrological year in October from that year\'s observed August-to-September minimum at the wells and runs to the following September; because it is re-seeded annually it follows the record closely, and it is the mode the animation uses. Mode C, continuous, was started once in October 2005 from the wells\' mean summer minimum and has never been re-seeded, so it shows what the model produces from the climate record alone with no help from the readings. Each mode\'s fit against the wells is quoted on the page and comes from the feed, so it moves with a refit.

Mode R is the better fit by construction, and phase 27 requires it to be: if the annual restart did not improve the fit it would not be worth doing. Mode C is the more honest test of the model as a model. Ticking the observed-level box substitutes the month\'s actual median well level for the modelled one, where enough wells were read.

## A11.6 Held --- the fitted range

The curves were fitted over a range of water-table levels which is stated in the panel. Outside it, the panel holds the areas at the range edge, tags the row as held, and the layer freezes there.

This matters most at the wet end. The open-water curve is steep --- a tenth of a metre of level is about half its area --- and extrapolating it upward off the top of the fitted range would produce a confident number with nothing behind it. A run of identical held rows is the page telling you the projection has left the ground the model was built on, not a fault.

## A11.7 Provenance

The panel and the layer both read living/wet_area_model.json, which is written by the sentinel_wet_floor tool from the committed model and is stamped with the hash of the file it came from. That stamp appears at the foot of the panel. If the feed and the page ever disagree, the page says so rather than drawing two fits at once.

Part B

Hydrological Scenario Viewer

# B1. Introduction

The Hydrological Scenario Viewer is an interactive HTML tool that allows you to explore how different climate and management scenarios affect groundwater levels across the Newborough Warren dipwell network. It computes the per-well change in water level under each scenario from the site's fitted state-space model coefficients: by default the sustained change once the scenario has been in force for years, on the intercept form of the model (Model B), with a Response toggle for the same quantity on the published form (Model A) or for the earlier one-month change; wells whose Model B drainage term is not identified (the Main Forest cluster) are withheld under the sustained forms and displays the results as an IDW-interpolated surface map, a cluster-level bar chart, a numeric data table, and summary metric cards.

The viewer is generated by Script 19 (19_spatial_groundwater.py) and contains all data embedded in the file. No server or internet connection is required.

# B2. Interface Layout

  -------------- -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
  Panel          Purpose
  Left sidebar   Scenario presets, climate sliders (winter/summer P and PET multipliers), forestry controls (interception, β₂ scaling), display toggles, and Sy mode selector. A draggable splitter adjusts its width.
  Season tabs    Toggle between Annual, Winter (Nov--Mar), and Summer (May--Sep) views. All forecasts, map, and table update accordingly.
  Map            Canvas-rendered IDW interpolation surface of Δh (or absolute head, or depth-below-surface). Hillshade basemap with KML overlays.
  Bar chart      Per-cluster Δh shown as horizontal bars, coloured red (drying) or blue (wetting).
  Data table     Numeric breakdown per cluster: Δh, scenario head, storage shift, effective precipitation, and PET draw.
  Metric cards   Summary cards for each cluster group (C1, C2, C3o, C4, C3f) and a Forest (C4+C3f) aggregate. Each shows Δh, Sy, and storage shift.
  -------------- -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

On narrow screens (\< 640 px) the layout stacks vertically.

# B3. Scenario Presets

Six preset buttons configure all sliders to physically meaningful combinations:

+--------------+---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
| Preset       | Description                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
+--------------+---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
| Baseline     | Current observed conditions. All multipliers at 1.00, forest interception at 24% (Corsican pine; Freeman 2008).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
+--------------+---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
| UKCP18 2050s | Central estimate (50th percentile, RCP8.5) for Wales. Wetter winters (+10% P, +5% PET), drier summers (−15% P, +20% PET).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
+--------------+---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
| UKCP18 2080s | End-century projection. Winter P +20% and PET +10%; summer P −30% and PET +35%.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
|              |                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
|              | What the UKCP18 presets do, and do not, do. They do not rebuild the site's climate from a projected temperature. They take the rainfall and evaporative demand actually measured at RAF Valley and scale them by the UKCP18 percentages, so the shape of the record --- which months are wet, which are dry --- is kept and only its size changes.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
|              |                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
|              | One point is worth knowing when reading the summer results. The UKCP18 evaporation changes are worked out on a physically based footing, while the site's own PET figures come from the Thornthwaite method, and the two do not respond to warming in the same proportion: Thornthwaite damps its own response, moving about 0.42 as far over the RAF Valley record. Applying the UKCP18 change to a Thornthwaite baseline is a deliberate and cautious choice --- the presets impose more evaporative demand than the site's own PET method would produce from the same warming, so the summer drying they show reads as a firm case rather than an understated one.                                                                                                                                                                                                                                                                                   |
+--------------+---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
| Clearfell    | Anchored to the December 2017 felling (D-239). Interception stays at 24%: the felled well\'s recharge did not rise, so no intercepted rain is returned as recharge. The canopy\'s draw β₂ is scaled by the felled well\'s change net of the climate controls (Script 10e, Impact tier, WMC3), a change the record does not distinguish from zero. It is recomputed on each pipeline run and applied equally to both seasons, and the viewer shows the value in use. The clearfell itself is an inconclusive trial (Paper 2): its step lies between about −0.09 and +0.12 m depending on how drift and climate are modelled, so the preset illustrates the mechanism and is not a forecast. The preset note also gives the open-dune end state, a bound: each forest cluster on its open-dune counterpart\'s coefficients. Moving the interception slider to 0% gives the upper end of the clearfell range, for a felling wider than the drawdown reach. |
+--------------+---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
| Broadleaf    | Restocking with deciduous species. Interception stays at 24% (no interception recharge gain, as for the clearfell, D-239); setting the slider to 15% (Komatsu et al. 2011) gives the upper end of the broadleaf range. Seasonally varying β₂: winter 0.882× (leaf-off), summer 1.075× (leaf-on), from the deciduous phenology profile in config.py.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
+--------------+---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
| Thinning     | 50% canopy density reduction. Interception stays at 24%. The β₂ multiplier is half the clearfell change from 1.00×, recomputed with it on each run and applied equally to both seasons. This is an upper bound: the remaining trees and understorey take up part of the water released.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
+--------------+---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+

You can also adjust any slider individually after selecting a preset; the display updates in real time.

# B4. Climate Sliders

Four sliders control the climate forcing multipliers independently:

-   Winter P (×): scales November--March precipitation.

-   Summer P (×): scales May--September precipitation.

-   Winter PET (×): scales winter potential evapotranspiration.

-   Summer PET (×): scales summer PET.

    All four sliders run from 0.50× to 1.50× in steps of 0.01 and start at 1.00×. That common range brackets the UKCP18 end-century probabilistic ranges for Wales under RCP8.5 while staying inside the linear steady-state domain of the fitted model.

A warning banner appears if slider combinations exceed UKCP18 plausible ranges or create physically contradictory configurations.

# B5. Forestry Controls

Separate interception sliders are provided for C4 (Main Forest) and C3f (the Western Dune's forest wells):

-   Interception fraction: the proportion of rainfall intercepted by the canopy. Every preset keeps the Corsican pine value, 0.24 (D-239). Lowering it returns the difference as recharge: 0.15 (broadleaf) or 0.00 (clearfell) gives the upper end of that scenario\'s range.

Below the interception sliders, a shared β₂ scaling panel applies identically to both C4 and C3f, with separate winter and summer controls:

-   Winter β₂: scales the evapotranspiration coefficient for the winter season. Range 0.5--2.0.
-   Summer β₂: scales the evapotranspiration coefficient for the summer season. Range 0.5--2.0.

The seasonal split captures deciduous phenology under broadleaf conversion: the Broadleaf preset sets winter β₂ to 0.882× (reduced transpiration when leaves are absent) and summer β₂ to 1.075× (elevated transpiration during the growing season). These controls only affect C4 and C3f wells; open-dune wells are unaffected.

# B6. Map Rendering Modes

Three tabs above the map switch the colour surface:

-   Δh vs baseline (default): change from baseline equilibrium head. Blue = wetter, red = drier.
-   Absolute head: scenario-adjusted head in metres AOD, sequential colour scale.
-   Depth below ground: depth below ground surface (DEM minus IDW-interpolated head), anchored to Curreli et al. (2013) ecological thresholds: SD15b at 0.61 m and SD16 at 0.98 m.

In depth mode, a ridge-mask toggle suppresses interpolation over dune ridges where the DEM exceeds the local well-derived surface by more than 1.0 m.

# B7. Display Toggles and Tooltips

-   KML overlays: shows/hides the forest plantation, broadleaf restock area, clearfell compartment, and Llyn Rhos-ddu.

-   Well labels: toggles well identifiers on the map.

-   Mask dune ridges: in depth view, suppresses interpolation over dune ridges. On by default.

    Paths and lines: draws the eighteen linear features held in the site's Features.kml --- the four named paths and the numbered lines --- as dashed brown lines over the surface. Off by default, because they are reference features on the ground rather than analysis units.

    Which coefficients the viewer uses. Two buttons sit at the right of the map heading and choose which set of fitted coefficients the whole page uses: the map surface, the cluster chart and the data table all switch together, so you are never looking at a mixture. These buttons apply only to the one-month response; the sustained responses use each well's comparison-window fit, and the buttons are greyed out there. In the one-month response, Whole record, the default, uses coefficients fitted to each well's complete monitoring record. Recent 100 months uses the most recent 100 months of valid readings at each well, reaching further back where a record has gaps. The buttons carry the actual dates, taken from the fits themselves rather than typed in.

    Choosing the recent basis brings up an orange note above the map. A shorter record makes drainage harder to measure, and on that basis several clusters --- the Main Forest most of all --- have a drainage rate the data can no longer tell apart from zero. The note gives the counts cluster by cluster. Leave the viewer on the whole record unless you have a specific reason to look at recent behaviour.

    Basemap slider. A slider at the right of the map buttons sets how strongly the shaded-relief background shows through beneath the water-table colours, from 0 to 200 per cent, starting at 60. Up to 100 per cent the relief fades in; above that the viewer darkens the shaded slopes further without washing out the lit ones, which helps when the colour surface is pale. It changes appearance only --- no value, colour scale or table figure depends on it.

Hovering over any well dot shows a floating tooltip with the well name, cluster, baseline head, Δh, scenario-adjusted head, specific yield, and storage shift.

# B8. Practical Tips

-   Start with a preset to see a scenario's overall effect, then fine-tune individual sliders.
-   Use the season tabs to compare winter wetting against summer drying under the same scenario.
-   Switch to Depth below ground with KML overlays on to see which areas breach the SD15b/SD16 thresholds.
-   The sidebar is resizable via the splitter; the map canvas is also resizable (drag the bottom-right corner).
-   The viewer works entirely offline once loaded.

Part C

Seasonal Extremes Scatter

# C1. Introduction

The Seasonal Extremes Scatter is an interactive chart plotting each well's mean annual summer minimum water-table depth against its mean annual winter maximum depth for the monitoring period 2005--2026. Wells are coloured by hydrogeological cluster, and Curreli et al. (2013) eco-hydrological threshold lines are overlaid. The chart provides an at-a-glance summary of which wells and clusters meet the SD15b and SD16 habitat condition targets.

The page is generated by Script 14 (14_climate_projections.py) and uses Chart.js for rendering.

# C2. Opening the Page

Open 14_seasonal_extremes_scatter.html in any modern web browser. Chart.js is loaded from a CDN, so an internet connection is needed on first load (or the library can be cached). The well data is embedded inline.

# C3. Reading the Chart

Each dot represents one well. The axes are:

-   X-axis: Mean annual summer minimum depth (m below ground). More negative = deeper water table in summer.
-   Y-axis: Mean annual winter maximum depth (m below ground). More negative = deeper water table in winter.

Wells in the upper-right quadrant have shallow water tables in both seasons (favourable for wet slack habitat). Wells in the lower-left have deep water tables year-round.

# C4. Threshold Lines

Four dashed lines mark the Curreli et al. (2013) eco-hydrological thresholds:

  ------------------ ------------------------ ------------------------------------------------------------------------------------------------------------
  Line               Threshold                Meaning
  Vertical green     SD15b summer (−0.61 m)   Summer minimum must be shallower than 0.61 m for wet slack viability.
  Vertical red       SD16 summer (−0.98 m)    Summer minimum must be shallower than 0.98 m for dry slack viability.
  Horizontal green   SD15b winter (+0.21 m)   Winter maximum must flood to 0.21 m above the surface (the Curreli community mean) for wet slack flooding.
  Horizontal red     SD16 winter (−0.25 m)    Winter maximum must reach within 0.25 m for dry slack flooding.
  ------------------ ------------------------ ------------------------------------------------------------------------------------------------------------

A well meeting both the summer and winter SD15b thresholds (upper-right of both green lines) has full wet slack habitat viability.

# C5. Cluster Legend

The legend shows the colour for each cluster: C1 (Lake Edge), C2 (Dune), C3o (Western Dune, open), C4 (Main Forest), and C3f (Western Dune, forest). Wells not assigned to a core cluster appear as "UNKNOWN" in grey.

# C6. Search and Highlight

A search box above the chart lets you type a well name (e.g. "ceh36" or "nw10"). Matching wells are highlighted in orange with an enlarged dot; all other wells fade. The result text shows the well's exact values and cluster.

Click Clear to reset the view.

# C7. Practical Tips

-   Use the search to locate specific wells of management interest.
-   Wells plotting far to the left within C4 and C3f indicate forest-influenced water-table suppression.
-   Compare the cluster distribution relative to the threshold lines to assess which parts of the site meet conservation targets.

# References

Hollingham, M. (2026) One model for a dune water table: what a monthly linear-reservoir model fitted to dipwell levels can forecast, and how far to trust it. Unpublished.

Hollingham, M. (2026) Mapping a sand-dune aquifer with hydrographs: units of water-table behaviour at Newborough Warren. Unpublished.

Hollingham, M. (2026) Recharge, interception and storage in a dune aquifer from manual dipwell records at Newborough Warren. Unpublished.

Hollingham, M. (2026) A wet period drained and a canopy closed: what lowered a coastal dune water table in 2009--10. Unpublished.

Hollingham, M. (2026) Hydrological response of a coastal dune aquifer to plantation clearfell and dune scraping: a BACI analysis of a 21-year manual record. Unpublished.

Hollingham, M. (2026) Hydrogeological Dynamics, Behavioural Clustering and Management Intervention Analysis at Newborough Warren Coastal Sand Dune Aquifer, Wales. Unpublished.

Curreli, A., Wallace, H., Freeman, C., Hollingham, M., Stratford, C., Johnson, H. and Jones, L. (2013) Eco-hydrological requirements of dune slack vegetation and the implications of climate change. Science of the Total Environment 443, 910--919. https://doi.org/10.1016/j.scitotenv.2012.11.035

Freeman, S. (2008) The hydrological impact of Corsican pine plantation on the dune system at Newborough Warren, Anglesey. BSc (Hons) dissertation, University of Wales, Bangor.

Komatsu, H., Kume, T. and Otsuki, K. (2011) Increasing annual runoff --- broadleaf versus coniferous forests: a meta-analytical review. Hydrological Processes.
