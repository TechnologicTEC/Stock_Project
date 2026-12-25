"""
The figures the README, the skill and the limit a report prints give of the market caps, counted from the universe table in use (issues 13 and 14 of the review; the owner, 25 Dec
2026: "correct the README, the skill and the limit that a report prints, from the new table's own figures"). A count and nothing else: no price is compared, no return is
read, no call is made. The words are copied from the result, and a test holds them to it (tests/research/test_market_caps_table_facts.py).

  the_table    every member month: how many have a price, how many of those have no market cap, why, and by sector; the counts in use by source, and how old each
               source's are; how many rest on the last accepted count; the names with 24 months or more and no market cap in any
  handed       what a feature is handed by the lab's own door (feature_tables.market_caps, with its rulings and its hash): how many member months have none, after the
               first month, which has no price for any name, and in the test window (as-of days to 30 Apr 2024)

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.market_caps_table_facts
"""
from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd

RESULT = Path(__file__).resolve().parent / "results" / "market_caps_table_facts.json"
WINDOW_END = date(2024, 4, 30)
NOT_KNOWN = "Sector not known"
LAST_ACCEPTED = "the last accepted count: the newest is pending"


def _sectors(frame: pd.DataFrame, none: pd.Series) -> dict:
    name = frame["sector"].where(frame["sector"].notna(), NOT_KNOWN)
    return {str(sector): {"none": int(none[name == sector].sum()), "of": int((name == sector).sum())} for sector in sorted(name.unique())}


def of_the_table(frame: pd.DataFrame) -> dict:
    priced, has = frame[frame["close"].notna()], frame[frame["market_cap"].notna()]
    empty = priced["market_cap"].isna()
    months = frame.groupby("ticker")["market_cap"].agg(["size", "count"])
    return {"member_months": len(frame), "with_a_price": len(priced), "with_a_price_and_no_market_cap": int(empty.sum()),
            "names_with_such_a_month": int(priced[empty]["ticker"].nunique()),
            "why_none_where_there_is_a_price": {str(why): int(count) for why, count in priced[empty]["no_market_cap_why"].value_counts().items()},
            "by_sector_with_a_price": _sectors(priced, empty),
            "counts_in_use_by_source": {str(source): int(count) for source, count in has["share_count_source"].value_counts().items()},
            "how_old": {str(source): {"months": len(some), "median_days": float(some["share_count_age_days"].median()), "oldest_days": float(some["share_count_age_days"].max()),
                                      "over_100_days": int((some["share_count_age_days"] > 100).sum())} for source, some in has.groupby("share_count_source")},
            "in_use_on_the_last_accepted_count": int((has["share_count_how"] == LAST_ACCEPTED).sum()),
            "names_with_24_months_or_more_and_none_in_any": sorted(months[(months["size"] >= 24) & (months["count"] == 0)].index)}


def of_what_is_handed(frame: pd.DataFrame, handed: pd.DataFrame) -> dict:
    there = set(zip(handed["date"], handed["key"]))
    none = pd.Series([(day, key) not in there for day, key in zip(frame["date"], frame["ticker"])], index=frame.index, dtype=bool)
    after, inside = frame["date"] > frame["date"].min(), frame["date"] <= WINDOW_END

    def of(some: pd.Series) -> dict:
        return {"member_months": int(some.sum()), "none": int((some & none).sum())}

    by_name = none.groupby(frame["ticker"]).all()
    return {"after_the_first_month": of(after), "in_the_test_window": of(after & inside), "names": int(frame["ticker"].nunique()), "names_with_none_in_any_month": sorted(by_name[by_name].index),
            "by_sector_after_the_first_month": _sectors(frame[after], none[after])}


def main() -> None:
    from research.lab import engine_pin, feature_tables, paths, results
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    found, frames = {}, []
    for index in ("sp500", "sp400"):
        path = paths.must_exist(paths.panels("phase1", f"universe_{index}.parquet"))
        frame = pd.read_parquet(path)
        handed = feature_tables.market_caps(path, feature_tables.RESULT, index, dict(zip(frame["month"], frame["date"])))
        frames.append(frame)
        found[index] = {"the_table": of_the_table(frame), "handed": of_what_is_handed(frame, handed.frame), "the_doors_own_words": {name: value for name, value in handed.about.items() if name != "limit"}}
    found["both"] = {"the_table": of_the_table(pd.concat(frames, ignore_index=True))}
    guard.assert_scratch(paths.scratch_db())
    print("wrote", results.write_new(RESULT, {"what_it_is": __doc__, "run": engine_pin.stamp(), "found": found}, default=str).name)
    for index in ("sp500", "sp400"):
        print(index, found[index]["handed"]["after_the_first_month"], found[index]["handed"]["in_the_test_window"], len(found[index]["handed"]["names_with_none_in_any_month"]), "of", found[index]["handed"]["names"], "names")


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
