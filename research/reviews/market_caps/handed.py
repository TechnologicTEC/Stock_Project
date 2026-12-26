"""
WHAT A FEATURE IS HANDED AS `market_caps`, HELD TO THE UNIVERSE TABLE, AND THE MEMBER MONTHS THAT HAVE NONE, WITH THE
REASON OF EACH. NO RETURN IS READ, NO ENTRY IS RUN, NO CALL IS MADE.

The table `market_caps` is made by the lab's own function (research.lab.feature_tables.market_caps) from the universe
table on disk, held to the hash its record names. Here it is made that way for each index and held to the universe
table row by row:
  - every row handed must be a member month whose `market_cap` in the universe table is the same number;
  - every member month with a market cap in the universe table and no row handed must be one ruled blank
    (research/workstreams/phase_2/filed_for_rulings.csv);
  - a member month with none in the universe table must have no row.

Then the member months with no market cap are counted, by index, in every month and in the test window (as-of days to
30 April 2024): by the reason the table gives, by year, by sector, and by name (the names with none in any month, and
the names with none in some). The first month, scored on 31 December 2015, has no close for any name and is counted
apart.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.market_caps.handed
"""
from __future__ import annotations

from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULT = HERE / "results" / "handed.json"
INDEXES = ("sp500", "sp400")
WINDOW_END = date(2024, 4, 30)
FIRST_DAY = date(2015, 12, 31)
BLANK_BY_RULING = "ruled blank for the table handed over (the universe table has one)"


def held(universe, handed) -> dict:
    """The table handed over against the universe table: universe has date, ticker, market_cap; handed has date, key,
    market_cap. Counts, and the rows that break each of the three lines."""
    both = universe.merge(handed.rename(columns={"key": "ticker", "market_cap": "handed"}), on=["date", "ticker"], how="outer", indicator=True)
    strangers = both[both["_merge"] == "right_only"]
    has, got = both["market_cap"].notna(), both["handed"].notna()
    another = both[has & got & (both["market_cap"] != both["handed"])]
    return {"member_months": int((both["_merge"] != "right_only").sum()), "with_one_in_the_universe_table": int(has.sum()), "handed": int(got.sum()),
            "handed_and_the_same_number": int((has & got & (both["market_cap"] == both["handed"])).sum()),
            "handed_at_another_number": len(another), "handed_for_no_member_month": len(strangers),
            "handed_where_the_universe_table_has_none": int((~has & got).sum()),
            "in_the_universe_table_and_not_handed": [{"date": str(row.date), "key": row.ticker, "market_cap": float(row.market_cap)}
                                                     for row in both[has & ~got].sort_values(["ticker", "date"]).itertuples(index=False)]}


def none_counted(universe, handed_keys: set) -> dict:
    """The member months with nothing handed over, by reason, year, sector and name. universe has date, month, ticker,
    sector, market_cap, no_market_cap_why."""
    frame = universe.copy()
    is_handed = [(day, key) in handed_keys for day, key in zip(frame["date"], frame["ticker"])]
    frame["why"] = [None if got else (BLANK_BY_RULING if cap == cap and cap is not None else why)
                    for got, cap, why in zip(is_handed, frame["market_cap"], frame["no_market_cap_why"])]
    frame["none"] = [not got for got in is_handed]
    later = frame[frame["date"] != FIRST_DAY]

    def by(part, column) -> dict:
        return {str(word): int(n) for word, n in part.loc[part["none"], column].fillna("not known").value_counts().items()}

    out: dict = {}
    for label, part in (("every month", later), ("in the test window", later[later["date"] <= WINDOW_END])):
        names = part.groupby("ticker")["none"].agg(["sum", "size"])
        out[label] = {"member_months": len(part), "with_none": int(part["none"].sum()), "share_with_none_pct": round(100 * float(part["none"].mean()), 2),
                      "why": by(part, "why"),
                      "by_year": {year: {"member_months": int(len(rows)), "with_none": int(rows["none"].sum())} for year, rows in part.groupby(part["month"].str[:4])},
                      "by_sector": {str(sector): {"member_months": int(len(rows)), "with_none": int(rows["none"].sum()),
                                                  "share_pct": round(100 * float(rows["none"].mean()), 1)}
                                    for sector, rows in part.groupby(part["sector"].fillna("sector not known"))},
                      "names_in_the_index": int(len(names)), "names_with_none_in_every_month": int((names["sum"] == names["size"]).sum()),
                      "names_with_none_in_some_months": int(((names["sum"] > 0) & (names["sum"] < names["size"])).sum()),
                      "the_names_with_none_in_every_month": {str(key): int(n) for key, n in names.loc[names["sum"] == names["size"], "size"].sort_values(ascending=False).items()},
                      "the_names_with_the_most_months_of_none_among_the_rest": {
                          str(key): int(n) for key, n in names.loc[(names["sum"] > 0) & (names["sum"] < names["size"]), "sum"].sort_values(ascending=False).head(40).items()}}
    first = frame[frame["date"] == FIRST_DAY]
    out["the first month, scored on 31 December 2015"] = {"member_months": len(first), "with_none": int(first["none"].sum())}
    return out


def main() -> None:
    import pandas as pd

    from research.lab import feature_tables, paths, results
    from research.lab0 import guard
    from research.reviews.market_caps import own_table as T

    guard.use_scratch(paths.scratch_db())
    out: dict = {"what_it_is": __doc__, "no_return_read": True, **T._commit(), "indexes": {}}
    for index in INDEXES:
        path = paths.must_exist(paths.panels("phase1", f"universe_{index}.parquet"))
        members = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet")), columns=["month", "as_of"])
        as_of_days = {row.month: (row.as_of if isinstance(row.as_of, date) else date.fromisoformat(str(row.as_of)[:10])) for row in members.itertuples(index=False)}
        table = feature_tables.market_caps(path, feature_tables.RESULT, index, as_of_days)
        universe = pd.read_parquet(path, columns=["date", "month", "ticker", "sector", "market_cap", "no_market_cap_why"])
        keys = set(zip(table.frame["date"], table.frame["key"]))
        out["indexes"][index] = {"the_table_handed_over": {name: value for name, value in table.about.items()},
                                 "held_to_the_universe_table": held(universe[["date", "ticker", "market_cap"]], table.frame),
                                 "no_market_cap": none_counted(universe, keys)}
        got = out["indexes"][index]["held_to_the_universe_table"]
        print(index, "handed", got["handed"], "the same number", got["handed_and_the_same_number"], "not handed though the universe table has one",
              len(got["in_the_universe_table_and_not_handed"]), flush=True)
    print(results.write_new(RESULT, out, default=str).name)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
