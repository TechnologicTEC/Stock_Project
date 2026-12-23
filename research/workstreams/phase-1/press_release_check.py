"""Check both change logs against S&P's own press releases, 2016 to August 2021
(the owner, 4 Dec 2026).

Reads the saved releases (press_release_fetch.py), takes each one's summary
table, and compares every S&P 500 and S&P 400 addition and deletion with the
change logs as this branch uses them (the public logs plus the rows added by
hand, each of which has its own evidence). Lists what a release has and the log
does not, what the log has and no release accounts for, and the matches the
two date differently.

A match is on a shared distinctive word within a week, so the lists are for a
person to read. Nothing here changes a log.

No price, score or return is read. No web page is fetched.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/press_release_check.py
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

from research.lab import engine_pin, press_releases  # noqa: E402
from research.lab import membership as lab_membership  # noqa: E402
from research.lab0 import membership  # noqa: E402

HERE = Path(__file__).resolve().parent
WS00 = HERE.parent / "ws-00"
OUT = HERE / "results" / "press_release_check.json"
WIKI_DATE = "2026-12-02"
PAGE = {"sp500": "sp500_changes.wikitext", "sp400": "sp400.wikitext"}
EXTRA_FILES = [WS00 / "extra_changes.csv", HERE / "extra_changes_2016_2021.csv"]
FIRST, LAST = date(2016, 1, 1), date(2021, 8, 31)       # changes that can move a month of the 2016-2021 test


def main() -> int:
    folder = paths.must_exist(paths.raw("spglobal_press", "releases"))
    wiki = paths.must_exist(paths.raw("wikipedia", WIKI_DATE))
    logs = {index: membership.parse_changes((wiki / PAGE[index]).read_text(encoding="utf-8"))
            + lab_membership.read_extra_changes(EXTRA_FILES, index) for index in PAGE}

    events, no_table, per_release = [], [], {}
    files = sorted(folder.glob("*.html"))
    for path in files:
        found = press_releases.read_summary(path.read_text(encoding="utf-8", errors="replace"))
        per_release[path.name] = len(found)
        if not found:
            no_table.append(path.name)
        for event in found:
            events.append({**event, "release": path.name})
    # One change is often announced twice (a date moved, or a reminder): keep each once.
    seen, unique = set(), []
    for event in events:
        mark = (event["index"], event["date"], event["action"], event["company"].lower())
        if mark not in seen:
            seen.add(mark)
            unique.append(event)

    for event in unique:                 # the comparison needs only the event itself
        event.setdefault("ticker", None)
    got = press_releases.compare(unique, logs, first=FIRST, last=LAST)
    by_index = {}
    for event in unique:
        if FIRST <= event["date"] <= LAST:
            by_index[event["index"]] = by_index.get(event["index"], 0) + 1
    out = {
        "run": engine_pin.stamp(), "window": [FIRST.isoformat(), LAST.isoformat()],
        "releases_read": len(files), "releases_with_no_summary_table": no_table,
        "events_in_all": len(events), "events_once_each": len(unique), "events_in_window_by_index": by_index,
        "log_rows_in_window": {index: sum(FIRST <= row.date <= LAST for row in rows) for index, rows in logs.items()},
        **{key: (value if not isinstance(value, list) else
                 [{k: (v.isoformat() if isinstance(v, date) else v) for k, v in row.items()} for row in value])
           for key, value in got.items()},
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    from research.lab import results  # noqa: E402  (the one door for a result file: it never writes over an earlier run)
    results.write_new(OUT, out)
    guard.assert_scratch(paths.scratch_db())

    print(f"releases read: {len(files)} | with no summary table: {len(no_table)}")
    for name in no_table:
        print(f"   no table: {name[:110]}")
    print(f"events: {len(events)} ({len(unique)} once each) | in the window, by index: {by_index}")
    print(f"log rows in the window: {out['log_rows_in_window']}")
    print(f"S&P 500 and S&P 400 events checked: {got['events_checked']} | matched: {got['matched']} "
          f"({len(got['matched_on_a_different_date'])} a few days apart, "
          f"{len(got['matched_more_than_a_week_apart'])} more than a week apart)")
    for row in got["matched_more_than_a_week_apart"]:
        print(f"   {row['days_apart']:2d} days apart: {row['index']} {row['action']:8s} {row['company'][:34]:34s} "
              f"release {row['release_date']}, log {row['log_date']} ({row['log_ticker']})")
    for label, key in (("IN A RELEASE, NOT IN THE LOG", "in_a_release_not_in_the_log"),
                       ("IN THE LOG, NOT IN A RELEASE", "in_the_log_not_in_a_release")):
        rows = out[key]
        for index in ("sp500", "sp400"):
            part = [row for row in rows if row["index"] == index]
            print(f"-- {label}, {index}: {len(part)}")
            for row in part:
                if key == "in_a_release_not_in_the_log":
                    print(f"   {row['date']} {row['action']:8s} {row['company'][:48]:48s} {row['release'][:44]}")
                else:
                    print(f"   {row['date']} {row['side']:8s} {row['ticker']:8s} {row['name'][:50]}")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
