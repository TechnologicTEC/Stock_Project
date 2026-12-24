"""
The second reader of the filed figures, with rules 14 and 15 added.

WHAT IT IS. The red team's own reader (research/reviews/filed_figures/own_reader.py) is a
record and is not edited. This file stands on it: `RuledCompany` is its `Company`, asked in
the same way, and it hands the same thing, with the two new rules put on top.

WRITTEN BLIND. It was written from the words of rules 14 to 16 in
research/plans/filed-figures-design.md and of filed-figures-items.md, Sections 6 and 7,
without opening the lab's code or tests for them. So a figure that agrees here agrees with
the words as a second reader took them. Rule 16 (six names whose months had another
company) is about which filings stand for a name, not about how filings are read: the caller
hands over the right filings, and nothing here is changed for it.

WHAT IT ADDS
  rule 14       `may_be_zero` is given for 16 items only (MAY_BE_NONE). Where all five debt
                items are blank that day, for any cause, and an interest cost above zero was
                filed in the same twelve months, none of the five may be zero
  rule 15       the figure a year before is blank where its period was filed again, by the
                day, at a value over 10% from the first. `why_blank_before` says where this
                rule is the cause. The figure itself is never touched
  two causes    what the review found behind the last differences of its comparison
                (`read_causes`, on by default): no year before is given beside a blank
                figure, and a fact with no start day is a mark for a flow item too. With
                False, both are as in the reader this stands on

HOW THE WORDS WERE TAKEN, where they left a choice
  the tenth            always of the larger of the two values, whatever the switch
                       `tenth_of` says for rule 10. 10% exactly is let stand
  one period           the exact same first and last day, also where the reader itself takes
                       days a little off as the same period (pieces="own")
  a version            a row the reader reads: a form left out by the switch `forms` gives
                       none. A second value on the very day of the first is a version too
  one line, as filed   every later version public by the day against the first
  put together, made   the sum is made again on the day the figure was known and on each later
                       day a piece was filed again, from the newest version of every piece by
                       then. A version already replaced before the figure was known is not
                       used. Where a piece's newest day has several versions, each is tried
  a piece that moved   is not enough: it is the sum that is held to the sum
  made from two others all their pieces together, up to six, from the day of the later one
  once blank           it is that one figure that stays blank. Where the reader comes to choose
                       another figure for the year before (a year as filed that arrives later),
                       that one is judged by its own versions
  the interest cost    any fact above zero under a tag of interest_expense, with or without a
                       start day (with `read_causes` or without), for a period that ended in
                       the 365 days up to the cash flow's last day: that day is in, the day 365
                       days before it is not. The switch `zero` does not move this
  share counts         the items shares_engine_tag and shares_cover_page are not covered

The reader keeps no record of the pieces a figure was put together from. They are found
again here, by its own way of choosing them, and must give the figure's day and value: if
they do not, it is an error.
"""
from __future__ import annotations

from bisect import bisect_right
from dataclasses import replace
from datetime import date, timedelta
from itertools import product

from research.reviews.filed_figures import own_reader
from research.reviews.filed_figures.own_reader import A_YEAR, COMMITTED, DAYS_OFF, FULL_YEAR, ITEMS, TWELVE_MONTHS, Choices, Figure, Handed

FILED_AGAIN = "filed again"
DEBT_ITEMS = ("long_term_debt", "debt_due_in_a_year", "short_term_borrowings", "current_debt_all", "long_term_debt_total")
MAY_BE_NONE = frozenset(DEBT_ITEMS + ("buybacks", "dividends_paid", "shares_sold", "debt_raised", "debt_repaid", "short_term_investments",
                                      "minority_interest", "preferred_stock", "goodwill", "inventory", "research_and_development"))
NOT_COVERED = frozenset({"shares_engine_tag", "shares_cover_page"})
_LESS = " less "


def _total(values) -> float:
    """One value as it is; three pieces as the year, plus the part, less the part of the year before (in the reader's order)."""
    return values[0] if len(values) == 1 else values[0] + values[1] - values[2]


def _first_day_far(known: date, sides: list[list[list[tuple]]]) -> date | None:
    """The first day on which the figure, made again from the newest version of every piece, is over a tenth from the one
    first made. `sides`: one list of pieces, or two where the second is taken off; a piece is its versions, (day, value)."""
    split = len(sides[0])
    pieces = [versions for side in sides for versions in side]

    def made(values):
        return _total(values) if len(sides) == 1 else _total(values[:split]) - _total(values[split:])

    first_values = tuple(versions[0][1] for versions in pieces)
    first = made(first_values)
    for day in sorted({known} | {seen for versions in pieces for seen, _ in versions if seen > known}):
        newest = []
        for versions in pieces:
            last = max(seen for seen, _ in versions if seen <= day)
            newest.append([value for seen, value in versions if seen == last])
        for values in product(*newest):
            if values != first_values and own_reader._over_a_tenth(first, made(values), larger=True):
                return day
    return None


class RuledCompany(own_reader.Company):
    """The reader's company with rules 14 and 15. `read_causes`: the two causes the review read are put in."""

    def __init__(self, sources, acceptance=None, choices: Choices = COMMITTED, rows=None, *, read_causes: bool = True):
        rows = own_reader.read_rows(sources, acceptance) if rows is None else rows
        super().__init__(sources, acceptance, choices, rows)
        self.read_causes = read_causes
        self._rows = {tag: [row for row in listed if row[4]] for tag, listed in rows.items()} if choices.forms == "periodic" else rows
        if read_causes:
            for item in ITEMS.values():
                if item.flow:
                    self._mark_days_too(item)
        interest: dict[date, date] = {}
        for tag in ITEMS["interest_expense"].tags + ITEMS["interest_expense"].had:
            for _, end, value, day, *_ in self._rows.get(tag, ()):
                if value > 0 and (end not in interest or day < interest[end]):
                    interest[end] = day
        self._interest, self._interest_ends = interest, sorted(interest)
        self._versions: dict[str, dict[tuple, list]] = {}
        self._own_periods: dict[str, tuple] = {}
        self._far: dict[tuple, date | None] = {}
        self._why: tuple[date | None, dict[str, str]] = (None, {})

    def _mark_days_too(self, item) -> None:
        """The second cause: a fact other than zero with no start day is a mark for a flow item."""
        marks = self.marks[item.name]
        for tag in item.tags + item.had:
            for start, end, value, day, *_ in self._rows.get(tag, ()):
                if start is None and value != 0 and (end not in marks or day < marks[end]):
                    marks[end] = day
        self.mark_ends[item.name] = sorted(marks)

    # --- what a feature is handed ------------------------------------------------------------------------------

    def handed(self, asof: date) -> dict[str, Handed]:
        """What a feature is handed for every item on one day, by the rules to 15."""
        out = super().handed(asof)
        why: dict[str, str] = {}
        for name, got in out.items():
            if got.year_before is not None:
                if self.read_causes and got.value is None:
                    out[name] = replace(got, year_before=None)
                elif name not in NOT_COVERED and self._filed_again(ITEMS[name], got, asof):
                    out[name], why[name] = replace(got, year_before=None), FILED_AGAIN
            elif got.may_be_zero and name not in MAY_BE_NONE:
                out[name] = replace(got, may_be_zero=False)
        cash_flow = out["operating_cash_flow"]
        if cash_flow.value is not None and all(out[name].value is None for name in DEBT_ITEMS) and self._interest_filed(cash_flow.period_end, asof):
            for name in DEBT_ITEMS:
                out[name] = replace(out[name], may_be_zero=False)
        self._why = (asof, why)
        return out

    def why_blank_before(self, name: str, asof: date) -> str | None:
        """"filed again" where rule 15 is what blanks the figure a year before, or else None."""
        ITEMS[name]                                         # a name that is no item is an error, not a None
        if self._why[0] != asof:
            self.handed(asof)
        return self._why[1].get(name)

    def _interest_filed(self, end: date, asof: date) -> bool:
        """Rule 14: was an interest cost above zero public by the day, for a period that ended in the 365 days up to `end`."""
        ends = self._interest_ends
        return any(self._interest[one] <= asof for one in ends[bisect_right(ends, end - timedelta(days=365)):bisect_right(ends, end)])

    # --- rule 15 -----------------------------------------------------------------------------------------------

    def _filed_again(self, item, got: Handed, asof: date) -> bool:
        """Was the period of the year-before figure filed again by the day, over a tenth from the first."""
        if _LESS in got.tag:
            tags = tuple(got.tag.split(_LESS))
            rows = self._made_before_from(item, tags, got.period_end, asof)
        else:
            tags, rows = (got.tag,), (self._before(got.tag, got.period_end, asof),)
        if (rows[0].value if len(rows) == 1 else rows[0].value - rows[1].value) != got.year_before:
            raise ValueError(f"{item.name}: the figure a year before was not found again from its pieces")
        key = (tags, rows)
        if key not in self._far:
            self._far[key] = _first_day_far(max(row.day for row in rows), [self._pieces(tag, row) for tag, row in zip(tags, rows)])
        far = self._far[key]
        return far is not None and far <= asof

    def _made_before_from(self, item, pair: tuple, end: date, asof: date) -> tuple[Figure, Figure]:
        """The two figures the reader's `_made_before` made the year before from: its period ends, in its order."""
        if self.choices.before == "days":
            low, high, off = end - timedelta(days=373), end - timedelta(days=355), lambda other: abs((end - other).days - 365)
        else:
            target = own_reader.a_year_earlier(end)
            low, high, off = target - timedelta(days=DAYS_OFF), target + timedelta(days=DAYS_OFF), lambda other: abs((other - target).days)
        for other in sorted(self._of(pair[0]).ends_between(low, high), key=off):
            if self._made_at(item, other, asof, pair=pair) is not None:
                return self._of(pair[0]).at(other, asof), self._of(pair[1]).at(other, asof)
        raise ValueError(f"{item.name}: the figure a year before has no pieces")

    def _versions_of(self, tag: str) -> dict[tuple, list]:
        """{(start or None, end): [(day, value)]} of one tag, oldest day first: a period is its exact days."""
        if tag not in self._versions:
            versions: dict[tuple, list] = {}
            for start, end, value, day, *_ in self._rows[tag]:
                versions.setdefault((start, end), []).append((day, value))
            self._versions[tag] = versions
        return self._versions[tag]

    def _pieces(self, tag: str, figure: Figure) -> list[list[tuple]]:
        """The versions of each piece of one figure: one piece as filed, or the year, the part and the part a year before."""
        versions = self._versions_of(tag)
        if figure.kind not in (FULL_YEAR, TWELVE_MONTHS):
            periods = ((None, figure.end),)
        elif self.choices.pieces == "lab":
            periods = self._lab_periods(versions, figure)
        else:
            periods = self._own_periods_of(tag, figure)
        pieces = [versions[period] for period in periods or ()]
        if not pieces or max(piece[0][0] for piece in pieces) != figure.day or _total([piece[0][1] for piece in pieces]) != figure.value:
            raise ValueError(f"{tag}, {figure.end}: the pieces found do not give the figure")
        return pieces

    @staticmethod
    def _lab_periods(versions: dict[tuple, list], figure: Figure) -> tuple | None:
        """pieces="lab" (own_reader._flow_figures_lab): of every way to make this period end, the first made public, then its order."""
        first = {period: listed[0][0] for period, listed in versions.items() if period[0] is not None}
        years = [(start, end) for start, end in first if 350 <= (end - start).days <= 380]
        if figure.kind == FULL_YEAR:
            whole = [year for year in years if year[1] == figure.end]
            best = min(whole, key=lambda year: (first[year], abs((year[1] - year[0]).days - 364), year[0]), default=None)
            return best and (best,)
        parts = [(start, end) for start, end in first if 75 <= (end - start).days <= 290]
        ways = []
        for part in parts:
            if part[1] != figure.end:
                continue
            for year in years:
                off = abs((part[0] - year[1]).days - 1)
                if off > 5:
                    continue
                for earlier in parts:
                    apart = (part[1] - earlier[1]).days
                    if abs((earlier[0] - year[0]).days) <= 5 and abs(apart - 364) <= 9:
                        known = max(first[part], first[year], first[earlier])
                        ways.append(((known, abs(apart - 365), off, earlier[0], part[0], year[0]), (year, part, earlier)))
        return min(ways, key=lambda way: way[0])[1] if ways else None

    def _own_periods_of(self, tag: str, figure: Figure) -> tuple | None:
        """pieces="own" (own_reader._flow_figures): the periods as it groups them, and the nearest year and earlier part to each part."""
        if tag not in self._own_periods:
            self._own_periods[tag] = self._group(self._rows[tag])
        by_end, years_by_end, parts_by_start = self._own_periods[tag]
        for one in by_end.get(figure.end.toordinal(), ()):
            if figure.kind == FULL_YEAR:
                if A_YEAR[0] <= one.length <= A_YEAR[1] and (one.day, one.value) == (figure.day, figure.value):
                    return ((one.start, one.end),)
                continue
            if one.length >= A_YEAR[0]:
                continue
            before_start = one.start.toordinal() - 1
            year = own_reader._nearest((y for ordinal in range(before_start - DAYS_OFF, before_start + DAYS_OFF + 1) for y in years_by_end.get(ordinal, ())),
                                       lambda y: abs(y.end.toordinal() - before_start))
            if year is None:
                continue
            year_start = year.start.toordinal()
            earlier = own_reader._nearest((b for ordinal in range(year_start - DAYS_OFF, year_start + DAYS_OFF + 1) for b in parts_by_start.get(ordinal, ())
                                           if b is not one and b.end < one.start and abs(b.length - one.length) <= DAYS_OFF),
                                          lambda b: abs(b.start.toordinal() - year_start) + abs(b.length - one.length))
            if earlier is not None and (max(year.day, one.day, earlier.day), year.value + one.value - earlier.value) == (figure.day, figure.value):
                return tuple((piece.start, piece.end) for piece in (year, one, earlier))
        return None

    @staticmethod
    def _group(rows) -> tuple[dict, dict, dict]:
        """The periods of one tag, days a little off taken as one: by last day, the years by last day, the parts by first day."""
        by_end: dict[int, list] = {}
        years_by_end: dict[int, list] = {}
        parts_by_start: dict[int, list] = {}
        for start, end, value, day, *_ in rows:
            if start is None:
                continue
            last = end.toordinal()
            if any(abs((one.start - start).days) <= DAYS_OFF for ordinal in range(last - DAYS_OFF, last + DAYS_OFF + 1) for one in by_end.get(ordinal, ())):
                continue                                    # the same period given again
            new = own_reader._Period(start, end, value, day)
            by_end.setdefault(last, []).append(new)
            if A_YEAR[0] <= new.length <= A_YEAR[1]:
                years_by_end.setdefault(last, []).append(new)
            elif new.length < A_YEAR[0]:
                parts_by_start.setdefault(start.toordinal(), []).append(new)
        return by_end, years_by_end, parts_by_start
