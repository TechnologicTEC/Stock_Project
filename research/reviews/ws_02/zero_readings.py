"""
Is a line that WS-02 reads as zero really nil? For every value of WS02-NOA and WS02-ACCR in which a blank line was read as
zero, SEC's own facts for the company (the files the lab's table was made from) are opened for the day of assets: was a
figure other than zero filed for that day, by the scoring day, under a tag that is NOT on the lab's list for the line? The
lab's marks hold a zero back only for the tags on its list, or once on it. NO RETURN IS COMPUTED OR READ HERE, the harness
is not run, no call is made, and no month from June 2024 on is asked for.

A blank is read as zero where the helper says it may be (research.lab.features.filed, may_be_zero) and the registered
definition names the line: long_term_debt, minority_interest and short_term_investments in WS02-NOA; short_term_investments,
debt_due_in_a_year and short_term_borrowings in WS02-ACCR. It is found here as research/lab/features/ws_02/parts.py finds it,
on the lab's own panel.

THE TAGS LOOKED FOR, fixed before the run from what each tag means (us-gaap, a balance in US dollars, in a 10-K, 10-Q, 20-F
or 40-F or an amendment, filed on or before the scoring day, for the day of assets). Each is counted on its own, so that a
reader can leave one out:
  short_term_investments   investments held as current assets under another name (OTHER_INVESTMENTS); and
                           CashCashEquivalentsAndShortTermInvestments where it is above the cash figure the feature read
  long_term_debt           debt that its name says is long-term (LONG_DEBT); and, counted apart, a total of debt that may
                           hold a part due within a year (ALL_DEBT)
  minority_interest        the whole group's equity less the parent's, where both were filed for the day (the feature read
                           the parent's); and the other names for the minority holders' share (OTHER_MINORITY)
  debt_due_in_a_year and short_term_borrowings
                           debt held as a current liability under another name (OTHER_CURRENT_DEBT)
WHAT IS WRITTEN DOWN for each line: the name-months read as zero; those of a company whose facts could be opened; those with
a figure other than zero under one of the tags; the companies; the name-months by tag; and how large the figure is beside
assets (the middle one, and how many are over 1%, 5% and 10% of assets). For WS02-ACCR the same for the CHANGE over the
year in those tags, beside the average of assets, since the feature reads a change. With the plain pattern beside each
list: every other us-gaap tag whose name holds the line's plain words, as a check on what a list may miss.

NO RULE IS TAKEN FROM IT. These are counts of what was filed. Whether a tag means the lab's line is said in the review, a
tag at a time; no company is guessed and no amount is read as something it is not named.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.ws_02.zero_readings sp500
    and the same with sp400
"""
from __future__ import annotations

import gzip
import json
import re
from collections import Counter
from datetime import date
from pathlib import Path

import numpy as np

from research.reviews.ws_02 import compare
from research.reviews.ws_02 import own_version as own

RESULTS = Path(__file__).resolve().parent / "results"
FORMS = {"10-K", "10-Q", "20-F", "40-F"}
SUM_WITH_CASH = "CashCashEquivalentsAndShortTermInvestments"
GROUP, PARENT = own.GROUP_EQUITY, "StockholdersEquity"
OTHER_INVESTMENTS = (
    "AvailableForSaleSecuritiesCurrent", "HeldToMaturitySecuritiesCurrent", "TradingSecuritiesCurrent", "OtherShortTermInvestments",
    "DebtSecuritiesAvailableForSaleExcludingAccruedInterestCurrent", "DebtSecuritiesHeldToMaturityExcludingAccruedInterestAfterAllowanceForCreditLossCurrent",
    "DebtSecuritiesHeldToMaturityAmortizedCostAfterAllowanceForCreditLossCurrent", "EquitySecuritiesFvNiCurrent",
    "AvailableForSaleSecuritiesEquitySecuritiesCurrent", "DebtSecuritiesCurrent", "CertificatesOfDepositAtCarryingValue", "TimeDepositsAtCarryingValue")
LONG_DEBT = (
    "ConvertibleLongTermNotesPayable", "SeniorLongTermNotes", "UnsecuredLongTermDebt", "SecuredLongTermDebt", "LongTermNotesAndLoans", "LongTermNotesPayable",
    "LongTermLineOfCredit", "LongTermLoansPayable", "ConvertibleDebtNoncurrent", "OtherLongTermDebtNoncurrent", "SubordinatedLongTermDebt",
    "JuniorSubordinatedLongTermNotes", "LongTermCommercialPaperNoncurrent")
ALL_DEBT = (
    "DebtAndCapitalLeaseObligations", "LongTermDebtAndCapitalLeaseObligationsIncludingCurrentMaturities", "NotesPayable", "SeniorNotes",
    "ConvertibleNotesPayable", "DebtInstrumentCarryingAmount", "DebtLongtermAndShorttermCombinedAmount", "LoansPayable", "LineOfCredit", "UnsecuredDebt",
    "SecuredDebt", "OtherLongTermDebt")
OTHER_MINORITY = ("RedeemableNoncontrollingInterestEquityCarryingAmount", "NonredeemableNoncontrollingInterest", "NoncontrollingInterestInVariableInterestEntity",
                  "OtherMinorityInterests")
OTHER_CURRENT_DEBT = (
    "CommercialPaper", "ShortTermBankLoansAndNotesPayable", "OtherShortTermBorrowings", "NotesPayableCurrent", "LinesOfCreditCurrent",
    "ConvertibleNotesPayableCurrent", "SeniorNotesCurrent", "OtherLongTermDebtCurrent", "SecuredDebtCurrent", "UnsecuredDebtCurrent", "LoansPayableCurrent",
    "NotesAndLoansPayableCurrent", "BankOverdrafts")
LISTS = {"short_term_investments": OTHER_INVESTMENTS, "long_term_debt": LONG_DEBT, "minority_interest": OTHER_MINORITY,
         "debt_due_in_a_year": OTHER_CURRENT_DEBT, "short_term_borrowings": OTHER_CURRENT_DEBT}
# The plain words of each line, for the tags a list may miss: counted and named, never added to a figure.
PLAIN = {"short_term_investments": re.compile(r"(Securities|Investments)\w*Current$|ShortTermInvestments"),
         "long_term_debt": re.compile(r"LongTerm\w*(Debt|Notes|Loans|Credit)|Noncurrent\w*(Debt|Notes)|(Debt|Notes)\w*Noncurrent$"),
         "minority_interest": re.compile(r"Minority|Noncontrolling"),
         "debt_due_in_a_year": re.compile(r"(Debt|Notes|Loans|Borrowings|Credit|CommercialPaper)\w*Current$|ShortTerm\w*(Debt|Borrowings|Loans|Notes)"),
         "short_term_borrowings": re.compile(r"(Debt|Notes|Loans|Borrowings|Credit|CommercialPaper)\w*Current$|ShortTerm\w*(Debt|Borrowings|Loans|Notes)")}
SIZES = (0.01, 0.05, 0.10)
LINES = {"WS02-NOA": ("short_term_investments", "long_term_debt", "minority_interest"),
         "WS02-ACCR": ("short_term_investments", "debt_due_in_a_year", "short_term_borrowings")}


class Facts:
    """The balances of one set of filings in SEC's facts: {tag: {day: [(filed, value)]}}, the first filed first."""

    def __init__(self, bodies: list):
        self.found: dict[str, dict[str, list]] = {}
        for body in bodies:
            for tag, one in ((body.get("facts") or {}).get("us-gaap") or {}).items():
                for row in one.get("units", {}).get("USD", []):
                    if row.get("start") or not row.get("end") or not row.get("filed") or row.get("val") is None:
                        continue
                    if (row.get("form") or "").split("/")[0] not in FORMS:
                        continue
                    self.found.setdefault(tag, {}).setdefault(row["end"], []).append((row["filed"], float(row["val"])))
        for days in self.found.values():
            for rows in days.values():
                rows.sort(key=lambda one: one[0])

    def on(self, tag: str, day: date | None, as_of: date) -> float | None:
        """The value first filed for the day under the tag, by the scoring day; None where there is none."""
        rows = () if day is None else self.found.get(tag, {}).get(day.isoformat(), ())
        return next((value for filed, value in rows if filed <= as_of.isoformat()), None)

    def plain(self, pattern, day: date, as_of: date, but: tuple) -> list:
        """The other tags the plain words find with a figure other than zero for the day."""
        return sorted(tag for tag in self.found if tag not in but and pattern.search(tag) and self.on(tag, day, as_of))


def ciks_of(filings: str) -> list:
    """The company numbers in the name of a set of filings ("0001", or "0002+0001 to 2018-10-30")."""
    return [part.split(" to ")[0].strip() for part in filings.split("+")]


def read_facts(filings: str) -> Facts | None:
    from research.lab import paths

    bodies = []
    for cik in ciks_of(filings):
        for folder in ("edgar", "edgar_phase1"):
            path = paths.raw(folder, "companyfacts") / f"CIK{cik}.json.gz"
            if path.is_file():
                bodies.append(json.loads(gzip.decompress(path.read_bytes())))
                break
    return Facts(bodies) if bodies else None


def other_figure(item: str, facts: Facts, day: date | None, as_of: date, cash: float | None) -> dict:
    """{tag: the figure other than zero filed for the day under it}, for the tags looked for on a line."""
    out = {tag: value for tag in LISTS[item] if (value := facts.on(tag, day, as_of))}
    if item == "short_term_investments":
        both = facts.on(SUM_WITH_CASH, day, as_of)
        if both is not None and cash is not None and both - cash > 0:
            out[f"{SUM_WITH_CASH} less cash"] = both - cash
    if item == "minority_interest":
        group, parent = facts.on(GROUP, day, as_of), facts.on(PARENT, day, as_of)
        if group is not None and parent is not None and group != parent:
            out["the whole group's equity less the parent's"] = group - parent
    return out


class Line:
    """One line of one entry over all the months."""

    def __init__(self):
        self.zero = self.opened = self.other = self.other_long_total = 0
        self.by_tag, self.plain, self.companies, self.sizes, self.first = Counter(), Counter(), set(), [], []
        self.changes, self.with_a_change = [], 0

    def told(self) -> dict:
        sizes = np.array(self.sizes, dtype="float64")
        out = {"name_months_read_as_zero": self.zero, "of_a_company_whose_facts_were_opened": self.opened,
               "with_a_figure_other_than_zero_under_another_tag": self.other, "companies": len(self.companies),
               "by_tag": dict(self.by_tag.most_common()), "the_largest_beside_assets": {
                   "middle": float(np.median(sizes)) if len(sizes) else None, **{f"over_{size}": int((sizes > size).sum()) for size in SIZES}},
               "first": self.first, "other_tags_the_plain_words_find": dict(self.plain.most_common(25))}
        if self.changes or self.with_a_change:
            changes = np.array(self.changes, dtype="float64")
            out["the_years_change_beside_average_assets"] = {
                "name_months_with_a_change": self.with_a_change, "middle": float(np.median(changes)) if len(changes) else None,
                **{f"over_{size}": int((changes > size).sum()) for size in SIZES}}
        return out


def read(months: list, panel, tables, features: dict, facts_of=read_facts) -> dict:
    from research.reviews.ws_02.what_is_read import Month

    lines = {entry: {item: Line() for item in items} for entry, items in LINES.items()}
    all_debt = Line()
    kept: dict[str, Facts | None] = {}
    values = Counter()
    for month in months:
        label, view = month.label, panel.at(month.as_of)
        theirs = {entry: compare.with_a_value(features[entry].values(view)) for entry in LINES}
        now = Month(view)
        for i, key in enumerate(now.keys):
            for entry, items in LINES.items():
                if key not in theirs[entry].index:
                    continue
                values[entry] += 1
                day, day_before = now.of("assets", "period_end", i), now.of("assets", "before_period_end", i)
                assets, assets_before = now.of("assets", "value", i), now.of("assets", "before", i)
                cash = now.of("cash", "value", i) if now.state("cash", i) == "figure" else None
                for item in items:
                    if entry == "WS02-NOA" and item == "minority_interest" and now.of("equity", "tag", i) == GROUP:
                        continue
                    if entry == "WS02-ACCR" and item != "short_term_investments" and now.debt_is_one_line(i):
                        continue
                    if now.state(item, i, True) != "zero":
                        continue
                    line = lines[entry][item]
                    line.zero += 1
                    filings = tables.filings_of(label, key)
                    if filings not in kept:
                        kept[filings] = facts_of(filings)
                    facts = kept[filings]
                    if facts is None:
                        continue
                    line.opened += 1
                    found = other_figure(item, facts, day, now.as_of, cash)
                    for tag in facts.plain(PLAIN[item], day, now.as_of, LISTS[item] + own.order_of(item) + (GROUP, PARENT, SUM_WITH_CASH)):
                        line.plain[tag] += 1
                    if entry == "WS02-NOA" and item == "long_term_debt":
                        total = {tag: value for tag in ALL_DEBT if (value := facts.on(tag, day, now.as_of))}
                        if total and not found:
                            all_debt.other += 1
                            all_debt.companies.add(filings)
                            all_debt.sizes.append(max(abs(value) for value in total.values()) / assets)
                            for tag in total:
                                all_debt.by_tag[tag] += 1
                            if len(all_debt.first) < 8:
                                all_debt.first.append({"month": label, "key": key, **total})
                    if entry == "WS02-ACCR":
                        before = other_figure(item, facts, day_before, now.as_of, None)
                        moved = {tag: found.get(tag, 0.0) - before.get(tag, 0.0) for tag in set(found) | set(before) if tag != f"{SUM_WITH_CASH} less cash"}
                        moved = {tag: change for tag, change in moved.items() if change}
                        if moved:
                            line.with_a_change += 1
                            line.changes.append(max(abs(change) for change in moved.values()) / ((assets + assets_before) / 2))
                    if not found:
                        continue
                    line.other += 1
                    line.companies.add(filings)
                    line.sizes.append(max(abs(value) for value in found.values()) / assets)
                    for tag in found:
                        line.by_tag[tag] += 1
                    if len(line.first) < 8:
                        line.first.append({"month": label, "key": key, "assets": assets, **found})
        panel.forget(month.as_of)
    out = {entry: {item: line.told() for item, line in found.items()} for entry, found in lines.items()}
    total = all_debt.told()
    out["WS02-NOA"]["long_term_debt"]["with_only_a_total_of_debt_that_may_hold_a_part_due_within_a_year"] = {
        name: total[name] for name in ("with_a_figure_other_than_zero_under_another_tag", "companies", "by_tag", "the_largest_beside_assets", "first")}
    return {"months": [months[0].label, months[-1].label, len(months)], "no_return_read": True, "values": dict(values),
            "companies_whose_facts_could_not_be_opened": sorted(name for name, facts in kept.items() if facts is None), "lines": out}


def measure(index: str, only: tuple = ()) -> dict:
    from research.lab import calendar, run_settings

    features, table_names = compare.the_workstreams()
    lab = run_settings.for_index(index)
    months = [month for month in lab.months_in() if not only or month.label in only]
    if any(calendar.split_of_month(month.label) not in ("discovery", "validation") for month in months):
        raise RuntimeError("a month outside discovery and validation was handed over: nothing is measured")
    panel = lab.panel(months, source=lab.source(), tables=lab.lab_tables(*table_names))
    tables, _ = own.read_tables(index)
    return {"index": index, **read(months, panel, tables, features)}


def main(index: str, *only: str) -> None:
    from research.lab import paths, results
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    got = measure(index, only)
    written = "nothing: a trial on a few months" if only else results.write_new(RESULTS / f"zero_readings_{index}.json", got).name
    print(index, got["months"], "values", got["values"], "| written to", written)
    for entry, found in got["lines"].items():
        for item, one in found.items():
            print(f"  {entry} {item}: read as zero {one['name_months_read_as_zero']}, opened {one['of_a_company_whose_facts_were_opened']}, "
                  f"another tag's figure {one['with_a_figure_other_than_zero_under_another_tag']} in {one['companies']} companies, "
                  f"beside assets {one['the_largest_beside_assets']}")
            print(f"      by tag: {dict(list(one['by_tag'].items())[:8])}")
            print(f"      the plain words also find: {dict(list(one['other_tags_the_plain_words_find'].items())[:8])}")
            for name in ("the_years_change_beside_average_assets", "with_only_a_total_of_debt_that_may_hold_a_part_due_within_a_year"):
                if name in one:
                    print(f"      {name}: { {k: v for k, v in one[name].items() if k != 'first'} }")


if __name__ == "__main__":
    import sys

    from research.lab import pull

    with pull.no_network():
        main(*sys.argv[1:])
