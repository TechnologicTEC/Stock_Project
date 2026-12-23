"""Whose dividends a series carries: the rule of the match (the owner, 11 Dec 2026: "check the reading first. Ask
Alpaca's dividend list under the earlier tickers ... and match the dates"). The rule is in
research/CHANGELOG.md, 11 Dec 2026, "How it is read", point 2, written before any row of the new list was
seen. Made-up numbers only."""
from research.lab import whose_dividends as whose


# --- a day of the key's, held against the own company's list ---------------------------------------------

def test_a_day_the_own_company_does_not_list_is_not_its_own():
    assert whose.sort_day(0.069, []) == whose.OTHERS


def test_a_day_the_own_company_lists_at_the_same_rate_is_its_own():
    assert whose.sort_day(0.17, [0.17]) == whose.OWN
    assert whose.sort_day(0.17, [0.5, 0.17]) == whose.OWN


def test_a_day_the_own_company_lists_at_another_rate_is_a_day_both_share():
    assert whose.sort_day(0.069, [0.17]) == whose.SHARED


# --- an own ex-day, read in the series ---------------------------------------------------------------------

def test_a_step_of_one_dividend_at_the_keys_own_close_reads_once():
    once = 40.0 / (40.0 - 0.28)

    assert whose.own_day_reads(once * 1.00001, once, allowed=0.0005) == whose.ONCE


def test_a_series_that_does_not_step_reads_no_step():
    once = 40.0 / (40.0 - 0.28)

    assert whose.own_day_reads(1.00002, once, allowed=0.0005) == whose.NO_STEP


def test_a_step_that_is_neither_reads_another_size():
    once = 40.0 / (40.0 - 0.28)

    assert whose.own_day_reads(once ** 2, once, allowed=0.0005) == whose.ANOTHER_SIZE


def test_a_dividend_smaller_than_rounding_cannot_be_told():
    once = 40.0 / (40.0 - 0.004)

    assert whose.own_day_reads(1.00005, once, allowed=0.0005) == whose.CANNOT_TELL


# --- the reading, for a key ---------------------------------------------------------------------------------

def test_confirmed_when_no_day_is_the_own_companys_and_its_own_ex_days_step_once():
    got = whose.verdict([whose.OTHERS] * 60 + [whose.SHARED] * 2, [whose.ONCE] * 20 + [whose.CANNOT_TELL])

    assert got["reading"] == whose.CONFIRMED
    assert got["a_no_day_is_the_own_companys"] is True and got["b_the_own_ex_days_step_once"] is True
    assert got["days"] == {whose.OWN: 0, whose.SHARED: 2, whose.OTHERS: 60}
    assert got["own_ex_days"] == {whose.ONCE: 20, whose.NO_STEP: 0, whose.ANOTHER_SIZE: 0, whose.CANNOT_TELL: 1}


def test_wrong_when_every_day_is_the_own_companys():
    got = whose.verdict([whose.OWN] * 11, [])

    assert got["reading"] == whose.WRONG


def test_between_when_some_days_are_the_own_companys():
    got = whose.verdict([whose.OWN] * 3 + [whose.OTHERS] * 8, [whose.ONCE] * 5)

    assert got["reading"] == whose.BETWEEN and got["a_no_day_is_the_own_companys"] is False


def test_between_when_an_own_ex_day_does_not_step_once():
    assert whose.verdict([whose.OTHERS] * 8, [whose.ONCE] * 5 + [whose.NO_STEP])["reading"] == whose.BETWEEN
    assert whose.verdict([whose.OTHERS] * 8, [whose.ONCE] * 5 + [whose.ANOTHER_SIZE])["reading"] == whose.BETWEEN


def test_between_when_no_own_ex_day_can_be_read():
    assert whose.verdict([whose.OTHERS] * 8, [])["reading"] == whose.BETWEEN
    assert whose.verdict([whose.OTHERS] * 8, [whose.CANNOT_TELL] * 3)["reading"] == whose.BETWEEN


def test_no_day_at_all_is_between():
    assert whose.verdict([], [whose.ONCE] * 5)["reading"] == whose.BETWEEN


# --- the table of another company's dividend days ----------------------------------------------------------

TABLE_HEAD = "key,symbol,ex_day,rate,the_series_step,why\n"


def test_the_table_is_read_by_key_with_its_days_in_order(tmp_path):
    from datetime import date

    table = tmp_path / "dividends_of_another_company.csv"
    table.write_text(TABLE_HEAD + "BNY,BNY,2016-02-11,0.069,1.004301,a municipal trust's\n"
                                  "BNY,BNY,2016-01-13,0.069,1.004199,a municipal trust's\n"
                                  "COR,COR,2016-03-29,0.53,1.00793,CoreSite's\n", encoding="utf-8")

    got = whose.read_table(table)

    assert sorted(got) == ["BNY", "COR"]
    assert got["BNY"] == [{"symbol": "BNY", "day": date(2016, 1, 13), "rate": 0.069, "the_series_step": 1.004199, "why": "a municipal trust's"},
                          {"symbol": "BNY", "day": date(2016, 2, 11), "rate": 0.069, "the_series_step": 1.004301, "why": "a municipal trust's"}]


def test_a_day_in_the_table_twice_is_an_error(tmp_path):
    import pytest

    table = tmp_path / "dividends_of_another_company.csv"
    table.write_text(TABLE_HEAD + "BNY,BNY,2016-01-13,0.069,1.004199,x\nBNY,BNY,2016-01-13,0.069,1.004199,x\n", encoding="utf-8")

    with pytest.raises(ValueError, match="BNY 2016-01-13"):
        whose.read_table(table)


def test_a_row_with_no_step_or_a_step_that_takes_nothing_out_is_an_error(tmp_path):
    import pytest

    table = tmp_path / "dividends_of_another_company.csv"
    table.write_text(TABLE_HEAD + "BNY,BNY,2016-01-13,0.069,,x\n", encoding="utf-8")
    with pytest.raises(ValueError, match="BNY 2016-01-13"):
        whose.read_table(table)
    table.write_text(TABLE_HEAD + "BNY,BNY,2016-01-13,0.069,0.9999,x\n", encoding="utf-8")
    with pytest.raises(ValueError, match="BNY 2016-01-13"):
        whose.read_table(table)


# --- one day under the key's symbol, ruled -----------------------------------------------------------------
# The rule of 11 Dec 2026 (other_companys_dividends.py), and the rule of 12 Dec for a key whose other company's
# own closes are on disk (the owner, of COR: "hold the step to CoreSite's own close"; research/CHANGELOG.md, 12 Dec
# 2026, "a morning session, 10:08am", point 3, written before CoreSite's close was read beside any step).

def test_by_the_rule_of_11_dec_a_day_the_own_company_does_not_list_with_a_step_of_another_size_is_the_other_companys():
    assert whose.rule_day(whose.OTHERS, whose.ANOTHER_SIZE) == whose.THE_OTHER_COMPANYS


def test_by_the_rule_of_11_dec_a_step_of_one_dividend_at_the_keys_own_close_is_the_keys_own_whoever_lists_it():
    assert whose.rule_day(whose.OTHERS, whose.ONCE) == whose.THE_KEYS_OWN
    assert whose.rule_day(whose.OWN, whose.ONCE) == whose.THE_KEYS_OWN


def test_by_the_rule_of_11_dec_anything_else_is_not_settled():
    assert whose.rule_day(whose.OTHERS, whose.NO_STEP) == whose.DAY_NOT_SETTLED
    assert whose.rule_day(whose.OTHERS, whose.CANNOT_TELL) == whose.DAY_NOT_SETTLED
    assert whose.rule_day(whose.SHARED, whose.ANOTHER_SIZE) == whose.DAY_NOT_SETTLED
    assert whose.rule_day(whose.OWN, whose.ANOTHER_SIZE) == whose.DAY_NOT_SETTLED


def test_held_to_the_other_companys_close_a_day_the_own_company_does_not_list_that_reads_once_there_is_the_other_companys():
    """COR, 28 December 2016: the step also reads once at the key's own close, because the two prices sat side by
    side that day. The own company lists nothing, and the step is one dividend at the other company's close."""
    assert whose.rule_day(whose.OTHERS, whose.ONCE, at_the_other_companys_close=whose.ONCE) == whose.THE_OTHER_COMPANYS
    assert whose.rule_day(whose.OTHERS, whose.ANOTHER_SIZE, at_the_other_companys_close=whose.ONCE) == whose.THE_OTHER_COMPANYS


def test_held_to_the_other_companys_close_a_day_that_does_not_read_once_there_falls_to_the_keys_own_close():
    assert whose.rule_day(whose.OTHERS, whose.ONCE, at_the_other_companys_close=whose.ANOTHER_SIZE) == whose.THE_KEYS_OWN
    assert whose.rule_day(whose.OTHERS, whose.ONCE, at_the_other_companys_close=whose.NO_CLOSE) == whose.THE_KEYS_OWN


def test_held_to_the_other_companys_close_a_day_the_own_company_lists_is_never_the_other_companys():
    assert whose.rule_day(whose.OWN, whose.ONCE, at_the_other_companys_close=whose.ONCE) == whose.THE_KEYS_OWN
    assert whose.rule_day(whose.SHARED, whose.ANOTHER_SIZE, at_the_other_companys_close=whose.ONCE) == whose.DAY_NOT_SETTLED


def test_held_to_the_other_companys_close_a_step_of_another_size_at_both_closes_is_not_settled():
    """Stricter than the rule of 11 Dec: a step that is one dividend at neither close is no longer taken for the
    other company's."""
    assert whose.rule_day(whose.OTHERS, whose.ANOTHER_SIZE, at_the_other_companys_close=whose.ANOTHER_SIZE) == whose.DAY_NOT_SETTLED
    assert whose.rule_day(whose.OTHERS, whose.ANOTHER_SIZE, at_the_other_companys_close=whose.NO_CLOSE) == whose.DAY_NOT_SETTLED
    assert whose.rule_day(whose.OTHERS, whose.ANOTHER_SIZE, at_the_other_companys_close=whose.CANNOT_TELL) == whose.DAY_NOT_SETTLED


def test_the_days_are_in_order_when_every_day_of_the_other_company_is_before_every_day_of_the_keys_own():
    assert whose.in_order(["2016-03-29", "2021-12-01"], ["2023-11-09"]) is True
    assert whose.in_order(["2016-03-29", "2021-12-01"], ["2016-12-28", "2023-11-09"]) is False
    assert whose.in_order([], ["2023-11-09"]) is True and whose.in_order(["2016-03-29"], []) is True
