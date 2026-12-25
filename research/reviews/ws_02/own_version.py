"""
The checker's own version of WS-02's seven features and WS02-ALL, written from the words of
research/registry/ws_02.yaml ALONE, before the entries' first run.

WRITTEN BLIND. When this file was written the checker had read research/RULES.md, research/HANDOFF.md, the registry file,
the evaluate-factor skill, the design of the filed figures (research/plans/filed-figures-design.md), the module that makes
the lab's table (research/lab/filed_figures.py) and the one that hands the tables over (research/lab/feature_tables.py).
It had NOT opened research/lab/features/ws_02/ (the features), research/workstreams/ws_02/candidate_values.py, the lab's
helper research/lab/features/filed.py, the lab's research/lab/features/combination.py, nor any test of them. So a value
that agrees here agrees with the registry's words as a second reader took them, not with the first reader's code.

WHAT IT READS. The lab's tables themselves, as files, and not through the helper: the filed figures and whose filings
stand for a name (panels/phase2/filed_figures_<index>.parquet and filed_for_<index>.parquet), the month's names and its
scoring day (panels/phase1/membership_monthly_<index>.parquet), and the SIC code (the `sic` column of
panels/phase1/universe_<index>.parquet). From research.lab.filed_figures it takes each item's tags in their order and the
names of the kinds of row, and nothing else. NOTHING HERE COMPUTES OR READS A RETURN, and nothing runs the harness.

HOW THE REGISTRY'S WORDS WERE TAKEN (each is a choice a second reader made; where the workstream's code chose otherwise
the comparison shows it)
  a company         the set of filings that filed_for names for the name on the month's scoring day. A name with no row
                    there has no value. No figure of any other set is read
  a figure          the rows of the item made public on or before the scoring day, whose period ended on or before it and
                    at most 200 days before it. Of the item's tags in the lab's order (its own tags, then those made from
                    two others) the FIRST with such a row is used, whatever a later tag has; of that tag, the row with the
                    newest period end. Where a full year as filed and twelve months put together end on one day, the full
                    year. A row with no value ("two bases", "below zero") is a figure that is blank: no later tag and no
                    older period fills it
  before            the same tag's row, public by the scoring day, whose period ended 350 to 380 days before the figure's;
                    the nearest to 365 where there are two. A row with no value is blank
  one day for all   every figure of a value has the period end of the `assets` figure, and every figure "before" has the
                    period end of `assets` before. A figure of another day is blank. With no `assets` figure in date no
                    entry has a value: WS02-PACC too, though it divides by none
  read as zero      only in the lines a definition names, only where the line is blank for the day of `assets`, where
                    operating_cash_flow has a value for that same day, and where no row "filed, not zero" of the item,
                    public by the scoring day, has a period end inside the cash flow's twelve months: after the day 350
                    days before its end, up to its end. The balance sheet a year before is the day before those twelve
                    months begin and is not inside them. The figure before is then zero too
  dividing          what a value is divided by must be above zero, or the value is blank. WS02-PACC divides by the size of
                    net income, and by 0.01 where net income is nil
  financial         a SIC code from 6000 to 6999, as the universe table gives it for the name that month. A name with no
                    code is kept
  WS02-NOA          long_term_debt; where that is blank and may not be read as zero, long_term_debt_total (of the day of
                    assets, or blank). minority_interest is not added where the equity figure's tag is the whole group's
  WS02-ACCR         the debt in current liabilities is current_debt_all where it has a value and a value before; else
                    debt_due_in_a_year + short_term_borrowings, each with its own zero where it may be
  WS02-ALL          each entry's values ranked over the month's names that have one, equal values sharing the average rank,
                    then (rank - 1) / (names - 1) - 0.5; an entry with fewer than 20 names that month gives no rank; a
                    name's value is the sum of its ranks, in the order of `combines`, over 7, rounded to 12 decimals; a
                    name with a rank in fewer than 4 of the 7 has none

THE RULE OF THE COMPARISON, written before any value of the workstream's features was read (research/RULES.md, "How a
measurement is made"). For an entry, an index and a month the two versions AGREE when
  (a) the same names have a value,
  (b) every value is within 1e-9 x max(1, |value|) of the other, and
  (c) every name has the same rank in both, among the names with a value in both (equal values in one are equal in the
      other: the harness reads ranks).
Anything else is a difference. It is counted and shown by kind: a value in this version only, in the workstream's only,
values apart, ranks apart. Every difference is brought with its cause, and the review says which side the registry's
words support. Nothing is changed in either version to make them agree. If a difference turns out to be a slip in THIS
file against the words above, the review says so, the fix is a new commit, and the first result is kept beside the second.
WS02-ALL is compared twice: this file's combination of this file's seven, and this file's combination of the
WORKSTREAM'S seven, beside the workstream's combination. The second isolates the combination's own arithmetic.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.ws_02.own_version sp500
    and the same with sp400: the count of this version's values and their hash, written before the comparison
"""
from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from research.lab import filed_figures as table          # the items' tags in order and the kinds of row: the table's maker, not the helper

IDS = ("WS02-GPA", "WS02-NOA", "WS02-INVCH", "WS02-PACC", "WS02-ACCR", "WS02-CFOA", "WS02-DGPA")      # the order of `combines`
ALL = "WS02-ALL"
MAX_AGE = 200                                            # days a period may have ended before the scoring day
YEAR_BEFORE = (350, 380)                                 # days before a figure's period end that "a year earlier" may end
INSIDE_TWELVE_MONTHS = 350                               # a mark's period end is inside the twelve months if it is under this many days before their end
GROUP_EQUITY = "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"
NO_VALUE = (table.BLANKED, table.BELOW)                  # the kinds of row that are a figure with no value
FEWEST_NAMES, FEWEST_ENTRIES, DECIMALS = 20, 4, 12
FIRST_MONTH, LAST_MONTH = "2016-01", "2024-05"           # discovery and validation: the 101 months the entries are run on
NAN = float("nan")
RESULTS = Path(__file__).resolve().parent / "results"


def order_of(item: str) -> tuple:
    """The item's tags in the lab's order: its own, then those made from two others."""
    one = table.ITEMS[item]
    return tuple(one.tags) + tuple(one.made)


@dataclass(frozen=True)
class Figure:
    """One item of one company on one scoring day. value and before are nan where blank."""
    item: str
    tag: str
    end: date
    kind: str
    value: float
    before: float
    before_end: date | None


class _Rows:
    def __init__(self, part: pd.DataFrame):
        self.public = np.fromiter((day.toordinal() for day in part["date"]), dtype=np.int64, count=len(part))
        self.end = np.fromiter((day.toordinal() for day in part["period_end"]), dtype=np.int64, count=len(part))
        self.tag = part["tag"].astype(object).to_numpy()
        self.kind = part["kind"].astype(object).to_numpy()
        self.value = part["value"].to_numpy(dtype="float64")


class Company:
    """The rows of one set of filings: the table's columns date, item, tag, period_end, kind and value."""

    def __init__(self, rows: pd.DataFrame):
        self._figures: dict[str, _Rows] = {}
        self._marks: dict[str, _Rows] = {}
        is_mark = (rows["kind"].astype(object) == table.MARK).to_numpy()
        for item, part in rows[~is_mark].groupby(rows["item"].astype(object)[~is_mark], sort=False):
            self._figures[item] = _Rows(part)
        for item, part in rows[is_mark].groupby(rows["item"].astype(object)[is_mark], sort=False):
            self._marks[item] = _Rows(part)

    def _pick(self, rows: _Rows, among: np.ndarray, nearest_to: int | None = None) -> int:
        """Of rows of one tag: the newest period end (or the nearest to a day), a full year as filed first."""
        def key(i: int):
            far = -rows.end[i] if nearest_to is None else abs(int(rows.end[i]) - nearest_to)
            return (far, 0 if rows.kind[i] == table.YEAR else 1, rows.public[i])
        return min((int(i) for i in among), key=key)

    def figure(self, item: str, as_of: date) -> Figure | None:
        rows = self._figures.get(item)
        if rows is None:
            return None
        day = as_of.toordinal()
        seen = rows.public <= day
        in_date = seen & (rows.end <= day) & (day - rows.end <= MAX_AGE)
        if not in_date.any():
            return None
        for tag in order_of(item):
            of_tag = rows.tag == tag
            mine = np.flatnonzero(in_date & of_tag)
            if not len(mine):
                continue
            i = self._pick(rows, mine)
            end = int(rows.end[i])
            earlier = np.flatnonzero(seen & of_tag & (end - rows.end >= YEAR_BEFORE[0]) & (end - rows.end <= YEAR_BEFORE[1]))
            before, before_end = NAN, None
            if len(earlier):
                j = self._pick(rows, earlier, nearest_to=end - 365)
                before_end = date.fromordinal(int(rows.end[j]))
                before = NAN if rows.kind[j] in NO_VALUE else float(rows.value[j])
            value = NAN if rows.kind[i] in NO_VALUE else float(rows.value[i])
            return Figure(item, tag, date.fromordinal(end), str(rows.kind[i]), value, before, before_end)
        return None

    def marked(self, item: str, as_of: date, after: date, up_to: date) -> bool:
        """Was a figure other than zero public by the day for the line, for a period that ended after `after` and by `up_to`?"""
        rows = self._marks.get(item)
        if rows is None:
            return False
        return bool(((rows.public <= as_of.toordinal()) & (rows.end > after.toordinal()) & (rows.end <= up_to.toordinal())).any())


def _over(top: float, bottom: float) -> float:
    return top / bottom if math.isfinite(top) and math.isfinite(bottom) and bottom > 0 else NAN


def the_seven(company: Company, as_of: date) -> dict:
    """{entry: its value for one company on one scoring day}, nan where it has none. Financial companies are left out by
    the caller, who knows the name's code."""
    out = {entry: NAN for entry in IDS}
    assets = company.figure("assets", as_of)
    if assets is None or not math.isfinite(assets.value):
        return out
    day, day_before = assets.end, assets.before_end
    a, a0 = assets.value, assets.before
    cash_flow = company.figure("operating_cash_flow", as_of)

    def may_be_zero(item: str) -> bool:
        if cash_flow is None or not math.isfinite(cash_flow.value) or cash_flow.end != day:
            return False
        return not company.marked(item, as_of, date.fromordinal(day.toordinal() - INSIDE_TWELVE_MONTHS), day)

    def read(item: str, zero: bool = False) -> tuple:
        """(the value, the one before, the tag) of the day of assets; a blank read as zero only where `zero` and it may be."""
        one = company.figure(item, as_of)
        if one is not None and one.end == day:
            before = one.before if day_before is not None and one.before_end == day_before else NAN
            return one.value, before, one.tag
        if zero and may_be_zero(item):
            return 0.0, 0.0, None
        return NAN, NAN, None

    average = (a + a0) / 2
    gross, gross0, _ = read("gross_profit")
    cash_in, _, _ = read("operating_cash_flow")
    income, _, _ = read("net_income")
    stock, stock0, _ = read("inventory")
    out["WS02-GPA"] = _over(gross, a)
    out["WS02-CFOA"] = _over(cash_in, a)
    out["WS02-DGPA"] = _over(gross, a) - _over(gross0, a0)
    out["WS02-INVCH"] = -_over(stock - stock0, average)
    out["WS02-PACC"] = -_over(income - cash_in, abs(income) if income != 0 else 0.01)

    debt, _, _ = read("long_term_debt", zero=True)
    if not math.isfinite(debt):
        debt, _, _ = read("long_term_debt_total")
    equity, _, equity_tag = read("equity")
    minority = 0.0 if equity_tag == GROUP_EQUITY else read("minority_interest", zero=True)[0]
    cash, cash0, _ = read("cash")
    invested, invested0, _ = read("short_term_investments", zero=True)
    out["WS02-NOA"] = -_over(debt + minority + equity - cash - invested, a0)

    current, current0, _ = read("current_assets")
    owed, owed0, _ = read("current_liabilities")
    wear, _, _ = read("depreciation")
    short, short0, _ = read("current_debt_all")
    if not (math.isfinite(short) and math.isfinite(short0)):
        due, due0, _ = read("debt_due_in_a_year", zero=True)
        borrowed, borrowed0, _ = read("short_term_borrowings", zero=True)
        short, short0 = due + borrowed, due0 + borrowed0
    accruals = (current - current0) - ((cash - cash0) + (invested - invested0)) - (owed - owed0) + (short - short0) - wear
    out["WS02-ACCR"] = -_over(accruals, average)
    return {entry: (float(value) if math.isfinite(value) else NAN) for entry, value in out.items()}


def is_financial(code) -> bool:
    """A SIC code from 6000 to 6999. No code: not financial, the name is kept."""
    if not isinstance(code, str) or not code.strip().isdigit():
        return False
    return 6000 <= int(code.strip()) <= 6999


def ranks(values: pd.Series) -> pd.Series:
    """The names with a value, each on a scale from -0.5 (lowest) to +0.5 (highest); equal values share the average rank."""
    values = values.astype("float64")
    has = values[np.isfinite(values.to_numpy())]
    if len(has) < 2:
        return pd.Series(0.0, index=has.index)
    return (has.rank(method="average") - 1) / (len(has) - 1) - 0.5


def combination(seven: pd.DataFrame) -> pd.Series:
    """WS02-ALL from one month's seven: the names with a value only."""
    total = pd.Series(0.0, index=seven.index)
    count = pd.Series(0, index=seven.index)
    for entry in IDS:
        one = ranks(seven[entry])
        if len(one) < FEWEST_NAMES:
            continue
        total.loc[one.index] = total.loc[one.index] + one
        count.loc[one.index] = count.loc[one.index] + 1
    value = (total / len(IDS)).round(DECIMALS)
    return value[count >= FEWEST_ENTRIES]


class Tables:
    """One index's tables.

    figures    date, filings, item, tag, period_end, kind, value
    filed_for  date (a scoring day), key, filings
    members    month, as_of, key
    sic        month, key, sic"""

    def __init__(self, figures: pd.DataFrame, filed_for: pd.DataFrame, members: pd.DataFrame, sic: pd.DataFrame):
        self._figures = figures
        self._where = figures.groupby(figures["filings"].astype(object), sort=False).indices
        self._companies: dict[str, Company] = {}
        self._filed_for = {(day, str(key)): str(filings) for day, key, filings in zip(filed_for["date"], filed_for["key"], filed_for["filings"])}
        self._as_of, self._names = {}, {}
        for label, day, key in zip(members["month"], members["as_of"], members["key"]):
            if self._as_of.setdefault(label, day) != day:
                raise ValueError(f"{label} has two scoring days")
            self._names.setdefault(label, []).append(str(key))
        self._sic = {(label, str(key)): code for label, key, code in zip(sic["month"], sic["key"], sic["sic"])}

    def months(self) -> list:
        return sorted(self._as_of)

    def as_of(self, label: str) -> date:
        return self._as_of[label]

    def names(self, label: str) -> list:
        return sorted(self._names[label])

    def filings_of(self, label: str, key: str) -> str | None:
        return self._filed_for.get((self._as_of[label], key))

    def code_of(self, label: str, key: str):
        return self._sic.get((label, key))

    def company(self, filings: str) -> Company | None:
        if filings not in self._companies:
            if filings not in self._where:
                return None
            self._companies[filings] = Company(self._figures.iloc[self._where[filings]])
        return self._companies[filings]

    def the_seven(self, label: str) -> pd.DataFrame:
        """A row a name of the month, a column an entry; nan where the name has no value."""
        day, out = self._as_of[label], {}
        for key in self.names(label):
            filings = self.filings_of(label, key)
            company = self.company(filings) if filings is not None else None
            if company is None or is_financial(self.code_of(label, key)):
                out[key] = {entry: NAN for entry in IDS}
            else:
                out[key] = the_seven(company, day)
        return pd.DataFrame.from_dict(out, orient="index", columns=list(IDS), dtype="float64")

    def values(self, label: str) -> pd.DataFrame:
        """The seven and WS02-ALL."""
        seven = self.the_seven(label)
        seven[ALL] = combination(seven).reindex(seven.index)
        return seven


def files_of(index: str) -> dict:
    from research.lab import paths

    return {"figures": paths.panels("phase2", f"filed_figures_{index}.parquet"), "filed_for": paths.panels("phase2", f"filed_for_{index}.parquet"),
            "members": paths.panels("phase1", f"membership_monthly_{index}.parquet"), "universe": paths.panels("phase1", f"universe_{index}.parquet")}


def read_tables(index: str) -> tuple:
    """(the index's tables from the lab's files, {file: its sha256})."""
    from research.lab import paths

    files = {name: paths.must_exist(path) for name, path in files_of(index).items()}
    hashes = {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in files.values()}
    figures = pd.read_parquet(files["figures"])
    filed_for = pd.read_parquet(files["filed_for"])
    members = pd.read_parquet(files["members"], columns=["month", "as_of", "key"])
    universe = pd.read_parquet(files["universe"], columns=["month", "ticker", "sic"])
    has = universe[[isinstance(code, str) and bool(code.strip()) for code in universe["sic"]]]
    sic = pd.DataFrame({"month": has["month"].to_numpy(), "key": has["ticker"].to_numpy(), "sic": [code.strip() for code in has["sic"]]})
    return Tables(figures, filed_for, members, sic), hashes


def window(tables: Tables) -> list:
    return [label for label in tables.months() if FIRST_MONTH <= label <= LAST_MONTH]


def every_month(tables: Tables) -> dict:
    """{month: its values} for the 101 months of discovery and validation. No month from June 2024 on is asked for."""
    return {label: tables.values(label) for label in window(tables)}


def hash_of(values: dict) -> str:
    """One hash of every value: month, name, entry and the number as Python writes it."""
    lines = []
    for label in sorted(values):
        one = values[label]
        for entry in one.columns:
            column = one[entry]
            lines += [f"{label}|{key}|{entry}|{float(value)!r}" for key, value in zip(column.index, column.to_numpy()) if math.isfinite(value)]
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()


def told(index: str, values: dict, hashes: dict) -> dict:
    each = {}
    for entry in IDS + (ALL,):
        counts = [int(np.isfinite(one[entry].to_numpy()).sum()) for one in values.values()]
        each[entry] = {"name_months_with_a_value": int(sum(counts)), "months_with_20_names": int(sum(n >= FEWEST_NAMES for n in counts)),
                       "fewest_names_in_a_month": int(min(counts)), "most_names_in_a_month": int(max(counts))}
    labels = sorted(values)
    return {"index": index, "months": [labels[0], labels[-1], len(labels)], "member_months": int(sum(len(one) for one in values.values())),
            "no_return_read": True, "files": hashes, "each": each, "sha256_of_every_value": hash_of(values)}


def main(index: str) -> None:
    from research.lab import paths, results
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    tables, hashes = read_tables(index)
    got = told(index, every_month(tables), hashes)
    written = results.write_new(RESULTS / f"own_version_{index}.json", got)
    print(index, got["months"], "member months", got["member_months"], "| written to", written.name)
    for entry, one in got["each"].items():
        print(f"  {entry:11s} name-months {one['name_months_with_a_value']:6d}  months with 20 names {one['months_with_20_names']:3d}  "
              f"fewest {one['fewest_names_in_a_month']:3d}  most {one['most_names_in_a_month']:3d}")
    print("  sha256 of every value:", got["sha256_of_every_value"])


if __name__ == "__main__":
    import sys

    from research.lab import pull

    with pull.no_network():
        main(*sys.argv[1:])
