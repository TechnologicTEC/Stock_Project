"""Check the files of the names pulled with --later (the names that joined an
index only after August 2021; the owner's go of 4 Dec 2026).

For each: its bars' first and last day; whether its raw and split closes equal
the ones Phase 0 saved for the same name on every shared day (the same company
as Phase 0 priced); and whether its three files hold the same days.

DATES AND SAME-DAY COMPARISONS ONLY. No two days' closes are compared, so no
price change and no return is read.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/check_prices_later.py
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab import paths  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import json  # noqa: E402
from collections import Counter  # noqa: E402
from pathlib import Path  # noqa: E402

from research.lab import engine_pin  # noqa: E402
from research.lab0 import past_prices  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "check_prices_later.json"
PULL = HERE / "results" / "pull_prices_later.json"


def load(*parts: str, key: str) -> dict | None:
    path = paths.raw("alpaca", *parts) / f"{past_prices.file_stem(key)}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None


def main() -> int:
    raw_folder = paths.must_exist(paths.raw("alpaca", "phase1_2016", "raw"))
    keys = []
    for path in sorted(raw_folder.glob("*.json")):
        payload = json.loads(path.read_text(encoding="utf-8"))
        if payload.get("pulled_utc"):                       # only the --later run stamps its files
            keys.append(payload["key"])
    problems, firsts, lasts, differ, no_phase0 = [], Counter(), Counter(), {}, []
    asked = {"with_an_as_of_day": 0, "by_todays_ticker": 0}
    for key in keys:
        raw = load("phase1_2016", "raw", key=key)
        split = load("phase1_2016", "split", key=key)
        adjusted = load("phase1_2016", "all", key=key)
        if not raw["rows"]:
            problems.append(f"{key}: no bars")
            continue
        asked["with_an_as_of_day" if raw["asof"] else "by_todays_ticker"] += 1
        days = [row[0] for row in raw["rows"]]
        if [row[0] for row in split["rows"]] != days or [row[0] for row in adjusted["rows"]] != days:
            problems.append(f"{key}: its three files do not hold the same days")
        firsts[days[0]] += 1
        lasts[days[-1]] += 1
        old = load("raw_and_split", key=key)
        if old is None:
            no_phase0.append(key)
            continue
        if old["symbol"] != raw["symbol"] or old.get("asof") != raw["asof"]:
            problems.append(f"{key}: not asked as Phase 0 asked ({old['symbol']} {old.get('asof')} against {raw['symbol']} {raw['asof']})")
        old_rows = {d: (r, s) for d, r, s in old["rows"]}
        new_raw = {d: c for d, c, _ in raw["rows"]}
        new_split = {d: c for d, c in split["rows"]}
        shared = [d for d in old_rows if d in new_raw]
        n = sum(old_rows[d][0] != new_raw[d] or old_rows[d][1] != new_split[d] for d in shared)
        if n or not shared:
            differ[key] = {"shared_days": len(shared), "days_that_differ": n}
    pull = json.loads(PULL.read_text(encoding="utf-8"))
    out = {"run": engine_pin.stamp(), "names": len(keys), "asked": asked,
           "pull": {k: pull[k] for k in ("calls_made", "minutes", "started_utc", "finished_utc", "errors")},
           "first_bar_days": dict(firsts.most_common(8)), "names_whose_first_bar_is_2016_01_04": firsts.get("2016-01-04", 0),
           "last_bar_days": dict(lasts.most_common(8)),
           "names_whose_closes_differ_from_phase0_on_shared_days": differ, "names_with_no_phase0_file": no_phase0,
           "problems": problems}
    from research.lab import results  # noqa: E402  (the one door for a result file: it never writes over an earlier run)
    results.write_new(OUT, out)
    guard.assert_scratch(paths.scratch_db())
    print(f"names pulled with --later: {len(keys)} | asked: {asked}")
    print(f"first bar on 2016-01-04: {firsts.get('2016-01-04', 0)}; other first days: {len(firsts) - 1} "
          f"(a name that listed later starts later) | last bar days: {dict(lasts.most_common(5))}")
    print(f"closes differ from Phase 0's on shared days: {len(differ)} {dict(list(differ.items())[:10])}")
    print(f"no Phase 0 file: {no_phase0} | problems ({len(problems)}): {problems[:10]}")
    print(f"wrote {OUT}")
    return 0 if not problems and not differ else 2


if __name__ == "__main__":
    raise SystemExit(main())
