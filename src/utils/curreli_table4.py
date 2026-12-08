"""curreli_table4 — Curreli et al. (2013) Table 4 and the inputs of Script 26's community pass (T-63, Note S12).

Supplementary Note S12 specifies community reference values for the spring metric on Curreli's own quadrats, gated
by a reproduction of her Table 4 (four-year mean annual minimum and maximum per NVC community). This module holds
what that pass needs and nothing else, so that only Script 26 imports it: a change to config.py changes every
pipeline step's code signature (tools/code_signature.py) and so forces a full run for one script's constants.

The values below are typed from the paper: Curreli, A., Wallace, H., Freeman, C., Hollingham, M., Stratford, C.,
Johnson, H., Jones, L. (2013), Eco-hydrological requirements of dune slack vegetation and the implications of
climate change, Science of the Total Environment 443, 910-919; Table 4, "Summary environmental parameters for core
quadrats (n=139) and core plus transitional quadrats (n=233)", read from literature/curreli_2013_dune_slack_
ecohydrology.pdf (pdftotext -layout, 2026-12-08). Water levels in metres relative to the ground, negative below;
"Hydrological parameters are calculated averages over 4 years" (2006-09, a 1 June - 31 May year).
"""
from __future__ import annotations

from pathlib import Path

__version__ = "1.0.0"  # Hollingham (2026) - 2026-12-08 (T-63; Martin 2026-12-08: "Laurence has released it: build the
#   Script 26 pass for 2010 now (the input goes into the private data folder like Ecohydrology_dataset.xlsx)").

# The classification: Angela Curreli's 2010 NVC match per permanent quadrat, as Laurence Jones sent it on 2026-10-14
# (AngelaQuadsNVCtoMartin_2026-10-14.xlsx; the data block as text, one line per quadrat: "ident top/group"). Tracked by
# the PRIVATE repository, like data/Ecohydrology_dataset.xlsx (CLAUDE.md §4g); the public .gitignore names it. The
# per-quadrat classes never leave the private side; the pass publishes community statistics only.
CURRELI_NVC_FILE = Path(__file__).resolve().parents[2] / "data" / "curreli_2010_nvc_quadrats.txt"
# The pass's committed table (community statistics only; no per-quadrat class). Named here rather than in paths.py
# for the same reason as the constants: one script's output should not seed a full run.
OUT_COMMUNITY_REFERENCE = (Path(__file__).resolve().parents[2] / "outputs" / "26_van_willegen_msl"
                           / "26_community_reference_values.csv")

# The reproduction test (Note S12.5): agreement when |pipeline mean - Curreli mean| <= this many of Curreli's
# standard errors, for every community both datasets populate.
CURRELI_REPRO_N_SE = 2.0

# The four-year window of Table 4 in the pipeline's hydrological years (Note S12.5: Curreli's 2006-09 is hydrological
# years 2007-2010 at these piezometers, the earliest window with every summer month present).
CURRELI_WINDOW_END = 2010
CURRELI_WINDOW_YEARS = 4

# Table 4, CORE good-quality vegetation: community -> (n, min_mean, min_se, min_lo, min_hi,
#                                                         max_mean, max_se, max_lo, max_hi)
TABLE4_CORE = {
    "SD15b": (15, -0.61, 0.020, -0.69, -0.51, 0.21, 0.018, 0.12, 0.29),
    "SD14b": (28, -0.62, 0.016, -0.78, -0.53, 0.17, 0.027, -0.07, 0.32),
    "SD14c": (47, -0.70, 0.020, -0.90, -0.41, 0.00, 0.022, -0.21, 0.22),
    "SD14d": (35, -0.75, 0.014, -0.88, -0.62, 0.02, 0.016, -0.12, 0.18),
    "SD16":  (14, -0.98, 0.059, -1.57, -0.81, -0.25, 0.061, -0.82, -0.02),
    "SD17":  (7, -0.75, 0.034, -0.85, -0.58, 0.09, 0.032, -0.01, 0.25),
}
# Table 4, CORE AND TRANSITIONAL vegetation, by community group (SD8 excluded by Curreli).
TABLE4_CORE_TRANS = {
    "SD15": (32, -0.64, 0.015, -0.79, -0.51, 0.16, 0.020, -0.09, 0.29),
    "SD14": (165, -0.73, 0.014, -1.41, -0.41, 0.02, 0.014, -0.48, 0.32),
    "SD16": (29, -0.98, 0.050, -1.57, -0.77, -0.22, 0.043, -0.82, -0.02),
}
TABLE4_FIELDS = ("n", "min_mean", "min_se", "min_lo", "min_hi", "max_mean", "max_se", "max_lo", "max_hi")


def group_of(code: str) -> str:
    """The community group of an NVC code for the core-and-transitional columns: SD15b -> SD15, SD14c -> SD14."""
    c = str(code).strip()
    return c[:4] if c.startswith("SD") and len(c) >= 4 else c
