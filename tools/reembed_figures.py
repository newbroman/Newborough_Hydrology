#!/usr/bin/env python3
"""
reembed_figures.py — put the CURRENT pipeline figure into the document.

THE PROBLEM

  A figure in the report is a copy. The pipeline writes
  `outputs/25_coastal_gradient/25_05_fit_diagnostic.jpg`; the document carries
  its own copy inside `Pictures/`. Re-running the pipeline updates the first and
  not the second, and nothing notices — the caption still numbers itself, the
  reference still resolves, the lint chain stays green, and the picture on the
  page is whatever it was when someone last dragged it in.

  Measured on 2026-08-23: 25 embedded figures differed from the output they
  declare, one of them by seven commits — the fit diagnostic whose panel (b) was
  redrawn that afternoon after Martin asked what the bar straddling zero meant.
  The report was describing the corrected figure and displaying the broken one.

HOW AN ENTRY IS IDENTIFIED — BY CONTENT, NOT POSITION

  `Pictures/10000001000010E400000C9FC2572737.png` says nothing about which
  figure it is. Pairing images to captions by document order would work until
  the first inline logo or the first figure whose frame sits after its caption.

  So the match is made through git instead. For a declared source that no longer
  matches anything embedded, we walk that file's history and look for the
  revision whose bytes ARE embedded. That revision identifies the entry exactly,
  and as a by-product says how far behind the document had fallen. A source
  whose history contains no embedded version is NOT replaced — it means the
  declaration points somewhere else, and guessing would put the wrong picture
  under a caption.

ASPECT RATIO

  The frame carries svg:width and svg:height in centimetres. Replacing the bytes
  under a frame whose proportions no longer fit stretches the image, which is
  worse than a stale figure because it looks deliberate. Where the new image's
  aspect differs by more than half a percent, the height is recomputed from the
  kept width.

Usage:
    python3 tools/reembed_figures.py --dry-run
    python3 tools/reembed_figures.py --apply
    python3 tools/reembed_figures.py --apply --only report9
    python3 tools/reembed_figures.py --dry-run --skip 20_driver_change_2005_2025_20yr.png
"""
from __future__ import annotations

__version__ = "1.3.0"  # Hollingham (2026) — 2026-12-30 (D-397). The dry run also lists every embedded picture that is no
#   current output (line UNMATCHED). A caption that names its source as a pattern (07_coeff_01–04_*.png) or carries a typed
#   letter (Figure 1.12b) is never declared, so its picture was never compared: report9's coefficient atlas showed maps drawn
#   before the balance-level model. Information only; what is replaced is unchanged.
# "1.2.2"  # Hollingham (2026) — 2026-12-24 (Daily Integrity Check, HANDOVER_NOTE 2026-12-23/24: "2
#   check(s) could not answer", unidentified). history_ids() resolves each revision with git rev-parse, so walking a
#   figure's history reads trees and never fetches a blob: in a --filter=blob:none clone the dry run took 132 s cold (past
#   task_lint's 120 s, T-228 and T-229 both) and 3 s warm. Verdicts unchanged.
# "1.2.1"  # Hollingham (2026) — 2026-11-24. A figure whose embedded revision
#   history no longer holds is identified by exact pixel size when that is unambiguous (report10 Figs 82-85).
# "1.2.0"  # 2026-09-25 (Claude, 25c). The aspect fix matched frames sized in
#   centimetres only; report9/report10 frames are in inches, so every re-embed whose aspect
#   changed there kept the old height and stretched the picture (28 frames found
#   distorted, 3.6-258 %). Any svg unit is now read and written back in its own unit.
# 1.1.0  2026-09-07 caption-derived sources (retires figure_table_sources).

import argparse
import hashlib
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from repoint_refs import ODTS                                    # noqa: E402
import figure_map as fm                                          # noqa: E402

REPO = Path(__file__).resolve().parents[1]
HISTORY_DEPTH = 25


def git(*args) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=REPO, capture_output=True,
                          env={"GIT_OPTIONAL_LOCKS": "0", "PATH": "/usr/bin:/bin",
                               "HOME": "/tmp"})


def blob_id(data: bytes) -> str:
    """git's object id for these bytes, so embedded images can be compared
    against history without checking anything out."""
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def dimensions(data: bytes) -> tuple[int, int] | None:
    try:
        from PIL import Image
        import io
        with Image.open(io.BytesIO(data)) as im:
            return im.size
    except Exception:
        return None


def outputs_index() -> dict[str, Path]:
    idx: dict[str, Path] = {}
    for p in (REPO / "outputs").rglob("*"):
        if p.suffix.lower() in (".png", ".jpg", ".jpeg") and p.is_file():
            idx.setdefault(p.name, p)
    return idx


def fig_sources_by_doc() -> dict[str, list[tuple[str, str]]]:
    """document name -> [(global figure number, source basename)].

    Source is each figure's caption Source: marker (figure_map.caption_source);
    figure_table_sources.csv is no longer consulted for figures.
    """
    out: dict[str, list[tuple[str, str]]] = {}
    for r in fm.build():
        src = (r.get("source") or "").strip()
        if not src:
            continue
        out.setdefault(r["document"], []).append(
            (str(r["number"]), src.rsplit("/", 1)[-1]))
    return out


def history_ids(path: Path) -> list[tuple[str, str]]:
    """[(blob id, short rev)] newest first, for one tracked file."""
    rel = str(path.relative_to(REPO))
    revs = git("log", f"-{HISTORY_DEPTH}", "--format=%H", "--", rel
               ).stdout.decode().split()
    if not revs:
        return []
    # 1.2.2: resolve <rev>:<path> to its blob id with `git rev-parse`, which reads only the TREES. `cat-file
    # --batch-check` (with any format, git 2.43) looks the object up, and in a partial clone - cloud_setup.sh clones
    # --filter=blob:none - that fetched every historical revision of every stale PNG from GitHub one request at a
    # time: 132 s cold against 3 s warm, measured 2026-12-24, past task_lint's 120 s, so T-228/T-229 "could not
    # answer" on each fresh container's first check_all and read clean minutes later. rev-parse made 0 fetches
    # where cat-file made 8 for the same 9 revisions. The ids are compared with blob_id() of the embedded bytes,
    # so the blob's content is never needed. One call for all revisions; if any revision lacks the path (a
    # deletion commit), rev-parse stops, so each is then asked on its own and the absent ones are dropped.
    specs = [f"{r}:{rel}" for r in revs]
    p = git("rev-parse", *specs)
    if p.returncode == 0:
        ids = p.stdout.decode().split()
    else:
        ids = [git("rev-parse", "--verify", "-q", s).stdout.decode().strip() for s in specs]
    pairs = []
    for rev, oid in zip(revs, ids):
        if re.fullmatch(r"[0-9a-f]{40}", oid):
            pairs.append((oid, rev[:7]))
    return pairs


def plan_for(odt: Path, srcidx, figsrc, skip) -> tuple[list, list]:
    z = zipfile.ZipFile(odt)
    embedded = {}
    for i in z.infolist():
        if i.filename.startswith("Pictures/"):
            data = z.read(i.filename)
            embedded[blob_id(data)] = (i.filename, data)

    jobs, problems, unresolved = [], [], []
    for num, base in figsrc.get(odt.name, []):
        if base in skip:
            continue
        cur = srcidx.get(base)
        if cur is None:
            continue
        new = cur.read_bytes()
        if blob_id(new) in embedded:
            continue                                   # already current
        hit = None
        for i, (bid, rev) in enumerate(history_ids(cur)):
            if bid in embedded:
                hit = (i, rev, *embedded[bid])
                break
        if hit is None:
            unresolved.append((num, base, new))
            continue
        behind, rev, entry, old = hit
        od, nd = dimensions(old), dimensions(new)
        jobs.append({"fig": num, "src": base, "entry": entry, "new": new,
                     "behind": behind, "rev": rev, "old_dim": od, "new_dim": nd})
    # 2026-11-24: when history no longer holds the embedded revision (slim_history strips superseded binaries,
    # D-257), identify the picture by its exact pixel size - but only where that is unambiguous: one unclaimed
    # embedded picture of that size, and no other unresolved declaration of the same size. Measured that day on
    # report10's Figures 82-85: each declared output had exactly the size of one embedded picture, whose bytes
    # were in no surviving revision. Reported as identified BY SIZE, a weaker witness than history.
    claimed = {j["entry"] for j in jobs}
    for num, base in figsrc.get(odt.name, []):
        cur = srcidx.get(base)
        if cur is not None and blob_id(cur.read_bytes()) in embedded:
            claimed.add(embedded[blob_id(cur.read_bytes())][0])
    free = {fn: data for fn, data in embedded.values() if fn not in claimed}
    want = [dimensions(n) for _num, _b, n in unresolved]
    for num, base, new in unresolved:
        nd = dimensions(new)
        same = [(fn, d) for fn, d in free.items() if nd and dimensions(d) == nd]
        if nd and len(same) == 1 and want.count(nd) == 1:
            fn, old = same[0]
            jobs.append({"fig": num, "src": base, "entry": fn, "new": new, "behind": "?",
                         "rev": "by-size", "old_dim": nd, "new_dim": nd})
            free.pop(fn)
            continue
        problems.append((num, base,
                         "no version in this file's history is embedded, and its pixel size does not single "
                         "out one embedded picture — the declaration may name the wrong output"))
    return jobs, problems


def unmatched(odt: Path, current: set, claimed: set) -> list:
    """1.3.0: (picture, start of the text after it) for each embedded raster picture that is no current output."""
    z = zipfile.ZipFile(odt)
    xml = z.read("content.xml").decode("utf-8")
    out = []
    for m in re.finditer(r'xlink:href="(Pictures/[^"]+\.(?:png|jpe?g))"', xml):
        if m[1] in claimed or m[1] not in z.namelist() or blob_id(z.read(m[1])) in current:
            continue
        t = re.sub(r"\s+", " ", re.sub("<[^>]+>", "", xml[m.end():m.end() + 6000]))
        i = t.find("Figure")
        out.append((m[1], t[i:i + 70] if i >= 0 else ""))
    return out


ASPECT_TOL = 0.005


def rewrite(odt: Path, jobs: list) -> None:
    zin = zipfile.ZipFile(odt)
    xml = zin.read("content.xml").decode("utf-8")
    resized = []
    for j in jobs:
        od, nd = j["old_dim"], j["new_dim"]
        if not od or not nd:
            continue
        if abs((nd[0] / nd[1]) - (od[0] / od[1])) / (od[0] / od[1]) <= ASPECT_TOL:
            continue
        # the frame that carries this entry, and its stated box
        pat = re.compile(
            r'(<draw:frame\b[^>]*?svg:width="([\d.]+)(cm|in|mm|pt)"[^>]*?'
            r'svg:height="([\d.]+)(cm|in|mm|pt)"'
            r'[^>]*>\s*<draw:image\b[^>]*?xlink:href="' + re.escape(j["entry"]) + r'")',
            re.S)
        m = pat.search(xml)
        if not m:
            continue
        w, unit = float(m.group(2)), m.group(3)
        new_h = round(w * nd[1] / nd[0], 4)
        seg = m.group(1).replace(f'svg:height="{m.group(4)}{m.group(5)}"',
                                 f'svg:height="{new_h}{unit}"', 1)
        xml = xml[:m.start(1)] + seg + xml[m.end(1):]
        resized.append((j["fig"], f"{m.group(4)}{m.group(5)}", f"{new_h}{unit}"))
    for f, o, n in resized:
        print(f"      frame resized for Figure {f}: {o} -> {n} tall (aspect changed)")

    replace = {j["entry"]: j["new"] for j in jobs}
    tmp = Path(tempfile.mkdtemp()) / odt.name
    with zipfile.ZipFile(tmp, "w") as zout:
        if "mimetype" in zin.namelist():
            zout.writestr(zipfile.ZipInfo("mimetype"), zin.read("mimetype"),
                          compress_type=zipfile.ZIP_STORED)
        for info in zin.infolist():
            if info.filename == "mimetype":
                continue
            if info.filename == "content.xml":
                data = xml.encode("utf-8")
            else:
                data = replace.get(info.filename) or zin.read(info.filename)
            ni = zipfile.ZipInfo(info.filename, date_time=info.date_time)
            # Preserve each entry's ORIGINAL compression. Storing the images
            # uncompressed instead would be five times faster and cost about 1%
            # in size, since PNG and JPEG are already compressed — but this tool
            # is here to change 24 pictures, not the storage of all 73, and a
            # document should come out of an edit looking like it went in.
            ni.compress_type = info.compress_type
            zout.writestr(ni, data)
    with zipfile.ZipFile(tmp) as zo:
        assert zo.namelist()[0] == "mimetype"
        assert zo.getinfo("mimetype").compress_type == zipfile.ZIP_STORED
        assert len(zo.namelist()) == len(zin.namelist())
    import odt_edit                                   # 2026-11-24 (R47): journal the write like every odt_edit write
    _jb = odt_edit._md5_of(odt)
    shutil.copyfile(tmp, odt)
    odt_edit._journal(odt, _jb)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--only", default=None)
    ap.add_argument("--skip", nargs="*", default=[],
                    help="source filenames to leave alone")
    args = ap.parse_args()
    if not (args.apply or args.dry_run):
        ap.error("choose --dry-run or --apply")

    srcidx, figsrc, skip = outputs_index(), fig_sources_by_doc(), set(args.skip)
    total = 0
    current = {blob_id(p.read_bytes()) for p in srcidx.values()} if args.dry_run else set()
    for name, rel in ODTS.items():
        if args.only and args.only.lower() not in name.lower():
            continue
        odt = REPO / rel
        if odt.suffix not in (".odt", ".odm") or not odt.exists():
            continue
        jobs, problems = plan_for(odt, srcidx, figsrc, skip)
        odd = unmatched(odt, current, {j["entry"] for j in jobs}) if args.dry_run and name.startswith("report") else []
        if not jobs and not problems and not odd:
            continue
        print(f"\n  {odt.name}")
        for pic, cap in odd:
            print(f"      UNMATCHED {pic[9:29]}…  no current output has these bytes: {cap}")
        for j in sorted(jobs, key=lambda d: int(d["fig"]) if str(d["fig"]).isdigit() else 999):
            dim = ""
            if j["old_dim"] and j["new_dim"] and j["old_dim"] != j["new_dim"]:
                dim = f"   {j['old_dim'][0]}x{j['old_dim'][1]} -> {j['new_dim'][0]}x{j['new_dim'][1]}"
            how = ("identified BY PIXEL SIZE - its embedded revision is no longer in history"
                   if j["rev"] == "by-size" else f"{j['behind']} rev(s) behind ({j['rev']})")
            print(f"      Figure {str(j['fig']):<4} {j['src']:<44} {how}{dim}")
        for num, base, why in problems:
            print(f"      SKIPPED Figure {num:<4} {base:<44} {why}")
        total += len(jobs)
        if args.apply and jobs:
            rewrite(odt, jobs)
            print(f"      wrote {odt.name} ({len(jobs)} figure(s) replaced)")

    print(f"\n  {total} figure(s) "
          + ("replaced" if args.apply else "would be replaced — dry run"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
