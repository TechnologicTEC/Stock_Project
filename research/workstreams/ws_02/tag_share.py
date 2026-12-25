"""The share of short_term_investments that came from each of SEC's tags, over the values of WS02-NOA. Its test plan in the registry says that the findings
report gives it. Counting only: NO RETURN IS READ, nothing goes through the harness, no call is made, and no month from June 2024 on is asked for. Written
and committed before it is run.

COUNTED: every name-month with a value of WS02-NOA (research/lab/features/ws_02/noa.py, unchanged), in every discovery and validation month. Each read
the line in one of two ways:
  a figure      of the day of the assets. Its tag is counted, and the shares are the lab's own (filed.share_by_tag)
  zero          the lab says that the blank may be one. It has no tag, and is counted by itself
The run stops unless the two add up to the values, and unless the values, the figures and the zeros are those already on file: the name-months of
coverage_change_<index>.json, and `how_noa_is_made` of the check's what_is_read_<index>.json.

    (from the working copy's top, one index a run) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.ws_02.tag_share sp500
"""
from __future__ import annotations

import json

import pandas as pd

from research.lab.features import filed
from research.lab.features.ws_02 import noa, parts
from research.workstreams.ws_02 import candidate_values as cv
from research.workstreams.ws_02 import features_match as fm

LINE = "short_term_investments"
REVIEW = cv.RESULTS.parents[2] / "reviews" / "ws_02" / "results"


def one_month(view) -> pd.Series:
    """For each name with a value: the tag its short-term investments came from, blank where they were read as zero."""
    has = noa.FEATURE.values(view).reindex(view.keys()).notna()
    figure = parts._ends_with_the_assets(view, LINE)
    return filed.figures(view, LINE)["tag"].where(figure)[has]


def shares(tags: list) -> dict:
    every = pd.concat(tags)
    return {"values": len(every), "read_as_a_figure": int(every.notna().sum()), "read_as_zero": int(every.isna().sum()),
            "share_of_the_figures_by_tag": filed.share_by_tag(tags), "figures_by_tag": {tag: int(n) for tag, n in every.dropna().astype(str).value_counts().items()}}


def hold(got: dict, covered: dict, read: dict) -> None:
    """Stops unless the counts are those already on file."""
    wanted = {"values": covered["coverage"]["after"]["each"]["WS02-NOA"]["name_months"], "read_as_a_figure": read["how_noa_is_made"]["short-term investments: figure"],
              "read_as_zero": read["how_noa_is_made"]["short-term investments: zero"]}
    if {name: got[name] for name in wanted} != wanted or sum(got["figures_by_tag"].values()) != got["read_as_a_figure"]:
        raise RuntimeError(f"the counts are not those on file: {got} beside {wanted}")


def some_months(job: tuple) -> list:
    from research.lab import run_settings

    index, labels = job
    lab = run_settings.for_index(index)
    months = [month for month in lab.months_in() if month.label in set(labels)]
    whole = lab.lab_tables(*cv.TABLES)
    panel, out = lab.panel(months, source=fm.NoSplits(), tables={**whole, "filed_figures": cv.trimmed(whole["filed_figures"], months[0].as_of, months[-1].as_of)}), []
    for month in months:
        out.append(one_month(panel.at(month.as_of)))
        panel.forget(month.as_of)
    return out


def main(index: str) -> None:
    from concurrent.futures import ProcessPoolExecutor

    from research.lab import run_settings, working_copy
    from research.lab.results import write_new

    cv._start()
    commit = working_copy.require_clean()
    labels = [month.label for month in run_settings.for_index(index).months_in()]
    size = -(-len(labels) // cv.WORKERS)
    with ProcessPoolExecutor(cv.WORKERS, initializer=cv._start) as pool:
        tags = [month for some in pool.map(some_months, [(index, labels[at:at + size]) for at in range(0, len(labels), size)]) for month in some]
    got = shares(tags)
    hold(got, *(json.loads(path.read_text(encoding="utf-8")) for path in (cv.RESULTS / f"coverage_change_{index}.json", REVIEW / f"what_is_read_{index}.json")))
    path = write_new(cv.RESULTS / f"tag_share_{index}.json", {
        "what_it_is": "the share of short_term_investments that came from each tag, over the values of WS02-NOA", "index": index, "commit": commit,
        "months": [labels[0], labels[-1], len(labels)], "no_return_read": True, **got})
    print(path.name, got)


if __name__ == "__main__":
    import sys

    from research.lab import pull

    with pull.no_network():
        main(*sys.argv[1:])
