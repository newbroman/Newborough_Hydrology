"""
utils/well_sets.py — the well groupings Paper M uses in place of clusters (D-362).

D-362 (Martin, 2026-12-02: "Have paper M cluster free"): Paper M reports every result per well, by land cover where
a grouping is needed, or for a set of wells named by location. This module is that grouping, in one place:

    all             every well in the frame
    open_dune       Land_Cover == "open"   (03_master_data.csv)
    forest          Land_Cover == "forest"
    main_forest     config.WELLSET_MAIN_FOREST     (named by location; the nine wells of C4)
    coastal_forest  config.WELLSET_COASTAL_FOREST  (named by location; five cluster-level C3f wells, former C5)

    for name, sub in well_sets(df, name_col="Well"):
        ...

No cluster membership is read. A frame's well names are matched case-insensitively.
"""
from __future__ import annotations

__version__ = "1.0.0"  # Hollingham (2026) — 2026-12-03. First issue (J-40, D-362).

import pandas as pd

from utils.config import WELLSET_MAIN_FOREST, WELLSET_COASTAL_FOREST
from utils.paths import INT_MASTER_DATA

WELL_SET_ORDER = ("all", "open_dune", "forest", "main_forest", "coastal_forest")
WELL_SET_LABELS = {"all": "All wells", "open_dune": "Open dune", "forest": "Pine forest",
                   "main_forest": "Main forest", "coastal_forest": "Coastal forest"}


def _norm(x) -> str:
    return str(x).strip().lower()


def land_cover() -> dict[str, str]:
    """{well (lower case): 'open' | 'forest'} from 03_master_data.csv."""
    md = pd.read_csv(INT_MASTER_DATA)
    return {_norm(w): str(lc) for w, lc in zip(md["Name_Original"], md["Land_Cover"])}


def well_sets(df: pd.DataFrame, name_col: str = "Well"):
    """Yield (set name, rows of df) in WELL_SET_ORDER. Rows whose well has no land cover fall only in 'all'."""
    names = df[name_col].map(_norm)
    lc = names.map(land_cover())
    yield "all", df
    yield "open_dune", df[lc == "open"]
    yield "forest", df[lc == "forest"]
    yield "main_forest", df[names.isin(set(WELLSET_MAIN_FOREST))]
    yield "coastal_forest", df[names.isin(set(WELLSET_COASTAL_FOREST))]
