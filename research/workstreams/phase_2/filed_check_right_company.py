"""
CHECK 6 OF THE FILED FIGURES: WHOSE FILINGS EACH MONTH HANDS OVER. A standing check since 24 Dec 2026 (the owner, on issue 2 of the red team's review):
checks 1 and 4 take a name's filings from the same lists as the table, so a list with a wrong company agrees with itself, and one planted in
eight names was seen in none. The method and the pass rule are this text, committed before it is run. NO RETURN IS READ, NO CALL IS MADE.

THE SCREEN is the red team's own (research/reviews/filed_figures/right_company.py, imported and not changed). It sets `filed_for` beside what the lab
did not make: SEC's 58 dated ticker lists from January 2021, SEC's names for each company with their days, the index change logs, S&P's press releases,
and the days of each company's reports. It LISTS what does not agree; most of what it lists is right, and somebody has to read it.

WHAT MAKES IT A CHECK. Every row it listed on 24 Dec was read (right_company_notes.md) and is on record (results/right_company.json). So what it lists
today is held to that record, one case at a time: one name on one day with one set of filings, on one list; or one change of company, one successor
notice, one release, one company under two names. THE PASS RULE, all three:
  1 nothing unread     every case today was read then, or is what a ruling asks for (filed_for_rulings.csv): no row in a month ruled blank; and in a
                       month ruled to a name's own company, that company, where the source agrees with it by another ticker or name. A source that
                       DIFFERS from a ruled company is let through only where the same list was read, for the same name and the same company, in
                       another month (SKYD's index name is today's, in every month before the merger too)
  2 as ruled           each of the 18 member months ruled one by one holds what was ruled: no row, or its own company's filings
  3 the plant          the red team's plant is made again: a name's rows are taken out of the lists of earlier companies, so that every month is handed
                       the company the ticker means today. For each of its eight names the screen must list a case that was never read
A failure is brought to the owner. A new case is read against its filings first, and is let through on his word alone, one case at a time, by
filed_right_company_read.csv: its list, name, month and company, with the filing. It opens no other month.
ONE IS THERE (24 Dec 2026): ARRS on 2015-12-31, handed ARRIS Group as ruled. The index's name when it left is the later company's, as SKYD's is; but
ARRS has its own company in that one month, so no other had been read. The run that listed it did not pass, and is kept as _run2.

COUNTED, deciding nothing: the plant in every other name with a row in the lists, and which of those are not seen; and what the check says of the table
as the lists alone would make it, before rule 16, which must not pass by 2.

RUN TWICE. First on the table as it stands before it is made again, as a control: that must NOT pass, by 2, with all 18 member months told, and it must
pass by 1 and 3. Its result is then kept as _run1. Then on the table made again, which is held to the rule.

WHAT IT CANNOT SEE is the screen's own limit: before 2021 there is no dated ticker list, so a wrong company in the middle of a stay, with right names at
both ends and no gap in its reports, passes.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.filed_check_right_company
"""
from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
from types import SimpleNamespace

from research.reviews.filed_figures import right_company as red

RESULT = Path(__file__).resolve().parent / "results" / "filed_check_right_company.json"
READ_THEN = Path(red.__file__).resolve().parent / "results" / "right_company.json"
PLANTED_THEN = READ_THEN.with_name("plant_lookahead.json")
READ_SINCE = Path(__file__).resolve().parent / "filed_right_company_read.csv"
WHAT = ("later_too_early", "earlier_too_long", "in_between")
AGREES = {"SEC's ticker list: agrees, other ticker", "name: agrees_by_another_name_of_the_company", "name: agrees_only_within"}


def sources() -> SimpleNamespace:
    """What the screen sets the table beside, read once."""
    events, today, numbers = red.read_logs()
    return SimpleNamespace(record_of=red.Records(), copies=red.read_copies(), other=red.read_other_tickers(), said=red.read_press(), events=events, today=today, numbers=numbers)


def screen(table: dict, universe: dict, sources) -> dict:
    """The red team's lists, under the names its result file gives them, for a table {index: {(as-of day, key): set of filings}}."""
    calendar = sources.calendar
    _, shape, by_key = red.structure(table, calendar)
    keys_of_ticker = defaultdict(set)
    for key in by_key:
        for ticker in red.own_tickers(key) + sorted(sources.other.get(key, ())):
            keys_of_ticker[ticker].add(key)
    no_row = [{"day": day, "index": index, "key": key} for index in universe for day, key in universe[index] if (day, key) not in table[index]]
    return {"1_structure": shape, "2_ticker_lists": red.by_ticker_list(table, by_key, sources.copies, sources.other, calendar)[1],
            "3_names": red.by_name(table, sources.events, sources.today, sources.record_of, calendar)[1],
            "3_press": red.by_press(table, sources.said, keys_of_ticker, sources.record_of, calendar)[1],
            "3_todays_numbers": red.by_todays_number(table, sources.numbers, calendar[-1])[1], "4_changes": red.at_changes(shape["changes"], by_key, sources.record_of)[1],
            "4_every_month": red.every_month(by_key, table, sources.record_of, calendar)[1], "4_successor_notices": red.missed_notices(by_key, sources.record_of),
            "5_joined": red.joined_days(shape["joined_sets"], sources.record_of), "6_no_row": red.collapse(no_row, calendar)}


def cases_of(lists: dict, calendar: list[str]) -> set[tuple]:
    """The lists as single cases, a tuple each, its list first. A row over several months is one case a month."""
    def by_day(rows: list[dict], word) -> set[tuple]:
        return {(word(row), row["index"], row["key"], day, row.get("filings")) for row in rows for day in calendar if row["first"] <= day <= row["last"]}

    shape = lists["1_structure"]
    out = by_day(lists["2_ticker_lists"], lambda row: f"SEC's ticker list: {row['verdict']}") | by_day(lists["4_every_month"], lambda row: f"reports: {row['said']}")
    out |= by_day(lists["6_no_row"], lambda row: "no row")
    for what, rows in lists["3_names"].items():
        out |= by_day(rows, lambda row, what=what: f"name: {what}")
    out |= {(f"press release: {row['how']}", row["released"], row["ticker"], one["key"], one["filings"]) for row in lists["3_press"] for one in row["held"]}
    out |= {("today's number: differs", row["index"], row["key"], row["filings"]) for row in lists["3_todays_numbers"]}
    out |= {("successor notice", row["key"], row["company"], row["successor_notice"]) for row in lists["4_successor_notices"]}
    out |= {("one company under two names", row["company"], tuple(sorted(row["keys"]))) for row in shape["companies_of_more_than_one_key"] if row["as_of_days_with_two_keys"]}
    out |= {("back with another company", row["key"], row["with"], row["now"]) for row in shape["back_with_another_company"]}
    out |= {("two sets on one day", row["key"], row["day"]) for row in shape["two_sets_on_one_day"]}
    out |= {("joined set", row["filings"]) for row in shape["joined_sets"]}
    out |= {("read by neither", row["filings"], day) for row in lists["5_joined"] for day in row["earlier_reports_read_by_neither"]}
    for row in lists["4_changes"]:
        out |= {("change of company", row["key"], row["earlier"], row["later"])}
        out |= {(f"change: {what}", row["key"], row["earlier"], row["later"], row[f"months_{what}"]) for what in WHAT if row[f"months_{what}"]}
    return out


def _ruling(rulings: dict, key: str, day: str) -> dict | None:
    return next((row for row in rulings.get(key, ()) if row["first_as_of"] <= day <= row["last_as_of"]), None)


def read_since(path: Path) -> set[tuple]:
    """The cases of filed_right_company_read.csv: each read against its filing since 24 Dec 2026 and let through on the owner's word."""
    with open(path, encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    for row in rows:
        if not all((row[name] or "").strip() for name in ("case", "index", "key", "as_of", "filings", "form", "filed", "accession", "evidence")):
            raise ValueError(f"{row['key']}: a case read since names its filing, and says why it is right")
    return {(row["case"], row["index"], row["key"], row["as_of"], row["filings"]) for row in rows}


def unread(cases: set, read: set, rulings: dict, calendar: list[str], since: set = frozenset()) -> list[tuple]:
    """The cases that were not read and that no ruling asks for. since: read_since's, each let through as it stands; it opens no other month."""
    read_elsewhere = {(*case[:3], case[4]) for case in read if len(case) == 5 and not case[0].startswith(("change", "press"))}
    counted = {case[:4]: case[4] for case in read if case[0].startswith("change: ")}

    def asked_for(case: tuple) -> bool:
        if case[0].startswith("change"):
            rows = rulings.get(case[1], ())
            blank, own = (sum(row["cik"] == cik and row["first_as_of"] <= day <= row["last_as_of"] for row in rows for day in calendar) for cik in ("", case[2]))
            if len(case) == 4:
                return own > 0
            was = counted.get(case[:4], 0)                                              # a month ruled blank is one fewer, one ruled to the earlier company one more
            return blank + own > 0 and was - blank <= case[4] <= was + own
        if len(case) != 5 or case[0].startswith("press"):
            return False
        ruling = _ruling(rulings, case[2], case[3])
        if ruling is None or ruling["ruling"] == "blank":
            return ruling is not None and case[0] == "no row"
        return case[4] == ruling["cik"] and (case[0] in AGREES or (*case[:3], case[4]) in read_elsewhere)

    return sorted((case for case in cases - read - since if not asked_for(case)), key=str)


def not_as_ruled(table: dict, universe: dict, rulings: dict) -> tuple[int, list[tuple]]:
    """(how many member months are ruled one by one, [(index, key, day, what is there)] of those that do not hold what was ruled)."""
    ruled = [(index, key, day, row["cik"] or None) for index in universe for day, key in sorted(universe[index]) if (row := _ruling(rulings, key, day))]
    return len(ruled), [(index, key, day, table[index].get((day, key))) for index, key, day, cik in ruled if table[index].get((day, key)) != cik]


def planted(key: str, index: str, settings, source, listed_for=None) -> tuple[dict, int]:
    """({index: the key's months alone, by the lists with its rows taken out}, how many of them are handed another set than the lists give)."""
    from research.lab import filed_figures as filed
    from research.workstreams.phase_2 import filed_figures_make as make

    listed_for = listed_for or make.listed_for
    spoiled = SimpleNamespace(today=source.today, carried=source.carried, earlier={other: rows for other, rows in source.earlier.items() if other != key})
    months = [month for month in settings.months if key in settings.members[month.label]]
    was, now = ({month.as_of.isoformat(): listed_for(key, month, lists) for month in months} for lists in (source, spoiled))
    return {index: {(day, key): filed.name_of(parts) for day, parts in now.items() if parts}}, sum(was[day] != now[day] for day in now)


def passes(new: list, held: list, plants: list) -> bool:
    """new: unread's answer. held: not_as_ruled's. plants: the red team's eight, each with `seen`."""
    return not new and not held and bool(plants) and all(one["seen"] for one in plants)


def main() -> None:
    from research.lab import filed_figures as filed
    from research.lab import paths, results, run_settings
    from research.lab0 import guard
    from research.workstreams.phase_2 import filed_figures_make as make

    guard.use_scratch(paths.scratch_db())
    table, universe = red.read_table()
    beside = sources()
    beside.calendar = calendar = sorted({day for rows in universe.values() for day, _ in rows})
    rulings, record = make.rulings(), json.loads(READ_THEN.read_text(encoding="utf-8"))
    read = cases_of(record, calendar)
    now = cases_of(screen(table, universe, beside), calendar)
    since = read_since(READ_SINCE)
    new, (ruled, wrong) = unread(now, read, rulings, calendar, since), not_as_ruled(table, universe, rulings)

    then = {(job["index"], job["key"]) for job in json.loads(PLANTED_THEN.read_text(encoding="utf-8"))["jobs"] if job["plant"] == "another company"}
    plants, by_lists = [], {}
    for index in make.INDEXES:
        settings = run_settings.for_index(index)
        source = settings.source()
        by_lists[index] = {(month.as_of.isoformat(), key): filed.name_of(parts) for month in settings.months for key in settings.members[month.label]
                           if (parts := make.listed_for(key, month, source))}
        for key in sorted(key for key in source.earlier if any(key in members for members in settings.members.values())):
            one, moved = planted(key, index, settings, source)
            if moved:
                alone = {index: {where: number for where, number in universe[index].items() if where[1] == key}}
                told = unread(cases_of(screen(one, alone, beside), calendar), read, rulings, calendar, since)
                plants.append({"index": index, "key": key, "one of the red team's eight": (index, key) in then, "member months handed another set": moved,
                               "seen": bool(told), "by": dict(Counter(case[0] for case in told))})
    theirs = [one for one in plants if one["one of the red team's eight"]]
    good = passes(new, wrong, theirs) and len(theirs) == len(then)
    before = not_as_ruled(by_lists, universe, rulings)[1]
    result = {"what": "whose filings each month hands over, held to sources the lab's lists were not made from", "the_method": __doc__, "no_return_read": True, "passes": good,
              "cases_today": dict(sorted(Counter(case[0] for case in now).items())), "cases_read_on_24_dec": dict(sorted(Counter(case[0] for case in read).items())),
              "read_then_and_gone": len(read - now), "read_since_and_let_through": sorted(now & since, key=str), "unread": len(new), "the_unread": new[:300], "member_months_ruled_one_by_one": ruled, "not_as_ruled": wrong,
              "the_red_teams_plants": theirs, "their_plants_seen": sum(one["seen"] for one in theirs), "every_other_name": [one for one in plants if one not in theirs],
              "other_names_planted_and_not_seen": [f"{one['index']} {one['key']}" for one in plants if one not in theirs and not one["seen"]],
              "the_table_as_the_lists_alone_make_it": {"not as ruled": len(before), "by name": dict(Counter(key for _, key, _, _ in before))}}
    print(results.write_new(RESULT, result, default=str).name, "PASSES" if good else "DOES NOT PASS")
    print(len(now), "cases today,", len(read), "read then;", len(new), "unread", dict(Counter(case[0] for case in new)), "; ruled", ruled, "not as ruled", len(wrong),
          "; the plant seen in", sum(one["seen"] for one in theirs), "of", len(then), "; others not seen", result["other_names_planted_and_not_seen"], "; by the lists alone", len(before))


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
