"""
48k_rain_check.py - What the choice of rain record does to the main tests
=========================================================================

A pipeline step of its own, registered first in the question register as SQ-25 (and carrying SQ-23, 2005-09). Every model runs on
the warren's rain record (utils/warren_rain.py: Llanfaglan's months, Newborough's total, RAF Valley corrected elsewhere). This step
runs the main tests again on two others, every coefficient refitted, and sets the scores side by side:

  RAF Valley as published    what the project ran on until 2026-12-30, and what a site with no nearer gauge would use
  Cefni reservoir            the check that a result does not hang on one gauge (MIDAS 11441, 1961 on; Valley scaled to it before)

WHAT IT DOES  Copies the tables of outputs/ to a working folder, replaces the rain in its 01_climate.csv, and runs Scripts 03, 39, 44,
              39b and 48 there (paths.OUT_DIR honours NRG_OUT_DIR). The results tree itself is not touched. PET, the clusters
              and the well sets are as published.

OUTPUTS  (outputs/48k_rain_check/)
  48k_01_tests_by_rain.csv       each test, well group and model on each rain
  48k_02_rain_series.csv         the monthly rain each run used
  48k_03_error_by_year.csv       the open dune's free run since 2010: each year's median error on each rain
  48k_04_2005_09_by_year.csv     the open wells of 2005-09: each year's median error on each rain
  48k_report_numbers.csv         the raincheck_* keys
"""
from __future__ import annotations

__version__ = "1.0.2"  # 2026-12-31 (changelog 2026-12-31j; D-400): the text it writes says "fitted level", not "balance level"; earlier: 2026-12-30 (changelog 2026-12-30b; SQ-27): the fixed floor's depth in every label is read from DRAINAGE_DATUM, to one decimal, so that Script 48l can run this script at 3.0 m. No value moves. Was "1.0.0"  # 2026-12-30 (SQ-25). First issue.

import importlib.util
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "src"))

import numpy as np                                            # noqa: E402
import pandas as pd                                           # noqa: E402

from utils import config, paths                               # noqa: E402
from utils.data_utils import normalize_well_name              # noqa: E402
from utils.hindcast_utils import hindcast_well, equilibrium_depth  # noqa: E402
from utils.model_utils import drop_filled                     # noqa: E402
from utils.warren_rain import gauge_months, ratio, warren_rain  # noqa: E402
from utils.well_sets import open_set_wells                    # noqa: E402
from utils.report_numbers_utils import ReportNumbers          # noqa: E402
from utils.console_utils import banner, phase, done, info, saved, result  # noqa: E402

SCRIPT_ID = "48k"
WORK = (Path(os.environ["NRG_OUT_DIR"]).parent if os.environ.get("NRG_OUT_DIR") else REPO / "scratch") / "rain_check"     # beside the tree it reads, when Script 48l runs it
# Each stage waits for the one before it; the steps inside a stage do not read one another.
STAGES = (("03_state_space_model.py",), ("39_ccw_hindcast.py", "44_ranwell_hindcast.py"), ("39b_hindcast_2005_09.py", "48_pastas_crosscheck.py"))
NAME = {"warren": "the warren record", "valley": "RAF Valley", "cefni": "Cefni reservoir"}
FORMS = {"B": ("B", "B", "fitted level"), "A": ("A_3.7", "A_3.7", f"fixed floor, {config.DRAINAGE_DATUM:.1f} m"), "M": ("A_MHW", "A_MHW", "fixed floor, mean high water"), "T": ("TLM", "TLM", "constant drainage")}


def load_script(fname, alias):
    spec = importlib.util.spec_from_file_location(alias, REPO / "src" / fname)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[alias] = mod
    spec.loader.exec_module(mod)
    return mod


def rain_for(name: str, cl: pd.DataFrame, valley: pd.Series) -> pd.Series:
    """The run's monthly rain (m): RAF Valley's as published, or the gauge's month where it holds one and Valley's times their ratio elsewhere."""
    src = config.RAIN_CHECKS[name]
    if src is None:
        return valley
    g = gauge_months(src, cl.index)
    return g.fillna(valley * ratio(g, valley))


def run_step(script: str, root: Path, log: Path) -> tuple[str, int, float]:
    t0 = time.time()
    env = dict(os.environ, NRG_OUT_DIR=str(root), MPLBACKEND="Agg", OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
    with open(log / f"{Path(script).stem}.log", "w", encoding="utf-8") as fh:
        rc = subprocess.run([sys.executable, str(REPO / "src" / script)], cwd=REPO, env=env, stdout=fh, stderr=subprocess.STDOUT).returncode
    return script, rc, time.time() - t0


def prepare(gauge: str, cl: pd.DataFrame, rain: pd.Series) -> Path:
    root = WORK / gauge / "outputs"
    if root.exists():
        shutil.rmtree(root)
    shutil.copytree(paths.OUT_DIR, root, ignore=shutil.ignore_patterns("*.png", "*.mp4", "*.html", "*.pdf", "*.svg", "_run", "logs", "48k_*", "outputs_bw"))
    raw = pd.read_csv(paths.INT_CLIMATE, index_col=0, parse_dates=True)
    if list(raw.columns) != ["P_m", "PET"] or not raw.index.equals(cl.index):
        raise SystemExit("48k: 01_climate.csv is not the table this step replaces the rain in")
    raw.assign(P_m=rain.values).to_csv(root / paths.INT_CLIMATE.name)
    return root


def tests(root: Path) -> pd.DataFrame:
    """Paper M's tests read from one results tree: one row per test, well group and model."""
    at = lambda p: root / Path(p).relative_to(paths.OUT_DIR)                     # noqa: E731
    rows = []
    add = lambda t, g, f, q, b=None: rows.append(dict(test=t, group=g, model=FORMS[f][2], n_wells=int(q.notna().sum()), nse_median=float(q.median()),  # noqa: E731
                                                      nse_min=float(q.min()), nse_max=float(q.max()), bias_median_m=np.nan if b is None else float(b.median())))
    d = pd.read_csv(at(paths.OUT_48_MODEL_AB))
    d["well"] = d["well"].map(normalize_well_name)
    d = d.drop_duplicates("well").set_index("well")
    groups = {"open dune": [w for w in open_set_wells() if w in d.index], "main forest": [w for w in config.WELLSET_MAIN_FOREST_10 if w in d.index],
              "coastal forest": [w for w in config.WELLSET_COASTAL_FOREST if w in d.index]}
    for g, ws in groups.items():
        for f in FORMS:
            add("fitted before 2018, run after", g, f, d.loc[ws, f"nse_fwd_{f}"])
            add("fitted from 2018, run before", g, f, d.loc[ws, f"nse_rev_{f}"])
    h = pd.read_csv(at(paths.OUT_39_THREE_FORMS))
    b = pd.read_csv(at(paths.OUT_39B_PER_WELL))
    b = b[b["scored"]]
    op = [w for w in config.RAIN_CHECK_OPEN_1989]
    for f, (f39, f39b, _t) in FORMS.items():
        q = h[(h["form"] == f39)].set_index("well")
        add("1989-96", "open ground", f, q.loc[op, "nse"], q.loc[op, "bias_m"])
        fo = list(config.RAIN_CHECK_FOREST_1989)
        add("1989-96", "forest", f, q.loc[fo, "nse"], q.loc[fo, "bias_m"])
        for g in ("open ground", "forest"):
            q = b[(b["form"] == f39b) & (b["group"] == g)]
            if len(q):
                add("2005-09", g, f, q["nse"], q["bias_m"])
    return pd.DataFrame(rows)


def _inputs(root: Path, s39) -> tuple[pd.DataFrame, dict]:
    """One tree's forcing (the months Script 39 runs on) and each well's balance-level coefficients and level."""
    at = lambda p: root / Path(p).relative_to(paths.OUT_DIR)                     # noqa: E731
    cl = s39.load_inputs()[2]
    raw = pd.read_csv(at(paths.INT_CLIMATE), index_col=0, parse_dates=True).reindex(cl.index)
    m = pd.read_csv(at(paths.OUT_03_MODEL_B_PERSISTENCE))
    m = m[m["well"].notna()]
    m = m.assign(well=m["well"].map(normalize_well_name)).drop_duplicates("well").set_index("well")
    return raw, {w: ((r["beta_1_B"], r["beta_2_B"], r["beta_3_B"]), config.DRAINAGE_DATUM - r["alpha_B"] / r["beta_3_B"]) for w, r in m.iterrows()}


def _free_run(cl: pd.DataFrame, b, d) -> pd.Series:
    h0 = equilibrium_depth(b, float(cl["P_m"].mean()), float(cl["PET"].mean()), drainage_datum=d)
    return hindcast_well(cl, b, h0, cl.index.min(), cl.index.max(), 1.0, drainage_datum=d)[0]


def since_2010(root: Path, s39, s39b, wc: pd.DataFrame) -> tuple[pd.Series, float, float]:
    """The balance-level model run freely from 1930 at the open-dune wells on one tree's rain and coefficients: each year's median
    error, the median root-mean-square error, and the mean absolute error of the winter peaks."""
    cl, mb = _inputs(root, s39)
    col = {normalize_well_name(c): c for c in wc.columns}
    b0, b1 = pd.Timestamp(config.RAIN_PEAKS_START), pd.Timestamp(config.REFERENCE_CUTOFF_DATE)
    O, S = {}, {}
    for w in open_set_wells():
        o = s39b._month_start(pd.to_numeric(wc[col[w]], errors="coerce").dropna())
        O[w] = drop_filled(o.rename(col[w]), col[w]).loc[b0:b1]
        S[w] = _free_run(cl, *mb[w]).reindex(O[w].index)
    O, S = pd.DataFrame(O), pd.DataFrame(S)
    e = (S - O).median(axis=1)
    pk = []
    for y in range(b0.year - 1, b1.year):
        z = O.loc[f"{y}-10-01":f"{y + 1}-03-01"]
        z = z.loc[:, z.count() >= config.RAIN_PEAKS_MIN_MONTHS]
        if z.shape[1]:
            pk.append(abs(float(np.median([S.loc[z[c].idxmax(), c] - z[c].max() for c in z]))))
    return e.groupby(e.index.year).mean(), float(np.sqrt(((S - O) ** 2).mean()).median()), float(np.mean(pk))


def years_2005_09(root: Path, s39b, wc: pd.DataFrame, s39) -> pd.Series:
    """Median over the open wells of 2005-09 of each year's mean error, balance-level model (Script 39b's wells, readings and run-up)."""
    cl, mb = _inputs(root, s39)
    b = pd.read_csv(root / Path(paths.OUT_39B_PER_WELL).relative_to(paths.OUT_DIR))
    b = b[b["scored"] & (b["form"] == "B") & (b["group"] == "open ground")]
    col = {normalize_well_name(c): c for c in wc.columns}
    E = {}
    for w in b["well"]:
        o = s39b.well_obs(wc, col[w], w)
        o = o[~o["censored_at_pipe_base"]].set_index("month")["depth_m_bg"]
        run = _free_run(cl, *mb[w]).reindex(o.index)
        E[w] = (run - o).groupby(o.index.year).mean()
    return pd.DataFrame(E).median(axis=1)


def main() -> int:
    banner(SCRIPT_ID, "What the choice of rain record does to the main tests (SQ-25)", version=__version__)
    paths.DIR_48K.mkdir(parents=True, exist_ok=True)
    rr = ReportNumbers()
    s39, s39b = load_script("39_ccw_hindcast.py", "_s39_for_48k"), load_script("39b_hindcast_2005_09.py", "_s39b_for_48k")
    cl = pd.read_csv(paths.INT_CLIMATE, index_col=0, parse_dates=True)
    valley = pd.read_csv(paths.INT_RAIN_RECORD, index_col=0, parse_dates=True)["valley_m"]
    reuse = "--reuse" in sys.argv                                                # read the working copies of the last run again

    phase(1, "The rain each run uses")
    table, k = warren_rain(valley)
    for key, v, u, n in (("ratio_timing", k["ratio_timing"], "ratio", "Llanfaglan's rain over RAF Valley's, months both hold"), ("ratio_total", k["ratio_total"], "ratio", f"Newborough Forest's over RAF Valley's, 1961-76, {k['n_total']} months: the scale of the record"),
                         ("n_months_llanfaglan", k["n_timing"], "months", f"months Llanfaglan supplies, {k['timing_first']:%b %Y} to {k['timing_last']:%b %Y}"),
                         ("r_llanfaglan_valley", float(table["gauge_m"].corr(table["valley_m"])), "-", "correlation of the two gauges' months"),
                         ("record_mm_per_year", 12000 * float(table["P_m"].mean()), "mm", "mean of the record, December 1930 on"), ("valley_mm_per_year", 12000 * float(valley.mean()), "mm", "RAF Valley's over the same months")):
        rr.add(f"raincheck_{key}", v, unit=u, note=n)
    roots, series = {}, {"warren_m": cl["P_m"]}
    for g in config.RAIN_CHECKS:
        series[f"{g}_m"] = rain_for(g, cl, valley)
        roots[g] = WORK / g / "outputs" if reuse else prepare(g, cl, series[f"{g}_m"])
    pd.DataFrame(series).to_csv(paths.OUT_48K_RAIN, float_format="%.6g", index_label="month"); saved(paths.OUT_48K_RAIN.name)

    if not reuse:
        phase(2, "Scripts 03, 39, 44, 39b and 48, on each rain")

        def chain(g):
            log = WORK / g / "logs"
            log.mkdir(parents=True, exist_ok=True)
            for stage in STAGES:
                with ThreadPoolExecutor(max_workers=max(1, (os.cpu_count() or 2) // len(roots))) as inner:
                    for s, rc, dt in inner.map(lambda s: run_step(s, roots[g], log), stage):
                        info(f"{NAME[g]}: {s} {dt:.0f} s")
                        if rc:
                            raise RuntimeError(f"48k: {s} failed on {NAME[g]} (exit {rc}); see {log / (Path(s).stem + '.log')}")
        with ThreadPoolExecutor(max_workers=len(roots)) as ex:
            list(ex.map(chain, list(roots)))

    phase(3, "The tests, rain beside rain")
    trees = {"warren": paths.OUT_DIR, **roots}
    T = pd.concat([tests(p).assign(rain=g) for g, p in trees.items()], ignore_index=True)
    T.to_csv(paths.OUT_48K_TESTS, index=False, float_format="%.5g"); saved(paths.OUT_48K_TESTS.name)
    short = {"fitted before 2018, run after": "fwd", "fitted from 2018, run before": "rev", "1989-96": "1989_96", "2005-09": "2005_09"}
    for r in T.itertuples():
        f = next(k for k, v in FORMS.items() if v[2] == r.model)
        base = f"raincheck_{r.rain}_{short[r.test]}_{r.group.replace(' ', '_')}_{f}"
        rr.add(f"{base}_nse", r.nse_median, unit="-", note=f"{r.test}, {r.group}, {r.model}, rain: {NAME[r.rain]}: median NSE, n {r.n_wells}")
        if np.isfinite(r.bias_median_m):
            rr.add(f"{base}_bias_m", r.bias_median_m, unit="m", note=f"the same: median mean error, n {r.n_wells}")
    wc = pd.read_csv(paths.INT_WELLS_CLEAN, index_col=0, parse_dates=True)
    Y = {}
    for g, p in trees.items():
        Y[g], rm, pk = since_2010(p, s39, s39b, wc)
        rr.add(f"raincheck_{g}_free_run_rmse_m", rm, unit="m", note=f"fitted-level model run from 1930 on {NAME[g]}, open dune, January 2010 to February 2026: median over wells of the root-mean-square error")
        rr.add(f"raincheck_{g}_peak_mae_m", pk, unit="m", note="the same: mean over the winters of the absolute median error at the winter peak")
    pd.DataFrame(Y).rename_axis("year").to_csv(paths.OUT_48K_YEARS, float_format="%.4g"); saved(paths.OUT_48K_YEARS.name)
    A = pd.DataFrame({g: years_2005_09(p, s39b, wc, s39) for g, p in trees.items()})
    A.rename_axis("year").to_csv(paths.OUT_48K_2005_09, float_format="%.4g"); saved(paths.OUT_48K_2005_09.name)
    for g in trees:
        for y, v in A[g].items():
            rr.add(f"raincheck_{g}_open_error_m_{y}", float(v), unit="m", note=f"median over the open wells read in {y} of that year's mean error, fitted-level model on {NAME[g]}")
    q = T[(T["group"] == "open dune") & (T["model"] == FORMS["B"][2])].pivot(index="test", columns="rain", values="nse_median")
    drop = (q["valley"] - q["warren"]).loc[[t for t in q.index if t.startswith("fitted")]]
    e = T[(T["test"] == "2005-09") & (T["group"] == "open ground") & (T["model"] == FORMS["B"][2])].set_index("rain")["bias_median_m"].abs()
    verdict = ("against it" if (drop > config.RAIN_CHECK_AGAINST).any() else "supports the change" if (drop <= config.RAIN_CHECK_TOL).all() and e["warren"] <= 0.75 * e["valley"] else "mixed")
    rr.add("raincheck_verdict", verdict, unit="text", note="SQ-25's rule, the warren record against RAF Valley as published")
    rr.save(paths.OUT_48K_REPORT_NUMBERS); saved(f"{paths.OUT_48K_REPORT_NUMBERS.name} ({len(rr.rows)} rows)")
    for t in short:
        for g in ("open dune", "main forest", "open ground"):
            z = T[(T["test"] == t) & (T["group"] == g) & T["model"].isin([FORMS["B"][2], FORMS["A"][2]])]
            if len(z):
                result(f"{t}, {g}", "; ".join(f"{m}: " + ", ".join(f"{NAME[r.rain]} {r.nse_median:.2f}" for r in x.itertuples()) for m, x in z.groupby("model")))
    result("SQ-25", verdict)
    done(SCRIPT_ID)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
