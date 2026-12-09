"""
05_pearson_affinity.py — Pearson membership audit: each well's correlation with every cluster centroid, classed Core, Fuzzy or Spy.
Inputs:  01_wells_clean.csv, 02_cluster_stats.csv, 01_locations.csv
Outputs (intermediate): 05_pear_membership_audit.csv
Outputs (final): outputs/05_pearson_affinity/

Full per-script methodology: see chapter S.4 of the Methods Supplement
(docs/report/Supplementary_Material_Methods.pdf).
"""

__version__ = "1.12.0"  # 2026-12-09 (T-49, emit-first; Martin 2026-12-08 "starts T16 and T49"): pear_class_n, the count of reference wells in each audit Class (Core, Fuzzy, Spy), which the Methods Supplement's PEAR audit quotes. Additive: no existing key or output moves. Was "1.11.0"  # 2026-12-07 (J-61, T-229 group (a); Martin 2026-12-07 "go ahead with the first group"): the map's cluster key lists the GROUPS the markers are coloured by (config.CLUSTER_LABELS, five with C3o and C3f), so C3f's brown has an entry. No number moves. Was "1.10.0"  # 2026-11-27 (D-349 A5): the well matrix is cut at RECORD_FIT_START (2010-01), the window the partition was formed on. Was "1.9.0"  # 2026-11-27 (D-348): tested against the four cluster centroids from cluster-level wells; ids reported as groups by land cover. Was "1.8.0"  # Hollingham (2026) — 2026-11-24 (T-178, D-317). The house style: render_utils.apply_house_style()
#   replaces this script's inline rcParams dict, so MPL_DEFAULTS (fonts, T-176's hinting pins) reaches its figures;
#   only the keys where it departs from the house are set after it. Figures move on the next run.
# "1.7.2"  # Hollingham (2026) - 2026-11-11. Docstring only: its first line now says what the script does, for pipeline_index.html (T-197 follow-up). No code change.
# 1.7.1  # Hollingham (2026) - 2026-10-25. Label correction (Martin 22:01 "fix the k-means
#   reference"): the confidence map's title and cluster-legend heading said "k-means"; the clusters come from
#   Script 02's Ward linkage, and no k-means is run anywhere in the pipeline. Figure text only; no data moves.
# 1.7.0  # Hollingham (2026) - 2026-10-10. Emit-first (spec NRG_spec_emit_first_report9_2026-10-09):
#   report9 quotes the largest |delta r| among the Spy wells; new row spy_max_abs_delta_r in
#   05_report_numbers.csv, from the audit frame just written. Emit-only; no other output moves.
# 1.6.0  # Hollingham (2026) - 2026-09-29. T-96 (batch 2): first report-numbers file,
#   05_report_numbers.csv (paths.OUT_05_REPORT_NUMBERS) - mca_label_n, one row per MCA_Cluster_Label
#   with the label in the Well cell (report9 SS4.3 quotes the label counts). The Core/Fuzzy/Spy counts are
#   NOT emitted here: Script 06 already carries them as n_ref_core/n_ref_fuzzy/n_ref_spy. No other output moves.
# 1.5.0  # Hollingham (2026) - 2026-09-09. Core/Fuzzy boundary
#   repaired and the thresholds de-duplicated. The Core test was `delta > 0.05`
#   here and `delta >= 0.05` in Script 06, so a well sitting exactly on the
#   margin was Fuzzy in one script and Core in the other; report8 SS3.3.2
#   documents the >= form and that is now what both run. 0.05 and 0.90 are no
#   longer typed here at all - they come from config.PEARSON_DELTA_THRESH and
#   config.PEARSON_MCA_THRESH, one home for one quantity. No committed value
#   moves: no reference well has a margin of exactly 0.05 (nearest 0.0495,
#   0.0524), verified by re-running and diffing the audit CSV.
#   label placement is bounded by ITERATIONS, not the clock (W145): the explicit
#   time_lim=5.0 is REPLACED by iter_lim=config.LABEL_ADJUST_ITER_LIM (not added
#   beside it — adjustText warns when both are set and uses whichever is faster,
#   which puts the clock straight back). Five seconds of wall clock made this
#   figure differ run to run. Placement only; no data, no other output.
# v1.3.1  # Hollingham (2026) — last revised 2026-08-12
#
# Changelog
#   1.3.1 (2026-08-12) — Well labels: adjust_text() now runs against explicit
#         static point coordinates with tuned separation forces and
#         min_arrow_len=3, so that every displaced label carries a leader line
#         back to its marker. At 99 labels the solver must move labels ~68 m
#         (median) at the canonical extent — there is no setting at which they
#         stay on their markers — so the leader line, not reduced displacement,
#         is what preserves the label-to-well association. Settings match
#         Script 06 v1.0.0 so the two Pearson maps behave identically.
#
# Nothing in this module should restate a pipeline result as a literal: model
# inputs come from utils/config.py, pipeline-derived quantities are read live
# from the committed CSVs (falling back to utils/pipeline_params.default_value()
# with a console warning on a first pass).

import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); del _sys, _os
import numpy as np, pandas as pd, matplotlib.pyplot as plt
import geopandas as gpd, fiona
from adjustText import adjust_text
from matplotlib.lines import Line2D
from utils.config import (CLUSTER_COLOURS, CLUSTER_LABELS, BW_MODE,
                          LABEL_ADJUST_ITER_LIM,
                          PEARSON_DELTA_THRESH, PEARSON_MCA_THRESH, RECORD_FIT_START)
from utils.render_utils import apply_house_style  # noqa: E402  (T-178)
from utils.data_utils import normalize_well_name
from utils.map_utils import load_dem_layer, add_kml_features, add_osm_basemap, add_en_axes
from utils.paths import (make_all_dirs, DATA_DIR,
    INT_WELLS_CLEAN, INT_CLUSTER_STATS, INT_LOCATIONS, INT_PEAR_AUDIT,
    OUT_05_AFFINITY_CHART, OUT_05_CONFIDENCE_MAP, OUT_05_REPORT_NUMBERS)
from utils.report_numbers_utils import ReportNumbers

from utils.console_utils import (
    banner, phase, step, info, saved, warn, error, note, done, result,
    hr, skipped,
)
from utils.render_utils import render_figure

fiona.drvsupport.supported_drivers["KML"] = "rw"
# 1.9.0 (D-348): the affinity tests the HYDROGEOLOGICAL partition, so it correlates each well with the four
# cluster centroids (config.HYDRO_CLUSTER_LABELS), built from cluster-level wells. C3o and C3f share the Western
# Dune's timing by construction; testing against both would flag every Western Dune well as fuzzy between its own
# two land-cover halves. Assigned / best-match / secondary are then reported as GROUP ids (cluster x land cover).
from utils.config import HYDRO_CLUSTER_LABELS as _HYDRO_LABELS
from utils.cluster_series import in_cluster_level, group_of, land_cover_lookup
EXPECTED_CLUSTERS = sorted(_HYDRO_LABELS.keys())
apply_house_style()  # T-178: render_utils.MPL_DEFAULTS, then this script's own departures
plt.rcParams.update({'axes.labelsize': 11, 'axes.titlesize': 13, 'xtick.labelsize': 9, 'ytick.labelsize': 9, 'legend.fontsize': 9})

def safe_pearson(a, b):
    pair = pd.concat([a,b],axis=1, sort=False).dropna()
    if len(pair)<24: return np.nan
    x,y = pair.iloc[:,0], pair.iloc[:,1]
    if x.std(ddof=0)==0 or y.std(ddof=0)==0: return np.nan
    return x.corr(y, method='pearson')

def load_matrix(path):
    raw = pd.read_csv(path, index_col=0)
    def date_ratio(labels):
        if not len(labels): return 0.0
        return float(pd.Series(labels,dtype="string").fillna("").str.strip()
                     .str.match(r"^\d{1,4}[-/]\d{1,2}[-/]\d{1,4}$",na=False).mean())
    if date_ratio(raw.index) >= date_ratio(raw.columns):
        m = raw.copy(); m.index = pd.to_datetime(m.index,errors="coerce")
        m = m.loc[m.index.notna()].apply(pd.to_numeric,errors="coerce").T
        m.columns = pd.to_datetime(m.columns,errors="coerce"); m = m.loc[:,m.columns.notna()]
    else:
        m = raw.copy(); m.columns = pd.to_datetime(m.columns,errors="coerce")
        m = m.loc[:,m.columns.notna()].apply(pd.to_numeric,errors="coerce")
    m.index = [normalize_well_name(w) for w in m.index]
    m = m[~pd.Index(m.index).duplicated(keep="first")]
    return m.sort_index(axis=1)

def zscore_rows(df):
    return df.sub(df.mean(axis=1),axis=0).div(df.std(axis=1,ddof=0).replace(0,np.nan),axis=0)

def build_centroids(z_wells, cluster_map):
    centroids = {}
    for cl in EXPECTED_CLUSTERS:
        members = [m for m in cluster_map.loc[cluster_map["Cluster"]==cl,"Match_ID"] if m in z_wells.index]
        centroids[cl] = z_wells.loc[members].mean(axis=0,skipna=True) if members else pd.Series(np.nan,index=z_wells.columns)
    df = pd.DataFrame(centroids); df.columns=[f"Cluster_{c}" for c in df.columns]; return df

def classify(assigned, corr_row):
    col = f"Cluster_{int(assigned)}"
    if col not in corr_row.index: return "Unclassified",np.nan,np.nan,np.nan,np.nan
    ar = corr_row.get(col,np.nan); valid = corr_row.dropna()
    if valid.empty: return "Unclassified",np.nan,np.nan,ar,np.nan
    best_col=valid.idxmax(); best_r=valid.max(); best_c=int(best_col.split("_")[1])
    others=valid.drop(index=col,errors="ignore"); best_other=others.max() if len(others)>0 else np.nan
    delta = ar-best_other if pd.notna(best_other) and pd.notna(ar) else np.nan
    if pd.isna(ar): return "Unclassified",delta,best_c,ar,best_r
    if best_c!=int(assigned): return "Spy",delta,best_c,ar,best_r
    if pd.notna(delta) and delta>=PEARSON_DELTA_THRESH: return "Core",delta,best_c,ar,best_r
    return "Fuzzy",delta,best_c,ar,best_r

def main():
    make_all_dirs()
    print("Starting 05: Pearson Membership Affinity Audit...")
    wells_matrix = load_matrix(INT_WELLS_CLEAN)
    # 1.10.0 (D-349 A5): the audit of the 2010 partition runs on D-347's window, as Script 06 does
    wells_matrix = wells_matrix.loc[:, wells_matrix.columns >= pd.Timestamp(RECORD_FIT_START)]
    info(f"window: {wells_matrix.columns.min():%Y-%m} to {wells_matrix.columns.max():%Y-%m} (RECORD_FIT_START, D-347)")
    cluster_df = pd.read_csv(INT_CLUSTER_STATS)
    cluster_df["Match_ID"] = cluster_df["Match_ID"].apply(normalize_well_name)
    cluster_df["Group"]    = pd.to_numeric(cluster_df["Cluster"],errors="coerce").astype("Int64")
    _hc = "Hydro_Cluster" if "Hydro_Cluster" in cluster_df.columns else "Cluster"
    cluster_df["Cluster"]  = pd.to_numeric(cluster_df[_hc],errors="coerce").astype("Int64")   # D-348: the cluster
    cluster_df = cluster_df.dropna(subset=["Match_ID","Cluster"])
    reference_ids = set(cluster_df["Match_ID"].tolist())
    wells_matrix = wells_matrix.loc[
        [w for w in wells_matrix.index if w in reference_ids]
    ]
    loc_df = pd.read_csv(INT_LOCATIONS)
    loc_df["Match_ID"] = loc_df["Match_ID"].apply(normalize_well_name)

    z_wells   = zscore_rows(wells_matrix)
    centroids = build_centroids(z_wells, cluster_df[in_cluster_level(cluster_df)])   # D-348: cluster-level wells
    _lc = land_cover_lookup()
    _grp = lambda w, h: (pd.NA if pd.isna(h) else group_of(int(h), _lc.get(str(w).lower(), "open")))
    corr_rows = []
    for wid, row in z_wells.iterrows():
        rec = {"Well_Normalised": wid}
        for cl in EXPECTED_CLUSTERS: rec[f"Cluster_{cl}"] = safe_pearson(row, centroids[f"Cluster_{cl}"])
        corr_rows.append(rec)
    corr_df = pd.DataFrame(corr_rows).set_index("Well_Normalised").sort_index()
    assignment_map = cluster_df.drop_duplicates(subset=["Match_ID"]).set_index("Match_ID")["Cluster"]

    audit_rows = []
    for wid in corr_df.index:
        assigned = assignment_map.get(wid, pd.NA)
        if pd.isna(assigned):
            cl, delta, best_c, ar, br = "Unclassified",np.nan,pd.NA,np.nan,np.nan
        else:
            cl, delta, best_c, ar, br = classify(int(assigned), corr_df.loc[wid])
        sec = corr_df.loc[wid].dropna()
        sec_c = int(str(sec.sort_values(ascending=False).index[1]).split("_")[1]) if len(sec)>=2 else np.nan
        audit_rows.append({"Well_Normalised":wid,
            "Assigned_Cluster": _grp(wid, assigned),
            "Best_Match_Cluster":_grp(wid, best_c),"Secondary_Cluster":_grp(wid, sec_c),
            "Assigned_Hydro_Cluster": int(assigned) if not pd.isna(assigned) else pd.NA,
            "Best_Match_Hydro_Cluster": best_c,
            "Assigned_r":ar,"Best_Match_r":br,"Delta_Assigned_vs_NextBest":delta,
            "Class":cl,"MCA_Count_r_gt_0_90":int((corr_df.loc[wid]>PEARSON_MCA_THRESH).sum())})

    audit_df = pd.DataFrame(audit_rows).sort_values("Well_Normalised").reset_index(drop=True)
    audit_df["MCA_Flag"] = audit_df["MCA_Count_r_gt_0_90"]>=3
    for cl in EXPECTED_CLUSTERS:
        audit_df[f"r_Cluster_{cl}"] = audit_df["Well_Normalised"].map(corr_df[f"Cluster_{cl}"])

    def mca_label(row):
        pairs = [(cl,row.get(f"r_Cluster_{cl}",np.nan)) for cl in EXPECTED_CLUSTERS if pd.notna(row.get(f"r_Cluster_{cl}",np.nan)) and row.get(f"r_Cluster_{cl}",np.nan)>PEARSON_MCA_THRESH]
        if len(pairs)<3: return ""
        return "/".join([f"C{cl}" for cl in sorted([c for c,_ in sorted(pairs,key=lambda x:x[1],reverse=True)[:3]])])
    audit_df["MCA_Cluster_Label"] = audit_df.apply(mca_label, axis=1)
    audit_df.to_csv(INT_PEAR_AUDIT, index=False)

    # Report numbers (T-96): the count of reference wells carrying each MCA
    # cluster label (report9 SS4.3). One row per label, the label in the Well cell.
    rpt = ReportNumbers()
    _labelled = audit_df.loc[audit_df["MCA_Cluster_Label"].astype(str).str.strip() != "",
                             "MCA_Cluster_Label"]
    _n_audit = len(audit_df)
    for _lab, _n in _labelled.value_counts().sort_index().items():
        rpt.add("mca_label_n", int(_n), unit="wells", well=_lab,
                note=(f"reference wells whose three strongest centroid correlations above "
                      f"PEARSON_MCA_THRESH are to {_lab} (MCA_Cluster_Label), of n={_n_audit}"))
    # 1.7.0 (emit-first, report9): the largest |assigned r - best r| among the Spy wells
    _spy = pd.to_numeric(audit_df.loc[audit_df["Class"] == "Spy", "Delta_Assigned_vs_NextBest"],
                         errors="coerce").abs().dropna()
    if len(_spy):
        rpt.add("spy_max_abs_delta_r", float(_spy.max()), unit="",
                note=(f"largest absolute difference between the assigned-centroid r and the best-match r "
                      f"among the {len(_spy)} Spy wells (|Delta_Assigned_vs_NextBest|, 05_pear_membership_audit). "
                      f"report9 §4.3"))
    # 1.12.0 (T-49): the audit's Class counts, one row per class, the class in the Well cell
    for _cls, _n in audit_df["Class"].value_counts().sort_index().items():
        rpt.add("pear_class_n", int(_n), unit="wells", well=str(_cls),
                note=f"reference wells whose PEAR audit Class is {_cls} (05_pear_membership_audit), of n={_n_audit}")
    n_saved = rpt.save(OUT_05_REPORT_NUMBERS)
    saved(f"{OUT_05_REPORT_NUMBERS.name} ({n_saved} rows)")

    # Affinity bar chart
    # CEH5 (C1 anchor) replaces CEH8 in the preferred list — CEH8 is in the
    # extended network and is filtered out by the reference-only matrix above.
    preferred = ["ceh1","nw1","ceh5","ceh19","d15","ceh17"]
    available = [w for w in preferred if w in corr_df.index]
    if len(available)<3:
        available = list(audit_df.set_index("Well_Normalised")["Delta_Assigned_vs_NextBest"].abs().sort_values(ascending=False).index[:6])
        available = [w for w in available if w in corr_df.index]
    if available:
        plot_df = corr_df.loc[available].copy()
        plot_df.columns = [c.replace("Cluster_","C") for c in plot_df.columns]
        fig, ax = plt.subplots(figsize=(16,7), dpi=300)
        x = np.arange(len(available)); width=0.12
        n_bars = len(plot_df.columns)
        for i,col in enumerate(plot_df.columns):
            cid = int(col.replace("C","")) if col.replace("C","").isdigit() else None
            ax.bar(x+(i-(n_bars-1)/2)*width, plot_df[col].values, width=width,
                   label=_HYDRO_LABELS.get(cid,col), color=CLUSTER_COLOURS.get(cid,"#808080"),
                   edgecolor="black", linewidth=0.6)
        ax.set_xticks(x); ax.set_xticklabels([w.upper() for w in available])
        ax.set_ylabel("Pearson Correlation (r)")
        ax.set_title("Membership Affinity by Cluster for Key Wells", fontweight="bold")
        ax.grid(True,axis="y",linestyle="--",alpha=0.4)
        y_max = float(np.nanmax(plot_df.values)) if not plot_df.empty else 1.0
        y_min = min(0.0, float(np.nanmin(plot_df.values))-0.02) if not plot_df.empty else 0.0
        ax.set_ylim(y_min, min(1.05,y_max+0.22))
        ax.legend(title="Cluster",loc="lower right",frameon=True)
        plt.tight_layout(); render_figure(plt.gcf(), OUT_05_AFFINITY_CHART); plt.close()

    # Spatial confidence map
    map_df = audit_df.merge(loc_df[["Match_ID","E","N"]], left_on="Well_Normalised", right_on="Match_ID", how="left")
    map_df = map_df.dropna(subset=["E","N","Best_Match_Cluster"])
    if not map_df.empty:
        class_markers = {"Core":"o","Fuzzy":"D","Spy":"*","Unclassified":"x"}
        fig, ax = plt.subplots(figsize=(12,10), dpi=300)
        dem_layer, dem_loaded = load_dem_layer(ax, DATA_DIR)
        if not dem_loaded:
            add_osm_basemap(ax, gpd.GeoDataFrame(map_df, geometry=gpd.points_from_xy(map_df["E"],map_df["N"]),crs="EPSG:27700"))
        add_en_axes(ax)
        if dem_layer is not None and not BW_MODE:
            fig.colorbar(dem_layer,ax=ax,shrink=0.55,pad=0.02,extend="both").set_label("Elevation (m AOD)",rotation=270,labelpad=18)
        site_feature_handles = add_kml_features(ax, DATA_DIR, include_scrapes=False)
        for cls, marker in class_markers.items():
            subset = map_df[map_df["Class"]==cls]
            if subset.empty:
                continue
            colours = [CLUSTER_COLOURS.get(int(c),"grey") for c in subset["Assigned_Cluster"]]
            ax.scatter(subset["E"],subset["N"],c=colours,marker=marker,
                       s=120 if cls!="Spy" else 180,edgecolor="black",linewidth=0.6,alpha=0.9,zorder=5)

            # Show secondary cluster inside fuzzy markers (where it indicates ambiguity),
            # and best-match cluster inside spy markers (where it shows the audit disagreement).
            if cls in {"Fuzzy", "Spy"}:
                annot_col = "Best_Match_Cluster" if cls == "Spy" else "Secondary_Cluster"
                for _, row in subset.iterrows():
                    if pd.notna(row.get(annot_col)):
                        ax.text(
                            row["E"],
                            row["N"],
                            f"{int(row[annot_col])}",
                            ha="center",
                            va="center",
                            fontsize=6.2,
                            fontweight="bold",
                            color="black",
                            zorder=7,
                        )

        # MCA overlay: add combination-specific symbols for wells with >=3 strong cluster affinities.
        mca_subset = map_df[map_df["MCA_Flag"]==True]
        mca_handles = []
        if not mca_subset.empty:
            symbol_cycle = ["s", "^", "v", "P", "X", "<", ">", "h", "8", "d"]
            combo_labels = sorted([lab for lab in mca_subset["MCA_Cluster_Label"].dropna().unique() if str(lab).strip()])
            combo_to_symbol = {lab: symbol_cycle[i % len(symbol_cycle)] for i, lab in enumerate(combo_labels)}

            for combo_label, marker in combo_to_symbol.items():
                sub = mca_subset[mca_subset["MCA_Cluster_Label"]==combo_label]
                if sub.empty:
                    continue

                combo_tag = combo_label.replace("C", "").replace("/", "")
                ax.scatter(
                    sub["E"],
                    sub["N"],
                    facecolors="none",
                    edgecolors="black",
                    marker=marker,
                    s=300,
                    linewidth=1.2,
                    alpha=0.95,
                    zorder=6,
                )
                mca_handles.append(
                    Line2D(
                        [0],
                        [0],
                        marker=marker,
                        color="black",
                        markerfacecolor="none",
                        markersize=10,
                        linestyle="None",
                        label=f"MCA {combo_label} ({combo_tag})",
                    )
                )

        texts = [ax.text(row["E"],row["N"],row["Well_Normalised"].upper(),fontsize=7,alpha=0.85,zorder=7) for _,row in map_df.iterrows()]
        ax.set_title("Membership affinity map: cluster assignment with Pearson-affinity audit",fontweight="bold")
        ax.grid(True,linestyle="--",alpha=0.4)
        status_handles = [
            Line2D([0],[0],marker="o",color="w",markerfacecolor="grey",markeredgecolor="black",markersize=8,linestyle="None",label="Core"),
            Line2D([0],[0],marker="D",color="w",markerfacecolor="grey",markeredgecolor="black",markersize=8,linestyle="None",label="Fuzzy (number = secondary cluster)"),
            Line2D([0],[0],marker="*",color="w",markerfacecolor="grey",markeredgecolor="black",markersize=11,linestyle="None",label="Spy (marker coloured by assigned cluster; number = Pearson best match)"),
        ]
        cl1 = ax.legend(handles=status_handles,title="Status / Confidence",loc="upper left",frameon=True); ax.add_artist(cl1)
        # 1.11.0 (J-61, T-229 Fig 15): the markers are coloured by GROUP id (cluster x land cover, D-348), so the key lists
        # the groups as config.CLUSTER_LABELS names them; it used the four hydrogeological labels and left C3f's brown unkeyed.
        _groups_drawn = sorted({int(c) for c in map_df["Assigned_Cluster"].dropna()})
        cluster_handles = [Line2D([0],[0],marker="o",color="w",markerfacecolor=CLUSTER_COLOURS[c],markeredgecolor="black",markersize=8,label=CLUSTER_LABELS.get(c,f"C{c}")) for c in _groups_drawn]
        cl2 = ax.legend(handles=cluster_handles,title="Assigned cluster",loc="lower right",frameon=True); ax.add_artist(cl2)

        if mca_handles:
            cl3 = ax.legend(handles=mca_handles,title="MCA Cx/Cy/Cz",loc="upper right",frameon=True)
            ax.add_artist(cl3)

        if site_feature_handles:
            dedup = {}
            for handle in site_feature_handles:
                dedup[handle.get_label()] = handle
            ax.legend(handles=list(dedup.values()),title="Site Features",loc="lower left",
                      frameon=True)
        if texts:
            # Solve against the true well positions as static obstacles, and
            # draw a leader wherever a label is displaced by more than 3 pt.
            adjust_text(
                texts,
                x=map_df["E"].to_numpy(dtype=float),
                y=map_df["N"].to_numpy(dtype=float),
                ax=ax,
                expand=(1.15, 1.35),
                force_text=(0.4, 0.8),
                force_static=(0.3, 0.6),
                min_arrow_len=3,
                iter_lim=LABEL_ADJUST_ITER_LIM,
                arrowprops=dict(arrowstyle="-", color="gray", lw=0.5),
            )
        plt.tight_layout(); render_figure(plt.gcf(), OUT_05_CONFIDENCE_MAP); plt.close()

    core_c = int((audit_df["Class"]=="Core").sum())
    fuzzy_c = int((audit_df["Class"]=="Fuzzy").sum())
    spy_c = int((audit_df["Class"]=="Spy").sum())
    mca_wells = audit_df.loc[audit_df["MCA_Flag"]==True,"Well_Normalised"].str.upper().tolist()
    print(f"\nMembership Summary: Core={core_c} Fuzzy={fuzzy_c} Spy={spy_c} MCA={len(mca_wells)}")
    if mca_wells: print("MCA wells:", ", ".join(mca_wells))
    saved(f"{INT_PEAR_AUDIT.name}, {OUT_05_AFFINITY_CHART.name}, {OUT_05_CONFIDENCE_MAP.name}")

if __name__ == "__main__": main()
