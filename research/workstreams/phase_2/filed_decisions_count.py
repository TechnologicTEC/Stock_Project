"""
WHAT EACH DECISION OF 24 DEC 2026 TAKES AWAY, by item, in member months: those on the red team's review and those on the check of WS-02
(filed-figures-design.md, rules 14 to 17 and 19). Counting only: NO RETURN IS READ, NO CALL IS MADE. This text is committed before the count.

TWO SIDES of the same member months and items: what the lab's helper handed a feature before the decisions, as the red team kept it (compare_reader.py,
`lab_handed_<index>.parquet`, made from the tables its result names by their hashes: held here to the record kept as filed_figures_run3.json), and what it hands
on the table made again (filed_second_compare.py's file of the same name).

COUNTED by index, item, decision and what is lost (the figure, the figure a year before, or `may_be_zero`), in the test window (as-of days to 30 April
2024) and in every month, beside how many member months had it before:
  16  a member month ruled one by one (filed_for_rulings.csv): whatever is lost there
  15  any other: a year before that was there and is blank, the figure itself being the same
  14  any other: a flag that was True and is False, for an item off the list
and for an item on the list, a flag that was True and is False is put down to every rule that by itself holds it back, looked for in the table made again,
in the rows of the same filings public by the day, back from the last day of the operating cash flow:
  17  a mark of the item's within 365 days: one of the item's own tags or dropped ones would have held the flag back before, so another tag left it
  19  a balance: a mark of the item's 365 to 374 days before. Which tag left it is not asked, so one that rules 17 and 19 made together is counted here
  14  a debt item: all five blank, and an interest cost above zero within 365 days
So one flag can be counted under two or three of them, and they do not add up. ZEROS HELD BACK counts each flag once, by item, whatever took it.
Anything else that changed is NOT PUT DOWN TO A DECISION, and there should be none. JCI's market caps are counted from the lab's table.

BROUGHT TO THE OWNER, as written before the count (filed-figures-items.md, Sections 7 and 8): an item that loses over 5% of the member months of the test
window in which it had the figure, or the figure a year before, to all the decisions together, in either index. A zero held back is counted and never
brought for its size.

ALSO: the five names whose year before the review found to be another business's (its issue 3: total assets, in the months its notes list): in how
many of those months rule 15 blanks it, and in how many it still stands. A balance at a quarter's end is seldom filed again, so some will stand.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.filed_decisions_count
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from research.lab import company_numbers
from research.lab import filed_figures as filed
from research.lab.features.filed import A_YEAR_OF_DAYS, CASH_FLOW, LAST_YEARS_BALANCE

HERE = Path(__file__).resolve().parent
RESULT = HERE / "results" / "filed_decisions_count.json"
REVIEW = HERE.parents[1] / "reviews" / "filed_figures" / "results" / "compare_reader.json"
KEPT = HERE.parents[1] / "data" / "reviews"
OFF_THE_LIST, BESIDE_INTEREST = "14, not an item that may be zero", "14, an interest cost beside no debt"
AGAIN, ANOTHER = "15, the year before filed again", "16, another company's months"
OTHER_TAG, LAST_YEAR = "17, another tag for the same line", "19, last year's balance"
FIGURE, BEFORE, ZERO = "the figure", "the figure a year before", "may be zero"
WINDOW_END, LINE = date(2024, 4, 30), 0.05
# issue 3 of the review, right_company_notes.md, fault 3: as-of days on which total assets a year before are another business's
ANOTHER_BUSINESS = {"JCI": ("sp500", "2017-02-28", "2017-10-31"), "KNX": ("sp400", "2017-11-30", "2018-10-31"), "CHFC": ("sp400", "2019-11-29", "2020-10-30"),
                    "HR": ("sp400", "2022-08-31", "2023-07-31"), "COLB": ("sp400", "2023-05-31", "2024-04-30")}


def _apart(one, other):
    """Where two columns are not the same: two blanks are."""
    return ~((one == other) | (one.isna() & other.isna())).to_numpy()


def _held_back(both: pd.DataFrame, lost: np.ndarray, now: pd.DataFrame, marks: pd.DataFrame) -> dict:
    """{rule: where it holds back one of the `lost` flags}. both: `now`'s filings beside each member month and item. marks: the table's rows that are a mark
    or an interest cost above zero."""
    cash = now[(now["item"] == CASH_FLOW).to_numpy() & now["value"].notna().to_numpy()]
    until = {(row.date, row.key): row.period_end for row in cash.itertuples()}
    in_debt = now[now["item"].isin(filed.DEBT).to_numpy() & now["value"].notna().to_numpy()]
    in_debt = set(zip(in_debt["date"], in_debt["key"]))
    of: dict[tuple, list] = {}
    asked = marks[marks["filings"].isin(set(both.loc[lost, "filings"])).to_numpy()]
    for row in asked.itertuples():
        of.setdefault((row.filings, row.item), []).append((row.date, row.period_end))

    def back(filings: str, item: str, day: date, last: date) -> list[int]:
        return [(last - end).days for known, end in of.get((filings, item), ()) if known <= day]

    out = {rule: np.zeros(len(both), dtype=bool) for rule in (BESIDE_INTEREST, OTHER_TAG, LAST_YEAR)}
    for at in np.flatnonzero(lost):
        day, key, item, filings = (both[name].iat[at] for name in ("date", "key", "item", "filings"))
        if (last := until.get((day, key))) is None:
            continue
        days = back(filings, item, day, last)
        out[OTHER_TAG][at] = any(0 <= n < A_YEAR_OF_DAYS for n in days)
        out[LAST_YEAR][at] = not filed.ITEMS[item].flow and any(A_YEAR_OF_DAYS <= n < LAST_YEARS_BALANCE for n in days)
        out[BESIDE_INTEREST][at] = item in filed.DEBT and (day, key) not in in_debt and any(0 <= n < A_YEAR_OF_DAYS for n in back(filings, filed.INTEREST, day, last))
    return out


def losses(before: pd.DataFrame, now: pd.DataFrame, rulings: dict, marks: pd.DataFrame) -> dict:
    """{"lost": [{"item", "decision", "what", "lost", "of"}], "zeros held back": [{"item", "held back", "of", "still may be zero"}], "not put down to a
    decision": cells, "the first of them": rows}. Each side: date, key, item, value, before, may_be_zero, a row a member month and item; `now` has its
    filings and period_end too. marks: _held_back's."""
    names = ["date", "key", "item"]
    both = before[[*names, "value", "before", "may_be_zero"]].merge(now, on=names, how="outer", suffixes=("", "_now"), indicator=True)
    if (both["_merge"] != "both").any() or len(both) != len(before):
        raise ValueError("the two sides do not hold the same member months and items")
    months = both[["date", "key"]].drop_duplicates()
    ruled = {(day, key) for day, key in zip(months["date"], months["key"]) if key in rulings and company_numbers.ruling_on(key, day, rulings)}
    another = np.array([key in rulings and (day, key) in ruled for day, key in zip(both["date"], both["key"])], dtype=bool)
    had = {FIGURE: both["value"].notna().to_numpy(), BEFORE: both["before"].notna().to_numpy(), ZERO: both["may_be_zero"].to_numpy(dtype=bool)}
    has = {FIGURE: both["value_now"].notna().to_numpy(), BEFORE: both["before_now"].notna().to_numpy(), ZERO: both["may_be_zero_now"].to_numpy(dtype=bool)}
    gone = {what: had[what] & ~has[what] for what in had}
    same_figure, item = ~_apart(both["value"], both["value_now"]), both["item"]
    put_down = {(ANOTHER, what): another & gone[what] for what in had}
    put_down[(AGAIN, BEFORE)] = ~another & gone[BEFORE] & same_figure
    listed = item.isin(filed.MAY_BE_ZERO).to_numpy()
    put_down[(OFF_THE_LIST, ZERO)] = ~another & gone[ZERO] & ~listed
    put_down.update({(rule, ZERO): mask for rule, mask in _held_back(both, ~another & gone[ZERO] & listed, now, marks).items()})
    changed = {FIGURE: ~same_figure, BEFORE: _apart(both["before"], both["before_now"]), ZERO: had[ZERO] != has[ZERO]}
    told = {what: sum((mask for (_, one), mask in put_down.items() if one == what), start=np.zeros(len(both), dtype=bool)) | another for what in had}
    not_told = np.logical_or.reduce([changed[what] & ~told[what] for what in had])
    of = {what: item[mask].value_counts() for what, mask in had.items()}
    lost = [{"item": name, "decision": decision, "what": what, "lost": int(n), "of": int(of[what][name])} for (decision, what), mask in put_down.items() for name, n in item[mask].value_counts().items()]
    held = [{"item": name, "held back": int(n), "of": int(of[ZERO][name]), "still may be zero": int(of[ZERO][name] - n)} for name, n in sorted(item[gone[ZERO]].value_counts().items())]
    return {"lost": sorted(lost, key=lambda row: (row["decision"], row["what"], -row["lost"], row["item"])), "zeros held back": held, "not put down to a decision": int(not_told.sum()),
            "the first of them": both[not_told].head(20).drop(columns="_merge").to_dict("records")}


def over_the_line(lost: list[dict]) -> list[dict]:
    """What is brought to the owner: [{"item", "what", "lost", "of"}], an item's losses to every decision together. No zero held back is. A
    member month's figure, or its year before, is put down to one decision, so the losses add up."""
    together: dict[tuple, dict] = {}
    for row in lost:
        if row["what"] != ZERO:
            together.setdefault((row["item"], row["what"]), {"item": row["item"], "what": row["what"], "lost": 0, "of": row["of"]})["lost"] += row["lost"]
    return [row for row in together.values() if row["lost"] > LINE * row["of"]]


def main() -> None:
    from research.lab import feature_tables, paths, results, run_settings
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    old_record = json.loads(paths.must_exist(feature_tables.FILED_RESULT.with_name("filed_figures_run3.json")).read_text(encoding="utf-8"))
    then = json.loads(REVIEW.read_text(encoding="utf-8"))["tables"]
    if any(then[name] != old_record[name] for name in then):
        raise ValueError("what the red team kept was not made from the tables of _run3")
    rulings = company_numbers.read_filed_for_rulings(feature_tables.FILED_FOR_RULINGS)
    columns = ["date", "key", "item", "value", "before", "may_be_zero"]
    out: dict = {"what_it_is": __doc__, "no_return_read": True, "indexes": {}, "brought_to_the_owner": []}
    for index in ("sp500", "sp400"):
        before, now = (pd.read_parquet(paths.must_exist(KEPT / folder / f"lab_handed_{index}.parquet"), columns=columns + more)
                       for folder, more in (("filed_figures", []), ("filed_ruled", ["filings", "period_end"])))
        settings = run_settings.for_index(index)
        caps = settings.lab_table("market_caps").about
        marks = settings.lab_tables("filed_figures")["filed_figures"]
        marks = marks.loc[marks["kind"].isin((filed.MARK, filed.ABOVE)).to_numpy(), ["date", "filings", "item", "period_end", "kind"]]
        mine = {"every month": losses(before, now, rulings, marks)}
        inside = [side[(side["date"] <= WINDOW_END).to_numpy()] for side in (before, now)]
        mine["the test window"] = losses(*inside, rulings, marks)
        mine["member months"] = {"every month": len(before) // len(filed.ITEMS), "the test window": len(inside[0]) // len(filed.ITEMS)}
        mine["market caps blank by a ruling"] = caps["member_months_blank_by_a_ruling"]
        assets = now[(now["item"] == "assets").to_numpy()]
        mine["another business's assets a year before"] = {}
        for key, (where, first, last) in ANOTHER_BUSINESS.items():
            if where == index:
                rows = assets[(assets["key"] == key).to_numpy() & assets["date"].between(date.fromisoformat(first), date.fromisoformat(last)).to_numpy()]
                mine["another business's assets a year before"][key] = {"months": len(rows), "blank now": int(rows["before"].isna().sum()), "still handed": int(rows["before"].notna().sum())}
        out["indexes"][index] = mine
        out["brought_to_the_owner"] += [{"index": index, **row} for row in over_the_line(mine["the test window"]["lost"])]
        for row in mine["the test window"]["lost"]:
            print(index, row["decision"], "|", row["what"], "|", row["item"], row["lost"], "of", row["of"], f"{100 * row['lost'] / row['of']:.1f}%")
        print(index, "not put down to a decision", mine["the test window"]["not put down to a decision"], mine["every month"]["not put down to a decision"], "; caps", mine["market caps blank by a ruling"],
              mine["another business's assets a year before"])
        print(index, "zeros held back:", {row["item"]: (row["held back"], row["of"]) for row in mine["the test window"]["zeros held back"]})
    print("over the line:", [(row["index"], row["item"], row["what"], row["lost"], row["of"]) for row in out["brought_to_the_owner"]])
    print(results.write_new(RESULT, out, default=str).name)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
