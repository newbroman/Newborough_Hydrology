> ## Recovered 2026-08-25 — READ THIS FIRST
>
> Written **2026-05-01** and held in the Drive project store, not the repository,
> which is why `Newborough_Methods_Supplement.md:4324` cited a filename that did
> not resolve. Recovered under T-10 and kept **verbatim below** — it is a dated
> record and is not edited.
>
> **The geography is why this file is worth having, and it is durable.** Grid
> references, ridge geometry, the DEM profile, the boundary-anchor constants, the
> plantation history and the Ranwell (1959) pre-afforestation slack evidence do
> not change when the clustering does. Read those freely.
>
> **The cluster sections are written against the OLD k = 6 partition and must not
> be read as current.** `PARTITION_HISTORY.md` is the concordance. In particular:
>
> - "**Coastal (C5)**" and "**Lake (C6) — Llyn Rhos-Ddu**" below are the old
>   singleton clusters, both **dropped** at the k = 5 repartition. Today's C5 is
>   the five-well Coastal *Forest* strip, and Llyn Rhos-Ddu is not a cluster at
>   all. Do not conflate them.
> - "**Eastern Block Lake-buffer**" is a retired label. New prose says
>   **C1 Lake Edge**.
> - Every **LCSC** below (63.9 %, 59.7 %, 83.3 %, 104.5 %) is on the old
>   definition and old partition. Current: C1 21.8, C2 25.7, C3 26.6, C4 40.4,
>   C5 41.5 % (full record, D-196 partition; 03_14_centroid_window_sensitivity.csv).
> - Every **β₁** below (1.565, 1.674, 1.201, 0.957) is on a different scaling and
>   partition. Current: C1 4.58, C2 3.90, C3 3.76, C4 2.48, C5 2.41.
> - "β₃ = 0.017 (non-significant)" is attributed to the old Coastal singleton.
>   Under k = 5 the smallest β₃ is **C4 Main Forest at 0.018, and it is
>   significant** (p = 0.001); C5 Coastal Forest is 0.045.
> - Mean annual rainfall "890 mm (monitoring period)" — Script 16 uses 892.5 mm/yr.
>
> **One live inconsistency to resolve, not introduced by the recovery.** This file
> gives the plantation as *Pinus nigra* var. *laricio*; the Methods Supplement and
> the report give var. *maritima*. Both names have been used for Corsican pine
> historically, but the project should say one thing. Not resolved here.

---

# Newborough Warren — Site Geography Reference

## Location

Newborough Warren occupies the south-western tip of the Isle of Anglesey in north-west Wales (National Grid Reference SH 406 636). The site comprises approximately 1,300 hectares of late-glacial blown sand resting on weakly permeable glacial till, with a Carboniferous limestone and shale bedrock ridge forming the dominant boundary condition along the site's western and north-western edge.

## Coastline and Sea Boundaries

The site is bounded by sea on three sides:

- **Southern coast** — Caernarfon Bay, approximately N 362350. Low ground (<2 m AOD) across the full width; full-width zero-head anchors apply.
- **Eastern coast** — Menai Strait, approximately E 243850. Elevation 1–5 m AOD throughout (N 362500–365300). The Strait runs the full eastern flank from south to north.
- **Western coast** — open water (estuary) only below approximately N 363400, where the bedrock ridge meets the sea. North of that point the ridge replaces the sea as the western boundary.
- **Northern edge** — Malltraeth estuary lies beyond the northern dune edge. No zero-head anchors are needed here; the ridge is the dominant boundary.

Groundwater discharges across the foreshore as tides recede.

## The Bedrock Ridge

### Geometry

The ridge is a **linear NNW–SSE feature** running along the **western edge** of the site. It is not a central feature and not L-shaped.

Key facts from DEM analysis (newborough_dem.tif, 2 m resolution, EPSG:27700):

- Ground elevation >20 m AOD is confined almost entirely to E 240000–241000.
- Ground elevation >30 m AOD is west of E 241000, north of N 364200.
- Maximum elevation ~53 m AOD in the northwest corner.
- The ridge's eastern toe (where high ground meets the dune system) runs from approximately (243000, 363700) in the south to (241800, 364400) in the north — a NNW–SSE line.
- The dune system lies to the east and south of this line.

At E 240200 the elevation profile climbs from below sea level south of N 363300 (estuary), to 6 m at N 363500, 17 m at N 363900, and 36–45 m by N 364500. The ridge meets the sea at its southern end around N 363400–363500 on the western flank.

A separate, lower **coastal dune crest** (15–27 m AOD) sits at N 362400–362900, E 241500–242200. These are the seaward dunes, not the bedrock ridge.

### Groundwater Significance

The ridge is the **dominant boundary condition** for the entire aquifer. It forms a hydrological divide: dune systems on its northern flank, draining toward the Malltraeth estuary, are geologically and hydraulically separate from the study area and are excluded from all analyses.

Lateral recharge descending from the ridge may reach the C4 Forest wells nearest it. CEH14 sits on the ridge's southern flank, below the crest (ground about 14.7 m AOD, mean head 13.3 m AOD; the ground rises to about 25 m AOD 300 m to its north and 36 m AOD at 500 m), so water could reach it from above (Martin, 2026-12-29; an earlier version of this note put it at the crest). It is the one well where every fitted model needs a gain beyond its own rain and evaporation terms (the TLM's constant, +0.11 m a month). Inflow from the ridge would explain that; so would evaporation overstated under pine. The one well on top of the ridge, CEH12 (960 m to the west, ground 34.9 m AOD; 34 months read, May 2006 to March 2008 and January to November 2010), always stood 19.8 to 21.1 m higher than CEH14, so the slope for flow is there. Whether water passes from the ridge into the sand is not shown: CEH12's May to November level was the same in 2006, 2007 and 2010 (1.3 to 1.4 m below ground) while CEH14's fell by 0.8 m. The ridge is not shown to be the main source for the Forest cluster as a whole.

Any land management that interrupts ridge-to-site lateral flow — including vegetation clearance on ridge slopes — poses a greater long-term hydrological risk than any management of within-site land cover.

## Eastern Block vs Western Block

The Eastern and Western blocks are distinguished by a **subsurface till-and-sand contrast** — not by the ridge.

- **Eastern Block (C1, C2)** — underlain by shallow till and estuarine deposits. A thin, storage-limited aquifer with a flashy, responsive water table. LCSC values of 63.9% (C1) and 59.7% (C2); high β₁ (1.565, 1.674). Consistent with a fill-and-spill mechanism where shallow till promotes surface ponding and rapid lateral overflow.
- **Western Block (C3)** — occupies deep, clean aeolian sand. A capacious, buffered aquifer with attenuated seasonal fluctuations. LCSC = 83.3%; β₁ = 1.201. The deep unsaturated sand buffer attenuates the rainfall-to-water-table transfer.
- **Forest (C4)** — shares the same deep sandy substrate as C3 but segregates into its own hydrogeological unit due to canopy interception by the Corsican pine plantation. LCSC = 104.5%; β₁ = 0.957 (anomalously low, reflecting interception not additional aquifer depth). Sits in the northern part of the site, closest to the ridge, which is why C4 wells receive the largest ridge-derived lateral recharge.
- **Coastal (C5)** — south-western margin. Tidal exchange rather than gravity drainage governs baseline recession. β₃ = 0.017 (non-significant).
- **Lake (C6)** — Llyn Rhos-Ddu. Near-permanent surface water; treated as a fixed-head boundary.

## Llyn Rhos-Ddu

A small lake acting as a near-fixed head body (mean 7.76 m OD). It is part of the water table where it comes to the surface on a slope: connected to the groundwater and also a drain for it (Martin, 2026-12-30; CEH6's fitted balance level, 7.77 m OD, equals the lake's mean). It receives groundwater from the warren and is the likely outlet of the lake-edge C1 wells (CEH5, CEH6, CEH23, CEH25, CEH26, CEH27); CEH11 shares their behaviour but lies 2.1 km away, on the other side of the warren. In the gauge's record (November 2010 to February 2026, 184 months) five of those six wells stood at least 0.25 m above the lake in every month, and CEH6, the nearest (114 m), stood below it in 8 dry-season months, by at most 0.09 m. So the lake can feed the ground in dry summers only in a narrow strip beside it on this side; no well tests its northern and eastern sides. The account that the lake feeds the groundwater system in summer (Jones and Cherry, 2021, p. 17) repeats Davy et al. (2010) and Stratford, Robins and Hollingham (n.d., about 2009): a conceptual model, made before the gauge record began. The water table rises from the lake into the warren to a crest about 0.9 km south-west of the gauge and falls beyond it towards the shore, in the mean and the dry state. The crest runs north-west to WMC4 at the forest's eastern edge (11.3 m OD), with lower water on its forest side; the kriged surface then carries it north as a spur of the bedrock ridge, but no well stands on that stretch, so a closed dome near WMC4 is not ruled out (Script 48e; question register SQ-16, SQ-17).

## The Corsican Pine Plantation

The northern ~700 ha were afforested with Corsican pine (*Pinus nigra* var. *laricio*) between 1948 and 1965. An experimental clearfell of approximately 4.4 ha (the `clearfell.kml` polygon; 8.4 ha until 2026-09-20) was completed in December 2017 at the plantation–open dune transition. Natural slack conditions — including winter flooding — existed within the forest footprint before afforestation, as documented by Ranwell (1959) and Hill and Wallace (1989).

## Key Spatial Reference Constants (OSGB36)

| Constant | Value | Description |
|---|---|---|
| SEA_SOUTH_N | 362350 | Southern shoreline Northing |
| SEA_EAST_E | 243850 | Eastern shoreline Easting (Menai Strait) |
| SEA_WEST_E | 239200 | Western estuary Easting |
| SEA_WEST_N_MAX | 363400 | Northern limit for western anchors (ridge begins) |
| SEA_EAST_N_MAX | 365400 | Northern limit for eastern anchors (full flank) |
| SEA_ANCHOR_SPACING | 200 | Spacing of boundary anchor points (m) |
| GRID_RES | 50 | Computational grid resolution (m) |

## Climate Reference

Meteorological data from RAF Valley, approximately 16 km from the site. Mean annual rainfall 858 mm (full record 1930–2026); 891 mm (monitoring period 2005–2026). Monthly monitoring interval aligned with RAF Valley precipitation record.
