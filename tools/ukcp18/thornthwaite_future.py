"""Thornthwaite PET recomputed from UKCP18 projected temperature (b8110 joint samples, Wales RCP8.5), the pipeline's
own formula (01_data_prep.thornthwaite_pet_m: trailing 12-month heat index, T&M day-length factor), vectorised over
the 3,000 samples, in two variants: heat index recomputed from the warmed temperatures, and held at its baseline
series. Then the summer fall at the 56 wells from the coefficients project_fall.py took from E7.
(Step 4 of 5; data/ukcp18/README.md.)

    venv/bin/python3 tools/ukcp18/thornthwaite_future.py [NPZ [OUT_DIR]]

Reads the npz and joint_res.pkl from the work folder and coef_model_{a,b}.csv from data/ukcp18/derivation/;
writes pet_methods_side_by_side.csv there. Given OUT_DIR, it reads and writes there, as before.

Version 1.0.0 - Hollingham (2026) - 2026-12-23. Published from the 2026-12-20 re-derivation (D-382) unchanged in
method (changelog 2026-12-23c, D-383 (5); Martin: "yes, publish the UKCP 18-factor file and its derivation
scripts"). Was run from src/ with every path on the command line; now runs from anywhere, paths defaulting
through _common.py: the npz and pickle from the work folder, the CSVs in data/ukcp18/derivation/.
"""
import sys, os, pickle, importlib.util
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common as C  # noqa: E402

__version__ = "1.0.0"

NPZ = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else str(C.NPZ)
OUT = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else str(C.DERIV)
WORK = OUT if len(sys.argv) > 2 else str(C.WORK)
C.use_src()
from utils.config import (RAF_VALLEY_LAT_DEG as LAT, RECORD_START_DISPLAY as A0, REFERENCE_CUTOFF_DATE as A1,  # noqa: E402
                          WINTER_WET_CLIMATE_MONTHS as WIN, SUMMER_DRY_CLIMATE_MONTHS as SUM, UKCP18_SCENARIOS as CUR)
from utils import paths  # noqa: E402
from utils import pet_alternatives as pa  # noqa: E402

spec = importlib.util.spec_from_file_location("dp01", "01_data_prep.py")
dp01 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dp01)
z = np.load(NPZ)
SEAS = {"winter": list(WIN), "summer": list(SUM)}
EPOCHS = {"2050s": 2040, "2080s": 2070}
KEYS = ("sP_w", "sP_s", "sPET_w", "sPET_s")


def block(var, y0, b="b8110"):
    k = f"{var}|{b}|30y|sample|mon"
    x, mo = z[k + "|data"], z[k + "|month"]
    i = 12 * ((y0 - 2010) // 10)
    assert mo[i] == 12 and list(mo[i + 1:i + 12]) == list(range(1, 12))
    out = np.empty((12, x.shape[1]))
    out[mo[i:i + 12] - 1] = x[i:i + 12]
    return out


raw = pa.read_raf_monthly()
tm = ((raw.tx + raw.tn) / 2).loc["2003-01-01":A1]            # >= 12 months before A0, so the trailing window is full
months = tm.index.month.values
keep = np.asarray(tm.index >= pd.Timestamp(A0))
lat = np.radians(LAT)
mid_doy = np.array([15, 46, 75, 106, 136, 167, 197, 228, 259, 289, 320, 350])
decl = np.radians(23.45 * np.sin(np.radians(360 * (mid_doy - 80) / 365)))
N = (24 / np.pi) * np.arccos(np.clip(-np.tan(lat) * np.tan(decl[months - 1]), -1, 1))
K = (N / 12) * (np.asarray(tm.index.days_in_month) / 30)


def heat_index(T):
    """trailing 12-month heat index, rows = samples; first 11 months back-filled as the pipeline does."""
    i_m = (np.clip(np.nan_to_num(T, nan=0.0), 0, None) / 5) ** 1.514
    c = np.cumsum(i_m, axis=-1)
    I = np.full_like(c, np.nan)
    I[..., 11:] = c[..., 11:] - np.concatenate([np.zeros(c.shape[:-1] + (1,)), c[..., :-12]], axis=-1)
    I[..., :11] = I[..., [11]]
    return I


def thorn(T, I):
    """01_data_prep.thornthwaite_pet_m with the heat index I supplied (m/month)."""
    tp = np.clip(np.nan_to_num(T, nan=0.0), 0, None)
    alpha = 6.75e-7 * I ** 3 - 7.71e-5 * I ** 2 + 1.792e-2 * I + 0.49239
    with np.errstate(invalid="ignore", divide="ignore"):
        u = np.where(tp <= 0, 0.0, np.where(tp < 26.5, 16.0 * (10.0 * tp / I) ** alpha, -415.85 + 32.24 * tp - 0.43 * tp ** 2))
    out = u * K / 1000
    return np.where(np.isnan(T), np.nan, out)


T0 = tm.values
I0 = heat_index(T0)
th0 = thorn(T0, I0)
ref = dp01.thornthwaite_pet_m(tm, LAT).values
chk0 = float(np.nanmax(np.abs(th0 - ref)))
cl = pd.read_csv(paths.INT_CLIMATE, index_col=0, parse_dates=True)
chk_cl = float(np.nanmax(np.abs(th0[keep] - cl["PET"].reindex(tm.index[keep]).values)))
mk = months[keep]


def clim12(pet):                                             # (s, n) -> (s, 12) mean by calendar month, modern window
    p = pet[..., keep]
    return np.stack([np.nanmean(p[..., mk == m], axis=-1) for m in range(1, 13)], axis=-1)


B12 = clim12(th0[None, :])[0]
CA = pd.read_csv(os.path.join(OUT, "coef_model_a.csv"), index_col=0)[list(KEYS)].values
CB = pd.read_csv(os.path.join(OUT, "coef_model_b.csv"), index_col=0)[list(KEYS)].values
joint = pickle.load(open(os.path.join(WORK, "joint_res.pkl"), "rb"))

rows, chk_pd = [], None
for ep, y0 in EPOCHS.items():
    dT12 = block("tasAnom", y0)                              # (12, 3000)
    dT = dT12[months - 1].T                                  # (3000, n)
    T1 = T0[None, :] + dT
    res = joint[("b8110", ep)]
    for var, I in (("thornthwaite_I_recomputed", heat_index(T1)), ("thornthwaite_I_baseline", np.broadcast_to(I0, T1.shape))):
        S12 = clim12(thorn(T1, I))
        f = {s: S12[:, [m - 1 for m in ms]].sum(1) / B12[[m - 1 for m in ms]].sum() for s, ms in SEAS.items()}
        X = np.vstack([res[("P", "winter")], res[("P", "summer")], f["winter"], f["summer"]]) - 1
        fa, fb = np.median(CA @ X, axis=0), np.median(CB @ X, axis=0)
        rows.append(dict(epoch=ep, pet=var,
                         **{f"pet_{s}_p{q}": float(np.percentile(f[s], q)) for s in SEAS for q in (10, 50, 90)},
                         **{f"fixed_p{q}": float(np.percentile(fa, q)) for q in (10, 50, 90)},
                         **{f"fitted_p{q}": float(np.percentile(fb, q)) for q in (10, 50, 90)}))
    # cross-check against the pandas function on one sample
    j = 0
    ser = dp01.thornthwaite_pet_m(tm + pd.Series(dT[j], index=tm.index), LAT).values
    chk_pd = max(chk_pd or 0.0, float(np.nanmax(np.abs(thorn(T1[[j]], heat_index(T1[[j]]))[0] - ser))))
    # Oudin and PM rows on the same footing, for the side-by-side table
    for var in ("PET_oudin", "PET_pm_THR"):
        X = np.vstack([res[("P", "winter")], res[("P", "summer")], res[(var, "winter")], res[(var, "summer")]]) - 1
        fa, fb = np.median(CA @ X, axis=0), np.median(CB @ X, axis=0)
        rows.append(dict(epoch=ep, pet=var,
                         **{f"pet_{s}_p{q}": float(np.percentile(res[(var, s)], q)) for s in SEAS for q in (10, 50, 90)},
                         **{f"fixed_p{q}": float(np.percentile(fa, q)) for q in (10, 50, 90)},
                         **{f"fitted_p{q}": float(np.percentile(fb, q)) for q in (10, 50, 90)}))
    x = np.array([CUR[ep][k] - 1 for k in KEYS])
    rows.append(dict(epoch=ep, pet="current_set", pet_winter_p50=CUR[ep]["sPET_w"], pet_summer_p50=CUR[ep]["sPET_s"],
                     fixed_p50=float(np.median(CA @ x)), fitted_p50=float(np.median(CB @ x))))
df = pd.DataFrame(rows)
df.to_csv(os.path.join(OUT, "pet_methods_side_by_side.csv"), index=False)
print(f"checks: vectorised vs thornthwaite_pet_m {chk0:.2e} m; vs 01_climate {chk_cl:.2e} m; perturbed sample vs pandas {chk_pd:.2e} m")
print("baseline Th mm", np.round(B12 * 1000, 1), "I0 modern mean", np.round(np.mean(I0[keep]), 2))
pd.set_option("display.width", 250, "display.max_columns", 30)
print(df.round(3).to_string(index=False))
