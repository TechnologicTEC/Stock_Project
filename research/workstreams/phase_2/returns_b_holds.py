"""
HOW MANY MEMBER HOLDS PART B OF THE RETURNS CHANGED, AND BY HOW MUCH (26 Dec 2026). A hold is a member month's, entered on its entry day, for 21, 63, 126 and 252 trading
days. It changes where a day put right lies after the entry and on or before the exit.

BY HOW MUCH is read from the two sides saved by returns_b_every_key: the lab's day after over the lab's day before, multiplied over the days a hold crosses. It is how much
more, or less, the hold is worth at its end for each dollar it was said to be worth. NO RETURN OF A HOLD IS WORKED OUT, and nothing is joined to a signal. Entries from June
2024 on, inside the lockbox, are counted and given no size. Beside them: the member months, to May 2024, whose momentum (closes 252 to 21 days back) reads across such a day.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.returns_b_holds
"""
from __future__ import annotations

from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
RESULT = HERE / "results" / "returns_b_holds.json"
HOLDS, MOMENTUM, SIZES = (21, 63, 126, 252), (21, 252), (0.01, 0.05, 0.10, 0.25)


def worth(days: list[tuple[int, float]], first: int, last: int) -> float | None:
    """The product of the changes on the days after `first` and up to `last`, as places among the traded days; None where the span holds none."""
    out, any_ = 1.0, False
    for at, factor in days:
        if first < at <= last:
            out, any_ = out * factor, True
    return out if any_ else None


def sizes(values: list[float]) -> dict:
    """How far from 1 the changed holds are, without their sign, and which way they went."""
    off = [abs(value - 1) for value in values]
    return {"holds": len(values), "worth_more": sum(value > 1 for value in values), "worth_less": sum(value < 1 for value in values), "median": round(median(off), 4) if off else None,
            "largest": round(max(off), 4) if off else None, "by_size": {f"over {size:.0%}": sum(one > size for one in off) for size in SIZES}}


def main() -> None:
    import pandas as pd

    from research.lab import engine_pin, paths, results, run_settings
    from research.lab0 import guard
    from research.workstreams.phase_2.market_caps_returns import LAST_ENTRY
    from research.workstreams.phase_2.returns_b_every_key import changed

    guard.use_scratch(paths.scratch_db())
    before, after = (pd.read_parquet(paths.scratch_db().parent / f"returns_part_b_{name}.parquet") for name in ("before", "after"))
    changes: dict = {}
    for one in changed(before, after):
        changes.setdefault(one["key"], []).append((one["day"], one["returns_after"] / one["returns_before"], one["momentum_after"] / one["momentum_before"]))
    out = {"what_it_is": __doc__, "run": engine_pin.stamp(), "days_put_right": sum(map(len, changes.values())), "keys": len(changes), "last_entry_with_a_size": LAST_ENTRY}
    for index in ("sp500", "sp400"):
        own = run_settings.for_index(index)
        place = {day: at for at, day in enumerate(own.days)}
        found, late, momentum, names = {hold: [] for hold in HOLDS}, {hold: 0 for hold in HOLDS}, [], set()
        whole = {hold: 0 for hold in HOLDS}
        for month in own.months:
            if month.entry not in place:
                continue
            entry = place[month.entry]
            for hold in HOLDS:
                whole[hold] += len(own.members[month.label]) * (entry + hold < len(own.days) and month.entry <= LAST_ENTRY)
            for key in own.members[month.label]:
                days = [(place[day], returns, momentum_) for day, returns, momentum_ in changes.get(key, []) if day in place]
                for hold in HOLDS:
                    value = worth([(at, factor) for at, factor, _ in days], entry, entry + hold) if entry + hold < len(own.days) else None
                    if value is not None and month.entry <= LAST_ENTRY:
                        found[hold].append(value)
                        names.add(key)
                    late[hold] += value is not None and month.entry > LAST_ENTRY
                if month.as_of in place and month.entry <= LAST_ENTRY:
                    value = worth([(at, factor) for at, _, factor in days if factor != 1], place[month.as_of] - MOMENTUM[1], place[month.as_of] - MOMENTUM[0])
                    momentum += [value] if value is not None else []
        out[index] = {"names": len(names), "to_may_2024": {str(hold): {**sizes(found[hold]), "of_all_member_holds": whole[hold]} for hold in HOLDS}, "entered_from_june_2024": {str(hold): late[hold] for hold in HOLDS}, "momentum_member_months": sizes(momentum)}
        print(index, len(names), "names", {hold: (one["holds"], one["median"], one["largest"]) for hold, one in out[index]["to_may_2024"].items()}, "late", late, "momentum", out[index]["momentum_member_months"]["holds"])
    print(results.write_new(RESULT, out, default=str).name)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
