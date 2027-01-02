#!/usr/bin/env python3
"""paper_route.py — the steps a paper's numbers and figures need, worked out from provenance (D-383 (2)-(4), D-384).

WHY THIS EXISTS

  Martin, 2026-12-23: "paper M will need its own pipeline script for the parts it calculates ... I know reviewers will
  want to see the pipeline". D-383: one pipeline, and a generated view of it. A hand-kept list of "Paper M's steps"
  would rot the first time a field was bound to a new script (08, 48 and 50b each gained Paper M outputs in December),
  so nothing here is listed by hand. The route is DERIVED, every time, from four records the project already keeps:

    the paper      the paper's newest ODT (tools/refresh_mirrors.resolve(), as field_sync reads it), and any companion
                   submitted with it (Paper 1's SI): every user field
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
    python3 tools/paper_route.py --write             # (re)write docs/papers/paper_<X>/PIPELINE.md, the reviewers' page
    python3 tools/paper_route.py --check             # the page against a fresh build, and the trace complete; a gate
    python3 tools/paper_route.py --verify            # does a run reproduce the paper? fields against the committed
                                                     # CSVs (field_sync's read-only audit, Paper M only), every figure's
                                                     # output current, and every embedded picture against its output
                                                     # (MATCH / CLOSE / DIFFERS, 1.1.0); exit 1 if not
    python3 tools/paper_route.py --selftest
    python3 run_analysis.py --paper M [--dry-run]    # run (or only print) the route

  --paper KEY selects a paper of the series (D-384: M, U, 1, C, 2 - the PAPERS table, one row a paper); without it,
  or with --paper all, every mode runs for every paper in series order (check_all's gate and the ship's --write).
  1.3.0: Every paper of the series has its route (D-383's Note of 2026-12-24, "every paper gets its route"). A figure
  embedded under a name that is not its output's is identified by its caption's "Source:" marker or by its pixels
  (see "which output a figure is" below), and a table with no source CSV and no field is listed as typed text, not a
  fault.
"""
from __future__ import annotations

__version__ = "1.5.0"  # 2027-01-02 (changelog 2027-01-02e): a picture a builder embedded under its own prefix (Paper M: NRG_179_) is named by the output with the same bytes, Script 48l's 3.0 m copies included. Was "1.4.1"  # Hollingham (2026) — 2026-12-26 (D-386, changelog 2026-12-26i): the selftest family table gains docs/papers/paper_M/PaperM_JoH_v1_1.odt -> no paper, guarding the anchored prefix: the derived Journal of Hydrology version must never be read as Paper M's newest ODT. Its route is Paper M's (its fields are a subset, and its Data availability keeps run_analysis.py --paper M), so PAPERS is unchanged. Was "1.4.0"  # Hollingham (2026) — 2026-12-24 (Martin's data-licensing card on Script 41's Google Earth captures, NRG coordinator chat: "Mark it as a cross-check, as Paper M does"): CROSS_CHECK_STEPS names whole steps a paper takes numbers from but deliberately leaves outside its route, as 1.2.0's CROSS_CHECKS does for a figure layer. Paper 1 takes 12 fields from Script 41, whose canopy index is measured on Google Earth captures that cannot be redistributed (D-081): 41 leaves the Paper 1 route (33 -> 32 steps), the page lists it under "Cross-checks outside the route" with what the paper takes from it and why, the summary names it, and --list prints it; --verify still checks its fields against the committed CSV. --check fails if a cross-check step has left the run order, if a route step reads its outputs, or if the paper takes nothing from it. split_targets() is the direct/outside split, with three selftest cases. Was "1.3.0"  # Hollingham (2026) — 2026-12-24 (D-383 Note 2026-12-24, "every paper gets its route"; Martin, NRG coordinator chat: "Yes to card 5"). PAPERS is one table of the series (D-384: M, U, 1, C, 2), built by _paper(); a companion submitted with a paper joins its route (Paper 1's SI: its fields, figures and tables, under its label). --paper defaults to all, so --check (check_all) and --write (check_all --fix, ship_regenerate) cover every paper. A figure is identified by name, then by its caption's "Source:" marker, then by its pixels (identify_picture); the page says which. A caption may share its picture's paragraph (Paper 1's Figures 8-10 were taking the next figure's caption); a table caption belongs to one table, and a table straight after another with no paragraph between continues it; a table with no CSV and no field is listed as typed, not a fault. The Paper M page gains the "Identified by" column and names --paper M on the --verify line. Was "1.2.0"  # Hollingham (2026) — 2026-12-23 (Martin: "leave the 50e line as a cross-check"): CROSS_CHECKS names what a paper figure draws from a step deliberately left outside the route, and the page says so in its own section ("Cross-checks outside the route"): Figure 5's Penman-Monteith line, read by Script 48 from Script 50e's 50_31_pet_alternatives_monthly.csv, which is not declared, because declaring it would bring in 50e and its upstream Script 41 (the canopy index, from Google Earth imagery a reviewer cannot download). --check fails if a listed file is missing from outputs/. Was "1.1.0"  # Hollingham (2026) — 2026-12-23 (D-383 (3); Martin approved closing the three gaps 1.0.0 left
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

# One row per paper of the series (D-384: M, U, 1, C, 2, in series order); a later paper is one more row. "doc_re"
# picks the paper's newest ODT out of refresh_mirrors.resolve() (its companions - the plain guide, an SI - are other
# families and do not match); "table_doc" is the family's "doc" value in tools/table_configs.py.
# A companion submitted WITH the paper and read by its reviewers (Paper 1's Supporting Information) joins its route:
# its fields, figures and tables are traced with the paper's, under its own label (1.3.0). A plain guide is not
# submitted to the journal and is not a companion here.
def _paper(name: str, folder: str, stem: str, version: str = r"v\d+_\d+", companions: tuple = ()) -> dict:
    return {"name": name, "doc_re": rf"docs/papers/{folder}/{stem}_{version}\.odt$",
            "odt_glob": f"docs/papers/{folder}/{stem}_v*.odt", "table_doc": f"docs/papers/{folder}/{stem}_v*.odt",
            "page": f"docs/papers/{folder}/PIPELINE.md",
            "companions": [{"label": lab, "doc_re": rf"docs/papers/{folder}/{cstem}_{version}\.odt$",
                            "odt_glob": f"docs/papers/{folder}/{cstem}_v*.odt",
                            "table_doc": f"docs/papers/{folder}/{cstem}_v*.odt"} for lab, cstem in companions]}


PAPERS = {
    "M": _paper("Paper M", "paper_M", "PaperM"),
    "U": _paper("Paper U", "paper_U", "PaperU"),
    "1": _paper("Paper 1", "paper_1", "Paper1", companions=(("SI", "PAPER1_SI_methods"),)),
    "C": _paper("Paper C", "paper_C", "PaperC"),
    "2": _paper("Paper 2", "paper_2", "Hollingham_2026_Paper2_amended", version=r"v\d+"),
}
SERIES = list(PAPERS)                                   # the series order, D-384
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
def _newest(doc_re: str) -> pathlib.Path | None:
    import refresh_mirrors as rm
    pat = re.compile(doc_re)
    hits = [src for src, _dst in rm.resolve() if pat.search(pathlib.Path(src).as_posix())]
    return pathlib.Path(hits[0]) if hits else None


def paper_doc(key: str) -> pathlib.Path | None:
    """The newest ODT of the paper's family, exactly as field_sync and the mirrors resolve it."""
    return _newest(PAPERS[key]["doc_re"])


def companion_docs(key: str) -> list[tuple[dict, pathlib.Path]]:
    """[(companion row, its newest ODT)] for the companions present on this disk (1.3.0)."""
    out = []
    for c in PAPERS[key].get("companions", []):
        d = _newest(c["doc_re"])
        if d is not None:
            out.append((c, d))
    return out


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
        # 1.3.0: the caption may share the picture's own paragraph (Paper 1's Figure 8): the first paragraph that ENDS
        # after the picture and begins "Figure N" - until then a paragraph had to START after it, and Paper 1's
        # Figures 8-10 took the next figure's caption
        cap = next((t for _a, b, t in paras if b > m.start() and re.match(r"Figure [A-Z]?\d+\b", t)), "")
        label = re.match(r"(Figure [A-Z]?\d+)", cap).group(1) if cap else "(no caption)"
        if (member, label) in seen:
            continue
        seen.add((member, label))
        figures.append({"member": member, "output": picture_output_name(member), "label": label,
                        "caption": _first_sentence(re.sub(r"^Figure [A-Z]?\d+\.?\s*", "", cap)),
                        "caption_full": cap})
    tables, prev_end = [], 0
    for m in TABLE_RE.finditer(xml):
        end = xml.find("</table:table>", m.start())
        body = xml[m.start():end if end > 0 else len(xml)]
        # 1.3.0: a caption belongs to one table - it is looked for after the previous table ends (Paper U's
        # source-data table took Table 1's caption, which sat before Table 1)
        between = [t for a, _b, t in paras if prev_end <= a < m.start()]
        cap = next((t for t in reversed(between) if re.match(r"Table [A-Z]?\d+\b", t)), "")
        label = re.match(r"(Table [A-Z]?\d+)", cap).group(1) if cap else "(no caption)"
        if not cap and tables and not between:           # no paragraph since the last table: its continuation
            label, cap = tables[-1]["label"], tables[-1]["caption_full"]
        prev_end = end if end > 0 else len(xml)
        tables.append({"name": m.group(1), "label": label,
                       "caption": _first_sentence(re.sub(r"^Table [A-Z]?\d+\.?\s*", "", cap)), "caption_full": cap,
                       "fields": sorted(set(GET_NAME_RE.findall(body)))})
    return {"fields": list(decls), "uses": uses, "figures": figures, "tables": tables}


def table_sources(key: str, table_doc: str | None = None) -> dict[str, list[str]]:
    """table_name -> the source CSVs tools/table_configs.py gives it, for this paper's (or a companion's) tables."""
    import table_configs as tc
    out = {}
    want = table_doc or PAPERS[key]["table_doc"]
    for t in tc.TABLES:
        if t.get("doc") == want:
            out[t["table_name"]] = sorted({c for c in (t.get("sources") or {}).values() if not c.startswith("tools/")})   # a list of row labels is not an output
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


# ── which output a figure is ─────────────────────────────────────────────────────────────────────
# Paper M embeds each figure under its output's own name (Pictures/NRG_[v1_NNN_]<output>). The other papers mostly do
# not: Papers 1 and 2 embed resampled JPEG copies, often under the name LibreOffice gave the pasted picture (a hash),
# and Paper C's pictures are 0.png ... 6.png. So a figure is identified (1.3.0), in this order, by
#   name      the embedded name is an output's name, or its stem with another picture extension (a JPEG of a PNG);
#   caption   the caption names the file ("Source: 10a_07_cusum_impact", Paper 2's convention, with or without the
#             extension);
#   picture   its pixels: the embedded picture against every picture output of the same aspect, reduced to ID_WIDTH,
#             flattened, blurred by 1 px; the best is taken when its mean difference is at most ID_MEAN_TOL and the
#             runner-up's is at least twice it and ID_MARGIN more (measured 2026-12-24 on the five papers: every
#             identified picture at 0.0-5.7, the runner-up at 2.5 or more and never closer than 2.0 to it).
# Nothing here is listed by hand. Whether the embedded copy is CURRENT is --verify's question, not this one's.
IMG_RE = re.compile(r"\.(png|jpe?g)$", re.I)
SOURCE_RE = re.compile(r"Source:\s*([\w.\-]+?)(?:\.(png|jpe?g))?(?=[\s).;,]|$)", re.I)
PREFIX_RE = re.compile(r"^NRG_\d+_")      # build_odt179.py names a picture NRG_179_<output>
ID_WIDTH = 256
ID_MEAN_TOL = 8.0
ID_MARGIN = 1.5
ID_ASPECT_TOL = 0.02
_THUMBS: dict = {}


def _stem(name: str) -> str:
    return IMG_RE.sub("", name)


def _by_stem(g: "Graph", stem: str) -> list[str]:
    return sorted(p for n, ps in g.by_name.items() if IMG_RE.search(n) and _stem(n) == stem for p in ps)


def _thumb(data_or_path, aspect: float | None = None):
    """A small RGB copy, flattened on white, at ID_WIDTH and the given aspect (default its own), blurred by 1 px."""
    from PIL import Image, ImageFilter
    im = Image.open(io.BytesIO(data_or_path) if isinstance(data_or_path, bytes) else data_or_path)
    im.draft("RGB", (ID_WIDTH * 2, ID_WIDTH * 2))
    im.load()
    if im.mode in ("RGBA", "LA", "P", "PA") or "transparency" in im.info:
        im = im.convert("RGBA")
        bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
        bg.alpha_composite(im)
        im = bg
    im = im.convert("RGB")
    a = aspect or im.width / im.height
    return im.resize((ID_WIDTH, max(1, round(ID_WIDTH / a))), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1))


def identify_picture(data: bytes, g: "Graph") -> tuple[str | None, str]:
    """(output path or None, detail): the picture output whose pixels the embedded picture shows."""
    import numpy as np
    from PIL import Image
    try:
        with Image.open(io.BytesIO(data)) as im:
            aspect = im.width / im.height
        emb = np.asarray(_thumb(data, aspect), dtype=np.int16)
    except Exception as e:                              # noqa: BLE001 - an unreadable picture identifies nothing
        return None, f"cannot decode ({type(e).__name__})"
    scores = []
    for path in sorted(p for p in g.writers if IMG_RE.search(p)):
        full = REPO / path
        if path not in _THUMBS:
            try:
                with Image.open(full) as im:
                    _THUMBS[path] = {"aspect": im.width / im.height}
            except Exception:                           # noqa: BLE001 - absent or unreadable: not a candidate
                _THUMBS[path] = {"aspect": None}
        a = _THUMBS[path]["aspect"]
        if a is None or abs(a - aspect) / aspect > ID_ASPECT_TOL:
            continue
        key = round(aspect, 4)
        t = _THUMBS[path].get(key)
        if t is None:
            try:
                t = np.asarray(_thumb(full, aspect), dtype=np.int16)
            except Exception:                           # noqa: BLE001 - truncated (being rewritten): not a candidate
                t = np.zeros((0,), dtype=np.int16)
            _THUMBS[path][key] = t
        if t.shape != emb.shape:
            continue
        scores.append((float(np.abs(emb - t).max(axis=2).mean()), path))
    scores.sort()
    if not scores:
        return None, "no picture output of that shape"
    best, path = scores[0]
    second = scores[1][0] if len(scores) > 1 else None
    detail = (f"mean {best:.1f}" + (f", next {second:.1f} ({pathlib.PurePosixPath(scores[1][1]).name})"
                                    if second is not None else ", no other candidate"))
    if best <= ID_MEAN_TOL and (second is None or second >= max(2 * best, best + ID_MARGIN)):
        return path, detail
    return None, f"no unique match ({pathlib.PurePosixPath(path).name}: {detail})"


def resolve_figure(f: dict, g: "Graph", data: bytes | None) -> tuple[list[str], str]:
    """(output paths, how): name, then caption, then picture (see above)."""
    hits = sorted(g.by_name.get(f["output"], set()))
    if hits:
        return hits, "name"
    hits = _by_stem(g, _stem(f["output"]))
    if hits:
        return hits, "name"
    # 1.5.0: a builder's prefix ("NRG_179_"); Script 48l's copy and its source share a name, so the bytes decide
    m = PREFIX_RE.match(f.get("member", ""))
    if m and data is not None:
        stem = _stem(f["member"][m.end():])
        same = [p for s in (stem, "48l_" + stem) for p in _by_stem(g, s) if (REPO / p).exists() and (REPO / p).read_bytes() == data]
        if same:
            return same[:1], "name and bytes"
    for m in SOURCE_RE.finditer(f.get("caption_full", "")):
        name = m.group(1) + (f".{m.group(2)}" if m.group(2) else "")
        hits = sorted(g.by_name.get(name, set())) or _by_stem(g, _stem(name))
        if hits:
            return hits, "caption"
    if data is not None:
        path, detail = identify_picture(data, g)
        if path:
            return [path], f"picture ({detail})"
        return [], f"unidentified: {detail}"
    return [], "unidentified: not in the ODT's Pictures/"


def split_targets(fields: list[dict], paper: dict, xsteps: set) -> tuple[dict, dict]:
    """(direct, outside): per step, the shown fields, figures and tables the paper takes from it. A step in xsteps
    (CROSS_CHECK_STEPS, 1.4.0) goes in outside and is not a target of the route; a field declared and never shown is
    not a reason to run a step."""
    direct = collections.defaultdict(lambda: {"fields": 0, "figures": [], "tables": []})
    outside = collections.defaultdict(lambda: {"fields": 0, "figures": [], "tables": []})
    for f in fields:
        if not paper["uses"].get(f["field"]):
            continue
        for w in f.get("writers", []):
            (outside if w in xsteps else direct)[w]["fields"] += 1
    for f in paper["figures"]:
        for w in f["writers"]:
            (outside if w in xsteps else direct)[w]["figures"].append(f["label"])
    for t in paper["tables"]:
        for w in t["writers"]:
            (outside if w in xsteps else direct)[w]["tables"].append(t["label"])
    return direct, outside


def trace(key: str, doc: pathlib.Path | None = None, graph: Graph | None = None) -> dict:
    """Everything the route and the page are made of. Raises SystemExit when the paper is absent."""
    import field_sync as fs
    doc = doc or paper_doc(key)
    if doc is None:
        raise SystemExit(f"paper_route: no {PAPERS[key]['name']} ODT ({PAPERS[key]['odt_glob']})")
    g = graph or Graph()
    paper = read_paper(fs.read_xml(doc))
    for f in paper["figures"]:
        f["doc"] = doc
    tsrc = table_sources(key)
    for t in paper["tables"]:
        t["csvs"] = tsrc.get(t["name"], [])
    docs = [doc]
    if doc == paper_doc(key):                           # a companion joins only the paper's own newest ODT
        for c, cdoc in companion_docs(key):
            cp = read_paper(fs.read_xml(cdoc))
            docs.append(cdoc)
            seen = set(paper["fields"])
            paper["fields"] += [x for x in cp["fields"] if x not in seen]
            paper["uses"].update(cp["uses"])
            ctsrc = table_sources(key, c["table_doc"])
            for f in cp["figures"]:
                f["label"], f["doc"] = f"{c['label']} {f['label']}", cdoc
            for t in cp["tables"]:
                t["label"], t["csvs"] = f"{c['label']} {t['label']}", ctsrc.get(t["name"], [])
            paper["figures"] += cp["figures"]
            paper["tables"] += cp["tables"]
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

    for t in paper["tables"]:
        t["writers"] = sorted({w for c in t["csvs"] for w in g.writer_of(c)}, key=lambda s: g.pos.get(s, 999))
        t["field_scripts"] = sorted({f["source"] for f in fields if f["field"] in set(t["fields"])})
        for c in t["csvs"]:
            if not g.writer_of(c):
                faults.append(f"{t['label']} ({t['name']}): {c} is written by no step in the run order")
        t["typed"] = not t["csvs"] and not t["fields"]    # 1.3.0: typed text, nothing set from a CSV: listed, no fault

    zips = {d: zipfile.ZipFile(d) for d in docs}
    for f in paper["figures"]:
        z = zips[f["doc"]]
        member = f"Pictures/{f['member']}"
        data = z.read(member) if member in z.namelist() else None
        hits, how = resolve_figure(f, g, data)
        f["paths"], f["how"] = hits, how
        f["writers"] = sorted({w for h in hits for w in g.writer_of(h)}, key=lambda s: g.pos.get(s, 999))
        if not hits:
            faults.append(f"{f['label']}: embedded {f['member']} matches no output a step emitted ({how})")
    for z in zips.values():
        z.close()

    # the targets: why each directly-needed step is in the route
    # 1.4.0: a step named in CROSS_CHECK_STEPS is deliberately left outside the route: what the paper takes from it
    # is counted in "outside" and brings nothing into the route
    direct, outside = split_targets(fields, paper, {c["step"] for c in CROSS_CHECK_STEPS.get(key, [])})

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
    for c in CROSS_CHECK_STEPS.get(key, []):
        st = c["step"]
        if st not in g.pos:
            faults.append(f"cross-check step {st}: not in the run order — CROSS_CHECK_STEPS is out of date")
        elif st in route:
            faults.append(f"cross-check step {st}: a route step reads its outputs ("
                          + ", ".join(sorted(feeds.get(st, ()))) + "), so it cannot be left outside the route")
        elif not any(outside[st].values()):
            faults.append(f"cross-check step {st}: the paper takes nothing from it — CROSS_CHECK_STEPS is out of date")
    for c in CROSS_CHECKS.get(key, []):
        if not (REPO / c["file"]).exists():
            faults.append(f"cross-check {c['file']} ({c['layer']}): no such file — CROSS_CHECKS is out of date")
        if c["figure_output"] not in {f["output"] for f in paper["figures"]} | {pathlib.PurePosixPath(p).name for f in paper["figures"] for p in f["paths"]}:
            faults.append(f"cross-check {c['figure_output']}: the paper embeds no such figure — CROSS_CHECKS is out of date")
    return {"key": key, "sources": sources, "doc": doc, "docs": docs, "graph": g, "paper": paper, "fields": fields, "direct": dict(direct),
            "outside": dict(outside), "route": ordered, "feeds": {k: sorted(v, key=lambda s: g.pos.get(s, 999)) for k, v in feeds.items()},
            "raw": {k: sorted(v, key=lambda s: g.pos.get(s, 999)) for k, v in raw.items()}, "faults": faults}


# What a paper figure draws from a step deliberately left outside the route (Martin, 2026-12-23: "leave the 50e line
# as a cross-check"). The figure's own output stays on the route; only the named layer does not reproduce from it.
CROSS_CHECKS = {
    "M": [
        {"figure_output": "48l_48_12_water_budget_balance.png",
         "layer": "the Penman–Monteith PET line",
         "reader": "48_pastas_crosscheck.py",
         "file": "outputs/50e_drier_epochs/50_31_pet_alternatives_monthly.csv",
         "writer": "50e_drier_epochs.py",
         "why": "50e's upstream includes Script 41's canopy index, built from Google Earth imagery that is not public, "
                "so a reviewer could not regenerate it. The line is a cross-check on the models' Thornthwaite forcing; "
                "no number in the paper is computed from it."},
    ],
}


# 1.4.0: whole steps a paper takes numbers from but deliberately leaves outside its route (Martin, 2026-12-24, on
# Script 41's Google Earth captures: "Mark it as a cross-check, as Paper M does"). The step's outputs are committed and
# --verify still checks the paper's fields against them; a `--paper KEY` run does not regenerate them. --check fails
# if the step has left the run order, if a route step reads its outputs (it would then have to run), or if the paper
# no longer takes anything from it.
CROSS_CHECK_STEPS = {
    "1": [
        {"step": "41_canopy_cover.py",
         "why": "Script 41's canopy index is measured on dated Google Earth Pro screen captures (Bluesky, Infoterra Ltd & "
                "COWI A/S imagery, D-081), which cannot be redistributed: the repository holds their manifest "
                "(data/geo/aerial_manifest.csv), not the pictures, and the step skips without them. The paper's numbers "
                "from it are a cross-check on the forest wells, read from the committed 41_report_numbers.csv; a "
                "reviewer cannot regenerate them."},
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
         f"{name} has no pipeline of its own ({'D-383' if key == 'M' else 'D-383, extended to every paper of the series by D-384'}). "
         "Every number in it is an ODF field set from a committed CSV that a "
         "registered step of the one pipeline writes, and every figure is an output of such a step. This page is "
         "generated from the paper, the field register (`tools/number_fields.csv`), the table definitions "
         "(`tools/table_configs.py`) and the provenance each step records when it runs "
         "(`outputs/pipeline_provenance.json`); nothing on it is listed by hand."
         + ("" if len(tr.get("docs", [])) < 2 else
            f" The {', '.join(c['label'] for c in PAPERS[key]['companions'])} ("
            + ", ".join(f"`{d.name}`" for d in tr["docs"][1:]) + ") is submitted with the paper and is traced with it; "
            "its figures and tables carry its label."),
         "",
         "**To reproduce the paper's numbers:**",
         "",
         "```bash",
         f"python3 run_analysis.py --paper {key}            # the {len(tr['route'])} steps below, in pipeline order",
         f"python3 tools/paper_route.py --paper {key} --verify   # do the paper's fields recompute from the CSVs the run wrote?",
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
         "them, through the inputs each step declares)."]
    if tr.get("outside"):
        L += ["- **Outside the route, as cross-checks:** "
              + ", ".join(f"`{s}` (" + "; ".join(([f"{v['fields']} field(s)"] if v["fields"] else [])
                                                  + v["figures"] + v["tables"]) + ")"
                          for s, v in tr["outside"].items())
              + " — see *Cross-checks outside the route*."]
    L += [""]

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

    how_n = collections.Counter(f.get("how", "name").split(" ")[0] for f in paper["figures"])
    L += ["## Figures", "",
          "*Identified by*: how the embedded picture was tied to its output — its file **name** (the output's name, or "
          "its stem as a JPEG), the **caption** (which names the file), or the **picture** itself (its pixels against "
          "every picture output of the same shape; the mean difference, 0–255, and the runner-up's are given). Whether "
          "the embedded copy is current is `--verify`'s question."
          + (f" Here: {', '.join(f'{v} by {k}' for k, v in sorted(how_n.items()))}." if how_n else ""), "",
          "| Figure | Caption (first sentence) | Output | Step | Identified by |", "|---|---|---|---|---|"]
    for f in paper["figures"]:
        outs = ", ".join(f"`{p}`" for p in f["paths"]) or f"`{f['output']}` (not found)"
        L.append(f"| {f['label']} | {_cell(f['caption'])} | {outs} | "
                 f"{', '.join(f'`{w}`' for w in f['writers']) or '—'} | {_cell(f.get('how', 'name'))} |")
    L += [""]

    xc = CROSS_CHECKS.get(tr.get("key", "M"), [])
    xs = CROSS_CHECK_STEPS.get(key, [])
    if xc or xs:
        L += ["## Cross-checks outside the route", ""]
    if xs:
        L += ["Steps the paper takes numbers from that are deliberately not on the route. Their outputs are committed, "
              f"and `--verify` checks the paper's fields against them, but a `--paper {key}` run does not regenerate "
              "them.", "",
              "| Step | What the paper takes from it | Outputs | Why it is outside the route |", "|---|---|---|---|"]
        for c in xs:
            st, o = c["step"], tr.get("outside", {}).get(c["step"], {"fields": 0, "figures": [], "tables": []})
            took = ([f"{o['fields']} field(s)"] if o["fields"] else []) + o["figures"] + o["tables"]
            outs = sorted({pathlib.PurePosixPath(f["csv"]).name for f in tr["fields"]
                           if st in f.get("writers", []) and uses.get(f["field"])}
                          | {pathlib.PurePosixPath(p).name for f in paper["figures"] if st in f["writers"] for p in f["paths"]})
            L.append(f"| `{st}` | {_cell('; '.join(took) or 'nothing')} | "
                     f"{_cell(', '.join(f'`{x}`' for x in outs)) or '—'} | {_cell(c['why'])} |")
        L += [""]
    if xc:
        L += ["Layers of a figure drawn from a step that is deliberately not on the route. The figure itself is made "
              f"on the route; these layers will not regenerate from a `--paper {key}` run.", "",
              "| Figure | Layer | Read by | From | Made by | Why it is outside the route |", "|---|---|---|---|---|---|"]
        labels = {o: f["label"] for f in paper["figures"] for o in [f["output"], *(pathlib.PurePosixPath(p).name for p in f["paths"])]}
        for c in xc:
            L.append(f"| {labels.get(c['figure_output'], '`' + c['figure_output'] + '`')} | {c['layer']} | "
                     f"`{c['reader']}` | `{c['file']}` | `{c['writer']}` | {_cell(c['why'])} |")
        L += [""]

    n_typed = sum(1 for t in paper["tables"] if t.get("typed"))
    L += ["## Tables", ""]
    if n_typed:
        L += [f"*typed*: {n_typed} table(s) with no source CSV in `tools/table_configs.py` and no field — typed text, "
              "nothing in them set from a CSV, so they bring no step into the route.", ""]
    L += ["| Table | Caption (first sentence) | Source CSV | Step | Fields in the table, by source |", "|---|---|---|---|---|"]
    for t in paper["tables"]:
        fsrc = collections.Counter(f["source"] for f in tr["fields"] if f["field"] in set(t["fields"]))
        fcell = ", ".join(f"{_short(k)} ({v})" for k, v in sorted(fsrc.items())) or "—"
        L.append(f"| {t['label']} | {_cell(t['caption'])} | "
                 f"{', '.join(f'`{c}`' for c in t['csvs']) or ('*typed*' if t.get('typed') else '— (fields only)')} | "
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
    # 1.3.0: the series table, the caption marker, a caption in the picture's paragraph, a table's continuation, and a
    # picture identified by its pixels
    if SERIES != ["M", "U", "1", "C", "2"]:
        miss.append(f"series order {SERIES} != D-384's M, U, 1, C, 2")
    fams = {"docs/papers/paper_1/Paper1_v1_196.odt": "1", "docs/papers/paper_1/Paper1_plain_v1_12.odt": None,
            "docs/papers/paper_1/PAPER1_SI_methods_v1_62.odt": None, "docs/papers/paper_M/PaperM_plain_v1_24.odt": None,
            "docs/papers/paper_M/PaperM_JoH_v1_1.odt": None,
            "docs/papers/paper_2/Hollingham_2026_Paper2_amended_v81.odt": "2", "docs/papers/paper_U/PaperU_v1_3.odt": "U",
            "docs/papers/paper_C/PaperC_SI_v1_1.odt": None, "docs/papers/paper_C/PaperC_v1_17.odt": "C"}
    for path, want in fams.items():
        got = [k for k, v in PAPERS.items() if re.search(v["doc_re"], path)]
        if got != ([want] if want else []):
            miss.append(f"family {path}: {got} != {want}")
    if not re.search(PAPERS["1"]["companions"][0]["doc_re"], "docs/papers/paper_1/PAPER1_SI_methods_v1_62.odt"):
        miss.append("Paper 1's SI is not its companion")
    got = [m.group(1) + (f".{m.group(2)}" if m.group(2) else "") for m in
           SOURCE_RE.finditer("Lines. Source: 10a_07_cusum_impact. More (Source: 41_05_canopy.png).")]
    if got != ["10a_07_cusum_impact", "41_05_canopy.png"]:
        miss.append(f"caption Source: marker: {got}")
    xml2 = ('<office:text><text:p><draw:frame><draw:image xlink:href="Pictures/a.png"/></draw:frame>Figure 8. Own '
            'paragraph.</text:p><text:p><draw:frame><draw:image xlink:href="Pictures/b.png"/></draw:frame></text:p>'
            '<text:p>Figure 9. Next one.</text:p><text:p>Table 2. Cap.</text:p><table:table table:name="T1">'
            '</table:table><table:table table:name="T2"></table:table><text:p>Prose.</text:p>'
            '<table:table table:name="T3"></table:table></office:text>')
    p2 = read_paper(xml2)
    if [f["label"] for f in p2["figures"]] != ["Figure 8", "Figure 9"]:
        miss.append(f"caption in the picture's paragraph: {[f['label'] for f in p2['figures']]}")
    if [t["label"] for t in p2["tables"]] != ["Table 2", "Table 2", "(no caption)"]:
        miss.append(f"table continuation / one caption per table: {[t['label'] for t in p2['tables']]}")
    n_cases += 6
    try:
        import tempfile
        from PIL import Image, ImageDraw
        with tempfile.TemporaryDirectory() as td:
            pics = {}
            for i, colour in enumerate([(30, 80, 160), (160, 40, 40)]):
                im = Image.new("RGB", (900, 600), "white")
                dr = ImageDraw.Draw(im)
                for x in range(0, 900, 60 + 30 * i):
                    dr.line([(x, 600), (x + 120, 300 - (x % 90))], fill=colour, width=3)
                path = pathlib.Path(td) / f"o{i}.png"
                im.save(path)
                pics[str(path)] = im
            g2 = Graph(steps={"A.py": {"emitted": {k: str(n) for n, k in enumerate(pics)}}}, order=["A.py"])
            first = next(iter(pics))
            o = io.BytesIO()
            pics[first].resize((600, 400), Image.LANCZOS).save(o, "JPEG", quality=80)
            hit, det = identify_picture(o.getvalue(), g2)
            if hit != first:
                miss.append(f"identify_picture: {hit} ({det})")
            o = io.BytesIO()
            Image.new("RGB", (600, 400), "white").save(o, "PNG")
            hit, det = identify_picture(o.getvalue(), g2)
            if hit is not None:
                miss.append(f"identify_picture: a blank picture identified as {hit} ({det})")
        n_cases += 2
    except ImportError:
        miss.append("identify_picture: PIL not importable")
    # 1.4.0: a cross-check step's fields, figures and tables are counted outside the route and make it no target; a
    # step that writes for the paper otherwise is untouched; every registry entry names a script that exists
    flds = [{"field": "a", "writers": ["X.py"]}, {"field": "b", "writers": ["X.py"]}, {"field": "c", "writers": ["Y.py"]},
            {"field": "d", "writers": ["X.py"]}]
    pap = {"uses": {"a": 2, "b": 1, "c": 1}, "figures": [{"label": "Figure 1", "writers": ["X.py"]}],
           "tables": [{"label": "Table 1", "writers": ["Y.py"]}]}
    d_, o_ = split_targets(flds, pap, {"X.py"})
    if sorted(d_) != ["Y.py"] or dict(o_["X.py"]) != {"fields": 2, "figures": ["Figure 1"], "tables": []}:
        miss.append(f"split_targets: direct {sorted(d_)}, outside {dict(o_)}")
    d_, o_ = split_targets(flds, pap, set())
    if sorted(d_) != ["X.py", "Y.py"] or o_:
        miss.append("split_targets: with no cross-check step, every writer is a target")
    for k, cs in CROSS_CHECK_STEPS.items():
        for c in cs:
            if k not in PAPERS or not (REPO / "src" / c["step"]).exists() or not c.get("why"):
                miss.append(f"CROSS_CHECK_STEPS[{k}]: {c.get('step')} (paper, script or reason missing)")
    n_cases += 3
    for m in miss:
        print(f"  MISS {m}")
    print(f"paper_route selftest: {'OK' if not miss else 'FAIL'} — {n_cases - len(miss)} of {n_cases} case(s)")
    return 0 if not miss else 1


# ── main ─────────────────────────────────────────────────────────────────────────────────────────
def run_one(key: str, a, graph: "Graph") -> int:
    from gate_inputs import declare_inputs
    inp = declare_inputs("paper_route", paper=PAPERS[key]["odt_glob"],
                         provenance="outputs/pipeline_provenance.json", register="tools/number_fields.csv")
    if inp.absent:
        if a.check or a.verify or a.paper == "all":
            return inp.skip()
        raise SystemExit(f"paper_route: inputs absent: {', '.join(inp.absent)}")
    tr = trace(key, graph=graph)
    name = PAPERS[key]["name"]
    page = REPO / PAPERS[key]["page"]
    docs = " + ".join(d.name for d in tr["docs"])
    if a.list:
        print(f"── {name} ──")
        for s in tr["route"]:
            d = tr["direct"].get(s)
            why = (f"{d['fields']} field(s) {' '.join(d['figures'] + d['tables'])}".strip() if d else
                   "upstream of " + ", ".join(_short(x) for x in tr["feeds"].get(s, [])))
            print(f"  {s:40s} {why}")
        for s, v in tr.get("outside", {}).items():
            print(f"  {s:40s} outside the route, a cross-check: "
                  + "; ".join(([f"{v['fields']} field(s)"] if v["fields"] else []) + v["figures"] + v["tables"]))
        for x in tr["faults"]:
            print(f"  FAULT {x}")
        print(f"paper_route: {len(tr['route'])} step(s) for {name} ({docs}), "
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
    print(f"paper_route: {'OK' if rc == 0 else 'FAIL'} — {name} ({docs}): "
          f"route of {len(tr['route'])} step(s), {len(tr['fields'])} field(s), {len(tr['paper']['figures'])} "
          f"figure(s), {len(tr['paper']['tables'])} table(s)")
    return rc


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    g = ap.add_mutually_exclusive_group(required=True)
    for f in ("--list", "--write", "--check", "--verify", "--selftest"):
        g.add_argument(f, action="store_true")
    ap.add_argument("--paper", default="all", choices=SERIES + ["all"],
                    help="a paper of the series (D-384), or all of them in series order (the default)")
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    keys = SERIES if a.paper == "all" else [a.paper]
    graph = Graph()
    rc = 0
    for key in keys:
        rc = max(rc, run_one(key, a, graph))
    if len(keys) > 1 and (a.check or a.verify):
        print(f"paper_route --{'check' if a.check else 'verify'}: {'OK' if rc == 0 else 'FAIL'} — "
              f"{len(keys)} paper(s): {', '.join(PAPERS[k]['name'] for k in keys)}")
    return rc


if __name__ == "__main__":
    sys.exit(main())
