"""
EVERY KEY AND DAY AFTER main CAME IN, HELD TO PART B'S LAST SAVE (28 Dec 2026). The lab saved as `merged` (returns_b_every_key save merged), at the merge of main with the
lab's own copy of the stock lists and the moved engine pin, beside `cc`, the lab as rulings EE to HH left it.

THE RULE, written before the comparison is run: NOTHING MAY DIFFER. The same keys, the same days of each, and in each of the three figures (the day in the returns, the day in
momentum's closes, what the day does to a share count) the very same number, with no allowance for rounding: the same code on the same files gives the same bytes. A figure
missing on both sides is the same. Anything else is written out and the work stops there.

No call is made. Each figure is a level on two days that follow each other.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.returns_d_same
"""
from __future__ import annotations

from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULT = HERE / "results" / "returns_d_same.json"
FIGURES = ("returns", "momentum", "count")


def same(before, after) -> dict:
    """{"on_one_side_alone", "differ": {figure: how many}, "first": the first few}. Two frames with key, day and the three figures."""
    both = before.merge(after, on=["key", "day"], how="outer", suffixes=("_before", "_after"), indicator="side")
    alone = both[both["side"] != "both"]
    differ, first = {}, []
    for name in FIGURES:
        old, new = both[f"{name}_before"], both[f"{name}_after"]
        off = (both["side"] == "both") & (old != new) & ~(old.isna() & new.isna())
        differ[name] = int(off.sum())
        first += [{"key": row["key"], "day": row["day"], "figure": name, "before": row[f"{name}_before"], "after": row[f"{name}_after"]} for row in both[off].head(5).to_dict("records")]
    return {"on_one_side_alone": int(len(alone)), "differ": differ, "first": first + alone.head(5)[["key", "day", "side"]].to_dict("records")}


def holds(got: dict) -> bool:
    return not got["on_one_side_alone"] and not any(got["differ"].values())


def main() -> None:
    import pandas as pd

    from research.lab import engine_pin, paths, results

    before, after = (pd.read_parquet(paths.scratch_db().parent / f"returns_part_b_{name}.parquet") for name in ("cc", "merged"))
    got = same(before, after)
    good = holds(got) and len(before) == len(after) and len(before) > 0
    out = {"what_it_is": __doc__, "run": engine_pin.stamp(), "key_days": [len(before), len(after)], "keys": [int(before["key"].nunique()), int(after["key"].nunique())], **got, "passes": good}
    print({word: out[word] for word in ("key_days", "keys", "on_one_side_alone", "differ", "first")})
    print(results.write_new(RESULT, out, default=str).name, "HOLDS" if good else "DOES NOT HOLD")


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        from research.lab import paths
        from research.lab0 import guard

        guard.use_scratch(paths.scratch_db())
        main()
