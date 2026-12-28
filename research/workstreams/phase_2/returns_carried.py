"""
WHAT THE LAB CARRIES ON EVERY DAY, for part A of the returns (26 Dec 2026). The words are in returns_method.md, committed first. NOTHING IS CHANGED, no call is
made, and no return is computed: each figure is a level on two days that follow each other.

One row for each key and each of its own traded days with an own traded day before it, in one stretch or across a join a return crosses:

  raw_before, raw     the closes as traded, the day before and the day
  split               the split the lab scales a share count by that day (prices.share_splits, with the rulings), 1 for none: new shares for each old one
  carried             (close as traded / adjusted close) the day before, over the same on the day, from the closes a return is read from
  left                carried / split / the cash dividends Alpaca's lists hold for that day (each once, and the row of the lab's own tables where it has one)
  dividend            the rate of those dividends, 0 for none
  step, against       the close as traded over the day before's, splits out; and that over the middle one (median) of every key that day

It is written to the data folder's scratch, for the scripts of part A alone. It is no table of the lab: delete it and it is made again.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.returns_carried
"""
from __future__ import annotations

import csv
import json
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from pathlib import Path

from research.workstreams.phase_2.market_caps_returns import DIVIDEND_LISTS, WORKERS, _offline

HERE = Path(__file__).resolve().parent
TABLES = HERE.parent / "phase-1"
NAME = "returns_part_a_carried.parquet"


def dividend_factor(rate: float, close_before: float) -> float:
    """What one cash dividend takes out of the closes before it: the close over the close less the dividend."""
    return close_before / (close_before - rate) if 0 < rate < close_before else 1.0


def nearest(carried_over_split: float, rates: list[float], close_before: float) -> tuple[float, float]:
    """(the dividends' factor, their rate): all of the day's rows together, or the largest alone where the list holds one twice, whichever is nearer to what is
    carried; (1, 0) with none."""
    if not rates:
        return 1.0, 0.0
    ways = {round(sum(rates), 6), round(sum(set(rates)), 6), round(max(rates), 6)}
    best = min(sorted(ways), key=lambda rate: abs(carried_over_split / dividend_factor(rate, close_before) - 1))
    return dividend_factor(best, close_before), best


def rows_of(raw: dict, stretches: list[dict], splits: dict, rates: dict) -> list[dict]:
    """The rows of one key. raw {day: close}, stretches as the lab hands them, splits {day: factor}, rates {day: [rate]}."""
    out = []

    def one(before, day, lab_step):
        split = splits.get(day, 1.0)
        carried = lab_step / (raw[day] / raw[before])
        factor, rate = nearest(carried / split, rates.get(day, []), raw[before])
        out.append({"day": day, "before": before, "raw_before": raw[before], "raw": raw[day], "split": split, "carried": carried, "dividend": rate,
                    "left": carried / split / factor, "step": raw[day] / raw[before] * split})

    for at, stretch in enumerate(stretches):
        closes = stretch["closes"]
        days, values = list(closes.index), [float(value) for value in closes]
        for before, day, old, new in zip(days, days[1:], values, values[1:]):
            if old and raw.get(before) and raw.get(day):
                one(before, day, new / old)
        if stretch["ends"] == "joins the next" and stretch["link"]:
            day = stretches[at + 1]["closes"].index[0]
            if raw.get(days[-1]) and raw.get(day):
                one(days[-1], day, float(stretch["link"]))
    return out


def asked_as() -> dict[str, set[str]]:
    """{key: the symbols its bars were asked for by}: the key and its earlier tickers."""
    out: dict[str, set[str]] = {}
    with open(TABLES / "price_requests_earlier.csv", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            out.setdefault(row["key"], set()).add(row["ask_symbol"])
    return out


_RATES: dict = {}


def _start() -> None:
    from research.lab import paths

    _offline()
    for name in DIVIDEND_LISTS:
        for row in json.loads((paths.raw("alpaca", "corporate_actions") / name).read_text(encoding="utf-8"))["rows"]:
            _RATES.setdefault(row["symbol"], {}).setdefault(date.fromisoformat(row["ex_date"]), []).append(float(row["rate"]))


def with_the_rulings(rates: dict, rows: list[dict]) -> dict:
    """The dividends of each day, with the ruled cash in the place of what the lists hold on a day of the lab's table of days as ruled (part B, 26 Dec 2026)."""
    return {**rates, **{row["day"]: [row["cash"]] for row in rows}}


def of_key(asked: tuple[str, tuple[str, ...]]) -> list[dict]:
    from research.lab import days_as_ruled, prices
    from research.workstreams.phase_2.market_caps_returns import price_facts

    key, symbols = asked
    got = price_facts(key)
    if got["none"] is not None:
        return []
    splits: dict = {}
    for day, factor in got["splits"]:
        splits[day] = splits.get(day, 1.0) * factor
    rates: dict = {}
    for symbol in symbols:
        for day, found in _RATES.get(symbol, {}).items():
            rates.setdefault(day, []).extend(found)
    rates = with_the_rulings(rates, days_as_ruled.read_table(prices.default_files().days_ruled).get(key, []))
    volume = {day: size for day, _, size in prices.own_bars(key, prices.default_files())}
    return [{"key": key, **row, "volume": volume.get(row["day"])} for row in rows_of(got["raw"], got["stretches"], splits, rates)]


def path():
    from research.lab import paths

    return paths.scratch_db().parent / NAME


def frame():
    """The rows, made if they are not there."""
    import pandas as pd

    from research.workstreams.phase_2.market_caps_deals import table_rows

    if path().is_file():
        return pd.read_parquet(path())
    earlier = asked_as()
    keys = sorted({row["ticker"] for index in ("sp500", "sp400") for row in table_rows(index)})
    with ProcessPoolExecutor(WORKERS, initializer=_start) as pool:
        rows = [row for got in pool.map(of_key, [(key, tuple(sorted({key} | earlier.get(key, set())))) for key in keys], chunksize=10) for row in got]
    made = pd.DataFrame(rows)
    made["against"] = made["step"] / made.groupby("day")["step"].transform("median")
    made.to_parquet(path(), index=False)
    return made


def main() -> None:
    made = frame()
    left = (made["left"] - 1).abs()
    print(len(made), "rows,", made["key"].nunique(), "keys,", made["day"].min(), "to", made["day"].max())
    print({f"left over {size:.1%}": int((left > size).sum()) for size in (0.0005, 0.001, 0.0025, 0.005, 0.01, 0.03)})


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        from research.lab import paths
        from research.lab0 import guard

        guard.use_scratch(paths.scratch_db())
        main()
