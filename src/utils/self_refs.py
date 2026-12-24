"""self_refs.py — how the web tools cite Martin Hollingham's own works (D-384, web-tools note; card 11).

Martin, 2026-12-24: "web tools should cite the papers, and should say unpublished until the refs are published".
The tools (the forecaster, the scenario viewer, the seasonal-extremes scatter and the chatbot) cite the five papers,
in series order M, U, 1, C, 2 (D-384), each marked "Unpublished". They cite the technical report only for the parts
no paper carries (card 11: the summer-minimum transfer function, the P_flood equations, the achievability classes,
the ecohydrology indices block and the wet-area model). No paper cites the tools.

ONE PLACE TO CHANGE
  The title of each work and its publication status are read from tools/self_citations.csv: `title` and
  `publication`. `publication` reads "Unpublished" until the work is published; then it becomes the journal citation
  (e.g. "Journal of Hydrology: Regional Studies 58, 102345. https://doi.org/..."), and every tool picks it up on its
  next build. The year comes from src/utils/publication.py (D-341), the module the documents' year fields read.
  index.html and the two web-tools manuals are written by hand and carry the same text; they change by hand.

WHAT THE TOOLS PRINT
  reference(work)       "Hollingham, M. (2026) <title>. Unpublished."
  cite_html(work)       "Hollingham (2026) <em>One model for a dune water table</em>, unpublished" — the short title
                        (the title up to its first colon, " from " or " at ") stands in for the letter, because the
                        tools never print the a–g letters (those letter the papers' own reference lists).
  references_html(ws)   one <li> per work, in series order.
  fill(text)            a template's tokens: <!--__CITE:Paper M__-->, <!--__SELF_REFERENCES:Paper M,Paper U__-->,
                        <!--__EXTERNAL_REFERENCES:Freeman2008,Komatsu2011__--> (other authors, EXTERNAL below).

Only Scripts 11b, 14 and 19 and tools/build_chat_corpus.py import this module, so a change here re-runs those three
steps (tools/code_signature.py hashes the utils modules each script imports), which is what a change of reference
text needs.
"""
from __future__ import annotations

import csv
import html
import re
from pathlib import Path

from utils import publication

__version__ = "1.0.0"  # Hollingham (2026) — 2026-12-24. New (D-384 web-tools note, card 11; draft
#   working/updates/drafts/D384_citation_fixes_draft_2026-12-24.md Part 9).

REGISTER = Path(__file__).resolve().parents[2] / "tools" / "self_citations.csv"

# D-384 (1): the order of the series. The technical report follows, cited only where card 11 allows.
SERIES = ("Paper M", "Paper U", "Paper 1", "Paper C", "Paper 2")
REPORT = "Technical report"

_YEAR = {"Paper 1": publication.PUB_YEAR_PAPER1, "Paper 2": publication.PUB_YEAR_PAPER2,
         "Paper M": publication.PUB_YEAR_PAPERM, "Paper C": publication.PUB_YEAR_PAPERC,
         "Paper U": publication.PUB_YEAR_PAPERU, REPORT: publication.PUB_YEAR_REPORT,
         "Web tools": publication.PUB_YEAR_VIEWER}
_SHORT_CUT = re.compile(r":| from | at ")


def works() -> dict[str, dict]:
    """work name -> {label, title, short, year, publication} from tools/self_citations.csv."""
    out = {}
    with REGISTER.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            work = row["work"].strip()
            title = row["title"].strip()
            pub = (row.get("publication") or "").strip()
            if not pub:
                raise ValueError(f"{REGISTER.name}: {work} has no publication status "
                                 f"(write Unpublished, or the journal citation)")
            out[work] = {"label": row["label"].strip(), "title": title,
                         "short": _SHORT_CUT.split(title, maxsplit=1)[0].strip(),
                         "year": _YEAR[work], "publication": pub}
    missing = [w for w in SERIES + (REPORT,) if w not in out]
    if missing:
        raise ValueError(f"{REGISTER.name} lacks {', '.join(missing)}")
    return out


def is_published(work: str) -> bool:
    return works()[work]["publication"].rstrip(".").strip().lower() != "unpublished"


def _end(s: str) -> str:
    return s if s.endswith((".", "?", "!")) else s + "."


def reference(work: str) -> str:
    """The reference-list entry, plain text."""
    w = works()[work]
    return f"Hollingham, M. ({w['year']}) {_end(w['title'])} {_end(w['publication'])}"


def reference_html(work: str) -> str:
    w = works()[work]
    return (f"Hollingham, M. ({w['year']}) <em>{html.escape(_end(w['title']))}</em> "
            f"{html.escape(_end(w['publication']))}")


def cite_html(work: str) -> str:
    """An in-text citation: author, year, short title and, until it is published, 'unpublished'."""
    w = works()[work]
    tail = "" if is_published(work) else ", unpublished"
    return f"Hollingham ({w['year']}) <em>{html.escape(w['short'])}</em>{tail}"


def references_html(which: tuple[str, ...] | list[str]) -> str:
    """<li> entries for the works named, in series order (the report last)."""
    order = SERIES + (REPORT,)
    unknown = [w for w in which if w not in order]
    if unknown:
        raise ValueError(f"not a work the tools cite: {unknown}")
    return "\n".join(f"<li>{reference_html(w)}</li>" for w in order if w in which)


# Other authors' works the tools name, as the papers' reference lists give them (Paper C's form where it is fuller).
EXTERNAL = {
    "Betson2002": "Betson, M., Robins, N.S. and Hulme, P.J. (2002) Hydrogeology of the Newborough Warren dune system, "
                  "Anglesey. British Geological Survey / Environment Agency.",
    "Curreli2013": "Curreli, A., Wallace, H., Freeman, C., Hollingham, M., Stratford, C., Johnson, H. and Jones, L. "
                   "(2013) Eco-hydrological requirements of dune slack vegetation and the implications of climate "
                   "change. Science of the Total Environment 443, 910–919. https://doi.org/10.1016/j.scitotenv.2012.11.035",
    "Freeman2008": "Freeman, S. (2008) The hydrological impact of Corsican pine plantation on the dune system at "
                   "Newborough Warren, Anglesey. BSc (Hons) dissertation, University of Wales, Bangor.",
    "Gebhardt2014": "Gebhardt, T., Häberle, K.-H., Matyssek, R., Schulz, C. and Ammer, C. (2014) The more, the better? "
                    "Water relations of Norway spruce stands after progressive thinning. Agricultural and Forest "
                    "Meteorology 197, 235–243. https://doi.org/10.1016/j.agrformet.2014.05.013",
    "Komatsu2011": "Komatsu, H., Kume, T. and Otsuki, K. (2011) Increasing annual runoff — broadleaf versus coniferous "
                   "forests: a meta-analytical review. Hydrological Processes.",
    "vanWillegen2025": "van Willegen, L., Wallace, H., Curreli, A., Dwyer, C., Ratcliffe, J., Jones, D.L., Williams, G., "
                       "Hollingham, M. and Jones, L. (2025) Five-year carry-over effects in dune slack vegetation "
                       "response to hydrology. Ecological Indicators 170, 113016. "
                       "https://doi.org/10.1016/j.ecolind.2024.113016",
}


def external_html(keys) -> str:
    """<li> entries for other authors' works, in the order given."""
    return "\n".join(f"<li>{html.escape(EXTERNAL[k])}</li>" for k in keys)


_TOKEN = re.compile(r"<!--__(CITE|SELF_REFERENCES|EXTERNAL_REFERENCES):([^_][^>]*?)__-->")


def fill(text: str) -> str:
    """Fill a template's tokens: <!--__CITE:Paper M__--> becomes cite_html("Paper M"), and
    <!--__SELF_REFERENCES:Paper M,Paper U__--> the <li> entries for those works, and
    <!--__EXTERNAL_REFERENCES:Freeman2008__--> those of other authors' works (EXTERNAL). An unknown name is an error."""
    def sub(m: re.Match) -> str:
        names = [n.strip() for n in m.group(2).split(",")]
        if m.group(1) == "CITE":
            if len(names) != 1 or names[0] not in SERIES + (REPORT,):
                raise ValueError(f"bad citation token {m.group(0)}")
            return cite_html(names[0])
        if m.group(1) == "EXTERNAL_REFERENCES":
            return external_html(names)
        return references_html(names)
    return _TOKEN.sub(sub, text)


if __name__ == "__main__":   # print the block, for a manual or index.html written by hand
    for w in SERIES + (REPORT,):
        print(reference(w))
