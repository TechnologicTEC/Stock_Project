"""WS-02, part 1: what each idea on the list covers, how fast it moves and how alike the ideas are. Measured from VALUES ONLY, before
anything is registered. NO RETURN IS READ, no call is made, and nothing here is a feature of the lab.

For every member of an index in every discovery and validation month (January 2016 to May 2024) it works out each idea's value from the
lab's filed figures as they were public on the scoring day, and writes down:
  1. the share of the members that have a value, by year, of all of them and of those that are not financial companies;
  2. the months with at least 20 names (the harness's own least);
  3. how much of the top fifth is new each month (research.lab.stats.turnover, as a report gives it);
  4. how alike two ideas rank the stocks: the rank correlation across the names of a month, the median over the months; the same with
     the four controls, and with the four parts of the site's profitability factor, made here from the same filed figures.

THE LIMITS, WRITTEN BEFORE THE FIRST RUN (this text is committed before it)
  HOW ALIKE      two candidates with a median rank correlation of 0.70 or more, either sign, in EITHER index are too alike: the one later
                 in ORDER is left off. At 0.70 half of what one ranking says is already in the other (0.70 squared is 0.49), and the
                 combination gains little from it. It is asked down the list: only one that is itself kept can push another off.
  ALREADY SEEN   a candidate with 0.70 or more with the site's profitability factor, in either index, is left off in the same way. One with 0.50
                 or more, with the factor or with any of its four parts, is called a close relative and is the owner's to rule on.
  LEAST COVERAGE all three, in both indexes:
                   at least 20 names in at least half of the months (the lab's own "enough values");
                   a value for at least half of the member months that are not financial companies, over the whole window;
                   and for at least a third of them in every calendar year.
                 A signal that speaks of fewer than half of the companies it is meant for is a signal about a slice of them.
  HOW MANY       ten at most. If more are left, the last in ORDER go.
  The turnover has no limit: it is shown. A limit chooses what is proposed. The owner rules on the list.

WHAT WAS KNOWN WHEN THE LIMITS WERE SET. Report 02b's coverage of all member months, S&P 500 and S&P 400: accruals 93.8% and 92.4%, gross profit over
assets 53.9% and 54.3%, Piotroski's inputs 39.0% and 34.3%, overheads 53.2% and 47.4%. No rank correlation had been looked at.

ORDER, by a rule and not by choice: tier A before tier B; within tier A "clear" before "likely"; then by the size of the t that Hou, Xue and Zhang
(2020) give it for value-weighted deciles with NYSE breakpoints, held a year; tier B by how near a paper it is.

THE IDEAS. Each is written so that a HIGHER value is the one predicted to do better. Twelve months for a flow. Every figure in one value is
for the same period end, the day of the assets; a figure for another day counts as blank. "Before" is the same tag's figure a year earlier.
A blank is read as zero only where the lab says it may be (`may_be_zero`), and only in the lines named here; its figure a year before is
then zero too.
  INVCH     less (inventory - inventory before) / average assets
  NOA       less (long-term debt + minority interest + equity - cash - short-term investments) / assets before. Zero may be read in debt,
            minority interest and short-term investments. The total of long-term debt where the part due after a year is blank. Minority interest is not added
            where the equity is already the whole group's
  PACC      less (net income - operating cash flow) / the size of net income (0.01 where it is nil)
  GPA       gross profit / assets
  ACCR      less (change in current assets - change in cash and short-term investments - change in current liabilities + change in the debt in them -
            depreciation) / average assets. Zero may be read in short-term investments and in that debt. Taxes payable are not among the 40
            items and are left out: the list's own code reads a missing one as zero
  OPA       (gross profit - overheads) / assets. SEC's line for overheads leaves research out, so none is added back
  OPBE      (gross profit - overheads - interest expense) / equity, where equity is above zero. Zero may be read in interest
  CBPART    (gross profit - overheads - rise in receivables - rise in inventory + rise in payables) / assets, a rise that is missing being nil:
            Ball and others (2016) with the three lines that the lab has not got left out
  CFOA      operating cash flow / assets
  DGPA      gross profit / assets, less the same a year before
  DATO      revenue / assets, less the same a year before
  CFACC     less (net income - operating cash flow) / average assets
  FSCORE    Piotroski's nine points, 0 to 9: net income above zero; operating cash flow above zero; net income / assets up; cash flow above net income;
            long-term debt / assets down; current assets / current liabilities up; gross profit / revenue up; revenue / assets up; no more shares than
            a year before. All inputs are needed. Zero may be read in debt. A share count more than doubled or halved in the year is blank
  INVGAP    growth in revenue less growth in inventory, one year
  OVHGAP    growth in revenue less growth in overheads, one year
  RECGAP    growth in revenue less growth in receivables, one year
  FCFA      (operating cash flow - capital spending) / assets. Zero may be read in capital spending
  ROIC      operating income / (assets - cash - short-term investments). Zero may be read in short-term investments
  ROA       net income / assets
THE PARTS ALREADY SEEN, to compare with and not candidates: GROSSM gross profit / revenue; NETM net income / revenue; ROE net income / equity
(above zero); LOWDE less (long-term debt, all of it) / equity (above zero).

FINANCIAL COMPANIES (SIC codes 6000 to 6999: banks, insurers, property) have no value in any idea. The papers behind the list leave them out. The code
is today's, applied to the past (WS00-L1). A name with no code is kept.

HOW IT IS MADE QUICK. A worker is handed only the rows its months can use: the items above, public by its last month, for periods that ended up to 800 days
before its first (a share count at any age). In the first month of each worker the values are made again from the whole tables, and the run stops if one differs.

    (from the working copy's top, one index a run) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.ws_02.candidate_values sp500
"""
from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd

ORDER = ("INVCH", "NOA", "PACC", "GPA", "ACCR", "OPA", "OPBE", "CBPART", "CFOA", "DGPA", "DATO", "CFACC", "FSCORE", "INVGAP", "OVHGAP", "RECGAP",
         "FCFA", "ROIC", "ROA")
SEEN = ("GROSSM", "NETM", "ROE", "LOWDE")
CONTROLS = ("valuation", "growth", "profitability", "momentum")
ALIKE, RELATIVE, OF_THE_REST, IN_A_YEAR, AT_MOST, MIN_NAMES = 0.70, 0.50, 0.50, 1 / 3, 10, 20
ITEMS = ("assets", "equity", "minority_interest", "cash", "short_term_investments", "inventory", "receivables", "payables", "current_assets",
         "current_liabilities", "long_term_debt", "long_term_debt_total", "debt_due_in_a_year", "short_term_borrowings", "current_debt_all", "revenue",
         "cost_of_revenue", "gross_profit", "overheads", "interest_expense", "net_income", "operating_income", "operating_cash_flow", "capital_spending", "depreciation",
         "shares_cover_page", "shares_engine_tag")
SHARES = ("shares_cover_page", "shares_engine_tag")
TABLES = ("filed_figures", "filed_for", "sic_codes")
WORKERS, OLDEST = 4, 800
RESULTS = Path(__file__).resolve().parent / "results"


# --- the figures of one day ------------------------------------------------------------------------------

class Figures:
    """The filed figures of one view, each held to the day of the assets."""

    def __init__(self, view):
        from research.lab.features import filed

        self._of = lambda item: filed.figures(view, item)
        self.end = self._of("assets")["period_end"]
        self._cash_day = self._of("operating_cash_flow")["period_end"]

    def frame(self, item: str) -> pd.DataFrame:
        return self._of(item)

    def pair(self, item: str, *, zero: bool = False) -> tuple[pd.Series, pd.Series]:
        """(the figure, the one a year before), blank where its period does not end on the day of the assets."""
        got = self._of(item)
        same = got["period_end"].notna() & (got["period_end"] == self.end)
        now, before = got["value"].where(same), got["before"].where(same)
        if zero:
            nil = got["may_be_zero"].astype(bool) & got["value"].isna() & self.end.notna() & (self._cash_day == self.end)
            now, before = now.mask(nil, 0.0), before.mask(nil, 0.0)
        return now, before


def _over(top: pd.Series, bottom: pd.Series) -> pd.Series:
    """top / bottom, blank where the bottom is not above zero."""
    return top / bottom.where(bottom > 0)


def _growth(pair: tuple) -> pd.Series:
    return _over(pair[0], pair[1]) - 1


def _first(one: tuple, other: tuple) -> tuple:
    """The first pair where both of its figures are there, else the second."""
    both = one[0].notna() & one[1].notna()
    return one[0].where(both, other[0]), one[1].where(both, other[1])


def _shares(f: Figures) -> tuple[pd.Series, pd.Series]:
    """(the share count, the one a year before) of the first of the two counts that has both; blank where it more than doubled or halved."""
    pairs = [(f.frame(item)["value"], f.frame(item)["before"]) for item in SHARES]
    now, before = _first(*pairs)
    fair = (now <= 2 * before) & (now >= before / 2)
    return now.where(fair), before.where(fair)


def ideas(f: Figures) -> pd.DataFrame:
    """One row a name: every idea's value, and the four parts already seen. The financial companies are still in."""
    assets, assets_b = f.pair("assets")
    middle = (assets + assets_b) / 2
    income, income_b = f.pair("net_income")
    flow, _ = f.pair("operating_cash_flow")
    gross, gross_b = f.pair("gross_profit")
    sales, sales_b = f.pair("revenue")
    costs, costs_b = f.pair("overheads")
    stock, stock_b = f.pair("inventory")
    owed, owed_b = f.pair("receivables")
    bills, bills_b = f.pair("payables")
    equity, _ = f.pair("equity")
    cash, cash_b = f.pair("cash")
    invested, invested_b = f.pair("short_term_investments", zero=True)
    minority, _ = f.pair("minority_interest", zero=True)
    interest, _ = f.pair("interest_expense", zero=True)
    spending, _ = f.pair("capital_spending", zero=True)
    operating, _ = f.pair("operating_income")
    ca, ca_b = f.pair("current_assets")
    cl, cl_b = f.pair("current_liabilities")
    worn, _ = f.pair("depreciation")
    late, late_b = f.pair("long_term_debt", zero=True)
    total, _ = f.pair("long_term_debt_total")
    due, due_b = f.pair("debt_due_in_a_year", zero=True)
    short, short_b = f.pair("short_term_borrowings", zero=True)
    now_debt, now_debt_b = _first(f.pair("current_debt_all"), (due + short, due_b + short_b))
    group = f.frame("equity")["tag"].astype(str).str.contains("NoncontrollingInterest")
    count, count_b = _shares(f)

    out = pd.DataFrame(index=assets.index)
    out["INVCH"] = -_over(stock - stock_b, middle)
    out["NOA"] = -_over(late.where(late.notna(), total) + minority.mask(group, 0.0) + equity - cash - invested, assets_b)
    out["PACC"] = -(income - flow) / income.abs().replace(0.0, 0.01)
    out["GPA"] = _over(gross, assets)
    out["ACCR"] = -_over((ca - ca_b) - (cash + invested - cash_b - invested_b) - (cl - cl_b) + (now_debt - now_debt_b) - worn, middle)
    out["OPA"] = _over(gross - costs, assets)
    out["OPBE"] = _over(gross - costs - interest, equity)
    out["CBPART"] = _over(gross - costs - (owed - owed_b).fillna(0) - (stock - stock_b).fillna(0) + (bills - bills_b).fillna(0), assets)
    out["CFOA"] = _over(flow, assets)
    out["DGPA"] = _over(gross, assets) - _over(gross_b, assets_b)
    out["DATO"] = _over(sales, assets) - _over(sales_b, assets_b)
    out["CFACC"] = -_over(income - flow, middle)
    out["FSCORE"] = _points([
        (income, 0 * income), (flow, 0 * flow), (_over(income, assets), _over(income_b, assets_b)), (flow, income),
        (_over(late_b, assets_b), _over(late, assets)), (_over(ca, cl), _over(ca_b, cl_b)), (_over(gross, sales), _over(gross_b, sales_b)),
        (_over(sales, assets), _over(sales_b, assets_b))], no_more=(count, count_b))
    out["INVGAP"] = _growth((sales, sales_b)) - _growth((stock, stock_b))
    out["OVHGAP"] = _growth((sales, sales_b)) - _growth((costs, costs_b))
    out["RECGAP"] = _growth((sales, sales_b)) - _growth((owed, owed_b))
    out["FCFA"] = _over(flow - spending, assets)
    out["ROIC"] = _over(operating, assets - cash - invested)
    out["ROA"] = _over(income, assets)
    out["GROSSM"], out["NETM"] = _over(gross, sales), _over(income, sales)
    out["ROE"], out["LOWDE"] = _over(income, equity), -_over(late.where(late.notna(), total), equity)
    return out.replace([np.inf, -np.inf], np.nan)


def _points(above: list, no_more: tuple) -> pd.Series:
    """How many of the pairs have the first above the second, and one more where the first of `no_more` is not above; blank unless all are there."""
    there = no_more[0].notna() & no_more[1].notna()
    total = (no_more[0] <= no_more[1]).astype(int)
    for one, other in above:
        there &= one.notna() & other.notna()
        total = total + (one > other).astype(int)
    return total.where(there).astype(float)


def one_month(view, controls: dict) -> pd.DataFrame:
    """The rows of one month: key, month, financial (True, False), every idea (blank for a financial company), the parts and the controls."""
    codes = view.table("sic_codes")
    codes = codes[(codes["date"] == view.as_of).to_numpy()].set_index("key")["sic"].reindex(view.keys())
    out = ideas(Figures(view))
    out["financial"] = codes.astype(str).str.fullmatch(r"6\d{3}").to_numpy()
    out["no_code"] = codes.isna().to_numpy()
    out.loc[out["financial"], [*ORDER, *SEEN]] = np.nan
    for name in CONTROLS:
        out[name] = pd.to_numeric(controls[name].values(view), errors="coerce").reindex(out.index) if name in controls else np.nan
    return out.rename_axis("key").reset_index().assign(month=view.month.label, date=view.as_of)


# --- what is written down of them ------------------------------------------------------------------------

def _pct(part: float, whole: float) -> float | None:
    return round(100.0 * part / whole, 1) if whole else None


def covered(frame: pd.DataFrame, name: str, months: int) -> dict:
    """The coverage of one idea, and whether it meets the three limits in this index."""
    rest, year = frame[~frame["financial"]], frame["month"].str[:4]
    names = frame.groupby("month")[name].count()
    by_year = {y: _pct(rows[name].notna().sum(), len(rows)) for y, rows in rest.groupby(rest["month"].str[:4])}
    of_rest = _pct(rest[name].notna().sum(), len(rest))
    enough = int((names >= MIN_NAMES).sum())
    return {"of_all_members": _pct(frame[name].notna().sum(), len(frame)), "of_those_not_financial": of_rest, "of_those_not_financial_by_year": by_year,
            "of_all_members_by_year": {y: _pct(rows[name].notna().sum(), len(rows)) for y, rows in frame.groupby(year)},
            "months_with_20_names": enough, "names_in_the_middle_month": int(names.median()),
            "meets": {"enough values": 2 * enough >= months, "half of the rest": bool(rest[name].notna().mean() >= OF_THE_REST),
                      "a third in every year": all(bool(rows[name].notna().mean() >= IN_A_YEAR) for _, rows in rest.groupby(rest["month"].str[:4]))}}


def alike(frame: pd.DataFrame, names: list) -> dict:
    """{idea: {idea: the median over the months of the rank correlation across names}}; none where no month has 20 names with both."""
    each = [rows[names].astype(float).corr(method="spearman", min_periods=MIN_NAMES).to_numpy() for _, rows in frame.groupby("month", sort=True)]
    out: dict = {one: {} for one in names}
    for i, one in enumerate(names):
        for j, other in enumerate(names):
            there = [month[i, j] for month in each if np.isfinite(month[i, j])]
            out[one][other] = round(float(np.median(there)), 3) if there else None
    return out


def top_fifth_new(frame: pd.DataFrame, name: str) -> float | None:
    from research.lab import stats

    mean = stats.turnover(frame[["date", "key"]].assign(value=frame[name]), step=21, cost_bps_per_side=10.0)["mean"]
    return None if mean is None else round(100.0 * mean, 1)


def measure(frame: pd.DataFrame, labels: list) -> dict:
    return {"coverage": {name: covered(frame, name, len(labels)) for name in (*ORDER, *SEEN)},
            "top_fifth_new_each_month_pct": {name: top_fifth_new(frame, name) for name in ORDER},
            "different_values_in_the_middle_month": {name: int(frame.groupby("month")[name].nunique().median()) for name in ORDER},
            "alike": alike(frame, [*ORDER, *SEEN, *CONTROLS])}


def picks(measured: dict) -> dict:
    """What the limits leave, from both indexes' measures: {"kept": [ideas], "left_off": {idea: why}, "close_relatives": {idea: ...}}."""
    kept, off, near = [], {}, {}

    def most(one: str, other: str) -> float:
        return max((abs(got["alike"][one][other] or 0.0) for got in measured.values()))

    for name in ORDER:
        fails = [f"{what} ({index})" for index, got in measured.items() for what, ok in got["coverage"][name]["meets"].items() if not ok]
        twins = [other for other in kept if most(name, other) >= ALIKE]
        relatives = {other: most(name, other) for other in ("profitability", *SEEN) if most(name, other) >= RELATIVE}
        if relatives:
            near[name] = relatives
        if fails:
            off[name] = "too little coverage: " + ", ".join(fails)
        elif most(name, "profitability") >= ALIKE:
            off[name] = f"too like the site's profitability factor: {most(name, 'profitability')}"
        elif twins:
            off[name] = "too like " + ", ".join(f"{other} {most(name, other)}" for other in twins)
        elif len(kept) == AT_MOST:
            off[name] = f"more than {AT_MOST}"
        else:
            kept.append(name)
    return {"kept": kept, "left_off": off, "close_relatives": near}


# --- the run ---------------------------------------------------------------------------------------------

_KEPT: list = []


def _start() -> None:
    from research.lab import paths, pull
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    _KEPT.append(pull.no_network())
    _KEPT[-1].__enter__()


class _Splits:
    """A source that hands over a name's splits up to the day and nothing else: all that a share count needs."""

    def __init__(self, of: dict):
        self._of = of

    def name(self, key, as_of, entry):
        return SimpleNamespace(splits=tuple((day, float(factor)) for day, factor in self._of[key] if day <= as_of))


def trimmed(table: pd.DataFrame, first_day, last_day) -> pd.DataFrame:
    """The rows of the filed figures that a month from `first_day` to `last_day` can use."""
    oldest = np.datetime64(first_day, "D") - np.timedelta64(OLDEST, "D")
    ends, known = (np.array(table[name], dtype="datetime64[D]") for name in ("period_end", "date"))
    return table[(table["item"].isin(ITEMS) & (known <= np.datetime64(last_day, "D")) & ((ends >= oldest) | table["item"].isin(SHARES))).to_numpy()]


def some_months(job: tuple) -> pd.DataFrame:
    """The rows of a run of months of one index. The first month is made from the whole tables too."""
    from research.lab import run_settings

    index, labels, splits = job
    lab = run_settings.for_index(index)
    months = [month for month in lab.months_in() if month.label in set(labels)]
    whole, controls, source = lab.lab_tables(*TABLES), lab.controls(), _Splits(splits)
    again = one_month(lab.panel(months[:1], source=source, tables=whole).at(months[0].as_of), controls)
    cut = {**whole, "filed_figures": trimmed(whole["filed_figures"], months[0].as_of, months[-1].as_of)}
    panel, parts = lab.panel(months, source=source, tables=cut), []
    for month in months:
        parts.append(one_month(panel.at(month.as_of), controls))
        panel.forget(month.as_of)
    pd.testing.assert_frame_equal(parts[0], again)
    return pd.concat(parts, ignore_index=True)


def main(index: str) -> None:
    from concurrent.futures import ProcessPoolExecutor

    from research.lab import prices, run_settings, working_copy
    from research.lab.results import write_new

    _start()
    commit = working_copy.require_clean()
    lab = run_settings.for_index(index)
    labels = [month.label for month in lab.months_in()]
    splits = {key: prices.share_splits(key, lab.files) for key in sorted({key for label in labels for key in lab.members[label]})}
    size = -(-len(labels) // WORKERS)
    jobs = [(index, labels[at:at + size], splits) for at in range(0, len(labels), size)]
    with ProcessPoolExecutor(WORKERS, initializer=_start) as pool:
        frame = pd.concat(list(pool.map(some_months, jobs)), ignore_index=True)
    got = {"what_it_is": "the ideas of WS-02 measured from values only; no return is read", "index": index, "commit": commit,
           "months": [labels[0], labels[-1], len(labels)], "member_months": len(frame), "financial_member_months": int(frame["financial"].sum()),
           "member_months_with_no_code": int(frame["no_code"].sum()), "months_made_twice_and_equal": [job[1][0] for job in jobs],
           "limits": {"alike": ALIKE, "close_relative": RELATIVE, "of_those_not_financial": OF_THE_REST, "in_a_year": round(IN_A_YEAR, 4), "at_most": AT_MOST},
           **measure(frame, labels)}
    print(index, len(frame), "member months; written to", write_new(RESULTS / f"candidate_values_{index}.json", got).name)


def show() -> None:
    """What the limits leave, from the two files, written beside them."""
    import json

    from research.lab.results import write_new

    _start()
    measured = {index: json.loads((RESULTS / f"candidate_values_{index}.json").read_text(encoding="utf-8")) for index in ("sp500", "sp400")}
    got = picks(measured)
    write_new(RESULTS / "candidate_picks.json", {"what_it_is": "what the committed limits leave of the list; the owner rules on it", **got})
    print("kept:", ", ".join(got["kept"]))
    for name, why in got["left_off"].items():
        print(f"{name}: {why}")


if __name__ == "__main__":
    import sys

    show() if sys.argv[1:] == ["picks"] else main(*sys.argv[1:])
