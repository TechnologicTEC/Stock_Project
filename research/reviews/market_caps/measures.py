"""
FIVE MEASUREMENTS ON THE LAB'S MARKET CAPS THAT THE COMPARISON DOES NOT GIVE, each over every member month of both
indexes and over the test window (as-of days to 30 April 2024) apart. NO RETURN IS READ, NO ENTRY IS RUN, NO CALL IS MADE.

Written after the lab's code was read and after the hand work came back: each one counts, over the whole table, a
thing first seen on a single name. The lab's own functions are used to say what the lab did (its walk of rule C, its
split scaling, its quarter's averages); nothing of the lab's is changed.

  1 held        Member months whose row says "the last accepted count: the newest is pending", and those with no
                market cap because the last accepted count grew too old while one was pending. For each: the pending
                count over the count in use, on one share basis, and what became of the pending count in the walk:
                ACCEPTED LATER (the next count the walk accepted is nearer, as a ratio, to the pending one than to the
                one in use: the new level lasted), DROPPED (it is nearer the one in use: the hold was right), or not
                settled by the last filing on disk. A level that lasted is a real change, or an error the company
                filed again: the ratio tells them apart, and each row gives it.
  2 dated ahead Member months whose count describes a day after the day it was filed (a cover page dated a year
                ahead): how many, which names, and how far the count in use is from the newest count that describes a
                day on or before its own filing day.
  3 after the   Member months whose count was filed on the as-of day itself, by SEC's acceptance time in New York: at
    close       or after 4pm, before it, or no time on disk.
  4 jumps       Every month-to-month change of the count in use that neither the price nor a split explains (the rule
                of own_caps.py, with the LAB'S split list between the two days): how many are beyond 1.25, 1.5 and 2
                times, either way.
  5 beside the  For every member month on an ordinary count (cover page or engine tag): the scaled count over the
    average     newest quarter's average public that day (the lab's own reading of it, up to 280 days old, scaled the
                lab's way). Under 0.8 or over 1.25 is where a count of one class, a class counted twice or another
                company would show. A count about a thousand or a million times the average (within 5%) is counted
                apart: one of the two was filed in thousands or millions. Counted by band, with the names that are
                outside, and not at another scale, in six months or more.

RUN AGAIN, once. The first run (kept as results/measures_run1.json) said a pending count was "accepted later at its own
level" when the next accepted count was within 2 times of it, which is also true of a count back at the old level
when the two levels are 2 times apart (one name, 2 member months); and it put a count a thousand times the average in
the band "over 2" with the rest. Both lines have a test since. The review reads the second run alone.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.market_caps.measures
"""
from __future__ import annotations

import gzip
import json
import math
from collections import Counter
from datetime import date, datetime
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
RESULT = HERE / "results" / "measures.json"
LOCAL = HERE.parents[1] / "data" / "reviews" / "market_caps"
INDEXES = ("sp500", "sp400")
WINDOW_END = date(2024, 4, 30)
PENDING = "the last accepted count: the newest is pending"
PENDING_TOO_OLD = "the newest count is pending and the last accepted count is over 200 days old"
ORDINARY = ("cover page", "engine tag")
ACCEPTED_LATER, DROPPED, NOT_SETTLED = "accepted later: the new level lasted", "dropped: the next count was back at the old level", "not settled by the last filing on disk"
JUMP_LINES = (1.25, 1.5, 2.0)
BANDS = ((0.5, "under 0.5"), (0.8, "0.5 to 0.8"), (1.25, "0.8 to 1.25"), (2.0, "1.25 to 2"), (math.inf, "over 2"))
OUTSIDE_MONTHS = 6


def band(ratio: float) -> str:
    """The band a ratio falls in: a line itself belongs to the band above it, and 2 to "1.25 to 2"."""
    if ratio > 2.0:
        return "over 2"
    return next(word for line, word in BANDS if ratio < line or line == 2.0)


def off_by(ratio: float) -> float:
    """How many times apart two counts are, whichever is the larger."""
    return max(ratio, 1 / ratio)


ANOTHER_SCALE = "about a thousand or a million times apart: one of the two is at another scale"


def where_beside(ratio: float) -> str:
    """Where a count stands beside the average: its band, unless the two are a thousand or a million times apart
    (within 5%), which is one of them filed in thousands or millions and not a matter of classes."""
    for scale in (1e3, 1e6, 1e-3, 1e-6):
        if abs(ratio / scale - 1) <= 0.05:
            return ANOTHER_SCALE
    return band(ratio)


def became(log: list, pending_day: date) -> str:
    """What the walk did with the count that was pending from `pending_day`: the log's next entry after it."""
    level = next(entry["count"]["value"] for entry in log if entry["day"] == pending_day and entry["what"] == "pending")
    in_use = [entry["count"]["value"] for entry in log if entry["day"] < pending_day and entry["what"] == "accepted"][-1]
    for after in (entry for entry in log if entry["day"] > pending_day):
        value = after["count"]["value"]
        at_its_level = 0.5 <= value / level <= 2.0 and abs(math.log(value / level)) < abs(math.log(value / in_use))
        if after["what"] == "accepted":
            return ACCEPTED_LATER if at_its_level else DROPPED
        if not at_its_level:
            return DROPPED               # another count took its place as the one waiting
    return NOT_SETTLED


def pending_since(log: list, day: date) -> dict | None:
    """The log's entry of the count that is pending on `day`, or None."""
    entry = None
    for one in log:
        if one["day"] > day:
            break
        entry = one if one["what"] == "pending" else None
    return entry


def beyond(sizes: list) -> dict:
    """How many unexplained jumps (each an absolute log change) are beyond each line."""
    return {f"beyond {line} times": sum(1 for size in sizes if size > math.log(line)) for line in JUMP_LINES}


def new_york_time(accepted: str):
    from zoneinfo import ZoneInfo

    return datetime.fromisoformat(accepted.replace("Z", "+00:00")).astimezone(ZoneInfo("America/New_York"))


def after_the_close(accepted: str | None, day: date) -> str:
    if not accepted:
        return "no acceptance time on disk"
    at = new_york_time(accepted)
    return "accepted at or after 4pm New York on the as-of day" if at.date() == day and (at.hour, at.minute) >= (16, 0) else "accepted before the close"


def main() -> None:
    import pandas as pd

    from research.lab import market_cap, paths, prices, results, share_classes, share_counts
    from research.lab import share_count_candidates as rules
    from research.lab0 import guard
    from research.reviews.market_caps import own_table as T

    guard.use_scratch(paths.scratch_db())
    files = prices.default_files()
    facts_of: dict = {}
    splits_of: dict = {}
    times_of: dict = {}

    def facts(cik: str):
        if cik not in facts_of:
            facts_of[cik] = None
            for folder in (paths.raw("edgar", "companyfacts"), paths.raw("edgar_phase1", "companyfacts")):       # the lab's own order
                path = folder / f"CIK{cik}.json.gz"
                if path.is_file():
                    with gzip.open(path, "rt", encoding="utf-8") as handle:
                        whole = json.load(handle)
                    sources = market_cap.counts_from(whole)
                    facts_of[cik] = {"sources": sources, "averages": share_classes.quarters_average(whole),
                                     "cover_rows": [(row["end"], row["filed"], row["accn"]) for row in
                                                    whole.get("facts", {}).get("dei", {}).get("EntityCommonStockSharesOutstanding", {}).get("units", {}).get("shares", [])]}
                    break
        return facts_of[cik]

    def splits(key: str) -> list:
        if key not in splits_of:
            try:
                splits_of[key] = prices.share_splits(key, files)
            except FileNotFoundError:
                splits_of[key] = []
        return splits_of[key]

    def accepted_at(cik: str, accession: str):
        if cik not in times_of:
            times_of[cik] = {}
            for folder in (paths.raw("edgar", "submissions"), paths.raw("edgar_phase1", "submissions")):
                path = folder / f"CIK{cik}.submissions.json.gz"
                if path.is_file():
                    with gzip.open(path, "rt", encoding="utf-8") as handle:
                        recent = json.load(handle)["filings"]["recent"]
                    times_of[cik].update(dict(zip(recent["accessionNumber"], recent["acceptanceDateTime"])))
        return times_of[cik].get(accession)

    out: dict = {"what_it_is": __doc__, "no_return_read": True, **T._commit(), "indexes": {}}
    for index in INDEXES:
        table = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"universe_{index}.parquet")))
        rows = [{name: (None if value != value else value) for name, value in row.items()} for row in table.to_dict("records")]
        walks: dict = {}

        def walk(cik: str, key: str):
            if (cik, key) not in walks:
                got = facts(cik)
                walks[(cik, key)] = market_cap.accepted_counts(got["sources"], splits(key)) if got else None
            return walks[(cik, key)]

        # 1 held
        held, held_rows = Counter(), []
        for row in rows:
            waiting = row["share_count_how"] == PENDING or row["no_market_cap_why"] == PENDING_TOO_OLD
            if not waiting:
                continue
            counts = walk(row["cik"], row["ticker"])
            entry = pending_since(counts["log"], row["date"])
            state = rules.state_on(counts["log"], row["date"])
            ratio = rules.ratio(state["pending"], state["accepted"], counts["sources"], splits(row["ticker"]), row["date"])
            what = became(counts["log"], entry["day"])
            kind = "in use: the last accepted count" if row["share_count_how"] == PENDING else "no market cap: the last accepted count too old"
            inside = row["date"] <= WINDOW_END
            for label in (["every month", "in the test window"] if inside else ["every month"]):
                held[(label, kind, what)] += 1
            held_rows.append({"date": row["date"], "key": row["ticker"], "kind": kind, "pending_over_in_use": round(ratio, 4), "pending_filed": entry["day"],
                              "pending_count": state["pending"]["value"], "in_use_count": state["accepted"]["value"], "became": what, "market_cap": row["market_cap"]})
        real = [one for one in held_rows if one["became"] == ACCEPTED_LATER and one["kind"].startswith("in use")]

        # 2 dated ahead
        ahead = []
        for row in rows:
            if row["share_count_source"] not in ORDINARY:
                continue
            counts = walk(row["cik"], row["ticker"])
            gives = rules.count_on(counts["log"], counts["sources"], row["date"])["count"]
            if gives is None or gives["on"] <= gives["filed"]:
                continue
            honest = {name: [count for count in series if count["on"] <= count["filed"]] for name, series in counts["sources"].items()}
            other = share_counts.newest_of([(name, honest[name]) for name in market_cap.SOURCES], row["date"])
            ahead.append({"date": row["date"], "key": row["ticker"], "count_on": gives["on"], "count_filed": gives["filed"], "age_days_in_the_table": row["share_count_age_days"],
                          "newest_count_not_dated_ahead_on": other["on"] if other else None,
                          "in_use_over_that_one": round(gives["value"] / other["value"], 4) if other else None})

        # 3 after the close
        compared = pd.read_parquet(paths.must_exist(LOCAL / f"compared_{index}.parquet"), columns=["date", "key", "cik", "kind", "count_filed", "count_accn"])
        same_day = compared[(compared["kind"] == "agree") & (compared["count_filed"] == compared["date"])]
        close = Counter()
        for row in same_day.itertuples(index=False):
            word = after_the_close(accepted_at(row.cik, row.count_accn), row.date)
            close[("every month", word)] += 1
            if row.date <= WINDOW_END:
                close[("in the test window", word)] += 1

        # 4 jumps
        days = sorted({row["date"] for row in rows})
        place = {day: at for at, day in enumerate(days)}
        by_key: dict = {}
        for row in rows:
            if row["market_cap"] is not None:
                by_key.setdefault(row["ticker"], {})[place[row["date"]]] = row
        sizes = {"every month": [], "in the test window": []}
        for key, months in by_key.items():
            for at, now in months.items():
                before = months.get(at - 1)
                if before is None:
                    continue
                by = market_cap.split_events.factor_between(splits(key), before["date"], now["date"])
                size = abs(math.log(now["market_cap"] / before["market_cap"]) - math.log(now["close"] / before["close"]) - math.log(by))
                sizes["every month"].append(size)
                if now["date"] <= WINDOW_END:
                    sizes["in the test window"].append(size)

        # 5 beside the average
        beside = Counter()
        of_name: dict = {}
        for row in rows:
            if row["share_count_source"] not in ORDINARY or row["market_cap"] is None:
                continue
            got = facts(row["cik"])
            average = share_counts.as_of(got["averages"], row["date"], share_classes.AVERAGE_MAX_AGE_DAYS) if got else None
            if average is None:
                word = "no quarter's average public and in age"
            else:
                since = market_cap.split_scaling(average, market_cap.count_before(average, got["averages"]), splits(row["ticker"]), row["date"])["factor"]
                ratio = row["shares"] / (average["value"] * since)
                word = where_beside(ratio)
                of_name.setdefault(row["ticker"], []).append((row["date"], ratio))
            beside[("every month", word)] += 1
            if row["date"] <= WINDOW_END:
                beside[("in the test window", word)] += 1
        outside = {}
        for key, pairs in of_name.items():
            off = [(day, ratio) for day, ratio in pairs if (ratio < 0.8 or ratio > 1.25) and where_beside(ratio) != ANOTHER_SCALE]
            if len(off) >= OUTSIDE_MONTHS:
                outside[key] = {"member_months_outside": len(off), "of": len(pairs), "in_the_test_window": sum(1 for day, _ in off if day <= WINDOW_END),
                                "median_ratio_outside": round(median(ratio for _, ratio in off), 3), "first": min(day for day, _ in off), "last": max(day for day, _ in off)}

        def split_out(counter: Counter) -> dict:
            got: dict = {}
            for (label, *words), n in sorted(counter.items(), key=lambda item: str(item[0])):
                got.setdefault(label, {})[" | ".join(words)] = n
            return got

        out["indexes"][index] = {
            "1_held": {"counted": split_out(held),
                       "in_use_and_the_pending_count_was_accepted_later": {
                           "member_months": len(real), "in_the_test_window": sum(1 for one in real if one["date"] <= WINDOW_END),
                           "names": sorted({one["key"] for one in real}),
                           "the_count_in_use_was_off_by": {f"at least {line} times": sum(1 for one in real if off_by(one["pending_over_in_use"]) >= line)
                                                           for line in (2, 3, 10)}},
                       "rows": held_rows},
            "2_dated_ahead": {"member_months": len(ahead), "in_the_test_window": sum(1 for one in ahead if one["date"] <= WINDOW_END),
                              "names": {key: n for key, n in Counter(one["key"] for one in ahead).most_common()}, "rows": ahead},
            "3_filed_on_the_as_of_day": {"member_months": {"every month": len(same_day), "in the test window": int((same_day["date"] <= WINDOW_END).sum())},
                                         "by_acceptance_time": split_out(close)},
            "4_jumps": {label: {"measured": len(found), **beyond(found)} for label, found in sizes.items()},
            "5_beside_the_average": {"counted": split_out(beside), "names_outside_in_six_months_or_more": dict(sorted(outside.items()))}}
        print(index, "held", len(held_rows), "of them a real change in use", len(real), "| dated ahead", len(ahead), "| jumps beyond 2 times",
              out["indexes"][index]["4_jumps"]["every month"]["beyond 2.0 times"], "| names outside the average's band", len(outside), flush=True)
    print(results.write_new(RESULT, out, default=str).name)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
