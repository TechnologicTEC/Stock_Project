"""The plausibility check's upper line at $20 trillion instead of $6 trillion
(the owner, 7 Dec 2026: "Measure the upper line at $20 trillion instead of $6
trillion (the largest real market cap is already $5.5 trillion). If it flags
exactly the same name-months, adopt it and log it. If not, bring me the
difference."). Written and committed before it is run.

WHAT IS MEASURED. The saved universe tables (the second build, 5 Dec 2026)
keep every name-month's market cap before the check in market_cap_unchecked.
A name-month is flagged when that figure is under $0.2 billion or over the
upper line. The flagged name-months at 6 trillion and at 20 trillion are
compared, key by key and month by month. The lower line is not changed.

THE RULE, his: the same name-months, adopt 20 trillion; any difference, it
is listed here and brought to him and nothing is adopted.

A market cap LEVEL on a day is read. No price change, no return, no score.
No call. No table is written.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/plausibility_upper_line.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")

from research.lab import paths  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import pandas as pd  # noqa: E402

from research.lab import engine_pin, market_cap, results  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "plausibility_upper_line.json"
LOW = 200_000_000.0
NOW, PUT = 6_000_000_000_000.0, 20_000_000_000_000.0
INDEXES = ("sp500", "sp400")


def main() -> int:
    out = {"run": engine_pin.stamp(), "lower_line": LOW, "upper_line_now": NOW, "upper_line_put": PUT,
           "the_lab_has_in_code": list(market_cap.PLAUSIBLE), "indexes": {}}
    only_now, only_put = [], []
    for index in INDEXES:
        frame = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"universe_{index}.parquet")))
        have = frame[frame["market_cap_unchecked"].notna()]
        value = have["market_cap_unchecked"]
        at_now = have[(value < LOW) | (value > NOW)]
        at_put = have[(value < LOW) | (value > PUT)]
        a = set(zip(at_now["ticker"], at_now["month"]))
        b = set(zip(at_put["ticker"], at_put["month"]))
        between = have[(value > NOW) & (value <= PUT)]
        only_now += [{"index": index, "key": key, "month": month} for key, month in sorted(a - b)]
        only_put += [{"index": index, "key": key, "month": month} for key, month in sorted(b - a)]
        over = have[value > NOW]
        out["indexes"][index] = {
            "name_months_with_a_figure_before_the_check": len(have), "flagged_at_6_trillion": len(at_now),
            "flagged_at_20_trillion": len(at_put), "under_the_lower_line": int((value < LOW).sum()),
            "over_6_trillion": int((value > NOW).sum()), "over_20_trillion": int((value > PUT).sum()),
            "between_6_and_20_trillion": [{"key": row.ticker, "month": row.month, "market_cap_unchecked": float(row.market_cap_unchecked)}
                                          for row in between.itertuples()],
            "the_largest_at_or_under_6_trillion": float(value[value <= NOW].max()),
            "the_smallest_over_6_trillion": float(over["market_cap_unchecked"].min()) if len(over) else None,
            "over_6_trillion_by_key": {key: int(n) for key, n in over["ticker"].value_counts().items()}}
    out["flagged_at_6_trillion_only"] = only_now
    out["flagged_at_20_trillion_only"] = only_put
    out["exactly_the_same_name_months"] = not only_now and not only_put
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())
    for index, got in out["indexes"].items():
        print(f"{index}: {got}")
    print(f"flagged at 6 trillion only: {only_now}")
    print(f"flagged at 20 trillion only: {only_put}")
    print(f"EXACTLY THE SAME NAME-MONTHS: {out['exactly_the_same_name_months']}")
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
