"""
utils/well_sets.py — the well groupings Paper M uses in place of clusters (D-362).

D-362 (Martin, 2026-12-02: "Have paper M cluster free"): Paper M reports every result per well, by land cover where
a grouping is needed, or for a set of wells named by location. This module is that grouping, in one place:

    all             every well in the frame
    open_dune       Land_Cover == "open"   (03_master_data.csv)
    forest          Land_Cover == "forest"
    main_forest     config.WELLSET_MAIN_FOREST     (named by location; the nine wells of C4)
    coastal_forest  config.WELLSET_COASTAL_FOREST  (named by location; five cluster-level C3f wells, former C5)
    open43          config.OPEN_SET_NAME (D-392 (2)): open dune AND first read on or before config.OPEN_SET_FIRST_READ_BY;
                    yielded by well_sets() only when asked (with_open_set=True), so no existing loop gains a set

    open_set_wells()        the open set's well names (lower case), the ONE rule every step reads (D-392)
    open_set_edge_flags()   {well: True/False} for the open set, D-349 (8)'s edge rule (D-392 (3): kept and marked)

    for name, sub in well_sets(df, name_col="Well"):
        ...

No cluster membership is read. A frame's well names are matched case-insensitively.
"""
from __future__ import annotations

__version__ = "1.2.0"  # 2026-12-29 (changelog 2026-12-29e; D-393; Martin 2026-12-29: the paper on the 43 open wells, NW11 in the main forest, "balance level model throughout"): paper_m_sets(), the sets Paper M's redrawn figures use: the open set and the main forest of ten wells. Was "1.1.0"  # 2026-12-29 (changelog 2026-12-29b; D-392 (2)-(3)): open_set_wells(), open_set_first_read(), open_set_edge_flags() and an opt-in open43 set in well_sets(); the open set Paper M is defined on, from config.OPEN_SET_*. Additive: well_sets() yields what it did unless with_open_set=True. Was "1.0.0"  # Hollingham (2026) — 2026-12-03. First issue (J-40, D-362).

import pandas as pd

from utils.config import (WELLSET_MAIN_FOREST, WELLSET_MAIN_FOREST_10, WELLSET_COASTAL_FOREST, OPEN_SET_NAME, OPEN_SET_LAND_COVER,
                          OPEN_SET_FIRST_READ_BY)
from utils.paths import INT_MASTER_DATA, INT_WELLS_ALL, INT_OBSERVATION_STATES

WELL_SET_ORDER = ("all", "open_dune", "forest", "main_forest", "coastal_forest")
WELL_SET_LABELS = {"all": "All wells", "open_dune": "Open dune", "forest": "Pine forest",
                   "main_forest": "Main forest", "coastal_forest": "Coastal forest"}


def _norm(x) -> str:
    return str(x).strip().lower()


def land_cover() -> dict[str, str]:
    """{well (lower case): 'open' | 'forest'} from 03_master_data.csv."""
    md = pd.read_csv(INT_MASTER_DATA)
    return {_norm(w): str(lc) for w, lc in zip(md["Name_Original"], md["Land_Cover"])}


def well_sets(df: pd.DataFrame, name_col: str = "Well", with_open_set: bool = False):
    """Yield (set name, rows of df) in WELL_SET_ORDER. Rows whose well has no land cover fall only in 'all'.
    with_open_set=True (1.1.0, D-392) yields config.OPEN_SET_NAME last, the rows of open_set_wells()."""
    names = df[name_col].map(_norm)
    lc = names.map(land_cover())
    yield "all", df
    yield "open_dune", df[lc == "open"]
    yield "forest", df[lc == "forest"]
    yield "main_forest", df[names.isin(set(WELLSET_MAIN_FOREST))]
    yield "coastal_forest", df[names.isin(set(WELLSET_COASTAL_FOREST))]
    if with_open_set:
        yield OPEN_SET_NAME, df[names.isin(set(open_set_wells()))]


def open_set_first_read() -> dict[str, str]:
    """{well (lower case): first read month 'YYYY-MM'} at every well in 01_wells_all, counted as Script 48's 48_11
    first_month_read counts it: the first non-blank level once the inferred-dry months are blanked (D-374, D-378)."""
    lev = pd.read_csv(INT_WELLS_ALL, index_col=0)
    lev.index = pd.to_datetime(lev.index)
    st = pd.read_csv(INT_OBSERVATION_STATES, index_col=0, parse_dates=True)
    st.columns = [_norm(c) for c in st.columns]
    out = {}
    for c in lev.columns:
        k = _norm(c).replace(" ", "")
        h = lev[c].copy()
        if k in st.columns:
            h.loc[st.index[st[k].isin(("dry_inferred",))].intersection(h.index)] = float("nan")
        h = h.dropna()
        if len(h):
            out[k] = h.index.min().strftime("%Y-%m")
    return out


def open_set_wells(_cache: dict = {}) -> tuple[str, ...]:
    """D-392 (2): THE open set Paper M is defined on (config.OPEN_SET_NAME): the reference wells (03_master_data) whose
    land cover is config.OPEN_SET_LAND_COVER and whose first read month (open_set_first_read) is on or before
    config.OPEN_SET_FIRST_READ_BY. Lower-case well names, sorted. Every step reads the set here; none keeps a list."""
    if "w" not in _cache:
        lc = land_cover()
        first = open_set_first_read()
        _cache["w"] = tuple(sorted(w for w, c in lc.items()
                                   if c == OPEN_SET_LAND_COVER and first.get(w.replace(" ", ""), "9999-99") <= OPEN_SET_FIRST_READ_BY))
    return _cache["w"]


def open_set_edge_flags() -> dict[str, bool]:
    """D-392 (3): edge wells are kept in the open set and MARKED. The mark is D-349 (8)'s edge rule
    (utils/cluster_series.is_edge: within config.LANDCOVER_EDGE_M of the 2017 clearfell or the 1995 broadleaf restock),
    the only edge definition the pipeline has; what counts as an edge well for Paper M is left to Martin (D-392 (3))."""
    from utils.cluster_series import is_edge
    return {w: bool(is_edge(w)) for w in open_set_wells()}


def paper_m_sets() -> list[tuple[str, tuple[str, ...]]]:
    """D-393: [(label, wells)] as Paper M's redraft groups them: the open set of D-392, then the forest it is applied to
    (the main forest of ten wells, NW11 included, and the coastal forest). WMC3, felled in December 2017, is in none."""
    return [("Open dune", open_set_wells()), ("Main forest", tuple(WELLSET_MAIN_FOREST_10)),
            ("Coastal forest", tuple(WELLSET_COASTAL_FOREST))]
