"""
48u_learnt_models.py - Two models learnt from the data, against the fitted-level model
=====================================================================================

A step of its own (CLAUDE.md section 1). SQ-40, its models and marks written before the run. Martin, NRG coordinator thread, 2026-12-31:
19:38 UTC "could claude come up with a machine learnt model which can beat the models described?"; 19:44 UTC "Yes, test it properly and write it
up as a section."

METHOD
  L  lagged-weather regression: at each well, ridge regression of the level on the month's and the previous month's rain and PET, their
     exponentially weighted means at config.LEARNT_HALF_LIVES_MO, and the season. One penalty for all wells, from config.LEARNT_PENALTIES, chosen
     by leaving out two-year blocks inside the fitting years (one-year blocks where the record is under five years).
  T  the average of the fitted-level model's run and extremely randomized trees fitted to all the wells of the group at once, on the same weather
     and each well's mean, standard deviation and tenth percentile in the fitting years.
  Both are driven by weather alone, and are given no starting level. The fitted-level run is the pipeline's own at every test.
  Marked: the readings since February 2026 (43 open-dune wells), Ranwell's seasons of 1951-53, the main forest each side of January 2018.
  Beside the marks: the regression is linear, so it is run on the paper's 2050s and 2080s climates (the seasonal factors on the observed
  climatology, held until the level repeats each year), at every penalty, and on the fitted-level model's own run, whose projected change is known.
  Reported: the open dune each side of January 2018 and from 24 months of record, 1989-96, 2005-09, the coastal forest.

LIMITS
  The two models were chosen on the reported tests, so those are not blind. A tree cannot give a level outside those it was fitted to, so T has no
  projection for another climate.

READS   01_climate.csv, 01_wells_clean.csv, 50_48, 39_02, 39b_04, 48t_01, 44_04 and Script 44's inputs, 03_16
OUTPUTS (outputs/48u_learnt_models/, paths.DIR_48U; --out writes elsewhere, for a trial)
  48u_01_scores_per_well.csv, 48u_02_forecasts_2026.csv, 48u_03_summary.csv, 48u_04_projection_per_well.csv, 48u_05_forecast_2026.png, 48u_report_numbers.csv (learnt_*)
"""
from __future__ import annotations

__version__ = "1.0.0"  # Hollingham (2026) - 2026-12-31 (changelog 2026-12-31k; SQ-40; Martin, NRG coordinator thread, 19:38 and 19:44 UTC): first issue

import argparse
import importlib.util
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
if str(REPO / "src") not in sys.path:
    sys.path.insert(0, str(REPO / "src"))

import numpy as np                                            # noqa: E402
import pandas as pd                                           # noqa: E402
from sklearn.ensemble import ExtraTreesRegressor              # noqa: E402
from sklearn.linear_model import Ridge                        # noqa: E402

from utils import config, paths                               # noqa: E402
from utils.console_utils import banner, done, phase, result, saved  # noqa: E402
from utils.data_utils import normalize_well_name              # noqa: E402
from utils.model_utils import climate_forcing_change_12, scenario_scales_12, sustained_monthly_response  # noqa: E402
from utils.report_numbers_utils import ReportNumbers          # noqa: E402
from utils.well_sets import open_set_wells                    # noqa: E402

SCRIPT_ID = "48u"
MODELS = {"B": "fitted-level model", "L": "lagged-weather regression", "T": "average of the fitted-level model and random trees"}


def load(fname: str):
    spec = importlib.util.spec_from_file_location("_" + fname[:3] + "_for_48u", REPO / "src" / fname)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def features(wx: pd.DataFrame) -> pd.DataFrame:
    """The weather each model sees: nothing later than the month itself. The one missing month of rain (June 1941) takes its calendar mean."""
    P = wx["P_m"].fillna(wx["P_m"].groupby(wx.index.month).transform("mean"))
    F = {}
    for n, x in (("P", P), ("E", wx["PET"])):
        F[n], F[n + "_prev"] = x, x.shift(1)
        for h in config.LEARNT_HALF_LIVES_MO:
            F[f"{n}_{h}"] = x.ewm(halflife=h).mean()
    F["sin"], F["cos"] = np.sin(2 * np.pi * wx.index.month / 12), np.cos(2 * np.pi * wx.index.month / 12)
    return pd.DataFrame(F, index=wx.index)


def regression(F, tr, ix, a) -> pd.DataFrame:
    Z = (F - F.loc[tr.index].mean()) / F.loc[tr.index].std()
    return pd.DataFrame({w: Ridge(alpha=a).fit(Z.loc[y.index], y).predict(Z.loc[ix]) for w, y in ((w, tr[w].dropna()) for w in tr)}, index=ix)


def penalty(F, tr) -> float:
    yrs = tr.index.year
    ys = sorted(set(yrs))
    step = 2 if len(ys) >= 5 else 1
    sq = {}
    for a in config.LEARNT_PENALTIES:
        e = []
        for i in range(0, len(ys), step):
            t = np.isin(yrs, ys[i:i + step])
            e.append(((regression(F, tr[~t], tr.index[t], a) - tr[t]) ** 2).values.ravel())
        sq[a] = float(np.nanmean(np.concatenate(e)))
    return min(sq, key=sq.get)


def trees(F, tr, ix) -> pd.DataFrame:
    m, s, lo = tr.mean(), tr.std(), tr.quantile(0.1)
    y = ((tr - m) / s).stack().dropna()
    D = pd.DataFrame({"m": m, "s": s, "lo": (lo - m) / s})
    X = np.hstack([F.loc[y.index.get_level_values(0)].values, D.loc[y.index.get_level_values(1)].values])
    g = ExtraTreesRegressor(config.LEARNT_TREES, min_samples_leaf=config.LEARNT_LEAF, n_jobs=1, random_state=0).fit(X, y.values)
    return pd.DataFrame({w: g.predict(np.hstack([F.loc[ix].values, np.tile(D.loc[w].values, (len(ix), 1))])) * s[w] + m[w] for w in tr}, index=ix)


def sustained(F, tr, a, dP12, dE12) -> pd.DataFrame:
    """The regression's change of level (month 1-12 by well) once a changed climatology has been in force long enough to repeat."""
    yrs = 60
    ix = pd.date_range("2001-01-01", periods=12 * yrs, freq="MS")
    D = features(pd.DataFrame({"P_m": np.tile(dP12, yrs), "PET": np.tile(dE12, yrs)}, index=ix)).iloc[-12:] / F.loc[tr.index].std()
    D[["sin", "cos"]] = 0.0                                                    # the season is the same season
    Z = (F - F.loc[tr.index].mean()) / F.loc[tr.index].std()
    out = {}
    for w in tr:
        y = tr[w].dropna()
        out[w] = D.values @ Ridge(alpha=a).fit(Z.loc[y.index], y).coef_
    return pd.DataFrame(out, index=range(1, 13))


def scores(o: pd.Series, p: pd.Series) -> dict:
    e = (p.reindex(o.index) - o).dropna()
    o = o.loc[e.index]
    return dict(n=len(e), nse=float(1 - (e ** 2).sum() / ((o - o.mean()) ** 2).sum()), rmse_m=float(np.sqrt((e ** 2).mean())), mean_error_m=float(e.mean()))


def figure(O, P, cal, parts, path) -> int:
    """(a) the forecasts of 2026 beside the readings, median of the wells read in every month; (b) what the regression makes of a known fall."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from utils.render_utils import MPL_DEFAULTS
    ws = [w for w in P["B"] if w in O and O[w].notna().all()]
    with plt.rc_context(MPL_DEFAULTS):
        fig, (ax, bx) = plt.subplots(1, 2, figsize=(9.6, 3.9), gridspec_kw={"width_ratios": [1.75, 1]}, layout="constrained")
        x = range(len(O))
        for d, c, ls, lab in ((cal, "#9aa4ae", "--", "Usual level for the month, 2018 to 2025"), (P["L"], "#d17a22", "-", "Lagged-weather regression"), (P["B"], "#1f6fb2", "-", "Fitted-level model")):
            ax.plot(x, d[ws].median(axis=1).values, color=c, ls=ls, lw=1.8, label=lab)
        ax.plot(x, O[ws].median(axis=1).values, "o", color="black", ms=5.5, label="Readings")
        ax.set_xticks(list(x), [f"{m:%b}" for m in O.index])
        ax.set_ylabel("Depth to water (m)")
        ax.yaxis.set_major_formatter(lambda v, _: f"{abs(v):.1f}")
        ax.legend(fontsize=8, frameon=False, loc="upper right")
        ax.set_title(f"(a) March to November 2026, median of {len(ws)} wells", fontsize=9.5, loc="left")
        for i, (part, (known, back)) in enumerate(parts.items()):
            for off, v, c, lab in ((-0.2, known, "#1f6fb2", "Fitted-level model (known)"), (0.2, back, "#d17a22", "Regression trained on its run")):
                bx.bar(i + off, -v, 0.36, color=c, label=lab if i == 0 else None)
                bx.text(i + off, -v + 0.012, f"{-v:.2f}", ha="center", fontsize=8.5)
        bx.set_xticks(range(len(parts)), [f"From {k}" for k in parts])
        bx.set_ylim(0, 1.12)
        bx.set_ylabel("Summer fall by the 2080s (m)")
        bx.legend(fontsize=8, frameon=False, loc="upper left")
        bx.set_title("(b) Recovering a known fall", fontsize=9.5, loc="left")
        fig.savefig(path, dpi=300)
        plt.close(fig)
    return len(ws)


def main(out: str | None = None) -> int:
    banner(SCRIPT_ID, "Two models learnt from the data (SQ-40)", __version__)
    out = Path(out) if out else paths.DIR_48U
    out.mkdir(parents=True, exist_ok=True)
    s48t, s44, m = load("48t_forecast_2026.py"), load("44_ranwell_hindcast.py"), load("50c_transfer.py")
    cl = pd.read_csv(paths.INT_CLIMATE, index_col=0, parse_dates=True)
    wx = s48t.weather_to_2026(cl)
    F = features(wx).iloc[1:]
    G = s48t.groups()
    od, split = G["open_dune"], pd.Timestamp(config.COMPARISON_WINDOW_START)
    sp = pd.read_csv(paths.OUT_50_SPLIT_SERIES, parse_dates=["month"])
    sp = sp[(sp["form"] == "B") & ~sp["filled"].astype(bool)].assign(well=lambda d: d["well"].map(normalize_well_name))
    obs = {d: sp[sp["direction"] == d].pivot(index="month", columns="well", values="observed_m") for d in ("fwd", "rev")}
    lvl = {d: sp[sp["direction"] == d].pivot(index="month", columns="well", values="predicted_m") for d in ("fwd", "rev")}
    rows, chosen = [], {}

    def both(name, tr, ix, base):
        a = chosen[name] = penalty(F, tr)
        return {"B": base, "L": regression(F, tr, ix, a), "T": (trees(F, tr, ix) + base) / 2}

    def test(name, group, P, te):
        for w in te:
            o = te[w].dropna()
            rows.extend(dict(test=name, group=group, well=w, model=k, **scores(o, p[w])) for k, p in P.items())

    phase(1, "Each side of January 2018, and from 24 months")
    for g in ("open_dune", "main_forest", "coastal_forest"):
        ws = G[g]
        for d, o in (("fwd", "rev"), ("rev", "fwd")):
            te = obs[d][ws].dropna(how="all")
            test(f"split_{d}", g, both(f"split_{d}_{g}", obs[o][ws].dropna(how="all"), te.index, lvl[d][ws].reindex(te.index)), te)
    a24 = split - pd.DateOffset(months=24)
    lev, cols, cl0, _ = m.load_inputs()
    base, te = {}, obs["fwd"][od]
    for w in od:
        h = lev[cols[w]].dropna()
        fr = m.build_ssm_frame(h[h.index < split], cl0, lag=m.HEADLINE_LAG, drainage_datum=m.DRAINAGE_DATUM)
        f = m.fit_frame(fr[fr.index >= a24], True)
        z = h[h.index >= split]
        if f is None or f["beta_3_drainage"] <= 0:
            continue
        ix = pd.date_range(z.index[0], z.index[-1], freq="MS")
        base[w] = pd.Series(m.simulate_ssm(float(z.iloc[0]), cl0["P_m"].reindex(ix).values[1:], cl0["PET"].reindex(ix).values[1:], f["beta_1_recharge"], f["beta_2_atmospheric_draw"],
                                           f["beta_3_drainage"], drainage_datum=m.run_datum(f, True, m.DRAINAGE_DATUM)), index=ix[1:])
    ws = list(base)
    test("months24", "open_dune", both("months24", obs["rev"].loc[a24:, ws], te.index, pd.DataFrame(base).reindex(te.index)), te[ws])

    phase(2, "1989-96 and 2005-09, fitted on the comparison window")
    now = obs["fwd"]
    a = pd.read_csv(paths.OUT_39_SERIES, parse_dates=["month"]).assign(well=lambda d: d["well"].map(normalize_well_name))
    b = pd.read_csv(paths.OUT_39B_OPEN_SERIES, parse_dates=["month"]).assign(well=lambda d: d["well"].map(normalize_well_name))
    for name, d, oc, pc in (("y1989_96", a, "observed_m_bg", "predicted_b_m_bg"), ("y2005_09", b, "observed_m", "pred_B")):
        d = d[d["well"].isin(od)].groupby(["month", "well"])[[oc, pc]].mean().unstack()
        te = d[oc].dropna(how="all")
        ws = list(te)
        P = both(name, now[od], te.index, d[pc].reindex(te.index).reindex(columns=od))
        test(name, "open_dune", {k: p[ws] for k, p in P.items()}, te)

    phase(3, "Ranwell's seasons of 1951-53")
    lv, _rg, _pm, sites, wb, _diag, clr, _md, loc, wc = s44.load_inputs()
    ms = s44.modern_surface(wc, loc, wb)
    ms.index = [normalize_well_name(w) for w in ms.index]
    sites = sites.set_index("site_no")
    ro = lv.assign(month=lv["date"].dt.to_period("M")).groupby(["site_no", "month"])["level_m_od"].mean()
    c3 = pd.read_csv(paths.OUT_03_MODEL_B_PERSISTENCE)
    c3 = c3[c3["level"] == "well"].assign(w=lambda d: d["well"].map(normalize_well_name)).set_index("w")
    mets = pd.read_csv(paths.OUT_44_METRICS).assign(w=lambda d: d["well"].map(normalize_well_name))
    openw = set(open_set_wells()) | {normalize_well_name(w) for w in config.OPEN_SET_RANWELL_KEEP}
    mets = mets[mets["w"].isin(openw)]
    tw = sorted(set(od) | set(mets["w"]))
    ix = pd.date_range("1950-01-01", "1954-01-01", freq="MS")
    run = {}
    for w in sorted(set(mets["w"])):
        r, s = c3.loc[w], ms.loc[w]
        run[w] = s44.hindcast_series(clr, (r["beta_1_B"], r["beta_2_B"], r["beta_3_B"]), float(s["level_m_od"] - s["ground_m"]),
                                     drainage_datum=float(r["drainage_datum_m"] - r["alpha_B"] / r["beta_3_B"])).reindex(ix)
    P = both("ranwell", now[tw], ix, pd.DataFrame(run, index=ix).reindex(columns=tw))
    for p in mets.itertuples():
        for k, v in P.items():
            mid = (v[p.w] + v[p.w].shift(1)) / 2 + float(ms.loc[p.w, "ground_m"])
            mid.index = mid.index.to_period("M")
            c = s44.compare(ro.loc[int(p.site_no)], mid, float(sites.loc[int(p.site_no), "height_m_od"]))
            if k == "B" and abs(c["nse_after_offset"] - p.nse_after_offset_modelB) > 5e-4:
                raise SystemExit(f"48u: the fitted-level run at {p.w} does not repeat Script 44's")
            rows.append(dict(test="ranwell", group=f"site {int(p.site_no)}", well=p.w, model=k, n=c["n"], nse=c["nse_after_offset"], mean_error_m=c["offset_m"]))

    phase(4, "The forecasts since February 2026")
    f26 = pd.read_csv(paths.OUT_48T_FORECASTS, parse_dates=["month"])
    f26 = f26[f26["model"] == "B"].pivot(index="month", columns="well", values="forecast_m")
    fc = {}
    for g in ("open_dune", "main_forest", "coastal_forest"):
        fc[g] = both(f"forecast26_{g}", now[G[g]].dropna(how="all"), f26.index, f26[G[g]])
    pd.concat([p.stack().rename("forecast_m").rename_axis(["month", "well"]).reset_index().assign(group=g, model=k) for g, P in fc.items() for k, p in P.items() if k != "B"])[
        ["group", "well", "model", "month", "forecast_m"]].to_csv(out / paths.OUT_48U_FORECASTS.name, index=False, float_format="%.5g", date_format="%Y-%m")
    O = s48t.readings()
    if O is not None:
        O = O[O.index.isin(f26.index)]
        for g, P in fc.items():
            keep = [w for w in G[g] if w in O and O[w].notna().sum() >= config.FORECAST_2026_MIN_MONTHS]
            test("forecast26", g, P, O[keep])

    phase(5, "The summary and the marks")
    T = pd.DataFrame(rows)
    T.to_csv(out / paths.OUT_48U_SCORES.name, index=False, float_format="%.5g")
    rr, summ = ReportNumbers(), []
    T["g"] = np.where(T["test"] == "ranwell", "open_pairings", T["group"])
    for (t, g), d in T.groupby(["test", "g"], sort=False):
        q = d.pivot_table(index=["group", "well"], columns="model", values=["nse", "rmse_m", "mean_error_m"])
        for k in MODELS:
            v = {"nse": float(q["nse"][k].median()), "mean_error_m": float(q["mean_error_m"][k].median())}
            if t != "ranwell":
                v["rmse_m"] = float(q["rmse_m"][k].median())
            nearer = np.nan if k == "B" else int((q["nse"][k] > q["nse"]["B"]).sum())
            for c, x in v.items():
                rr.add(f"learnt_{t}_{g}_{k}_{c}", x, unit="-" if c == "nse" else "m", note=f"{MODELS[k]}, {t}, {g}: median {c} over {len(q)}")
            if k != "B":
                rr.add(f"learnt_{t}_{g}_{k}_n_nearer", nearer, unit="wells", note=f"{MODELS[k]}, {t}, {g}: how many of {len(q)} it scores above the fitted-level model")
            summ.append(dict(test=t, group=g, model=k, n_wells=len(q), **v, n_above_fitted_level=nearer))
        rr.add(f"learnt_{t}_{g}_n", len(q), unit="wells", note=f"{t}, {g}: wells or pairings")
        result(f"{t} {g} ({len(q)})", "; ".join(f"{k} NSE {q['nse'][k].median():.2f}, error {q['mean_error_m'][k].median():+.2f}" for k in MODELS))
    pd.DataFrame(summ).to_csv(out / paths.OUT_48U_SUMMARY.name, index=False, float_format="%.5g")
    val = {(r["test"], r["group"], r["model"]): r for r in summ}
    for k in ("L", "T"):
        marks = {2: val["ranwell", "open_pairings", k]["nse"] >= val["ranwell", "open_pairings", "B"]["nse"] - config.LEARNT_RANWELL_MARGIN,
                 3: sum(val[t, "main_forest", k]["nse"] - val[t, "main_forest", "B"]["nse"] for t in ("split_fwd", "split_rev")) >= 0}
        if O is not None:
            r, b0 = val["forecast26", "open_dune", k], val["forecast26", "open_dune", "B"]
            marks[1] = r["rmse_m"] <= (1 - config.LEARNT_GAIN) * b0["rmse_m"] and r["n_above_fitted_level"] >= config.LEARNT_SHARE * r["n_wells"]
        for i, ok in sorted(marks.items()):
            rr.add(f"learnt_mark_{i}_{k}", int(ok), unit="flag", note=f"SQ-40 mark {i}, {MODELS[k]}: met")
        result(f"marks, {MODELS[k]}", ", ".join(f"{i} {'met' if ok else 'NOT met'}" for i, ok in sorted(marks.items())))
    phase(6, "The 2050s and 2080s")
    c50 = pd.read_csv(paths.OUT_50_PROJ_DATUM)
    c50 = c50[np.isclose(c50["datum_m"], config.DRAINAGE_DATUM) & (c50["season"] == "summer")].assign(well=lambda d: d["well"].map(normalize_well_name))
    ref_c = cl.loc[config.RECORD_START_DISPLAY:config.REFERENCE_CUTOFF_DATE]                # Script 50b's climatology
    P12, E12 = (ref_c[c].groupby(ref_c.index.month).mean().values for c in ("P_m", "PET"))
    summer = list(config.SUMMER_DRY_CLIMATE_MONTHS)
    ws = [w for w in od if w in set(c50["well"])]
    tr = now[ws].dropna(how="all")
    own = {}
    for w in ws:                                                              # the fitted-level model's own run over the window
        r, h = c3.loc[w], tr[w].dropna()
        ixw = pd.date_range(h.index[0], h.index[-1], freq="MS")
        own[w] = pd.Series(m.simulate_ssm(float(h.iloc[0]), cl["P_m"].reindex(ixw).values[1:], cl["PET"].reindex(ixw).values[1:], r["beta_1_B"], r["beta_2_B"], r["beta_3_B"],
                                          drainage_datum=float(r["drainage_datum_m"] - r["alpha_B"] / r["beta_3_B"])), index=ixw[1:])
    own = pd.DataFrame(own).where(tr.notna())
    pen, proj, parts = penalty(F, tr), [], {}
    for scen, sc in config.UKCP18_SCENARIOS.items():
        sP, sE = scenario_scales_12(sc)
        dP, dE = P12 * (sP - 1), E12 * (sE - 1)
        ref_b = c50[c50["scenario"] == scen].set_index("well")["fall_model_b_m"]
        got = {a: sustained(F, tr, a, dP, dE).loc[summer].mean() for a in config.LEARNT_PENALTIES}
        known = sustained(F, own.dropna(how="all"), pen, dP, dE).loc[summer].mean()
        for w in ws:
            r = c3.loc[w]
            fb = float(np.mean(sustained_monthly_response(r["beta_3_B"], climate_forcing_change_12(r["beta_1_B"], r["beta_2_B"], P12, E12, sP, sE, interception=0.0))[np.array(summer) - 1]))
            if abs(fb - ref_b[w]) > 5e-4:
                raise SystemExit(f"48u: the projection at {w} ({fb:.4f}) does not repeat Script 50b's ({ref_b[w]:.4f})")
            proj.append(dict(scenario=scen, well=w, fitted_level_m=fb, regression_m=float(got[pen][w]), regression_on_model_run_m=float(known[w]),
                             **{f"regression_penalty_{a:g}_m": float(got[a][w]) for a in got}))
        d = pd.DataFrame([x for x in proj if x["scenario"] == scen])
        for c, what in (("fitted_level_m", "the fitted-level model"), ("regression_m", "the lagged-weather regression"), ("regression_on_model_run_m", "the regression fitted to the fitted-level model's own run")):
            rr.add(f"learnt_projection_{scen}_{c[:-2]}_median_m", float(d[c].median()), unit="m", note=f"{scen}: median sustained summer change of level, {what}, {len(d)} open-dune wells")
        nil, ob = np.zeros(12), own.dropna(how="all")
        for part, x, y in (("rain", dP, nil), ("evaporation", nil, dE)):         # the change each part brings: known, and as the regression returns it
            true = float(np.median([np.mean(sustained_monthly_response(c3.loc[w, "beta_3_B"], c3.loc[w, "beta_1_B"] * x - c3.loc[w, "beta_2_B"] * y)[np.array(summer) - 1]) for w in ws]))
            back = float(sustained(F, ob, pen, x, y).loc[summer].mean().median())
            rr.add(f"learnt_projection_{scen}_{part}_known_m", true, unit="m", note=f"{scen}: median change the {part} alone brings in the fitted-level model")
            rr.add(f"learnt_projection_{scen}_{part}_returned_m", back, unit="m", note=f"{scen}: the same, as the regression returns it from that model's own run")
            parts[part] = (true, back)                                           # the 2080s, last in the list, are drawn
            result(f"{scen} {part}", f"known {true:.3f}, returned {back:.3f}")
        h32 = max(config.LEARNT_HALF_LIVES_MO)
        sdE = float(cl["PET"].ewm(halflife=h32).mean().loc[tr.index].std())
        rr.add(f"learnt_projection_{scen}_pet_change_sd", float(dE.mean()) / sdE, unit="ratio", note=f"{scen}: the change in mean PET over the standard deviation, in the fitting years, of PET's {h32}-month weighted mean")
        rec = float(d["regression_on_model_run_m"].median() / d["fitted_level_m"].median())
        rr.add(f"learnt_projection_{scen}_recovered", rec, unit="ratio", note=f"{scen}: share of the fitted-level model's median change the regression recovers from that model's own run")
        pm = [float(d[f"regression_penalty_{a:g}_m"].median()) for a in got]
        rr.add(f"learnt_projection_{scen}_penalty_min_m", min(pm), unit="m", note=f"{scen}: the lowest median over the penalties tried")
        rr.add(f"learnt_projection_{scen}_penalty_max_m", max(pm), unit="m", note=f"{scen}: the highest median over the penalties tried")
        rr.add(f"learnt_projection_{scen}_r", float(d["fitted_level_m"].corr(d["regression_m"])), unit="-", note=f"{scen}: correlation of the two models' changes over the wells")
        rr.add(f"learnt_projection_{scen}_n_falls", int((d["regression_m"] < 0).sum()), unit="wells", note=f"{scen}: wells where the regression falls, of {len(d)}")
        result(scen, f"fitted level {d['fitted_level_m'].median():.2f}; regression {d['regression_m'].median():.2f} (penalties {min(pm):.2f} to {max(pm):.2f}); on the model's own run {d['regression_on_model_run_m'].median():.2f}; r {d['fitted_level_m'].corr(d['regression_m']):.2f}")
    pd.DataFrame(proj).to_csv(out / paths.OUT_48U_PROJECTION.name, index=False, float_format="%.5g")
    if O is not None:
        cal = pd.read_csv(paths.OUT_48T_FORECASTS, parse_dates=["month"])
        cal = cal[cal["model"] == "calendar"].pivot(index="month", columns="well", values="forecast_m")
        n = figure(O.reindex(f26.index), fc["open_dune"], cal, parts, out / paths.OUT_48U_FIG.name)
        rr.add("learnt_figure_n_wells", n, unit="wells", note="open-dune wells read in all nine months of March to November 2026")
    chosen["projection"] = pen
    for n, v in chosen.items():
        rr.add(f"learnt_penalty_{n}", float(v), unit="-", note=f"ridge penalty chosen, {n}")
    rr.save(out / paths.OUT_48U_REPORT_NUMBERS.name)
    saved(f"{out.name}: 4 tables, 1 figure, report numbers")
    done(SCRIPT_ID)
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--out", help="write here instead of outputs/ (a trial)")
    raise SystemExit(main(ap.parse_args().out))
