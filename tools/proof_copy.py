#!/usr/bin/env python3
"""
proof_copy.py — the chapter you are reading, with every number's provenance
painted on it.

WHY
  Every numeric check in this corpus runs VALUE-FIRST: it takes what the pipeline
  publishes and asks whether the documents quote it. That direction has a blind
  spot which cost report12 a wrong headline for a month (changelog 2026-09-20c)
  and let three passages of report9 sit six weeks behind the pipeline (20e): a
  number that matches NO committed value — because it is wrong, or because its
  quantity was never registered — is invisible to a checker that finds citations
  by recognising the right one.

  This tool runs DOCUMENT-FIRST and SOURCE-FIRST. It takes one chapter, walks every
  number in reading order, works out which files that section draws on, and asks
  of each number: is it in THOSE files, and does it still agree? "It should be
  obvious from the text where the source of the numbers is" (Martin, 2026-09-20):
  §4.1.1 is the climate record, so its numbers come from the climate data and
  Scripts 00/01 and nowhere else — a match to a scrape-equilibrium slope in Script
  09c is a coincidence, not a citation, however exact.

WHERE A SECTION'S SOURCES COME FROM
  1. tools/proof_scope.csv — an editable map: document, section prefix, sources.
     A row here is authoritative for its section and its subsections. Add a row
     when the tool guesses wrong; that is the intended way to teach it.
  2. what the section itself declares: "(Source: …)" under its exhibits,
     "Script NN" in its prose, "Figure N" / "Table N" resolved through
     tools/figure_table_manifest.csv. A subsection inherits its parent's.
  A section with neither is checked against everything, as before.

WHAT THE COLOURS MEAN
  traced      green   equals a REGISTERED committed value (report_numbers files,
                      the value tables cite_check knows) from a file in the
                      section's sources, with the value's anchor beside it — or a
                      confirmed citation-index row points here and agrees.
  deep        teal    equals a cell, or a column's min/max/median/mean, or a
                      12-month rolling-mean extreme, in a committed CSV from the
                      section's sources that is in NO value table. Consistent with
                      the pipeline; nothing gates it; the tooltip names the file
                      to register.
  rounding    pale    one unit of the last quoted digit off — "fix a number when it
                      MOVES, not when it rounds differently" (2026-09-02).
  stale       amber   a confirmed index row points here and the value has moved,
                      or a "p < x" bound is contradicted by the row it belongs to.
  elsewhere   orange  equals something only OUTSIDE the section's sources. Either
                      the passage is stale or the section does not declare the file
                      it used. The signature of a stale passage.
  untraced    red     matches nothing in scope and nothing anchored anywhere.
  count       grey    a small whole number with nothing to check against.
  Statistics quoted together — a slope, its R², its p — are expected from ONE
  row: when a sentence's numbers resolve to the same file and row the tooltip
  says so, and a "p < 0.001" is checked against that row's p-value rather than
  ignored as a bound.

  A green mark is "a committed value with the right anchor, from the right
  file, sits here" — not a proof the sentence means it. Hover to see which.

CORRECTIONS — click a number
  Every painted number is clickable: say what it should read and why, and it joins
  a queue. Served through `python3 tools/proof_serve.py` (stdlib, one command, then
  open http://127.0.0.1:8765/report9.html) the queue is written to
  scratch/proof/corrections.jsonl, which a session reads with
  `python3 tools/proof_corrections.py --list` and works through in a batch. Opened
  as a file:// the queue is held in the browser and "copy for chat" gives a block
  to paste. Nothing is applied until a session verifies it against the CSVs.

WHAT IT WRITES
  scratch/proof/<doc>.html, <doc>_untraced.csv (red, amber and orange: the work
  list) and index.html. Not a gate. Reuses cite_check's value map, anchors and
  locator so it cannot disagree with the gate about what is committed.

Usage:
    python3 tools/proof_copy.py report9
    python3 tools/proof_copy.py report10 --section 5.2
    python3 tools/proof_copy.py Paper1 --list
    python3 tools/proof_copy.py report9 --no-deep      # registered values only, ~5 s faster
"""
from __future__ import annotations

__version__ = "1.40.0"  # 2026-12-19 (D-380, changelog 2026-12-19i): the Paper U family (Hollingham 2026g, the mapping paper) is registered. Was "1.39.1"  # 2026-12-08 (T-16, 2026-12-08: the report chapters now live under docs/, so the docs/** sweep also finds them - each once). Was "1.39.0"  # 2026-12-08 (T-82, Martin answer D): ledger_of() reads tools/number_fields.csv; NUMBER_LEDGER.md retired. Was "1.38.3"  # Hollingham (2026) — 2026-12-08 (T-16 Step 0; Martin 2026-12-08: "1. Do Step 0 now (tooling only)"): the report_edits path(s) come from tools/doc_paths.py, no literal. Nothing moved: resolve_doc().
# 1.38.2  # Hollingham (2026) — 2026-12-03. PaperC_SI out of BUNDLE_ORDER (D-354 retired it; no mirror). Was "1.38.1"  # Hollingham (2026) — 2026-11-23 (J-32 remainder). BUNDLE_ORDER/LABEL gain PaperC_SI (the 1.33.0 rule: every mirrored document).
# 1.38.0  # Hollingham (2026) — 2026-11-11 (J-12, T-196; Martin 2026-11-09 on the J-10
#   review's Q9: "move to the hq daily pass"). bundle_sha256 is now a function of WHAT THE BUNDLE IS
#   BUILT FROM - the chapter input hashes of the chapters in it and the Bindings tabs' content - via
#   _bundle_hash(), not of NRG_proof.html's bytes. Measured 2026-11-11: two refreshes with all 25
#   chapter hashes unchanged gave d9e8d7ad... and 32c9a6f7..., because the tasks tab embeds
#   task_lint's output verbatim (54 open in one run, 53 in the next) - so "the proof artifact is
#   BEHIND the bundle" compared the published hash against a number that moved whenever ANY task's
#   check did, and could never clear. The tasks tab still ships with every republish; it no longer
#   makes the page stale on its own (the HQ page is the live view of the register). stamp_published
#   stamps the same content hash, and refuses when the bundle on disk is not the one the state
#   describes. The refresh is no longer called by check_all (1.41.0) but by tools/hq_snapshot.py
#   1.2.0 in the HQ daily pass, which can republish. A refresh that changes nothing leaves
#   tools/proof_bundle_state.json byte-identical (proved twice, changelog 2026-11-11 J-12).
# 1.37.0  # Hollingham (2026) — 2026-11-09 (J-11, D-322): the proof tool owns the
#   emit queue and the binding. --queue exports every denied/stale/unsure verdict whose detail carries a
#   computed value as the emit work list (the schema of the hand-built September scratch/t96 lists, which
#   was gitignored and is gone; the field list is the one recorded in NRG_spec_T96_emits_2026-09-29.md),
#   with a kind guess of derivation / new quantity / description. --bind writes the verdict row once the
#   emitted row is committed and REFUSES the no-match and two-match cases rather than picking. The
#   derivation class in _better_cand evaluates a `derive: A [f] - B [f]` better over registered rows, so
#   an arithmetic difference of two committed rows needs no script emit. --selftest proves the derivation
#   and both refusals come out true AND false. No change to how a number is painted otherwise.
# 1.36.0  # Hollingham (2026) — 2026-11-07 (T-136). refresh() stamps bundle_at
#   only when the bundle sha changes, and writes tools/proof_bundle_state.json only when the
#   state actually moves, so check_all:623 stops dirtying a tracked file on every run.
#   _state_text() and _iso_now() added beside the state helpers; stamp_published uses
#   _iso_now() too. No change to the bundle, the chapters or any output.
# "1.35.2"  # Hollingham (2026) — 2026-10-10: the Bindings chapter reads only binding files that
#   carry a review queue; the emit-first files (report9_confirmed/_traced/_emitted.csv) have none and raised KeyError.
# 1.35.1  # Hollingham (2026) — 2026-10-09 (Martin, 17:5x: "DO I TICK TO SAY YOU ARE RIGHT"): the
#   Bindings buttons say what they judge ("binding is right / wrong"), and each item shows a "history:" line from
#   the register's prov_* columns (the commit and changelog that introduced the number).
# 1.35.0  # Hollingham (2026) — 2026-10-09 (spec NRG_spec_report_fields_2026-10-09): CHOSEN
#   records each number's winning candidate and runner-up as data, for tools/field_bind.py. Output unchanged.
# 1.34.0  # Hollingham (2026) — 2026-10-09 (Martin's proof flags on report8/9): the slack-level
#   constants match as levels as well as depths; Annual_P_mm and its kin read as mm, not p-values; "K =" is not a
#   cluster count. Each had turned a correct number red or amber.
# 1.33.0  # Hollingham (2026) — 2026-10-04 (Martin: "please ensure that all docs have a proof
#   reading doc tool too"). BUNDLE_ORDER carries every mirrored document - Methods Supplement, Supplementary
#   Material, Papers 1/2/M and Paper 1's SI, the academic and public summaries, the web-tools manual and
#   technical note - so --refresh keeps a painted proof of each, and the bundle's switcher shows them under
#   readable labels (BUNDLE_LABEL). --bundle uses the same order. No change to how a document is painted.
# 1.32.0  # Hollingham (2026) — 2026-10-01. Navigation carries on from the number you
#   last clicked (Martin: "no easy way to navigate to the next number in a category like denied after
#   placing a comment on a denied field"): opening a number's pop-up makes it the current position,
#   so a legend colour or n / p moves on from it, not from the last jump; a jump whose class does not
#   hold the current number starts from its place on the page. The pop-up gains "queue & next" and
#   "next" buttons (and Shift+Enter = queue & next), which go to the next number of the same colour.
# 1.31.0  # Hollingham (2026) — 2026-09-30. The bundle is also written as a small
#   SHELL (NRG_proof_shell.html: styles, the queue/navigation code, the legend) plus a DATA file
#   (proof_chapters.json: the chapter pills and painted chapters), which the shell fetches on load.
#   Published under one artifact, any later session can read the few-KB shell and republish with a
#   new proof_chapters.json — same link, same queue (Martin approved the spec
#   working/updates/NRG_spec_proof_shell_page_2026-09-30.md). The shell's start-up hooks run after
#   the chapters arrive (onBook), not on window load. NRG_proof.html (one file) is still written for
#   local viewing and is what the published-state hash reads; painting is unchanged.
# 1.30.0  # Hollingham (2026) — 2026-09-30. A reader's better source that holds the
#   quoted value to within one unit of the last quoted digit paints ROUNDING (pale), not DENIED:
#   "fix a number when it MOVES, not when it rounds differently" (2026-09-02). The full-report
#   sweep (sweep30) named the right row for 3.4 (3.481), 2.0 (2.062), 0.21 (0.217) and others;
#   they are rounding-level, not wrong, and red would bury the real errors.
# 1.29.0  # Hollingham (2026) — 2026-09-30. Navigation (Martin: "there isnt a way to
#   jump to corrections"): a legend colour is a button — click it to go to the next number of that
#   class in the chapter on screen (click again for the one after, wrapping), n / p step through every
#   flagged number (denied, untraced, stale, elsewhere, near-tie, xref-bad, xref-meaning), and
#   "list flagged" opens a panel of them with section and context, each a link. The bundle's chapter
#   pills now count DENIED and the bad cross-references too (they counted untraced/stale/elsewhere
#   only, so report10's seven denials showed no badge).
# 1.28.0  # Hollingham (2026) — 2026-09-30. A vetted verdict on a cross-reference the
#   meaning check flagged (xmean) paints it as a plain xref with Martin's reason; the reading rows
#   now carry xmean ids so the queue can name one. Martin: "the amplification field is Figure 75".
# 1.27.0  # Hollingham (2026) — 2026-09-29. A reader's better source is taken on the
#   FILE, not on the reader's word: _about_match and _bound_holds now require a registered row for the
#   better's file and label (_better_row_exists) before they paint traced. Found when the T-96 batch-2
#   verdicts, re-pointed at keys the scripts had not yet emitted on Martin's machine, turned green
#   from the typed value alone. A key that does not exist yet stays red until the run lands.
# 1.26.1  # Hollingham (2026) — 2026-09-29. The deep-scan key column is parsed with the
#   project's month formats (YYYY-MM, then YYYY-MM-DD) instead of pandas guessing per element, which printed a
#   "Could not infer format" warning for every CSV scanned (Martin pasted the wall of them). Same verdicts.
# 1.26.0  # Hollingham (2026) — 2026-09-29. Three things the chapter-by-chapter
#   resolution needed (Martin: "check the flagged values and resolve them"): (1) a report-numbers
#   row's Note statistics ("p=0.3648, CI=[…], n=17") are registered as the row's "note p" /
#   "note n" / "note ci_lo" / "note ci_hi" cells, so a coefficient's p traces to the coefficient;
#   (2) a reader's better source is accepted when the SENTENCE quotes it coarser or in another
#   unit — "about 900 m" for 902.0, "220 m" for 222.9, "21 years" for 252 months, "+80 mm" for
#   0.0806 m (_about_match); (3) a deny against an untraced / elsewhere / count mark the reader
#   actually saw paints DENIED with its reason and needs-emit, not a footnote on an amber mark.
# 1.25.0  # Hollingham (2026) — 2026-09-29. A stale BOUND ("p < 0.001 … CONTRADICTS
#   the bound") is checked against the row of the nearest number, and a clause quoting three
#   correlations has three rows; a reading-pass deny whose better source names the right p key
#   now re-checks the bound there and paints it traced when it holds (stale, red, when it does not).
# 1.24.0  # Hollingham (2026) — 2026-09-29. Four fixes from Martin's first queue off
#   the refreshed page ("a lot of the attributions have silly errors"): (1) the queue's context line
#   is taken at the flagged span's own position, not the first occurrence of its digits in the
#   paragraph — "22" showed CEH22 for the "22 in the extended network", "2" showed "p.28" for
#   "p = 2 × 10⁻⁵"; (2) "2 × 10⁻⁵" / "2 x 10^-5" is ONE token (normalised to 0.00002), so a
#   p-value in scientific notation is matched, not its mantissa; (3) a reading-pass verdict now
#   applies to EVERY class — a deny with a resolvable better source repaints an untraced, elsewhere,
#   count or rounding mark as traced, a confirm on an elsewhere mark admits its source; (4) a new
#   verdict `literal` (a config constant, an arbitrary range, a coordinate, an identifier, a
#   literature value) paints grey with the reader's reason, never red.
# 1.23.0  # Hollingham (2026) — 2026-09-29. --refresh: the bundle kept current by
#   check_all (Martin: "can we make the proof read artifact update when a check all is called as well
#   as the task ledger being updated"): only the chapters whose inputs changed (mirror, citation index,
#   reading verdicts, pipeline run log — hashed into tools/proof_bundle_state.json) are regenerated into
#   scratch/proof_bundle/, the bundle is rebuilt with a "tasks" tab from the register (task_lint --open),
#   and the state file says whether the published artifact is behind the bundle. --published VERSION
#   stamps the artifact publish; check_all prints STALE until a session republishes and stamps.
# 1.22.0  # Hollingham (2026) — 2026-09-29. The correction drawer folds to its
#   header line (click "N queued"; remembered per browser), so a long queue no longer covers the
#   text (Martin: "it obscures the text as more items are added").
# 1.21.1  # Hollingham (2026) — 2026-09-24. A confirmed row whose quoted
#   string carries a thousands separator ("1,269", allowed since cite_check 1.28.6) crashed
#   index_spans on float(); the separator is stripped as it is everywhere else in this file.
# 1.21.0  # Hollingham (2026) — 2026-09-21. Vetted verdicts (Martin: "I'm sure I
#   have vetted all the values in the abstract before"): proof_vet.py records his queue
#   rulings in proof_reading_verdicts.csv as `vetted`, keyed by number + sentence, and
#   they paint green until either changes. A reading-pass confirm is green from any
#   tier; a literature value that config carries as a constant is traced; a bare
#   "n = 3" / "p = 0.45" resolves against a row the sentence names (25_03's C5,
#   26_ebf_prediction_summary's MSL5); an R² quoted as "% of variance" is a
#   percentage; a p-value's comparator season does not veto it; two files carrying
#   one value at the quoted precision are not rivals; a constant beats the nominal
#   scenario rule; a better source may be written "~180.6mm".
# 1.20.0  # Hollingham (2026) — 2026-09-21. The reading pass's BETTER source is
#   verified and, when it holds the quoted value, painted as the trace (Martin: "there
#   are several altogether, and it should be obvious which is the right source") —
#   the wrong attribution becomes history in the note. A zero with a unit ("at or
#   below 0°C") is a threshold of a formula; a number in a "regardless of whether one…
#   and the other…" clause is an illustration; p.? is shown only for a prose paragraph
#   the PDF should hold (equations, captions, list items and one-line headings were
#   77 of the 88), and the fingerprint is pdf_page_index.para_key so the two tools
#   cannot drift. --out accepts a relative path.
# 1.19.0  # Hollingham (2026) — 2026-09-21. Copying the queue is the hand-over:
#   each copied item is marked `handed` in the artifact store and leaves the page; a
#   handed item no longer returns to the browser queue on load (Martin: "the queue is
#   still visible … even though I have passed it to you. The list keeps growing and
#   obscures my reading"). The store keeps handed items until the session marks them
#   done; each browser item now carries its store id (dbid) so the update can reach it.
# 1.18.0  # Hollingham (2026) — 2026-09-21. The reading pass is painted: eight
#   Sonnet subagents read every attributed number of the report (2,912 rows, brief in
#   scratch/reading/BRIEF.md) and their verdicts (tools/proof_reading_verdicts.csv) now
#   override the matcher — a DENIED attribution is red with the reader's reason and the
#   better source, a confirmed one says so, an unsure one is a tie. 843 of 2,912 were
#   denied (29 %): the honest measure of the digit-matcher, and the list of what to fix.
# v1.17.0  2026-09-21. After report8 part 1 of the reading pass
#   (Sonnet: 128 of 202 attributions denied). Formulas are masked — nothing inside
#   $…$ or $$…$$ is a citation (summation bounds, subscripts t−1, exponents had matched
#   config constants and cells); "1)" list markers are markers; a CSV CELL needs its ROW
#   named in the sentence — a column word alone ("rmse", "bias") had let any well's row
#   stand in for a Methods-chapter threshold; a quantity letter equal to 0 or 1 exactly
#   (r = 1, d = 0, NSE = 1) is definitional; a clause that cites a source outranks a
#   weak match (Stratford's 100–200 mm/yr, NRW's ±0.15 m are the literature's).
# v1.16.0  2026-09-20. After the reading pilot (Sonnet, 113
#   rows of the front matter, report6, report7: 15 denials, five patterns): a "%" token
#   no longer accepts a COEFFICIENT rendered as a percentage (24% had gone to α_B);
#   a registered key's ROW is its stem — ANCOVA_C_…_clearfell_step and …_clearfell_p are
#   one row, so a p beside its estimate takes the estimate's model, not a sibling
#   model's; the same-row bonus is decisive (+3) rather than a tie-breaker; "sites"
#   is a count word (~11 mm had gone to a count of Ranwell sites).
# v1.15.0  2026-09-20. Green is no longer a verdict without
#   a margin (Martin: "even the green ones you seem to be misattributing because you are
#   greping rather than reading"): every traced number carries its runner-up and the score
#   margin, and a margin of half a point or less is a TIE — a fourth colour, in the
#   red/amber focus view, so a near-coincidence is never hidden behind a confident green.
#   A one- or two-digit whole number cannot be a fraction rounded to nothing ("1" had
#   matched an ANOVA statistic of 0.629); "Phases 1--11", "Scripts 09--10" are labels.
# v1.14.0  2026-09-20. From the sixth queue (report7 §2,
#   the front matter): a literature citation in an EARLIER sentence of the same paragraph
#   still covers an untraced number ("The northern 700 hectares …" after Stratford et al.,
#   2007); "(about 0.6% of the plantation)" is the RATIO of two numbers in its own
#   sentence (4.4 / 700) and is painted as derived, not untraced; anchors match across a
#   word family ("scrapes" finds "scraping", "felled" finds "felling") so a key's words
#   are not missed on an inflection; a number whose sentence names the well and the
#   intervention now reaches 10m_report_numbers (WMC3 DiD steps) instead of Script 37.
# v1.13.0  2026-09-20. From the fifth queue (report6
#   §1, the front matter): a number is what the sentence makes it. A two-digit number
#   after "1951--" is a YEAR-RANGE END; "p. 17" is a PAGE; "SH 406 636" is a GRID
#   REFERENCE; "(1) … (2) …" are LIST MARKERS; "66-well" is a COUNT and no longer glued
#   to its noun. A number in a clause that carries an author-year citation and matches
#   no committed value is CITED (grey-blue), not untraced — "1,300 hectares (Stratford
#   et al., 2007)" is the literature's figure. The two ends of a range ("r 0.74--0.91")
#   and "n = 18" beside "r = 0.83" are LINKED: the second takes the first's file, and a
#   quantity letter other than p (n, r, R², k) is now checked against the neighbours'
#   row as p already was. "r 0.74" (no "=") is still an r; "n = 5" at the cluster scale
#   is the partition count.
# v1.12.0  2026-09-20. Linked to the PDFs: every
#   paragraph carries a "p.N" link to the page of the published PDF it is printed
#   on (tools/pdf_page_index.csv, built by tools/pdf_page_index.py from the PDF's
#   own text), every popover offers "open PDF p.N", and a Figure/Table/Section
#   reference opens the PDF at its TARGET's page. A paragraph the PDF build does
#   not contain is marked — the PDF is behind the text there. Martin: "would it
#   be possible to link the proof reading tool to the relevant parts of the pdfs?"
# v1.11.0  2026-09-20. Cross-references are painted
#   too: every "Figure N", "Table N", "Section x.y" and "§x.y" is resolved against
#   figure_map.csv, reference_index_table.csv and section_map.csv, and checked by
#   meaning the way ref_audit and section_ref_audit do — a script or PNG named in
#   the sentence must be the figure's own, a figure cited beside a § must live in
#   that section. The NUMBER_LEDGER (since 1.39.0 the number-field register) and the symbol register are consulted: a red
#   number whose sentence matches a ledger row shows where the ledger says it
#   lives, and a number introduced by a registered glyph (β₃, λ, δ₀, τ…) is
#   admitted only from that sense's own keys, in that sense's units.
# v1.10.0  2026-09-20. Every red number carries its
#   HISTORY: the changelogs, decision log, working notes, ledgers and scripts are
#   indexed once, and a number no CSV holds shows where it has been discussed or
#   hard-coded, ranked by the words it shares with the sentence (Martin: "grep the
#   project chats and changelogs and decisions to pin down all the numbers").
#   Also: the page retires items the store marks done; sentence lookback fixed;
#   "±" is a magnitude; index-keyed rows weak; raw-input and matrix cells never
#   candidates; unscoped sections need outside evidence; the sentence's row or
#   script vouches for a weak candidate.
# v1.9.0  2026-09-20. Every match is TYPED. The
#   token gets a dimension from the unit beside it (°C, mm, m, %, ha, months, "p =",
#   "×") and a season from its clause; the candidate gets both from its column or
#   key name (_mm, _m, pct, temp, _p, months, summer). A KNOWN mismatch is a veto,
#   not a penalty: "+0.94°C" can no longer be a p-value, "+6.0 mm" cannot be
#   COAST_RETREAT_M, an "annual" figure cannot come from a summer column. Until
#   now the tool admitted any candidate with an anchor and bolted on one filter
#   per complaint (mm, %, ha, p =); this replaces those with one rule. Nominal
#   percentages ("above 100 %") are statements, not values.
# v1.8.0  2026-09-20. From the third artifact queue:
#   a quantity letter gates its candidates ("p = 0.25" is a probability, not a
#   slope; "n =", "r =", "R² =", "k =" likewise); a p with no gated candidate is
#   checked against the p of the row its neighbours cite; well counts are derived
#   from the 01_wells_* column sets (88 = 66 reference + 22 extended; the lake is
#   not a well); k is the number of distinct clusters in Script 02's membership
#   CSV; polygon areas of data/geo/*.kml are candidates in hectares (the 8.4 ha
#   clearfell traces to nothing — the KML polygon is 4.4 ha).
# v1.7.0  2026-09-20. From the first artifact queue:
#   identifiers (ORCID, DOI) are not numbers; "n of N" takes N from n's file;
#   threshold differences (SD16 − SD15b = 37 cm) are derived values; each span
#   carries its section and the pasted block names doc and section.
# v1.6.0  2026-09-20. Portable: --bundle writes one
#   page with every chapter; published as a claude.ai artifact with the db
#   capability, the queue lives in the artifact store (third transport) and a
#   session reads it with ArtifactData — no laptop, no Wi-Fi.
# v1.5.0  2026-09-20. Reactive: click a number,
#   queue a correction; served by proof_serve.py the queue lands in
#   scratch/proof/corrections.jsonl, otherwise it is held in the browser and
#   copied for chat. proof_corrections.py lists and closes the queue.
# v1.4.0  2026-09-20. Source-first: a section's
#   scope (tools/proof_scope.csv, then what it declares) filters EVERY tier,
#   registered values included — "+0.014 °C yr⁻¹" in the climate record had been
#   painted green against Script 09c's scrape-equilibration slope. Row coherence:
#   a sentence's statistics are expected from one row, and "p < 0.001" is checked
#   against that row's p. Rolling-mean extremes are pseudo-cells (Martin: "the 50
#   must be the min of the PET rolling mean").
# v1.3.0  2026-09-20. Declared sources searched first; ELSEWHERE class.
# v1.2.0  2026-09-20. Unit forms need their unit; derived column statistics.
# v1.1.0  2026-09-20. Second tier over every CSV under outputs/ and data/.
# v1.0.0  2026-09-20. Written the day report12 was found quoting +0.53 for 0.82.

import argparse
import bisect
import collections
import csv
import datetime as dt
import hashlib
import html
import json
import os
import pathlib
import re
import subprocess
import sys
from collections import defaultdict, namedtuple

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))  # tools/: doc_paths spells report_edits once (T-16)
from doc_paths import MIRROR_ANY  # noqa: E402
sys.path.insert(0, str(REPO / "tools"))
import cite_check as cc  # noqa: E402  the authoritative value map and anchors
import pdf_page_index as _ppi  # noqa: E402  the paragraph fingerprint the page index is keyed by

OUT_DIR = REPO / "scratch" / "proof"
BUNDLE_DIR = REPO / "scratch" / "proof_bundle"          # --refresh writes here (gitignored)
BUNDLE_STATE = REPO / "tools" / "proof_bundle_state.json"   # tracked: what the bundle was built from, what is published
BUNDLE_ORDER = ["report", "report6", "report7", "report8", "report9", "report10", "report11", "report12",
               "report13", "report14", "report15", "report16",
               # 1.33.0 (Martin 2026-10-04: "please ensure that all docs have a proof reading doc tool too"):
               # every mirrored document, not the report alone. A stem resolves through resolve_doc().
               "Newborough_Methods_Supplement", "Supplementary_Material",
               "Paper1", "PAPER1_SI_methods", "Hollingham_2026_Paper2_amended", "PaperM", "PaperC", "PaperU",
               # 1.38.2: PaperC_SI left the bundle - D-354 retired it and it has no mirror, so resolve_doc() exited
               # "cannot resolve" and the whole refresh failed (daily HQ pass 2026-12-03). J-42's new SI is still markdown;
               # it comes back here when it is an ODT with a mirror.
               "academic_Summary", "crynodeb_academaidd",
               "public_summary_EN", "public_summary_CY", "public_summary_PL",
               "NRG_Web_Tools_User_Manual", "NRG_Web_Tools_Technical_Note"]
# Pill labels for the bundle's document switcher; a stem not listed shows as itself.
BUNDLE_LABEL = {"report": "Front matter", "Newborough_Methods_Supplement": "Methods Supplement",
                "Supplementary_Material": "Supplementary Material", "Paper1": "Paper 1",
                "PAPER1_SI_methods": "Paper 1 SI", "Hollingham_2026_Paper2_amended": "Paper 2",
                "PaperM": "Paper M", "PaperC": "Paper C", "PaperU": "Paper U", "PaperC_SI": "Paper C SI", "academic_Summary": "Academic summary",
                "crynodeb_academaidd": "Crynodeb academaidd", "public_summary_EN": "Public summary EN",
                "public_summary_CY": "Public summary CY", "public_summary_PL": "Public summary PL",
                "NRG_Web_Tools_User_Manual": "Web tools manual",
                "NRG_Web_Tools_Technical_Note": "Web tools technical note"}
SECTION_MAP = REPO / "tools" / "section_map.csv"
SCOPE_FILE = REPO / "tools" / "proof_scope.csv"
MANIFEST = REPO / "tools" / "figure_table_manifest.csv"

def resolve_doc(name: str) -> pathlib.Path:
    """`report9` -> report_edits/text/report9.md; `Paper1` -> docs/.../Paper1.md."""
    p = pathlib.Path(name)
    if p.exists():
        return p.resolve()
    cands = list(dict.fromkeys(q for g in (MIRROR_ANY, "docs/**/text/*.md")
             for q in REPO.glob(g) if q.stem.lower() == name.lower()))  # 1.39.1 (T-16): each mirror once
    if not cands:
        cands = list(dict.fromkeys(q for g in (MIRROR_ANY, "docs/**/text/*.md")
                 for q in REPO.glob(g) if name.lower() in q.stem.lower()))
    if len(cands) != 1:
        sys.exit(f"cannot resolve {name!r}: {[str(c.relative_to(REPO)) for c in cands]}")
    return cands[0]


def _window(text: str, start: int, end: int, n: int = cc.ANCHOR_WINDOW) -> str:
    return text[max(0, start - n): end + n].lower()


# Key tokens whose written form in the documents is a glyph, which
# cite_check.anchor_groups() cannot see: a key spelt delta0 anchors on δ₀.
GLYPH_FORMS = {
    "delta0": ["δ₀", "δ0", "delta0", "shoreline amplitude", "decay amplitude"],
    "delta_0": ["δ₀", "δ0"], "lambda": ["λ", "reach"], "tau": ["τ"],
    # D-316: the published symbol is the LENGTH L_E; the fitted quantity is its reciprocal.
    # "kappa" is kept as a key so older documents still anchor while they are refreshed.
    "L_E": ["L_E", "L꜒E", "attenuation length", "depth-coupling", "depth coupling"],
    "inv_L_E": ["1/L_E", "inverse attenuation length", "depth-coupling", "depth coupling"],
    "kappa": ["κ", "depth-coupling", "depth coupling"], "gamma": ["γ"],
    "dnse": ["δnse", "δ nse", "nse"], "nse": ["nse", "nash"],
    "halflife": ["t½", "half-life", "half life"], "t_half": ["t½", "half-life"],
    "thalf": ["t½", "half-life"], "vif": ["variance inflation", "vif"],
    "rmse": ["rmse"], "r2": ["r²", "r2"], "lcg": ["l_cg", "reach"],
    "cwb": ["cwb", "cumulative water balance"], "msl5": ["msl5", "spring level"],
    "pflood": ["p_flood", "p\\_flood", "flood"], "sy": ["specific yield", "sy"],
    "amp": ["amplif"], "amplification": ["amplif"], "slope": ["slope", "trend", "decline"],
    "closure": ["clos"], "residual": ["residual"], "interception": ["intercept"],
}


# Words that anchor nothing: they sit in every paragraph of a hydrology report.
WEAK_ANCHORS = {"month", "months", "year", "years", "annual", "daily", "water", "level",
                "levels", "table", "record", "records", "period", "window", "index",
                "gap", "full", "mean", "median", "total", "start", "end", "site"}


_ANCHOR_CACHE: dict = {}

# A cluster is named three ways in the prose — "C2", "Dune", "the Dune cluster" —
# and cite_check's key stop-list drops the label words, so "25 mm … Dune" could not
# anchor on `C2 (Dune) · LCSC_percent` (Martin, 2026-09-20: "all the numbers in
# this sentence, like the 28 mm, should have the same LCSC source").
CLUSTER_NAMES = {
    "c1": ["c1", "lake edge", "lake-edge"], "c2": ["c2", "dune cluster", "the dune", "c2 dune", "dune"],
    "c3": ["c3", "western residual", "western"], "c4": ["c4", "main forest", "forest interior", "plantation"],
    "c5": ["c5", "coastal forest", "plantation"],
}


def _cluster_subjects(label: str) -> list[str]:
    out = []
    for m in re.finditer(r"(?i)\bc([1-5])\b", label):
        out.extend(CLUSTER_NAMES["c" + m.group(1)])
    return out


_QUANT_SYNONYMS = {"sd": ["standard deviation"], "std": ["standard deviation"], "se": ["standard error"], "stderr": ["standard error"],
                   "ci": ["confidence interval", "95%", "95 %"], "nse": ["efficiency"], "spread": ["spread", "range"],
                   "msl5": ["five-year", "msl5"], "window": ["five-year", "window"], "spring": ["spring"],
                   "rmse": ["root-mean-square", "rms"], "iqr": ["interquartile"], "cv": ["coefficient of variation"],
                   "ground": ["ground", "aod", "elevation"], "elev": ["elevation", "aod"],          # "sits at 3.5 m AOD"
                   "isolated": ["isolated", "isolation", "sits at"], "nearest": ["nearest", "closest"],
                   "centring": ["centring", "centred", "centering"]}


def _anchor_sets(label: str):
    """(subject anchors, quantity anchors) for a registered key, cached: the same
    few thousand keys are asked about tens of thousands of times per chapter."""
    if label not in _ANCHOR_CACHE:
        subj, quant = cc.anchor_groups(label)
        quant = [q for q in quant if q.lower() not in WEAK_ANCHORS]
        # the prose's words for a column's abbreviations: "standard deviation" for sd,
        # "standard error" for se — report9 §4.8.3's SD/SE lists anchored on nothing
        quant = quant + [alt for q in list(quant) for alt in _QUANT_SYNONYMS.get(q.lower(), [])]
        if not quant and " · " in label:
            # cite_check found no quantity word in "reference / C1 · spring_sd_mm_median": read
            # the column's own tokens, through the synonyms (sd -> "standard deviation")
            for t in re.split(r"[_\W]+", label.rsplit(" · ", 1)[1]):
                tl = t.lower()
                if tl in _QUANT_SYNONYMS:
                    quant.extend(_QUANT_SYNONYMS[tl])
                elif len(tl) >= 4 and tl not in WEAK_ANCHORS and tl not in ("mean", "median"):
                    quant.append(tl)
        for t in re.split(r"[_\W]+", label):
            if t and t.lower() in GLYPH_FORMS:
                quant.extend(GLYPH_FORMS[t.lower()])
        subj = subj + _cluster_subjects(label)
        _ANCHOR_CACHE[label] = ([k.lower() for k in subj], [k.lower() for k in quant])
    return _ANCHOR_CACHE[label]


def anchored_here(text: str, start: int, end: int, label: str,
                  strict: bool = False, w: str | None = None) -> bool:
    """cite_check.anchored(), evaluated at ONE span instead of every occurrence,
    with the glyph forms above added to the quantity anchors."""
    if label in cc.ANCHOR_PHRASES:
        pw = text[max(0, start - cc.PHRASE_WINDOW): end + cc.PHRASE_WINDOW].lower()
        n = text[start:end]
        return any(ph.replace("{n}", n).lower() in pw for ph in cc.ANCHOR_PHRASES[label])
    subj, quant = _anchor_sets(label)
    if not subj and not quant:
        # cite_check lets a key with no usable anchor match anywhere. For a
        # STRONG rendering that is tolerable; for a weak one (two digits) it
        # made every list marker "1." a citation of some 1.0 constant.
        return not strict
    if w is None:
        w = _window(text, start, end)
    def present(k):
        fam = _FAMILY_OF.get(k)
        return (k in w) or (fam is not None and any(m in w for m in fam))
    if strict and subj and quant:
        return any(present(k) for k in subj) and any(present(k) for k in quant)
    return any(present(k) for k in subj) or any(present(k) for k in quant)


# ---------------------------------------------------------------------------
# one candidate index over every tier
# ---------------------------------------------------------------------------
# tier: "reg"  a registered value (cite_check.collect_values); anchors is None
#              and anchored_here(label) decides
#       "cell" a cell of a committed CSV; anchors = row label + column + file words
#       "stat" min/max/median/mean of a column; anchors = column words + stat words
#       "roll" min/max of a 12-month rolling mean of a monthly series
Cand = namedtuple("Cand", "rel label col value anchors form tier")
CHOSEN: dict[tuple, tuple] = {}     # 1.35.0: (start, end) -> (winning Cand, runner-up Cand or None, score, margin), for field_bind
# anchors: {"label": [...], "col": [...], "file": [...], "stat": [...], "roll": [...]} for the
# CSV tiers; None for the registered tier, which anchors on its key through anchored_here().
ROWS: dict[tuple, dict] = {}          # (rel, row label) -> {column: value}, for p-bounds
REG_FILES: set[str] = set()           # files whose values cite_check registers

DPS = (0, 1, 2, 3, 4)
DEEP_ROOTS = ("outputs", "data")
DEEP_MAX_ROWS = 1200          # RAF_Valley_Climate.csv is 1,143 rows and is wanted
DEEP_MAX_BYTES = 400_000
_DEEP_STOP = cc._STOPWORDS | {"value", "values", "name", "label", "id", "index",
                              "unit", "note", "csv", "report", "numbers", "data"}
_MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august",
           "september", "october", "november", "december"]
STAT_WORDS = {"min": ["ranging from", "from", "shortest", "minimum", "lowest", "smallest", "least", "driest", "as low as"],
              "max": [" to ", "longest", "maximum", "highest", "largest", "up to", "wettest", "peak", "peaks"],
              "median": ["median"], "mean": ["mean", "average"]}
ROLL_WORDS = ["rolling", "12-month", "12 month", "moving"]


def _norm_num(s: str) -> str:
    s = re.sub(cc._MINUS_CLASS, "-", s)
    m = re.match(r"^([+\-]?\d+(?:\.\d+)?)\s?[×x]\s?10(?:\^|\*\*)?([⁻−\-]?[⁰¹²³⁴⁵⁶⁷⁸⁹\d]{1,2})$", s)
    if m:
        # scientific notation is one number: "2 × 10⁻⁵" -> "0.00002", kept at the precision its
        # mantissa carries so the matcher renders candidates at the same number of decimals
        mant, exp = m.group(1), int(m.group(2).translate(_SUP))
        dp = max(0, len(mant.split(".")[1]) if "." in mant else 0) - exp
        s = f"{float(mant) * 10 ** exp:.{max(dp, 0)}f}"
    return s[1:] if s.startswith("+") else s


def _dp_of(s: str) -> int:
    return len(s.split(".")[1]) if "." in s else 0


def _deep_words(x) -> list[str]:
    out = []
    for w in re.split(r"[^A-Za-z0-9²½₀₁₂₃βδλκτ]+", str(x)):
        if len(w) >= 3 and w.lower() not in _DEEP_STOP and not w.isdigit():
            out.append(w.lower())
    return out


LABEL_SYNONYMS = {
    "squared": ["r²", "r2", "r-squared"], "rsq": ["r²", "r2"], "r2": ["r²", "r2"],
    "slope": ["slope", "trend", "yr⁻¹", "per year"], "intercept": ["intercept"],
    "pvalue": ["p =", "p<", "p \\<", "p ="], "p_value": ["p =", "p<", "p \\<"],
    "mean": ["mean", "average"], "median": ["median"], "total": ["total"],
    "anomaly": ["anomaly", "above"], "pre": ["pre-", "before"], "post": ["post-", "since", "after"],
    "long": ["long-term", "long term"], "term": ["long-term", "long term"],
    "peak": ["peak", "peaks", "highest"], "min": ["minimum", "lowest", "driest"], "max": ["maximum", "highest", "wettest"],
    "winter": ["winter"], "summer": ["summer"], "spring": ["spring"], "autumn": ["autumn"],
}
COLUMN_SYNONYMS = {
    "p": ["rain", "rainfall", "precipitation"], "rain": ["rain", "rainfall", "precipitation"],
    "pet": ["pet", "evapotranspiration", "evaporative"], "temp": ["temperature", "°c"],
    "tmax": ["maximum temperature", "°c"], "months": ["months"], "n": ["n ="],
    "min": ["minimum", "minima", "min"], "max": ["maximum", "maxima", "max"],
    "wl": ["water level", "water-level", "water table"], "amplitude": ["amplitude"],
    "mean": ["mean", "average"], "median": ["median"], "std": ["standard deviation", "sd"],
    "nse": ["nse", "efficiency"], "offset": ["offset", "bias-removed", "bias removed"], "r": ["r ", "(r", "correlation"],
}
# a column's own words are informative even when they are generic elsewhere:
# "Mean_Summer_Min_m" anchors on mean, summer and minimum; the row stop-list is
# cite_check's, which drops all three.
_COL_STOP = {"value", "values", "name", "label", "id", "unit", "note", "csv", "data", "index", "col", "pct"}


def _label_anchors(lab: str) -> list[str]:
    lab = str(lab).strip()
    if re.fullmatch(r"\d{1,2}(\.0)?", lab) and 1 <= int(float(lab)) <= 12:
        mo = _MONTHS[int(float(lab)) - 1]
        return [mo, mo[:3]]                      # a month-numbered climatology row
    m = re.match(r"^(\d{4})-(\d{2})(?:-\d{2})?$", lab)
    if m:
        y, mo = m.group(1), int(m.group(2))
        # month AND year: a bare year sits in every paragraph of a 21-year record
        return [f"{_MONTHS[mo-1][:3]} {y}", f"{_MONTHS[mo-1]} {y}", f"{y}-{mo:02d}"]
    if re.fullmatch(r"\d{4}", lab):
        return [lab]
    if re.fullmatch(r"(?i)(ceh|nw|wmc|lis|fe|d|t)\d+[a-z]?", lab):
        return [lab.lower()]
    if re.fullmatch(r"(?i)c[1-5]", lab):
        return CLUSTER_NAMES[lab.lower()]
    words = [w.lower() for w in re.split(r"[^A-Za-z0-9²]+", lab) if len(w) >= 2 and not w.isdigit()]
    if any(re.fullmatch(r"(?i)c[1-5]", w) for w in words):
        words = words + [x for w in words if re.fullmatch(r"(?i)c[1-5]", w) for x in CLUSTER_NAMES[w.lower()]]
    out = []
    for w in words:
        if w in LABEL_SYNONYMS:
            out.extend(LABEL_SYNONYMS[w])
        elif len(w) >= 3 and w not in _DEEP_STOP:
            out.append(w)
    return out


def _col_anchors(c: str) -> list[str]:
    words = [w.lower() for w in re.split(r"[^A-Za-z0-9²]+", str(c)) if w]
    out = []
    for w in words:
        if w in COLUMN_SYNONYMS:
            out.extend(COLUMN_SYNONYMS[w])
        elif len(w) >= 3 and w not in _COL_STOP:
            out.append(w)
    return out


def _add(look, key, cand):
    look[key].append(cand)


def _renderings(x: float):
    """(rendering, form) pairs for a value: plain at 0–6 dp, mm, %."""
    import math
    x = float(x)                      # numpy scalars: repr() would be np.float64(...)
    if not math.isfinite(x):
        return
    import decimal as _d
    for dp in range(0, 7):
        yield cc.render(abs(x), dp), ""
        # 0.955 quoted as 0.96: LibreOffice and a hand round half up, Python's format
        # rounds the binary 0.95499… down — both renderings are the value (1.26.0)
        yield str(_d.Decimal(repr(abs(x))).quantize(_d.Decimal(1).scaleb(-dp), rounding=_d.ROUND_HALF_UP)), ""
    mm = abs(x) * 1000.0
    for dp in (0, 1, 2):
        yield cc.render(mm, dp), "mm"
        yield str(_d.Decimal(repr(mm)).quantize(_d.Decimal(1).scaleb(-dp), rounding=_d.ROUND_HALF_UP)), "mm"
    if 0 < abs(x) <= 1:
        for dp in (0, 1):
            yield cc.render(abs(x) * 100, dp), "%"
    if abs(x) >= 100:
        for dp in (1, 2):
            yield cc.render(abs(x) / 1000.0, dp), "km"      # "1732 m" quoted as "1.7 km"


_LAKE = re.compile(r"(?i)llyn|lake|rhos")
_WELL_FILES = ("outputs/01_wells_reference.csv", "outputs/01_wells_extended.csv",
               "outputs/01_wells_clean.csv", "outputs/01_wells_all.csv")
_NET_ANC = {"col": ["wells", "dipwells", "well", "network", "boreholes", "points", "sites"],
            "file": [], "stat": ["wells", "dipwells", "network", "measuring", "points", "reference",
                                 "extended", "boreholes", "sites", "across", "covers", "comprises"]}


def _well_columns(rel: str) -> tuple[list[str], list[str]]:
    """(well columns, lake columns) of a wide 01_wells_* matrix."""
    f = REPO / rel
    if not f.exists():
        return [], []
    with open(f, encoding="utf8", newline="") as fh:
        head = next(csv.reader(fh))
    wells = [c for c in head[1:] if not _LAKE.search(c)]
    lakes = [c for c in head[1:] if _LAKE.search(c)]
    return wells, lakes


def _network_counts(look) -> None:
    """Well counts are COUNTS OF COLUMNS, not cells (Martin, 2026-09-20: "88 should
    relate to the well count minus the lake"). 66 reference + 22 extended = 88
    dipwells; the lake gauge is a measuring point, not a well, so wells_clean's
    column set less its lake column is another count, and plus it is the
    "measuring points" figure. Every derived count names its arithmetic."""
    counts = {}
    for rel in _WELL_FILES:
        wells, lakes = _well_columns(rel)
        if not wells:
            continue
        stem = pathlib.Path(rel).stem.replace("01_wells_", "")
        counts[stem] = (rel, len(wells), len(lakes))
        _add_net(look, rel, f"{len(wells)} well columns in {stem} (lake excluded)", len(wells))
        if lakes:
            _add_net(look, rel, f"{len(wells)} wells + {len(lakes)} lake column in {stem} = measuring points", len(wells) + len(lakes))
    if "reference" in counts and "extended" in counts:
        r, e = counts["reference"], counts["extended"]
        _add_net(look, "outputs/01_wells_reference.csv",
                 f"{r[1]} reference + {e[1]} extended well columns = {r[1] + e[1]} dipwells", r[1] + e[1])
        _add_net(look, "outputs/01_wells_reference.csv",
                 f"{r[1]} reference + {e[1]} extended + 1 lake gauge = {r[1] + e[1] + 1} measuring points", r[1] + e[1] + 1)


def _add_net(look, rel, label, n) -> None:
    for r, form in _renderings(float(n)):
        if form == "":
            _add(look, r, Cand(rel, label, "", float(n), _NET_ANC, form, "net"))


def _cluster_count(look) -> None:
    """k is the number of distinct clusters in Script 02's membership CSV (Martin,
    2026-09-20: "k = 5 should be relating to the clustering script 02 csvs")."""
    import pandas as pd
    anc = {"col": ["k", "n", "clusters", "cluster", "partition", "clustering", "solution", "scale"], "file": [],
           "stat": ["k", "clusters", "cluster", "partition", "solution", "clustering", "identified", "five", "into", "scale"]}
    for rel, col in (("outputs/02_clustering/02_07_cluster_membership_k5.csv", "cluster_k5"),
                     ("outputs/02_cluster_stats.csv", "Cluster")):
        f = REPO / rel
        if not f.exists():
            continue
        try:
            k = int(pd.read_csv(f)[col].nunique())
        except Exception:
            continue
        for r, form in _renderings(float(k)):
            if form == "":
                _add(look, r, Cand(rel, f"distinct clusters in {col} (k = {k})", col, float(k), anc, form, "net"))


_KML_SYNONYMS = {"clearfell": ["clearance", "clearfelled", "felled", "felling", "cleared"], "scrape": ["scraped", "scraping"],
                 "forest": ["plantation", "afforested", "pine"], "warren": ["dune", "dunes"], "restock": ["conversion", "broadleaf"]}
KML_MAX_POLYGONS = 8              # a boundary file; the DEM-basin and flood-extent KMLs run to thousands


def _kml_areas(look) -> None:
    """Polygon areas of data/geo/*.kml in hectares (Martin, 2026-09-20: "the source
    is the clearfell kml"). Equirectangular at the polygon's mean latitude —
    within 0.1% of the OSGB36 figure at this size — so no geopandas is needed.
    Anchored on the file's and placemark's words and a hectare unit."""
    import math
    geo = REPO / "data" / "geo"
    if not geo.is_dir():
        return
    for p in sorted(geo.glob("*.kml")):
        try:
            txt = p.read_text(encoding="utf8", errors="ignore")
        except OSError:
            continue
        polys = re.findall(r"<Polygon>.*?<coordinates>(.*?)</coordinates>", txt, re.S)
        if not polys or len(polys) > KML_MAX_POLYGONS:
            continue                          # a basin or flood-extent file, not a boundary anyone quotes
        names = [n.strip() for n in re.findall(r"<name>(.*?)</name>", txt, re.S)]
        words = sorted({w for n in [p.stem] + names for w in _deep_words(n.replace("_", " ").replace("-", " "))} - WEAK_ANCHORS)
        # the prose's words for the same feature: "clearance", "felled", "felling" for the
        # clearfell polygon (report7 §2: "a partial clearance of approximately 4.4 ha")
        words += [alt for w in list(words) for alt in _KML_SYNONYMS.get(w, [])]
        if not words:
            continue
        areas = []
        for coords in polys:
            pts = []
            for tok in coords.split():
                try:
                    x, y = (float(v) for v in tok.split(",")[:2])
                except ValueError:
                    continue
                pts.append((x, y))
            if len(pts) < 3:
                continue
            lat0 = sum(q[1] for q in pts) / len(pts)
            R = 6371000.0
            xy = [(math.radians(x) * R * math.cos(math.radians(lat0)), math.radians(y) * R) for x, y in pts]
            a = 0.0
            for i in range(len(xy)):
                x1, y1 = xy[i]
                x2, y2 = xy[(i + 1) % len(xy)]
                a += x1 * y2 - x2 * y1
            areas.append(abs(a) / 2 / 1e4)
        if not areas:
            continue
        rel = str(p.relative_to(REPO))
        anc = {"col": words, "file": [], "stat": ["ha", "hectare", "hectares", "area"]}
        vals = [("polygon area", sum(areas))] + ([(f"polygon {i + 1} area", a) for i, a in enumerate(areas)] if len(areas) > 1 else [])
        for lab, v in vals:
            for r, form in _renderings(v):
                if form == "":
                    _add(look, r, Cand(rel, f"{p.name} {lab} = {v:.2f} ha", "area_ha", v, anc, form, "geo"))


def build_index(values, deep: bool = True) -> dict:
    import pandas as pd
    look: dict[str, list] = defaultdict(list)
    global REG_FILES
    REG_FILES = {src for src, _, _ in values}
    # cite_check 1.19.0 admits mixed-case constants (SD15b); this stays as a
    # belt-and-braces scan for an older cite_check on another machine.
    known = {(src, lab) for src, lab, _ in values}
    extra = re.compile(r"(?m)^([A-Z][A-Za-z0-9_]{2,})\s*=\s*(-?\d+(?:\.\d+)?)\s*(?:#|$)")
    for rel in cc.CONSTANT_SOURCES:
        f = REPO / rel
        if f.exists():
            for m in extra.finditer(f.read_text(encoding="utf8")):
                if (rel, m.group(1)) not in known:
                    values = list(values) + [(rel, m.group(1), float(m.group(2)))]
    for src, lab, v in values:                       # the registered tier
        for r, form in _renderings(v):
            _add(look, r, Cand(src, lab, "", v, None, form, "reg"))
        # 1.34.0: the slack-level constants are stored as DEPTHS below ground (SD15b = 0.61,
        # HB_SD15b_WINTER = -0.09 = 0.09 m above ground) and quoted as LEVELS (-0.61 m, +0.09 m).
        # The signed-number rule refused the stored sign; offer the level as well.
        if src in cc.CONSTANT_SOURCES and re.match(r"(?i)^(HB_)?SD1", lab) and v:
            for r, form in _renderings(-v):
                _add(look, r, Cand(src, f"{lab} as a level (negative below ground)", "", -v, None, form, "reg"))
    # DERIVED from the thresholds: "spans only 37 cm" is SD16 − SD15b (Martin: "it's
    # the difference in the current thresholds; you should be able to read the
    # context and derive these numbers"). Every pairwise difference of the SD
    # constants, labelled by both names so the tooltip says what was subtracted.
    sds = [(lab, v) for src, lab, v in values if src.endswith("config.py") and lab.upper().startswith("SD1")]
    for i, (la, va) in enumerate(sds):
        for lb, vb in sds[i + 1:]:
            dv = abs(va - vb)
            if dv <= 0:
                continue
            anc = {"col": [la.lower(), lb.lower(), "threshold", "thresholds", "spans", "gradient", "between"], "file": [], "stat": ["spans", "between", "from", "to", "difference", "gradient", "only", "wide"]}
            for r, form in _renderings(dv):
                _add(look, r, Cand("src/utils/config.py", f"{la} − {lb} = {dv:g} m", "", dv, anc, form, "stat"))
            for r, form in (("%d" % round(dv * 100), ""), ("%.0f" % (dv * 100), "")):
                _add(look, r, Cand("src/utils/config.py", f"{la} − {lb} = {dv * 100:g} cm", "", dv * 100, anc, "", "stat"))
    _network_counts(look)
    _cluster_count(look)
    _kml_areas(look)
    if not deep:
        return look
    for root in DEEP_ROOTS:
        for p in sorted((REPO / root).rglob("*.csv")):
            rel = str(p.relative_to(REPO))
            if p.stat().st_size > DEEP_MAX_BYTES or cc._excluded(rel):
                continue
            try:
                df = pd.read_csv(p)
            except Exception:
                continue
            if len(df) > DEEP_MAX_ROWS or df.shape[1] < 2:
                continue
            fw = _deep_words(p.stem.replace("_", " "))
            kcol = df.columns[0]
            # 1.26.1: the key column is dated only if it is in one of the project's month
            # formats (YYYY-MM, or the YYYY-MM-01 pandas convention); no format guessing,
            # which pandas warned about once per file
            dated = pd.to_datetime(df[kcol], format="%Y-%m", errors="coerce")
            if dated.notna().mean() < 0.9:
                dated = pd.to_datetime(df[kcol], format="%Y-%m-%d", errors="coerce")
            monthly = dated.notna().mean() > 0.9 and len(df) >= 24
            for c in df.columns[1:]:
                col = pd.to_numeric(df[c], errors="coerce")
                cw = _col_anchors(c)
                good = col.dropna()
                if len(good) >= 3 and cw and not _CAND_DIM_RULES[0][1].search(c):
                    colw = _col_anchors(c)
                    for stat, val in (("min", float(good.min())), ("max", float(good.max())),
                                      ("median", float(good.median())), ("mean", float(good.mean()))):
                        anc = {"col": colw, "file": fw, "stat": STAT_WORDS[stat]}
                        for r, form in _renderings(val):
                            _add(look, r, Cand(rel, f"{stat} of {c}", c, val, anc, form, "stat"))
                    if monthly:
                        roll = col.rolling(12).mean().dropna()
                        if len(roll):
                            for stat, val in (("min", float(roll.min())), ("max", float(roll.max()))):
                                anc = {"col": colw, "file": fw, "stat": STAT_WORDS[stat], "roll": ROLL_WORDS}
                                for r, form in _renderings(val):
                                    _add(look, r, Cand(rel, f"rolling-12 {stat} of {c}", c, val, anc, form, "roll"))
            notecol = next((c for c in df.columns if c.lower() in ("note", "notes", "description")), None)
            # A PER-WELL TABLE WITH A CLUSTER COLUMN: the prose quotes cluster-level
            # statistics of it — "C4 mean 1.65×, range 1.36–2.20×" of
            # 35_per_well_amplification's amp_coefficient. Per cluster, per numeric
            # column: mean, median, min, max, anchored on the cluster's names and
            # the column's words.
            ccol = next((c for c in df.columns if c.lower() in ("cluster", "cluster_id", "cluster_label")), None)
            scol = next((c for c in df.columns if c.lower() in ("season", "period", "window")), None)
            if ccol is not None and len(df) >= 10:
                try:
                    groups = df.groupby(ccol)
                except Exception:
                    groups = None
                if groups is not None:
                    for gkey, g in groups:
                        m = re.search(r"[1-5]", str(gkey))
                        if not m or not (str(gkey).strip().lower().startswith("c") or str(gkey).strip().replace(".0", "").isdigit()):
                            continue
                        cname = "c" + m.group()
                        for c in df.columns[1:]:
                            if c == ccol:
                                continue
                            col = pd.to_numeric(g[c], errors="coerce").dropna()
                            colw = _col_anchors(c)
                            if len(col) < 3 or not colw:
                                continue
                            for stat, val in (("mean", float(col.mean())), ("median", float(col.median())),
                                              ("min", float(col.min())), ("max", float(col.max()))):
                                anc = {"col": colw, "file": fw, "stat": STAT_WORDS[stat], "label": CLUSTER_NAMES[cname]}
                                for r, form in _renderings(val):
                                    _add(look, r, Cand(rel, f"{cname.upper()} {stat} of {c}", c, val, anc, form, "gstat"))
            # A WIDE MONTHLY MATRIX (wells as columns): the sentence quotes statistics
            # of statistics — "individual well means ranging from 0.26 m to 2.07 m",
            # "the network mean across all wells and months was 0.77 m" (Martin,
            # 2026-09-20, on 01_wells_reference.csv). Per-column means, minima,
            # maxima and medians, then their min/max/median/mean across columns,
            # plus the grand mean over every cell.
            numcols = [c for c in df.columns[1:] if pd.to_numeric(df[c], errors="coerce").notna().sum() >= 12]
            if monthly and len(numcols) >= 10:
                wide = df[numcols].apply(pd.to_numeric, errors="coerce")
                INNER = {"mean": ["mean", "means", "average"], "min": ["minimum", "minima", "lowest", "deepest"],
                         "max": ["maximum", "maxima", "shallowest", "highest"], "median": ["median", "medians"]}
                per = {"mean": wide.mean(), "min": wide.min(), "max": wide.max(), "median": wide.median()}
                colw = ["well", "wells", "individual", "network", "site", "per-well"]
                for inner, series in per.items():
                    series = series.dropna()
                    for outer, val in (("min", float(series.min())), ("max", float(series.max())),
                                       ("median", float(series.median())), ("mean", float(series.mean()))):
                        anc = {"col": colw + INNER[inner], "file": fw, "stat": STAT_WORDS[outer]}
                        for r, form in _renderings(val):
                            _add(look, r, Cand(rel, f"{outer} of per-column {inner}s", "", val, anc, form, "stat"))
                grand = float(wide.stack().mean())
                for r, form in _renderings(grand):
                    _add(look, r, Cand(rel, "mean over all columns and rows", "", grand,
                                       {"col": colw, "file": fw, "stat": ["mean", "average", "across all"]}, form, "stat"))
            if (monthly and len(numcols) >= 10) or rel.startswith("data/"):
                continue                          # a wells-by-months matrix, or a raw input: its cells are never quoted, its statistics are (above)
            qual = [c for c in df.columns if c.lower() in ("well", "era", "control", "tier")] if "report_numbers" in p.name else []
            repeated = set(df[kcol][df[kcol].duplicated(keep=False)].astype(str)) if qual else set()
            for _, r_ in df.iterrows():
                lab = str(r_[kcol])
                la = _label_anchors(lab)
                if qual and lab in repeated:
                    # a report-numbers Parameter emitted per cluster or well: the Well and Era
                    # cells are the row's name too — "cluster_ground_elev_max_m · C1 (Lake Edge)",
                    # not five rows called cluster_ground_elev_max_m (cite_check 1.28.0 labels
                    # the registered value the same way)
                    parts = [str(r_[c]).strip() for c in qual if isinstance(r_[c], str) and str(r_[c]).strip()]
                    if parts:
                        lab = " · ".join([lab] + parts)
                        la = la + _label_anchors(" ".join(parts))
                if ccol is not None:                  # "clearfell · C4": the row's cluster is part of its name
                    cl = str(r_[ccol]).strip()
                    mcl = re.search(r"[1-5]", cl)
                    if mcl and (cl.lower().startswith("c") or cl.replace(".0", "").isdigit()):
                        lab = f"{lab} · C{mcl.group()}"
                        la = la + CLUSTER_NAMES["c" + mcl.group()]
                if scol is not None:                  # "clearfell · annual · C4": and its season
                    sv = str(r_[scol]).strip().lower()
                    if sv in _SEASON_WORDS or sv in ("msl5", "spring"):
                        lab = f"{lab} · {sv}"
                        la = la + [sv]
                notew = [w for w in _deep_words(r_[notecol]) if len(w) >= 5 and w not in WEAK_ANCHORS][:12] \
                    if notecol is not None and isinstance(r_[notecol], str) else []
                rowvals = {}
                for c in df.columns[1:]:
                    if str(c).startswith("Unnamed"):
                        continue
                    try:
                        x = float(r_[c])
                    except (TypeError, ValueError):
                        continue
                    if x != x:
                        continue
                    rowvals[c] = x
                    anc = {"label": la, "col": _col_anchors(c) + notew, "file": fw}
                    for r, form in _renderings(x):
                        _add(look, r, Cand(rel, lab, c, x, anc, form, "cell"))
                if notecol is not None and isinstance(r_[notecol], str):
                    # "p=0.3648, CI=[-0.0350, 0.2180], n=17" inside a Note: the statistics a
                    # report-numbers row carries only as prose. Registered as the row's
                    # "note p" / "note n" / "note ci_lo" / "note ci_hi" cells (1.26.0) so a
                    # sentence quoting the p of a coefficient traces to the coefficient's row.
                    for nm, val in _note_stats(r_[notecol]):
                        rowvals[f"note {nm}"] = val
                        anc = {"label": la, "col": [nm, "p-value", "p", "significance"] if nm == "p" else [nm], "file": fw}
                        for r, form in _renderings(val):
                            _add(look, r, Cand(rel, lab, f"note {nm}", val, anc, form, "cell"))
                if rowvals:
                    ROWS[(rel, lab)] = rowvals
    return look


_NOTE_P = re.compile(r"(?<![A-Za-z_])p\s*(?:=\s*)?[<≤]?\s*([-+]?\d*\.?\d+(?:e-?\d+)?)")
_NOTE_N = re.compile(r"(?<![A-Za-z_])n\s*=\s*(\d+)")
_NOTE_CI = re.compile(r"CI\s*=?\s*\[\s*([-+]?\d*\.?\d+(?:e-?\d+)?)\s*,\s*([-+]?\d*\.?\d+(?:e-?\d+)?)\s*\]")


def _note_stats(note: str):
    out = []
    m = _NOTE_P.search(note)
    if m:
        out.append(("p", float(m.group(1))))
    m = _NOTE_N.search(note)
    if m:
        out.append(("n", float(m.group(1))))
    m = _NOTE_CI.search(note)
    if m:
        out.append(("ci_lo", float(m.group(1))))
        out.append(("ci_hi", float(m.group(2))))
    return out


# ---------------------------------------------------------------------------
# what each section's sources are
# ---------------------------------------------------------------------------
_SRC_RE = re.compile(r"\(Source:?\s*([^)]+)\)")
_SCRIPT_RE = re.compile(r"\bScript\s+(\d{2}[a-z]?)\b")
_EXHIBIT_RE = re.compile(r"\b(Figure|Table)\s+(\d+(?:\.\d+)?)")
_OUTPUT_FILES: dict | None = None


def _output_index() -> dict:
    global _OUTPUT_FILES
    if _OUTPUT_FILES is None:
        idx = defaultdict(list)
        for root in DEEP_ROOTS:
            for p in (REPO / root).rglob("*"):
                if p.is_file():
                    idx[p.name].append(str(p.parent.relative_to(REPO)))
        _OUTPUT_FILES = idx
    return _OUTPUT_FILES


def _scope_for_name(name: str) -> set[str]:
    """A file name -> its directory (so the script's whole output set is in scope)."""
    name = name.strip().split()[0] if name.strip() else ""
    return set(_output_index().get(name, []))


def _scope_for_script(num: str) -> set[str]:
    base = re.match(r"\d{2}", num).group()
    out = set()
    for p in (REPO / "outputs").glob(f"{base}*"):
        if p.is_dir() and (p.name.startswith(base + "_") or re.match(base + r"[a-z]_", p.name)):
            out.add(str(p.relative_to(REPO)))
        elif p.is_file() and p.suffix == ".csv":
            out.add(str(p.relative_to(REPO)))          # 01_climate.csv sits at outputs/ root
    return out


def _scope_token(pattern: str) -> set[str]:
    """A proof_scope.csv entry -> scope tokens (dirs, or file paths for globs)."""
    pattern = pattern.strip()
    if not pattern:
        return set()
    hits = {str(p.relative_to(REPO)) for p in REPO.glob(pattern)}
    if not hits and (REPO / pattern).exists():
        hits = {pattern}
    return hits


def load_scope_file(doc_stem: str) -> list[tuple[str, set[str]]]:
    rows = []
    if SCOPE_FILE.exists():
        with open(SCOPE_FILE, encoding="utf8") as fh:
            for r in csv.DictReader(fh):
                if r["document"].strip() == doc_stem:
                    toks = set()
                    for part in r["sources"].split(";"):
                        toks |= _scope_token(part)
                    rows.append((r["section"].strip(), toks))
    return rows


def section_scope(text: str, secs, doc_stem: str) -> dict:
    """{(num, heading): (scope tokens, how)} — how is 'file', 'declared' or ''."""
    manifest = {}
    if MANIFEST.exists():
        with open(MANIFEST, encoding="utf8") as fh:
            for r in csv.DictReader(fh):
                if pathlib.Path(r["document"]).stem == doc_stem:
                    manifest[(r["type"], r["number"])] = r["source_file"]
    lines = text.split("\n")
    bounds = [(ln, (num, h)) for ln, num, h in secs] + [(len(lines), None)]
    declared = {}
    for (a, key), (b, _) in zip(bounds, bounds[1:]):
        if key is None:
            continue
        body = "\n".join(lines[a:b])
        toks = set()
        for m in _SRC_RE.finditer(body):
            for part in re.split(r"[;,]\s*", m.group(1)):
                toks |= _scope_for_name(part)
        for m in _SCRIPT_RE.finditer(body):
            toks |= _scope_for_script(m.group(1))
        for m in _EXHIBIT_RE.finditer(body):
            src = manifest.get((m.group(1), m.group(2)))
            if src:
                toks |= _scope_for_name(src)
        declared[key] = toks
    # inherit the parent's declarations
    bynum = {k[0]: k for k in declared}
    for k in list(declared):
        num = k[0]
        while "." in num:
            num = num.rsplit(".", 1)[0]
            if num in bynum:
                declared[k] = declared[k] | declared[bynum[num]]
    file_rows = load_scope_file(doc_stem)
    out = {}
    for k in declared:
        best = None
        for prefix, toks in file_rows:            # the longest matching prefix wins
            if k[0] == prefix or k[0].startswith(prefix + "."):
                if best is None or len(prefix) > len(best[0]):
                    best = (prefix, toks)
        if best:
            out[k] = (best[1], "file")
        elif declared[k]:
            out[k] = (declared[k], "declared")
        else:
            out[k] = (set(), "")
    return out


_PARENT: dict[str, str] = {}


ALWAYS_IN_SCOPE = set(cc.CONSTANT_SOURCES) | {"outputs/pipeline_manifest.json"}


def in_scope(c: Cand, scope: set[str]) -> bool:
    """config.py's constants and the manifest counts are cited from every section;
    a threshold like SD16 = 0.98 is in scope everywhere."""
    rel = c.rel
    if rel in ALWAYS_IN_SCOPE or c.tier in ("net", "geo"):
        return True                      # network counts and site geometry are cited everywhere
    d = _PARENT.get(rel)
    if d is None:
        d = _PARENT[rel] = str(pathlib.Path(rel).parent)
    return rel in scope or d in scope


# ---------------------------------------------------------------------------
# classification
# ---------------------------------------------------------------------------
_SCI_TAIL = r"(?:\s?[×x]\s?10(?:\^|\*\*)?[⁻−\-]?[⁰¹²³⁴⁵⁶⁷⁸⁹\d]{1,2})"
_NUM = re.compile(r"(?:(?<![\w.\-−–—])[+\-−–]?|(?<=[\-−–—]))"
                  r"\d+(?:[.,]\d+)*(?![\w])" + _SCI_TAIL + "?")
_SUP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻−", "0123456789--")
_YEAR = re.compile(r"^(?:18|19|20)\d\d$")
_GLUE_BEFORE = re.compile(r"[A-Za-z][\-‑]$")
_GLUE_AFTER = re.compile(r"[\-‑][A-Za-z]")
_COUNT_COMPOUND = re.compile(r"(?i)^[\-‑](wells?|dipwells?|clusters?|sites?|stations?|members?|points?|boreholes?|months?|years?|days?)\b")   # "66-well network" is a count; "100-month" a duration
_YEAR_RANGE_BEFORE = re.compile(r"(?:18|19|20)\d\d\s*(?:--|–|—|-)\s*$")      # "1951--53": the 53 is a year
_PAGE_BEFORE = re.compile(r"(?i)\bpp?\.\s*(?:\d+\s*(?:--|–|—|-)\s*)?$")        # "p. 17", "pp. 17--19"
_GRIDREF = re.compile(r"\b[A-Z]{2}\s?\d{3,5}\s?\d{3,5}\b")                    # "SH 406 636", "SH 30691 75549"
_ENUM_MARK = re.compile(r"\(\d{1,2}\)")                                             # "(1) … (2) …"
_RANGE_BEFORE = re.compile(r"\d\s*(?:--|–|—|-|to)\s*$")
_ORDINAL_BEFORE = re.compile(r"(?i)\b(tiers?|sites?|phases?|steps?|scripts?|options?|batch(es)?|zones?|levels?|methods?|approach(es)?|types?|class(es)?|groups?|stages?|rounds?|parts?|panels?|checks?|objectives?|hypothes[ie]s|quadrats?|transects?|eras?|sketch(es)?|slacks?|models?|runs?|versions?)\s+(?:\d{1,2}[a-z]?\s*(?:--|–|—|-|,|and|to)\s*)*$")   # "Tier 1": a name                        # the second end of a range
_NOT_AUTHOR = r"(?!(?:January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec|Section|Figure|Table|Phase|Script|Since|Before|After|During|Until|From|In|By|Of|The|Between|Post|Pre|Winter|Summer|Spring|Autumn)\b)"
_CITATION = re.compile(_NOT_AUTHOR + r"[A-Z][A-Za-z'’\-]+(?:\s+(?:et al\.?|and|&)\s*[A-Z]?[A-Za-z'’\-]*)*,?\s*\(?(?:18|19|20)\d\d[a-z]?\)?"
                       r"|\((?:[^()]*?,\s*)?(?:18|19|20)\d\d[a-z]?(?:[;,][^()]*)?\)")   # "Stratford et al., 2007", "Ranwell (1959)", "(Davy et al., 2010, p. 17)"
_LIST_MARKER = re.compile(r"^\d+[.)]\s")
_IDENT_CHAIN = re.compile(r"\d+[-‐]\d+[-‐]\d+")          # three digit groups joined by hyphens
_PCT_AFTER = re.compile(r"(?i)^\s*(?:%|per cent|percent)")
_HA_AFTER = re.compile(r"(?i)^\s*(?:ha|hectares?)\b")
_ILLUSTRATIVE = re.compile(r"(?i)\b(regardless of whether|whether one|for example|for instance|e\.g\.|say,|suppose|hypothetical(ly)?|illustrat\w*|imagine|consider a)\b")   # "whether one exhibits a seasonal range of 0.5 m and the other 2.0 m"
_NOMINAL_AFTER = re.compile(r"(?i)^\s*%?\s*(?:thinning|thinned|canopy removal|felling scenario)")   # "50% thinning" names a scenario
_AREA_KEY = re.compile(r"(?i)area|_ha\b|hectare")
_RANGE_AFTER = re.compile(r"^\s*(?:--|[\-\u2013\u2014]|to|and)\s*[+\-\u2212]?\d+(?:[.,]\d+)*")
_BOUND_BEFORE = re.compile(r"(p|n|r²|R²)?\s*\\?([<>≤≥])\s*$")
_PCOL = re.compile(r"(?i)^(p|p_?val(ue)?|pvalue|p_value_.*|.*_p)$")
# "p = 0.25" is a probability, not a slope (Martin, 2026-09-20): the letter before
# "=" names the quantity, and only a candidate whose column or key is that quantity
# may be cited for it. Applied to p, r, R², n, k.
_QTY_BEFORE = re.compile(r"(?i)(?<![a-z0-9²_])(?:(p|r²|r2|r|n|(?-i:k))\s*=\s*|(p|r²|r2|r)\s+)$")   # 1.34.0: k is lower-case only; "K = 6.0 m day⁻¹" is a conductivity   # not m_P = 2.5; "(r 0.74" is an r
_QTY_PAT = {
    "p": re.compile(r"(?i)(^|_)(p|pval|pvalue|p_value|p_val|prob|significance)(_|$)|_p$|^p_"),
    "r": re.compile(r"(?i)(^|_)(r|rho|pearson|spearman|corr|correlation|affinity)(_|$)"),
    "r²": re.compile(r"(?i)(^|_)(r2|rsq|r_squared|rsquared|r²|adj_r2|r2_adj)(_|$)|r2|r_squared"),
    "n": re.compile(r"(?i)(^|_)(n|n_wells|n_obs|n_months|n_years|count|total|nobs|wells|columns|events)(_|$)|^n_|_n$|\bwell columns\b|dipwells|measuring points|distinct clusters"),   # "n = 5" at the cluster scale
    "k": re.compile(r"(?i)(^|_)(k|n_clusters|clusters)(_|$)|distinct clusters|clusters in"),
}


SYMBOLS = REPO / "tools" / "symbol_register.csv"
_SYMS: list | None = None
_GLYPH_BEFORE = re.compile(r"([βδλτκσφψξηαε][₀₁₂₃0-9]?|t½|Sy|R²)\s*(?:=|≈|of|is|~)\s*$")
_UNIT_DIM = {"m": "m", "mm": "mm", "m month-1": "m", "mm month-1": "mm", "mm yr-1": "mm", "m yr-1": "m", "mm/yr": "mm",
             "dimensionless": "ratio", "-": "ratio", "months": "duration", "month": "duration", "years": "duration",
             "m2 d-1": "", "d": "duration", "days": "duration", "%": "pct", "ha": "area"}


def _symbol_senses() -> list:
    global _SYMS
    if _SYMS is not None:
        return _SYMS
    out = []
    if SYMBOLS.exists():
        for r in csv.DictReader(SYMBOLS.open(encoding="utf8")):
            idents = {r.get("sense_id", "").strip().lower()}
            ctx = []
            for tok in (r.get("context_any") or "").split("|"):
                tok = tok.strip()
                if re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{2,}", tok):
                    idents.add(tok.lower())
                elif tok:
                    ctx.append(tok.lower())
            out.append({"glyph": r.get("glyph", "").strip(), "sense": r.get("sense_id", "").strip(),
                        "idents": {i for i in idents if len(i) >= 3}, "ctx": ctx,
                        "units": (r.get("units") or "").strip(), "status": r.get("status", "")})
    _SYMS = out
    return out


def _symbol_gate(masked: str, s: int, clause: str):
    """(sense, admissible-key regex, dimension) when a registered glyph introduces the
    number ("β₃ = 0.089", "λ ≈ 230 m", "δ₀ = −31 mm/yr"); the sense is chosen by
    which sense's context words the clause carries. None when no glyph applies."""
    m = _GLYPH_BEFORE.search(masked[max(0, s - 12):s])
    if not m:
        return None
    g = m.group(1)
    base = g[0]
    senses = [x for x in _symbol_senses() if x["glyph"] == base or x["glyph"] == g]
    if not senses:
        return None
    low = clause.lower()
    senses.sort(key=lambda x: -sum(1 for c in x["ctx"] if c in low))
    best = senses[0]
    sub_ = g[1:] if len(g) > 1 and g[1] in "₀₁₂₃0123" else ""
    idents = set(best["idents"])
    if base == "β" and sub_:
        n = "₀₁₂₃".find(sub_) if sub_ in "₀₁₂₃" else int(sub_)
        idents = {f"beta_{n}", f"beta{n}", f"b{n}", f"beta_{n}_"}
    if base == "δ" and sub_ in ("₀", "0"):
        idents |= {"delta0", "delta_0", "coastal_decline"}
    if base == "λ":
        idents |= {"lambda", "reach"}
    if base == "τ":
        idents |= {"tau", "storage_drainage"}
    pat = re.compile("|".join(re.escape(i) for i in sorted(idents, key=len, reverse=True)), re.I) if idents else None
    return best["sense"], pat, _UNIT_DIM.get(best["units"], "")


def _qty_of(masked: str, s: int) -> str | None:
    m = _QTY_BEFORE.search(masked[max(0, s - 8):s])
    if not m:
        return None
    q = (m.group(1) or m.group(2)).lower()
    return "r²" if q in ("r2", "r²") else q


def _qty_ok(q: str, c: Cand) -> bool:
    pat = _QTY_PAT[q]
    col = c.col or (c.label.rsplit(" · ", 1)[1] if " · " in c.label else "")   # a registered "key · column"
    return bool(pat.search(col) or pat.search(c.label or ""))
COHERENCE_WINDOW = 260          # characters: a sentence and its neighbour


_MATH = re.compile(r"\$\$.*?\$\$|(?<!\$)\$(?!\$)[^$\n]{1,300}\$", re.S)


def mask_markup(text: str) -> str:
    f = lambda m: " " * len(m.group())
    # formulas are not citations: $h_{t-1}$, $$\sum_{m=1}^{12} …$$ carry indices and bounds
    return _MATH.sub(f, cc._IMGREF.sub(f, cc._MARKUP.sub(f, text))).replace("*", " ")


_WORD = re.compile(r"[a-z0-9²½₀₁₂₃βδλκτ]+")


_FAMILIES = [("scrap", ["scrape", "scrapes", "scraped", "scraping"]), ("fell", ["felled", "felling", "clearfell", "clearfelled"]),
             ("thin", ["thinning", "thinned"]), ("drain", ["drainage", "drained", "draining", "drains"]),
             ("rechar", ["recharge", "recharged", "recharging"]), ("interc", ["interception", "intercepted"]),
             ("flood", ["flood", "flooded", "flooding", "floods"]), ("retreat", ["retreat", "retreating", "retreated"])]
_FAMILY_OF = {m: fam for stem, fam in _FAMILIES for m in fam}


def _hit(a: str, w: str, ws: set) -> bool:
    """An anchor is present: whole-word for short anchors ("rec" must not match
    "record"), substring for longer ones (so "amplif" catches "amplification");
    a word family counts as one word ("scrapes" is "scraping" — report front
    matter, 2026-09-20)."""
    a = a.lower()
    if a in _FAMILY_OF:
        return any(m in ws for m in _FAMILY_OF[a])
    if len(a) <= 4 and " " not in a:
        return a in ws
    return a in w


_NONLEN = re.compile(r"(?i)pct|percent|ratio|fraction|_p$|pvalue|r2|rsq|count|_n$|index|years?|months?|days?")

# ---------------------------------------------------------------------------
# DIMENSIONS — what kind of quantity each side is
# ---------------------------------------------------------------------------
# Martin, 2026-09-20, after the fourth queue: "I have repeatedly said check units
# and context and you repeatedly make the same mistakes." Every earlier rule
# (mm, %, ha, "p =") was one unit bolted on after one complaint; a match is now
# admissible only when the dimension the TEXT gives the number and the dimension
# the CANDIDATE's own name gives its value are compatible. Unknown on either side
# is allowed (soft); a KNOWN mismatch is a veto.
_UNIT_DIMS = {"m": "m", "m aod": "m", "maod": "m", "metres": "m", "mm": "mm", "km": "km", "%": "pct", "percent": "pct",
              "count": "count", "n": "count", "months": "duration", "month": "duration", "years": "duration", "yr": "duration",
              "°c": "temp", "degc": "temp", "ha": "area", "m3": "volume", "m³": "volume"}
_CAND_DIM_RULES = [
    ("id",       re.compile(r"(?i)(^|_)(id|code|well_id|match_id|date)(_|$)|^(cluster|cluster_k\d|k\d)$")),   # a label, never a quantity — but cluster_stability_median is a quantity ABOUT clusters
    ("m",        re.compile(r"^(P|P_m|PET|PET_m|P_bar|PET_bar|P_(winter|summer|annual|total|w|s)|PET_(winter|summer|annual|total))$")),   # rainfall and PET in metres, before "P" reads as a p-value
    ("mm",       re.compile(r"(?i)(^|_)(p|pet|rain|rainfall|precip)(_[a-z]+)*_mm$")),   # 1.34.0: Annual_P_mm is rainfall, not a p-value
    ("prob",     re.compile(r"(?i)(^|_)(p|pval|pvalue|p_value|p_val|prob|significance)(_|$)|_p$")),
    ("r2",       re.compile(r"(?i)(^|_)(r2|rsq|r_squared|rsquared|adj_r2|r2_adj)(_|$)|r²")),
    ("corr",     re.compile(r"(?i)(^|_)(r|rho|pearson|spearman|corr|correlation|affinity)(_|$)")),
    ("ratio",    re.compile(r"(?i)ratio|amplif|(^|_)amp(_|$)|(^|_)mult|factor|(^|_)x$|_scale|swing_ratio|(^|_)m_p$")),
    ("coef",     re.compile(r"(?i)beta|coef|(^|_)b[123]?(_|$)|intercept|gamma|lambda|kappa|alpha|delta0|(^|_)sy(_|$)|specific_yield|(^|_)nse|(^|_)d?nse|aic|bic|silhouette|stability")),
    ("pct",      re.compile(r"(?i)pct|percent|(^|_)share|fraction|proportion|(^|_)frac")),
    ("temp",     re.compile(r"(?i)temp|(^|_)t_mean|(^|_)c$|degc|°c|warming|anomaly|tmax|tmin|max_temp|min_temp")),
    ("area",     re.compile(r"(?i)area|(^|_)ha$|hectare")),
    ("volume",   re.compile(r"(?i)m3|m³|volume")),
    ("mm",       re.compile(r"(?i)(^|_)mm(_|$)|_mm$|mm_per|mm_yr|mm_month|(^|_)mm ")),
    ("m",        re.compile(r"(?i)(^|_)m(_|$)|_m$|_M$|_M(_|$)|metre|meter|(^|_)depth|(^|_)head|_wl|level|elevation|(^|_)dh_|(^|_)h_")),
    ("duration", re.compile(r"(?i)months?(_|$)|years?(_|$)|_yr$|(^|_)yr(_|$)|days?(_|$)|halflife|half_life|t_half|(^|_)tau|residence|recession_time|(^|_)lag")),
    ("count",    re.compile(r"(?i)(^|_)(n|count|total|n_wells|n_obs|nobs|wells|sites|events|columns|crossings|singletons)(_|$)|^n_|_n$|dipwells|measuring points|distinct clusters|_worsen$|_improve$")),
    ("stat",     re.compile(r"(?i)(^|_)(se|sd|stderr|std|ci_lo|ci_hi|ci)(_|$)|_se$|_sd$")),   # LAST: an unitless standard error is never "as %"; spring_sd_mm is mm
]
_PER_MONTH = re.compile(r"(?i)month|mo(_|$)")
_PER_YEAR = re.compile(r"(?i)_yr|yr(_|$)|year|per_a|a⁻¹")      # not "annual": that is a season word (the annual scenario is still per month)
_SEASON_WORDS = ("annual", "summer", "winter", "spring", "autumn")
_DIM_CACHE: dict[tuple, tuple] = {}


def _cand_dim(c: Cand) -> tuple:
    """(dimension, per, seasons) of a candidate from its own name. `per` is
    'month', 'yr' or ''. A registered key is read whole; a CSV cell reads its
    column first and its row label only for the season."""
    key = (c.rel, c.label, c.col, c.form, c.tier)
    hit = _DIM_CACHE.get(key)
    if hit is not None:
        return hit
    if c.tier == "geo":
        dim, per = "area", ""
    elif c.tier == "net":
        dim, per = "count", ""
    else:
        name = re.sub(r"[ ·/()]+", "_", c.col if c.col else c.label)
        # a registered value declares its unit: "m AOD" is a length whatever its key is called
        dim = _UNIT_DIMS.get(re.sub(r"\s+", " ", str(cc.VALUE_UNITS.get((c.rel, c.label), "") or "")).strip().lower(), "") \
            if c.tier == "reg" else ""
        for d, rx in _CAND_DIM_RULES:
            if dim:
                break
            if rx.search(name):
                dim = d
                break
        if not dim and c.col and c.tier in ("cell",):
            pass                                       # a row label says WHICH, not WHAT
        per = "month" if _PER_MONTH.search(name) else "yr" if _PER_YEAR.search(name) else ""
    if c.form == "mm":
        if dim in ("m", "", "stat"):
            dim = "mm"                                 # a length (or its standard error) in metres, rendered in mm
        # any other dimension keeps its name: a p-value "as mm" is still a p-value
    elif c.form == "%":
        if dim in ("", "ratio", "pct"):
            dim = "pct"                                # a fraction rendered as a percentage
        # a COEFFICIENT (β, α, Sy, NSE) rendered "as %" keeps its dimension and so clashes
        # with a "%" token: "24%" is FOREST_INTERCEPTION, not α_B = 0.237 (reading pilot)
        # a metre or a temperature rendered "as %" is nonsense: keep the base dimension
    low = (c.label + " " + (c.col or "")).lower()
    seasons = frozenset(sw for sw in _SEASON_WORDS if sw in low)
    hit = _DIM_CACHE[key] = (dim, per, seasons)
    return hit


_TOK_UNIT = [
    ("temp",     re.compile(r"^\s*(?:°\s*C|℃|deg\s*C|degrees)")),
    ("pct",      re.compile(r"(?i)^\s*(?:%|per cent|percent|percentage points)")),
    ("area",     re.compile(r"(?i)^\s*(?:ha|hectares?)\b")),
    ("volume",   re.compile(r"^\s*(?:m³|m3)\b")),
    ("mm",       re.compile(r"(?i)^\s*mm(?![a-z])")),
    ("cm",       re.compile(r"(?i)^\s*cm(?![a-z])")),
    ("km",       re.compile(r"(?i)^\s*km(?![a-z])")),
    ("m",        re.compile(r"(?i)^\s*m(?![a-z0-9³²])")),
    ("count",    re.compile(r"(?i)^\s*(?:(?:donor|focal|control|treatment|reference|extended|paired|matched|levelled|dip)\s+)?"
                            r"(?:wells?|dipwells?|sites?|stations?|boreholes?|clusters?|members?|events?|slacks?|hollows?|pipes?|piezometers?|observations?|readings?)\b"
                            r"|^[\-‑](?:wells?|dipwells?|clusters?|sites?|stations?|members?|points?|boreholes?)\b")),
    ("duration", re.compile(r"(?i)^\s*[\-‑]?(?:months?|years?|yrs?|days?|hours?)\b")),   # "100-month" is a duration too
    ("ratio",    re.compile(r"(?i)^\s*(?:×|x\b|-fold|times\b)")),
]
_LIST_UNIT = re.compile(r"^(?:\s*,\s*[+\-−]?\d[\d.]*(?:,\d{3})*)*(?:\s*,?\s*(?:and|to|--|–)\s*[+\-−]?\d[\d.]*(?:,\d{3})*)?\s*((?:mm|cm|km|m|%|ha|°C|months?|years?)\b)")
_TOK_PER = re.compile(r"(?i)^\s*(?:mm|m)\s*(?:w\.e\.)?\s*(?:/|per|·)?\s*(month|yr|year|a)\b|^\s*(?:mm|m)\s*(?:w\.e\.)?\s*(month|yr|a)⁻¹")
_QTY_DIM = {"p": "prob", "r": "corr", "r²": "r2", "n": "count", "k": "count"}


def _tok_dim(after: str, qty: str | None, clause: str, before: str) -> tuple:
    """(dimension, per, seasons) the TEXT gives a number: the unit after it, the
    quantity letter before it, and the season words of its clause (falling back
    to the paragraph only when the clause names none)."""
    dim, per = "", ""
    if qty:
        dim = _QTY_DIM.get(qty, "")
    else:
        for d, rx in _TOK_UNIT:
            if rx.match(after):
                dim = d
                break
        if not dim:
            # "78, 112, 141, 124 and 181 mm": the unit at the end of a list is every member's
            ml = _LIST_UNIT.match(after)
            if ml:
                for d, rx in _TOK_UNIT:
                    if rx.match(ml.group(1)):
                        dim = d
                        break
        m = _TOK_PER.match(after)
        if m:
            q = (m.group(1) or m.group(2) or "").lower()
            per = "month" if q.startswith("month") else "yr"
            if re.search(r"(?i)month", after[:24]) and re.search(r"(?i)yr|year|a⁻¹", after[:24]):
                per = ""                              # "mm month⁻¹ yr⁻¹": a trend in a monthly total — compound, unconstrained
    seasons = frozenset(sw for sw in _SEASON_WORDS if sw in clause)
    if not seasons and before:
        # the season the paragraph has ESTABLISHED before the number decides: the
        # nearest season word BEFORE it in the same paragraph ("net annual
        # responses … (C4 −12.2 mm)" is annual even when the next paragraph opens
        # with "the summer season"). `before` is the paragraph up to the number.
        found = {sw for sw in _SEASON_WORDS if sw in before}
        if len(found) == 1:
            seasons = frozenset(found)
        # a paragraph that has named MORE than one season ("net annual responses …
        # lower winter transpiration … (UKCP18 at C4: −6.2 …)") does not settle the
        # number's season: no constraint, and the candidate's own words decide
    return dim, per, seasons


def _dims_clash(tok: tuple, cand: tuple) -> str:
    """'' when compatible, else the reason. Unknown on either side is compatible."""
    td, tp, ts = tok
    cd, cp, cs = cand
    if cd == "id" and (td or tp):
        return "an identifier column"
    if td and cd and td != cd:
        return f"{td} vs {cd}"
    if tp and cp and tp != cp:
        return f"per {tp} vs per {cp}"
    if ts and cs and not (ts & cs):
        return f"{'/'.join(sorted(ts))} vs {'/'.join(sorted(cs))}"
    return ""
_CLUSTER_ID = re.compile(r"(?i)(?<![a-z0-9])c([1-5])(?![0-9])")
_CLUSTER_WORDS = {"lake edge": "1", "western residual": "3", "main forest": "4", "coastal forest": "5"}   # "dune" alone is a landform


_CL_CACHE: dict[str, frozenset] = {}
_CAND_CL: dict[tuple, frozenset] = {}


def _clusters_in(text: str) -> frozenset:
    hit = _CL_CACHE.get(text)
    if hit is None:
        if len(_CL_CACHE) > 20000:
            _CL_CACHE.clear()
        out = {m.group(1) for m in _CLUSTER_ID.finditer(text)}
        low = text.lower()
        out |= {k for w, k in _CLUSTER_WORDS.items() if w in low}
        hit = _CL_CACHE[text] = frozenset(out)
    return hit


_SENT_END = re.compile(r"[.!?;]\s|\n")          # a CLAUSE: list items split at ';'
_FULL_END = re.compile(r"[.!?]\s|\n")           # a SENTENCE


_SCRIPT_PREFIX = re.compile(r"^(\d{2}[a-z]?)[_\s]")


def _script_of(rel: str) -> str:
    """The script an output belongs to: '20' for outputs/20_spatial_figures/20_msl5_…
    (Martin: 'it should trace to the previous figure's source' — a sentence's
    numbers come from one script's outputs even when from two of its files)."""
    name = pathlib.Path(rel).name
    m = _SCRIPT_PREFIX.match(name) or _SCRIPT_PREFIX.match(pathlib.Path(rel).parent.name)
    return m.group(1) if m else rel


def _derived_ratio(masked: str, s: int, e: int, marks) -> str:
    """"(about 0.6% of the plantation)": a percentage that is the ratio of two numbers
    earlier in its sentence (4.4 / 700). Returns the derivation, or ''."""
    if not _PCT_AFTER.match(masked[e:e + 12]):
        return ""
    try:
        x = float(_norm_num(masked[s:e]).replace(",", "").lstrip("+"))
    except ValueError:
        return ""
    lo = max(masked.rfind("\n", 0, s) + 1, s - 700)   # the paragraph so far: "700 hectares … 4.4 ha (about 0.6% of"
    nums = []
    for m in _NUM.finditer(masked, lo, s):
        try:
            v = float(_norm_num(m.group()).replace(",", "").lstrip("+"))
        except ValueError:
            continue
        if v > 0 and not _YEAR.match(_norm_num(m.group()).replace(",", "").lstrip("+-")):
            nums.append((m.group(), v))
    dp = _dp_of(_norm_num(masked[s:e]).lstrip("+-"))
    for i, (ta, a) in enumerate(nums):
        for tb, b in nums[i + 1:]:
            for num, den, tn, td in ((a, b, ta, tb), (b, a, tb, ta)):
                if den and abs(100 * num / den - x) <= 0.5 * 10 ** -dp + 1e-9:
                    return f"derived: {tn} / {td} = {100 * num / den:.{dp + 1}f} % — a ratio of two numbers in this paragraph"
    return ""


def _row_of(rel: str, lab: str) -> dict:
    """The cells of the row a candidate names. A REGISTERED candidate's label is
    "key · column" while ROWS is keyed on the key alone, so both are tried."""
    hit = ROWS.get((rel, lab))
    if hit is None and " · " in lab:
        hit = ROWS.get((rel, lab.rsplit(" · ", 1)[0]))
    return hit or {}


def _rowkey(label: str) -> str:
    """A row's name with its cluster removed, so 'thinning / annual / C4' and
    'thinning / annual / C5' count as the SAME row for the coherence pass: a
    sentence that quotes C4 then C5 from one scenario is reading one line of the
    table across."""
    out = _CLUSTER_ID.sub("", label)
    out = re.sub(r"(?i)\(?\b(lake edge|dune|western residual|main forest|coastal forest)\b\)?", "", out)
    # a registered key and its statistics are one row: ANCOVA_C_WMC3_only_Forest_clearfell_step,
    # …_clearfell_p, …_clearfell_se, …_ci_lo all read as the ANCOVA_C_… row
    out = re.sub(r"(?i)_(p|pvalue|p_value|step|slope|coeff|coef|se|sd|ci_lo|ci_hi|ci|t|r2|rsq|n|median|mean|min|max|lo|hi)$", "", out)
    return re.sub(r"\s+", " ", out).strip(" /·")


_SENT_CACHE: dict[tuple, str] = {}


def _sentence(masked: str, s: int, e: int, full: bool = False) -> str:
    hit = _SENT_CACHE.get((s, e, full))
    if hit is None:
        hit = _SENT_CACHE[(s, e, full)] = _sentence_uncached(masked, s, e, _FULL_END if full else _SENT_END)
    return hit


_SW_CACHE: dict[str, set] = {}


def _sent_words(sent: str) -> set:
    hit = _SW_CACHE.get(sent)
    if hit is None:
        if len(_SW_CACHE) > 4000:
            _SW_CACHE.clear()
        hit = _SW_CACHE[sent] = set(_WORD.findall(sent))
    return hit


def _sentence_uncached(masked: str, s: int, e: int, rx=None) -> str:
    """The clause the token sits in — from the previous sentence end (or ';' / ':',
    which in this corpus separate the items of a list) to the next. The anchor
    window is a paragraph wide, which is right for finding a key's words but
    wrong for choosing between keys: in the abstract every scenario name sits
    within 300 characters of every scenario number."""
    rx = rx or _SENT_END
    lo = max(0, s - 400)                   # a sentence longer than the lookback starts AT the lookback, not at the document
    for m in rx.finditer(masked, max(0, s - 400), s):
        lo = m.end()
    m2 = rx.search(masked, e, e + 400)
    hi = m2.start() if m2 else e + 400
    return masked[lo:hi].lower()


def _cluster_clash(c: Cand, w: str) -> bool:
    """The sentence names C4 and C5; a candidate from a C2 row is not it (Martin,
    2026-09-20: "the C4 reference prior should have caught this"). Only vetoes
    when BOTH the text and the candidate name clusters and they share none."""
    key = (c.label, c.col)
    mine = _CAND_CL.get(key)
    if mine is None:
        mine = _CAND_CL[key] = _clusters_in(c.label + " " + (c.col or ""))
    if not mine:
        return False
    theirs = _clusters_in(w)
    return bool(theirs) and not (mine & theirs)


_LABEL_WORD = re.compile(r"[a-z0-9]+")
_LAST = [0.0]                                     # raw score of the last _accept call (for the weak list)
_INDEX_LABEL = re.compile(r"^[\d.\-–]+(\s|$)")


_LW_CACHE: dict[str, tuple] = {}


def _label_words(label: str) -> tuple:
    hit = _LW_CACHE.get(label)
    if hit is None:
        hit = _LW_CACHE[label] = tuple(wd for wd in set(_LABEL_WORD.findall(label.lower()))
                                       if wd not in cc._STOPWORDS and len(wd) >= 2)
    return hit


_CLUSTER_TOKENS = {"c1", "c2", "c3", "c4", "c5", "lake", "edge", "dune", "western", "residual", "main", "forest", "coastal"}


def _label_hits(label: str, w: str, ws: set, noncluster: bool = False) -> int:
    n = 0
    for wd in _label_words(label):
        if noncluster and wd in _CLUSTER_TOKENS:
            continue
        if wd in ws or (len(wd) >= 5 and wd in w):
            n += 1
    return n


def _accept(c: Cand, masked: str, s: int, e: int, short: bool, w: str, ws: set, inside: bool, scoped: bool = False,
            unit: str = "", tok: tuple | None = None) -> float:
    """Score a candidate at this position; 0 = not a citation. A registered value
    scores 3 when its key anchors here. A CSV cell scores 2 for its row label,
    1 for a column word, 0.5 for a file word; a derived statistic needs its
    column AND its statistic word; a rolling-mean extreme needs the column and
    'rolling'. In scope a short whole number needs 1, outside it needs 2; unit
    conversions (mm, %) lose 0.5 so a plain rendering wins a tie."""
    sent = _sentence(masked, s, e)
    _LAST[0] = 0.0                            # a vetoed candidate must not inherit the previous one's weak score
    if _cluster_clash(c, _sentence(masked, s, e, full=True)):
        return 0
    if tok is not None:
        clash = _dims_clash(tok, _cand_dim(c))
        if clash and tok[0] == "pct" and c.form == "%" and _cand_dim(c)[0] == "r2" and re.search(r"varian|explain", sent):
            clash = ""                        # "explains 97% of β₂ variance" IS an R² of 0.967 rendered as a percentage
        if clash and tok[0] == "prob" and _cand_dim(c)[0] == "prob" and "vs" in clash and \
                _label_hits(c.label, sent, _sent_words(sent), noncluster=True):
            clash = ""                        # "Williams p = 0.45" against MSL5 · williams_p_vs_ewi_ANNUAL in a sentence about
                                              # SPRING levels: the season in a p-value's key names its comparator, not the p
        if clash:
            return 0                          # "+0.94°C" is not a p-value; "+6.0 mm" is not a constant in metres
    if c.tier == "reg":
        weak = not cc.searchable(cc.render(abs(c.value), _dp_of(masked[s:e].lstrip("+-\u2212\u2013"))), c.label)
        _LAST[0] = 0.0
        if not anchored_here(masked, s, e, c.label, strict=weak or short, w=w):
            if (weak or short) and anchored_here(masked, s, e, c.label, strict=False, w=w):
                _LAST[0] = 1.5                # anchored, but not strictly: the neighbours' script may vouch for it
            return 0
        # a key whose SUBJECT (cluster, well) and QUANTITY both sit in the window
        # outranks one that merely shares a word; a global constant outranks
        # nothing from the section's own sources
        score = 4 if anchored_here(masked, s, e, c.label, strict=True, w=w) else 3
        if c.rel in ALWAYS_IN_SCOPE and inside and scoped:
            score -= 0.5
        # tie-breaker among registered keys that all anchor: the one MORE of whose
        # own words sit in the sentence. "thinning / annual / C5" (three words
        # present) outranks "ukcp18_2080s / winter / C4" (one) for a 6.1 that both
        # render — which is how the abstract's thinning figure was painted against a
        # climate-scenario winter row (2026-09-20).
        score += 0.3 * min(5, _label_hits(c.label, sent, _sent_words(sent)))   # "SSM forward residual +73 mm": the key that says so
        if _clusters_in(c.label) and not _label_hits(c.label, w, ws, noncluster=True):
            score -= 1.5                          # "ceh20 · C4 · D_C4" anchored on nothing but the C4
        return score
    a = c.anchors
    score = 0.0
    if c.tier in ("stat", "roll", "gstat", "net", "geo"):
        colhits = sum(1 for x in set(a["col"]) if _hit(x, w, ws))
        stathit = any(x in w for x in a["stat"])
        rollhit = any(x in w for x in a.get("roll", []))
        if c.tier == "roll":
            ok = colhits > 0 and rollhit
        elif c.tier == "gstat":
            ok = colhits > 0 and stathit and any(_hit(x, w, ws) for x in a["label"])
        else:
            ok = colhits > 0 and stathit
        score = (2.0 + min(colhits - 1, 2) * 0.5) if ok else 0.0
        if c.tier == "gstat" and ok:
            score += 1.0                          # cluster + column + statistic all present
        if ok and any(_hit(x, w, ws) for x in a["file"]):
            score += 0.5
    else:
        lab_hits = [x for x in a["label"] if _hit(x, w, ws)]
        if _INDEX_LABEL.match(c.label):
            # "2017 · change_mm", "1.0 · C5", "1969-10-01 · site_sd_m": a row keyed by a
            # year, a sweep value or a date. The text's "window end 2017" is a date,
            # not a citation of that row — worth 1 at most, 0.5 by its cluster alone
            score += 1 if any(x not in _CLUSTER_TOKENS for x in lab_hits) else 0.5 if lab_hits else 0
        elif any(x not in _CLUSTER_TOKENS and x not in CLUSTER_NAMES.get(x[:2], []) for x in lab_hits):
            score += 2
        elif lab_hits:
            score += 1                            # the row is named only by its cluster
        elif c.tier == "cell":
            _LAST[0] = 0.0
            return 0                              # a cell whose ROW the sentence never names is not a citation of it (report8 reading)
        if any(_hit(x, w, ws) for x in a["col"]):
            score += 1
        if any(_hit(x, w, ws) for x in a["file"]):
            score += 0.5
    if c.form and c.form != unit:
        score -= 0.5                          # a converted rendering with no unit in the text
    elif c.form == "km" and unit == "km":
        score += 0.5                          # "1.7 km" from a distance in metres: the text's unit is the conversion's
    elif unit == "mm" and not c.form and (_NONLEN.search(c.label + " " + (c.col or "")) or re.search(r"_M$|_m$|_M\b", c.label)):
        score -= 1.0                          # "+113 mm" is a length: a percentage, or a constant in METRES, sharing the digits is not it
    need = 1 if inside else 2
    if short:
        need += 0 if inside else 1
        if len(masked[s:e].strip("+-\u2212\u2013")) <= 2:
            need += 1.5                            # "12", "n = 5": label and column both
    _LAST[0] = score
    return score if score >= need else 0.0


WEAK: dict[tuple, list] = {}
OUTSIDE_OK: set = set()                    # registered candidates admitted from outside the declared scope


def classify(text: str, look: dict, idx: dict, secs, scope_map: dict):
    _SENT_CACHE.clear()
    WEAK.clear()
    OUTSIDE_OK.clear()
    masked = mask_markup(text)
    idx_by_start = {k[0]: v for k, v in idx.items()}
    line_starts = [0] + [m.end() for m in re.finditer("\n", text)]

    def sec_of(pos):
        ln = bisect.bisect_right(line_starts, pos) - 1
        cur = None
        for hl, num, h in secs:
            if hl <= ln:
                cur = (num, h)
        return cur

    prelim = []           # (s, e, verdict, detail, options) — options for the coherence pass
    chosen_idx = []       # (pos, rel, key) of numbers the citation index settled — they anchor their sentence too
    for m in _NUM.finditer(masked):
        s, e = m.start(), m.end()
        tok = m.group()
        if not cc._is_whole_number(masked, s, e) or not cc._citable_context(masked, s, e):
            continue
        if _GLUE_BEFORE.search(masked[max(0, s - 2):s]) or (_GLUE_AFTER.match(masked[e:e + 2]) and not _COUNT_COMPOUND.match(masked[e:e + 12])):
            continue
        if _GRIDREF.search(masked[max(0, s - 8):e + 8]) or _PAGE_BEFORE.search(masked[max(0, s - 12):s]):
            continue                                   # "SH 406 636"; "Davy et al., 2010, p. 17"
        if _IDENT_CHAIN.search(masked[max(0, s - 12):e + 12]) or re.search(r"(?i)\b(orcid|doi|isbn|issn|tel|epsg|grid ref(erence)?)\b", masked[max(0, s - 24):s]):
            continue                                   # ORCID 0000-0003-…, DOI 10.1016/…
        bol = masked.rfind("\n", 0, s) + 1
        if masked[bol:s].strip() == "" and _LIST_MARKER.match(masked[s:e + 2]):
            continue
        if (e - s) <= 2 and masked[e:e + 2] in (") ", ")\n") and masked[max(0, s - 2):s].strip() in ("", ";", ":") \
                and len(re.findall(r"(?:^|[;:]\s*)\d{1,2}\)\s", masked[bol:masked.find("\n", e) if masked.find("\n", e) > 0 else len(masked)], re.M)) >= 2:
            continue                                   # "1) … 2) … 3)": list markers mid-paragraph
        core = _norm_num(tok).replace(",", "")
        unsigned = core.lstrip("-")
        tok_text_plus = tok.startswith("+")
        if _YEAR.match(unsigned):
            continue
        if len(unsigned) == 2 and _YEAR_RANGE_BEFORE.search(masked[max(0, s - 8):s]):
            continue                                   # "1951--53", "1989--96": the second year
        if _ORDINAL_BEFORE.search(masked[max(0, s - 48):s]) and len(unsigned) <= 2 and "." not in unsigned:
            continue                                   # "Tier 1", "site 4": names, not values
        if len(unsigned) <= 2 and masked[max(0, s - 1):s] == "(" and masked[e:e + 1] == ")" \
                and len(_ENUM_MARK.findall(masked[bol:masked.find("\n", e) if masked.find("\n", e) > 0 else len(masked)])) >= 2:
            continue                                   # "(1) classify … (2) derive …": list markers
        scope, how = scope_map.get(sec_of(s), (set(), ""))
        row = idx_by_start.get(s)
        if row and (row["status"] == "confirmed" or row["verdict"] in ("traced", "rounding")):
            # A PROPOSED index row is a machine guess and mispoints inside tables
            # (CLAUDE.md §5): "3.57" in §4.2.2 was pointed at Script 25's δ₀ standard
            # error while the sentence quotes C3's β₁. A proposed row outside the
            # section's scope is ignored; a confirmed row is believed but noted.
            src = row["source_csv"]
            row_in = (not scope) or src in ALWAYS_IN_SCOPE or src in scope or str(pathlib.Path(src).parent) in scope
            _rc = Cand(src, row["key"], "", 0.0, None, "", "reg")
            _after0 = _RANGE_AFTER.sub("", masked[e:e + 64])
            if row["status"] != "confirmed" and (_cluster_clash(_rc, _sentence(masked, s, e, full=True))
                                                 or _dims_clash(_tok_dim(_after0, _qty_of(masked, s), _sentence(masked, s, e),
                                                                         masked[masked.rfind("\n", 0, s) + 1:s].lower()),
                                                                _cand_dim(_rc))):
                row = None                                 # a C3 key for a sentence about C4, or a p for a °C: not believed
            if row is not None and (row["status"] == "confirmed" or row_in):
                det = (f"{row['key']} · {pathlib.Path(src).name} · "
                       f"committed {row['committed']!r} · index {row['status']}"
                       + ("" if row_in else " — NB outside this section's sources"))
                prelim.append((s, e, row["verdict"], det, []))
                chosen_idx.append((s, src, row["key"]))
                continue
        if _qty_of(masked, s) and unsigned in ("0", "1", "0.0", "1.0", "0.00", "1.00"):
            prelim.append((s, e, "count", "definitional value (r = 1, NSE = 1, d = 0): a statement, not a measurement", []))
            continue
        if _NOMINAL_AFTER.match(masked[e:e + 24]) and not any(
                c.rel in cc.CONSTANT_SOURCES for c in look.get(unsigned, []) if c.form in ("", "%")):
            prelim.append((s, e, "count", "nominal scenario parameter (Martin: 'it doesn't trace')", []))
            continue                                   # "50% thinning" now traces to config.THINNING_FRACTION
        if _ILLUSTRATIVE.search(masked[max(masked.rfind(". ", 0, s), masked.rfind("\n", 0, s)) + 1:s]) and not idx_by_start.get(s):
            prelim.append((s, e, "count", "an illustrative example in a conditional sentence, not a measured value "
                                          "(Martin, 2026-09-21: '0.5 m is an illustrative example seasonal range')", []))
            continue
        bm = _BOUND_BEFORE.search(masked[max(0, s - 6):s])
        if bm:
            prelim.append((s, e, "bound", f"{(bm.group(1) or '').strip()} {bm.group(2)} {unsigned}", []))
            continue
        after = masked[e:e + 64]
        after = _RANGE_AFTER.sub("", after)                # "50--55 mm": look past the range
        pct = bool(_PCT_AFTER.match(after))
        mm = bool(cc._MM_SUFFIX.match(after))
        km = bool(re.match(r"\s*km\b", after))
        unit = "mm" if mm else "%" if pct else "km" if km else ""
        short = "." not in unsigned and len(unsigned) <= 3
        w = masked[max(0, s - cc.ANCHOR_WINDOW): e + cc.ANCHOR_WINDOW].lower()
        ws = set(_WORD.findall(w))
        cands = [c for c in look.get(unsigned, [])
                 if (c.form == "") or (c.form == "%" and pct) or (c.form == "mm" and mm) or (c.form == "km" and km)]
        qty = _qty_of(masked, s)
        if qty:
            cands = [c for c in cands if _qty_ok(qty, c)]
        # a SIGNED number is not matched by a value of the opposite sign: "−12.2 mm"
        # is not a +12.18 slope, "+6.0 mm" is not a −5.95 projection (Martin, 2026-09-20)
        if core.startswith("-"):
            cands = [c for c in cands if c.value <= 0]
        elif tok_text_plus or masked[max(0, s - 1):s] == "±":
            cands = [c for c in cands if c.value >= 0]   # "+6.0" and "±25" are not matched by a negative value
        tok = _tok_dim(after, qty, _sentence(masked, s, e), masked[masked.rfind("\n", 0, s) + 1:s].lower())
        sym = _symbol_gate(masked, s, _sentence(masked, s, e))
        if sym:
            sense, spat, sdim = sym
            if spat:
                cands = [c for c in cands if spat.search((c.col or "") + " " + c.label)]
            if sdim and not tok[0]:
                tok = (sdim, tok[1], tok[2])              # the register's units stand in for a unit the text omits
        if "." in unsigned:
            # "6.0 mm" is not the integer 6 of a count or of a column nobody has typed:
            # a whole-number value matches a decimal rendering only when its own name
            # says it is a continuous quantity
            cands = [c for c in cands if not (float(c.value).is_integer() and _cand_dim(c)[0] in ("", "count", "id"))]
        if tok[0] == "count" and "." not in unsigned:
            cands = [c for c in cands if float(c.value).is_integer()]   # "11 donor wells" is not 11.4587 of anything
        if "." not in unsigned and len(unsigned) <= 2:
            # "1" is not an ANOVA statistic of 0.629 rounded to nothing, "11" is not −10.7,
            # "2 m" is not a canopy ratio of 1.51: a one- or two-digit whole number matches a
            # whole-number value, or a converted form ("−55 mm" from −0.0552 m)
            cands = [c for c in cands if float(c.value).is_integer() or c.form]
        if unsigned in ("0", "1") and not qty and not tok[0]:
            prelim.append((s, e, "count", "a bare 0 or 1: a statement, an index or a flag, not a value", []))
            continue
        if unsigned == "0" and not qty and tok[0] in ("temp", "count", "duration", "pct", "mm", "cm", "m", "km"):
            # "clipped to zero for months at or below 0°C": a threshold of a formula,
            # not a value anything computed (Martin, 2026-09-21: "Thornthwaite formulae restraint")
            prelim.append((s, e, "count", f"a zero threshold ({tok[0]}): a constraint of the formula, not a computed value", []))
            continue
        if tok[0] == "pct" and re.match(r"(?i)\s*(?:%|per cent|percent)\s+of\b", masked[e:e + 14]):
            ratio = _derived_ratio(masked, s, e, prelim)
            if ratio:
                prelim.append((s, e, "count", ratio, []))   # "(about 0.6% of the plantation)" = 4.4 / 700
                continue
        if tok[0] == "pct" and re.match(r"(?i)\s*(?:%|per cent|percent)\s*(?:CI\b|confidence|credible|prediction interval)", masked[e:e + 24]):
            prelim.append((s, e, "count", "nominal confidence level — a statement, not a value", []))
            continue
        if tok[0] == "pct" and unsigned in ("100", "0"):
            prelim.append((s, e, "count", "nominal percentage — a statement, not a value", []))
            continue
        inside, outside, weak = [], [], []
        of_prev = None
        if re.search(r"\bof\s*$", masked[max(0, s - 4):s]) and prelim and prelim[-1][2] == "in" and abs(prelim[-1][1] - s) <= 12:
            of_prev = prelim[-1][4][0][1].rel if prelim[-1][4] else None
        for c in cands:
            if not scope or in_scope(c, scope) or c.tier in ("net", "geo"):   # a derived count or a KML area belongs to every section
                sc = _accept(c, masked, s, e, short, w, ws, bool(scope) or c.rel in ALWAYS_IN_SCOPE or c.tier in ("net", "geo", "reg"),
                             bool(scope), unit, tok)
            elif c.tier == "reg":
                # a REGISTERED key outside the section's declared sources is admitted when it
                # anchors on both its subject and its quantity (strictly, score 4+): the
                # declared scope comes from figure captions and misses the prose's sources
                # (§4.8.4 declares Script 03 while quoting Script 26's precision table)
                sc = _accept(c, masked, s, e, short, w, ws, True, True, unit, tok)
                if sc >= 4.0:
                    sc -= 0.3                          # a declared source of the same strength still wins
                    OUTSIDE_OK.add(id(c))
                else:
                    sc = 0
                    if _LAST[0] >= 1.0:
                        weak.append((_LAST[0], c))
                    continue
            else:
                continue
            if sc == 0 and of_prev and c.rel == of_prev and re.search(r"(?i)(^|_)(n|n_wells|total|count)(_|$)|n_wells|_n$", c.label):
                sc = 2                             # the N of "n of N", from the n's file
            if sc > 0:
                inside.append((sc, c))
            elif _LAST[0] >= 1.0:
                weak.append((_LAST[0], c))         # below the bar alone; the neighbours' script may vouch for it
        if not inside and len(cands) <= 4000:
            for c in cands:
                if scope and not in_scope(c, scope):
                    sc = _accept(c, masked, s, e, short, w, ws, False, unit=unit, tok=tok)
                    if sc > 0:
                        outside.append((sc, c))
        if inside:
            inside.sort(key=lambda t: (-t[0], t[1].tier != "reg"))
            if weak:
                WEAK[(s, e)] = weak                # considered again once the sentence's row is known
            prelim.append((s, e, "in", qty or "", inside))
            continue
        if qty and not outside:
            prelim.append((s, e, "qty", f"{qty} {unsigned}", []))
            continue                                   # resolved against the neighbours' row below
        if outside:
            outside.sort(key=lambda t: (-t[0], t[1].tier != "reg"))
            sc, c = outside[0]
            cites = ", ".join(sorted(pathlib.Path(x).name for x in scope)[:4])
            prelim.append((s, e, "elsewhere",
                           f"{pathlib.Path(c.rel).name} · {c.label} · {c.col} = {c.value:g} — but this "
                           f"section's sources ({'proof_scope.csv' if how == 'file' else 'declared'}: {cites}) "
                           f"do not carry this number: stale, or the source is undeclared", []))
            continue
        # rounding: one unit off a registered value, in scope
        dp = _dp_of(unsigned)
        try:
            x = float(unsigned)
        except ValueError:
            continue
        near = None
        if cc.searchable(unsigned):
            for k in (-1, 1):
                for c in look.get(cc.render(x + k * 10 ** -dp, dp), []):
                    if c.tier == "reg" and c.form == "" and (not scope or in_scope(c, scope)) \
                            and anchored_here(masked, s, e, c.label, strict=True) \
                            and not _dims_clash(tok, _cand_dim(c)):
                        near = c
        if near:
            prelim.append((s, e, "rounding", f"one unit off {near.label} = {near.value:g} "
                                             f"[{pathlib.Path(near.rel).name}]", []))
            continue
        if short:
            prelim.append((s, e, "count", "whole number; no committed value to check against", weak))
            continue
        cites = ", ".join(sorted(pathlib.Path(x).name for x in scope)[:4]) if scope else "everything"
        what = f" as a {tok[0]}{' per ' + tok[1] if tok[1] else ''}" if tok[0] else ""
        prelim.append((s, e, "untraced", f"not in this section's sources ({cites}) at any precision{what}, "
                                         f"and anchored nowhere else", weak))

    # --- coherence pass: a sentence's numbers come from one row --------------
    chosen_rows = list(chosen_idx)       # (pos, rel, label); index-settled numbers count as the sentence's rows
    marks = []
    for s, e, v, d, options in prelim:
        if v in ("count", "untraced") and options:
            # Martin: "it should trace to the previous figure's source". A candidate
            # that fell short alone is accepted when the script its file belongs to is
            # the one the sentence's other numbers came from
            near_scripts = {_script_of(rel) for pos, rel, lab in chosen_rows if abs(pos - s) <= COHERENCE_WINDOW}
            vouched = [(sc, c) for sc, c in options if _script_of(c.rel) in near_scripts]
            if vouched:
                vouched.sort(key=lambda t: -t[0])
                options = vouched
                v, d = "in", ""
        if v == "in":
            near_rows = [(rel, _rowkey(lab)) for pos, rel, lab in chosen_rows if abs(pos - s) <= COHERENCE_WINDOW]
            # a candidate that fell short alone but sits in the ROW the sentence is
            # reading ("21--39 mm": the C4 cell of the row C1's 21 came from) outranks a
            # strongly-anchored key from elsewhere; one from the same SCRIPT is admitted
            near_scripts = {_script_of(r) for r, _ in near_rows}
            _full = _sentence(masked, s, e, full=True)
            for wsc, wc in WEAK.get((s, e), []):
                if _cluster_clash(wc, _full):
                    continue                          # C2's row is not re-admitted into a sentence about C1
                if (wc.rel, _rowkey(wc.label)) in near_rows:
                    options = options + [(wsc + 3.0, wc)]
                elif _script_of(wc.rel) in near_scripts:
                    options = options + [(wsc + 2.0, wc)]
            if near_scripts:
                # Martin: "the previous figure's source governs the sentence". A candidate
                # from the sentence's script outranks one from anywhere else unless the
                # other is anchored in its own right (report6 §1: "r 0.74--0.91; efficiency
                # 0.32--0.80" had gone to Scripts 26, 31, 10 and 10d beside Script 44's −0.09)
                same_s = [(sc, c) for sc, c in options if _script_of(c.rel) in near_scripts]
                if same_s:
                    options = same_s + [(sc, c) for sc, c in options if _script_of(c.rel) not in near_scripts and sc >= 2.5]
            # "65 of 66 wells": the N belongs to the file the n came from (Martin:
            # "you should be referring to the previous number source when talking
            # about n out of N"), so a same-file candidate that reads as a total
            # outranks everything else for the number after "of"
            of_n = bool(re.search(r"\bof\s*$", masked[max(0, s - 4):s])) and chosen_rows and abs(chosen_rows[-1][0] - s) <= 12
            # "r 0.74--0.91": the second end of a range comes from the first end's file
            # (Martin: "if two numbers are separated by a - or + they are probably linked")
            range_prev = bool(_RANGE_BEFORE.search(masked[max(0, s - 6):s])) and chosen_rows and abs(chosen_rows[-1][0] - s) <= 14
            prev_rel = chosen_rows[-1][1] if (of_n or range_prev) else None
            if range_prev:
                for wsc, wc in WEAK.get((s, e), []):
                    if wc.rel == prev_rel and all(x[1] is not wc for x in options) and not _cluster_clash(wc, _full):
                        options = options + [(wsc + 2.0, wc)]
            ms_hint = ms_scripts(masked[s:e]) if len(options) > 1 else set()
            def key(t):
                sc, c = t
                same = (c.rel, _rowkey(c.label)) in near_rows
                samefile = any(r == c.rel for r, _ in near_rows)
                samescript = any(_script_of(r) == _script_of(c.rel) for r, _ in near_rows)
                bonus = (3.0 if same else 0.5 if samefile else 0.4 if samescript else 0) if sc >= 1.5 else 0
                if of_n and c.rel == prev_rel and re.search(r"(?i)(^|_)(n|n_wells|total|count)(_|$)|n_wells|_n$", c.label):
                    bonus += 3
                if range_prev and c.rel == prev_rel:
                    bonus += 2                       # the other end of the range, same file
                if c.tier == "net" and (d or ("." not in _norm_num(masked[s:e]) and len(_norm_num(masked[s:e]).lstrip("+-")) <= 3)):
                    bonus += 2                       # "k = 5", "66 wells": the network's own count outranks a column statistic that equals it
                if ms_hint and _script_of(c.rel) in ms_hint:
                    bonus += 1.5                     # the Methods Supplement quotes this number under that script
                return (-(sc + bonus), c.tier != "reg")
            options.sort(key=key)
            sc, c = options[0]
            chosen_rows.append((s, c.rel, c.label))
            verdict = "traced" if (c.tier == "reg" or c.rel in REG_FILES) else "deep"
            # the runner-up and the margin: a green with a rival half a point behind is a
            # coincidence as often as a citation, and the reader must see it (Martin, 2026-09-20)
            best_sc = -key(options[0])[0]
            # a rival carrying the SAME value (a consolidated copy, the same row in another
            # file) is not a rival: whichever is chosen, the sentence quotes that quantity
            _tokq = _norm_num(masked[s:e]).replace(",", "").lstrip("+-")
            _dpq = _dp_of(_tokq)
            rival = next(((t, -key(t)[0]) for t in options[1:]
                          if (t[1].rel, _rowkey(t[1].label)) != (c.rel, _rowkey(c.label))
                          and abs(t[1].value - c.value) > 5e-3 * max(1e-9, abs(c.value))
                          and not (t[1].form == c.form and cc.render(abs(t[1].value), _dpq) == cc.render(abs(c.value), _dpq))), None)   # 0.129426 and 0.1294, 0.0019 and 0.00192: one value, two files
            margin = (best_sc - rival[1]) if rival else None
            base_verdict = verdict
            if rival is not None and margin <= 0.5:
                verdict = "tie"
            cite = _CITATION.search(_sentence(masked, s, e))
            if cite and best_sc < 3.5 and c.rel in cc.CONSTANT_SOURCES and best_sc >= 3.0:
                # "spans only 37 cm … (Curreli et al., 2013)" where config carries SD15b − SD16 = 37:
                # the literature value IS the constant the pipeline uses — both are right, and
                # the constant is the thing to check the prose against (Martin, 2026-09-21)
                CHOSEN[(s, e)] = (c, None, best_sc, None)
                marks.append((s, e, "traced", f"{c.label} = {c.value:g} [{pathlib.Path(c.rel).name}] — a literature value "
                                              f"({cite.group(0).strip()}) carried as a config constant; both hold"))
                continue
            if cite and best_sc < 3.5:
                # "(Stratford et al., 2006) … 100–200 mm/yr": a clause that cites a source and a
                # match that is not strongly anchored — the literature's figure, the match set aside
                marks.append((s, e, "cited", f"literature value — the clause cites {cite.group(0).strip()}; a weak match "
                                             f"({c.label}{(' · ' + c.col) if c.col else ''} = {c.value:g} [{pathlib.Path(c.rel).name}], score {best_sc:.1f}) was set aside"))
                chosen_rows.pop()
                continue
            same = (c.rel, _rowkey(c.label)) in near_rows
            det = (f"{c.label}{(' · ' + c.col) if c.col else ''} = {c.value:g} [{pathlib.Path(c.rel).name}]"
                   + (f" as {c.form}" if c.form else "")
                   + (" — same row as its neighbours" if same else "")
                   + (" — outside this section's declared sources, admitted on its own words" if id(c) in OUTSIDE_OK else "")
                   + (" — the other end of the range, from its file" if range_prev and c.rel == prev_rel else "")
                   + (f" — the Methods Supplement quotes it under Script {_script_of(c.rel)}" if ms_hint and _script_of(c.rel) in ms_hint else "")
                   + ("" if base_verdict == "traced" else
                      " — DERIVED from the file's geometry/columns; no script emits it (emit list)" if c.tier in ("net", "geo") else
                      " — UNREGISTERED: in no value table; register this file"))
            if rival is not None:
                rc = rival[0][1]
                det += (f" ‖ runner-up: {rc.label}{(' · ' + rc.col) if rc.col else ''} = {rc.value:g} [{pathlib.Path(rc.rel).name}]"
                        f" — margin {margin:.1f} ({best_sc:.1f} vs {rival[1]:.1f})"
                        + (" — A NEAR TIE: read the sentence, the tool cannot choose" if margin <= 0.5 else ""))
            else:
                det += " ‖ no rival candidate"
            CHOSEN[(s, e)] = (c, rival[0][1] if rival is not None else None, best_sc, margin)
            marks.append((s, e, verdict, det))
        elif v in ("untraced", "count") and not options:
            ratio = _derived_ratio(masked, s, e, marks)
            cite = _CITATION.search(_sentence(masked, s, e))
            where = "clause"
            if not cite:
                # an earlier sentence of the SAME paragraph: "… (Stratford et al., 2007). The
                # northern 700 hectares were afforested …" (Martin: "Stratford 2007 again")
                bol = masked.rfind("\n", 0, s) + 1
                cite = _CITATION.search(masked[bol:s]); where = "paragraph"
            if ratio:
                marks.append((s, e, "count", ratio))
            elif cite and not (v == "count" and len(_norm_num(masked[s:e]).lstrip("-+")) <= 1):
                # "approximately 1,300 hectares … (Stratford et al., 2007)": the literature's
                # figure, not the pipeline's (Martin, 2026-09-20). Only when nothing traces.
                marks.append((s, e, "cited", f"literature value — the {where} cites {cite.group(0).strip()}; no committed value carries it"))
            else:
                marks.append((s, e, v, d))
        else:
            marks.append((s, e, v, d))
    # --- bounds: "p < 0.001" against the p-value of the row its neighbours came from;
    # --- and "p = 0.25" with no p-like candidate of its own: the same row's p
    out = []
    for s, e, v, d in marks:
        if v not in ("bound", "qty"):
            out.append((s, e, v, d)); continue
        if v == "qty":
            what, bound = d.split(" ", 1)
            op = "="
        else:
            what, op, bound = d.split(" ", 2)
        try:
            b = float(bound)
        except ValueError:
            out.append((s, e, "count", "inequality bound")); continue
        # the same sentence, NEAREST number first: "Forest (p < 0.001, R² = 0.885)" — the
        # R² twelve characters on is the p's row, not the previous cluster's p
        near = [(rel, lab) for pos, rel, lab in sorted(chosen_rows, key=lambda t: abs(t[0] - s)) if abs(pos - s) <= 150]
        found = None
        if what in ("n", "r", "r²", "k") and op == "=":
            # "r = 0.83, n = 18": the n of the row the r came from (Martin, 2026-09-20)
            qpat = _QTY_PAT[what]
            for rel, lab in near:
                for col, val in _row_of(rel, lab).items():
                    if qpat.search(col) and isinstance(val, (int, float)):
                        found = (rel, lab, col, val); break
                if found:
                    break
        if what == "p":
            clause_w = _sent_words(_sentence(masked, s, e))
            for rel, lab in near:
                pcols = [(col, val) for col, val in _row_of(rel, lab).items() if _PCOL.match(col)]
                if not pcols:
                    continue
                # several p columns (p_value_P_winter, p_value_h_min): the one whose own
                # words the clause uses, else the one that satisfies the bound, else the first
                def _pw(col):
                    return len(clause_w & set(_LABEL_WORD.findall(col.lower().replace("p_value", "").replace("pvalue", ""))))
                pcols.sort(key=lambda cv: -_pw(cv[0]))
                if op != "=" and len(pcols) > 1:
                    # a row with several p columns: the bound holds if any of them satisfies
                    # it, and the detail names which — a STALE verdict needs every p to fail
                    sat = [cv for cv in pcols if ((cv[1] < b) if op in "<≤" else (cv[1] > b))]
                    if sat:
                        pcols = sat + [cv for cv in pcols if cv not in sat]
                col, val = pcols[0]
                found = (rel, lab, col, val)
                break
            if not found:                        # stacked files: p_value is a ROW
                for rel, nlab in near:
                    prows = [(l2, vals) for (r2, l2), vals in ROWS.items()
                             if r2 == rel and _PCOL.match(l2) and vals]
                    if not prows:
                        continue
                    # the p row must belong to the neighbour: same stem
                    # (ANCOVA_Forest_Impact_clearfell_step -> ..._clearfell_p), or the
                    # file is a small block with one p row (00_03: slope / r_squared / p_value)
                    def stem(x):
                        return re.sub(r"_(p|pvalue|p_value|step|slope|coeff|r2|rsq|se|ci_lo|ci_hi|t)$", "", x.lower())
                    same = [(l2, vals) for l2, vals in prows if stem(l2) == stem(nlab) and len(stem(nlab)) >= 4]
                    nrows = sum(1 for (r2, _l) in ROWS if r2 == rel)
                    if not same and len(prows) == 1 and nrows <= 12:
                        same = prows                 # a small stats block: one p, one slope, one R²
                    if same:
                        l2, vals = same[0]
                        col, val = next(iter(vals.items()))
                        found = (rel, l2, col, val); break
        if not found and what in ("n", "k", "p", "r", "r²") and op == "=":
            # "n = 3 in the gradient subset" with no neighbouring value: a row whose NAME the
            # sentence uses (its cluster, its well) and whose n-column holds the bound —
            # 25_03_cluster_partition's C5 row, n_wells = 3 (Martin, 2026-09-21: "n is the
            # sample size of the c5 coastal retreat analysis")
            full = _sentence(masked, s, e, full=True)
            fw = _sent_words(full)
            scope_here, _how = scope_map.get(sec_of(s), (set(), ""))
            qpat = _QTY_PAT[what] if what != "p" else _PCOL
            _dpq = _dp_of(bound)
            hits = {}
            for (rel, lab), vals in ROWS.items():
                if scope_here and not in_scope(Cand(rel, lab, "", 0.0, None, "", "cell"), scope_here):
                    continue
                mine = _clusters_in(lab)
                named = bool(mine and (mine & _clusters_in(full))) or any(
                    len(wd) >= 4 and wd not in _DEEP_STOP and wd in fw for wd in _label_words(lab) if not re.fullmatch(r"c[1-5]", wd))
                if not named or (mine and not (mine & _clusters_in(full))):
                    continue
                for col, val in vals.items():
                    if (qpat.search(col) if what == "p" else qpat.search(col)) and isinstance(val, (int, float)) \
                            and (cc.render(val, _dpq) == bound or abs(val - b) < 0.5 * 10 ** -_dpq):
                        hits[(rel, lab)] = (col, val)
            if len(hits) > 1:
                # every hit holds the same n, so this is attribution, not disagreement: a file
                # whose name carries a season the sentence does not ("_spring" against
                # "summer-minimum slopes") steps aside, then a registered file outranks a deep one
                def _season_clash(rel):
                    stem_w = set(re.split(r"[_\W]+", pathlib.Path(rel).stem.lower()))
                    return any(sw in stem_w and sw not in fw for sw in _SEASON_WORDS)
                keep = {k: v for k, v in hits.items() if not _season_clash(k[0])} or hits
                keep = {k: v for k, v in keep.items() if k[0] in REG_FILES} or keep
                (rel, lab), (col, val) = next(iter(keep.items()))
                others = ", ".join(pathlib.Path(r).name for r, _ in hits if r != rel)
                found = (rel, lab, col, val)
                if others:
                    d = d + f" (also {others})"
            elif hits:
                (rel, lab), (col, val) = next(iter(hits.items()))
                found = (rel, lab, col, val)
        if not found:
            if op == "=":
                out.append((s, e, "untraced", f"quoted as {what} = {bound}: no {what}-like column or key in scope carries it, "
                                               f"and no neighbouring row supplies a {what} to check it against"))
            else:
                out.append((s, e, "count", f"inequality bound ({what} {op} {bound}); no neighbouring row carries a p-value to check it against"))
            continue
        rel, lab, col, val = found
        if op == "=":
            dp = _dp_of(bound)
            holds = cc.render(val, dp) == bound or abs(val - b) < 0.5 * 10 ** -dp
            # a disagreement is not proof of staleness: the sentence's other numbers may
            # come from a row whose p is not this p (a curvature term's p beside a step's
            # row), so it is UNTRACED with the neighbour's p named, not STALE
            out.append((s, e, "traced" if holds else "untraced",
                        f"{what} = {bound}: the row its neighbours cite ({pathlib.Path(rel).name} · {lab}) has "
                        f"{col} = {val:.3g}, which {'agrees at this precision' if holds else 'does not agree — either the p is stale or its quantity is unregistered'}"))
            continue
        holds = (val < b) if op in "<≤" else (val > b)
        out.append((s, e, "traced" if holds else "stale",
                    f"{what} {op} {bound}: the row its neighbours cite ({pathlib.Path(rel).name} · {lab}) has "
                    f"{col} = {val:.3g}, which {'satisfies' if holds else 'CONTRADICTS'} the bound"))
    # --- a range is one quantity: "70--100 cm (Jennings, 1990)" — the second end takes the
    # --- first end's literature verdict rather than a rounding coincidence of its own
    for i in range(1, len(out)):
        s0, e0, v0, d0 = out[i - 1]
        s1, e1, v1, d1 = out[i]
        if v0 == "cited" and v1 in ("rounding", "count", "untraced", "deep") and s1 - e0 <= 6 \
                and _RANGE_BEFORE.search(masked[max(0, s1 - 6):s1]):
            out[i] = (s1, e1, "cited", d0 + " — the other end of the range")
    return out


def index_spans(text: str, rel: str, values):
    """{(start,end): row} for every non-rejected index row located in `text`."""
    byval = {(s, l): v for s, l, v in values}
    out = {}
    with open(cc.CITATION_INDEX, encoding="utf8") as fh:
        for row in csv.DictReader(fh):
            if row["document"] != rel or row["status"] == "rejected":
                continue
            if (row["key"].strip(), rel, row["quoted"].strip()) in cc._FALSE_POSITIVES:
                continue                    # adjudicated by hand: not a citation
            sp = cc.locate(text, row["quoted"], row.get("before", ""), row.get("after", ""))
            if sp is None:
                continue
            v = byval.get((row["source_csv"], row["key"]))
            q = _norm_num(row["quoted"])
            verdict = "unknown"
            if v is not None:
                dp = _dp_of(q)
                if cc.render(v, dp) == q or cc.render(abs(v), dp) == q.lstrip("-"):
                    verdict = "traced"
                else:
                    diff = abs(abs(v) - abs(float(q.replace(",", "")))) / (10 ** -dp)
                    verdict = "rounding" if diff <= 1.0001 else "stale"
            out[sp] = dict(row, committed=v, verdict=verdict)
    return out


def add_corpus_echo(marks, own_rel: str):
    """For every untraced number, which OTHER documents quote the same rendering.

    Not a check against the pipeline — a check of the corpus against itself,
    which HANDOVER_BOOTSTRAP names as the cheapest habit: nine of the T-15
    findings were internal contradictions. A red number echoed in four other
    documents is at least consistently stated; a red number found nowhere else
    is a singleton, and singletons are where +0.53 lived.
    """
    docs = {d: t for d, t in cc.load_documents().items()
            if d != own_rel and d.split("/")[-1] not in cc.HISTORY_DOCS
            and "VALUE_LEDGER" not in d}
    out = []
    cache: dict[str, str] = {}
    for s, e, v, d in marks:
        if v != "untraced":
            out.append((s, e, v, d)); continue
        tok = _norm_num(TEXT_CACHE[s:e]).lstrip("-")
        if tok not in cache:
            where = [pathlib.Path(doc).stem for doc, t in docs.items() if cc.quotes(t, tok)]
            cache[tok] = (f"also quoted in {', '.join(sorted(where)[:5])}"
                          + (f" (+{len(where) - 5})" if len(where) > 5 else "")
                          if where else "SINGLETON — quoted in no other document")
        out.append((s, e, v, d + "; " + cache[tok]))
    return out


TEXT_CACHE = ""

_HEAD = re.compile(r"^(#{1,4})\s+(.*)$")


def _clean_heading(s: str) -> str:
    s = re.sub(r"\[\]\{#[^}]*\}", "", s)
    s = s.replace("**", "").strip()
    return s


def section_numbers(mirror: pathlib.Path):
    """[(line_no, number, heading)] using tools/section_map.csv by position."""
    heads = []
    for i, line in enumerate(mirror.read_text(encoding="utf8").splitlines()):
        m = _HEAD.match(line)
        if m:
            heads.append((i, len(m.group(1)), _clean_heading(m.group(2))))
    rows = []
    if SECTION_MAP.exists():
        with open(SECTION_MAP, encoding="utf8") as fh:
            rows = [r for r in csv.DictReader(fh)
                    if pathlib.Path(r["document"]).stem == mirror.stem]
    out = []
    for j, (ln, lvl, h) in enumerate(heads):
        num = rows[j]["number"] if j < len(rows) else ""
        out.append((ln, num, h))
    return out


CSS = """
body{font:15px/1.5 Georgia,serif;max-width:60em;margin:1.5em auto;padding:0 1em;color:#222;background:#fff;-webkit-text-size-adjust:100%}
h1,h2,h3,h4{font-family:Helvetica,Arial,sans-serif;line-height:1.25}
h1{font-size:1.5em}h2{font-size:1.25em;margin-top:2em}h3{font-size:1.1em}h4{font-size:1em}
p{margin:.7em 0} pre{font:12px/1.35 Menlo,Consolas,monospace;overflow-x:auto;background:#fafafa;padding:.5em;border:1px solid #eee}
.n{padding:0 .15em;border-radius:3px;cursor:help;border-bottom:2px solid}
.traced{background:#e3f4e3;border-color:#3a3}
.unanchored{background:#eef7ee;border-color:#9c9;border-bottom-style:dotted}
.deep{background:#e0f2f1;border-color:#2a9d8f;border-bottom-style:dashed}
.elsewhere{background:#fde2c8;border-color:#e0700d;font-weight:bold}
.rounding{background:#fff6dc;border-color:#e0b040}
.stale{background:#ffe4b8;border-color:#e07000;font-weight:bold}
.untraced{background:#ffd6d6;border-color:#d00;font-weight:bold}
.count{background:#f0f0f0;border-color:#bbb;color:#555}
.vetted{background:#e4f1e4;border-color:#4a8a4a;color:#2a5a2a;border-bottom-style:double}
.cited{background:#eceaf6;border-color:#8f86c9;color:#444;border-bottom-style:dotted}
.tie{background:#f3f0c8;border-color:#b8a500;font-weight:bold;border-bottom-style:double}
.denied{background:#ffd6d6;border-color:#a00;font-weight:bold;border-bottom-style:double}
.xref{background:#e8eefc;border-color:#6d8fe6;border-bottom-style:dotted}
a.pg{font:10px Helvetica,Arial,sans-serif;color:#6d8fe6;text-decoration:none;margin-right:.5em;vertical-align:super;white-space:nowrap}
a.pgno{color:#c60}
#pop .pl{margin-top:.4em;font-size:12px}
.xbad{background:#ffd6d6;border-color:#d00;font-weight:bold;border-bottom-style:double}
.xmean{background:#fde2c8;border-color:#e0700d;border-bottom-style:double}
#legend{font:13px Helvetica,Arial,sans-serif;background:#f6f6f6;border:1px solid #ddd;padding:.6em 1em;margin-bottom:1em}
#legend span.n{margin-right:.8em}
#toc{font:13px Helvetica,Arial,sans-serif;columns:2;margin:1em 0 2em}
#toc a{text-decoration:none;color:#036} #toc .c{color:#888}
#toc .red{color:#d00;font-weight:bold} #toc .amb{color:#c60;font-weight:bold}
.secbar{font:12px Helvetica,Arial,sans-serif;color:#777;margin:-.4em 0 .6em}
.n{cursor:pointer}
.queued{outline:2px solid #6a4fd8;outline-offset:1px}
#legend span.n{cursor:pointer}
.flash{outline:3px solid #6a4fd8;outline-offset:2px;box-shadow:0 0 0 6px rgba(106,79,216,.25)}
#navmsg{position:fixed;left:12px;bottom:12px;z-index:9;background:#333;color:#fff;font:12px Helvetica,Arial,sans-serif;padding:.3em .7em;border-radius:4px;opacity:0;transition:opacity .3s}
#navmsg.on{opacity:.9}
#flagged{font:13px Helvetica,Arial,sans-serif;background:#fff;border:1px solid #ccc;border-radius:4px;margin:0 0 1em;max-height:50vh;overflow:auto}
#flagged .fr{display:block;padding:.35em .6em;border-bottom:1px solid #eee;color:#222;text-decoration:none}
#flagged .fr:hover{background:#f4f1ff}#flagged .fs{color:#777;font-size:11px}#flagged .fc{color:#555;font-size:12px}
#pop{position:absolute;z-index:10;background:#fff;border:1px solid #999;box-shadow:0 4px 14px rgba(0,0,0,.2);padding:.6em .8em;width:400px;font:13px Helvetica,Arial,sans-serif;border-radius:4px}
#pop .pd{color:#555;margin:.3em 0 .5em;max-height:6em;overflow:auto;font-size:12px}
#pop label{display:block;margin:.3em 0}#pop input{width:100%;box-sizing:border-box;font:13px Helvetica,Arial,sans-serif;padding:.25em}
#pop .pb,#drawer .pb{margin-top:.5em}
#drawer{position:fixed;right:12px;bottom:12px;z-index:9;background:#f6f6f6;border:1px solid #ccc;padding:.5em .8em;max-width:360px;max-height:45vh;overflow:auto;font:12px Helvetica,Arial,sans-serif;border-radius:4px;box-shadow:0 2px 10px rgba(0,0,0,.15)}
#drawer .qi{margin:.2em 0}#drawer .ok{color:#2a7}#drawer .warn{color:#c60}
#drawer .qh{cursor:pointer;user-select:none}#drawer .qt{display:inline-block;width:1em;color:#6a4fd8}#drawer.folded{max-height:none;overflow:visible;padding:.35em .8em}
#qcount{background:#6a4fd8;color:#fff;border-radius:9px;padding:0 .5em}
@media (max-width:700px){
  body{font-size:16px;margin:.5em auto;padding:0 12px}
  #toc{columns:1}
  pre{font-size:11px}
  .n{padding:.1em .2em}
  #pop{position:fixed;left:0!important;right:0;bottom:0;top:auto!important;width:auto;border-radius:10px 10px 0 0;box-shadow:0 -4px 14px rgba(0,0,0,.25);font-size:15px}
  #pop input,#pop button,#drawer button,button{font-size:15px;padding:.4em .7em}
  #drawer{left:0;right:0;bottom:0;max-width:none;max-height:35vh;border-radius:10px 10px 0 0;font-size:14px}
  #drawer:empty{display:none}
  #legend{font-size:13px}
}
.src{color:#2a9d8f}
body.focus .traced,body.focus .vetted,body.focus .deep,body.focus .unanchored,body.focus .rounding,body.focus .count,body.focus .cited{background:none;border-color:transparent;color:inherit;font-weight:inherit}
button{font:13px Helvetica,Arial,sans-serif}
"""

JS = r"""
function toggleFocus(){document.body.classList.toggle('focus');}

// ---- navigation (1.29.0): jump to the next number of a class, or list the flagged ones --
const FLAGGED = ['denied','untraced','stale','elsewhere','tie','xbad','xmean'];
function navScope(){ const s = [...document.querySelectorAll('section.chapter')].filter(x => x.style.display !== 'none'); return s.length ? s[0] : document; }
function marksOf(cls){ const sel = cls ? `span.n.${cls}` : FLAGGED.map(c => `span.n.${c}`).join(',');
  return [...navScope().querySelectorAll(sel)].filter(el => !el.closest('#legend,#flagged,#pop,#drawer')); }
let navLast = null, navKey = null;
function navMsg(t){ let m = document.getElementById('navmsg'); if (!m) { m = document.createElement('div'); m.id = 'navmsg'; document.body.appendChild(m); }
  m.textContent = t; m.classList.add('on'); clearTimeout(m._t); m._t = setTimeout(() => m.classList.remove('on'), 2500); }
function goTo(el){ el.scrollIntoView({block:'center'}); el.classList.add('flash'); setTimeout(() => el.classList.remove('flash'), 1600); navLast = el; }
function jump(cls, dir){
  const ms = marksOf(cls), label = cls || 'flagged';
  if (!ms.length) { navMsg(`no ${label} numbers in this chapter`); return; }
  // from the current number (the last jumped to OR clicked, 1.32.0), whatever class it was in
  let i = (navLast && document.body.contains(navLast)) ? ms.indexOf(navLast) : -1;
  if (i >= 0) i = (i + dir + ms.length) % ms.length;
  else { const y = (navLast && document.body.contains(navLast)) ? navLast.getBoundingClientRect().top + window.scrollY + (dir > 0 ? 1 : -1) : window.scrollY + 80; i = dir > 0 ? ms.findIndex(el => el.getBoundingClientRect().top + window.scrollY > y) : -1;
         if (dir < 0) ms.forEach((el, k) => { if (el.getBoundingClientRect().top + window.scrollY < y) i = k; });
         if (i < 0) i = dir > 0 ? 0 : ms.length - 1; }
  navKey = cls || ''; goTo(ms[i]); navMsg(`${label} ${i + 1} of ${ms.length}` + (cls ? '' : ' — n / p for next / previous'));
}
function listFlagged(){
  let pnl = document.getElementById('flagged');
  if (pnl) { pnl.remove(); return; }
  const ms = marksOf(null); pnl = document.createElement('div'); pnl.id = 'flagged';
  pnl.innerHTML = ms.length ? '' : '<div class=fr>nothing flagged in this chapter</div>';
  ms.forEach(el => { const a = document.createElement('a'); a.href = '#'; a.className = 'fr';
    const ctx = (typeof contextOf === 'function') ? contextOf(el) : '';
    a.innerHTML = `<span class='n ${el.dataset.v}'>${el.dataset.v}</span> <b></b> <span class=fs></span><div class=fc></div>`;
    a.querySelector('b').textContent = el.textContent; a.querySelector('.fs').textContent = '§' + (el.dataset.sec || '');
    a.querySelector('.fc').textContent = ctx ? '…' + ctx + '…' : '';
    a.onclick = e => { e.preventDefault(); e.stopPropagation(); navKey = ''; goTo(el); }; pnl.appendChild(a); });
  const lg = document.getElementById('legend'); lg.parentNode.insertBefore(pnl, lg.nextSibling);
}
document.addEventListener('click', e => { const lg = e.target.closest('#legend span.n'); if (lg) { e.preventDefault(); e.stopImmediatePropagation();
  const cls = [...lg.classList].find(c => c !== 'n'); jump(cls, 1); } }, true);
document.addEventListener('keydown', e => { if (e.target.closest('input,textarea') || e.ctrlKey || e.metaKey || e.altKey) return;
  if (e.key === 'n') jump(null, 1); else if (e.key === 'p') jump(null, -1); });
// the published PDFs: GitHub Pages when this page is hosted, the repo's own copy when
// it is served from scratch/proof/ or opened as a file (two levels up)
const PAGES_BASE = 'PAGES_BASE_PLACEHOLDER';
function pdfUrl(rel){ const local = (location.protocol === 'file:' || /^(127\.|localhost|192\.168\.|10\.)/.test(location.hostname)); return (local ? '../../' : PAGES_BASE) + rel; }
document.addEventListener('click', e => { const a = e.target.closest('a.pg'); if (a && a.dataset.pdf) { e.preventDefault(); window.open(pdfUrl(a.dataset.pdf), '_blank', 'noopener'); } });

// ---- corrections: click a number, say what it should be, queue it ---------
// Two transports. Served by tools/proof_serve.py the queue POSTs to /__correct and
// lands in scratch/proof/corrections.jsonl, which the next session reads. Opened
// as a file:// it lives in localStorage and the drawer's "copy for chat" button
// gives you a block to paste. Either way nothing is processed until you say so.
const DOC = document.title.replace(/ — proof copy$/, '');
const KEY = 'proof_queue_' + DOC;
let served = false, dbq = null;   // dbq: the artifact's own store, when this page is a claude.ai artifact
function docOf(el){ const sec = el.closest('section.chapter'); return sec ? sec.dataset.doc : DOC; }
function sectionOf(el){ return el.dataset.sec || ''; }
function contextOf(span){ const p = span.closest('p,pre'); if(!p) return ''; const r = document.createRange(); r.setStart(p, 0); r.setEndBefore(span); const i = r.toString().replace(/^p\.[\d?]+/, '').length; const t = p.textContent.replace(/^p\.[\d?]+/, ''); return t.slice(Math.max(0,i-80), i+span.textContent.length+80).replace(/\s+/g,' '); }
function load(){ try { return JSON.parse(localStorage.getItem(KEY) || '[]'); } catch(e){ return []; } }
function save(q){ try { localStorage.setItem(KEY, JSON.stringify(q)); } catch(e){} }
function badge(){ const q = load(); const b = document.getElementById('qcount'); if (b) b.textContent = q.length; q.forEach(it => { const el = document.getElementById(it.id); if (el) el.classList.add('queued'); }); }
async function post(item){ try { const r = await fetch('/__correct', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(item)}); return r.ok; } catch(e){ return false; } }
function openPop(span){
  closePop(); navLast = span;   // the clicked number is the current position (1.32.0)
  const pop = document.createElement('div'); pop.id = 'pop';
  const v = span.textContent, det = span.title;
  pop.innerHTML = `<div class=pt><b>${v}</b> <span class='n ${span.dataset.v}'>${span.dataset.v}</span></div>
    <div class=pd>${det.replace(/</g,'&lt;')}</div>
    ${span.dataset.pdf ? `<div class=pl><a href="${pdfUrl(span.dataset.pdf)}" target=_blank rel=noopener>open the PDF at this page ↗</a></div>` : ''}
    <label>should read <input id=sug placeholder='value, or leave blank if only a note'></label>
    <label>note <input id=note placeholder='why / where it comes from'></label>
    <div class=pb><button id=qb>queue</button> <button id=qn title='queue, then go to the next ${span.dataset.v} number (Shift+Enter)'>queue &amp; next ${span.dataset.v}</button> <button id=nx title='skip to the next ${span.dataset.v} number'>next ${span.dataset.v} →</button> <button onclick='closePop()'>cancel</button></div>`;
  document.body.appendChild(pop);
  const r = span.getBoundingClientRect();
  pop.style.top = (window.scrollY + r.bottom + 6) + 'px'; pop.style.left = Math.min(window.scrollX + r.left, window.innerWidth - 420) + 'px';
  document.getElementById('sug').focus();
  const cls = span.dataset.v || null;   // the verdict IS the class (span.n.<verdict>)
  const next = () => { closePop(); navLast = span; jump(cls, 1); if (navLast && navLast !== span) openPop(navLast); };
  const submit = async (andNext) => {
    const item = { id: span.id, doc: docOf(span), section: sectionOf(span), value: v, verdict: span.dataset.v,
                   detail: det, context: contextOf(span), suggested: document.getElementById('sug').value.trim(),
                   note: document.getElementById('note').value.trim(), ts: new Date().toISOString() };
    if (!item.suggested && !item.note) { if (andNext) next(); return; }
    item.done = false;
    const q = load(); q.push(item); save(q);
    if (served) await post(item);
    else if (dbq) { try { const ref = await dbq.add(item); item.dbid = ref.id; const q2 = load(); const k = q2.findIndex(x => x.id === item.id && x.ts === item.ts); if (k >= 0) { q2[k].dbid = ref.id; save(q2); } } catch(e) { console.log('db add failed', e); } }
    closePop(); badge(); drawer();
    if (andNext) next();
  };
  document.getElementById('qb').onclick = () => submit(false);
  document.getElementById('qn').onclick = () => submit(true);
  document.getElementById('nx').onclick = next;
  pop.addEventListener('keydown', e => { if (e.key === 'Enter') submit(e.shiftKey); if (e.key === 'Escape') closePop(); });
}
function closePop(){ const p = document.getElementById('pop'); if (p) p.remove(); }
// the drawer folds to its header line (Martin, 2026-09-29: "it obscures the text as more
// items are added"); the fold is remembered per browser
function folded(){ try { return localStorage.getItem('proof_drawer_folded') === '1'; } catch(e){ return false; } }
function toggleDrawer(){ try { localStorage.setItem('proof_drawer_folded', folded() ? '0' : '1'); } catch(e){} drawer(); }
function drawer(){
  const q = load(); const d = document.getElementById('drawer'); const f = folded();
  d.classList.toggle('folded', f);
  d.innerHTML = `<div class=qh onclick='toggleDrawer()' title='${f ? 'show' : 'hide'} the queue'><span class=qt>${f ? '▸' : '▾'}</span> <b>${q.length} queued</b> ${served ? '<span class=ok>· saved to scratch/proof/corrections.jsonl</span>' : dbq ? '<span class=ok>· saved in this artifact — Claude reads it next session</span>' : '<span class=warn>· held in this browser only — copy for chat</span>'}</div>` +
    (f ? '' : `<div class=qb>` +
    q.map((it,i) => `<div class=qi><a href='#${it.id}'>${it.value}</a> → <b>${it.suggested || '(note)'}</b> <small>${it.section.slice(0,40)}</small> <button onclick='drop(${i})'>×</button></div>`).join('') +
    `<div class=pb><button onclick='copyQ()'>copy for chat</button> <button onclick='clearQ()'>clear</button></div></div>`);
}
function drop(i){ const q = load(); const it = q.splice(i,1)[0]; save(q); const el = document.getElementById(it.id); if (el) el.classList.remove('queued'); badge(); drawer(); }
function clearQ(){ if (!confirm('Clear the queue held in this browser? (the server copy, if any, is kept)')) return; load().forEach(it => { const el = document.getElementById(it.id); if (el) el.classList.remove('queued'); }); save([]); badge(); drawer(); }
function copyQ(){ const q = load(); const txt = 'PROOF CORRECTIONS\n' + q.map(it => `- [${it.doc} §${it.section}] "${it.value}" → ${it.suggested || '(no value)'}${it.note ? ' — ' + it.note : ''}\n    context: …${it.context}…`).join('\n');
  navigator.clipboard.writeText(txt).then(async () => {
    // copying IS the hand-over (Martin, 2026-09-21: "the queue is still visible … even
    // though I have passed it to you"): each copied item is marked handed in the store
    // and leaves this browser's list; the session reads handed-but-not-done items.
    let handed = 0;
    if (dbq) { for (const it of q) { if (it.dbid) { try { await dbq.doc(it.dbid).update({ handed: new Date().toISOString() }); handed++; } catch(e) { console.log('hand-over failed', e); } } } }
    retire(q); badge(); drawer();
    alert('Copied ' + q.length + ' item(s) — paste into the chat.' + (dbq ? ' Handed over and cleared from this page (' + handed + ' recorded in the store).' : ''));
  }); }
document.addEventListener('click', e => { const sp = e.target.closest('span.n'); if (sp) { e.preventDefault(); openPop(sp); } else if (!e.target.closest('#pop')) closePop(); });
function merge(items){ const q = load(); const ids = new Set(q.map(x => x.id + '@' + x.ts)); items.forEach(it => { if (!it.done && !ids.has(it.id + '@' + it.ts)) q.push(it); }); save(q); }
// the store is the truth about what has been PROCESSED: an item a session marked
// done there leaves this browser's queue too (Martin, 2026-09-20: "the page
// doesn't clear my previous flags")
function retire(doneItems){ const gone = new Set(doneItems.map(x => x.id + '@' + x.ts)); const q = load().filter(it => !gone.has(it.id + '@' + it.ts)); load().forEach(it => { if (gone.has(it.id + '@' + it.ts)) { const el = document.getElementById(it.id); if (el) el.classList.remove('queued'); } }); save(q); }
window.addEventListener('load', async () => {
  if (location.protocol !== 'file:') {
    try { const r = await fetch('/__queue?doc=' + encodeURIComponent(DOC)); if (r.ok) { served = true; const items = await r.json(); retire(items.filter(it => it.done)); merge(items); } } catch(e) {}
  }
  badge(); drawer();
  // a claude.ai artifact: the queue lives in the artifact's own store
  try {
    if (!served && window.claude && typeof claude.use === 'function') {
      const db = await claude.use('db');
      if (db) {
        dbq = db.collection('corrections');
        const all = (await dbq.limit(1000).get()).docs.map(d => Object.assign({ dbid: d.id }, d.data()));
        // the store is the truth: whatever it no longer holds as open — marked done,
        // or deleted when a session cleared the queue — leaves this browser too
        const open = new Set(all.filter(it => !it.done && !it.handed).map(it => it.id + '@' + it.ts));
        retire(load().filter(it => !open.has(it.id + '@' + it.ts)));
        merge(all.filter(it => !it.done && !it.handed));
        badge(); drawer();
      }
    }
  } catch(e) { console.log('no artifact db', e); }
});
"""

LEGEND = [("traced", "traced"), ("deep", "in a source CSV, unregistered"),
          ("elsewhere", "only OUTSIDE the section's sources"),
          ("rounding", "rounding (±1 last digit)"), ("stale", "stale"),
          ("untraced", "untraced"), ("count", "count"), ("cited", "literature value (the clause cites a source)"),
          ("tie", "NEAR TIE — two candidates within half a point; read the sentence"),
          ("denied", "DENIED by the reading pass — the sentence does not quote the attributed quantity"),
          ("vetted", "vetted — Martin read this occurrence; holds until the number or its sentence changes"),
          ("xref", "cross-reference resolves"), ("xmean", "cross-reference points at the WRONG thing"),
          ("xbad", "cross-reference does not resolve")]


def paint(text: str, marks, secs, title: str, only_section: str | None, scope_map=None):
    """The mirror as HTML with the marks inserted."""
    # marks per line
    line_starts = [0]
    for m in re.finditer("\n", text):
        line_starts.append(m.end())
    import bisect
    by_line = defaultdict(list)
    for s, e, v, d in marks:
        ln = bisect.bisect_right(line_starts, s) - 1
        by_line[ln].append((s - line_starts[ln], e - line_starts[ln], v, d))
    sec_of_line = {}
    cur = ("", "(front matter)")
    for i in range(len(line_starts)):
        for ln, num, h in secs:
            if ln == i:
                cur = (num, h)
        sec_of_line[i] = cur
    # per-section counts
    counts = defaultdict(lambda: defaultdict(int))
    for ln, ms in by_line.items():
        for _, _, v, _ in ms:
            counts[sec_of_line[ln]][v] += 1
    lines = text.split("\n")
    body = []
    in_pre = False
    for i, line in enumerate(lines):
        sec = sec_of_line[i]
        if only_section and not (sec[0] == only_section or sec[0].startswith(only_section + ".")):
            continue
        if line.lstrip().startswith("<!--"):
            continue
        hm = _HEAD.match(line)
        if hm:
            if in_pre:
                body.append("</pre>"); in_pre = False
            lvl = len(hm.group(1))
            num, h = sec
            c = counts[sec]
            bar = " · ".join(f"<span class='{k}'>{c[k]} {LEGEND_NAME[k]}</span>"
                             for k in ("denied", "untraced", "stale", "elsewhere", "tie", "rounding", "traced", "vetted", "deep", "unanchored", "count", "cited") if c[k])
            body.append(f"<h{lvl} id='s{num or i}'>{html.escape((num + ' ') if num else '')}{html.escape(h)}</h{lvl}>")
            sc, how = (scope_map or {}).get(sec, (set(), ""))
            srcs = ", ".join(sorted(pathlib.Path(x).name for x in sc)[:8]) + (" …" if len(sc) > 8 else "")
            src_line = (f"sources ({'proof_scope.csv' if how == 'file' else 'declared'}): {html.escape(srcs)}"
                        if sc else "sources: none declared — checked against everything")
            body.append(f"<div class=secbar>{bar or 'no numbers'}<br><span class=src>{src_line}</span></div>")
            continue
        pg = page_of_line(_DOC_STEM[0], line)
        href = pdf_href(_DOC_STEM[0], pg)
        painted = paint_line(line, by_line.get(i, []), f"{sec[0]} {sec[1]}".strip(), href)
        if href:
            painted = f"<a class=pg data-pdf='{html.escape(href, quote=True)}' href='#' title='this paragraph is on page {pg} of the published PDF'>p.{pg}</a>" + painted
        elif line.strip() and _page_index().get(_DOC_STEM[0]) and len(_para_fp(line)) >= 24 \
                and not line.startswith(("|", "  ", "!", "-", ">")) and not _LIST_MARKER.match(line) \
                and len(_WORD.findall(line.lower())) >= 12:
            # p.? only for a prose paragraph the PDF SHOULD contain: a list item, a one-line
            # sub-heading or a display equation is laid out differently by pdftotext and its
            # miss says nothing about the PDF's age
            painted = "<a class='pg pgno' href='#' title='this paragraph is not in the published PDF as built — the PDF is behind the text here'>p.?</a>" + painted
        is_table = line.startswith(("|", "+--", "  ---", "  ==")) or re.match(r"^\s{2,}\S.*\s{3,}\S", line)
        if is_table:
            if not in_pre:
                body.append("<pre>"); in_pre = True
            body.append(painted)
        else:
            if in_pre:
                body.append("</pre>"); in_pre = False
            if line.strip():
                body.append(f"<p>{painted}</p>")
    if in_pre:
        body.append("</pre>")
    tot = defaultdict(int)
    for c in counts.values():
        for k, n in c.items():
            tot[k] += n
    toc = []
    for ln, num, h in secs:
        c = counts[(num, h)]
        flag = (f" <span class=red>{c['untraced']} red</span>" if c["untraced"] else "") + \
               (f" <span class=amb>{c['stale'] + c['elsewhere']} amber</span>" if c["stale"] or c["elsewhere"] else "")
        toc.append(f"<div><a href='#s{num or ln}'>{html.escape(num)} {html.escape(h)}</a>"
                   f"<span class=c> ({sum(c.values())})</span>{flag}</div>")
    legend = " ".join(f"<span class='n {k}'>{LEGEND_NAME[k]}</span>" for k, _ in LEGEND)
    head = (f"<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width, initial-scale=1'>"
            f"<title>{html.escape(title)} — proof copy</title>"
            f"<style>{CSS}</style><script>{JS.replace('PAGES_BASE_PLACEHOLDER', PAGES_BASE)}</script><body>"
            f"<h1>{html.escape(title)} — proof copy</h1>"
            f"<div id=legend>{legend}<br>"
            f"<b>{tot['denied']} denied by the reading pass</b>, <b>{tot['untraced']} untraced</b>, <b>{tot['stale']} stale</b>, <b>{tot['elsewhere']} elsewhere</b>, <b>{tot['tie']} near-ties</b>, {tot['rounding']} rounding, "
            f"{tot['traced']} traced, {tot['vetted']} vetted, {tot['deep']} in an unregistered CSV, {tot['unanchored']} unanchored, {tot['count']} counts, {tot['cited']} literature. "
            f"Hover a number for what it was matched to. "
            f"<button onclick='toggleFocus()'>show only red / amber</button> "
            f"<button onclick='listFlagged()'>list flagged</button> "
            f"<span>click a colour above to jump to the next one; n / p step through the flagged numbers</span><br>"
            f"<span>click a number to queue a correction — <span id=qcount>0</span> queued</span><br>"
            f"<small>Generated by tools/proof_copy.py {__version__} from the committed mirror. "
            f"Green = a committed value with its anchor sits here, not a proof the sentence means that value.</small></div>"
            f"<div id=toc>{''.join(toc)}</div>")
    return (head + f"<section class=chapter data-doc='{html.escape(title)}'>" + "\n".join(body)
            + "</section><div id=drawer></div></body>"), counts


LEGEND_NAME = {"traced": "traced", "deep": "unregistered", "elsewhere": "ELSEWHERE", "unanchored": "unanchored", "rounding": "rounding",
               "stale": "STALE", "untraced": "UNTRACED", "count": "count", "cited": "cited", "tie": "NEAR-TIE", "denied": "DENIED", "vetted": "vetted",
               "xref": "xref", "xmean": "XREF-MEANING", "xbad": "XREF-BAD"}


_SPAN_SEQ = [0]
_DOC_STEM = [""]


_PDF_TAG = re.compile(r" @@pdf=([^@]*)@@")


def paint_line(line: str, ms, sec: str = "", pdf: str = "") -> str:
    out, pos = [], 0
    for s, e, v, d in sorted(ms):
        out.append(html.escape(line[pos:s]))
        _SPAN_SEQ[0] += 1
        tm = _PDF_TAG.search(d)
        own = tm.group(1) if tm else pdf                  # a reference opens its target's page; a number its own
        d = _PDF_TAG.sub("", d)
        out.append(f"<span class='n {v}' id='n_{_DOC_STEM[0]}_{_SPAN_SEQ[0]}' data-v='{v}' data-sec='{html.escape(sec, quote=True)}' "
                   + (f"data-pdf='{html.escape(own, quote=True)}' " if own else "")
                   + f"title='{html.escape(v + ': ' + d, quote=True)}'>"
                   f"{html.escape(line[s:e])}</span>")
        pos = e
    out.append(html.escape(line[pos:]))
    s = "".join(out)
    # light markdown: bold and the pandoc anchor junk
    s = re.sub(r"\[\]\{#[^}]*\}", "", s)
    s = re.sub(r"\\([^\\])", r"\1", s)               # pandoc's \' \~ \_ \< escapes
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"!\[[^\]]*\]\([^)]*\)\{[^}]*\}", "<i>[figure]</i>", s)
    s = re.sub(r"!\[[^\]]*\]\([^)]*\)", "<i>[figure]</i>", s)
    return s


# ---------------------------------------------------------------------------
# --refresh: the bundle kept current by the HQ daily pass (hq_snapshot 1.2.0, J-12; it was check_all
# until 1.41.0); --published: the artifact stamp


def _chapter_inputs_hash(stem: str) -> str:
    """What a chapter's proof depends on: its mirror, the citation index, the reading
    verdicts and the pipeline run log (which changes whenever a value could have)."""
    h = hashlib.sha256()
    mirror = resolve_doc(stem)
    rel = str(mirror.relative_to(REPO)).encode()
    for p in (mirror, READING_VERDICTS, REPO / "outputs" / "pipeline_run_log.json", pathlib.Path(__file__)):
        if p.exists():
            h.update(p.read_bytes())
    # the citation index: only this document's rows, so a row added for one chapter
    # does not regenerate the other eleven (a full pass is ~2.5 min)
    ci = REPO / cc.CITATION_INDEX
    if ci.exists():
        for line in ci.read_bytes().splitlines():
            if rel in line:
                h.update(line)
    return h.hexdigest()[:16]


def _load_state() -> dict:
    if BUNDLE_STATE.exists():
        try:
            return json.loads(BUNDLE_STATE.read_text(encoding="utf8"))
        except json.JSONDecodeError:
            pass
    return {"chapters": {}, "bundle_sha256": None, "published_sha256": None, "published_version": None, "published_at": None}


def _save_state(st: dict) -> None:
    BUNDLE_STATE.write_text(json.dumps(st, indent=1, sort_keys=True) + "\n", encoding="utf8")


def _state_text(st: dict) -> str:
    """The exact bytes _save_state would write, so refresh() can tell whether the
    state actually moved before dirtying a tracked file (T-136)."""
    return json.dumps(st, indent=1, sort_keys=True) + "\n"


def _iso_now() -> str:
    return __import__("datetime").datetime.now().isoformat(timespec="seconds")


def _tasks_section(tasks_from: str | None = None) -> str:
    """The register as a tab: task_lint --open verbatim (or the output the HQ pass has
    just captured, via --tasks-from, so the checks are not run twice), then the
    open rows' notes. NOT part of _bundle_hash (1.38.0): it is a snapshot that ships
    with each republish, never a reason for one."""
    if tasks_from and pathlib.Path(tasks_from).exists():
        out = pathlib.Path(tasks_from).read_text(encoding="utf8", errors="replace")
    else:
        try:
            out = subprocess.run([sys.executable, str(REPO / "tools" / "task_lint.py"), "--open"],
                                 capture_output=True, text=True, timeout=600, cwd=REPO).stdout
        except (subprocess.SubprocessError, OSError) as e:
            out = f"task_lint could not run: {e}"
    rows = []
    reg = REPO / "tools" / "task_register.csv"
    if reg.exists():
        with reg.open(newline="", encoding="utf8") as fh:
            for r in csv.DictReader(fh):
                if r["id"] in out:
                    rows.append(f"<p><b>{html.escape(r['id'])}</b> {html.escape(r['title'])}<br><small>opened {html.escape(r['opened'])} · "
                                f"{html.escape(r['note'][-600:])}</small></p>")
    return ("<section class=chapter data-doc='tasks'><h2>Task register — what is outstanding</h2>"
            "<p class=secbar>tools/task_lint.py --open at the time this page was last republished; a task has no stored status, "
            "its check command decides. A change here alone does not republish the page: the HQ page is the live view.</p><pre>" + html.escape(out) + "</pre>" + "".join(rows) + "</section>")


QUEUE_LABEL = {"unresolved": "no trusted binding", "doubt": "reader doubts it", "literature": "literature / config value",
               "reader-literal": "reader says: not a pipeline value", "sample": "random check (10%)", "check": "check"}


def _bindings_sections() -> list[str]:
    """1.35.0 (spec NRG_spec_report_fields_2026-10-09): one 'Bindings' chapter per document with a
    register in tools/field_bindings/, listing the rows in Martin's queue. Each row shows the number in
    its sentence, the binding (or the reader's suggestion), the reader's verdict, and buttons that write
    Martin's answer to the artifact store collection `bindings` (doc id = the row's rid)."""
    out = []
    for f in sorted((REPO / "tools" / "field_bindings").glob("*.csv")):
        doc = f.stem
        rows = [r for r in csv.DictReader(open(f, encoding="utf8")) if r.get("queue")]   # 1.35.2: binding files without a queue column (the 2026-10-10 emit-first files) carry no review items
        order = {"unresolved": 0, "doubt": 1, "reader-literal": 2, "literature": 3, "sample": 4, "check": 5}
        rows.sort(key=lambda r: (order.get(r["queue"], 9), r["section"]))
        items = []
        for r in rows:
            sent, num = r["sentence"], r["number"]
            i = sent.lower().find(num.lower())
            ctx = (html.escape(sent[max(0, i - 160):i]) + f"<b class=bnum>{html.escape(num)}</b>" + html.escape(sent[i + len(num):i + len(num) + 160])) if i >= 0 else html.escape(sent[:320])
            if r["key"]:
                bound = (f"bound to <code>{html.escape(r['key'])}</code> = {html.escape(str(r['value'])[:14])} "
                         f"<span class=bfile>[{html.escape(pathlib.Path(r['source_csv']).name)}]</span>"
                         + (" <i>(the reader's correction, verified: it reproduces the printed text)</i>" if r["status"] == "rebind" else ""))
            else:
                bound = "<i>no binding the tools trust</i>"
            rd = (f"<b>{html.escape(r['reader'] or '—')}</b> {html.escape(r['reader_reason'])}"
                  + (f" — suggests <code>{html.escape(r['reader_better'])}</code>" if r["reader_better"] else ""))
            pv = ""
            if r.get("prov_source"):
                pv = (f"<div class=br>history: <b>{html.escape(r.get('prov_action', ''))}</b> "
                      f"<code>{html.escape(r['prov_source'][:160])}</code> ({html.escape(r.get('prov_confidence', ''))} confidence"
                      + (f"; {html.escape(r['prov_verify'])}" if r.get("prov_verify") else "") + f") — {html.escape(r.get('prov_evidence', '')[:240])}</div>")
            items.append(
                f"<div class=bq data-rid='{html.escape(r['rid'])}' data-doc='{doc}'>"
                f"<div class=bh><span class=btag>{html.escape(QUEUE_LABEL.get(r['queue'], r['queue']))}</span> "
                f"<b>{html.escape(num)}</b> · §{html.escape(r['section'].split(' ')[0])} <span class=bstate></span></div>"
                f"<div class=bs>…{ctx}…</div><div class=bb>{bound}</div><div class=br>reader: {rd}</div>{pv}"
                f"<div class=bc><button class=bbtn data-v=ok>✓ binding is right</button> <button class=bbtn data-v=wrong>✗ binding is wrong</button> "
                f"<input class=bnote placeholder='note or better source (optional)'> <button class=bbtn data-v=note>save note</button></div></div>")
        out.append(f"<section class=chapter data-doc='bindings_{doc}'><h2>Bindings — {html.escape(BUNDLE_LABEL.get(doc, doc))}</h2>"
                   f"<p class=secbar>{len(rows)} numbers for you to check before they become fields (spec 2026-10-09). "
                   f"You are judging the <b>binding shown</b> (“bound to …”), not the reader: ✓ = that value is what the sentence means; ✗ = it is not — add the right source in the note if you know it. Where the reader already says “wrong”, agreeing with the reader means ✗. "
                   f"Answers save to this page's store. <span id=bcount_{doc}></span> "
                   f"<label><input type=checkbox class=bhide data-doc='{doc}'> hide answered</label></p>"
                   + "".join(items) + "</section>")
    return out


def _bundle_hash(st: dict, stems: list[str], bindings: list[str]) -> str:
    """1.38.0 (J-12): the bundle's identity is what it is BUILT FROM - each included chapter's input
    hash (which already covers its mirror, the citation index rows, the reading verdicts, the
    pipeline run log and this file) and the Bindings tabs' HTML (deterministic from
    tools/field_bindings/*.csv). Never the page's bytes: those embed the tasks tab, which moves
    whenever any task's check does, so a byte hash could never stay put for an unchanged bundle."""
    h = hashlib.sha256()
    h.update(json.dumps({"chapters": [[s, st["chapters"].get(s)] for s in stems]}, sort_keys=True).encode())
    for b in bindings:
        h.update(b"\x00" + b.encode("utf8"))
    return h.hexdigest()[:16]


def refresh(a) -> int:
    st = _load_state()
    _as_loaded = _state_text(st)            # T-136: write only if this moves
    BUNDLE_DIR.mkdir(parents=True, exist_ok=True)
    stale = [s for s in BUNDLE_ORDER if st["chapters"].get(s) != _chapter_inputs_hash(s) or not (BUNDLE_DIR / f"{s}.html").exists()]
    if stale:
        values = cc.collect_values()
        look = build_index(values, deep=not a.no_deep)
        for s in stale:
            one(s, values, look, BUNDLE_DIR, a)
            st["chapters"][s] = _chapter_inputs_hash(s)
            if a.quiet:
                print(f"  regenerated {s}")
    stems = [s for s in BUNDLE_ORDER if (BUNDLE_DIR / f"{s}.html").exists()]
    bindings = _bindings_sections()
    b = write_bundle(BUNDLE_DIR, stems, extra_sections=[_tasks_section(a.tasks_from)] + bindings)
    _sha = _bundle_hash(st, stems, bindings)   # 1.38.0: content, not bytes (J-12)
    if st.get("bundle_sha256") != _sha:
        st["bundle_sha256"] = _sha
        st["bundle_at"] = _iso_now()        # the build time of THIS bundle, not of this run
    if _state_text(st) != _as_loaded:       # T-136: an unchanged bundle leaves the file alone
        _save_state(st)
    current = st["published_sha256"] == st["bundle_sha256"]
    print(f"  proof bundle: {len(stale)} chapter(s) regenerated, {len(stems)} in the bundle ({b.stat().st_size // 1024} KB)")
    print(f"  {'OK   ' if current else 'STALE'}  proof artifact {'is the current bundle' if current else 'is behind the bundle — a session republishes scratch/proof_bundle/NRG_proof_shell.html with proof_chapters.json to the claude.ai artifact and runs proof_copy.py --published <version>'}"
          + (f" (published {st['published_version']} at {st['published_at']})" if st.get("published_version") else ""))
    return 0


def stamp_published(version: str) -> int:
    st = _load_state()
    b = BUNDLE_DIR / "NRG_proof.html"
    if not b.exists():
        print("no bundle to stamp — run --refresh first"); return 1
    # 1.38.0 (J-12): stamp the CONTENT hash, the one refresh() compares against. Refuse when the
    # chapters on disk are not the ones the state describes (a refresh interrupted, or a bundle
    # built by hand): stamping then would certify a page nobody can reproduce.
    stems = [s for s in BUNDLE_ORDER if (BUNDLE_DIR / f"{s}.html").exists()]
    stale = [s for s in stems if st["chapters"].get(s) != _chapter_inputs_hash(s)]
    sha = _bundle_hash(st, stems, _bindings_sections())
    if stale or sha != st.get("bundle_sha256"):
        print(f"  REFUSED: the bundle on disk is not the one tools/proof_bundle_state.json describes"
              f" ({len(stale)} chapter(s) behind their inputs) — run --refresh, republish, then stamp")
        return 1
    st["published_sha256"] = sha
    st["published_version"] = version
    st["published_at"] = _iso_now()
    _save_state(st)
    print(f"  stamped: bundle {st['published_sha256']} published as artifact version {version}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("doc", nargs="*", help="report9, Paper1, Newborough_Methods_Supplement, or a path; several at once")
    ap.add_argument("--refresh", action="store_true",
                    help="regenerate only the stale report chapters into scratch/proof_bundle/, rebuild the bundle, report the artifact state")
    ap.add_argument("--published", metavar="VERSION", help="stamp tools/proof_bundle_state.json: the current bundle was published as this artifact version")
    ap.add_argument("--quiet", action="store_true", help="--refresh: one line per chapter regenerated and the verdict only")
    ap.add_argument("--tasks-from", metavar="FILE", help="--refresh: task_lint --open output already captured (the HQ pass passes its own)")
    ap.add_argument("--section", help="paint one section only, e.g. 4.2")
    ap.add_argument("--list", action="store_true", help="print the red/amber/orange list")
    ap.add_argument("--out", help="output directory (default scratch/proof)")
    ap.add_argument("--no-deep", action="store_true", help="registered values only; ~5 s faster")
    ap.add_argument("--bundle", action="store_true",
                    help="also write NRG_proof.html: every chapter generated so far in one page, for publishing")
    ap.add_argument("--queue", metavar="OUT.json",
                    help="export the emit work list: every denied/stale/unsure verdict whose detail carries a "
                         "computed value, parsed into fields with a kind guess (J-11)")
    ap.add_argument("--schema", choices=("september", "full"), default="full",
                    help="--queue: 'september' emits exactly the eight fields of the hand-built scratch/t96 "
                         "lists (the schema recorded in NRG_spec_T96_emits_2026-09-29.md); 'full' adds the "
                         "queue fields")
    ap.add_argument("--include-retired", action="store_true",
                    help="--queue: include the betters retired on 2026-10-06 (T-96), reading the original after 'Was:'")
    ap.add_argument("--include-missing", action="store_true",
                    help="--queue: keep items whose sentence is no longer in the mirror (no section, number or sentence)")
    ap.add_argument("--bind", metavar="IN.json",
                    help="write the verdict row for every queued item whose row is now committed; refuse and list the rest (J-11)")
    ap.add_argument("--dry-run", action="store_true", help="--bind: report, write nothing")
    ap.add_argument("--selftest", action="store_true",
                    help="prove the derivation class and --bind's refusals come out both ways")
    a = ap.parse_args()
    if a.selftest:
        return selftest_queue()
    if a.published:
        return stamp_published(a.published)
    if a.queue:
        return queue(a)
    if a.bind:
        return bind(a)
    if a.refresh:
        return refresh(a)
    if not a.doc:
        ap.error("doc is required unless --refresh, --published, --queue, --bind or --selftest")
    values = cc.collect_values()
    look = build_index(values, deep=not a.no_deep)
    out_dir = pathlib.Path(a.out).resolve() if a.out else OUT_DIR   # relative --out crashed write_index's relative_to
    out_dir.mkdir(parents=True, exist_ok=True)
    for name in a.doc:
        one(name, values, look, out_dir, a)
    write_index(out_dir)
    if a.bundle:
        order = BUNDLE_ORDER
        stems = [st for st in order if (out_dir / f"{st}.html").exists()] + \
                sorted(p.stem for p in out_dir.glob("*.html") if p.stem not in order and p.stem not in ("index", "NRG_proof"))
        b = write_bundle(out_dir, stems)
        print(f"  bundle {b.relative_to(REPO)} ({b.stat().st_size // 1024} KB, {len(stems)} chapters)")
    return 0


# ---------------------------------------------------------------------------
# the written record: where a red number has been discussed before
# ---------------------------------------------------------------------------
# Martin, 2026-09-20: "you are going to have to grep the project chats and
# changelogs and decisions to pin down all the numbers". A number no CSV carries
# usually has a history — the changelog that introduced it, the decision that set
# it, the script whose comment or literal holds it. That history is indexed once
# and attached to every red number's tooltip and work-list row, so the reader
# sees where it came from before deciding what should emit it.
HISTORY_GLOBS = ("working/changelogs/*.md", "working/updates/*.md", "working/DECISION_LOG.md",
                 "working/WORK_REGISTER.md", "working/PROJECT_DIARY.md", "notes/**/*.md",
                 "DECISIONS_PUBLIC.md", "CLAUDE.md", "src/*.py", "src/utils/*.py",
                 "docs/report/text/Newborough_Methods_Supplement.md", "docs/papers/paper_1/text/PAPER1_SI_methods.md")
# Martin, 2026-09-20: "using the methods supplement would also resolve the origins of some
# of the numbers". The Supplement documents each script's method and declares its
# sources, so a sentence of it that quotes the same number and names a file or a
# script is the number's provenance, and is shown first.
HISTORY_MAX = 3
_HIST: dict[str, list] | None = None
_HIST_NUM = re.compile(r"(?<![\w.\-])\d[\d,]*\.\d+|(?<![\w.\-])\d{3,}(?![\w.])")


def _history_index() -> dict:
    """rendering -> [(file, snippet)] over the written record, built once."""
    global _HIST
    if _HIST is not None:
        return _HIST
    idx: dict[str, list] = defaultdict(list)
    for g in HISTORY_GLOBS:
        for p in sorted(REPO.glob(g)):
            if not p.is_file() or p.stat().st_size > 2_000_000:
                continue
            try:
                txt = p.read_text(encoding="utf8", errors="ignore")
            except OSError:
                continue
            rel = str(p.relative_to(REPO))
            seen = set()
            for m in _HIST_NUM.finditer(txt):
                key = m.group().replace(",", "")
                if key in seen or _YEAR.match(key) or len(key.replace(".", "")) < 3:
                    continue
                seen.add(key)
                snip = " ".join(txt[max(0, m.start() - 70):m.end() + 50].split())
                if "Methods_Supplement" in rel or "SI_methods" in rel:
                    # the Supplement's sentence, and the source it declares or the script it names
                    a = max(txt.rfind(". ", 0, m.start()), txt.rfind("\n", 0, m.start())) + 1
                    b = txt.find(". ", m.end()); b = len(txt) if b < 0 else b + 1
                    sent = txt[a:b]
                    src = _SRC_RE.search(txt[a:min(len(txt), b + 400)]) or _SRC_RE.search(txt[max(0, a - 1500):b])
                    scr = _SCRIPT_RE.search(sent)
                    where = (f" → {src.group(1).strip()}" if src else "") + (f" [Script {scr.group(1)}]" if scr else "")
                    snip = " ".join(sent.split())[:160] + where
                idx[key].append((rel, snip))
    _HIST = idx
    return idx


# 1.39.0 (T-82, Martin answer D 2026-12-08): the lookup reads the NUMBER-FIELD REGISTER, not the
# hand-written NUMBER_LEDGER.md (retired: it held numbers no script verified). Each row is a field
# the documents actually bind, with its real source CSV and key; the match is on the key's words.
LEDGER = REPO / "tools" / "number_fields.csv"
_LEDGER: list | None = None


def _ledger_rows() -> list:
    """(field, key, source_csv, words) from tools/number_fields.csv."""
    global _LEDGER
    if _LEDGER is not None:
        return _LEDGER
    rows = []
    if LEDGER.exists():
        with open(LEDGER, encoding="utf8", newline="") as fh:
            for r in csv.DictReader(fh):
                key, src = r.get("key", ""), r.get("source_csv", "")
                text = (key + " " + pathlib.Path(src).stem).replace("_", " ").lower()
                words = {w for w in _WORD.findall(text) if len(w) >= 5 and w not in cc._STOPWORDS}
                rows.append((r.get("field", ""), key, src, words))
    _LEDGER = rows
    return rows


def ledger_of(clause: str) -> str:
    """The number field whose quantity the sentence is talking about, if any: where the
    field register says this number LIVES (Martin: "don't we have a number and symbols
    ledger?"). Two shared content words or more; the best row only."""
    cw = {w for w in _WORD.findall(clause.lower()) if len(w) >= 5 and w not in cc._STOPWORDS}
    best = None
    for field, key, src, words in _ledger_rows():
        k = len(cw & words)
        if k >= 2 and (best is None or k > best[0]):
            best = (k, field, key, src)
    if not best:
        return ""
    k, field, key, src = best
    return f" ‖ field {{{field}}}: {key} — lives in {src}"


_MS_SCRIPT = re.compile(r"\[Script (\d{2}[a-z]?)\]")


def ms_scripts(value: str) -> set:
    """The scripts the Methods Supplement names in sentences quoting this number."""
    key = _norm_num(value).replace(",", "").lstrip("-")
    return {m.group(1) for f, snip in _history_index().get(key, [])
            if ("Methods_Supplement" in f or "SI_methods" in f) for m in _MS_SCRIPT.finditer(snip)}


def history_of(value: str, clause: str = "") -> str:
    key = _norm_num(value).replace(",", "").lstrip("-")
    hits = _history_index().get(key, [])
    if not hits:
        return ""
    # a snippet that shares the sentence's own words ("wet area", "study area") is
    # the number's history; one that merely contains the digits is a coincidence.
    # Changelogs and decisions before notes and scripts; the proof-copy changelog
    # itself last, since it quotes every red number it discusses
    cw = {w for w in _WORD.findall(clause.lower()) if len(w) >= 5 and w not in cc._STOPWORDS}
    order = {"docs/report/text/Newborough_Methods_Supplement.md": -1, "docs/papers/paper_1/text/PAPER1_SI_methods.md": -1,
             "working/changelogs": 0, "working/DECISION_LOG.md": 1, "working/updates": 2, "notes": 3}
    def rank(h):
        f, s = h
        shared = len(cw & {w for w in _WORD.findall(s.lower()) if len(w) >= 5})
        selfref = 1 if ("proof_copy" in f or "HANDOVER_NOTE" in f or "HANDOFF_" in f) else 0
        return (-shared, selfref, next((v for k, v in order.items() if f.startswith(k)), 5))
    hits = sorted(hits, key=rank)
    shown = hits[:HISTORY_MAX]
    more = f" (+{len(hits) - HISTORY_MAX} more)" if len(hits) > HISTORY_MAX else ""
    return " ‖ history: " + " | ".join(
        (f"Methods Supplement: {s}" if "Methods_Supplement" in f else f"Paper 1 SI: {s}" if "SI_methods" in f
         else f"{pathlib.Path(f).name}: …{s}…") for f, s in shown) + more


# ---------------------------------------------------------------------------
# the published PDF: which page each paragraph, figure, table and heading is on
# ---------------------------------------------------------------------------
PAGE_INDEX = REPO / "tools" / "pdf_page_index.csv"
PAGES_BASE = "https://newbroman.github.io/Newborough_Hydrology/"   # GitHub Pages serves the repo
_PAGES: dict | None = None


def _page_index() -> dict:
    """{doc: {"para": {fp24: page}, "heading": {...}, "figure": {...}, "table": {...},
    "pdf": rel, "built": iso}} from tools/pdf_page_index.csv (pdf_page_index.py)."""
    global _PAGES
    if _PAGES is not None:
        return _PAGES
    idx: dict = {}
    if PAGE_INDEX.exists():
        for r in csv.DictReader(PAGE_INDEX.open(encoding="utf8")):
            d = idx.setdefault(r["document"], {"para": {}, "heading": {}, "figure": {}, "table": {},
                                               "pdf": r["pdf"], "built": r["pdf_built"]})
            d[r["kind"]][r["key"]] = int(r["page"])
    _PAGES = idx
    return idx


def _para_fp(line: str) -> str:
    return _ppi.para_key(line)[:24]         # the index's own fingerprint, so the two cannot drift


def page_of_line(doc: str, line: str) -> int:
    d = _page_index().get(doc)
    return d["para"].get(_para_fp(line), 0) if d else 0


def page_of_target(kind: str, key: str) -> int:
    """A figure's or table's page in the report PDF; a section's page is its first
    paragraph's (the heading index carries the heading text, so look it up by number
    through section_map)."""
    rep = _page_index().get("report") or {}
    if kind in ("figure", "table"):
        return rep.get(kind, {}).get(str(key).rstrip("abcd"), 0)
    if kind == "section":
        row = _xref_tables()["sec"].get(key)
        if not row:
            return 0
        stem = pathlib.Path(row.get("document", "")).stem
        d = _page_index().get(stem) or {}
        return d.get("heading", {}).get(row.get("heading", ""), 0)
    return 0


def pdf_href(doc: str, page: int) -> str:
    d = _page_index().get(doc)
    return f"{d['pdf']}#page={page}" if d and page else ""


# ---------------------------------------------------------------------------
# cross-references: does "Figure 27" exist, and is it the figure the sentence means?
# ---------------------------------------------------------------------------
# Martin, 2026-09-20: "the other thing that needs adding to the proof reading tool
# is the cross references". Resolution comes from the maps the reference gates
# already keep (figure_map.csv from each caption's Source: marker, reference_index_
# table.csv, section_map.csv). Meaning is checked the way ref_audit and
# section_ref_audit do, on evidence the sentence itself carries: a script id or
# PNG named in the sentence must be the cited figure's own; a figure cited in the
# same sentence as a §/Section must live in that section (an ancestor agrees).
FIG_MAP = REPO / "tools" / "figure_map.csv"
TAB_MAP = REPO / "tools" / "reference_index_table.csv"
_XREF = re.compile(r"(?<![A-Za-z])(Figures?|Figs?\.?|Tables?|Sections?|§)\s?(\d+(?:\.\d+)*[a-d]?)"
                   r"((?:\s*(?:--|–|—|-|,|and|&)\s*\d+(?:\.\d+)*[a-d]?)*)")
_XREF_ITEM = re.compile(r"\d+(?:\.\d+)*[a-d]?")
_XREF_RANGE = re.compile(r"(\d+)([a-d]?)\s*(?:--|–|—|-)\s*(\d+)([a-d]?)")
_SCRIPT_MENTION = re.compile(r"(?i)\bscript\s+(\d{2}[a-z]?)\b|\b(\d{2}[a-z]?)_[a-z0-9_]+\.(?:py|png|jpg|csv)\b")
_XREF_SEP = re.compile(r"\s*(?:--|–|—|-|,|\band\b|&)\s*")
_XREF_TABLES: dict | None = None


def _xref_tables() -> dict:
    global _XREF_TABLES
    if _XREF_TABLES is not None:
        return _XREF_TABLES
    figs, tabs, secs = {}, {}, {}
    if FIG_MAP.exists():
        for r in csv.DictReader(FIG_MAP.open(encoding="utf8")):
            figs[r["number"].strip()] = r
    if TAB_MAP.exists():
        for r in csv.DictReader(TAB_MAP.open(encoding="utf8")):
            tabs[r["number"].strip()] = r
    if SECTION_MAP.exists():
        for r in csv.DictReader(SECTION_MAP.open(encoding="utf8")):
            secs[r["number"].strip()] = r
    _XREF_TABLES = {"fig": figs, "tab": tabs, "sec": secs}
    return _XREF_TABLES


def _fig_script(row) -> str:
    m = re.match(r"(\d{2}[a-z]?)_", pathlib.Path(row.get("source") or "").name)
    return m.group(1) if m else ""


def xref_marks(text: str, masked: str, taken: list) -> list:
    """(s, e, verdict, detail) for every cross-reference; `taken` spans (numbers
    already painted) inside a reference are dropped by the caller."""
    T = _xref_tables()
    out = []
    for m in _XREF.finditer(masked):
        kind = m.group(1).lower()
        if kind.startswith("fig") and re.search(r"(?i)\bscript\s*$", masked[max(0, m.start() - 8):m.start()]):
            continue                                           # "script figures 21-03": a pipeline output id
        if re.match(r"[a-z_0-9]", masked[m.end():m.end() + 1]):
            continue                                           # "figure 14b_year_crossing.csv": a filename
        bol = masked.rfind("\n", 0, m.start()) + 1
        if masked[bol:m.start()].strip() == "" and masked[m.start():m.start() + 12].startswith(m.group(1)) \
                and re.match(r"\s*:", masked[m.end():m.end() + 3]):
            continue                                           # a caption's own "Figure N:" — not a reference
        sent = _sentence(masked, m.start(), m.end(), full=True)
        # the numbers this reference names, ranges expanded
        items = []
        rest = m.group(2) + (m.group(3) or "")
        toks = [x for x in _XREF_SEP.split(rest) if x]
        seps = _XREF_SEP.findall(rest)
        for i, tk in enumerate(toks):
            items.append(tk)
            # "Figures 7--9": an integer range expands; "Sections 4.8.1--4.8.2" names its two ends
            if i + 1 < len(toks) and i < len(seps) and re.search(r"--|–|—|-", seps[i]) \
                    and tk.isdigit() and toks[i + 1].isdigit() and 0 < int(toks[i + 1]) - int(tk) <= 12:
                items += [str(k) for k in range(int(tk) + 1, int(toks[i + 1]))]
        items = list(dict.fromkeys(items))
        verdict, det = "xref", ""
        parts = []
        for it in items:
            if kind.startswith("fig"):
                row = T["fig"].get(it.rstrip("abcd")) or T["fig"].get(it)
                if not row:
                    verdict = "xbad"; parts.append(f"Figure {it}: no such figure in figure_map.csv"); continue
                cap = (row.get("caption") or "")[:90]
                src = pathlib.Path(row.get("source") or "").name
                p = f"Figure {it} → §{row.get('section', '')} ({row.get('document', '')}) · {cap} · {src}"
                # meaning: a script or PNG the sentence names must be this figure's
                own = _fig_script(row)
                # the script mentioned in the SAME CLAUSE, a preceding mention first (ref_audit's
                # rule: the governing script precedes its figure; a following one counts only
                # when nothing precedes) — never a mention from the next sentence
                cl_lo = max(0, m.start() - 400)
                for cm in _SENT_END.finditer(masked, cl_lo, m.start()):
                    cl_lo = cm.end()
                cm2 = _SENT_END.search(masked, m.end(), m.end() + 400)
                cl_hi = cm2.start() if cm2 else m.end() + 400
                before = [(m.start() - mm.end(), g) for mm in _SCRIPT_MENTION.finditer(masked, cl_lo, m.start()) for g in mm.groups() if g]
                after_ = [(mm.start() - m.end(), g) for mm in _SCRIPT_MENTION.finditer(masked, m.end(), cl_hi) for g in mm.groups() if g]
                near = sorted(before) or sorted(after_)
                if near and own:
                    named = {g for _d, g in near}
                    if own in named or (len(own) > 2 and own[:2] in named) or any(g.startswith(own) for g in named):
                        pass
                    else:
                        verdict = "xmean" if verdict != "xbad" else verdict
                        p += f" — but the sentence names Script {near[0][1]} beside it and this figure is Script {own}'s"
                parts.append(p)
            elif kind.startswith("tab"):
                key = it.rstrip("abcd")
                row = T["tab"].get(key)
                note = ""
                if not row and re.match(r"^1\.\d+$", key):
                    row = T["tab"].get(key[2:])                    # "Table 1.4a": the caption's chapter-numbered form of Table 4
                    note = " (written in the caption's chapter-numbered form; the text elsewhere says Table N)"
                if not row:
                    verdict = "xbad"; parts.append(f"Table {it}: no such table in reference_index_table.csv"); continue
                parts.append(f"Table {it} ({row.get('document', '')}) · {(row.get('title') or '')[:90]}{note}")
            else:
                row = T["sec"].get(it)
                if not row:
                    verdict = "xbad"; parts.append(f"Section {it}: no such heading in section_map.csv"); continue
                p = f"Section {it} → {row.get('heading', '')} ({row.get('document', '')})"
                # meaning: a figure cited in the same sentence lives in this section (or a descendant)
                # only "(Section 4.9.6, Figure 50)" — the two inside ONE bracket — pairs them;
                # a figure merely nearby is another sentence's business
                loc = masked[max(0, m.start() - 40): m.end() + 40]
                paired = re.findall(r"(?i)\(\s*sections?\s+" + re.escape(it) + r"\s*[,;]\s*figures?\s+(\d{1,3})(?!\d)", loc) \
                    + re.findall(r"(?i)\(\s*figures?\s+(\d{1,3})\s*[,;]\s*sections?\s+" + re.escape(it) + r"(?![\d.])", loc)
                for fig in paired:
                    fm = type("M", (), {"group": (lambda self, i=1, f=fig: f)})()
                    frow = T["fig"].get(fm.group(1))
                    if not frow:
                        continue
                    fsec = frow.get("section", "")
                    if fsec.split(".")[0] != it.split(".")[0]:
                        continue                              # a methods section beside a results figure: not compared
                    if not (fsec == it or fsec.startswith(it + ".") or it.startswith(fsec + ".")):
                        verdict = "xmean" if verdict != "xbad" else verdict
                        p += f" — but Figure {fm.group(1)}, cited beside it, lives in §{fsec}"
                parts.append(p)
        if not parts:
            continue
        det = "; ".join(parts)
        # the TARGET's page in the report PDF, for the popover's "open PDF" link
        tkind = "figure" if kind.startswith("fig") else "table" if kind.startswith("tab") else "section"
        tp = page_of_target(tkind, items[0]) if items else 0
        if tp:
            det += f" @@pdf={pdf_href('report', tp)}@@"
        out.append((m.start(), m.end(), verdict, det))
    return out


READING_VERDICTS = REPO / "tools" / "proof_reading_verdicts.csv"
_READ: dict | None = None


def reading_verdicts() -> dict:
    """id -> (verdict, reason, better) from the reading pass, built once."""
    global _READ
    if _READ is None:
        _READ = {}
        if READING_VERDICTS.exists():
            with READING_VERDICTS.open(encoding="utf8") as fh:
                for r in csv.DictReader(fh):
                    _READ[r["id"]] = (r["verdict"], r.get("reason", ""), r.get("better", ""), r.get("attribution_read", ""))
    return _READ


_BETTER = re.compile(r"^\s*(.+?)\s*(?:=|~|≈|about)\s*([-+−]?\d[\d.,]*(?:e-?\d+)?)\s*[a-z%°/⁻¹²]*\s*\[([^\]]+)\]")


_BOUND_DETAIL = re.compile(r"^(?:inequality bound \()?\s*(p|n|r|r²|k)?\s*([<≤>≥])\s*([-+−]?\d[\d.]*(?:e-?\d+)?)[:)]")


_ROW_INDEX: dict | None = None


def _better_row_exists(better: str) -> bool:
    """Does the value map hold a registered row for the better's file and label? A reader's
    `better` carries a typed value; without this check a bound or an "about" match would be
    taken on the reader's word alone — a key a script has yet to emit would paint green
    before the run lands (1.27.0). Matched on the file name and the label's first token or
    key, the way _better_cand matches."""
    global _ROW_INDEX
    m = _BETTER.match(better or "")
    if not m:
        return False
    if _ROW_INDEX is None:
        _ROW_INDEX = {}
        for (rel, lab) in ROWS:
            _ROW_INDEX.setdefault(pathlib.Path(rel).name, set()).add(re.sub(r"[\s·/]+", " ", str(lab)).strip().lower())
    labs = _ROW_INDEX.get(m.group(3).strip(), set())
    if not labs:
        return False
    lab = re.sub(r"[\s·/]+", " ", m.group(1).rpartition(" · ")[0] or m.group(1)).strip().lower()
    key = lab.split(" ")[0]
    toks = {t for t in re.split(r"[\s()]+", lab) if len(t) >= 2}
    return any(lab == x or lab in x or x in lab or x.split(" ")[0] == key
               or (toks & {t for t in re.split(r"[\s()]+", x) if len(t) >= 2}) for x in labs)


def _bound_holds(detail: str, better: str):
    """A stale BOUND mark ("p < 0.001: the row its neighbours cite … CONTRADICTS") against
    the reader's better source: (holds, value) when `better` carries a readable value
    ("C3_beta1_vs_inland_p = 5.078e-05 [29_report_numbers.csv]"), else None. The matcher
    checks a bound against the row of the NEAREST number, and a clause with three
    correlations quotes three rows; the reader says which the bound belongs to."""
    bm = _BOUND_DETAIL.match(detail or "")
    vm = _BETTER.match(better or "")
    if not bm or not vm or not _better_row_exists(better):
        return None
    try:
        b = float(bm.group(3).replace("−", "-"))
        val = float(vm.group(2).replace("−", "-").replace(",", ""))
    except ValueError:
        return None
    op = bm.group(2)
    holds = (val < b) if op == "<" else (val <= b) if op == "≤" else (val > b) if op == ">" else (val >= b)
    return holds, val


_ABOUT_WORDS = re.compile(r"(?i)\b(about|approximately|roughly|around|of order|order of|circa|c\.|~|≈|some|nearly|almost|close to|within)\b|[~≈]")


def _about_match(better: str, tok: str, sentence: str):
    """A reader's better source whose value the SENTENCE quotes at a coarser precision
    or in another unit: returns a short tag when it holds, else None. Accepts: the
    value rounded to the token's own decimals; a token ending in 0 (nearest 10 / 100)
    within half that step, or within 1 % when the sentence says about/approximately;
    metres quoted as mm, mm as m, months as years, a fraction as %."""
    m = _BETTER.match(better or "")
    if not m or (better or "").startswith("needs emit") or not _better_row_exists(better):
        return None
    try:
        val = float(m.group(2).replace("−", "-").replace(",", ""))
        t = float(_norm_num(tok).replace(",", "").replace("−", "-"))
    except ValueError:
        return None
    core = tok.replace(",", "").replace("−", "-").lstrip("+-")
    dp = len(core.split(".")[1]) if "." in core else 0
    approx = bool(_ABOUT_WORDS.search(sentence))
    for scale, tag in ((1, "same"), (1000, "m→mm"), (0.001, "mm→m"), (1 / 12, "months→years"), (100, "fraction→%"), (0.01, "%→fraction")):
        x = val * scale
        if abs(x) < 1e-12 and abs(t) > 0:
            continue
        if round(abs(x), dp) == abs(t) and (t == 0 or (x > 0) == (t > 0) or tok.lstrip("+-−") == tok):
            return tag if tag != "same" else "rounded"
        if dp == 0 and abs(t) >= 10 and core.endswith("0"):
            step = 10 ** (len(core) - len(core.rstrip("0")))
            if abs(abs(x) - abs(t)) <= step / 2 or (approx and abs(abs(x) - abs(t)) <= 0.01 * abs(t)):
                return f"nearest {step}" + ("" if tag == "same" else ", " + tag)
    return None


def _one_unit(better: str, tok: str):
    """The reader's better source, when its value is within one unit of the token's last
    quoted digit (same unit or m->mm, fraction->%): returns the value, else None (1.30.0)."""
    m = _BETTER.match(better or "")
    if not m or (better or "").startswith("needs emit") or not _better_row_exists(better):
        return None
    try:
        val = float(m.group(2).replace("−", "-").replace(",", ""))
        t = float(_norm_num(tok).replace(",", "").replace("−", "-"))
    except ValueError:
        return None
    core = tok.replace(",", "").replace("−", "-").lstrip("+-")
    dp = len(core.split(".")[1]) if "." in core else 0
    for scale in (1, 1000, 0.001, 100, 0.01):
        x = val * scale
        if abs(abs(x) - abs(t)) <= 10 ** (-dp) * 1.0001 and (t == 0 or x == 0 or (x > 0) == (t > 0) or tok.lstrip("+-−") == tok):
            return x
    return None


def _better_cand(better: str, tok: str, look: dict):
    """The candidate a reading-pass denial names as the BETTER source, when it is
    real: "CEH36_SSM_forward_residual_step = 0.0734 [09e_report_numbers.csv]" is
    looked up among the candidates whose renderings match the quoted token (so the
    m→mm and fraction→% forms apply), in that file, under that label. None when the
    better source is a ratio, a sum or a file the value map does not hold — the
    denial then stands with its suggestion. Martin, 2026-09-21: "there are several
    altogether, and it should be obvious which is the right source".

    1.37.0 (J-11): a better of the form `derive: <expr>` names an ARITHMETIC relation
    over registered rows rather than a single row, and is evaluated here — see
    _derivation_cand. That is what lets a difference of two committed rows be traced
    with no script emit at all."""
    d = _derivation_cand(better, tok)
    if d is not None:
        return d
    m = _BETTER.match(better or "")
    if not m:
        return None
    label, fname = m.group(1), m.group(3).strip()
    lab = re.sub(r"[\s·/]+", " ", label).strip().lower()
    core = _norm_num(tok).replace(",", "").lstrip("-+")
    rowlab, _, colname = label.rpartition(" · ")
    rowlab = re.sub(r"[\s·/]+", " ", rowlab).strip().lower()
    colname = colname.strip().lower()
    for c in look.get(core, []):
        if pathlib.Path(c.rel).name != fname:
            continue
        cl = re.sub(r"[\s·/]+", " ", f"{c.label} {c.col or ''}".strip()).lower()
        if lab == cl or lab in cl or cl in lab or lab.split(" ")[-1] == (c.col or c.label).lower():
            return c
        # "2018_2025 / with_broadleaf_covariate · r_squared": a table keyed by more than its
        # first column — the tool labels the row by the first column alone, so match the
        # column by name and the row by its first token (1.26.0)
        if colname and c.col and colname == c.col.lower() and rowlab and rowlab.split(" ")[0] == re.sub(r"[\s·/]+", " ", c.label).lower().split(" ")[0]:
            return c
    return None


def _reading_id(num: str, sentence: str, offset: int) -> str:
    """A stable id for a number in its sentence: survives regeneration, moves only
    when the sentence or the number changes. The offset separates repeats."""
    import hashlib
    return hashlib.sha1(f"{num}|{sentence[:160]}|{offset}".encode("utf8")).hexdigest()[:10]


def one(name, values, look, out_dir, a):
    global TEXT_CACHE
    _SPAN_SEQ[0] = 0
    mirror = resolve_doc(name)
    _DOC_STEM[0] = mirror.stem
    rel = str(mirror.relative_to(REPO))
    text = mirror.read_text(encoding="utf8")
    TEXT_CACHE = text
    secs = section_numbers(mirror)
    scope_map = section_scope(text, secs, mirror.stem)
    idx = index_spans(mask_markup(text), rel, values)
    marks = add_corpus_echo(classify(text, look, idx, secs, scope_map), rel)
    _m = mask_markup(text)
    marks = [(s, e, v, d + (history_of(text[s:e], _sentence(_m, s, e)) if v in ("untraced", "elsewhere", "stale", "tie") else "")
              + (ledger_of(_sentence(_m, s, e)) if v in ("untraced", "elsewhere", "stale", "count") else ""))
             for s, e, v, d in marks]
    # the reading pass overrides the matcher: a person (or a subagent reading as one)
    # decided whether the sentence quotes the attributed quantity
    rv = reading_verdicts()
    if rv:
        new_marks = []
        for s, e, v, d in marks:
            if v in ("traced", "deep", "tie", "untraced", "elsewhere", "stale", "denied", "count", "cited", "rounding", "unanchored"):
                sent_full = " ".join(_sentence(_m, s, e, full=True).split())
                rid = f"{mirror.stem}:{_reading_id(text[s:e], sent_full, s - _m.rfind(chr(10), 0, s))}"
                hit = rv.get(rid)
                if hit and hit[0] == "vetted":
                    # Martin read this occurrence and said what it is. The id is the number
                    # in its sentence, so the verdict holds until either changes — and a
                    # changed value comes back red on its own (Martin, 2026-09-21: "I'm sure
                    # I have vetted all the values in the abstract before")
                    _, reason, better, _ = hit
                    v, d = "vetted", f"vetted by Martin — {reason}" + (f" — source: {better}" if better else "") + " ‖ the matcher had: " + d.split(" ‖ ")[0]
                    new_marks.append((s, e, v, d))
                    continue
                if hit and hit[0] == "stale":
                    # the reader found the right row and the document's value is not it
                    _, reason, better, _ = hit
                    v, d = "stale", f"STALE (reading pass) — {reason}" + (f" — committed: {better}" if better else "") + " ‖ the matcher had: " + d.split(" ‖ ")[0]
                    new_marks.append((s, e, v, d))
                    continue
                if hit and hit[0] == "literal":
                    # the reader says this is not a pipeline result: a config constant (named in
                    # `better`, painted as the trace when it holds the value), an arbitrary range,
                    # a coordinate, an identifier, a literature value — grey, never red
                    _, reason, better, _ = hit
                    bc = _better_cand(better, text[s:e], look)
                    if bc is not None:
                        v, d = "traced", (f"read: literal ✓ — {bc.label}{(' · ' + bc.col) if bc.col else ''} = {bc.value:g} [{pathlib.Path(bc.rel).name}]"
                                          f" — {reason} ‖ the matcher had: " + d.split(" ‖ ")[0])
                    else:
                        v, d = "count", f"literal (reading pass) — {reason}" + (f" — {better}" if better else "") + " ‖ the matcher had: " + d.split(" ‖ ")[0]
                    new_marks.append((s, e, v, d))
                    continue
                if hit and v not in ("traced", "deep", "tie"):
                    # an untraced / elsewhere / count / rounding / stale mark: the reader's BETTER
                    # source, when it holds the value, is the trace; a confirm on an elsewhere
                    # mark admits its out-of-scope source; otherwise the reader's word stands beside
                    verdict, reason, better, read_attr = hit
                    bc = _better_cand(better, text[s:e], look) if better else None
                    bh = _bound_holds(d, better) if (bc is None and verdict == "deny" and v in ("stale", "count")) else None
                    ab = _about_match(better, text[s:e], _sentence(_m, s, e)) if (bc is None and bh is None and verdict == "deny") else None
                    cur0 = d.split(" ‖ ")[0].split(" — ")[0]
                    same0 = (not read_attr) or read_attr[:25] == cur0[:25] or read_attr.startswith(("DENIED", "read:", "STALE", "literal", "vetted", "reading pass"))
                    if bc is not None:
                        v, d = "traced", (f"read: better source ✓ — {bc.label}{(' · ' + bc.col) if bc.col else ''} = {bc.value:g}"
                                          f"{(' as ' + bc.form) if bc.form else ''} [{pathlib.Path(bc.rel).name}] ‖ the matcher had: {d.split(' ‖ ')[0]} — {reason}")
                    elif ab is not None:
                        # the reader's source holds the value at the precision the SENTENCE uses:
                        # "about 900 m" for 902.0, "220 m" (nearest 10) for 222.9, "21 years"
                        # for 252 months, "+80 mm" for 0.0806 m (1.26.0)
                        v, d = "traced", f"read: better source ✓ ({ab}) — {better} ‖ the matcher had: {d.split(' ‖ ')[0]} — {reason}"
                    elif bh is not None:
                        # a bound ("p < 0.001") the matcher checked against the wrong neighbour, or
                        # against nothing: the reader names the row it belongs to, and the bound
                        # holds (or fails) THERE
                        holds, bval = bh
                        v = "traced" if holds else "stale"
                        d = (f"read: bound {'holds' if holds else 'FAILS'} at the named source {'✓' if holds else '✗'} — {better} "
                             f"({bval:.3g}) ‖ the matcher had: {d.split(' ‖ ')[0]} — {reason}")
                    elif verdict == "deny" and _one_unit(better, text[s:e]) is not None:
                        v, d = "rounding", (f"read: better source, one unit of the last quoted digit off (rounding) — {better}"
                                            f" ‖ the matcher had: {d.split(' ‖ ')[0]} — {reason}")
                    elif verdict == "deny" and same0 and v in ("untraced", "elsewhere", "count", "rounding"):
                        # the reader denied THIS mark and could not name a registered source (a
                        # needs-emit, or a source outside the value map): red, with the reason
                        v, d = "denied", f"DENIED by the reading pass — {reason}" + (f" — better: {better}" if better else "") + " ‖ the matcher had: " + d.split(" ‖ ")[0]
                    elif verdict == "confirm" and v == "elsewhere":
                        v, d = "traced", "read: confirmed ✓ (source outside the section's declared list) — " + d
                    elif verdict == "deny" and v == "elsewhere" and (not read_attr or read_attr[:25] == d.split(" ‖ ")[0][:25]):
                        # the reader denied THIS out-of-scope source: red, with the reason
                        v, d = "denied", f"DENIED by the reading pass — {reason}" + (f" — better: {better}" if better else "") + " ‖ the matcher had: " + d.split(" ‖ ")[0]
                    else:
                        # a deny made against an attribution this mark no longer carries (the mark
                        # is untraced or a count now): the reader's word is a note, not a verdict
                        d = d + f" ‖ reading pass ({verdict}): {reason[:120]}"
                    new_marks.append((s, e, v, d))
                    continue
                if hit:
                    verdict, reason, better, read_attr = hit
                    # a verdict is about the attribution the reader SAW: when the matcher has
                    # since chosen a different key or file, the denial does not carry over
                    cur = d.split(" ‖ ")[0].split(" — ")[0]
                    def _key(a):
                        return re.sub(r"\s*=\s*[-−+\d.eE]+", "", a).replace("read: confirmed ✓ — ", "").strip()[:120]
                    same_attr = (not read_attr) or _key(read_attr) == _key(cur) or (read_attr.rsplit("[", 1)[-1] == cur.rsplit("[", 1)[-1] and read_attr[:25] == cur[:25]) \
                        or read_attr.startswith(("DENIED", "read:", "STALE", "literal", "vetted", "reading pass"))   # 1.24.0: the reader saw a verdict-painted mark, not a matcher attribution
                    if verdict == "deny" and not same_attr and _better_cand(better, text[s:e], look) is None \
                            and _about_match(better, text[s:e], _sentence(_m, s, e)) is None and _bound_holds(d, better) is None:
                        # the matcher has since chosen a different source and the reader's better
                        # does not resolve: the denial does not carry over
                        d = d + f" ‖ an earlier attribution ({read_attr[:80]}) was denied by the reading pass; this is a new one, unread"
                    elif verdict == "deny":
                        # (a better that RESOLVES applies whatever attribution the reader saw: the
                        # matcher's choice moved from one coincidence to another, the reader named
                        # the source — 1.26.0)
                        bc = _better_cand(better, text[s:e], look)
                        ab = _about_match(better, text[s:e], _sentence(_m, s, e)) if bc is None else None
                        bh2 = _bound_holds(d, better) if (bc is None and ab is None) else None
                        if bc is None and ab is not None:
                            v = "traced"
                            d = f"read: better source ✓ ({ab}) — {better} ‖ the matcher had {d.split(' ‖ ')[0]} — denied: {reason}"
                        elif bh2 is not None:
                            holds, bval = bh2
                            v = "traced" if holds else "stale"
                            d = (f"read: bound {'holds' if holds else 'FAILS'} at the named source {'✓' if holds else '✗'} — {better} "
                                 f"({bval:.3g}) ‖ the matcher had: {d.split(' ‖ ')[0]} — {reason}")
                        elif bc is None and _one_unit(better, text[s:e]) is not None:
                            v = "rounding"
                            d = f"read: better source, one unit of the last quoted digit off (rounding) — {better} ‖ the matcher had {d.split(' ‖ ')[0]} — denied: {reason}"
                        elif bc is not None:
                            # the reader named the right source and it holds the quoted value:
                            # that IS the trace, and the wrong attribution is history
                            v = "traced"
                            d = (f"read: better source ✓ — {bc.label}{(' · ' + bc.col) if bc.col else ''} = {bc.value:g}"
                                 f"{(' as ' + bc.form) if bc.form else ''} [{pathlib.Path(bc.rel).name}]"
                                 f" ‖ the matcher had {d.split(' ‖ ')[0]} — denied: {reason}")
                        else:
                            v, d = "denied", (f"DENIED by the reading pass — {reason}" + (f" — better: {better}" if better else "")
                                              + " ‖ the matcher had: " + d.split(" ‖ ")[0])
                    elif verdict == "confirm" and not same_attr:
                        d = d + f" ‖ an earlier attribution ({read_attr[:80]}) was confirmed by the reading pass; this is a new one, unread"
                    elif verdict == "confirm" and better and _better_cand(better, text[s:e], look) is not None:
                        # 1.28.0: a confirm that NAMES a source re-points to it when it resolves —
                        # "9.1" confirmed to ceh25's DGPS ground_elev_m, not the LiDAR column the
                        # matcher happened to pick; "0.03" to PEARSON_DELTA_SENS[0], not a canopy ratio
                        bc = _better_cand(better, text[s:e], look)
                        v = "traced"
                        d = (f"read: better source ✓ — {bc.label}{(' · ' + bc.col) if bc.col else ''} = {bc.value:g}"
                             f"{(' as ' + bc.form) if bc.form else ''} [{pathlib.Path(bc.rel).name}]"
                             f" ‖ the matcher had {d.split(' ‖ ')[0]} — {reason}")
                    elif verdict == "confirm":
                        # a confirmed attribution is green whatever tier it came from: the reader
                        # checked the KML polygon, the ratio or the cell (Martin, 2026-09-21:
                        # "this should be green if its confirmed")
                        v = "traced"
                        d = "read: confirmed ✓ — " + d
                    else:
                        v, d = "tie", f"reading pass unsure — {reason} ‖ " + d
            new_marks.append((s, e, v, d))
        marks = new_marks
    xm = xref_marks(text, _m, marks)
    if xm and rv:
        # 1.28.0: a cross-reference the meaning check misread. The heuristic pairs a figure
        # with the script named beside it; "the sensitivity coefficient (Script 35) is a
        # companion to the amplification field (Figure 75)" names Script 35 for the
        # coefficient and Script 33's figure for the field, and Martin read it as right
        # (2026-09-30). The id is the reference in its sentence, so the vetting lapses
        # when either changes.
        xm2 = []
        for s, e, v, d in xm:
            if v == "xmean":
                sent_full = " ".join(_sentence(_m, s, e, full=True).split())
                rid = f"{mirror.stem}:{_reading_id(text[s:e], sent_full, s - _m.rfind(chr(10), 0, s))}"
                hit = rv.get(rid)
                if hit and hit[0] == "vetted":
                    v, d = "xref", f"vetted by Martin — {hit[1]} ‖ the matcher had: " + d
            xm2.append((s, e, v, d))
        xm = xm2
    if xm:
        spans = [(s, e) for s, e, _v, _d in xm]
        marks = [mk for mk in marks if not any(s <= mk[0] and mk[1] <= e for s, e in spans)]
        marks = sorted(marks + xm)
    page, counts = paint(text, marks, secs, mirror.stem, a.section, scope_map)
    (out_dir / f"{mirror.stem}.html").write_text(page, encoding="utf8")

    line_starts = [0] + [m.end() for m in re.finditer("\n", text)]
    rows = []
    for s, e, v, d in marks:
        if v not in ("untraced", "stale", "elsewhere", "xbad", "xmean", "denied"):
            continue
        ln = bisect.bisect_right(line_starts, s) - 1
        sec = ""
        for hl, num, h in secs:
            if hl <= ln:
                sec = f"{num} {h}".strip()
        ctx = " ".join(text[max(0, s - 70):e + 70].split())
        seckey = next(((num, h) for hl, num, h in reversed(secs) if hl <= ln), None)
        sc, how = scope_map.get(seckey, (set(), ""))
        scripts = ";".join(sorted({pathlib.Path(x).name.split("_")[0] for x in sc if re.match(r"\d\d", pathlib.Path(x).name)}))
        rows.append({"document": rel, "section": sec, "value": text[s:e],
                     "verdict": v, "scripts": scripts, "detail": d, "context": ctx})
    with open(out_dir / f"{mirror.stem}_untraced.csv", "w", encoding="utf8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["document", "section", "value", "verdict", "scripts", "detail", "context"])
        w.writeheader(); w.writerows(rows)
    # the READING list: every number the tool attributed (green, teal, tie), with the
    # whole sentence and the runner-up, for a reader — a person or a subagent — to
    # confirm or deny the attribution (Martin, 2026-09-20: "you are greping rather
    # than reading the sense around the numbers")
    rrows = []
    for i, (s, e, v, d) in enumerate(marks):
        if v in ("xref", "xbad", "cited"):
            continue                                   # 1.24.0: every number, whatever its class, so a
        ln = bisect.bisect_right(line_starts, s) - 1   # reader can name a source for an untraced one too
        sec = ""
        for hl, num, h in secs:
            if hl <= ln:
                sec = f"{num} {h}".strip()
        parts = d.split(" ‖ ")
        sent_full = " ".join(_sentence(_m, s, e, full=True).split())
        rid = f"{mirror.stem}:{_reading_id(text[s:e], sent_full, s - _m.rfind(chr(10), 0, s))}"
        rrows.append({"id": rid, "section": sec, "number": text[s:e], "verdict": v,
                      "attribution": parts[0][:400],
                      "runner_up": next((x for x in parts[1:] if x.startswith("runner-up")), "")[:300],
                      "sentence": sent_full[:700]})
    with open(out_dir / f"{mirror.stem}_reading.csv", "w", encoding="utf8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["id", "section", "number", "verdict", "attribution", "runner_up", "sentence"])
        w.writeheader(); w.writerows(rrows)

    tot = defaultdict(int)
    for c in counts.values():
        for k, n in c.items():
            tot[k] += n
    summary = (f"{sum(tot.values()) - tot['xref'] - tot['xbad'] - tot['xmean']} numbers — {tot['denied']} DENIED, {tot['untraced']} UNTRACED, {tot['stale']} STALE, {tot['elsewhere']} ELSEWHERE, {tot['tie']} NEAR-TIES, "
               f"{tot['rounding']} rounding, {tot['traced']} traced, {tot['deep']} unregistered-CSV, "
               f"{tot['count']} counts; {tot['xref'] + tot['xbad'] + tot['xmean']} cross-references — "
               f"{tot['xbad']} unresolved, {tot['xmean']} pointing at the wrong thing")
    (out_dir / f"{mirror.stem}.summary").write_text(summary, encoding="utf8")
    print(f"proof_copy {__version__}: {rel}\n  {summary}")
    print(f"  wrote {out_dir.relative_to(REPO) / (mirror.stem + '.html')} and "
          f"{mirror.stem}_untraced.csv ({len(rows)} rows)")
    if a.list:
        for r in rows:
            print(f"  [{r['verdict']:9}] §{r['section'][:28]:28} {r['value']:>10}  …{r['context'][:90]}…")


BUNDLE_JS = r"""
// ---- 1.35.0 bindings review: answers go to the artifact store, collection `bindings` ----
let bindq = null;
function bindMark(el, d){ el.classList.add('done'); el.classList.toggle('wrong', d.verdict === 'wrong');
  el.querySelector('.bstate').textContent = d.verdict === 'ok' ? '✓ binding right' : d.verdict === 'wrong' ? '✗ binding wrong' : '✎ noted';
  if (d.note) el.querySelector('.bnote').value = d.note; }
function bindCount(){ document.querySelectorAll("[id^='bcount_']").forEach(c => { const doc = c.id.slice(7);
  const all = document.querySelectorAll(`.bq[data-doc='${doc}']`).length, done = document.querySelectorAll(`.bq.done[data-doc='${doc}']`).length;
  c.textContent = `${done} of ${all} answered.`; }); }
async function bindInit(){
  try { if (window.claude && typeof claude.use === 'function') { const db = await claude.use('db'); if (db) bindq = db.collection('bindings'); } } catch(e) { console.log('no bindings store', e); }
  if (bindq) { try { const got = (await bindq.limit(1000).get()).docs; got.forEach(d => { const v = d.data(); const el = document.querySelector(`.bq[data-rid='${v.rid}']`); if (el) bindMark(el, v); }); } catch(e) { console.log('bindings read failed', e); } }
  bindCount();
}
document.addEventListener('click', async e => { const b = e.target.closest('.bbtn'); if (!b) return; e.preventDefault(); e.stopImmediatePropagation();
  const el = b.closest('.bq'); const d = { rid: el.dataset.rid, doc: el.dataset.doc, verdict: b.dataset.v, note: el.querySelector('.bnote').value.trim(), ts: new Date().toISOString() };
  if (d.verdict === 'note' && !d.note) return;
  if (bindq) { try { await bindq.doc(d.rid.replace(/[^A-Za-z0-9_\-.~:@+]/g, '_')).set(d); } catch(err) { alert('Could not save: ' + err); return; } }
  else { try { const k = 'bind_' + d.rid; localStorage.setItem(k, JSON.stringify(d)); } catch(err) {} }
  bindMark(el, d); bindCount(); }, true);
document.addEventListener('change', e => { const c = e.target.closest('.bhide'); if (!c) return; const sec = c.closest('section'); sec.classList.toggle('bhidden', c.checked); });
(typeof onBook === 'function' ? onBook : (f => window.addEventListener("load", f)))(bindInit);

function showChapter(doc){
  document.querySelectorAll('section.chapter').forEach(sec => { sec.style.display = (sec.dataset.doc === doc) ? '' : 'none'; });
  document.querySelectorAll('#chapters a').forEach(a => a.classList.toggle('cur', a.dataset.doc === doc));
  try { localStorage.setItem('proof_bundle_chapter', doc); } catch(e) {}
  const fp = document.getElementById('flagged'); if (fp) fp.remove(); navLast = null;
  window.scrollTo(0, 0);
}
window.addEventListener('load', () => {
  let doc = (location.hash || '').replace(/^#c=/, '');
  try { doc = doc || localStorage.getItem('proof_bundle_chapter') || ''; } catch(e) {}
  const first = document.querySelector('section.chapter');
  showChapter(document.querySelector(`section.chapter[data-doc='${doc}']`) ? doc : (first ? first.dataset.doc : ''));
});
"""


def write_bundle(out_dir: pathlib.Path, stems: list[str], name: str = "NRG_proof", extra_sections: list[str] | None = None):
    """One page carrying every chapter generated so far, a chapter switcher, and
    the same click-to-queue. This is the file that travels: published as a
    claude.ai artifact with the db capability, its queue lives in the artifact's
    store and a session reads it with ArtifactData, laptop or no laptop."""
    sections, menu = [], []
    for st in stems:
        f = out_dir / f"{st}.html"
        if not f.exists():
            continue
        h = f.read_text(encoding="utf8")
        i = h.find("<section class=chapter"); j = h.rfind("</section>")
        if i < 0:
            continue
        sections.append(h[i:j + len("</section>")])
        sm = (out_dir / f"{st}.summary")
        summ = sm.read_text(encoding="utf8") if sm.exists() else ""
        m = re.search(r"(\d+) DENIED, (\d+) UNTRACED, (\d+) STALE, (\d+) ELSEWHERE", summ)
        red, amb = (int(m.group(1)) + int(m.group(2)), int(m.group(3)) + int(m.group(4))) if m else (0, 0)
        mx = re.search(r"(\d+) unresolved, (\d+) pointing at the wrong thing", summ)
        if mx:
            red, amb = red + int(mx.group(1)), amb + int(mx.group(2))
        menu.append(f"<a href='#c={html.escape(st)}' data-doc='{html.escape(st)}' onclick=\"showChapter('{html.escape(st)}');return false;\">"
                    f"{html.escape(BUNDLE_LABEL.get(st, st))}" + (f" <span class=red>{red}</span>" if red else "") + (f" <span class=amb>{amb}</span>" if amb else "") + "</a>")
    for x in (extra_sections or []):
        m = re.search(r"data-doc='([^']+)'", x)
        if m:
            sections.append(x)
            lab = ("Bindings: " + BUNDLE_LABEL.get(m.group(1)[9:], m.group(1)[9:])) if m.group(1).startswith("bindings_") else m.group(1)
            menu.append(f"<a href='#c={m.group(1)}' data-doc='{m.group(1)}' onclick=\"showChapter('{m.group(1)}');return false;\"><b>{html.escape(lab)}</b></a>")
    legend = " ".join(f"<span class='n {k}'>{LEGEND_NAME[k]}</span>" for k, _ in LEGEND)
    stamp = (f"Generated by tools/proof_copy.py {__version__} from the committed mirrors. "
             f"Green = a committed value with its anchor sits here, not a proof the sentence means that value.")
    style = (f"<style>{CSS}"
             "#chapters{font:13px Helvetica,Arial,sans-serif;display:flex;flex-wrap:wrap;gap:.3em .6em;margin:.6em 0 1em}"
             "#chapters a{padding:.25em .6em;border:1px solid #ccc;border-radius:12px;text-decoration:none;color:#036;background:#fafafa}"
             "#chapters a.cur{background:#036;color:#fff;border-color:#036}#chapters .red{color:#f88;font-weight:bold}#chapters .amb{color:#fc8;font-weight:bold}"
             "#chapters a.cur .red{color:#ffb3b3}#chapters a.cur .amb{color:#ffe0a8}"
             ".bq{border:1px solid #ddd;border-radius:6px;padding:.5em .7em;margin:.6em 0;font:14px/1.45 Georgia,serif}"
             ".bq .bh{font:13px Helvetica,Arial,sans-serif}.bq .btag{background:#eef;border-radius:3px;padding:0 .4em;color:#335}"
             ".bq .bs{margin:.3em 0}.bq .bnum{background:#fff3b0}.bq .bb,.bq .br{font:13px Helvetica,Arial,sans-serif;color:#333;margin:.2em 0}"
             ".bq .bfile{color:#777}.bq .bc{margin-top:.35em}.bq .bnote{width:16em;font:13px Helvetica,Arial,sans-serif}"
             ".bq.done{background:#f3faf3;border-color:#9c9}.bq.done.wrong{background:#fdf0f0;border-color:#d99}.bq .bstate{color:#2a7;font-weight:bold}"
             ".bhidden .bq.done{display:none}"
             "</style>")
    head = (f"<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width, initial-scale=1'>"
            f"<title>{name} — proof copies</title>{style}")
    js = JS.replace('PAGES_BASE_PLACEHOLDER', PAGES_BASE) + BUNDLE_JS

    def legend_div(stamp_html):
        return (f"<h1>{name} — proof copies</h1>"
                f"<div id=legend>{legend}<br>click a number to queue a correction — <span id=qcount>0</span> queued. "
                f"<button onclick='toggleFocus()'>show only red / amber</button> "
                f"<button onclick='listFlagged()'>list flagged</button><br>"
                f"click a colour above to jump to the next one; n / p step through the flagged numbers<br>"
                f"<small>{stamp_html}</small></div>")

    page = (head + f"<script>{js}</script><body>" + legend_div(stamp)
            + f"<div id=chapters>{''.join(menu)}</div>"
            + "\n".join(sections) + "<div id=drawer></div></body>")

    # 1.31.0: the same page as a small shell + a data file (spec 2026-09-30). The shell must not
    # change between refreshes, so the version stamp and the pills travel in the data file.
    hooks = "window.addEventListener('load',"
    if js.count(hooks) != 2:
        raise SystemExit(f"write_bundle: expected 2 load hooks in JS + BUNDLE_JS, found {js.count(hooks)}")
    shell_js = js.replace(hooks, "onBook(")
    loader = ("<script>"
              "window.addEventListener('load', async () => {"
              "  const book = document.getElementById('book');"
              "  try {"
              "    const r = await fetch('proof_chapters.json', {cache: 'no-store'});"
              "    if (!r.ok) throw new Error('HTTP ' + r.status);"
              "    const d = await r.json();"
              "    document.getElementById('chapters').innerHTML = d.menu_html;"
              "    document.getElementById('stamp').textContent = d.stamp;"
              "    book.innerHTML = d.sections_html.join('\\n');"
              "  } catch (e) { book.innerHTML = '<p>Could not load proof_chapters.json: ' + e + '</p>'; return; }"
              "  for (const f of BOOK_HOOKS) { try { await f(); } catch (e) { console.log('start-up hook failed', e); } }"
              "});"
              "</script>")
    shell = (head + "<script>const BOOK_HOOKS = []; function onBook(f){ BOOK_HOOKS.push(f); }</script>"
             + f"<script>{shell_js}</script><body>" + legend_div("<span id=stamp>loading…</span>")
             + "<div id=chapters></div><main id=book><p>Loading chapters…</p></main><div id=drawer></div>"
             + loader + "</body>")
    data = {"name": name, "proof_copy_version": __version__, "stamp": stamp,
            "generated": __import__("datetime").datetime.now().isoformat(timespec="seconds"),
            "menu_html": "".join(menu), "sections_html": sections}
    (out_dir / f"{name}_shell.html").write_text(shell, encoding="utf8")
    (out_dir / "proof_chapters.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf8")
    (out_dir / f"{name}.html").write_text(page, encoding="utf8")
    return out_dir / f"{name}.html"


def write_index(out_dir: pathlib.Path):
    """scratch/proof/index.html — every proof copy generated so far, with totals."""
    rows = []
    for sm in sorted(out_dir.glob("*.summary")):
        stem = sm.stem
        txt = sm.read_text(encoding="utf8")
        m = re.search(r"(\d+) UNTRACED, (\d+) STALE(?:, (\d+) ELSEWHERE)?", txt)
        red, amb = (int(m.group(1)), int(m.group(2)) + int(m.group(3) or 0)) if m else (0, 0)
        import datetime
        when = datetime.datetime.fromtimestamp(sm.stat().st_mtime).strftime("%Y-%m-%d %H:%M")
        rows.append(f"<tr><td><a href='{stem}.html'>{html.escape(stem)}</a></td>"
                    f"<td class='{'red' if red else ''}'>{red}</td><td class='{'amb' if amb else ''}'>{amb}</td>"
                    f"<td>{html.escape(txt)}</td><td>{when}</td></tr>")
    page = (f"<!doctype html><meta charset=utf-8><title>proof copies</title><style>{CSS}"
            "table{border-collapse:collapse;font:13px Helvetica,Arial,sans-serif}td,th{border:1px solid #ddd;padding:.3em .6em;text-align:left}"
            ".red{color:#d00;font-weight:bold}.amb{color:#c60;font-weight:bold}</style><body>"
            "<h1>Proof copies</h1><p>One per document, regenerated by <code>python3 tools/proof_copy.py &lt;doc&gt; …</code>. "
            "Red = untraced numbers, amber = stale. Each page carries its own section index.</p>"
            "<table><tr><th>document</th><th>red</th><th>amber</th><th>summary</th><th>generated</th></tr>"
            + "".join(rows) + "</table></body>")
    (out_dir / "index.html").write_text(page, encoding="utf8")


# ---------------------------------------------------------------------------
# the emit queue, the derivation class and the binding (J-11, 2026-11-09)
# ---------------------------------------------------------------------------
# Why these three live here and not in a session's typing: the loop they replace
# was "reader denies a number with a computed value in its detail -> a session
# hand-builds a work list -> a builder patches a script -> a session hand-types
# the verdict row that re-points the number". Every hop was a session typing, and
# the hand-built list (scratch/t96/emits.json, 189 rows, September) was gitignored
# in a cloud clone and is gone. --queue builds that list from the verdict rows,
# --bind writes the verdict row once the emitted row is committed, and the
# derivation class removes the script emit altogether where the quantity is just
# arithmetic over two rows that are already committed.
#
# THE FIELD SET IS THE SEPTEMBER ONE. The hand-built emits.json itself is not
# recoverable (gitignored `scratch/` in a clone that no longer exists), so the
# witness for "field for field" is the schema recorded in the committed brief
# working/updates/NRG_spec_T96_emits_2026-09-29.md (appendix, "Your work list"):
# script, what, reason, doc, section, number, sentence, plus the id each row is
# keyed by ("`id` from the JSON"). QUEUE_SCHEMA_SEPTEMBER holds those eight and
# --queue --schema september emits exactly them, so the claim is checkable
# against a committed document rather than against a file nobody can produce.
QUEUE_SCHEMA_SEPTEMBER = ["id", "doc", "section", "number", "script", "what", "reason", "sentence"]
# the verdicts whose marks paint DENIED / STALE / unresolved — a confirm is already
# adjudicated and an emit for it would be work nobody owes
QUEUE_VERDICTS = ("deny", "stale", "unsure")
_NEEDS_EMIT = re.compile(r"(?i)needs[ _]emit")
_SCRIPT_SAYS = re.compile(r"(?i)\bScript\s+(\d{1,2}[a-z]?)\b")
_QUEUE_NUM = re.compile(r"(?<![\w.\-−])[-+−]?\d[\d,]*(?:\.\d+)?(?:e-?\d+)?")
_INGREDIENT = re.compile(r"\b([0-9A-Za-z_][0-9A-Za-z_.\-]*\.(?:csv|xlsx|kml|geojson|json|tif|tiff))\b")
_RETIRED = re.compile(r"(?i)^\s*retired\b.*?\bWas:\s*(.+)$", re.S)
# a derivation guess: the detail says the quantity IS arithmetic over things already
# committed ("CEH36 minus CEH4", "9 / 1272 = 0.7075 %", "the ratio of", "the difference")
# STRONG relation words only. "range", "times", "less" and a loose "=" matched a third of the
# denials in the 6,880 rows and called them derivations; a derivation is a claim that the number
# IS arithmetic over committed rows, and only these phrases make that claim.
_DERIV_WORDS = re.compile(r"(?i)\b(minus|difference (?:of|between)|ratio of|share of|"
                          r"per cent of|percent of|divided by|sum of|product of|"
                          r"max(?:imum)? of|min(?:imum)? of)\b|\d\s*/\s*\d\s*=|%\s*of\b")
# a description, not a quantity: the sentence is a reading, a band, an order of
# magnitude or an analyst's choice. The September batch left these as prose (spec
# NRG_spec_T96_emits_2026-09-29 §4, "Descriptions, not quantities").
_DESC_WORDS = re.compile(r"(?i)\b(of order|colour band|colour-band|descriptive|description|not a quantity|a reading|roughly|loosely|approximate(?:ly)? only|rhetoric|wording)\b")
_WELL_TOK = re.compile(r"(?i)\b((?:ceh|nw|fe)\s?\d{1,2}[a-z]?)\b")
_CLUSTER_TOK = re.compile(r"(?i)(?<![A-Za-z])(C[1-5])(?![0-9])")
_ERA_TOK = re.compile(r"\b((?:19|20)\d{2}\s?(?:[-–/]\s?(?:19|20)?\d{2,4})?)\b")


def _unwrap_retired(better: str) -> tuple[str, bool]:
    """A verdict whose better was retired carries the original after "Was:" — the
    sweep of 2026-10-06 (T-96) retired 38 needs-emit betters that way rather than
    overwriting them, because a dated record is appended to, never rewritten. The
    queue reads the original and marks the item retired; by default it is excluded."""
    m = _RETIRED.match(better or "")
    return (m.group(1).strip(), True) if m else ((better or ""), False)


_REG_INDEX: dict | None = None


def _reg_index() -> dict:
    """file basename -> {normalised label: (label, value)} over the REGISTERED tier
    (report-numbers files, the value tables cite_check knows, the constants). This
    is what a derivation term and a bind target resolve against: the committed
    rows, not the deep CSV cells, because a document may only quote a registered
    value and an emit lands in a registered file."""
    global _REG_INDEX
    if _REG_INDEX is None:
        _REG_INDEX = {}
        for src, lab, v in cc.collect_values():
            try:
                val = float(v)
            except (TypeError, ValueError):
                continue
            _REG_INDEX.setdefault(pathlib.Path(src).name, {})[_norm_label(lab)] = (lab, val)
    return _REG_INDEX


def _norm_label(lab: str) -> str:
    return re.sub(r"[\s·/]+", " ", str(lab)).strip().lower()


def _reg_lookup(fname: str, label: str) -> list:
    """Every registered row in `fname` whose label matches `label`: exact first,
    then containment, then the key's first token with the column name. A list, so
    a caller can REFUSE on two matches rather than pick one — which is the whole
    of --bind's two-match refusal."""
    rows = _reg_index().get(pathlib.Path(fname.strip()).name, {})
    if not rows:
        return []
    want = _norm_label(label)
    if want in rows:
        return [rows[want]]
    hits = [v for k, v in rows.items() if want and (want in k or k in want)]
    if hits:
        return hits
    key = want.split(" ")[0]
    rest = {t for t in want.split(" ")[1:] if len(t) >= 2}
    return [v for k, v in rows.items()
            if k.split(" ")[0] == key and (not rest or rest & set(k.split(" ")))]


_DERIVE_RX = re.compile(r"(?i)^\s*deriv(?:e|ation)\s*:\s*(.+?)"
                        r"(?:\s*=\s*([-+−]?\d[\d.,]*(?:e-?\d+)?)\s*[a-zA-Z%°/⁻¹²]*)?\s*$", re.S)
_DTERM = re.compile(r"([^\[\]]+?)\s*\[([^\]]+)\]")
# the arithmetic that may sit in front of a term's label — "100 * ", "max(", ", ", " - ".
# A label may itself contain brackets ("span · C1 (Lake Edge)"), so the head is consumed
# token by token from the left and stops at the first thing that is not syntax.
_DHEAD = re.compile(r"^((?:\s*(?:max|min|abs|[-+*/,()·×÷]|\d+(?:\.\d+)?))*\s*)(.*)$", re.S)


def _norm_ops(s: str) -> str:
    """The multiplication and division signs a reader actually types, in the arithmetic
    BETWEEN terms only (100·A/B)."""
    return s.replace("·", "*").replace("×", "*").replace("÷", "/")


def _derive_eval(expr: str):
    """Evaluate a derivation over registered rows: (value, [(label, file, value)], "")
    or (None, terms, fault). The expression is `label [file]` terms, numbers, + - * /
    and max()/min(), e.g.

        derive: CEH36 · dist_coast_m [09a_report_numbers.csv] - CEH4 · dist_coast_m [09a_report_numbers.csv]
        derive: 100 * msl5_n_annual_valid_with_interp [26_report_numbers.csv] / msl5_n_annual_valid [26_report_numbers.csv]
        derive: max(C3_beta1 [03_report_numbers.csv], C4_beta1 [03_report_numbers.csv])

    A term that does not resolve, or resolves twice, is a FAULT — the derivation does
    not hold on the reader's word, exactly as a `better` paints green only when its
    row exists (1.27.0)."""
    import ast
    terms, out, pos = [], [], 0
    # ONLY the arithmetic between terms is normalised, never a term's label: a registered
    # label uses " · " as its own separator ("datum_R2_span_admissible · C1 (Lake Edge) ·
    # datum 1.6 to 8 m"), and replacing that with "*" made every live derivation unresolvable.
    expr = (expr or "").replace("−", "-")
    for m in _DTERM.finditer(expr):
        lab, fname = m.group(1), m.group(2)
        head, lab = _DHEAD.match(lab).groups()
        if not lab.strip():
            return None, terms, f"term with no label before [{fname}]"
        hits = _reg_lookup(fname, lab)
        if not hits:
            return None, terms, f"no registered row for {lab.strip()!r} in {fname.strip()}"
        if len(hits) > 1:
            return None, terms, f"{len(hits)} registered rows match {lab.strip()!r} in {fname.strip()}"
        terms.append((hits[0][0], pathlib.Path(fname.strip()).name, hits[0][1]))
        out.append(_norm_ops(expr[pos:m.start()] + head) + repr(hits[0][1]))
        pos = m.end()
    out.append(_norm_ops(expr[pos:]))
    if not terms:
        return None, terms, "no `label [file]` term in the expression"
    src = "".join(out)
    try:
        tree = ast.parse(src, mode="eval")
    except SyntaxError as e:
        return None, terms, f"not an arithmetic expression: {e.msg}"
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            if not (isinstance(node.func, ast.Name) and node.func.id in ("max", "min", "abs")):
                return None, terms, "only max(), min() and abs() may be called"
        elif not isinstance(node, (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant, ast.Name,
                                   ast.Load, ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow,
                                   ast.USub, ast.UAdd, ast.Tuple)):
            return None, terms, f"{type(node).__name__} is not allowed in a derivation"
        elif isinstance(node, ast.Name) and node.id not in ("max", "min", "abs"):
            return None, terms, f"unknown name {node.id!r}"
    try:
        val = float(eval(compile(tree, "<derivation>", "eval"), {"__builtins__": {}},
                         {"max": max, "min": min, "abs": abs}))
    except Exception as e:                                   # ZeroDivisionError, overflow
        return None, terms, f"{type(e).__name__}: {e}"
    return val, terms, ""


def _derivation_cand(better: str, tok: str):
    """The derivation class. A verdict's `better` may name an ARITHMETIC relation over
    registered rows instead of a single row — "A - B", "100 * A / B", "max(A, B)" — and
    the number is traced when that arithmetic reproduces it at the quoted precision.
    Returns a synthetic Cand (rel "derivation", label the expression with its terms'
    values) or None.

    Why this is not a widening of the reader's authority: every term must resolve to a
    row that EXISTS in a committed registered file, so the 1.27.0 rule holds by
    construction — a derivation over a key no script has emitted cannot paint anything.
    The tool already evaluated SDx - SDy for the config constants (build_index's stat
    tier); this makes the same move available to a verdict, which is what removes a
    tranche of script emits: "CEH36 minus CEH4 dist_coast_m" needs no emit at all.

    It can come out FALSE, and must: --selftest proves it."""
    m = _DERIVE_RX.match(better or "")
    if not m:
        return None
    val, terms, fault = _derive_eval(m.group(1))
    if fault or val is None:
        return None
    core = _norm_num(tok).replace(",", "")
    neg = core.startswith("-")
    core = core.lstrip("-+")
    if not any(r == core for r, _f in _renderings(val)):
        return None                       # the arithmetic does not give the quoted number
    if neg and val > 0 or (not neg and val < 0 and not tok.lstrip("+-−") == tok):
        return None
    shown = " ".join(m.group(1).split())
    anc = {"col": [], "file": [], "stat": []}
    return Cand("derivation", f"{shown} = {val:g}", "", val, anc, "", "derived")


_MIRROR_OVERRIDE: pathlib.Path | None = None    # --selftest's fixture chapter


def _mirror_marks(stem: str, wanted: set) -> dict:
    """id -> (number, sentence, section, heading) for the ids wanted in one mirror.

    The id is sha1(number | sentence | offset-in-line) (see _reading_id), so a verdict
    row can be put back on the page it came from WITHOUT the value map: walk every
    number token, re-make the id, keep the ones asked for. That is what makes --queue
    cheap and exact — and it is also the honest limit of it: an id whose SENTENCE has
    been rewritten since the reading pass cannot be found, and is reported missing
    rather than guessed at."""
    if _MIRROR_OVERRIDE is not None:
        mirror = _MIRROR_OVERRIDE
    else:
        try:
            mirror = resolve_doc(stem)
        except SystemExit:
            return {}
    global TEXT_CACHE
    text = mirror.read_text(encoding="utf8")
    TEXT_CACHE = text
    _SENT_CACHE.clear()
    masked = mask_markup(text)
    secs = section_numbers(mirror)
    line_starts = [0] + [m.end() for m in re.finditer("\n", text)]
    scope_map = section_scope(text, secs, mirror.stem)

    def sec_of(pos):
        ln = bisect.bisect_right(line_starts, pos) - 1
        cur = ("", "")
        for hl, num, h in secs:
            if hl <= ln:
                cur = (num, h)
        return cur

    out = {}
    for m in _NUM.finditer(masked):
        s, e = m.start(), m.end()
        sent = " ".join(_sentence(masked, s, e, full=True).split())
        rid = f"{mirror.stem}:{_reading_id(text[s:e], sent, s - masked.rfind(chr(10), 0, s))}"
        if rid in wanted and rid not in out:
            num, head = sec_of(s)
            out[rid] = (text[s:e], sent, num, head,
                        sorted(pathlib.Path(r).name for r in scope_map.get(num, ())))
    return out


def _queue_what(reason: str, better: str) -> str:
    """The quantity as the reader stated it: the needs-emit clause if there is one,
    else the better source, else the reason. September's `what` field."""
    for src in (better, reason):
        m = _NEEDS_EMIT.search(src or "")
        if m:
            txt = (src[m.end():].lstrip(" :;-—") or src).strip()
            while txt.endswith(")") and txt.count(")") > txt.count("("):
                txt = txt[:-1]                  # the clause was cut out of a bracket, not into one
            return " ".join(txt.split())
    return " ".join((better or reason or "").split())


_COMPUTATION = re.compile(r"[^;()]*?(?:[\d.]+\s*[-+*/−×÷]\s*[\d.]+|=\s*[-+−]?[\d.]+)[^;()]*")


def _queue_fields(what: str, reason: str, better: str) -> dict:
    """The computed value, the computation text, the ingredient files, the owning script
    and the proposed key/Well/Era, read out of the reader's prose and out of the
    `label = value [file]` form the reader writes a located value in. Guesses, all of
    them — which is why each is a separate field a session can correct, rather than
    something baked into a key."""
    blob = f"{what} {reason}"
    # "Script 26 should emit … (9 / 1272 = 0.7075 %)": the 26 is the owner, not a value, and
    # 09a_coast_pairs.csv is a file, not a number. Both were read as the computed value until
    # the fixture caught it.
    bare = _INGREDIENT.sub(" ", _SCRIPT_SAYS.sub(" ", what))
    nums = [n.replace("−", "-").replace(",", "") for n in _QUEUE_NUM.findall(bare)]
    eq = re.search(r"=\s*([-+−]?\d[\d,]*(?:\.\d+)?(?:e-?\d+)?)", bare)
    if eq:
        nums = [eq.group(1).replace("−", "-").replace(",", "")] + [n for n in nums if n != eq.group(1)]
    comp = _COMPUTATION.search(what) or _COMPUTATION.search(reason)
    ing = []
    for f in _INGREDIENT.findall(blob):
        if f not in ing:
            ing.append(f)
    key = well = era = owner = ""
    km = re.search(r"(?i)should emit (?:the |a )?(.{3,90}?)(?:\s*[(;]|$)", what)
    if km:
        key = re.sub(r"[^a-z0-9]+", "_", km.group(1).lower()).strip("_")
    bm = _BETTER.match(better or "")
    if bm:
        # "C3 (Western Residual) · beta_1_recharge_max = 5.5142 [07_coeff_05_cluster_ranges.csv]":
        # the quantity is the key-shaped component, the cluster or well is the Well cell, and the
        # file's own numeric prefix names the script that must emit it. That is the September
        # convention ("one row per well/cluster with the Well cell set") read backwards.
        parts = [x.strip() for x in bm.group(1).split("·") if x.strip()]
        owner = re.match(r"(\d{1,2}[a-z]?)_", pathlib.Path(bm.group(3).strip()).name)
        owner = owner.group(1) if owner else ""
        for x in parts:
            if _CLUSTER_TOK.fullmatch(x) or _WELL_TOK.fullmatch(x) or re.fullmatch(r"(?i)(C[1-5])\s*\(.+\)", x):
                well = well or re.sub(r"\s*\(.*\)", "", x)
            elif _ERA_TOK.search(x) or re.fullmatch(r"(?i)(full[_ ]record|annual|monthly|[a-z]{3}-[a-z]{3}.*)", x):
                era = era or x
        cand = [x for x in parts if "_" in x] or [x for x in parts if x not in (well, era)]
        if cand and not key:
            key = re.sub(r"[^a-z0-9]+", "_", cand[-1].lower()).strip("_")
    if not well:
        w = _WELL_TOK.search(what) or _CLUSTER_TOK.search(what)
        well = re.sub(r"\s+", "", w.group(1)) if w else ""
    if not era:
        e = _ERA_TOK.search(what)
        era = e.group(1) if e else ""
    return {"computed": nums[0] if nums else "",
            "computed_values": nums[:6],
            "computation": " ".join(comp.group(0).split()) if comp else "",
            "ingredients": ing,
            "owner_from_file": owner,
            "proposed_key": key,
            "proposed_well": well,
            "proposed_era": era}


def _queue_kind(what: str, reason: str, fields: dict) -> str:
    """derivation / new quantity / description — a GUESS, on the reader's statement of the
    quantity and the reason behind it, with the relation words kept strong because weak ones
    called a third of the 6,880 rows derivations. Martin rules the ones that are not obvious;
    the brief says so.

    derivation: the quantity IS arithmetic over things already committed, so no script
    need emit it — the class that pays for itself.
    description: the sentence is a reading, a band or an order of magnitude, not a number.
    new quantity: something has to emit it."""
    if _DESC_WORDS.search(what):
        return "description"
    blob = f"{what} {reason}"
    if _DERIV_WORDS.search(blob):
        return "derivation"
    if re.search(r"[\d.]+\s*[-+*/−×÷]\s*[\d.]+\s*=", what):
        return "derivation"
    return "new quantity"


def queue(a) -> int:
    """--queue: the emit work list, built from the verdict rows."""
    rv_rows = []
    with READING_VERDICTS.open(encoding="utf8") as fh:
        rv_rows = list(csv.DictReader(fh))
    picked, skipped_bound = [], 0
    for r in rv_rows:
        if r["verdict"] not in QUEUE_VERDICTS and not _NEEDS_EMIT.search(r.get("better") or ""):
            continue
        better, retired = _unwrap_retired(r.get("better", ""))
        if retired and not a.include_retired:
            continue
        reason = r.get("reason", "")
        # "a computed value" means the reader NAMED one: `label = value [file]`, or said
        # "needs emit". A denial whose detail is prose ("'1)' is a list-item marker, not the
        # ARI value") is the reader correcting the MATCHER, and owes no emit — queueing those
        # was the first thing this export got wrong (measured on the 6,880 rows, 2026-11-09).
        if not (_NEEDS_EMIT.search(better) or _NEEDS_EMIT.search(reason) or _BETTER.match(better)):
            continue
        if not _NEEDS_EMIT.search(better) and _better_row_exists_reg(better):
            skipped_bound += 1
            continue                      # the reader already named a committed row: nothing to emit
        picked.append((r, better, retired, reason))
    by_doc: dict[str, set] = defaultdict(set)
    for r, *_ in picked:
        by_doc[r["id"].split(":")[0]].add(r["id"])
    found: dict[str, tuple] = {}
    for stem, ids in sorted(by_doc.items()):
        found.update(_mirror_marks(stem, ids))
    items, missing = [], 0
    for r, better, retired, reason in picked:
        rid = r["id"]
        hit = found.get(rid)
        if hit is None:
            missing += 1
            if not a.include_missing:
                continue
        number, sentence, sec, head, sources = hit or ("", "", "", "", [])
        what = _queue_what(reason, better)
        fields = _queue_fields(what, reason, better)
        script = ""
        m = _SCRIPT_SAYS.search(what) or _SCRIPT_SAYS.search(reason)
        if m:
            script = m.group(1).zfill(2) if m.group(1)[0].isdigit() and len(m.group(1)) == 1 else m.group(1)
        elif fields["owner_from_file"]:
            script = fields["owner_from_file"]          # the located value's own file names its script
        else:
            # the brief: "else the section's declared sources". The section's scope is
            # the set of files it draws on; their scripts are the owners to ask.
            owners = sorted({_script_of("outputs/" + f) or _script_of(f) for f in sources}) if sources else []
            script = "|".join(x for x in owners if x) or "?"
        item = {"id": rid, "doc": rid.split(":")[0], "section": sec, "number": number,
                "script": script, "what": what, "reason": " ".join((reason or "").split()),
                "sentence": sentence}
        if a.schema != "september":
            item.update(fields)
            item.update({"kind": _queue_kind(what, reason, fields), "verdict": r["verdict"],
                         "batch": r.get("batch", ""), "better": better, "retired": retired,
                         "heading": head, "section_sources": sources,
                         "found_in_mirror": hit is not None})
        items.append(item)
    out = pathlib.Path(a.queue)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(items, indent=1, ensure_ascii=False) + "\n", encoding="utf8")
    kinds = collections.Counter(i.get("kind", "?") for i in items)
    print(f"  queue {out} — {len(items)} item(s) from {len(rv_rows)} verdict rows"
          f" (schema {a.schema}; fields {', '.join(QUEUE_SCHEMA_SEPTEMBER)}"
          + ("" if a.schema == "september" else " + the queue fields") + ")")
    for k, n in sorted(kinds.items()):
        print(f"    {k:<14} {n}")
    print(f"    skipped: {skipped_bound} already name a committed row,"
          f" {missing} whose sentence is no longer in the mirror"
          + (" (kept: --include-missing)" if a.include_missing else ""))
    return 0


def _better_row_exists_reg(better: str) -> bool:
    """_better_row_exists on the REGISTERED index rather than the deep one, so the
    queue needs no 30-second CSV walk. Same question: does the better's file hold a
    row under that label?"""
    m = _BETTER.match(better or "")
    return bool(m) and bool(_reg_lookup(m.group(3), m.group(1).rpartition(" · ")[0] or m.group(1)))


def _bind_one(item: dict) -> tuple:
    """(verdict row, note) for one queued item, or (None, why it is refused).

    The match: the proposed key in the owner's report-numbers file, else a row in that
    file whose value renders as the number the document quotes. Two matches is a
    REFUSAL, not a pick — the whole reason the hand-typed re-point CSVs went wrong is
    that a session picked."""
    script = (item.get("script") or item.get("owner_from_file") or "").split("|")[0]
    owner = item.get("owner_file") or (f"{script}_report_numbers.csv" if script and script != "?" else "")
    if not owner:
        return None, "no owner file: the item names no script"
    want = _norm_num(item.get("number") or item.get("computed") or "").replace(",", "").lstrip("-+")
    rows = _reg_lookup(owner, item["proposed_key"]) if item.get("proposed_key") else []
    how = "proposed key, value equal at the quoted precision"
    if rows and want:
        # THE KEY IS NOT ENOUGH. `corr_datum_meandepth` matched
        # datum_frame_corr_datum_meandepth_r = 0.5986 for a sentence quoting n = 66: the key
        # contained the wanted text and the value was never looked at. That is the mispointing
        # trap of CLAUDE.md §5 arriving by another road, and it is why a bind asserts BOTH.
        agree = [(l, v) for l, v in rows if any(r == want for r, _f in _renderings(v))]
        if not agree:
            vals = ", ".join(f"{l} = {v:.6g}" for l, v in rows[:3])
            return None, (f"the key matches in {owner} but the value does not: {vals}"
                          f"{', …' if len(rows) > 3 else ''} against the quoted {item.get('number') or want}")
        rows = agree
    if not rows:
        if not want:
            return None, f"no row for {item.get('proposed_key') or '(no key)'!r} in {owner}, and no quoted number to match on"
        pool = _reg_index().get(pathlib.Path(owner).name, {})
        rows = [(lab, val) for lab, val in pool.values()
                if any(r == want for r, _f in _renderings(val))]
        how = "value equal at the quoted precision"
    if not rows:
        return None, f"no match in {owner} for key {item.get('proposed_key') or '-'!r} or value {item.get('number')}"
    if len(rows) > 1:
        names = ", ".join(sorted(l for l, _ in rows)[:4])
        return None, f"{len(rows)} matches in {owner} ({names}{', …' if len(rows) > 4 else ''}) — refused: a session must say which"
    lab, val = rows[0]
    better = f"{lab} = {val:.6g} [{pathlib.Path(owner).name}]"
    return {"id": item["id"], "verdict": "confirm",
            "reason": f"bound by proof_copy --bind: the quantity the reading pass asked for is emitted"
                      f" ({how}); {item.get('what', '')[:160]}",
            "better": better, "batch": f"bind {dt.date.today().isoformat()}",
            "attribution_read": item.get("better", "")}, how


def bind(a) -> int:
    """--bind: write the verdict row for every queued item whose row is now committed;
    refuse and list the rest."""
    items = json.loads(pathlib.Path(a.bind).read_text(encoding="utf8"))
    if isinstance(items, dict):
        items = items.get("items", [])
    _reg_index()
    bound, refused = [], []
    for it in items:
        row, why = _bind_one(it)
        (bound if row else refused).append((it, row, why))
    existing = reading_verdicts()
    over = sum(1 for it, _r, _w in bound if it["id"] in existing)
    print(f"  bind {a.bind} — {len(items)} item(s): {len(bound)} bound, {len(refused)} refused")
    for it, row, how in bound:
        print(f"    bind  {it['id']}  {row['better']}   ({how})")
    for it, _row, why in refused:
        print(f"    REFUSE {it['id']}  {why}")
    if not bound:
        print("  nothing to write.")
        return 1 if refused else 0
    if a.dry_run:
        print(f"  --dry-run: {len(bound)} row(s) NOT written to {READING_VERDICTS.name}")
        return 0
    with READING_VERDICTS.open("a", encoding="utf8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["id", "verdict", "reason", "better", "batch", "attribution_read"])
        for _it, row, _h in bound:
            w.writerow(row)
    print(f"  wrote {len(bound)} row(s) to {READING_VERDICTS.relative_to(REPO)}"
          f" ({over} id(s) already had a verdict, now overridden by the later row)")
    return 0


def selftest_queue() -> int:
    """The derivation class and --bind's refusals, each proved to come out BOTH ways —
    the shape cite_check --selftest-claims uses: "each new rule must come out true AND
    false on a known table, or the gate is decoration" (J-10's rule: a check names its
    witness). The witness here is a stub registered index, so the cases are
    deterministic and do not move when the pipeline runs."""
    global _REG_INDEX
    keep = _REG_INDEX
    _REG_INDEX = {"09a_report_numbers.csv": {
                      "pair_dist_coast_m ceh36": ("pair_dist_coast_m · CEH36", 1250.0),
                      "pair_dist_coast_m ceh4": ("pair_dist_coast_m · CEH4", 1000.0)},
                  "26_report_numbers.csv": {
                      "msl5_n_annual_valid_with_interp": ("msl5_n_annual_valid_with_interp", 9.0),
                      "msl5_n_annual_valid": ("msl5_n_annual_valid", 1272.0)},
                  "03_report_numbers.csv": {
                      "span c1": ("span · C1 (Lake Edge)", 0.0860589806109756),
                      "span c2": ("span · C2 (Dune)", 0.0399734506709089),
                      "span c3": ("span · C3 (Western Residual)", 0.0860589806109756),
                      "corr_datum_meandepth_r": ("corr_datum_meandepth_r", 0.598649)}}
    D = "09a_report_numbers.csv"
    cases = [
        # (better, token, should it trace?, why)
        (f"derive: pair_dist_coast_m · CEH36 [{D}] - pair_dist_coast_m · CEH4 [{D}]", "250", True,
         "1250 - 1000 = 250, the difference of two committed rows"),
        (f"derive: pair_dist_coast_m · CEH36 [{D}] - pair_dist_coast_m · CEH4 [{D}]", "240", False,
         "the arithmetic gives 250: the denial stands"),
        ("derive: 100 * msl5_n_annual_valid_with_interp [26_report_numbers.csv]"
         " / msl5_n_annual_valid [26_report_numbers.csv]", "0.7", True, "100*9/1272 = 0.7075 -> 0.7"),
        ("derive: 100 * msl5_n_annual_valid_with_interp [26_report_numbers.csv]"
         " / msl5_n_annual_valid [26_report_numbers.csv]", "0.8", False, "0.7075 does not render 0.8"),
        ("derive: max(span · C1 (Lake Edge) [03_report_numbers.csv],"
         " span · C2 (Dune) [03_report_numbers.csv])", "0.0861", True, "a range max over two rows"),
        (f"derive: pair_dist_coast_m · CEH99 [{D}] - pair_dist_coast_m · CEH4 [{D}]", "250", False,
         "a term that no committed row carries cannot paint anything (the 1.27.0 rule)"),
        (f"derive: span [03_report_numbers.csv] - pair_dist_coast_m · CEH4 [{D}]", "250", False,
         "an ambiguous term (two rows match 'span') is refused, not picked"),
        (f"derive: __import__('os') [{D}]", "250", False, "not arithmetic"),
        (f"pair_dist_coast_m · CEH36 = 1250 [{D}]", "1250", False,
         "a plain better is NOT a derivation: _better_cand's own path handles it"),
    ]
    bad = 0
    for better, tok, want, why in cases:
        got = _derivation_cand(better, tok) is not None
        ok = got is want
        bad += not ok
        print(f"  {'ok ' if ok else 'BAD'} derivation {'traces' if want else 'refuses'} @ {tok}: {why}")
    binds = [({"id": "x:1", "script": "09a", "proposed_key": "pair_dist_coast_m · CEH36", "number": "1250"},
              True, "one registered row, key and value both agreeing"),
             ({"id": "x:2", "script": "09a", "proposed_key": "pair_dist_coast_m · CEH99", "number": "9999"},
              False, "no match: refused"),
             ({"id": "x:3", "script": "03", "proposed_key": "span", "number": "0.09"},
              False, "two rows agree on BOTH key and value (span · C1, span · C3): refused"),
             ({"id": "x:4", "script": "?", "proposed_key": "", "number": "1"},
              False, "no owner file: refused"),
             ({"id": "x:5", "script": "03", "proposed_key": "corr_datum_meandepth", "number": "66"},
              False, "the key matches and the VALUE does not (0.5986 against a quoted 66): refused"),
             ({"id": "x:6", "script": "03", "proposed_key": "span", "number": "0.04"},
              True, "the key is ambiguous and the quoted value settles it (span · C2)")]
    for it, want, why in binds:
        row, msg = _bind_one(it)
        ok = (row is not None) is want
        bad += not ok
        print(f"  {'ok ' if ok else 'BAD'} bind {'writes' if want else 'refuses'} {it['id']}: {why}"
              f"{'' if want else ' — ' + str(msg)}")
    _REG_INDEX = keep
    bad += _selftest_live_wiring()
    bad += _selftest_fixture()
    n = len(cases) + len(binds) + 2
    print(f"selftest_queue: {'OK' if not bad else 'FAIL'} — {n} case(s), {bad} bad")
    return 1 if bad else 0


# the live wiring case: the two rows the September batch's finding #6 turned on
# (report8 §3.6.x, "9 of 1272 is 0.7075 %"), which are committed today
LIVE_DERIVATION = ("26_report_numbers.csv", "msl5_n_annual_valid_with_interp", "msl5_n_annual_valid")


def _selftest_live_wiring() -> int:
    """The stub cases above prove the RULE; this one proves the WIRING — that the same
    derivation resolves against the real registered index, over two rows committed in
    outputs/. It fails loudly if those rows are gone, because then the witness has moved
    and someone should look, not because the rule changed."""
    fname, a, b = LIVE_DERIVATION
    ra, rb = _reg_lookup(fname, a), _reg_lookup(fname, b)
    if len(ra) != 1 or len(rb) != 1:
        print(f"  BAD live wiring: {a} / {b} are no longer one registered row each in {fname}"
              f" ({len(ra)} / {len(rb)}) — the witness has moved")
        return 1
    better = f"derive: 100 · {ra[0][0]} [{fname}] / {rb[0][0]} [{fname}]"
    pct = 100 * ra[0][1] / rb[0][1]
    good = _derivation_cand(better, cc.render(pct, 1)) is not None
    wrong = _derivation_cand(better, cc.render(pct + 0.3, 1)) is None
    print(f"  {'ok ' if good and wrong else 'BAD'} live wiring: 100·{a}/{b} = {pct:.4f} %"
          f" traces at {cc.render(pct, 1)} and refuses {cc.render(pct + 0.3, 1)} [{fname}]")
    return 0 if good and wrong else 1


FIXTURE = REPO / "tools" / "fixtures" / "proof_queue"


def _selftest_fixture() -> int:
    """--queue EXECUTED, against a committed fixture: five verdict rows over a four-number
    chapter, and the export compared with tools/fixtures/proof_queue/expected.json.

    This is the acceptance test the J-11 brief asks for, and it is here rather than in the
    task register because T-194's check can only see that the two flags exist (the brief
    says so, §"What T-194's check can and cannot see"). What it witnesses: the three rows
    that owe an emit are exported; the row where the reader was correcting the MATCHER
    ("'1)' is a list-item marker") is not; the row retired on 2026-10-06 is not, unless
    asked for; and each item's id, number, sentence, script, key, Well and kind are the
    committed expected values. `section` is empty here because a section number comes from
    tools/section_map.csv, which has no row for a fixture chapter — the live run resolves
    §3.4, §4.2.3 and the rest.

    NOTE the fixture is NOT the September emits.json. That file was gitignored in a cloud
    clone and is gone; the September FIELD SET is witnessed instead by
    --schema september, against the eight fields recorded in the committed brief
    working/updates/NRG_spec_T96_emits_2026-09-29.md."""
    global READING_VERDICTS, _READ, _REG_INDEX, _MIRROR_OVERRIDE
    keep = (READING_VERDICTS, _READ, _REG_INDEX, _MIRROR_OVERRIDE)
    READING_VERDICTS, _READ, _REG_INDEX = FIXTURE / "verdicts.csv", None, {}
    _MIRROR_OVERRIDE = FIXTURE / "queue_fixture.md"
    out = pathlib.Path(os.environ.get("TMPDIR", "/tmp")) / "proof_queue_fixture.json"
    try:
        queue(argparse.Namespace(queue=str(out), schema="full", include_retired=False,
                                 include_missing=False))
        got = json.loads(out.read_text(encoding="utf8"))
    finally:
        READING_VERDICTS, _READ, _REG_INDEX, _MIRROR_OVERRIDE = keep
    exp_path = FIXTURE / "expected.json"
    if not exp_path.exists():
        print(f"  BAD fixture: {exp_path.relative_to(REPO)} is missing")
        return 1
    want = json.loads(exp_path.read_text(encoding="utf8"))
    if got == want:
        print(f"  ok  --queue reproduces {exp_path.relative_to(REPO)} field for field"
              f" ({len(want)} item(s), {len(want[0]) if want else 0} fields each)")
        return 0
    print(f"  BAD --queue does not reproduce {exp_path.relative_to(REPO)}: "
          f"{len(got)} item(s) against {len(want)}")
    for i, (g, w) in enumerate(zip(got, want)):
        for k in sorted(set(g) | set(w)):
            if g.get(k) != w.get(k):
                print(f"      item {i} field {k}: got {g.get(k)!r}, expected {w.get(k)!r}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
