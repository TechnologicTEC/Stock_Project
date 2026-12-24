"""
CHECK 1 OF THE FILED FIGURES: EVERY FIGURE A FEATURE WOULD BE HANDED, READ A SECOND WAY, and what the table covers. The method
and the pass rule are this text, committed before the table is made. NO RETURN IS READ, NO CALL IS MADE.

RUN AGAIN after the owner's rulings of 24 Dec 2026 on report 02b, Section 5, and this text was brought up to them before the new table was
made. The run of 23 Dec is results/filed_check_two_ways_run1.json. RUN A THIRD TIME that day, after his ruling on a figure below zero
(filed-figures-items.md, Section 6), with this text brought up to it in the same way; the run before it is _run2. RUN A FOURTH TIME that
day, after the decisions on the red team's review and on the check of WS-02 (filed-figures-design.md, rules 14 to 19): the year before is
compared too, which it never was, and rules 14, 15, 17 and 19 are held in this file's own code. The names of the other tags are the rule
itself and are the lab's one list (research.lab.filed_other_tags). The run before is _run3.

WHAT IT SHOWS AND WHAT IT CANNOT. The second way was written by the same hand as the table and has its tolerances, order of choice, 10% measure
and forms. So "none different" shows that two typings of one reading agree. It does not show that the reading is the words': the red team's
reader is for that (filed_second_compare.py). It takes a month's filings from the same lists and rulings as the table, so a name with another
company's agrees with itself: check 6 is for that. And it reads by the filing day, so a maker that left out SEC's acceptance days would
pass: a unit test holds that.

THE FIRST WAY is a feature's own: the lab's settings, a panel, a view of each month, research.lab.features.filed.figures.
THE SECOND WAY shares no code with the table: it reads SEC's facts files, by the filing day alone, and holds the rulings in code of its
own (`put_together`, `second_way`). A figure made from two others is put together here from its two readings. Read without the
rulings (points=False) it is the design's coverage count (filings_coverage.py), the code that made the design's page, on the
approved lists of tags.

COMPARED for every member month of January 2016 to May 2024, each index and each of the 40 items: whether there is a figure, and if
so its tag, its period's last day, its value, whether it stands in for revenue and the figure a year before, or that there is none; and,
where there is none, whether the blank may be read as zero. Share counts are compared before splits.

THE PASS RULE. The two agree in every member month, but for one difference that a rule explains and code can tell: RULE 1, where
the company has a report that SEC accepted after its filing day, and the two agree once the second way waits for the acceptance
day. Every other difference counts as unexplained until it has been read. ONE FIGURE HAS BEEN, and is let through on the owner's word (24 Dec 2026), with
both its values held: filed_differences_read.csv, by filed_cases_read.py. The run that listed it did not pass, and is kept as _run4. One kind is marked "may be rule 9": the second way does
not know the first days of its twelve months, so it makes a figure from two halves that begin over 5 days apart and the table does
not. AND THE PAGE: for each item whose tags did not change, the share
of member months the table covers by its own tags is the design's, to the one decimal it prints, in each index and in all years
together, ONCE THE THREE RULINGS THAT CHANGE A FIGURE ARE PUT BACK: the member months that a blank for two bases, a period not yet over
or a figure below zero took away are added, and those they gave are taken out, each told by the second way read with and without
them. So are the months of rule 16, by the company the lists gave them, which the page was made on. A difference of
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
  the year before     by item, index and year: the member months with one; those where rule 15 blanks it; and for the two share counts, which it
                      does not cover, how many it would have blanked

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.filed_check_two_ways
"""
from __future__ import annotations

import itertools
import json
import types
from collections import defaultdict
from datetime import date
from pathlib import Path

from research.lab import filed_figures as filed
from research.lab.filed_other_tags import OTHER_TAGS
from research.workstreams.phase_2 import filed_cases_read as read
from research.workstreams.phase_2 import filed_figures_make as make
from research.workstreams.phase_2 import filings_coverage as cover

RESULT = Path(__file__).resolve().parent / "results" / "filed_check_two_ways.json"
PAGE = Path(__file__).resolve().parent / "results" / "filings_coverage.json"
CASH_LINES = ("capital_spending", "dividends_paid", "buybacks", "shares_sold", "debt_raised", "debt_repaid")
TRANSITION = {"10-KT", "10-QT"}
SINCE = date(2013, 1, 1)                                   # no figure in date in the window, and no year before one, has a period that ended before it
THE_DEBT = ("long_term_debt", "long_term_debt_total", "debt_due_in_a_year", "short_term_borrowings", "current_debt_all")
CAN_HAVE_NONE = {*THE_DEBT, "debt_raised", "debt_repaid", "buybacks", "shares_sold", "dividends_paid", "preferred_stock", "minority_interest", "goodwill",
                 "inventory", "short_term_investments", "research_and_development"}                    # of its own, and not the table's list
PAID = "an interest cost above zero"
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


class MadeOf:
    """What one figure was made of: [(+1 or -1, every filing's row for one exact period)]. `far_since`: the first day on which the figure made
    again from the row last filed for each period, by that day, is over 10% from the one first made; "" where there is none."""

    def __init__(self, *pieces):
        self.pieces, self._far = list(pieces), None

    def with_the_other(self, sign: int, other: MadeOf) -> MadeOf:
        return MadeOf(*self.pieces, *[(sign * its, rows) for its, rows in other.pieces])

    def far_since(self) -> str:
        if self._far is None:
            firsts = [min(rows, key=lambda row: row["filed"]) for _, rows in self.pieces]
            made, known = sum(sign * float(row["val"]) for (sign, _), row in zip(self.pieces, firsts)), max((row["filed"] for row in firsts), default="")
            self._far = ""
            for day in sorted({row["filed"] for _, rows in self.pieces for row in rows if row["filed"] >= known}):
                last = [max(row["filed"] for row in rows if row["filed"] <= day) for _, rows in self.pieces]
                newest = [{float(row["val"]) for row in rows if row["filed"] == its} for (_, rows), its in zip(self.pieces, last)]
                ways = [way for way in itertools.product(*newest) if any(value != float(row["val"]) for value, row in zip(way, firsts))]
                sums = [sum(sign * value for (sign, _), value in zip(self.pieces, way)) for way in ways]
                if any(abs(one - made) > (0.1 + 1e-9) * max(abs(one), abs(made)) for one in sums):
                    self._far = day
                    break
        return self._far


def put_together(rows: list[dict], never: bool = False) -> list[tuple]:
    """[(day known, period end, value or None where a ruling blanks it, is it a full year as filed, was there a second version, the
    ruling or None, MadeOf)]: of every way to the twelve months to a day, the one public first. never: a line that can never be below zero."""
    given = defaultdict(list)
    for row in rows:
        if row.get("start"):
            given[(cover._day(row["start"]), cover._day(row["end"]))].append(row)
    first = {period: min(found, key=lambda row: row["filed"]) for period, found in given.items()}
    years = [period for period in first if 350 <= (period[1] - period[0]).days <= 380]
    parts = [period for period in first if 75 <= (period[1] - period[0]).days <= 290]
    best: dict = {}

    def offer(known: str, order: tuple, end: date, value, whole: bool, second, amounts: list, *made_of) -> None:
        why = "two bases" if value is None else "below zero" if never and any(amount < 0 for amount in [value, *amounts]) else None
        if (end, whole) not in best or (known, order) < best[(end, whole)][0]:
            best[(end, whole)] = ((known, order), (cover._day(known), end, None if why else value, whole, second, why, MadeOf(*made_of)))

    for one in years:
        offer(first[one]["filed"], (abs((one[1] - one[0]).days - 364), one[0]), one[1], float(first[one]["val"]), True, None, [], (1, given[one]))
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
                offer(known, order, now[1], value, False, bool(again), [float(row["val"]) for row in three], (1, given[whole]), (1, given[now]), (-1, given[then]))
    return [one for _, one in best.values()]


def second_reading(facts: dict, accepted: dict | None = None, *, forms=None, points: bool = True) -> dict:
    """{item: [(tag, [(day known, period end, value, is it a full year as filed, was there a second version, the ruling that blanks
    it, MadeOf)])]}: every period, the made figures last. accepted: wait for these acceptance days too (None: by the filing day alone).
    forms: report forms read as well. points: by the owner's rulings of 24 Dec 2026 on two bases, on a period not yet over and on a figure
    below zero; False: as the design's page was made, and then with no MadeOf."""
    kept: dict = {}
    listed = {tag for name in filed.NEVER_BELOW_ZERO for tag in filed.ITEMS[name].tags}

    def read(tag: str, item) -> list[tuple]:
        if (tag, item.flow) not in kept:
            found = _facts_in(facts, tag, item.unit, accepted=accepted, forms=forms, points=points)
            never = points and tag in listed
            if not item.flow:
                of_the_day = defaultdict(list)
                for row in found:
                    of_the_day[cover._day(row["end"])].append(row)
                got = [(day, end, *((None, False, None, "below zero") if never and value < 0 else (value, False, None, None)), MadeOf((1, of_the_day[end])))
                       for day, end, value in every_balance(found)]
            elif points:
                got = put_together(found, never)
            else:
                years = [row for row in found if row.get("start") and 350 <= (cover._day(row["end"]) - cover._day(row["start"])).days <= 380]
                whole = {(known, end, value) for known, end, value in every_twelve(years)}
                got = [(*one, one in whole, None, None, MadeOf()) for one in every_twelve(found)]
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
                made = (max(x[0], y[0]), x[1], value, x[3] and y[3], all(compared) if compared else None, why, x[6].with_the_other(sign, y[6]))
                if (made[1], made[3]) not in best or made[0] < best[(made[1], made[3])][0]:
                    best[(made[1], made[3])] = made
    return list(best.values())


def newest_of(rows: list[tuple], day: date, *, max_age: int, years_only: bool = False) -> tuple | None:
    """(period end, value or None where it is blanked, a full year as filed, second version, the ruling that blanks it, MadeOf) of the
    newest period known on the day, as first made public."""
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


def year_before(reading: dict, name: str, day: date, got: tuple | None) -> tuple[float | None, str | None]:
    """(the figure a year before second_way's answer `got`, or None; why): rule 4, the same tag's nearest to 365 days before among those 355
    to 373 before, as first filed; and rule 15, None and "filed again". A share count is let stand, and told."""
    near = [] if got is None else [one for one in dict(reading[name])[got[0]] if one[0] <= day and 355 <= (got[1] - one[1]).days <= 373]
    if not near:
        return None, None
    one = min(near, key=lambda one: (abs((got[1] - one[1]).days - 365), one[2] is None, one[0], not one[3]))
    if one[2] is None or not "" < one[6].far_since() <= day.isoformat():
        return one[2], None
    return (one[2], "a share count filed again") if filed.ITEMS[name].unit == "shares" else (None, "filed again")


def same_before(one: float | None, other: float | None) -> bool:
    return one is other if one is None or other is None else abs(one - other) <= 1e-6 * max(1.0, abs(one))


def older_than_a_later_tag(reading: dict, name: str, day: date) -> bool:
    ends = [got[0] if got else None for got in (newest_of(found, day, max_age=200) for _, found in reading[name])]
    first = next((k for k, end in enumerate(ends) if end), None)
    if first is None or first >= len(filed.ITEMS[name].tags):
        return False
    return any(end and end > ends[first] for end in ends[first + 1:])


def not_zero(facts: dict, accepted: dict | None = None) -> dict:
    """{item: {period end: the first day a figure other than zero was public for it}}, under any tag of its old list, of its new one or of the
    other tags of the line (rule 17), and from the group's equity beside the parent's and cash with investments beside cash; and the same
    for an interest cost above zero (PAID)."""
    out: dict = {PAID: {}}
    for name, item in filed.ITEMS.items():
        out[name] = {}
        for tag in dict.fromkeys(OLD.get(name, ()) + item.tags + OTHER_TAGS.get(name, ())):
            for row in _facts_in(facts, tag, item.unit, accepted=accepted):
                if row["val"]:
                    end, day = cover._day(row["end"]), cover._day(row["filed"])
                    out[name][end] = min(day, out[name].get(end, day))
                    if name == "interest_expense" and row["val"] > 0:
                        out[PAID][end] = min(day, out[PAID].get(end, day))
    group, parent = ("StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest", "StockholdersEquity")
    for name, one, other, holds in (("minority_interest", group, parent, lambda a, b: a != b),
                                    ("short_term_investments", "CashCashEquivalentsAndShortTermInvestments", "CashAndCashEquivalentsAtCarryingValue", lambda a, b: a > b),
                                    ("short_term_investments", "CashCashEquivalentsAndShortTermInvestments", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents", lambda a, b: a > b)):
        a, b = ({end: (day, value) for day, end, value in every_balance(_facts_in(facts, tag, "USD", accepted=accepted))} for tag in (one, other))
        for end in set(a) & set(b):
            if holds(a[end][1], b[end][1]):
                day = max(a[end][0], b[end][0])
                out[name][end] = min(day, out[name].get(end, day))
    return out


def filed_but_blank(known: dict, name: str, day: date, cash_end: date) -> bool:
    """Whether a figure other than zero was public by the day for the line, for a period that ended in the twelve months to `cash_end`, or
    for a balance on a day up to 374 days before it. known: not_zero's answer."""
    most = 364 if name == PAID or filed.ITEMS[name].flow else 374
    return any(public <= day and 0 <= (cash_end - end).days <= most for end, public in known[name].items())


def may_be_zero(reading: dict, known: dict, name: str, day: date) -> bool:
    """Rules 7 and 14: a blank that nothing blanked, of an item a company can have none of, beside an operating cash flow, with nothing filed
    in its twelve months. And for a debt item, not where none of the five has a figure and an interest cost was filed in them."""
    if name not in CAN_HAVE_NONE or is_blanked(reading, name, day) or second_way(reading, name, day) is not None:
        return False
    cash = second_way(reading, "operating_cash_flow", day)
    if cash is None or filed_but_blank(known, name, day, cash[1]):
        return False
    return not (name in THE_DEBT and filed_but_blank(known, PAID, day, cash[1]) and not any(second_way(reading, debt, day) for debt in THE_DEBT))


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
        a_year_before = {name: year_before(plain, name, day, got[name]) for name in filed.ITEMS}
        out[day] = {"plain": got, "waits": {name: other for name in filed.ITEMS if (other := second_way(waits, name, day)) != got[name]} if waits else {},
                    "before": {name: value for name, (value, _) in a_year_before.items()},
                    "before, waiting": {name: year_before(waits, name, day, second_way(waits, name, day))[0] for name in filed.ITEMS} if waits else {},
                    "year before filed again": [name for name, (_, why) in a_year_before.items() if why == "filed again"],
                    "share count filed again": [name for name, (_, why) in a_year_before.items() if why == "a share count filed again"],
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


COUNTED = ("two bases", "below zero", "no second version", "put together", "older", "transition", "year before filed again", "share count filed again")
NOTHING = {"plain": {name: None for name in filed.ITEMS}, "waits": {}, "before": {}, "before, waiting": {}, "may be zero": [], "may be zero, waiting": None, "own tag": [], "old own tag": [],
           **{word: [] for word in COUNTED}}
_SETTINGS: dict = {}


def first_way(job: tuple) -> dict:
    """{(day, key): ({item: (tag, period end, value, stands in, the year before or None)}, the items whose blank may be a zero)} for some
    months of one index, through the lab's own view."""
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
                    out[(month.as_of, row.Index)][0][item] = (row.tag, row.period_end, row.value, row.stands_in, row.before if row.before == row.before else None)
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


def differences(mine: dict, zeros: set, other: dict) -> list[tuple]:
    """[(item, "the figure", "the year before" or "may be zero", does rule 1 explain it)] of one name in one month. mine and zeros:
    first_way's answer. other: one_set's for the day. A year before is compared where the figures are the same."""
    out = []
    for name in filed.ITEMS:
        a, b, waits = mine.get(name), other["plain"][name], other["waits"].get(name, other["plain"][name])
        if not alike(a, b):
            out.append((name, "the figure", name in other["waits"] and alike(a, waits)))
        elif a is not None and not same_before(a[4], other["before"].get(name)):
            out.append((name, "the year before", name in other["before, waiting"] and same_before(a[4], other["before, waiting"][name])))
        if (name in zeros) != (name in other["may be zero"]):
            waiting = other["may be zero, waiting"]
            out.append((name, "may be zero", waiting is not None and (name in zeros) == (name in waiting)))
    return out


def asked_of(index: str, parts: tuple, day: date, name: str, what: str, mine: dict, zeros: set, other: dict) -> dict:
    """What filed_cases_read.case_of is asked of one of differences' answers: both sides' own value."""
    a, b = mine.get(name), other["plain"][name]
    lab, second = {read.FIGURE: (a and a[2], b and b[2]), read.BEFORE: (a and a[4], other["before"].get(name)), read.ZERO: (name in zeros, name in other["may be zero"])}[what]
    return {"index": index, "filings": filed.name_of(parts), "day": day, "item": name, "what": what, "lab": lab, "other": second}


def main() -> None:
    from concurrent.futures import ProcessPoolExecutor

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
                parts, listed = make.parts_for(key, month, source), make.listed_for(key, month, source)
                rows.append((index, month.label[:4], key, parts, listed, month.as_of))
                for one in {parts, listed} - {()}:
                    jobs[one].add(month.as_of)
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
    for index, year, key, parts, listed, day in rows:
        (mine, zeros), other = handed[(index, day, key)], second.get(parts, {}).get(day) or NOTHING
        on_the_page = second.get(listed, {}).get(day) or NOTHING                                     # the page was made on the lists, before rule 16
        have = set(mine)
        for where in ((index, year), (index, "all")):
            total[where] += 1
            for name in have:
                count[("covered", name, *where)] += 1
                if name in filed.ITEMS and mine[name][0] in filed.ITEMS[name].tags and not mine[name][3]:
                    count[("own tag", name, *where)] += 1
                if name in filed.ITEMS and mine[name][3]:
                    count[("stands in", name, *where)] += 1
            for name in set(on_the_page["old own tag"]) - set(other["own tag"]):
                count[("put back", name, *where)] += 1
            for name in set(other["own tag"]) - set(on_the_page["old own tag"]):
                count[("put back", name, *where)] -= 1
            for name in mine:
                count[("with a year before", name, *where)] += name in filed.ITEMS and mine[name][4] is not None
            for name in zeros:
                count[("may be zero", name, *where)] += 1
            for signal, inputs in cover.SIGNALS.items():
                count[("signal", signal, *where)] += cover.covered(inputs, have)
            for word in COUNTED:
                for name in other[word]:
                    count[(word, name, *where)] += 1
            for name in CASH_LINES:
                blank = "operating_cash_flow" in have and name not in have
                count[("blank beside a cash flow", name, *where)] += blank
                count[("marked", name, *where)] += blank and name not in zeros
        for name, what, by_rule_1 in differences(mine, zeros, other):
            a, b = mine.get(name), other["plain"][name]
            if by_rule_1:
                explained[({"the figure": "rule 1", "the year before": "rule 1, the year before", "may be zero": "rule 1, a blank read as zero"}[what], name, index)] += 1
                continue
            row = {"index": index, "key": key, "day": day, "item": name, "what": what}
            if what == "may be zero":
                row |= {"handed": name in zeros, "second way": name in other["may be zero"]}
            else:
                row |= {"handed": a, "second way": b, "second way's year before": other["before"].get(name)}
                if filed.ITEMS[name].flow and b and b[0] in filed.ITEMS[name].made and (a is None or a[0] in filed.ITEMS[name].made):
                    row["may be"] = "rule 9"
            unexplained.append({**row, "asked": asked_of(index, parts, day, name, what, mine, zeros, other)})
    unexplained, let_through = read.split(unexplained, read.read())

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
              "read_one_by_one": let_through, "unexplained": len(unexplained), "unexplained_rows": unexplained[:400],
              "items_whose_tags_did_not_change": unchanged, "off_the_page": off_the_page, "off_the_page_and_not_by_rule_1": not_the_page,
              "put_back_member_months": {name: {index: count[("put back", name, index, "all")] for index in make.INDEXES} for name in unchanged},
              "covered": table("covered", [*filed.ITEMS, "market_cap"]), "by_its_own_tags": table("own tag", filed.ITEMS), "stands_in": table("stands in", ("revenue", "gross_profit")),
              "signals": table("signal", cover.SIGNALS), "blank_for_two_bases": table("two bases", FLOWS), "blank_below_zero": table("below zero", sorted(filed.NEVER_BELOW_ZERO)),
              "blank_below_zero_member_months": {name: {index: count[("below zero", name, index, "all")] for index in make.INDEXES} for name in filed.ITEMS if any(count[("below zero", name, index, "all")] for index in make.INDEXES)}, "no_second_version": table("no second version", FLOWS),
              "no_second_version_of_those_put_together": table("no second version", FLOWS, of="put together"), "older_period": table("older", filed.ITEMS),
              "blank_beside_a_cash_flow": table("blank beside a cash flow", CASH_LINES), "of_them_marked": table("marked", CASH_LINES),
              "transition_reports": table("transition", filed.ITEMS),
              "with_a_year_before": table("with a year before", filed.ITEMS), "may_be_zero": table("may be zero", sorted(CAN_HAVE_NONE)),
              "year_before_blank_for_being_filed_again": table("year before filed again", filed.ITEMS),
              "member_months_by_item": {word: {name: {index: count[(word, name, index, "all")] for index in make.INDEXES} for name in filed.ITEMS}
                                for word in ("covered", "with a year before", "year before filed again", "share count filed again", "may be zero")}}
    print(results.write_new(RESULT, result, default=str).name, "PASSES" if result["passes"] else "DOES NOT PASS")
    print(result["compared"], "compared; explained", result["explained"], "; read one by one", len(let_through), "; unexplained", len(unexplained), "; off the page", len(off_the_page), len(not_the_page))


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
