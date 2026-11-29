"""document_register.py — the numbers the documents quote that no script computes and config does not hold.

Martin, 2026-11-29: "every number should be a field and traceable ... untracked numbers discarded"; on years, "every
year a field". A historical date, a survey's years, a count of the site that no script emits (and that is not a
literature value, which stays traced by its citation) is registered here, once, with where it is documented, and the
documents bind it as a field like any committed value (tools/cite_check.CONSTANT_SOURCES reads this module).

One constant per number: NAME = value  # where it is documented. No pipeline script imports this module, so a change
here re-runs nothing. Entries are added from the reading pass's `register` decisions
(working/updates/numbers_2026-11-29/*/DECISIONS_*.csv), checked before they land.
"""
__version__ = "1.0.0"  # 2026-11-29: first issue, empty; filled from the reading pass.
