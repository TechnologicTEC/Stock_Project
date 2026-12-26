"""
Company numbers for a feature: the newest figure of an item for every name on the view's day, and the one a year before
(research/plans/filed-figures-design.md, approved 23 Dec 2026). No feature handles tags, days or quarters itself.

    from research.lab.features import filed
    got = filed.figures(view, "net_income")            # one row a name of the month, blank where there is no figure
    got["value"] / filed.market_caps(view)

The run script asks for the tables: tables=settings.lab_tables("filed_figures", "filed_for", "market_caps"). The items, their
tags in order and what each tag means are research.lab.filed_figures (ITEMS, MEANINGS).

THE COLUMNS OF `figures`
  value               the figure. A flow is twelve months, in dollars. A share count is on the share basis of the view's day
  before              the same tag's figure for the period a year before (within nine days of it), as FIRST filed, or blank
  tag               which tag gave it, or for a figure made from two others, their names
  period_end          the last day of its period, and before_period_end the other's
  known_on            the day it became public
  stands_in           True where no current revenue can be made and the last full year is used in its place
  may_be_zero         True for a blank that a feature may read as zero, if its registered definition says so (below)

WHAT IT FOLLOWS. The first tag with a figure in date is used (rule 3), and a figure made from two others only where no tag has one,
at the newest period that both have (rule 9). A figure whose period ended more than 200 days before is blank, and a feature may
ask for less. ONE EXCEPTION: where no tag gives a current revenue, the last full year as filed is used, up to 400 days old
(rule 6), and gross profit may then take the cost of revenue of that same year. A name's filings are those of the company it was
that month. Everything comes through `view.table`, so nothing filed after the view's day is in it.

TWO BASES (the owner, 24 Dec 2026). Twelve months whose pieces are on two bases are blank, and nothing else fills them: no later tag
and no older period. Revenue alone may then use its last full year, from the same tag (`stands_in`); gross profit does not follow it.

BELOW ZERO (his ruling of the same day). A figure below zero in a line that can never be (filed_figures.NEVER_BELOW_ZERO) is blank in
the same way, and so is one put together or made from it.

A YEAR BEFORE FILED AGAIN (rule 15, 24 Dec 2026). `before` is blank where that period had been filed again, by the view's day, at a value
over 10% from the first (of the larger of the two). Nothing fills it. It holds for balances and for twelve months, and not for share
counts, whose second value is most often a split's. Where nothing was filed again, a change over a year can still span two businesses:
a balance at a quarter's end is seldom given again.

A BLANK IS NOT A ZERO (rules 7, 14, 17 and 19). A feature may read one as zero only where `may_be_zero` is True, and only if its registered
definition says so. It is given only for the 16 items of which a company can truly have none (filed_figures.MAY_BE_ZERO). It is True
where the same company's operating cash flow is there and, by the view's day, no figure other than zero had been filed for the line,
under any tag it has or had or any other tag for the same line (research.lab.filed_other_tags), for a period that ended in the twelve
months of that cash flow; for a balance, on a day up to 374 days before the cash flow's last, so that last year's balance is seen. And
where all five debt items are blank but an interest cost above zero had been filed in the twelve months, it is False for all five.
The zero is then for that cash flow's own `period_end`. To take one item from another in a feature of your own, or to divide one by
another, use only the names whose two `period_end` are the same day.
"""
from __future__ import annotations

from datetime import date

import numpy as np
import pandas as pd

from research.lab import filed_figures
from research.lab.filed_figures import ABOVE, AGAIN, AGAIN_YEAR, BELOW, BLANKED, DEBT, INTEREST, ITEMS, MARK, MAY_BE_ZERO, YEAR

MAX_AGE, STAND_IN_AGE = 200, 400
CASH_FLOW, A_YEAR_OF_DAYS = "operating_cash_flow", 365
LAST_YEARS_BALANCE = 375                                  # a balance's mark is seen from the cash flow's last day to 374 days before it (rule 19)
COLUMNS = ("value", "before", "tag", "period_end", "before_period_end", "known_on", "stands_in", "may_be_zero")
A_YEAR, NEAR_A_YEAR = 364, 9                              # days between two periods a year apart, and how far off they may be


def market_caps(view) -> pd.Series:
    """The lab's own market cap of every name on the view's day; blank where it has none."""
    table = view.table("market_caps")
    today = table[(table["date"] == view.as_of).to_numpy()]
    return today.set_index("key")["market_cap"].astype(float).reindex(view.keys())


def market_cap_counts(view) -> pd.DataFrame:
    """Where the share count under each name's market cap came from, and how many days before the view's day it describes: `share_count_source` and
    `share_count_age_days`; blank where the name has no market cap. A quarter's average (share_classes.AVERAGE) is not a count on a day, and can be up to
    280 days old where another is at most 200."""
    table = view.table("market_caps")
    today = table[(table["date"] == view.as_of).to_numpy()]
    return today.set_index("key")[["share_count_source", "share_count_age_days"]].reindex(view.keys())


def share_by_tag(tags) -> dict:
    """{tag: the share (%) of values that came from it}, from the `tag` columns of the months a feature was made on. A findings
    report on the level of an item in filed_figures.SAY_THE_TAGS gives it."""
    every = pd.concat(list(tags)).dropna()
    return {tag: round(100.0 * n / len(every), 1) for tag, n in every.astype(str).value_counts().items()}


def figures(view, item: str, *, max_age: int = MAX_AGE) -> pd.DataFrame:
    """One item for every name of the view's month (COLUMNS), worked out once a day."""
    if item not in ITEMS:
        raise KeyError(f"the filed figures have no item {item!r}; they have {', '.join(ITEMS)}")
    if not 1 <= max_age <= MAX_AGE:
        raise ValueError(f"a figure is used for {MAX_AGE} days after its period ends, and a feature may ask for less: 1 to {MAX_AGE}, not {max_age}")
    return view.remember(("filed figures", item, max_age), lambda: _with_the_zeros(view, item, max_age)).copy()


def _whose(view) -> dict:
    """{key: whose filings stand for it on the view's day}."""
    table = view.table("filed_for")
    today = table[(table["date"] == view.as_of).to_numpy()]
    return dict(zip(today["key"].astype(str), today["filings"].astype(str)))


def _by_item(view) -> tuple[dict, dict, dict, pd.DataFrame]:
    """({item: the figures of the names of the month}, {item: their marks}, {item: the figures filed again}, the interest costs above
    zero), each row with its age in days."""
    def build() -> tuple[dict, dict, dict, pd.DataFrame]:
        table = view.table("filed_figures")
        table = table[table["filings"].isin(set(_whose(view).values())).to_numpy()]
        table = pd.DataFrame({"known": np.array(table["date"], dtype="datetime64[D]"), "end": np.array(table["period_end"], dtype="datetime64[D]"),
                              **{name: table[name].astype(object).to_numpy() for name in ("filings", "item", "tag", "kind")},
                              "value": table["value"].to_numpy(dtype=float)})
        table["age"] = (np.datetime64(view.as_of, "D") - table["end"].to_numpy().astype("datetime64[D]")).astype(int)
        marked, again, above = (table["kind"].isin(kinds).to_numpy() for kinds in ((MARK,), (AGAIN, AGAIN_YEAR), (ABOVE,)))
        return *({item: rows.reset_index(drop=True) for item, rows in some.groupby("item", sort=False)}
                 for some in (table[~(marked | again | above)], table[marked], table[again])), table[above]

    return view.remember("filed figures by item", build)


def _placed(rows: pd.DataFrame, item: str) -> pd.DataFrame:
    """The rows with `group` (each of the item's own tags in its order, then every made figure together) and `rank` within it."""
    spec = ITEMS[item]
    group = {tag: k for k, tag in enumerate(spec.tags)} | {tag: len(spec.tags) for tag in spec.made}
    rank = {tag: 0 for tag in spec.tags} | {tag: k for k, tag in enumerate(spec.made)}
    return rows.assign(group=rows["tag"].map(group), rank=rows["tag"].map(rank), made_up=(rows["kind"] != YEAR).astype(int), newness=-rows["age"],
                       blanked=rows["kind"].isin((BLANKED, BELOW)).astype(int))


def _first(rows: pd.DataFrame) -> pd.DataFrame:
    """One row for each set of filings: the first tag that has one, at its newest period, as first made public. A row blanked for
    two bases takes its tag's place like any other, unless the same tag has a figure for the same period."""
    order = rows.sort_values(["filings", "group", "newness", "rank", "blanked", "known", "made_up"], ascending=[True, True, False, True, True, True, True], kind="mergesort")
    return order.drop_duplicates("filings")


def _with_the_zeros(view, item: str, max_age: int) -> pd.DataFrame:
    out, blanked = _read(view, item, max_age)
    return out.assign(may_be_zero=_may_be_zero(view, item, out, blanked, max_age))


def _read(view, item: str, max_age: int) -> tuple[pd.DataFrame, set]:
    """(COLUMNS but the last, the sets of filings whose figure a ruling blanks), worked out once a day."""
    return view.remember(("filed figures, before the zeros", item, max_age), lambda: _figures(view, item, max_age))


def _figures(view, item: str, max_age: int) -> tuple[pd.DataFrame, set]:
    figures_, _, again, _ = _by_item(view)
    whose = _whose(view)
    if item not in figures_:
        nothing = pd.DataFrame({name: pd.Series(None, index=view.keys(), dtype=object) for name in COLUMNS[:-1]})
        return nothing.assign(stands_in=False).astype({"value": float, "before": float}), set()
    rows = _placed(figures_[item], item)
    chosen = _first(rows[rows["age"] <= max_age]).assign(stands_in=False)
    blanked = chosen[chosen["blanked"] == 1]
    chosen = chosen[chosen["blanked"] == 0]
    if item in ("revenue", "gross_profit"):
        has_current = set(rows.loc[rows["age"] <= MAX_AGE, "filings"])
        years = rows[(rows["kind"] == YEAR) & (rows["age"] <= STAND_IN_AGE)]
        older = years[~years["filings"].isin(has_current)]
        if item == "gross_profit":
            older = _of_the_year_that_stands_in(older, figures_.get("revenue"))
        else:                                                               # a blanked revenue: its last full year, from the same tag
            older = pd.concat([older, years.merge(blanked[["filings", "tag"]], on=["filings", "tag"])])
        chosen = pd.concat([chosen, _first(older).assign(stands_in=True)])
    in_shares = ITEMS[item].unit == "shares"
    chosen = _with_the_year_before(chosen, rows, None if in_shares else again.get(item))
    return (_on_the_days_basis(view, chosen, rows, whose) if in_shares else _laid_out(view, chosen, whose)), set(blanked["filings"])


def _may_be_zero(view, item: str, out: pd.DataFrame, blanked: set, max_age: int) -> list[bool]:
    """Rules 7 and 14: a blank, not one blanked by a ruling, in a line a company can have none of, of a company whose operating cash flow is
    there, and for which no figure other than zero was public on the day for a period that ended in the twelve months of that cash
    flow. For a debt item, not where all five are blank and an interest cost above zero was public for such a period."""
    if item not in MAY_BE_ZERO:
        return [False] * len(out)
    _, marks, _, interest = _by_item(view)
    whose, cash = _whose(view), _read(view, CASH_FLOW, max_age)[0]
    marked, paid = _ends(marks.get(item)), _ends(interest) if item in DEBT else {}
    back = A_YEAR_OF_DAYS if ITEMS[item].flow else LAST_YEARS_BALANCE
    no_debt = pd.concat([_read(view, one, max_age)[0]["value"].isna() for one in DEBT], axis=1).all(axis=1) if item in DEBT else None
    said = []
    for key in out.index:
        of, until = whose.get(key), cash.at[key, "period_end"]
        if of is None or pd.isna(until) or of in blanked or pd.notna(out.at[key, "value"]):
            said.append(False)
            continue
        said.append(not _ended_in(marked.get(of), until, back) and not (item in DEBT and no_debt[key] and _ended_in(paid.get(of), until, A_YEAR_OF_DAYS)))
    return said


def _ends(rows: pd.DataFrame | None) -> dict:
    """{filings: the last days of the periods in the rows}."""
    return {} if rows is None else {of: some.to_numpy().astype("datetime64[D]") for of, some in rows.groupby("filings", sort=False)["end"]}


def _ended_in(ends, until: date, days: int) -> bool:
    """Whether one of the periods ended in that many days up to `until`, which is the first of them."""
    if ends is None:
        return False
    before = (np.datetime64(until, "D") - ends).astype(int)
    return bool(((before >= 0) & (before < days)).any())


def _of_the_year_that_stands_in(made: pd.DataFrame, revenue: pd.DataFrame | None) -> pd.DataFrame:
    """The made gross profits whose revenue is the full year that stands in for the company's revenue: that tag, that year."""
    if revenue is None or made.empty:
        return made.iloc[:0]
    revenue = _placed(revenue, "revenue")
    current = set(revenue.loc[revenue["age"] <= MAX_AGE, "filings"])
    standing = _first(revenue[(revenue["kind"] == YEAR) & (revenue["age"] <= STAND_IN_AGE) & ~revenue["filings"].isin(current)])
    year = {row.filings: (row.tag, row.end) for row in standing.itertuples()}
    return made[[year.get(row.filings) == (row.tag.split(" less ")[0], row.end) for row in made.itertuples()]]


def _with_the_year_before(chosen: pd.DataFrame, rows: pd.DataFrame, again: pd.DataFrame | None = None) -> pd.DataFrame:
    """Rule 4: the same tag's figure for the period that ended a year before, nearest to 365 days. Rule 15: blank where `again`, the
    rows of figures filed again far from the first, has that very figure."""
    pairs = chosen[["filings", "tag", "end"]].merge(rows[["filings", "tag", "end", "value", "known", "made_up", "blanked"]], on=["filings", "tag"], suffixes=("", "_before"))
    apart = (pairs["end"] - pairs["end_before"]).dt.days
    pairs = pairs.assign(off=(apart - 365).abs())[(apart - A_YEAR).abs() <= NEAR_A_YEAR]
    pairs = pairs.sort_values(["filings", "off", "blanked", "known", "made_up"], kind="mergesort").drop_duplicates("filings")
    pairs = pairs[pairs["blanked"] == 0]                                                               # blanked then: blank, and no other period for it
    if again is not None:
        filed_again = set(zip(again["filings"], again["tag"], again["end"], again["kind"] == AGAIN_YEAR))
        pairs = pairs[[(row.filings, row.tag, row.end_before, not row.made_up) not in filed_again for row in pairs.itertuples()]]
    return chosen.merge(pairs[["filings", "value", "end_before"]].rename(columns={"value": "before"}), on="filings", how="left")


def _day(when) -> date | None:
    return None if pd.isna(when) else pd.Timestamp(when).date()


def _laid_out(view, chosen: pd.DataFrame, whose: dict) -> pd.DataFrame:
    of_filings = chosen.set_index("filings")
    got = of_filings.reindex([whose.get(key) for key in view.keys()])
    got.index = pd.Index(view.keys())
    out = pd.DataFrame({"value": got["value"].astype(float), "before": got["before"].astype(float), "tag": got["tag"].astype(object).where(got["tag"].notna(), None)})
    for name, column in (("period_end", "end"), ("before_period_end", "end_before"), ("known_on", "known")):
        out[name] = pd.Series([_day(when) for when in got[column]], index=out.index, dtype=object)
    out["stands_in"] = [flag is True or flag is np.True_ for flag in got["stands_in"].astype(object)]
    return out


def _on_the_days_basis(view, chosen: pd.DataFrame, rows: pd.DataFrame, whose: dict) -> pd.DataFrame:
    """Share counts, with the splits since put in by the lab's own rule (research.lab.market_cap.split_scaling), each name by its
    own splits: a split that is already in the count is not put in again."""
    from research.lab import market_cap

    out = _laid_out(view, chosen, whose)
    counts: dict[tuple, list] = {}
    for row in rows.itertuples():
        counts.setdefault((row.filings, row.tag), []).append({"on": _day(row.end), "filed": _day(row.known), "value": row.value})
    for key in out.index[out["value"].notna()]:
        splits, series = list(view.name(key).splits), counts[(whose[key], out.at[key, "tag"])]
        for column, end in (("value", "period_end"), ("before", "before_period_end")):
            count = next((one for one in series if one["on"] == out.at[key, end]), None)
            if splits and count is not None:
                out.at[key, column] = count["value"] * market_cap.split_scaling(count, market_cap.count_before(count, series), splits, view.as_of)["factor"]
    return out


__all__ = ["figures", "market_caps", "market_cap_counts", "share_by_tag","filed_figures"]
