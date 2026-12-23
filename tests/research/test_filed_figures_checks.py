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
    options = two_ways.not_zero(facts(ProceedsFromStockOptionsExercised=flow([("2021-01-01", "2021-12-31", 3.0, "2022-02-20")])))
    nothing = two_ways.not_zero(facts(ProceedsFromStockOptionsExercised=flow([("2021-01-01", "2021-12-31", 0.0, "2022-02-20")])))

    assert two_ways.filed_but_blank(options, "shares_sold", D("2022-05-31"), D("2021-12-31"))
    assert not two_ways.filed_but_blank(nothing, "shares_sold", D("2022-05-31"), D("2021-12-31"))
    assert not two_ways.filed_but_blank(options, "shares_sold", D("2022-05-31"), D("2020-12-31"))
    assert not two_ways.filed_but_blank(options, "shares_sold", D("2022-02-19"), D("2021-12-31"))                  # not public yet


# --- check 1 on the rulings of 24 Dec 2026 --------------------------------------------------------------

def three(again=None, again_on="2022-05-01"):
    """TWO_YEARS, with the first quarter of 2021 given again at another value."""
    return flow(TWO_YEARS + ([("2021-01-01", "2021-03-31", again, again_on)] if again is not None else []))


def test_the_second_way_blanks_two_bases_by_the_figures_own_day_and_without_the_rulings_it_does_not():
    when = D("2022-05-31")
    far, late, near = (facts(NetIncomeLoss=three(*again), ProfitLoss=flow(TWO_YEARS)) for again in ((5.0,), (5.0, "2022-05-02"), (18.0,)))

    assert two_ways.second_way(two_ways.second_reading(far), "net_income", when) is None
    assert two_ways.is_blanked(two_ways.second_reading(far), "net_income", when)
    for other in (late, near):
        assert two_ways.second_way(two_ways.second_reading(other), "net_income", when)[:3] == ("NetIncomeLoss", D("2022-03-31"), 106.0)
    assert two_ways.second_way(two_ways.second_reading(far, points=False), "net_income", when)[2] == 106.0


def test_the_second_way_lets_a_blanked_revenue_alone_have_its_last_year():
    cost = flow([(start, end, val / 2, day) for start, end, val, day in TWO_YEARS])
    reading = two_ways.second_reading(facts(Revenues=three(5.0), SalesRevenueNet=flow(TWO_YEARS), CostOfRevenue=cost))

    assert two_ways.second_way(reading, "revenue", D("2022-05-31")) == ("Revenues", D("2021-12-31"), 100.0, True)
    assert two_ways.second_way(reading, "gross_profit", D("2022-05-31")) is None


def test_the_second_way_reads_no_period_that_was_not_over():
    rows = facts(Assets=[balance("2021-09-30", 1.0, "2021-08-09"), balance("2021-09-30", 2.0, "2021-11-05")])

    assert two_ways.second_way(two_ways.second_reading(rows), "assets", D("2021-12-31"))[2] == 2.0
    assert two_ways.second_way(two_ways.second_reading(rows, points=False), "assets", D("2021-12-31"))[2] == 1.0


def test_the_second_way_says_where_there_was_no_second_version():
    when = D("2022-05-31")

    assert two_ways.no_second_version(two_ways.second_reading(facts(NetIncomeLoss=three())), "net_income", when)
    assert not two_ways.no_second_version(two_ways.second_reading(facts(NetIncomeLoss=three(20.0))), "net_income", when)
    assert not two_ways.no_second_version(two_ways.second_reading(facts(NetIncomeLoss=flow(TWO_YEARS[:2]))), "net_income", when)      # a year as filed


def test_the_second_way_says_which_blank_may_be_a_zero():
    cash, line = "NetCashProvidedByUsedInOperatingActivities", "PaymentsForRepurchaseOfCommonStock"
    said = []
    for lines in ({cash: flow(TWO_YEARS)}, {line: three(5.0), cash: flow(TWO_YEARS)}, {line: flow(TWO_YEARS[1:2]), cash: flow(TWO_YEARS)}, {}):
        found = facts(**lines)
        said.append(two_ways.may_be_zero(two_ways.second_reading(found), two_ways.not_zero(found), "buybacks", D("2022-05-31")))

    assert said == [True, False, False, False]


def test_the_maker_counts_by_item_what_was_put_together_blanked_and_had_no_second_version():
    counted = [make.by_item(filed.figures_of(facts(NetIncomeLoss=rows), {}))["net_income"] for rows in (three(), three(20.0), three(5.0))]

    assert counted == [{"put together": 1, "no second version": 1, "blank for two bases": 0, "blank below zero": 0},
                       {"put together": 1, "no second version": 0, "blank for two bases": 0, "blank below zero": 0},
                       {"put together": 1, "no second version": 0, "blank for two bases": 1, "blank below zero": 0}]


# --- the ruling on a figure below zero ---------------------------------------------------------------------

SOLD = "ProceedsFromIssuanceOfCommonStock"
WYNN = flow([("2021-01-01", "2021-12-31", 4.7, "2022-02-28"), ("2021-01-01", "2021-03-31", 841.9, "2021-05-10"), ("2022-01-01", "2022-03-31", 0.0, "2022-05-10")])


def test_the_maker_counts_what_is_blank_below_zero_as_filed_and_put_together_and_in_a_balance():
    counted = make.by_item(filed.figures_of(facts(**{SOLD: WYNN}, PaymentsForRepurchaseOfCommonStock=flow([("2021-01-01", "2021-12-31", -3.0, "2022-02-28")]),
                                                  LongTermDebt=[balance("2021-12-31", -5.0, "2022-02-28")]), {}))

    assert counted["shares_sold"] == {"put together": 1, "no second version": 1, "blank for two bases": 0, "blank below zero": 1}
    assert counted["buybacks"]["blank below zero"] == 1 == counted["long_term_debt_total"]["blank below zero"] and counted["buybacks"]["put together"] == 0


def test_the_second_way_blanks_a_figure_below_zero_only_in_a_line_on_the_list():
    when = D("2022-05-31")
    reading = two_ways.second_reading(facts(**{SOLD: WYNN, "ProceedsFromIssuanceOrSaleOfEquity": flow(TWO_YEARS), "NetCashProvidedByUsedInOperatingActivities": WYNN}))

    assert two_ways.second_way(reading, "shares_sold", when) is None and two_ways.why_blank(reading, "shares_sold", when) == "below zero"
    assert two_ways.second_way(reading, "operating_cash_flow", when)[2] == pytest.approx(-837.2) and two_ways.why_blank(reading, "operating_cash_flow", when) is None
    assert two_ways.why_blank(two_ways.second_reading(facts(NetIncomeLoss=three(5.0))), "net_income", when) == "two bases"
    assert two_ways.second_way(two_ways.second_reading(facts(**{SOLD: WYNN}), points=False), "shares_sold", when)[2] == pytest.approx(-837.2)


@pytest.mark.parametrize("pieces", [(-100.0, 20.0, 260.0), (100.0, -20.0, 26.0), (100.0, 20.0, -26.0)])
def test_the_second_way_blanks_twelve_months_with_a_piece_below_zero(pieces):
    rows = flow([("2021-01-01", "2021-12-31", pieces[0], "2022-02-28"), ("2021-01-01", "2021-03-31", pieces[1], "2021-05-10"), ("2022-01-01", "2022-03-31", pieces[2], "2022-05-10")])

    assert two_ways.why_blank(two_ways.second_reading(facts(PaymentsForRepurchaseOfCommonStock=rows)), "buybacks", D("2022-05-31")) == "below zero"


def test_the_second_way_blanks_a_balance_below_zero_and_what_is_made_from_it():
    when, group = D("2022-05-31"), "StockholdersEquity"
    below = two_ways.second_reading(facts(Assets=[balance("2022-03-31", -100.0, "2022-05-01")], **{group: [balance("2022-03-31", -140.0, "2022-05-01")]}))
    owed = two_ways.second_reading(facts(LongTermDebt=[balance("2022-03-31", 5.0, "2022-05-01")], LongTermDebtCurrent=[balance("2022-03-31", 7.0, "2022-05-01")]))

    assert [two_ways.why_blank(below, name, when) for name in ("assets", "liabilities", "equity")] == ["below zero", "below zero", None]
    assert two_ways.why_blank(owed, "long_term_debt", when) == "below zero"


def test_check_2_puts_a_figure_blanked_below_zero_down_to_its_ruling():
    row = {"tag": "Assets", "value": float("nan"), "date": D("2022-02-20"), "kind": filed.BELOW}

    assert engine.judge_balance(row, -5.0, D("2022-02-20"), GAVE, False) == "below zero" == engine.judge_flow(row, -5.0, [GAVE] * 4)
    assert engine.judge_balance(row, 5.0, D("2022-02-20"), GAVE, False) == "below zero"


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


def test_a_blanked_flow_and_a_period_not_over_are_put_down_to_the_rulings_that_made_them():
    own, row = {("us-gaap", "NetIncomeLoss", "USD")}, {"tag": "NetIncomeLoss", "value": 100.0}
    blanked = {"tag": "NetIncomeLoss", "value": float("nan"), "kind": filed.BLANKED}

    assert engine.judge_flow(blanked, 110.0, [own] * 4) == "two bases"
    assert engine.judge_flow(row, 110.0, [own] * 4, early=True) == "a period not over" and engine.judge_flow(row, 100.0, [own] * 4, early=True) == "the same"
    assert engine.judge_balance(ROW, 6.0, D("2021-09-29"), GAVE, False, end=D("2021-09-30")) == "a period not over"
    assert engine.judge_balance(ROW, 6.0, D("2021-09-30"), GAVE, False, end=D("2021-09-30")) == "unexplained"


def test_the_tables_row_for_a_day_is_the_blanked_one_unless_the_tag_has_a_year_there():
    end = D("2022-03-31")
    blanked = {"item": "net_income", "tag": "NetIncomeLoss", "period_end": end, "kind": filed.BLANKED, "date": D("2022-05-01"), "value": float("nan")}
    later_tag = {**blanked, "tag": "ProfitLoss", "kind": filed.TWELVE, "value": 5.0}
    whole = {**blanked, "kind": filed.YEAR, "value": 7.0, "date": D("2022-05-20")}
    kinds = {filed.TWELVE, filed.YEAR, filed.BLANKED}

    assert engine.the_tables_row([later_tag, blanked], "net_income", end, kinds) is blanked
    assert engine.the_tables_row([later_tag, blanked, whole], "net_income", end, kinds) is whole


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


def test_two_sets_of_rows_are_the_same_with_their_blanks_and_differ_by_one_value():
    row = {"date": D("2022-05-01"), "item": "net_income", "tag": "NetIncomeLoss", "period_end": D("2022-03-31"), "kind": filed.BLANKED, "value": float("nan")}

    assert filings.as_set([row]) == filings.as_set([{**row, "value": float("nan")}])
    assert filings.as_set([row]) != filings.as_set([{**row, "value": 5.0}])


def test_a_blank_of_the_sample_is_listed_with_the_versions_public_by_its_day():
    cik = next(iter(filings.PIECES))
    listed = [filings.the_blanked(cik, facts(NetIncomeLoss=rows), {}, filed.figures_of(facts(NetIncomeLoss=rows), {})) for rows in (three(5.0) + three(1.0, "2022-06-01")[-1:], three(20.0))]

    assert listed[1] == [] and len(listed[0]) == 1 and listed[0][0]["over_10_percent_apart"]
    assert listed[0][0]["versions"] == {"2021-01-01 to 2021-03-31": [(D("2021-05-01"), 20.0), (D("2022-05-01"), 5.0)]}


def test_every_item_of_the_sample_has_its_words_and_every_company_a_group():
    assert set(filings.WORDS) == set(filings.ITEMS) <= set(filed.ITEMS)
    assert set(filings.NAMED) == {"banks", "years that don't end in December", "changed its year end", "a ticker that changed company"}
