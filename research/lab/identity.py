"""
The identity rule as the lab applies it.

THE RULE (registry ws-00.yaml, WS00-H2016, identity_rule; the owner, 3 Dec 2026): a
price series is a company's own only on days when SEC's dated ticker lists
carry that company's number. The lists are copies of SEC's ticker file saved
at the time (research.lab0.identity.load_history, listed_span); the first is
dated 3 January 2021.

WHAT THE OWNER RULED ON 7 DEC 2026, after the rule's count flagged 30 names:
  - "Before January 2021 the change log governs, as registered: no cut." A day
    before the first dated list is never flagged here. No list exists for it.
  - "A change of company number with the same shares ... not a cut. Teach the
    rule the carried-on numbers already ruled, so they are not flagged." Two
    numbers ruled one company's shares are ONE COMPANY for the rule: a day is
    listed if the lists carry either. The pairs are the changes ruled
    "carried on" in carried_on.csv, and the changes a filing shows to be one
    share for one (identity_same_shares.csv: each row cites the filing and the
    sentence). A change ruled "not carried on" is in neither unless a filing
    shows the shares are the same: that ruling is about whose FILINGS carry
    across, which is another question.

A CUT IS NOT MADE HERE. Which bars are a key's own is a row in
series_rulings.csv or price_pieces.csv, with its evidence, and
research.lab.prices applies it. This module says which days the rule flags, so
that a count can show what is left.

Dates only. Nothing here reads a price.
"""
from __future__ import annotations

import csv
from datetime import date
from pathlib import Path

_LISTS = Path(__file__).resolve().parents[1] / "workstreams" / "phase-1"
AFTER, BEFORE, NEVER = "after", "before", "never"


def default_carried_on() -> Path:
    return _LISTS / "carried_on.csv"


def default_same_shares() -> Path:
    return _LISTS / "identity_same_shares.csv"


def read_pairs(carried_on: Path, same_shares: Path) -> list[tuple[str, str]]:
    """[(earlier number, new number)] for every change of company number ruled the same company's shares:
    the rows of carried_on.csv ruled "carried on", and every row of identity_same_shares.csv."""
    pairs = []
    with open(carried_on, encoding="utf-8", newline="") as handle:
        pairs += [(row["earlier_cik"], row["new_cik"]) for row in csv.DictReader(handle) if row["ruling"] == "carried on"]
    with open(same_shares, encoding="utf-8", newline="") as handle:
        pairs += [(row["earlier_cik"], row["new_cik"]) for row in csv.DictReader(handle)]
    return sorted(set(pairs))


def one_company(pairs) -> dict[str, frozenset[str]]:
    """{number: every number ruled one company with it, itself among them}. A chain of rulings (A with B,
    B with C) is one company. A number in no pair is not in the answer."""
    groups: list[set[str]] = []
    for one, other in pairs:
        joined = {one, other}
        rest = []
        for group in groups:
            if group & joined:
                joined |= group
            else:
                rest.append(group)
        groups = rest + [joined]
    return {number: frozenset(group) for group in groups for number in group}


def _inside(span: dict, day: date) -> bool:
    """The day is not earlier than the last copy without the number, and not later than the first copy
    after it that lacks it: "inside those two nothing is known to be wrong" (listed_span)."""
    return not (span["absent_before"] and day < span["absent_before"]) and not (span["absent_after"] and day > span["absent_after"])


def flag(day: date, number: str | None, *, span_of, first_copy: date, together: dict) -> str | None:
    """How the rule flags one traded day of a key whose company number that day is `number`:
    None (not flagged), "after" (the lists had dropped the number), "before" (they did not carry it yet)
    or "never" (no copy carries it).

    span_of      span_of(number) -> research.lab0.identity.listed_span's answer, or None
    first_copy   the date of the first dated list: an earlier day is never flagged
    together     one_company's answer: numbers ruled the same company's shares"""
    if number is None or day < first_copy:
        return None
    for other in together.get(number, (number,)):
        span = span_of(other)
        if span is not None and _inside(span, day):
            return None
    own = span_of(number)
    if own is None:
        return NEVER
    if own["absent_after"] and day > own["absent_after"]:
        return AFTER
    if own["absent_before"] and day < own["absent_before"]:
        return BEFORE
    return NEVER              # its own lists carry it that day, yet it was flagged: cannot happen; never silently "fine"
