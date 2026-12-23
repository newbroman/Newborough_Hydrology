"""UKCP18 Wales RCP8.5 seasonal multipliers re-derived (2026-12-20) (step 2 of 5; data/ukcp18/README.md).

    venv/bin/python3 tools/ukcp18/rederive.py [NPZ [OUT_DIR]]

Reads the npz from extract_ukcp18.py; writes cdf_multipliers.csv, seasonal_files.csv, sample_multipliers.csv and
thornthwaite_response.csv to data/ukcp18/derivation/, and joint_res.pkl (and a midas_day.pkl cache) to the work
folder. Given OUT_DIR, everything goes there, as before.

Version 1.0.0 - Hollingham (2026) - 2026-12-23. Published from the 2026-12-20 re-derivation (D-382) unchanged in
method (changelog 2026-12-23c, D-383 (5); Martin: "yes, publish the UKCP 18-factor file and its derivation
scripts"). Was run from src/ with every path on the command line; now runs from anywhere, paths defaulting
through _common.py: the npz from the work folder, the CSVs to data/ukcp18/derivation/, the pickles to the work folder.
"""
import sys, os, pickle, importlib.util
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common as C  # noqa: E402

__version__ = "1.0.0"

NPZ = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else str(C.NPZ)
OUT = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else str(C.DERIV)     # the CSVs
WORK = OUT if len(sys.argv) > 2 else str(C.WORK)                               # the pickles
C.use_src()
os.makedirs(OUT, exist_ok=True)
from utils.config import (RAF_VALLEY_LAT_DEG as LAT, RECORD_START_DISPLAY, REFERENCE_CUTOFF_DATE,  # noqa: E402
                          WINTER_WET_CLIMATE_MONTHS as WIN, SUMMER_DRY_CLIMATE_MONTHS as SUM, UKCP18_SCENARIOS)
from utils import paths  # noqa: E402
from utils import pet_alternatives as pa  # noqa: E402

z = np.load(NPZ)
SEAS = {"winter": list(WIN), "summer": list(SUM)}
EPOCHS = {"2050s": 2040, "2080s": 2070}          # first year of the Dec-Nov slice
PCTS = (10, 50, 90)


def block(var, b, ts, kind, y0):
    """(12, n) Wales anomalies for calendar months 1..12 of the slice starting in year y0 (Dec y0-1 .. Nov).
    Blocks of 12 rows (Dec..Nov), block k starting 2010 + 10k (the file's `year` variable: centres 2024, 2034, ...
    for 30y; 2019, 2029, ... for 20y). time_bnds do not decode cleanly, so the block index is used."""
    k = f"{var}|{b}|{ts}|{kind}|mon"
    x, mo = z[k + "|data"], z[k + "|month"]
    i = 12 * ((y0 - 2010) // 10)
    assert mo[i] == 12 and list(mo[i + 1:i + 12]) == list(range(1, 12)), (k, mo[i:i + 12])
    out = np.empty((12, x.shape[1]))
    out[mo[i:i + 12] - 1] = x[i:i + 12]
    n = int(ts[:-1])
    return out, (y0 - 1, y0 + n - 1)


def pidx(b, ts):
    p = z[f"prAnom|{b}|{ts}|cdf|mon|pct"]
    return [int(np.where(np.isclose(p, q))[0][0]) for q in PCTS]


# ── modern climatology the pipeline scales (Script 50b: RECORD_START_DISPLAY .. REFERENCE_CUTOFF_DATE) ──
cl = pd.read_csv(paths.INT_CLIMATE, index_col=0, parse_dates=True).loc[RECORD_START_DISPLAY:REFERENCE_CUTOFF_DATE]
P12 = cl.groupby(cl.index.month)["P_m"].mean().reindex(range(1, 13)).values
PET12 = cl.groupby(cl.index.month)["PET"].mean().reindex(range(1, 13)).values


def seas_mult(anom_pct12, w12, months):
    """weighted seasonal multiplier from monthly % anomalies (12, n) with monthly weights w12."""
    idx = [m - 1 for m in months]
    w = w12[idx][:, None]
    return (w * (1 + anom_pct12[idx] / 100)).sum(0) / w.sum()


rows = []
# ── (a) precipitation and temperature from the CDF files, every baseline ─────────────────────────────
for b, ts in (("b6190", "30y"), ("b8100", "20y"), ("b8110", "30y")):
    ip = pidx(b, ts)
    for ep, y0 in EPOCHS.items():
        pr, span = block("prAnom", b, ts, "cdf", y0)
        ta, _ = block("tasAnom", b, ts, "cdf", y0)
        for q, i in zip(PCTS, ip):
            for s, ms in SEAS.items():
                rows.append(dict(method="cdf_monthly_pctl_P12_weighted", baseline=b, slice=f"{span[0]+1}-{span[1]}",
                                 epoch=ep, pct=q, season=s,
                                 P_change_pct=(seas_mult(pr[:, [i]], P12, ms)[0] - 1) * 100,
                                 P_change_pct_unweighted=float(np.mean(pr[[m - 1 for m in ms], i])),
                                 T_change_K=float(np.mean(ta[[m - 1 for m in ms], i]))))
        for m in range(1, 13):
            rows.append(dict(method="cdf_month", baseline=b, slice=f"{span[0]+1}-{span[1]}", epoch=ep, season=f"m{m:02d}",
                             **{f"P_p{q}": pr[m - 1, i] for q, i in zip(PCTS, ip)},
                             **{f"T_p{q}": ta[m - 1, i] for q, i in zip(PCTS, ip)}))
cdf = pd.DataFrame(rows)

# seasonal files (DJF/JJA) for reference
srows = []
for b, ts in (("b6190", "30y"), ("b8100", "20y"), ("b8110", "30y")):
    for var in ("prAnom", "tasAnom"):
        k = f"{var}|{b}|{ts}|cdf|seas"
        x, st, se, p = z[k + "|data"], z[k + "|start"], z[k + "|season"], z[k + "|pct"]
        ip = [int(np.where(np.isclose(p, q))[0][0]) for q in PCTS]
        for ep, y0 in EPOCHS.items():
            for sname in ("djf", "jja"):
                blk = 4 * ((y0 - 2010) // 10)
                j = [blk + ["djf", "mam", "jja", "son"].index(sname)]
                assert se[j[0]] == sname, (k, se[j[0]])
                srows.append(dict(var=var, baseline=b, epoch=ep, season=sname,
                                  **{f"p{q}": float(x[j[0], i]) for q, i in zip(PCTS, ip)}))
seasfile = pd.DataFrame(srows)

# ── joint samples (b8110, b6190): seasonal P, Oudin, Thornthwaite, Penman-Monteith ──────────────────
# Oudin: PE_month = A (baseline) + B * dT, exact while Ta + 5 > 0 (checked below)
raf = pa.read_raf_monthly().loc[RECORD_START_DISPLAY:REFERENCE_CUTOFF_DATE]
idx = raf.index
ta_raf = (raf.tx + raf.tn) / 2
assert (ta_raf.dropna() + pa.OUDIN_K2 > 0).all(), "Oudin clip reached; linear form invalid"
oud = pa.oudin_pet(idx, LAT)
Bm = []
for t0 in idx:
    days = pd.date_range(t0, t0 + pd.offsets.MonthEnd(0), freq="D")
    re_, _ = pa.extraterrestrial(days.dayofyear.values.astype(float), LAT)
    Bm.append(float(np.sum(re_ / (pa.LAMBDA_MJ_KG * pa.RHO_WATER))) / pa.OUDIN_K1)
Bm = pd.Series(Bm, index=idx)
ok = oud.notna()
A12 = oud[ok].groupby(oud[ok].index.month).mean().reindex(range(1, 13)).values
B12 = Bm[ok].groupby(Bm[ok].index.month).mean().reindex(range(1, 13)).values

# Thornthwaite exactly as Script 01 computes it (trailing heat index), on warmed temperatures
spec = importlib.util.spec_from_file_location("dp01", "01_data_prep.py")
dp01 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dp01)
rawall = pa.read_raf_monthly()
tm_all = ((rawall.tx + rawall.tn) / 2).loc["2003-01-01":REFERENCE_CUTOFF_DATE]
th0 = dp01.thornthwaite_pet_m(tm_all, LAT).loc[RECORD_START_DISPLAY:REFERENCE_CUTOFF_DATE]
th_check = float(np.nanmax(np.abs(th0.values - cl["PET"].reindex(th0.index).values)))
TH12 = th0.groupby(th0.index.month).mean().reindex(range(1, 13)).values

# Penman-Monteith (FAO-56), daily, from Script 48's MIDAS inputs, perturbed
cache = os.path.join(WORK, "midas_day.pkl")
if os.path.exists(cache):
    day = pickle.load(open(cache, "rb"))
else:
    day = pa.midas_daily_pm(paths.MIDAS_WEATHER_DIR, LAT)
    pickle.dump(day, open(cache, "wb"))
files = sorted((paths.MIDAS_WEATHER_DIR / "hourly_weather").glob("*qcv-1_*.csv.gz"))
elev = pa._station_height([pa._badc(f)[1] for f in files[:3]])
d = day.loc[RECORD_START_DISPLAY:REFERENCE_CUTOFF_DATE].dropna(subset=["pm", "tx", "tn", "ea", "Rs", "u2", "p"]).copy()
d["ra"] = pa.extraterrestrial(d.index.dayofyear.values.astype(float), LAT)[0]


def pm_fao(tx, tn, ea, rs, u2, p, ra):
    tm = (tx + tn) / 2
    e_s = (pa.es(tx) + pa.es(tn)) / 2
    dl = pa._delta(tm)
    gam = pa.GAMMA_P * p
    rso = (pa.RSO_A + pa.RSO_B * elev) * ra
    rnl = pa.SIGMA * ((tx + pa.KELVIN) ** 4 + (tn + pa.KELVIN) ** 4) / 2 * (pa.RNL_A - pa.RNL_B * np.sqrt(np.clip(ea, 0, None))) \
        * (pa.RNL_C * np.clip(rs / rso, pa.RS_RSO_FLOOR, 1) - pa.RNL_D)
    rn = (1 - pa.ALBEDO) * rs - rnl
    return np.clip((pa.LAMBDA_INV * dl * rn + gam * pa.PM_CN / (tm + pa.PM_T_K) * u2 * (e_s - ea))
                   / (dl + gam * (1 + pa.PM_CD * u2)), 0, None)


pm_check = float(np.max(np.abs(pm_fao(d.tx.values, d.tn.values, d.ea.values, d.Rs.values, d.u2.values, d.p.values, d.ra.values) - d.pm.values)))
ndm = np.array([31, 28.25, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31])
PM12 = np.array([d.pm[d.index.month == m].mean() for m in range(1, 13)]) * ndm / 1000.0
W_MJ = 0.0864                                     # W m-2 -> MJ m-2 day-1

samp_rows, joint = [], {}
for b in ("b8110", "b6190"):
    for ep, y0 in EPOCHS.items():
        g = {v: block(v, b, "30y", "sample", y0)[0] for v in ("prAnom", "tasAnom", "tasmaxAnom", "tasminAnom", "hussAnom", "rsdsAnom")}
        res = {}
        for s, ms in SEAS.items():
            res[("P", s)] = seas_mult(g["prAnom"], P12, ms)
            ii = [m - 1 for m in ms]
            res[("T", s)] = g["tasAnom"][ii].mean(0)
            res[("PET_oudin", s)] = (A12[ii][:, None] + B12[ii][:, None] * g["tasAnom"][ii]).sum(0) / A12[ii].sum()
        # PM per calendar month, three nested perturbations: T only; T + humidity; T + humidity + radiation
        pm_m = {k: np.zeros((12, 3000)) for k in ("T", "TH", "THR")}
        for m in range(1, 13):
            dd = d[d.index.month == m]
            tx = dd.tx.values[None, :] + g["tasmaxAnom"][m - 1][:, None]
            tn = dd.tn.values[None, :] + g["tasminAnom"][m - 1][:, None]
            ea0 = np.broadcast_to(dd.ea.values[None, :], tx.shape)
            ea1 = dd.ea.values[None, :] * (1 + g["hussAnom"][m - 1][:, None] / 100)
            rs0 = np.broadcast_to(dd.Rs.values[None, :], tx.shape)
            rs1 = dd.Rs.values[None, :] + g["rsdsAnom"][m - 1][:, None] * W_MJ
            for k, (ea_, rs_) in {"T": (ea0, rs0), "TH": (ea1, rs0), "THR": (ea1, rs1)}.items():
                pm_m[k][m - 1] = pm_fao(tx, tn, ea_, rs_, dd.u2.values[None, :], dd.p.values[None, :], dd.ra.values[None, :]).mean(1) * ndm[m - 1] / 1000.0
        for s, ms in SEAS.items():
            ii = [m - 1 for m in ms]
            for k in ("T", "TH", "THR"):
                res[(f"PET_pm_{k}", s)] = pm_m[k][ii].sum(0) / PM12[ii].sum()
        # Thornthwaite on the warmed record, for the median-dT sample of each season only (its response is monotone)
        joint[(b, ep)] = (res, g)
        for (v, s), arr in res.items():
            samp_rows.append(dict(baseline=b, epoch=ep, var=v, season=s,
                                  **{f"p{q}": float(np.percentile(arr, q)) for q in PCTS}))
samp = pd.DataFrame(samp_rows)

# Thornthwaite response at the 10/50/90th percentile monthly dT (cdf, b8110) — what the pipeline's own PET would do
th_rows = []
for b, ts in (("b8110", "30y"), ("b6190", "30y")):
    ip = pidx(b, ts)
    for ep, y0 in EPOCHS.items():
        ta, _ = block("tasAnom", b, ts, "cdf", y0)
        for q, i in zip(PCTS, ip):
            dT = pd.Series(ta[tm_all.index.month - 1, i], index=tm_all.index)
            th1 = dp01.thornthwaite_pet_m(tm_all + dT, LAT).loc[RECORD_START_DISPLAY:REFERENCE_CUTOFF_DATE]
            T12 = th1.groupby(th1.index.month).mean().reindex(range(1, 13)).values
            for s, ms in SEAS.items():
                ii = [m - 1 for m in ms]
                th_rows.append(dict(baseline=b, epoch=ep, pct=q, season=s, PET_thornthwaite_change_pct=(T12[ii].sum() / TH12[ii].sum() - 1) * 100))
th = pd.DataFrame(th_rows)

# sanity: the samples are joint (UKCP18 guidance); summer correlations should carry physical sign
res, g = joint[("b8110", "2080s")]
corr = dict(T_vs_rsds_JJA=float(np.corrcoef(g["tasAnom"][6], g["rsdsAnom"][6])[0, 1]),
            P_vs_rsds_JJA=float(np.corrcoef(g["prAnom"][6], g["rsdsAnom"][6])[0, 1]),
            P_jul_vs_P_aug=float(np.corrcoef(g["prAnom"][6], g["prAnom"][7])[0, 1]),
            Psummer_vs_PMsummer=float(np.corrcoef(res[("P", "summer")], res[("PET_pm_THR", "summer")])[0, 1]))

cdf.to_csv(os.path.join(OUT, "cdf_multipliers.csv"), index=False)
seasfile.to_csv(os.path.join(OUT, "seasonal_files.csv"), index=False)
samp.to_csv(os.path.join(OUT, "sample_multipliers.csv"), index=False)
th.to_csv(os.path.join(OUT, "thornthwaite_response.csv"), index=False)
pickle.dump({k: v[0] for k, v in joint.items()}, open(os.path.join(WORK, "joint_res.pkl"), "wb"))
pd.set_option("display.width", 220, "display.max_rows", 400, "display.max_columns", 30)
print("checks: Thornthwaite vs 01_climate max |diff| m =", th_check, "; PM reimpl vs midas_daily_pm max |diff| mm/d =", pm_check,
      "; station elev", elev, "; PM days", len(d), d.index.min().date(), d.index.max().date())
print("P12 mm", np.round(P12 * 1000, 1)); print("PET12 (Th) mm", np.round(PET12 * 1000, 1)); print("PM12 mm", np.round(PM12 * 1000, 1))
print("A12 Oudin mm", np.round(A12 * 1000, 1))
print("corr", corr)
print(cdf[cdf.method != "cdf_month"].round(2).to_string(index=False))
print(seasfile.round(2).to_string(index=False))
print(samp.round(3).to_string(index=False))
print(th.round(2).to_string(index=False))
print("current", UKCP18_SCENARIOS)
