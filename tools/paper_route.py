#!/usr/bin/env python3
"""paper_route.py — the steps a paper's numbers and figures need, worked out from provenance (D-383 (2)-(4)).

WHY THIS EXISTS

  Martin, 2026-12-23: "paper M will need its own pipeline script for the parts it calculates ... I know reviewers will
  want to see the pipeline". D-383: one pipeline, and a generated view of it. A hand-kept list of "Paper M's steps"
  would rot the first time a field was bound to a new script (08, 48 and 50b each gained Paper M outputs in December),
  so nothing here is listed by hand. The route is DERIVED, every time, from four records the project already keeps:

    the paper      the newest Paper M ODT (tools/refresh_mirrors.resolve(), as field_sync reads it): every user field
                   it declares, every picture it embeds (Pictures/NRG_[v1_NNN_]<output name>) with its "Figure N"
                   caption, and every table with its "Table N" caption and the fields inside it
    the register   tools/number_fields.csv: field -> source CSV (or a src/utils constant)
    the tables     tools/table_configs.py: each Paper M table's source CSVs
    provenance     outputs/pipeline_provenance.json, which every run_analysis step writes: what each step EMITTED and
                   the declared inputs it READ (tools/run_scope.py's graph, reused)
    the sources    data/INPUT_SOURCES.csv (1.1.0, D-383 (3)): each raw input's dataset, provider and licence, as a path or
                   glob pattern, first match wins. The one hand-kept record here, because a licence is a fact about the
                   data that no run can derive: each row names the file in which the repository states it
                   (licence_basis), and a licence the repository does not state reads "not stated — to confirm".
                   A raw input on the route that matches no row is a fault, so --check fails until it has one.

  THE ROUTE  the steps that wrote a file the paper uses (a field's CSV, a figure, a table's CSV), then their upstream
             closure: every step that wrote a file one of those steps read, and so on. A file written by more than one
             step in a run (the site-observations and scenario-params ledgers) is a record of the pass, not a
             dependency, and does not pull its writers in (run_scope's rule). An "ondemand" step is outside the order,
             as in a full run; Script 47's paper outputs come from 47b (D-383 (7)). The route runs in pipeline order.

  It is a REVIEWER's route (D-383 (2)): a subset run breaks the run-scoped checks (CLAUDE.md §4d), so a ship still
  runs the full pipeline.

USAGE

    python3 tools/paper_route.py --list              # the route, in pipeline order, with why each step is in it
    python3 tools/paper_route.py --write             # (re)write docs/papers/paper_M/PIPELINE.md, the reviewers' page
    python3 tools/paper_route.py --check             # the page against a fresh build, and the trace complete; a gate
    python3 tools/paper_route.py --verify            # does a run reproduce the paper? fields against the committed
                                                     # CSVs (field_sync's read-only audit, Paper M only), every figure's
                                                     # output current, and every embedded picture against its output
                                                     # (MATCH / CLOSE / DIFFERS, 1.1.0); exit 1 if not
    python3 tools/paper_route.py --selftest
    python3 run_analysis.py --paper M [--dry-run]    # run (or only print) the route

  --paper KEY selects the paper (only M is registered, in PAPERS).
"""
from __future__ import annotations

__version__ = "1.2.0"  # Hollingham (2026) — 2026-12-23 (Martin: "leave the 50e line as a cross-check"): CROSS_CHECKS names what a paper figure draws from a step deliberately left outside the route, and the page says so in its own section ("Cross-checks outside the route"): Figure 5's Penman-Monteith line, read by Script 48 from Script 50e's 50_31_pet_alternatives_monthly.csv, which is not declared, because declaring it would bring in 50e and its upstream Script 41 (the canopy index, from Google Earth imagery a reviewer cannot download). --check fails if a listed file is missing from outputs/. Was "1.1.0"  # Hollingham (2026) — 2026-12-23 (D-383 (3); Martin approved closing the three gaps 1.0.0 left
#   open, NRG coordinator chat). (1) Each raw input's source and licence on the page, from data/INPUT_SOURCES.csv; a raw
#   input matching no row is a trace fault, so --check fails. (2) Script 50b's UKCP18 factor file now reaches the page:
#   50b's SCRIPT_LEDGER Consumes cell names it (50b 1.10.2), so run_analysis records it; likewise the MIDAS Valley hourly weather that Scripts 40 and 48 read, declared as a glob (run_analysis 2.38.0). The Raw inputs table puts a directory of 20 or more files under one registry row on one line (raw_groups). (3) --verify
#   compares each picture the ODT embeds with its output: identical bytes MATCH; otherwise both are decoded, flattened
#   on white, resized to the smaller width, blurred by 1 px and compared: CLOSE when the mean difference is at most
#   PIC_MEAN_TOL and fewer than PIC_SHARE_TOL of pixels differ by more than PIC_PIXEL_TOL, else DIFFERS (a JPEG of the
#   PNG at quality 80, or at half size, peaked at 42 of 255 on four Paper M figures; a four-character label added to
#   them gave 109-230 on 0.012-0.022 % of pixels). DIFFERS fails --verify. Was "1.0.0"  # Hollingham (2026) — 2026-12-23 (D-383 (2)-(4); Martin, NRG coordinator chat: "create a decision
#   entry log for the paper-m route and page"). New: the route from provenance, the reviewers' page with --check, and
#   --verify.

import argparse
import ast
import collections
import csv
import fnmatch
import hashlib
import html
import io
import pathlib
import re
import sys
import zipfile

REPO = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "tools"))

PAPERS = {
    "M": {
        "name": "Paper M",
        "doc_re": r"docs/papers/paper_M/PaperM_v\d+_\d+\.odt$",
        "odt_glob": "docs/papers/paper_M/PaperM_v*.odt",
        "table_doc": "docs/papers/paper_M/PaperM_v*.odt",       # table_configs "doc" value
        "page": "docs/papers/paper_M/PIPELINE.md",
    },
}
RUNNER = REPO / "run_analysis.py"
PROV = REPO / "outputs" / "pipeline_provenance.json"
SOURCES = REPO / "data" / "INPUT_SOURCES.csv"
SOURCE_COLS = ("pattern", "dataset", "provider", "licence", "source", "licence_basis", "note")
TO_CONFIRM = "not stated — to confirm"
PIC_MEAN_TOL = 3.0          # mean |difference| (0-255, max over channels) after resize and blur
PIC_PIXEL_TOL = 64          # a pixel differing by more than this counts as changed
PIC_SHARE_TOL = 0.00005     # CLOSE needs fewer than 0.005 % of pixels changed
PIC_ASPECT_TOL = 0.01       # aspect ratios further apart than 1 % are different pictures
PIC_RE = re.compile(r'xlink:href="Pictures/([^"]+)"')
TABLE_RE = re.compile(r'<table:table\b[^>]*?table:name="([^"]+)"')
PARA_RE = re.compile(r"<text:(p|h)\b[^>]*>(.*?)</text:\1>", re.S)
GET_NAME_RE = re.compile(r'<text:user-field-get\b[^>]*?text:name="([^"]+)"')


# ── the paper ────────────────────────────────────────────────────────────────────────────────────
def paper_doc(key: str) -> pathlib.Path | None:
    """The newest ODT of the paper's family, exactly as field_sync and the mirrors resolve it."""
    import refresh_mirrors as rm
    pat = re.compile(PAPERS[key]["doc_re"])
    hits = [src for src, _dst in rm.resolve() if pat.search(pathlib.Path(src).as_posix())]
    return pathlib.Path(hits[0]) if hits else None


def _text(fragment: str) -> str:
    return " ".join(html.unescape(re.sub(r"<[^>]+>", "", fragment)).split())


def _first_sentence(t: str, limit: int = 150) -> str:
    m = re.search(r"^(.+?[.?!])(\s|$)", t)
    s = m.group(1) if m else t
    if len(s) > limit:
        s = s[:limit].rsplit(" ", 1)[0].rstrip(",;:") + " …"
    return s


def picture_output_name(member: str) -> str:
    """Pictures/NRG_v1_71_48_01_pastas_vs_ssm.png -> 48_01_pastas_vs_ssm.png (the embed tools' naming)."""
    return re.sub(r"^NRG_(v\d+_\d+_)?", "", member)


def read_paper(xml: str) -> dict:
    """Fields (declaration order) with use counts, figures and tables, from content.xml."""
    import field_sync as fs
    decls, gets = fs.fields_in(xml)
    uses = collections.Counter(name for name, *_ in gets)
    paras = [(m.start(), m.end(), _text(m.group(2))) for m in PARA_RE.finditer(xml)]
    figures, seen = [], set()
    for m in PIC_RE.finditer(xml):
        member = m.group(1)
        cap = next((t for a, _b, t in paras if a > m.start() and re.match(r"Figure [A-Z]?\d+\b", t)), "")
        label = re.match(r"(Figure [A-Z]?\d+)", cap).group(1) if cap else "(no caption)"
        if (member, label) in seen:
            continue
        seen.add((member, label))
        figures.append({"member": member, "output": picture_output_name(member), "label": label,
                        "caption": _first_sentence(re.sub(r"^Figure [A-Z]?\d+\.?\s*", "", cap))})
    tables = []
    for m in TABLE_RE.finditer(xml):
        end = xml.find("</table:table>", m.start())
        body = xml[m.start():end if end > 0 else len(xml)]
        cap = next((t for a, _b, t in reversed(paras) if a < m.start() and re.match(r"Table [A-Z]?\d+\b", t)), "")
        label = re.match(r"(Table [A-Z]?\d+)", cap).group(1) if cap else "(no caption)"
        tables.append({"name": m.group(1), "label": label,
                       "caption": _first_sentence(re.sub(r"^Table [A-Z]?\d+\.?\s*", "", cap)),
                       "fields": sorted(set(GET_NAME_RE.findall(body)))})
    return {"fields": list(decls), "uses": uses, "figures": figures, "tables": tables}


def table_sources(key: str) -> dict[str, list[str]]:
    """table_name -> the source CSVs tools/table_configs.py gives it, for this paper's tables."""
    import table_configs as tc
    out = {}
    for t in tc.TABLES:
        if t.get("doc") == PAPERS[key]["table_doc"]:
            out[t["table_name"]] = sorted(set((t.get("sources") or {}).values()))
    return out


# ── the pipeline ─────────────────────────────────────────────────────────────────────────────────
def registered_steps(src: str | None = None) -> list[tuple[str, str, str]]:
    """[(script, description, exec)] for every Step(...) in run_analysis.py, in registration order (no import)."""
    src = src if src is not None else RUNNER.read_text(encoding="utf-8")
    out = []
    for m in re.finditer(r'Step\("([^"]+\.py)",\s*("(?:[^"\\]|\\.)*")([^\n]*)', src):
        ex = re.search(r'"(default|optin|ondemand)"', m.group(3))
        out.append((m.group(1), ast.literal_eval(m.group(2)), ex.group(1) if ex else "default"))
    return out


def one_line(desc: str) -> str:
    """A step's description cut to what it does: parentheticals out, then up to the first ': ', ' — ', '; ' or '. '."""
    s = desc
    while True:
        t = re.sub(r"\s*\([^()]*\)", "", s)
        if t == s:
            break
        s = t
    parts = re.split(r":\s|\s[—–-]\s|;\s|\.\s", s)
    head = parts[0].strip()
    if len(head.split()) < 3 and len(parts) > 1:          # "Figure: Climate trajectory projections"
        head = f"{head}: {parts[1].strip()}"
    return head.rstrip(".") or desc


class Graph:
    def __init__(self, steps: dict | None = None, order: list[str] | None = None):
        import run_scope as rs
        self.order = order if order is not None else rs.pipeline_order()
        self.steps = steps if steps is not None else rs.load_prov(PROV)
        self.pos = {s: i for i, s in enumerate(self.order)}
        w = collections.defaultdict(list)
        for s in self.order:
            for f in self.steps.get(s, {}).get("emitted", {}):
                w[f].append(s)
        self.writers = dict(w)
        self.shared = {f for f, ss in w.items() if len(ss) > 1}
        self.by_name = collections.defaultdict(set)
        for f in self.writers:
            self.by_name[pathlib.PurePosixPath(f).name].add(f)
        self.ledger_emits = ledger_emits(set(self.order)) if steps is None else {}

    def inputs(self, s: str) -> list[str]:
        """The files a step read: its recorded inputs, and a bare unresolved name as every emitted file of that name
        (run_scope.readers' rule: err toward running, never toward missing). A name no step's provenance emitted - a
        file written outside outputs/, which the recorder does not snapshot (living/wet_area_model.json, Script 46's
        feed, read by 47b) - resolves through the steps whose SCRIPT_LEDGER row declares it emitted, as a
        pseudo-path "ledger:<name>"."""
        r = self.steps.get(s, {})
        out = set(r.get("inputs", {}))
        for name in r.get("inputs_unresolved") or []:
            base = pathlib.PurePosixPath(str(name)).name
            hit = self.by_name.get(base, set())
            if not hit and base in self.ledger_emits:
                hit = {f"ledger:{base}"}
            out |= hit
        return sorted(out)

    def writer_of(self, f: str) -> list[str]:
        if f.startswith("ledger:"):
            return sorted(self.ledger_emits.get(f[7:], ()), key=lambda s: self.pos.get(s, 999))
        return list(self.writers.get(f, []))


_FILE_TOKEN = re.compile(r"[\w./-]+\.(?:csv|json|geojson|kml|kmz|tif|tiff|png|jpg|txt|parquet|npz)\b")


def ledger_emits(order: set[str]) -> dict[str, set[str]]:
    """file name -> the run-order steps whose SCRIPT_LEDGER row declares it emitted (Emits and Figures columns),
    read through ledger_lint's parser as run_analysis._declared_inputs reads the Consumes column."""
    try:
        from ledger_lint import rows, LEDGER
        rr = rows(LEDGER.read_text(encoding="utf-8"))
    except Exception:                                   # noqa: BLE001 - without the ledger, provenance alone
        return {}
    out = collections.defaultdict(set)
    for r in rr:
        if r.get("script") in order and len(r.get("cells", [])) > 5:
            for cell in r["cells"][4:6]:
                for t in _FILE_TOKEN.findall(cell):
                    out[pathlib.PurePosixPath(t).name].add(r["script"])
    return dict(out)


# ── the sources ──────────────────────────────────────────────────────────────────────────────────
def load_sources(path: pathlib.Path | None = None) -> list[dict]:
    """data/INPUT_SOURCES.csv as rows, in file order (first match wins). Absent file: no rows, so every raw input is
    unsourced and the trace says so."""
    try:
        with open(path or SOURCES, newline="", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
    except OSError:
        return []
    return [{k: (r.get(k) or "").strip() for k in SOURCE_COLS} for r in rows if (r.get("pattern") or "").strip()]


def source_for(path: str, rows: list[dict]) -> dict | None:
    """The first registry row whose pattern (a path or an fnmatch glob, repo-relative) matches the file."""
    return next((r for r in rows if fnmatch.fnmatchcase(path, r["pattern"])), None)


def unsourced(raw, rows: list[dict]) -> list[str]:
    return sorted(f for f in raw if source_for(f, rows) is None)


GROUP_MIN = 20              # a directory with this many raw inputs under one registry row is one line on the page


def raw_groups(raw, hit: dict) -> list[tuple[str, list[str]]]:
    """[(page label, files)] for the Raw inputs table: one line per file, except that the files of one directory
    matched by one registry row, GROUP_MIN (20) or more of them (a MIDAS archive is one file per year), are one line
    naming the directory, the count and the first and last file name."""
    by = collections.defaultdict(list)
    for f in sorted(raw):
        r = hit.get(f)
        by[(pathlib.PurePosixPath(f).parent.as_posix(), r["pattern"] if r else None)].append(f)
    out = []
    for (d, pat), files in by.items():
        if pat is not None and len(files) >= GROUP_MIN:
            first, last = (pathlib.PurePosixPath(x).name for x in (files[0], files[-1]))
            out.append((f"`{d}/` — {len(files)} files, `{first}` … `{last}`", files))
        else:
            out += [(f"`{f}`", [f]) for f in files]
    return sorted(out, key=lambda t: t[1][0])


def trace(key: str, doc: pathlib.Path | None = None, graph: Graph | None = None) -> dict:
    """Everything the route and the page are made of. Raises SystemExit when the paper is absent."""
    import field_sync as fs
    doc = doc or paper_doc(key)
    if doc is None:
        raise SystemExit(f"paper_route: no {PAPERS[key]['name']} ODT ({PAPERS[key]['odt_glob']})")
    g = graph or Graph()
    paper = read_paper(fs.read_xml(doc))
    reg = fs.load_register()
    faults = []

    fields = []                                          # one row per declared field
    for name in paper["fields"]:
        row = reg.get(name)
        if row is None:
            faults.append(f"field {name}: declared in the paper, not in number_fields.csv")
            fields.append({"field": name, "csv": "", "key": "", "source": "(unregistered)", "kind": "fault"})
            continue
        csv_ = row["source_csv"]
        if not csv_.startswith("outputs/"):
            fields.append({"field": name, "csv": csv_, "key": row["key"], "source": csv_, "kind": "constant"})
            continue
        ws = g.writer_of(csv_)
        if not ws:
            faults.append(f"field {name}: {csv_} is written by no step in the run order")
        fields.append({"field": name, "csv": csv_, "key": row["key"], "source": ", ".join(ws) or "(no step)",
                       "kind": "step" if ws else "fault", "writers": ws})

    tsrc = table_sources(key)
    for t in paper["tables"]:
        t["csvs"] = tsrc.get(t["name"], [])
        t["writers"] = sorted({w for c in t["csvs"] for w in g.writer_of(c)}, key=lambda s: g.pos.get(s, 999))
        t["field_scripts"] = sorted({f["source"] for f in fields if f["field"] in set(t["fields"])})
        for c in t["csvs"]:
            if not g.writer_of(c):
                faults.append(f"{t['label']} ({t['name']}): {c} is written by no step in the run order")
        if not t["csvs"] and not t["fields"]:
            faults.append(f"{t['label']} ({t['name']}): no source CSV in table_configs and no fields")

    for f in paper["figures"]:
        hits = sorted(g.by_name.get(f["output"], set()))
        f["paths"] = hits
        f["writers"] = sorted({w for h in hits for w in g.writer_of(h)}, key=lambda s: g.pos.get(s, 999))
        if not hits:
            faults.append(f"{f['label']}: embedded {f['member']} matches no output a step emitted")

    # the targets: why each directly-needed step is in the route
    direct = collections.defaultdict(lambda: {"fields": 0, "figures": [], "tables": []})
    for f in fields:
        if not paper["uses"].get(f["field"]):          # declared and never shown: not a reason to run a step
            continue
        for w in f.get("writers", []):
            direct[w]["fields"] += 1
    for f in paper["figures"]:
        for w in f["writers"]:
            direct[w]["figures"].append(f["label"])
    for t in paper["tables"]:
        for w in t["writers"]:
            direct[w]["tables"].append(t["label"])

    # the closure, through each step's declared (recorded) inputs
    route, stack = set(direct), list(direct)
    while stack:
        s = stack.pop()
        for f in g.inputs(s):
            if f in g.shared:
                continue
            for w in g.writer_of(f):
                if w != s and w not in route:
                    route.add(w)
                    stack.append(w)
    ordered = sorted(route, key=lambda s: g.pos.get(s, 999))
    feeds = collections.defaultdict(set)                 # step -> route steps that read one of its outputs
    raw = collections.defaultdict(set)                   # file no step writes -> route steps that read it
    for s in ordered:
        for f in g.inputs(s):
            if f in g.shared:
                continue
            ws = [w for w in g.writer_of(f) if w != s]
            for w in ws:
                feeds[w].add(s)
            if not g.writer_of(f):
                raw[f].add(s)
    sources = load_sources()
    for f in unsourced(raw, sources):
        faults.append(f"raw input {f}: matches no row of {SOURCES.relative_to(REPO).as_posix()} (add its source and "
                      f"licence; \"{TO_CONFIRM}\" where the repository does not state one)")
    for c in CROSS_CHECKS.get(key, []):
        if not (REPO / c["file"]).exists():
            faults.append(f"cross-check {c['file']} ({c['layer']}): no such file — CROSS_CHECKS is out of date")
        if c["figure_output"] not in {f["output"] for f in paper["figures"]}:
            faults.append(f"cross-check {c['figure_output']}: the paper embeds no such figure — CROSS_CHECKS is out of date")
    return {"key": key, "sources": sources, "doc": doc, "graph": g, "paper": paper, "fields": fields, "direct": dict(direct),
            "route": ordered, "feeds": {k: sorted(v, key=lambda s: g.pos.get(s, 999)) for k, v in feeds.items()},
            "raw": {k: sorted(v, key=lambda s: g.pos.get(s, 999)) for k, v in raw.items()}, "faults": faults}


# What a paper figure draws from a step deliberately left outside the route (Martin, 2026-12-23: "leave the 50e line
# as a cross-check"). The figure's own output stays on the route; only the named layer does not reproduce from it.
CROSS_CHECKS = {
    "M": [
        {"figure_output": "48_12_water_budget.png",
         "layer": "the Penman–Monteith PET line",
         "reader": "48_pastas_crosscheck.py",
         "file": "outputs/50e_drier_epochs/50_31_pet_alternatives_monthly.csv",
         "writer": "50e_drier_epochs.py",
         "why": "50e's upstream includes Script 41's canopy index, built from Google Earth imagery that is not public, "
                "so a reviewer could not regenerate it. The line is a cross-check on the models' Thornthwaite forcing; "
                "no number in the paper is computed from it."},
    ],
}


def route(key: str = "M") -> list[str]:
    """The ordered step list run_analysis.py --paper KEY runs."""
    return trace(key)["route"]


# ── the page ─────────────────────────────────────────────────────────────────────────────────────
def _cell(s) -> str:
    return str(s).replace("|", "\\|").replace("\n", " ")


def _short(script: str) -> str:
    return script[:-3] if script.endswith(".py") else script


def render_page(tr: dict, src: str | None = None) -> str:
    import field_sync as fs
    key, g, paper = tr["key"], tr["graph"], tr["paper"]
    name = PAPERS[key]["name"]
    reg = fs.load_register()
    steps_all = registered_steps(src)
    index = {s: i for i, (s, _d, _e) in enumerate(steps_all, start=1)}
    desc = {s: d for s, d, _e in steps_all}
    tier = {s: e for s, _d, e in steps_all}
    n_default_order = len(g.order)
    uses = paper["uses"]
    by_source = collections.OrderedDict()
    for f in tr["fields"]:
        k = f["source"]
        by_source.setdefault(k, [0, 0, 0])
        by_source[k][0] += 1
        by_source[k][1] += 1 if uses.get(f["field"]) else 0
        by_source[k][2] += uses.get(f["field"], 0)
    used = [f for f in tr["fields"] if uses.get(f["field"])]
    n_fields = len(tr["fields"])
    n_uses = sum(uses.get(f["field"], 0) for f in tr["fields"])
    n_const = sum(1 for f in used if f["kind"] == "constant")
    n_step = sum(1 for f in used if f["kind"] == "step")
    n_scripts = len({w for f in used for w in f.get("writers", [])})

    L = [f"<!-- GENERATED by tools/paper_route.py --write — do not edit. Check: python3 tools/paper_route.py --check -->",
         "",
         f"# {name} — the pipeline behind the paper",
         "",
         f"{name} has no pipeline of its own (D-383). Every number in it is an ODF field set from a committed CSV that a "
         "registered step of the one pipeline writes, and every figure is an output of such a step. This page is "
         "generated from the paper, the field register (`tools/number_fields.csv`), the table definitions "
         "(`tools/table_configs.py`) and the provenance each step records when it runs "
         "(`outputs/pipeline_provenance.json`); nothing on it is listed by hand.",
         "",
         "**To reproduce the paper's numbers:**",
         "",
         "```bash",
         f"python3 run_analysis.py --paper {key}            # the {len(tr['route'])} steps below, in pipeline order",
         f"python3 tools/paper_route.py --verify          # do the paper's fields recompute from the CSVs the run wrote?",
         "```",
         "",
         f"`--paper {key} --dry-run` prints the route without running it. The full pipeline "
         "(`python3 run_analysis.py --full --with-supplementary`) produces the same files; the route is the part of it "
         f"{name} needs.",
         "",
         "## Summary",
         "",
         f"- **{len(used)} fields** shown ({n_uses} uses in the text, tables and captions): {n_step} from the outputs "
         f"of {n_scripts} steps, {n_const} from constants in `src/utils`. A further {n_fields - len(used)} are declared "
         "in the paper but not shown; they are listed below with 0 uses and bring no step into the route.",
         f"- **{len(paper['figures'])} figures** and **{len(paper['tables'])} tables**, each traced to the step that "
         "makes it.",
         f"- **The route: {len(tr['route'])} of the {n_default_order} steps** of a full run "
         f"({sum(1 for s in tr['route'] if s in tr['direct'])} write something the paper uses; the rest are upstream of "
         "them, through the inputs each step declares).",
         ""]

    L += ["## The run order", "",
          "Step numbers are the pipeline's own (`python3 run_analysis.py --step sN`). *In the route because* gives what "
          "the paper takes from the step, and *feeds* the route steps that read its outputs (a step may feed an "
          "earlier one: Script 01 reads numbers Scripts 03, 06, 18 and the clear-fell suite write, which the run "
          "settles by re-running it).", "",
          "| Step | Script | What it does | In the route because | Outputs the paper uses |",
          "|---|---|---|---|---|"]
    for s in tr["route"]:
        d = tr["direct"].get(s)
        why = []
        if d:
            if d["fields"]:
                why.append(f"{d['fields']} field(s)")
            why += d["figures"] + d["tables"]
        fd = [_short(x) for x in tr["feeds"].get(s, []) if x != s]
        if fd:
            why.append("feeds " + ", ".join(fd))
        outs = sorted({f["csv"] for f in tr["fields"] if s in f.get("writers", [])}
                      | {p for f in paper["figures"] if s in f["writers"] for p in f["paths"]}
                      | {c for t in paper["tables"] for c in t["csvs"] if s in g.writer_of(c)})
        outs = [pathlib.PurePosixPath(o).name for o in outs]
        tag = "" if tier.get(s) == "default" else f" *({tier.get(s)})*"
        L.append(f"| {index.get(s, '?')} | `{s}`{tag} | {_cell(one_line(desc.get(s, '')))} | {_cell('; '.join(why))} | "
                 f"{_cell(', '.join(f'`{o}`' for o in outs)) or '—'} |")
    L += ["", "*(optin)*: an opt-in diagnostic, outside a plain `--full` run but part of `--with-supplementary` and of "
          "this route.", ""]

    L += ["## Figures", "", "| Figure | Caption (first sentence) | Output | Step |", "|---|---|---|---|"]
    for f in paper["figures"]:
        outs = ", ".join(f"`{p}`" for p in f["paths"]) or f"`{f['output']}` (not found)"
        L.append(f"| {f['label']} | {_cell(f['caption'])} | {outs} | "
                 f"{', '.join(f'`{w}`' for w in f['writers']) or '—'} |")
    L += [""]

    xc = CROSS_CHECKS.get(tr.get("key", "M"), [])
    if xc:
        L += ["## Cross-checks outside the route", "",
              "Layers of a figure drawn from a step that is deliberately not on the route. The figure itself is made "
              "on the route; these layers will not regenerate from a `--paper M` run.", "",
              "| Figure | Layer | Read by | From | Made by | Why it is outside the route |", "|---|---|---|---|---|---|"]
        labels = {o: f["label"] for f in paper["figures"] for o in [f["output"]]}
        for c in xc:
            L.append(f"| {labels.get(c['figure_output'], '`' + c['figure_output'] + '`')} | {c['layer']} | "
                     f"`{c['reader']}` | `{c['file']}` | `{c['writer']}` | {_cell(c['why'])} |")
        L += [""]

    L += ["## Tables", "",
          "| Table | Caption (first sentence) | Source CSV | Step | Fields in the table, by source |", "|---|---|---|---|---|"]
    for t in paper["tables"]:
        fsrc = collections.Counter(f["source"] for f in tr["fields"] if f["field"] in set(t["fields"]))
        fcell = ", ".join(f"{_short(k)} ({v})" for k, v in sorted(fsrc.items())) or "—"
        L.append(f"| {t['label']} | {_cell(t['caption'])} | "
                 f"{', '.join(f'`{c}`' for c in t['csvs']) or '— (fields only)'} | "
                 f"{', '.join(f'`{w}`' for w in t['writers']) or '—'} | {_cell(fcell)} |")
    L += [""]

    L += ["## Fields by source", "", "Declared fields (shown in the text, tables and captions, and not), and their uses.", "",
          "| Source | Fields | Shown | Uses |", "|---|---|---|---|"]
    for k, (n, shown, u) in sorted(by_source.items(), key=lambda kv: (-kv[1][0], kv[0])):
        L.append(f"| `{k}` | {n} | {shown} | {u} |")
    L += [""]

    srcs = tr.get("sources", [])
    hit = {f: source_for(f, srcs) for f in tr["raw"]}
    used_rows = [r for r in srcs if any(h is r for h in hit.values())]
    n_tbc = sum(1 for f in tr["raw"] if hit[f] and hit[f]["licence"] == TO_CONFIRM)
    L += ["## Raw inputs", "",
          "Files the route's steps read that no step writes: the record, the weather, the geodata and the "
          "third-party series. Source and licence come from `data/INPUT_SOURCES.csv`, which names, for each, the file "
          "in which the repository states the licence (listed under the table). The project's own data are CC BY 4.0 "
          "and its code MIT (`LICENSE-docs`, `LICENSE`); third-party material keeps its own terms"
          + (f"; {n_tbc} input(s) read *{TO_CONFIRM}*, because the repository does not state a licence for them." if n_tbc
             else "."), "",
          "| File | Source | Licence | Read by |", "|---|---|---|---|"]
    for label, files in raw_groups(tr["raw"], hit):
        r = hit[files[0]]
        readers = sorted({s for f in files for s in tr["raw"][f]}, key=lambda s: g.pos.get(s, 999))
        src_cell = f"{r['dataset']}; {r['provider']}" if r else "**no row in `data/INPUT_SOURCES.csv`**"
        lic = (f"*{r['licence']}*" if r["licence"] == TO_CONFIRM else r["licence"]) if r else "—"
        L.append(f"| {label} | {_cell(src_cell)} | {_cell(lic)} | {', '.join(_short(s) for s in readers)} |")
    L += ["", "### Sources and licences", "",
          "| Dataset | Provider | Licence | Where to obtain it | Licence stated in | Note |", "|---|---|---|---|---|---|"]
    for r in used_rows:
        lic = f"*{r['licence']}*" if r["licence"] == TO_CONFIRM else r["licence"]
        L.append(f"| {_cell(r['dataset'])} | {_cell(r['provider'])} | {_cell(lic)} | {_cell(r['source'])} | "
                 f"{_cell(r['licence_basis'])} | {_cell(r['note']) or '—'} |")
    L += [""]

    L += ["## Every field", "",
          "In the order the paper declares them. *Value* is the field as the committed CSV renders it today.", "",
          "| Field | Uses | Value | Source CSV | Key | Step |", "|---|---|---|---|---|---|"]
    for f in tr["fields"]:
        row = reg.get(f["field"])
        val = fs.rendered(row) if row else None
        L.append(f"| `{f['field']}` | {uses.get(f['field'], 0)} | {_cell(val if val is not None else '—')} | "
                 f"`{pathlib.PurePosixPath(f['csv']).name or '—'}` | {_cell(f['key'])} | {_cell(f['source'])} |")
    L += [""]
    return "\n".join(L)


# ── verify ───────────────────────────────────────────────────────────────────────────────────────
def _sha(path: pathlib.Path) -> str | None:
    try:
        h = hashlib.sha256()
        with open(path, "rb") as fh:
            for b in iter(lambda: fh.read(1 << 20), b""):
                h.update(b)
        return h.hexdigest()
    except OSError:
        return None


def _flat_rgb(data: bytes):
    """Decode a picture and flatten any transparency onto white (as the page shows it)."""
    from PIL import Image
    im = Image.open(io.BytesIO(data))
    fmt = im.format or "?"
    im.load()
    if im.mode in ("RGBA", "LA", "P", "PA") or "transparency" in im.info:
        im = im.convert("RGBA")
        bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
        bg.alpha_composite(im)
        im = bg
    return im.convert("RGB"), fmt


def compare_picture(embedded: bytes, output: bytes) -> tuple[str, str]:
    """('MATCH'|'CLOSE'|'DIFFERS', detail): the picture an ODT embeds against the output file it was made from.
    Identical bytes MATCH. Otherwise both are decoded (a JPEG of a PNG, a re-encoded PNG), flattened on white, resized
    to the smaller width at the embedded picture's aspect, blurred by 1 px (which takes out JPEG ringing and resampling,
    not a changed label) and compared pixel by pixel on the largest channel difference."""
    if embedded == output:
        return "MATCH", "identical bytes"
    import numpy as np
    from PIL import Image, ImageFilter
    try:
        a, fa = _flat_rgb(embedded)
        b, fb = _flat_rgb(output)
    except Exception as e:                              # noqa: BLE001 - an unreadable picture is a difference
        return "DIFFERS", f"cannot decode ({type(e).__name__}: {e})"
    ra, rb = a.width / a.height, b.width / b.height
    if abs(ra - rb) / rb > PIC_ASPECT_TOL:
        return "DIFFERS", f"aspect {a.width}x{a.height} ({fa}) against {b.width}x{b.height} ({fb})"
    w = min(a.width, b.width)
    h = max(1, round(w * a.height / a.width))
    a = a.resize((w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1))
    b = b.resize((w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1))
    d = np.abs(np.asarray(a, dtype=np.int16) - np.asarray(b, dtype=np.int16)).max(axis=2)
    mean, share, peak = float(d.mean()), float((d > PIC_PIXEL_TOL).mean()), int(d.max())
    detail = (f"{fa} {a.width}x{a.height} against {fb}: mean {mean:.2f}, peak {peak}, "
              f"{share * 100:.4f} % of pixels over {PIC_PIXEL_TOL}")
    if mean <= PIC_MEAN_TOL and share < PIC_SHARE_TOL:
        return "CLOSE", detail
    return "DIFFERS", detail


def compare_pictures(tr: dict) -> list[tuple[str, str, str, str]]:
    """[(label, member, verdict, detail)] for every figure the paper embeds, best verdict over its output paths."""
    rank = {"MATCH": 0, "CLOSE": 1, "DIFFERS": 2}
    out = []
    with zipfile.ZipFile(tr["doc"]) as z:
        names = set(z.namelist())
        for f in tr["paper"]["figures"]:
            member = f"Pictures/{f['member']}"
            if member not in names:
                out.append((f["label"], f["member"], "DIFFERS", "not in the ODT's Pictures/"))
                continue
            emb = z.read(member)
            best = ("DIFFERS", "no output file to compare")
            for pth in f["paths"]:
                try:
                    cur = (REPO / pth).read_bytes()
                except OSError:
                    continue
                v, det = compare_picture(emb, cur)
                det = f"{pathlib.PurePosixPath(pth).name}: {det}"
                if rank[v] < rank[best[0]] or best[1] == "no output file to compare":
                    best = (v, det)
            out.append((f["label"], f["member"], best[0], best[1]))
    return out


def verify(tr: dict) -> int:
    """Fields: field_sync's read-only audit, this paper only. Figures: the output exists, is the file its step last
    wrote (recorded hash), and that step's inputs and code are as they were when it ran."""
    import field_sync as fs
    import provenance_lint as pl
    import run_scope as rs
    g, doc = tr["graph"], tr["doc"]
    reg = fs.load_register()
    faults, _plans = fs.audit(reg, [doc])
    bad_fields = sorted({name for _p, _k, name, _d in faults})
    n = len(tr["fields"])
    ok_fields = n - len([f for f in tr["fields"] if f["field"] in set(bad_fields)])
    print(f"  fields: {ok_fields} of {n} reproduce from the committed CSVs "
          f"({sum(1 for f in tr['fields'] if f['kind'] == 'constant')} of them constants)")
    for _p, kind, name, det in faults:
        print(f"    FAIL  {kind} {name}: {det}")

    prov = {"steps": g.steps}
    stale = pl.stale_steps(prov, lambda rel: _sha(REPO / rel), only=set(tr["route"]))
    code = rs.code_seeds(tr["route"])
    fig_bad = []
    for f in tr["paper"]["figures"]:
        why = []
        if not f["paths"]:
            why.append("no output of that name")
        for p in f["paths"]:
            now = _sha(REPO / p)
            if now is None:
                why.append(f"{p} missing")
                continue
            if not any(_rs_same(g.steps.get(w, {}).get("emitted", {}).get(p, ""), now) for w in f["writers"]):
                why.append(f"{p} is not the file its step last wrote")
        for w in f["writers"]:
            if w in stale:
                why.append(f"{w} read inputs that have changed since ({', '.join(pathlib.PurePosixPath(x).name for x in stale[w][:3])})")
            if w in code:
                why.append(f"{w}: {code[w]}")
        if why:
            fig_bad.append((f["label"], why))
    nf = len(tr["paper"]["figures"])
    print(f"  figures: {nf - len(fig_bad)} of {nf} have a current source output")
    for label, why in fig_bad:
        print(f"    FAIL  {label}: " + "; ".join(why))
    pics = compare_pictures(tr)
    n_pic = collections.Counter(v for _l, _m, v, _d in pics)
    print(f"  pictures: {n_pic['MATCH']} MATCH, {n_pic['CLOSE']} CLOSE, {n_pic['DIFFERS']} DIFFERS of {len(pics)} "
          f"embedded in {doc.name}")
    for label, member, v, det in pics:
        print(f"    {v:7s} {label}: {member} — {det}")
    other = sorted(set(stale) | set(code))
    if other:
        print(f"  route steps not current (their outputs may move on a rerun): " +
              ", ".join(f"{_short(s)} ({'inputs' if s in stale else ''}{'+' if s in stale and s in code else ''}"
                        f"{'code' if s in code else ''})" for s in other))
    if tr["faults"]:
        for x in tr["faults"]:
            print(f"    FAIL  trace: {x}")
    good = not faults and not fig_bad and not tr["faults"] and not n_pic["DIFFERS"]
    print(f"paper_route --verify: {'OK' if good else 'FAIL'} — {PAPERS[tr['key']]['name']} ({doc.name}): "
          f"{ok_fields}/{n} fields, {nf - len(fig_bad)}/{nf} figures, {len(pics) - n_pic['DIFFERS']}/{len(pics)} "
          f"pictures, route of {len(tr['route'])} step(s)")
    return 0 if good else 1


def _rs_same(recorded: str, now: str | None) -> bool:
    import run_scope as rs
    return bool(recorded) and rs._same(recorded, now)


# ── selftest ─────────────────────────────────────────────────────────────────────────────────────
def selftest() -> int:
    miss = []
    if picture_output_name("NRG_v1_71_48_01_pastas_vs_ssm.png") != "48_01_pastas_vs_ssm.png":
        miss.append("picture name with a version prefix")
    if picture_output_name("NRG_50_56_split_model_b.png") != "50_56_split_model_b.png":
        miss.append("picture name without a version prefix")
    if one_line("The century hindcast's numbers (D-383 (7)): more") != "The century hindcast's numbers":
        miss.append("one_line: nested parenthetical")
    if one_line("SSM hindcast against the 1989\u201396 CCW record \u2014 out-of-sample") != \
            "SSM hindcast against the 1989\u201396 CCW record":
        miss.append("one_line: dash")
    # a toy graph: A writes a.csv; B reads a.csv, writes b.csv; C reads b.csv; D writes the shared ledger read by B;
    # E is unrelated. A paper using b.csv needs B and (upstream) A, not C, D or E.
    steps = {"A.py": {"emitted": {"outputs/a.csv": "1", "outputs/l.csv": "x"}},
             "B.py": {"inputs": {"outputs/a.csv": "1", "outputs/l.csv": "x", "data/raw.csv": "r"},
                      "emitted": {"outputs/b.csv": "2"}},
             "C.py": {"inputs": {"outputs/b.csv": "2"}, "emitted": {"outputs/c.csv": "3"}},
             "D.py": {"emitted": {"outputs/l.csv": "y"}},
             "E.py": {"emitted": {"outputs/e.csv": "4"}}}
    g = Graph(steps=steps, order=["A.py", "B.py", "C.py", "D.py", "E.py"])
    route, stack = {"B.py"}, ["B.py"]
    while stack:
        s = stack.pop()
        for f in g.inputs(s):
            if f in g.shared:
                continue
            for w in g.writer_of(f):
                if w != s and w not in route:
                    route.add(w)
                    stack.append(w)
    if sorted(route) != ["A.py", "B.py"]:
        miss.append(f"closure: {sorted(route)} != ['A.py', 'B.py']")
    xml = ('<office:text><text:p>x</text:p><text:p><draw:frame><draw:image xlink:href="Pictures/NRG_v1_2_09_x.png"/>'
           '</draw:frame></text:p><text:p>Figure 3. A caption. More.</text:p><text:p>Table 2. T cap.</text:p>'
           '<table:table table:name="Table1"><text:p><text:user-field-get text:name="f1">1</text:user-field-get>'
           '</text:p></table:table></office:text>')
    p = read_paper(xml)
    if [(f["output"], f["label"], f["caption"]) for f in p["figures"]] != [("09_x.png", "Figure 3", "A caption.")]:
        miss.append(f"figure pairing: {p['figures']}")
    if [(t["name"], t["label"], t["fields"]) for t in p["tables"]] != [("Table1", "Table 2", ["f1"])]:
        miss.append(f"table pairing: {p['tables']}")
    n_cases = 9
    # 1.1.0: the source registry - first match wins, globs, and an unmatched raw input is reported
    rows = [{"pattern": "data/geo/coast1899.kml", "licence": "A"}, {"pattern": "data/geo/coast*.kml", "licence": "B"},
            {"pattern": "data/sentinel/*", "licence": "C"}]
    got = [(source_for(f, rows) or {}).get("licence") for f in
           ("data/geo/coast1899.kml", "data/geo/coast2006.kml", "data/sentinel/well_fit.csv", "data/geo/clay.kml")]
    if got != ["A", "B", "C", None]:
        miss.append(f"source_for: {got} != ['A', 'B', 'C', None]")
    if unsourced({"data/geo/clay.kml": [], "data/geo/coast2006.kml": []}, rows) != ["data/geo/clay.kml"]:
        miss.append("unsourced: an unmatched raw input not reported")
    real = load_sources()
    if real and any(not r["licence"] for r in real):
        miss.append("INPUT_SOURCES.csv: a row with no licence (write \"" + TO_CONFIRM + "\")")
    grp = raw_groups({f"data/m/y_{i:02d}.csv": [] for i in range(GROUP_MIN)} | {"data/a.csv": [], "data/n/z.csv": []},
                     {**{f"data/m/y_{i:02d}.csv": rows[2] for i in range(GROUP_MIN)}, "data/a.csv": None,
                      "data/n/z.csv": rows[2]})
    if [len(fs) for _l, fs in grp] != [1, GROUP_MIN, 1]:
        miss.append(f"raw_groups: {[(l, len(fs)) for l, fs in grp]}")
    n_cases += 4
    # 1.1.0: the picture comparison - identical bytes, a JPEG of the PNG, a changed label, another shape
    try:
        from PIL import Image, ImageDraw
        import numpy as np                              # noqa: F401 - compare_picture needs it
    except ImportError:
        miss.append("picture comparison: PIL or numpy not importable")
    else:
        im = Image.new("RGB", (900, 600), "white")
        dr = ImageDraw.Draw(im)
        for i in range(0, 900, 60):
            dr.line([(i, 600), (i + 120, 300 - (i % 90))], fill=(30, 80, 160), width=3)
        dr.rectangle([60, 60, 300, 200], outline="black", width=2)

        def enc(img, fmt, **kw):
            o = io.BytesIO()
            img.save(o, fmt, **kw)
            return o.getvalue()
        png = enc(im, "PNG")
        lab = im.copy()
        ImageDraw.Draw(lab).text((500, 100), "1.92 m", fill="black")
        cases = [("identical", png, "MATCH"),
                 ("JPEG q80", enc(im, "JPEG", quality=80), "CLOSE"),
                 ("half-size JPEG", enc(im.resize((450, 300), Image.LANCZOS), "JPEG", quality=80), "CLOSE"),
                 ("label added", enc(lab, "PNG"), "DIFFERS"),
                 ("label added, JPEG", enc(lab, "JPEG", quality=80), "DIFFERS"),
                 ("other aspect", enc(im.crop((0, 0, 900, 450)), "PNG"), "DIFFERS")]
        for name, data, want in cases:
            v, det = compare_picture(data, png)
            if v != want:
                miss.append(f"picture {name}: {v} != {want} ({det})")
        n_cases += len(cases)
    for m in miss:
        print(f"  MISS {m}")
    print(f"paper_route selftest: {'OK' if not miss else 'FAIL'} — {n_cases - len(miss)} of {n_cases} case(s)")
    return 0 if not miss else 1


# ── main ─────────────────────────────────────────────────────────────────────────────────────────
def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    g = ap.add_mutually_exclusive_group(required=True)
    for f in ("--list", "--write", "--check", "--verify", "--selftest"):
        g.add_argument(f, action="store_true")
    ap.add_argument("--paper", default="M", choices=sorted(PAPERS))
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    from gate_inputs import declare_inputs
    inp = declare_inputs("paper_route", paper=PAPERS[a.paper]["odt_glob"],
                         provenance="outputs/pipeline_provenance.json", register="tools/number_fields.csv")
    if inp.absent:
        if a.check or a.verify:
            return inp.skip()
        raise SystemExit(f"paper_route: inputs absent: {', '.join(inp.absent)}")
    tr = trace(a.paper)
    page = REPO / PAPERS[a.paper]["page"]
    if a.list:
        for s in tr["route"]:
            d = tr["direct"].get(s)
            why = (f"{d['fields']} field(s) {' '.join(d['figures'] + d['tables'])}".strip() if d else
                   "upstream of " + ", ".join(_short(x) for x in tr["feeds"].get(s, [])))
            print(f"  {s:40s} {why}")
        for x in tr["faults"]:
            print(f"  FAULT {x}")
        print(f"paper_route: {len(tr['route'])} step(s) for {PAPERS[a.paper]['name']} ({tr['doc'].name}), "
              f"{len(tr['fields'])} field(s), {len(tr['paper']['figures'])} figure(s), "
              f"{len(tr['paper']['tables'])} table(s)")
        return 0 if not tr["faults"] else 1
    if a.verify:
        return verify(tr)
    text = render_page(tr)
    rel = page.relative_to(REPO).as_posix()
    if a.write:
        page.write_text(text, encoding="utf-8")
        print(f"paper_route: wrote {rel} — {len(tr['route'])} step(s), {len(tr['fields'])} field(s)")
        for x in tr["faults"]:
            print(f"  FAULT {x}")
        return 0 if not tr["faults"] else 1
    # --check
    bad = inp.floor_fault(len(tr["fields"]), "field(s)")
    if bad:
        return bad
    rc = 0
    for x in tr["faults"]:
        print(f"  FAIL  {x}")
        rc = 1
    cur = page.read_text(encoding="utf-8") if page.exists() else None
    if cur != text:
        print(f"  FAIL  {rel} is {'missing' if cur is None else 'stale'} against a fresh build — "
              f"python3 tools/paper_route.py --write")
        rc = 1
    print(f"paper_route: {'OK' if rc == 0 else 'FAIL'} — {PAPERS[a.paper]['name']} ({tr['doc'].name}): "
          f"route of {len(tr['route'])} step(s), {len(tr['fields'])} field(s), {len(tr['paper']['figures'])} "
          f"figure(s), {len(tr['paper']['tables'])} table(s)")
    return rc


if __name__ == "__main__":
    sys.exit(main())
