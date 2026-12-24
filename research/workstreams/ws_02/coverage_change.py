"""What the tables of filed figures made again on 24 Dec 2026 did to WS-02's values: the coverage of the seven and of WS02-ALL before and after, and
for WS02-NOA and WS02-ACCR what took each value that was lost. Counting only: NO RETURN IS READ, nothing goes through the harness, no call is made, and no
month from June 2024 on is asked for. THIS TEXT AND THE LISTS BELOW ARE COMMITTED BEFORE THE FIRST RUN.

TWO SIDES of the same member months, by the features' own functions (research/lab/features/ws_02/), which have not changed:
  before    the tables that part 2 and the check were made on: the files kept as `_run3`, held to their record (filed_figures_run3.json), with the lab's
            rule of that day for a blank that may be zero (`with_the_rule_of_before`). It must give part 2's own figures again: every entry's
            name-months, its coverage in every year, and how many names have four of the seven. The run stops if one differs
  after     the lab's own tables as they are now
COVERAGE is the share of the member months with a value: of all of them, and of those that are not financial companies (SIC codes 6000 to 6999), by
index and by year.

A VALUE IS LOST where the entry had one before and has none now. It is put down to the LINES that the entry needs, had before and lacks now. (Each entry's
needs are written out again below, in `unmet`. The run stops unless they say of every name that is not financial, on both sides, what the feature says.)
One value can have lost two lines. For each line, THE RULE:
  whose filings      the name's filings are another company's than before, or none (rule 16)
  a year before      the line has its figure and has lost the one a year before: that period was filed again (rule 15)
  held back          the line was read as zero, and the lab no longer lets it be. By one or more of:
    another tag          a figure other than zero under another tag for the line, for a day 0 to 364 days before the last day of the cash flow (rule 17)
    last year's balance  a figure other than zero for a day 365 to 374 days before it, under any tag, the line's own too (rule 19)
    interest cost        all five debt items blank, and an interest cost above zero in the twelve months (rule 14)
  not put down       none of these. There should be none
The tags are read from SEC's facts on disk by the table's own maker (its days, its forms), since a mark in the table names only the first of them. The
run stops unless the facts and the table's marks say the same of every line held back.

ANOTHER TAG IS OF ONE OF TWO KINDS, settled from SEC's own label and definition of each tag (they are in the facts files) and from nothing else, before
anything was counted:
  names the line     a figure under it shows that the company has some of that very line: the line itself, or a part of it by kind. NAMES_THE_LINE
  the second kind    it does not show that: a total of debt that may lie wholly outside the line; another part of debt than the line; for investments and
                     minority holders, a tag whose definition does not say that it is the line. Every other tag of the lab's lists
Where a definition says that the amount may be of either of two lines, or of both, the tag is of the second kind for each of them. What a company means by a
tag can differ from the definition: this sorts by the definition.

EACH LINE HELD BACK COUNTS ONCE, under the first of these that is so:
  1 a tag that names the line   for a day 0 to 364 days before
  2 last year's balance         under the line's own tags or a tag that names it
  3 an interest cost            beside no debt item
  4 the second kind alone       nothing else holds it, in the twelve months or for last year
A lost value RESTS ON THE SECOND KIND ALONE where every line it lost is under 4: without those tags it would still have a value. How many lines each
rule holds back by itself is counted too; those overlap and do not add up.

ALSO COUNTED: values that are there on both sides and differ (a debt read as zero before, and as the total of long-term debt now), and values gained.
WRITTEN DOWN: coverage_change_<index>.json, and second_kind_alone_<index>.json, a row for each value that rests on the second kind alone, which
second_kind_ten.py draws from.

HOW IT IS MADE QUICK: four workers, each with one side's table and a run of months, trimmed as candidate_values.py trims it.

    (from the working copy's top, one index a run) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.ws_02.coverage_change sp500
"""
from __future__ import annotations

import json
from collections import Counter
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from research.lab import filed_figures as table
from research.lab.features import filed
from research.lab.features.ws_02 import parts
from research.lab.features.ws_02.noa import WHOLE_GROUP
from research.workstreams.ws_02 import candidate_values as cv
from research.workstreams.ws_02 import features_match as fm

SIDES = ("before", "after")
RECORD_BEFORE = Path(__file__).resolve().parents[1] / "phase_2" / "results" / "filed_figures_run3.json"
NOA, ACCR = "WS02-NOA", "WS02-ACCR"
READ_AS_ZERO = {NOA: ("long_term_debt", "minority_interest", "short_term_investments"),
                ACCR: ("short_term_investments", "debt_due_in_a_year", "short_term_borrowings")}
ZERO_LINES = ("long_term_debt", "minority_interest", "short_term_investments", "debt_due_in_a_year", "short_term_borrowings")
LINES = ("assets", "equity", "cash", *ZERO_LINES, "long_term_debt_total", "current_assets", "current_liabilities", "depreciation", "current_debt_all")
DEBT_LINES = ("long_term_debt", "debt_due_in_a_year", "short_term_borrowings")
FIGURE, NIL, ANOTHER_DAY, NONE = "figure", "zero", "another day", "no figure"
WHOSE, YEAR_BEFORE, HELD, NOT_PUT_DOWN = "whose filings", "a year before filed again", "held back", "not put down to a rule"
NAMED, LAST_YEAR, INTEREST, SECOND = "1 a tag that names the line", "2 last year's balance", "3 an interest cost", "4 the second kind alone"
A_YEAR, LAST_YEARS = filed.A_YEAR_OF_DAYS, filed.LAST_YEARS_BALANCE

# The lab's other tags for each line (research/lab/filed_other_tags.py) whose definition says that a figure is some of that very line. Long-term debt: "excluding
# current portion", "noncurrent" or due after a year. Falling due: a portion of long-term debt due within a year. Short-term borrowings: borrowed for a year or
# less. Three current tags may be either of the last two and name neither: LinesOfCreditCurrent, NotesPayableRelatedPartiesClassifiedCurrent and
# FederalHomeLoanBankAdvancesShortTerm. Investments: held as current. Minority holders: inside equity, so not the redeemable shares outside it. The two marks
# made of two figures are the line by arithmetic. A name with no definition in the facts files is settled by its words.
NAMES_THE_LINE = {
    "long_term_debt": (
        "ConvertibleLongTermNotesPayable", "SeniorLongTermNotes", "UnsecuredLongTermDebt", "SecuredLongTermDebt", "LongTermNotesAndLoans", "LongTermNotesPayable",
        "LongTermLineOfCredit", "LongTermLoansPayable", "ConvertibleDebtNoncurrent", "OtherLongTermDebtNoncurrent", "SubordinatedLongTermDebt",
        "JuniorSubordinatedLongTermNotes", "LongTermCommercialPaperNoncurrent", "CommercialPaperNoncurrent", "ConvertibleSubordinatedDebtNoncurrent", "LongTermLoansFromBank",
        "LongTermTransitionBond", "NotesPayableRelatedPartiesNoncurrent", "OtherLoansPayableLongTerm", "OtherLongTermNotesPayable"),
    "debt_due_in_a_year": (
        "NotesPayableCurrent", "ConvertibleNotesPayableCurrent", "SeniorNotesCurrent", "OtherLongTermDebtCurrent", "SecuredDebtCurrent", "UnsecuredDebtCurrent",
        "LoansPayableCurrent", "NotesAndLoansPayableCurrent", "ConvertibleDebtCurrent", "ConvertibleSubordinatedDebtCurrent", "LongTermCommercialPaperCurrent",
        "LoansPayableToBankCurrent", "NotesPayableToBankCurrent", "OtherNotesPayableCurrent"),
    "short_term_borrowings": ("CommercialPaper", "ShortTermBankLoansAndNotesPayable", "OtherShortTermBorrowings", "BankOverdrafts", "ShortTermNonBankLoansAndNotesPayable"),
    "short_term_investments": (
        "AvailableForSaleSecuritiesCurrent", "HeldToMaturitySecuritiesCurrent", "TradingSecuritiesCurrent", "OtherShortTermInvestments",
        "DebtSecuritiesAvailableForSaleExcludingAccruedInterestCurrent", "DebtSecuritiesHeldToMaturityExcludingAccruedInterestAfterAllowanceForCreditLossCurrent",
        "DebtSecuritiesHeldToMaturityAmortizedCostAfterAllowanceForCreditLossCurrent", "EquitySecuritiesFvNiCurrent", "AvailableForSaleSecuritiesEquitySecuritiesCurrent",
        "DebtSecuritiesCurrent", "AvailableForSaleSecuritiesShortTermInvestmentsAmortizedCost", "DebtSecuritiesAvailableForSaleAmortizedCostCurrent",
        "MarketableSecuritiesEquitySecuritiesCurrent", "OtherMarketableSecuritiesCurrent", "TradingSecuritiesDebtCurrent", "TradingSecuritiesEquityCurrent",
        table.OF_TWO_FIGURES["short_term_investments"][0]),
    "minority_interest": (
        "NonredeemableNoncontrollingInterest", "NoncontrollingInterestInVariableInterestEntity", "OtherMinorityInterests", "MinorityInterestAmountRepresentedByPreferredStock",
        "MinorityInterestInJointVentures", "MinorityInterestInLimitedPartnerships", "MinorityInterestInOperatingPartnerships", "MinorityInterestInPreferredUnitHolders",
        "PartnersCapitalAttributableToNoncontrollingInterest", table.OF_TWO_FIGURES["minority_interest"][0]),
}


# --- one side of one month ------------------------------------------------------------------------------------------------

def with_the_rule_of_before(view):
    """The view, with each blank read as the lab read it before 24 Dec 2026's decisions: it may be zero where the company's cash flow is there, no ruling
    blanks it, and the table has no mark of the item's own for a period that ended in the 365 days up to the cash flow's last."""
    marks, whose = filed._by_item(view)[1], filed._whose(view)
    cash = filed._read(view, filed.CASH_FLOW, filed.MAX_AGE)[0]["period_end"]
    for item in ZERO_LINES:
        out, blanked = filed._read(view, item, filed.MAX_AGE)
        ends = filed._ends(marks.get(item))
        may = [whose.get(key) is not None and pd.notna(cash[key]) and whose[key] not in blanked and pd.isna(out.at[key, "value"])
               and not filed._ended_in(ends.get(whose[key]), cash[key], A_YEAR) for key in out.index]
        view.remember(("filed figures", item, filed.MAX_AGE), lambda: out.assign(may_be_zero=may))
    return view


def lines_of(view) -> pd.DataFrame:
    """A row a name: each line's state (as parts.py reads it), whether it has both years, and whether the item has a value of any day."""
    cash = parts._ends_with_the_assets(view, parts.CASH_FLOW)
    out = {"day": filed.figures(view, parts.DAY)["period_end"], "whole_group": parts.tag(view, "equity") == WHOLE_GROUP,
           "assets before above nil": parts.pair(view, parts.DAY)[1] > 0, "average assets above nil": parts.average_assets(view) > 0}
    for item in LINES:
        got, same = filed.figures(view, item), parts._ends_with_the_assets(view, item)
        nil = got["may_be_zero"].astype(bool) & cash if item in ZERO_LINES else pd.Series(False, index=got.index)
        out[f"{item} state"] = pd.Series(np.select([same, nil, got["period_end"].notna()], [FIGURE, NIL, ANOTHER_DAY], NONE), index=got.index, dtype=object)
        out[f"{item} both"] = nil | (same & got["before"].notna())
        out[f"{item} there"] = got["value"].notna()
    return pd.DataFrame(out)


def one_month(view, side: str) -> pd.DataFrame:
    if side == "before":
        with_the_rule_of_before(view)
    whose = filed._whose(view)
    out = fm.ours(view).join(lines_of(view)).assign(financial=parts.financial(view), filings=[whose.get(key) for key in view.keys()])
    return out.rename_axis("key").reset_index().assign(month=view.month.label, as_of=view.as_of)


# --- what an entry needs ---------------------------------------------------------------------------------------------------

def unmet(entry: str, row: dict) -> list[str]:
    """The lines an entry needs and a name lacks, from its definition in registry/ws_02.yaml. row: one name of lines_of. What an entry divides by must be above
    nil. (The first run, of 24 Dec 2026, stopped on that before it counted anything: BKR filed assets of exactly nil for a year before.)"""
    def there(item: str) -> bool:
        return row[f"{item} state"] in (FIGURE, NIL)

    def both(item: str) -> bool:
        return bool(row[f"{item} both"])

    if entry == NOA:
        lacks = [] if both("assets") and row["assets before above nil"] else ["assets"]
        lacks += [item for item in ("equity", "cash", "short_term_investments") if not there(item)]
        lacks += [] if there("long_term_debt") or there("long_term_debt_total") else ["long_term_debt"]
        return lacks + ([] if row["whole_group"] or there("minority_interest") else ["minority_interest"])
    lacks = [item for item in ("assets", "current_assets", "current_liabilities", "cash", "short_term_investments")
             if not both(item) or (item == "assets" and not row["average assets above nil"])]
    lacks += [] if there("depreciation") else ["depreciation"]
    return lacks if both("current_debt_all") else lacks + [item for item in ("debt_due_in_a_year", "short_term_borrowings") if not both(item)]


def lines_lost(entry: str, before: dict, after: dict) -> list[str]:
    """The lines an entry needs, had and lacks now. Where the debt in the current liabilities was one line with both years and is not now, it is that line."""
    had = set(unmet(entry, before))
    lost = [line for line in unmet(entry, after) if line not in had]
    if entry == ACCR and before["current_debt_all both"] and not after["current_debt_all both"]:
        lost = [line for line in lost if line not in ("debt_due_in_a_year", "short_term_borrowings")] + ["current_debt_all"]
    return lost


def rule_of(line: str, before: dict, after: dict) -> str:
    if before["filings"] != after["filings"] or before["day"] != after["day"]:
        return WHOSE
    if before[f"{line} state"] == after[f"{line} state"] == FIGURE and before[f"{line} both"] and not after[f"{line} both"]:
        return YEAR_BEFORE
    return HELD if before[f"{line} state"] == NIL and after[f"{line} state"] != NIL else NOT_PUT_DOWN


# --- what holds a line back -------------------------------------------------------------------------------------------------

def of_name(filings: str) -> tuple:
    """((company number, last day or None), ...) of the name of a set of filings: filed_figures.name_of the other way round."""
    out = []
    for part in filings.split("+"):
        cik, _, last = part.partition(" to ")
        out.append((cik, date.fromisoformat(last) if last else None))
    return tuple(out)


def tags_filed(facts: dict, accepted: dict, item: str) -> list[tuple]:
    """[(tag, the day it is for, the day it became public)] of every figure other than zero under a tag that leaves the item's mark: marks_of, tag by tag."""
    spec = table.ITEMS[item]
    out = []
    for tag in dict.fromkeys(spec.tags + table.DROPPED.get(item, ()) + table.OTHER_TAGS.get(item, ())):
        rows = [row for row in table._rows_of(facts, tag, spec.unit) if float(row["val"]) != 0]
        out += [(tag, date.fromisoformat(row["end"]), table.known_on(row, accepted)) for row in table._over_when_filed(rows, accepted)]
    return out + [(table.OF_TWO_FIGURES[item][0], end, known) for end, known in table._of_two_figures(facts, accepted, item)]


def tags_seen(filed_: list[tuple], until: date, as_of: date) -> tuple[list, list]:
    """(the tags with a figure for a day 0 to 364 days before `until`, those 365 to 374 days before), public by the day."""
    back = [(tag, (until - end).days) for tag, end, known in filed_ if known <= as_of]
    return sorted({tag for tag, days in back if 0 <= days < A_YEAR}), sorted({tag for tag, days in back if A_YEAR <= days < LAST_YEARS})


def some_filings(job: tuple) -> list[tuple]:
    """[(the case, its two lists of tags)] for one set of filings. job: (filings, [(item, until, as_of), ...])."""
    from research.workstreams.phase_2 import filed_figures_make as make

    filings, cases = job
    facts, accepted = make.read_parts(of_name(filings))
    if facts is None:
        return [((filings, *case), ([], [])) for case in cases]
    by_item = {item: tags_filed(facts, accepted, item) for item in {case[0] for case in cases}}
    return [((filings, item, until, as_of), tags_seen(by_item[item], until, as_of)) for item, until, as_of in cases]


def by_kind(item: str, tags: list) -> tuple[list, list]:
    """(those that are the line's own or name it, those of the second kind). A dropped tag of the lab's is of the second kind: each is a total of debt, or
    for the debt falling due the short-term borrowings."""
    own = set(table.ITEMS[item].tags) | set(NAMES_THE_LINE[item])
    return [tag for tag in tags if tag in own], [tag for tag in tags if tag not in own]


def holds(item: str, now: list, last_year: list, interest: bool) -> dict:
    """What holds one line back. now, last_year: tags_seen's; interest: the interest-cost rule."""
    named, second = by_kind(item, now)
    named_then, second_then = by_kind(item, last_year)
    first = NAMED if named else LAST_YEAR if named_then else INTEREST if interest else SECOND if second or second_then else NOT_PUT_DOWN
    return {"first": first, "by itself": {"another tag": bool(now), "another tag: one names the line": bool(named), "another tag: the second kind only": bool(second and not named),
                                          "last year's balance": bool(last_year), "last year's balance: the second kind only": bool(second_then and not named_then),
                                          "interest cost": interest},
            "second": sorted({*second, *second_then})}


# --- the counts -----------------------------------------------------------------------------------------------------------

def _pct(part: float, whole: float) -> float | None:
    return round(100.0 * part / whole, 1) if whole else None


def coverage(frame: pd.DataFrame) -> dict:
    """{entry: name-months with a value, and their share of all members and of those not financial, in all and by year}."""
    year, rest = frame["month"].str[:4], ~frame["financial"]

    def of(rows: pd.DataFrame, name: str) -> dict:
        n, others = int(rows[name].notna().sum()), int((~rows["financial"]).sum())
        return {"name_months": n, "of_all_members": _pct(n, len(rows)), "of_those_not_financial": _pct(n, others)}

    out = {name: {**of(frame, name), "names_in_the_middle_month": int(frame.groupby("month")[name].count().median()),
                  "by_year": {y: of(rows, name) for y, rows in frame.groupby(year)}} for name in fm.NAMES}
    return {"member_months": len(frame), "not_financial": int(rest.sum()), "not_financial_by_year": {y: int(n) for y, n in rest.groupby(year).sum().items()}, "each": out}


def moved(before: pd.DataFrame, after: pd.DataFrame) -> dict:
    """{entry: values lost, gained, and there on both sides and different}. The frames are in one order."""
    out = {}
    for name in fm.NAMES:
        a, b = before[name].to_numpy(dtype=float), after[name].to_numpy(dtype=float)
        out[name] = {"lost": int((~np.isnan(a) & np.isnan(b)).sum()), "gained": int((np.isnan(a) & ~np.isnan(b)).sum()),
                     "kept": int((~np.isnan(a) & ~np.isnan(b)).sum()), "kept_and_different": int((~np.isnan(a) & ~np.isnan(b) & (a != b)).sum())}
    zero_then, figure_now = before["long_term_debt state"] == NIL, after["long_term_debt state"].isin((FIGURE, NIL))
    a, b = before[NOA], after[NOA]
    out[NOA]["kept_with_the_total_of_debt_in_place_of_a_zero"] = int((a.notna() & b.notna() & zero_then & ~figure_now).sum())
    return out


def hold_the_needs(frame: pd.DataFrame, side: str) -> None:
    """Stops unless `unmet` says of every name that is not financial what the feature says: a value where nothing is lacking, and none where something is."""
    for entry in (NOA, ACCR):
        rows = frame[~frame["financial"]]
        says = np.array([not unmet(entry, row) for row in rows.to_dict("records")])
        wrong = rows[says != rows[entry].notna().to_numpy()]
        if len(wrong):
            raise RuntimeError(f"{side}, {entry}: the needs written here and the feature differ in {len(wrong)} name-months, the first {wrong['month'].iat[0]} {wrong['key'].iat[0]}")


def cases_of(before: pd.DataFrame, after: pd.DataFrame) -> list[dict]:
    """One dict for each line of each lost value of the two entries: the entry, the month, the name, the line and its rule."""
    out = []
    for entry in (NOA, ACCR):
        lost = (before[entry].notna() & after[entry].isna()).to_numpy()
        for a, b in zip(before[lost].to_dict("records"), after[lost].to_dict("records")):
            lines = lines_lost(entry, a, b)
            for line in lines or [None]:
                out.append({"entry": entry, "month": a["month"], "key": a["key"], "line": line, "rule": rule_of(line, a, b) if line else NOT_PUT_DOWN, "filings": b["filings"],
                            "day": b["day"], "as_of": b["as_of"], "no_debt": not any(b[f"{item} there"] for item in table.DEBT)})
    return out


def told(cases: list[dict]) -> dict:
    """What took the lost values, an entry at a time. cases: cases_of's, each held-back one with its `holds`."""
    out = {}
    for entry in (NOA, ACCR):
        mine = [case for case in cases if case["entry"] == entry]
        values: dict[tuple, list] = {}
        for case in mine:
            values.setdefault((case["month"], case["key"]), []).append(case)
        alone = {where: found for where, found in values.items() if all(case["rule"] == HELD and case["holds"]["first"] == SECOND for case in found)}
        lines = {}
        for line in sorted({str(case["line"]) for case in mine}):
            of_line = [case for case in mine if str(case["line"]) == line]
            held = [case["holds"] for case in of_line if case["rule"] == HELD]
            lines[line] = {"values": len(of_line), "it_alone_took": sum(len(values[(case["month"], case["key"])]) == 1 for case in of_line),
                           "by_rule": dict(Counter(case["rule"] for case in of_line)), "held_back_each_once": dict(sorted(Counter(one["first"] for one in held).items())),
                           "held_back_by_each_rule_by_itself": dict(sum((Counter({rule: 1 for rule, so in one["by itself"].items() if so}) for one in held), Counter())),
                           "the_second_kind_alone_by_tag": dict(Counter(tag for one in held if one["first"] == SECOND for tag in one["second"]).most_common())}
        out[entry] = {"values_lost": len(values), "companies": len({case["filings"] for case in mine}), "by_lines_lost": dict(Counter(str(len(found)) for found in values.values())),
                      "lost_by_year": dict(sorted(Counter(month[:4] for month, _ in values).items())), "lines": lines,
                      "rest_on_the_second_kind_alone": {
                          "values": len(alone), "of_the_values_lost_pct": _pct(len(alone), len(values)), "companies": len({found[0]["filings"] for found in alone.values()}),
                          "by_year": dict(sorted(Counter(month[:4] for month, _ in alone).items())),
                          "by_lines": dict(Counter(" + ".join(sorted(case["line"] for case in found)) for found in alone.values()).most_common()),
                          "with_a_debt_line_among_them": sum(any(case["line"] in DEBT_LINES for case in found) for found in alone.values()),
                          "debt_lines_only": sum(all(case["line"] in DEBT_LINES for case in found) for found in alone.values())}}
    return out


def alone_rows(cases: list[dict]) -> list[dict]:
    """A row for each lost value that rests on the second kind alone, in order."""
    values: dict[tuple, list] = {}
    for case in cases:
        values.setdefault((case["entry"], case["month"], case["key"]), []).append(case)
    return [{"entry": entry, "month": month, "key": key, "filings": found[0]["filings"], "day": found[0]["day"].isoformat(), "as_of": found[0]["as_of"].isoformat(),
             "lines": {case["line"]: case["holds"]["second"] for case in found}}
            for (entry, month, key), found in sorted(values.items()) if all(case["rule"] == HELD and case["holds"]["first"] == SECOND for case in found)]


# --- the run --------------------------------------------------------------------------------------------------------------

def tables_of(lab, side: str) -> dict:
    """The three tables the features read, of one side: each held to its record."""
    if side == "after":
        return lab.lab_tables(*cv.TABLES)
    from research.lab import feature_tables

    folder, days = Path(lab.filed_folder), {month.label: month.as_of for month in lab.months}
    return {"filed_figures": feature_tables.filed_figures(folder / f"filed_figures_{lab.index}_run3.parquet", RECORD_BEFORE, lab.index).frame,
            "filed_for": feature_tables.filed_for(folder / f"filed_for_{lab.index}_run3.parquet", RECORD_BEFORE, lab.index, days).frame,
            **lab.lab_tables("sic_codes")}


def some_months(job: tuple) -> tuple[str, pd.DataFrame, pd.DataFrame]:
    """(the side, its rows of a run of months, the marks and interest costs of the lines read as zero)."""
    from research.lab import run_settings

    index, side, labels = job
    lab = run_settings.for_index(index)
    months = [month for month in lab.months_in() if month.label in set(labels)]
    whole = tables_of(lab, side)
    cut = cv.trimmed(whole["filed_figures"], months[0].as_of, months[-1].as_of)
    panel, out = lab.panel(months, source=fm.NoSplits(), tables={**whole, "filed_figures": cut}), []
    for month in months:
        out.append(one_month(panel.at(month.as_of), side))
        panel.forget(month.as_of)
    marks = cut[((cut["kind"] == table.MARK) & cut["item"].isin(ZERO_LINES)).to_numpy() | (cut["kind"] == table.ABOVE).to_numpy()]
    return side, pd.concat(out, ignore_index=True), marks[["date", "filings", "item", "period_end", "kind"]].astype({"item": object, "kind": object, "filings": object})


def both_sides(index: str, labels: list, pool) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    size = -(-len(labels) // cv.WORKERS)
    jobs = [(index, side, labels[at:at + size]) for side in SIDES for at in range(0, len(labels), size)]
    got = list(pool.map(some_months, jobs))
    before, after = (pd.concat([rows for side, rows, _ in got if side == one], ignore_index=True).sort_values(["month", "key"], kind="mergesort").reset_index(drop=True)
                     for one in SIDES)
    if not before[["month", "key", "financial"]].equals(after[["month", "key", "financial"]]):
        raise RuntimeError("the two sides are not of the same member months")
    return before, after, pd.concat([marks for side, _, marks in got if side == "after"], ignore_index=True).drop_duplicates()


def hold_to_part_2(before: pd.DataFrame, index: str, results: Path) -> dict:
    """Stops unless the side before gives part 2's own figures: features_match, candidate_values and names_with_four as they were first run."""
    def read(name: str) -> dict:
        return json.loads((results / name).read_text(encoding="utf-8"))

    mine, wrong = coverage(before)["each"], []
    match, listed, four = read(f"features_match_{index}_run1.json"), read(f"candidate_values_{index}.json"), read(f"names_with_four_{index}_run1.json")
    for name in fm.NAMES:
        if mine[name]["name_months"] != match["each"][name]["with_a_value_in_both"]:
            wrong.append(f"{name}: {mine[name]['name_months']} name-months, and part 2 had {match['each'][name]['with_a_value_in_both']}")
    for name in fm.SEVEN:                                 # by part 2's own function, so that a share is rounded as it was: the first run in the S&P 400 stopped on 54.15%
        found, again = listed["coverage"][name.removeprefix("WS02-")], cv.covered(before, name, before["month"].nunique())
        wrong += [f"{name}: {share}" for share in ("of_those_not_financial_by_year", "of_all_members_by_year") if again[share] != found[share]]
    again = fm.names_with_four(before)
    wrong += [f"names with four of the seven: {part}" for part in ("window", "by_year") if again[part] != four[part]]
    if wrong:
        raise RuntimeError(f"the side before is not part 2's: {'; '.join(wrong[:6])}. Nothing is counted.")
    return {"name_months_of_every_entry": True, "coverage_by_year_of_the_seven": True, "names_with_four": True}


def with_what_holds_them(cases: list[dict], marks: pd.DataFrame, pool) -> list[dict]:
    """The cases, each held-back one with its `holds`. Stops where the facts and the table's marks differ on one."""
    ends: dict[tuple, list] = {}
    for row in marks.itertuples():
        ends.setdefault((row.filings, "interest" if row.kind == table.ABOVE else row.item), []).append((row.date, row.period_end))

    def marked(filings: str, what: str, until: date, as_of: date, first: int, past: int) -> bool:
        return any(known <= as_of and first <= (until - end).days < past for known, end in ends.get((filings, what), ()))

    held = [case for case in cases if case["rule"] == HELD]
    asked: dict[str, set] = {}
    for case in held:
        asked.setdefault(case["filings"], set()).add((case["line"], case["day"], case["as_of"]))
    seen = dict(one for found in pool.map(some_filings, [(filings, sorted(found)) for filings, found in sorted(asked.items())], chunksize=4) for one in found)
    for case in held:
        filings, line, until, as_of = case["filings"], case["line"], case["day"], case["as_of"]
        now, last_year = seen[(filings, line, until, as_of)]
        if (bool(now), bool(last_year)) != (marked(filings, line, until, as_of, 0, A_YEAR), marked(filings, line, until, as_of, A_YEAR, LAST_YEARS)):
            raise RuntimeError(f"{case['month']} {case['key']} {line}: SEC's facts and the table's marks differ. Nothing is counted.")
        interest = line in table.DEBT and case["no_debt"] and marked(filings, "interest", until, as_of, 0, A_YEAR)
        case["holds"] = holds(line, now, last_year, interest)
    return cases


def main(index: str) -> None:
    from concurrent.futures import ProcessPoolExecutor

    from research.lab import run_settings, working_copy
    from research.lab.results import write_new

    cv._start()
    commit = working_copy.require_clean()
    labels = [month.label for month in run_settings.for_index(index).months_in()]
    with ProcessPoolExecutor(cv.WORKERS, initializer=cv._start) as pool:
        before, after, marks = both_sides(index, labels, pool)
        held_to = hold_to_part_2(before, index, cv.RESULTS)
        for side, frame in zip(SIDES, (before, after)):
            hold_the_needs(frame, side)
        cases = with_what_holds_them(cases_of(before, after), marks, pool)
    about = {"index": index, "commit": commit, "months": [labels[0], labels[-1], len(labels)], "no_return_read": True}
    got = {"what_it_is": "WS-02's coverage on the tables of filed figures before and after the decisions of 24 Dec 2026, and what took the values lost", **about,
           "the_side_before_gives_part_2s_figures": held_to, "coverage": {side: coverage(frame) for side, frame in zip(SIDES, (before, after))},
           "names_with_four": {side: fm.names_with_four(frame) for side, frame in zip(SIDES, (before, after))}, "values": moved(before, after),
           "what_took_the_lost_values": told(cases)}
    rows = {"what_it_is": "the values lost that rest on tags of the second kind alone", **about, "rows": alone_rows(cases)}
    print(index, "written to", write_new(cv.RESULTS / f"coverage_change_{index}.json", got).name, "and",
          write_new(cv.RESULTS / f"second_kind_alone_{index}.json", rows).name)
    for name in fm.NAMES:
        a, b = (got["coverage"][side]["each"][name] for side in SIDES)
        print(f"  {name:10s} {a['name_months']:6d} -> {b['name_months']:6d}   of those not financial {a['of_those_not_financial']} -> {b['of_those_not_financial']}  {got['values'][name]}")
    for entry, found in got["what_took_the_lost_values"].items():
        print(f"  {entry}: lost {found['values_lost']}; the second kind alone {found['rest_on_the_second_kind_alone']}")
        for line, one in found["lines"].items():
            print(f"      {line}: {one['values']} {one['by_rule']} {one['held_back_each_once']}")


if __name__ == "__main__":
    import sys

    from research.lab import pull

    with pull.no_network():
        main(*sys.argv[1:])
