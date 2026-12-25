"""
Why the checker's version and the workstream's differ, a name and a month at a time: for every name-month of the seven
that is a difference by the rule of the comparison (own_version.py), each line of the entry is read both ways and the line
that differs is named with its cause. It is called by what_is_read.py, a month at a time, on the same view. NO RETURN IS
COMPUTED OR READ HERE.

THE CAUSES it knows, each a way the two readings of the registry's words part:
  made        gross profit made from two others: the helper takes the NEWEST period among all the made figures, the checker
              the FIRST made figure in the lab's order that has a row in date
  earlier     a line with no figure for the day of assets and a figure for an earlier day: the helper's may_be_zero is False
              (its figure is not blank), the checker read a zero where nothing but zero was filed in the twelve months
  mark        a figure other than zero filed for a period that ended 350 to 364 days before the cash flow's end: inside the
              helper's twelve months (under 365 days), outside the checker's (under 350)
  window      a figure a year before that is 350 to 354 or 374 to 380 days earlier: inside the checker's window, outside
              the helper's (355 to 373)
  two days    a figure a year before of another day than assets a year before: the helper hands it over, the checker
              leaves it blank
Anything else is written down as it is, and counted as not explained.
"""
from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass
from datetime import date

import numpy as np

from research.reviews.ws_02 import own_version as own

NAN = float("nan")
GROUP = own.GROUP_EQUITY


@dataclass
class Reading:
    kind: str                       # "figure", "zero", "no figure" or "another day"
    tag: str | None = None
    value: float = NAN
    end: date | None = None
    before: float = NAN
    before_end: date | None = None

    @property
    def has_before(self) -> bool:
        return self.before is not None and math.isfinite(self.before)


def mine_of(company, item: str, as_of: date, day: date, cash_flow, zero: bool) -> Reading:
    """One line as own_version.the_seven reads it."""
    one = company.figure(item, as_of)
    if one is not None and one.end == day:
        return Reading("figure", one.tag, one.value, one.end, one.before, one.before_end)
    inside = date.fromordinal(day.toordinal() - own.INSIDE_TWELVE_MONTHS)
    if (zero and cash_flow is not None and math.isfinite(cash_flow.value) and cash_flow.end == day and not company.marked(item, as_of, inside, day)):
        return Reading("zero", None if one is None else one.tag, NAN if one is None else one.value, None if one is None else one.end)
    return Reading("no figure") if one is None else Reading("another day", one.tag, one.value, one.end)


def theirs_of(now, item: str, i: int, zero: bool) -> Reading:
    """One line as research/lab/features/ws_02/parts.py reads the helper (`now` is what_is_read.Month)."""
    value, before = now.of(item, "value", i), now.of(item, "before", i)
    return Reading(now.state(item, i, zero), now.of(item, "tag", i), NAN if value is None else float(value), now.of(item, "period_end", i),
                   NAN if before is None else float(before), now.of(item, "before_period_end", i))


def days_of_marks(company, item: str, as_of: date, until: date) -> list:
    """How many days before `until` each period ended for which a figure other than zero was public for the line, 0 to 364."""
    rows = company._marks.get(item)                       # the checker's own rows of the table
    if rows is None:
        return []
    back = until.toordinal() - rows.end[rows.public <= as_of.toordinal()]
    return sorted(int(days) for days in back[(back >= 0) & (back < 365)])


def cause_of_line(item: str, zero: bool, needs_before: bool, mine: Reading, theirs: Reading, mine_day_before, company, as_of: date, day: date) -> str | None:
    """The cause the two readings of one line differ by, or None where they are the same."""
    if mine.kind == "figure" and theirs.kind == "figure":
        if mine.tag != theirs.tag or mine.value != theirs.value:
            return f"{item}: another figure for the day (the checker's from {mine.tag}, the helper's from {theirs.tag})"
        if not needs_before:
            return None
        mine_has = mine.has_before and mine.before_end == mine_day_before
        if mine_has and theirs.has_before:
            return None if mine.before == theirs.before and mine.before_end == theirs.before_end else f"{item}: another figure a year before"
        if theirs.has_before and not mine_has:
            return f"{item}: two days (its figure a year before is of another day than assets a year before)" if mine.has_before else f"{item}: a year before in the helper only"
        if mine_has and not theirs.has_before:
            apart = (mine.end - mine.before_end).days
            return f"{item}: window (a year before {apart} days earlier)" if not 355 <= apart <= 373 else f"{item}: a year before in the checker only, {apart} days earlier"
        return None
    if mine.kind == theirs.kind:
        return None
    if mine.kind == "zero" and theirs.kind == "another day":
        return f"{item}: earlier (no figure for the day; the earlier day's is {'zero' if theirs.value == 0 else 'not zero'})"
    if mine.kind == "zero" and theirs.kind == "no figure":
        marks = days_of_marks(company, item, as_of, day)
        if marks and min(marks) >= own.INSIDE_TWELVE_MONTHS:
            return f"{item}: mark (a figure other than zero for a period that ended {min(marks)} to {max(marks)} days before the cash flow's end)"
        return f"{item}: the checker reads a zero and the helper does not (marks at {marks[:4]})"
    if mine.kind in ("no figure", "another day") and theirs.kind == "figure" and " less " in str(theirs.tag):
        return f"{item}: made (the helper's newest made figure; the checker's first in order {'has none' if mine.kind == 'no figure' else 'is of another day'})"
    return f"{item}: the checker {mine.kind}, the helper {theirs.kind}"


def lines_of(entry: str, mine_read, theirs_read, mine_day_before) -> list:
    """The lines of an entry, each (item, may be zero, needs a year before), with those that depend on what was read."""
    if entry == "WS02-GPA":
        return [("gross_profit", False, False)]
    if entry == "WS02-CFOA":
        return [("operating_cash_flow", False, False)]
    if entry == "WS02-PACC":
        return [("net_income", False, False), ("operating_cash_flow", False, False)]
    if entry == "WS02-DGPA":
        return [("assets", False, True), ("gross_profit", False, True)]
    if entry == "WS02-INVCH":
        return [("assets", False, True), ("inventory", False, True)]
    if entry == "WS02-NOA":
        lines = [("assets", False, True), ("long_term_debt", True, False), ("equity", False, False), ("cash", False, False), ("short_term_investments", True, False)]
        if mine_read("long_term_debt", True).kind not in ("figure", "zero") or theirs_read("long_term_debt", True).kind not in ("figure", "zero"):
            lines.append(("long_term_debt_total", False, False))
        if mine_read("equity", False).tag != GROUP or theirs_read("equity", False).tag != GROUP:
            lines.append(("minority_interest", True, False))
        return lines
    lines = [("assets", False, True), ("current_assets", False, True), ("current_liabilities", False, True), ("cash", False, True),
             ("short_term_investments", True, True), ("depreciation", False, False), ("current_debt_all", False, True)]
    one, other = mine_read("current_debt_all", False), theirs_read("current_debt_all", False)
    mine_one_line = one.kind == "figure" and one.has_before and one.before_end == mine_day_before
    theirs_one_line = other.kind == "figure" and other.has_before
    if mine_one_line and theirs_one_line:                 # neither reads the two parts
        return lines
    return lines + [("debt_due_in_a_year", True, True), ("short_term_borrowings", True, True)]


class Causes:
    """Every difference of the seven, with its cause."""

    def __init__(self):
        self.found = {entry: Counter() for entry in own.IDS}
        self.first = {entry: {} for entry in own.IDS}
        self.kinds = {entry: Counter() for entry in own.IDS}

    def add(self, label: str, now, tables, mine, theirs: dict, tolerance: float) -> None:
        """mine: the checker's frame of the month; theirs: {entry: the workstream's names with a value}."""
        position = {key: i for i, key in enumerate(now.keys)}
        for entry in own.IDS:
            a, b = mine[entry], theirs[entry]
            a = a[np.isfinite(a.to_numpy())]
            for key in sorted(set(a.index) | set(b.index)):
                if key in a.index and key in b.index:
                    if abs(a[key] - b[key]) <= tolerance * max(1.0, abs(a[key])):
                        continue
                    kind = "values apart"
                else:
                    kind = "in the checker's only" if key in a.index else "in the workstream's only"
                self.kinds[entry][kind] += 1
                cause = self.cause(label, key, entry, now, position[key], tables)
                self.found[entry][f"{kind}: {cause}"] += 1
                self.first[entry].setdefault(f"{kind}: {cause}", [])
                if len(self.first[entry][f"{kind}: {cause}"]) < 4:
                    self.first[entry][f"{kind}: {cause}"].append(f"{label} {key}")

    def cause(self, label: str, key: str, entry: str, now, i: int, tables) -> str:
        filings, as_of = tables.filings_of(label, key), now.as_of
        company = None if filings is None else tables.company(filings)
        assets = None if company is None else company.figure("assets", as_of)
        if assets is None or not math.isfinite(assets.value):
            return "not explained: the checker has no assets"
        day, cash_flow = assets.end, company.figure("operating_cash_flow", as_of)

        def mine_read(item, zero):
            return mine_of(company, item, as_of, day, cash_flow, zero)

        def theirs_read(item, zero):
            return theirs_of(now, item, i, zero)

        causes = []
        for item, zero, needs_before in lines_of(entry, mine_read, theirs_read, assets.before_end):
            said = cause_of_line(item, zero, needs_before, mine_read(item, zero), theirs_read(item, zero), assets.before_end, company, as_of, day)
            if said:
                causes.append(said)
        return " + ".join(causes) if causes else "not explained"

    def told(self) -> dict:
        def short(text: str) -> str:                      # the cause without its parenthesis, to count by
            return " + ".join(part.split(" (")[0] for part in text.split(" + "))

        out = {}
        for entry in own.IDS:
            by_cause = Counter()
            for text, n in self.found[entry].items():
                by_cause[short(text)] += n
            out[entry] = {"differences": dict(self.kinds[entry]), "by_cause": dict(by_cause.most_common()),
                          "not_explained": sum(n for text, n in self.found[entry].items() if "not explained" in text),
                          "in_full": {text: {"name_months": n, "first": self.first[entry][text]} for text, n in self.found[entry].most_common(40)}}
        return out
