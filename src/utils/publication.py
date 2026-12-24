"""publication.py — the publication year of each of Martin Hollingham's works the corpus cites (D-341, draft).

The documents print these years as number fields (tools/number_fields.csv, source src/utils/publication.py),
so a work that comes out in a later year changes HERE and `field_sync --write` re-renders every citation of it.

WHY A SEPARATE MODULE, NOT config.py
  Every pipeline script imports utils/config.py, and tools/code_signature.py hashes each utils module a script
  imports: a constant added to config.py marks every step stale (a full three-hour run) for a value no script
  uses. Only utils/self_refs.py imports it (1.1.2, D-384: the web tools print each reference's year from here);
  tools/code_signature.py hashes the modules a SCRIPT imports, not their imports, so editing a year re-runs
  nothing — rebuild Scripts 11b, 14 and 19 and the chatbot when a year moves. tools/cite_check.py lists it in
  CONSTANT_SOURCES, which is how a field reads it.

WHAT IS AND IS NOT HERE
  Only the years of Martin's own works, each cited as "Hollingham (YEAR[letter])". The letter after the year
  (a–f) stays typed text in the documents: same-year works are lettered by which works share a year, so a change
  of year here can change the letters and the order of the reference lists, which is a hand pass at submission.
  A work that has been PUBLISHED has a fixed year: its citations should then leave the field and become text.
  Never here: other authors' years (UKHO, JNCC), dated pipeline history ("Added 2026-07-18"), the years of the
  record, the imagery or the surveys. Those are facts, and a field would change them when the calendar did.

  The lettering the corpus uses (the same in every document that cites the work):
    2026a  Paper 1  — A parameter-sparse state-space framework …
    2026b  Paper 2  — Hydrological response of a coastal dune aquifer to plantation clearfell and dune scraping …
    2026c  Paper M  — One model for a dune water table …
    2026d  the technical report — Hydrogeological Dynamics, Behavioural Clustering and Management Intervention …
           (the Methods Supplement and the Supplementary Material carry the report's year on their title lines)
    2026e  the interactive modelling suite / scenario viewer (project page)
    2026f  Paper C  — A wet period drained and a canopy closed: what lowered a coastal dune water table in 2009–10
    2026g  Paper U  — Mapping a sand-dune aquifer with hydrographs … (split from Paper 1, D-380)
"""

__version__ = "1.1.2"  # 2026-12-24 (D-384 web-tools note): docstring only — utils/self_refs.py reads these years for the web tools' reference lists. No year moves. Was "1.1.1"  # 2026-12-20 (Martin: "fix the publication.py title too"): the lettering note gives Paper C (2026f) its current title; docstring only, no year moves. Was "1.1.0"  # 2026-12-19 (D-380, changelog 2026-12-19i): PUB_YEAR_PAPERU added for Paper U (2026g).
# 1.0.0  # Hollingham (2026) — 2026-11-24. New (D-341 draft; Martin: "draft the decision and do the 68").

PUB_YEAR_PAPER1 = 2026
PUB_YEAR_PAPER2 = 2026
PUB_YEAR_PAPERM = 2026
PUB_YEAR_REPORT = 2026
PUB_YEAR_VIEWER = 2026
PUB_YEAR_PAPERC = 2026
PUB_YEAR_PAPERU = 2026
