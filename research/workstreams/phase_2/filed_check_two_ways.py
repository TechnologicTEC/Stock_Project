"""
CHECK 1 OF THE FILED FIGURES: EVERY FIGURE A FEATURE WOULD BE HANDED, READ A SECOND WAY, and what the table covers. The method
and the pass rule are this text, committed before the table is made. NO RETURN IS READ, NO CALL IS MADE.

RUN AGAIN after the owner's rulings of 24 Dec 2026 on report 02b, Section 5, and this text was brought up to them before the new table was
made. The run of 23 Dec is results/filed_check_two_ways_run1.json. RUN A THIRD TIME that day, after his ruling on a figure below zero
(filed-figures-items.md, Section 6), with this text brought up to it in the same way; the run before it is _run2.

THE FIRST WAY is a feature's own: the lab's settings, a panel, a view of each month, research.lab.features.filed.figures.
THE SECOND WAY shares no code with the table: it reads SEC's facts files, by the filing day alone, and holds the rulings in code of its
own (`put_together`, `second_way`). A figure made from two others is put together here from its two readings. Read without the
rulings (points=False) it is the design's coverage count (filings_coverage.py), the code that made the design's page, on the
approved lists of tags.

COMPARED for every member month of January 2016 to May 2024, each index and each of the 40 items: whether there is a figure, and if
so its tag, its period's last day, its value, and whether it stands in for revenue; and, where there is none, whether the blank may be
read as zero. Share counts are compared before splits.

THE PASS RULE. The two agree in every member month, but for one difference that a rule explains and code can tell: RULE 1, where
the company has a report that SEC accepted after its filing day, and the two agree once the second way waits for the acceptance
day. Every other difference counts as unexplained until it has been read. One kind is marked "may be rule 9": the second way does
not know the first days of its twelve months, so it makes a figure from two halves that begin over 5 days apart and the table does
not. AND THE PAGE: for each item whose tags did not change, the share
of member months the table covers by its own tags is the design's, to the one decimal it prints, in each index and in all years
together, ONCE THE THREE RULINGS THAT CHANGE A FIGURE ARE PUT BACK: the member months that a blank for two bases, a period not yet over
or a figure below zero took away are added, and those they gave are taken out, each told by the second way read with and without
them. A difference of
one step is allowed only where rule 1 explained a member month of that item.

COUNTED, deciding nothing:
  coverage            by item, index and year, beside the old page's, and the well-known signals (filings_coverage.SIGNALS)
                      counted again from the table's items
  two bases           by item, index and year: the member months whose figure is blanked (for revenue, before a full year stands in)
  below zero          by item, index and year: the member months whose figure is blanked because it, or a piece of it, is below zero
                      in a line that can never be
  no second version   the known limit of ruling 1. By item, index and year: the member months whose figure is a twelve months put
                      together from three pieces where the part of the year before had not been given again by the figure's day, so
                      that there was nothing to compare; and what share that is of the figures put together
  an older period     member months whose figure comes from the first tag in date though a later tag (or the made figure) has one
                      in date with a newer period, by item and year
  a blank read as zero   rule 7. Of the member months with operating cash flow and no figure for a cash-flow line: how many carry
                      the mark, that the company did file a figure other than zero for the line in those twelve months
  transition reports  member months whose figure would be another, or there at all, if 10-KT and 10-QT were read

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.filed_check_two_ways
"""
from __future__ import annotations

import json
import types
from collections import defaultdict
from datetime import date
from pathlib import Path

from research.lab import filed_figures as filed
from research.workstreams.phase_2 import filed_figures_make as make
from research.workstreams.phase_2 import filings_coverage as cover

RESULT = Path(__file__).resolve().parent / "results" / "filed_check_two_ways.json"
PAGE = Path(__file__).resolve().parent / "results" / "filings_coverage.json"
CASH_LINES = ("capital_spending", "dividends_paid", "buybacks", "shares_sold", "debt_raised", "debt_repaid")
TRANSITION = {"10-KT", "10-QT"}
SINCE = date(2014, 1, 1)                                   # no figure in date in the window has a period that ended before it
OLD = {**cover.FLOWS, **cover.BALANCES}
FLOWS = [name for name, item in filed.ITEMS.items() if item.flow]
# cover.twelve_months and cover.balances, giving every period and not the newest known on each day alone
_ALL = {**vars(cover), "_steps": lambda ready: ready}
every_twelve = types.FunctionType(cover.twelve_months.__code__, _ALL)
every_balance = types.FunctionType(cover.balances.__code__, _ALL)


def _facts_in(facts: dict, tag: str, unit: str, *, accepted=None, forms=None, points=True) -> list[dict]:
    """One tag's facts, `filed` being the day waited for; with the rulings, none whose period ends after it."""
    taxonomy, name = tag.split(":") if ":" in tag else ("us-gaap", tag)
    found = ((facts["facts"].get(taxonomy) or {}).get(name) or {}).get("units", {}).get(unit, [])
    if forms:
        found = [dict(row, form="10-Q") if (row.get("form") or "").split("/")[0] in forms else row for row in found]
    got = cover.rows_of({"facts": {taxonomy: {name: {"units": {unit: found}}}}}, taxonomy, name, unit)
    if accepted:
        got = [dict(row, filed=max(row["filed"], accepted.get(row["accn"], date.min).isoformat())) for row in got]
    return [row for row in got if row["filed"] >= row["end"]] if points else got


def put_together(rows: list[dict], never: bool = False) -> list[tuple]:
    """[(day known, period end, value or None where a ruling blanks it, is it a full year as filed, was there a second version, the
    ruling or None)]: of every way to the twelve months to a day, the one public first. never: a line that can never be below zero."""
    given = defaultdict(list)
    for row in rows:
        if row.get("start"):
            given[(cover._day(row["start"]), cover._day(row["end"]))].append(row)
    first = {period: min(found, key=lambda row: row["filed"]) for period, found in given.items()}
    years = [period for period in first if 350 <= (period[1] - period[0]).days <= 380]
    parts = [period for period in first if 75 <= (period[1] - period[0]).days <= 290]
    best: dict = {}

    def offer(known: str, order: tuple, end: date, value, whole: bool, second, amounts: list) -> None:
        why = "two bases" if value is None else "below zero" if never and any(amount < 0 for amount in [value, *amounts]) else None
        if (end, whole) not in best or (known, order) < best[(end, whole)][0]:
            best[(end, whole)] = ((known, order), (cover._day(known), end, None if why else value, whole, second, why))

    for one in years:
        offer(first[one]["filed"], (abs((one[1] - one[0]).days - 364), one[0]), one[1], float(first[one]["val"]), True, None, [])
    for now in parts:
        for then in parts:
            if not 355 <= (now[1] - then[1]).days <= 373:
                continue
            for whole in years:
                if not (-4 <= (now[0] - whole[1]).days <= 6 and abs((then[0] - whole[0]).days) <= 5):
                    continue
                three = [first[whole], first[now], first[then]]
                known = max(row["filed"] for row in three)
                again = [row for row in given[then] if row is not first[then] and row["filed"] <= known
                         and (row["accn"] != first[then]["accn"] or row["val"] != first[then]["val"])]
                old = float(first[then]["val"])
                sizes = [abs(float(row["val"]) - old) / max(abs(float(row["val"])), abs(old)) for row in again if float(row["val"]) != old]
                value = None if any(size > 0.1 + 1e-9 for size in sizes) else float(three[0]["val"]) + float(three[1]["val"]) - old
                order = (abs((now[1] - then[1]).days - 365), abs((now[0] - whole[1]).days - 1), then[0], now[0], whole[0])
                offer(known, order, now[1], value, False, bool(again), [float(row["val"]) for row in three])
    return [one for _, one in best.values()]


def second_reading(facts: dict, accepted: dict | None = None, *, forms=None, points: bool = True) -> dict:
    """{item: [(tag, [(day known, period end, value, is it a full year as filed, was there a second version, the ruling that blanks
    it)])]}: every period, the made figures last. accepted: wait for these acceptance days too (None: by the filing day alone). forms:
    report forms read as well. points: by the owner's rulings of 24 Dec 2026 on two bases, on a period not yet over and on a figure below
    zero; False: as the design's page was made."""
    kept: dict = {}
    listed = {tag for name in filed.NEVER_BELOW_ZERO for tag in filed.ITEMS[name].tags}

    def read(tag: str, item) -> list[tuple]:
        if (tag, item.flow) not in kept:
            found = _facts_in(facts, tag, item.unit, accepted=accepted, forms=forms, points=points)
            never = points and tag in listed
            if not item.flow:
                got = [(day, end, None, False, None, "below zero") if never and value < 0 else (day, end, value, False, None, None) for day, end, value in every_balance(found)]
            elif points:
                got = put_together(found, never)
            else:
                years = [row for row in found if row.get("start") and 350 <= (cover._day(row["end"]) - cover._day(row["start"])).days <= 380]
                whole = {(known, end, value) for known, end, value in every_twelve(years)}
                got = [(*one, one in whole, None, None) for one in every_twelve(found)]
            kept[(tag, item.flow)] = [one for one in got if one[1] >= SINCE]
        return kept[(tag, item.flow)]

    out = {}
    for name, item in filed.ITEMS.items():
        out[name] = [(tag, read(tag, item)) for tag in item.tags]
        if item.parts:
            out[name] += [(label, _of_two(read(a, item), read(b, item), item.parts.sign, points and name in filed.NEVER_BELOW_ZERO)) for label, a, b in item.parts.labels()]
    return out


def _of_two(firsts: list[tuple], seconds: list[tuple], sign: int, never: bool) -> list[tuple]:
    best: dict = {}
    for x in firsts:
        for y in seconds:
            if x[1] == y[1]:
                compared = [one for one in (x[4], y[4]) if one is not None]
                value, why = None if None in (x[2], y[2]) else x[2] + sign * y[2], next((word for word in ("two bases", "below zero") if word in (x[5], y[5])), None)
                if never and value is not None and value < 0:
                    value, why = None, "below zero"
                made = (max(x[0], y[0]), x[1], value, x[3] and y[3], all(compared) if compared else None, why)
                if (made[1], made[3]) not in best or made[0] < best[(made[1], made[3])][0]:
                    best[(made[1], made[3])] = made
    return list(best.values())


def newest_of(rows: list[tuple], day: date, *, max_age: int, years_only: bool = False) -> tuple | None:
    """(period end, value or None where it is blanked, a full year as filed, second version, the ruling that blanks it) of the newest
    period known on the day, as first made public."""
    there = [one for one in rows if one[0] <= day and (day - one[1]).days <= max_age and (one[3] or not years_only)]
    if not there:
        return None
    end = max(one[1] for one in there)
    return min((one for one in there if one[1] == end), key=lambda one: (one[2] is None, one[0], not one[3]))[1:]


def _pick(rows: list, own: int, day: date, *, max_age: int, years_only: bool = False) -> tuple | None:
    """(tag, *newest_of's answer): the first of the `own` tags that has anything in date, blanked or not, else the newest made figure."""
    for tag, found in rows[:own]:
        got = newest_of(found, day, max_age=max_age, years_only=years_only)
        if got:
            return tag, *got
    made = [(tag, *got) for tag, found in rows[own:] if (got := newest_of(found, day, max_age=max_age, years_only=years_only))]
    return max(made, key=lambda one: one[1]) if made else None                    # the first of the newest: max keeps the first


def _in_date(reading: dict, name: str, day: date) -> tuple | None:
    return _pick(reading[name], len(filed.ITEMS[name].tags), day, max_age=200)


def why_blank(reading: dict, name: str, day: date) -> str | None:
    """The ruling that blanks the item's figure, "two bases" or "below zero", before a full year stands in for a revenue; or None."""
    got = _in_date(reading, name, day)
    return got[5] if got else None


def is_blanked(reading: dict, name: str, day: date) -> bool:
    return why_blank(reading, name, day) is not None


def no_second_version(reading: dict, name: str, day: date) -> bool:
    got = _in_date(reading, name, day)
    return got is not None and got[2] is not None and got[4] is False


def second_way(reading: dict, name: str, day: date) -> tuple | None:
    """(tag, period end, value, stands in) by the approved rules, or None."""
    got = _in_date(reading, name, day)
    if got and got[2] is not None:
        return *got[:3], False
    if name == "revenue":
        rows = [one for one in reading[name] if got is None or one[0] == got[0]]                          # a blanked one: the same tag's alone
        got = _pick(rows, len(rows), day, max_age=400, years_only=True)
        return (*got[:3], True) if got else None
    if name == "gross_profit" and got is None and not is_blanked(reading, "revenue", day):
        revenue = second_way(reading, "revenue", day)
        if revenue and revenue[3]:
            of_it = [(tag, found) for tag, found in reading[name] if tag.startswith(revenue[0] + " less ")]
            for tag, found in of_it:
                there = [one for one in found if one[0] <= day and one[1] == revenue[1] and one[3]]
                if there:
                    return tag, revenue[1], min(there, key=lambda one: one[0])[2], True
    return None


def older_than_a_later_tag(reading: dict, name: str, day: date) -> bool:
    ends = [got[0] if got else None for got in (newest_of(found, day, max_age=200) for _, found in reading[name])]
    first = next((k for k, end in enumerate(ends) if end), None)
    if first is None or first >= len(filed.ITEMS[name].tags):
        return False
    return any(end and end > ends[first] for end in ends[first + 1:])


def not_zero(facts: dict, accepted: dict | None = None) -> dict:
    """{item: {period end: the first day a figure other than zero was public for it}}, under any tag of its old list or of its new one."""
    out: dict = {}
    for name, item in filed.ITEMS.items():
        out[name] = {}
        for tag in dict.fromkeys(OLD.get(name, ()) + item.tags):
            for row in _facts_in(facts, tag, item.unit, accepted=accepted):
                if row["val"]:
                    end, day = cover._day(row["end"]), cover._day(row["filed"])
                    out[name][end] = min(day, out[name].get(end, day))
    return out


def filed_but_blank(known: dict, name: str, day: date, cash_end: date) -> bool:
    """Whether a figure other than zero was public by the day for the line, for a period that ended in the twelve months to `cash_end`.
    known: not_zero's answer."""
    return any(public <= day and 0 <= (cash_end - end).days < 365 for end, public in known[name].items())


def may_be_zero(reading: dict, known: dict, name: str, day: date) -> bool:
    """Rule 7 with the mark: a blank that nothing blanked, beside an operating cash flow, with nothing filed in its twelve months."""
    if name == "operating_cash_flow" or is_blanked(reading, name, day) or second_way(reading, name, day) is not None:
        return False
    cash = second_way(reading, "operating_cash_flow", day)
    return cash is not None and not filed_but_blank(known, name, day, cash[1])


def one_set(job: tuple) -> dict:
    parts, days = job
    facts, accepted = make.read_parts(parts)
    if facts is None:
        return {}
    every = [row for taxonomy in facts["facts"].values() for node in taxonomy.values() for rows in node["units"].values() for row in rows]
    plain, before = second_reading(facts), second_reading(facts, points=False)
    known = not_zero(facts)
    late = any(row["accn"] in accepted and accepted[row["accn"]].isoformat() > row["filed"] for row in every)
    waits, known_later = (second_reading(facts, accepted), not_zero(facts, accepted)) if late else (None, None)
    changed = second_reading(facts, forms=TRANSITION) if any((row.get("form") or "").split("/")[0] in TRANSITION for row in every) else None
    out = {}
    for day in days:
        got = {name: second_way(plain, name, day) for name in filed.ITEMS}
        old = {name: second_way(before, name, day) for name in filed.ITEMS}
        out[day] = {"plain": got, "waits": {name: other for name in filed.ITEMS if (other := second_way(waits, name, day)) != got[name]} if waits else {},
                    "old own tag": [name for name in filed.ITEMS if old[name] and not old[name][3] and old[name][0] in filed.ITEMS[name].tags],
                    "own tag": [name for name in filed.ITEMS if got[name] and not got[name][3] and got[name][0] in filed.ITEMS[name].tags],
                    "may be zero": [name for name in filed.ITEMS if may_be_zero(plain, known, name, day)],
                    "may be zero, waiting": [name for name in filed.ITEMS if may_be_zero(waits, known_later, name, day)] if waits else None,
                    "two bases": [name for name in FLOWS if why_blank(plain, name, day) == "two bases"],
                    "below zero": [name for name in filed.ITEMS if why_blank(plain, name, day) == "below zero"],
                    "no second version": [name for name in FLOWS if no_second_version(plain, name, day)],
                    "put together": [name for name in FLOWS if (one := _in_date(plain, name, day)) and one[2] is not None and one[4] is not None],
                    "older": [name for name in filed.ITEMS if older_than_a_later_tag(plain, name, day)],
                    "transition": [name for name in filed.ITEMS if second_way(changed, name, day) != got[name]] if changed else []}
    return out


COUNTED = ("two bases", "below zero", "no second version", "put together", "older", "transition")
NOTHING = {"plain": {name: None for name in filed.ITEMS}, "waits": {}, "may be zero": [], "may be zero, waiting": None, "own tag": [], "old own tag": [],
           **{word: [] for word in COUNTED}}
_SETTINGS: dict = {}


def first_way(job: tuple) -> dict:
    """{(day, key): ({item: (tag, period end, value, stands in)}, the items whose blank may be a zero)} for some months of one index,
    through the lab's own view."""
    index, labels = job
    from research.lab import run_settings
    from research.lab.features import filed as helper

    if index not in _SETTINGS:
        _SETTINGS.clear()
        settings = run_settings.for_index(index)
        _SETTINGS[index] = (settings, settings.lab_tables("filed_figures", "filed_for", "market_caps"))
    settings, tables = _SETTINGS[index]
    months = [month for month in settings.months_in() if month.label in labels]
    panel = settings.panel(months, source=_NoSplits(), tables=tables)
    out: dict = {}
    for month in months:
        view = panel.at(month.as_of)
        caps = helper.market_caps(view)
        for key in view.keys():
            out[(month.as_of, key)] = ({"market_cap": True} if caps[key] == caps[key] else {}, set())
        for item in filed.ITEMS:
            for row in helper.figures(view, item).itertuples():
                if row.value == row.value:
                    out[(month.as_of, row.Index)][0][item] = (row.tag, row.period_end, row.value, row.stands_in)
                if row.may_be_zero:
                    out[(month.as_of, row.Index)][1].add(item)
        panel.forget(month.as_of)
    return out


class _NoSplits:
    """A source that hands over a name with no splits: share counts are compared as filed."""

    @staticmethod
    def name(key, as_of, entry):
        return types.SimpleNamespace(splits=())


def alike(one, other) -> bool:
    if one is None or other is None:
        return one is other
    return one[0] == other[0] and one[1] == other[1] and abs(one[2] - other[2]) <= 1e-6 * max(1.0, abs(one[2])) and bool(one[3]) == bool(other[3])


def main() -> None:
    from concurrent.futures import ProcessPoolExecutor

    from research.lab import company_numbers as numbers
    from research.lab import paths, results, run_settings
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    rows, jobs, months_of = [], defaultdict(set), {}
    for index in make.INDEXES:
        settings = run_settings.for_index(index)
        source, months = settings.source(), settings.months_in()
        months_of[index] = [month.label for month in months]
        for month in months:
            for key in settings.members[month.label]:
                parts = tuple(numbers.filings_for(key, month.as_of, month.entry, source.today, source.earlier, source.carried))
                rows.append((index, month.label[:4], key, parts, month.as_of))
                if parts:
                    jobs[parts].add(month.as_of)
    asked = [(parts, sorted(days)) for parts, days in jobs.items()]
    thirds = [(index, frozenset(labels[k::3])) for index, labels in months_of.items() for k in range(3)]
    with ProcessPoolExecutor(make.WORKERS, initializer=cover.start_worker) as light:
        second = dict(zip([job[0] for job in asked], light.map(one_set, asked, chunksize=8)))
    handed: dict = {}
    with ProcessPoolExecutor(len(thirds), initializer=cover.start_worker) as heavy:                   # each holds a whole table: after the others are gone
        for (index, _), got in zip(thirds, heavy.map(first_way, thirds)):
            handed.update({(index, *where): found for where, found in got.items()})

    total, count = defaultdict(int), defaultdict(int)
    unexplained, explained = [], defaultdict(int)
    for index, year, key, parts, day in rows:
        (mine, zeros), other = handed[(index, day, key)], second.get(parts, {}).get(day) or NOTHING
        have = set(mine)
        for where in ((index, year), (index, "all")):
            total[where] += 1
            for name in have:
                count[("covered", name, *where)] += 1
                if name in filed.ITEMS and mine[name][0] in filed.ITEMS[name].tags and not mine[name][3]:
                    count[("own tag", name, *where)] += 1
                if name in filed.ITEMS and mine[name][3]:
                    count[("stands in", name, *where)] += 1
            for name in set(other["old own tag"]) - set(other["own tag"]):
                count[("put back", name, *where)] += 1
            for name in set(other["own tag"]) - set(other["old own tag"]):
                count[("put back", name, *where)] -= 1
            for signal, inputs in cover.SIGNALS.items():
                count[("signal", signal, *where)] += cover.covered(inputs, have)
            for word in COUNTED:
                for name in other[word]:
                    count[(word, name, *where)] += 1
            for name in CASH_LINES:
                blank = "operating_cash_flow" in have and name not in have
                count[("blank beside a cash flow", name, *where)] += blank
                count[("marked", name, *where)] += blank and name not in zeros
        for name in filed.ITEMS:
            a, b = mine.get(name), other["plain"][name]
            if not alike(a, b):
                if name in other["waits"] and alike(a, other["waits"][name]):
                    explained[("rule 1", name, index)] += 1
                elif filed.ITEMS[name].flow and b and b[0] in filed.ITEMS[name].made and (a is None or a[0] in filed.ITEMS[name].made):
                    unexplained.append({"index": index, "key": key, "day": day, "item": name, "handed": a, "second way": b, "may be": "rule 9"})
                else:
                    unexplained.append({"index": index, "key": key, "day": day, "item": name, "handed": a, "second way": b})
            if (name in zeros) != (name in other["may be zero"]):
                if other["may be zero, waiting"] is not None and (name in zeros) == (name in other["may be zero, waiting"]):
                    explained[("rule 1, a blank read as zero", name, index)] += 1
                else:
                    unexplained.append({"index": index, "key": key, "day": day, "item": name, "may be zero, handed": name in zeros, "second way": name in other["may be zero"]})

    page = json.loads(PAGE.read_text(encoding="utf-8"))
    years = sorted({year for _, year in total})

    def table(word: str, names, of: str | None = None) -> dict:
        def share(name, index, year):
            whole = count[(of, name, index, year)] if of else total[(index, year)]
            return round(100.0 * count[(word, name, index, year)] / whole, 1) if whole else None
        return {name: {index: {year: share(name, index, year) for year in years} for index in make.INDEXES} for name in names}

    unchanged = [name for name, tags in OLD.items() if name in filed.ITEMS and tuple(tags) == filed.ITEMS[name].tags]
    off_the_page = []
    for name in unchanged:
        for index in make.INDEXES:
            back = count[("put back", name, index, "all")]
            now = round(100.0 * (count[("own tag", name, index, "all")] + back) / total[(index, "all")], 1)
            if now != page["at_200_days"][name][index]["all"]:
                off_the_page.append({"item": name, "index": index, "page": page["at_200_days"][name][index]["all"], "table": now, "member months put back": back,
                                     "rule 1": explained.get(("rule 1", name, index), 0)})
    not_the_page = [one for one in off_the_page if not one["rule 1"] or abs(one["page"] - one["table"]) > 0.11]
    result = {"what": "every figure a feature would be handed, read a second way; the method is the script's own text", "the_method": __doc__, "no_return_read": True,
              "member_months": {f"{index} {year}": n for (index, year), n in sorted(total.items())}, "compared": len(rows) * len(filed.ITEMS),
              "passes": not unexplained and not not_the_page, "explained": {" | ".join(what): n for what, n in sorted(explained.items())},
              "unexplained": len(unexplained), "unexplained_rows": unexplained[:400],
              "items_whose_tags_did_not_change": unchanged, "off_the_page": off_the_page, "off_the_page_and_not_by_rule_1": not_the_page,
              "put_back_member_months": {name: {index: count[("put back", name, index, "all")] for index in make.INDEXES} for name in unchanged},
              "covered": table("covered", [*filed.ITEMS, "market_cap"]), "by_its_own_tags": table("own tag", filed.ITEMS), "stands_in": table("stands in", ("revenue", "gross_profit")),
              "signals": table("signal", cover.SIGNALS), "blank_for_two_bases": table("two bases", FLOWS), "blank_below_zero": table("below zero", sorted(filed.NEVER_BELOW_ZERO)),
              "blank_below_zero_member_months": {name: {index: count[("below zero", name, index, "all")] for index in make.INDEXES} for name in filed.ITEMS if any(count[("below zero", name, index, "all")] for index in make.INDEXES)}, "no_second_version": table("no second version", FLOWS),
              "no_second_version_of_those_put_together": table("no second version", FLOWS, of="put together"), "older_period": table("older", filed.ITEMS),
              "blank_beside_a_cash_flow": table("blank beside a cash flow", CASH_LINES), "of_them_marked": table("marked", CASH_LINES),
              "transition_reports": table("transition", filed.ITEMS)}
    print(results.write_new(RESULT, result, default=str).name, "PASSES" if result["passes"] else "DOES NOT PASS")
    print(result["compared"], "compared; explained", result["explained"], "; unexplained", len(unexplained), "; off the page", len(off_the_page), len(not_the_page))


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
