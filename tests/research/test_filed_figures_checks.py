"""
The maker of the filed figures and its three checks (research/workstreams/phase_2/filed_figures_make.py, filed_check_*.py), on
made-up facts. No data file is read here. Each check is shown a fault it must see, beside a figure it must let through.
"""
from __future__ import annotations

from datetime import date

import pytest

from research.lab import filed_figures as filed
from research.workstreams.phase_2 import filed_check_engine as engine
from research.workstreams.phase_2 import filed_check_filings as filings
from research.workstreams.phase_2 import filed_check_two_ways as two_ways
from research.workstreams.phase_2 import filed_figures_make as make

D = date.fromisoformat
TWO_YEARS = [("2020-01-01", "2020-12-31", 80.0, "2021-02-20"), ("2021-01-01", "2021-12-31", 100.0, "2022-02-20"),
             ("2021-01-01", "2021-03-31", 20.0, "2021-05-01"), ("2022-01-01", "2022-03-31", 26.0, "2022-05-01")]


def flow(rows):
    return [{"start": start, "end": end, "val": val, "filed": day, "accn": day, "form": "10-Q"} for start, end, val, day in rows]


def balance(end, val, day, form="10-Q"):
    return {"end": end, "val": val, "filed": day, "accn": day, "form": form}


def facts(**tags):
    return {"facts": {"us-gaap": {tag: {"units": {"USD": rows}} for tag, rows in tags.items()}}}


# --- the maker ---------------------------------------------------------------------------------------

def test_two_values_made_public_on_one_day_are_counted_and_a_later_correction_is_not():
    one_day = [balance("2021-12-31", 5.0, "2022-02-20"), balance("2021-12-31", 6.0, "2022-02-20")]
    later = [balance("2021-12-31", 5.0, "2022-02-20"), balance("2021-12-31", 6.0, "2022-05-20")]

    assert make.two_values_on_one_day(one_day, {}, flow=False) == 1
    assert make.two_values_on_one_day(later, {}, flow=False) == 0
    assert make.two_values_on_one_day(one_day[:1] * 2, {}, flow=False) == 0


# --- check 1: every figure read a second way ----------------------------------------------------------

@pytest.mark.parametrize("day, expected", [("2022-02-19", None), ("2022-02-20", ("NetIncomeLoss", D("2021-12-31"), 100.0, False)),
                                           ("2022-05-31", ("NetIncomeLoss", D("2022-03-31"), 106.0, False)), ("2023-02-01", None)])
def test_the_second_way_reads_an_item_as_of_a_day(day, expected):
    reading = two_ways.second_reading(facts(NetIncomeLoss=flow(TWO_YEARS)))

    assert two_ways.second_way(reading, "net_income", D(day)) == expected


def test_the_second_way_lets_a_full_year_stand_in_for_revenue_and_its_cost_for_gross_profit():
    lines = facts(Revenues=flow(TWO_YEARS[:1]), CostOfRevenue=flow([("2020-01-01", "2020-12-31", 50.0, "2021-02-20")]))
    reading = two_ways.second_reading(lines)

    assert two_ways.second_way(reading, "revenue", D("2021-11-30")) == ("Revenues", D("2020-12-31"), 80.0, True)
    assert two_ways.second_way(reading, "gross_profit", D("2021-11-30")) == ("Revenues less CostOfRevenue", D("2020-12-31"), 30.0, True)
    assert two_ways.second_way(reading, "cost_of_revenue", D("2021-11-30")) is None


def test_the_second_way_waits_for_an_acceptance_day_when_told_to():
    rows = facts(Assets=[balance("2021-12-31", 5.0, "2022-02-20")])

    assert two_ways.second_way(two_ways.second_reading(rows), "assets", D("2022-02-20"))
    assert two_ways.second_way(two_ways.second_reading(rows, {"2022-02-20": D("2022-03-04")}), "assets", D("2022-03-03")) is None
    assert two_ways.second_way(two_ways.second_reading(rows, {"2022-02-20": D("2022-03-04")}), "assets", D("2022-03-04"))


def test_the_second_way_reads_a_transition_report_only_when_told_to():
    rows = facts(Assets=[balance("2021-12-31", 5.0, "2022-02-20", "10-KT")])

    assert two_ways.second_way(two_ways.second_reading(rows), "assets", D("2022-03-01")) is None
    assert two_ways.second_way(two_ways.second_reading(rows, forms={"10-KT"}), "assets", D("2022-03-01"))


def test_two_answers_are_alike_only_in_every_part():
    one = ("Assets", D("2021-12-31"), 5.0, False)

    assert two_ways.alike(one, one) and two_ways.alike(None, None)
    for other in (None, ("Liabilities", *one[1:]), ("Assets", D("2021-09-30"), 5.0, False), ("Assets", one[1], 5.1, False), (*one[:3], True)):
        assert not two_ways.alike(one, other)


def test_an_older_period_from_the_first_tag_is_seen():
    old, new = balance("2021-12-31", 5.0, "2022-02-20"), balance("2022-03-31", 6.0, "2022-05-01")

    older = two_ways.second_reading(facts(StockholdersEquity=[old], StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest=[new]))
    same = two_ways.second_reading(facts(StockholdersEquity=[new], StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest=[old]))
    assert two_ways.older_than_a_later_tag(older, "equity", D("2022-05-31"))
    assert not two_ways.older_than_a_later_tag(same, "equity", D("2022-05-31"))


def test_a_blank_whose_line_was_filed_under_a_dropped_tag_is_seen():
    options = facts(ProceedsFromStockOptionsExercised=flow([("2021-01-01", "2021-12-31", 3.0, "2022-02-20")]))
    nothing = facts(ProceedsFromStockOptionsExercised=flow([("2021-01-01", "2021-12-31", 0.0, "2022-02-20")]))

    assert two_ways.filed_but_blank(options, "shares_sold", D("2022-05-31"), D("2021-12-31"))
    assert not two_ways.filed_but_blank(nothing, "shares_sold", D("2022-05-31"), D("2021-12-31"))
    assert not two_ways.filed_but_blank(options, "shares_sold", D("2022-05-31"), D("2020-12-31"))


# --- check 2: one.pit ---------------------------------------------------------------------------------

ROW = {"tag": "Assets", "value": 5.0, "date": D("2022-02-20")}
GAVE = {("us-gaap", "Assets", "USD")}


@pytest.mark.parametrize("row, value, gave, late, expected", [
    (ROW, 5.0, GAVE, False, "the same"),
    (ROW, 6.0, GAVE, False, "unexplained"),
    (ROW, 6.0, {("us-gaap", "Another", "USD")}, False, "item list"),
    (ROW, 6.0, {("ifrs-full", "Assets", "EUR")}, False, "rule 8"),
    ({**ROW, "date": D("2022-02-22")}, 5.0, GAVE, True, "rule 1"),
    ({**ROW, "date": D("2022-02-22")}, 5.0, GAVE, False, "unexplained"),
    (None, 5.0, GAVE, False, "unexplained")])
def test_a_balance_that_differs_is_put_down_to_a_rule_or_is_unexplained(row, value, gave, late, expected):
    assert engine.judge_balance(row, value, D("2022-02-20"), gave, late) == expected


def test_four_quarters_that_do_not_add_up_are_put_down_to_the_tag_or_to_the_quarters():
    row = {"tag": "NetIncomeLoss", "value": 100.0}
    own, other = {("us-gaap", "NetIncomeLoss", "USD")}, {("us-gaap", "ProfitLoss", "USD")}

    assert engine.judge_flow(row, 100.9, [own] * 4) == "the same"
    assert engine.judge_flow(row, 110.0, [own] * 4) == "rule 2"
    assert engine.judge_flow(row, 110.0, [own] * 3 + [other]) == "item list"
    assert engine.judge_flow(None, 110.0, [own] * 4) == "the table has none"


# --- check 3: the filings -----------------------------------------------------------------------------

TEXT = "Total assets $ 1,234.5 $ 1,100.0 Total liabilities 900.0 The Company held total assets of 12 billion. Net income (loss) $ (56.1) 40.2"


def test_the_numbers_after_the_words_are_read_up_to_the_next_word():
    got = filings.numbers_after(TEXT, filings.WORDS["assets"])

    assert got[0]["numbers"] == ["1234.5", "1100.0"]
    assert filings.numbers_after(TEXT, filings.WORDS["net_income"])[0]["numbers"] == ["56.1", "40.2"]


@pytest.mark.parametrize("value, expected", [(1234.5e6, "printed first"), (1234.46e6, "printed first"), (1100e6, "printed later"), (1234.6e6, "not found"), (900e6, "not found")])
def test_a_figure_is_found_only_as_printed_and_only_beside_its_own_words(value, expected):
    assert filings.where_printed(value, filings.numbers_after(TEXT, filings.WORDS["assets"]), 1e6)[0] == expected


def test_a_loss_printed_in_brackets_is_found():
    assert filings.where_printed(-56.1e6, filings.numbers_after(TEXT, filings.WORDS["net_income"]), 1e6)[0] == "printed first"


def test_every_item_of_the_sample_has_its_words_and_every_company_a_group():
    assert set(filings.WORDS) == set(filings.ITEMS) <= set(filed.ITEMS)
    assert set(filings.NAMED) == {"banks", "years that don't end in December", "changed its year end", "a ticker that changed company"}
