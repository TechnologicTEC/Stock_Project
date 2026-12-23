"""
The count of what changed between the two tables of filed figures (research/workstreams/phase_2/filed_table_changes.py), on made-up facts.
No data file is read here.
"""
from __future__ import annotations

from datetime import date

import pandas as pd

from research.lab import filed_figures as filed
from research.workstreams.phase_2 import filed_table_changes as changed

D = date.fromisoformat


def row(end, value, *, tag="NetIncomeLoss", kind=filed.TWELVE, day="2022-05-01"):
    return {"date": D(day), "filings": "1", "item": "net_income", "tag": tag, "period_end": D(end), "kind": kind, "value": value}


def test_what_became_of_each_figure_is_counted_and_put_down_to_its_cause():
    old = pd.DataFrame([row("2021-12-31", 1.0), row("2022-03-31", 2.0), row("2022-06-30", 3.0), row("2022-09-30", 4.0), row("2022-03-31", 5.0, tag="ProfitLoss")])
    new = pd.DataFrame([row("2021-12-31", 1.0), row("2022-03-31", float("nan"), kind=filed.BLANKED), row("2022-06-30", 3.5), row("2022-12-31", 6.0),
                        row("2022-03-31", 5.5, tag="ProfitLoss"), row("2022-03-31", float("nan"), kind=filed.MARK)])

    assert changed.changes(old, new, {("1", "ProfitLoss")}) == {
        "the same": 1, "blank for two bases": 1, "another value or day: the way first made public": 1, "gone: the way first made public": 1,
        "there for the first time: the way first made public": 1, "another value or day: a period not yet over": 1}


def test_a_blank_that_only_an_older_version_makes_is_told_from_one_the_newest_makes():
    def fact(start, end, val, day):
        return {"start": start, "end": end, "val": val, "filed": day, "accn": day, "form": "10-Q"}

    three = [fact("2021-01-01", "2021-12-31", 100.0, "2022-02-20"), fact("2021-01-01", "2021-03-31", 20.0, "2021-05-01"), fact("2022-01-01", "2022-03-31", 26.0, "2022-05-01")]
    far_then_back = [fact("2021-01-01", "2021-03-31", 5.0, "2021-08-01"), fact("2021-01-01", "2021-03-31", 20.0, "2022-05-01")]

    kept = filed._second_versions
    assert changed.blanks(three + far_then_back, {}) == (1, 1)
    assert changed.blanks(three + far_then_back[:1], {}) == (1, 0) and changed.blanks(three, {}) == (0, 0)
    assert filed._second_versions is kept
