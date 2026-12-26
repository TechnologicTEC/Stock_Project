"""
THE RED TEAM'S OWN MARKET CAP BESIDE THE LAB'S, every member month of both indexes. NO RETURN IS READ, NO ENTRY IS
RUN, NO CALL IS MADE.

THE RULE is in the first lines of own_caps.py, committed before any of the lab's code for its market cap was opened
and before any figure of the lab's was read: the two AGREE when both have a market cap or both have none and, where
both have one, this side's is within 1e-6 of the lab's. Every other member month is one of five kinds (own_caps.compare).

THE LAB'S SIDE is the universe table (panels/phase1/universe_<index>.parquet): market_cap, market_cap_unchecked, close,
price_day, shares, share_count_on, share_count_source, share_count_how and no_market_cap_why. The table `market_caps`
as a feature is handed it is held to the universe table by handed.py.

THIS SIDE is own_<index>.parquet, made by own_table.py under one reading of the words; `--reading <name>` compares the
table made under another (own_table.py says which there are).

COUNTED, by index, in every month and in the months of the test window (as-of days to 30 April 2024) apart:
  - each kind, for the market cap and for the figure before the plausibility check;
  - where both sides have a close: the same close and day, or not; where both have a count: the same scaled count
    (within 1e-6), the same day of the count, or not;
  - for every kind but agreement, what the two sides say of the row (the lab's source, how and reason; this side's),
    counted, with rows to read (at most ROWS_TO_READ of each).

Every row of both sides is kept in the working copy's own research/data/reviews/market_caps/compared_<index>[_<reading>]
.parquet (git-ignored).

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.market_caps.compare
"""
from __future__ import annotations

import argparse
import subprocess
from datetime import date
from pathlib import Path

from research.reviews.market_caps import own_caps as O

HERE = Path(__file__).resolve().parent
LOCAL = HERE.parents[1] / "data" / "reviews" / "market_caps"
INDEXES = ("sp500", "sp400")
WINDOW_END = date(2024, 4, 30)
ROWS_TO_READ = 8
LAB_COLUMNS = ["date", "month", "ticker", "cik", "close", "price_day", "price_stale", "market_cap", "market_cap_unchecked", "shares",
               "share_count_source", "share_count_how", "share_count_on", "share_count_age_days", "no_market_cap_why"]
SAME, OTHER, NOT_BOTH = "the same", "another", "not on both sides"


def _number(value):
    return None if value is None or value != value else float(value)


def _same_number(mine, labs, within: float) -> str:
    mine, labs = _number(mine), _number(labs)
    if mine is None or labs is None:
        return NOT_BOTH
    return SAME if abs(mine - labs) <= within * max(1.0, abs(labs)) else OTHER


def _same_day(mine, labs) -> str:
    if mine is None or labs is None or mine != mine or labs != labs:
        return NOT_BOTH
    return SAME if str(mine)[:10] == str(labs)[:10] else OTHER


def compared(own, lab):
    """One row a member month: both sides, the kind of difference and the parts."""
    both = own.merge(lab.rename(columns={"ticker": "key", "cik": "lab_cik", "close": "lab_close", "price_day": "lab_price_day",
                                         "market_cap": "lab_market_cap", "shares": "lab_shares"}),
                     on=["date", "key"], how="outer", validate="one_to_one", indicator=True)
    if not (both["_merge"] == "both").all():
        raise ValueError("the two sides do not hold the same member months")
    both = both.drop(columns="_merge")
    both["kind"] = [O.compare(_number(mine), _number(labs)) for mine, labs in zip(both["market_cap"], both["lab_market_cap"])]
    both["kind_unchecked"] = [O.compare(_number(mine), _number(labs)) for mine, labs in zip(both["unchecked"], both["market_cap_unchecked"])]
    both["close_is"] = [_same_number(mine, labs, 1e-9) for mine, labs in zip(both["close"], both["lab_close"])]
    both["price_day_is"] = [_same_day(mine, labs) for mine, labs in zip(both["price_day"], both["lab_price_day"])]
    both["shares_are"] = [_same_number(mine, labs, O.AGREE_WITHIN) if _number(labs) is None or _number(mine) is None
                          else (SAME if abs(mine - labs) <= O.AGREE_WITHIN * abs(labs) else OTHER) for mine, labs in zip(both["shares"], both["lab_shares"])]
    both["count_day_is"] = [_same_day(mine, labs) for mine, labs in zip(both["count_on"], both["share_count_on"])]
    return both


SAYS = ["share_count_source", "share_count_how", "no_market_cap_why", "count_source", "how", "why", "close_is", "price_day_is", "shares_are", "count_day_is"]
READ = ["date", "key", "lab_cik", "lab_close", "close", "lab_price_day", "price_day", "lab_shares", "shares", "share_count_on", "count_on", "count_filed",
        "count_accn", "split_factor", "lab_market_cap", "market_cap", "market_cap_unchecked", "unchecked"]


def _counts(frame, column: str) -> dict:
    return {str(kind): int(n) for kind, n in frame[column].value_counts().items()}


def summary(both) -> dict:
    out: dict = {}
    for label, part in (("every month", both), ("in the test window", both[both["date"] <= WINDOW_END])):
        out[label] = {"member_months": len(part), "market_cap": _counts(part, "kind"), "before_the_plausibility_check": _counts(part, "kind_unchecked"),
                      "the_close": _counts(part, "close_is"), "the_price_day": _counts(part, "price_day_is"),
                      "the_scaled_count": _counts(part, "shares_are"), "the_day_of_the_count": _counts(part, "count_day_is")}
    differ = both[~both["kind"].isin(["agree", "agree: both none"])]
    says = {}
    for kind, part in differ.groupby("kind"):
        groups = part.fillna("-").groupby(SAYS).size().sort_values(ascending=False)
        says[kind] = {"member_months": len(part), "names": int(part["key"].nunique()),
                      "in_the_test_window": int((part["date"] <= WINDOW_END).sum()),
                      "what_the_sides_say": [{**dict(zip(SAYS, words)), "member_months": int(n),
                                              "rows_to_read": [{name: (None if value != value else value) for name, value in row.items()}
                                                               for row in part.fillna("-")[(part.fillna("-")[SAYS] == list(words)).all(axis=1)][READ].head(ROWS_TO_READ).to_dict("records")]}
                                             for words, n in groups.head(40).items()],
                      "names_with_the_most": {str(key): int(n) for key, n in part["key"].value_counts().head(25).items()}}
    out["differences"] = says
    return out


def _commit() -> dict:
    def git(*words):
        return subprocess.run(["git", *words], cwd=HERE, capture_output=True, text=True, check=True).stdout.strip()
    return {"commit": git("rev-parse", "HEAD"), "working_copy_clean": git("status", "--porcelain") == ""}


def main() -> None:
    import pandas as pd

    from research.lab import paths, results
    from research.lab0 import guard

    parser = argparse.ArgumentParser()
    parser.add_argument("--reading", default="")
    reading = parser.parse_args().reading
    tail = f"_{reading}" if reading else ""
    guard.use_scratch(paths.scratch_db())
    out: dict = {"what_it_is": __doc__, "no_return_read": True, "reading": reading or "as committed", **_commit(), "indexes": {}}
    for index in INDEXES:
        own = pd.read_parquet(paths.must_exist(LOCAL / f"own_{index}{tail}.parquet"))
        lab = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"universe_{index}.parquet")), columns=LAB_COLUMNS)
        both = compared(own, lab)
        results.write_new_table(LOCAL / f"compared_{index}{tail}.parquet", both)
        out["indexes"][index] = summary(both)
        print(index, out["indexes"][index]["every month"]["market_cap"], flush=True)
    print(results.write_new(HERE / "results" / f"compare{tail}.json", out, default=str).name)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
