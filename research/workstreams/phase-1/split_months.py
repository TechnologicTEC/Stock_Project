"""How many months each split really holds, per holding period (plan task 2.2).

Reads only the market's trading DAYS (the dates of the saved SPY bars). No price
and no return is read, for any date.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/split_months.py
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab import paths  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import json  # noqa: E402
from datetime import date  # noqa: E402
from pathlib import Path  # noqa: E402

from research.lab import calendar, engine_pin  # noqa: E402

OUT = Path(__file__).resolve().parent / "results" / "split_months.json"
HORIZONS = (21, 63, 126, 252)


def trading_days() -> list[date]:
    path = paths.must_exist(paths.raw("yfinance", "SPY", "SPY.jsonl"))
    days = sorted(date.fromisoformat(json.loads(line)["date"])
                  for line in path.read_text(encoding="utf-8").splitlines() if line.strip())
    if len(days) != len(set(days)):
        raise SystemExit("the saved SPY file holds a date twice")
    return days


def main() -> int:
    days = trading_days()
    grid = calendar.month_grid(days)
    table = calendar.split_table(days, HORIZONS)

    by_name: dict = {}
    for month in grid:
        by_name.setdefault(calendar.split_of_month(month.label), []).append(month)
    crossings = {}
    for h in HORIZONS:
        crossings[h] = [m.label for m in grid
                        if (calendar.place(m, h, days)["dropped"] or "").startswith("crosses")]
    unfinished = {h: [m.label for m in grid if calendar.place(m, h, days)["dropped"] == "not finished"]
                  for h in HORIZONS}

    out = {
        "run": engine_pin.stamp(),
        "trading_days": {"first": days[0].isoformat(), "last": days[-1].isoformat(), "n": len(days),
                         "source": "dates of research/data/raw/yfinance/SPY/SPY.jsonl"},
        "months_by_name": {name: {"n": len(months), "first": months[0].label, "last": months[-1].label,
                                  "first_entry": months[0].entry.isoformat(),
                                  "last_entry": months[-1].entry.isoformat()}
                           for name, months in by_name.items()},
        "months_that_count": {name: {str(h): n for h, n in table[name].items()}
                              for name in ("discovery", "validation", "lockbox")},
        "dropped": {str(h): reasons for h, reasons in table["dropped"].items()},
        "months_dropped_at_a_boundary": {str(h): labels for h, labels in crossings.items()},
        "months_not_finished": {str(h): labels for h, labels in unfinished.items()},
        "boundary_closes": {"validation_first_entry": by_name["validation"][0].entry.isoformat(),
                            "lockbox_first_entry": by_name["lockbox"][0].entry.isoformat()},
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    from research.lab import results  # noqa: E402  (the one door for a result file: it never writes over an earlier run)
    results.write_new(OUT, out)
    guard.assert_scratch(paths.scratch_db())

    print(f"trading days: {days[0]} to {days[-1]} ({len(days)})")
    for name, info in out["months_by_name"].items():
        print(f"{name:11s} {info['first']} to {info['last']}  {info['n']} months by name")
    print("months that count, by holding period (trading days):")
    for name in ("discovery", "validation", "lockbox"):
        print(f"  {name:11s} " + "  ".join(f"{h}: {table[name][h]}" for h in HORIZONS))
    for h in HORIZONS:
        print(f"  dropped at {h}: {table['dropped'][h]}  boundary months: {crossings[h]}")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
