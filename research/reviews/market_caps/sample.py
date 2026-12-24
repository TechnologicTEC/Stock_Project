"""
THE MEMBER MONTHS WORKED OUT BY HAND: 40 drawn by a seed, and the 20 largest month-to-month jumps that price does not
explain. NO RETURN IS READ, NO ENTRY IS RUN, NO CALL IS MADE.

THE RULE is in the first lines of own_caps.py, committed before either was drawn.
  the sample   random.Random(20261225); from the member months that have a close in the lab's table, sorted by (as-of
               day, key), 20 from the S&P 500 and then 20 from the S&P 400
  the jumps    for a key in one index and two months in a row that both have a market cap in the lab's table:
               |ln(market cap now / before) - ln(close as traded now / before) - ln(this side's split factor between
               the two days)|. The 20 largest across both indexes, at most two for one key; ties by index, key, day

It writes the 60 rows with what the lab's table says of each (close, its day, the count used, its day, source and how,
the market cap) to results/sample.json. The hand work is in sample_by_hand.md.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.market_caps.sample
"""
from __future__ import annotations

import math
import random
from pathlib import Path

from research.reviews.market_caps import own_caps as O
from research.reviews.market_caps import own_table as T

HERE = Path(__file__).resolve().parent
RESULT = HERE / "results" / "sample.json"
SEED, DRAWN_EACH, JUMPS, JUMPS_A_KEY = 20261225, 20, 20, 2
KEPT = ["date", "month", "ticker", "cik", "close", "price_day", "market_cap", "market_cap_unchecked", "shares", "share_count_source",
        "share_count_how", "share_count_on", "share_count_age_days", "no_market_cap_why"]


def drawn(rows: list, rng: random.Random, n: int) -> list:
    """`n` of `rows` (each a dict with date and ticker), after sorting by (date, ticker)."""
    return rng.sample(sorted(rows, key=lambda row: (row["date"], row["ticker"])), n)


def jumps(rows: list, days: list, factor_between) -> list:
    """Every unexplained jump of one index: rows are dicts with date, ticker, close and market_cap; `days` every as-of
    day in order; factor_between(key, earlier day, later day) the split factor. Largest first."""
    place = {day: at for at, day in enumerate(days)}
    by_key: dict = {}
    for row in rows:
        if row["market_cap"] is not None and row["market_cap"] == row["market_cap"]:
            by_key.setdefault(row["ticker"], {})[place[row["date"]]] = row
    out = []
    for key, months in by_key.items():
        for at, now in months.items():
            before = months.get(at - 1)
            if before is None:
                continue
            by = factor_between(key, before["date"], now["date"])
            size = abs(math.log(now["market_cap"] / before["market_cap"]) - math.log(now["close"] / before["close"]) - math.log(by))
            out.append({"size": size, "split_factor_between": by, "before": before, "now": now})
    return sorted(out, key=lambda jump: (-jump["size"], jump["now"]["ticker"], jump["now"]["date"]))


def largest(found: list, n: int, a_key: int) -> list:
    """The `n` largest of `found` (dicts with index, size and now), at most `a_key` for one key."""
    taken, seen = [], {}
    for jump in sorted(found, key=lambda jump: (-jump["size"], jump["index"], jump["now"]["ticker"], jump["now"]["date"])):
        key = jump["now"]["ticker"]
        if seen.get(key, 0) < a_key:
            taken.append(jump)
            seen[key] = seen.get(key, 0) + 1
        if len(taken) == n:
            break
    return taken


def main() -> None:
    import pandas as pd

    from research.lab import paths, results
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    rulings = T.Rulings()
    prices = T.Prices(paths.raw(), rulings)
    rng = random.Random(SEED)
    out: dict = {"what_it_is": __doc__, "no_return_read": True, **T._commit(), "seed": SEED, "sample": [], "jumps": []}
    found = []
    for index in T.INDEXES:
        lab = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"universe_{index}.parquet")), columns=KEPT)
        rows = [{name: (None if value != value else value) for name, value in row.items()} for row in lab.to_dict("records")]
        priced = [row for row in rows if row["close"] is not None]
        out["sample"] += [{"index": index, **row} for row in drawn(priced, rng, DRAWN_EACH)]
        days = sorted({row["date"] for row in rows})
        found += [{"index": index, **jump} for jump in jumps(rows, days, lambda key, earlier, later: O.factor(prices.of(key)[1], after=earlier, to=later))]
        print(index, len(priced), "member months with a close", flush=True)
    out["jumps_measured"] = len(found)
    out["jumps"] = largest(found, JUMPS, JUMPS_A_KEY)
    print(results.write_new(RESULT, out, default=str).name)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
