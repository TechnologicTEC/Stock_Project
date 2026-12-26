"""
THREE FACTS OF THE LAB'S TABLE THAT THE REVIEW CITES AND NO OTHER RESULT HOLDS. NO RETURN IS READ, NO ENTRY IS RUN, NO
CALL IS MADE.

Written last, after everything else was read: these are counts for the review's words, not checks with a rule to pass.

  1 where each count comes from   the member months by `share_count_source` and by `share_count_how`, in every month
                                  and in the test window (as-of days to 30 April 2024), and how old the count in use is
                                  (the share over 100 days and over 200 days old, by source)
  2 a count at another scale      a screen written after the tables were seen: the member months whose market cap is
                                  over 8 times, or under an eighth of, the same name's own median market cap. A count
                                  a thousand times too large that got through would stand out here whatever its price
                                  did. For each name found: how many months, and the count in use over the name's
                                  median count in the same months put on today's share basis by the lab's split list
                                  (near 1 means the price moved, not the count). With the five largest market caps
  3 a count that waits for years  for every name with six member months or more of "the newest count is pending and
                                  the last accepted count is over 200 days old": the entries of the lab's own walk of
                                  rule C from the day the count began to wait (the day, accepted or pending, and why)

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.market_caps.table_facts
"""
from __future__ import annotations

import gzip
import json
from datetime import date
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
RESULT = HERE / "results" / "table_facts.json"
INDEXES = ("sp500", "sp400")
WINDOW_END = date(2024, 4, 30)
FAR = 8.0
WAITS = "the newest count is pending and the last accepted count is over 200 days old"
WAITS_MONTHS = 6


def far_from_its_own_median(caps: list) -> list:
    """The positions of the market caps over FAR times, or under 1/FAR of, the list's own median."""
    middle = median(caps)
    return [at for at, cap in enumerate(caps) if cap > FAR * middle or cap < middle / FAR]


def shares_by_age(ages: list) -> dict:
    """Of a list of ages in days: how many, and the share over 100 and over 200 days."""
    known = [age for age in ages if age is not None and age == age]
    if not known:
        return {"member_months": 0}
    return {"member_months": len(known), "median_days": float(median(known)), "over_100_days_pct": round(100 * sum(1 for age in known if age > 100) / len(known), 1),
            "over_200_days_pct": round(100 * sum(1 for age in known if age > 200) / len(known), 1), "oldest_days": float(max(known))}


def main() -> None:
    import pandas as pd

    from research.lab import market_cap, paths, prices, results
    from research.lab0 import guard
    from research.reviews.market_caps import own_table as T

    guard.use_scratch(paths.scratch_db())
    files = prices.default_files()
    last_day = prices.last_price_day(files)
    out: dict = {"what_it_is": __doc__, "no_return_read": True, **T._commit(), "indexes": {}}
    for index in INDEXES:
        table = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"universe_{index}.parquet")))
        got: dict = {"1_where_each_count_comes_from": {}}
        for label, part in (("every month", table), ("in the test window", table[table["date"] <= WINDOW_END])):
            has = part[part["market_cap"].notna()]
            got["1_where_each_count_comes_from"][label] = {
                "member_months": len(part), "with_a_market_cap": len(has),
                "by_source": {str(word): int(n) for word, n in has["share_count_source"].value_counts().items()},
                "by_how": {str(word): int(n) for word, n in has["share_count_how"].value_counts().items()},
                "age_of_the_count_by_source": {str(word): shares_by_age(rows["share_count_age_days"].tolist()) for word, rows in has.groupby("share_count_source")}}

        has = table[table["market_cap"].notna()]
        found = {}
        for key, rows in has.groupby("ticker"):
            caps = rows["market_cap"].tolist()
            off = far_from_its_own_median(caps)
            if not off:
                continue
            try:
                splits = prices.share_splits(str(key), files)
            except FileNotFoundError:
                splits = []
            today = [shares * market_cap.split_events.factor_between(splits, day, last_day) for shares, day in zip(rows["shares"], rows["date"])]
            middle = median(today)
            days = rows["date"].tolist()
            found[str(key)] = {"member_months": len(off), "in_the_test_window": sum(1 for at in off if days[at] <= WINDOW_END),
                               "market_cap_over_its_median": [round(min(caps[at] for at in off) / median(caps), 3), round(max(caps[at] for at in off) / median(caps), 3)],
                               "count_on_todays_basis_over_its_median": [round(min(today[at] for at in off) / middle, 3), round(max(today[at] for at in off) / middle, 3)]}
        largest = has.nlargest(5, "market_cap")
        got["2_a_count_at_another_scale"] = {"names": len(found), "member_months": sum(one["member_months"] for one in found.values()), "by_name": found,
                                             "the_five_largest_market_caps": [{"date": str(row.date), "key": row.ticker, "market_cap": float(row.market_cap)}
                                                                              for row in largest.itertuples(index=False)]}

        waits = table[table["no_market_cap_why"] == WAITS]
        long = {}
        for key, rows in waits.groupby("ticker"):
            if len(rows) < WAITS_MONTHS:
                continue
            cik = rows["cik"].iloc[0]
            facts = None
            for folder in (paths.raw("edgar", "companyfacts"), paths.raw("edgar_phase1", "companyfacts")):
                path = folder / f"CIK{cik}.json.gz"
                if path.is_file():
                    with gzip.open(path, "rt", encoding="utf-8") as handle:
                        facts = json.load(handle)
                    break
            walked = market_cap.accepted_counts(market_cap.counts_from(facts), prices.share_splits(str(key), files))
            first = min(rows["date"])
            began = max((entry["day"] for entry in walked["log"] if entry["what"] == "accepted" and entry["day"] <= first), default=None)
            long[str(key)] = {"member_months": len(rows), "in_the_test_window": int((rows["date"] <= WINDOW_END).sum()), "first": first, "last": max(rows["date"]),
                              "the_walk_from_the_last_count_accepted": [{"day": entry["day"], "what": entry["what"], "why": entry["why"], "source": entry["count"]["source"],
                                                                        "describes": entry["count"]["on"], "value": entry["count"]["value"]}
                                                                       for entry in walked["log"] if began is None or entry["day"] >= began]}
        got["3_a_count_that_waits_for_years"] = long
        out["indexes"][index] = got
        print(index, "far from its own median:", got["2_a_count_at_another_scale"]["names"], "names;", "waits six months or more:", sorted(long), flush=True)
    print(results.write_new(RESULT, out, default=str).name)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
