"""
THE DIFFERENCES BETWEEN TWO READINGS THAT WERE READ AND LET THROUGH, one by one, for checks 1 and 7 of the filed figures (filed_check_two_ways.py and
filed_second_compare.py). Neither reading is changed to agree and no rule is loosened: a row of filed_differences_read.csv names one figure of one set of
filings, on its as-of days, with BOTH values as they stood when it was read. If either value moves, the row no longer covers it and the check fails again.
"""
from __future__ import annotations

import csv
from datetime import date
from pathlib import Path

PATH = Path(__file__).resolve().parent / "filed_differences_read.csv"
FIGURE, BEFORE, ZERO = "the figure", "the year before", "may be zero"
MOST = 10                                                  # member months that all of them together may touch, check 6's one case with them (the owner, 24 Dec 2026)


WORDS = {"blank": None, "True": True, "False": False}


def _value(word: str):
    return WORDS[word] if word in WORDS else float(word)


def read(path: Path = PATH) -> list[dict]:
    """The rows of the file, its two values, its two days and its count turned from words."""
    with open(path, encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    for row in rows:
        if not all((field or "").strip() for field in row.values()):
            raise ValueError(f"{row['key']}: a case read names its filing, both values and why the lab's stands")
    return [{**row, "first_as_of": date.fromisoformat(row["first_as_of"]), "last_as_of": date.fromisoformat(row["last_as_of"]), "member_months": int(row["member_months"]),
             "lab": _value(row["lab"]), "other": _value(row["other"])} for row in rows]


def _same(one, other) -> bool:
    if one is None or other is None or isinstance(one, bool) or isinstance(other, bool):
        return one is other
    return abs(one - other) <= 1e-9 * max(1.0, abs(one))


def case_of(cases: list[dict], *, index: str, filings: str, day: date, item: str, what: str, lab, other) -> dict | None:
    """The case that covers a difference, or None. lab, other: the two sides' figure, year before, or whether the blank may be zero."""
    return next((one for one in cases if (one["index"], one["filings"], one["item"], one["what"]) == (index, filings, item, what)
                 and one["first_as_of"] <= day <= one["last_as_of"] and _same(one["lab"], lab) and _same(one["other"], other)), None)


def split(rows: list[dict], cases: list[dict]) -> tuple[list[dict], list[dict]]:
    """(the differences nobody read, those that were, each with why). Each row carries case_of's arguments under `asked`, which is taken out."""
    left, let_through = [], []
    for row in rows:
        plain = {name: value for name, value in row.items() if name != "asked"}
        if case := case_of(cases, **row["asked"]):
            let_through.append({**plain, "read": case["evidence"]})
        else:
            left.append(plain)
    return left, let_through
