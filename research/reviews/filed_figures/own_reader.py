"""
The red team's own reader of the filed figures: from SEC's raw company facts to
what a feature is handed for one name on one day.

WRITTEN BLIND. When this file was written the red team had read research/RULES.md,
research/plans/filed-figures-design.md (rules 1 to 13), filed-figures-items.md and
research/reports/02b-filed-figures.md, the names and shapes of the raw files, and
the column names of the finished tables (date, filings, item, tag, period_end,
kind, value; and date, key, filings). It had NOT opened research/lab/filed_figures.py,
research/lab/features/filed.py, research/lab/feature_tables.py, their tests, any
script under research/workstreams/phase_2/, or the evaluate-factor skill. So a figure
that agrees here agrees with the words as a second reader took them, not with the
first reader's code.

WHAT IT READS. A company's facts as SEC gives them (the companyfacts file: for each
tag and unit, rows with `start`, `end`, `val`, `accn`, `form`, `filed`), and the
acceptance time of each report (the submissions files' `acceptanceDateTime`, by
accession number). Nothing else. No price, no return, no table of the lab.

HOW THE WORDS WERE TAKEN. Each line is a choice a second reader made where the words
left one. Where the lab's code chose otherwise, the comparison shows it.
  the day (rule 1)     the later of `filed` and the New York calendar day of the
                       acceptance time, read as UTC (in 400 of the raw submissions
                       files the times of annual and quarterly reports fall in the
                       hours 10 to 23 and 0 to 5 "Z", and none in 6 to 9: SEC's
                       working day in New York if the times are UTC, and not if
                       they are New York's own). No time: `filed`
  what is read         every row of the item's tags in US dollars (share counts in
                       shares), from any form but a transition report (10-KT, 10-QT
                       and their amendments, rule 12). A row whose period ends after
                       its day is not read (rule 11)
  as first filed       a period's value is the one made public first; on one day,
                       the first in the file's order. A length of time given again
                       with its start and its end each within 7 days of the first is
                       the same period (report 02b: "with its days a little off")
  a full year          a length of 350 to 380 days
  twelve months        (rule 2) for a part of a year P (under 350 days): the full
                       year Y that ends the day before P starts (within 7 days),
                       plus P, less the part B of the year before, which starts when
                       Y starts (within 7 days) and is as long as P (within 7 days).
                       All three from one tag, each as first made public. Dated the
                       latest of the three days
  two bases (rule 10)  blank where any version of B made public by that day is over
                       10% of the first version away from it (a first version of
                       zero: any other value)
  below zero (rule 13) in the 23 lines of filed-figures-items.md Section 6: blank
                       where the figure, a piece it is put together from, or a figure
                       it is made from is below zero, or the made figure itself is
  one tag at a time    (rules 3, 5) the item's tags in order; the first whose newest
                       period made public by the day ended no more than 200 days
                       before it is used. If that newest period is blank, the item is
                       blank: no later tag and no older period fills it
  made figures         (rule 9, items 4.3 and 4.4) after the item's own tags: at the
                       newest period end, in date, that both lines have. Gross profit:
                       revenue less cost of revenue, each from the first of its tags
                       that has that period end. Liabilities: assets less the whole
                       group's equity where it is filed for that day, or else the
                       parent's. Long-term debt, third: LongTermDebt less
                       LongTermDebtCurrent. Dated the later of the two; its tag reads
                       "A less B"
  revenue (rule 6)     where no tag gives twelve months in date: the newest full year
                       as filed that ended no more than 400 days before, from the
                       first tag that has one, marked "no twelve months". Where the
                       tag in date is blank for two bases: that tag's newest full
                       year, up to 400 days, marked "two bases". Gross profit follows
                       the first to the same year's cost of revenue, never the second
  a year before        (rule 4) the same tag's figure whose period ended a year before
                       the newest one's (within 7 days), if it was public by the day.
                       A blank there is a blank. For a made figure, the same two tags
  may_be_zero (rule 7) True only where the item is blank and no ruling blanked it,
                       the same set of filings has an operating cash flow handed that
                       day, and no figure other than zero was made public by the day,
                       under any tag the item has or had, for a period ending on the
                       cash flow's period end
  the set of filings   "A" is one company's filings; "A+B to D" is A's with B's that
                       were made public by day D, read as one company's
  share counts         as filed. The words say they "carry one.splits" and not how, so
                       no split is applied here

THE RULE OF THE COMPARISON, written before any figure of the tables was set beside
this reader's (research/RULES.md, "How a measurement is made"). For an index, a
member month (a row of the table `filed_for`: a name, its as-of day and its set of
filings) and an item, what the lab's helper hands a feature and what this file hands
AGREE when
  (a) both have a figure or both are blank,
  (b) the two figures are within 1e-9 x max(1, |figure|) of each other,
  (c) (a) and (b) hold for the figure a year before, and
  (d) `may_be_zero` is the same.
Anything else is a DIFFERENCE. Every item, both indexes and every as-of day in
`filed_for` are compared (December 2015 to November 2026), and the months of the test
window (as-of days to 30 April 2024) are also counted apart. A member month with no
set of filings is counted, and must be blank on both sides. Differences are counted
by item, index and kind: a figure here and a blank there, the other way round, two
figures apart, the year before, `may_be_zero`. Where the figures agree, the tag and
the period end are compared too and counted apart. Share counts are compared before
any split.

Each kind of difference is then read, the commonest first, and put to one of three
causes: the table departs from the words; this file departs from the words; the
words do not settle it. Only a plain slip of this file (not a choice between two
readings) may be put right, and only after the first comparison's result file is
committed; each such change is listed with the number of differences it moved, and
the comparison is run again beside the first. A choice between two readings is never
changed to agree: the review reports it. Nothing in the lab is changed.

A kind of difference that the table causes is an ISSUE where it touches more than 1%
of an index's member months in any one item (the line of filed-figures-items.md,
Section 6); below that it is listed as a limit, with its count.

THE SWITCHES (`Choices`), added AFTER the lab's code was opened and BEFORE any figure
was compared. The reading above is the default and is not changed by them (COMMITTED).
Each switch moves ONE of this file's choices to the lab's, as read from
research/lab/filed_figures.py and research/lab/features/filed.py, so that the
comparison can say how many differences each choice explains; THE_LABS moves all five.
  forms        "all" (any form but a transition report) | "periodic" (10-K, 10-Q,
               20-F, 40-F and their amendments, the lab's FORMS)
  pieces       "own" (above) | "lab": a period is its exact start and end; a year is
               350 to 380 days from start to end and a part 75 to 290; the year ends
               the day before the part starts within 5 days, the earlier part starts
               with the year within 5 days and ends 364 days before the part within
               9; every way to put three pieces together is made and, for a period
               end, the first made public is kept; a second version is one with the
               same exact start and end
  tenth_of     "first" (over 10% of the first version) | "larger" (over 10% of the
               larger of the two)
  before       "date" (the same date a year earlier, within 7 days) | "days" (364
               days before, within 9; the nearest to 365)
  zero         "period end" (a figure other than zero for a period ending on the cash
               flow's period end) | "twelve months" (for a period ending in the 365
               days up to it: the skill's "in its twelve months")
What is left different with all five moved is read case by case.
"""
from __future__ import annotations

from bisect import bisect_left, bisect_right
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

NEW_YORK = ZoneInfo("America/New_York")
IN_DATE_DAYS, STAND_IN_DAYS = 200, 400
DAYS_OFF = 7
A_TENTH = 0.10
A_YEAR = (350, 380)
NOT_READ_FORMS = frozenset({"10-KT", "10-QT", "10-KT/A", "10-QT/A"})
PERIODIC_FORMS = frozenset({"10-K", "10-Q", "20-F", "40-F"})


@dataclass(frozen=True)
class Choices:
    forms: str = "all"
    pieces: str = "own"
    tenth_of: str = "first"
    before: str = "date"
    zero: str = "period end"


COMMITTED = Choices()
THE_LABS = Choices("periodic", "lab", "larger", "days", "twelve months")

BALANCE, FULL_YEAR, TWELVE_MONTHS, TWO_BASES, BELOW_ZERO = "balance", "full year", "twelve months", "two bases", "below zero"
BLANK_KINDS = (TWO_BASES, BELOW_ZERO)
NO_TWELVE_MONTHS = "no twelve months"
COVER_PAGE = "dei:EntityCommonStockSharesOutstanding"


@dataclass(frozen=True)
class Item:
    name: str
    flow: bool
    tags: tuple
    had: tuple = ()
    made: tuple | None = None           # (the tags of the line taken from, the tags of the line taken off)
    never_below_zero: bool = False


_REVENUE = ("Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "RevenueFromContractWithCustomerIncludingAssessedTax",
            "SalesRevenueNet")
_COST = ("CostOfRevenue", "CostOfGoodsAndServicesSold")
_PARENT, _GROUP = "StockholdersEquity", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"

# name, a flow?, tags in order, tags it had, made from, never below zero (filed-figures-items.md, Sections 1, 2, 3, 5 and 6)
_TABLE = (
    ("revenue", True, _REVENUE, ("SalesRevenueGoodsNet", "RevenuesNetOfInterestExpense"), None, False),
    ("cost_of_revenue", True, _COST, ("CostOfGoodsSold",), None, False),
    ("gross_profit", True, ("GrossProfit",), (), (_REVENUE, _COST), False),
    ("operating_income", True, ("OperatingIncomeLoss",), (), None, False),
    ("pretax_income", True, ("IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest",
                             "IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLossFromEquityMethodInvestments"),
     (), None, False),
    ("income_tax", True, ("IncomeTaxExpenseBenefit",), (), None, False),
    ("net_income", True, ("NetIncomeLoss", "ProfitLoss", "NetIncomeLossAvailableToCommonStockholdersBasic"), (), None, False),
    ("interest_expense", True, ("InterestExpense", "InterestExpenseDebt", "InterestAndDebtExpense", "InterestExpenseNonoperating"), (), None, False),
    ("overheads", True, ("SellingGeneralAndAdministrativeExpense",), ("GeneralAndAdministrativeExpense",), None, False),
    ("research_and_development", True, ("ResearchAndDevelopmentExpense", "ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost"),
     (), None, False),
    ("depreciation", True, ("DepreciationDepletionAndAmortization", "DepreciationAmortizationAndAccretionNet", "DepreciationAndAmortization"),
     ("Depreciation",), None, False),
    ("operating_cash_flow", True, ("NetCashProvidedByUsedInOperatingActivities", "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"),
     (), None, False),
    ("capital_spending", True, ("PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets"), (), None, True),
    ("dividends_paid", True, ("PaymentsOfDividendsCommonStock", "PaymentsOfDividends"), (), None, True),
    ("buybacks", True, ("PaymentsForRepurchaseOfCommonStock",), ("PaymentsForRepurchaseOfEquity",), None, True),
    ("shares_sold", True, ("ProceedsFromIssuanceOfCommonStock", "ProceedsFromIssuanceOrSaleOfEquity"), ("ProceedsFromStockOptionsExercised",),
     None, True),
    ("debt_raised", True, ("ProceedsFromIssuanceOfLongTermDebt", "ProceedsFromIssuanceOfDebt", "ProceedsFromDebtNetOfIssuanceCosts"),
     ("ProceedsFromIssuanceOfSeniorLongTermDebt",), None, True),
    ("debt_repaid", True, ("RepaymentsOfLongTermDebt", "RepaymentsOfDebt"), ("RepaymentsOfSeniorDebt",), None, True),
    ("assets", False, ("Assets",), (), None, True),
    ("liabilities", False, ("Liabilities",), (), (("Assets",), (_GROUP, _PARENT)), True),
    ("equity", False, (_PARENT, _GROUP), (), None, False),
    ("cash", False, ("CashAndCashEquivalentsAtCarryingValue", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents"),
     ("CashAndDueFromBanks",), None, True),
    ("short_term_investments", False, ("ShortTermInvestments", "MarketableSecuritiesCurrent", "AvailableForSaleSecuritiesDebtSecuritiesCurrent"),
     (), None, True),
    ("receivables", False, ("AccountsReceivableNetCurrent", "ReceivablesNetCurrent"), (), None, True),
    ("inventory", False, ("InventoryNet",), (), None, True),
    ("current_assets", False, ("AssetsCurrent",), (), None, True),
    ("current_liabilities", False, ("LiabilitiesCurrent",), (), None, True),
    ("payables", False, ("AccountsPayableCurrent",), ("AccountsPayableAndAccruedLiabilitiesCurrent",), None, True),
    ("plant", False, ("PropertyPlantAndEquipmentNet",), (), None, True),
    ("goodwill", False, ("Goodwill",), (), None, True),
    ("retained_earnings", False, ("RetainedEarningsAccumulatedDeficit",), (), None, False),
    ("minority_interest", False, ("MinorityInterest",), (), None, False),
    ("preferred_stock", False, ("PreferredStockValue",), (), None, True),
    ("long_term_debt", False, ("LongTermDebtNoncurrent", "LongTermDebtAndCapitalLeaseObligations"), ("LongTermDebt",),
     (("LongTermDebt",), ("LongTermDebtCurrent",)), True),
    ("debt_due_in_a_year", False, ("LongTermDebtCurrent", "LongTermDebtAndCapitalLeaseObligationsCurrent"), ("DebtCurrent", "ShortTermBorrowings"),
     None, False),
    ("short_term_borrowings", False, ("ShortTermBorrowings",), (), None, True),
    ("current_debt_all", False, ("DebtCurrent",), (), None, False),
    ("long_term_debt_total", False, ("LongTermDebt",), (), None, True),
    ("shares_engine_tag", False, ("CommonStockSharesOutstanding",), (), None, True),
    ("shares_cover_page", False, (COVER_PAGE,), (), None, True),
)
ITEMS: dict[str, Item] = {row[0]: Item(*row) for row in _TABLE}
SHARE_TAGS = frozenset({"CommonStockSharesOutstanding", COVER_PAGE})


def _tags_read() -> dict[str, tuple[bool, bool]]:
    """Every tag that is read: is it a flow, and is its own line one that can never be below zero."""
    out: dict[str, tuple[bool, bool]] = {}
    for item in ITEMS.values():
        for tag in item.tags:
            flow, listed = out.get(tag, (item.flow, False))
            out[tag] = (flow, listed or item.never_below_zero)
    for item in ITEMS.values():
        for tag in item.had + tuple(t for side in (item.made or ()) for t in side):
            out.setdefault(tag, (item.flow, False))
    return out


TAGS_READ = _tags_read()


def public_day(filed: date, accepted) -> date:
    """Rule 1: the later of the filing day and the acceptance day in New York; with no acceptance time, the filing day."""
    if not accepted:
        return filed
    moment = datetime.strptime(str(accepted)[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
    return max(filed, moment.astimezone(NEW_YORK).date())


def parse_filings(text: str) -> list[tuple[str, date | None]]:
    """A set of filings as `filed_for` writes it: "A", or "A+B to D" (B's filings made public by day D)."""
    if "+" not in text:
        return [(text.strip(), None)]
    first, rest = text.split("+", 1)
    second, _, until = rest.partition(" to ")
    return [(first.strip(), None), (second.strip(), date.fromisoformat(until.strip()))]


def a_year_earlier(day: date) -> date:
    try:
        return day.replace(year=day.year - 1)
    except ValueError:                                  # 29 February
        return day.replace(year=day.year - 1, day=28)


@dataclass(frozen=True)
class Figure:
    day: date               # the day it was known
    end: date
    kind: str
    value: float | None     # None: blank, for the reason in `kind`


@dataclass(frozen=True)
class Handed:
    value: float | None = None
    tag: str | None = None
    period_end: date | None = None
    kind: str | None = None
    day: date | None = None
    year_before: float | None = None
    may_be_zero: bool = False
    stands_in: str | None = None


class _Period:
    __slots__ = ("start", "end", "value", "day", "versions")

    def __init__(self, start, end, value, day):
        self.start, self.end, self.value, self.day = start, end, value, day
        self.versions = [(day, value)]

    @property
    def length(self) -> int:
        return (self.end - self.start).days + 1


def _nearest(candidates, distance):
    best, best_key = None, None
    for one in candidates:
        key = (distance(one), one.day)
        if best_key is None or key < best_key:
            best, best_key = one, key
    return best


def _balance_figures(rows, listed: bool) -> list[Figure]:
    first: dict[date, tuple] = {}
    for start, end, value, day, *_ in rows:
        if start is None and end not in first:
            first[end] = (day, value)
    return [Figure(day, end, BELOW_ZERO if listed and value < 0 else BALANCE, None if listed and value < 0 else value)
            for end, (day, value) in first.items()]


def _flow_figures_lab(rows, listed: bool, larger: bool) -> list[Figure]:
    """The switch pieces="lab": the lab's way of choosing and joining the three pieces, as read from its code."""
    first: dict[tuple, tuple] = {}
    versions: dict[tuple, list] = {}
    for start, end, value, day, *_ in rows:                       # by the day made public, the file's order within a day
        if start is None:
            continue
        first.setdefault((start, end), (day, value))
        versions.setdefault((start, end), []).append((day, value))
    years, parts = [], []
    for (start, end), (day, value) in first.items():
        days = (end - start).days
        if 350 <= days <= 380:
            years.append((start, end, day, value))
        elif 75 <= days <= 290:
            parts.append((start, end, day, value))
    ready = [(day, end, True, FULL_YEAR, value) for start, end, day, value in sorted(years, key=lambda y: (abs((y[1] - y[0]).days - 364), y[0]))]
    put = []
    for a, b, day, value in parts:
        for y_start, y_end, y_day, y_value in years:
            if abs((a - y_end).days - 1) > 5:
                continue
            for p_start, p_end, p_day, p_value in parts:
                if abs((p_start - y_start).days) <= 5 and abs((b - p_end).days - 364) <= 9:
                    known = max(day, y_day, p_day)
                    total = y_value + value - p_value
                    if any(seen <= known and _over_a_tenth(p_value, again, larger) for seen, again in versions[(p_start, p_end)][1:]):
                        kind = TWO_BASES
                    elif listed and (min(y_value, value, p_value) < 0 or total < 0):
                        kind = BELOW_ZERO
                    else:
                        kind = TWELVE_MONTHS
                    order = (abs((b - p_end).days - 365), abs((a - y_end).days - 1), p_start, a, y_start)
                    put.append((order, (known, b, False, kind, total if kind == TWELVE_MONTHS else None)))
    once: dict[tuple, tuple] = {}
    for one in sorted(ready + [one for _, one in sorted(put, key=lambda one: one[0])], key=lambda one: one[0]):
        once.setdefault((one[1], one[2]), one)
    out = []
    for day, end, is_year, kind, value in once.values():
        if is_year and listed and value < 0:
            kind, value = BELOW_ZERO, None
        out.append(Figure(day, end, kind, value))
    return out


def _flow_figures(rows, listed: bool, larger: bool = False) -> list[Figure]:
    periods: list[_Period] = []
    by_end: dict[int, list[_Period]] = {}
    for start, end, value, day, *_ in rows:
        if start is None:
            continue
        same = None
        for ordinal in range(end.toordinal() - DAYS_OFF, end.toordinal() + DAYS_OFF + 1):
            for one in by_end.get(ordinal, ()):
                if abs((one.start - start).days) <= DAYS_OFF and (same is None or abs((one.end - end).days) < abs((same.end - end).days)):
                    same = one
        if same is not None:
            same.versions.append((day, value))
            continue
        new = _Period(start, end, value, day)
        periods.append(new)
        by_end.setdefault(end.toordinal(), []).append(new)

    years = [p for p in periods if A_YEAR[0] <= p.length <= A_YEAR[1]]
    parts = [p for p in periods if p.length < A_YEAR[0]]
    years_by_end: dict[int, list[_Period]] = {}
    for year in years:
        years_by_end.setdefault(year.end.toordinal(), []).append(year)
    parts_by_start: dict[int, list[_Period]] = {}
    for part in parts:
        parts_by_start.setdefault(part.start.toordinal(), []).append(part)

    figures = [Figure(year.day, year.end, BELOW_ZERO if listed and year.value < 0 else FULL_YEAR, None if listed and year.value < 0 else year.value)
               for year in years]
    for part in parts:
        before_start = part.start.toordinal() - 1
        year = _nearest((y for ordinal in range(before_start - DAYS_OFF, before_start + DAYS_OFF + 1) for y in years_by_end.get(ordinal, ())),
                        lambda y: abs(y.end.toordinal() - before_start))
        if year is None:
            continue
        year_start = year.start.toordinal()
        earlier = _nearest((b for ordinal in range(year_start - DAYS_OFF, year_start + DAYS_OFF + 1) for b in parts_by_start.get(ordinal, ())
                            if b is not part and b.end < part.start and abs(b.length - part.length) <= DAYS_OFF),
                           lambda b: abs(b.start.toordinal() - year_start) + abs(b.length - part.length))
        if earlier is None:
            continue
        day = max(year.day, part.day, earlier.day)
        value = year.value + part.value - earlier.value
        kind = TWELVE_MONTHS
        if listed and (min(year.value, part.value, earlier.value) < 0 or value < 0):
            kind = BELOW_ZERO
        elif any(seen <= day and _over_a_tenth(earlier.value, again, larger) for seen, again in earlier.versions[1:]):
            kind = TWO_BASES
        figures.append(Figure(day, part.end, kind, value if kind == TWELVE_MONTHS else None))
    return figures


def _over_a_tenth(first, again, larger: bool = False) -> bool:
    if larger:
        return abs(first - again) > A_TENTH * max(abs(first), abs(again)) * (1 + 1e-12)
    return again != first if first == 0 else abs(again - first) > A_TENTH * abs(first)


class _Series:
    """One tag's figures, for looking up by the day they were known."""

    def __init__(self, figures: list[Figure], labs_order: bool = False):
        self.labs_order = labs_order
        self.rows = sorted(figures, key=lambda f: (f.day, f.end, f.kind != FULL_YEAR))
        self.days = [f.day for f in self.rows]
        self.newest_so_far: list[Figure] = []
        best = None
        for row in self.rows:
            if best is None or row.end > best.end or (row.end == best.end and self._comes_before(row, best)):
                best = row
            self.newest_so_far.append(best)
        self.by_end: dict[date, list[Figure]] = {}
        for row in self.rows:
            self.by_end.setdefault(row.end, []).append(row)
        self.ends = sorted(self.by_end)

    def newest(self, asof: date, kind: str | None = None) -> Figure | None:
        if kind is None:
            at = bisect_right(self.days, asof)
            return self.newest_so_far[at - 1] if at else None
        best = None
        for row in self.rows[:bisect_right(self.days, asof)]:
            if row.kind == kind and (best is None or row.end > best.end):
                best = row
        return best

    def _comes_before(self, one: Figure, other: Figure) -> bool:
        """Of two figures for one period end: a year as filed first. With the lab's order: one with a value first, then the
        first made public, then a year as filed."""
        if self.labs_order:
            return (one.value is None, one.day, one.kind != FULL_YEAR) < (other.value is None, other.day, other.kind != FULL_YEAR)
        return one.kind == FULL_YEAR and other.kind != FULL_YEAR

    def at(self, end: date, asof: date) -> Figure | None:
        """The figure for this period end known by the day: a year as filed first, or else the first known."""
        best = None
        for row in self.by_end.get(end, ()):
            if row.day <= asof and (best is None or self._comes_before(row, best)):
                best = row
        return best

    def near_days(self, end: date, asof: date) -> Figure | None:
        """The switch before="days": the figure whose period ended 364 days before `end`, within 9; the nearest to 365."""
        best, best_key = None, None
        low, high = end - timedelta(days=373), end - timedelta(days=355)
        for other in self.ends[bisect_left(self.ends, low):bisect_right(self.ends, high)]:
            for row in self.by_end[other]:
                if row.day <= asof:
                    key = (abs((end - other).days - 365), row.value is None, row.day, row.kind != FULL_YEAR)
                    if best_key is None or key < best_key:
                        best, best_key = row, key
        return best

    def near(self, end: date, asof: date) -> Figure | None:
        """The figure whose period ended within a few days of `end`, known by the day; the nearest."""
        best = None
        for other in self.ends[bisect_left(self.ends, end - timedelta(days=DAYS_OFF)):bisect_right(self.ends, end + timedelta(days=DAYS_OFF))]:
            row = self.at(other, asof)
            if row is not None and (best is None or abs((other - end).days) < abs((best.end - end).days)):
                best = row
        return best

    def ends_between(self, low: date, high: date) -> list[date]:
        return self.ends[bisect_left(self.ends, low):bisect_right(self.ends, high)]


_NONE = _Series([])


def read_rows(sources, acceptance=None) -> dict[str, list[tuple]]:
    """{tag: [(start or None, end, value, the day made public, is it from an annual or quarterly form)]}, oldest day first
    and in the file's order within a day: every row that is read, of every tag that is read."""
    acceptance = acceptance or {}
    rows: dict[str, list[tuple]] = {}
    for facts, until in sources:
        for tag in TAGS_READ:
            taxonomy, name = ("dei", tag.split(":", 1)[1]) if ":" in tag else ("us-gaap", tag)
            unit = "shares" if tag in SHARE_TAGS else "USD"
            listed = ((facts.get("facts") or {}).get(taxonomy) or {}).get(name, {}).get("units", {}).get(unit, ())
            for row in listed:
                if row.get("form") in NOT_READ_FORMS or row.get("val") is None:
                    continue
                day = public_day(date.fromisoformat(row["filed"]), acceptance.get(row.get("accn")))
                end = date.fromisoformat(row["end"])
                if end > day or (until is not None and day > until):
                    continue
                start = date.fromisoformat(row["start"]) if row.get("start") else None
                rows.setdefault(tag, []).append((start, end, row["val"], day, (row.get("form") or "").split("/")[0] in PERIODIC_FORMS))
    for listed in rows.values():
        listed.sort(key=lambda r: r[3])
    return rows


class Company:
    """One set of filings: `sources` is a list of (a companyfacts file as read, the last day its filings are
    read to, or None for all of them). `acceptance` gives a report's acceptance time by its accession number.
    `rows`: read_rows' answer, where the files were read already; `choices`: the switches, COMMITTED by default."""

    def __init__(self, sources, acceptance=None, choices: Choices = COMMITTED, rows=None):
        self.choices = choices
        rows = read_rows(sources, acceptance) if rows is None else rows
        if choices.forms == "periodic":
            rows = {tag: [row for row in listed if row[4]] for tag, listed in rows.items()}
        larger, labs = choices.tenth_of == "larger", choices.pieces == "lab"
        self.series: dict[str, _Series] = {}
        self.marks: dict[str, dict[date, date]] = {}
        self.mark_ends: dict[str, list[date]] = {}
        for tag, listed in rows.items():
            flow, never_below_zero = TAGS_READ[tag]
            if not flow:
                made = _balance_figures(listed, never_below_zero)
            else:
                made = _flow_figures_lab(listed, never_below_zero, larger) if labs else _flow_figures(listed, never_below_zero, larger)
            self.series[tag] = _Series(made, labs_order=labs)
        for item in ITEMS.values():
            marks: dict[date, date] = {}
            for tag in item.tags + item.had:
                for start, end, value, day, *_ in rows.get(tag, ()):
                    if value != 0 and (start is None) != item.flow and (end not in marks or day < marks[end]):
                        marks[end] = day
            self.marks[item.name] = marks
            self.mark_ends[item.name] = sorted(marks)

    # --- one item on one day ---------------------------------------------------------------------------------

    def _of(self, tag: str) -> _Series:
        return self.series.get(tag, _NONE)

    def _before(self, tag: str, end: date, asof: date) -> Figure | None:
        if self.choices.before == "days":
            return self._of(tag).near_days(end, asof)
        return self._of(tag).near(a_year_earlier(end), asof)

    def _marked(self, name: str, end: date, asof: date) -> bool:
        """Was a figure other than zero public by the day for this line and the cash flow's period (the switch `zero`)."""
        marks = self.marks[name]
        if self.choices.zero == "period end":
            return end in marks and marks[end] <= asof
        ends = self.mark_ends[name]
        return any(marks[one] <= asof for one in ends[bisect_right(ends, end - timedelta(days=365)):bisect_right(ends, end)])

    def _from(self, tag: str, row: Figure, asof: date, stands_in: str | None = None) -> Handed:
        before = self._before(tag, row.end, asof)
        return Handed(row.value, tag, row.end, row.kind, row.day, before.value if before is not None else None, False, stands_in)

    def _own(self, item: Item, asof: date) -> Handed | None:
        low = asof - timedelta(days=IN_DATE_DAYS)
        for tag in item.tags:
            row = self._of(tag).newest(asof)
            if row is not None and row.end >= low:
                return self._from(tag, row, asof)
        return None

    def _first_with(self, tags, end: date, asof: date):
        for tag in tags:
            row = self._of(tag).at(end, asof)
            if row is not None:
                return tag, row
        return None, None

    def _made_at(self, item: Item, end: date, asof: date, pair=None):
        """The made figure at one period end: (tag of the first line, tag of the second, kind, value, day), or None."""
        first_tag, first = self._first_with((pair[0],) if pair else item.made[0], end, asof)
        second_tag, second = self._first_with((pair[1],) if pair else item.made[1], end, asof)
        if first is None or second is None:
            return None
        day = max(first.day, second.day)
        blank = next((row.kind for row in (first, second) if row.value is None), None)
        if blank:
            return first_tag, second_tag, blank, None, day
        value = first.value - second.value
        if item.never_below_zero and value < 0:
            return first_tag, second_tag, BELOW_ZERO, None, day
        if not item.flow:
            kind = BALANCE
        else:
            kind = FULL_YEAR if first.kind == second.kind == FULL_YEAR else TWELVE_MONTHS
        return first_tag, second_tag, kind, value, day

    def _made(self, item: Item, asof: date, end: date | None = None) -> Handed | None:
        if end is None:
            low = asof - timedelta(days=IN_DATE_DAYS)
            sides = []
            for tags in item.made:
                ends = set()
                for tag in tags:
                    ends.update(e for e in self._of(tag).ends_between(low, asof) if self._of(tag).at(e, asof) is not None)
                sides.append(ends)
            both = sides[0] & sides[1]
            if not both:
                return None
            end = max(both)
        got = self._made_at(item, end, asof)
        if got is None:
            return None
        first_tag, second_tag, kind, value, day = got
        return Handed(value, f"{first_tag} less {second_tag}", end, kind, day, self._made_before(item, (first_tag, second_tag), end, asof), False, None)

    def _made_before(self, item: Item, pair: tuple, end: date, asof: date) -> float | None:
        """The made figure of the same two tags for the period a year before: the nearest period end that has one."""
        if self.choices.before == "days":
            low, high, off = end - timedelta(days=373), end - timedelta(days=355), lambda other: abs((end - other).days - 365)
        else:
            target = a_year_earlier(end)
            low, high, off = target - timedelta(days=DAYS_OFF), target + timedelta(days=DAYS_OFF), lambda other: abs((other - target).days)
        for other in sorted(self._of(pair[0]).ends_between(low, high), key=off):
            earlier = self._made_at(item, other, asof, pair=pair)
            if earlier is not None:
                return earlier[3]
        return None

    def _revenue(self, item: Item, asof: date) -> Handed:
        far = asof - timedelta(days=STAND_IN_DAYS)
        current = self._own(item, asof)
        if current is not None and current.kind != TWO_BASES:
            return current
        if current is not None:
            year = self._of(current.tag).newest(asof, FULL_YEAR)
            if year is not None and year.end >= far:
                return self._from(current.tag, year, asof, TWO_BASES)
            return current
        for tag in item.tags:
            year = self._of(tag).newest(asof, FULL_YEAR)
            if year is not None and year.end >= far:
                return self._from(tag, year, asof, NO_TWELVE_MONTHS)
        return Handed()

    def handed(self, asof: date) -> dict[str, Handed]:
        """What a feature is handed for every item on one day."""
        out: dict[str, Handed] = {}
        out["revenue"] = self._revenue(ITEMS["revenue"], asof)
        for name, item in ITEMS.items():
            if name == "revenue":
                continue
            got = self._own(item, asof)
            if got is None and item.made is not None:
                got = self._made(item, asof)
                if got is None and name == "gross_profit" and out["revenue"].stands_in == NO_TWELVE_MONTHS:
                    got = self._made(item, asof, end=out["revenue"].period_end)
            out[name] = got or Handed()
        cash_flow = out["operating_cash_flow"]
        if cash_flow.value is not None:
            for name, got in out.items():
                if got.value is None and got.kind is None and not self._marked(name, cash_flow.period_end, asof):
                    out[name] = Handed(may_be_zero=True)
        return out
