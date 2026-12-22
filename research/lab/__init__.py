"""
The Factor Lab (Phase 1): the one shared tool every research workstream uses.

Design record: research/lab/ADR-001-factor-lab.md.
Plan and task list: research/plans/phase-1-plan.md.

The Phase 0 library, research/lab0/, is not edited. The lab imports what it
reuses, so every Phase 0 number still rebuilds.

Importing the lab puts one guard in place (research.lab.price_source): in a
research run the engine cannot fetch prices from a source the script has not
named, and never from Yahoo Finance. Nothing of the engine is imported here.
"""
from research.lab import price_source as _price_source

_price_source.install()
