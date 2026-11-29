<!-- GENERATED LEDGER — do not edit.
     Regenerate with: python3 tools/build_doc_ledger.py -->

# DOC_LEDGER — published PDFs, their source ODTs, and lag state

*Generated from `docs/PDF_MANIFEST.txt` with the live lag state from `tools/export_lag.py`. Living current-state; regenerate, do not hand-edit. `tools/export_lag.py` is the live authority.*

**13 published PDFs** — 3 version-current, 5 lagging, 5 unversioned (mtime-only, not version-tracked).

| Published PDF | Source ODT (recorded) | Built (UTC) | State |
|---|---|---|---|
| `docs/academic_summaries/academic_summary.pdf` | `academic_Summary_v1_44.odt` | 2026-11-28T14:55:36Z | current |
| `docs/academic_summaries/crynodeb_academaidd.pdf` | `crynodeb_academaidd_v1_34.odt` | 2026-11-28T14:55:38Z | current |
| `docs/papers/paper_1/PAPER1_SI_methods.pdf` | `PAPER1_SI_methods_v1_47.odt` | 2026-11-28T14:55:43Z | **STALE** |
| `docs/papers/paper_1/Paper1.pdf` | `Paper1_v1_117.odt` | 2026-11-28T14:55:42Z | **STALE** |
| `docs/papers/paper_2/Hollingham_2026_Paper2_amended.pdf` | `Hollingham_2026_Paper2_amended_v56.odt` | 2026-11-28T14:55:43Z | current |
| `docs/public_summaries/Newborough_Warren_Podsumowanie.pdf` | `public_summary_PL.odt` | 2026-10-10T16:14:45Z | unversioned |
| `docs/public_summaries/Newborough_Warren_Public_Summary.pdf` | `public_summary_EN.odt` | 2026-10-10T16:14:44Z | unversioned |
| `docs/public_summaries/Niwbwrch_Crynodeb_Cyhoeddus.pdf` | `public_summary_CY.odt` | 2026-10-10T16:14:45Z | unversioned |
| `docs/report/Newborough_Methods_Supplement.pdf` | `Newborough_Methods_Supplement_v2_0_153.odt` | 2026-11-28T14:55:32Z | **STALE** |
| `docs/report/Supplementary_Material.pdf` | `Supplementary_Material_v1_71.odt` | 2026-11-28T14:55:35Z | **STALE** |
| `docs/report/report.pdf` | `report.odm+chapters sha256:87c6213d1550bf73` | 2026-11-28T14:57:02Z | **STALE** |
| `docs/web_tools/NRG_Web_Tools_Technical_Note.pdf` | `NRG_Web_Tools_Technical_Note.odt` | 2026-11-23T14:45:30Z | unversioned |
| `docs/web_tools/NRG_Web_Tools_User_Manual.pdf` | `NRG_Web_Tools_User_Manual.odt` | 2026-11-23T14:45:30Z | unversioned |

## Authored directly (no source ODT)

*Published PDFs with no ODT to rebuild from — export_lag declares these authored directly.*

- `docs/Glossaries/Dune_Hydrology_Glossary.pdf`
- `docs/Glossaries/Geirfa_Hydroleg_Twyni.pdf`
- `docs/Glossaries/Slownik_Hydrologii_Wydm.pdf`

> `report.pdf` is deliberately **absent** from `PDF_MANIFEST.txt` and from this ledger: it is built from the `report.odm` master via `tools/export_master_pdf.py`, not `build_pdfs.sh`. See the project working rules.

*Generated 2026-11-29 by `tools/build_doc_ledger.py` v1.2.0.*
