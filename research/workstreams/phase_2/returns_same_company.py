"""
OTHER KEYS OF ONE COMPANY, for part A of the returns (26 Dec 2026). The rules are Section 2 of returns_method.md, committed first: every ruling on a price is held
to every other key of the same company, whether or not the two share 20 days of bars. NOTHING IS CHANGED, no call is made and no return is computed.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.returns_same_company
"""
from __future__ import annotations

import csv
from collections import Counter
from datetime import date
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULT = HERE / "results" / "returns_same_company.json"
TABLES = HERE.parent / "phase-1"
APART = 0.005
# the tables that change or cut a price, and the column that holds the day
RULED = {"split_list_fixes.csv": "day", "spin_offs_in_no_list.csv": "day", "dividends_listed_twice.csv": "ex_day", "dividends_of_another_company.csv": "ex_day",
         "dividends_at_the_filed_amount.csv": "ex_day", "../phase_2/days_as_ruled.csv": "day"}


def groups(numbers: dict[str, set[str]], pairs: list[tuple[str, str]]) -> list[list[str]]:
    """The keys that are one company's: joined by a shared SEC number or by a pair given. Only groups of two or more."""
    home = {key: key for key in numbers}

    def top(key):
        while home[key] != key:
            key = home[key]
        return key

    by_number: dict[str, list[str]] = {}
    for key, owned in numbers.items():
        for number in owned:
            by_number.setdefault(number, []).append(key)
    links = [pair for names in by_number.values() for pair in zip(names, names[1:])] + [pair for pair in pairs if pair[0] in home and pair[1] in home]
    for one, two in links:
        home[top(one)] = top(two)
    found: dict[str, list[str]] = {}
    for key in home:
        found.setdefault(top(key), []).append(key)
    return sorted(sorted(names) for names in found.values() if len(names) > 1)


def acts(table: str, row: dict) -> bool:
    """Whether a row of a table changes a price or cuts a series."""
    if table == "split_list_fixes.csv" or table == "spin_offs_in_no_list.csv":
        return row["price_series"] != "as is"
    if table == "dividends_listed_twice.csv":
        return row["fix"] not in ("", "none")
    return True


def state(mine: dict | None, others: dict | None, same_row: bool) -> str:
    """What the other key does on the day of a ruling. mine, others: the rows of returns_carried for the day, or None where the key has none."""
    if others is None:
        return "no bars of its own across the day"
    if mine is not None and abs(others["carried"] / mine["carried"] - 1) > APART:
        return "HAS THE ROW AND CARRIES ANOTHER AMOUNT" if same_row else "LACKS THE ROW AND CARRIES ANOTHER AMOUNT"
    return "has the row" if same_row else "lacks the row and carries the same"


def read(name: str) -> list[dict]:
    with open(TABLES / name, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def main() -> None:
    from research.lab import engine_pin, paths, results
    from research.lab0 import guard
    from research.workstreams.phase_2 import returns_carried
    from research.workstreams.phase_2.market_caps_deals import table_rows
    from research.workstreams.phase_2.market_caps_returns_more import SAME_CLOSE, SHARED_DAYS, SHARED_SHARE

    guard.use_scratch(paths.scratch_db())
    numbers: dict[str, set[str]] = {}
    member: dict[str, list[date]] = {}
    for index in ("sp500", "sp400"):
        for row in table_rows(index):
            numbers.setdefault(row["ticker"], set())
            member.setdefault(row["ticker"], []).append(row["date"])
            if row["cik"]:
                numbers[row["ticker"]].add(row["cik"])
    for row in read("predecessors.csv"):
        if row["key"] in numbers and row["cik"]:
            numbers[row["key"]].add(row["cik"])
    frame = returns_carried.frame()

    # the same bars: keys that share a close as traded on the first Wednesday of two months or more are then held to each other in full
    marks: dict = {}
    for key, day, close in frame[["key", "day", "raw"]].itertuples(index=False):
        if day.day <= 7 and day.weekday() == 2:
            marks.setdefault((day, round(close, 2)), []).append(key)
    met = Counter(tuple(sorted(pair)) for names in marks.values() if len(names) > 1 for pair in combinations(names, 2))
    wanted = {key for pair, times in met.items() if times >= 2 for key in pair}
    closes = {key: dict(zip(part["day"], part["raw"])) for key, part in frame[frame["key"].isin(wanted)].groupby("key")}
    twins = []
    for pair, times in sorted(met.items()):
        if times >= 2:
            one, two = (closes[key] for key in pair)
            days = one.keys() & two.keys()
            if len(days) >= SHARED_DAYS and sum(abs(one[day] - two[day]) < SAME_CLOSE for day in days) >= SHARED_SHARE * len(days):
                twins.append(pair)
    pieces = [(row["key"], row["key"]) for row in read("price_pieces.csv")]
    found = groups(numbers, twins + pieces)
    of = {key: [other for other in names if other != key] for names in found for key in names}

    wide = frame[frame["key"].isin(of)]
    rows = {(row["key"], row["day"]): row for row in wide.to_dict("records")}
    ruled = {}
    for table, column in RULED.items():
        for row in read(table):
            if acts(table, row):
                ruled[(table, row["key"], date.fromisoformat(row[column]))] = row
    held = []
    for (table, key, day), row in sorted(ruled.items(), key=lambda one: (one[0][1], one[0][2])):
        for other in of.get(key, []):
            mine, others = rows.get((key, day)), rows.get((other, day))
            held.append({"table": table, "key": key, "day": day, "other_key": other, "state": state(mine, others, (table, other, day) in ruled),
                         "carried": mine and round(mine["carried"], 6), "the_other_carries": others and round(others["carried"], 6),
                         "the_other_a_member": [min(member[other]), max(member[other])]})
    # every day on which two keys of one company carry another amount, ruled or not
    apart = []
    for names in found:
        for one, two in combinations(names, 2):
            for day in sorted({day for key, day in rows if key == one} & {day for key, day in rows if key == two}):
                a, b = rows[one, day], rows[two, day]
                if a["before"] == b["before"] and abs(a["raw"] - b["raw"]) < SAME_CLOSE and abs(a["raw_before"] - b["raw_before"]) < SAME_CLOSE and abs(a["carried"] / b["carried"] - 1) > APART:
                    apart.append({"keys": [one, two], "day": day, "carried": [round(a["carried"], 6), round(b["carried"], 6)], "dividends_listed": [a["dividend"], b["dividend"]],
                                  "closes_as_traded": [a["raw_before"], a["raw"]], "members": {key: [min(member[key]), max(member[key])] for key in (one, two)}})
    out = {"what_it_is": __doc__, "run": engine_pin.stamp(), "groups": found, "rulings_that_act": len(ruled), "rulings_held_to_another_key": len(held),
           "by_state": dict(Counter(one["state"] for one in held)), "held": held, "days_apart": apart}
    print(len(found), "groups;", len(ruled), "rulings;", len(held), "held to another key", out["by_state"])
    for one in held:
        if one["state"].isupper() or "LACKS" in one["state"] or "ANOTHER" in one["state"]:
            print("  ", one["key"], one["day"], one["other_key"], one["state"], one["carried"], one["the_other_carries"])
    print("days apart", [(one["keys"], str(one["day"]), one["carried"], one["dividends_listed"]) for one in apart])
    print(results.write_new(RESULT, out, default=str).name)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
