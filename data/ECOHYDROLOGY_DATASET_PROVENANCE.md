# `data/Ecohydrology_dataset.xlsx`: provenance and licence

The Dune slack Ecohydrology Dataset (van Willegen et al., 2024), read by Script 26. **Held in the private
repository and not redistributed here** (Martin, 2026-12-24: "Declare it; keep it private"); a re-runner obtains it
from its own archive and puts it at `data/Ecohydrology_dataset.xlsx`. This note is public so that the input is
declared where the code that reads it is.

- In the private store since 2026-10-01 (D-227). The public `.gitignore` keeps it out of this repository (`*.xls*`).
- Read only by `src/26_van_willegen_msl.py`, through `paths.DATA_ELLENBERG_EXT`: the Ellenberg-F cross-validation
  (sheets `meanEbF` and `Hydrology_metric_YearB`) and Pass 7b, the reproduction of van Willegen's published spring
  levels (sheet `Hydrology_metric_YearB`), whose per-quadrat datum offsets the quadrat bands and the Curreli passes
  use. Each pass skips with a warning when the file is absent, so a clone without it runs the rest of Script 26 and
  does not produce those outputs.
- Declared in Script 26's SCRIPT_LEDGER Consumes cell from 2026-12-24, so the pipeline records it in
  `outputs/pipeline_provenance.json` and the paper route pages list it among their raw inputs.

## Source

| | |
|---|---|
| **Dataset** | van Willegen, L. et al. (2024). *Dune slack Ecohydrology Dataset*. Mendeley Data, V1 |
| **DOI** | [10.17632/p4xvb6xxp9.1](https://doi.org/10.17632/p4xvb6xxp9.1) |
| **Licence** | **CC BY 4.0**, as the Mendeley Data page states (read 2026-12-24). Redistribution with attribution would be allowed; it is kept private by choice, not because the licence requires it |
| **Sheets** | `Hydrology_metric_yearA`, `Hydrology_metric_YearB`, `Hydrology_metric_YearC`, `meanEbF` |
| **File held** | 438,444 bytes; sha256 `19a39b61551ac343e59cb205876282e7221f823d48b78f017e12ca19be3de849` (2026-12-24) |

The author list differs between sources: the report's reference list gives nine authors (van Willegen, Wallace,
Curreli, Dwyer, Ratcliffe, Jones, Williams, Hollingham, Jones), and the Mendeley page, read 2026-12-24, gives six
(van Willegen, Wallace, Hollingham, Curreli, Ratcliffe, Jones). The citation should follow the archive once that is
checked.
