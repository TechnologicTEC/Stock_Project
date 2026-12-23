"""Do the 12 features give the values the list was measured with? On closes only: NO RETURN IS READ HERE.

For every member of an index in every discovery and validation month, each feature's value, read through the same panel, source
and ready-made tables a run of the harness is handed, beside the value candidate_shapes.py gives (the definitions the list was
committed with, c2ce773 and ff94a20).

THE RULE, WRITTEN BEFORE THE RUN (committed before the first run of this script). A feature matches where, over all the member
months asked for:
  1. the same names are blank in both, and
  2. no value is infinite, and
  3. the largest difference between the two values is 0.000000001 (1e-9) or less.
How many values are equal to the last digit is written down too, and no rule is taken from it. Anything else is a difference:
it is mended or brought up before any entry is run.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.ws_06.features_match sp500 first
    and the same with "second", and with sp400: the months in two halves, four runs that can go side by side
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from research.workstreams.ws_06 import candidate_shapes, run_entry

LARGEST = 1e-9
HALVES = ("first", "second")
RESULTS = Path(__file__).resolve().parent / "results"


def half_of(months: list, half: str) -> list:
    """The first or the second half of the months; the two together are all of them, each once."""
    middle = (len(months) + 1) // 2
    return {"first": months[:middle], "second": months[middle:]}[half]


def beside(got: pd.Series, want: pd.Series) -> dict:
    """What is different between a feature's values and the list's, over the same (month, name) rows."""
    if list(got.index) != list(want.index):
        raise ValueError("the two are not over the same names in the same order")
    ours, theirs = got.to_numpy(dtype=float), want.to_numpy(dtype=float)
    one_blank = np.isnan(ours) != np.isnan(theirs)
    both = ~np.isnan(ours) & ~np.isnan(theirs)
    infinite = int((np.isinf(ours) | np.isinf(theirs)).sum())
    apart = np.abs(ours[both] - theirs[both])
    largest = float(apart.max()) if len(apart) else None
    return {"rows": len(ours), "with_a_value_in_both": int(both.sum()), "blank_in_both": int((np.isnan(ours) & np.isnan(theirs)).sum()),
            "blank_in_one_only": int(one_blank.sum()), "first_blank_in_one_only": [str(row) for row in got.index[one_blank][:5]],
            "infinite": infinite, "equal_to_the_last_digit": int((apart == 0).sum()), "largest_difference": largest,
            "matches": bool(not one_blank.any() and not infinite and largest is not None and largest <= LARGEST)}


def measure(index: str, half: str) -> dict:
    from research.lab import loader, paths, run_settings

    lab = run_settings.for_index(index)
    months, spy = half_of(lab.months_in(), half), lab.spy_closes()
    facts = pd.read_parquet(paths.panels("phase1", f"universe_{index}.parquet"), columns=["month", "ticker", "sic"])
    codes = {(row.month, row.ticker): str(row.sic).zfill(4)[:2] for row in facts.itertuples() if isinstance(row.sic, str)}
    panel = lab.panel(months, source=lab.source(), tables=lab.lab_tables("sic_codes", "spy_closes"))
    ours, theirs = {name: [] for name in run_entry.ENTRIES}, {name: [] for name in run_entry.ENTRIES}
    for month in months:
        keys = list(lab.members[month.label])
        rows = [{"key": key, "group": codes.get((month.label, key)),
                 **candidate_shapes.values(loader.segment_closes(lab.load_price_only(key), month.as_of)[0], month.as_of, spy)} for key in keys]
        want = candidate_shapes.with_groups(pd.DataFrame(rows)).set_index("key")
        view, place = panel.at(month.as_of), [f"{month.label} {key}" for key in keys]
        for name, (feature, _) in run_entry.ENTRIES.items():
            ours[name].append(pd.Series(feature.values(view).reindex(keys).to_numpy(dtype=float), index=place))
            theirs[name].append(pd.Series(want[name.removeprefix("WS06-")].reindex(keys).to_numpy(dtype=float), index=place))
        panel.forget(month.as_of)
    each = {name: beside(pd.concat(ours[name]), pd.concat(theirs[name])) for name in ours}
    return {"index": index, "half": half, "months": [months[0].label, months[-1].label, len(months)], "largest_allowed": LARGEST,
            "no_return_read": True, "every_feature_matches": all(one["matches"] for one in each.values()), "each": each}


def main(index: str, half: str) -> None:
    from research.lab import paths, results
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    got = measure(index, half)
    written = results.write_new(RESULTS / f"features_match_{index}_{half}.json", got)
    print(index, half, got["months"], "every feature matches:", got["every_feature_matches"], "| written to", written.name)


if __name__ == "__main__":
    import sys

    from research.lab import pull

    with pull.no_network():
        main(*sys.argv[1:])
