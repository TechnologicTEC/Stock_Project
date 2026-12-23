"""
WHAT THE CHANGES SUGGESTED TO THE ITEM LIST WOULD DO (23 Dec 2026), measured before they are put to the owner. It follows
filed_items_tags.py, whose result (results/filed_items_tags.json) was read first: every item with more than one tag was flagged
there, so the flag did not sort them. NO RETURN IS READ, NO CALL IS MADE. This text is committed before the count is made.
Nothing is adopted here: the list is the owner's to settle.

THE LISTS SUGGESTED are PROPOSED below. An item that is not in it keeps its list. Two balances in it are MADE from two others
of the same day, dated by the later of the two (rule 9):
     long-term debt less the part due in a year     LongTermDebt less LongTermDebtCurrent
     maturing debt and short-term borrowings        LongTermDebtCurrent plus ShortTermBorrowings

COUNTED
  A. IS IT THE RIGHT LINE? A tag's figures, only for the periods where it is the one used (the first on its list that has the
     period), held to a figure made from other lines of the same period:
       revenue           operating income plus all costs and expenses (OperatingIncomeLoss, CostsAndExpenses), for the list
                         as it stands and for the one suggested
       cost of revenue   revenue, by the list suggested, less gross profit as filed
  B. DO THE MADE BALANCES HOLD? Long-term debt less the part due in a year against LongTermDebtNoncurrent; maturing debt and
     short-term borrowings against DebtCurrent.
  C. PARENT OR WHOLE GROUP? Of the member months whose net income comes from ProfitLoss, and of those whose equity comes from
     the tag that includes minority holders: the share where the company has a minority interest, not zero, in the last 400
     days. Where it has none, the two meanings are one.
  D. WHAT IT COSTS. For each item in PROPOSED: the share (%) of member months covered at 200 days by the list as it stands and
     by the one suggested, and the share of the months both cover whose figure moves by more than 1%.
Periods, windows and the 1% are those of filed_items_tags.py.

THE RULES, set before looking. SalesRevenueGoodsNet and each tag of cost of revenue is suggested for keeping where, in A, it is
off by more than 1% in no more than 10% of its periods, on at least 20 companies. The new order for revenue is suggested only if
fewer of its periods are off than now. A made balance is suggested only if it is off in B less than half as often as the tag it
would replace is in filed_items_tags.json (LongTermDebt 59.8%; LongTermDebtCurrent 50.0%). A suggestion that fails is reported as
failed and is not put forward.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.filed_items_proposals
"""
from __future__ import annotations

from collections import defaultdict
from pathlib import Path

from research.workstreams.phase_2 import filed_items_tags as tags_of
from research.workstreams.phase_2 import filings_coverage as cover

RESULT = Path(__file__).resolve().parent / "results" / "filed_items_proposals.json"
LONG_TERM, DUE = "LongTermDebt less LongTermDebtCurrent", "LongTermDebtCurrent plus ShortTermBorrowings"
MADE = {LONG_TERM: ("LongTermDebt", "LongTermDebtCurrent", -1), DUE: ("LongTermDebtCurrent", "ShortTermBorrowings", 1)}
PROPOSED = {
    "revenue": ("Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "RevenueFromContractWithCustomerIncludingAssessedTax",
                "SalesRevenueNet", "SalesRevenueGoodsNet"),
    "net_income": ("NetIncomeLoss", "ProfitLoss"),
    "overheads": ("SellingGeneralAndAdministrativeExpense",),
    "depreciation": ("DepreciationDepletionAndAmortization", "DepreciationAmortizationAndAccretionNet", "DepreciationAndAmortization"),
    "buybacks": ("PaymentsForRepurchaseOfCommonStock",),
    "shares_sold": ("ProceedsFromIssuanceOfCommonStock", "ProceedsFromIssuanceOrSaleOfEquity"),
    "debt_raised": ("ProceedsFromIssuanceOfLongTermDebt", "ProceedsFromIssuanceOfDebt", "ProceedsFromDebtNetOfIssuanceCosts"),
    "debt_repaid": ("RepaymentsOfLongTermDebt", "RepaymentsOfDebt"),
    "cash": ("CashAndCashEquivalentsAtCarryingValue", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents"),
    "payables": ("AccountsPayableCurrent",),
    "long_term_debt": ("LongTermDebtNoncurrent", "LongTermDebtAndCapitalLeaseObligations", LONG_TERM),
    "debt_due_in_a_year": ("DebtCurrent", DUE, "LongTermDebtAndCapitalLeaseObligationsCurrent", "LongTermDebtCurrent", "ShortTermBorrowings"),
}
WITH_MINORITY = {"net_income": 1, "equity": 1}                           # the place on today's list of the tag that includes minority holders


def made_rows(rows_a: list[dict], rows_b: list[dict], *, sign: int) -> list[dict]:
    """The balances made from two tags' facts: a day that both have, each as first filed, dated by the later of the two."""
    first: list[dict] = []
    for rows in (rows_a, rows_b):
        kept: dict[str, dict] = {}
        for row in rows:
            if row["end"] not in kept or row["filed"] < kept[row["end"]]["filed"]:
                kept[row["end"]] = row
        first.append(kept)
    a, b = first
    return [{"end": end, "val": float(a[end]["val"]) + sign * float(b[end]["val"]), "filed": max(a[end]["filed"], b[end]["filed"])}
            for end in sorted(set(a) & set(b))]


def by_tag_used(figures: dict) -> dict:
    """{tag: {period: value}} with each period left to the first tag that has it."""
    out, taken = {}, set()
    for tag, found in figures.items():
        out[tag] = {period: value for period, value in found.items() if period not in taken}
        taken |= set(found)
    return out


def compared_months(now: tuple | None, proposed: tuple | None) -> set:
    """Which lists give a member month a figure, and "moved" where both do and they are more than 1% apart. Each is
    cover.newest's answer: (which tag, period end, value)."""
    out = {name for name, got in (("now", now), ("proposed", proposed)) if got}
    if len(out) == 2 and abs(tags_of.differences({0: now[2]}, {0: proposed[2]})[0]) > tags_of.OFF:
        out.add("moved")
    return out


def _rows(facts: dict, item: str, tag: str) -> list[dict]:
    if tag in MADE:
        a, b, sign = MADE[tag]
        return made_rows(tags_of._tag_rows(facts, item, a), tags_of._tag_rows(facts, item, b), sign=sign)
    return tags_of._tag_rows(facts, item, tag)


def one_companys_checks(facts: dict) -> dict:
    """{what is checked: its differences} for one SEC number's facts: A and B."""
    def figures(item: str, tags: tuple, *, flow: bool = True) -> dict:
        return {tag: tags_of.first_filed(_rows(facts, item, tag), flow=flow) for tag in tags}

    def together(found: dict) -> dict:
        return {period: value for part in found.values() for period, value in part.items()}

    out = {}
    income, costs = (tags_of.first_filed(tags_of._tag_rows(facts, "operating_income", tag), flow=True) for tag in ("OperatingIncomeLoss", "CostsAndExpenses"))
    whole = {period: income[period] + costs[period] for period in income if period in costs}
    used = {}
    for name, tags in (("now", cover.FLOWS["revenue"]), ("proposed", PROPOSED["revenue"])):
        used = by_tag_used(figures("revenue", tags))                     # the last one read is the list suggested
        for tag, found in used.items():
            out[(f"A revenue, {name}", tag)] = tags_of.differences(whole, found)
        out[(f"A revenue, {name}", "all")] = tags_of.differences(whole, together(used))
    gross = tags_of.first_filed(tags_of._tag_rows(facts, "gross_profit", "GrossProfit"), flow=True)
    cost_by_gross = tags_of.less(together(used), gross)
    for tag, found in by_tag_used(figures("cost_of_revenue", cover.FLOWS["cost_of_revenue"])).items():
        out[("A cost of revenue", tag)] = tags_of.differences(cost_by_gross, found)
    for item, tag, own in (("long_term_debt", LONG_TERM, "LongTermDebtNoncurrent"), ("debt_due_in_a_year", DUE, "DebtCurrent")):
        both = figures(item, (own, tag), flow=False)
        out[("B", tag)] = tags_of.differences(both[own], both[tag])
    return out


def one_set(job: tuple) -> tuple[dict, dict]:
    """({day: {item: compared_months, and "minority": the items it matters for}}, {SEC number: one_companys_checks})."""
    from research.lab import company_numbers as numbers

    parts, days = job
    read = [(cik, cover._facts_file(cik), last) for cik, last in parts]
    read = [one for one in read if one[1] is not None]
    if not read:
        return {}, {}
    facts = numbers.facts_together([(one, last) for _, one, last in read])
    now = cover.series_of(facts)
    proposed = {item: [(cover.twelve_months if item in cover.FLOWS else cover.balances)(_rows(facts, item, tag)) for tag in tags]
                for item, tags in PROPOSED.items()}
    out = {}
    for day in days:
        at = {item: compared_months(cover.newest(now[item], day, max_age=tags_of.AGE), cover.newest(by_tag, day, max_age=tags_of.AGE))
              for item, by_tag in proposed.items()}
        minority = cover.newest(now["minority_interest"], day, max_age=400)
        for item, place in WITH_MINORITY.items():
            got = cover.newest(now[item], day, max_age=tags_of.AGE)
            if got and got[0] == place:
                at[("group", item)] = {"whole group", *({"has minority holders"} if minority and minority[2] else set())}
        out[day] = at
    return out, {cik: one_companys_checks(one) for cik, one, _ in read}


def main() -> None:
    from concurrent.futures import ProcessPoolExecutor

    from research.lab import company_numbers as numbers
    from research.lab import paths, results, run_settings
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    rows, jobs = [], defaultdict(set)
    for index in ("sp500", "sp400"):
        settings = run_settings.for_index(index)
        source, months = settings.source(), settings.months_in()
        for month in months:
            for key in settings.members[month.label]:
                parts = tuple(numbers.filings_for(key, month.as_of, month.entry, source.today, source.earlier, source.carried))
                rows.append((index, parts, month.as_of))
                if parts:
                    jobs[parts].add(month.as_of)
    asked = [(parts, sorted(days)) for parts, days in jobs.items()]
    found, checks = {}, {}
    with ProcessPoolExecutor(cover.WORKERS, initializer=cover.start_worker) as pool:
        for (parts, _), (at, of_companies) in zip(asked, pool.map(one_set, asked, chunksize=8)):
            found[parts] = at
            checks.update(of_companies)

    total, count = defaultdict(int), defaultdict(int)
    for index, parts, day in rows:
        total[index] += 1
        for item, says in found.get(parts, {}).get(day, {}).items():
            for word in says:
                count[(item, word, index)] += 1

    def share(top: int, bottom: int) -> float | None:
        return round(100.0 * top / bottom, 1) if bottom else None

    both = {}
    for item in PROPOSED:
        both[item] = {}
        for index in ("sp500", "sp400"):
            now, new, moved = (count[(item, word, index)] for word in ("now", "proposed", "moved"))
            both[item][index] = {"covered_now": share(now, total[index]), "covered_as_suggested": share(new, total[index]),
                                 "moved_by_over_1_percent_of_the_suggested": share(moved, new)}
    minority = {item: {index: {"member_months": count[(("group", item), "whole group", index)],
                               "with_minority_holders": share(count[(("group", item), "has minority holders", index)],
                                                              count[(("group", item), "whole group", index)])} for index in ("sp500", "sp400")}
                for item in WITH_MINORITY}
    names = next(got for got in checks.values() if got)
    result = {"what": "the changes suggested to the item list, measured; the method is the script's own text", "no_return_read": True,
              "member_months": dict(total), "lists_suggested": {item: list(tags) for item, tags in PROPOSED.items()},
              "a_and_b": [{"check": check, "tag": tag, **tags_of.tally({cik: got[(check, tag)] for cik, got in checks.items()})} for check, tag in names],
              "c_minority_holders": minority, "d_coverage": both}
    print(results.write_new(RESULT, result).name, dict(total))
    for one in result["a_and_b"]:
        print(one["check"], "|", one["tag"][:52], "| co", one["companies"], "per", one["periods"], ">1%", one["off_by_over_1_percent"], ">10%",
              one["off_by_over_10_percent"], "larger", one["other_is_larger"], "smaller", one["other_is_smaller"])
    print("C", minority)
    for item, got in both.items():
        print("D", item, *(tuple(one.values()) for one in got.values()))


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
