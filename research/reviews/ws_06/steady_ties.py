"""
WS06-STEADY: names that the definition makes equal, and the values the workstream's code gives them. On closes only: NO
RETURN IS COMPUTED OR READ.

WHY. tie_to_reports.py found that 12 of the 13 entries' reports come back from the red team's values in every month, and
WS06-STEADY's do not: the members and the names with a value agree, but the top fifth's turnover differs in about 40 of 87
months in each index, and so does the count of months in which equal values cross an edge. The two versions' values differ
by 1e-16 at most, so the difference is in the order of names whose values should be the same.

WHAT IS COUNTED. The value is the share of up days less the share of down days over 231 steps. The red team's version
works it out as (ups - downs) / 231, so two names with the same ups less downs have the same number to the last digit. The
workstream's works it out as ups / 231 - downs / 231 (research/lab/features/ws_06/steady.py: `(steps > 0).mean() -
(steps < 0).mean()`), which is the registry's wording taken literally. In floating point the two are not always the same
number: 120 / 231 - 100 / 231 and 121 / 231 - 101 / 231 differ in the last digit, though both are 20 / 231. So this script
counts, for each month:
  - the names with a value, and how many different values there are in each version;
  - the names that share their value with another name, in each version;
  - the names whose rank (equal values sharing their average rank, as the harness's rank IC ranks them) is not the same
    in the two versions, and the correlation of the two versions' ranks.
From that correlation comes the most the month's rank IC could differ between the two versions, whatever the returns
were: root(2 x (1 - correlation)). It is a ceiling, not an estimate: the rank IC itself needs returns, which are not read.
Nothing is judged by a rule here: the figures go into the review as they come.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.ws_06.steady_ties sp500
    and the same with sp400
"""
from __future__ import annotations

import math
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

from research.reviews.ws_06 import blind_features

RESULTS = Path(__file__).resolve().parent / "results"


def shared(values: pd.Series) -> int:
    """How many names have a value that another name has too."""
    counts = Counter(values.tolist())
    return sum(n for n in counts.values() if n > 1)


def measure(index: str) -> dict:
    from research.lab import calendar, run_settings
    from research.lab.features.ws_06 import steady

    lab = run_settings.for_index(index)
    months = lab.months_in()
    if any(calendar.split_of_month(month.label) not in ("discovery", "validation") for month in months):
        raise RuntimeError("a month outside discovery and validation was handed over: nothing is measured")
    panel = lab.panel(months, source=lab.source())
    rows = []
    for month in months:
        view = panel.at(month.as_of)
        theirs = steady.FEATURE.values(view).astype("float64").dropna()
        closes = {key: blind_features.Closes(view.name(key).prices, month.as_of) for key in view.keys()}
        mine = pd.Series({key: blind_features.steady(x) for key, x in closes.items() if x.fresh() and blind_features.steady(x) is not None}, dtype="float64")
        panel.forget(month.as_of)
        if not len(mine) and not len(theirs):
            continue
        if set(mine.index) != set(theirs.index):
            raise RuntimeError(f"{month.label}: the two versions do not give the same names a value")
        keys = sorted(mine.index)
        a, b = mine.reindex(keys), theirs.reindex(keys)
        rank_a, rank_b = a.rank(), b.rank()
        corr = float(rank_a.corr(rank_b))
        rows.append({"month": month.label, "names": len(keys), "largest_difference_in_value": float((a - b).abs().max()),
                     "different_values": {"mine": int(a.nunique()), "theirs": int(b.nunique())},
                     "names_sharing_a_value": {"mine": shared(a), "theirs": shared(b)},
                     "names_whose_rank_differs": int((rank_a != rank_b).sum()),
                     "largest_move_in_rank": float((rank_a - rank_b).abs().max()),
                     "correlation_of_the_two_ranks": corr, "most_the_rank_ic_could_differ": math.sqrt(max(0.0, 2.0 * (1.0 - corr)))})

    def over(pick) -> dict:
        values = [pick(row) for row in rows]
        return {"middle": float(np.median(values)), "lowest": float(min(values)), "highest": float(max(values))}

    names = sum(row["names"] for row in rows)
    return {"index": index, "months_with_a_value": len(rows), "no_return_read": True, "name_months": names,
            "largest_difference_in_value": max(row["largest_difference_in_value"] for row in rows),
            "different_values_a_month": {"mine": over(lambda row: row["different_values"]["mine"]), "theirs": over(lambda row: row["different_values"]["theirs"])},
            "share_of_name_months_sharing_a_value": {"mine": sum(row["names_sharing_a_value"]["mine"] for row in rows) / names,
                                                    "theirs": sum(row["names_sharing_a_value"]["theirs"] for row in rows) / names},
            "share_of_name_months_whose_rank_differs": sum(row["names_whose_rank_differs"] for row in rows) / names,
            "largest_move_in_rank": max(row["largest_move_in_rank"] for row in rows),
            "correlation_of_the_two_ranks": over(lambda row: row["correlation_of_the_two_ranks"]),
            "most_the_rank_ic_could_differ_a_month": over(lambda row: row["most_the_rank_ic_could_differ"]),
            "most_the_mean_rank_ic_could_differ": float(np.mean([row["most_the_rank_ic_could_differ"] for row in rows])),
            "by_month": rows}


def main(index: str) -> None:
    from research.lab import paths, results
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    got = measure(index)
    written = results.write_new(RESULTS / f"steady_ties_{index}.json", got)
    print(index, "months", got["months_with_a_value"], "| written to", written.name)
    print("  different values a month:", got["different_values_a_month"])
    print("  share sharing a value:", got["share_of_name_months_sharing_a_value"], "| share whose rank differs:", got["share_of_name_months_whose_rank_differs"])
    print("  rank correlation:", got["correlation_of_the_two_ranks"], "| most the mean rank IC could differ:", got["most_the_mean_rank_ic_could_differ"])


if __name__ == "__main__":
    import sys

    from research.lab import pull

    with pull.no_network():
        main(*sys.argv[1:])
