"""
Whom the industry codes leave out (WS06-REVIND and WS06-INDMOM read the lab's table of SIC codes, today's code applied to
the past: known limit WS00-L1). A count for the red team's review, from the membership months and the table of codes
alone: NO PRICE AND NO RETURN IS READ.

THE QUESTION. A name gets a value from either entry only if it has a code and at least 5 members of the month share its
two-digit code. If the names left out are mostly names that later left the index, the two entries are measured on a
picked set of names, and their headline is not about the whole index. So, for each index over the 101 months:
  - member months, and how many have a code, for names of today's index and for past names (a key with "@" in it);
  - member months in a two-digit group of 5 or more (counted over the members that have a code: the most a feature that
    reads the codes can cover; the entries also need a value from prices);
  - the number of such groups in a month, and the share of covered member months that the three largest groups hold.
Nothing is judged by a rule here: the figures go into the review as they come.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.ws_06.codes_coverage
"""
from __future__ import annotations

from collections import Counter
from pathlib import Path

import numpy as np

RESULT = Path(__file__).resolve().parent / "results" / "codes_coverage.json"
SMALLEST_GROUP = 5


def count(index: str) -> dict:
    from research.lab import run_settings

    lab = run_settings.for_index(index)
    months = lab.months_in()
    table = lab.lab_table("sic_codes")
    by_day: dict = {}
    for day, key, sic in zip(table.frame["date"], table.frame["key"], table.frame["sic"]):
        by_day.setdefault(day, {})[key] = sic[:2]
    tally = Counter()
    groups_a_month, top_three_share, covered_a_month = [], [], []
    for month in months:
        keys, codes = list(lab.members[month.label]), by_day.get(month.as_of, {})
        sizes = Counter(codes[key] for key in keys if key in codes)
        big = {code: size for code, size in sizes.items() if size >= SMALLEST_GROUP}
        for key in keys:
            kind = "past" if "@" in key else "today"
            tally[f"{kind}: member months"] += 1
            tally[f"{kind}: with a code"] += key in codes
            tally[f"{kind}: in a group of 5 or more"] += key in codes and codes[key] in big
        covered = sum(big.values())
        groups_a_month.append(len(big))
        covered_a_month.append(covered / len(keys) if keys else 0.0)
        top_three_share.append(sum(sorted(big.values(), reverse=True)[:3]) / covered if covered else 0.0)
    total = {what: tally[f"today: {what}"] + tally[f"past: {what}"] for what in ("member months", "with a code", "in a group of 5 or more")}

    def shares(kind: str | None) -> dict:
        got = total if kind is None else {what: tally[f"{kind}: {what}"] for what in total}
        n = got["member months"]
        return {**got, "pct_with_a_code": round(100.0 * got["with a code"] / n, 1) if n else None,
                "pct_in_a_group_of_5_or_more": round(100.0 * got["in a group of 5 or more"] / n, 1) if n else None}

    return {"index": index, "months": [months[0].label, months[-1].label, len(months)], "table": {k: v for k, v in table.about.items() if k != "limit"},
            "all": shares(None), "names_of_todays_index": shares("today"), "past_names": shares("past"),
            "two_digit_groups_of_5_or_more_a_month": {"middle": float(np.median(groups_a_month)), "fewest": min(groups_a_month), "most": max(groups_a_month)},
            "share_of_members_covered_a_month": {"middle": float(np.median(covered_a_month)), "lowest": min(covered_a_month), "highest": max(covered_a_month)},
            "share_of_the_covered_in_the_three_largest_groups": {"middle": float(np.median(top_three_share)), "lowest": min(top_three_share),
                                                                 "highest": max(top_three_share)}}


def main() -> None:
    from research.lab import paths, results
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    got = {"what": "whom the SIC codes leave out of WS06-REVIND and WS06-INDMOM; no price and no return read", "no_return_read": True,
           "sp500": count("sp500"), "sp400": count("sp400")}
    written = results.write_new(RESULT, got, default=str)
    print(written.name)
    for index in ("sp500", "sp400"):
        one = got[index]
        print(index, "all", one["all"], "| today", one["names_of_todays_index"], "| past", one["past_names"])
        print("  groups a month", one["two_digit_groups_of_5_or_more_a_month"], "| three largest", one["share_of_the_covered_in_the_three_largest_groups"])


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
