#!/usr/bin/env python3
"""
fig_well_lint.py — does the prose name the well the figure plots?

WHY THIS EXISTS

  Paper M's Figures 4 and 5 are drawn at one open-dune well that Script 48 CHOOSES: the well whose forward
  fitted-floor split NSE lies nearest its set's median (48_07). The D-387 run of 2026-12-27 moved that choice from D8
  to CEH18. The figures, their titles and every number bound in their captions followed; the well's NAME was typed
  ("At one open-dune well, D8, ..."; "The four models at D8") and did not, and Figure 1 kept D8 in bold from a
  hard-coded list. An external review found it (PaperM_JoH v1_14, item 1.1). Martin, 2026-12-28: "Name as a field
  (CEH18 now)" and a check that fails when the prose well and the figure's well disagree (D-389).

WHAT IT CHECKS

  1. Script 48 agrees with itself: wbfig_well (Figure 4's well), mean1930_well (Figure 5's), site_map_figure_well
     (the well Figure 1 draws in bold for them) and 48_07's open-dune pick are one well.
  2. In the newest Paper M and PaperM_JoH ODT, the Figure 4 and Figure 5 captions each carry a field whose register
     row (tools/number_fields.csv) is a text field on wbfig_well or mean1930_well, showing that well; and neither
     caption types a well name outside a field.
  3. The paragraph that introduces the figures (the one citing "Figure 4") carries the same field and types no
     other well name beside it.
  4. (1.1.0, D-389, Martin's card rv19-02 on the review of PaperM_JoH v1_19) Figure 1's bold set follows its rule:
     site_map_split_fig_wells (the six wells Script 48 says Figure 7 plots) is what Script 50b's 50_56 plots - its
     rule recomputed here from 50_48_split_series.csv, the CSV 50_56 is drawn from (per set and direction, the
     well whose fitted-floor split NSE, filled months unscored, lies nearest Script 48's wellset_nse_<dir>_B_<set>)
     - and site_map_bold_wells holds every one of them and Figure 4's well. 50_48 absent (50b not yet run) is a
     SKIP of this check alone, said so.

  Absent outputs or documents (a public clone) are a SKIP, said so. Any disagreement is a FAIL.

Usage:
    python3 tools/fig_well_lint.py
    python3 tools/fig_well_lint.py --selftest
"""
from __future__ import annotations

__version__ = "1.1.0"  # 2026-12-28 (changelog 2026-12-28g; D-389; Martin's card rv19-02): check 4, Figure 1's bold set against Figure 7 as 50_56 draws it (site_map_split_fig_wells, site_map_bold_wells; Script 48 1.48.0). Was "1.0.0"  # 2026-12-28 (changelog 2026-12-28b; D-389; Martin's card 1 on the external review of PaperM_JoH v1_14). First issue.

import csv
import glob
import html
import re
import sys
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
R48 = REPO / "outputs/48_pastas_crosscheck/48_report_numbers.csv"
PICK = REPO / "outputs/48_pastas_crosscheck/48_07_split_free_run_wells.csv"
SPLIT = REPO / "outputs/50b_datum_bases/50_48_split_series.csv"
SPLIT_SETS = ("open_dune", "coastal_forest", "main_forest")
REGISTER = REPO / "tools/number_fields.csv"
DOCS = {"PaperM": "docs/papers/paper_M/PaperM_v*.odt", "PaperM_JoH": "docs/papers/paper_M/PaperM_JoH_v*.odt"}
KEYS = ("wbfig_well", "mean1930_well")
WELL_RE = re.compile(r"\b(?:CEH|NW|WMC|D|T)\d+[A-Za-z]?\b")
GET_RE = re.compile(r'<text:user-field-get\b[^>]*?text:name="([^"]+)"[^>]*>(.*?)</text:user-field-get>', re.S)
PARA_RE = re.compile(r"<text:(p|h)\b[^>]*?(?<!/)>(.*?)</text:\1>", re.S)


def _newest(pattern: str) -> Path | None:
    def ver(p):
        return tuple(int(x) for x in re.findall(r"\d+", Path(p).stem.split("_v", 1)[-1]))
    hits = sorted(glob.glob(str(REPO / pattern)), key=ver)
    return Path(hits[-1]) if hits else None


def _report() -> dict[str, str]:
    out = {}
    with open(R48, encoding="utf-8") as f:
        for r in csv.reader(f):
            if r and len(r) > 3:
                out[r[0]] = r[3]
    return out


def _plain(xml: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", xml))


def check_paragraph(inner: str, well_fields: set[str], well: str) -> list[str]:
    """Faults in one paragraph's XML: no well field, a well field showing another well, a typed well name."""
    faults = []
    shown = [(n, _plain(v)) for n, v in GET_RE.findall(inner) if n in well_fields]
    if not shown:
        faults.append("no field bound to the figure's well")
    for n, v in shown:
        if v.strip().upper() != well.upper():
            faults.append(f"field {n} shows {v!r}, the figure's well is {well}")
    typed = WELL_RE.findall(_plain(GET_RE.sub("", inner)))
    if typed:
        faults.append(f"typed well name(s) outside a field: {', '.join(sorted(set(typed)))}")
    return faults


def figure7_picks(split_csv: Path, rep: dict[str, str]) -> list[str]:
    """Check 4: 50_56's picks recomputed from 50_48 as 'dir:set:WELL', in Script 48's order. The arithmetic is 50b's
    own (pandas, _scored/_split_nse, min() over the wells in name order), because the open-dune forward pick is a
    tie to rounding - the median of 50 wells is the mean of the middle two - and a different summation can break it
    the other way."""
    import pandas as pd
    sys.path.insert(0, str(REPO / "src"))
    from utils.config import WELLSET_MAIN_FOREST, WELLSET_COASTAL_FOREST
    from utils.well_sets import land_cover
    lc = land_cover()
    member = {"open_dune": {w for w, c in lc.items() if c == "open"},
              "main_forest": set(WELLSET_MAIN_FOREST), "coastal_forest": set(WELLSET_COASTAL_FOREST)}
    series = pd.read_csv(split_csv)

    def nse(g):
        g = g[~g["filled"].astype(bool)] if "filled" in g.columns else g
        o, q = g["observed_m"].values, g["predicted_m"].values
        return float(1 - ((o - q) ** 2).sum() / ((o - o.mean()) ** 2).sum())
    out = []
    for d in ("fwd", "rev"):
        dd = series[(series["direction"] == d) & (series["form"] == "B")]
        for sk in SPLIT_SETS:
            med = float(pd.to_numeric(pd.Series([rep.get(f"wellset_nse_{d}_B_{sk}")]), errors="coerce").iloc[0])
            dc = dd[dd["well"].astype(str).str.lower().isin(member[sk])]
            per = {w: nse(g) for w, g in dc.groupby("well")}
            if per:
                out.append(f"{d}:{sk}:{str(min(per, key=lambda k: abs(per[k] - med))).upper()}")
    return out


def selftest() -> int:
    f = {"wbfig_well_text"}
    ok = '<text:user-field-get text:name="wbfig_well_text">CEH18</text:user-field-get>'
    cases = [(f"The four models at {ok}, open dune.", []),
             ("The four models at D8, open dune.", ["no field", "typed"]),
             (f"At {ok} and D8.", ["typed"]),
             ('At <text:user-field-get text:name="wbfig_well_text">D8</text:user-field-get>.', ["shows"])]
    miss = 0
    for xml, want in cases:
        got = check_paragraph(xml, f, "CEH18")
        if len(got) != len(want) or any(w not in g for w, g in zip(want, got)):
            miss += 1
            print(f"  MISS {xml!r}: {got}")
    print(f"fig_well_lint selftest: {'OK' if not miss else 'FAIL'} — {len(cases) - miss} of {len(cases)} case(s)")
    return 1 if miss else 0


def main() -> int:
    if "--selftest" in sys.argv:
        return selftest()
    if not R48.exists() or not PICK.exists():
        print("fig_well_lint: SKIP (inputs absent by design) — no Script 48 outputs. Nothing was checked.")
        return 0
    rep = _report()
    faults = []
    names = {k: rep.get(k, "") for k in KEYS + ("site_map_figure_well",)}
    with open(PICK, encoding="utf-8") as fh:
        pick = [r["well"] for r in csv.DictReader(fh) if r.get("well_set") == "open_dune"]
    names["48_07 open_dune pick"] = pick[0] if pick else ""
    well = names["wbfig_well"].strip()
    for k, v in names.items():
        if not v or v.strip().upper() != well.upper():
            faults.append(f"Script 48: {k} = {v!r}, wbfig_well = {well!r}")
    with open(REGISTER, encoding="utf-8") as fh:
        well_fields = {r["field"] for r in csv.DictReader(fh)
                       if r["key"] in KEYS and (r.get("date") or "").strip() == "@text"
                       and r["source_csv"].endswith("48_report_numbers.csv")}
    if not well_fields:
        faults.append("tools/number_fields.csv: no text field on wbfig_well or mean1930_well")
    n_docs = 0
    for fam, pat in DOCS.items():
        p = _newest(pat)
        if p is None:
            continue
        n_docs += 1
        xml = zipfile.ZipFile(p).read("content.xml").decode("utf-8")
        found = {"Figure 4.": 0, "Figure 5.": 0, "intro": 0}
        for m in PARA_RE.finditer(xml):
            inner = m.group(2)
            txt = _plain(inner).strip()
            for cap in ("Figure 4.", "Figure 5."):
                if txt.startswith(cap):
                    found[cap] += 1
                    faults += [f"{p.name} {cap[:-1]} caption: {x}" for x in check_paragraph(inner, well_fields, well)]
            if not txt.startswith("Figure") and "(Figure 4)" in txt and not found["intro"]:
                found["intro"] += 1
                faults += [f"{p.name} the paragraph citing Figure 4: {x}" for x in check_paragraph(inner, well_fields, well)]
        for k, n in found.items():
            if n == 0:
                faults.append(f"{p.name}: {k} not found")
    # 4. (1.1.0) Figure 1's bold set against Figure 7 as 50_56 draws it
    n_bold = 0
    if not SPLIT.exists():
        print("  check 4 SKIP (inputs absent by design) — no 50_48_split_series.csv (Script 50b not run); "
              "Figure 1's bold set not checked against Figure 7")
    else:
        key = [x.strip() for x in rep.get("site_map_split_fig_wells", "").split(",") if x.strip()]
        bold = {x.strip().upper() for x in rep.get("site_map_bold_wells", "").split(",") if x.strip()}
        n_bold = len(bold)
        want = figure7_picks(SPLIT, rep)
        if key != want:
            faults.append(f"Script 48 site_map_split_fig_wells = {key}, but 50_56 (from 50_48) plots {want}")
        need = {x.rsplit(":", 1)[-1] for x in want} | {well.upper()}
        if need - bold:
            faults.append(f"Figure 1 (48_08) does not bold {sorted(need - bold)}, which Figures 4, 5 or 7 plot "
                          f"(site_map_bold_wells = {sorted(bold)})")
    if n_docs == 0:
        print("fig_well_lint: SKIP (inputs absent by design) — no Paper M ODT. Script 48 checked only.")
    for x in faults:
        print(f"  FAIL  {x}")
    if faults:
        print(f"fig_well_lint: FAIL - {len(faults)} disagreement(s) between the well the figures plot ({well}) and "
              f"the well the text names")
        return 1
    print(f"fig_well_lint: OK - Figures 1, 4 and 5 and the text of {n_docs} document(s) all name {well}"
          + (f"; Figure 1 bolds Figure 7's wells as 50_56 draws them ({n_bold} bold)" if n_bold else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
