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
  before              the same tag's figure for the period a year before (within nine days of it), or blank
  tag                 which tag gave it, or for a figure made from two others, their names
  period_end          the last day of its period, and before_period_end the other's
  known_on            the day it became public
  stands_in           True where no current revenue can be made and the last full year is used in its place

WHAT IT FOLLOWS. The first tag with a figure in date is used (rule 3), and a figure made from two others only where no tag has one,
at the newest period that both have (rule 9). A figure whose period ended more than 200 days before is blank, and a feature may
ask for less. ONE EXCEPTION: where no tag gives a current revenue, the last full year as filed is used, up to 400 days old
(rule 6), and gross profit may then take the cost of revenue of that same year. A name's filings are those of the company it was
that month. Everything comes through `view.table`, so nothing filed after the view's day is in it.

A BLANK IS NOT A ZERO (rule 7). To take one item from another in a feature of your own, use only the names whose two `period_end`
are the same day.
"""
from __future__ import annotations

from datetime import date

import numpy as np
import pandas as pd

from research.lab import filed_figures
from research.lab.filed_figures import ITEMS, YEAR

MAX_AGE, STAND_IN_AGE = 200, 400
COLUMNS = ("value", "before", "tag", "period_end", "before_period_end", "known_on", "stands_in")
A_YEAR, NEAR_A_YEAR = 364, 9                              # days between two periods a year apart, and how far off they may be


def market_caps(view) -> pd.Series:
    """The lab's own market cap of every name on the view's day; blank where it has none."""
    table = view.table("market_caps")
    today = table[(table["date"] == view.as_of).to_numpy()]
    return today.set_index("key")["market_cap"].astype(float).reindex(view.keys())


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
    return view.remember(("filed figures", item, max_age), lambda: _figures(view, item, max_age)).copy()


def _whose(view) -> dict:
    """{key: whose filings stand for it on the view's day}."""
    table = view.table("filed_for")
    today = table[(table["date"] == view.as_of).to_numpy()]
    return dict(zip(today["key"].astype(str), today["filings"].astype(str)))


def _by_item(view) -> dict:
    """{item: its rows of the names of the month}, each with its age in days and its place in the item's order."""
    def build() -> dict:
        table = view.table("filed_figures")
        table = table[table["filings"].isin(set(_whose(view).values())).to_numpy()]
        table = pd.DataFrame({"known": np.array(table["date"], dtype="datetime64[D]"), "end": np.array(table["period_end"], dtype="datetime64[D]"),
                              **{name: table[name].astype(object).to_numpy() for name in ("filings", "item", "tag", "kind")},
                              "value": table["value"].to_numpy(dtype=float)})
        table["age"] = (np.datetime64(view.as_of, "D") - table["end"].to_numpy().astype("datetime64[D]")).astype(int)
        return {item: rows.reset_index(drop=True) for item, rows in table.groupby("item", sort=False)}

    return view.remember("filed figures by item", build)


def _placed(rows: pd.DataFrame, item: str) -> pd.DataFrame:
    """The rows with `group` (each of the item's own tags in its order, then every made figure together) and `rank` within it."""
    spec = ITEMS[item]
    group = {tag: k for k, tag in enumerate(spec.tags)} | {tag: len(spec.tags) for tag in spec.made}
    rank = {tag: 0 for tag in spec.tags} | {tag: k for k, tag in enumerate(spec.made)}
    return rows.assign(group=rows["tag"].map(group), rank=rows["tag"].map(rank), made_up=(rows["kind"] != YEAR).astype(int), newness=-rows["age"])


def _first(rows: pd.DataFrame) -> pd.DataFrame:
    """One row for each set of filings: the first tag that has one, at its newest period, as first made public."""
    order = rows.sort_values(["filings", "group", "newness", "rank", "known", "made_up"], ascending=[True, True, False, True, True, True], kind="mergesort")
    return order.drop_duplicates("filings")


def _figures(view, item: str, max_age: int) -> pd.DataFrame:
    by_item, whose = _by_item(view), _whose(view)
    if item not in by_item:
        return pd.DataFrame({name: pd.Series(False if name == "stands_in" else None, index=view.keys(), dtype=bool if name == "stands_in" else object)
                             for name in COLUMNS}).astype({"value": float, "before": float})
    rows = _placed(by_item[item], item)
    chosen = _first(rows[rows["age"] <= max_age]).assign(stands_in=False)
    if item in ("revenue", "gross_profit"):
        has_current = set(rows.loc[rows["age"] <= MAX_AGE, "filings"])
        older = rows[(rows["kind"] == YEAR) & (rows["age"] <= STAND_IN_AGE) & ~rows["filings"].isin(has_current)]
        if item == "gross_profit":
            older = _of_the_year_that_stands_in(older, by_item.get("revenue"))
        chosen = pd.concat([chosen, _first(older).assign(stands_in=True)])
    chosen = _with_the_year_before(chosen, rows)
    if ITEMS[item].unit == "shares":
        return _on_the_days_basis(view, chosen, rows, whose)
    return _laid_out(view, chosen, whose)


def _of_the_year_that_stands_in(made: pd.DataFrame, revenue: pd.DataFrame | None) -> pd.DataFrame:
    """The made gross profits whose revenue is the full year that stands in for the company's revenue: that tag, that year."""
    if revenue is None or made.empty:
        return made.iloc[:0]
    revenue = _placed(revenue, "revenue")
    current = set(revenue.loc[revenue["age"] <= MAX_AGE, "filings"])
    standing = _first(revenue[(revenue["kind"] == YEAR) & (revenue["age"] <= STAND_IN_AGE) & ~revenue["filings"].isin(current)])
    year = {row.filings: (row.tag, row.end) for row in standing.itertuples()}
    return made[[year.get(row.filings) == (row.tag.split(" less ")[0], row.end) for row in made.itertuples()]]


def _with_the_year_before(chosen: pd.DataFrame, rows: pd.DataFrame) -> pd.DataFrame:
    """Rule 4: the same tag's figure for the period that ended a year before, nearest to 365 days."""
    pairs = chosen[["filings", "tag", "end"]].merge(rows[["filings", "tag", "end", "value", "known", "made_up"]], on=["filings", "tag"], suffixes=("", "_before"))
    apart = (pairs["end"] - pairs["end_before"]).dt.days
    pairs = pairs.assign(off=(apart - 365).abs())[(apart - A_YEAR).abs() <= NEAR_A_YEAR]
    pairs = pairs.sort_values(["filings", "off", "known", "made_up"], kind="mergesort").drop_duplicates("filings")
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
    return out[list(COLUMNS)]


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


__all__ = ["figures", "market_caps", "share_by_tag", "filed_figures"]
