"""
CHECK 4 OF THE FILED FIGURES: NO LOOKAHEAD (the owner, 24 Dec 2026): "on a sample of days, build the figures from only the filings
public by then. They equal the finished table's." The method and the pass rule are this text, committed before the new table is made. NO
RETURN IS READ, NO CALL IS MADE.

THE SAMPLE. In each index one scoring day from each of the nine years 2016 to 2024, drawn by SEED from the 101 months, the two indexes
apart; and on each of those days EVERY set of filings that stands for a member that month.

BUILT AGAIN. A company's facts are cut, before anything is made of them, to those of filings public by the day: the later of the filing
day and SEC's acceptance day in New York, worked out here and not by the table's code. The lab's maker is run on what is left
(research.lab.filed_figures.table_rows), so nothing filed later can have reached it.

COMPARED.
  rows      what was built is held to the finished table's rows for those filings dated on or before the day: the same rows, in the same
            order, every field of every one, the blanks and the marks too. What a feature is handed is worked out from those rows and
            no others (view.table cuts the table at the day)
  handed    to show that, on the first day drawn in each index the 40 items are read through the lab's own view twice, from the finished
            table and from the one built again: every column of every name is the same
A CONTROL FOR EACH: wherever the finished table holds a row dated after the day, the comparison is made once more with one such row dated on
the day, as a table that looked ahead would have it. It must be seen every time.

THE PASS RULE: no row differs, no figure handed differs, every control is seen, and on every day some filings were left out (or the check
tested nothing). A failure is brought to the owner; neither the rule nor the sample is changed for it.

RUN AGAIN that day on the table made after his ruling on a figure below zero: the same rule and the same sample. The run before is _run1.
RUN A THIRD TIME after the decisions on the red team's review: the same rule and sample. The days on which a figure's period was filed again,
and the interest costs, are rows like any other, so they are held too: one dated before its later filing was public would be seen here. The run
before is _run2.
WHAT IT CANNOT SEE, as the review showed: whose filings a month is handed (check 6), and a maker that leaves out SEC's acceptance days, unless a
day drawn falls between a report's filing and its acceptance. None does. A unit test holds that.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.filed_check_no_lookahead
"""
from __future__ import annotations

import random
from collections import defaultdict
from datetime import date
from pathlib import Path

from research.lab import filed_figures as filed
from research.workstreams.phase_2 import filed_check_two_ways as two_ways
from research.workstreams.phase_2 import filed_figures_make as make
from research.workstreams.phase_2 import filings_coverage as cover

RESULT = Path(__file__).resolve().parent / "results" / "filed_check_no_lookahead.json"
SEED = 24122026
FIELDS = [name for name in filed.COLUMNS if name != "filings"]


def drawn(labels: list[str], index: str) -> list[str]:
    """One month from each calendar year, by SEED and the index's name."""
    draw, by_year = random.Random(f"{SEED} {index}"), defaultdict(list)
    for label in sorted(labels):
        by_year[label[:4]].append(label)
    return [draw.choice(by_year[year]) for year in sorted(by_year)]


def public_by(facts: dict, accepted: dict, day: date) -> dict:
    """The facts of the filings that were public by the day, and no other."""
    def there(row: dict) -> bool:
        return row["filed"] <= day.isoformat() and (row.get("accn") not in accepted or accepted[row["accn"]] <= day)

    return {**facts, "facts": {taxonomy: {tag: {**node, "units": {unit: [row for row in rows if there(row)] for unit, rows in node["units"].items()}}
                                          for tag, node in tags.items()} for taxonomy, tags in facts["facts"].items()}}


def _plain(rows) -> list[tuple]:
    return [tuple(None if value != value else value for value in row) for row in rows]


def _not_the_same(one: list[tuple], other: list[tuple]) -> int:
    """How many rows are in one of them and not in the other; 1 at least where they are the same rows in another order."""
    return 0 if one == other else max(1, len(set(one) ^ set(other)))


def compare(facts: dict, accepted: dict, finished, days: list[date], *, keep: bool = False) -> list[dict]:
    """One answer for each day. finished: the table's rows of these filings, in its order."""
    every, out = _plain(finished[FIELDS].itertuples(index=False)), []
    filings = {row["accn"] for tags in facts["facts"].values() for node in tags.values() for rows in node["units"].values() for row in rows}
    for day in days:
        left = public_by(facts, accepted, day)
        built = _plain(tuple(row[name] for name in FIELDS) for row in filed.table_rows(left, accepted))
        table, later = [row for row in every if row[0] <= day], next((row for row in every if row[0] > day), None)
        still = {row["accn"] for tags in left["facts"].values() for node in tags.values() for rows in node["units"].values() for row in rows}
        out.append({"day": day, "rows": len(built), "different": _not_the_same(table, built), "left_out": len(filings - still),
                    "examples": [row for row in table + built if (row in table) != (row in built)][:6] if table != built else [],
                    "spoiled_seen": None if later is None else _not_the_same(table + [(day, *later[1:])], built) > _not_the_same(table, built),
                    **({"built": built} if keep else {})})
    return out


def one_set(job: tuple) -> tuple:
    parts, finished, days, keep = job
    facts, accepted = make.read_parts(parts)
    if facts is None:
        return parts, []
    return parts, compare(facts, accepted, finished, days, keep=keep)


def handed_differ(index: str, label: str, built: dict) -> tuple[int, int]:
    """(names and items compared, how many differ in any column) on one day, read through the lab's view from each table."""
    import pandas as pd

    from research.lab import run_settings
    from research.lab.features import filed as helper

    settings = run_settings.for_index(index)
    tables = settings.lab_tables("filed_figures", "filed_for", "market_caps")
    month = next(month for month in settings.months_in() if month.label == label)
    again = pd.DataFrame([(row[0], name, *row[1:]) for name, rows in built.items() for row in rows], columns=list(filed.COLUMNS))
    again["value"] = again["value"].astype(float)
    views = [settings.panel([month], source=two_ways._NoSplits(), tables={**tables, "filed_figures": frame}).at(month.as_of) for frame in (tables["filed_figures"], again)]
    compared = differ = 0
    for item in filed.ITEMS:
        one, other = (helper.figures(view, item) for view in views)
        same = ((one == other) | (one.isna() & other.isna())).all(axis=1)
        compared, differ = compared + len(one), differ + int((~same).sum())
    return compared, differ


def main() -> None:
    from concurrent.futures import ProcessPoolExecutor

    from research.lab import paths, results, run_settings
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    days_of, found, firsts, handed = {}, defaultdict(list), {}, {}
    for index in make.INDEXES:
        settings = run_settings.for_index(index)
        source, months = settings.source(), {month.label: month for month in settings.months_in()}
        labels = drawn(list(months), index)
        days_of[index], asked = {label: months[label].as_of for label in labels}, defaultdict(set)
        for label in labels:
            for key in settings.members[label]:
                parts = make.parts_for(key, months[label], source)
                if parts:
                    asked[parts].add(months[label].as_of)
        frame = settings.lab_tables("filed_figures")["filed_figures"]
        slices = frame.groupby("filings", observed=True, sort=False).indices
        frame = frame[FIELDS].astype({"item": object, "tag": object, "kind": object})
        first = days_of[index][labels[0]]
        jobs = [(parts, frame.iloc[slices.get(filed.name_of(parts), [])], sorted(days), False) for parts, days in asked.items()]
        keep = [(parts, frame.iloc[slices.get(filed.name_of(parts), [])], [first], True) for parts, days in asked.items() if first in days]
        with ProcessPoolExecutor(make.WORKERS, initializer=cover.start_worker) as pool:
            for parts, got in pool.map(one_set, jobs, chunksize=8):
                found[index] += [{"filings": filed.name_of(parts), **one} for one in got]
            firsts[index] = {filed.name_of(parts): got[0]["built"] for parts, got in pool.map(one_set, keep, chunksize=8) if got}
        handed[index] = handed_differ(index, labels[0], firsts.pop(index))
    rows = [{"index": index, **one} for index in found for one in found[index]]
    by_day = {f"{index} {day}": {"sets of filings": sum(row["index"] == index and row["day"] == day for row in rows),
                                 "rows built": sum(row["rows"] for row in rows if row["index"] == index and row["day"] == day),
                                 "filings left out": sum(row["left_out"] for row in rows if row["index"] == index and row["day"] == day)}
              for index in days_of for day in days_of[index].values()}
    wrong = [row for row in rows if row["different"]]
    controls = [row["spoiled_seen"] for row in rows if row["spoiled_seen"] is not None]
    passes = not wrong and all(controls) and bool(controls) and all(one["filings left out"] for one in by_day.values()) and not any(differ for _, differ in handed.values())
    result = {"what": "the figures built from the filings public by each day of a sample, held to the finished table", "the_method": __doc__, "no_return_read": True,
              "seed": SEED, "passes": passes, "days": by_day, "sets_and_days_compared": len(rows), "rows_compared": sum(row["rows"] for row in rows),
              "sets_and_days_that_differ": len(wrong), "rows_that_differ": sum(row["different"] for row in wrong), "the_differing": wrong[:200],
              "controls_made": len(controls), "controls_seen": sum(controls),
              "handed": {index: {"day": next(iter(days_of[index].values())), "compared": compared, "differ": differ} for index, (compared, differ) in handed.items()}}
    print(results.write_new(RESULT, result, default=str).name, "PASSES" if passes else "DOES NOT PASS")
    print(len(rows), "sets and days;", result["rows_compared"], "rows;", len(wrong), "sets and days differ;", result["rows_that_differ"], "rows; controls", sum(controls), "of", len(controls), "; handed", handed)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
