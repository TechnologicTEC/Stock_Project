"""
THE CONTROL TABLE MADE AGAIN, held row by row to the one of 12 Dec 2026 (ruling L3, 28 Dec 2026: "The old control table and its result are renamed and kept. Every changed row
of the new one has a named cause: a ruled day of the returns, UAA's closes, or a market cap changed since 12 Dec 2026. One without a cause stops the work."). The rule is this
text, committed before the table is made. NO RETURN IS READ, no IC is computed and no call is made.

THE TWO TABLES. The old is control_table_run1.parquet, held to the hash in control_table_run1.json; the new is the one in use, held to control_table.json. They must have the same
rows (index, month and key). Every column is compared but the commit. Two scores within 1e-9 are the same: a changed factor on earlier closes moves a ratio in its last digits. How
many rows moved by less than that and not by nothing is counted.

THE CAUSE OF A CHANGED ROW. Every name with a changed row is scored again, by the table's own function, for all its months, three times, each with one more thing put right:
  0  the price tables as they were: UAA's pieces of before 25 Dec 2026 (PIECES_AT), and the split list, the spin-offs in no list and the single days of before 26 Dec (BEFORE)
  1  and UAA's class A closes
  2  and the days ruled on the returns: the lab as it stands
A row has a cause only where step 0 gives the old table's row and step 2 the new one's, in every column. It is put down to the last step that changed it, and that step must be able to:
UAA'S CLOSES for the key UAA, A RULED DAY for a key with a day in returns_b_ruled.csv. Where the steps do not give the two rows back, one thing is left: the member month's market
cap in the universe table differs between the build in use on 12 Dec 2026 (the fifth) and today's, and nothing but the valuation moved: A MARKET CAP CHANGED. Anything
else has no cause, and the run does not pass.

BESIDE IT, no pass mark: the changed rows by name and by control; how many changed in no control (the engine's own valuation, valuation_engine, is kept in the table and is not one); how
many of the rows put down to a ruled day have another market cap too; and the member months whose momentum moved, beside the count made from the prices alone
(returns_b_holds_before_cc.json: 179 and 231, entries to May 2024).

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.returns_d_controls
"""
from __future__ import annotations

import dataclasses
import json
import subprocess
import tempfile
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULT = HERE / "results" / "returns_d_controls.json"
PHASE_1 = "research/workstreams/phase-1"
PIECES_AT, BEFORE = "fa5c10f", "cbb3b65"              # the last commit before UAA's pieces changed; main before the returns were put right
UAAS, RULED_DAY, MARKET_CAP = "UAA's closes", "a ruled day of the returns", "a market cap changed since 12 Dec 2026"
CONTROLS = ("valuation", "growth", "profitability", "momentum")
WORDS, SCORES = ("status", "sector_bucket"), (*CONTROLS, "valuation_engine")
SAME, WORKERS = 1e-9, 6


def _nothing(value) -> bool:
    return value is None or value != value


def moved(old: dict, new: dict) -> list[str]:
    """The columns in which two rows differ by more than rounding."""
    out = [name for name in WORDS if (None if _nothing(old[name]) else old[name]) != (None if _nothing(new[name]) else new[name])]
    for name in SCORES:
        gone = _nothing(old[name]), _nothing(new[name])
        if gone[0] != gone[1] or (not any(gone) and abs(old[name] - new[name]) >= SAME):
            out.append(name)
    return out


def cause(*, key: str, old: dict, new: dict, states: list[dict], ruled_keys: set, cap_changed: bool) -> str | None:
    """What a changed row is put down to, or None. states: the row by each of the three steps."""
    if not moved(states[0], old) and not moved(states[-1], new):
        step = [name for name, one, two in zip((UAAS, RULED_DAY), states, states[1:]) if moved(one, two)]
        able = {UAAS: key == "UAA", RULED_DAY: key in ruled_keys}
        return step[-1] if step and able[step[-1]] else None
    return MARKET_CAP if cap_changed and set(moved(old, new)) <= {"valuation", "valuation_engine"} else None


def scored_by_steps(job: tuple) -> list[dict]:
    """[{(month, key): row}] for some names of one index, one for each step: a job for a worker."""
    index, keys, folder = job
    from research.lab import controls, run_settings

    out = []
    for step in range(3):
        settings = run_settings.for_index(index)
        old = {} if step == 2 else {"fixes": Path(folder) / "split_list_fixes.csv", "no_list": Path(folder) / "spin_offs_in_no_list.csv", "days_ruled": None}
        settings.files = dataclasses.replace(settings.files, **old, **({"pieces": Path(folder) / "price_pieces.csv"} if step == 0 else {}))
        settings.members = {label: [key for key in some if key in keys] for label, some in settings.members.items()}
        rows = controls.score(settings.panel(settings.months_in(), source=settings.scoring_source()))
        out.append({(row["month"], row["key"]): row for row in rows.to_dict("records")})
    return out


def _offline() -> None:
    from research.workstreams.phase_2 import market_caps_returns

    market_caps_returns._offline()


def main() -> None:
    import pandas as pd

    from research.lab import controls, engine_pin, paths, results
    from research.workstreams.phase_2.market_caps_table_changes import is_same
    from research.workstreams.phase_2.returns_events import rows_of

    if RESULT.exists():
        raise SystemExit(f"{RESULT.name} is there already")
    before = json.loads(controls.RESULT.with_name("control_table_run1.json").read_text(encoding="utf-8"))["table"]
    after = json.loads(controls.RESULT.read_text(encoding="utf-8"))["table"]
    tables = [controls.read(path, sha256=named["sha256"]) for path, named in ((controls.table_path().with_name("control_table_run1.parquet"), before), (controls.table_path(), after))]
    old, new = ({(row["universe"], row["month"], row["key"]): row for row in table.to_dict("records")} for table in tables)
    if set(old) != set(new) or len(old) != len(tables[0]) or len(new) != len(tables[1]):
        raise SystemExit(f"the two tables do not have the same rows: {len(set(old) ^ set(new))} on one side alone")
    changed = {place: columns for place in old if (columns := moved(old[place], new[place]))}
    rounding = sum(place not in changed and any(not _nothing(old[place][name]) and old[place][name] != new[place][name] for name in SCORES) for place in old)
    ruled_keys = {row["key"] for row in rows_of(HERE / "returns_b_ruled.csv")}

    caps: dict = {}
    for index in ("sp500", "sp400"):
        fifth, now = (pd.read_parquet(paths.panels("phase1", f"universe_{index}{end}.parquet"), columns=["month", "ticker", "market_cap"]).set_index(["month", "ticker"])["market_cap"].to_dict() for end in ("_build5", ""))
        caps |= {(index, *place): not is_same(fifth[place], now[place]) for place in now}

    with tempfile.TemporaryDirectory() as folder:
        for name, at in (("price_pieces.csv", PIECES_AT), ("split_list_fixes.csv", BEFORE), ("spin_offs_in_no_list.csv", BEFORE)):
            (Path(folder) / name).write_bytes(subprocess.run(["git", "show", f"{at}:{PHASE_1}/{name}"], capture_output=True, check=True, cwd=HERE).stdout)
        jobs = []
        for index in ("sp500", "sp400"):
            keys = sorted({place[2] for place in changed if place[0] == index})
            jobs += [(index, set(keys[at::3]), folder) for at in range(3) if keys[at::3]]
        states: list[dict] = [{}, {}, {}]
        with ProcessPoolExecutor(WORKERS, initializer=_offline) as pool:
            for (index, _, _), some in zip(jobs, pool.map(scored_by_steps, jobs)):
                for whole, part in zip(states, some):
                    whole.update({(index, *place): row for place, row in part.items()})

    rows = []
    for place in sorted(changed):
        made = [state[place] for state in states]
        rows.append({"index": place[0], "month": place[1], "key": place[2], "columns": changed[place], "market_cap_changed": caps[place],
                     "cause": cause(key=place[2], old=old[place], new=new[place], states=made, ruled_keys=ruled_keys, cap_changed=caps[place]),
                     "before": {name: old[place][name] for name in changed[place]}, "after": {name: new[place][name] for name in changed[place]}})
    without = [row for row in rows if row["cause"] is None]
    not_given_back = sum(1 for state, table in ((states[0], old), (states[2], new)) for place, row in state.items() if moved(row, table[place]))
    by_name: dict = {}
    for row in rows:
        one = by_name.setdefault(f"{row['index']} {row['key']}", {"rows": 0, "causes": set(), **{name: 0 for name in SCORES}})
        one["rows"] += 1
        one["causes"].add(str(row["cause"]))
        for name in SCORES:
            one[name] += name in row["columns"]
    for one in by_name.values():
        one["causes"] = sorted(one["causes"])
    by_index = {index: {"rows": sum(place[0] == index for place in old), "changed": sum(row["index"] == index for row in rows), "changed_in_a_control": sum(row["index"] == index and bool(set(row["columns"]) & set(CONTROLS)) for row in rows),
                        **{name: sum(row["index"] == index and name in row["columns"] for row in rows) for name in (*SCORES, *WORDS)}} for index in ("sp500", "sp400")}
    beside = json.loads((HERE / "results" / "returns_b_holds_before_cc.json").read_text(encoding="utf-8"))
    good = not without and not not_given_back
    out = {"what_it_is": __doc__, "run": engine_pin.stamp(), "passes": good, "tables": {"before": before, "after": after}, "indexes": by_index, "moved_by_rounding_alone": rounding,
           "causes": dict(Counter(str(row["cause"]) for row in rows)), "put_down_to_a_ruled_day_and_another_market_cap_too": sum(row["cause"] == RULED_DAY and row["market_cap_changed"] for row in rows),
           "rows_the_steps_do_not_give_back": not_given_back, "without_a_cause": without, "momentum_from_the_prices_alone": {index: beside[index]["momentum_member_months"]["holds"] for index in ("sp500", "sp400")},
           "by_name": by_name, "every_changed_row": rows}
    for word in ("indexes", "moved_by_rounding_alone", "causes", "put_down_to_a_ruled_day_and_another_market_cap_too", "rows_the_steps_do_not_give_back", "momentum_from_the_prices_alone"):
        print(word, out[word])
    print("without a cause", len(without), [(row["index"], row["month"], row["key"], row["columns"]) for row in without[:6]])
    print(results.write_new(RESULT, out, default=str).name, "PASSES" if good else "DOES NOT PASS", len(by_name), "names")


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        from research.lab import paths
        from research.lab0 import guard

        guard.use_scratch(paths.scratch_db())
        main()
