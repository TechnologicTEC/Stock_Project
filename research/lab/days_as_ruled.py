"""
One day of one name's fully adjusted closes put right as ruled (the owner, 26 Dec 2026, rulings Q, S, U, AA and BB on report 02d).

THE KINDS
  once     "the dividend the company paid is taken out once, and nothing else" (ruling S), and a stock dividend's multiplier that Alpaca lists as dollars comes out,
           with the cash dividend of the same day left in (ruling Q). `cash` is what was paid in cash. The day is then the close over (the close before less the cash)
  holder   "the day gets the holder's return: the close plus the dividend, over the close before" (ruling U), and "what the holder has at the close, in new shares and
           cash, over the close before" (ruling AA). What one old share became: `new_shares` at the close, and `cash`

THE FIX. The fully adjusted closes before the day are multiplied by `multiplier`: the step the file carries that day is put back, and the ruled one goes in. The
split-adjusted closes carry no dividend and are never touched; nor is a share count.

THE TABLE (research/workstreams/phase_2/days_as_ruled.csv): key, day, kind, new_shares, cash (dollars for one old share; a ratio such as 2.02/1.03119 is read),
the_series_step (what the file carried when the row was made: the door holds the file to it), ruling, rests_on (where the amount is said), why.

Pure functions on price LEVELS: nothing here computes a return.
"""
from __future__ import annotations

import csv
from datetime import date

KINDS = ("once", "holder")


def _number(text: str) -> float:
    top, _, bottom = text.strip().partition("/")
    return float(top) / float(bottom or 1)


def multiplier(row: dict, *, close_before: float, close: float, the_step: float) -> float:
    """What the fully adjusted closes BEFORE the day are multiplied by. the_step is what the file takes out of them now."""
    if row["kind"] == "once":
        if not row["cash"] < close_before:
            raise ValueError(f"a dividend of {row['cash']} on a close of {close_before}")
        return the_step * (close_before - row["cash"]) / close_before
    return the_step * close / (row["new_shares"] * close + row["cash"])


def read_table(path) -> dict[str, list[dict]]:
    """{key: [{"day", "kind", "new_shares", "cash", "the_series_step", "ruling", "rests_on", "why"}]}, each key's days oldest first. An error: a kind this reader does not
    know; a day twice for one key; shares or a step not above zero, or cash below it; new shares in a row of the kind "once"; a row that rests on nothing."""
    out: dict[str, list[dict]] = {}
    with open(path, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            key, day = row["key"], date.fromisoformat(row["day"])
            where = f"{key} {day}"
            one = {"day": day, "kind": row["kind"], "new_shares": _number(row["new_shares"]), "cash": _number(row["cash"]), "the_series_step": float(row["the_series_step"]),
                   "ruling": row["ruling"], "rests_on": row["rests_on"].strip(), "why": row["why"]}
            if one["kind"] not in KINDS:
                raise ValueError(f"{where}: the kind {one['kind']!r} is not one this reader knows ({', '.join(KINDS)})")
            if any(other["day"] == day for other in out.get(key, [])):
                raise ValueError(f"{where}: the day is in the table twice")
            if one["new_shares"] <= 0 or one["the_series_step"] <= 0 or one["cash"] < 0 or (one["kind"] == "once" and one["new_shares"] != 1):
                raise ValueError(f"{where}: the shares, the cash or the step cannot be right")
            if not one["rests_on"] or not one["ruling"].strip():
                raise ValueError(f"{where}: the row names no ruling, or nothing the amount rests on")
            out.setdefault(key, []).append(one)
    return {key: sorted(rows, key=lambda one: one["day"]) for key, rows in out.items()}
