"""
48s_felled_block.py - the wells in and beside the block felled in December 2017, FE1 to FE4 and LIS1
====================================================================================================

A step of its own (CLAUDE.md section 1). SQ-38. Martin, NRG coordinator thread, 2026-12-31: 19:11 UTC "The forest section. Are we ignoring the FE
series of wells and LIS"; 19:14 UTC, on adding them, "do we actually add them to the Gantt chart of wells as well?"

METHOD
  The five wells were first read between July 2015 and November 2017 and are not in the reference network, because the felling stands inside their
  records. All five were read through the comparison window. There the balance-level model is fitted at each (Script 03's fit), run freely over the
  window, and tested inside it: fitted on one side of config.FELLED_BLOCK_SPLIT and run over the other, both ways. WMC3, the main forest and the
  open-dune wells are run the same way, since a test on half the window is harder than the paper's own split and cannot be set beside it.

LIMITS
  Added after a trial had shown the result: a description, no verdict. Four years a side, all of it after the felling; so nothing here measures what
  the felling did (Script 10 does that). The five stand within 100 m of one another's ground and are not five separate sites.

READS   01_climate.csv, 01_wells_clean.csv, 01_locations.csv, 03_03, 03_16 (the check)
OUTPUTS (outputs/48s_felled_block/, paths.DIR_48S; --out writes elsewhere, for a trial)
  48s_01_per_well.csv, 48s_report_numbers.csv (felledblock_*)
"""
from __future__ import annotations

__version__ = "1.0.1"  # 2026-12-31 (changelog 2026-12-31j; D-400): the text it writes says "fitted level", not "balance level"; earlier: Hollingham (2026) - 2026-12-31 (changelog 2026-12-31i; SQ-38; Martin, NRG coordinator thread, 19:11 and 19:14 UTC). First issue.

import argparse
import importlib.util
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
if str(REPO / "src") not in sys.path:
    sys.path.insert(0, str(REPO / "src"))

import numpy as np                                            # noqa: E402
import pandas as pd                                           # noqa: E402

from utils import config, paths                               # noqa: E402
from utils.console_utils import banner, done, result, saved   # noqa: E402
from utils.data_utils import normalize_well_name              # noqa: E402
from utils.report_numbers_utils import ReportNumbers          # noqa: E402
from utils.reclen_common import SIG_P                                # noqa: E402
from utils.well_sets import open_set_wells                    # noqa: E402

SCRIPT_ID = "48s"
STILL = 1e-6                                                  # the main-forest fits must repeat Script 03's


def script_50c():
    spec = importlib.util.spec_from_file_location("_s50c_for_48s", REPO / "src" / "50c_transfer.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def main(out: str | None = None) -> int:
    banner(SCRIPT_ID, "The wells in and beside the felled block (SQ-38)", __version__)
    out = Path(out) if out else paths.DIR_48S
    out.mkdir(parents=True, exist_ok=True)
    m = script_50c()
    lev, cols, cl, _master = m.load_inputs()
    raw = pd.read_csv(paths.INT_WELLS_CLEAN, index_col=0, parse_dates=True)
    raw.columns = [normalize_well_name(c) for c in raw.columns]
    lev = {**{normalize_well_name(k): lev[c] for k, c in cols.items()}, **{w: raw[w] for w in config.FELLED_BLOCK_WELLS}}
    loc = pd.read_csv(paths.INT_LOCATIONS)
    loc = loc.assign(w=loc["Name"].map(normalize_well_name)).set_index("w")
    a, b, mid = pd.Timestamp(config.COMPARISON_WINDOW_START), pd.Timestamp(config.REFERENCE_CUTOFF_DATE), pd.Timestamp(config.FELLED_BLOCK_SPLIT)
    fell = pd.Timestamp(config.CLEARFELL_DATE_ISO)

    def fit(h):
        return m.fit_frame(m.build_ssm_frame(h, cl, lag=m.HEADLINE_LAG, drainage_datum=m.DRAINAGE_DATUM), True)

    def run(h, f, w):
        if f is None:                                         # too few months for a fit on that side: no score
            return np.nan, np.nan
        ix = pd.date_range(h.index[0], h.index[-1], freq="MS")
        c = cl.reindex(ix)
        r = pd.Series(m.simulate_ssm(float(h.iloc[0]), c["P_m"].values[1:], c["PET"].values[1:], f["beta_1_recharge"], f["beta_2_atmospheric_draw"], f["beta_3_drainage"],
                                     drainage_datum=m.run_datum(f, True, m.DRAINAGE_DATUM)), index=ix[1:])
        o = m.drop_filled(h.iloc[1:], w)
        e = r.reindex(o.index) - o
        return float(1 - (e ** 2).sum() / ((o - o.mean()) ** 2).sum()), float(e.mean())

    groups = {"felled_block": config.FELLED_BLOCK_WELLS, "wmc3": ("wmc3",), "main_forest": config.WELLSET_MAIN_FOREST_10, "open_dune": sorted(map(normalize_well_name, open_set_wells()))}
    rows = []
    for g, wells in groups.items():
        for w in wells:
            h = lev[w].dropna()
            z = h[(h.index >= a) & (h.index <= b)]
            e, l = z[z.index < mid], z[z.index >= mid]
            f = m._censored_well_fit(h, cl, m.dry_bounds(w), config.LCSC_DATA_LIMIT, True, start=m.RECORD_FIT_START)      # as Script 03 fits the window
            if f is None:
                raise SystemExit(f"48s: no window fit at {w}")
            fwd, rev = run(l, fit(e), w), run(e, fit(l), w)
            rows.append(dict(well=w, group=g, first_read=h.index[0].strftime("%Y-%m"), months_before_felling=int((h.index < fell).sum()), months_in_window=len(z),
                             in_felled_block=bool(loc.loc[w, "in_clearfell"]), distance_to_block_m=float(loc.loc[w, "dist_clearfell_m"]), mean_level_m=float(z.mean()),
                             beta_1=f["beta_1_recharge"], beta_2=f["beta_2_atmospheric_draw"], beta_3=f["beta_3_drainage"], p_beta_3=f["pvalue_beta_3"],
                             identified=bool(f["beta_3_drainage"] > 0 and f["pvalue_beta_3"] < SIG_P), balance_level_m=-m.run_datum(f, True, m.DRAINAGE_DATUM),
                             nse_window=run(z, f, w)[0], nse_fwd=fwd[0], bias_fwd_m=fwd[1], nse_rev=rev[0], bias_rev_m=rev[1]))
    T = pd.DataFrame(rows)
    ref = pd.read_csv(paths.OUT_03_MODEL_B_PERSISTENCE)
    ref = ref[ref["level"] == "well"].assign(w=lambda d: d["well"].map(normalize_well_name)).set_index("w")["beta_3_B"]
    gap = (T.set_index("well")["beta_3"] - ref).dropna().abs()
    result("beta_3 beside Script 03's", f"{(gap <= STILL).sum()} of {len(gap)} wells the same; largest gap {gap.max():.3g} at {gap.idxmax()}")
    if gap.max() > STILL:
        raise SystemExit("48s: the window fits do not repeat Script 03's")
    T.to_csv(out / paths.OUT_48S_PER_WELL.name, index=False, float_format="%.5g")

    rr = ReportNumbers()
    for g, d in T.groupby("group", sort=False):
        for c in ("nse_window", "nse_fwd", "nse_rev"):
            rr.add(f"felledblock_{g}_{c}", float(d[c].median()), unit="-", note=f"{g}: median {c} of the fitted-level model over {int(d[c].notna().sum())} wells")
        rr.add(f"felledblock_{g}_n", len(d), unit="wells", note=f"{g}: wells")
        rr.add(f"felledblock_{g}_n_identified", int(d["identified"].sum()), unit="wells", note=f"{g}: wells whose beta_3 the window identifies")
        result(g, f"n {len(d)}; window {d['nse_window'].median():.2f}, fwd {d['nse_fwd'].median():.2f}, rev {d['nse_rev'].median():.2f}; identified {d['identified'].sum()}")
    for r in T[T["group"].isin(["felled_block", "wmc3"])].itertuples():
        for c in ("nse_window", "nse_fwd", "nse_rev", "beta_3", "balance_level_m", "distance_to_block_m", "months_before_felling"):
            rr.add(f"felledblock_{r.well}_{c}", float(getattr(r, c)), unit="-", note=f"{r.well.upper()}: {c}")
        result(r.well, f"{r.first_read}, {r.months_before_felling} before; b3 {r.beta_3:.3f} (p {r.p_beta_3:.3f}, {r.identified}); level {r.balance_level_m:.2f}; {r.nse_window:.2f} / {r.nse_fwd:.2f} / {r.nse_rev:.2f}")
    rr.save(out / paths.OUT_48S_REPORT_NUMBERS.name)
    saved(f"{out.name}: 1 table, report numbers")
    done(SCRIPT_ID)
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--out", help="write here instead of outputs/ (a trial)")
    raise SystemExit(main(ap.parse_args().out))
