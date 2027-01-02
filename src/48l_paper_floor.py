"""
48l_paper_floor.py - Paper M's tests with the fixed floor at 3.0 m
==================================================================

A pipeline step of its own (question register, SQ-27). Paper M compares a level fitted to each well with a level fixed in advance. Its
fixed level is 3.0 m below ground (config.PAPER_M_FLOOR_M): just below the deepest level read at any reference well since 2010, 2.87 m.
Everywhere else in the project the fixed-floor model's reference depth stays at 3.7 m (config.DRAINAGE_DATUM).

WHAT IT DOES  Copies the tables of outputs/ to a working folder and runs there, unchanged but for that one depth (NRG_FIXED_FLOOR_M),
              every script whose fixed-floor results Paper M uses: 03, then 39 and 44, then 39b, 50a and 50b, then 48, then 08, 50c and
              48d, then 48e, 48f, 48g, 51 and 48b, and last 48k, which repeats the tests on two other rain records. Every coefficient is
              refitted. The results tree itself is not touched.

WHAT IT KEEPS Each report number that differs from the published one, or that names the fixed floor, under its own name with floor3_ in
              front; and the tables and figures Paper M shows, under their own names with 48l_ in front (PAPER_M_FLOOR_FILES).
              It also checks that no result of the balance-level model or of the floor at mean high water has moved: they do not depend
              on the depth, so a difference would be a fault.

OUTPUTS  (outputs/48l_paper_floor/)
  48l_01_depths.csv         the main tests: balance level, 3.0 m, 3.7 m and mean high water side by side, with SQ-27's verdict
  48l_report_numbers.csv    the floor3_* keys
  48l_<name>                the copied tables and figures

RUN     python3 src/48l_paper_floor.py            (--reuse reads the last working copy again)
"""
from __future__ import annotations

__version__ = "1.1.0"  # 2027-01-02 (changelog 2027-01-02e): Script 39b runs after Script 48, whose 48_13 it draws (until now 39b_05 (a) drew the published 3.7 m run under a 3.0 m label); the fixed floor's count of wells with NSE above zero is kept. Was "1.0.1"  # 2026-12-31 (changelog 2026-12-31j; D-400): the text it writes says "fitted level", not "balance level"; earlier: 2026-12-30 (SQ-27). First issue.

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
from utils.well_sets import open_set_wells                    # noqa: E402
from utils.report_numbers_utils import ReportNumbers          # noqa: E402
from utils.console_utils import banner, phase, done, info, saved, result, warn  # noqa: E402

SCRIPT_ID = "48l"
WORK = REPO / "scratch" / "paper_floor"
# Each stage waits for the one before it; the steps inside a stage do not read one another.
STAGES = (("03_state_space_model.py",), ("39_ccw_hindcast.py", "44_ranwell_hindcast.py"),
          ("50a_record_length.py", "50b_datum_bases.py"), ("48_pastas_crosscheck.py",),
          ("39b_hindcast_2005_09.py", "08_model_benchmarking.py", "50c_transfer.py", "48d_split_early_wells.py"),
          ("48e_balance_level.py", "48f_balance_shore.py", "48g_forest.py", "51_cluster_gap_fill.py", "48b_pastas_robustness.py"),
          ("48k_rain_check.py",))
FIXED = ("_model_a", "n_positive_modela", "a37", "3p7m", "fixed", "floor", "_a_", "model_a")        # a key that names the fixed floor is kept even where it did not move
STILL = 5e-4                                                                    # the balance level's own results may differ by rounding only


def floor_text(m: float) -> str:
    return f"{m:.1f} m"


def run_step(script: str, root: Path, log: Path) -> tuple[str, int, float]:
    t0 = time.time()
    env = dict(os.environ, NRG_OUT_DIR=str(root), NRG_FIXED_FLOOR_M=str(config.PAPER_M_FLOOR_M), MPLBACKEND="Agg", OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
    with open(log / f"{Path(script).stem}.log", "w", encoding="utf-8") as fh:
        rc = subprocess.run([sys.executable, str(REPO / "src" / script)], cwd=REPO, env=env, stdout=fh, stderr=subprocess.STDOUT).returncode
    return script, rc, time.time() - t0


def prepare() -> Path:
    root = WORK / "outputs"
    if root.exists():
        shutil.rmtree(root)
    shutil.copytree(paths.OUT_DIR, root, ignore=shutil.ignore_patterns("*.png", "*.mp4", "*.html", "*.pdf", "*.svg", "_run", "logs", "48l_*", "outputs_bw"))
    return root


def key_numbers(root: Path) -> pd.DataFrame:
    """Every report number the re-run scripts wrote, by key and well."""
    ids = {s.split("_", 1)[0] for st in STAGES for s in st}
    rows = []
    for f in sorted(root.glob("**/*report_numbers*.csv")):
        if "rain_check" in f.parts[-3:-1] or f.name.split("_", 1)[0] not in ids:
            continue
        d = pd.read_csv(f, dtype=str, keep_default_na=False)
        d.columns = [c.lower() for c in d.columns]
        k = "parameter" if "parameter" in d else "key"
        for r in d.to_dict("records"):
            rows.append(dict(key=r[k], well=r.get("well", ""), era=r.get("era", ""), value=r["value"], unit=r.get("unit", r.get("units", "")),
                             note=r.get("note", r.get("notes", "")), script=f.name.split("_", 1)[0]))
    return pd.DataFrame(rows).drop_duplicates(["key", "well", "era"]).set_index(["key", "well", "era"])


def moved(a: str, b: str) -> bool:
    try:
        x, y = float(a), float(b)
    except ValueError:
        return a != b
    return not (np.isnan(x) and np.isnan(y)) and not np.isclose(x, y, rtol=1e-9, atol=1e-12)


def main() -> int:
    banner(SCRIPT_ID, f"Paper M's tests with the fixed floor at {floor_text(config.PAPER_M_FLOOR_M)} (SQ-27)", version=__version__)
    paths.DIR_48L.mkdir(parents=True, exist_ok=True)
    root = WORK / "outputs"
    if "--reuse" not in sys.argv:
        phase(1, f"The scripts, with the fixed floor at {floor_text(config.PAPER_M_FLOOR_M)}")
        prepare()
        log = WORK / "logs"
        log.mkdir(parents=True, exist_ok=True)
        for stage in STAGES:
            with ThreadPoolExecutor(max_workers=max(1, min(len(stage), os.cpu_count() or 2))) as ex:
                for s, rc, dt in ex.map(lambda s: run_step(s, root, log), stage):
                    info(f"{s} {dt:.0f} s")
                    if rc:
                        raise SystemExit(f"48l: {s} failed (exit {rc}); see {log / (Path(s).stem + '.log')}")

    phase(2, "What moved, and what must not")
    pub, new = key_numbers(paths.OUT_DIR), key_numbers(root)
    j = new.join(pub[["value"]].rename(columns={"value": "published"}), how="left").fillna({"published": ""})
    j["moved"] = [moved(a, b) for a, b in zip(j["value"], j["published"])]
    names = j.index.get_level_values("key").str.lower()
    j["fixed"] = [any(t in k for t in FIXED) for k in names]
    keep = j[j["moved"] | j["fixed"]]
    rr = ReportNumbers()
    old, now = floor_text(config.DRAINAGE_DATUM), floor_text(config.PAPER_M_FLOOR_M)
    for (k, w, e), r in keep.iterrows():
        v = r["value"]
        try:
            v = float(v)
        except ValueError:
            pass
        rr.add(f"floor3_{k}", v, unit=r["unit"], well=w, era=e, note=r["note"].replace(old, now).replace(old[:-2] + "m", now[:-2] + "m"))
    rr.add("floor3_depth_m", config.PAPER_M_FLOOR_M, unit="m", note="Paper M's fixed floor, below ground at every well")
    rr.add("floor3_n_keys_moved", int(j["moved"].sum()), unit="keys", note="report numbers that differ from the published run's, of the scripts this step repeats")

    V = lambda t, k: float(t.xs(k, level="key")["value"].iloc[0])               # noqa: E731
    rows, bad = [], []
    for name, unit, kb, ka, km in config.PAPER_M_FLOOR_TESTS:
        b0, b1 = V(pub, kb), V(new, kb)
        m0, m1 = (V(pub, km), V(new, km)) if km else (np.nan, np.nan)
        if abs(b1 - b0) > STILL or (km and abs(m1 - m0) > STILL):
            bad.append(name)
        rows.append({"test": name, "unit": unit, "balance_level": b1, "fixed_3p0m": V(new, ka), "fixed_3p7m": V(pub, ka), "fixed_mean_high_water": m1})
    T = pd.DataFrame(rows)
    if bad:
        raise SystemExit(f"48l: results that do not depend on the fixed depth moved: {', '.join(bad)}")

    phase(3, "SQ-27, by the register's rule")
    def side(r):
        a, b = (abs(r["balance_level"]), abs(r["fixed_3p0m"])) if r["unit"] == "m" else (-r["balance_level"], -r["fixed_3p0m"])
        return "level" if abs(a - b) <= config.PAPER_M_FLOOR_LEVEL else "fitted level" if a < b else "3.0 m"
    T["better"] = T.apply(side, axis=1)
    T["scored_by_rule"] = T["test"].isin(config.PAPER_M_FLOOR_RULE)
    q = T.loc[T["scored_by_rule"], "better"]
    n_b, n_f, n_l = (int((q == s).sum()) for s in ("fitted level", "3.0 m", "level"))
    verdict = "fitting has an advantage" if n_b >= 2 and n_f == 0 else "the shallow fixed floor does as well" if n_l + n_f >= 3 else "mixed"
    T.to_csv(paths.OUT_48L_DEPTHS, index=False, float_format="%.5g"); saved(paths.OUT_48L_DEPTHS.name)
    for k, v, n in (("n_better", n_b, "the fitted level is better"), ("n_worse", n_f, "the floor at 3.0 m is better"), ("n_level", n_l, "the two are level")):
        rr.add(f"floor3_sq27_{k}", v, unit="tests", note=f"of SQ-27's four tests, those on which {n}")
    w = pd.read_csv(paths.OUT_50_SPLIT_DATUM)                                   # one depth at every well: the open dune's median score at each
    w = w[w["well"].map(normalize_well_name).isin(open_set_wells())].groupby(["direction", "datum_m"])["nse"].median()
    for d in ("fwd", "rev"):
        rr.add(f"floor3_sweep_best_depth_m_{d}", float(w[d].idxmax()), unit="m", note="one fixed depth at every open-dune well: the depth with the best median split NSE")
        rr.add(f"floor3_sweep_best_nse_{d}", float(w[d].max()), unit="-", note="and that score")
        for z in config.PAPER_M_FLOOR_SWEEP:
            rr.add(f"floor3_sweep_nse_{d}_{z:.1f}".replace(".", "p"), float(w[d].loc[z]), unit="-", note=f"the fixed floor at {z:.1f} m at every open-dune well: median split NSE")
    rr.add("floor3_sq27_verdict", verdict, unit="text", note="SQ-27's rule")
    for f in sorted(paths.DIR_48L.glob("48l_*")):                               # an old copy must not outlive the list it came from
        if f not in (paths.OUT_48L_DEPTHS, paths.OUT_48L_REPORT_NUMBERS):
            f.unlink()
    for name in config.PAPER_M_FLOOR_FILES:
        hit = [p for p in root.glob(f"**/{name}")]
        if len(hit) != 1:
            raise SystemExit(f"48l: {name}: {len(hit)} copies in the working tree, one expected")
        shutil.copyfile(hit[0], paths.DIR_48L / f"48l_{name}")
    saved(f"{len(config.PAPER_M_FLOOR_FILES)} tables and figures")
    rr.save(paths.OUT_48L_REPORT_NUMBERS); saved(f"{paths.OUT_48L_REPORT_NUMBERS.name} ({len(rr.rows)} rows)")
    for r in T.itertuples():
        result(r.test, f"fitted level {r.balance_level:.2f}, 3.0 m {r.fixed_3p0m:.2f}, 3.7 m {r.fixed_3p7m:.2f}, mean high water {r.fixed_mean_high_water:.2f}: {r.better}")
    result("SQ-27", verdict)
    if n_b + n_f + n_l != len(config.PAPER_M_FLOOR_RULE):
        warn("SQ-27: a scored test is missing from PAPER_M_FLOOR_TESTS")
    done(SCRIPT_ID)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
