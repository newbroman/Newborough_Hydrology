#!/usr/bin/env python3
"""
build_number_ledger.py — RETIRED 2026-12-08 (T-82). Its gate is part of build_value_ledger.py.

WHY RETIRED

  It concatenated every `outputs/**/*report_numbers*.csv` into the gitignored `outputs/number_ledger.csv`
  and, with --check, failed on a COLLISION: one (Parameter, Well, Era) key emitted with materially
  different values by two files. Nothing read the CSV; the collision test was what gated.

  T-82 (spec working/updates/NRG_spec_T82_ledger_consolidation_2026-10-06.md, signed off by Martin
  2026-10-06; built 2026-12-08 on his "T82, that's the important one") moved that test, verbatim, into
  tools/build_value_ledger.py 1.4.0 (key_collisions()). VALUE_LEDGER.md carries it as "Keys and
  collisions" and `build_value_ledger --check` fails on a collision as this did. Witness on the day:
  9,364 distinct keys from both tools, 0 collisions; a planted collision failed the new gate.

WHAT THIS DOES NOW

    --check   fails if notes/ledgers/NUMBER_LEDGER.md has come back (2.1.0: the hand file is retired too,
              Martin's answer D 2026-12-08 - its notes held numbers no script verified); passes while VALUE_LEDGER.md carries the "Keys and collisions" section (the gate's new home);
              the collision test itself runs in build_value_ledger --check.
    (no flag) refuses: there is nothing to build.

Usage:
    python3 tools/build_number_ledger.py --check
"""
from __future__ import annotations

import argparse
import pathlib
import sys

__version__ = "2.1.0"  # 2026-12-08 (T-82, Martin answer D): --check also fails if NUMBER_LEDGER.md comes back. Was "2.0.0"  # Hollingham (2026) — 2026-12-08 (T-82): retired; its gate moved to build_value_ledger 1.4.0. Was "1.1.1" (2026-09-21).

REPO = pathlib.Path(__file__).resolve().parents[1]
VALUE_LEDGER = REPO / "notes" / "ledgers" / "VALUE_LEDGER.md"
HEAD = "## Keys and collisions"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    if not a.check:
        print("  number_ledger: REFUSED - retired 2026-12-08 (T-82); the collision gate is "
              "python3 tools/build_value_ledger.py --check")
        return 1
    old = REPO / "notes" / "ledgers" / "NUMBER_LEDGER.md"
    if old.exists():   # 2.1.0: the hand file itself is retired (Martin, card answer D, 2026-12-08)
        print(f"  number_ledger: FAIL - {old.relative_to(REPO)} has come back; it is retired (T-82): "
              "volatility is derived in build_value_ledger, the lookup reads tools/number_fields.csv")
        return 1
    if not VALUE_LEDGER.exists() or HEAD not in VALUE_LEDGER.read_text(encoding="utf-8"):
        print(f"  number_ledger: FAIL - {VALUE_LEDGER.relative_to(REPO)} has no '{HEAD}' section; "
              "regenerate with python3 tools/build_value_ledger.py --write")
        return 1
    print("  number_ledger: OK - retired (T-82); the collision gate runs in build_value_ledger --check")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
