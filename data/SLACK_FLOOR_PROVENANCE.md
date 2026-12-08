# `slack_floor_wells.csv` — which dipwells stand on a slack floor, as field knowledge

**This file is an observation, not a measurement, and it is NOT a floor datum.** D-321 fixes what
it may and may not be used for. Read that entry before using it for anything.

## Why it exists

D-294 moved the community comparison from cluster means to single wells, and D-295 then had to ask
which wells stand on a slack floor. D-296 (2026-11-02) stopped that line of work on Martin's
ruling — *"we can't do MSL analysis properly, not without a proper DGPS survey, which is outside
the remit of our study"* — and retired D-295, which had been drafted and never shipped.

On 2026-11-09 Martin said he can state which wells stand on a slack floor, and asked the question
that had stalled the work: *"what counts as the slack floor — if its 20cm above is that the floor
or are we counting only the lowest point."*

**The arithmetic says why that question cannot be settled by eye.** Curreli's SD15b and SD16 sit
0.61 and 0.98 m below ground (0.64 / 0.96 on the Dune Managers Handbook's levels; D-242,
`outputs/11b_spatial_thresholds/11b_report_numbers.csv`). The band that separates the wet-slack
class from the dry-slack class is therefore **37 cm**, or 32 cm. A 20 cm uncertainty in what counts
as the floor consumes more than half of it — which is why D-296's `Revisit-if` asks for the floor
surveyed *"to better than about 0.1 m"*.

So the membership is recorded as what it is — field knowledge, useful for several things that need
no 0.1 m — and the elevation question stays where D-296 left it. The route to an elevation without
a DGPS campaign is **D-159**'s waterline-as-contour from the dated frames, which has been deferred
to a person since 2026-09-11 and whose rationale removes the definitional question outright:
*"no assumption about where a floor sits relative to anything."*

## What it may be used for

- scoping the DGPS survey of the slack floor that **D-296 rule (2)** already recommends: which wells
  it would have to visit;
- saying which wells the **van Willegen** quadrat check applies to (the quadrats are surveyed to
  quadrat ground; the check is only meaningful where a well stands on the same surface);
- qualifying a statement about slack wetness as being about slacks rather than ridges.

## What it may NOT be used for

- as a ground or floor **elevation**, or any substitute for one;
- to reinstate the comparison against SD15b / SD16, or any MSL comparison D-296 stopped;
- as a pipeline input. **Nothing in `src/` reads this file**, deliberately. The per-well pipeline
  table is `data/well_metadata.csv`, which six scripts read and `input_provenance_lint` hashes; a
  column added there would put every level-derived output into "produced from an input that has
  since changed" and demand a full re-run for an attribute no script computes with.

## The columns

| column | meaning |
|---|---|
| `well` | the well's name as the reading hub and `well_metadata.csv` spell it |
| `cluster` | `Cluster_Label` from `outputs/02_cluster_stats.csv`, blank where the well is not in the 66-well reference network |
| `in_well_metadata` | `yes` where `data/well_metadata.csv` has a row, `no` for the 27 wells that exist only in the reading hub. **This says which wells the PIPELINE's CSV covers — nothing more. Every well here has a surveyed position regardless; see the corrections below.** |
| `last_reading` | the newest month in `living/readings_living.csv`, blank where the hub has no readings at all |
| `lon`, `lat`, `position_source` | the committed surveyed position and the file it came from: `data/geo/well_locations.kml` (115), `data/geo/DIPwells.kml` (9), or `well_metadata.csv`'s E/N (1, `pdfs`). WGS84 as the KML gives it, not OSGB — these are for placing the well, and nothing computes with them |
| `dist_coast_m`, `ground_source` | copied from `well_metadata.csv` as an aid to placing the well; not authoritative here, and blank for the hub-only wells |
| `slack_floor` | `yes`, `marginal`, `no` or `unknown` |
| `source` | who says so — `martin` for field knowledge, or the file or survey it came from |
| `dated` | when that was recorded, `YYYY-MM-DD` |
| `note` | anything that qualifies the call |

**`marginal` exists because of Martin's own question.** A well sitting a little above the lowest
point of a slack is the case that has no good binary answer, and recording it as `yes` or `no`
would be inventing precision. `marginal` says: in a slack, not on its floor.

**`unknown` is a real value, not a gap to be tidied away.** Every row was seeded `unknown`.

## How it was made, and its scope

Seeded 2026-11-09 by chat 'Gates review', and **re-seeded the same day over the full set of dipwells
after Martin ruled the CCW wells in scope** (below). **Hand-maintained from then on: it is not
regenerated**, because regenerating it would wipe the answers. The re-seed was safe only because
every value was still `unknown`; the generator preserves any non-`unknown` answer it finds, but do
not rely on that — fill it in place.

## Scope: every dipwell, 125 of them

The union of two sources, because neither is the whole network:

- **`data/well_metadata.csv`** — 99 rows, the wells with coordinates and a ground elevation, i.e.
  the ones a DGPS survey could visit;
- **`living/readings_living.csv`** — 83 distinct wells, the ones actually being read. **27 of them
  are in no other table**: `ceh32`, `d5`–`d10`, `d15`, `d17`, `d25`, `d38`, `d41`, `d43`, `d44`,
  `fe1`–`fe4`, `l7`, `lis1`, `nw8b`, `t41a`–`t41d`, `wmc1`, `wmc2`.

125 rows: 98 from the well table, 27 hub-only. **71 were read in October 2026**; 43 of the well-table
wells have no readings in the hub at all (historic or lost). 66 carry a cluster label; the rest are
outside the reference network.

`llyn rhos` is excluded: it is a **pool, not a dipwell** (`NON_DIPWELLS` in `src/25_coastal_gradient.py`),
and the reading hub's `llynrhos` is the same entity under a different spelling.

## Two corrections, both mine, 2026-11-09

The first version of this note said of the wells outside `well_metadata.csv` that *"most are defunct
and several have no coordinates, so a DGPS survey could not visit them"*. **Both halves were wrong.**

1. **Not defunct.** 26 of the 28 hub-only names were read in **October 2026**. They are live,
   currently-monitored wells.
2. **Not without a position.** Martin, 2026-11-09: *"this is wrong all wells monitored have a
   position!"* He is right. **Every one of the 125 wells in this file has a surveyed position**, and
   it is committed: **115 in `data/geo/well_locations.kml`**, **9 more in
   `data/geo/DIPwells.kml`**, and `pdfs` by its E/N in `well_metadata.csv`. The `lon`, `lat` and
   `position_source` columns now carry it, so the claim is checkable from the file rather than
   taken on trust.

   **How I got it wrong:** I looked in the CSV tables (`well_metadata.csv`,
   `outputs/01_well_elevations.csv`), found 99 wells in both, and concluded the positions did not
   exist. `data/geo/well_locations.kml` was in my first search result and I did not open it. It is
   the authoritative position file — 89 placemarks, organised as *"Reference network dipwells
   (66)"*, *"Extended network dipwells (22)"* and *"Lake gauge (not a dipwell) (1)"*, and it
   includes PE and PW. A second attempt with a too-strict name matcher then missed `WMC2/2G` and
   `LLyn Rhos Ddu`, which are the same wells under KML spellings.

   **What is true, and all that was ever true:** `data/well_metadata.csv` — the CSV the pipeline
   reads — carries 99 wells and not the 27 hub-only ones. That is the coverage of one table, not a
   missing survey.

### Two things found while checking, both now settled

- **`data/geo/DIPwells.kml` had two `T41d` placemarks and no `T41a`.** Corrected 2026-11-09 on
  Martin's instruction. Which duplicate was which was decided by measurement, not by guessing: the
  first is **9.6 m** from `well_locations.kml`'s `T41A` and 85.7 m from its `T41D`, the second
  **8.1 m** from `T41D` and 80.6 m from `T41A`, so the first was renamed `T41a`. Nearest
  alternatives are four to five times further in both cases. One line changed, the file's byte
  count unaltered, and **nothing in `src/` or `tools/` reads this file**, so no output could move.
  `well_locations.kml` was already correct and was not touched.
- **`pdfs` is a real well** (Martin, 2026-11-09: *"pdfs is a well which has only less than a years
  record"*). My guess that it was "a name that went wrong" is withdrawn. It is in
  `well_metadata.csv` with E 240651, N 363372, LiDAR ground, 118.9 m from the coast, and it appears
  in `01_locations.csv`, `01_well_elevations.csv`, `01_dist_coast_validation.csv` and
  `43_07_modern_well_basins.csv`. It has **no series in `living/readings_living.csv` and no cluster**,
  which is what a record under a year looks like: too short for the clustering, which needs years.
  Worth knowing, and not established here: where that short record is held, since it is not in the
  live hub.

**A trap for the next reader.** `outputs/02_clustering/02_07_cluster_membership_k5.csv` carries RAW
WARD IDS at k=5 and its numbers do not correspond to C1–C5; comparing the two files well by well
shows 25 "disagreements" that are not disagreements. `CLUSTER_LABELS` in `src/utils/config.py` is
authoritative, and `outputs/02_cluster_stats.csv` is where the labelled assignment lives (matrix row
R34).

## Correction appended 2026-12-08 (chat 'NRG coordinator'): 98 wells, not 125

Martin, answering T-195 on its review page: *"I notice a lot of duplicates."* He was right. The file was
built as the union of `well_metadata.csv` and the reading hub, matched **case-sensitively**, so 27 wells
appeared twice: once under the well table's spelling (`D10`, `Ceh32`, `Nw8b`, `FE1`, `T41a`, …) and once
under the hub's (`d10`, `ceh32`, `nw8b`, `fe1`, `t41a`, …). Each pair has the identical position. The
"27 hub-only names" in the 2026-11-09 sections above are these 27. They are not extra wells.

The pairs are merged into one row each, under the hub's lowercase name:
- `in_well_metadata` = yes;
- the hub's group and last reading, and the well table's distance and ground source;
- a note naming the other spelling.

**125 rows -> 98.** No well was lost, and every value present in either row is kept. Nothing in `src/` or `tools/`
reads this file. Script 44's `slack_floor_wells_within_reach_*` keys share the name, not the data.

The counts written above (125, 115 + 9 + 1 positions) are left as written. They describe the file as it then was.

## Answers recorded 2026-12-08 (chat 'NRG coordinator'): every well answered

Martin answered each well on the T-195 review page (artifact GLwNyWwDs7CqD5E1Xh4GiL, collection `slack`), 2026-12-08
11:06–11:29Z. His answers are written to `slack_floor` here, with `source` naming the page and `dated` 2026-12-08:
**58 yes, 21 marginal, 19 no; none unknown.**

- The page held a card for both spellings of the 27 merged wells. The two answers agree for 26 of them.
- They disagree for L7/l7: L7 "yes", l7 "no". Martin settled it in chat the same day: *"l7 and L7 are the same well
  both are marked no"*. The row says "no", and its note records the clash.
- The nine wells with no lowercase twin (D29, D31, D33, D34, D39, D45, L1, L4, T29) keep their uppercase names and
  were answered under them.
