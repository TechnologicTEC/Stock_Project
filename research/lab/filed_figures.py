"""
Company numbers by the day each became public: the 40 items, and how a company's facts become dated figures
(research/plans/filed-figures-design.md and filed-figures-items.md, approved 23 Dec 2026).

This module holds the items and the arithmetic. It opens no file, makes no call and computes no return. The lab's table is made
from it once (research/workstreams/phase_2/filed_figures_make.py), held to its hash (research.lab.feature_tables), and read by a
feature through research.lab.features.filed. It is not one.pit, which the engine and the controls read and which is unchanged.

ONE ROW IS ONE FIGURE: date, filings, item, tag, period_end, kind, value.
  date        the day it became public: the later of its filing day and SEC's acceptance day in New York (rule 1). A figure put
              together from several filings is dated by the last of them
  filings     whose filings: `name_of` of what research.lab.company_numbers.filings_for gives
  tag         the SEC tag, or for a figure made from two others, their names
  kind        "balance"; "twelve months" (a year, plus the year to date, less the same part of the year before); or "full year"
              (twelve months as filed). And three that carry no value: "two bases", "below zero" and "filed, not zero", below
Every period keeps the value FIRST made public for it. Every tag of an item has its own rows: which one is used is settled when
the table is read, by the item's order. A figure made from two others is there for one period of both or not at all (rule 9).

THE OWNER'S RULINGS OF 24 DEC 2026 (research/reports/02b-filed-figures.md, Section 5)
  two bases          twelve months are blank where the part of the year before had been given again, by the day the figure is dated,
                     at a value over 10% (FAR) from the first. Every version public by that day is compared with the first; one filed
                     later never blanks an earlier day. The row stays, with no value, so that no later tag fills it. A figure made
                     from a blanked one is blank. How often there is no second version to compare is a known limit
  a period not over  a fact whose period ends after the day it became public is not read, for anything here
  below zero         a figure below zero is blank in a line that can never be (NEVER_BELOW_ZERO), as for two bases: the row stays with no
                     value and nothing fills it. So is twelve months put together from a piece of such a line that is below zero,
                     whatever it adds up to, and a figure made from a blanked one
  the marks          a row of kind "filed, not zero" for each item and period, on the first day that a figure other than zero was
                     public for the line under any tag of its list, the dropped ones too (DROPPED). A blank may be read as zero
                     only without one (research.lab.features.filed, `may_be_zero`)

THE DECISIONS OF 24 DEC 2026 ON THE RED TEAM'S REVIEW (the design, rules 14 and 15), as rows that carry no value either
  filed again        "filed again", or "full year filed again" for a year as filed: a figure's period was filed again at a value over 10%
                     (FAR) from the first, dated the first day that was public. A figure put together from pieces, or made from two
                     others, is made again from the newest version of every piece on each day one was filed again, and held to itself.
                     The helper blanks the figure a year before by it. The figure's own row is not changed
  filed, above zero  a period for which an interest cost above zero was filed, from the first day it was: beside one, a company whose
                     five debt items are all blank is not read as having no debt
  the marks, wider   (rule 17, that evening, on the check of WS-02) a figure other than zero under another tag for the same line leaves the
                     mark too, and gives no figure: research.lab.filed_other_tags
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from itertools import product

from research.lab.filed_other_tags import OF_TWO_FIGURES, OTHER_TAGS

FORMS = {"10-K", "10-Q", "20-F", "40-F"}                   # and their amendments
COLUMNS = ("date", "filings", "item", "tag", "period_end", "kind", "value")
BALANCE, TWELVE, YEAR = "balance", "twelve months", "full year"
BLANKED, BELOW, MARK = "two bases", "below zero", "filed, not zero"                   # the kinds of row that carry no value
# The lines that can never be below zero: research/plans/filed-figures-items.md, Section 6, committed before this was built. A test holds
# the two to be the same.
NEVER_BELOW_ZERO = frozenset((
    "capital_spending", "dividends_paid", "buybacks", "debt_repaid", "shares_sold", "debt_raised",
    "assets", "current_assets", "cash", "short_term_investments", "receivables", "inventory", "plant", "goodwill",
    "liabilities", "current_liabilities", "payables", "short_term_borrowings", "long_term_debt", "long_term_debt_total",
    "preferred_stock", "shares_engine_tag", "shares_cover_page"))
AGAIN, AGAIN_YEAR, ABOVE = "filed again", "full year filed again", "filed, above zero"                    # and three more, since the review
KINDS = (BALANCE, TWELVE, YEAR, BLANKED, BELOW, MARK, AGAIN, AGAIN_YEAR, ABOVE)
# The lines that a company can truly have none of, so that a blank may be a zero: research/plans/filed-figures-items.md, Section 7, committed
# before this was built. A test holds the two to be the same. DEBT: "the debt items", judged together beside an interest cost.
DEBT = ("long_term_debt", "debt_due_in_a_year", "short_term_borrowings", "current_debt_all", "long_term_debt_total")
MAY_BE_ZERO = frozenset((*DEBT, "buybacks", "dividends_paid", "shares_sold", "debt_raised", "debt_repaid", "short_term_investments", "minority_interest",
                         "preferred_stock", "goodwill", "inventory", "research_and_development"))
INTEREST = "interest_expense"
SAME_LENGTH = 5                                            # days apart that two twelve months to one day may begin
FAR = 0.10                                                 # two versions of one part of a year further apart than this are on two bases
NAN = float("nan")


@dataclass(frozen=True)
class Made:
    """A figure made from two others of the same period: every tag of `first` with every tag of `second`, in that order."""
    first: tuple
    second: tuple
    sign: int = -1

    def labels(self) -> list[tuple[str, str, str]]:
        word = "less" if self.sign < 0 else "plus"
        return [(f"{a} {word} {b}", a, b) for a in self.first for b in self.second]


@dataclass(frozen=True)
class Item:
    """tags: in order, the first with a figure in date is used. made: what is used where no tag has one."""
    flow: bool
    tags: tuple
    unit: str = "USD"
    parts: Made | None = None

    @property
    def made(self) -> tuple:
        return tuple(label for label, _, _ in self.parts.labels()) if self.parts else ()


def _flow(*tags, parts=None) -> Item:
    return Item(True, tags, parts=parts)


def _balance(*tags, parts=None, unit="USD") -> Item:
    return Item(False, tags, unit, parts)


_REVENUE = ("Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "RevenueFromContractWithCustomerIncludingAssessedTax", "SalesRevenueNet")
_COST = ("CostOfRevenue", "CostOfGoodsAndServicesSold")
_PARENT, _GROUP = "StockholdersEquity", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"
_PRETAX = "IncomeLossFromContinuingOperationsBeforeIncomeTaxes"

ITEMS: dict[str, Item] = {
    "revenue": _flow(*_REVENUE),
    "cost_of_revenue": _flow(*_COST),
    "gross_profit": _flow("GrossProfit", parts=Made(_REVENUE, _COST)),
    "operating_income": _flow("OperatingIncomeLoss"),
    "pretax_income": _flow(_PRETAX + "ExtraordinaryItemsNoncontrollingInterest", _PRETAX + "MinorityInterestAndIncomeLossFromEquityMethodInvestments"),
    "income_tax": _flow("IncomeTaxExpenseBenefit"),
    "net_income": _flow("NetIncomeLoss", "ProfitLoss", "NetIncomeLossAvailableToCommonStockholdersBasic"),
    "interest_expense": _flow("InterestExpense", "InterestExpenseDebt", "InterestAndDebtExpense", "InterestExpenseNonoperating"),
    "overheads": _flow("SellingGeneralAndAdministrativeExpense"),
    "research_and_development": _flow("ResearchAndDevelopmentExpense", "ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost"),
    "depreciation": _flow("DepreciationDepletionAndAmortization", "DepreciationAmortizationAndAccretionNet", "DepreciationAndAmortization"),
    "operating_cash_flow": _flow("NetCashProvidedByUsedInOperatingActivities", "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"),
    "capital_spending": _flow("PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets"),
    "dividends_paid": _flow("PaymentsOfDividendsCommonStock", "PaymentsOfDividends"),
    "buybacks": _flow("PaymentsForRepurchaseOfCommonStock"),
    "shares_sold": _flow("ProceedsFromIssuanceOfCommonStock", "ProceedsFromIssuanceOrSaleOfEquity"),
    "debt_raised": _flow("ProceedsFromIssuanceOfLongTermDebt", "ProceedsFromIssuanceOfDebt", "ProceedsFromDebtNetOfIssuanceCosts"),
    "debt_repaid": _flow("RepaymentsOfLongTermDebt", "RepaymentsOfDebt"),
    "assets": _balance("Assets"),
    "liabilities": _balance("Liabilities", parts=Made(("Assets",), (_GROUP, _PARENT))),
    "equity": _balance(_PARENT, _GROUP),
    "cash": _balance("CashAndCashEquivalentsAtCarryingValue", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents"),
    "short_term_investments": _balance("ShortTermInvestments", "MarketableSecuritiesCurrent", "AvailableForSaleSecuritiesDebtSecuritiesCurrent"),
    "current_assets": _balance("AssetsCurrent"),
    "current_liabilities": _balance("LiabilitiesCurrent"),
    "receivables": _balance("AccountsReceivableNetCurrent", "ReceivablesNetCurrent"),
    "inventory": _balance("InventoryNet"),
    "payables": _balance("AccountsPayableCurrent"),
    "plant": _balance("PropertyPlantAndEquipmentNet"),
    "goodwill": _balance("Goodwill"),
    "retained_earnings": _balance("RetainedEarningsAccumulatedDeficit"),
    "long_term_debt": _balance("LongTermDebtNoncurrent", "LongTermDebtAndCapitalLeaseObligations", parts=Made(("LongTermDebt",), ("LongTermDebtCurrent",))),
    "debt_due_in_a_year": _balance("LongTermDebtCurrent", "LongTermDebtAndCapitalLeaseObligationsCurrent"),
    "minority_interest": _balance("MinorityInterest"),
    "preferred_stock": _balance("PreferredStockValue"),
    "shares_engine_tag": _balance("CommonStockSharesOutstanding", unit="shares"),
    "shares_cover_page": _balance("dei:EntityCommonStockSharesOutstanding", unit="shares"),
    "short_term_borrowings": _balance("ShortTermBorrowings"),
    "current_debt_all": _balance("DebtCurrent"),
    # The total made from its two parts failed its test on 23 Dec 2026 (phase_2/results/filed_debt_total.json): off by more than
    # 1% in 15.5% of periods, against a line of 10%. So the item is its own tag alone, as ruled before the count.
    "long_term_debt_total": _balance("LongTermDebt"),
}

# The tags that were on an item's list and were dropped on 23 Dec 2026. No figure comes from one; a mark does (marks_of).
DROPPED: dict[str, tuple] = {
    "revenue": ("SalesRevenueGoodsNet", "RevenuesNetOfInterestExpense"),
    "cost_of_revenue": ("CostOfGoodsSold",),
    "overheads": ("GeneralAndAdministrativeExpense",),
    "depreciation": ("Depreciation",),
    "buybacks": ("PaymentsForRepurchaseOfEquity",),
    "shares_sold": ("ProceedsFromStockOptionsExercised",),
    "debt_raised": ("ProceedsFromIssuanceOfSeniorLongTermDebt",),
    "debt_repaid": ("RepaymentsOfSeniorDebt",),
    "cash": ("CashAndDueFromBanks",),
    "payables": ("AccountsPayableAndAccruedLiabilitiesCurrent",),
    "long_term_debt": ("LongTermDebt",),
    "debt_due_in_a_year": ("DebtCurrent", "ShortTermBorrowings"),
}

# The ten items whose later tag means something else than the first, kept as they are (the owner, 23 Dec 2026). The skill's table
# gives these words, and a test holds it to them.
MEANINGS: dict[str, dict[str, str]] = {
    "net_income": {"NetIncomeLoss": "the parent's", "ProfitLoss": "the whole group's, minority holders' share in it",
                   "NetIncomeLossAvailableToCommonStockholdersBasic": "after preferred dividends"},
    "equity": {_PARENT: "the parent's", _GROUP: "the whole group's, minority holders' share in it"},
    "pretax_income": {ITEMS["pretax_income"].tags[0]: "with the profit from part-owned companies", ITEMS["pretax_income"].tags[1]: "without it"},
    "interest_expense": {"InterestExpense": "all interest", "InterestExpenseDebt": "on debt alone",
                         "InterestAndDebtExpense": "with other costs of debt", "InterestExpenseNonoperating": "outside operations"},
    "research_and_development": {"ResearchAndDevelopmentExpense": "all of it",
                                 "ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost": "without research bought with another company"},
    "operating_cash_flow": {"NetCashProvidedByUsedInOperatingActivities": "all of it",
                            "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations": "without businesses being sold or closed"},
    "capital_spending": {"PaymentsToAcquirePropertyPlantAndEquipment": "on plant and equipment",
                         "PaymentsToAcquireProductiveAssets": "with software and other intangibles"},
    "dividends_paid": {"PaymentsOfDividendsCommonStock": "to common holders", "PaymentsOfDividends": "to preferred and minority holders too"},
    "short_term_investments": {"ShortTermInvestments": "all of them", "MarketableSecuritiesCurrent": "securities alone",
                               "AvailableForSaleSecuritiesDebtSecuritiesCurrent": "one class of debt security"},
    "receivables": {"AccountsReceivableNetCurrent": "owed by customers", "ReceivablesNetCurrent": "with loans and all else owed"},
}
# The other nine items with more than one tag (the red team's review, issue 5). What each means is filed-figures-items.md's, Sections 1 and 5.
OTHER_MEANINGS: dict[str, dict[str, str]] = {
    "revenue": {_REVENUE[0]: "the total", _REVENUE[1]: "from customers' contracts alone, so no rent, insurance or interest", _REVENUE[2]: "the same, with sales taxes in it",
                _REVENUE[3]: "sales, the tag in use before 2018"},
    "cost_of_revenue": {_COST[0]: "all of it", _COST[1]: "of goods and services sold"},
    "depreciation": {"DepreciationDepletionAndAmortization": "with depletion and amortization", "DepreciationAmortizationAndAccretionNet": "net of accretion",
                     "DepreciationAndAmortization": "without depletion"},
    "shares_sold": {"ProceedsFromIssuanceOfCommonStock": "common stock", "ProceedsFromIssuanceOrSaleOfEquity": "any equity, preferred stock too"},
    "debt_raised": {"ProceedsFromIssuanceOfLongTermDebt": "long-term debt", "ProceedsFromIssuanceOfDebt": "short-term debt too",
                    "ProceedsFromDebtNetOfIssuanceCosts": "less what it cost to raise"},
    "debt_repaid": {"RepaymentsOfLongTermDebt": "long-term debt", "RepaymentsOfDebt": "short-term debt too"},
    "cash": {"CashAndCashEquivalentsAtCarryingValue": "cash", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents": "with restricted cash in it"},
    "long_term_debt": {"LongTermDebtNoncurrent": "without leases", "LongTermDebtAndCapitalLeaseObligations": "with finance leases in it"},
    "debt_due_in_a_year": {"LongTermDebtCurrent": "without leases", "LongTermDebtAndCapitalLeaseObligationsCurrent": "with finance leases in it"},
}
SAY_THE_TAGS = ("interest_expense", "short_term_investments", "receivables")      # an entry on the level of one gives each tag's share


def name_of(parts) -> str:
    """The name of a set of filings, from research.lab.company_numbers.filings_for's answer: [(company number, last day or None)]."""
    return "+".join(cik if last is None else f"{cik} to {last.isoformat()}" for cik, last in parts)


def known_on(row: dict, accepted: dict) -> date:
    """Rule 1. `accepted`: {accession number: SEC's acceptance day in New York}; a filing it lacks has its filing day."""
    filed = date.fromisoformat(row["filed"])
    return max(filed, accepted.get(row.get("accn"), filed))


def _rows_of(facts: dict, tag: str, unit: str) -> list[dict]:
    taxonomy, name = tag.split(":") if ":" in tag else ("us-gaap", tag)
    rows = (((facts.get("facts") or {}).get(taxonomy) or {}).get(name) or {}).get("units", {}).get(unit, [])
    return [row for row in rows if (row.get("form") or "").split("/")[0] in FORMS and row.get("end") and row.get("filed") and row.get("val") is not None]


def _over_when_filed(rows: list[dict], accepted: dict) -> list[dict]:
    """The rows whose period had ended by the day they became public. The others carry a mistyped date and are not read."""
    return [row for row in rows if date.fromisoformat(row["end"]) <= known_on(row, accepted)]


def _versions(rows: list[dict], accepted: dict, *, flow: bool = True) -> dict:
    """{(start, end): [(the day it became public, value, the filing)]}: each time a part of a year was filed, the first public first. A
    balance has no start."""
    out: dict[tuple, list] = {}
    for row in rows:
        if not flow or row.get("start"):
            period = (date.fromisoformat(row["start"]) if flow else None, date.fromisoformat(row["end"]))
            out.setdefault(period, []).append((known_on(row, accepted), float(row["val"]), row.get("accn")))
    return {period: sorted(found, key=lambda one: one[0]) for period, found in out.items()}


def _far_apart(a: float, b: float) -> bool:
    return abs(a - b) > FAR * max(abs(a), abs(b)) * (1 + 1e-12)                       # just 10% apart is not over it, however it is rounded


def _first_known(rows: list[dict], accepted: dict, *, flow: bool) -> dict:
    """{(start, end): (the day it became public, value)} as first made public; a balance has no start. Two values made public on
    one day keep the first in SEC's order."""
    out: dict[tuple, tuple] = {}
    for row in rows:
        if flow and not row.get("start"):
            continue
        period = (date.fromisoformat(row["start"]) if flow else None, date.fromisoformat(row["end"]))
        day = known_on(row, accepted)
        if period not in out or day < out[period][0]:
            out[period] = (day, float(row["val"]))
    return out


def _blank_below(rows: list[tuple]) -> list[tuple]:
    """The rows of a line that can never be below zero, each that is with no value."""
    return [(*one[:3], BELOW, NAN, *one[5:]) if one[4] < 0 else one for one in rows]


def _filed_again(known: date, value: float, pieces: tuple) -> date | None:
    """Rule 15: the first day that the figure, made again from the newest version of each of its pieces, is over 10% from the value first
    made; None where it never is. pieces: ((sign, _versions' list), ...). Looked at on every day from `known` on that a piece was
    filed; where a piece was filed twice that day, each is tried."""
    first = tuple(given[0][1] for _, given in pieces)
    for day in sorted({one[0] for _, given in pieces for one in given if one[0] >= known}):
        newest = []
        for _, given in pieces:
            public = [one for one in given if one[0] <= day]
            newest.append({one[1] for one in public if one[0] == day} or {public[-1][1]})
        for values in product(*newest):
            if values != first and _far_apart(value, sum(sign * one for (sign, _), one in zip(pieces, values))):
                return day
    return None


def _twelve_months(first: dict, versions: dict, never_below: bool = False) -> list[tuple]:
    """[(the day known, start, end, kind, value, was there a second version, its pieces)]: rule 2, from _first_known's and _versions'
    answers. The pieces are _filed_again's.

    Every way to put the three pieces together is made, and _once keeps the one first made public: a year or a part given again years
    later with its days a little off never takes the place of one that was already there. Between two of one day, the pieces nearest
    to a year apart. The last field but one is None for a year as filed. never_below: a line that can never be below zero, so that a piece of it
    that is makes the twelve months blank."""
    years, parts = [], []
    for (start, end), (day, value) in first.items():
        days = (end - start).days
        if 350 <= days <= 380:
            years.append((start, end, day, value))
        elif 75 <= days <= 290:
            parts.append((start, end, day, value))
    ready = [(day, start, end, YEAR, value, None, ((1, versions[(start, end)]),)) for start, end, day, value in sorted(years, key=lambda one: (abs((one[1] - one[0]).days - 364), one[0]))]
    put = []
    for a, b, day, value in parts:
        for y_start, y_end, y_day, y_value in years:
            if abs((a - y_end).days - 1) > 5:                                                         # not the year that ended as this part began
                continue
            for p_start, p_end, p_day, p_value in parts:
                if abs((p_start - y_start).days) <= 5 and abs((b - p_end).days - 364) <= 9:
                    known = max(day, y_day, p_day)
                    again, two_bases = _second_versions(versions[(p_start, p_end)], known)
                    kind, total = (BLANKED, NAN) if two_bases else (BELOW, NAN) if never_below and min(y_value, value, p_value) < 0 else (TWELVE, y_value + value - p_value)
                    order = (abs((b - p_end).days - 365), abs((a - y_end).days - 1), p_start, a, y_start)
                    made_of = ((1, versions[(y_start, y_end)]), (1, versions[(a, b)]), (-1, versions[(p_start, p_end)]))
                    put.append((order, (known, p_end + timedelta(days=1), b, kind, total, again, made_of)))
    return _once(ready + [one for _, one in sorted(put, key=lambda one: one[0])])


def _second_versions(given: list[tuple], known: date) -> tuple[bool, bool]:
    """(was the part given again by the day, was any of those over 10% from the first): the test for two bases."""
    _, value, filing = given[0]
    others = [other for day, other, its in given[1:] if day <= known and (its != filing or other != value)]
    return bool(others), any(_far_apart(value, other) for other in others)


def _once(ready: list[tuple]) -> list[tuple]:
    """One figure for each period end, as a full year and as any other kind: the first made public, whether it has a value or not."""
    out: dict[tuple, tuple] = {}
    for one in sorted(ready, key=lambda one: one[0]):
        out.setdefault((one[2], one[3] == YEAR), one)
    return sorted(out.values(), key=lambda one: (one[2], one[0], one[3]))


def _made(first: list[tuple], second: list[tuple], sign: int) -> list[tuple]:
    """Rule 9: each figure of the first with the second's of the same period end and length; none where there is none, and blank
    where one of the two is blanked."""
    ends: dict[date, list[tuple]] = {}
    for one in second:
        ends.setdefault(one[2], []).append(one)
    ready = []
    for a in first:
        for b in ends.get(a[2], []):
            if a[1] is None or abs((a[1] - b[1]).days) <= SAME_LENGTH:
                kind = next((blank for blank in (BLANKED, BELOW) if blank in (a[3], b[3])), a[3] if a[3] == b[3] else TWELVE)
                compared = [one[5] for one in (a, b) if one[5] is not None]
                ready.append((max(a[0], b[0]), a[1], a[2], kind, a[4] + sign * b[4], all(compared) if compared else None,
                              a[6] + tuple((sign * its, given) for its, given in b[6])))
    return _once(ready)


def figures_of(facts: dict, accepted: dict) -> list[dict]:
    """Every figure of one set of filings (SEC's company facts, several companies' put together by facts_together): the table's
    rows but for `filings`, and two things more. `second_version`: whether the part of the year before had been given again (None: nothing
    to give). `filed_again`: the first day its own period was filed again far from it (_filed_again), or None."""
    kept: dict[tuple, list[tuple]] = {}
    never = {tag for name in NEVER_BELOW_ZERO for tag in ITEMS[name].tags}               # by the item whose own tag it is, wherever it is read

    def read(tag: str, item: Item) -> list[tuple]:
        if (tag, item.flow) not in kept:
            rows = _over_when_filed(_rows_of(facts, tag, item.unit), accepted)
            first = _first_known(rows, accepted, flow=item.flow)
            versions = _versions(rows, accepted, flow=item.flow)
            got = _twelve_months(first, versions, tag in never) if item.flow else [
                (day, None, end, BALANCE, value, None, ((1, versions[(None, end)]),)) for (_, end), (day, value) in sorted(first.items(), key=lambda one: one[0][1])]
            kept[(tag, item.flow)] = _blank_below(got) if tag in never else got
        return kept[(tag, item.flow)]

    out = []
    for name, item in ITEMS.items():
        found = [(tag, read(tag, item)) for tag in item.tags]
        if item.parts:
            made = [(label, _made(read(a, item), read(b, item), item.parts.sign)) for label, a, b in item.parts.labels()]
            found += [(label, _blank_below(rows)) for label, rows in made] if name in NEVER_BELOW_ZERO else made
        out += [{"date": day, "item": name, "tag": tag, "period_end": end, "kind": kind, "value": value, "second_version": again,
                 "filed_again": None if kind in (BLANKED, BELOW) else _filed_again(day, value, pieces)}
                for tag, rows in found for day, _, end, kind, value, again, pieces in rows]
    return out


def again_of(figures: list[dict]) -> list[dict]:
    """One row for each figure of figures_of whose period was filed again far from it, dated that day."""
    return [{"date": row["filed_again"], "item": row["item"], "tag": row["tag"], "period_end": row["period_end"],
             "kind": AGAIN_YEAR if row["kind"] == YEAR else AGAIN, "value": NAN} for row in figures if row["filed_again"] is not None]


def marks_of(facts: dict, accepted: dict) -> list[dict]:
    """One row for each item and period end for which a figure other than zero was filed, under any tag the item has or had, dated the
    first day one was public. `tag` is the one that was. The other tags of the line count too (filed_other_tags.OTHER_TAGS), and two marks made
    from two figures of one day (OF_TWO_FIGURES). And the same for each interest cost above zero (ABOVE)."""
    out = []
    for name, item in ITEMS.items():
        for kind, counts in ((MARK, lambda value: value != 0), (ABOVE, lambda value: value > 0))[:2 if name == INTEREST else 1]:
            first: dict[date, tuple] = {}
            for tag in item.tags + DROPPED.get(name, ()) + OTHER_TAGS.get(name, ()):
                for row in _over_when_filed([row for row in _rows_of(facts, tag, item.unit) if counts(float(row["val"]))], accepted):
                    end, day = date.fromisoformat(row["end"]), known_on(row, accepted)
                    if end not in first or day < first[end][0]:
                        first[end] = (day, tag)
            for end, day in _of_two_figures(facts, accepted, name):
                if end not in first or day < first[end][0]:
                    first[end] = (day, OF_TWO_FIGURES[name][0])
            out += [{"date": day, "item": name, "tag": tag, "period_end": end, "kind": kind, "value": NAN} for end, (day, tag) in sorted(first.items())]
    return out


def _of_two_figures(facts: dict, accepted: dict, name: str) -> list[tuple]:
    """[(the day the two figures are of, the day the later was public)] where they stand as OF_TWO_FIGURES says, each as first filed."""
    if name not in OF_TWO_FIGURES:
        return []

    def balances(tag: str) -> dict:
        return {end: found for (_, end), found in _first_known(_over_when_filed(_rows_of(facts, tag, "USD"), accepted), accepted, flow=False).items()}

    _, tag, others, how = OF_TWO_FIGURES[name]
    whole = balances(tag)
    return [(end, max(day, whole[end][0])) for other in others for end, (day, value) in balances(other).items()
            if end in whole and (whole[end][1] > value if how == "above" else whole[end][1] != value)]


def table_rows(facts: dict, accepted: dict) -> list[dict]:
    """What the table holds of one set of filings: its figures, the days on which one was filed again far from it, then the marks."""
    figures = figures_of(facts, accepted)
    return figures + again_of(figures) + marks_of(facts, accepted)
