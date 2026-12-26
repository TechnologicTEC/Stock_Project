"""
IS ANY MARKET CAP IN THE TABLE A THOUSAND TIMES TOO LARGE AND STILL UNDER THE UPPER LINE? NO RETURN IS READ, NO ENTRY IS
RUN, NO CALL IS MADE.

The lab's plausibility check takes away a figure over 20 trillion dollars. A count a thousand times too large for a
company worth under 20 billion gives a figure under that line, and the check lets it through (planted: `plant.json`,
A7). The screen of table_facts.py (a market cap far from the name's own median) would not see a name whose count is
wrong in EVERY month. This one does: the smallest market cap the table can hold is 0.2 billion dollars, so a figure a
thousand times too large is 200 billion or more, whatever the name. So every name whose LARGEST market cap is 200
billion dollars or more is listed, with that figure, its day and the name's median. The list is short enough to be read:
each is one of the largest companies there are, or it is a count at another scale.

It also gives, for the review's words, how many of the sampled closes have a second pull beside them and how many of
those are the same (`by_hand/sample_*.json`).

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.market_caps.largest_caps
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULT = HERE / "results" / "largest_caps.json"
INDEXES = ("sp500", "sp400")
A_THOUSAND_TIMES_THE_SMALLEST = 200e9


def over_the_line(rows: list, line: float = A_THOUSAND_TIMES_THE_SMALLEST) -> list:
    """rows: (key, day, market cap). [{key, largest, on, median}] for every key whose largest market cap is `line` or
    more, largest first."""
    from statistics import median

    by_key: dict = {}
    for key, day, cap in rows:
        by_key.setdefault(key, []).append((cap, day))
    out = []
    for key, caps in by_key.items():
        largest, on = max(caps)
        if largest >= line:
            out.append({"key": key, "largest": largest, "on": str(on), "median": median(cap for cap, _ in caps), "member_months": len(caps)})
    return sorted(out, key=lambda one: -one["largest"])


def main() -> None:
    import pandas as pd

    from research.lab import paths, results
    from research.lab0 import guard
    from research.reviews.market_caps import own_table as T

    guard.use_scratch(paths.scratch_db())
    out: dict = {"what_it_is": __doc__, "no_return_read": True, **T._commit(), "the_line_in_dollars": A_THOUSAND_TIMES_THE_SMALLEST, "indexes": {}}
    for index in INDEXES:
        table = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"universe_{index}.parquet")), columns=["date", "ticker", "market_cap"])
        has = table[table["market_cap"].notna()]
        found = over_the_line(list(zip(has["ticker"], has["date"], has["market_cap"])))
        out["indexes"][index] = {"names_with_a_market_cap": int(has["ticker"].nunique()), "smallest_market_cap": float(has["market_cap"].min()),
                                 "largest_market_cap": float(has["market_cap"].max()), "names_at_or_over_the_line": len(found), "the_names": found}
        print(index, len(found), "names at or over 200 billion dollars; the largest figure", round(float(has["market_cap"].max()) / 1e9, 1), "billion", flush=True)
    sampled = [row for name in ("sample_sp500", "sample_sp400") for row in json.loads((HERE / "by_hand" / f"{name}.json").read_text(encoding="utf-8"))]
    beside = [row for row in sampled if row.get("close_second_pull") is not None]
    out["the_sampled_closes"] = {"sampled": len(sampled), "with_a_second_pull_beside": len(beside),
                                 "the_same_close": sum(1 for row in beside if abs(row["close"] - row["close_second_pull"]) < 1e-9)}
    print(results.write_new(RESULT, out, default=str).name)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
