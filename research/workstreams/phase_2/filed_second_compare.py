"""
THE RED TEAM'S READER, WITH RULES 14, 15, 17 AND 19 ADDED, BESIDE WHAT THE LAB HANDS A FEATURE: every item, both indexes, every month. The method and the pass
rule are this text, committed before the table is made again and before anything is compared. NO RETURN IS READ, NO CALL IS MADE.

THE READER is filed_second_reader.RuledCompany, which stands on the red team's own_reader.py. Its author worked from the words of the design alone and
had not opened the lab's code for these rules. It reads SEC's facts and acceptance times from the raw files. THE LAB'S SIDE is a feature's own way in,
as compare_reader.py asks for it (its functions are used, and its files are not changed): the 40 items in every month the index has, December 2015 to November
2026, share counts as filed.

THE RULE is the red team's: two cells AGREE when both have a figure or both are blank, the figures are within 1e-9 x max(1, |figure|), the same holds for the
figure a year before, and `may_be_zero` is the same.
IT PASSES where, with the reader's five open choices set the lab's way ("all five", the red team's switches) and the two causes that the review read put in
(filed_second_reader, `read_causes`), NOT ONE CELL DIFFERS, no month without a set of filings has a figure, and no figure is dated by the lab before
the day this reader gives it. A difference is read and brought to the owner; nothing is changed to make it agree. ONE FIGURE WAS READ BEFORE THIS WAS FIRST RUN,
and is let through on the owner's word (24 Dec 2026), with both its values held: filed_differences_read.csv, by filed_cases_read.py. A case more is
added there by itself, under the owner's four conditions of that day.
COUNTED beside it, deciding nothing: the reading as the red team committed it, with the same rules added.

WHOSE FILINGS a month is handed is taken from the lab's table: check 6 is for that.

What a feature is handed is kept in the working copy's own research/data/reviews/filed_ruled/ (git-ignored) as `lab_handed_<index>.parquet`:
filed_decisions_count.py sets it beside what was handed before the decisions.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.filed_second_compare
"""
from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path

from research.reviews.filed_figures import compare_reader as compare
from research.reviews.filed_figures import own_reader as R
from research.workstreams.phase_2 import filed_cases_read as read
from research.workstreams.phase_2 import filed_second_reader as second

RESULT = Path(__file__).resolve().parent / "results" / "filed_second_compare.json"
LOCAL = Path(__file__).resolve().parents[2] / "data" / "reviews" / "filed_ruled"
ITEMS = tuple(R.ITEMS)
SWITCHES = {"all five": (R.THE_LABS, True), "as committed": (R.COMMITTED, False)}
MONTHS_A_JOB, WORKERS_LAB, WORKERS_OWN, TO_READ = 11, 4, 6, 400


def own_side(job: tuple) -> tuple[Counter, list, Counter]:
    """One set of filings on each of its days, under both readings, beside the lab's.

    job   (the set's name, {as-of day: how many names it stands for}, {(day, item): the lab's (figure, year before, may_be_zero, tag, period end, day known)})
    Gives ({(reading, item, in the window, kind): member months}, [the rows that differ with all five moved], {how the two days known compare: rows})."""
    name, days, lab = job
    sources, acceptance = [], {}
    for cik, until in R.parse_filings(name):
        if (facts := compare.facts_of(cik)) is not None:
            sources.append((facts, until))
            acceptance.update(compare.acceptance_of(cik))
    rows = second.read_all_rows(sources, acceptance)
    companies = {word: second.RuledCompany(None, None, choices, rows=rows, read_causes=causes) for word, (choices, causes) in SWITCHES.items()}
    counts, differ, known = Counter(), [], Counter()
    for day in sorted(days):
        for word, company in companies.items():
            handed = company.handed(day)
            for item in ITEMS:
                there, got = lab[(day, item)], handed[item]
                kind = compare.kind_of(there[:3], (got.value, got.year_before, got.may_be_zero))
                counts[(word, item, day <= compare.WINDOW_END, kind)] += days[day]
                if word != "all five":
                    continue
                if kind != compare.AGREE:
                    differ.append({"filings": name, "day": day, "item": item, "kind": kind, "names": days[day], "lab": there, "reader": [got.value, got.year_before, got.may_be_zero, got.tag,
                                   got.period_end, got.day], "why the reader has no year before": company.why_blank_before(item, day)})
                if there[0] is not None and got.value is not None and there[4] == got.period_end:
                    known["the same day" if there[5] == got.day else "the lab's day earlier" if there[5] < got.day else "the lab's day later"] += 1
    return counts, differ, known


def asked_of(index: str, row: dict) -> dict:
    """What filed_cases_read.case_of is asked of a row that differs. Where more than one of the three differs, no case covers it."""
    def close(one, other) -> bool:
        return one is other if one is None or other is None else compare.close(one, other)

    there, here = row["lab"], row["reader"]
    apart = [k for k in range(3) if (bool(there[k]) != bool(here[k]) if k == 2 else not close(there[k], here[k]))]
    what, k = ((read.FIGURE, read.BEFORE, read.ZERO)[apart[0]], apart[0]) if len(apart) == 1 else ("more than one", 0)
    return {"index": index, "filings": row["filings"], "day": row["day"], "item": row["item"], "what": what, "lab": there[k], "other": here[k]}


def main() -> None:
    from concurrent.futures import ProcessPoolExecutor

    import pandas as pd

    from research.lab import feature_tables, paths, results, run_settings
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    LOCAL.mkdir(parents=True, exist_ok=True)
    record = json.loads(paths.must_exist(feature_tables.FILED_RESULT).read_text(encoding="utf-8"))
    out: dict = {"what_it_is": __doc__, "no_return_read": True, **compare._commit(), "tables": {name: record[name] for name in (feature_tables.FILED_FIGURES, feature_tables.FILED_FOR)},
                 "indexes": {}}
    for index in compare.INDEXES:
        settings = run_settings.for_index(index)
        labels = [month.label for month in settings.months]
        jobs = [(index, labels[at:at + MONTHS_A_JOB]) for at in range(0, len(labels), MONTHS_A_JOB)]
        with ProcessPoolExecutor(WORKERS_LAB, initializer=compare._start_worker) as pool:
            lab = pd.DataFrame([row for rows in pool.map(compare.lab_side, jobs) for row in rows], columns=compare.LAB_COLUMNS)
        lab = lab.merge(settings.lab_tables("filed_for")["filed_for"], on=["date", "key"], how="left")
        lab.to_parquet(LOCAL / f"lab_handed_{index}.parquet", index=False)
        no_set, per_set, days = lab[lab["filings"].isna()], defaultdict(dict), defaultdict(Counter)
        for row in lab[lab["filings"].notna()].itertuples(index=False):
            per_set[row.filings][(row.date, row.item)] = (compare._number(row.value), compare._number(row.before), bool(row.may_be_zero), row.tag, row.period_end, row.known_on)
            if row.item == "assets":
                days[row.filings][row.date] += 1
        counts, differ, known = Counter(), [], Counter()
        with ProcessPoolExecutor(WORKERS_OWN, initializer=compare._start_worker) as pool:
            for tally, rows, how in pool.map(own_side, [(name, dict(days[name]), per_set[name]) for name in sorted(per_set)], chunksize=4):
                counts.update(tally)
                differ += rows
                known.update(how)
        differ, let_through = read.split([{**row, "asked": asked_of(index, row)} for row in differ], read.read())
        something = int((no_set["value"].notna() | no_set["before"].notna() | no_set["may_be_zero"]).sum())
        kinds = {word: Counter() for word in SWITCHES}
        for (word, _, _, kind), n in counts.items():
            kinds[word][kind] += n
        out["indexes"][index] = {
            "member_months": len(lab) // len(ITEMS), "cells": len(lab), "sets_of_filings": len(per_set), "member_months_with_no_set": len(no_set) // len(ITEMS),
            "cells_with_no_set_that_hold_something": something, "by reading": {word: dict(found.most_common()) for word, found in kinds.items()},
            "all five, by item and kind": {f"{item} | {kind}": sum(n for (word, one, _, what), n in counts.items() if (word, one, what) == ("all five", item, kind))
                                           for item, kind in sorted({(row["item"], row["kind"]) for row in differ})},
            "the_day_known": dict(known), "read_one_by_one": let_through, "unread": len(differ), "rows_to_read": differ[:TO_READ],
            "passes": not differ and not something and not known["the lab's day earlier"]}
        print(index, out["indexes"][index]["cells"], "cells;", {word: sum(n for kind, n in found.items() if kind != compare.AGREE) for word, found in kinds.items()}, "differ;",
              "read one by one", len(let_through), "; unread", len(differ), dict(known), "; with no set and something", something, flush=True)
    out["passes"] = all(one["passes"] for one in out["indexes"].values())
    print(results.write_new(RESULT, out, default=str).name, "PASSES" if out["passes"] else "DOES NOT PASS")


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
