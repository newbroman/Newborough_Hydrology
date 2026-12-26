# CCW dipwell readings, 1989–96 — provenance and licence

Written 2026-12-23 (changelog 2026-12-23c, D-383 (6)). The two files were committed publicly before this note;
`LICENSE-docs` referred to "the CCW files' notes", and until now those notes were the docstring of
`src/39_ccw_hindcast.py` and the `evidence` column of the code map.

## The files

- **`ccw_1989_1996_depths.csv`:** the Countryside Council for Wales (CCW) monthly dipwell readings, read from 2 June 1989
  to 1 May 1996 (the months May 1989 to April 1996 by the project rule below), at the thirteen CCW wells (codes 1A–1F on transect 1, 2A–2G on transect 2). Tidy form: `month` (the
  month the reading belongs to, by the project rule that a reading on day 15 or earlier belongs to the previous
  month), `reading_date`, `code`, `depth_m_bg` (depth below ground, m, negative down) and `censored_at_pipe_base`
  (a reading at the pipe base, −2.000 m: left-censored, not missing).
- **`ccw_1989_1996_code_map.csv`:** each CCW code's modern well, with a status (`confirmed`, or disputed or
  unidentified), the datum offset where one is derivable, and the evidence for the mapping. 2A is unidentified.
- **Source:** the CCW block of Martin Hollingham's workbook `fc and ccw waterlevels` (the same workbook as
  `fc_wells_1989_95_levels.csv`; see `FC_WELLS_PROVENANCE.md`).
- **Read by:** Scripts 39 (the 1989–96 hindcast), 50a–50e, 51, 53 and 55, through `paths.CCW_DEPTHS` and
  `paths.CCW_CODE_MAP` and `utils/hindcast_utils.py`. Each step skips the CCW pass cleanly if the files are absent.

## Licence

The readings were made by the Countryside Council for Wales, a public body (now part of Natural Resources Wales).
They are published here under the **Open Government Licence v3.0**
(`https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/`). Martin Hollingham, 2026-12-23: "We do
have permission to publish the CCW 1989 to 96 readings. It's under the general government license." Attribution:
"Contains public sector information licensed under the Open Government Licence v3.0."

The code map, the month bucketing, the censoring flag and the datum offsets are this project's own work, under
CC BY 4.0 with the rest of `data/` (`LICENSE-docs`).

## Corrections to the transcription

Added 2026-12-26 (Martin Hollingham, Paper M v1_137 review, Q3: correct the raw CCW CSV rows). Two readings of the
visit of 6 June 1995 (the month 1995-05) were transcribed 1 m too shallow. Each sat about 0.9 m above the readings
either side of it while every other well on the transect fell. Both are corrected in `ccw_1989_1996_depths.csv`
itself:

| line | code (well) | reading date | as transcribed (m) | corrected (m) | neighbours (m) |
|---|---|---|---|---|---|
| 729 | 2C (WMC3) | 1995-06-06 | −0.58 | −1.58 | −1.47 (1995-05-02), −1.70 (1995-07-04) |
| 811 | 2D (NW8) | 1995-06-06 | −0.74 | −1.74 | −1.66 (1995-05-02), −1.86 (1995-07-04) |

From 2026-12-20 to 2026-12-26 the same two corrections were applied on load (`config.CCW_CORRECTED_READINGS`, read by
`utils/hindcast_utils.load_ccw` 1.4.0; Martin 2026-12-20: "its an obvious error we should correct the raw figure is
1m out", and "I reckon there is the same fault in nw8"). That dictionary is retired (config 1.161.0, hindcast_utils
1.5.0) so the correction is applied once, here. Every reader receives the values it received before.
