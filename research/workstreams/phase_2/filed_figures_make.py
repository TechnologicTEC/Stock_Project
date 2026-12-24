"""
MAKES THE LAB'S TABLE OF FILED FIGURES, once, for both indexes (research/plans/filed-figures-design.md, approved 23 Dec 2026). NO
RETURN IS READ, NO CALL IS MADE. It writes, through the results door, so nothing is ever written over:

  panels/phase2/filed_figures_<index>.parquet   every figure of every set of filings that stands for a member (research.lab
                                                .filed_figures.table_rows), dated the day it became public, and the marks
  panels/phase2/filed_for_<index>.parquet       whose filings stand for each member in each month of the membership table, the
                                                months after May 2024 too: they are inputs, and the lockbox is on returns
  results/filed_figures.json                    the record that names the four files by their hashes, which the lab's settings
                                                hold them to (research.lab.feature_tables), and the counts below

Market caps need no file: they are read from the universe table, held already by results/feature_tables.json.

COUNTED IN THE RECORD, each one a thing the rules settle without saying so. None stops the run:
  - reports with an acceptance time, and how many were accepted after the day they are dated as filed;
  - periods for which two different values became public on the same day: the first in SEC's order is kept;
  - facts whose period ends after the day they became public, a mistake in the filing: not read (the owner, 24 Dec 2026);
  - member months with no company number, or whose companies have no facts file;
  - facts from transition reports (10-KT, 10-QT), which are not among the forms read: a known limit (his word that day);
  - by item, the twelve months put together from three pieces, how many of them are blank for two bases, and for how many the part of
    the year before had not been given again by the figure's day, so that there was nothing to compare (a known limit).

MADE AGAIN on 24 Dec 2026, after his rulings on report 02b, Section 5. The files and the record of 23 Dec are kept as `_run1`.
MADE A THIRD TIME that day, after his ruling on a figure below zero (filed-figures-items.md, Section 6): those before it are `_run2`,
and the figures blank for it are counted by item too.
MADE A FOURTH TIME that day, after the decisions on the red team's review (filed-figures-design.md, rules 14 to 16): those before it are
`_run3`. Three kinds of row are new, counted under "rows by kind": "filed again" and "full year filed again", dated the day a figure's
period was filed again far from it, and "filed, above zero", an interest cost. The marks are more: the other tags of a line leave one too
(rule 17). The figures of a set of filings are as they were.
The member months of the six names ruled one by one (filed_for_rulings.csv) are counted by name and ruling.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.filed_figures_make
"""
from __future__ import annotations

import hashlib
from collections import Counter, defaultdict
from datetime import date
from functools import lru_cache
from pathlib import Path

from research.lab import filed_figures as filed
from research.workstreams.phase_2 import filings_coverage as cover

INDEXES = ("sp500", "sp400")
WORKERS = 8                                                # each reads one set of filings at a time, in about 0.1 GB


@lru_cache(maxsize=1)
def rulings() -> dict:
    from research.lab import company_numbers, feature_tables

    return company_numbers.read_filed_for_rulings(feature_tables.FILED_FOR_RULINGS)


def listed_for(key: str, month, source) -> tuple:
    """Whose filings stand for a name in a month by the lists of earlier companies alone, as the loader and the controls have it."""
    from research.lab import company_numbers as numbers

    return tuple(numbers.filings_for(key, month.as_of, month.entry, source.today, source.earlier, source.carried))


def parts_for(key: str, month, source) -> tuple:
    """Whose filings stand for a name in a month of these tables: by the lists, and then by the rulings over them. Every check asks this
    and not the lists. Whether the answer is the right company is check 6's question (filed_check_right_company.py)."""
    from research.lab import company_numbers as numbers

    return tuple(numbers.as_ruled(key, month.as_of, listed_for(key, month, source), rulings()))


def accepted_days(cik: str) -> dict:
    """{accession number: SEC's acceptance day in New York} from every filing list the lab holds for the company."""
    from research.lab import paths

    out: dict[str, date] = {}
    for folder in ("edgar/submissions", "edgar_phase1/submissions", "edgar_phase1/submissions_older"):
        for path in sorted(paths.raw(*folder.split("/")).glob(f"CIK{cik}[.-]*")):
            body = cover._read_any(path)
            lists = body["filings"]["recent"] if "filings" in body else body
            for number, stamp, form in zip(lists["accessionNumber"], lists["acceptanceDateTime"], lists["form"]):
                if stamp and form.split("/")[0] in filed.FORMS:
                    out[number] = cover.accepted_on(stamp)[0]
    return out


def two_values_on_one_day(rows: list[dict], accepted: dict, *, flow: bool) -> int:
    """How many periods have two different values that became public on the same, first, day."""
    found: dict[tuple, dict] = defaultdict(lambda: defaultdict(set))
    for row in rows:
        if not flow or row.get("start"):
            found[(row.get("start") if flow else None, row["end"])][filed.known_on(row, accepted)].add(float(row["val"]))
    return sum(len(days[min(days)]) > 1 for days in found.values())


def read_parts(parts: tuple) -> tuple[dict | None, dict]:
    """(the facts of a set of filings put together, its acceptance days); (None, {}) where there is no facts file."""
    from research.lab import company_numbers as numbers

    read = [(cover._facts_file(cik), last) for cik, last in parts]
    read = [(facts, last) for facts, last in read if facts is not None]
    if not read:
        return None, {}
    accepted: dict = {}
    for cik, _ in parts:
        accepted.update(accepted_days(cik))
    return numbers.facts_together(read), accepted


def one_set(parts: tuple) -> tuple[list[tuple], dict]:
    """([the table's rows of one set of filings, without its name], its counts)."""
    facts, accepted = read_parts(parts)
    if facts is None:
        return [], {"no facts file": 1}
    counts: Counter = Counter()
    reports, seen = {}, set()
    for item in filed.ITEMS.values():
        for tag in item.tags + (item.parts.first + item.parts.second if item.parts else ()):
            if tag in seen:
                continue
            seen.add(tag)
            rows = filed._rows_of(facts, tag, item.unit)
            reports.update({row["accn"]: date.fromisoformat(row["filed"]) for row in rows})
            counts["periods with two values on one day"] += two_values_on_one_day(rows, accepted, flow=item.flow)
            counts["facts whose period ends after they became public, not read"] += len(rows) - len(filed._over_when_filed(rows, accepted))
            taxonomy, name = tag.split(":") if ":" in tag else ("us-gaap", tag)
            every = facts["facts"].get(taxonomy, {}).get(name, {}).get("units", {}).get(item.unit, [])
            counts["facts from transition reports, not read"] += sum((row.get("form") or "").split("/")[0] in ("10-KT", "10-QT") for row in every)
    counts["reports"] = len(reports)
    counts["reports with an acceptance time"] = sum(number in accepted for number in reports)
    counts["reports accepted after their filing day"] = sum(accepted[number] > day for number, day in reports.items() if number in accepted)
    counts["by item"] = by_item(filed.figures_of(facts, accepted))
    return [tuple(row[name] for name in filed.COLUMNS if name != "filings") for row in filed.table_rows(facts, accepted)], dict(counts)


def by_item(rows: list[dict]) -> dict:
    """{item: how many twelve months were put together from three pieces, how many of them had no second version of the part of the year
    before to compare, and how many are blank for two bases; and how many figures of any kind are blank below zero}."""
    out = {name: {"put together": 0, "no second version": 0, "blank for two bases": 0, "blank below zero": 0} for name in filed.ITEMS}
    for row in rows:
        mine = out[row["item"]]
        if row["kind"] in (filed.TWELVE, filed.BLANKED) or (row["kind"] == filed.BELOW and row["second_version"] is not None):
            mine["put together"] += 1
            mine["no second version"] += row["second_version"] is False
        mine["blank for two bases"] += row["kind"] == filed.BLANKED
        mine["blank below zero"] += row["kind"] == filed.BELOW
    return out


def typed(frame):
    """The table with its three columns of words as categories. A word that is not one of the lab's own is an error: as a category it would
    be a blank, and nothing would say so."""
    import pandas as pd

    words = {"item": set(filed.ITEMS), "kind": set(filed.KINDS),
             "tag": {tag for item in filed.ITEMS.values() for tag in item.tags + item.made} | {one[0] for one in filed.OF_TWO_FIGURES.values()}
             | {tag for lists in (filed.DROPPED, filed.OTHER_TAGS) for tags in lists.values() for tag in tags}}
    for name, known in words.items():
        if strange := sorted(set(frame[name]) - known, key=str):
            raise ValueError(f"the column {name!r} holds {strange[0]!r}, which is none of the lab's. Nothing is made.")
    return frame.astype({name: pd.CategoricalDtype(sorted(known)) for name, known in words.items()})


def main() -> None:
    from concurrent.futures import ProcessPoolExecutor

    import pandas as pd

    from research.lab import company_numbers as numbers
    from research.lab import feature_tables, paths, results, run_settings
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    ruled: dict[str, Counter] = defaultdict(Counter)
    whose, member_months, sets = {}, {}, defaultdict(set)
    for index in INDEXES:
        settings = run_settings.for_index(index)
        source, rows = settings.source(), []
        for month in settings.months:
            for key in settings.members[month.label]:
                parts = parts_for(key, month, source)
                rows.append((month.as_of, key, parts))
                if ruling := numbers.ruling_on(key, month.as_of, rulings()):
                    ruled[index][f"{key}, {ruling['ruling']}"] += 1
                if parts:
                    sets[index].add(parts)
        whose[index], member_months[index] = [(day, key, filed.name_of(parts)) for day, key, parts in rows if parts], rows
    asked = sorted(sets["sp500"] | sets["sp400"], key=filed.name_of)
    with ProcessPoolExecutor(WORKERS, initializer=cover.start_worker) as pool:
        found = dict(zip(asked, pool.map(one_set, asked, chunksize=8)))

    folder, record = paths.panels("phase2"), {feature_tables.FILED_FIGURES: {}, feature_tables.FILED_FOR: {}}
    counts = {}
    for index in INDEXES:
        mine = sorted(sets[index], key=filed.name_of)
        names = [name for name in filed.COLUMNS if name != "filings"]
        frame = pd.DataFrame([row for parts in mine for row in found[parts][0]], columns=names)
        frame.insert(1, "filings", pd.Categorical([filed.name_of(parts) for parts in mine for _ in found[parts][0]], categories=[filed.name_of(parts) for parts in mine]))
        frame = typed(frame)
        tables = {feature_tables.FILED_FIGURES: frame, feature_tables.FILED_FOR: pd.DataFrame(whose[index], columns=["date", "key", "filings"])}
        for name, table in tables.items():
            path = results.write_new_table(folder / f"{name}_{index}.parquet", table)
            record[name][index] = {"file": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "rows": len(table)}
        total: Counter = Counter()
        items = {name: Counter() for name in filed.ITEMS}
        for parts in mine:
            total.update({what: n for what, n in found[parts][1].items() if what != "by item"})
            for name, n in found[parts][1].get("by item", {}).items():
                items[name].update(n)
        no_facts = {parts for parts in mine if "no facts file" in found[parts][1]}
        counts[index] = {"sets of filings": len(mine), "member months": len(member_months[index]),
                         "member months with no company number, or ruled blank": sum(not parts for _, _, parts in member_months[index]),
                         "member months ruled one by one": dict(sorted(ruled[index].items())),
                         "member months with no facts file": sum(parts in no_facts for _, _, parts in member_months[index]), **dict(sorted(total.items())),
                         "rows by kind": {str(kind): int(n) for kind, n in frame["kind"].value_counts().items()}, "by item": {name: dict(n) for name, n in items.items()}}
    print(results.write_new(feature_tables.FILED_RESULT, {"what_it_is": __doc__, "no_return_read": True, **record, "counts": counts}).name)
    for index in INDEXES:
        print(index, {name: record[name][index]["rows"] for name in record}, {what: n for what, n in counts[index].items() if what != "by item"})


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
