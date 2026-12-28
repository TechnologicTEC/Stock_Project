"""
EVERY KEY AND DAY, BEFORE AND AFTER PART B OF THE RETURNS (rulings Q to BB, 26 Dec 2026). "No ruled event may be missing, none taken out twice, and no key or day
changed that no ruling names. Show that last point over every key." No call is made. Each figure is a level on two days that follow each other.

  save <name>   for each key and each of its own traded days: the lab's day in the fully adjusted closes (what a return is read from) and in the split-adjusted closes
                (what momentum reads), as the close over the day before's; and what the day does to a share count. Kept in the data folder's scratch as
                returns_part_b_<name>.parquet. `before` was saved with the code and the tables of the commit named in it, before any price was changed
  compare       every key and day in which one of the three differs between `before` and `after`, held to returns_b_ruled.csv: each ruled row once, and nothing else.
                For each, the day before and after beside a holder's, worked out here from the terms and the closes as traded, and not by the lab's doors

A HOLDER'S DAY: what one old share became by the close, in new shares, in shares handed out and in cash, over the close before. For ruling S it is the dividend taken
out once in the vendor's own way (the close before over that close less the dividend), and the holder's figure is shown beside it.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.returns_b_every_key save before|after ; ... compare

Since 27 Dec 2026 `compare <name>` holds another saved side to `before` (returns_b_every_key_<name>.json): `cc` is the lab after rulings FF, CC and GG.
"""
from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
RULED, TERMS, RESULT = HERE / "returns_b_ruled.csv", HERE / "returns_b_terms.csv", HERE / "results" / "returns_b_every_key.json"
WORKERS, SAME, HELD = 4, 1e-9, 5e-4
FIGURES = ("returns", "momentum", "count")


CLOSES = ("returns_b_first_closes.json", "returns_cc_first_closes.json")          # part B's, and the events that went in by rulings CC and GG


def handed_closes(folder: Path = HERE / "results") -> dict[tuple[str, date], float]:
    """{(key, day): the close of the company handed out} from the results of the closes. One with no factor (its check failed, or the event stayed out then) is no close; two
    with a factor for one event are an error."""
    out: dict = {}
    for path in (folder / name for name in CLOSES):
        for one in json.loads(path.read_text(encoding="utf-8"))["each"] if path.is_file() else ():
            at = one["key"], date.fromisoformat(one["day"])
            if one["the_engines_spin_off_factor"] is None:
                continue
            if at in out:
                raise ValueError(f"{at[0]} {at[1]}: two results give its close")
            out[at] = one["the_check"]["close_on_the_day"]
    return out


def days_of(stretches: list[dict]) -> dict[date, float]:
    """{day: the close over the day before's}, in one stretch or across a join a return crosses."""
    out = {}
    for at, stretch in enumerate(stretches):
        days, values = list(stretch["closes"].index), [float(value) for value in stretch["closes"]]
        out |= {day: new / old for day, old, new in zip(days[1:], values, values[1:]) if old}
        if stretch["ends"] == "joins the next" and stretch["link"]:
            out[stretches[at + 1]["closes"].index[0]] = float(stretch["link"])
    return out


def of_key(key: str) -> list[tuple]:
    from research.lab import prices

    files = prices.default_files()
    whole = prices.stretches_for(key, files, adjusted="all")
    if not whole:
        return []
    returns, momentum = days_of(whole), days_of(prices.stretches_for(key, files, adjusted="split"))
    count: dict = {}
    for day, factor in prices.share_splits(key, files):
        count[day] = count.get(day, 1.0) * factor
    return [(key, day, returns.get(day), momentum.get(day), count.get(day, 1.0)) for day in sorted(set(returns) | set(momentum) | set(count))]


def changed(before, after) -> list[dict]:
    """Every (key, day) where a figure differs, or where one side has no figure. Two frames with key, day and the three figures."""
    both = before.merge(after, on=["key", "day"], how="outer", suffixes=("_before", "_after"))
    differs = False
    for name in FIGURES:
        old, new = both[f"{name}_before"], both[f"{name}_after"]
        differs = differs | ((new / old - 1).abs() > SAME) | (old.isna() != new.isna())
    return both[differs].to_dict("records")


def holders_day(row: dict, raw_before: float, raw: float, handed_close: float | None) -> float:
    """What one old share became by the close, over the close before. rate_after_the_day is for one share as it was after the day."""
    from research.workstreams.phase_2.returns_b_first_closes import ratio

    handed = ratio(row["rate_after_the_day"]) * handed_close if row["rate_after_the_day"] else 0.0
    return (ratio(row["new_shares"]) * (raw + handed) + ratio(row["cash"] or "0")) / raw_before


def expected(row: dict, raw_before: float, raw: float, handed_close: float | None) -> float:
    """The lab's day as ruled: a holder's, but for ruling S, where the dividend is taken out once and nothing else."""
    from research.workstreams.phase_2.returns_b_first_closes import ratio

    if row["how"] == "once":
        return ratio(row["new_shares"]) * raw / (raw_before - ratio(row["cash"] or "0"))
    return holders_day(row, raw_before, raw, handed_close)


def held(changes: list[dict], ruled: dict, days: dict) -> dict:
    """What does not hold. ruled {(key, day): the lab's day as ruled}, days {(key, day): the lab's day now}."""
    named = {(one["key"], one["day"]) for one in changes}
    return {"changed_and_no_ruling_names_it": sorted(named - set(ruled)), "ruled_and_not_changed": sorted(set(ruled) - named),
            "changed_and_not_as_ruled": sorted(place for place, day in ruled.items() if place in days and abs(days[place] - day) > HELD), "ruled_on_a_day_the_lab_does_not_have": sorted(set(ruled) - set(days))}


def main(argv: list[str]) -> None:
    import pandas as pd

    from research.lab import engine_pin, paths, prices, results
    from research.workstreams.phase_2.market_caps_deals import table_rows
    from research.workstreams.phase_2.market_caps_returns import _offline
    from research.workstreams.phase_2.returns_events import rows_of

    def place(name: str) -> Path:
        return paths.scratch_db().parent / f"returns_part_b_{name}.parquet"

    if argv[0] == "save":
        if place(argv[1]).is_file():
            raise SystemExit(f"{place(argv[1]).name} is there already: it is never written over")
        keys = sorted({row["ticker"] for index in ("sp500", "sp400") for row in table_rows(index)})
        with ProcessPoolExecutor(WORKERS, initializer=_offline) as pool:
            rows = [row for got in pool.map(of_key, keys, chunksize=10) for row in got]
        frame = pd.DataFrame(rows, columns=["key", "day", *FIGURES])
        frame.to_parquet(place(argv[1]), index=False)
        print(place(argv[1]).name, len(frame), "key days,", frame["key"].nunique(), "keys of", len(keys), "| at", engine_pin.stamp())
        return
    name = argv[1] if len(argv) > 1 else "after"
    before, after = pd.read_parquet(place("before")), pd.read_parquet(place(name))
    changes = changed(before, after)
    terms = {(row["key"], date.fromisoformat(row["day"])): row for row in rows_of(TERMS)}
    closes = handed_closes()
    files, shown, as_ruled = prices.default_files(), [], {}
    now = {(one["key"], one["day"]): one for one in changes}
    for row in rows_of(RULED):
        at = row["key"], date.fromisoformat(row["day"])
        if at in as_ruled:
            raise SystemExit(f"{at}: ruled twice")
        step = prices.series_step(*at, files)
        whole = {**row, "rate_after_the_day": terms[at]["rate_after_the_day"] if row["how"] == "handed out" else ""}
        close = closes[at] if row["how"] == "handed out" else None
        old, new = step["close_as_traded_the_day_before"], step["close_as_traded_on_the_day"]
        as_ruled[at] = expected(whole, old, new, close)
        got = now.get(at, {})
        shown.append({"key": at[0], "day": at[1], "ruling": row["ruling"], "how": row["how"], "closes_as_traded": [old, new], "handed_out_close": close, "the_labs_day_before": got.get("returns_before"), "the_labs_day_after": got.get("returns_after"),
                      "as_ruled": as_ruled[at], "a_holders_day": holders_day(whole, old, new, close), "momentum_before": got.get("momentum_before"), "momentum_after": got.get("momentum_after"), "count_before": got.get("count_before"), "count_after": got.get("count_after")})
    days = {(key, day): value for key, day, value in after[after["key"].isin({key for key, _ in as_ruled})][["key", "day", "returns"]].itertuples(index=False)}
    wrong = held(changes, as_ruled, days)
    out = {"what_it_is": __doc__, "run": engine_pin.stamp(), "key_days": [len(before), len(after)], "keys": [int(before["key"].nunique()), int(after["key"].nunique())], "changed": len(changes), "ruled": len(as_ruled),
           "changed_in": {name: sum(abs(one[f"{name}_after"] / one[f"{name}_before"] - 1) > SAME for one in changes) for name in FIGURES}, "wrong": wrong, "each": shown}
    print({word: out[word] for word in ("key_days", "keys", "changed", "ruled", "changed_in", "wrong")})
    print(results.write_new(RESULT if name == "after" else HERE / "results" / f"returns_b_every_key_{name}.json", out, default=str).name, "HOLDS" if not any(wrong.values()) else "DOES NOT HOLD")


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        from research.lab import paths
        from research.lab0 import guard

        guard.use_scratch(paths.scratch_db())
        main(sys.argv[1:])
