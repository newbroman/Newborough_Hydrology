<!-- GENERATED LEDGER — do not edit.
     Regenerate with: python3 tools/build_doc_ledger.py -->

# DOC_LEDGER — published PDFs, their source ODTs, and lag state

*Generated from `docs/PDF_MANIFEST.txt` with the live lag state from `tools/export_lag.py`. Living current-state; regenerate, do not hand-edit. `tools/export_lag.py` is the live authority.*

**13 published PDFs** — 0 version-current, 8 lagging, 5 unversioned (mtime-only, not version-tracked).

| Published PDF | Source ODT (recorded) | Built (UTC) | State |
|---|---|---|---|
| `docs/academic_summaries/academic_summary.pdf` | `academic_Summary_v1_58.odt` | 2026-12-28T06:07:43Z | **STALE** |
| `docs/academic_summaries/crynodeb_academaidd.pdf` | `crynodeb_academaidd_v1_43.odt` | 2026-12-28T06:07:45Z | **STALE** |
| `docs/papers/paper_1/PAPER1_SI_methods.pdf` | `PAPER1_SI_methods_v1_63.odt` | 2026-12-27T22:05:22Z | **STALE** |
| `docs/papers/paper_1/Paper1.pdf` | `Paper1_v1_206.odt` | 2026-12-27T22:05:20Z | **STALE** |
| `docs/papers/paper_2/Hollingham_2026_Paper2_amended.pdf` | `Hollingham_2026_Paper2_amended_v89.odt` | 2026-12-27T22:05:21Z | **STALE** |
| `docs/public_summaries/Newborough_Warren_Podsumowanie.pdf` | `public_summary_PL.odt` | 2026-12-27T22:05:16Z | unversioned |
| `docs/public_summaries/Newborough_Warren_Public_Summary.pdf` | `public_summary_EN.odt` | 2026-12-27T22:05:15Z | unversioned |
| `docs/public_summaries/Niwbwrch_Crynodeb_Cyhoeddus.pdf` | `public_summary_CY.odt` | 2026-12-27T22:05:15Z | unversioned |
| `docs/report/Newborough_Methods_Supplement.pdf` | `Newborough_Methods_Supplement_v2_0_258.odt` | 2026-12-28T11:17:34Z | **STALE** |
| `docs/report/Supplementary_Material.pdf` | `Supplementary_Material_v1_106.odt` | 2026-12-27T22:05:11Z | **STALE** |
| `docs/report/report.pdf` | `report.odm+chapters sha256:addbd913d46478b0` | 2026-12-28T11:18:28Z | **STALE** |
| `docs/web_tools/NRG_Web_Tools_Technical_Note.pdf` | `NRG_Web_Tools_Technical_Note.odt` | 2026-12-27T22:05:16Z | unversioned |
| `docs/web_tools/NRG_Web_Tools_User_Manual.pdf` | `NRG_Web_Tools_User_Manual.odt` | 2026-12-27T22:05:16Z | unversioned |

## Authored directly (no source ODT)

*Published PDFs with no ODT to rebuild from — export_lag declares these authored directly.*

- `docs/Glossaries/Dune_Hydrology_Glossary.pdf`
- `docs/Glossaries/Geirfa_Hydroleg_Twyni.pdf`
- `docs/Glossaries/Slownik_Hydrologii_Wydm.pdf`

> `report.pdf` is deliberately **absent** from `PDF_MANIFEST.txt` and from this ledger: it is built from the `report.odm` master via `tools/export_master_pdf.py`, not `build_pdfs.sh`. See the project working rules.

*Generated 2027-01-02 by `tools/build_doc_ledger.py` v1.3.1.*
