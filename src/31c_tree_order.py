"""
31c_tree_order.py - How firm the top of the cluster tree is: which wells part first, and how many clusters the height ratio picks
==================================================================================================================================

A step of its own (CLAUDE.md section 1). Correcting one reading (D17, January 2021) changed the first split of Script 02's Ward tree from east
against west to the Main Forest against the rest, with every well's group unchanged. Martin, NRG coordinator thread, 2027-01-01 14:25 UTC (card):
keep the same groups, and reword the text that reads the first split as east against west. SQ-44 in notes/reference/QUESTION_REGISTER.md: a
description, no mark.

METHOD
  The frame Script 02 clusters (clustering_frame(): readings from January 2010, dry months blank) is redrawn three ways, Script 02's own distance and
  linkage each time: (1) moving blocks of 12 months, as many as the record holds, CLUSTER_MONTH_BOOT_N times; (2) one month left out at a time; (3)
  one well left out at a time. The first split of each tree is set against two: the Main Forest (C4) from the rest, and the east (C1 Lake Edge and C2
  Dune) from the rest, by the published groups (Script 02's consensus membership). It is named for the one it misplaces fewer wells against, so every
  tree gets a name and no cutoff is chosen. Counts of the trees that match within 3 to 10 wells are written beside it, because a split can lie nearer
  one of the two and still match neither well.
  The height ratio (the merge that ends a k-cluster cut over the one that starts it, k = 2 to 7) is read from the same tree; D-348 chose k by it.

LIMITS
  Blocks repeat some months and leave others out, so a redrawn tree carries less information than the record. It measures how much the order of the
  splits owes to the months that happen to be in the record, not whether the groups are real.

READS   Script 01's reference wells through Script 02's clustering_frame()
OUTPUTS (outputs/31c_tree_order/, paths.DIR_31C; --out writes elsewhere, for a trial)
  31c_01_top_split.csv, 31c_report_numbers.csv (treeorder_*)
"""
from __future__ import annotations

__version__ = "1.0.0"  # Hollingham (2026) - 2027-01-01 (changelog 2027-01-01g; SQ-44; Martin, NRG coordinator thread, 14:25 UTC). First issue.

import argparse
import importlib.util
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
if str(REPO / "src") not in sys.path:
    sys.path.insert(0, str(REPO / "src"))

import numpy as np                                            # noqa: E402
import pandas as pd                                           # noqa: E402
from scipy.cluster.hierarchy import fcluster, linkage         # noqa: E402

from utils import paths                                       # noqa: E402
from utils.console_utils import banner, done, phase, result, saved   # noqa: E402
from utils.data_utils import normalize_well_name as nw        # noqa: E402
from utils.report_numbers_utils import ReportNumbers          # noqa: E402

SCRIPT_ID = "31c"
WITHIN = (3, 5, 8, 10)                                        # wells on the wrong side: the sweep written beside the name
K_RANGE = range(2, 8)


def load_sibling(fname: str, alias: str):
    spec = importlib.util.spec_from_file_location(alias, Path(__file__).parent / fname)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[alias] = mod
    spec.loader.exec_module(mod)
    return mod


def main(out_dir: str | None = None) -> int:
    banner(SCRIPT_ID, "How firm the top of the cluster tree is (SQ-44)", __version__)
    out = Path(out_dir) if out_dir else paths.DIR_31C
    out.mkdir(parents=True, exist_ok=True)
    s02 = load_sibling("02_clustering.py", "s02_for_31c")
    X = s02.clustering_frame()
    tree = lambda f: linkage(s02._correlation_distance(f)[0], method="ward")                         # noqa: E731
    stats = pd.read_csv(paths.INT_CLUSTER_STATS)
    group = dict(zip(stats["Name_Original"].map(nw), stats["Hydro_Cluster"].astype(int)))
    lab = np.array([group[nw(c)] for c in X.columns])

    def read(Z: np.ndarray, lab: np.ndarray) -> tuple[int, int, int]:
        """Wells astray from forest against the rest, from east against the rest, and the k the height ratio picks."""
        one = fcluster(Z, 2, "maxclust") == 1
        off = lambda side: int(min((one != side).sum(), (one == side).sum()))                        # noqa: E731
        h = Z[::-1, 2]
        return off(lab == 4), off(np.isin(lab, (1, 2))), max(K_RANGE, key=lambda k: h[k - 2] / h[k - 1])

    phase(1, "The full record, and the redrawn trees")
    got = {"full record": [read(tree(X), lab)]}
    rng, n = np.random.default_rng(s02.CLUSTER_MONTH_BOOT_SEED), len(X)
    got["12-month blocks"] = [read(tree(X.iloc[s02._block_sample(n, s02.CLUSTER_MONTH_BLOCK_MONTHS, rng)]), lab) for _ in range(s02.CLUSTER_MONTH_BOOT_N)]
    got["one month left out"] = [read(tree(X.drop(index=m)), lab) for m in X.index]
    got["one well left out"] = [read(tree(X.drop(columns=c)), np.delete(lab, i)) for i, c in enumerate(X.columns)]
    rows = []
    for name, g in got.items():
        d = {"redrawn": name, "n": len(g)}
        a = np.array(g)
        fst = a[:, 0] < a[:, 1]
        d.update(nearer_forest_first=int(fst.sum()), nearer_east_west=int((~fst).sum()))
        for t in WITHIN:
            d.update({f"forest_first_within_{t}": int((fst & (a[:, 0] <= t)).sum()), f"east_west_within_{t}": int((~fst & (a[:, 1] <= t)).sum())})
        d.update({f"height_ratio_picks_k{k}": int((a[:, 2] == k).sum()) for k in K_RANGE})
        rows.append(d)
    T = pd.DataFrame(rows)
    print(T.T.to_string())
    T.to_csv(out / paths.OUT_31C_SPLITS.name, index=False)

    rn = ReportNumbers()
    for r, p in zip(rows, ("full", "blocks", "month_out", "well_out")):
        for k, v in r.items():
            if k != "redrawn":
                rn.add(f"treeorder_{p}_{k}", v, unit="count", note=f"{r['redrawn']}: {k.replace('_', ' ')}, of {r['n']} trees")
                if k != "n":
                    rn.add(f"treeorder_{p}_{k}_pct", 100.0 * v / r["n"], unit="%", note=f"{r['redrawn']}: share of {r['n']} trees")
    rn.save(out / paths.OUT_31C_REPORT_NUMBERS.name)
    b = rows[1]
    result("first split, 12-month blocks", f"nearer forest against the rest {b['nearer_forest_first']}, nearer east against the rest {b['nearer_east_west']} of {b['n']}")
    saved(f"{out.name}: 1 table, report numbers")
    done(SCRIPT_ID)
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--out", default=None)
    raise SystemExit(main(ap.parse_args().out))
