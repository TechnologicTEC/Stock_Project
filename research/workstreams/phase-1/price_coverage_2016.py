"""What the price pull gave: coverage of every index member on every month
before September 2021 (plan task 2.8; preparation for WS00-H2016 gate 2).

BAR DATES AND COUNTS ONLY. No return is computed, for any date. Closes are read
in one place only: to check that a name's new series equals the series Phase 0
saved, day for day, where the two overlap.

Each name is ONE series built by research.lab.series from its pieces: the first
pull's file, the earlier-ticker pull's where there is one (price_pieces.csv),
the rulings on which bars are the name's own (series_rulings.csv), and the
bankruptcy-gap rule (gone at the last bar before a gap of more than 30 days).

For each month and index: how many members have a traded bar at the entry day
(or within 10 days before it, the rule research.lab0.returns uses), and why the
others do not. For each name new to the lab: whether its bars run to the day
it left the index (research.lab0.past_prices.bars_cover_exit) and whether the
two as-of answers were one series.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/price_coverage_2016.py
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab import paths  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import csv  # noqa: E402
import json  # noqa: E402
from bisect import bisect_right  # noqa: E402
from datetime import date, timedelta  # noqa: E402
from pathlib import Path  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import engine_pin, series  # noqa: E402
from research.lab0 import past_prices  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "price_coverage_2016.json"
MEMBERSHIP = HERE / "results" / "membership_2016.json"
MAX_ENTRY_GAP_DAYS = 10          # research.lab0.returns: the entry must be a close within 10 days
LOCK_DAY = date(2021, 9, 1)      # gaps and joins before this day are the 2016-2021 test's
GATE = 0.90                      # WS00-H2016 gate (2): 90% of true members scored and priced


FOLDER = {"first": "phase1_2016", "earlier": "phase1_2016_earlier"}
GAP_DAYS = 30                    # the bankruptcy-gap rule (registry phase_1_decisions, bankruptcy_gaps)


def load(series: str, key: str, piece: str = "first") -> dict | None:
    path = paths.raw("alpaca", FOLDER[piece], series) / f"{past_prices.file_stem(key)}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None


RULINGS = HERE / "series_rulings.csv"
PIECES = HERE / "price_pieces.csv"
NO_RETURN = HERE / "no_return_months.csv"     # name-months ruled to have no return, each with its reason


def piece_rows() -> dict[str, list[dict]]:
    """How a name's bars are built from the pieces two pulls gave (each row with its evidence)."""
    out: dict[str, list[dict]] = {}
    with open(PIECES, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            out.setdefault(row["key"], []).append(row)
    return out


def rulings() -> dict[str, dict]:
    """Which bars are a name's own, where that had to be ruled on (each with its evidence)."""
    with open(RULINGS, encoding="utf-8", newline="") as handle:
        return {row["key"]: row for row in csv.DictReader(handle)}


def main() -> int:
    names = json.loads(MEMBERSHIP.read_text(encoding="utf-8"))["names_before_2021_09"]
    new = {row["key"]: row for row in names["new_names"]}
    keys = sorted(set(names["known_names"]) | set(new))

    series_files = {s: sum(load(s, key) is not None for key in keys) for s in ("raw", "split", "all")}
    ruled = rulings()
    pieced = piece_rows()
    days_by_key: dict[str, list[date]] = {}
    state: dict[str, str] = {}
    not_one_series, empty, phase0_mismatch = [], [], {}
    gone_at_a_gap, joins_not_ruled, joins_shown, joins_no_return = {}, {}, {}, {}
    phase0 = paths.raw("alpaca", "raw_and_split")
    for key in keys:
        raw = load("raw", key)
        if raw is not None and raw.get("one_series") is False and key not in pieced:
            not_one_series.append({"key": key, "answers": raw["answers"]})
            state[key] = "the two as-of answers are not one series"
            continue
        # One series per name, from its pieces and rulings, cut at every gap of more than 30 days.
        pieces = series.pieces_for(key, piece_rows=pieced.get(key, []), ruling=ruled.get(key),
                                   load=lambda piece, k: load("raw", k, piece))
        if not pieces:
            state[key] = "no price file"
            continue
        if not any(series.own_days(p["days"], not_before=p["not_before"], not_after=p["not_after"]) for p in pieces):
            empty.append(key)
            state[key] = "no traded bar"
            continue
        own = series.own_stretches(pieces, gap_days=GAP_DAYS)
        days_by_key[key] = [day for stretch in own for day in stretch["days"]]
        for stretch in own:
            where = {"last_bar": stretch["last"].isoformat(), "why": stretch["why"]}
            if stretch["ends"] == "gone" and stretch["why"].startswith("a gap") and stretch["last"] < LOCK_DAY:
                gone_at_a_gap.setdefault(key, []).append(where)
            elif stretch["ends"] == "not ruled":
                joins_not_ruled.setdefault(key, []).append(where)
            elif stretch["ends"] == "no return across":
                joins_no_return.setdefault(key, []).append(where)
            elif stretch["ends"] == "joins the next":
                joins_shown.setdefault(key, []).append(where)
        old_path = phase0 / f"{past_prices.file_stem(key)}.json"
        if old_path.is_file() and key not in pieced:     # the same company as Phase 0 priced? closes equal on shared days
            old = {d: (r, s) for d, r, s in json.loads(old_path.read_text(encoding="utf-8"))["rows"]}
            new_raw = {d: c for d, c, _ in raw["rows"]}
            split = load("split", key)
            new_split = {d: c for d, c in split["rows"]} if split else {}
            shared = [d for d in old if d in new_raw]
            differ = sum(old[d][0] != new_raw[d] or (d in new_split and old[d][1] != new_split[d]) for d in shared)
            if differ or not shared:
                phase0_mismatch[key] = {"shared_days": len(shared), "days_that_differ": differ}

    def priced_at(key: str, entry: date) -> tuple[bool, str]:
        if key not in days_by_key:
            return False, state.get(key, "not asked for")
        days = days_by_key[key]
        i = bisect_right(days, entry)
        if i and days[i - 1] >= entry - timedelta(days=MAX_ENTRY_GAP_DAYS):
            return True, ""
        if days[0] > entry:
            return False, "its first bar is after the month's entry day"
        if days[-1] < entry:
            return False, "its last traded bar is before the month's entry day"
        return False, "a gap of more than 10 days at the entry day"

    with open(NO_RETURN, encoding="utf-8", newline="") as handle:
        no_return = {(row["key"], row["index"], row["month"]) for row in csv.DictReader(handle)}

    per_index = {}
    for index in ("sp500", "sp400"):
        members = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet")))
        members = members[members["month"] < "2021-09"]
        per_month, reasons, unpriced_names = [], {}, {}
        for month, rows in members.groupby("month"):
            entry = rows["entry"].iloc[0]
            entry = entry if isinstance(entry, date) and not isinstance(entry, pd.Timestamp) else pd.Timestamp(entry).date()
            priced = 0
            for key in rows["key"]:
                if (key, index, month) in no_return:
                    ok, why = False, "ruled: no return for this name-month (no_return_months.csv)"
                else:
                    ok, why = priced_at(key, entry)
                priced += ok
                if not ok:
                    reasons[why] = reasons.get(why, 0) + 1
                    unpriced_names.setdefault(key, {"why": why, "months": 0})["months"] += 1
            per_month.append({"month": month, "entry": entry.isoformat(), "members": int(len(rows)),
                              "priced": priced, "share": round(priced / len(rows), 4)})
        below = [m["month"] for m in per_month if m["share"] < GATE]
        per_index[index] = {
            "months": len(per_month), "months_below_90_percent_priced": below,
            "lowest": min(per_month, key=lambda m: m["share"]),
            "share_range": [min(m["share"] for m in per_month), max(m["share"] for m in per_month)],
            "name_months": int(len(members)), "name_months_unpriced_by_reason": dict(sorted(reasons.items())),
            "names_unpriced": dict(sorted(unpriced_names.items())), "per_month": per_month}

    exits = {"covered": 0, "not_covered": []}
    for key, row in new.items():
        if key not in days_by_key:
            continue
        removal = row["last_removal"]
        days = days_by_key[key]
        ok, why = past_prices.bars_cover_exit(removal["exit_kind"] or "", date.fromisoformat(removal["date"]),
                                              days[0], days[-1])
        if not ok and ruled.get(key, {}).get("ruling") == "keep whole":
            exits.setdefault("ruled_its_own", []).append(key)        # the bars run on, and a ruling says why
            continue
        if ok:
            exits["covered"] += 1
        else:
            exits["not_covered"].append({"key": key, "removed": removal["date"], "how_it_left": removal["exit_kind"],
                                         "first_bar": days[0].isoformat(), "last_traded_bar": days[-1].isoformat(),
                                         "why": why})

    out = {"run": engine_pin.stamp(), "names": len(keys), "files_by_series": series_files,
           "names_with_traded_bars": len(days_by_key),
           "names_without": {key: why for key, why in sorted(state.items())},
           "not_one_series": not_one_series, "rulings_applied": sorted(ruled), "no_traded_bar": empty,
           "names_built_from_pieces": sorted(key for key in pieced if key in days_by_key),
           "gap_rule": f"a name is gone at its last bar before a gap of more than {GAP_DAYS} days; later bars stand alone",
           "names_gone_at_a_gap_before_2021_09": gone_at_a_gap,
           "joins_shown_to_be_the_same_shares": joins_shown,
           "joins_not_ruled": joins_not_ruled,
           "joins_ruled_to_carry_no_return": joins_no_return,
           "known_names_whose_closes_differ_from_phase0": phase0_mismatch,
           "new_names_bars_to_their_exit": exits, "by_index": per_index}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    from research.lab import results  # noqa: E402  (the one door for a result file: it never writes over an earlier run)
    results.write_new(OUT, out)
    guard.assert_scratch(paths.scratch_db())

    print(f"names: {len(keys)} | files: {series_files} | with traded bars: {len(days_by_key)}")
    print(f"names without usable bars ({len(state)}): {dict(sorted(state.items()))}")
    print(f"names built from two pulls' pieces: {len(out['names_built_from_pieces'])}")
    print(f"names gone at a gap of more than {GAP_DAYS} days before 2021-09 ({len(gone_at_a_gap)}): "
          + "; ".join(f"{k} at {v[0]['last_bar']}" for k, v in sorted(gone_at_a_gap.items())))
    print(f"joins shown to be the same shares: {sorted(joins_shown)} | joins NOT RULED ({len(joins_not_ruled)}): "
          f"{sorted(joins_not_ruled)} | joins ruled to carry no return ({len(joins_no_return)}): {sorted(joins_no_return)}")
    print(f"known names whose closes differ from Phase 0's on shared days: {len(phase0_mismatch)} "
          f"{dict(list(phase0_mismatch.items())[:12])}")
    print(f"new names: bars run to the exit for {exits['covered']}; ruled its own although they run on: "
          f"{exits.get('ruled_its_own', [])}; not covered: {len(exits['not_covered'])}")
    for row in exits["not_covered"]:
        print(f"   {row['key']:16s} left {row['removed']} ({row['how_it_left']}) bars {row['first_bar']} to "
              f"{row['last_traded_bar']}: {row['why']}")
    for index, got in per_index.items():
        print(f"\n{index}: {got['months']} months before 2021-09 | share of members priced at entry: "
              f"{got['share_range'][0]:.1%} to {got['share_range'][1]:.1%} | months under 90%: "
              f"{len(got['months_below_90_percent_priced'])} {got['months_below_90_percent_priced'][:6]}")
        print(f"   lowest month: {got['lowest']}")
        print(f"   unpriced name-months of {got['name_months']}, by reason: {got['name_months_unpriced_by_reason']}")
        worst = sorted(got["names_unpriced"].items(), key=lambda item: -item[1]["months"])[:25]
        print("   names unpriced most often: " + ", ".join(f"{k} ({v['months']} months: {v['why']})" for k, v in worst))
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
