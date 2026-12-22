"""
Index membership for the lab.

The replay of a change log is Phase 0's (research.lab0.membership: parse the
public log, canonicalise aliases, undo changes newest first). This module adds
what the lab needs around it:

- alias and extra-row files read from more than one place (Phase 0's, and the
  rows added for the years before the stored windows);
- companies counted, not tickers;
- the registered gate (within 5 of 500 and within 12 of 400; an index is "not
  reliable" when more than a fifth of its months fail: registry WS00-U0 and
  WS00-H2016 gate 1);
- a check for moves between the two indexes that the two logs date differently.

A limit the gate cannot see: a row MISSING from a log, when the row both added
and removed a name, leaves the count exactly right. Three such rows were found
for 2018 only because a later row did not fit. The S&P 400 log has no
independent check (Phase 0, WS00-U0).
"""
from __future__ import annotations

import csv
from datetime import date
from pathlib import Path

from research.lab0.membership import Alias, Change

TARGET = {"sp500": 500, "sp400": 400}
TOLERANCE = {"sp500": 5, "sp400": 12}
MAX_FAILING_SHARE = 0.20

# Second share classes of one company: the index counts companies, the log
# counts tickers. The first five are Phase 0's (membership_stage1.py). TFCF is
# 21st Century Fox's class B share, which the S&P 500 log removes under that
# ticker on 2019-03-20 ("Class B shares changed ticker from FOX to TFCF").
SECOND_CLASSES = frozenset({"GOOG", "FOX", "NWS", "DISCK", "UA", "TFCF"})


def _rows(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as handle:       # FileNotFoundError if it is not there
        return list(csv.DictReader(handle))


def read_aliases(files: list[Path], index: str) -> list[Alias]:
    """The aliases for one index from every file, in file order."""
    return [Alias(ticker=row["ticker"], canonical=row["canonical"],
                  on=date.fromisoformat(row["on"]) if row["on"] else None, side=row["side"] or None)
            for path in files for row in _rows(path) if row["index"] == index]


def read_extra_changes(files: list[Path], index: str) -> list[Change]:
    """Changes the public log does not have, for one index, from every file.
    Each row carries its evidence in the file."""
    return [Change(date.fromisoformat(row["date"]), row["added"] or None, row["added_name"] or None,
                   row["removed"] or None, row["removed_name"] or None, row["reason"])
            for path in files for row in _rows(path) if row["index"] == index]


def company_count(members: set[str]) -> int:
    return len(set(members) - SECOND_CLASSES)


def within_gate(index: str, companies: int) -> bool:
    return abs(companies - TARGET[index]) <= TOLERANCE[index]


def reliable(*, n_failing: int, n_months: int) -> bool:
    """False when more than a fifth of the months fail the gate, or none was checked."""
    return n_months > 0 and n_failing / n_months <= MAX_FAILING_SHARE


def moves_dated_differently(logs: dict[str, list[Change]], grid: list, *, within_days: int = 30) -> list[dict]:
    """Names that moved between the two indexes where the two logs give
    different dates. `months_between` lists the months whose information date
    falls between the two dates: on those the name is in both indexes, or in
    neither. `grid` is calendar.month_grid's output."""
    out = []
    for side_500, side_400, what in (("added", "removed", "up to the S&P 500"),
                                     ("removed", "added", "down to the S&P 400")):
        for a in logs["sp500"]:
            key = getattr(a, side_500)
            if not key:
                continue
            for b in logs["sp400"]:
                if getattr(b, side_400) != key or a.date == b.date or abs((a.date - b.date).days) > within_days:
                    continue
                lo, hi = min(a.date, b.date), max(a.date, b.date)
                # Whichever log removes the name is the one it leaves. Leaving first means in neither.
                leaves, joins = (b.date, a.date) if side_500 == "added" else (a.date, b.date)
                out.append({"key": key, "move": what, "sp500_date": a.date.isoformat(),
                            "sp400_date": b.date.isoformat(), "days_apart": (hi - lo).days,
                            "months_between": [m.label for m in grid if lo <= m.as_of < hi],
                            "on_those_months": "in neither index" if leaves < joins else "in both indexes"})
    return sorted(out, key=lambda row: (row["sp500_date"], row["key"]))
