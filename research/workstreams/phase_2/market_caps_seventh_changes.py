"""
WHAT THE SEVENTH BUILD OF THE UNIVERSE TABLE CHANGES, row by row, each row put down to one cause (ruling L1, 28 Dec 2026: "The seventh build may change these names
alone. ... Any other changed row stops the build."). The rule is this text, committed before the table is made. NO RETURN IS READ and no call is made.

  1 the rows        the sixth build and the seventh have the same rows (index, day and key)
  2 the columns     no column differs in any row but those of the market cap (market_caps_table_changes.CAP_COLUMNS). A number within 1e-12 of the other, as a share of it, is
                    the same
  3 the cause       the changed names' rows are made again three times: with the split list of before the returns were put right (BEFORE) and no ruled count, which must give the
                    sixth build's rows; with today's split list; and with the ruled counts too, which must give the seventh's. A row is put down to the LAST that changed it
  4 the names       a row put down to the returns is one of RETURNS_NAMES. A row put down to the ruled counts is a month of market_cap_count_rulings.csv, and every month of
                    that table is such a row
PASSES where all four hold. The rows that lose a market cap and those that gain one are named: the record of the tables' hashes (feature_tables_record.py) is held to them.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.market_caps_seventh_changes <sixth> <seventh>
where the two are the endings of the files: "" for the table in use, and build7 while the new one is not in use yet
"""
from __future__ import annotations

import dataclasses
import hashlib
import subprocess
import sys
import tempfile
from collections import Counter
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULT = HERE / "results" / "market_caps_seventh_changes.json"
INDEXES = ("sp500", "sp400")
BEFORE = "cbb3b65"                                                        # main before the returns were put right: its split list is the sixth build's
RETURNS_NAMES = ("CBSH", "TR", "MDC", "CHTR", "DWDP", "AIV")
BY_RETURNS, BY_COUNTS = "the returns: a split put right", "rulings J, O and L2: the count ruled for the month"
WINDOW_END = date(2024, 4, 30)


def _place(index: str, key: str, day) -> str:
    return f"{index} {key} {day}"


def judge(changed: list[dict], months: dict) -> dict:
    """The changed rows held to the rule. changed: [{"index", "as_of", "key", "put_down_to", "columns", "before", "after"}], the last two the market caps; months: {(index, key,
    as-of day): the ruling} for every month of the table of ruled counts."""
    from research.workstreams.phase_2.market_caps_table_changes import CAP_COLUMNS

    against, ruled, blanked, new = [], set(), [], []
    for row in changed:
        place = (row["index"], row["key"], row["as_of"])
        other = [name for name in row["columns"] if name not in CAP_COLUMNS]
        fits = (row["put_down_to"] == BY_RETURNS and row["key"] in RETURNS_NAMES) or (row["put_down_to"] == BY_COUNTS and place in months)
        if other or not fits:
            against.append(f"{_place(*place)}: {', '.join(other) or 'market cap columns'}, put down to {row['put_down_to'] or 'nothing'}")
        if row["put_down_to"] == BY_COUNTS:
            ruled.add(place)
        if (row["before"] is None) != (row["after"] is None):
            (blanked if row["after"] is None else new).append([row["index"], row["key"], str(row["as_of"])])
    left = sorted(_place(*place) for place in set(months) - ruled)
    return {"passes": not against and not left, "against_the_rule": against, "ruled_and_not_changed": left, "blanked": sorted(blanked), "new": sorted(new)}


def _summary(rows: list[dict]) -> dict:
    """{name: its months, how many in the test window, first and last, what changed, and the new share count over the old one}."""
    out: dict = {}
    for row in rows:
        one = out.setdefault(f"{row['index']} {row['key']}", {"put_down_to": set(), "months": 0, "in_the_test_window": 0, "first": row["as_of"], "last": row["as_of"], "what": Counter(), "shares_new_over_old": []})
        one["put_down_to"].add(row["put_down_to"])
        one["months"] += 1
        one["in_the_test_window"] += row["as_of"] <= WINDOW_END
        one["first"], one["last"] = min(one["first"], row["as_of"]), max(one["last"], row["as_of"])
        one["what"][row["what"]] += 1
        if row["shares_before"] and row["shares_after"]:
            one["shares_new_over_old"].append(row["shares_after"] / row["shares_before"])
    for one in out.values():
        ratios = one["shares_new_over_old"]
        one.update(put_down_to=sorted(map(str, one["put_down_to"])), what=dict(one["what"]), shares_new_over_old=[round(min(ratios), 5), round(max(ratios), 5)] if ratios else None)
    return out


def main() -> None:
    import pandas as pd

    from research.lab import engine_pin, market_cap, paths, prices, results, ruled_counts
    from research.workstreams.phase_2.market_caps_table_changes import ReadOnce, _rows, differs, kind, put_down

    if RESULT.exists():
        raise SystemExit(f"{RESULT.name} is there already")
    ends = [f"_{word}" if word else "" for word in sys.argv[1:3]]
    held, hashes = [{}, {}], [{}, {}]
    for at, end in enumerate(ends):
        for index in INDEXES:
            path = paths.must_exist(paths.panels("phase1", f"universe_{index}{end}.parquet"))
            hashes[at][index] = hashlib.sha256(path.read_bytes()).hexdigest()
            held[at].update({(index, *place): row for place, row in _rows(pd.read_parquet(path)).items()})
    old, new = held
    if set(old) != set(new):
        raise SystemExit(f"the two tables do not have the same rows: {len(set(old) ^ set(new))} on one side alone")
    columns = {place: found for place in old if (found := differs(old[place], new[place]))}
    keys = {place[2] for place in columns}
    months = {}
    for row in ruled_counts.read():
        months.update({(index, key, day): row["ruling"] for index, day, key in old if (index, key) == (row["index"], row["key"]) and row["first_as_of"] <= day <= row["last_as_of"]})

    with tempfile.TemporaryDirectory() as folder, ReadOnce() as build:
        fixes = Path(folder) / "split_list_fixes.csv"
        fixes.write_bytes(subprocess.run(["git", "show", f"{BEFORE}:research/workstreams/phase-1/split_list_fixes.csv"], capture_output=True, check=True, cwd=HERE).stdout)
        now, without = prices.default_files(), market_cap.RULINGS - {market_cap.COUNTS_RULED}
        states = []
        for files, holds in ((dataclasses.replace(now, fixes=fixes), without), (now, without), (now, market_cap.RULINGS)):
            tables, _ = build.frames(holds=holds, keys=keys, files=files)
            states.append({(index, *place): row for index, frame in tables.items() for place, row in _rows(frame).items()})

    rows = []
    for place in sorted(columns, key=lambda place: (place[0], place[2], place[1])):
        made = [state[place] for state in states]
        cause, touched = put_down(made, [BY_RETURNS, BY_COUNTS])
        if differs(made[0], old[place]) or differs(made[-1], new[place]):
            cause = None                                                  # the rows made again are not the tables' own: nothing accounts for it
        rows.append({"index": place[0], "as_of": place[1], "key": place[2], "columns": columns[place], "put_down_to": cause, "touched_by": touched, "what": kind(old[place], new[place]),
                     "before": old[place]["market_cap"], "after": new[place]["market_cap"], "shares_before": old[place]["shares"], "shares_after": new[place]["shares"], "why_none": new[place]["no_market_cap_why"]})
    got = judge(rows, months)
    stray = sorted(_place(place[0], place[2], place[1]) for place, row in states[0].items() if place not in columns and differs(row, states[-1][place]))
    out = {"what_it_is": __doc__, "run": engine_pin.stamp(), "rows": len(old), "changed": len(rows), "changed_in_the_test_window": sum(row["as_of"] <= WINDOW_END for row in rows), "hashes": {"before": hashes[0], "after": hashes[1]},
           **got, "passes": got["passes"] and not stray, "rows_that_should_have_changed_and_did_not": stray, "put_down_to": dict(Counter(str(row["put_down_to"]) for row in rows)),
           "columns_changed": dict(Counter(name for row in rows for name in row["columns"])), "by_name": _summary(rows), "every_changed_row": rows}
    for word in ("rows", "changed", "changed_in_the_test_window", "put_down_to", "columns_changed", "against_the_rule", "ruled_and_not_changed", "rows_that_should_have_changed_and_did_not", "new"):
        print(word, out[word] if not isinstance(out[word], list) else (len(out[word]), out[word][:4]))
    print("blanked", len(out["blanked"]), dict(Counter(f"{index} {key}" for index, key, _ in out["blanked"])))
    for name, one in out["by_name"].items():
        print("  ", name, one["put_down_to"], one["months"], one["in_the_test_window"], one["first"], one["last"], one["what"], one["shares_new_over_old"])
    print(results.write_new(RESULT, out, default=str).name, "PASSES" if out["passes"] else "DOES NOT PASS")


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        from research.lab import paths
        from research.lab0 import guard

        guard.use_scratch(paths.scratch_db())
        main()
