"""
Survivorship, stage 1 (registry WS00-U0, WS00-U1): membership by date.

For each index and each as-of date of its validation grid:
- rebuild the members on that date from the public change log;
- check the rebuilt company count against the registered tolerance;
- count today's names that were not yet members (look-ahead), and members that
  are missing from today's list, by why they left.

Anchor: the project's own list files (engine/data/sp500.txt, sp400.txt), which
are the lists the platform applies to every past date. They were refreshed on
17 Nov 2026, so log entries after that date are not undone.

Writes results/membership_stage1.json and the membership tables to
research/data/panels/phase0/membership_<index>.parquet.

Run from the repo root:
    python research/workstreams/ws-00/membership_stage1.py 2026-12-02
"""
from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, ".")

import pandas as pd  # noqa: E402

from research.lab0 import manifest, membership  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw"
PANELS = ROOT / "data" / "panels" / "phase0"
ENGINE_DATA = ROOT.parent / "engine" / "data"

LIST_DATE = date(2026, 11, 17)           # last refresh of both list files (git log)
STEP, HORIZON = 30, 91
TARGET = {"sp500": 500, "sp400": 400}
TOLERANCE = {"sp500": 5, "sp400": 12}    # registry WS00-U0
MAX_FAILING_SHARE = 0.20
# Second share classes of one company: the index counts companies, the log
# counts tickers. (Under Armour is one "UA/UAA" key in the S&P 400 log.)
SECOND_CLASSES = {"GOOG", "FOX", "NWS", "DISCK", "UA"}
OTHER = {"sp500": "sp400", "sp400": "sp500"}


def project_list(name: str) -> set[str]:
    path = ENGINE_DATA / f"{name}.txt"
    return {line.strip().upper() for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.startswith("#")}


def dash(ticker: str | None) -> str | None:
    """Project files write class shares with a dash (BRK-B); the pages use a dot."""
    return ticker.replace(".", "-") if ticker else None


def extra_changes(index: str) -> list[membership.Change]:
    """Changes the public log does not have, each with its evidence
    (extra_changes.csv). Found by cross-checks, never by looking at returns."""
    with open(HERE / "extra_changes.csv", encoding="utf-8", newline="") as handle:
        return [membership.Change(date.fromisoformat(r["date"]), r["added"] or None, r["added_name"] or None,
                                  r["removed"] or None, r["removed_name"] or None, r["reason"])
                for r in csv.DictReader(handle) if r["index"] == index]


def load_log(wikitext: str, aliases: list[membership.Alias],
             extra: list[membership.Change] = ()) -> tuple[list[membership.Change], list[str], list]:
    changes, unread = membership.parse_changes(wikitext, with_unread=True)
    changes = [membership.Change(c.date, dash(c.added), c.added_name, dash(c.removed), c.removed_name, c.reason)
               for c in changes] + list(extra)
    changes, unused = membership.canonicalise(changes, aliases, with_unused=True)
    return changes, unread, unused


def load_aliases(index: str) -> list[membership.Alias]:
    with open(HERE / "aliases.csv", encoding="utf-8", newline="") as handle:
        return [membership.Alias(ticker=r["ticker"], canonical=r["canonical"],
                                 on=date.fromisoformat(r["on"]) if r["on"] else None, side=r["side"] or None)
                for r in csv.DictReader(handle) if r["index"] == index]


def grid(start: date, end: date) -> list[date]:
    last = min(end, date.today() - timedelta(days=HORIZON))
    out, current = [], start
    while current <= last:
        out.append(current)
        current += timedelta(days=STEP)
    return out


def why_left(reason: str, promoted: bool) -> str:
    text = reason.lower()
    if any(w in text for w in ("bankrupt", "chapter 11", "fdic", "receivership", "liquidat", "delist", "failed")):
        return "failed or delisted"
    if any(w in text for w in ("acquire", "acquisition", "merge", "purchased", "taken private", "bought", "buyout")):
        return "taken over or merged"
    if "spin" in text:
        return "spin-off or restructuring"
    if "market cap" in text:
        return "moved up to the S&P 500" if promoted else "moved to a smaller index"
    return "other or not stated"


def main(snapshot_date: str) -> int:
    snapshot = RAW / "prod_snapshot" / snapshot_date
    wiki = RAW / "wikipedia" / snapshot_date
    if problems := manifest.verify(wiki):
        print("wikipedia files changed since they were recorded:", problems)
        return 1
    stored = {r["cache_key"].split(":")[1]: json.loads(r["value_json"])
              for r in manifest.read_rows(snapshot, "api_cache.universe_validation")}
    pages = {"sp500": (wiki / "sp500_changes.wikitext").read_text(encoding="utf-8"),
             "sp400": (wiki / "sp400.wikitext").read_text(encoding="utf-8")}
    today = {name: project_list(name) for name in TARGET}
    logs, parse_notes = {}, {}
    for name in TARGET:
        changes, unread, unused = load_log(pages[name], load_aliases(name), extra_changes(name))
        logs[name] = [c for c in changes if c.date <= LIST_DATE]
        parse_notes[name] = {"rows_read": len(changes), "rows_unread": len(unread),
                             "first": min(c.date for c in changes).isoformat(),
                             "last": max(c.date for c in changes).isoformat(),
                             "after_list_date": [(c.date.isoformat(), c.added, c.removed)
                                                 for c in changes if c.date > LIST_DATE],
                             "unused_aliases": [a.ticker for a in unused]}

    def members(name: str, as_of: date) -> tuple[set[str], list[str]]:
        return membership.members_on(as_of, today[name], logs[name])

    out, tables = {}, {}
    for name in TARGET:
        start = date.fromisoformat(stored[name]["window_start"])
        end = date.fromisoformat(stored[name]["window_end"])
        dates = grid(start, end)
        added_to_500 = {c.added: c.date for c in logs["sp500"] if c.added}
        per_date, rows = [], []
        ever_missing: dict[str, str] = {}
        ever_early: set[str] = set()
        for as_of in dates:
            then, problems = members(name, as_of)
            other_then, _ = members(OTHER[name], as_of)
            companies = len(then - SECOND_CLASSES)
            early = today[name] - then                      # today's names, not yet members
            missing = then - today[name]                    # members then, absent today
            reasons = Counter()
            for key in missing:
                left = min((c for c in logs[name] if c.removed == key and c.date > as_of),
                           key=lambda c: c.date, default=None)
                promoted = bool(left and name == "sp400" and key in added_to_500
                                and abs((added_to_500[key] - left.date).days) <= 10)
                reason = why_left(left.reason, promoted) if left else "no removal row found"
                reasons[reason] += 1
                ever_missing[key] = reason
            ever_early |= early
            per_date.append({
                "date": as_of.isoformat(), "tickers": len(then), "companies": companies,
                "deviation": companies - TARGET[name],
                "within_tolerance": abs(companies - TARGET[name]) <= TOLERANCE[name],
                "problems": problems,
                "today_not_yet_members": len(early),
                "of_which_in_the_other_index_then": len(early & other_then),
                "members_missing_today": len(missing), "missing_by_reason": dict(reasons),
            })
            rows += [{"date": as_of, "universe": name, "key": key, "in_universe": True,
                      "in_todays_list": key in today[name]} for key in sorted(then)]
        tables[name] = pd.DataFrame(rows)
        failing = [d["date"] for d in per_date if not d["within_tolerance"]]
        first, last = per_date[0], per_date[-1]
        out[name] = {
            "window": [start.isoformat(), end.isoformat()], "n_dates": len(dates),
            "todays_list": len(today[name]), "log": parse_notes[name],
            "tolerance": TOLERANCE[name], "dates_outside_tolerance": failing,
            "reliable": len(failing) / len(dates) <= MAX_FAILING_SHARE,
            "deviation_range": [min(d["deviation"] for d in per_date), max(d["deviation"] for d in per_date)],
            "distinct_problems": sorted({p for d in per_date for p in d["problems"]}),
            "first_date": first, "last_date": last,
            "distinct_today_names_ever_not_yet_members": len(ever_early),
            "distinct_members_ever_missing_today": len(ever_missing),
            "ever_missing_by_reason": dict(Counter(ever_missing.values())),
            "per_date": per_date,
        }
        print(f"\n=== {name}: {len(dates)} dates {dates[0]} -> {dates[-1]} ===")
        print(f"log: {parse_notes[name]}")
        print(f"company count deviation from {TARGET[name]}: {out[name]['deviation_range']} "
              f"(tolerance {TOLERANCE[name]}); dates outside tolerance: {len(failing)} of {len(dates)}")
        print(f"unresolved log problems: {out[name]['distinct_problems'] or 'none'}")
        for label, d in (("first date", first), ("last date", last)):
            print(f"{label} {d['date']}: {d['companies']} companies | today's names not yet members "
                  f"{d['today_not_yet_members']} ({d['of_which_in_the_other_index_then']} were in the other "
                  f"index) | members missing from today's list {d['members_missing_today']} {d['missing_by_reason']}")
        print(f"over the window: {len(ever_early)} of today's {len(today[name])} names were not members on at "
              f"least one date; {len(ever_missing)} past members are missing from today's list "
              f"{out[name]['ever_missing_by_reason']}")

    PANELS.mkdir(parents=True, exist_ok=True)
    for name, table in tables.items():
        table.to_parquet(PANELS / f"membership_{name}.parquet", index=False)
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "membership_stage1.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
