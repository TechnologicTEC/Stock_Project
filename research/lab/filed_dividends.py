"""
A dividend Alpaca lists at an amount different from the filing takes the
FILED amount (the owner, 12 Dec 2026; registry phase-1.yaml,
decisions_added_12_dec_2026).

HIS RULE. "where Alpaca lists a dividend at an amount different from the
filing, and the filing is cited, the filed amount is used. MAC's 21 April
2020: $0.50."

HOW IT WAS FOUND. Macerich, 21 April 2020: its quarterly report
(0000912242-20-000007) gives one dividend of $0.50 a share, at most $0.10 of
it in cash. Alpaca's list holds two rows that day, 1.40 and 0.50, and the
fully adjusted series takes out each in turn at the close of 6.26: a step of
1.39957, where one dividend of 0.50 is 1.086806. The series is too high
across the day by 28.78% (results/dividends_at_the_filed_amount_check.json).

THE WORDS.
  THE STEP        what the series takes out on the day, measured in the
                  files (research.lab.prices.series_step)
  AS FILED        ONE dividend of the filed amount at the name's own close as
                  traded the day before (research.lab.double_dividends.once)
  THE FIX         the fully adjusted closes before the ex-day are multiplied
                  by THE STEP over AS FILED (`multiplier`): what Alpaca took
                  out is put back and one dividend of the filed amount is
                  taken out. The split-adjusted closes carry no dividend and
                  are never touched.

THE TABLE (research/workstreams/phase-1/dividends_at_the_filed_amount.csv)
holds one row a key and ex-day: key, symbol, ex_day, listed_rate (what the
list's rows add up to that day), filed_rate, the_series_step, accession and
says (the filing and its sentence), why. A ROW WHOSE FILING IS NOT CITED IS
AN ERROR: the rule is for a filing that is cited, and for nothing else.

THE LAB'S LIST OF DIVIDEND EVENTS still holds what Alpaca gives for such a
day: a known limit (nothing the harness reads uses that list).

Pure functions on rates and price LEVELS: nothing here computes a return.
"""
from __future__ import annotations

import csv
from datetime import date

from research.lab import double_dividends

SAME_RATE = 1e-9


def multiplier(close_before: float, filed_rate: float, *, the_step: float) -> float:
    """What the fully adjusted closes BEFORE the ex-day are multiplied by so that the series carries ONE dividend
    of the filed amount: the step the file carries on the day, over one dividend of `filed_rate` at the name's own
    close as traded the day before. A filed amount of nothing, or at or above the close, is an error."""
    if not the_step > 0:
        raise ValueError(f"the step the series carries must be above zero, not {the_step}")
    return the_step / double_dividends.once(close_before, filed_rate)


def read_table(path) -> dict[str, list[dict]]:
    """{key: [{"symbol", "day", "listed_rate", "filed_rate", "the_series_step", "accession", "says", "why"}]}, each
    key's days oldest first, from THE TABLE of dividends that take their filed amount.

    An error: a day twice for one key; a row with no accession or no sentence (the filing is not cited); a filed
    amount that is not above zero, or is the listed one; a row with no step, or a step that is not above zero."""
    out: dict[str, list[dict]] = {}
    with open(path, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            key, day = row["key"], date.fromisoformat(row["ex_day"])
            where = f"{key} {day}"
            if any(one["day"] == day for one in out.get(key, [])):
                raise ValueError(f"{where}: the day is in the table of dividends at the filed amount twice")
            if not (row["accession"] or "").strip() or not (row["says"] or "").strip():
                raise ValueError(f"{where}: the filing is not cited (a row needs its accession and its sentence)")
            listed, filed = float(row["listed_rate"]), float(row["filed_rate"])
            if not filed > 0 or abs(listed - filed) <= SAME_RATE:
                raise ValueError(f"{where}: the filed amount ({filed}) must be above zero and differ from the listed one ({listed})")
            if not (row["the_series_step"] or "").strip() or not float(row["the_series_step"]) > 0:
                raise ValueError(f"{where}: a row needs the step the series carries, above zero; it has {row['the_series_step']!r}")
            out.setdefault(key, []).append({"symbol": row["symbol"], "day": day, "listed_rate": listed, "filed_rate": filed,
                                            "the_series_step": float(row["the_series_step"]), "accession": row["accession"].strip(),
                                            "says": row["says"], "why": row["why"]})
    return {key: sorted(rows, key=lambda one: one["day"]) for key, rows in out.items()}
