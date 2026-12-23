"""Paths shared by the UKCP18 derivation scripts in tools/ukcp18/ (see data/ukcp18/README.md).

Version 1.0.0 - Hollingham (2026) - 2026-12-23. First issue (changelog 2026-12-23c, D-383 (5); Martin: "yes,
publish the UKCP 18-factor file and its derivation scripts"). The scripts were written on 2026-12-20 for the
UKCP18 re-derivation (D-382) and run from src/ with paths given on the command line; published, they find the
repository from their own location and default every path, so each can be run from anywhere.

    NRG_UKCP18_NC_DIR   the downloaded CEDA NetCDF files (any layout; read recursively). Not published:
                        data/ukcp18/URLS.txt lists them and data/ukcp18/SHA256SUMS gives their SHA-256.
    NRG_UKCP18_WORK     the run's intermediate files (the extracted .npz, the pickles); default
                        scratch/ukcp18_derivation/, which git ignores.

The small CSVs go to data/ukcp18/derivation/ and the factor file to data/ukcp18/, the committed copies, so a
re-run that reproduces them leaves `git status` clean.
"""
import os
import sys
from pathlib import Path

__version__ = "1.0.0"

REPO = Path(__file__).resolve().parents[2]
SRC = REPO / "src"
DATA = REPO / "data" / "ukcp18"
DERIV = DATA / "derivation"                                   # the derivation's small CSVs (published)
FACTORS = DATA / "ukcp18_b8110_sample_factors.csv"            # the factor file Script 50b reads (published)
WORK = Path(os.environ.get("NRG_UKCP18_WORK", REPO / "scratch" / "ukcp18_derivation")).resolve()
NPZ = WORK / "ukcp18_wales.npz"                               # extract_ukcp18.py's output


def nc_dir():
    d = os.environ.get("NRG_UKCP18_NC_DIR")
    if not d:
        sys.exit("set NRG_UKCP18_NC_DIR to the folder holding the CEDA NetCDF files (data/ukcp18/URLS.txt)")
    return Path(d).resolve()


def use_src():
    """Import the pipeline's own modules (utils.config, utils.paths, 01_data_prep, 50b_datum_bases) as the
    scripts did when run from src/."""
    sys.path.insert(0, str(SRC))
    os.chdir(SRC)
    WORK.mkdir(parents=True, exist_ok=True)
    DERIV.mkdir(parents=True, exist_ok=True)
