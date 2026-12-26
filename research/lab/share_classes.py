"""
The share count of a name with more than one class of share (the owner, 5 Dec
2026; registry phase_1_decisions, share_classes).

Why. A company with several classes reports a cover-page count for each
class, and SEC's company-facts files then hold none, so the share-count rule
gives such a name no count (research/lab/README.md). The per-class counts of
every report were costed and NOT pulled. His ruling instead, for this group
only, every count carrying its source:

  the 73 names    whose classes' counts add up to their own average count
                  (research/workstreams/phase-1/share_class_rulings.csv,
                  "add the classes up"): THE QUARTER'S AVERAGE count. That
                  is us-gaap WeightedAverageNumberOfSharesOutstandingBasic
                  over a period of 75 to 100 days, dated at the period's
                  end, first filed value, the newest public on the day and
                  no more than 280 days old (200 at first; 280 from his
                  answer of about 7:25pm, because an annual report gives no
                  fourth-quarter average). THE AVERAGE ALWAYS WINS for these
                  names: an ordinary count is never used for them. An
                  average of zero is no average.
  Berkshire       the cover-page counts of class A and class B read from
                  each of its reports (research/workstreams/phase-1/
                  berkshire_class_b_terms.csv): class A x 1,500 + class B,
                  because the key BRK-B is priced on the class B share and
                  one class A share converts into 1,500 class B (cited in
                  the rulings table). No more than 200 days old. (At first
                  its average times 1,500; SEC's file holds that average on
                  4 of 132 months.)
  Visa            the company's own as-converted total, read from each of
                  its reports (research/workstreams/phase-1/
                  visa_as_converted.csv): the newest one public on the day,
                  no more than 200 days old. It counts the preferred stock
                  as converted (the owner).
  the other 16    with more than one class: no market cap.

The general fallback to the average stays rejected (87.51% against his 90%).
An average is an average over a quarter, not a count on a day: a workstream
can tell these rows by their source.
"""
from __future__ import annotations

import csv
from datetime import date

from research.lab import market_cap, share_counts

QUARTER_DAYS = (75, 100)
AVERAGE_MAX_AGE_DAYS = 280                    # the owner, 5 Dec 2026: an annual report gives no fourth-quarter average
CLASS_B_FOR_ONE_CLASS_A = 1500
AVERAGE = "quarter's average (more than one class of share)"
BERKSHIRE = "its reports' cover counts: class A x 1,500 + class B"
VISA = "the company's own as-converted total"
NO_MARKET_CAP = "more than one class of share and no ruling gives a count"
SOURCES = (AVERAGE, BERKSHIRE, VISA)

_KINDS = (("add the classes up", "average"), ("by hand: shares in class B terms", "berkshire"),
          ("by hand: class A as converted", "visa"), ("no market cap", "none"))
_NOT_OF_THIS_RULING = "not a class matter"


class Rulings(dict):
    """{key: its ruling from the rows with no day}, and in `dated` the rows with one: {key: [(the day it holds from, the ruling, or None for the
    ordinary count)]}, oldest first. Ask `ruling_on` what holds on a day: a plain look-up by key does not see a dated row."""

    def __init__(self, undated: dict, dated: dict):
        super().__init__(undated)
        self.dated = {key: sorted(rows, key=lambda row: row[0]) for key, rows in dated.items()}


def read_rulings(path) -> Rulings:
    """{key: "average" | "berkshire" | "visa" | "none"} from the rulings table. A row ruled "not a class
    matter" is not of this ruling and is left out. A ruling this reader does not know is an error.

    A row may carry a day in `from_day` (the owner, 25 Dec 2026, ruling D): it holds from that day, and the key's row
    without a day before it. A dated row "not a class matter" gives the ordinary count from its day."""
    out, dated, seen = {}, {}, set()
    with open(path, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            day, kind = row.get("from_day"), None
            if not row["ruling"].startswith(_NOT_OF_THIS_RULING):
                kind = next((kind for words, kind in _KINDS if row["ruling"].startswith(words)), None)
                if kind is None:
                    raise ValueError(f"{row['key']}: the ruling {row['ruling']!r} is not one this reader knows")
            if (row["key"], day or None) in seen:
                raise ValueError(f"{row['key']}: two rows for one day ({day or 'no day'}): which one holds is not said")
            seen.add((row["key"], day or None))
            if day:
                dated.setdefault(row["key"], []).append((date.fromisoformat(day), kind))
            elif kind is not None:
                out[row["key"]] = kind
    return Rulings(out, dated)


def ruling_on(rulings: dict[str, str], key: str, day: date) -> str | None:
    """The ruling that holds for a key on a day; None for a key with an ordinary count that day."""
    held = [kind for since, kind in getattr(rulings, "dated", {}).get(key, ()) if since <= day]
    return held[-1] if held else rulings.get(key)


def read_as_converted(path) -> list[dict]:
    """Visa's as-converted totals as counts, oldest first: [{"on", "filed", "value"}]."""
    with open(path, encoding="utf-8", newline="") as handle:
        rows = [{"on": date.fromisoformat(row["describes"]), "filed": date.fromisoformat(row["filed"]),
                 "value": float(row["as_converted_total"])} for row in csv.DictReader(handle)]
    return sorted(rows, key=lambda row: (row["on"], row["filed"]))


def class_b_terms(cover_counts: list[dict]) -> dict | None:
    """Berkshire's cover-page counts as one count in class B shares: class A x 1,500 + class B
    ({"on", "class_a", "class_b", "value"}). cover_counts is research.lab.xbrl_instance.class_counts of
    one report. None unless the cover gives exactly one count for class A and one for class B, for the
    same day, and nothing else: a cover that reads otherwise is not added up by guess."""
    if len(cover_counts) != 2:
        return None
    by_class = {count["class"]: count for count in cover_counts}
    a, b = by_class.get("CommonClassAMember"), by_class.get("CommonClassBMember")
    if a is None or b is None or a["on"] != b["on"] or a["on"] is None:
        return None
    return {"on": a["on"], "class_a": a["shares"], "class_b": b["shares"],
            "value": a["shares"] * CLASS_B_FOR_ONE_CLASS_A + b["shares"]}


def quarters_average(companyfacts: dict, *, reading: frozenset = share_counts.RULINGS) -> list[dict]:
    """The company's quarter's averages, oldest first: [{"on", "filed", "value", "days"}]. An average of
    zero is no average and is left out (the owner, 5 Dec 2026: "A zero count is no count")."""
    series = share_counts.average_series(companyfacts, "us-gaap", "WeightedAverageNumberOfSharesOutstandingBasic", rulings=reading)
    return [average for average in series if QUARTER_DAYS[0] <= average["days"] <= QUARTER_DAYS[1] and average["value"] > 0]


def read_class_b_terms(path) -> list[dict]:
    """Berkshire's cover-page counts in class B shares as counts, oldest first: [{"on", "filed", "value"}]."""
    with open(path, encoding="utf-8", newline="") as handle:
        rows = [{"on": date.fromisoformat(row["describes"]), "filed": date.fromisoformat(row["filed"]),
                 "value": float(row["class_b_terms"])} for row in csv.DictReader(handle)]
    return sorted(rows, key=lambda row: (row["on"], row["filed"]))


def count_on(key: str, as_of: date, *, rulings: dict[str, str], companyfacts: dict | None, from_reports: dict[str, list[dict]],
             splits: list[tuple[date, float]], reading: frozenset = share_counts.RULINGS) -> dict | None:
    """The share count this ruling gives a key on a day: {"value", "on", "filed", "age_days", "source",
    "split_since_the_count"}, the value scaled for any split since. None for a key with no ruling, one
    ruled no market cap, or where nothing is public and in age on the day.

    companyfacts   the SEC facts of the company the key was that month (for the 73 names' average)
    from_reports   {"visa": read_as_converted's rows, "berkshire": read_class_b_terms's rows}
    splits         the name's splits, [(first day on the new basis, factor)]
    reading        the rulings on how a count is read that hold (research.lab.share_counts.RULINGS: all of them)"""
    kind = ruling_on(rulings, key, as_of)
    if kind in ("visa", "berkshire"):
        series, source, oldest = from_reports.get(kind, []), VISA if kind == "visa" else BERKSHIRE, market_cap.MAX_AGE_DAYS
    elif kind == "average" and companyfacts is not None:
        series, source, oldest = quarters_average(companyfacts, reading=reading), AVERAGE, AVERAGE_MAX_AGE_DAYS
    else:
        return None
    count = share_counts.as_of(series, as_of, oldest)
    if count is None:
        return None
    since = market_cap.split_scaling(count, market_cap.count_before(count, series), splits, as_of)["factor"]
    return {"value": count["value"] * since, "on": count["on"], "filed": count["filed"], "age_days": count["age_days"],
            "source": source, "split_since_the_count": since}
