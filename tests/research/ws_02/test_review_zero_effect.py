"""The checker's measure of how far the zero readings move two entries' rankings (research/reviews/ws_02/zero_effect.py), on
made-up filings and made-up facts. No return is read and no file of SEC's is opened."""
from __future__ import annotations

from datetime import date

import pandas as pd
import pytest

from research.reviews.ws_02 import compare, zero_effect, zero_readings
from research.reviews.ws_02 import own_version as own
from tests.research.ws_02 import made_up
from tests.research.ws_02.test_review_what_is_read import OneMonth
from tests.research.ws_02.test_review_zero_readings import body, fact

D = date.fromisoformat


def test_the_largest_figure_is_taken_and_never_a_sum():
    facts = zero_readings.Facts([body(SeniorLongTermNotes=[fact("2021-12-31", 400.0, "2022-02-20")], LongTermNotesPayable=[fact("2021-12-31", 400.0, "2022-02-20")],
                                      NotesPayable=[fact("2021-12-31", 450.0, "2022-02-20")], AvailableForSaleSecuritiesCurrent=[
                                          fact("2021-12-31", 60.0, "2022-02-20"), fact("2020-12-31", 20.0, "2021-02-20")])])
    day, before, as_of = D("2021-12-31"), D("2020-12-31"), D("2022-05-31")
    assert zero_effect.other_amount("long_term_debt", facts, day, as_of, None) == 400.0          # a tag that says long-term comes before a total
    assert zero_effect.other_amount("long_term_debt", facts, day, as_of, None, totals=True) == 400.0
    only_a_total = zero_readings.Facts([body(NotesPayable=[fact("2021-12-31", 450.0, "2022-02-20")])])
    assert zero_effect.other_amount("long_term_debt", only_a_total, day, as_of, None) == 0.0
    assert zero_effect.other_amount("long_term_debt", only_a_total, day, as_of, None, totals=True) == 450.0
    assert zero_effect.other_change("short_term_investments", facts, day, before, as_of) == 40.0
    assert zero_effect.other_change("short_term_borrowings", facts, day, before, as_of) == 0.0


def test_a_fifth_that_changes_is_counted():
    names = [f"N{i:02d}" for i in range(10)]
    registered = pd.Series(range(10), index=names, dtype="float64")
    moved = registered.copy()
    moved["N00"] = 99.0                                       # the lowest name goes to the top
    assert zero_effect.fifth_changed(registered, registered, True) == 0.0
    assert zero_effect.fifth_changed(registered, moved, True) == 0.5 and zero_effect.fifth_changed(registered, moved, False) == 0.5


def test_the_values_that_move_are_counted_with_their_size():
    lacks = ("short_term_investments",)
    companies = {"HELD": made_up.company(without=lacks), "NONE": made_up.company(without=lacks), "PLAIN": made_up.company(),
                 "TWICE": made_up.company(times=2), "MORE": made_up.company(gross_profit=(500.0, 340.0))}
    view = made_up.view(companies)
    label = made_up.MONTH.label
    tables = own.Tables(view.table("filed_figures"), view.table("filed_for"),
                        pd.DataFrame([(label, made_up.AS_OF, name) for name in companies], columns=["month", "as_of", "key"]),
                        pd.DataFrame([(label, name, "3571") for name in companies], columns=["month", "key", "sic"]))
    held = zero_readings.Facts([body(AvailableForSaleSecuritiesCurrent=[fact("2021-12-31", 60.0, "2022-02-20"), fact("2020-12-31", 20.0, "2021-02-20")])])
    features, _ = compare.the_workstreams()
    got = zero_effect.read([made_up.MONTH], OneMonth(view), tables, features, facts_of=lambda name: held if name == "HELD" else zero_readings.Facts([body()]))
    noa, accr = got["each"]["WS02-NOA"], got["each"]["WS02-ACCR"]
    assert noa["values"] == 5 and noa["values_that_move"] == 1 and noa["by_over_0.01"] == 1 and noa["by_over_0.05"] == 0       # 60 / 1,800
    assert accr["values_that_move"] == 1 and accr["by_over_0.01"] == 1                                                         # 40 / 1,900
    assert got["each"]["WS02-NOA debt alone"]["values_that_move"] == 0 and got["each"]["WS02-NOA investments alone"]["values_that_move"] == 1
    assert noa["rank_correlation_with_the_registered"]["middle_month"] == pytest.approx(noa["rank_correlation_with_the_registered"]["lowest_month"])
