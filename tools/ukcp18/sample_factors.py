"""Per-sample seasonal factors (b8110 joint samples, Wales RCP8.5) for the pipeline, plus a check that the falls
from this CSV reproduce pet_methods_side_by_side.csv (step 5 of 5; data/ukcp18/README.md).

    venv/bin/python3 tools/ukcp18/sample_factors.py [NPZ OUT_DIR CSV]

Writes data/ukcp18/ukcp18_b8110_sample_factors.csv, the file Script 50b reads (paths.UKCP18_SAMPLE_FACTORS).
Given the three arguments: the npz, a folder holding joint_res.pkl, coef_model_{a,b}.csv and
pet_methods_side_by_side.csv, and the CSV path to write, as before.

Version 1.0.0 - Hollingham (2026) - 2026-12-23. Published from the 2026-12-20 re-derivation (D-382) unchanged in
method (changelog 2026-12-23c, D-383 (5); Martin: "yes, publish the UKCP 18-factor file and its derivation
scripts"). Was run from src/ with every path on the command line; now runs from anywhere, paths defaulting
through _common.py: the npz and pickle from the work folder, the CSVs in data/ukcp18/derivation/, the factor file
to data/ukcp18/.
"""
import sys, os, runpy, pickle
import numpy as np
import pandas as pd

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import _common as C  # noqa: E402

__version__ = "1.0.0"

if len(sys.argv) > 3:
    NPZ, OUT, CSV = (os.path.abspath(a) for a in sys.argv[1:4])
    WORK = OUT
else:
    NPZ, OUT, CSV, WORK = str(C.NPZ), str(C.DERIV), str(C.FACTORS), str(C.WORK)
# reuse thornthwaite_future.py's functions and arrays (it also rewrites pet_methods_side_by_side.csv identically)
sys.argv = [sys.argv[0], NPZ, OUT] if len(sys.argv) > 3 else [sys.argv[0]]
g = runpy.run_path(os.path.join(here, "thornthwaite_future.py"), run_name="tf")
joint = pickle.load(open(os.path.join(WORK, "joint_res.pkl"), "rb"))
rows = []
for ep, y0 in g["EPOCHS"].items():
    dT = g["block"]("tasAnom", y0)[g["months"] - 1].T
    T1 = g["T0"][None, :] + dT
    res = joint[("b8110", ep)]
    d = {"epoch": ep, "sample": np.arange(3000), "sP_w": res[("P", "winter")], "sP_s": res[("P", "summer")]}
    for lab, I in (("thornthwaite_I_baseline", np.broadcast_to(g["I0"], T1.shape)), ("thornthwaite_I_recomputed", g["heat_index"](T1))):
        S12 = g["clim12"](g["thorn"](T1, I))
        for s, c in (("winter", "w"), ("summer", "s")):
            ii = [m - 1 for m in g["SEAS"][s]]
            d[f"sPET_{c}_{lab}"] = S12[:, ii].sum(1) / g["B12"][ii].sum()
    for lab, k in (("oudin", "PET_oudin"), ("pm", "PET_pm_THR")):
        d[f"sPET_w_{lab}"], d[f"sPET_s_{lab}"] = res[(k, "winter")], res[(k, "summer")]
    rows.append(pd.DataFrame(d))
df = pd.concat(rows, ignore_index=True)
os.makedirs(os.path.dirname(CSV), exist_ok=True)
df.to_csv(CSV, index=False, float_format="%.6f")
# check: falls and PET percentiles from the written CSV against the side-by-side table
f = pd.read_csv(CSV)
tab = pd.read_csv(os.path.join(OUT, "pet_methods_side_by_side.csv"))
KEYS = ("sP_w", "sP_s", "sPET_w", "sPET_s")
CA = pd.read_csv(os.path.join(OUT, "coef_model_a.csv"), index_col=0)[list(KEYS)].values
CB = pd.read_csv(os.path.join(OUT, "coef_model_b.csv"), index_col=0)[list(KEYS)].values
worst = 0.0
for ep in ("2050s", "2080s"):
    x = f[f.epoch == ep]
    for lab, tl in (("thornthwaite_I_baseline",) * 2, ("thornthwaite_I_recomputed",) * 2, ("oudin", "PET_oudin"), ("pm", "PET_pm_THR")):
        X = np.vstack([x.sP_w, x.sP_s, x[f"sPET_w_{lab}"], x[f"sPET_s_{lab}"]]) - 1
        fa, fb = np.median(CA @ X, axis=0), np.median(CB @ X, axis=0)
        t = tab[(tab.epoch == ep) & (tab.pet == tl)].iloc[0]
        for q in (10, 50, 90):
            for name, v in ((f"fixed_p{q}", np.percentile(fa, q)), (f"fitted_p{q}", np.percentile(fb, q)),
                            (f"pet_winter_p{q}", np.percentile(x[f"sPET_w_{lab}"], q)), (f"pet_summer_p{q}", np.percentile(x[f"sPET_s_{lab}"], q))):
                worst = max(worst, abs(v - t[name]))
        print(ep, lab, "fixed p50 %.4f (table %.4f)  fitted p50 %.4f (table %.4f)" % (np.percentile(fa, 50), t.fixed_p50, np.percentile(fb, 50), t.fitted_p50))
print("rows", len(f), "max |CSV - table| over PET and fall p10/p50/p90:", worst)
