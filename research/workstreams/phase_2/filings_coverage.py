"""
WHAT THE LAB'S FILED FIGURES COVER, by year and index (23 Dec 2026): a measurement for the design of how a feature reads
company numbers by the day each became public. It is not that build, and nothing in the lab reads it. NO RETURN IS READ,
NO CALL IS MADE. There is no pass mark. This text is committed before the count is made.

COUNTED OVER every member month of discovery and validation (January 2016 to May 2024) in each index: a name with no
company number or no facts file counts as a name without the figure. The facts are SEC's companyfacts files the lab
holds, of the company the key was that month (research.lab.company_numbers.filings_for, facts_together), 10-K, 10-Q,
20-F and 40-F and their amendments, in US dollars (or shares).

A FIGURE IS THERE where, from what was FILED on or before the month's as-of day, its newest period ends no more than 200
days before that day (a quarterly filer that has missed no report) under one of the tags listed for it. The count at 400
days is beside it. The first tag of the list that has such a figure is used; two tags are never mixed in one figure.
  a balance      the newest period end
  twelve months  a year as filed; or the year, plus the year to date, less the same part of the year before. That is how
                 a cash flow has to be read: a 10-Q gives one for the year to date only. No quarter is skipped
Each period keeps the value FIRST filed for it.
  market_cap     the lab's own, from its universe table (the newer of two share counts, at most 200 days old). It lacks
                 one where there is no close on the day, as in January 2016, before the first bar

COUNTED TOO
  - the nine items a feature is handed today (one.pit), as the engine reads them, at 200 days;
  - the inputs of a few well-known signals, all there at once (SIGNALS);
  - by sector over the whole window (today's label: WS00-L1), since banks have no gross profit and no current assets;
  - of the reports those facts come from: how many have SEC's acceptance time in the filing lists the lab holds, and how
    many were accepted later than the day they are dated as filed, New York time. If none was, "filed on or before the
    as-of day" is safe for a hold entered at the next day's close.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.filings_coverage
"""
from __future__ import annotations

import bisect
import gzip
import json
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path

RESULT = Path(__file__).resolve().parent / "results" / "filings_coverage.json"
FORMS = {"10-K", "10-Q", "20-F", "40-F"}
AGES = (200, 400)
WORKERS = 4
FIRST_FILED, LAST_FILED = "2015-01-01", "2024-05-31"

FLOWS = {
    "revenue": ("RevenueFromContractWithCustomerExcludingAssessedTax", "RevenueFromContractWithCustomerIncludingAssessedTax", "Revenues",
                "SalesRevenueNet", "SalesRevenueGoodsNet", "RevenuesNetOfInterestExpense"),
    "cost_of_revenue": ("CostOfRevenue", "CostOfGoodsAndServicesSold", "CostOfGoodsSold"),
    "gross_profit": ("GrossProfit",),
    "operating_income": ("OperatingIncomeLoss",),
    "pretax_income": ("IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest",
                      "IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLossFromEquityMethodInvestments"),
    "income_tax": ("IncomeTaxExpenseBenefit",),
    "net_income": ("NetIncomeLoss", "ProfitLoss", "NetIncomeLossAvailableToCommonStockholdersBasic"),
    "interest_expense": ("InterestExpense", "InterestExpenseDebt", "InterestAndDebtExpense", "InterestExpenseNonoperating"),
    "overheads": ("SellingGeneralAndAdministrativeExpense", "GeneralAndAdministrativeExpense"),
    "research_and_development": ("ResearchAndDevelopmentExpense", "ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost"),
    "depreciation": ("DepreciationDepletionAndAmortization", "DepreciationAmortizationAndAccretionNet", "DepreciationAndAmortization",
                     "Depreciation"),
    "operating_cash_flow": ("NetCashProvidedByUsedInOperatingActivities", "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"),
    "capital_spending": ("PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets"),
    "dividends_paid": ("PaymentsOfDividendsCommonStock", "PaymentsOfDividends"),
    "buybacks": ("PaymentsForRepurchaseOfCommonStock", "PaymentsForRepurchaseOfEquity"),
    "shares_sold": ("ProceedsFromIssuanceOfCommonStock", "ProceedsFromStockOptionsExercised", "ProceedsFromIssuanceOrSaleOfEquity"),
    "debt_raised": ("ProceedsFromIssuanceOfLongTermDebt", "ProceedsFromIssuanceOfDebt", "ProceedsFromDebtNetOfIssuanceCosts",
                    "ProceedsFromIssuanceOfSeniorLongTermDebt"),
    "debt_repaid": ("RepaymentsOfLongTermDebt", "RepaymentsOfDebt", "RepaymentsOfSeniorDebt"),
}
BALANCES = {
    "assets": ("Assets",), "liabilities": ("Liabilities",),
    "equity": ("StockholdersEquity", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"),
    "cash": ("CashAndCashEquivalentsAtCarryingValue", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents", "CashAndDueFromBanks"),
    "short_term_investments": ("ShortTermInvestments", "MarketableSecuritiesCurrent", "AvailableForSaleSecuritiesDebtSecuritiesCurrent"),
    "current_assets": ("AssetsCurrent",), "current_liabilities": ("LiabilitiesCurrent",),
    "receivables": ("AccountsReceivableNetCurrent", "ReceivablesNetCurrent"), "inventory": ("InventoryNet",),
    "payables": ("AccountsPayableCurrent", "AccountsPayableAndAccruedLiabilitiesCurrent"),
    "plant": ("PropertyPlantAndEquipmentNet",), "goodwill": ("Goodwill",), "retained_earnings": ("RetainedEarningsAccumulatedDeficit",),
    "long_term_debt": ("LongTermDebtNoncurrent", "LongTermDebtAndCapitalLeaseObligations", "LongTermDebt"),
    "debt_due_in_a_year": ("LongTermDebtCurrent", "DebtCurrent", "ShortTermBorrowings", "LongTermDebtAndCapitalLeaseObligationsCurrent"),
    "minority_interest": ("MinorityInterest",), "preferred_stock": ("PreferredStockValue",),
    "shares_engine_tag": ("CommonStockSharesOutstanding",), "shares_cover_page": ("dei:EntityCommonStockSharesOutstanding",),
}
IN_SHARES = {"shares_engine_tag", "shares_cover_page"}
_DEBT = (("long_term_debt",), ("debt_due_in_a_year",))
_LIABILITIES = (("liabilities",), ("assets", "equity"))
_GROSS = (("gross_profit",), ("revenue", "cost_of_revenue"))
# each signal: its inputs; each input: the ways it can be had; each way: the items it needs
SIGNALS = {
    "earnings yield": ((("net_income",),), (("market_cap",),)),
    "book to market": ((("equity",),), (("market_cap",),)),
    "sales yield": ((("revenue",),), (("market_cap",),)),
    "operating income over enterprise value": ((("operating_income",),), (("market_cap",),), (("cash",),), _DEBT),
    "free cash flow yield": ((("operating_cash_flow",),), (("capital_spending",),), (("market_cap",),)),
    "payout yield (a dividend or a buyback line)": ((("dividends_paid",), ("buybacks",)), (("market_cap",),)),
    "gross profit over assets": (_GROSS, (("assets",),)),
    "return on equity": ((("net_income",),), (("equity",),)),
    "cash flow over assets": ((("operating_cash_flow",),), (("assets",),)),
    "accruals": ((("net_income",),), (("operating_cash_flow",),), (("assets",),)),
    "Piotroski's inputs": ((("net_income",),), (("operating_cash_flow",),), (("assets",),), (("long_term_debt",),), (("current_assets",),),
                           (("current_liabilities",),), _GROSS, (("revenue",),), (("shares_cover_page",), ("shares_engine_tag",))),
    "debt over assets": (_DEBT, (("assets",),)),
    "liabilities over assets": (_LIABILITIES, (("assets",),)),
    "interest cover": ((("operating_income",),), (("interest_expense",),)),
    "net debt raised over assets": ((("debt_raised",), ("debt_repaid",)), (("assets",),)),
    "Altman's inputs": ((("current_assets",),), (("current_liabilities",),), (("assets",),), (("retained_earnings",),), (("operating_income",),),
                        _LIABILITIES, (("revenue",),), (("market_cap",),)),
}


def _day(text: str) -> date:
    return date.fromisoformat(text)


def rows_of(facts: dict, taxonomy: str, tag: str, unit: str) -> list[dict]:
    """The facts of one tag in one unit from the periodic reports, amendments included."""
    rows = (((facts.get("facts") or {}).get(taxonomy) or {}).get(tag) or {}).get("units", {}).get(unit, [])
    return [row for row in rows if (row.get("form") or "").split("/")[0] in FORMS and row.get("end") and row.get("filed") and row.get("val") is not None]


def _steps(ready: list[tuple]) -> list[tuple]:
    """[(from this day, the newest period end known, its value)], from (day known, period end, value) in any order."""
    out: list[tuple] = []
    for known_on, end, value in sorted(ready, key=lambda one: (one[0], one[1])):
        if not out or end > out[-1][1]:
            if out and out[-1][0] == known_on:
                out.pop()
            out.append((known_on, end, value))
    return out


def balances(rows: list[dict]) -> list[tuple]:
    first: dict[str, dict] = {}
    for row in rows:
        if row["end"] not in first or row["filed"] < first[row["end"]]["filed"]:
            first[row["end"]] = row
    return _steps([(_day(row["filed"]), _day(end), float(row["val"])) for end, row in first.items()])


def twelve_months(rows: list[dict]) -> list[tuple]:
    """The twelve months to each period end that has them, from the day the last piece was filed."""
    first: dict[tuple, dict] = {}
    for row in rows:
        if row.get("start"):
            period = (row["start"], row["end"])
            if period not in first or row["filed"] < first[period]["filed"]:
                first[period] = row
    years, parts = [], []
    for (start, end), row in first.items():
        a, b = _day(start), _day(end)
        days = (b - a).days
        one = (a, b, _day(row["filed"]), float(row["val"]))
        if 350 <= days <= 380:
            years.append(one)
        elif 75 <= days <= 290:
            parts.append(one)
    ready = [(filed, end, value) for _, end, filed, value in years]
    for a, b, filed, value in parts:
        whole = [year for year in years if abs((a - year[1]).days - 1) <= 5]                    # the year that ended as this part began
        for y_start, _, y_filed, y_value in whole[:1]:
            before = [part for part in parts if abs((part[0] - y_start).days) <= 5 and abs((b - part[1]).days - 364) <= 9]
            if before:
                match = min(before, key=lambda part: abs((b - part[1]).days - 365))
                ready.append((max(filed, y_filed, match[2]), b, y_value + value - match[3]))
    return _steps(ready)


def known(steps: list[tuple], day: date) -> tuple | None:
    """(period end, value) of the newest period known on `day`."""
    at = bisect.bisect_right([step[0] for step in steps], day) - 1
    return (steps[at][1], steps[at][2]) if at >= 0 else None


def newest(by_tag: list[list[tuple]], day: date, *, max_age: int) -> tuple | None:
    """(which tag, period end, value) of the first tag with a figure no older than `max_age` days on `day`."""
    for k, steps in enumerate(by_tag):
        got = known(steps, day)
        if got and (day - got[0]).days <= max_age:
            return (k, *got)
    return None


def covered(signal: tuple, have: set) -> bool:
    return all(any(set(way) <= have for way in group) for group in signal)


def accepted_on(stamp: str) -> tuple[date, str]:
    """SEC's acceptance time (UTC) as a New York day and time."""
    from zoneinfo import ZoneInfo

    when = datetime.fromisoformat(stamp.replace("Z", "+00:00")).astimezone(ZoneInfo("America/New_York"))
    return when.date(), when.strftime("%H:%M")


def series_of(facts: dict) -> dict:
    """{item: [its steps under each tag of its list]}."""
    out = {}
    for table, read in ((FLOWS, twelve_months), (BALANCES, balances)):
        for item, tags in table.items():
            unit = "shares" if item in IN_SHARES else "USD"
            out[item] = [read(rows_of(facts, *(tag.split(":") if ":" in tag else ("us-gaap", tag)), unit)) for tag in tags]
    return out


def _facts_file(cik: str):
    from research.lab import paths
    from research.lab0 import edgar_raw

    for folder in ("edgar", "edgar_phase1"):
        path = paths.raw(folder, "companyfacts") / f"CIK{cik}.json.gz"
        if path.is_file():
            return edgar_raw.read_json(path)
    return None


def one_company(job: tuple) -> dict:
    """One set of filings (filings_for's answer) on each of its days: the items there at each age, the engine's nine, and
    the reports its facts come from."""
    from engine.data_sources import edgar_fundamentals
    from research.lab import company_numbers as numbers

    parts, days = job
    read = [(_facts_file(cik), last) for cik, last in parts]
    read = [(facts, last) for facts, last in read if facts is not None]
    if not read:
        return {"no_file": True, "days": {}, "reports": {}}
    facts = numbers.facts_together(read)
    series, engine = series_of(facts), edgar_fundamentals.pit_series_from_facts(facts)
    found = {}
    for day in days:
        at = {}
        for age in AGES:
            at[age] = {item for item, by_tag in series.items() if newest(by_tag, day, max_age=age)}
        limit = day.isoformat()
        ends = {metric: max((fact["end"] for fact in rows if fact["filed"] <= limit), default=None) for metric, rows in engine.items()}
        at["engine"] = {metric for metric, end in ends.items() if end and (day - _day(end)).days <= AGES[0]}
        found[day] = at
    reports = {row["accn"]: row["filed"] for tag in ("Assets", "NetIncomeLoss", "StockholdersEquity") for row in rows_of(facts, "us-gaap", tag, "USD")
               if FIRST_FILED <= row["filed"] <= LAST_FILED}
    return {"no_file": False, "days": found, "reports": reports}


def _read_any(path: Path):
    body = path.read_bytes()
    return json.loads(gzip.decompress(body) if body[:2] == b"\x1f\x8b" else body)


def times_in(path: str) -> dict:
    """{accession number: SEC's acceptance time} of one filing list, for the days asked."""
    body = _read_any(Path(path))
    lists = body["filings"]["recent"] if "filings" in body else body
    return {number: stamp for number, stamp, filed in zip(lists["accessionNumber"], lists["acceptanceDateTime"], lists["filingDate"])
            if FIRST_FILED <= filed <= LAST_FILED and stamp}


_KEPT: list = []


def start_worker() -> None:
    """Every process of its own starts as the script does: on the lab's scratch database, and unable to make a call."""
    from research.lab import paths, pull
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    _KEPT.append(pull.no_network())
    _KEPT[-1].__enter__()


def main() -> None:
    from concurrent.futures import ProcessPoolExecutor

    import pandas as pd

    from research.lab import company_numbers as numbers
    from research.lab import paths, results, run_settings
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    rows, jobs = [], defaultdict(set)
    for index in ("sp500", "sp400"):
        settings = run_settings.for_index(index)
        source, months = settings.source(), settings.months_in()
        table = pd.read_parquet(run_settings.default_tables(index)["universe"], columns=["month", "ticker", "sector", "market_cap"])
        facts = {(row.month, row.ticker): (row.sector, row.market_cap == row.market_cap) for row in table.itertuples()}
        for month in months:
            for key in settings.members[month.label]:
                parts = tuple(numbers.filings_for(key, month.as_of, month.entry, source.today, source.earlier, source.carried))
                sector, has_cap = facts.get((month.label, key), (None, False))
                rows.append((index, month.label[:4], parts, month.as_of, sector if isinstance(sector, str) else "none", has_cap))
                if parts:
                    jobs[parts].add(month.as_of)
    asked = [(parts, sorted(days)) for parts, days in jobs.items()]
    lists = [str(path) for folder in ("edgar/submissions", "edgar_phase1/submissions", "edgar_phase1/submissions_older")
             for path in sorted(paths.raw(*folder.split("/")).glob("CIK*"))]
    with ProcessPoolExecutor(WORKERS, initializer=start_worker) as pool:
        found = dict(zip([job[0] for job in asked], pool.map(one_company, asked, chunksize=8)))
        times: dict = {}
        for got in pool.map(times_in, lists, chunksize=32):
            times.update(got)

    items = [*FLOWS, *BALANCES, "market_cap"]
    engine_items = None
    total, by_sector, no_file = defaultdict(int), defaultdict(int), defaultdict(int)
    count = {what: defaultdict(lambda: defaultdict(int)) for what in ("200", "400", "engine", "signals", "sector_200")}
    for index, year, parts, day, sector, has_cap in rows:
        for where in ((index, year), (index, "all")):
            total[where] += 1
        by_sector[(index, sector)] += 1
        got = found.get(parts)
        if not got or got["no_file"]:
            no_file[(index, year)] += 1
            no_file[(index, "all")] += 1
            at = {200: set(), 400: set(), "engine": set()}
        else:
            at = got["days"][day]
        have = {age: at[age] | ({"market_cap"} if has_cap else set()) for age in AGES}
        for where in ((index, year), (index, "all")):
            for age in AGES:
                for item in have[age]:
                    count[str(age)][item][where] += 1
            for item in at["engine"]:
                count["engine"][item][where] += 1
            for name, signal in SIGNALS.items():
                count["signals"][name][where] += covered(signal, have[200])
        for item in have[200]:
            count["sector_200"][item][(index, sector)] += 1
    engine_items = sorted(count["engine"])

    def shares(of: dict, names, bottom: dict) -> dict:
        return {name: {index: {str(where): round(100.0 * of[name][(index, where)] / n, 1) for (i, where), n in sorted(bottom.items()) if i == index}
                       for index in ("sp500", "sp400")} for name in names}

    reports = {number: filed for got in found.values() for number, filed in got["reports"].items()}
    timed = {number: accepted_on(times[number]) for number in reports if number in times}
    late = [number for number, (day, _) in timed.items() if day > _day(reports[number])]
    apple = {day: {item: newest(steps, _day(day), max_age=200) for item, steps in series_of(_facts_file("0000320193")).items()
                   if item in ("revenue", "operating_cash_flow", "net_income")} for day in ("2023-05-31",)}
    got = {"what": "the share (%) of member months with each figure; the method is the script's own text", "no_return_read": True,
           "member_months": {f"{index} {year}": n for (index, year), n in sorted(total.items())},
           "member_months_with_no_company_number_or_facts_file": {f"{index} {year}": n for (index, year), n in sorted(no_file.items())},
           "companies": len(asked), "at_200_days": shares(count["200"], items, total), "at_400_days": shares(count["400"], items, total),
           "handed_today_at_200_days": shares(count["engine"], engine_items, total), "signals_at_200_days": shares(count["signals"], SIGNALS, total),
           "by_sector_at_200_days": shares(count["sector_200"], items, by_sector),
           "sector_member_months": {f"{index} {sector}": n for (index, sector), n in sorted(by_sector.items())},
           "filing_times": {"reports": len(reports), "with_an_acceptance_time": len(timed), "accepted_after_the_day_they_are_dated": len(late),
                            "accepted_at_or_after_1600_on_that_day": sum(day == _day(reports[n]) and at >= "16:00" for n, (day, at) in timed.items()),
                            "accepted_before_that_day": sum(day < _day(reports[n]) for n, (day, _) in timed.items()), "late_ones": late[:20]},
           "a_check_by_hand_apple": apple}
    print(results.write_new(RESULT, got, default=str).name, len(rows), "member months,", len(asked), "sets of filings")
    print(got["filing_times"], apple)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
