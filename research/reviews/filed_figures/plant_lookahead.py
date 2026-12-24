"""
FIVE WAYS A FIGURE COULD BE KNOWN TOO EARLY, each planted, and whether the lab's two checks of the filed figures see it.
NO RETURN IS READ, NO ENTRY IS RUN, NO CALL IS MADE. Nothing of the lab is changed on disk: a fault is put into the
lab's code in this process only, for the length of one job, and taken out again.

WHY THE FAULT GOES INTO THE MAKER AND NOT INTO THE TABLE. The table file is held to its hash, so any row changed after
the table is recorded is refused: that says nothing about a fault in how the table is MADE, whose hash would be recorded
like any other. So each plant is a maker (or a list, or a helper) with one fault, and the lab's checks are run as they
would be run on a table made that way:
  check 4 (filed_check_no_lookahead.compare)  the figures built from only the filings public by a day, held to the
             table's rows dated up to it, on the check's own days (its seed), for a set that stands for a member then
  check 1 (filed_check_two_ways)              what the helper hands, held to the check's second reading of SEC's facts,
             in every month of the test window the set stands for the name, by the check's own test (`alike`, and its
             rule 1)
A plant is SEEN by check 4 where any of its days differs, and by check 1 where any item of any month is left unexplained.

THE FIVE PLANTS
  acceptance      rule 1 is not kept: a figure is dated its filing day, whenever SEC accepted the report. On EVERY set
                  with a report accepted after its filing day.
  amended         a period's value is the one made public LAST (an amendment, or a later report giving it again), under
                  the day of the first.
  given again     of the ways to put twelve months together for a period end, the one made public LAST is kept (a year
                  given again later, with its days a little off), under the day of the first. The fault report 02b says
                  the first table had.
  another company one key's row is taken out of the lists of earlier companies, so every month of the key is handed the
                  filings of the company the ticker means today. The checks take their sets of filings from the same
                  lists, as the table does.
  the year before the helper reads the figure a year before from the whole table and not from the view's cut of it, so
                  it can hand one that was not yet public. On the check's first day in each index (the one day check 4
                  reads through the helper) and on DAYS more drawn by SEED.
For "amended" and "given again": SETS sets of filings an index, drawn by SEED from those that stand for a member on one
of check 4's days. For "another company": KEYS keys an index, drawn by SEED from the keys with a row in the lists.

COUNTED for each job: whether the fault changes the set's rows at all; the names x months x items of the test window in
which the helper then hands another figure, year before or `may_be_zero` than from the real table (what the fault would
cost); check 4's days and how many differ; check 1's months x items and how many are left unexplained, and how many it
puts down to its rule 1. A check that is not built to see a plant is said so in the review, not here.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.filed_figures.plant_lookahead
"""
from __future__ import annotations

import random
import types
from collections import Counter, defaultdict
from contextlib import contextmanager
from datetime import date
from pathlib import Path

RESULT = Path(__file__).resolve().parent / "results" / "plant_lookahead.json"
INDEXES = ("sp500", "sp400")
SEED = 24122026
SETS, KEYS, DAYS = 6, 4, 5
WORKERS = 4
COMPARED = ("value", "before", "may_be_zero")
_KEPT: list = []
_HELD: dict = {}


def _start_worker() -> None:
    from research.lab import paths, pull
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    _KEPT.append(pull.no_network())
    _KEPT[-1].__enter__()


class _NoSplits:
    @staticmethod
    def name(key, as_of, entry):
        return types.SimpleNamespace(splits=())


# --- the faults ----------------------------------------------------------------------------------------------

def _last_value_first_day(real_known_on):
    def first_known(rows, accepted, *, flow):
        first, last = {}, {}
        for row in rows:
            if flow and not row.get("start"):
                continue
            period = (date.fromisoformat(row["start"]) if flow else None, date.fromisoformat(row["end"]))
            day = real_known_on(row, accepted)
            if period not in first or day < first[period]:
                first[period] = day
            if period not in last or day >= last[period][0]:
                last[period] = (day, float(row["val"]))
        return {period: (first[period], last[period][1]) for period in first}
    return first_known


def _last_version_first_day(year_kind):
    def once(ready):
        first, last = {}, {}
        for one in sorted(ready, key=lambda one: one[0]):
            key = (one[2], one[3] == year_kind)
            first.setdefault(key, one)
            last[key] = one
        return sorted(((first[key][0], *last[key][1:]) for key in first), key=lambda one: (one[2], one[0], one[3]))
    return once


@contextmanager
def fault(name: str | None):
    """The lab's maker with one fault in it, in this process, until the block ends."""
    from research.lab import filed_figures as filed

    saved = {word: getattr(filed, word) for word in ("known_on", "_first_known", "_once")}
    try:
        if name == "acceptance":
            filed.known_on = lambda row, accepted: date.fromisoformat(row["filed"])
        elif name == "amended":
            filed._first_known = _last_value_first_day(saved["known_on"])
        elif name == "given again":
            filed._once = _last_version_first_day(filed.YEAR)
        yield
    finally:
        for word, real in saved.items():
            setattr(filed, word, real)


# --- the lab's own things, held once a process ---------------------------------------------------------------------

def _of(index: str) -> dict:
    if index not in _HELD:
        from research.lab import run_settings

        settings = run_settings.for_index(index)
        tables = settings.lab_tables("filed_figures", "filed_for")
        figures = tables["filed_figures"]
        _HELD.clear()
        _HELD[index] = {"settings": settings, "source": settings.source(), "figures": figures, "whose": tables["filed_for"],
                        "slices": figures.groupby("filings", observed=True, sort=False).indices,
                        "window": [month for month in settings.months_in()]}
    return _HELD[index]


def _rows_of(index: str, name: str):
    held = _of(index)
    return held["figures"].iloc[held["slices"].get(name, [])].astype({"filings": object, "item": object, "tag": object, "kind": object})


def _made(parts: tuple, facts: dict, accepted: dict):
    """The table's rows of one set of filings as the maker (with whatever fault is in it) makes them."""
    import pandas as pd

    from research.lab import filed_figures as filed

    frame = pd.DataFrame(filed.table_rows(facts, accepted))[[name for name in filed.COLUMNS if name != "filings"]]
    frame.insert(1, "filings", filed.name_of(parts))
    return frame.astype({"value": float})


def _handed(index: str, key: str, whose: dict, figures) -> dict:
    """{(as-of day, item): (value, before, may_be_zero, tag, period end, stands in)} for one name in the months of the test
    window that `whose` ({as-of day: the set's name}) covers, through the lab's own view and helper."""
    import pandas as pd

    from research.lab import filed_figures as filed
    from research.lab.features import filed as helper
    from research.lab.features import interface

    held = _of(index)
    months = [month for month in held["window"] if month.as_of in whose]
    table = pd.DataFrame({"date": pd.Series([month.as_of for month in months], dtype=object), "key": key,
                          "filings": [whose[month.as_of] for month in months]})
    panel = interface.Panel(_NoSplits(), months, {month.label: [key] for month in months}, universe=index,
                            tables={"filed_figures": figures, "filed_for": table})
    out = {}
    for month in months:
        view = panel.at(month.as_of)
        for item in filed.ITEMS:
            row = helper.figures(view, item).loc[key]
            value, before = (None if one != one else float(one) for one in (row["value"], row["before"]))
            out[(month.as_of, item)] = (value, before, bool(row["may_be_zero"]), row["tag"], row["period_end"], bool(row["stands_in"]))
        panel.forget(month.as_of)
    return out


def _check_1(parts: tuple, handed: dict) -> dict:
    """Check 1's own test on one name's months: its second reading of the set, `alike`, and its rule 1."""
    from research.lab import filed_figures as filed
    from research.workstreams.phase_2 import filed_check_two_ways as two_ways

    days = sorted({day for day, _ in handed})
    second = two_ways.one_set((parts, days)) if days else {}
    counts: Counter = Counter()
    for day in days:
        other = second.get(day) or two_ways.NOTHING
        for item in filed.ITEMS:
            got = handed[(day, item)]
            mine = None if got[0] is None else (got[3], got[4], got[0], got[5])
            counts["months x items"] += 1
            if not two_ways.alike(mine, other["plain"][item]):
                counts["put down to rule 1" if item in other["waits"] and two_ways.alike(mine, other["waits"][item]) else "left unexplained"] += 1
            if got[2] != (item in other["may be zero"]):
                waiting = other["may be zero, waiting"]
                counts["put down to rule 1" if waiting is not None and got[2] == (item in waiting) else "left unexplained"] += 1
    return dict(counts)


def _check_4(index: str, parts: tuple, facts: dict, accepted: dict, finished, days: list) -> dict:
    """Check 4's own comparison on some days; and the same counted on the check's own days alone."""
    from research.workstreams.phase_2 import filed_check_no_lookahead as nl

    got = nl.compare(facts, accepted, finished[nl.FIELDS], days) if days else []
    own = set(_drawn_days(index))
    return {"days": len(got), "days that differ": sum(bool(one["different"]) for one in got), "the days": [str(one["day"]) for one in got if one["different"]],
            "its own days": sum(one["day"] in own for one in got), "its own days that differ": sum(one["day"] in own and bool(one["different"]) for one in got)}


def _drawn_days(index: str) -> list[date]:
    from research.workstreams.phase_2 import filed_check_no_lookahead as nl

    months = {month.label: month for month in _of(index)["window"]}
    return [months[label].as_of for label in nl.drawn(list(months), index)]


def _cost(real: dict, faulty: dict) -> dict:
    cells = [where for where in faulty if faulty[where][:3] != real.get(where, (None, None, False))[:3]]
    return {"names x months x items compared": len(faulty), "handed another figure, year before or zero": len(cells),
            "the first": [f"{day} {item}: {real.get((day, item), (None,))[:3]} -> {faulty[(day, item)][:3]}" for day, item in sorted(cells)[:3]]}


# --- the jobs ----------------------------------------------------------------------------------------------------

def a_maker(job: tuple) -> dict:
    """One fault of the maker on one set of filings: acceptance, amended, given again."""
    name, index, parts, key, extra_days = job
    from research.lab import filed_figures as filed
    from research.workstreams.phase_2 import filed_figures_make as make

    held = _of(index)
    facts, accepted = make.read_parts(parts)
    set_name = filed.name_of(parts)
    stands = {row.date: row.filings for row in held["whose"][(held["whose"]["key"] == key).to_numpy()].itertuples() if row.filings == set_name}
    days = sorted(day for day in set(_drawn_days(index)) | set(extra_days) if day in stands)
    real_rows = _rows_of(index, set_name)
    with fault(name):
        made = _made(parts, facts, accepted)
        fourth = _check_4(index, parts, facts, accepted, made, days)

    def plain(frame) -> list:
        return sorted(tuple("" if value != value else str(value) for value in row) for row in frame[list(filed.COLUMNS)].itertuples(index=False))

    changed = plain(made) != plain(real_rows)
    real, faulty = _handed(index, key, stands, real_rows), _handed(index, key, stands, made)
    return {"plant": name, "index": index, "set": set_name, "key": key, "the fault changes its rows": changed, "cost": _cost(real, faulty),
            "as-of days in a gap that the key stands on": sum(day in stands for day in extra_days), "check 4": fourth, "check 1": _check_1(parts, faulty)}


def another_company(job: tuple) -> dict:
    """One key with its rows taken out of the lists of earlier companies."""
    index, key = job
    from research.lab import company_numbers as numbers
    from research.lab import filed_figures as filed
    from research.workstreams.phase_2 import filed_figures_make as make

    held = _of(index)
    source = held["source"]
    spoiled = {other: rows for other, rows in source.earlier.items() if other != key}
    real = {row.date: row.filings for row in held["whose"][(held["whose"]["key"] == key).to_numpy()].itertuples()}
    members = [month for month in held["settings"].months if key in held["settings"].members[month.label]]
    parts_on = {month.as_of: tuple(numbers.filings_for(key, month.as_of, month.entry, source.today, spoiled, source.carried)) for month in members}
    faulty = {day: filed.name_of(parts) for day, parts in parts_on.items() if parts}
    moved = sorted(day for day in set(real) | set(faulty) if real.get(day) != faulty.get(day))
    frames, checks = {}, []
    window = {month.as_of for month in held["window"]}
    for parts in sorted({parts for day, parts in parts_on.items() if parts and day in moved}, key=filed.name_of):
        name = filed.name_of(parts)
        facts, accepted = make.read_parts(parts)
        frames[name] = _rows_of(index, name) if name in held["slices"] else (_made(parts, facts, accepted) if facts else None)
        if frames[name] is None:
            continue
        days = [day for day in _drawn_days(index) if faulty.get(day) == name and day in moved]
        handed = _handed(index, key, {day: name for day in moved if faulty.get(day) == name and day in window}, frames[name])
        checks.append({"set": name, "check 4": _check_4(index, parts, facts, accepted, frames[name], days), "check 1": _check_1(parts, handed)})
    import pandas as pd

    real_frames = pd.concat([_rows_of(index, name) for name in sorted(set(real.values()))]) if real else None
    faulty_frames = [frame for frame in frames.values() if frame is not None]
    cost = None
    if real_frames is not None and faulty_frames:
        cost = _cost(_handed(index, key, {day: real[day] for day in moved if day in real and day in window}, real_frames),
                     _handed(index, key, {day: faulty[day] for day in moved if day in faulty and day in window}, pd.concat(faulty_frames)))
    return {"plant": "another company", "index": index, "key": key, "member months handed another set": len(moved),
            "of them in the test window": sum(day in window for day in moved), "first and last": [str(moved[0]), str(moved[-1])] if moved else [],
            "cost": cost, "checks": checks}


def the_year_before(job: tuple) -> dict:
    """The helper reading the figure a year before from the whole table, on one day of one index, beside the helper as it is."""
    index, day, is_check_4s = job
    import numpy as np
    import pandas as pd

    from research.lab import filed_figures as filed
    from research.lab.features import filed as helper

    held = _of(index)
    month = next(month for month in held["settings"].months if month.as_of == day)
    panel = held["settings"].panel([month], source=_NoSplits(), tables={"filed_figures": held["figures"], "filed_for": held["whose"]})
    view = panel.at(day)
    real = {item: helper.figures(view, item) for item in filed.ITEMS}
    whole = held["figures"]
    whole = whole[(whole["kind"] != filed.MARK).to_numpy()]
    every = pd.DataFrame({"known": np.array(whole["date"], dtype="datetime64[D]"), "end": np.array(whole["period_end"], dtype="datetime64[D]"),
                          **{name: whole[name].astype(object).to_numpy() for name in ("filings", "item", "tag", "kind")},
                          "value": whole["value"].to_numpy(dtype=float)})
    every["age"] = (np.datetime64(day, "D") - every["end"].to_numpy().astype("datetime64[D]")).astype(int)
    by_item = {item: rows.reset_index(drop=True) for item, rows in every.groupby("item", sort=False)}
    as_it_is = helper._with_the_year_before

    def from_the_whole_table(chosen, rows):
        item = rows["item"].iloc[0] if len(rows) else None
        return as_it_is(chosen, helper._placed(by_item[item], item) if item in by_item else rows)

    panel.forget(day)
    view = panel.at(day)
    helper._with_the_year_before = from_the_whole_table
    try:
        faulty = {item: helper.figures(view, item) for item in filed.ITEMS}
    finally:
        helper._with_the_year_before = as_it_is
    cells = early = 0
    first = []
    for item in filed.ITEMS:
        one, other = real[item]["before"], faulty[item]["before"]
        differ = ~((one == other) | (one.isna() & other.isna()))
        cells += len(one)
        early += int(differ.sum())
        first += [f"{key} {item}: {one[key]} -> {other[key]}" for key in one.index[differ.to_numpy()][:1]]
    return {"plant": "the year before", "index": index, "day": str(day), "the one day check 4 reads through the helper": is_check_4s,
            "names x items": cells, "handed a year before that was not public": early, "the first": first[:5]}


def late_reports(parts: tuple) -> list[tuple]:
    """[(filing day, acceptance day)] of the set's reports, among those its figures come from, accepted after their filing day."""
    from research.lab import filed_figures as filed
    from research.workstreams.phase_2 import filed_figures_make as make

    facts, accepted = make.read_parts(parts)
    if facts is None:
        return []
    reports = {}
    for item in filed.ITEMS.values():
        for tag in item.tags:
            for row in filed._rows_of(facts, tag, item.unit):
                reports[row["accn"]] = date.fromisoformat(row["filed"])
    return sorted({(day, accepted[number]) for number, day in reports.items() if number in accepted and accepted[number] > day})


def late_sets(index: str, pool) -> list[tuple]:
    """Every (set of filings, a key it stands for, the as-of days in a gap, the gaps) with a report accepted after its filing day."""
    from research.lab import company_numbers as numbers

    held = _of(index)
    source, a_key = held["source"], {}
    for month in held["settings"].months:
        for key in held["settings"].members[month.label]:
            parts = tuple(numbers.filings_for(key, month.as_of, month.entry, source.today, source.earlier, source.carried))
            if parts:
                a_key.setdefault(parts, key)
    asked, out = list(a_key), []
    for parts, gaps in zip(asked, pool.map(late_reports, asked, chunksize=16)):
        if gaps:
            in_gap = [month.as_of for month in held["settings"].months if any(low <= month.as_of < high for low, high in gaps)]
            out.append((parts, a_key[parts], in_gap, [(str(low), str(high)) for low, high in gaps]))
    return out


def main() -> None:
    from concurrent.futures import ProcessPoolExecutor

    from research.lab import company_numbers as numbers
    from research.lab import filed_figures as filed
    from research.lab import paths, results
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    makers, companies, years, late = [], [], [], {}
    for index in INDEXES:
        held = _of(index)
        settings, source = held["settings"], held["source"]
        with ProcessPoolExecutor(WORKERS, initializer=_start_worker) as pool:
            late[index] = late_sets(index, pool)
        makers += [("acceptance", index, parts, key, in_gap) for parts, key, in_gap, _ in late[index]]
        on_a_day = {}
        for day in _drawn_days(index):
            month = next(month for month in held["window"] if month.as_of == day)
            for key in settings.members[month.label]:
                parts = tuple(numbers.filings_for(key, month.as_of, month.entry, source.today, source.earlier, source.carried))
                if parts:
                    on_a_day.setdefault(parts, key)
        draw = random.Random(f"{SEED} {index} sets")
        chosen = draw.sample(sorted(on_a_day, key=filed.name_of), SETS)
        makers += [(name, index, parts, on_a_day[parts], []) for name in ("amended", "given again") for parts in chosen]
        with_a_row = sorted(key for key in source.earlier if any(key in settings.members[month.label] for month in settings.months))
        companies += [(index, key) for key in random.Random(f"{SEED} {index} keys").sample(with_a_row, min(KEYS, len(with_a_row)))]
        first = _drawn_days(index)[0]
        others = random.Random(f"{SEED} {index} days").sample(sorted(month.as_of for month in held["window"] if month.as_of != first), DAYS)
        years += [(index, first, True)] + [(index, day, False) for day in sorted(others)]
        late[index] = {"sets": len(late[index]), "the reports": [{"set": filed.name_of(parts), "key": key, "as-of days in a gap": [str(day) for day in in_gap],
                                                                  "filed and accepted": gaps} for parts, key, in_gap, gaps in late[index]]}
        print(index, "sets with a late report:", late[index]["sets"], flush=True)
    with ProcessPoolExecutor(WORKERS, initializer=_start_worker) as pool:
        found = list(pool.map(a_maker, makers)) + list(pool.map(another_company, companies)) + list(pool.map(the_year_before, years))
    seen = defaultdict(lambda: Counter())
    for one in found:
        mine = seen[one["plant"]]
        mine["jobs"] += 1
        if one["plant"] == "the year before":
            mine["days on which a figure was handed too early"] += one["handed a year before that was not public"] > 0
            mine["of them, the day check 4 reads through the helper"] += one["the one day check 4 reads through the helper"] and one["handed a year before that was not public"] > 0
            continue
        checks = one["checks"] if one["plant"] == "another company" else [one]
        cost = (one.get("cost") or {}).get("handed another figure, year before or zero", 0)
        mine["jobs in which the helper hands something else"] += cost > 0
        mine["seen by check 4 on its own days"] += any(check["check 4"]["its own days that differ"] for check in checks)
        mine["seen by check 4 on a day in a gap"] += any(check["check 4"]["days that differ"] > check["check 4"]["its own days that differ"] for check in checks)
        mine["seen by check 1"] += any(check["check 1"].get("left unexplained", 0) for check in checks)
    print(results.write_new(RESULT, {"what_it_is": __doc__, "no_return_read": True, "seed": SEED, "late_reports": late,
                                     "in_short": {plant: dict(counts) for plant, counts in seen.items()}, "jobs": found}, default=str).name)
    for plant, counts in seen.items():
        print(plant, dict(counts))


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
