"""Silgan's level check on the member-time jumps of the opposite fault (the owner,
7 Dec 2026: "the same level check on the 53 member-time jumps (as-traded
close falls by the jump's ratio while the adjusted close falls too); list
any that look like missing splits. Levels only."). A LIST; nothing is fixed.
Written and committed before it is run.

THE JUMPS: results/split_list_count.json, the opposite fault, within 10% of
a split-like ratio, with no listed event within 200 days, of a member at the
time (53).

THE CHECK, for a jump whose count goes to about R times the count before it
(R the nearest of 2, 3, 4, 5, 10 or an inverse). Among each key's own bars
from 30 days before the earlier count's day to 30 days after the later
count's: a DAY LOOKS LIKE A MISSING SPLIT when the close as traded on it is
within 20% of 1/R times the close as traded on the bar before, AND the
split-adjusted close shows the same step (within 20% of 1/R too). A real
split that the series knew of would leave the adjusted close level. (The 20%
is the figure the owner accepted for the count; here it is the lead's use of it.)

Also said for each jump: whether the key's price files cover the window at
all (a split of late 2015 is before the first bar).

Levels on two neighbouring days are compared, as he asked. No return is
stored or used for anything else. No call.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/missing_split_level_check.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")

from research.lab import paths  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import json  # noqa: E402
from datetime import date, timedelta  # noqa: E402

from research.lab import engine_pin, prices, results, split_lists  # noqa: E402
from research.lab0 import past_prices  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "missing_split_level_check.json"
COUNTED = HERE / "results" / "split_list_count.json"
AROUND_DAYS = 30
WITHIN = split_lists.WITHIN


def main() -> int:
    files = prices.default_files()
    jumps = [item for item in json.loads(COUNTED.read_text(encoding="utf-8"))["the_opposite_fault"]["each_within_20_percent"]
             if item["off"] <= split_lists.SPLIT_LIKE_WITHIN + 1e-9 and item["a_member_then"]]
    rows = []
    for item in jumps:
        lo = date.fromisoformat(item["before"]["on"]) - timedelta(days=AROUND_DAYS)
        hi = date.fromisoformat(item["after"]["on"]) + timedelta(days=AROUND_DAYS)
        want = 1.0 / item["nearest"]
        looks, covered = [], False
        for key in item["keys"]:
            own = {day: close for day, close, _ in prices.own_bars(key, files)}
            adjusted = {}
            for folder in (files.first, files.earlier):
                path = folder / "split" / f"{past_prices.file_stem(key)}.json"
                if path.is_file():
                    for row in json.loads(path.read_text(encoding="utf-8"))["rows"]:
                        adjusted.setdefault(date.fromisoformat(row[0]), row[1])
            days = sorted(day for day in own if lo <= day <= hi)
            covered = covered or (bool(days) and days[0] <= date.fromisoformat(item["before"]["on"]) + timedelta(days=AROUND_DAYS))
            for before, day in zip(days, days[1:]):
                if not own[before] or not adjusted.get(before) or not adjusted.get(day):
                    continue
                traded, adj = own[day] / own[before], adjusted[day] / adjusted[before]
                if abs(traded / want - 1.0) <= WITHIN and abs(adj / want - 1.0) <= WITHIN:
                    looks.append({"key": key, "day": day.isoformat(), "the_bar_before": before.isoformat(),
                                  "close_as_traded": [own[before], own[day]], "split_adjusted_close": [adjusted[before], adjusted[day]]})
        rows.append({**{field: item[field] for field in ("keys", "company", "source", "before", "after", "ratio", "nearest", "band")},
                     "the_price_files_cover_the_window": covered, "days_that_look_like_a_missing_split": looks})
    seen, listed = set(), []
    for row in rows:
        for look in row["days_that_look_like_a_missing_split"]:
            if (look["key"], look["day"]) not in seen:
                seen.add((look["key"], look["day"]))
                listed.append({**look, "the_count_goes": [row["before"]["value"], row["after"]["value"]], "ratio": row["ratio"]})
    out = {"run": engine_pin.stamp(), "what_this_is": "a list from levels; nothing is fixed and no filing has been read for these",
           "jumps_checked": len(rows), "with_price_files_over_the_window": sum(row["the_price_files_cover_the_window"] for row in rows),
           "jumps_with_a_day_that_looks_like_a_missing_split": sum(bool(row["days_that_look_like_a_missing_split"]) for row in rows),
           "look_like_missing_splits": sorted(listed, key=lambda look: look["day"]), "each": rows}
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"jumps checked {out['jumps_checked']} | price files cover the window {out['with_price_files_over_the_window']} | "
          f"with a day that looks like a missing split {out['jumps_with_a_day_that_looks_like_a_missing_split']}")
    for look in out["look_like_missing_splits"]:
        print(f"   {look['key']:6s} {look['day']} as traded {look['close_as_traded']} | split-adjusted {look['split_adjusted_close']} | "
              f"count {look['the_count_goes'][0]:,.0f} -> {look['the_count_goes'][1]:,.0f} (x{look['ratio']:.3f})")
    not_covered = sorted({'/'.join(row['keys']) for row in rows if not row['the_price_files_cover_the_window']})
    print(f"not covered by the price files (the jump is before the first bar or outside the key's own bars): {not_covered}")
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
