"""Summer sustained level fall under alternative UKCP18 multipliers, through Script 50b's own E7 function
(projection_by_datum) restricted to the project datum. The response is linear in (s - 1), so each well's four
coefficients come from unit perturbations; every scenario (and each of 3000 joint samples) is then exact.
(Step 3 of 5; data/ukcp18/README.md.)

    venv/bin/python3 tools/ukcp18/project_fall.py [OUT_DIR]

Reads joint_res.pkl from the work folder; writes summer_fall.csv and coef_model_{a,b}.csv to
data/ukcp18/derivation/. Given OUT_DIR, it reads and writes there, as before.

Version 1.0.0 - Hollingham (2026) - 2026-12-23. Published from the 2026-12-20 re-derivation (D-382) unchanged in
method (changelog 2026-12-23c, D-383 (5); Martin: "yes, publish the UKCP 18-factor file and its derivation
scripts"). Was run from src/ with every path on the command line; now runs from anywhere, paths defaulting
through _common.py: joint_res.pkl from the work folder, the CSVs to data/ukcp18/derivation/.
"""
import sys, os, pickle, importlib.util
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common as C  # noqa: E402

__version__ = "1.0.0"

OUT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else str(C.DERIV)
WORK = OUT if len(sys.argv) > 1 else str(C.WORK)
C.use_src()
spec = importlib.util.spec_from_file_location("s50b", "50b_datum_bases.py")
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
from utils.config import DRAINAGE_DATUM, UKCP18_SCENARIOS as CUR  # noqa: E402

KEYS = ("sP_w", "sP_s", "sPET_w", "sPET_s")
basis = {k: {kk: (2.0 if kk == k else 1.0) for kk in KEYS} for k in KEYS}
basis.update({f"cur_{e}": v for e, v in CUR.items()})
s.UKCP18_SCENARIOS = basis
s.datum_grid = lambda: np.array([float(DRAINAGE_DATUM)])
lev, lev_cols, cl, master = s.load_inputs()
locs = pd.read_csv(s.INT_LOCATIONS)
loc_forest = {s.normalize_well_name(n): bool(f) for n, f in zip(locs["Name"], locs["in_forest"])}
pr = s.projection_by_datum(lev, lev_cols, cl, master, loc_forest, mhw={})
pr = pr[pr.season == "summer"]
A = pr.pivot(index="well", columns="scenario", values="fall_model_a_m")
B = pr.pivot(index="well", columns="scenario", values="fall_model_b_m")
CA, CB = A[list(KEYS)].values, B[list(KEYS)].values          # (wells, 4): fall per unit (s - 1)
print("wells", len(A), "datum", DRAINAGE_DATUM)
for e, v in CUR.items():
    x = np.array([v[k] - 1 for k in KEYS])
    print(f"check {e}: Model A median {np.median(CA @ x):.4f} (E7 direct {A[f'cur_{e}'].median():.4f}); "
          f"Model B {np.median(CB @ x):.4f} (direct {B[f'cur_{e}'].median():.4f})")

joint = pickle.load(open(os.path.join(WORK, "joint_res.pkl"), "rb"))
rows = []
for (b, ep), res in joint.items():
    for pet in ("PET_oudin", "PET_pm_THR"):
        X = np.vstack([res[("P", "winter")], res[("P", "summer")], res[(pet, "winter")], res[(pet, "summer")]]) - 1  # (4, 3000)
        fa = np.median(CA @ X, axis=0)                          # site median per sample
        fb = np.median(CB @ X, axis=0)
        med = np.array([np.median(res[("P", "winter")]), np.median(res[("P", "summer")]),
                        np.median(res[(pet, "winter")]), np.median(res[(pet, "summer")])]) - 1
        rows.append(dict(baseline=b, epoch=ep, pet=pet,
                         **{f"A_p{q}": float(np.percentile(fa, q)) for q in (10, 50, 90)},
                         **{f"B_p{q}": float(np.percentile(fb, q)) for q in (10, 50, 90)},
                         A_at_median_multipliers=float(np.median(CA @ med)), B_at_median_multipliers=float(np.median(CB @ med)),
                         mult_median=" ".join(f"{1 + m:.3f}" for m in med)))
    # P from UKCP18, PET as the project now applies it (current multiplier) — isolates the PET choice
    X = np.vstack([res[("P", "winter")], res[("P", "summer")],
                   np.full(3000, CUR[ep]["sPET_w"]), np.full(3000, CUR[ep]["sPET_s"])]) - 1
    rows.append(dict(baseline=b, epoch=ep, pet="current_PET_multipliers",
                     **{f"A_p{q}": float(np.percentile(np.median(CA @ X, axis=0), q)) for q in (10, 50, 90)},
                     **{f"B_p{q}": float(np.percentile(np.median(CB @ X, axis=0), q)) for q in (10, 50, 90)}))
df = pd.DataFrame(rows)
df.to_csv(os.path.join(OUT, "summer_fall.csv"), index=False)
pd.DataFrame(CA, index=A.index, columns=KEYS).to_csv(os.path.join(OUT, "coef_model_a.csv"))
pd.DataFrame(CB, index=B.index, columns=KEYS).to_csv(os.path.join(OUT, "coef_model_b.csv"))
pd.set_option("display.width", 250, "display.max_columns", 20)
print(df.round(3).to_string(index=False))
