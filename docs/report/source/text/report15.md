<!-- GENERATED MIRROR of docs/report/source/odt/report15.odt — do not edit. source-sha256=f95ce8455871eede pandoc=3.1.3 -->
<!--      Regenerate with: python3 tools/refresh_mirrors.py -->

# []{#anchor}Data Availability

## []{#anchor-1}Data Availability and Software

The complete monitoring network across Newborough Warren and the adjacent dune systems is mapped at: [*https://www.google.com/maps/d/viewer?mid=1hXLAauiMeaVsXhBR_IoUTziAtjk*](https://www.google.com/maps/d/viewer?mid=1hXLAauiMeaVsXhBR_IoUTziAtjk) (M. Hollingham, unpublished).

The analytical pipeline underpinning this study is documented at [*https://newbroman.github.io/Newborough_Hydrology/*](https://newbroman.github.io/Newborough_Hydrology/) and comprises 104 steps across 22 phases covering data preparation, state-space modelling, and intervention analysis and mapping. A Methods Supplement, a per-script record of the analytical rationale, implementation decisions and limitations of each pipeline step, is deposited as a document in the project repository (https://github.com/newbroman/Newborough_Hydrology). All analyses were implemented in Python using NumPy (Harris et al., 2020), pandas (McKinney, 2010), SciPy (Virtanen et al., 2020), statsmodels (Seabold and Perktold, 2010), scikit-learn (Pedregosa et al., 2011) and seaborn (Waskom, 2021), with figures produced in matplotlib (Hunter, 2007). Spatial analysis used GeoPandas (Jordahl et al., 2020), rasterio (Gillies, 2013), contextily (Arribas-Bel et al., 2020) and adjustText (Flyamer et al., 2020). Geographic boundaries and analysis regions are held as KML. Driver availability for that format is a property of the local GDAL build rather than of the code --- LIBKML is a separate build option that several packaged distributions do not enable, and the read engine differs between GeoPandas installations --- so every KML read in the pipeline is routed through a single helper (src/utils/kml_io.py) that attempts the KML driver, then LIBKML, then a pure-XML parse requiring no GDAL driver at all. A reviewer whose GDAL provides neither driver can therefore reproduce every spatial result: the absence changes the speed of a read, not its outcome. For the same reason the pipeline runner re-executes itself under the project virtual environment, so that the analysis and the verification gates always run on the same interpreter.

Full diagnostic outputs for all 66 reference network wells and all 17 clearfell BACI wells are reproducible by running the published pipeline. Groundwater monitoring data supporting this study are available from the author on request.

**Source Data Credits:**

-   **Climate Data:** Monthly temperature and rainfall for RAF Valley are the UK Met Office\'s Historic Station Data; monthly rainfall for Llanfaglan and Newborough Forest is from the Met Office\'s MIDAS Open dataset (via CEDA). Both are published under the Open Government Licence v3.0.

-   **Topographic Data:** Terrain analysis was performed using the 2 m resolution LiDAR digital terrain model provided by Natural Resources Wales (NRW) and accessed via DataMapWales (the Welsh Government geospatial portal, successor to the decommissioned Lle Geo-Portal); 2 m DTM, captured March 2023. © Natural Resources Wales and Ordnance Survey.

-   **Groundwater Data:** The primary dipwell monitoring record was independently maintained by the author.

-   **Historic Mapping:** The nineteenth-century shoreline and dune edge were digitized from Ordnance Survey, Anglesey Sheet XXV.NW, revised 1899, published 1901, reproduced with the permission of the National Library of Scotland (https://maps.nls.uk) under CC-BY-NC-SA 4.0. The sheet was georeferenced to OSGB36 / British National Grid from 27 ground control points (RMSE 5.95 m; 3.27 m excluding two outliers). The source raster is not redistributed; the digitized vectors are original work.

-   **Shoreline Data:** The mean-high-water shoreline from which every well-to-coast distance in this study is measured was derived from OpenStreetMap (**natural=coastline**), retrieved via the Overpass API and clipped to the west-facing Caernarfon Bay frontage. Map data © OpenStreetMap contributors, available under the Open Database Licence (ODbL, https://www.openstreetmap.org/copyright).

-   **Methods Supplement:** Newborough Warren Hydrogeological Analysis --- Methods Supplement (M. Hollingham), deposited in the project repository, https://github.com/newbroman/Newborough_Hydrology.
