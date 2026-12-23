"""Extract the Wales series from the UKCP18 land-prob country files into one npz (step 1 of 5; data/ukcp18/README.md).

    NRG_UKCP18_NC_DIR=<folder of .nc files> python3 tools/ukcp18/extract_ukcp18.py [NC_DIR [OUT.npz]]

Needs numpy and netCDF4, which the pipeline's venv does not carry: install netCDF4 outside it
(`python3 -m pip install --target <dir> netCDF4`, then `PYTHONPATH=<dir>`), as data/waves/era5_to_csv.py does for h5py.
Default output: $NRG_UKCP18_WORK/ukcp18_wales.npz (scratch/ukcp18_derivation/ unless set).

Version 1.0.0 - Hollingham (2026) - 2026-12-23. Published from the 2026-12-20 re-derivation (D-382) unchanged in
method (changelog 2026-12-23c, D-383 (5); Martin: "yes, publish the UKCP 18-factor file and its derivation
scripts"); the input folder and the output path now default through _common.py instead of being required.
"""
import sys, glob, os
import numpy as np
import netCDF4 as nc

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common as C  # noqa: E402

__version__ = "1.0.0"

root = sys.argv[1] if len(sys.argv) > 1 else str(C.nc_dir())
out = sys.argv[2] if len(sys.argv) > 2 else str(C.NPZ)
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
res = {}
for f in sorted(glob.glob(os.path.join(root, "**", "*.nc"), recursive=True)):
    d = nc.Dataset(f)
    var = os.path.basename(f).split("_")[0]
    regs = [x.strip() for x in nc.chartostring(d["geo_region"][:])]
    iw = regs.index("Wales")
    b, kind, freq = d.baseline_period, d.prob_data_type, d.frequency
    x = np.asarray(d[var][:, iw, :], dtype=float)              # time x (percentile|sample)
    t = d["time_bnds"][:]
    lo = nc.num2date(t[:, 0], d["time"].units)
    hi = nc.num2date(t[:, 1], d["time"].units)
    key = f"{var}|{b}|{d.time_slice_type}|{kind}|{freq}"
    res[key + "|data"] = x
    res[key + "|start"] = np.array([a.year for a in lo])
    res[key + "|end"] = np.array([h.year for h in hi])
    if freq == "mon":
        res[key + "|month"] = np.asarray(d["month_number"][:])
    else:
        res[key + "|season"] = np.array([s.strip() for s in nc.chartostring(d["season"][:])])
    if kind == "cdf":
        res[key + "|pct"] = np.asarray(d["percentile"][:])
    res[key + "|units"] = np.array(d[var].units)
np.savez_compressed(out, **res)
print(len(res), "arrays ->", out)
