"""
Twenty values followed by hand: ten in each index, five of WS18-RDM and five of WS18-OCFP, each from SEC's facts file on
disk (the figure, its period, its report and filing day) and the market cap to the value.

THE RULE OF THE DRAW, written and committed before the draw (research/RULES.md, "How a measurement is made").
  from what      the own version's member months with a value of the entry (own_values.py's file, held to its hashes),
                 which the comparison shows to be the features' own values to the last digit
  how            every such member month gets the SHA-256 of "<SALT>|<index>|<entry>|<month>|<key>". They are taken in
                 the order of that hash, smallest first, one for each company (a key already drawn is passed over), until
                 there are five. Nothing of a value decides the draw, and nobody chooses
  WS18-ALL       is not drawn: it has no figure of its own to follow. Its arithmetic is held by the comparison, which
                 makes the combination of the features' own two again
WHAT IS FOLLOWED, for each drawn value
  the figure     in the facts file of the company number the lab hands the name that month: the facts of the figure's
                 tag for the period that ends on its last day. A year as filed is one fact. Twelve months put together
                 are the year before, plus the part of the year that ends on the day, less the same part a year before.
                 The first value filed for each period is taken. The sum is made by hand and written into
                 by_hand_followed.csv, with the filing day of the report that gave the last piece
  the days       that filing day must not be after the scoring day, and the lab's day for the figure must not be before
                 it nor more than ten days after it
  the market cap the lab's, as the table hands it over; beside it the universe table's share count times its close
  the value      the figure by hand over the market cap, beside the drawn value: the same to nine figures
`draw` writes the twenty and what the files say of each, with no verdict. `check` holds by_hand_followed.csv to them.

NOTHING HERE COMPUTES OR READS A RETURN, and nothing makes a call.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.ws_18.by_hand draw
    and then, with by_hand_followed.csv written:                       python -m research.reviews.ws_18.by_hand check
"""
from __future__ import annotations

import csv
import hashlib
import json
from datetime import date
from pathlib import Path

import pandas as pd

from research.reviews.ws_18 import days
from research.reviews.ws_18 import own_values as own

SALT = "WS-18, before the runs: ten values in each index, followed by hand"
EACH = 5
DRAWN = (own.RDM, own.OCFP)
ITEM_OF = {own.RDM: ("research_and_development", "rd"), own.OCFP: ("operating_cash_flow", "cf")}
FOLLOWED = Path(__file__).resolve().parent / "by_hand_followed.csv"
INDEXES = ("sp500", "sp400")


def draw(values: pd.DataFrame, index: str) -> dict:
    """{entry: its five drawn member months}, by the rule above."""
    out = {}
    for entry in DRAWN:
        has = values[values[entry].notna()]
        order = sorted((hashlib.sha256(f"{SALT}|{index}|{entry}|{month}|{key}".encode("utf-8")).hexdigest(), month, key, float(value))
                       for month, key, value in zip(has["month"], has["key"], has[entry]))
        found, seen = [], set()
        for digest, month, key, value in order:
            if key not in seen:
                seen.add(key)
                found.append({"index": index, "entry": entry, "month": month, "key": key, "value": value, "hash": digest})
            if len(found) == EACH:
                break
        if len(found) < EACH:
            raise ValueError(f"{entry} in the {index}: fewer than {EACH} companies have a value, so no draw is made")
        out[entry] = found
    return out


def _days(row: dict) -> int:
    return (date.fromisoformat(row["end"]) - date.fromisoformat(row["start"])).days


def facts_for(parts: list, tag: str, period_end: date, kind: str) -> list:
    """The facts a figure could be made of, each with which piece it is: the one that ends on the day; and for twelve
    months put together, the year that ended as that part began and the same part a year before."""
    rows = days.rows_of(parts, tag)
    least, most = days.YEAR_DAYS if kind == own.YEAR else days.PART_DAYS
    last = [row for row in rows if row["end"] == period_end.isoformat() and least <= _days(row) <= most]
    found = [("ends on the day", row) for row in last]
    if kind != own.YEAR:
        starts = {date.fromisoformat(row["start"]) for row in last}
        found += [("the year before it", row) for row in rows if days.YEAR_DAYS[0] <= _days(row) <= days.YEAR_DAYS[1]
                  and any(abs((start - date.fromisoformat(row["end"])).days - 1) <= 5 for start in starts)]
        found += [("the same part a year before", row) for row in rows if days.PART_DAYS[0] <= _days(row) <= days.PART_DAYS[1]
                  and abs((period_end - date.fromisoformat(row["end"])).days - 364) <= 9]
    order = {"ends on the day": 0, "the year before it": 1, "the same part a year before": 2}
    found.sort(key=lambda one: (order[one[0]], one[1]["start"], one[1]["filed"]))
    return [{"piece": piece, **{name: row.get(name) for name in ("start", "end", "val", "filed", "form", "accn", "fy", "fp")}} for piece, row in found]


def held(drawn: dict, followed: dict) -> list:
    """What does not hold of one value followed by hand; empty where everything does."""
    out = []
    figure, cap = float(followed["figure_by_hand"]), float(followed["market_cap"])
    if abs(figure - drawn["figure"]) > 0.5:
        out.append(f"the figure followed by hand is {figure} and the table's is {drawn['figure']}")
    filed, public, as_of = (date.fromisoformat(str(day)) for day in (followed["filed"], drawn["public"], drawn["as_of"]))
    if filed > as_of:
        out.append(f"the report was filed on {filed}, after the scoring day {as_of}")
    elif public < filed:
        out.append(f"the lab's day {public} is before the filing day {filed}")
    elif (public - filed).days > days.LATE:
        out.append(f"the lab's day {public} is {(public - filed).days} days after the filing day {filed}")
    if abs(cap - drawn["market_cap"]) > 1e-9 * abs(drawn["market_cap"]):
        out.append(f"the market cap followed is {cap} and the table's is {drawn['market_cap']}")
    value = figure / cap
    if abs(value - drawn["value"]) > 1e-9 * abs(drawn["value"]):
        out.append(f"the value by hand is {value} and the drawn value is {drawn['value']}")
    return out


def _drawn_with_the_files(index: str, read) -> list:
    from research.lab import paths
    from research.reviews.ws_18 import compare_values

    result = json.loads((own.RESULTS / f"own_values_{index}.json").read_text(encoding="utf-8"))
    values = compare_values.own_values_held(own.values_file(index), result)
    universe = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"universe_{index}.parquet")),
                               columns=["month", "ticker", "cik", "close", "shares", "market_cap", "share_count_source", "share_count_on"])
    out = []
    for entry, found in draw(values, index).items():
        item, short = ITEM_OF[entry]
        for one in found:
            row = values[(values["month"] == one["month"]) & (values["key"] == one["key"])].iloc[0]
            listed = universe[(universe["month"] == one["month"]) & (universe["ticker"] == one["key"])].iloc[0]
            parts = [(read(cik), upto) for cik, upto in days.parts_of(row["filings"])]
            out.append({**one, "as_of": row["as_of"].isoformat(), "filings": row["filings"], "item": item, "tag": row[f"{short}_tag"], "kind": row[f"{short}_kind"],
                        "period_end": row[f"{short}_period_end"].isoformat(), "public": row[f"{short}_public"].isoformat(), "figure": float(row[short]),
                        "market_cap": float(row["market_cap"]), "sic": row["sic"],
                        "universe_table": {"cik": str(listed["cik"]), "shares": float(listed["shares"]), "close": float(listed["close"]), "market_cap": float(listed["market_cap"]),
                                           "share_count_source": str(listed["share_count_source"]), "share_count_on": str(listed["share_count_on"])},
                        "facts_on_disk": facts_for(parts, row[f"{short}_tag"], row[f"{short}_period_end"], row[f"{short}_kind"])})
    return out


def main(stage: str) -> None:
    from research.lab import paths, results, working_copy
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    if stage == "draw":
        commit = working_copy.require_clean()
        read = days.reader()
        got = {"what": "ten values in each index drawn by the rule in by_hand.py, and what SEC's facts on disk and the lab's tables say of each; no verdict, and no return is read",
               "commit": commit, "salt": SALT, "drawn": [one for index in INDEXES for one in _drawn_with_the_files(index, read)]}
        results.write_new(own.RESULTS / "by_hand_draw.json", got)
        for one in got["drawn"]:
            table = one["universe_table"]
            print(f"{one['index']} {one['entry']} {one['month']} {one['key']} | as of {one['as_of']} | {one['filings']} | {one['tag'][:42]} | {one['kind']} to {one['period_end']} | "
                  f"lab day {one['public']} | figure {one['figure']:.0f} | cap {one['market_cap']:.0f} | value {one['value']!r} | shares {table['shares']:.0f} x close {table['close']} "
                  f"({table['share_count_source']}, {table['share_count_on']})")
            for fact in one["facts_on_disk"]:
                print(f"    {fact['piece']:28s} {fact['start']}..{fact['end']} val {fact['val']} {fact['form']} filed {fact['filed']} {fact['accn']}")
        return
    drawn = {(one["index"], one["entry"], one["month"], one["key"]): one for one in json.loads((own.RESULTS / "by_hand_draw.json").read_text(encoding="utf-8"))["drawn"]}
    with open(FOLLOWED, encoding="utf-8", newline="") as handle:
        followed = {(row["index"], row["entry"], row["month"], row["key"]): row for row in csv.DictReader(handle)}
    each = []
    for name, one in drawn.items():
        row = followed.get(name)
        problems = ["not followed"] if row is None else held(one, row)
        table = one["universe_table"]
        product = table["shares"] * table["close"]
        each.append({"index": name[0], "entry": name[1], "month": name[2], "key": name[3], "value": one["value"], "problems": problems,
                     "shares_times_close_over_the_market_cap": product / one["market_cap"]})
    got = {"what": "the twenty values followed by hand (by_hand_followed.csv) held to the draw; no return is read", "drawn": len(drawn), "followed": len(followed),
           "followed_and_not_drawn": sorted(" ".join(name) for name in set(followed) - set(drawn)), "with_a_problem": sum(bool(one["problems"]) for one in each), "each": each}
    results.write_new(own.RESULTS / "by_hand.json", got)
    print("drawn", got["drawn"], "| followed", got["followed"], "| with a problem", got["with_a_problem"])
    for one in each:
        if one["problems"] or abs(one["shares_times_close_over_the_market_cap"] - 1) > 1e-9:
            print("  ", one["index"], one["entry"], one["month"], one["key"], one["problems"], one["shares_times_close_over_the_market_cap"])


if __name__ == "__main__":
    import sys

    from research.lab import pull

    with pull.no_network():
        main(*sys.argv[1:])
