"""Check every answer of the earlier-ticker pull (plan task 2.8; HANDOFF step 1).

For each of the 24 requests (price_requests_earlier.csv):
  - did the two as-of days give one series;
  - does the first traded bar reach the name's first member month;
  - how the new piece sits against the first pull's file for the same name:
    the days they share, and whether the bars on those days are the same;
  - gaps of more than 30 days inside the new piece;
  - whether the rows of price_pieces.csv (which bars are the name's own, and
    how one piece meets the next) agree with the files;
  - how many member months before September 2021 now have an own traded bar
    at the entry day;
  - which 21-day holding periods contain a junction whose link is not ruled.

DATES, VOLUMES AND SAME-DAY COMPARISONS ONLY. The close of one day in one file
is compared with the close of the SAME day in another file. No two days'
closes are ever compared, so no price change and no return is read.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/check_prices_earlier.py
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab import paths  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import csv  # noqa: E402
import json  # noqa: E402
from bisect import bisect_left, bisect_right  # noqa: E402
from datetime import date, timedelta  # noqa: E402
from pathlib import Path  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import engine_pin, series  # noqa: E402
from research.lab0 import past_prices  # noqa: E402

HERE = Path(__file__).resolve().parent
REQUESTS = HERE / "price_requests_earlier.csv"
PIECES = HERE / "price_pieces.csv"
OUT = HERE / "results" / "check_prices_earlier.json"
FOLDER = {"earlier": "phase1_2016_earlier", "first": "phase1_2016"}
LOCK = "2021-09"                 # member months before this are the 2016-2021 test's
MAX_ENTRY_GAP_DAYS = 10          # research.lab0.returns: the entry must be a close within 10 days
GAP_DAYS = 30                    # the bankruptcy-gap rule (registry phase_1_decisions, bankruptcy_gaps)
HOLD = 21                        # trading days, the test's holding period


def load(piece: str, kind: str, key: str) -> dict | None:
    path = paths.raw("alpaca", FOLDER[piece], kind) / f"{past_prices.file_stem(key)}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None


def traded(payload: dict | None) -> dict:
    """{day text: (close, volume)} for days with volume above zero."""
    return {d: (c, v) for d, c, v in payload["rows"] if v and v > 0} if payload else {}


def read_csv(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def as_date(text: str) -> date | None:
    return date.fromisoformat(text) if text else None


def main() -> int:
    requests = read_csv(REQUESTS)
    pieces: dict[str, list[dict]] = {}
    for row in read_csv(PIECES):
        pieces.setdefault(row["key"], []).append(row)
    trading_days = sorted(date.fromisoformat(d) for d in traded(load("first", "raw", "AAPL")))

    months: dict[str, list[tuple[str, date, str]]] = {}          # key -> [(month, entry day, index)]
    for index in ("sp500", "sp400"):
        table = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet")))
        for month, entry, key in zip(table["month"], table["entry"], table["key"]):
            months.setdefault(key, []).append((month, pd.Timestamp(entry).date(), index))

    problems: list[str] = []
    rows, open_junctions, totals = [], [], {"member_months": 0, "priced": 0, "priced_by_the_new_piece": 0}
    for request in requests:
        key = request["key"]
        if key == "BMS":
            continue
        early_payload, first_payload = load("earlier", "raw", key), load("first", "raw", key)
        if early_payload is None:
            problems.append(f"{key}: no raw file from the earlier-ticker pull")
            continue
        early, first = traded(early_payload), traded(first_payload)
        early_days = sorted(date.fromisoformat(d) for d in early)
        first_days = sorted(date.fromisoformat(d) for d in first)
        mine = sorted(m for m in months.get(key, []) if m[0] < LOCK)
        fact = {"key": key, "asked": early_payload["symbol"], "answers": early_payload["answers"],
                "one_series": early_payload["one_series"],
                "new_piece": {"traded_bars": len(early_days), "first": early_days[0].isoformat(),
                              "last": early_days[-1].isoformat(),
                              "gaps_over_30_days": series.gaps(early_days, longer_than_days=GAP_DAYS)},
                "first_pull": {"traded_bars": len(first_days),
                               "first": first_days[0].isoformat() if first_days else None,
                               "last": first_days[-1].isoformat() if first_days else None},
                "against_the_first_pull": series.compared(early, first)}
        if early_payload["one_series"] is not True:
            problems.append(f"{key}: the two as-of answers are not one series")
        if mine and early_days[0] > mine[0][1]:
            problems.append(f"{key}: the first bar {early_days[0]} is after its first member month's entry {mine[0][1]}")
        fact["first_member_month"] = mine[0][0] if mine else None
        fact["reaches_the_first_member_month"] = bool(mine) and early_days[0] <= mine[0][1]

        # the name's own bars, piece by piece, as price_pieces.csv rules
        own: list[dict] = []
        for row in pieces.get(key, []):
            days = early_days if row["piece"] == "earlier" else first_days
            kept = series.own_days(days, not_before=as_date(row["not_before"]), not_after=as_date(row["not_after"]))
            for name in ("not_before", "not_after"):
                if row[name] and as_date(row[name]) not in days:
                    problems.append(f"{key}: {row['piece']} piece {name} {row[name]} is not a traded day of that file")
            if not kept:
                problems.append(f"{key}: the {row['piece']} piece has no own traded bar")
                continue
            own.append({"piece": row["piece"], "bars_are": row["bars_are"], "own_traded_bars": len(kept),
                        "first": kept[0], "last": kept[-1], "meets_next": row["meets_next"], "link": row["link"]})
        if not own:
            problems.append(f"{key}: no row in price_pieces.csv")
            continue
        own.sort(key=lambda piece: piece["first"])
        junctions = []
        for one, other in zip(own, own[1:]):
            if other["first"] <= one["last"]:
                problems.append(f"{key}: its pieces overlap ({one['last']} and {other['first']})")
            between = bisect_left(trading_days, other["first"]) - bisect_right(trading_days, one["last"])
            junction = {"key": key, "last_bar_before": one["last"].isoformat(), "first_bar_after": other["first"].isoformat(),
                        "calendar_days": (other["first"] - one["last"]).days, "trading_days_with_no_bar_between": between,
                        "meets_next": one["meets_next"], "link": one["link"]}
            if one["link"] not in ("never",) and between:
                problems.append(f"{key}: {between} trading day(s) with no bar between its pieces")
            if one["link"] == "never" and one["meets_next"] == "gap" and junction["calendar_days"] <= GAP_DAYS:
                problems.append(f"{key}: ruled a gap, but the pieces are {junction['calendar_days']} days apart")
            # 21-day holding periods of member months that contain this junction
            held = []
            for month, entry, index in mine:
                i = bisect_left(trading_days, entry)
                exit_day = trading_days[min(i + HOLD, len(trading_days) - 1)]
                if entry <= one["last"] and exit_day >= other["first"]:
                    held.append({"month": month, "index": index, "entry": entry.isoformat(), "exit": exit_day.isoformat()})
            junction["member_months_whose_21_day_hold_contains_it"] = held
            junctions.append(junction)
            if one["link"] == "not ruled":
                open_junctions.append(junction)
        fact["own_bars"] = [{**piece, "first": piece["first"].isoformat(), "last": piece["last"].isoformat()} for piece in own]
        fact["junctions"] = junctions

        # member months before September 2021 with an own traded bar at the entry day
        stretches = [(piece["piece"], series.own_days(early_days if piece["piece"] == "earlier" else first_days,
                                                     not_before=piece["first"], not_after=piece["last"])) for piece in own]
        priced, by_new, unpriced = 0, 0, []
        for month, entry, index in mine:
            hit = None
            for name, days in stretches:
                i = bisect_right(days, entry)
                if i and days[i - 1] >= entry - timedelta(days=MAX_ENTRY_GAP_DAYS):
                    hit = name
            if hit:
                priced += 1
                by_new += hit == "earlier"
            else:
                unpriced.append({"month": month, "index": index, "entry": entry.isoformat()})
        fact["member_months_before_2021_09"] = {"months": len(mine), "with_an_own_bar_at_entry": priced,
                                                "of_which_from_the_new_piece": by_new, "without": unpriced}
        totals["member_months"] += len(mine)
        totals["priced"] += priced
        totals["priced_by_the_new_piece"] += by_new
        rows.append(fact)

    # BMS: the adjusted series of the earlier piece must be the raw piece's days
    raw = load("first", "raw", "BMS")
    piece_days = [row[0] for row in raw["other_rows"]]
    bms = {"raw_piece_bars": len(piece_days), "first": piece_days[0], "last": piece_days[-1]}
    for kind in ("split", "all"):
        got = load("earlier", kind, "BMS")
        days = [row[0] for row in got["rows"]] if got else []
        bms[kind] = {"bars": len(days), "same_days_as_the_raw_piece": days == piece_days}
        if days != piece_days:
            problems.append(f"BMS: the {kind} series of the earlier piece does not have the raw piece's days")

    by_link: dict[str, int] = {}
    for fact in rows:
        for junction in fact["junctions"]:
            by_link[junction["link"]] = by_link.get(junction["link"], 0) + 1
    out = {"run": engine_pin.stamp(), "requests": len(requests), "checked": len(rows) + 1, "problems": problems,
           "member_months_before_2021_09": totals, "junctions_by_link": by_link,
           "junctions_not_ruled": open_junctions, "bms": bms, "names": rows}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    from research.lab import results  # noqa: E402  (the one door for a result file: it never writes over an earlier run)
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())

    for fact in rows:
        months_ = fact["member_months_before_2021_09"]
        print(f"{fact['key']:6s} asked {fact['asked']:5s} one series {fact['one_series']} | new piece "
              f"{fact['new_piece']['first']}..{fact['new_piece']['last']} | reaches first member month "
              f"({fact['first_member_month']}): {fact['reaches_the_first_member_month']} | member months "
              f"{months_['months']}, priced {months_['with_an_own_bar_at_entry']} ({months_['of_which_from_the_new_piece']} by the new piece)"
              + (f", NOT priced: {[m['month'] for m in months_['without']]}" if months_["without"] else ""))
        for junction in fact["junctions"]:
            held = junction["member_months_whose_21_day_hold_contains_it"]
            print(f"       junction {junction['last_bar_before']} -> {junction['first_bar_after']} "
                  f"({junction['calendar_days']} days, {junction['trading_days_with_no_bar_between']} trading days with no bar): "
                  f"{junction['meets_next']}, link {junction['link']}; holds containing it: {[h['month'] for h in held]}")
        for gap in fact["new_piece"]["gaps_over_30_days"]:
            print(f"       gap in the new piece: {gap}")
    print(f"\nBMS adjusted series of the earlier piece: {bms}")
    print(f"member months before 2021-09 across the 23 names: {totals}")
    print(f"junctions by link: {by_link}")
    print(f"problems ({len(problems)}):")
    for problem in problems:
        print(f"   {problem}")
    print(f"wrote {OUT}")
    return 0 if not problems else 2


if __name__ == "__main__":
    raise SystemExit(main())
