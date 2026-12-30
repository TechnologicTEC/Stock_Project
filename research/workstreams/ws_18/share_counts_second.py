"""THE SECOND CHECK OF THE CHANGE IN A SHARE COUNT, before WS18-NSI is registered (ruling F13). THE RULE IS THIS TEXT, committed before the draw. The forty values of the first
check (share_counts.py) are all companies that issued shares; this one looks at the other side. NO RETURN IS READ, no IC is worked out and no call is made. It changes no
definition, no line and no size rule, and does not take the place of the first check, whose rulings F9 and F11 stand.

THE VALUE is the first check's, made by its own code: the design's definition, every point of its Section 3. Months: January 2016 to May 2024.

THE DRAW. In each index, the TEN largest values above zero among those the definition leaves standing, ONE FOR EACH COMPANY: its largest. Equal values go by the key, then the
month. Two values are of one company where they have the same key, or where their filings have a company number in common. They do not change afterwards, whatever is found.

HELD TO A FILING, AND RIGHT OR WRONG: the first check's three readings, word for word in share_counts.py and used from there.
    a filing on disk is a document or its own data file, never SEC's facts files;
    a filing's count holds a value's end if it is of a day within 75 days of it;
    a value is right where the filings' change, on one share basis, is within a quarter of the value's own size from the value.
What each filing says is written by hand in share_counts_second_said.csv; the verdict is worked out from it here.

THE REPORTS IT LACKS. For each value drawn, the two reports that first made its two counts public, each named once, less those on disk. They are listed at the draw, before
anything is judged. At most 40 may be pulled; more than 40, or one with no main document in SEC's filing list, stops the work.

WHAT FOLLOWS
    fewer than eight of the ten held, in either index    the check does not count: it is shown, and nothing is registered before a ruling
    more than two wrong, in either index                 it comes back for a ruling, and nothing is registered before it
    otherwise                                            each error is recorded as a known limit, and the work goes on

A CHECK ON THIS SCRIPT. The months are shared among a few workers. The run stops unless the tables, the member months with a value and the different pairs of counts are the
first draw's own, as results/share_counts_draw_<index>.json has them.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.ws_18.share_counts_second draw sp500|sp400
                                                                       python -m research.workstreams.ws_18.share_counts_second lacks
                                                                       python -m research.workstreams.ws_18.share_counts_second outcome
"""
from __future__ import annotations

import csv
import json
from collections import Counter
from types import SimpleNamespace

import pandas as pd

from research.workstreams.ws_18 import share_counts as first

DRAWN, LEAST_HELD, MOST_WRONG, MOST_CALLS, WORKERS = 10, 8, 2, 40, 3
SAID = first.HERE / "share_counts_second_said.csv"
PAIR = ["filings", "item", "period_end", "before_period_end"]


def largest(rows: pd.DataFrame, most: int = DRAWN) -> pd.DataFrame:
    """The largest values above zero, one for each company, with the months its pair of counts stands in."""
    there = rows[rows["value"] > 0]
    there = there.assign(size=there["value"].round(12)).sort_values(["size", "key", "month"], ascending=[False, True, True], kind="mergesort")
    stands = there.groupby(PAIR, sort=False)["month"].agg(months="nunique", first_month="min", last_month="max").reset_index()
    met, taken = set(), []
    for at, key, filings in zip(there.index, there["key"], there["filings"]):
        names = {("key", key), *(("number", number) for number, _ in first.parts_of(filings))}
        if len(taken) < most and not names & met:
            taken.append(at)
            met |= names
    return there.loc[taken].merge(stands, on=PAIR).drop(columns="size").reset_index(drop=True)


def lacked(drawn: list[dict]) -> list[dict]:
    """The reports of the drawn values that are not on disk, each once, in the order they are met."""
    return first.missing([{**row, "verdict": "not checked"} for row in drawn])


def outcome(verdicts: dict) -> dict:
    """What follows, from {index: [the ten verdicts]}."""
    counted = {index: Counter(said) for index, said in verdicts.items()}
    few = [index for index, said in counted.items() if said["right"] + said["wrong"] < LEAST_HELD]
    wrong = [index for index, said in counted.items() if said["wrong"] > MOST_WRONG]
    return {"goes on": not few and not wrong, "fewer than eight held": few, "more than two wrong": wrong}


def shares_of(labels: list, parts: int) -> list[list]:
    """The months in order, shared into `parts` runs."""
    size = -(-len(labels) // parts)
    return [labels[at:at + size] for at in range(0, len(labels), size)]


# --- the runs ---------------------------------------------------------------------------------------------

_KEPT: list = []


def _start() -> None:
    from research.lab import paths, pull
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    _KEPT.append(pull.no_network())
    _KEPT[-1].__enter__()


def some_months(job: tuple) -> pd.DataFrame:
    """The entry's rows in a run of months, by the first check's own code."""
    from research.lab import run_settings

    index, labels, splits = job
    lab = run_settings.for_index(index)
    months = [month for month in lab.months_in() if month.label in set(labels)]
    return first._values_of(SimpleNamespace(panel=lab.panel, months_in=lambda: months), lab.lab_tables(*first.TABLES), splits)


def all_months(index: str, lab) -> tuple[pd.DataFrame, dict]:
    """(every member month's row, every key's splits), held to what the first draw counted."""
    from concurrent.futures import ProcessPoolExecutor

    from research.lab import prices

    labels = [month.label for month in lab.months_in()]
    splits = {key: [(day, float(size)) for day, size in prices.share_splits(key, lab.files)] for key in sorted({key for label in labels for key in lab.members[label]})}
    with ProcessPoolExecutor(WORKERS, initializer=_start) as pool:
        rows = pd.concat(list(pool.map(some_months, [(index, part, splits) for part in shares_of(labels, WORKERS)])), ignore_index=True)
    before = json.loads((first.RESULTS / f"share_counts_draw_{index}.json").read_text(encoding="utf-8"))
    whole = rows[rows["value"].notna()]
    now = {"tables": {name: lab.lab_table(name).about["sha256"] for name in first.TABLES}, "member_months_with_a_value": len(whole),
           "different_pairs_of_counts": int(len(whole.drop_duplicates(PAIR)))}
    if any(before[name] != value for name, value in now.items()):
        raise ValueError(f"{index}: not what the first draw was made from: {now}")
    return rows, splits


def draw(index: str) -> None:
    from research.lab import run_settings, working_copy
    from research.lab.results import write_new

    commit = working_copy.require_clean()
    lab = run_settings.for_index(index)
    rows, splits = all_months(index, lab)
    on_disk, out = first.documents(), []
    for number, row in enumerate(largest(rows).to_dict("records"), start=1):
        between = [[day.isoformat(), size] for day, size in splits[row["key"]] if row["before_period_end"] < day <= row["period_end"]]
        out.append({"number": number, **{name: row[name] for name in ("key", "value", "item", "filings", "before", "now")},
                    **{name: row[name].isoformat() for name in ("before_period_end", "period_end")}, **{name: row[name] for name in ("months", "first_month", "last_month")},
                    "splits_put_in_between": between, **first.traced(row, on_disk)})
    got = {"what_it_is": "the ten largest values above zero of WS18-NSI, one for each company, drawn by the rule in share_counts_second.py; no return is read", "index": index,
           "commit": commit, "tables": {name: lab.lab_table(name).about["sha256"] for name in first.TABLES}, "member_months_with_a_value": int(rows["value"].notna().sum()),
           "member_months_above_zero": int((rows["value"] > 0).sum()), "drawn": out}
    print(index, len(out), "drawn;", len(lacked(out)), "reports not on disk; written to", write_new(first.RESULTS / f"share_counts_second_draw_{index}.json", got).name)


def _drawn(index: str) -> list[dict]:
    return json.loads((first.RESULTS / f"share_counts_second_draw_{index}.json").read_text(encoding="utf-8"))["drawn"]


def lacks() -> None:
    """The reports both draws lack, by name, for the pull."""
    from research.lab.results import write_new

    by_index = {index: lacked(_drawn(index)) for index in first.INDEXES}
    both = first.missing([{**row, "verdict": "not checked"} for index in first.INDEXES for row in _drawn(index)])
    if len(both) > MOST_CALLS or any(not one["main_document"] for one in both):
        raise SystemExit(f"{len(both)} reports lacked, {MOST_CALLS} allowed; with no main document: {[one['accession'] for one in both if not one['main_document']]}. STOP.")
    write_new(first.RESULTS / "share_counts_second_lacks.json", {"what_it_is": "the reports the second check lacks, before anything is judged", "allowed": MOST_CALLS,
                                                                 "lacked": {**{index: len(rows) for index, rows in by_index.items()}, "both_together_each_once": len(both)}, "missing": both})
    print({index: len(rows) for index, rows in by_index.items()}, "both together, each once:", len(both))


def check() -> None:
    """The verdicts on the twenty, from the two draws and share_counts_second_said.csv, and what follows."""
    from research.lab import working_copy
    from research.lab.results import write_new

    commit = working_copy.require_clean()
    with open(SAID, encoding="utf-8", newline="") as handle:
        said = {(row["index"], row["number"]): row for row in csv.DictReader(handle)}
    values: dict = {index: [] for index in first.INDEXES}
    for index in first.INDEXES:
        for row in _drawn(index):
            read = said.pop((index, str(row["number"])))
            if read["key"] != row["key"]:
                raise ValueError(f"{index} {row['number']}: the table of what was read has {read['key']}, the draw {row['key']}")
            before, now = (float(read[name]) if read[name] else None for name in ("filing_before", "filing_now"))
            values[index].append({**{name: row[name] for name in ("number", "key", "value", "before_period_end", "period_end", "before", "now", "report_now", "report_before")},
                                  "filing_before": before, "filing_now": now, "verdict": first.judged(row["value"], before, now)})
    if said:
        raise ValueError(f"rows of what was read that are in no draw: {sorted(said)}")
    says, counted = outcome({index: [row["verdict"] for row in rows] for index, rows in values.items()}), {index: dict(Counter(row["verdict"] for row in rows)) for index, rows in values.items()}
    write_new(first.RESULTS / "share_counts_second_check.json", {"what_it_is": "the second check of the share counts by the rule in share_counts_second.py; no return is read",
                                                                 "commit": commit, "what_follows": says, "counted": counted, "values": values})
    print(says, counted)


def main(argv: list[str]) -> None:
    _start()
    if argv[:1] == ["draw"] and argv[1:] and argv[1] in first.INDEXES:
        draw(argv[1])
    elif argv in (["lacks"], ["outcome"]):
        {"lacks": lacks, "outcome": check}[argv[0]]()
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    import sys

    main(sys.argv[1:])
