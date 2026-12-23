"""Do the total returns built from events agree with the fully adjusted series?
(Plan task 2.17: "on names with no event between the two pulls it equals the
adjusted-series return to rounding, and every difference is listed".) A DATA
CHECK with no pass mark: what differs is listed for reading. Written and
committed before it is run.

WHAT IS COMPARED. Every row of Phase 0's two monthly panels entered on or
after 1 September 2021, at 21 trading days, asked two ways on the lab's own
files:
  THE DOOR    research.lab.returns.forward_return on the name's fully
              adjusted closes (what every lab return is today)
  FROM EVENTS research.lab.event_returns.total_return on the closes as
              traded, with Alpaca's saved list of cash dividends (by the
              name's symbol), what scales a share count
              (research.lab.prices.share_splits) and the spin-off factors
              (the engine's where the first close was pulled; Alpaca's own,
              one over the listed factor, for the spin-offs left "as is")

A row is compared only where the door gives a return, the name has its own
bar on the entry day and on the exit day, and both lie in one stretch (no
join is crossed and the name is not gone inside the hold). Every other row is
counted by its reason.

"THE SAME TO ROUNDING": the two differ by no more than rounding the two
adjusted closes to a cent allows, worked out for each row:
  (0.005 / the adjusted entry close + 0.005 / the adjusted exit close)
  x (1 + |return| / 100) x 100 percentage points, and one hundredth of a
  point on top for the closes as traded and the dividend's own rounding.
A row beyond that is a DIFFERENCE. Differences are counted by whether the
hold holds an event (a dividend, a split, a spin-off) and listed by name with
the largest. Nothing is corrected.

SAID BESIDE THE RESULT (the owner, decision C): for the 23 spin-offs left "as is"
the factor is Alpaca's own, so on those days this compares Alpaca with
itself. And a dividend is matched by symbol: a ticker that passed to another
company carries the other company's dividends.

THE LOCK. Rows entered before 1 September 2021 are dropped as the files are
read. No return dated before then is computed.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/event_returns_check.py
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab import paths  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import csv  # noqa: E402
import json  # noqa: E402
from bisect import bisect_left  # noqa: E402
from collections import Counter  # noqa: E402
from datetime import date  # noqa: E402
from pathlib import Path  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import calendar, engine_pin, event_returns, locks, prices, results, returns, split_lists  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "event_returns_check.json"
HORIZON = 21
PURPOSE = "existing_score"
ON_TOP = 0.01                    # percentage points, for the closes as traded and the dividend's own rounding
DIVIDENDS = "cash_dividends_2016-01-01_to_2026-11-30.json"


def the_day(value) -> date:
    return value if type(value) is date else date.fromisoformat(str(value)[:10])


def trading_days() -> list[date]:
    path = paths.must_exist(paths.raw("yfinance", "SPY", "SPY.jsonl"))
    return sorted(date.fromisoformat(json.loads(line)["date"]) for line in path.read_text(encoding="utf-8").splitlines() if line.strip())


def main() -> int:
    files = prices.default_files()
    days = calendar.covered(trading_days(), last_price_day=prices.last_price_day(files))
    fixes = split_lists.read_fixes(files.fixes)
    engine_factors = prices.spin_off_factors(files.spin_off_factors)
    saved = json.loads(paths.must_exist(paths.raw("alpaca", "corporate_actions", DIVIDENDS)).read_text(encoding="utf-8"))
    dividends = event_returns.dividends_by_symbol(saved["rows"])
    with open(HERE.parent / "ws-00" / "past_members.csv", encoding="utf-8", newline="") as handle:
        ticker_of = {row["key"]: row["ticker"] for row in csv.DictReader(handle)}

    loaded: dict[str, dict | None] = {}

    def name(key: str) -> dict | None:
        if key not in loaded:
            try:
                stretches = prices.stretches_for(key, files)
                if not stretches:
                    loaded[key] = None
                else:
                    spin = event_returns.spin_off_factors(fixes.get(key, []), engine=engine_factors.get(key, {}))
                    loaded[key] = {"stretches": stretches, "raw": pd.Series({day: close for day, close, _ in prices.own_bars(key, files)}),
                                   "splits": prices.share_splits(key, files), "spin_offs": spin["factors"],
                                   "alpacas_own": set(spin["from_alpacas_own_series"]),
                                   "dividends": dividends.get(ticker_of.get(key, key), [])}
            except (ValueError, FileNotFoundError) as exc:
                loaded[key] = {"error": f"{type(exc).__name__}: {str(exc)[:140]}"}
        return loaded[key]

    out = {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run", "horizon_trading_days": HORIZON,
           "dividends_file": DIVIDENDS, "calendar": [days[0].isoformat(), days[-1].isoformat()], "by_index": {}}
    for index in ("sp500", "sp400"):
        panel = pd.read_parquet(paths.must_exist(paths.panels("phase0", f"panel_M_{index}.parquet")))
        panel["entry"] = panel["entry"].map(the_day)
        left_out = int((panel["entry"] < locks.LOCK_DATE).sum())
        panel = panel[panel["entry"] >= locks.LOCK_DATE]
        counts, not_compared = Counter(), Counter()
        differing: dict[str, dict] = {}
        largest = {"no event in the hold": 0.0, "an event in the hold": 0.0}
        for key, entry in zip(panel["key"], panel["entry"]):
            got = name(key)
            if got is None:
                not_compared["no price file in the lab"] += 1
                continue
            if "error" in got:
                not_compared["the lab could not load it"] += 1
                continue
            door = returns.forward_return(got["stretches"], entry, HORIZON, days, universe=index, purpose=PURPOSE)
            if door["return_pct"] is None:
                not_compared["the door gives no return: " + (door["why"] or "none")[:60]] += 1
                continue
            i = bisect_left(days, entry)
            exit_day = days[i + HORIZON]
            stretch = next((s for s in got["stretches"] if entry in s["closes"].index), None)
            if stretch is None or exit_day not in stretch["closes"].index:
                not_compared["no own bar on the entry day or the exit day in one stretch"] += 1
                continue
            try:
                built = event_returns.total_return(got["raw"], entry, exit_day, dividends=got["dividends"], splits=got["splits"],
                                                   spin_offs=got["spin_offs"])
            except ValueError as exc:
                not_compared["an event on a day with no bar: " + str(exc)[:50]] += 1
                continue
            if built is None:
                not_compared["no return from events"] += 1
                continue
            in_hold = [what for what, events in (("dividend", got["dividends"]), ("split", got["splits"]), ("spin-off", got["spin_offs"]))
                       if any(entry < day <= exit_day for day, _ in events)]
            kind = "an event in the hold" if in_hold else "no event in the hold"
            a, b = float(stretch["closes"][entry]), float(stretch["closes"][exit_day])
            allowed = (0.005 / a + 0.005 / b) * (1 + abs(door["return_pct"]) / 100.0) * 100.0 + ON_TOP
            gap = abs(built - door["return_pct"])
            if gap <= allowed:
                counts[f"the same to rounding, {kind}"] += 1
            else:
                counts[f"a difference, {kind}"] += 1
                largest[kind] = max(largest[kind], gap)
                item = differing.setdefault(key, {"rows": 0, "largest": 0.0, "first_entry": entry.isoformat(), "kinds": Counter(),
                                                  "alpacas_own_spin_off_in_a_hold": False})
                item["rows"] += 1
                item["largest"] = round(max(item["largest"], gap), 4)
                item["kinds"][", ".join(in_hold) or "no event"] += 1
                item["alpacas_own_spin_off_in_a_hold"] |= any(entry < day <= exit_day for day in got["alpacas_own"])
        for item in differing.values():
            item["kinds"] = dict(item["kinds"])
        out["by_index"][index] = {
            "rows": int(len(panel)), "rows_left_out_by_the_lock": left_out, "compared": int(sum(counts.values())), "counts": dict(counts),
            "not_compared": dict(not_compared), "largest_difference": {kind: round(value, 4) for kind, value in largest.items()},
            "names_that_differ": len(differing),
            "differences_by_name": dict(sorted(differing.items(), key=lambda pair: -pair[1]["largest"]))}
        print(f"{index}: rows {len(panel)} (left out by the lock {left_out}) | compared {sum(counts.values())} | {dict(counts)}")
        print(f"   not compared: {dict(not_compared)}")
        print(f"   largest difference: {out['by_index'][index]['largest_difference']} | names that differ: {len(differing)}")
        for key, item in list(out["by_index"][index]["differences_by_name"].items())[:20]:
            print(f"      {key:14s} rows {item['rows']:3d} largest {item['largest']:8.4f} first {item['first_entry']} {item['kinds']}"
                  + ("  (Alpaca's own spin-off factor in a hold)" if item["alpacas_own_spin_off_in_a_hold"] else ""))
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
