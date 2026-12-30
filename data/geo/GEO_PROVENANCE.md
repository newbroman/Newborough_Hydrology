# data/geo — provenance

**Companion to `data/CLIMATE_PROVENANCE.md`.** One entry per geographic input:
what it is, where it came from, what coordinate system it is in, whether its
source is committed, and what reads it.

**Why it exists.** The vector layers underpin published figures and at least one
published *number* — the long-run coastal retreat rate of D-060 — and until now
nothing recorded who digitised them, from what, or how well. Two of them
(`coastline_hwm.geojson` and its clipped child) carry provenance inside the file
as GeoJSON properties, which is the right pattern; the KMLs carry none, because
a QGIS KML export has nowhere obvious to put it. The `.qmd` sidecars QGIS writes
*do* have the fields — `<title>`, `<abstract>`, `<contact>`, `<dates>`,
`<links>` — and they are all empty. This file is the interim answer; filling the
`.qmd` fields at source would be the better one.

`tools/geo_provenance.py --check` fails if a file in `data/geo/` has no entry
here, or an entry names a file that is not there.

**Fields marked TO CONFIRM are gaps, not omissions to be quietly dropped.** A
layer whose georeferencing method and error are unrecorded cannot support a
quoted retreat rate in a submitted paper.

---

## Coastline — the D-060 retreat measurement

> **⚠ Superseded 2026-08-29.** The four-epoch 2006 / 2012 / 2020 series in the
> box below was re-digitised to **2006 / 2017 / 2021 / 2026** and
> `coast2006`/`2012`/`2020.kml` withdrawn to `_superseded/` (D-087, D-089);
> `DCoast_2015.kml` was deleted. The current control is `coast2006B_blind.kml`
> (below). The 2026-08-28 box is kept as the dated record.
>
> **Settled position, 2026-08-28.** Everything below is closed except two
> questions only Martin can answer (Google Earth imagery dates; the method
> behind DCoast_2015.kml). In brief:
>
> - **Four epochs**: 1899 (OS sheet, QGIS) and 2006 / 2012 / 2020 (Google Earth
>   Pro, imagery 2006-01-01, 2012-05-26, 2020-04-24). Files named for the epoch
>   each represents — the 1899 survey revision, and each modern imagery date.
>   DCoast_2015.kml was **removed on evidence**: it lies seaward of the 2012
>   line at 10 of 12 longitudes despite being three years later.
> - **`coast1899.kml` holds two lines** — `id=1` high-water mark (seaward),
>   `id=2` dune edge. Both now flagged in the file's own `SimpleData`.
> - **`id=2` is the comparable line** for the modern series: dune edge against
>   dune edge. That comparison reproduces D-060's 0.65 m yr⁻¹.
> - **Georeferencing: 27 GCPs, RMSE 5.95 m**, EPSG:27700, February 2022 — about
>   7 % of the measured displacement, and **the rate must be quoted with it**.
> - **Licences**: the 1899 sheet is NLS, CC-BY-NC-SA 4.0 (scan not
>   redistributed, D-081); the modern shoreline is OpenStreetMap, ODbL. **Both
>   attributions are now in `report15` Source Data Credits**, and the NLS one is
>   also embedded in `coast1899.kml`.
> - **Outstanding**: the retreat measurement is not yet written into any
>   document. When it is, it needs the ±6 m error term and both attributions.

These four are **not read by any script.** They were measured in QGIS by hand,
and the number that came out of them is quoted in the report. That makes their
provenance *more* important than the pipeline layers', not less: nothing
regenerates them, so nothing would catch an error.

### `coast1899.kml`
- **What:** **two lines, not one** — the historic high-tide mark and the dune
  edge. The baseline of D-060's long-run retreat measurement.
- **Which line is which.** The KML declares `High_tide` and `Dune_edge` in its
  schema, **and leaves both fields empty on both placemarks**; the two are
  distinguishable in the file only by `id`. Established geometrically instead,
  by comparing latitude at matched longitude across the whole overlap:
  **`id=1` (24 vertices) lies seaward of `id=2` (21 vertices) at every point**,
  mean separation **124 m** (range 28–215 m). The seaward line is the high-water
  mark, so **`id=1` = High_tide, `id=2` = Dune_edge** — the same order the schema
  declares. **Written into the file 2026-08-28** — both placemarks now carry
  `High_tide` and `Dune_edge` flags in their `SimpleData`, so the identification
  no longer has to be re-derived. XML well-formedness re-checked after the edit.
- **`id=2` is the line comparable to the modern series.** The 2006 and 2021 KMLs
  are the warren's *seaward edge* — a dune edge, not a tide mark — so the
  like-for-like comparison is dune edge against dune edge. A rough check
  supports it: `id=2` to the 2021 line is ≈ 0.0015° of latitude at mid-transect,
  which over 122 years and after projecting onto the shore-normal is ≈ 0.65 m
  yr⁻¹, matching D-060's published rate. Comparing `id=1` instead would mix a
  tide mark with a dune edge.
- **Source map:** **OS Anglesey XXV.NW, revised 1899, published 1901.** Recorded
  in `working/updates/NRG_1900_coastline_retreat_2026-08-22.md` and in D-060.
- **On the name.** Martin: 1900 is the publication year of an 1899 survey, so the
  file name is not an error and **no rename is needed.** One residual nit for
  whoever writes the methods paragraph: the working note gives publication as
  **1901**, not 1900, against a revision date of 1899. All three years are
  defensible labels for different things; the documents should pick one form —
  *"OS Anglesey XXV.NW, revised 1899"* is the least ambiguous — and use it
  consistently.
- **Digitised by:** Martin Hollingham, in **QGIS**, week of 2026-08-17; committed
  `f1d17e6`, 2026-08-22. The raster it was traced from was georeferenced in
  February 2022 — the two steps are four years apart and should not be conflated
  in a methods statement.
- **Attribution now travels with the file.** `coast1899.kml` carries a
  `<Document><description>` block holding the source sheet, the NLS permission
  and licence, the georeferencing parameters, and the id=1/id=2 identification.
  A provenance record in a separate file can be parted from the data; this
  cannot. Worked under the name coast.kml (no file of that name exists now, or ever
  reached git) before commit.
- **CRS:** sidecar declares **EPSG:27700** (OSGB36 / British National Grid) as the
  source-layer CRS. The KML body is WGS84, as the format requires.
- **Georeferencing — established 2026-08-28** from the QGIS control-point file
  archived beside the raster (`1900 copy_modified.tif.points`). Georeferenced to
  **EPSG:27700** from **27 ground control points**, **RMSE 5.95 m** — **3.27 m**
  excluding two outliers of 23.2 m and 12.2 m, both of which remain enabled in
  the QGIS transform. Done in **February 2022**, four years before the lines were
  digitised from it.
  **What this means for the retreat rate.** The measured displacement is of order
  80 m over 122 years; a ±6 m positional error on the historic line is roughly
  7 % of that, and it applies to one end of the comparison only. It is a real
  error term, not a fatal one, and the methods text should quote it rather than
  present the rate as exact.
- **MHW definition mismatch — known and unquantified.** The 1899 sheet marks
  *"High Water Mark of Ordinary Tides"*; the modern line is OS MHW. The working
  note flags the drift between the two definitions as unquantified, and it bears
  directly on the retreat rate.
- **Licence:** the scan came from the **National Library of Scotland**
  (`maps.nls.uk`), confirmed by Martin 2026-08-28. NLS licences its georeferenced
  historic OS scans **CC-BY-NC-SA 4.0**. That means the scan *could* lawfully be
  redistributed with attribution — the decision to keep it out is deliberate and
  is about the share-alike and non-commercial terms reaching a repository
  attached to a journal submission, not about a prohibition (**D-081**). The
  digitised vector is Martin's own work and is committed.
- **Required attribution** wherever the scan or anything traced from it is used:
  *Ordnance Survey Anglesey XXV.NW, revised 1899, published 1901. Reproduced with
  the permission of the National Library of Scotland
  (https://maps.nls.uk), CC-BY-NC-SA 4.0.* This is owed by `coast1899.kml`, which
  was traced from it, and therefore by every figure and rate derived from it.
- **Read by:** no code. Manual QGIS measurement only.

### `1900 copy_modified.tif` — restored, and now in `data/geo/histmaps/`
- **What:** the georeferenced scan of the OS sheet, from which `coast1899.kml`
  was digitised.
- **Status, 2026-08-28: restored and filed.** Now at
  **`data/geo/histmaps/1900 copy_modified.tif`** — the location `.gitignore`
  already designated for historic sheets, ignored by directory so no per-file
  rule is needed and a further sheet cannot be committed by accident.
- **Off-repository archive — it already existed.** The full working set is in
  Google Drive under `01 Projects/Newborough research/NEWBRO_DEM/` (its home since the
  2026-10-10 Drive tidy), dated February 2022:
  the original scan (*1900 copy.png* (archive)), two georeferenced rasters, a world file,
  and — the useful one — the **QGIS `.points` control-point files** that record
  the georeferencing and its residuals. That archive is what makes the
  georeferencing reproducible, and it is the backup this record previously
  asked for.
- **Committed:** **no — deliberately.** The 2026-08-22 handover note records it
  plainly: *"The 1900 TIF is deliberately ignored (licence)."* That decision is
  sound and unchanged; it does mean the file has no backup in this repository.
- **"modified" — resolved 2026-08-28** from the archive. The name is QGIS
  georeferencer output, not an edit to the image: the source scan
  *1900 copy.png* (archive) is 1920 × 907 px, and `1900 copy_modified.tif` is
  1949 × 969 px at a 5.74 m pixel scale with a tie point — a slightly larger
  canvas because the warp rotates the sheet onto the grid. *1900 copy_mod_trans.tif* (archive)
  is the same sheet resampled to a **2 m** grid (2000 × 2363), matching the DEM.
  *1900 copy_modified_modified.tif* (archive) is a **false start** — its pixel scale is
  0.174 and its world file places it at (−41150, −62021), which is not a British
  National Grid position; it should not be used.
- **Read by:** no code.

### The measurement series — `coast2006` / `coast2017` / `coast2021` / `coast2026`

**Re-digitised 2026-08-29 by Martin Hollingham in ONE sitting** (file mtimes
14:49–14:51), four epochs read from each file's own `<name>`: **1/1/2006,
24/3/2017, 4/4/2021, 31/3/2026**. Renamed here to the imagery-date convention
from *coast 112006*, *Coast 2432017*, *coast 442021*, *coast 3132026*.

| file | imagery date | vertices | median vertex spacing |
|---|---|---|---|
| `coast2006.kml` | 2006-01-01 | 26 | 146 m |
| `coast2017.kml` | 2017-03-24 | 36 | 105 m |
| `coast2021.kml` | 2021-04-04 | 41 | 91 m |
| `coast2026.kml` | 2026-03-31 | 86 | 42 m |

**This series carries its own control**, which is why it replaced the previous
one. Its 1/1/2006 line is **the same imagery date** as the 2026-08-28
`coast2006.kml`, traced on a different occasion, so the pair measures digitising
repeatability directly: **median 1.71 m, exactly 0.00 m across the middle ~1 km,
rising to ~9.7 m at the north end; 95th percentile of |offset| 10.78 m.** *(Superseded — this pair is contaminated: 5 of the 14 vertices are shared, so the 0.00 m middle kilometre is zero by construction; a blind re-trace gives median 3.66 m, p95 11.23 — see the `coast2006B_blind.kml` control below, W83 / D-089.)* The
operator reproduces his own line to under two metres through the middle of the
frontage. Indicator drift is therefore not available as an explanation for
anything at the tens-of-metres scale.

Sampling every epoch on **one** set of normals (medians taken on different
reference lines are not comparable) puts the old series' problem in one place —
see `_superseded/` below and D-087. The chord-sagitta generalisation bound falls
from **7.467 m to 3.829 m** on these denser lines.

**Registration accuracy is still not recorded** for any line, and the
fixed-feature control has not been digitised. The repeatability figure above
bounds registration *and* interpretation together, which is the more relevant
quantity for this measurement but is not the same test.

### `coast2006B_blind.kml` — the CONTROL

The 1/1/2006 imagery traced a **second time, blind**: the existing line not
loaded, so no vertex could be reused. 53 vertices, `<description>` "Dune edge".
Digitised by Martin Hollingham in Google Earth Pro, supplied 2026-08-29 as
*coast 112006B.kml*.

**Independence verified before use — zero shared vertices to 1e-9 degrees**
against either earlier tracing of the same imagery. That check is not
ceremonial: the first attempt at this control reused five vertices of the line
it was meant to check, and the resulting 1.71 m read as excellent agreement
while being partly agreement of a line with itself. `Script 40._control()` now
refuses to report a tolerance-grade number if any vertex is shared.

**What it measures.** Two tracings of one image cannot differ by real shoreline
change, so their separation is the digitising-plus-registration error of this
process: **|offset| median 2.34 m, p90 5.14, p95 5.53, max 11.57** across 130
normals. That set `SHORE_CONTROL_TOLERANCE_M` = 6.0 and opened Script 40's gate.

**And it separates two errors.** Against the sparse 14-vertex 2026-08-28 line
the same blind trace differs at **p95 36.98 m** — sparsity, a coarse polyline
cutting corners, not interpretation. The old series carried tens of metres of
generalisation error, far more than its 7.467 m chord-sagitta bound implied:
**that statistic understates the disagreement between two independent tracings
of differing density, and should not be read as bounding it.**

**Not a measurement input.** It is an epoch the series already has; using it as
a series line would double-count 2006.

### `coast2009.kml` — the 2009 split of the 2006→2017 interval (added 2026-10-23)

- **Traced by:** Martin Hollingham, Google Earth Pro 7.3.7, 2026-10-23, on the
  **20 April 2009** imagery (Getmapping). Dune edge, traced as the series above
  was. 116 vertices; it runs about 140 m further NW and 300 m further SE than
  `coast2006.kml`, so only the common band is measured.
- **Original export:** `Hw 2009.kml` (placemark `<name>Hw 2009</name>`); renamed
  here to the imagery-date convention. The two files differ only in the
  document `<name>`. Despite the "Hw" in the placemark name, the line lies a
  median 3.3 m from the 2006 dune edge, where a high-water line would lie of the
  order of 100 m seaward (the 1899 pair, above), so it is a dune-edge trace.
- **2011 was attempted and abandoned:** Martin, 2026-10-23, "2011 the image is
  not clear enough". No `coast2011.kml` exists.
- **Read by:** no pipeline code. Measured by a scratch run of Script 40's own
  functions (`_measure`, signed shore-normal, `SHORE_NORMAL_SPACING_M`,
  `SHORE_NORMAL_MAX_RANGE_M`, common northing band of 2006/2009/2017); the
  result is in `working/updates/coast2009_split_2026-10-23/`. It is not an
  epoch of `40_01_epoch_series.csv`. *(Superseded 2026-11-25 — see the next line.)*
- **Read by (since 2026-11-25):** `40_shoreline_retreat.py` 1.10.0 (`paths.DATA_KML_COAST_2009`), as the
  2009 epoch (2009-04-20): 2006→2009 and 2009→2017 rows of `40_01_epoch_series.csv`, the `ray_2026_to_2009_m`
  column of `40_02_normals.csv`, the green dotted line of `40_08`. It spans the modern frontage band at both ends,
  so the band does not move; its vertices are left out of the projection origin, so no earlier row moves.

### `coast2019-09-11.kml` / `coast2020-03-31.kml` — the STORM PAIR, not epochs

**Two shorelines bracketing one winter.** Digitised by Martin Hollingham in
**Google Earth Pro 7.3.7.1155** (both carry the application in an `atom:link`)
from historic imagery of **11 September 2019** and **31 March 2020**. Each holds
one Placemark on a single LineString — **70 vertices** and **74 vertices**
respectively — depicting the **dune edge**, the same indicator as the epoch
series. Coordinates are WGS84 lon/lat, as KML requires. Neither carries a
`<description>`, so the indicator is recorded here rather than in the file.

**Renamed on filing, 2026-08-30.** Supplied as *brendan11-9-2019.kml* and
*brendan31-3-2020.kml*; filed as `coast2019-09-11.kml` and `coast2020-03-31.kml`.
The interval is 202 days and spans **Storm Brendan (13-14 January 2020), Storm
Ciara and Storm Dennis (February 2020)**. Two frames five months apart cannot
apportion the movement between them, so naming the pair for one storm would
assert an attribution the measurement does not support. They are named for their
imagery dates, like every other line here. **The internal `<name>` elements still
read `brendan11-9-2019` and `brendan31-3-2020`** — the files were renamed on disk
and not otherwise altered, which is why the supplied names are recorded above.
Nothing globs `data/geo/coast*.kml`; checked across the repository before the
rename, so the `coast` prefix pulls them into no series.

**They are NOT epochs and are not in the epoch series.** Script 40 holds them in
a separate `STORM_PAIRS` registry that feeds neither `EPOCHS` nor `INTERVALS`.
Two reasons, both structural: a 0.55-year interval in `INTERVALS` would enter the
rate series and be read beside 2.32 m yr⁻¹ as comparable; and the epoch lines
also set the common-extent band on which every committed retreat number is
measured, so admitting these two would move published values. See **D-098**.

**What they measure, and what is deliberately not emitted.** Signed shore-normal
displacement on the pair extent, same estimator and same projection origin as the
epochs: **median +8.948 m across 139 normals, p10 +4.061, p90 +21.768, min
+0.762, max +42.840, zero progradation, over a 3454 m frontage.** Emitted to
`outputs/40_shoreline_retreat/40_07_storm_pair.csv` and
`40_report_numbers.csv`. **No rate is emitted for this pair, ever.** The interval
is carried in days. Annualising it gives 16.2 m yr⁻¹, which has the units of a
rate and the meaning of an arithmetic accident.

**Reading it.** The strongest evidence is not the median: it is that **none of
the 139 normals prograded and the least-retreating sat at +0.76 m**. Tracing
error scatters about zero, so an all-positive field is not what a digitising
artefact produces. For scale, the blind repeat-tracing control above is 2.34 m
median / **5.53 m p95**, and this frontage's measured 2006-2026 rate implies
**1.28 m** over the same 202 days. **Caveat, and it is not small: these two
frames were each traced once, by one operator, and borrow their error estimate
from the 2006 repeat-tracing control rather than carrying one of their own.**

### `_superseded/` — the 2026-08-28 series, withdrawn 2026-08-29

`coast2006_digitised_2026-08-28.kml`, `coast2012_digitised_2026-08-28.kml`,
`coast2020_digitised_2026-08-28.kml`. **Retained for corroboration and audit, not
as inputs.**

**`coast2020` is the one that failed.** Measured on a single normal set, seaward
distance back from the 2026 line: 2006 → 47.88 m, 2017 → 25.04 m, 2021 → 8.00 m,
2026 → 0. Smooth and monotonic. `coast2020` sits at **0.59 m** — effectively on
the 2026 line — when five to six years of retreat should put it ~12 m seaward.
**It is displaced landward by roughly 7–8 m relative to every other line in the
record**, and it alone produced the apparent modern acceleration (0.60 → 2.77 →
3.81) that the re-digitised series does not reproduce (1.81 → 2.37 → 2.14).

`coast2006` and `coast2012` are kept because they **agree** with the new series
(the 2006 pair to 1.71 m), which is what makes them useful as corroboration.

### DCoast_2015.kml — DELETED 2026-08-29

Martin: *"we should remove DCoast 2015 as its not verifiable. I cant tell you
what it represents."* Removed from the repository, not parked. It had been
retained as the D-060 regression anchor; **that role is gone and is not missed**,
because D-060's published 0.65 m yr⁻¹ is reproduced without it — the 1899 dune
edge against the new 2006 line gives **0.645 m yr⁻¹ over 107 years, 0.8 %** — by
a route whose every input has known provenance. Script 40 now anchors there, and
carries a second anchor that depends on no historical file at all.

For the record, since it cannot be re-derived once the file is gone: measured
against the new 24/3/2017 line it lay **+17.46 m seaward at 118 of 118
normals**, where `coast2012` is only +7.55 m seaward of that line. It was
seaward of both 2012 and 2017, so it behaved like a pre-2012 line or a more
seaward indicator, and the recollection that it came from 2017 imagery is not
supported by the geometry.

### The 2026-08-28 series — superseded; kept below for the record

**One source, one method, three epochs.** All three digitised by Martin
Hollingham in **Google Earth Pro 7.3.7.1155** from historic imagery and named
for the imagery date. All three carry the application in an `atom:link`.
**Two of the three carry the reasoning in a `<description>`, not all three:
`coast2006.kml` has no `<description>` element at all** — checked 2026-08-29,
correcting an earlier claim here that every file was self-documenting. Nothing
is lost, since this record holds the same facts, but a reader who trusted the
files to carry their own provenance would have found one of them silent.

**None of the three records the DIGITISING date**, only the imagery date and the
2026-08-28 filing. Whether the coarser 2006 and 2020 lines were traced in a
different sitting from the denser 2012 one is therefore not answerable from the
files, and it bears directly on the indicator-drift question:

| file | imagery date | vertices | supplied as |
|---|---|---|---|
| `coast2006.kml` | 2006-01-01 | 14 | *coast 2006.kml* |
| `coast2012.kml` | 2012-05-26 | 29 | *Coast 26-5-2012.kml* |
| `coast2020.kml` | 2020-04-24 | 14 | *coast 2021.kml* |

With the `id=2` dune-edge line of `coast1899.kml` these give a four-epoch series
on a consistent definition — dune edge throughout — with only the 1899 line
coming from a different source and method.

Coordinates are WGS84 lon/lat, as KML requires. **Registration accuracy is not
recorded for any of the three**, and Google Earth imagery georeferencing is
typically a few metres; over the short recent intervals that is a material
fraction of the signal. It is the main remaining uncertainty in the series.

### DCoast_2015.kml — withdrawn as evidence, RETAINED AS A REGRESSION FIXTURE

**Location: `data/geo/_fixtures/DCoast_2015.kml`** (with its `.qmd` sidecar),
moved there 2026-08-29 from `_to_delete/geo_superseded_2026-08-28/` on Martin's
ruling. `_to_delete/` is a bin, not a fixture store, and this file is wanted.

**Its presence is not reinstatement.** It is withdrawn as evidence — see below —
and kept for exactly one purpose: it is the only input that reproduces D-060's
**published 75.2 m / 0.65 m yr⁻¹** for 1899 dune edge → 2015, which is the sole
anchor any reimplementation of the retreat measurement has. **Verified from its
new location, 2026-08-29: 74.2 m over 116 yr = 0.64 m yr⁻¹ across 148 shore
normals, against the published 75.2 m / 0.65 — 1.3 % on displacement, 1.5 % on
rate.** (An earlier check gave 72.5 m / 0.63, within 4 %; that used the
nearest-distance estimator, and the signed shore-normal one lands closer to the
published QGIS figure.) Script 40 (spec:
`working/updates/NRG_script40_retreat_spec_2026-08-29.md`) asserts that
agreement as its own regression test, and cannot without this file.

**Do not use it in a retreat series.** Nothing in `_fixtures/` is a measurement
input. The modern series is `coast2006` / `coast2012` / `coast2020` — one
source, one method, three epochs.

**It was removed on evidence, not only for want of provenance.** With
`coast2012.kml` available the line could be tested against a consistent series,
and it fails: **DCoast_2015.kml lies seaward of the 2012 line at 10 of 12
sampled longitudes**, despite being dated three years later. Under monotonic
retreat that is impossible. The same bias shows up in the rates — 2006→2015
returns 1.53 m yr⁻¹ over nine years against 2.77 m yr⁻¹ for 2006→2012 over six,
so the later line is *closer* to 2006 than the earlier one is.

The likely cause is a different source or a different definition of "dune edge",
which is precisely what its unrecorded provenance left unresolvable. It was the
modern end of D-060's published 0.65 m yr⁻¹.

### `coastline_hwm.geojson`
- **What:** mean high water for the whole site.
- **Source:** **OpenStreetMap (ODbL)**, `natural=coastline`, via the Overpass API
  — recorded in the file's own properties.
- **CRS:** **EPSG:27700**, declared in the file.
- **Licence:** ODbL. Attribution required; share-alike applies to derived
  databases. **It was not attributed anywhere in the corpus** — found and fixed
  2026-08-28: `report15` Source Data Credits now carries a *Shoreline Data*
  entry naming OpenStreetMap, the Overpass retrieval and the ODbL. This mattered
  more than the historic-map attribution, because the clipped child of this file
  is the distance datum for **every `dist_coast_m` in the study**, not for one
  measurement.
- **Committed:** yes. **Read by:** `src/20_spatial_figures.py`.

### `coastline_eroding_hwm.geojson`
- **What:** the west-facing Caernarfon Bay MHW — the eroding shoreline, the
  distance datum for the whole coastal-gradient analysis.
- **Source:** derived from `coastline_hwm.geojson`; clipped at the Abermenai
  southern tip, Menai Strait and Malltraeth estuary excluded, `vertices 0..48`.
  **All of this is recorded inside the file** as `source`, `description`,
  `derived_from` and `clip` properties. **This is the model the others should
  follow.**
- **CRS:** EPSG:27700, declared. **Licence:** inherits ODbL.
- **Committed:** yes. **Read by:** `src/01_data_prep.py` — so every
  `dist_coast_m` in the study traces to this file.

---

## Google Earth Pro screen captures — the imagery series (46 files)

**What they are.** Screen captures of Google Earth Pro at 1920×1080, taken by
Martin Hollingham. **They are not orthophotos.** They are pictures of a rendered
perspective view, so they carry perspective distortion: absolute areas and
distances measured off them are approximate. Comparisons *between* frames at the
same viewpoint largely cancel it, which is why Script 41's canopy measure is a
comparative index rather than a fraction (D-097).

**Every imagery date, eye altitude and attribution below was READ OFF THE
RENDERED PIXELS on 2026-08-30**, frame by frame, not copied from a filename or
from the manifest's former blanket value. The rendered status bar is the
authoritative source for the date.

**Four viewpoints**, distinguished by the eye altitude and centre the frames
themselves print:

| viewpoint | eye alt | centre | files | what it shows |
|---|---|---|---|---|
| `vp1` | 1.79 km | 53°08'53.91"N 4°22'34.56"W | 12 | partial site: the forest block and its surroundings |
| `vp2` | 3.70 km | 53°08'39.92"N 4°21'58.07"W | 27 | the whole site |
| `vp2_2006` | 3.77 km | 53°08'38.76"N 4°21'57.52"W | 4 | the whole site, a *different* capture position — **not** pixel-registered with `vp2` |
| `vp3` | 6.30 km | 53°07'56.86"N 4°22'10.40"W | 2 | wide Caernarfon Bay, Llanddwyn to Abermenai Point |

`aerial31-3-2026.png` prints **2.00 km** and a centre 3 arc-seconds north of the
other eleven `vp1` frames — it is a shifted viewpoint. It is **left in `vp1`**,
where it already sat and where D-097 records the consequence (it matches only 5
placemarks and all four of its regions are withheld). The geometry is stated
rather than re-grouped, because re-grouping would change what Script 41 registers.

**`site*` frames come in PAIRS, and the `m` suffix means MARKERS.** The plain name
is markers **OFF**; `m` is the same view with the dipwell placemarks **ON**.
Verified on all 15 pairs by differencing each pair and inspecting the result, and
confirmed by eye on `site1-1-2006`, `site22-4-2017` and `site27-5-2010`. `aerial*`
frames carry markers **and** draw the green control polygon; `vp3` frames carry
markers and are unpaired.

**Role follows from that**: registration is done from the markers, so the
markers-ON frame is the **registration** frame, and the texture measurement needs
unoccluded canopy, so the markers-OFF frame is the **measurement** frame.
`aerial_manifest.csv` had this **inverted for all 15 site pairs** and was
corrected on 2026-08-30 — see the note below.

**Where they are held.** Per **D-081** and D-097's note of 2026-08-30 the captures
stay **out of the public repository**: the licensed source stays out, the
attribution travels with the derived product. They live on Martin's machine under
`data/geo/`, ignored by `.gitignore` (`aerial*.png`, `site*.png`, `seabed*.png`),
with `aerial_manifest.csv` tracked because it carries the dates, viewpoints and
attributions a reader needs. Script 41 skips with a notice when the imagery is
absent, its normal state in a clone.

### Attribution is per frame — six distinct rights-holders across the series

The manifest formerly asserted *"Bluesky, Infoterra Ltd & COWI A/S"* on every
row. Google Earth composites several providers and switches between them by date
and area, so one blanket value cannot be right across 2006–2026. Read off the
frames, the series carries:

| attribution | frames |
|---|---|
| Image © 2026 Maxar Technologies | 2010–2012 and 2017 imagery |
| Image © 2026 CNES / Airbus | 2018–2021 imagery |
| Image © 2026 Airbus | 2026 imagery |
| Image © 2026 Getmapping plc | 2009 imagery |
| Image © 2026 Bluesky, Infoterra Ltd & COWI A/S | 2006 and 2009 imagery |
| Image Landsat / Copernicus | 2006 `vp2_2006` / `vp3` frames, as a *second* line |

Some frames render **two** attribution lines (both 2006 whole-site frames, the
2006 seabed frame, and both 20-4-2009 frames); both are recorded. **Three frames
render no attribution line at all** — `aerial28-6-2018.png`, `site28-6-2018.png`
and `site28-6-2018m.png` — checked on a 190 px band, so this is a property of the
28 June 2018 layer and not a crop artefact.

### CORRECTED 2026-08-30: the manifest's `role` column was inverted

For all 15 `site*` pairs the manifest assigned `role = registration` to the plain
(markers **OFF**) frame. `41_canopy_cover.py` selects its registration frames with
`man = man[man["role"] == "registration"]`, so on the whole-site viewpoint **it was
attempting to register from frames with no markers on them.** Flipped on Martin's
instruction (*"the suffix m stands for marker! please flip the column"*).

**What the flip does to Script 41, measured rather than assumed:**

- **No citable value moves.** 44 emitted region-frame values before and after,
  identical keys, maximum difference **0.0**, and `41_report_numbers.csv` is
  byte-identical.
- **The whole-site viewpoint still withholds all 60 values**, for the reason
  D-097 already identifies: the registration bootstrap looks for the control
  polygon's outline, which the `site*` frames do not draw, so 52 of them fail with
  *"registration failed: only 0 placemark(s) matched"*. **The flip does not fix
  that and was not expected to.**
- **The evidence that the flip is nevertheless right** is in the eight frames that
  get past registration to the reference-separation test: their separation
  improves from **0.0019 / 0.0043 to 0.0124 / 0.0104**, three to five times
  better, because the index is now measured on clean frames instead of
  marker-covered ones. Still below the `CANOPY_MIN_REF_SEPARATION` floor of 0.02,
  so still withheld — the crown-resolution limit D-097 describes is unchanged.
- **The two `vp3` frames now enter the pipeline** (they previously had no manifest
  row) and contribute 8 further withheld values, all *"0 placemark(s) matched"*.

Total region-frame values 108 → **116**, withheld 64 → **72**, emitted **44 → 44**.

### CORRECTED 2026-08-30: structural faults in the manifest

* **`site20-4-2007.png` named a file that does not exist.** Its own note recorded
  that the 2007 in the filename was wrong and the frame prints 4/20/2009; the file
  had been renamed to `site20-4-2009.png` and the row never followed.
  **Repointed** to the file on disk.
* **Rows added** for every PNG that lacked one: `site20-4-2009.png`,
  `site27-5-2010.png`, and both `vp3` frames.
* The manifest now has **45 rows for 45 PNGs**; every row names a file that
  exists and every file has a row.

### FOUND 2026-08-30: `site27-5-2010.png` and `site27-5-2010m.png` are misdated

Both render **Imagery Date: 6/19/2011** and sit at the **3.77 km** viewpoint —
not 27 May 2010, and not `vp2`. Their `imagery_date` is recorded as the **rendered**
2011-06-19 and they are assigned to `vp2_2006`, which therefore holds four frames:
the two 1/1/2006 and these two. **Nothing was renamed**; the filenames are left as
they are and the disagreement is recorded here and in the manifest note.

This also resolves the two spellings of that name. **`site 27-5-2010.png` (with a
space) and `site27-5-2010.png` (without) are NOT duplicates** — different files,
different sizes (2 338 408 vs 2 354 319 bytes), different MD5s, and different
content: the spaced file genuinely renders **5/27/2010** at 3.70 km, the unspaced
one renders **6/19/2011** at 3.77 km. Both are kept and both have rows. Note that
the spaced file is therefore a `vp2` **measurement** frame whose `m` partner is
absent, and that `site19-6-2011.png` / `site19-6-2011m.png` render the same
6/19/2011 imagery at the *other* viewpoint.

Three filenames contain a **space** — `aerial 1-1-2006.png`, `site 20-4-2009m.png`,
`site 27-5-2010.png` — and are recorded exactly as they are on disk.

### The frames

| file | imagery date (rendered) | viewpoint | eye alt | markers | role | attribution (rendered) |
|---|---|---|---|---|---|---|
| `aerial 1-1-2006.png` | 2006-01-01 | vp1 | 1.79 km | ON | registration | Image © 2026 Bluesky, Infoterra Ltd & COWI A/S |
| `aerial11-9-2019.png` | 2019-09-11 | vp1 | 1.79 km | ON | registration | Image © 2026 CNES / Airbus |
| `aerial20-4-2009.png` | 2009-04-20 | vp1 | 1.79 km | ON | registration | Image © 2026 Getmapping plc |
| `aerial22-4-2017.png` | 2017-04-22 | vp1 | 1.79 km | ON | registration | Image © 2026 Maxar Technologies |
| `aerial24-3-2017.png` | 2017-03-24 | vp1 | 1.79 km | ON | registration | Image © 2026 Maxar Technologies |
| `aerial24-4-2020.png` | 2020-04-24 | vp1 | 1.79 km | ON | registration | Image © 2026 CNES / Airbus |
| `aerial26-5-2012.png` | 2012-05-26 | vp1 | 1.79 km | ON | registration | Image © 2026 Maxar Technologies |
| `aerial28-6-2018.png` | 2018-06-28 | vp1 | 1.79 km | ON | registration | NO attribution rendered in this frame (verified 2026-08-30 on a 190 px band) |
| `aerial29-7-2019.png` | 2019-07-29 | vp1 | 1.79 km | ON | registration | Image © 2026 CNES / Airbus |
| `aerial31-3-2020.png` | 2020-03-31 | vp1 | 1.79 km | ON | registration | Image © 2026 CNES / Airbus |
| `aerial31-3-2026.png` | 2026-03-31 **⚠ shifted viewpoint, 2.00 km** | vp1 | 1.79 km | ON | registration | Image © 2026 Airbus |
| `aerial8-7-2018.png` | 2018-07-08 | vp1 | 1.79 km | ON | registration | Image © 2026 CNES / Airbus |
| `seabed1-1-2006.png` | 2006-01-01 | vp3 | 6.30 km | ON | registration | Image Landsat / Copernicus; Image © 2026 Bluesky, Infoterra Ltd & COWI A/S |
| `seabed22-4-2017.png` | 2017-04-22 | vp3 | 6.30 km | ON | registration | Image © 2026 Maxar Technologies |
| `site 20-4-2009m.png` | 2009-04-20 | vp2 | 3.70 km | ON | registration | Image © 2026 Bluesky, Infoterra Ltd & COWI A/S; Image © 2026 Getmapping plc |
| `site 27-5-2010.png` | 2010-05-27 | vp2 | 3.70 km | OFF | measurement | Image © 2026 Maxar Technologies |
| `site1-1-2006.png` | 2006-01-01 | vp2_2006 | 3.77 km | OFF | measurement | Image Landsat / Copernicus; Image © 2026 Bluesky, Infoterra Ltd & COWI A/S |
| `site1-1-2006m.png` | 2006-01-01 | vp2_2006 | 3.77 km | ON | registration | Image Landsat / Copernicus; Image © 2026 Bluesky, Infoterra Ltd & COWI A/S |
| `site11-9-2019.png` | 2019-09-11 | vp2 | 3.70 km | OFF | measurement | Image © 2026 CNES / Airbus |
| `site11-9-2019m.png` | 2019-09-11 | vp2 | 3.70 km | ON | registration | Image © 2026 CNES / Airbus |
| `site19-6-2011.png` | 2011-06-19 | vp2 | 3.70 km | OFF | measurement | Image © 2026 Maxar Technologies |
| `site19-6-2011m.png` | 2011-06-19 | vp2 | 3.70 km | ON | registration | Image © 2026 Maxar Technologies |
| `site20-4-2009.png` | 2009-04-20 | vp2 | 3.70 km | OFF | measurement | Image © 2026 Getmapping plc; Image © 2026 Bluesky, Infoterra Ltd & COWI A/S |
| `site22-4-2017.png` | 2017-04-22 | vp2 | 3.70 km | OFF | measurement | Image © 2026 Maxar Technologies |
| `site22-4-2017m.png` | 2017-04-22 | vp2 | 3.70 km | ON | registration | Image © 2026 Maxar Technologies |
| `site24-3-2017.png` | 2017-03-24 | vp2 | 3.70 km | OFF | measurement | Image © 2026 Maxar Technologies |
| `site24-3-2017m.png` | 2017-03-24 | vp2 | 3.70 km | ON | registration | Image © 2026 Maxar Technologies |
| `site24-3-2021.png` | 2021-03-24 | vp2 | 3.70 km | OFF | measurement | Image © 2026 CNES / Airbus |
| `site24-3-2021m.png` | 2021-03-24 | vp2 | 3.70 km | ON | registration | Image © 2026 CNES / Airbus |
| `site26-5-2012.png` | 2012-05-26 | vp2 | 3.70 km | OFF | measurement | Image © 2026 Maxar Technologies |
| `site26-5-2012m.png` | 2012-05-26 | vp2 | 3.70 km | ON | registration | Image © 2026 Maxar Technologies |
| `site27-5-2010.png` | 2011-06-19 **⚠ filename date wrong** | vp2_2006 | 3.77 km | OFF | measurement | Image © 2026 Maxar Technologies |
| `site27-5-2010m.png` | 2011-06-19 **⚠ filename date wrong** | vp2_2006 | 3.77 km | ON | registration | Image © 2026 Maxar Technologies |
| `site28-6-2018.png` | 2018-06-28 | vp2 | 3.70 km | OFF | measurement | NO attribution rendered in this frame (verified 2026-08-30 on a 190 px band) |
| `site28-6-2018m.png` | 2018-06-28 | vp2 | 3.70 km | ON | registration | NO attribution rendered in this frame (verified 2026-08-30 on a 190 px band) |
| `site29-7-2019.png` | 2019-07-29 | vp2 | 3.70 km | OFF | measurement | Image © 2026 CNES / Airbus |
| `site29-7-2019m.png` | 2019-07-29 | vp2 | 3.70 km | ON | registration | Image © 2026 CNES / Airbus |
| `site31-3-2020.png` | 2020-03-31 | vp2 | 3.70 km | OFF | measurement | Image © 2026 CNES / Airbus |
| `site31-3-2020m.png` | 2020-03-31 | vp2 | 3.70 km | ON | registration | Image © 2026 CNES / Airbus |
| `site31-3-2026.png` | 2026-03-31 | vp2 | 3.70 km | OFF | measurement | Image © 2026 Airbus |
| `site31-3-2026m.png` | 2026-03-31 | vp2 | 3.70 km | ON | registration | Image © 2026 Airbus |
| `site4-4-2021.png` | 2021-04-04 | vp2 | 3.70 km | OFF | measurement | Image © 2026 CNES / Airbus |
| `site4-4-2021m.png` | 2021-04-04 | vp2 | 3.70 km | ON | registration | Image © 2026 CNES / Airbus |
| `site8-7-2018.png` | 2018-07-08 | vp2 | 3.70 km | OFF | measurement | Image © 2026 CNES / Airbus |
| `site8-7-2018m.png` | 2018-07-08 | vp2 | 3.70 km | ON | registration | Image © 2026 CNES / Airbus |

### `aerial_manifest.csv`

The tracked index of the series: one row per frame giving filename, imagery date,
viewpoint, role, attribution and a note. **Tracked deliberately** while the
imagery is not (D-081, D-097) — it carries what a reader needs without
redistributing a licensed basemap. Script 41 reads it through
`paths.AERIAL_MANIFEST` and filters on `role`.

Rewritten 2026-08-30: `role` flipped for the 15 site pairs, every attribution
replaced with the one rendered in its own frame, the dangling `site20-4-2007.png`
row repointed, and rows added for the four PNGs that had none. 45 rows, 45 files,
and every attribution in this section is a rendered reading rather than a gap.

## Site, terrain and management layers

**Provenance confirmed by Martin 2026-08-28: he digitised these himself in
Google Earth.** Corroborated file by file — a Google Earth Pro export leaves an
`atom:link` naming the application, and a QGIS export leaves a `<Schema>` block,
so each file states its own origin:

| file | producing tool, per the file | committed | read by |
|---|---|---|---|
| `newborough_dem.tif` | NRW LiDAR DTM (not digitised): the NRW 2 m release of the same Welsh Government 2021–22 LiDAR survey as `lidar_wg_2020_22_10m.tif`, published March 2023 (per Martin, 2026-12-07: "The two dtms are the same. The march date is the publish date I believe"; D-372) | yes | `01b` (phase 6b), `19`, `20`, `map_utils`, `mask_streams_to_land`, `living/` |
| `lidar_wg_2020_22_10m.tif` | Welsh Government LiDAR DTM 2020–22 (DataMapWales tile catalogue, OGL v3.0, © Welsh Government), 1 m tiles averaged to 10 m over 238–246 km E, 361–370 km N by `tools/build_wide_dem.py` (2026-11-29). Private repository (a third-party input); rebuilt by the tool | yes | `01b` (phase 6b, the LiDAR-against-DGPS headline), `26d` (the catchment of Llyn Rhos Ddu, which the project DEM cuts off at N 366000) |
| `lidar_wg_2020_22_tiles.csv` | `tools/build_wide_dem.py` — each tile's survey date, URL and sha256 | yes | the tool's `--check` |
| `site_boundary.kml` | **QGIS export** — see the note below | yes | `make_site_outline` (the source of `site_outline.geojson`) |
| `site_outline.geojson` | `tools/make_site_outline.py` — the exact union of `site_boundary.kml` (D-204, 2026-09-27) | yes | `map_utils.load_site_outline` → `11b`, `18`/IDW maps, `19`, `20`, `40`, `41`, `45` |
| `streams.kml` | plain KML, no tool signature — written by `mask_streams_to_land.py` | yes | `20`, `map_utils`, `living/` |
| `streams_raw.kml` | GRASS `r.watershed` + `r.to.vect` from `newborough_dem.tif`, exported by `v.out.ogr` (regenerated 2026-09-27) | yes | `mask_streams_to_land` |
| `lake_outlet.geojson` | `tools/make_lake_outlet.py` (2026-12-30) — the route along `streams.kml` from Llyn Rhos-Ddu to the tidal ground of the Afon Braint (below mean high water springs); traced on the LiDAR, not surveyed; Martin asked 2026-12-30 whether it follows the ditch | yes | `48` (Paper M's site map) |
| `locator_coast.geojson` | Natural Earth 1:10m coastline (public domain, naturalearthdata.com), clipped to 6.2-2.2 W, 51.2-54.4 N, 2026-12-30 | yes | `48` (the locator inset) |
| `Features.kml` | plain KML, no tool signature | yes | `19`, `20`, `24b`, `29`, `31`, `11b`, `living/` |
| `forest_boundary.geojson` | GeoJSON | yes | `paths.py` (`DATA_FOREST_BOUNDARY`) |
| `clearfell.kml` | **QGIS export** | yes | `13`, `19`, `11b`, `map_utils`, `living/` |
| `clearfell.geojson` | `tools/reproject_kml_to_osgb_geojson.py` from `clearfell.kml` (redefined by Martin 2026-09-30; see the section below) | yes | `paths.py` (`DATA_CLEARFELL`), `01_data_prep.py` (`dist_clearfell_m`) |
| `broadleaf_restock.kml` | Google Earth | yes | `19`, `20`, `config.py`, `living/` |
| `hydrological study area.kml` | Google Earth (Martin, 2026-09-20 — the study-area polygon, added after E27 found report7's 1,172 ha to be the site boundary's bounding box) | yes | Script 12; `make_study_area` (south-east and west edges) |
| `study_area.geojson` | `tools/make_study_area.py` — DEM catchments, river, HWM, hand-drawn SE and west edges (D-203, 2026-09-27) | yes | `01b_water_table.py` (clip; standalone). The E27 / Script 12 switch is still pending |
| `tidal_levels_caernarfon_bar.csv` | UKHO Admiralty Tide Tables vol. 1B, 2026 edition (NP201B-26), secondary port Caernarfon Bar, as supplied by Martin 2026-09-27. © Crown copyright, UKHO, not OGL: private repository from 2026-12-24 (see its section) | yes | `01b_water_table.py` (coastal-head bounds; standalone) |
| `streams.kml` — **derived from `newborough_dem.tif`** via `streams_raw.kml`, not an independent input (see below) | | | |
| `clay.kml` | Google Earth | yes | **nothing** |
| `moad.kml` | Google Earth | yes | **legacy only** — `--coast-source moad` (D-175); **see below** |

Three do not match "digitised in Google Earth", and the difference is in the
files rather than in anyone's memory: `site_boundary.kml` and `clearfell.kml`
are QGIS exports, and `streams.kml` and `Features.kml` carry no tool signature
at all. `streams.kml` is explained (below: it is written by a Python utility, not a
GIS). `Features.kml` is still worth a second look, since it is the most widely
read vector layer in the project.

### `moad.kml` — inert until 2026-09-13, load-bearing since

**This section said the opposite until 2026-09-16 and the correction matters.** As
written on 2026-08-28, in answer to a direct question of Martin's, a
full-repository search for `moad` returned nothing: no script, no constant, no
path helper, no document. It was committed and inert, and the entry said it could
go whenever he said so.

**It is now the site's tidal boundary.** On 2026-09-13 (D-164 item 3)
`warren_flood_prep.py` took it as `ESTUARY_KML`, and `_estuary_control` reads it
to lay pseudo-control points at `ESTUARY_LEVEL_M_AOD` = 0.0 along the seaward
margin for every interpolated water-table surface — phases 13, 14, 15, 16 and,
from 1.40.0, phase 27. **Deleting it would silently remove the boundary condition
from all of them** (`_estuary_control` warns and returns no points rather than
failing). This record was not updated at the time, which is the second half of the
defect the 2026-09-16 Note on D-164 describes.

**What it actually is, measured 2026-09-16 rather than assumed.** A 36-vertex line
with no stated provenance beyond "digitised in Google Earth". Its vertices sit a
**median 75 m** from `coastline_hwm.geojson` — the Caernarfon Bay MHW and Menai
Strait coastline, from which Malltraeth Sands is explicitly excluded — with 29 of
36 within 200 m. So it traces the **seaward** margin the site description names as
the discharge boundary, and the "Malltraeth estuary" label attached to it from
2026-09-13 to 2026-09-16 was wrong about the name alone.

**Settled the same day: it does not hold the boundary any more (D-175).** Martin,
2026-09-16: *"use coastline_hwm.geojson instead of moad.kml"*. From
`warren_flood_prep.py` 1.41.0 `_estuary_control` reads
`coastline_hwm.geojson` — sourced, licensed (OSM ODbL, extracted 2026-06-30),
documented in the Methods Supplement, and already the fixed-head boundary for
Script 20's scrape-drawdown image term. Inside `site.buffer(400)` it gives **130**
control points against `moad`'s **68**, along the same margin (every `moad` point
has a coastline point a median 35 m away).

`moad.kml` is now reachable only through `--coast-source moad`, which exists so
the phase 13-16 figures computed on it before 2026-09-16 can be reproduced. It is
**no longer inert and must not be deleted on the strength of the 2026-08-28
paragraph above**, but nothing adopted depends on it.

### `site_boundary.kml` — the GRASS stream network, used as a mask (settled, D-082)

**Confirmed by Martin 2026-08-29: it is the derived stream network of the study
area, produced in GRASS GIS, made by him.** The pipeline uses it as a **mask**.
It was also recorded as the source of `streams.kml`; **that part is corrected
(2026-09-27)** — see `streams.kml` below.

Its internal layer name is **stream_bound__streama** and it holds **11,715
polygons** across 123,264 vertices in 12 MB — which is what a polygonised raster
looks like, and exactly what a GRASS stream-network extraction produces. That
settles the shape question; `src/utils/mask_streams_to_land.py` beside it does
the corresponding job.

**What the file holds (measured 2026-09-27):** one outline stored as a polygonised raster — 81 DN=0
inter-stream blocks and 11,634 DN=1 stream cells. Their union is a single polygon, 8.616 km², no holes,
4,154 vertices. Since D-204 that union is committed as `site_outline.geojson` by
`tools/make_site_outline.py`, whose `--check` is a check_all gate, and every consumer reads it through
`map_utils.load_site_outline()`; before, eight consumers each parsed the 12 MB file and dissolved it in
their own way (11b took the largest piece's exterior, 56 m² short of the union; Script 40 averaged every
vertex of every piece). The DN=1 cells are a different extraction from `streams.kml`: about 41 % of them
fall on the threshold-4000 network.

**The filename is a description of its role, not an error.** This being a
hydrological study, the **catchment is the unit of study**, so a
catchment-and-stream-derived mask *is* the study-area boundary in the sense that
matters. Not renamed: five modules read it (`19`, `20`, `11b`, `map_utils`,
`kml_io`) and a rename buys tidiness at the cost of touching working code.

### `study_area.geojson` — the study area on the DEM's catchments (D-203, 2026-09-27)

Written by `tools/make_study_area.py` (GRASS; not on the pipeline machine) from the
committed DEM, HWM line and hand-drawn study-area KML; 864.764 ha against the hand-drawn
845.6 ha. Edges, as Martin set them:

- **north** — ridge-crest divides of the single-flow surface basins of 40 ha and over
  (`r.watershed -s threshold=100000`), the north-west basin excluded; basins chosen by seed
  coordinate;
- **east** — the river channel: the `r.path` single-flow line from the ridge-foot drain at
  the northern divide down into the estuary, then the estuary's west bank at HWM;
- **south-east** — the hand-drawn edge, unchanged;
- **south-west** — the Caernarfon Bay HWM (`coastline_hwm.geojson`);
- **west** — the hand-drawn line west of 240,200 E: the western basin runs into the DEM's
  edge at 240,000 E, so the DEM cannot place it.

`--check` rebuilds it and compares (0.000 m² on 2026-09-27). The hand-drawn KML stays the
reference. A wider DTM tile would make the west edge and the inland reach of the north-east
basin decidable; the pipeline does not read this file until the E27 switch is reviewed.

### `tidal_levels_caernarfon_bar.csv` — Admiralty tidal levels for the Newborough frontage (2026-09-27)

Secondary-port levels for Caernarfon Bar from the UKHO Admiralty Tide Tables, Volume 1B: United
Kingdom and Ireland, **2026 edition (NP201B-26)**, supplied by Martin on 2026-09-27. They cover Ynys Llanddwyn and the south-western approach to the Menai Strait.
Chart datum there is **2.72 m below ODN**, so mOD = CD − 2.72 (for comparison, Holyhead's offset is
3.05 m, NTSLF). MHWS, MHWN, MLWN and MLWS are stored as given; HAT is marked approximate.

**Derived values are computed where they are used, never stored.** Mean high water is the mean of
MHWS and MHWN (1.88 m OD). Mean tide level is the mean of the four spring and neap levels (+0.21 m OD).

**Checked 2026-09-27:**
- Each mOD value equals CD − 2.72.
- EasyTide's Llanddwyn Island (port 0480) predictions for that week gave high waters of 4.7–5.1 m CD,
  between MHWN and MHWS.
- The committed HWM line reads a median 1.47 m on the LiDAR, about 0.4 m below this mean high water.
  So the OSM line lies seaward of, or below, the true MHW contour, or the LiDAR reads low on wet sand.
  Neither is established.

**Sources, as Martin gave them (2026-09-27):**
- Levels and the CD–ODN offset: UKHO Admiralty Tide Tables vol. 1B, 2026 edition (NP201B-26),
  secondary port Caernarfon Bar.
- Charted heights and tidal variation cross-referenced from UKHO Admiralty Charts 1977 (Caernarfon
  Bar and Approaches) and 1464 (Menai Strait).
- Context, not data: West of Wales Coastal Group, *West of Wales Shoreline Management Plan 2* (2011),
  Appendix C, Baseline Process Understanding. It covers the Menai Strait's east–west difference
  (about 1.5 m in high water, about 1.5 h in phase) and the tidal amplification northward.

A new tide-table edition can move these levels by a few centimetres. D-205's Revisit-if (spec C)
names that.

**Addendum, 2026-12-24 — not redistributed.** The levels are UKHO Crown copyright and not under the Open Government
Licence, so the file is no longer in this public repository (Martin, 2026-12-24: "Move it to the private repository").
It is tracked by the private repository at the same path, so the pipeline reads it as before
(`paths.DATA_TIDAL_LEVELS`, read by `utils.water_table.tidal_levels()` for Script 01b), and the public `.gitignore`
names it. Copies committed before that date remain in this repository's GitHub history until a history slim
(`tools/slim_history.sh`) removes them. A re-runner without the private repository writes the file from NP201B-26
(or a later edition): a CSV with the columns `level,cd_m,od_m,source` and one row each for HAT, MHWS, MHWN, MLWN and
MLWS, `od_m` being `cd_m` − 2.72. Script 01b reads only MHWS, MHWN, MLWN and MLWS (`od_m`), and stops without the file.

### `streams.kml` — from the DEM, reproducible (corrected 2026-09-27, D-082)

**`streams.kml` is not derived from `site_boundary.kml`.** That file is 11,715
polygons over 240,000–243,962 E and 362,156–365,096 N; `streams.kml` is 3,045
lines reaching 361,529–365,999 N, beyond the polygons at both ends, so the lines
cannot have been cut from them. They come straight from the DEM:

    r.watershed -s -a elevation=dem threshold=4000 stream=s_4000    (GRASS 8.3.2)
    r.to.vect input=s_4000 output=streams_raw type=line             (no r.thin)
    v.out.ogr input=streams_raw output=streams_raw.kml format=KML
    python3 src/utils/mask_streams_to_land.py                        (0.0 m AOD mask)

The export (`streams_raw.kml`, 4,181 LineStrings) was lost and regenerated on
2026-09-27 with this recipe; the utility masks it to 3,045 lines, **every one
identical** to the committed `streams.kml`, 110.28 km of the export's
149.77 km. Single-flow routing and the absence of `r.thin` are both required,
and the threshold is exact: 3,950 adds about 340 stream cells, 4,050 loses about
290. Martin's QGIS project held only the polygonised layer (`stream1.shp`,
identical to `site_boundary.kml`), which is how the missing step was found.

`streams.kml` carries no tool signature because a Python utility wrote it, not a
GIS. `site_boundary.kml` and `streams.kml` are independent derivatives of the
same study-area terrain; neither is an input to the other. What
`site_boundary.kml`'s polygons are, cell for cell, is not established here.

### `broadleaf_restock.kml` — restock year settled at 1995 (D-082)

The polygon is a Google Earth digitisation whose internal name is
**Broadleaf_conversion_1995.kml** (a layer name, not a file). The felling year is consistent everywhere
at **1993**. **The restocking year is not:**

| source | says |
|---|---|
| the KML's own internal name | **1995** |
| `report10.md:256` | *"established following clearfell in 1993 and restocked around **1996**"* |
| `Supplementary_Material.md:75` | *"the 1993 clearfell and **1996** broadleaf restocking block"* |
| `report9.md:898` | *"felled in 1993 and restocked in **1998**"* |

**Settled 2026-08-29: 1995**, which is what the data file itself had carried all
along — the 1996 and 1998 variants existed only in prose. Applied to `report9`,
`report10`, `report11`, Supplementary Material **v1_26** and the commentary in
`config.py` (**v1.13.0**). Felling year 1993 was already consistent throughout.

**One consequence is flagged and deliberately not acted on.**
`BL_CANOPY_FRACTION_2005 = 0.4` was judged against a **1998** restock — seven
growing seasons by the 2005 baseline. On **1995** it is **ten**. That constant
feeds Script 20's 2005→2025 driver-change map, so 0.4 is now likely low and its
stated basis has moved. It is Martin's judgement to revise, not a mechanical
follow-on, so the value stands with the shift recorded (D-082).

It is the same class of defect T-15 pass 1 was built to catch — a document
contradicting itself — and it was missed because that pass looked for computed
numbers, not dates.

## Scrape polygons

`CEH18_scrape.kml`, `CEH21_scrape.kml`, `CEH40_scrape.kml`, `CEH41_scrape.kml`,
`CEH42_Scape.kml` *(note the spelling — `Scape`, not `Scrape`)*, `ceh36_scrape.kml`,
`Scrape_A.kml`, `Scrape_B.kml`. All committed `a4b9ae8`, 2026-06-21. No direct
code reference by filename.

**All eight are Google Earth digitisations by Martin**, confirmed 2026-08-28 and
corroborated by the `atom:link` in every one of them. Each keeps its original
Google Earth layer name internally (*"CEH18 scrape.kml"*, *"Scrape A.kml"*, and
so on).

**Date of `Scrape_A` and `Scrape_B` (2026-11-26, Martin):** both were dug at the same time as the CEH36 scrape,
April 2015 (`config.SCRAPING_DATE_ISO`). Neither contains a well; CEH22 stands 79 m from `Scrape_A` and 104 m from
`Scrape_B`, CEH21 130 m and 188 m (EPSG:27700 distance to the footprint). Martin attributes CEH22's continuing
deepening after 2015 to them (`working/updates/analysis_2026-11-26/ceh21_ceh22_case.py`).

**Dates: the author's recollection, and labelled as such.** Martin states
(2026-08-29) that the intervention dates are from memory. One is different:
`config.py:508` calls **CEH36 the "documented April 2015 dune-scrape site"**, so
that one has a source; the rest do not, and neither does the felling date.

That is a legitimate provenance category — Martin has monitored this site for
twenty-one years and is the best-placed witness — but it is weaker than a record,
and it should be **stated in the methods rather than left implicit**, because
the dates define the before/after split of the study's central quasi-experiment.
A documentary cross-check against NRW or Forestry operations records would cost
little and would close the last soft joint in the BACI design. *Recorded as a
known limitation rather than a gap to be filled silently.*

---

## Notes

- **All KML bodies are WGS84** by specification, whatever the `.qmd` sidecar says
  the source layer was. Anything reading a KML and treating its coordinates as
  British National Grid would be wrong by hundreds of kilometres — worth stating
  because `kml_io.py` and `map_utils.py` both reproject.
- **The `.qmd` sidecars exist but are empty** on every field that matters
  (`title`, `abstract`, `contact`, `dates`, `links`, `fees`). Their `<extent>`
  blocks hold uncomputed float sentinels rather than real bounds.
- Only two files of twenty-four carry machine-readable provenance, and both are
  GeoJSON. KML cannot easily hold it; a `.qmd` beside each KML can.

---

## Resolution discrepancy — the DEM is 2 m, and ten places say 1 m

Read directly from the GeoTIFF header: **2000 × 2500 px, `ModelPixelScale`
(2.0, 2.0)** — a 2 m grid over 4 km × 5 km. `report8 §3` agrees, and states the
source precisely (NRW LiDAR DTM, 2 m, March 2023, DataMapWales).

Ten places say otherwise, all of them captions or data-source text:

**Corrected 2026-08-28.** All ten now read 2 m: `report9.odt` ×6 and
`report15.odt` ×1 edited in place, `Paper1` bumped **v1_24 → v1_25** ×3.
Verified in `content.xml`, since caption text inside image frames does not
appear in a LibreOffice text export. The portal attribution is **not** changed —
see below.

| where | said |
|---|---|
| `report9.md` :193, :699, :703, :723, :725, :735 | *"1 m LiDAR DEM hillshade"* ×6 |
| `Paper1.md` :273, :275, :277 | *"1 m LiDAR DEM hillshade"* ×3 |
| `report15.md` :18 | *"1-metre resolution LiDAR composite datasets … via the Welsh Government's Lle Geo-Portal"* |

**Paper 1 is the one that gets defended (D-064), and three of its figure captions
carry the wrong figure.** Nothing computed depends on it — the DEM is used for
hillshade backgrounds and for ground elevations, and the elevations were
validated against DGPS regardless — so this is a description error, not a
numerical one. It is still a reviewer-visible error in a methods statement.

**Portal naming unified 2026-08-28.** `report15` attributed the data to the
**Lle Geo-Portal** where report8 says **DataMapWales**. These are the same portal
at different times: Lle was decommissioned and its holdings moved to
DataMapWales, and `lle.gov.wales` now serves a decommissioning notice pointing
there. `report15` now reads *"accessed via DataMapWales (the Welsh Government
geospatial portal, successor to the decommissioned Lle Geo-Portal); 2 m DTM,
captured March 2023. © Natural Resources Wales and Ordnance Survey."* — carrying
the current name, the historic one, the capture date and the attribution in one
place. It is the only occurrence of either name outside report8.

*Found 2026-08-28 while filling in this record, not by any document check.*

---

## `1900 copy_modified.tif` stays out of the repo (settled — D-081)

**Settled 2026-08-28.** Source confirmed as the National Library of Scotland;
the file stays out of the public repository. The reasoning below stands, with
the supplier question now answered: NLS terms would in fact *permit*
redistribution, so this is a choice rather than a constraint.

**Not a legal opinion — I am not a lawyer, and the decision is Martin's.** The
factual position, so he can make it:

**The map is almost certainly out of copyright.** OS maps are Crown copyright,
and Crown copyright in a published work runs **50 years from first
publication**. A sheet published in 1901 passed out of copyright in 1951. The
cartography itself is public domain; nothing about reproducing it infringes the
Ordnance Survey.

**The scan is a separate question, and probably also unprotected.** UK Intellectual
Property Office guidance is that a faithful digital reproduction of an
out-of-copyright two-dimensional work is unlikely to attract fresh copyright,
because a straight copy is not "the author's own intellectual creation". A flat
scan of an old map is the textbook case.

**What actually binds is the supplier's licence terms, which are contract, not
copyright** — and those apply whatever the copyright status. This is where the
answer really lies, and it turns on the one thing not recorded:

- **National Library of Scotland** (`maps.nls.uk`) — **this is the source.**
  NLS licences its scans **CC-BY-NC-SA 4.0**. Redistribution is *permitted* with
  attribution, so nothing forbids committing it; but the share-alike term would
  reach the repository, and the non-commercial term sits awkwardly with work
  headed to a subscription journal. Those are the grounds for leaving it out.
- **Old-Maps.co.uk / Landmark** and similar commercial suppliers impose terms
  that generally **do not** permit redistribution.

**Recommendation: keep it out, and record why.** Three reasons that hold
regardless of which supplier it was: the licence is unresolved and the cost of
being wrong is a takedown against a public repo attached to a submission; the
repository does not need it, because the analysis consumes `coast1899.kml`,
which is Martin's own work and unambiguously his to publish; and 7.3 MB of
raster buys no reproducibility that a precise provenance record does not already
buy. The existing decision is therefore sound and unchanged.

**The backup exists.** Keeping it out of git is a licensing decision; having no
copy anywhere would have been an accident. The Google Drive archive at
`01 Projects/Newborough research/NEWBRO_DEM/` holds the original scan, both georeferenced
rasters and the control-point files, and is the authoritative copy. The working
copy in `data/geo/histmaps/` is local and gitignored.

**Settled.** The source is NLS, so the attribution string above is what the
methods section owes — and it is owed whether or not the scan itself is
redistributed, because `coast1899.kml` was traced from it. The remaining action
is a backup outside the repository: keeping it out of git is a licensing
decision, having no copy anywhere is an accident.

---

## Retreat is accelerating — a four-epoch series, and the two ends of the corpus reconciled

*Corrected in place 2026-08-29.* This section was written on 2026-08-28 against a
four-epoch series that included `DCoast_2015.kml`. That line was withdrawn the
same day (register W64) once `coast2012.kml` made a single-source modern series
available and showed the 2015 line lying seaward of the 2012 one at 10 of 12
sampled longitudes. The withdrawal reached the decision log, the changelog and
the register and did not reach this file, which then stood for a day publishing a
retracted rate. The superseded rows and the corroboration claim built on them are
gone; what replaces them is below.

Re-running D-060's method (shore-normals at 25 m along the later line of each
pair, distance to the earlier) across the four epochs, single-source modern lines
throughout:

| interval | n | median | years | rate |
|---|---|---|---|---|
| 1899 → 2006 | 131 | 64.2 m | 107 | **0.60 m yr⁻¹** |
| 2006 → 2012 | 131 | 16.6 m | 6 | **2.77 m yr⁻¹** |
| 2012 → 2020 | 131 | 30.5 m | 8 | **3.81 m yr⁻¹** |
| 2006 → 2020 | 131 | 46.8 m | 14 | 3.34 m yr⁻¹ |
| **1899 → 2020** | 131 | 116.0 m | 121 | **0.96 m yr⁻¹** |

The modern series is internally additive: 16.6 + 30.5 = 47.1 m against 46.8 m
measured directly over 2006→2020, so the two sub-intervals and the span they
partition agree to 0.3 m.

**Monotonic acceleration across three consecutive intervals.** That is the
qualitative claim, and it is robust: 0.60 m yr⁻¹ across the twentieth century
against something of order 2–4 m yr⁻¹ recently. **Its magnitude is a separate
question and is open** — see the caveats below. Do not let the qualitative claim
ride on the quantitative one.

**A defect in `config.py`, and no corroboration.** Forgrave (2020) reports ≈50 m
of retreat, and `config.py` cites that same ≈50 m twice to incompatible windows:
at line 314 as 2014–2020 (giving `COAST_RETREAT_RATE` = 8.3 m yr⁻¹) and at line
411 as "since 2006" (giving `COAST_RETREAT_2005_2025_M` = 50 m). One quantity
cannot have accrued over both windows, and `config.py:413` already declines to
extrapolate 8.3 over twenty years on the grounds that it would overstate the
accumulation. **That defect stands on its own and is recorded.**

**What does not stand is reading Forgrave as corroboration of anything here.**
Read on the 2006–2020 window, ≈50 m sits against 46.8 m measured over that exact
window, about 6 % apart — and that agreement was offered, on 2026-08-29, as
support for the measured series. **Withdrawn.** If the measured field carries a
systematic offset (see the caveats below) then a newspaper figure agreeing with
it to 6 % is most likely either sharing the same indicator confusion — plausible
if it came from comparing photographs — or coincidence. Two unreliable numbers
agreeing is not evidence, which is the objection that retired the earlier
7.74-versus-8.3 claim in this same section, committed a second time with a
different pair. **No external source currently corroborates the modern series.**
Pye & Blott (2024) is the only remaining external measurement of this frontage
and it disagrees by roughly a factor of two, so dropping Forgrave as a mere
newspaper citation would not settle the question — it would remove the source
that happened to agree, and leave both `config.py` constants unsourced, one of
them a divisor in a published construction.

**Why this matters beyond the rate.** D-060 exists because the corpus carried two
coastal-retreat numbers that sat awkwardly together: a short-run 8.3 m yr⁻¹ and a
long-run 0.65 m yr⁻¹, with `config.py` warning that extrapolating the short one
overstates accumulation. The intermediate epochs show the transition, and the
tension resolves — but not as two ends of one series. It resolves because the 8.3
divides a 2006–2020 displacement by a 2014–2020 window. `config.py:413` already
declines to extrapolate 8.3 over twenty years on the grounds that it would
overstate the accumulation: the same objection, reached from the other side and
left unacted on.

**Consequences of the endpoint swap.** Substituting the 2020 line for the 2015
one as the modern endpoint leaves the long-run rate at **0.96 m yr⁻¹** — the
1899→2020 span never involved the 2015 line and is unaffected by its withdrawal.
The 0.63 m yr⁻¹ figure this section previously quoted was the 1899→2015 pairing,
retained below only as the reproduction check on the method.

**Method and status.** Reimplemented independently of QGIS in local
equirectangular metres about the site centroid; over 4 km at 53° N the projection
distortion is far below the 5.95 m georeferencing error and does not bear on the
result. The estimator is **nearest-distance**, which is biased low against true
shore-normal displacement and therefore cannot manufacture a hot rate.
**Validation: run against D-060's own pairing (1899 dune edge → 2015) it returns
72.5 m and 0.63 m yr⁻¹ against the published 75.2 m and 0.65 — agreement within
4 %,** so the method reproduces the original.

**This is INDICATIVE and NOT CITABLE.** Under D-006 a sensitivity becomes citable
only once it is a pipeline output; this is a session computation. To publish any
of it, the measurement needs to become a script with the lines as declared
inputs.

**Caveats that must travel with these numbers.**
- The 1899 line carries ±5.95 m of georeferencing error. Over a short interval
  that dominates — though it does not enter the 2006→2012, 2012→2020 or
  2006→2020 comparisons, which are modern-to-modern.
- The registration accuracy of the Google Earth lines is unrecorded, and Google
  Earth imagery georeferencing is typically a few metres. Over short intervals
  that is a large fraction of the signal. **This is the outstanding
  measurement**: digitising a fixed feature — a road junction, a building corner,
  the forest boundary — in the 2012 and 2020 imagery gives the apparent
  displacement of something that did not move, which is the registration error
  measured rather than assumed. That is the error bar the script should carry.
- **The modern series has a floor in it, and a shoreline does not.** Measured
  again on 2026-08-29 with *signed* shore-normal displacement rather than nearest
  distance, and restricted to the northing band all three modern lines span
  (1470 m, 113 normals): over 2006→2020 **every one of the 113 normals shows
  retreat**, from +24.8 m to +81.1 m. The least-eroding point on the frontage
  gives **1.77 m yr⁻¹**. Pye & Blott (2024) survey the same frontage and report
  **progradation in the north** with retreat concentrated at the southern Twyni
  Penrhos end, up to 16.3 m over 2013–2022 — **≈1.8 m yr⁻¹ at the most active
  point**. Our minimum is their maximum, and where they measure advance we
  measure 40–50 m of retreat. The natural reading is a near-constant **offset of
  order +25 m between the 2006 and 2020 lines** on top of a true signal of
  roughly ±16 m, which is what produces no negatives, a floor above zero and a
  gradient too weak to match either survey. **Until that is resolved the modern
  rates should not be quoted at all** — not 3.81, not 3.34, not 3.50. Full
  working: `working/updates/NRG_retreat_alongshore_probe_2026-08-29.md`. Note
  the estimator matters here and nothing else did: nearest distance is always
  positive, so it cannot see a floor, a sign change or progradation, which is why
  this was invisible until 2026-08-29.
- **The indicator mismatch against Pye & Blott is now measured, not asserted.**
  Sampling the 2 m NRW LiDAR DTM along the same 117 shore normals (2026-08-29),
  **the 2020 line lies 34 m landward of the DTM's 3 m contour, 20 m landward of
  its 4 m contour and 86 m landward of its 0.5 m contour**, sitting at ≈9 m AOD
  — 20–34 m landward of anything a dune toe could mean, and 5–6 m higher up the
  profile. Pye & Blott's sequence is explicitly a **dune-toe** sequence. **These
  are different features on the profile**, and retreat measured at a mid-face
  contour agrees with retreat measured at the toe only if the profile translates
  without changing shape. **This comparison is sound because the line and the
  surface are three years apart**; the ones below are not.
- **The elevations of the 2006 and 2012 lines on this DTM are withdrawn, and so
  is the argument built on them.** A first version of this bullet reported all
  three lines' elevations — 1.86 / 3.64 / 9.36 m AOD — and read their being
  **monotonic in age** as evidence that the displacements are real retreat rather
  than indicator drift. **That is void.** There is one surface here, dated after
  all three lines: sampling it at a 2006 position gives the 2023 elevation of
  that ground, not the elevation at which the line was drawn. The monotonic
  ordering is then near-tautological — three positions ordered in space, read off
  one surface that falls away seaward — and carries no information about what
  each line was digitised at. **The DTM test says nothing either way about drift
  inside the series.** Drift is untested, not weakened; the floor is unexplained;
  and the fixed-feature control is the only discriminating test available.
  (The KMLs' own altitude values are not involved — they are zero in the files,
  and the raster was sampled at the lines' horizontal positions. The fault is
  one DEM against four dates, not the KML encoding.)
- **An incidental corroboration.** `20_spatial_figures.py` builds its erosion
  front as the 0.5 m AOD waterline offset `COAST_DUNE_OFFSET_M` = 100 m inland.
  Measured here, the 2020 line sits **86 m** landward of the 0.5 m contour — so
  the assumed 100 m offset lands within ~14 m of the independently digitised
  line. The constant is supported. It also means that front sits at ≈9 m AOD,
  well up the dune, which is where the erosion field is being applied.
- **The acceleration is not an artefact of the intervals covering different
  lengths of coast.** Restricting all three to a common frontage by *extent*
  moves nothing by more than 0.15 m yr⁻¹ (2.50 / 3.91 / 3.50 against 2.77 / 3.81
  / 3.34). Restricting by *hit-success* instead does not work — `coast2012.kml`
  runs ~400 m further south than the other two, and normals in that gap strike
  its unmatched tail and return a spurious hit. A pass on 2026-08-29 that made
  that mistake reported 22.8 m of progradation at the southern end; there is no
  such progradation, and the report is withdrawn.
- **A median is not a comparison to a profile.** The long-run run showed the
  alongshore rate varying from 1.18 to 0.10 m yr⁻¹, and the median hides that.
  Any comparison against a published profile figure must be made at the
  shore-normal nearest that profile.
- Short intervals amplify everything: a few metres of registration difference
  becomes a whole m yr⁻¹.

---

## The felling date is declared three times, and its provenance is memory

Following Martin's statement of 2026-08-29 that the intervention dates are his
recollection, the code was checked for how that date is held. It is held **three
times independently**:

| where | as |
|---|---|
| `src/utils/clearfell_common.py:309` | `INTERVENTION_DATE = pd.Timestamp('2017-12-01')` |
| `src/utils/scraping_common.py:60` | `INTERVENTION_DATE = pd.Timestamp("2017-12-01")` |
| `src/09b_scraping_propagation.py:73` | `FELL_DATE = pd.Timestamp("2017-12-01")` |

All three currently agree, so nothing is wrong today. **Twelve modules consume
it** — 09a, 09e, 10a, 10b, 10e, 10h, 10i, 10j, 10k, 10m, 10n and
`scraping_common` — and this single date defines the before/after split of the
clearfell BACI, which is the study's central quasi-experiment.

**This is the exact defect D-016 already fixed once.** That entry centralised
`LCSC_DATA_LIMIT` into `config.py` *"from three independent module-local
declarations"* — the same count, the same shape, on a less load-bearing
constant.

**Why it matters more now than yesterday.** A constant whose provenance is
documentary is unlikely to move. A constant whose provenance is recollection
might: if a felling record turns up giving November 2017 or January 2018, the
date changes — and two of the three copies would silently not follow, while
twelve modules carried on importing whichever one they happened to import.

**Done, 2026-08-29 (T-17, D-084).** Centralised onto a single `config.py`
constant and renamed `CLEARFELL_DATE`, "intervention date" being too vague for a
constant that fixes the before/after split of the clearfell BACI. 152 occurrences
across 22 files, with the environment-adequacy control applied: all 19 affected
scripts reproduced byte-identical outputs, 483 of 483. The four intervention
dates now live once, in `config.py`, as ISO strings. The earlier note here said
this was "deliberately not attempted from the desktop bridge, where 31 of 71
`src/` scripts cannot run at all" — that constraint was untested and wrong; it
was six missing packages.

---

## `sea_ridge.kml` — the nearshore ridge digitisation (added 2026-09-01)

**Martin's own digitisation, drawn by eye in Google Earth Pro 7.3.7.1155 and
supplied on 2026-09-01.** One placemark, `sea ridge`, holding a MultiGeometry of
**four polygons**: the dark seabed features he can see off the Newborough
frontage. Not derived from any pipeline output and not traced from a licensed
product — it is an observer's outline over a basemap, so unlike the screen
captures it carries no third-party rights and belongs in the repository (D-081
governs the imagery, not a digitisation made from it).

| ridge | area | centroid (OSGB) | extent | approx. axis | bearing |
|---|---|---|---|---|---|
| R1 | 11.07 ha | E 240296 / N 363075 | E 240056–240597, N 362836–363301 | 400 × 176 m | 51.1° |
| R2 | 9.31 ha | E 240399 / N 362820 | E 240151–240749, N 362480–363153 | 537 × 113 m | 38.7° |
| R3 | 18.75 ha | E 240610 / N 362655 | E 240214–241018, N 362333–363007 | 515 × 205 m | 47.8° |
| R4 | 22.55 ha | E 241106 / N 362078 | E 240501–241699, N 361686–362390 | 775 × 173 m | 57.9° |

**Total 61.68 ha**, union bounds E 240056–241699, N 361686–363301.

**Two things follow from the geometry and are worth recording here rather than
being rediscovered.** The four bearings span **38.7° to 57.9°**, a sub-parallel
set; the 2017 shoreline bears 118°, so all four are oblique to shore-normal and
none is shore-parallel. And **R4 lies almost entirely outside the `site` (vp2)
frame window** — only about a twentieth of it is imaged there — so it can only
be measured on the wide `seabed` (vp3) viewpoint. Any analysis that uses vp2
alone will silently under-sample it.

Measured against each frame's own open-water level (90th percentile of the
imaged sea), all four read darker than open water in **every** usable frame of
both viewpoints; R3 is the strongest, reaching 0.199 of open water in its
darkest quartile on 22 April 2017. The full table is in the W117 register entry.

## `warren.kml` — the warren boundary (added 2026-09-11)

**Martin's own digitisation, drawn by eye over Google Maps on 2026-09-11.** One placemark, `warren`,
a single polygon of **447.2 ha**, bounds E 240957-243795, N 362091-364882. Not derived from any
pipeline output and not traced from a licensed product - an observer's outline over a basemap, so it
carries no third-party rights and belongs in the repository (D-081 governs the imagery, not a
digitisation made from it). CRS OSGB36 / EPSG:27700.

**Why it exists.** `site_boundary.kml` reaches over the **estuary** and the foreshore, so it cannot
bound the warren for flood work: the 2026-09-11 flood read returned a patch in the estuary, and wet
intertidal sand returns closed DEM hollows down to -1.52 m AOD that survive a site-boundary clip.
This polygon is the warren proper.

**Read by:** `src/utils/warren_mask.py` (`WARREN_KML`), whose `warren_on(date)` subtracts the canopy
as at that date; and through it `tools/warren_flood_prep.py`. D-159 governs the use.

**Note the area change.** The site-boundary-derived warren measured 656.9 ha; this is 447.2 ha before
any canopy subtraction. Any figure carrying the older basis predates 2026-09-11 19:26 and must be
recomputed, not converted.

### `site 27-5-2010.png` carries the SAME IMAGERY as `site19-6-2011.png` (found 2026-09-12)

- **What:** two vp2 measurement frames whose rendered status bars read "Imagery Date: 5/27/2010" and
  "Imagery Date: 6/19/2011" respectively — both read from the pixels on 2026-09-12 — and which are
  **identical over the warren**: across the 574,057 frame pixels inside the warren and Script 41's
  analysed window, the maximum difference is **0**. They differ on 1.16 % of the whole image, in a
  strip at the far left outside the warren, plus the status-bar text. `md5sum` differs, because of
  that text; the ground does not.
- **Why:** the **6/19/2011 entry is the 5/27/2010 imagery with a newer patch grafted in** (Martin,
  from Google Earth, 2026-09-12). The patch is the 1.16 % strip at the far left; it lies OUTSIDE the
  warren. **Neither file is misnamed or misdated** — the dates are what Google Earth reports — but
  over the analysis area the two carry ONE measurement, not two. Google Earth's timeline entries are
  composites, so a distinct DATE does not imply distinct GROUND at a given place.
- **Consequence:** the two must never be counted as independent evidence. They were, in the W94
  falsification test (D-159, corrected 2026-09-12), which cost that test half its negatives and put
  the survivor in the calibration set.
- **Checked:** a pairwise sweep of all fourteen readable vp2 measurement frames over the warren finds
  this pair and **no other**.
- **Owed:** a duplicate-detection check over the analysed area before a frame is counted as evidence.

### Google Earth composites a timeline entry from several captures — `site31-3-2020.png` proves it

- **What:** Martin, inspecting Google Earth on 2026-09-12: the March 2020 frame *"has small area to
  the east which is stale imagery from sept 19 which is dry, you can tell by the vertical break in
  colour"*. **Measured and confirmed the same day:** comparing `site31-3-2020.png` against
  `site11-9-2019.png` there is a **hard vertical break at frame column x = 1587** — west of it 0 % of
  warren pixels are identical, east of it **100 %**. The block east of the break is
  **60,799 frame pixels, 10.6 % of the warren in that frame**, and it is September 2019 imagery.
- **Why it matters:** the record puts September 2019 at ONE well at or above ground, so that block is
  **dry imagery presented as a March 2020 flood frame** and will be read as dry. **No scored well
  falls in it** — the eastern warren edge has no dipwell reporting that month — so the 2020-03-31
  score (recall 1.000, precision 0.500) is unaffected, but the flood EXTENT there is
  under-read, and no well in the network could reveal it.
- **The general lesson, which is larger than this frame:** a Google Earth timeline entry is a
  **composite**, not a capture. A frame's status-bar date describes the imagery under the view centre,
  not every pixel in it. The extent of the problem is measured rather than assumed — see the sweep
  below — so a per-frame quantity does not have to be distrusted, but the sweep must be run before
  two frames are treated as independent, and any overlap stated.

### Pairwise overlap of the vp2 measurement frames over the warren (measured 2026-09-12)

Share of the 574,177 warren pixels that are IDENTICAL between each pair, across the fourteen readable
frames. Any pair above a few per cent shares ground and is not independent evidence there:

| share | pair | note |
|---|---|---|
| **100.0 %** | 2010-05-27 <-> 2011-06-19 | one measurement, not two (above) |
| **74.7 %** | 2018-06-28 <-> 2018-07-08 | Martin's enumeration lists a single **May 18** |
| 11.2 % | 2019-09-11 <-> 2020-03-31 | the stale eastern block (above) |
| 2.0 % | 2021-03-24 <-> 2021-04-04 | both scored frames |
| 1.4 % | 2012-05-26 <-> 2017-03-24 | |
| 0.5-0.8 % | five further pairs | |

Martin inspected every frame by eye on 2026-09-12 and found the two that matter; the sweep confirms
both, adds the 2018 pair his enumeration already implied, and finds the small strips he noted an eye
would miss.
- **Owed:** a stale-patch check per frame (compare each frame against every other over the analysed
  area and report identical blocks), and a decision on whether to mask the stale block out of the
  2020-03-31 read.

### Martin's own enumeration of the DISTINCT vp2 images (Google Earth, 2026-09-12)

Read from Google Earth's timeline by Martin rather than from the captured frames, and recorded here
because it does not agree with `aerial_manifest.csv` in several places and the disagreement must be
resolved before any frame count is quoted:

  **Dec 06** (wet, but only just), **June 09**, **May 10**, **May 12**, **May 17**, **Apr 17**,
  **May 18**, **July 19**, **Sept 19**, **March 20** (wet), **March 21** (wet), **April 21** (wet),
  **March 26** (wet).

Thirteen distinct images. **June 2011 is absent**, which is the finding above. The manifest instead
carries 2006-01-01, 2009-04-20, 2012-05-26, 2017-03-24, 2018-06-28 and 2018-07-08 where this list has
Dec 06, June 09, May 12, May 17 and a single May 18 — **six dates to reconcile**. The manifest's dates
were read from rendered status bars, which report the imagery under the view centre; Martin's are the
timeline entries. **Not changed here** — resolving it is a decision, and the manifest is evidence.

**Also owed (Martin, 2026-09-12):** an area in the east carries trees that grow across 2006-2026, plus
two large trees, to be digitised and masked; a canopy that thickens over the series is a darkening
that is not water.

### `warren_control.kml` — Script 41's negative-control region (added 2026-09-11)

- **What:** one polygon, **19.15 ha**, bounds E 241265-241861, N 363367-364043, lying **entirely
  inside `warren.kml`**. Open warren carrying no conifer canopy, so the canopy index measured over it
  should not trend: it is the negative control against which a real canopy change is judged. The
  placemark is named `warren cintrol` in the file - the typo is in the source and is left alone,
  because `src/41_canopy_cover.py` and the committed `41_01_canopy_index.csv` /
  `41_02_change_events.csv` key on the region name `warren_control` as resolved, and renaming the
  placemark would silently orphan fourteen change events.
- **Source:** **Martin's own digitisation, drawn by eye over Google Maps**, supplied 2026-09-07. Not
  derived from any pipeline output and not traced from a licensed product - an observer's outline over
  a basemap, so it carries no third-party rights and belongs in the repository (D-081 governs the
  imagery, not a digitisation made from it).
- **CRS:** OSGB36 / EPSG:27700.
- **Read by:** `src/41_canopy_cover.py` as an analysis region; reaches `41_01_canopy_index.csv` and
  `41_02_change_events.csv`, and through `warren_mask.closure_dates()` the canopy closure dates that
  `warren_on(date)` subtracts.
- **Licence:** derived coordinates only.

### `ranwell_1959_control.csv`
- **What:** digitised pixel↔OSGB control points for georeferencing Ranwell (1959) Fig 3 — Penlon Lake (Llyn Rhos Ddu), shore-line fixes, the ¼-km scale bar, the north arrow.
- **Source:** pixel coordinates read from a 200-dpi render of **Ranwell 1959 Fig 3** (*J. Ecology* 47(3):577). The render is **not committed** — `literature/` is gitignored and the JSTOR scan is in-copyright (D-081 shape; regenerates via `pdftoppm -r 200 -f 8 -l 8 -png 'literature/Ranwell 1 dune.pdf'`).
- **Digitised by:** Claude (Cowork session 01S1HBJn3), 2026-09-06; provisional label-position proxy, certified by the Route-A/Route-B cross-check in `43_03`.
- **CRS:** OSGB36 / EPSG:27700 for the target coordinates.
- **Read by:** `src/43_ranwell_sites.py` (Script 43; W95 / D-140).
- **Licence:** derived coordinates only; the scan stays out of the repos.

### `ranwell_1959_sites_px.csv`
- **What:** digitised pixel positions of the 17 water-table pipe sites (numbered 1–16 and 18) in Ranwell 1959 Fig 3, with each site's number, slack type (open/closed), and height in m OD transcribed from the figure's own table (4.38–11.62 m).
- **Source / copyright / digitiser:** as `ranwell_1959_control.csv` above (same figure, same session, D-081 shape).
- **Read by:** `src/43_ranwell_sites.py` (Script 43; W95 / D-140).

### `ranwell_1959_sites_martin.csv` — Script 43 v2 Route M (D-140 amended 2026-09-08)
- **What:** the 17 Ranwell (1959) water-table pipe sites (numbered 1–16 and 18) as OSGB positions, with `sketch_slack` (the slack the sketch draws each site in: PL, CG, AS, BS), the tabulated OD height, and the source placemark file per row.
- **Source:** **hand-placed by Martin Hollingham** in Google Earth on 2026-09-08 over his own georeferenced warp of Ranwell's Fig 3 (`ranwell_map_modified.tif`, EPSG:27700, 2.23 m/px — **in-copyright, local-only, gitignored**, D-081), exported as `MARTIN-RANWELL-WELLS.kml` (16 sites) and `R9.kml` (site 9); site numbers assigned by nearest neighbour to `ranwell_1959_sites_georef_px.csv`. The sketch was found non-metric on 2026-09-07, which is why the positions are a placement and not a registration.
- **CRS:** OSGB36 / EPSG:27700.
- **Read by:** `src/43_ranwell_sites.py` v2.0.0 (Route M, the headline); the positions, basins and heights then reach `src/44_ranwell_hindcast.py`.
- **Licence:** derived coordinates only; the warp and the scan stay out of the repos.

### `ranwell_1959_sites_georef_px.csv` — the numeral positions on the warp
- **What:** pixel (`tif_px_x/y`) and OSGB position of each site's printed numeral on `ranwell_map_modified.tif`; a label-position proxy that recovered sites 2, 3 and 7 and is carried in `43_01` as `georef_easting/northing` so the hand move from it is visible.
- **Source:** read off the warp by Claude (Cowork session `01PhSvhMMGSWW9UnSFdTK5GU`), 2026-09-07/08.
- **CRS / licence / read by:** as above.

### `ranwell_features.kml`, `ranwell_ridge.kml` — Martin's traced slack outlines and ridge (overlay only)
- **What:** two slack outlines (LineStrings) and one ridge line traced by **Martin Hollingham** in Google Earth from the sketch, 2026-09-07/08. `ranwell_ridge.kml` was renamed on 2026-09-08 from its original space-separated filename (moved to `_to_delete/`).
- **Read by:** `src/43_ranwell_sites.py` v2.0.0, drawn on `43_04_overlay.png` for comparison only — no test reads them (the 2026-09-08 sweep showed the sketch's slack outlines are not metric objects either).

### `ranwell_1959_sites_refined.csv` — 2026-09-08 bridge prototype of Route H (superseded)
- **What:** the first height-refinement table (16 sites; site 9 absent), kept because the D-140 amendment cites its numbers (offset +0.06 m, moves of 44/42 m at sites 1 and 12). Superseded by `outputs/43_ranwell/43_01_ranwell_sites.csv`, whose Route H uses bilinear DEM sampling and a 5 m-smoothed slope and therefore gives a different offset (+0.16 m, MAD 0.14). Not read by any script.

### `felling_1998_1.kml`, `felling_1998_2.kml`, `felling_1998_3.kml`
- **What:** the three 1998 forest felling compartments around the 2017 clearfell, each a single polygon. Split from `1998_felling_ area1.kml` (one MultiGeometry placemark, 3 polygons) into one polygon per file so Script 41 can measure each separately. Centroids (OSGB via lon/lat): area 1 ≈ −4.3790°,53.1466° (W of the clearfell), area 2 ≈ −4.3784°,53.1446° (S), area 3 ≈ −4.3760°,53.1501° (N).
- **Source:** digitised by **Martin Hollingham** (KMZ → KML), 2026-09-06, from his knowledge of the 1998 felling; delineates the older felled-and-replanted blocks whose canopy-closure state W96 measures.
- **CRS:** WGS84 lon/lat in the KML; reprojected to EPSG:27700 in Script 41.
- **Read by:** `src/41_canopy_cover.py` v2.3.0 (regions `felling_1998_1/2/3`, kind `observed` — measured, not subtracted from the forest control). W96.
- **Note, 2026-10-03 (Martin):** the trees around NW9 — `felling_1998_1` — are natural regeneration, not planted. NW9 itself is broadleaf and was never felled, though the polygon takes it in by about 5 m. Column and group names that say "replant" (`in_1998_replant`, Script 44 `replant_1998`) are names, not a record of planting.

### `felling_1998_1.geojson`, `felling_1998_2.geojson`, `felling_1998_3.geojson`, `broadleaf_restock.geojson` — EPSG:27700 reprojections (W96 / D-141)
- **What:** committed EPSG:27700 GeoJSON reprojections of the three `felling_1998_{1,2,3}.kml` compartments (above) and of `broadleaf_restock.kml` (the 1993/1995 broadleaf restock block). Each is a `FeatureCollection` with one `Polygon`, structured to match `forest_boundary.geojson` — the outer ring is `features[0].geometry.coordinates[0]` as `[[E, N], ...]`.
- **Source:** produced from the committed WGS84 KMLs by `tools/reproject_kml_to_osgb_geojson.py` (`gpd.read_file(kml).to_crs("EPSG:27700")`), 2026-09-06. Reprojected once and committed so the pipeline reads them with pure numpy and no CRS/GIS dependency — the same dependency-free pattern as `forest_boundary.geojson` and `coastline_eroding_hwm.geojson`.
- **CRS:** EPSG:27700, declared in each file's `crs` member.
- **Read by:** `src/01_data_prep.py` v1.15.0 `_replant_proximity()` (the `in_1998_replant` / `dist_1998_replant_m` / `dist_broadleaf_restock_m` columns of `01_locations.csv`) and `src/10a_ancova_baci.py` v1.12.0 (the exposure index of `10a_11_replant_proximity.csv`). W96 / D-141 canopy-confound sensitivity.

### `forest shore clearance April 2015.kml`
- **What:** a strip of pine cleared along the foreshore south-west of the 2017 clearfell, one polygon, 5.57 ha, about 540 m long and 100 m wide; 280 m from the clearfell at its nearest.
- **Source:** digitised by **Martin Hollingham** (Google Earth Pro), supplied 2026-10-03, dated by him "April 2015, the same date as the CEH36 scraping".
- **Dated from imagery (2026-10-03):** Landsat 7/8 bracket the clearance between **29 October 2014 and 21 March 2015**. A partial scene on 24 January 2015 suggests most of it was done by then. Sentinel-2 starts in July 2015 and shows the strip already bare. Findings: `working/updates/clearance2015/FINDINGS.md`.
- **Date, 2026-11-25 (Martin):** "the forest was cleared after May 2012 — the forest is there in the aerial photo but missing in March 2017; I have no photos in between." The aerial imagery therefore brackets the clearance **between May 2012 and March 2017**, and the file name's "April 2015" is not a date. Script 50d (1.1.0) now estimates the step date over 2012-06..2017-03 (`config.E8F_STEP_WINDOW`) rather than assuming it. The Landsat bracket above is satellite, not aerial, evidence and is kept as recorded; which governs is Martin's call.
- **Wells within 250 m:** CEH3, CEH35, CEH19 and CEH17 (the two clearfell coastal controls), CEH4 (the CEH36 scrape-pair control), CEH38, NW9, CEH36, CEH31 and CEH16 (clearfell edge wells), FE3.
- **CRS:** WGS84 lon/lat.
- **Read by:** `src/50_record_length.py` 1.7.0 E8f (D-236), via `paths.DATA_SHORE_CLEARANCE_2015` and `utils/kml_io.read_kml`; since 2026-11-24 `src/50d_two_stores.py`, and since 2026-11-25 `src/25_coastal_gradient.py` 1.41.0 (25_21 `dist_shore_clearance_m`).

### `clearfell.geojson` — EPSG:27700 reprojection of the 2017 clearfell (added 2026-09-30)
- **What:** the `clearfell.kml` compartment as a committed EPSG:27700 `FeatureCollection` with one `Polygon`, the same structure as the four reprojections above (outer ring at `features[0].geometry.coordinates[0]`, 23 vertices).
- **Source:** `tools/reproject_kml_to_osgb_geojson.py data/geo/clearfell.kml data/geo/clearfell.geojson`, run 2026-09-30 in a cloud session (geopandas 1.x / pyogrio) against the KML Martin redefined on the L14 the same day; the KML stays the drawn source and is regenerated into this file whenever it changes.
- **CRS:** EPSG:27700, declared in the file's `crs` member.
- **Read by:** `src/01_data_prep.py` v1.27.0 `_replant_proximity()` — the `in_clearfell` / `dist_clearfell_m` columns of `01_locations.csv`, the committed source of "FE1, approximately N m outside the felled boundary" (report9 §4.12, report8).

## `seabed_control_2026-09-11.kml` / `.csv` — offshore registration control (added 2026-09-11)

**Generated, not digitised.** 78 synthetic control points produced by Cowork session
`01EX1apYKoBc2ZK6JygAcaBh` (`claude-opus-5`) on 2026-09-11 from two committed sources —
`sea_ridge.kml` (to exclude the ridges) and `outputs/01_locations.csv` (to exclude the wells). No
imagery was traced and nothing was drawn by eye; the positions carry no observational content and are
**not** a feature delineation. They exist only to give Google Earth captures detectable markers with
known ground coordinates where the dipwell network cannot reach.

- **Why they were needed.** Registration seeds on the well-marker constellation, and the wells stop at
  N 362615 while ridge R4 runs south to N 361686, entirely offshore of them. A frame tight enough to
  resolve R4 contains **no wells at all**, so it could not be registered from pins. With this file
  loaded a 1.15 km capture over R4 carries 20 control points.
- **CRS.** Positions generated in OSGB36 / EPSG:27700 and converted to WGS84 for the KML via pyproj
  3.7.1. The `.csv` carries both: `name, easting, northing, lon, lat`. **The CSV is the control table** —
  the KML is only the thing Google Earth renders.
- **Placement rules, each with a reason:**
  - **Pseudo-random, never a grid.** Script 41 v2.0.0 recorded `site24-3-2021m` yielding 97 marker blobs
    and still matching four: a lattice makes every local neighbourhood identical and the constellation
    vote has nothing to lock onto. Jitter makes each local pattern unique. Seed 117, reproducible.
  - **None inside a ridge, none within 45 m of one** — a marker must never occlude the pixels being
    measured.
  - **None within 70 m of a well**, because `CANOPY_MARKER_DILATE` is measured off for merging adjacent
    markers.
  - **Minimum separation 107 m** — about 54 px at 2 m/px, clear of the `CANOPY_MARKER_MIN_PX` = 12 to
    `CANOPY_MARKER_MAX_PX` = 1500 blob range.
- **Read by:** nothing yet. Intended for the Script 42 registration path (W117) and available to any
  capture needing offshore control.
- **Licence:** derived coordinates only, generated from committed project data. No third-party rights.

## `seabed22-4-2017-o.png`, `-w.png`, `-e.png` — tighter 22 April 2017 captures (added 2026-09-11)

Three Google Earth Pro screen captures of the **same date and provider** as `seabed22-4-2017.png`,
taken closer in to defeat the resolution limit that disqualifies the seabed viewpoint. Martin
Hollingham, 2026-09-11. Imagery **© 2026 Maxar Technologies**; date, eye altitude and centre read from
the rendered status bar; attribution read from the rendered image. Not orthophotos. Markers ON —
dipwells plus `seabed_control_2026-09-11`.

| file | eye alt | centre | coverage |
|---|---|---|---|
| `-o` | 3.59 km | 53°08'10.53"N 4°22'44.87"W | Llanddwyn Bay overview |
| `-w` | 1.99 km | 53°08'15.39"N 4°22'48.92"W | bay west |
| `-e` | 1.99 km | 53°07'53.31"N 4°22'01.37"W | bay east, toward Abermenai |

**Ground sampling distance is the point of them.** Scaled from the committed 4.765 m/px at 6.30 km, the
1.99 km pair sits near **1.5 m/px — inside `CANOPY_MAX_GSD_M` = 2.0**, where the 6.30 km frames are 2.4×
outside it. The overview is near 2.7 m/px and remains outside. **These are estimates.** The real figure
comes from each frame's fitted transform and is emitted as `gsd_m` in `41_03_registration.csv`; quote
that, never the estimate.

**Two defects recorded so they are not rediscovered:**

1. **They are 1920 × 1040, where every earlier frame is 1920 × 1080, and the side panel is open.** The
   crop margins are fractions (corrected 2026-08-31 for exactly this class of problem), so the height
   change is absorbed. **The width is not.** Measured from the pixels, the map area starts at **x = 204**
   in `seabed22-4-2017.png` and at **x = 349** in these three, because the Places panel is wider.
   `CANOPY_CROP_FRAC_LEFT` = 0.112 is 215 px, so roughly **134 px of user interface falls inside the
   analysed window** — harmless to a sea ROI derived by inverting the transform, but not to any
   frame-quality gate that reads whole-frame luminance, saturation or glint statistics. Either
   re-capture with the sidebar collapsed and the imagery slider closed, or give these three their own
   crop fractions and say why.
2. **They are not viewpoint vp3.** `_viewpoint()` keys on the filename prefix, so "seabed" anything is
   pooled with the 6.30 km pair — and that function exists because the texture index is comparable
   within a viewpoint and not between. A threefold GSD difference is not one viewpoint. The manifest's
   `viewpoint` column should govern instead of the filename. Proposed **vp4** for the 1.99 km pair (same
   scale, different centres, so different coverage rather than repeats) and **vp5** for the overview.

**Not yet in `aerial_manifest.csv`**, so Script 41 cannot see them. Draft rows, column-compatible, are
at `working/updates/seabed_manifest_rows_2026-09-11.csv` pending the vp4/vp5 decision.

**Licence:** the frames are licensed imagery and stay out of the public repository — `data/geo/*.png` is
gitignored per prefix and `seabed*.png` covers these names (checked 2026-09-11). D-081 / D-124 govern.

---

## The 2026-09-12 tiled capture series — registration inventory (157 frames)

**What the series is.** 157 screenshots taken on 2026-09-12 between 16:58 and 17:47 BST, tiling the
warren at eye altitudes of roughly 1.0–2.3 km across fourteen readable imagery dates, with
`data/geo/georef_grid.kml` (180 control points on a 200 m OSGB grid) overlaid for registration.

**They are markers-ON / markers-OFF PAIRS, and that is why half of them will not register on their
own.** In timestamp order the registered/unregistered sequence reads `R R . . R R . .` almost without
exception, at gaps of 5–12 s. Measured over the analysed window — Script 41's `_frame_window`, less the
top 48 rows, because the time slider sits inside it and moves with the timeline date — an accepted
twin pair differs on **0.33–0.88 % of the area (median 0.45 %), in a few dozen blobs of about
170 px**: the pin icons being switched off, and nothing else. A pair that is not the same view
differs on **62.7–75.5 %**. The two frames' status-bar dates, read independently from the pixels,
**never contradict**: 52 pairs agree, 15 have one side unread, 0 disagree.

So a markers-OFF frame inherits its partner's homography exactly. The test is the frame difference
itself, and it is also the guard: the frames that are *not* the same view differ on 33–89 % and are
refused.

**The brightness threshold was the second cause.** `ingest_capture.py` 1.3.0 detected rings at
min-channel > 200; on the 16 frames the pair fill could not reach, sweeping the threshold down
registers **7 more, every one of them below 200** (170 ×4, 145, 120), four at 1.00 m/px with
residuals of 0.58–0.99 m. A white icon over dark pine does not reach 200 in its dimmest channel.
1.4.0 sweeps and lets the grid fit choose.

**Where it stands: 154 of 157 located — 81 registered on a control net, 73 inherited from a twin,
3 open.** Direct fits: GSD median 2.04 m/px (33 of 81 at ≤ 1.6 m/px), residual median 1.41 m, against
2.884 m/px and 3.93 m for the committed site series. The three open frames are all markers-OFF
captures: `Screenshot from 2026-09-12 17-00-52.png` (2017-04-22) and `…17-24-17.png` (2009-04-20),
whose twins also failed, and `…17-09-26.png` (2006-01-01), whose twin was captured at a different
window size (see below). Every date keeps at least three direct registrations, so no date is lost —
only tile coverage on three of them. Seven registered frames still carry no date: their bars would
not read and they have no twin to borrow one from.

**ONE FRAME WAS CAPTURED AT A DIFFERENT WINDOW SIZE.** `…17-09-19.png` is 1920 × 1080; the other 156
are 1920 × 1040. It registers on its own, but its twin cannot inherit from it, because a 40-row
difference puts the map area somewhere else and the transform does not carry.

The inventory — one row per capture, status, source frame where inherited, the measured difference
from it, and the fit — is `working/updates/W159_registration_inventory.csv`. The fill is a pass in
`tools/ingest_capture.py` 1.5.0 (`_same_view`, `_twin_fill`), not a measurement beside it.

**Licence:** these frames are licensed imagery and stay out of the public repository. D-081 / D-124
govern.

### Dates: all 157 captures dated, two timeline entries new, and two bars overruled

The seven registered captures whose status bar would not read were read from Google Earth by Martin
(2026-09-12). `data/geo/capture_dates_by_hand.csv` is the register, one row per frame with the reason,
and `tools/ingest_capture.py` 1.6.0 reads it: a hand reading **overrides the bar**, and is the only
route by which a date outside `aerial_manifest.csv` can enter. The candidate set the OCR matches
against grows with it, from sixteen dates to eighteen.

**Two imagery dates were not in the enumerated set: 2009-12-31 and 2016-12-31.** Google Earth renders
an annual composite layer at 31 December, and two tiles in this series sit on one. Two captures each.

**And two status bars are wrong about their own imagery — measured, not supposed.**

| capture | bar reads | imagery is | evidence |
|---|---|---|---|
| `…17-05-08.png` | 5/27/2010 | **2009-12-31** | same ground as `…17-04-59.png`, whose bar reads 12/31/2009: 0.44 % of the window differs, in 41 icon blobs |
| `…17-05-56.png` | 3/24/2017 | **2016-12-31** | same ground as `…17-05-50.png`, whose bar reads 12/31/2016: 0.47 % of the window differs, in 43 icon blobs |

So **the bar is the timeline position, not the capture** — the same lesson as the 2010-05-27 /
2011-06-19 duplicate of the vp2 series, but this time with both labels legible and a twin pair to
prove the ground is one surface. A frame's date is a claim to check wherever it matters.

**What it does NOT establish.** These are 1.0–2.3 km tiles; Google Earth serves different imagery at
different zoom levels for the same timeline position, so nothing here shows that the committed vp2
frames at 3.70 km labelled 2010-05-27 and 2017-03-24 are mislabelled. **It is a reason to check them
against these tiles where they overlap, and that check has not been made.** Both labels matter: one is
the flood read's negative control, the other is the frame `FLOOD_OTSU_MAX_Z` = −0.75 excludes.

Every capture in the series now carries a date: **sixteen dates across 157 frames**, none undetermined.

### Capture convention from 2026-09-13: NO OVERLAYS, and overlap instead of twins

**Markers are no longer captured, and the ON/OFF twin discipline is retired for new frames.**
Registration is now SIFT feature matching against the committed vp2 frames
(`tools/tile_register_sift.py`), which keys on ground texture and not on placemarks, so every overlay
is pure cost: it covers ground that is being measured and it adds features the reference frame does not
have. Measured 2026-09-13: the markers-OFF captures register on their own merit at the same agreement
as the markers-ON ones (r 0.55-0.98, median 0.93, across 155 of 157 frames).

Capture with the georef grid OFF, the dipwell placemarks OFF, and the `warren` polygon OFF — that last
one renders as a white fill over the north-west forest and blanks the very texture the match needs.
The status bar stays, because the imagery date is still read from it.

**What the twins provided, overlap now provides.** A fit is accepted only where it agrees on the ground
with another capture of the same place, so each new frame needs a neighbour overlapping it by roughly a
third — and, at the edge of the existing block, overlapping the already-registered tiles too. Two
frames of the identical view no longer buy anything.

Every frame should carry some dune ridge: a frame that is mostly beach and sea has too little texture
to match on. The agreement gate refuses such a frame rather than mis-placing it, but the capture is
wasted.

**Outstanding gap, measured 2026-09-13** (`W159_coverage_gap.png`): the north-west block against the
seaward boundary, about E 241100-242100 / N 363350-364080 — 53 ha missing on 2020-03-31, 2010-05-27 and
2017-03-24, and 10 ha on 2021-03-24 and 2009-04-20. A southern-tip triangle of roughly 2 ha below
N 362400 is missed on every date. Priority is 2020-03-31: it is a wet date and the gap is 14 % of the
warren.

## The nadir capture series and the random control net (added 2026-09-15; D-169)

### `georef_random.kml` / `georef_random.csv` — the control net that registers a capture
220 blue pushpins, Poisson-disc placed inside `warren.kml` + 150 m, no two within 120 m
(nearest-neighbour spacing 120–207 m), OSGB coordinates in the CSV, WGS84 in the KML via the
same Helmert path every other KML here uses. **Random because D-160 showed a regular lattice
(`georef_grid.kml`) aliases against itself**: with no repeating pattern a partial view registers
with no prior, by a translation vote. Measured: 80–120 pins per frame at 0.27–0.48 px on every
capture so far. `georef_grid.*` stays because `ingest_capture.py` still references it; it is not
used for registration any more.

### `Screenshot from 2026-09-14 20-20-*.png` (4) and `Screenshot from 2026-09-15 09-*.png` (19)
Google Earth Pro, **top-down, Terrain OFF**, eye altitude 2.18 km (2021 set) and 2.04 km (the
rest), the random net drawn on, ~1.4–1.5 m/px. Dates and roles in **`nadir_captures.csv`**
(filename, imagery_date, pin_tip_n_m, note). `pin_tip_n_m` is the distance the placemark anchor
sits north of the point the detector returns and depends on the icon scale GE drew (7 m at 0.9,
10 m at 0.5 — measured by Martin on the imagery); it belongs to the capture, not to code. The
2026-09-15 frames are markers-on/off twins; the clean twin supplies the pixels. Gitignored
(`data/geo/Screenshot*.png`) for D-081's reason; attribution as the status bar prints it (CNES /
Airbus for 2021 and 2019; Maxar for 2012).

### `Screenshot from 2026-09-15 16-1*.png` (8) — the 2020-03-30 set, with a mosaic seam
Same viewpoints (the `capture_guide_4_frames.kml` frames), 2.04 km, Terrain OFF, pins at icon
scale 0.5 with clean twins. **Google Earth's 30/3/2020 layer is a mosaic**: east of a
north–south tile edge the imagery is 11/9/2019 (Martin, from the status bar). The seam's screen
column in each frame (`seam_x_px`, side `E` in `nadir_captures.csv`) was found as the largest
step in the frame's column means and confirmed by eye; phase 26 excludes the eastern tile, so
the date's `warren_covered_pct` is the part of the warren the 2020 imagery actually shows.
Captured to VALIDATE the Sentinel-2 wet-floor rule at a second wetness (Sentinel 2020-03-25 read
13.8 % wet floor against 25 % on 2021-04-04), not to recalibrate it.

### `flood_extent_2021-03-24_vetted.kml` — the accepted extent (D-169)
1,646 bodies, 106.47 ha. Read by `warren_flood_prep.py` phase 26 from the four 2021 nadir
captures (luminance ≤ 80 = 27 below the frame median, inside `warren.kml`, ≥ 10 m² at the time),
then **vetted body by body by Martin in Google Earth on the 24/3/2021 imagery**: the three folders
under 25 m² unticked wholesale, 139 bodies deleted, six drawn by hand. It is `TRUTH_KML`. What it
maps is standing water mostly under 15 cm over the slack sward together with saturated floor —
*wet slack floor*, the wording the documents use.

### `flood_extent_2021-03-24_review.kml` — Martin's decisions, as saved from Google Earth
The file he saved: every body from the read with `<visibility>0</visibility>` on the ones he
unticked, the deleted ones absent, his own polygons present. Kept beside the vetted file as the
provenance of the vet.

### REMOVED 2026-09-15 (Martin: keep the KMLs he edited; remove those that derived slack floors
from GE imagery without his hand on them)
- `flood_truth_2021-03-24.kml` — the 62.57 ha extent read through the 3.7 km capture's single
  homography, 5–40 m off the ground in places. Git history `5391523`; D-169 note.
- `digitise_2012-05-26.kml`, `digitise_2020-03-31.kml`, `digitise_2021-03-24.kml`,
  `digitise_2021-04-04.kml` — the tiled-series "work order" outlines of 2026-09-12. Same commit.
- `slacks/` (untracked; the 2026-09-12 tiled captures, 552 MB, ruled out by Martin — "vp2 only"),
  the dipwell-registered dry screenshots of 2026-09-15 08:xx (unusable: 17–27 pins, ~4 m, drifting
  between them), `site4-4-2021_vp2b_*.png`, `DELETABLE.csv` — deleted from disk.

**Addendum (2026-12-25):** Martin chose to move the file and have Script 01b stop (2026-12-25: "Move it to the
private repository and have script 01b stop"). `utils/water_table.py` 1.3.0: when the file is missing,
`tidal_levels()` stops with a message naming the source (Admiralty Tide Tables vol. 1B, NP201B, secondary port
Caernarfon Bar), the header and the five levels to enter, so a re-runner can rebuild it from the tables.
