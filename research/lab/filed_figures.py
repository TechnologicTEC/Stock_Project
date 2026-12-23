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
              (twelve months as filed)
Every period keeps the value FIRST made public for it. Every tag of an item has its own rows: which one is used is settled when
the table is read, by the item's order. A figure made from two others is there for one period of both or not at all (rule 9).
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

FORMS = {"10-K", "10-Q", "20-F", "40-F"}                   # and their amendments
COLUMNS = ("date", "filings", "item", "tag", "period_end", "kind", "value")
BALANCE, TWELVE, YEAR = "balance", "twelve months", "full year"
SAME_LENGTH = 5                                            # days apart that two twelve months to one day may begin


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


def _twelve_months(first: dict) -> list[tuple]:
    """[(the day known, start, end, kind, value)]: rule 2, from _first_known's answer. The same reading as the design's coverage
    count (phase_2/filings_coverage.py), with the start kept."""
    years, parts = [], []
    for (start, end), (day, value) in first.items():
        days = (end - start).days
        if 350 <= days <= 380:
            years.append((start, end, day, value))
        elif 75 <= days <= 290:
            parts.append((start, end, day, value))
    ready = [(day, start, end, YEAR, value) for start, end, day, value in years]
    for a, b, day, value in parts:
        whole = next((year for year in years if abs((a - year[1]).days - 1) <= 5), None)              # the year that ended as this part began
        if whole is None:
            continue
        before = [part for part in parts if abs((part[0] - whole[0]).days) <= 5 and abs((b - part[1]).days - 364) <= 9]
        if before:
            match = min(before, key=lambda part: abs((b - part[1]).days - 365))
            ready.append((max(day, whole[2], match[2]), match[1] + timedelta(days=1), b, TWELVE, whole[3] + value - match[3]))
    return _once(ready)


def _once(ready: list[tuple]) -> list[tuple]:
    """One figure for each period end and kind: the first made public."""
    out: dict[tuple, tuple] = {}
    for one in sorted(ready, key=lambda one: one[0]):
        out.setdefault((one[2], one[3]), one)
    return sorted(out.values(), key=lambda one: (one[2], one[0], one[3]))


def _made(first: list[tuple], second: list[tuple], sign: int) -> list[tuple]:
    """Rule 9: each figure of the first with the second's of the same period end and length; blank where there is none."""
    ends: dict[date, list[tuple]] = {}
    for one in second:
        ends.setdefault(one[2], []).append(one)
    ready = []
    for a in first:
        for b in ends.get(a[2], []):
            if a[1] is None or abs((a[1] - b[1]).days) <= SAME_LENGTH:
                kind = a[3] if a[3] == b[3] else TWELVE
                ready.append((max(a[0], b[0]), a[1], a[2], kind, a[4] + sign * b[4]))
    return _once(ready)


def figures_of(facts: dict, accepted: dict) -> list[dict]:
    """Every figure of one set of filings (SEC's company facts, several companies' put together by facts_together): the table's
    rows but for `filings`."""
    kept: dict[tuple, list[tuple]] = {}

    def read(tag: str, item: Item) -> list[tuple]:
        if (tag, item.flow) not in kept:
            first = _first_known(_rows_of(facts, tag, item.unit), accepted, flow=item.flow)
            kept[(tag, item.flow)] = _twelve_months(first) if item.flow else [(day, None, end, BALANCE, value) for (_, end), (day, value) in sorted(first.items(), key=lambda one: one[0][1])]
        return kept[(tag, item.flow)]

    out = []
    for name, item in ITEMS.items():
        found = [(tag, read(tag, item)) for tag in item.tags]
        if item.parts:
            found += [(label, _made(read(a, item), read(b, item), item.parts.sign)) for label, a, b in item.parts.labels()]
        out += [{"date": day, "item": name, "tag": tag, "period_end": end, "kind": kind, "value": value}
                for tag, rows in found for day, _, end, kind, value in rows]
    return out
