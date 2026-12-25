"""Do WS-02's features give the values the list was measured with, and how many names have four of the seven? On filed figures only: NO RETURN IS
READ HERE, and nothing goes through the harness.

For every member of an index in every discovery and validation month: each feature's value beside the one candidate_values.py gives (the definitions
the list was committed with, fb2b1c0). The two are written apart and share only the lab's own helper. For WS02-ALL the other side is the lab's average
of candidate_values.py's own values.

THE RULE, WRITTEN BEFORE THE RUN (committed before the first run of this script). A feature matches where, over all the member months of the index:
  1. the same names are blank in both, and
  2. no value is infinite, and
  3. the largest difference between the two values is 0.000000001 (1e-9) or less, or for a value over 1 that share of its size.
And for equal inputs:
  4. two names of one month that stand on the same company's filings, with the same SIC code, have the same value TO THE LAST DIGIT in all eight.
How many values are equal to the last digit is written down too, with no rule taken from it. Anything else is a difference: it is mended or brought up
before any entry is run.

HOW MANY NAMES HAVE FOUR, by year (names_with_four_<index>.json): figures, with no rule taken from them.

HOW IT IS MADE QUICK, as candidate_values.py is: four workers, each handed only the rows its months can use. In the first month of each worker the
features are made again from the whole tables, as the harness hands them, and the run stops if one value differs.

    (from the working copy's top, one index a run) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.ws_02.features_match sp500
"""
from __future__ import annotations

from types import SimpleNamespace

import numpy as np
import pandas as pd

from research.lab.features import combination
from research.lab.features.ws_02 import combined
from research.workstreams.ws_02 import candidate_values as cv

ALL = combined.FEATURE.label.id
SEVEN = [one.label.id for one in combined.FEATURE.members]
NAMES = [*SEVEN, ALL]
LARGEST = 1e-9
FOUR = 4


class NoSplits:
    """A source that hands over a name with no splits and nothing else. Only Piotroski's score reads a share count, and it is not one of the seven."""

    def name(self, key, as_of, entry):
        return SimpleNamespace(splits=())


def ours(view) -> pd.DataFrame:
    """Every feature's values, as the harness would ask for them."""
    return pd.DataFrame({one.label.id: one.values(view) for one in (*combined.FEATURE.members, combined.FEATURE)}).reindex(view.keys())


def theirs(view) -> pd.DataFrame:
    """The list's own values of the same names, with whether each is a financial company."""
    got = cv.one_month(view, {}).set_index("key")
    values = pd.DataFrame({name: got[name.removeprefix("WS02-")] for name in SEVEN})
    values[ALL] = combination.combined({name: values[name] for name in SEVEN}, view.keys())
    return values.reindex(view.keys()).assign(financial=got["financial"])


def one_month(view) -> pd.DataFrame:
    """A row a name: ours, the list's (with "list " before the name), whether it is financial, and whose filings and which code it has."""
    whose, codes = view.table("filed_for"), view.table("sic_codes")
    filings, sic = (table[(table["date"] == view.as_of).to_numpy()].set_index("key")[column].reindex(view.keys()) for table, column in ((whose, "filings"), (codes, "sic")))
    out = ours(view).join(theirs(view).rename(columns={name: f"list {name}" for name in NAMES}))
    return out.assign(filings=filings, sic=sic).rename_axis("key").reset_index().assign(month=view.month.label)


# --- what is written down ----------------------------------------------------------------------------------

def beside(got: pd.Series, want: pd.Series) -> dict:
    """What is different between a feature's values and the list's, over the same rows."""
    mine, listed = got.to_numpy(dtype=float), want.to_numpy(dtype=float)
    one_blank, both = np.isnan(mine) != np.isnan(listed), ~np.isnan(mine) & ~np.isnan(listed)
    infinite = int((np.isinf(mine) | np.isinf(listed)).sum())
    finite = both & np.isfinite(mine) & np.isfinite(listed)
    apart = np.abs(mine[finite] - listed[finite]) / np.maximum(1.0, np.abs(listed[finite]))
    largest = float(apart.max()) if len(apart) else None
    return {"rows": len(mine), "with_a_value_in_both": int(both.sum()), "blank_in_both": int((np.isnan(mine) & np.isnan(listed)).sum()),
            "blank_in_one_only": int(one_blank.sum()), "infinite": infinite, "equal_to_the_last_digit": int((apart == 0).sum()), "largest_difference": largest,
            "matches": bool(not one_blank.any() and not infinite and largest is not None and largest <= LARGEST)}


def same_company(frame: pd.DataFrame) -> dict:
    """The names of one month that stand on the same filings with the same code: do they have the same values? A blank beside a blank is the same."""
    rows = frame[frame["filings"].notna()].assign(sic=lambda one: one["sic"].astype(object).where(one["sic"].notna(), "none"))
    groups = rows.groupby(["month", "filings", "sic"])
    many = rows[groups["key"].transform("count") > 1]
    unequal = {}
    for name in NAMES:
        each = many.groupby(["month", "filings", "sic"])[name]
        unequal[name] = int(((each.nunique() > 1) | ((each.count() > 0) & (each.count() < each.size()))).sum())
    return {"groups_of_names": int(many.groupby(["month", "filings", "sic"]).ngroups), "keys": sorted(set(many["key"])), "groups_with_unequal_values": unequal,
            "all_equal": not any(unequal.values())}


def _pct(part: float, whole: float) -> float | None:
    return round(100.0 * part / whole, 1) if whole else None


def names_with_four(frame: pd.DataFrame) -> dict:
    """By year and in all: the members a month, those not financial, and those with a value in four or more of the seven."""
    frame = frame.assign(has=frame[SEVEN].notna().sum(axis=1), year=frame["month"].str[:4])
    if ((frame["has"] >= FOUR) != frame[ALL].notna()).any():
        raise ValueError("a name with four of the seven has no value in the combination, or one with fewer has")

    def of(rows: pd.DataFrame) -> dict:
        rest, months = rows[~rows["financial"]], rows["month"].nunique()
        each = rows.groupby("month")["has"].agg(lambda has: int((has >= FOUR).sum()))
        return {"months": months, "members_a_month": round(len(rows) / months, 1), "not_financial_a_month": round(len(rest) / months, 1),
                "with_four_a_month": round(float(each.mean()), 1), "fewest_in_a_month": int(each.min()),
                "with_four_pct_of_all_members": _pct(each.sum(), len(rows)), "with_four_pct_of_those_not_financial": _pct((rest["has"] >= FOUR).sum(), len(rest)),
                "how_many_of_the_seven_pct_of_those_not_financial": {str(n): _pct((rest["has"] == n).sum(), len(rest)) for n in range(len(SEVEN) + 1)}}

    return {"window": of(frame), "by_year": {year: of(rows) for year, rows in frame.groupby("year")}}


def compared(frame: pd.DataFrame) -> dict:
    each = {name: beside(frame[name], frame[f"list {name}"]) for name in NAMES}
    same = same_company(frame)
    return {"every_feature_matches": all(one["matches"] for one in each.values()), "equal_inputs_give_equal_values": same["all_equal"], "each": each,
            "names_of_one_company": same}


# --- the run -----------------------------------------------------------------------------------------------

def some_months(job: tuple) -> pd.DataFrame:
    """The rows of a run of months. The features of the first are made from the whole tables too."""
    from research.lab import run_settings

    index, labels = job
    lab = run_settings.for_index(index)
    months = [month for month in lab.months_in() if month.label in set(labels)]
    whole = lab.lab_tables(*cv.TABLES)
    again = ours(lab.panel(months[:1], source=NoSplits(), tables=whole).at(months[0].as_of))
    panel = lab.panel(months, source=NoSplits(), tables={**whole, "filed_figures": cv.trimmed(whole["filed_figures"], months[0].as_of, months[-1].as_of)})
    pd.testing.assert_frame_equal(ours(panel.at(months[0].as_of)), again, check_exact=True)
    parts = []
    for month in months:
        parts.append(one_month(panel.at(month.as_of)))
        panel.forget(month.as_of)
    return pd.concat(parts, ignore_index=True)


def main(index: str) -> None:
    from concurrent.futures import ProcessPoolExecutor

    from research.lab import paths, run_settings, working_copy
    from research.lab.results import write_new
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    commit = working_copy.require_clean()
    labels = [month.label for month in run_settings.for_index(index).months_in()]
    size = -(-len(labels) // cv.WORKERS)
    jobs = [(index, labels[at:at + size]) for at in range(0, len(labels), size)]
    with ProcessPoolExecutor(cv.WORKERS, initializer=cv._start) as pool:
        frame = pd.concat(list(pool.map(some_months, jobs)), ignore_index=True)
    about = {"index": index, "commit": commit, "months": [labels[0], labels[-1], len(labels)], "member_months": len(frame), "no_return_read": True}
    got = {"what_it_is": "WS-02's features beside the list's own values", **about, "largest_allowed": LARGEST,
           "months_made_from_the_whole_tables_too": [job[1][0] for job in jobs], **compared(frame)}
    four = {"what_it_is": "how many names have a value in four or more of WS-02's seven", **about, **names_with_four(frame)}
    print(index, "every feature matches:", got["every_feature_matches"], "| equal inputs, equal values:", got["equal_inputs_give_equal_values"],
          "| written to", write_new(cv.RESULTS / f"features_match_{index}.json", got).name, "and", write_new(cv.RESULTS / f"names_with_four_{index}.json", four).name)


if __name__ == "__main__":
    import sys

    from research.lab import pull

    with pull.no_network():
        main(*sys.argv[1:])
