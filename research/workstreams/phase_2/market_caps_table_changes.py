"""
WHAT THE SIXTH BUILD OF THE UNIVERSE TABLE CHANGES, row by row, each row put down to one ruling (the owner, 25 Dec 2026: "show that no column changes but those
of the market cap, with every changed row put down to one ruling"; and ruling B: Under Armour's 8 as-of days may move `close` and `adv_dollar` too, shown
apart). The rule is this text, committed before the table is made. NO RETURN IS READ BUT UNDER ARMOUR'S 32 HOLDS, and no call is made.

  1 the columns     the fifth build and the sixth have the same rows (day and key), and no column differs in any row but CAP_COLUMNS. ON UAA'S 8 AS-OF DAYS from 29
                    Apr to 30 Nov 2016 ARMOUR_COLUMNS may differ too, and on 30 Dec 2016 its adv_dollar (ruling E, 25 Dec 2026), and nowhere else. A number within
                    1e-12 of the other, as a share of it, is the same
  2 the rulings     the changed names' rows are made again with the rulings added one at a time, in the order of STEPS. With none they must be the fifth
                    build's rows, and with all the sixth's. A row is put down to THE LAST ruling that changed it, the one that gives what now stands; every
                    ruling that touched it on the way is named beside it. A row nothing accounts for fails
  3 by itself       each ruling put alone to the fifth build: how many months it changes, blanks or gives a figure. These overlap, and do not add up
  4 the returns     UAA's 32 member holds that differed (market_caps_returns.json), read again through the lab's door: each must be the right return there,
                    within 0.0001 points, and the 12 that hold 8 Apr 2016 must still have none
PASSES where 1, 2 and 4 all hold. Issue 12 (Johnson Controls) is a ruling on what a feature is handed and not on this table: it is counted apart.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.market_caps_table_changes <fifth> <sixth> [as=<name>]
where the two are the endings of the files: "" for the table in use, and build6 while the new one is not in use yet. as= gives a second result a name of its own
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
PHASE_1 = HERE.parent / "phase-1"
RESULT = HERE / "results" / "market_caps_table_changes.json"
INDEXES = ("sp500", "sp400")
BEFORE = "fa5c10f"                                                        # the last commit before any ruling was carried out: its two lists are the old ones
CAP_COLUMNS = ("market_cap", "market_cap_unchecked", "shares", "share_count_source", "share_count_how", "share_count_on", "share_count_age_days", "no_market_cap_why")
ARMOUR_COLUMNS = ("close", "adv_dollar")
ARMOUR, ARMOUR_DAYS = "UAA", (date(2016, 4, 29), date(2016, 11, 30))
RULING_E = (date(2016, 12, 30), "adv_dollar")                             # an average over 21 days, which still reaches back over class A's bars to 6 Dec
WINDOW_END = date(2024, 4, 30)
ARMOURS, CARNIVALS = "ruling 2: Under Armour's class A closes", "ruling 3: Carnival by the average to 7 May 2026"
BLANK, ANOTHER, NOW_THERE, SAME = "no market cap now", "another market cap", "a market cap where there was none", "the same market cap: another column moved"
WORKERS = 4


def steps() -> list[str]:
    from research.lab import market_cap, share_counts

    return [ARMOURS, share_counts.AHEAD, share_counts.TRANSITION, share_counts.AMENDED, CARNIVALS, market_cap.WAITING, market_cap.DEAL]


def is_same(one, two) -> bool:
    nothing = [value is None or value != value for value in (one, two)]
    if any(nothing):
        return all(nothing)
    if isinstance(one, (int, float)) and isinstance(two, (int, float)) and not isinstance(one, bool):
        return abs(one - two) <= 1e-12 * max(abs(one), abs(two))
    return one == two


def differs(one: dict, two: dict) -> list[str]:
    """The columns in which two rows differ."""
    return [name for name in one if not is_same(one[name], two[name])]


def not_allowed(row: dict, columns: list[str]) -> list[str]:
    """The changed columns no ruling lets change in this row."""
    armours = row["ticker"] == ARMOUR and ARMOUR_DAYS[0] <= row["date"] <= ARMOUR_DAYS[1]
    ruling_e = (row["ticker"], row["date"]) == (ARMOUR, RULING_E[0])
    return [name for name in columns if name not in CAP_COLUMNS and not (armours and name in ARMOUR_COLUMNS) and not (ruling_e and name == RULING_E[1])]


def put_down(states: list[dict], names: list[str]) -> tuple[str | None, list[str]]:
    """(the last ruling that changed the row, every one that touched it). states: the row with none of the rulings, then with one more each time."""
    touched = [name for name, before, after in zip(names, states, states[1:]) if differs(before, after)]
    return (touched[-1] if touched else None), touched


def kind(before: dict, after: dict) -> str:
    had, has = (row["market_cap"] is not None and row["market_cap"] == row["market_cap"] for row in (before, after))
    return SAME if (not had and not has) or (had and has and is_same(before["market_cap"], after["market_cap"])) else BLANK if had and not has else NOW_THERE if has and not had else ANOTHER


def _rows(frame) -> dict[tuple, dict]:
    return {(row["date"], row["ticker"]): {name: (None if value != value else value) for name, value in row.items()} for row in frame.to_dict("records")}


def in_groups(keys, size: int = 30) -> list[tuple]:
    """The keys in groups small enough that a worker never holds many companies' files at once."""
    keys = sorted(keys)
    return [tuple(keys[at:at + size]) for at in range(0, len(keys), size)]


class ReadOnce:
    """The build's function, with each file and each name's bars and splits read once for a group of keys however many times the rows are made."""

    def __init__(self):
        sys.path.insert(0, str(PHASE_1))
        import build_universe

        self.build = build_universe
        self.kept = [(build_universe.prices, "own_bars"), (build_universe.prices, "share_splits"), (build_universe.cover, "facts_file"), (build_universe.deals, "on_disk"),
                     (build_universe.edgar_raw, "read_json")]

    def __enter__(self):
        self.was = [getattr(module, name) for module, name in self.kept]
        for (module, name), function in zip(self.kept, self.was):
            setattr(module, name, lru_cache(maxsize=None)(function))
        return self.build

    def __exit__(self, *_):
        for (module, name), function in zip(self.kept, self.was):
            setattr(module, name, function)


def made_with(job: tuple) -> list[dict]:
    """[{(index, day, key): row}] for a group of keys, one for each set of rulings: a job for a worker."""
    keys, sets, folder = job
    import dataclasses

    from research.lab import market_cap, prices

    out = []
    with ReadOnce() as build:
        for holds in sets:
            files = prices.default_files() if ARMOURS in holds else dataclasses.replace(prices.default_files(), pieces=Path(folder) / "price_pieces.csv")
            classes = None if CARNIVALS in holds else Path(folder) / "share_class_rulings.csv"
            tables, _ = build.frames(holds=market_cap.RULINGS & set(holds), keys=set(keys), files=files, class_rulings=classes)
            out.append({(index, *place): row for index, frame in tables.items() for place, row in _rows(frame).items()})
    return out


def _offline() -> None:
    from research.workstreams.phase_2 import market_caps_returns

    market_caps_returns._offline()


def armours_holds() -> dict:
    """UAA's holds of market_caps_returns.json, read again through the lab's door."""
    from research.lab import returns, run_settings

    kept = json.loads((HERE / "results" / "market_caps_returns.json").read_text(encoding="utf-8"))["1_under_armour"]["holds"]
    settings = {index: run_settings.for_index(index) for index in sorted({one["index"] for one in kept})}
    wrong, checked = [], Counter()
    for one in kept:
        own = settings[one["index"]]
        got = returns.forward_return(own.load_name(ARMOUR), date.fromisoformat(one["entry"]), one["hold"], own.days, universe=one["index"], purpose="existing_score")["return_pct"]
        right = one["right_pct"]
        checked["no return, as ruled" if right is None else "the right return"] += 1
        if (got is None) != (right is None) or (got is not None and abs(got - right) > 1e-4):
            wrong.append({**one, "now_pct": got})
    return {"holds": dict(checked), "not_right": wrong}


def main() -> None:
    import pandas as pd

    from research.lab import engine_pin, paths, results
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    from research.workstreams.phase_2.market_caps_deals import result_path

    result = result_path(sys.argv[3:], RESULT)
    if result.exists():
        raise SystemExit(f"{result.name} is there already: a second run takes a name of its own (as=<name>)")
    old_end, new_end = ((f"_{word}" if word else "") for word in sys.argv[1:3])
    names, changed, columns_bad, by_index = steps(), {}, [], {}
    for index in INDEXES:
        old, new = (_rows(pd.read_parquet(paths.must_exist(paths.panels("phase1", f"universe_{index}{end}.parquet")))) for end in (old_end, new_end))
        if set(old) != set(new):
            raise SystemExit(f"{index}: the two tables do not have the same rows")
        for place, before in old.items():
            columns = differs(before, new[place])
            if columns:
                changed[(index, *place)] = {"before": before, "after": new[place], "columns": columns}
                if not_allowed(before, columns):
                    columns_bad.append(f"{index} {place[0]} {place[1]}: {', '.join(not_allowed(before, columns))}")
        by_index[index] = {"rows": len(old), "changed": sum(1 for place in changed if place[0] == index)}

    keys = tuple(sorted({place[2] for place in changed}))
    with tempfile.TemporaryDirectory() as folder:
        for name in ("price_pieces.csv", "share_class_rulings.csv"):
            shown = subprocess.run(["git", "show", f"{BEFORE}:research/workstreams/phase-1/{name}"], capture_output=True, check=True, cwd=HERE).stdout
            (Path(folder) / name).write_bytes(shown)
        sets = [tuple(names[:n]) for n in range(len(names) + 1)] + [(name,) for name in names[1:]]
        made: list[dict] = [{} for _ in sets]
        with ProcessPoolExecutor(WORKERS, initializer=_offline) as pool:
            for group in pool.map(made_with, [(some, sets, folder) for some in in_groups(keys)]):
                for whole, part in zip(made, group):
                    whole.update(part)
    states, alone = made[:len(names) + 1], dict(zip(names, [made[1], *made[len(names) + 1:]]))

    not_accounted, listed, by_ruling, armour = [], [], {name: Counter() for name in names}, []
    for place, one in sorted(changed.items(), key=lambda item: (item[0][0], item[0][2], item[0][1])):
        rows = [state[place] for state in states]
        last, touched = put_down(rows, names)
        if last is None or differs(rows[0], one["before"]) or differs(rows[-1], one["after"]):
            not_accounted.append(f"{place[0]} {place[1]} {place[2]}")
            continue
        what = kind(one["before"], one["after"])
        inside = place[1] <= WINDOW_END
        by_ruling[last][what] += 1
        by_ruling[last][f"{what}, in the test window"] += inside
        listed.append({"index": place[0], "as_of": place[1], "key": place[2], "put_down_to": last, "touched_by": touched, "what": what, "before": one["before"]["market_cap"],
                       "after": one["after"]["market_cap"], "why_none": one["after"]["no_market_cap_why"]})
        if place[2] == ARMOUR:
            armour.append({"as_of": place[1], **{f"{name}_{word}": one[side][name] for name in (*ARMOUR_COLUMNS, "market_cap") for word, side in (("before", "before"), ("after", "after"))}})
    stray = [place for place, row in states[0].items() if place not in changed and differs(row, states[-1][place])]
    by_itself = {name: dict(Counter(kind(states[0][place], row) for place, row in rows.items() if differs(states[0][place], row))) for name, rows in alone.items()}
    holds = armours_holds()
    good = not columns_bad and not not_accounted and not stray and not holds["not_right"]
    out = {"what_it_is": __doc__, "run": engine_pin.stamp(), "passes": good, "indexes": by_index, "columns_changed": dict(Counter(name for one in changed.values() for name in one["columns"])),
           "columns_no_ruling_lets_change": columns_bad, "rows_no_ruling_accounts_for": not_accounted, "rows_changed_on_the_way_and_the_same_at_the_end": len(stray),
           "put_down_to": {name: dict(counted) for name, counted in by_ruling.items()}, "each_ruling_by_itself": by_itself,
           "rows_touched_by_more_than_one": sum(1 for one in listed if len(one["touched_by"]) > 1), "under_armour_shown_apart": armour, "under_armours_holds": holds, "every_changed_row": listed}
    guard.assert_scratch(paths.scratch_db())
    print(results.write_new(result, out, default=str).name, "PASSES" if good else "DOES NOT PASS")
    print(json.dumps({word: out[word] for word in ("indexes", "columns_changed", "put_down_to", "each_ruling_by_itself", "rows_touched_by_more_than_one", "rows_changed_on_the_way_and_the_same_at_the_end")}))
    print("bad columns", columns_bad[:3], "| not accounted", not_accounted[:3], len(not_accounted), "| holds", holds["holds"], len(holds["not_right"]))


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
