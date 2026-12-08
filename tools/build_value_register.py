#!/usr/bin/env python3
"""
build_value_register.py — RETIRED 2026-12-08 (T-82). VALUE_REGISTER is a section of PROVENANCE_LEDGER.

WHY RETIRED

  The register keyed cited VALUES and SYMBOLS by output file; PROVENANCE_LEDGER keys EXHIBITS by output
  file. Two ledgers answering one question ("this script's output changed - what has to be re-read?") were
  folded into one (spec working/updates/NRG_spec_T82_ledger_consolidation_2026-10-06.md, signed off by
  Martin 2026-10-06; built 2026-12-08 on his "T82, that's the important one").

  The code that built it moved verbatim into tools/build_provenance_ledger.py 1.3.0 (value_sections()),
  which writes the same rows under "## Cited values and symbols, by output file" and gates them in its own
  --check. Witness on the day: 4,561 table rows, identical, and the same counts line (201 output files,
  4,509 cited quantities, 52 symbol senses).

WHAT THIS DOES NOW

  Like build_table_ledger.py after TABLE_LEDGER's retirement, it only asserts the retirement:
    --check   passes while notes/ledgers/VALUE_REGISTER.md is ABSENT and PROVENANCE_LEDGER.md carries the
              section; fails if the old file has come back or the section has gone.
    (no flag) refuses: there is nothing to build.

Usage:
    python3 tools/build_value_register.py --check
"""
from __future__ import annotations

__version__ = "2.0.0"  # Hollingham (2026) — 2026-12-08 (T-82): retired; asserts the retirement. Was "1.0.0" (2026-09-19).

import argparse
import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
OLD = REPO / "notes/ledgers/VALUE_REGISTER.md"
LEDGER = REPO / "notes/ledgers/PROVENANCE_LEDGER.md"
HEAD = "## Cited values and symbols, by output file"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    if not args.check:
        print("build_value_register: REFUSED - retired 2026-12-08 (T-82); "
              "run python3 tools/build_provenance_ledger.py, which writes these rows")
        return 1
    faults = []
    if OLD.exists():
        faults.append(f"{OLD.relative_to(REPO)} has come back; it is retired (T-82) - its rows are in PROVENANCE_LEDGER.md")
    if not LEDGER.exists() or HEAD not in LEDGER.read_text(encoding="utf-8"):
        faults.append(f"{LEDGER.relative_to(REPO)} has no '{HEAD}' section")
    if faults:
        for f in faults:
            print(f"build_value_register: FAIL - {f}")
        return 1
    print("build_value_register: OK - retired (T-82); its rows are a section of PROVENANCE_LEDGER.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
