"""WS-02, part 1: for the ideas that today's tables cannot build, whether SEC's facts already on disk hold what they need. A count and nothing else:
no limit is set, NO RETURN IS READ and no call is made. This text is committed before the first run.

TWO QUESTIONS, over the member months of discovery and validation that are not financial companies (SIC 6000 to 6999, today's code), in each index:
  LINES    for each line that is not among the lab's 40 items (LINES, with the tags looked for, in order): the share with a figure in date (its period ended at
           most 200 days before the scoring day), and the share that also has the same tag's figure a year before. For a line of the cash flow
           statement the figure is twelve months, which is already a year's change, so the year before does not matter
  DEPTH    for six of the lab's own items: the share whose newest figure in date has another one, two, three, four and five years before it, by the same
           tag, and by any tag of the item (a company that changed its revenue tag in 2018 has no older figure under the new one)
AND TOGETHER, for the cash-based profitability of Ball and others (2016), in its two versions:
  balance sheet    gross profit and overheads there, and how many of the six changes (receivables, inventory, prepaid costs, deferred revenue, payables,
                   accrued costs) are there both years
  cash flow        gross profit and overheads there, with the year's change in receivables and in payables from the cash flow statement

HOW A FIGURE IS READ: by the arithmetic of research.lab.filed_figures (the first value made public, twelve months put together from the pieces, a figure on two
bases left out). One thing is rougher than the lab's table: a figure is dated by its filing day, without SEC's acceptance time. So these
shares are close to what the table would give, and are not the table's.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.ws_02.facts_on_disk
"""
from __future__ import annotations

from collections import defaultdict
from pathlib import Path

import numpy as np

UP = "IncreaseDecreaseIn"
# {line: (is it twelve months, its tags in order)}
LINES = {
    "prepaid costs": (False, ("PrepaidExpenseCurrent", "PrepaidExpenseAndOtherAssetsCurrent")),
    "deferred revenue, within a year": (False, ("ContractWithCustomerLiabilityCurrent", "DeferredRevenueCurrent")),
    "deferred revenue, after a year": (False, ("ContractWithCustomerLiabilityNoncurrent", "DeferredRevenueNoncurrent")),
    "accrued costs": (False, ("AccruedLiabilitiesCurrent", "OtherAccruedLiabilitiesCurrent")),
    "payables and accrued costs in one": (False, ("AccountsPayableAndAccruedLiabilitiesCurrent",)),
    "taxes payable": (False, ("AccruedIncomeTaxesCurrent", "TaxesPayableCurrent")),
    "gross plant": (False, ("PropertyPlantAndEquipmentGross",)),
    "intangibles": (False, ("IntangibleAssetsNetExcludingGoodwill", "FiniteLivedIntangibleAssetsNet")),
    "other current assets": (False, ("OtherAssetsCurrent",)),
    "other current liabilities": (False, ("OtherLiabilitiesCurrent",)),
    "other liabilities after a year": (False, ("OtherLiabilitiesNoncurrent",)),
    "change in receivables, cash flow statement": (True, (UP + "AccountsReceivable", UP + "Receivables", UP + "AccountsAndOtherReceivables")),
    "change in inventory, cash flow statement": (True, (UP + "Inventories",)),
    "change in payables, cash flow statement": (True, (UP + "AccountsPayable", UP + "AccountsPayableAndAccruedLiabilities", UP + "AccountsPayableTrade")),
    "change in accrued costs, cash flow statement": (True, (UP + "AccruedLiabilities", UP + "OtherAccruedLiabilities")),
    "change in deferred revenue, cash flow statement": (True, (UP + "ContractWithCustomerLiability", UP + "DeferredRevenue")),
    "deferred tax expense": (True, ("DeferredIncomeTaxExpenseBenefit", "DeferredIncomeTaxesAndTaxCredits")),
    "investing cash flow": (True, ("NetCashProvidedByUsedInInvestingActivities", "NetCashProvidedByUsedInInvestingActivitiesContinuingOperations")),
    "financing cash flow": (True, ("NetCashProvidedByUsedInFinancingActivities", "NetCashProvidedByUsedInFinancingActivitiesContinuingOperations")),
}
DEPTH = ("net_income", "revenue", "gross_profit", "overheads", "inventory", "assets")
OF_THE_LAB = ("receivables", "inventory", "payables")
SIX = (*OF_THE_LAB, "prepaid costs", "deferred revenue, within a year", "accrued costs")
YEARS_BACK, MAX_AGE, NEAR, WORKERS = (1, 2, 3, 4, 5), 200, 9, 6
RESULTS = Path(__file__).resolve().parent / "results"


def figures(facts: dict, tag: str, twelve: bool) -> list[tuple]:
    """[(the day it was filed, the day its period ended)] of every figure of a tag that has a value."""
    from research.lab import filed_figures as filed

    rows = filed._over_when_filed(filed._rows_of(facts, tag, "USD"), {})
    first = filed._first_known(rows, {}, flow=twelve)
    if not twelve:
        return [(day, end) for (_, end), (day, _) in first.items()]
    return [(one[0], one[2]) for one in filed._twelve_months(first, filed._versions(rows, {})) if one[4] == one[4]]


def made(gross: dict) -> list[list[tuple]]:
    """The figures of gross profit: its own tag's, then revenue less its cost where both have the period."""
    ends = defaultdict(list)
    for tag in gross["cost"]:
        for day, end in tag:
            ends[end].append(day)
    return [*gross["own"], [(max(day, min(ends[end])), end) for tag in gross["sales"] for day, end in tag if end in ends]]


def back(by_tag: list[list[tuple]], day) -> tuple[bool, set, set]:
    """(is there a figure in date on the day, the years back that its own tag has, the years back that any tag has)."""
    known = [np.array([end for filed_on, end in tag if filed_on <= day], dtype="datetime64[D]") for tag in by_tag]
    today = np.datetime64(day, "D")
    for ends in known:
        if len(ends) and (today - ends.max()).astype(int) <= MAX_AGE:
            newest = ends.max()

            def has(some) -> set:
                apart = (newest - some).astype(int)
                return {n for n in YEARS_BACK if (abs(apart - 365.25 * n) <= NEAR).any()}

            return True, has(ends), has(np.concatenate(known))
    return False, set(), set()


def one_company(job: tuple) -> dict:
    """{day: {what: (now, a year before)} and {"depth": ...}} of one set of filings on each of its days."""
    from research.lab import company_numbers as numbers
    from research.lab import filed_figures as filed
    from research.workstreams.phase_2 import filings_coverage as cover

    parts, days = job
    read = [(facts, last) for facts, last in ((cover._facts_file(cik), last) for cik, last in parts) if facts is not None]
    if not read:
        return {}
    facts = numbers.facts_together(read)

    def of(item: str) -> list[list[tuple]]:
        return [figures(facts, tag, filed.ITEMS[item].flow) for tag in filed.ITEMS[item].tags]

    gross = made({"own": of("gross_profit"), "sales": of("revenue"), "cost": of("cost_of_revenue")})
    every = {line: [figures(facts, tag, twelve) for tag in tags] for line, (twelve, tags) in LINES.items()}
    every |= {item: gross if item == "gross_profit" else of(item) for item in {*DEPTH, *OF_THE_LAB}}
    return {day: {name: back(by_tag, day) for name, by_tag in every.items()} for day in days}


def counted(rows: list[tuple]) -> dict:
    """The shares (%) of one index's member months. rows: [(year, one_company's answer for the day, or {} )]."""
    nothing = (False, set(), set())

    def share(test, of=None) -> float | None:
        some = [got for _, got in (of if of is not None else rows)]
        return round(100.0 * sum(bool(test(got)) for got in some) / len(some), 1) if some else None

    def there(name):
        return lambda got: got.get(name, nothing)[0]

    def both_years(name):
        return lambda got: 1 in got.get(name, nothing)[1]

    def base(got) -> bool:
        return there("gross_profit")(got) and there("overheads")(got)

    def changes(got) -> int:
        return sum(both_years(name)(got) for name in SIX)

    by_year = defaultdict(list)
    for row in rows:
        by_year[row[0]].append(row)
    with_base = [row for row in rows if base(row[1])]
    cash = lambda got: base(got) and there("change in receivables, cash flow statement")(got) and there("change in payables, cash flow statement")(got)  # noqa: E731
    return {"member_months_not_financial": len(rows),
            "lines": {name: {"now": share(there(name)), "and_a_year_before": None if twelve else share(both_years(name)),
                             "now_by_year": {y: share(there(name), some) for y, some in sorted(by_year.items())}} for name, (twelve, _) in LINES.items()},
            "depth": {name: {"now": share(there(name)), "same_tag": {n: share(lambda got: n in got.get(name, nothing)[1]) for n in YEARS_BACK},
                             "any_tag": {n: share(lambda got: n in got.get(name, nothing)[2]) for n in YEARS_BACK},
                             "all_five_years_any_tag": share(lambda got: got.get(name, nothing)[2] == set(YEARS_BACK))} for name in DEPTH},
            "cash_based_profitability": {
                "gross_profit_and_overheads": share(base), "balance_sheet_of_those_how_many_of_the_six_changes": {n: share(lambda got: changes(got) == n, with_base) for n in range(7)},
                "of_those_each_change": {name: share(both_years(name), with_base) for name in SIX},
                "cash_flow_version": share(cash), "cash_flow_version_by_year": {y: share(cash, some) for y, some in sorted(by_year.items())},
                "of_those_each_cash_flow_line": {name: share(there(name), with_base) for name in LINES if name.endswith("statement")}}}


def main() -> None:
    from concurrent.futures import ProcessPoolExecutor

    from research.lab import company_numbers as numbers
    from research.lab import paths, run_settings, working_copy
    from research.lab.results import write_new
    from research.lab0 import guard
    from research.workstreams.phase_2 import filings_coverage as cover

    guard.use_scratch(paths.scratch_db())
    commit = working_copy.require_clean()
    asked, jobs = defaultdict(list), defaultdict(set)
    for index in ("sp500", "sp400"):
        lab = run_settings.for_index(index)
        source, codes = lab.source(), lab.lab_table("sic_codes").frame
        financial = {(day, key) for day, key, code in zip(codes["date"], codes["key"], codes["sic"]) if code.startswith("6")}
        for month in lab.months_in():
            for key in lab.members[month.label]:
                if (month.as_of, key) in financial:
                    continue
                parts = tuple(numbers.filings_for(key, month.as_of, month.entry, source.today, source.earlier, source.carried))
                asked[index].append((month.label[:4], parts, month.as_of))
                if parts:
                    jobs[parts].add(month.as_of)
    work = [(parts, sorted(days)) for parts, days in jobs.items()]
    with ProcessPoolExecutor(WORKERS, initializer=cover.start_worker) as pool:
        found = dict(zip(jobs, pool.map(one_company, work, chunksize=8)))
    got = {"what_it_is": "whether SEC's facts on disk hold what the ideas outside today's tables need; no return is read", "commit": commit,
           "tags": {name: list(tags) for name, (_, tags) in LINES.items()},
           **{index: counted([(year, found.get(parts, {}).get(day, {})) for year, parts, day in rows]) for index, rows in asked.items()}}
    print("written to", write_new(RESULTS / "facts_on_disk.json", got).name)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
