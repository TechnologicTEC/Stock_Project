"""
The red team's own 13 features (blind_features.py, committed before the workstream's feature code was opened) beside the
workstream's (research/lab/features/ws_06/), for every member of an index in every discovery and validation month. On closes
only: NO RETURN IS COMPUTED OR READ HERE, the harness is not run, and no month from June 2024 on is asked for.

Both versions are handed the same view: the lab's own panel, source and two ready-made tables, as a run of the harness is
(research.lab.run_settings.for_index). So what is compared is the arithmetic and the reading of the registry's words: the
sign, the month and the window each reads, and which name each value belongs to.

THE RULE is in blind_features.py, committed before this file was written: for an entry, an index and a month the two agree
when the same names have a value and every value is within 1e-9 x max(1, |value|) of the other. Everything else is counted
and shown.

WHAT IS WRITTEN DOWN, an entry at a time
  months                   months in which either version gives any name a value; the first of them in each version
  name_months              with a value in mine, in theirs, in both, in one only (the first five of each kind)
  values_apart             name-months in both whose values differ by more than the rule allows (the first five)
  largest_difference       over the name-months in both
  months_that_agree        by the rule
  lowest_rank_correlation  the lowest month's Spearman rank correlation of the two, over the names in both
THE AS-OF DAY, a month at a time: the scoring day is before the entry day and is the last market day of the calendar month
before it, and no name was handed a close dated after it.
WS06-SEASON'S MONTH: the workstream's values beside mine as registered, beside the return one calendar month EARLIER and
one LATER; and, for the month entered in June 2020, the two month ends five names' values were read from.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.ws_06.compare_features sp500
    and the same with sp400
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from research.reviews.ws_06 import blind_features

TOLERANCE = 1e-9
SEASON_SHIFTS = (1, -1)                          # +1: one calendar month earlier than registered; -1: one later
EXAMPLE_MONTH = "2020-06"                        # the registry's own example: "a hold entered in June 2020, scored at the end of May"
RESULTS = Path(__file__).resolve().parent / "results"


def the_workstreams() -> dict:
    from research.lab.features.ws_06 import boll, golden, high52, indmom, lowivol, lowvol, macd, resmom, rev1m, revind, rsi, season, steady

    modules = {"WS06-REV1M": rev1m, "WS06-LOWVOL": lowvol, "WS06-SEASON": season, "WS06-HIGH52": high52, "WS06-REVIND": revind,
               "WS06-INDMOM": indmom, "WS06-GOLDEN": golden, "WS06-RSI": rsi, "WS06-MACD": macd, "WS06-BOLL": boll, "WS06-LOWIVOL": lowivol,
               "WS06-STEADY": steady, "WS06-RESMOM": resmom}
    return {entry: module.FEATURE for entry, module in modules.items()}


def with_a_value(series: pd.Series) -> pd.Series:
    series = series.astype("float64")
    return series[np.isfinite(series.to_numpy())]


def rank_correlation(one: np.ndarray, other: np.ndarray) -> float | None:
    if len(one) < 3 or len(set(one.tolist())) < 2 or len(set(other.tolist())) < 2:
        return None
    return float(pd.Series(one).rank().corr(pd.Series(other).rank()))


def beside(mine: pd.Series, theirs: pd.Series) -> dict:
    """One month of one entry: what differs between two {name: value}, each holding only names with a value."""
    only_mine, only_theirs = sorted(set(mine.index) - set(theirs.index)), sorted(set(theirs.index) - set(mine.index))
    both = sorted(set(mine.index) & set(theirs.index))
    a, b = mine.reindex(both).to_numpy(dtype="float64"), theirs.reindex(both).to_numpy(dtype="float64")
    gap = np.abs(a - b)
    apart = gap > TOLERANCE * np.maximum(1.0, np.abs(a))
    return {"mine": len(mine), "theirs": len(theirs), "both": len(both), "only_mine": only_mine, "only_theirs": only_theirs,
            "apart": [(both[i], float(a[i]), float(b[i])) for i in np.flatnonzero(apart)],
            "largest": float(gap.max()) if len(gap) else None, "equal_to_the_last_digit": int((gap == 0).sum()),
            "rank_correlation": rank_correlation(a, b),
            "agrees": not only_mine and not only_theirs and not apart.any()}


class Tally:
    """One entry over all the months."""

    def __init__(self):
        self.months = self.agree = self.mine = self.theirs = self.both = self.last_digit = 0
        self.first_mine = self.first_theirs = None
        self.only_mine, self.only_theirs, self.apart, self.largest, self.lowest = [], [], [], None, None
        self.n_only_mine = self.n_only_theirs = self.n_apart = 0

    def add(self, label: str, got: dict) -> None:
        if not got["mine"] and not got["theirs"]:
            return
        self.months += 1
        self.agree += bool(got["agrees"])
        self.mine, self.theirs, self.both = self.mine + got["mine"], self.theirs + got["theirs"], self.both + got["both"]
        self.last_digit += got["equal_to_the_last_digit"]
        self.first_mine = self.first_mine or (label if got["mine"] else None)
        self.first_theirs = self.first_theirs or (label if got["theirs"] else None)
        self.n_only_mine, self.n_only_theirs, self.n_apart = (self.n_only_mine + len(got["only_mine"]), self.n_only_theirs + len(got["only_theirs"]),
                                                              self.n_apart + len(got["apart"]))
        self.only_mine += [f"{label} {key}" for key in got["only_mine"]][:max(0, 5 - len(self.only_mine))]
        self.only_theirs += [f"{label} {key}" for key in got["only_theirs"]][:max(0, 5 - len(self.only_theirs))]
        self.apart += [{"month": label, "key": key, "mine": a, "theirs": b} for key, a, b in got["apart"]][:max(0, 5 - len(self.apart))]
        if got["largest"] is not None:
            self.largest = got["largest"] if self.largest is None else max(self.largest, got["largest"])
        if got["rank_correlation"] is not None:
            self.lowest = got["rank_correlation"] if self.lowest is None else min(self.lowest, got["rank_correlation"])

    def told(self) -> dict:
        return {"months": self.months, "first_month_mine": self.first_mine, "first_month_theirs": self.first_theirs,
                "months_that_agree": self.agree,
                "name_months": {"mine": self.mine, "theirs": self.theirs, "both": self.both, "only_mine": self.n_only_mine,
                                "only_theirs": self.n_only_theirs, "first_only_mine": self.only_mine, "first_only_theirs": self.only_theirs},
                "values_apart": self.n_apart, "first_values_apart": self.apart, "equal_to_the_last_digit": self.last_digit,
                "largest_difference": self.largest, "lowest_rank_correlation": self.lowest,
                "agrees": bool(self.months and self.agree == self.months)}


def month_end_days(view, key: str, backs: tuple) -> dict:
    """The day and close of a name's month end `back` calendar months before the scoring day's month, for each of `backs`."""
    x = blind_features.Closes(view.name(key).prices, view.as_of)
    this_month, out = view.as_of.year * 12 + view.as_of.month - 1, {}
    for back in backs:
        days = [i for i, day in enumerate(x.days) if day.year * 12 + day.month - 1 == this_month - back]
        out[f"{back} months before"] = {"day": x.days[days[-1]].isoformat(), "close": float(x.c[days[-1]])} if days else None
    return out


def measure(index: str) -> dict:
    from research.lab import calendar, run_settings

    lab = run_settings.for_index(index)
    months = lab.months_in()
    if any(calendar.split_of_month(month.label) not in ("discovery", "validation") for month in months):
        raise RuntimeError("a month outside discovery and validation was handed over: nothing is measured")
    panel = lab.panel(months, source=lab.source(), tables=lab.lab_tables("sic_codes", "spy_closes"))
    features = the_workstreams()
    tallies = {entry: Tally() for entry in blind_features.IDS}
    shifted = {shift: {"months": 0, "months_that_agree": 0, "rank_correlations": []} for shift in (0,) + SEASON_SHIFTS}
    days, example, market_days = [], None, sorted(lab.days)
    for month in months:
        view = panel.at(month.as_of)
        keys = view.keys()
        mine = blind_features.all_entries(view, season_shifts=SEASON_SHIFTS)
        newest = [x.index[-1] for x in (view.name(key).prices for key in keys) if len(x)]
        i = market_days.index(month.entry)
        days.append({"month": month.label, "as_of": month.as_of.isoformat(), "entry": month.entry.isoformat(),
                     "as_of_is_the_market_day_before_entry": market_days[i - 1] == month.as_of,
                     "as_of_is_in_the_month_before": (month.as_of.year * 12 + month.as_of.month) + 1 == month.entry.year * 12 + month.entry.month,
                     "newest_close_handed": max(newest).isoformat() if newest else None,
                     "a_close_after_the_as_of_day": bool(newest and max(newest) > month.as_of), "names": len(keys)})
        for entry, feature in features.items():
            theirs = with_a_value(feature.values(view))
            tallies[entry].add(month.label, beside(mine[entry], theirs))
            if entry == "WS06-SEASON":
                for shift, name in ((0, entry), *((shift, f"{entry} shifted {shift:+d}") for shift in SEASON_SHIFTS)):
                    got = beside(mine[name], theirs)
                    if got["mine"] or got["theirs"]:
                        shifted[shift]["months"] += 1
                        shifted[shift]["months_that_agree"] += bool(got["agrees"])
                        if got["rank_correlation"] is not None:
                            shifted[shift]["rank_correlations"].append(got["rank_correlation"])
                if month.label == EXAMPLE_MONTH:
                    example = {"month": month.label, "as_of": month.as_of.isoformat(), "entry": month.entry.isoformat(),
                               "names": [{"key": key, "mine": float(mine[entry][key]), "theirs": float(theirs[key]),
                                          **month_end_days(view, key, (11, 12))} for key in sorted(set(mine[entry].index) & set(theirs.index))[:5]]}
        panel.forget(month.as_of)
    each = {entry: tally.told() for entry, tally in tallies.items()}
    season = {("as registered" if shift == 0 else f"shifted {shift:+d} ({'one month earlier' if shift > 0 else 'one month later'})"):
              {"months": got["months"], "months_that_agree": got["months_that_agree"],
               "mean_rank_correlation_with_the_workstreams": float(np.mean(got["rank_correlations"])) if got["rank_correlations"] else None,
               "lowest": float(np.min(got["rank_correlations"])) if got["rank_correlations"] else None,
               "highest": float(np.max(got["rank_correlations"])) if got["rank_correlations"] else None}
              for shift, got in shifted.items()}
    return {"index": index, "months": [months[0].label, months[-1].label, len(months)], "tolerance": TOLERANCE, "no_return_read": True,
            "every_entry_agrees": all(one["agrees"] for one in each.values()), "each": each,
            "the_as_of_day": {"months": len(days), "every_as_of_is_the_market_day_before_entry": all(d["as_of_is_the_market_day_before_entry"] for d in days),
                              "every_as_of_is_in_the_month_before": all(d["as_of_is_in_the_month_before"] for d in days),
                              "months_with_a_close_after_the_as_of_day": sum(d["a_close_after_the_as_of_day"] for d in days), "by_month": days},
            "seasons_month": {"against": season, "example": example}}


def main(index: str) -> None:
    from research.lab import paths, results
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    got = measure(index)
    written = results.write_new(RESULTS / f"compare_features_{index}.json", got)
    print(index, got["months"], "every entry agrees:", got["every_entry_agrees"], "| written to", written.name)
    for entry, one in got["each"].items():
        print(f"  {entry:13s} months {one['months']:3d} agree {one['months_that_agree']:3d} | both {one['name_months']['both']:6d} "
              f"only mine {one['name_months']['only_mine']} only theirs {one['name_months']['only_theirs']} apart {one['values_apart']} "
              f"largest {one['largest_difference']}")


if __name__ == "__main__":
    import sys

    from research.lab import pull

    with pull.no_network():
        main(*sys.argv[1:])
