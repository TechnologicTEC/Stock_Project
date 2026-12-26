"""
THE REVIEW OF THE RETURNS FIXES, STEP 4: what the lab hands out on each ruled day, beside the reviewer's own figure (results/own_days.json, made by own_days.py from
the closes as traded and own_terms.csv alone). No call, no return of a hold, nothing joined to a signal: each figure is a level on two days that follow each other.

For each ruled day:
  a hold        the close over the close before in the stretches of prices.stretches_for(adjusted="all"), which is what returns.forward_return divides (read, not called)
  momentum      the same in adjusted="split"
  a share count the product of prices.share_splits on the day
  the two files the same three in returns_part_b_before.parquet and returns_part_b_after.parquet
and the terms of own_terms.csv against returns_b_ruled.csv and returns_b_terms.csv.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.returns.lab_days
"""
from __future__ import annotations

import csv
import json
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
PHASE_2 = HERE.parents[1] / "workstreams" / "phase_2"
POINTS = 0.05            # method.md: a ruled day off the reviewer's by more than this is a fault


def day_ratio(stretches: list[dict], day: date) -> float | None:
    """The close on the day over the close before it, inside one stretch or across a join a return crosses."""
    for at, stretch in enumerate(stretches):
        days = list(stretch["closes"].index)
        if day in days and days.index(day):
            return float(stretch["closes"].iloc[days.index(day)]) / float(stretch["closes"].iloc[days.index(day) - 1])
        if day in days and at and stretches[at - 1]["ends"] == "joins the next" and stretches[at - 1]["link"]:
            return float(stretches[at - 1]["link"])
    return None


def terms_differ(mine: dict, ruled: dict, theirs: dict | None) -> list[str]:
    """Where the reviewer's reading of a filing and the lab's ruled row differ: the new shares, the cash, and what is handed out for one old share."""
    from research.reviews.returns.own_days import number

    out = []
    if abs(number(mine["new_shares"]) - number(ruled["new_shares"])) > 1e-9:
        out.append(f"new shares {mine['new_shares']} against {ruled['new_shares']}")
    if abs(number(mine["cash"]) - number(ruled["cash"])) > 1e-9:
        out.append(f"cash {mine['cash']} against {ruled['cash']}")
    if (theirs is not None) != bool(mine["handed"]):
        out.append("one has a company handed out and the other has none")
    elif theirs is not None:
        if theirs["symbol"] != mine["handed"]:
            out.append(f"symbol {mine['handed']} against {theirs['symbol']}")
        if abs(number(theirs["rate_after_the_day"]) * number(ruled["new_shares"]) - number(mine["for_one_old_share"])) > 1e-9:
            out.append(f"for one old share {mine['for_one_old_share']} against {theirs['rate_after_the_day']} for one share after the day")
    return out


def main() -> None:
    import pandas as pd

    from research.lab import paths, prices, results
    from research.reviews.returns import own_days

    own = {(one["key"], date.fromisoformat(one["day"])): one for one in json.loads((HERE / "results" / "own_days.json").read_text(encoding="utf-8"))["each"]}
    mine = {(row["key"], row["day"]): row for row in own_days.terms()}
    with open(PHASE_2 / "returns_b_ruled.csv", encoding="utf-8", newline="") as handle:
        ruled = {(row["key"], date.fromisoformat(row["day"])): row for row in csv.DictReader(handle)}
    with open(PHASE_2 / "returns_b_terms.csv", encoding="utf-8", newline="") as handle:
        theirs = {(row["key"], date.fromisoformat(row["day"])): row for row in csv.DictReader(handle) if row["goes_in"] == "yes"}
    scratch = paths.scratch_db().parent
    frames = {name: pd.read_parquet(scratch / f"returns_part_b_{name}.parquet") for name in ("before", "after")}
    keys = {key for key, _ in ruled}
    saved = {name: {(row.key, row.day): row for row in frame[frame["key"].isin(keys)].itertuples(index=False)} for name, frame in frames.items()}
    files, each = prices.default_files(), []
    for at in sorted(set(ruled) | set(mine), key=lambda one: (one[1], one[0])):
        if at not in ruled or at not in mine:
            each.append({"key": at[0], "day": at[1], "only_in": "the lab's ruled rows" if at in ruled else "the reviewer's terms"})
            continue
        key, day = at
        hold, momentum = day_ratio(prices.stretches_for(key, files, adjusted="all"), day), day_ratio(prices.stretches_for(key, files, adjusted="split"), day)
        count = 1.0
        for when, factor in prices.share_splits(key, files):
            count *= factor if when == day else 1.0
        before, after, o = saved["before"].get(at), saved["after"].get(at), own[at]
        each.append({"key": key, "day": day, "ruling": ruled[at]["ruling"], "terms_differ": terms_differ(mine[at], ruled[at], theirs.get(at) if ruled[at]["how"] == "handed out" else None),
                     "own": {"a_holders_day": o["a_holders_day"], "as_ruled": o["as_ruled"], "with_no_cash_in_it": o["with_no_cash_in_it"], "count_factor": o["count_factor"]},
                     "the_lab_now": {"a_hold": hold, "momentum": momentum, "a_share_count": count},
                     "the_file_after": after and {"a_hold": after.returns, "momentum": after.momentum, "a_share_count": after.count},
                     "the_file_before": before and {"a_hold": before.returns, "momentum": before.momentum, "a_share_count": before.count},
                     "points": {"a_hold_off_as_ruled": (hold - o["as_ruled"]) * 100, "a_hold_off_a_holders": (hold - o["a_holders_day"]) * 100, "momentum_off_no_cash": (momentum - o["with_no_cash_in_it"]) * 100,
                                "the_file_after_off_the_lab_now": (after.returns - hold) * 100 if after else None},
                     "count_as_the_reviewers": abs(count - o["count_factor"]) < 1e-9})
    whole = [one for one in each if "only_in" not in one]
    out = {"what_it_is": __doc__, "ruled": len(ruled), "the_reviewers": len(mine), "on_one_side_only": [one for one in each if "only_in" in one],
           "terms_that_differ": [[one["key"], one["day"], one["terms_differ"]] for one in whole if one["terms_differ"]],
           "a_hold_off_as_ruled_by_over_0.05_points": [[one["key"], one["day"], round(one["points"]["a_hold_off_as_ruled"], 3)] for one in whole if abs(one["points"]["a_hold_off_as_ruled"]) > POINTS],
           "a_hold_off_a_holders_by_over_0.05_points": [[one["key"], one["day"], one["ruling"], round(one["points"]["a_hold_off_a_holders"], 3)] for one in whole if abs(one["points"]["a_hold_off_a_holders"]) > POINTS],
           "momentum_off_the_day_with_no_cash_by_over_0.05_points": [[one["key"], one["day"], one["ruling"], round(one["points"]["momentum_off_no_cash"], 2)] for one in whole if abs(one["points"]["momentum_off_no_cash"]) > POINTS],
           "a_share_count_not_the_reviewers": [[one["key"], one["day"], one["the_lab_now"]["a_share_count"], one["own"]["count_factor"]] for one in whole if not one["count_as_the_reviewers"]],
           "the_file_after_is_not_the_lab_now": [[one["key"], one["day"]] for one in whole if one["points"]["the_file_after_off_the_lab_now"] is None or abs(one["points"]["the_file_after_off_the_lab_now"]) > 1e-7],
           "momentum_changed": sum(bool(one["the_file_before"]) and abs(one["the_file_after"]["momentum"] / one["the_file_before"]["momentum"] - 1) > 1e-9 for one in whole),
           "a_share_count_changed": sum(bool(one["the_file_before"]) and abs(one["the_file_after"]["a_share_count"] / one["the_file_before"]["a_share_count"] - 1) > 1e-9 for one in whole),
           "each": each}
    for name, value in out.items():
        if name not in ("what_it_is", "each"):
            print(name, "|", json.dumps(value, default=str))
    print(results.write_new(HERE / "results" / "lab_days.json", out, default=str).name)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        from research.lab import paths
        from research.lab0 import guard

        guard.use_scratch(paths.scratch_db())
        main()
