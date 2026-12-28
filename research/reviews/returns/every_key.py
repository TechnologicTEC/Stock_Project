"""
THE REVIEW OF THE RETURNS FIXES, STEP 4: every key and day, compared by the reviewer's own code. No call, no return of a hold: each figure is a level on two days.

  same <a> <b>      two files of (key, day, returns, momentum, count) held to each other value for value: the rows on one side only, and every row in which any of
                    the three figures differs AT ALL (not only by more than one part in a billion), with the largest difference. A blank on both sides is the same
  changed           returns_part_b_before against returns_part_b_after in the data folder's scratch: every row that differs at all, held to returns_b_ruled.csv; the
                    rows that differ by less than one part in a billion are counted apart, since the lab's own comparison passes them over
  plain             with no code of the lab's: for every key, the day in `before` against the ratio of the closes of the fully adjusted price file as the pull wrote
                    it. A key with no ruling and one file must agree on every day
  pairs             in `after`, every day on which a share count is scaled, beside what momentum's closes and the closes as traded do that day: a split in the
                    count and not in the price, or the reverse

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.returns.every_key same|changed|plain|pairs ...
"""
from __future__ import annotations

import csv
import json
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
RULED = HERE.parents[1] / "workstreams" / "phase_2" / "returns_b_ruled.csv"
FIGURES = ("returns", "momentum", "count")
THE_LABS = 1e-9          # what the lab's own comparison calls the same


def differences(a, b) -> dict:
    """Two frames with key, day and the three figures. {"only_in_a", "only_in_b", "differ": [{key, day, figure: [a, b]}], "largest"}. Any difference counts."""
    both = a.merge(b, on=["key", "day"], how="outer", suffixes=("_a", "_b"), indicator=True)
    only_a, only_b = both[both["_merge"] == "left_only"], both[both["_merge"] == "right_only"]
    inner = both[both["_merge"] == "both"]
    differs, largest = None, 0.0
    for name in FIGURES:
        old, new = inner[f"{name}_a"], inner[f"{name}_b"]
        this = ~((old == new) | (old.isna() & new.isna()))
        differs = this if differs is None else (differs | this)
        ratio = (new[this] / old[this] - 1).abs()
        largest = max(largest, float(ratio.max()) if len(ratio) and ratio.notna().any() else 0.0)
    rows = [{"key": row["key"], "day": row["day"], **{name: [row[f"{name}_a"], row[f"{name}_b"]] for name in FIGURES if not (row[f"{name}_a"] == row[f"{name}_b"] or (row[f"{name}_a"] != row[f"{name}_a"] and row[f"{name}_b"] != row[f"{name}_b"]))}}
            for row in inner[differs].to_dict("records")]
    return {"rows": [len(a), len(b)], "keys": [int(a["key"].nunique()), int(b["key"].nunique())], "only_in_a": only_a[["key", "day"]].to_dict("records"), "only_in_b": only_b[["key", "day"]].to_dict("records"), "differ": rows, "largest": largest}


def over(row: dict, line: float) -> bool:
    """Whether any figure of a differing row differs by more than `line`, as a share, or is blank on one side."""
    for name in FIGURES:
        if name in row:
            old, new = row[name]
            if old != old or new != new or abs(new / old - 1) > line:
                return True
    return False


def scratch(name: str) -> Path:
    from research.lab import paths

    return paths.scratch_db().parent / f"returns_part_b_{name}.parquet"


def same(a: str, b: str) -> dict:
    import pandas as pd

    got = differences(pd.read_parquet(a), pd.read_parquet(b))
    return {"a": Path(a).name, "b": Path(b).name, "rows": got["rows"], "keys": got["keys"], "only_in_a": len(got["only_in_a"]), "only_in_b": len(got["only_in_b"]), "differ_at_all": len(got["differ"]),
            "largest_difference": got["largest"], "first_that_differ": got["differ"][:20], "first_only_in_a": got["only_in_a"][:10], "first_only_in_b": got["only_in_b"][:10]}


def changed() -> dict:
    import pandas as pd

    got = differences(pd.read_parquet(scratch("before")), pd.read_parquet(scratch("after")))
    with open(RULED, encoding="utf-8", newline="") as handle:
        ruled = {(row["key"], date.fromisoformat(row["day"])) for row in csv.DictReader(handle)}
    clear = [row for row in got["differ"] if over(row, THE_LABS)]
    faint = [row for row in got["differ"] if not over(row, THE_LABS)]
    named = {(row["key"], row["day"]) for row in clear}
    return {"rows": got["rows"], "keys": got["keys"], "only_in_before": got["only_in_a"], "only_in_after": got["only_in_b"], "differ_at_all": len(got["differ"]), "differ_by_over_one_part_in_a_billion": len(clear),
            "of_them_ruled": len(named & ruled), "changed_and_no_ruling_names_it": sorted(named - ruled), "ruled_and_not_changed": sorted(ruled - named),
            "differ_by_less": len(faint), "the_keys_that_differ_by_less": sorted({row["key"] for row in faint}), "the_largest_of_the_less": max((abs(row[name][1] / row[name][0] - 1) for row in faint for name in FIGURES if name in row), default=0.0),
            "changed_in": {name: sum(name in row for row in clear) for name in FIGURES}, "each": clear}


def plain() -> dict:
    """The day in `before` against the fully adjusted file's own closes, key by key, with no code of the lab's but its paths."""
    import pandas as pd

    from research.reviews.returns.own_days import bars

    before = pd.read_parquet(scratch("before"))
    agree, differ, no_file, days_compared, days_that_differ = 0, [], 0, 0, 0
    for key, mine in before.groupby("key"):
        file = bars(key, kind="all")
        if not file:
            no_file += 1
            continue
        days = sorted(file)
        ratio = {day: file[day][0] / file[earlier][0] for earlier, day in zip(days, days[1:])}
        both = [(day, value) for day, value in zip(mine["day"], mine["returns"]) if day in ratio and value == value]
        off = sum(abs(value / ratio[day] - 1) > 1e-9 for day, value in both)
        days_compared, days_that_differ = days_compared + len(both), days_that_differ + off
        if off:
            differ.append([key, off, len(both)])
        else:
            agree += 1
    return {"keys": int(before["key"].nunique()), "keys_that_agree_with_the_plain_file_on_every_day": agree, "keys_that_differ_on_some_day": len(differ), "keys_with_no_file_under_their_own_name": no_file,
            "days_compared": days_compared, "days_that_differ": days_that_differ, "the_keys_that_differ": differ}


def pairs() -> dict:
    """In `after`: each day a share count is scaled, and whether momentum's closes carry the same factor against the closes as traded."""
    import pandas as pd

    from research.reviews.returns.own_days import own_bars

    after = pd.read_parquet(scratch("after"))
    scaled = after[(after["count"] - 1).abs() > 1e-12]
    each = []
    for row in scaled.itertuples(index=False):
        rows = own_bars(row.key, row.day)
        days = sorted(rows)
        traded = rows[row.day][0] / rows[days[days.index(row.day) - 1]][0] if row.day in rows and days.index(row.day) else None
        in_the_price = row.momentum / traded if traded and row.momentum == row.momentum else None            # what momentum's closes take out of the closes as traded
        each.append({"key": row.key, "day": row.day, "count": row.count, "in_momentums_price": in_the_price, "the_same": in_the_price is not None and abs(in_the_price / row.count - 1) < 0.02})
    odd = [one for one in each if not one["the_same"]]
    return {"days_a_share_count_is_scaled": len(each), "of_them_with_the_same_factor_in_momentums_price_within_2_percent": len(each) - len(odd), "the_others": odd}


def main(argv: list[str]) -> None:
    from research.lab import results

    name = argv[0] if argv[0] != "same" else f"same_{Path(argv[1]).stem}"
    out = {"what_it_is": __doc__, **{"same": lambda: same(argv[1], argv[2]), "changed": changed, "plain": plain, "pairs": pairs}[argv[0]]()}
    for word, value in out.items():
        if word not in ("what_it_is", "each"):
            print(word, "|", json.dumps(value, default=str)[:1500])
    print(results.write_new(HERE / "results" / f"every_key_{name}.json", out, default=str).name)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        from research.lab import paths
        from research.lab0 import guard

        guard.use_scratch(paths.scratch_db())
        main(sys.argv[1:])
