"""The 403 differences between the returns from events and the fully adjusted
series, SORTED INTO KINDS. NOTHING IS FIXED. (the owner, 8 Dec 2026: "Sort them
into kinds, do not fix them: each of the 47 names off by a point or more, and
the 37 small ones by kind with a few examples"; and that afternoon: "Step 3:
yes, while the gate is open: the sorting ...".) Written and committed before
it is run.

WHAT IS SORTED. The rows event_returns_check.py found to differ
(results/event_returns_check.json: 235 rows of the S&P 500 panel and 168 of
the S&P 400 panel, entered from 1 September 2021, at 21 trading days). They
are found again here by the check's own rule, on the same files. If the rows
or the names found are not the check's (235 and 47; 168 and 37), STOP:
nothing is sorted.

HOW A ROW IS SORTED: BY DAY, MECHANICALLY. NO CAUSE IS CLAIMED AND NO COMPANY
IS NAMED BEYOND ITS KEY. A kind below is a label for sorting, not a finding.
Inside one stretch the fully adjusted close is the close as traded times a
factor that changes only on the day of an event. So for each traded day d of
the hold after the entry day:
  THE ADJUSTED SERIES' STEP  (adjusted[d] / traded[d]) / (adjusted[d-1] /
                             traded[d-1]): what the adjusted series
                             multiplies a holder's stake by on day d
  THE LISTED STEP            what the lab's lists multiply it by on day d, by
                             the rule of research.lab.event_returns: a split's
                             factor, 1 / (1 - D / P) for a dividend, one over
                             the factor for a spin-off
A step is "none" when it is 1 within what rounding the two adjusted closes to
a cent allows, (0.005 / adjusted[d] + 0.005 / adjusted[d-1]), taken one and a
half times. Each day of the hold then reads one of:
  agree                                   both step, to the same size
  THE SERIES STEPS, NOTHING LISTED        by under 1%, by 1% to 10%, by 10% or more
  LISTED, THE SERIES DOES NOT STEP        with what is listed: a dividend, a
                                          split, a spin-off (the engine's
                                          factor or Alpaca's own)
  BOTH STEP, BY DIFFERENT SIZES           with what is listed
A row's kind is the set of what its days read, leaving "agree" out. A row
with no such day is "NO ONE DAY: the gap is spread over the hold".

WHAT IS WRITTEN. For every differing row: the key, the index, the entry and
exit days, the two returns, the gap, and each day that does not agree with
its two steps and what is listed on it. For every name: its rows, its largest
gap, its kinds, and the distinct days behind them. The names are given in two
groups, as he asked: those off by a point or more on some row, each one
listed; and the smaller ones, by kind with examples.

THE LOCK. Rows entered before 1 September 2021 are dropped as the files are
read, as in the check. No return dated before then is computed.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/event_returns_sort.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import event_returns_check as check  # noqa: E402  (starts on the scratch database; the check's own constants and days)

import csv  # noqa: E402
import json  # noqa: E402
from bisect import bisect_left  # noqa: E402
from collections import Counter  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import calendar, engine_pin, event_returns, locks, paths, prices, pull, results, returns, split_lists  # noqa: E402
from research.lab0 import guard  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "event_returns_sort.json"
CHECKED = HERE / "results" / "event_returns_check.json"
A_POINT = 1.0                    # percentage points: "off by a point or more"
MARGIN = 1.5


def size_of(step: float) -> str:
    off = abs(step - 1.0)
    return "by under 1%" if off < 0.01 else "by 1% to 10%" if off < 0.10 else "by 10% or more"


def day_readings(got: dict, stretch: dict, entry, exit_day) -> list[dict]:
    """Every day of the hold on which the adjusted series' step and the listed step do not agree."""
    adjusted, raw = stretch["closes"], got["raw"]
    days = [day for day in adjusted.index if entry <= day <= exit_day and day in raw.index]
    split_on, spin_on = dict(got["splits"]), dict(got["spin_offs"])
    dividend_on: dict = {}
    for day, cash in got["dividends"]:
        dividend_on[day] = dividend_on.get(day, 0.0) + float(cash)
    out = []
    for before, day in zip(days, days[1:]):
        series_step = (float(adjusted[day]) / float(raw[day])) / (float(adjusted[before]) / float(raw[before]))
        allowed = MARGIN * (0.005 / float(adjusted[day]) + 0.005 / float(adjusted[before]))
        listed_step, what = 1.0, []
        if day in split_on:
            listed_step *= float(split_on[day])
            what.append("a split")
        if day in dividend_on:
            close_before = float(raw[before]) / float(split_on.get(day, 1.0))
            listed_step /= 1.0 - dividend_on[day] / close_before
            what.append("a dividend")
        if day in spin_on:
            listed_step /= float(spin_on[day])
            what.append("a spin-off (Alpaca's own factor)" if day in got["alpacas_own"] else "a spin-off (the engine's factor)")
        series_moves, listed_moves = abs(series_step - 1.0) > allowed, bool(what)
        if not series_moves and not listed_moves:
            continue
        if series_moves and listed_moves and abs(series_step - listed_step) <= allowed * max(series_step, listed_step):
            continue                                                         # agree
        if series_moves and not listed_moves:
            reads = f"THE SERIES STEPS, NOTHING LISTED ({size_of(series_step)})"
        elif listed_moves and not series_moves:
            reads = f"LISTED, THE SERIES DOES NOT STEP ({' and '.join(what)})"
        else:
            reads = f"BOTH STEP, BY DIFFERENT SIZES ({' and '.join(what)})"
        out.append({"day": day.isoformat(), "reads": reads, "the_series_step": round(series_step, 6), "the_listed_step": round(listed_step, 6),
                    "listed": what, "dividend_a_share": dividend_on.get(day)})
    return out


def main() -> int:
    files = prices.default_files()
    days = calendar.covered(check.trading_days(), last_price_day=prices.last_price_day(files))
    fixes = split_lists.read_fixes(files.fixes)
    engine_factors = prices.spin_off_factors(files.spin_off_factors)
    saved = json.loads(paths.must_exist(paths.raw("alpaca", "corporate_actions", check.DIVIDENDS)).read_text(encoding="utf-8"))
    dividends = event_returns.dividends_by_symbol(saved["rows"])
    with open(HERE.parent / "ws-00" / "past_members.csv", encoding="utf-8", newline="") as handle:
        ticker_of = {row["key"]: row["ticker"] for row in csv.DictReader(handle)}
    known = json.loads(CHECKED.read_text(encoding="utf-8"))["by_index"]
    wanted = {index: set(known[index]["differences_by_name"]) for index in known}

    loaded: dict[str, dict] = {}

    def name(key: str) -> dict:
        if key not in loaded:
            spin = event_returns.spin_off_factors(fixes.get(key, []), engine=engine_factors.get(key, {}))
            symbol = ticker_of.get(key, key)
            loaded[key] = {"stretches": prices.stretches_for(key, files), "raw": pd.Series({day: close for day, close, _ in prices.own_bars(key, files)}),
                           "splits": prices.share_splits(key, files), "spin_offs": spin["factors"], "alpacas_own": set(spin["from_alpacas_own_series"]),
                           "dividends": dividends.get(symbol, []), "dividend_symbol": symbol, "dividends_listed_under_the_symbol": len(dividends.get(symbol, []))}
        return loaded[key]

    rows, found = [], {}
    for index in ("sp500", "sp400"):
        panel = pd.read_parquet(paths.must_exist(paths.panels("phase0", f"panel_M_{index}.parquet")))
        panel["entry"] = panel["entry"].map(check.the_day)
        panel = panel[(panel["entry"] >= locks.LOCK_DATE) & panel["key"].isin(wanted[index])]      # only the names the check found to differ
        n = 0
        for key, entry in zip(panel["key"], panel["entry"]):
            got = name(key)
            door = returns.forward_return(got["stretches"], entry, check.HORIZON, days, universe=index, purpose=check.PURPOSE)
            if door["return_pct"] is None:
                continue
            exit_day = days[bisect_left(days, entry) + check.HORIZON]
            stretch = next((s for s in got["stretches"] if entry in s["closes"].index), None)
            if stretch is None or exit_day not in stretch["closes"].index:
                continue
            try:
                built = event_returns.total_return(got["raw"], entry, exit_day, dividends=got["dividends"], splits=got["splits"], spin_offs=got["spin_offs"])
            except ValueError:
                continue
            if built is None:
                continue
            a, b = float(stretch["closes"][entry]), float(stretch["closes"][exit_day])
            allowed = (0.005 / a + 0.005 / b) * (1 + abs(door["return_pct"]) / 100.0) * 100.0 + check.ON_TOP
            gap = abs(built - door["return_pct"])
            if gap <= allowed:
                continue
            readings = day_readings(got, stretch, entry, exit_day)
            kind = " + ".join(sorted({reading["reads"] for reading in readings})) or "NO ONE DAY: the gap is spread over the hold"
            rows.append({"index": index, "key": key, "entry": entry.isoformat(), "exit": exit_day.isoformat(), "the_door": round(door["return_pct"], 4),
                         "from_events": round(built, 4), "gap": round(gap, 4), "allowed": round(allowed, 4), "kind": kind, "days": readings})
            n += 1
        found[index] = {"rows": n, "names": len({row["key"] for row in rows if row["index"] == index})}
        theirs = {"rows": sum(item["rows"] for item in known[index]["differences_by_name"].values()), "names": known[index]["names_that_differ"]}
        print(f"{index}: differing rows found again {found[index]} | the check's {theirs}", flush=True)
        if found[index] != theirs:
            print("STOP: the rows found are not the check's. Nothing is sorted.")
            return 2

    by_name: dict[tuple, dict] = {}
    for row in rows:
        item = by_name.setdefault((row["index"], row["key"]), {"index": row["index"], "key": row["key"], "rows": 0, "largest": 0.0, "kinds": Counter(),
                                                               "first_entry": row["entry"], "last_entry": row["entry"], "days": {}})
        item["rows"] += 1
        item["largest"] = max(item["largest"], row["gap"])
        item["kinds"][row["kind"]] += 1
        item["last_entry"] = max(item["last_entry"], row["entry"])
        for reading in row["days"]:
            item["days"].setdefault(reading["day"], {k: reading[k] for k in ("reads", "the_series_step", "the_listed_step", "listed", "dividend_a_share")})
    names = []
    for (index, key), item in by_name.items():
        got = loaded[key]
        names.append({**item, "kinds": dict(item["kinds"]), "distinct_days": len(item["days"]), "days": dict(sorted(item["days"].items())),
                      "dividends_matched_by_the_symbol": got["dividend_symbol"], "dividends_listed_under_that_symbol": got["dividends_listed_under_the_symbol"]})
    names.sort(key=lambda item: -item["largest"])
    big = [item for item in names if item["largest"] >= A_POINT]
    small = [item for item in names if item["largest"] < A_POINT]

    def tally(group: list[dict]) -> dict:
        kinds = Counter()
        for item in group:
            for kind, count in item["kinds"].items():
                kinds[kind] += count
        return dict(kinds.most_common())

    by_kind_names: dict[str, list] = {}
    for item in names:
        main_kind = max(item["kinds"], key=item["kinds"].get)
        by_kind_names.setdefault(main_kind, []).append(f"{item['key']} ({item['index']}, {item['rows']} rows, largest {item['largest']})")
    result = {
        "run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
        "what_this_is": "the differing rows of event_returns_check.json sorted into kinds by day, mechanically; a kind is a label for sorting, "
                        "not a finding; nothing is fixed",
        "found_again": found, "rows": len(rows), "names": len(names),
        "rows_by_kind": dict(Counter(row["kind"] for row in rows).most_common()),
        "names_off_by_a_point_or_more": {"names": len(big), "rows": sum(item["rows"] for item in big), "rows_by_kind": tally(big), "each": big},
        "smaller_names": {"names": len(small), "rows": sum(item["rows"] for item in small), "rows_by_kind": tally(small), "each": small},
        "names_by_their_main_kind": by_kind_names, "each_row": rows,
    }
    results.write_new(OUT, result, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"rows {len(rows)} | names {len(names)}: {len(big)} off by a point or more ({result['names_off_by_a_point_or_more']['rows']} rows), "
          f"{len(small)} smaller ({result['smaller_names']['rows']} rows)")
    for kind, count in result["rows_by_kind"].items():
        print(f"   {count:4d} rows  {kind}")
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
