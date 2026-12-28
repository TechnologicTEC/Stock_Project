"""The two baselines of baseline_returns_rerun.py held to their rules. WRITTEN AND COMMITTED BEFORE EITHER FILE EXISTS; the rules are not changed after they do.

RULE 1, THE RULED PRICE ROWS TAKEN OUT. Against the latest baseline, results/stock_lists_fixes_to_12_dec_baseline_effect.json, every value is equal, exactly, but for THREE FIELDS that name the
run and the pin. Each must differ, and must hold what is written here:
  run/repo_commit           the commit it was run at: the one its run log names
  run/pinned_engine_tree    975364f5... before, 403f7325... now (the pin moved on 28 Dec 2026)
  run/on_pinned_engine      false before, true now
A path in one file only is a difference. The run must have ended with exit code 0. If anything else differs the work stops there.

RULE 2, WITH THEM IN. Only months whose hold or look-back crosses a ruled day of a member have moved. Month by month, in every table both runs have, for the composite and each factor: where a
month's IC is not the very same number in the two runs, that month must have a true member of that index with a ruled day that the momentum of its as-of day can look back over (the engine's own
look-back in calendar days) or that lies inside its hold of 21 trading days (after the entry day, on or before the last). A moved month without one stops the work. The run must have ended
with exit code 0.
SHOWN, with no pass mark: how far each figure of each table moves, mean IC and t, and how many months moved.

    (from this working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.baseline_returns_compare
"""
from __future__ import annotations

import json
import sys
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
NAME = "fixes_to_12_dec_baseline_effect"
OUT = HERE / "results" / "returns_baseline_compare.json"
MUST_DIFFER = {"run/pinned_engine_tree": ["975364f597707249bfc24e90b3e765cb16a8a561", "403f7325f99b6344da2c9d42b1da165e32e178b1"], "run/on_pinned_engine": [False, True]}
HOLD = 21


def _part3():
    sys.path.insert(0, str(HERE.parent / "phase-1" / "audit2"))
    import part3_compare

    return part3_compare


def judge(old: dict, new: dict, log: dict) -> dict:
    """The two files held to rule 1."""
    got = _part3().compare(old, new)
    differ = {item["path"]: [item["first"], item["second"]] for item in got["differing"]}
    against: dict = {path: values for path, values in differ.items() if values != MUST_DIFFER.get(path)}
    against.update({path: "it was to differ, and does not" for path in MUST_DIFFER if path not in differ})
    commit = [[item["first"], item["second"]] for item in got["stamp"] if not item["equal"]]
    if len(commit) != 1 or commit[0][1] != log["commit"]:
        against["run/repo_commit"] = commit or "it was to differ, and does not"
    if log["exit_code"] != 0:
        against["the run's exit code"] = log["exit_code"]
    return {"leaves": got["leaves"], "equal": got["equal"], "commit": commit, "differ_as_the_rule_says": {path: values for path, values in differ.items() if path not in against},
            "differ_against_the_rule": against, "the_rule_passes": not against}


def months_moved(one: dict, two: dict) -> list[tuple[str, list[str]]]:
    """[(as-of day, the factors whose IC is not the same number)] of one table in two runs: {factor: {as-of day: IC}}."""
    moved: dict = {}
    for factor in sorted(set(one) | set(two)):
        first, second = one.get(factor, {}), two.get(factor, {})
        for day in set(first) | set(second):
            if first.get(day) != second.get(day):
                moved.setdefault(day, []).append(factor)
    return sorted(moved.items())


def without_a_ruled_day(months: list[str], rows: dict, ruled: dict, *, look_back_days: int, last_day_of) -> list[str]:
    """The months with no member whose hold or look-back crosses a ruled day. rows: {as-of day: [(key, entry day)]}; ruled: {key: [day]}; last_day_of(entry): the hold's last day."""
    def crosses(as_of: date, key: str, entry: date) -> bool:
        return any(day <= as_of < day + timedelta(days=look_back_days) or entry < day <= last_day_of(entry) for day in ruled.get(key, ()))

    return [month for month in months if not any(crosses(date.fromisoformat(month), key, entry) for key, entry in rows.get(month, ()))]


def main() -> int:
    import pandas as pd

    from engine import screener
    from research.lab import paths, results, run_settings
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())

    def read(name: str) -> dict:
        return json.loads((HERE / "results" / name).read_text(encoding="utf-8"))

    latest, without, log = read(f"stock_lists_{NAME}.json"), read(f"returns_without_{NAME}.json"), read(f"returns_without_runlog_{NAME}.json")
    first = judge(latest, without, log)
    out: dict = {"rules": __doc__, "rule_1": first}
    print(f"rule 1: {first['leaves']} values, {first['equal']} equal | the commit {first['commit']} | differ as the rule says {first['differ_as_the_rule_says']} | against it {list(first['differ_against_the_rule'].items())[:5] or 'none'} | "
          f"{'PASSES' if first['the_rule_passes'] else 'DOES NOT PASS'}")
    if first["the_rule_passes"]:
        withs, log = read(f"returns_with_{NAME}.json"), read(f"returns_with_runlog_{NAME}.json")
        months = {which: read(f"returns_{which}_monthly.json")["monthly_ic"] for which in ("without", "with")}
        ruled: dict = {}
        for one in read("returns_b_every_key_cc.json")["each"]:
            ruled.setdefault(one["key"], []).append(date.fromisoformat(one["day"]))
        second: dict = {"ran_at_commit": log["commit"], "exit_code": log["exit_code"], "printed": log["printed"][:3], "tables": {}, "moved_and_no_ruled_day": []}
        for index in ("sp500", "sp400"):
            days = run_settings.for_index(index).days
            place = {day: at for at, day in enumerate(days)}
            panel = pd.read_parquet(paths.must_exist(paths.panels("phase0", f"panel_M_{index}.parquet")), columns=["date", "entry", "key", "in_D"])
            rows: dict = {}
            for row in panel[panel["in_D"]].itertuples():
                rows.setdefault(str(row.date)[:10], []).append((row.key, date.fromisoformat(str(row.entry)[:10])))
            for label in months["without"][index]:
                moved = months_moved(months["without"][index][label], months["with"][index][label])
                left = without_a_ruled_day([day for day, _ in moved], rows, ruled, look_back_days=screener.MOMENTUM_LOOKBACK_DAYS, last_day_of=lambda entry: days[min(place[entry] + HOLD, len(days) - 1)] if entry in place else entry)
                second["moved_and_no_ruled_day"] += [[index, label, day] for day in left]
                before, after = without["tables"][index][label], withs["tables"][index][label]
                second["tables"][f"{index} {label}"] = {"months_moved": {factor: sum(factor in some for _, some in moved) for factor in before if factor != "name_dates"}, "months_moved_in_all": len(moved),
                                                        "name_dates": [before["name_dates"], after["name_dates"]],
                                                        "figures": {factor: {"mean_ic": [before[factor]["mean_ic"], after[factor]["mean_ic"]], "t": [before[factor]["t"], after[factor]["t"]], "months": after[factor]["months"],
                                                                             "bar": after[factor]["t_bar"]} for factor in before if factor != "name_dates"}}
        second["rows_changed"] = {index: {name: value for name, value in withs["rows_changed"][index].items()} for index in withs["rows_changed"]}
        second["the_rule_passes"] = not second["moved_and_no_ruled_day"] and log["exit_code"] == 0
        out["rule_2"] = second
        for name, one in second["tables"].items():
            print("  ", name, "months moved", one["months_moved_in_all"], {factor: (*some["mean_ic"], *some["t"]) for factor, some in one["figures"].items() if some["mean_ic"][0] != some["mean_ic"][1] or some["t"][0] != some["t"][1]})
        print("rule 2: moved with no ruled day", second["moved_and_no_ruled_day"][:5], "PASSES" if second["the_rule_passes"] else "DOES NOT PASS")
    out["passes"] = first["the_rule_passes"] and out.get("rule_2", {}).get("the_rule_passes", False)
    print(results.write_new(OUT, out, default=str).name, "PASSES" if out["passes"] else "DOES NOT PASS")
    return 0


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        raise SystemExit(main())
