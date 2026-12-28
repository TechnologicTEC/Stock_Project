"""
EVERY KEY AND DAY AGAIN, AFTER RULINGS FF, CC AND GG (the owner, 27 Dec 2026: "only the days these rulings name may differ, in the returns, in momentum and in the share
counts"). The lab saved as `cc` (returns_b_every_key save cc) is held to `after`, the lab as part B left it.

NAMED (named):
  ruling FF        Aimco, 21 Feb 2019: momentum and the share count, and NOT the returns
  CC and GG        each event of returns_cc_decided.csv that went in: a company handed out, so the returns and momentum, and NOT the share count
WRONG: a day changed that none names, one named and not changed, or one changed in another figure than its ruling changes. And each named day's three figures now are held to
the second reading (returns_second_reading.wrong_days). A difference under one part in a billion is rounding; how many there are, and how large, is said.

No call is made. Each figure is a level on two days that follow each other.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.returns_cc_compare
"""
from __future__ import annotations

from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULT = HERE / "results" / "returns_cc_compare.json"
FIGURES, SAME = ("returns", "momentum", "count"), 1e-9


def named() -> dict[tuple[str, date], set[str]]:
    from research.workstreams.phase_2.returns_events import rows_of
    from research.workstreams.phase_2.returns_second_reading import CANCELLED

    out = {at: {"momentum", "count"} for at in CANCELLED}
    return out | {(row["key"], date.fromisoformat(row["day"])): {"returns", "momentum"} for row in rows_of(HERE / "returns_cc_decided.csv") if row["goes_in"] == "yes"}


def figures_changed(one: dict) -> set[str]:
    return {name for name in FIGURES if not abs(one[f"{name}_after"] / one[f"{name}_before"] - 1) <= SAME}         # a figure missing on one side is a change too


def wrong(changes: list[dict], names: dict) -> list[str]:
    out, seen = [], set()
    for one in changes:
        at, did = (one["key"], one["day"]), figures_changed(one)
        seen.add(at)
        if at not in names:
            out.append(f"{at[0]} {at[1]}: changed in {', '.join(sorted(did))}, and no ruling of this session names it")
        elif did != names[at]:
            out.append(f"{at[0]} {at[1]}: changed in {', '.join(sorted(did))}, where its ruling changes {', '.join(sorted(names[at]))}")
    return out + [f"{key} {day}: named by a ruling, and nothing changed" for key, day in sorted(set(names) - seen)]


def main() -> None:
    import pandas as pd

    from research.lab import engine_pin, paths, results
    from research.workstreams.phase_2 import returns_second_reading as reading
    from research.workstreams.phase_2.returns_b_every_key import changed

    before, after = (pd.read_parquet(paths.scratch_db().parent / f"returns_part_b_{name}.parquet") for name in ("after", "cc"))
    names, changes = named(), changed(before, after)
    other = {at: one for at, one in reading.second().items() if at in names}
    lab = {(row["key"], row["day"]): {name: row[name] for name in FIGURES} for row in after[after["key"].isin({key for key, _ in names})].to_dict("records") if (row["key"], row["day"]) in names}
    both = before.merge(after, on=["key", "day"], suffixes=("_before", "_after"))
    tiny = {}
    for name in FIGURES:
        off = (both[f"{name}_after"] / both[f"{name}_before"] - 1).abs()
        small = off[(off > 0) & (off <= SAME)]
        tiny[name] = {"key_days": int(len(small)), "largest": float(small.max()) if len(small) else 0.0, "keys": sorted(set(both.loc[small.index, "key"]))}
    out = {"what_it_is": __doc__, "run": engine_pin.stamp(), "key_days": [len(before), len(after)], "keys": [int(before["key"].nunique()), int(after["key"].nunique())], "changed": len(changes),
           "changed_in": {name: sum(name in figures_changed(one) for one in changes) for name in FIGURES}, "named": {f"{key} {day}": sorted(what) for (key, day), what in sorted(names.items())},
           "wrong": wrong(changes, names), "not_as_the_second_reading": reading.wrong_days(lab, other), "without_a_second_reading": sorted(map(str, set(names) - set(other))), "rounding": tiny, "each": changes}
    for word in ("key_days", "keys", "changed", "changed_in", "wrong", "not_as_the_second_reading", "without_a_second_reading", "rounding"):
        print(word, out[word])
    for one in changes:
        print(one["key"], one["day"], {name: (round(one[f"{name}_before"], 5), round(one[f"{name}_after"], 5)) for name in FIGURES})
    holds = not (out["wrong"] or out["not_as_the_second_reading"] or out["without_a_second_reading"]) and len(before) == len(after)
    print(results.write_new(RESULT, out, default=str).name, "HOLDS" if holds else "DOES NOT HOLD")


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        from research.lab import paths
        from research.lab0 import guard

        guard.use_scratch(paths.scratch_db())
        main()
