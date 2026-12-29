"""The checking session's own version of WS-18's values (research/reviews/ws_18/own_values.py), on made-up tables.
Each test holds one line of how the registry's words were taken there. No return is read and no lab table is opened."""
from datetime import date, timedelta

import pandas as pd
import pytest

from research.lab import calendar, filed_figures
from research.reviews.ws_18 import own_values as own

DAY = date(2020, 2, 28)                                   # the scoring day of the made-up month
MONTH = calendar.Month("2020-03", DAY, date(2020, 3, 2))
RD1, RD2 = "ResearchAndDevelopmentExpense", "ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost"
CF1, CF2 = "NetCashProvidedByUsedInOperatingActivities", "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"
END = date(2019, 12, 31)


def row(public, tag, end, kind, value):
    return (public, tag, end, kind, value)


def figure(rows, tags=(RD1, RD2), day=DAY, **more):
    return own.figure_on(rows, tags, day, **more)


def test_the_tags_and_kinds_are_the_tables_own():
    for item in ("research_and_development", "operating_cash_flow"):
        assert own.TAGS[item] == filed_figures.ITEMS[item].tags
    assert (own.TWELVE, own.YEAR, own.TWO_BASES, own.BELOW) == (filed_figures.TWELVE, filed_figures.YEAR, filed_figures.BLANKED, filed_figures.BELOW)


def test_the_newest_period_public_by_the_day_is_the_figure():
    got = figure([row(date(2019, 11, 1), RD1, date(2019, 9, 30), "twelve months", 90.0), row(date(2020, 2, 20), RD1, END, "full year", 100.0)])
    assert (got.state, got.value, got.tag, got.period_end, got.public) == ("value", 100.0, RD1, END, date(2020, 2, 20))


def test_a_figure_made_public_the_day_after_is_not_seen():
    rows = [row(date(2019, 11, 1), RD1, date(2019, 9, 30), "twelve months", 90.0), row(DAY + timedelta(days=1), RD1, END, "full year", 100.0)]
    assert figure(rows).value == 90.0
    assert figure(rows, day=DAY + timedelta(days=1)).value == 100.0                 # the control: a day later it is seen


def test_a_figure_made_public_on_the_day_is_seen():
    assert figure([row(DAY, RD1, END, "full year", 100.0)]).value == 100.0


def test_a_period_that_ended_200_days_before_is_used_and_201_is_not():
    assert figure([row(date(2019, 9, 1), RD1, DAY - timedelta(days=200), "full year", 5.0)]).state == "value"
    assert figure([row(date(2019, 9, 1), RD1, DAY - timedelta(days=201), "full year", 5.0)]).state == "none"


def test_the_first_tag_with_a_figure_in_date_is_used_whatever_the_second_has():
    rows = [row(date(2019, 11, 1), RD1, date(2019, 9, 30), "twelve months", 90.0), row(date(2020, 2, 20), RD2, END, "full year", 70.0)]
    got = figure(rows)
    assert (got.value, got.tag) == (90.0, RD1)                                       # the second is newer, and is not used


def test_the_second_tag_is_used_only_where_the_first_has_none_in_date():
    rows = [row(date(2019, 3, 1), RD1, date(2018, 12, 31), "full year", 60.0), row(date(2020, 2, 20), RD2, END, "full year", 70.0)]
    got = figure(rows)
    assert (got.value, got.tag) == (70.0, RD2)


def test_a_figure_the_lab_blanks_is_blank_and_nothing_fills_it():
    rows = [row(date(2019, 11, 1), RD1, date(2019, 9, 30), "twelve months", 90.0),   # an older period of the same tag, in date
            row(date(2020, 2, 20), RD1, END, "two bases", float("nan")),
            row(date(2020, 2, 20), RD2, END, "full year", 70.0)]                     # the second tag, in date
    got = figure(rows)
    assert (got.state, got.value, got.tag, got.period_end) == ("blanked", None, RD1, END)


def test_an_older_blanked_period_does_not_blank_a_newer_figure():
    rows = [row(date(2019, 11, 1), RD1, date(2019, 9, 30), "two bases", float("nan")), row(date(2020, 2, 20), RD1, END, "full year", 100.0)]
    assert figure(rows).value == 100.0


def test_a_year_as_filed_comes_before_twelve_months_put_together_for_the_same_day():
    rows = [row(date(2020, 2, 20), RD1, END, "twelve months", 101.0), row(date(2020, 2, 20), RD1, END, "full year", 100.0)]
    assert figure(rows).value == 100.0
    assert figure(rows, same_day="twelve months").value == 101.0                     # the other reading, counted beside it
    assert figure(list(reversed(rows))).value == 100.0                               # whatever order the rows come in


def test_marks_and_days_filed_again_are_not_figures():
    rows = [row(date(2020, 2, 20), RD1, END, "filed, not zero", float("nan")), row(date(2020, 2, 20), RD1, END, "filed again", float("nan")),
            row(date(2020, 2, 20), RD1, END, "full year filed again", float("nan"))]
    assert figure(rows).state == "none"


# ---- a month of made-up tables, as the lab hands them over


def tables(figures, filed_for=None, caps=None, sics=None):
    keys = sorted({one[1] for one in figures})
    return {
        "filed_figures": pd.DataFrame([{"date": public, "filings": filings, "item": item, "tag": tag, "period_end": end, "kind": kind, "value": value}
                                       for filings, item, public, tag, end, kind, value in [(one[1] + "-co", one[0], *one[2:]) for one in figures]],
                                      columns=["date", "filings", "item", "tag", "period_end", "kind", "value"]),
        "filed_for": pd.DataFrame(filed_for if filed_for is not None else [{"date": DAY, "key": key, "filings": key + "-co"} for key in keys],
                                  columns=["date", "key", "filings"]),
        "market_caps": pd.DataFrame(caps if caps is not None else [{"date": DAY, "key": key, "market_cap": 1000.0} for key in keys],
                                    columns=["date", "key", "market_cap"]),
        "sic_codes": pd.DataFrame(sics if sics is not None else [{"date": DAY, "key": key, "sic": "3674"} for key in keys], columns=["date", "key", "sic"]),
    }


def rd(key, value, tag=RD1, public=date(2020, 2, 20), end=END, kind="full year"):
    return ("research_and_development", key, public, tag, end, kind, value)


def cf(key, value, tag=CF1, public=date(2020, 2, 20), end=END, kind="full year"):
    return ("operating_cash_flow", key, public, tag, end, kind, value)


def values(given, keys, entry):
    frame = own.every_month([MONTH], {"2020-03": list(keys)}, given)
    return {key: value for key, value in zip(frame["key"], frame[entry]) if value == value}


def test_research_spending_over_the_market_cap():
    given = tables([rd("AAA", 50.0), rd("BBB", 0.0), rd("CCC", -3.0)])
    assert values(given, ["AAA", "BBB", "CCC", "DDD"], "WS18-RDM") == {"AAA": 0.05, "BBB": 0.0}       # a filed zero is zero; below zero and no figure are blank


def test_a_property_trust_has_no_research_value_and_a_bank_or_a_name_with_no_code_has():
    given = tables([rd("AAA", 50.0), rd("BBB", 50.0), rd("CCC", 50.0)],
                   sics=[{"date": DAY, "key": "AAA", "sic": "6798"}, {"date": DAY, "key": "BBB", "sic": "6021"}])
    assert values(given, ["AAA", "BBB", "CCC"], "WS18-RDM") == {"BBB": 0.05, "CCC": 0.05}


def test_cash_flow_over_the_market_cap_keeps_a_negative_one():
    given = tables([cf("AAA", 80.0), cf("BBB", -40.0), cf("CCC", 0.0)])
    assert values(given, ["AAA", "BBB", "CCC", "DDD"], "WS18-OCFP") == {"AAA": 0.08, "BBB": -0.04, "CCC": 0.0}


@pytest.mark.parametrize("sic, kept", [("5999", True), ("6000", False), ("6798", False), ("6999", False), ("7000", True), (None, True)])
def test_financial_companies_have_no_cash_flow_value(sic, kept):
    given = tables([cf("AAA", 80.0)], sics=[] if sic is None else [{"date": DAY, "key": "AAA", "sic": sic}])
    assert values(given, ["AAA"], "WS18-OCFP") == ({"AAA": 0.08} if kept else {})


def test_no_market_cap_on_the_day_is_no_value():
    earlier, later = date(2020, 1, 31), date(2020, 3, 31)
    given = tables([rd("AAA", 50.0), cf("AAA", 80.0), rd("BBB", 50.0), cf("BBB", 80.0)],
                   caps=[{"date": earlier, "key": "AAA", "market_cap": 900.0}, {"date": later, "key": "AAA", "market_cap": 1100.0},
                         {"date": DAY, "key": "BBB", "market_cap": 1000.0}])
    assert values(given, ["AAA", "BBB"], "WS18-RDM") == {"BBB": 0.05}                # neither the month before's nor the month after's stands in
    assert values(given, ["AAA", "BBB"], "WS18-OCFP") == {"BBB": 0.08}


def test_whose_filings_is_the_scoring_days_own_row():
    given = tables([rd("AAA", 50.0), rd("BBB", 70.0)],
                   filed_for=[{"date": date(2020, 1, 31), "key": "AAA", "filings": "AAA-co"},      # last month's row only: no company on the day
                              {"date": DAY, "key": "BBB", "filings": "AAA-co"}])                    # BBB is handed AAA's filings that month
    assert values(given, ["AAA", "BBB"], "WS18-RDM") == {"BBB": 0.05}


def test_the_code_of_another_month_is_not_read():
    given = tables([rd("AAA", 50.0)], sics=[{"date": date(2020, 1, 31), "key": "AAA", "sic": "6798"}])
    assert values(given, ["AAA"], "WS18-RDM") == {"AAA": 0.05}


def test_what_is_behind_a_value_is_kept_beside_it():
    frame = own.every_month([MONTH], {"2020-03": ["AAA"]}, tables([rd("AAA", 50.0, tag=RD2), cf("AAA", 80.0, end=date(2019, 9, 30), public=date(2019, 11, 5), kind="twelve months")]))
    one = frame.iloc[0]
    assert (one["month"], one["as_of"], one["key"], one["filings"], one["market_cap"], one["sic"]) == ("2020-03", DAY, "AAA", "AAA-co", 1000.0, "3674")
    assert (one["rd"], one["rd_tag"], one["rd_period_end"], one["rd_public"], one["rd_kind"]) == (50.0, RD2, END, date(2020, 2, 20), "full year")
    assert (one["cf"], one["cf_tag"], one["cf_period_end"], one["cf_public"], one["cf_kind"]) == (80.0, CF1, date(2019, 9, 30), date(2019, 11, 5), "twelve months")


def test_what_the_result_says_counts_a_name_with_no_code_and_no_company():
    given = tables([rd("AAA", 50.0), cf("AAA", 80.0), cf("BBB", 80.0), cf("CCC", -8.0)],
                   sics=[{"date": DAY, "key": "AAA", "sic": "6798"}, {"date": DAY, "key": "BBB", "sic": "6021"}])
    frame = own.every_month([MONTH], {"2020-03": ["AAA", "BBB", "CCC", "DDD"]}, given)       # CCC has no code, DDD no company
    got = own.told("sp500", frame, frame, {}, "abc1234")
    assert (got["member_months"], got["member_months_with_no_sic_code"], got["member_months_of_sic_6798"], got["member_months_of_sic_6000_to_6999"]) == (4, 2, 1, 2)
    assert (got["member_months_with_no_filings"], got["member_months_with_no_market_cap"]) == (1, 1)
    assert got["each"]["WS18-OCFP"]["member_months_with_a_value"] == 1 and got["each"]["WS18-RDM"]["member_months_with_a_value"] == 0
    assert got["figures"]["operating_cash_flow"]["below_zero"] == 1
    assert got["each"]["WS18-OCFP"]["values_the_other_reading_of_one_day_two_rows_would_change"] == 0
    assert got["sha256_of_every_value"] == own.hash_of(frame)


# ---- the combination


def test_ranks_run_from_minus_a_half_to_plus_a_half_and_equal_values_share_one():
    assert own.ranks({"A": 1.0, "B": 2.0, "C": 3.0}, least=3) == {"A": -0.5, "B": 0.0, "C": 0.5}
    got = own.ranks({"A": 1.0, "B": 2.0, "C": 2.0, "D": 5.0}, least=3)
    assert got == {"A": -0.5, "B": pytest.approx(1.5 / 3 - 0.5), "C": pytest.approx(1.5 / 3 - 0.5), "D": 0.5}
    assert got["B"] == got["C"]


def test_an_entry_with_fewer_than_twenty_names_is_blank_for_all():
    nineteen = {f"N{i:02d}": float(i) for i in range(19)}
    assert own.ranks(nineteen) == {}
    assert len(own.ranks({**nineteen, "N19": 19.0})) == 20


def test_the_average_counts_a_blank_as_nothing_and_needs_one_rank():
    twenty = {f"N{i:02d}": float(i) for i in range(20)}
    first = dict(twenty)                                     # N00 lowest ... N19 highest
    second = {key: -value for key, value in twenty.items() if key != "N00"}          # 19 names: blank for all
    assert own.combine([first, second]) == {key: round(rank / 2, 12) for key, rank in own.ranks(first).items()}
    second["XX"] = 100.0                                     # now 20: XX has a rank in the second alone
    got = own.combine([first, second])
    assert got["XX"] == 0.25 and got["N00"] == -0.25         # one rank, halved: a blank adds nothing
    assert got["N19"] == round((0.5 + own.ranks(second)["N19"]) / 2, 12)
    assert "ZZ" not in got


def test_the_average_is_rounded_to_twelve_decimals():
    twenty = {f"N{i:02d}": float(i) for i in range(20)}
    got = own.combine([twenty, {key: value * value for key, value in twenty.items()}])
    assert all(value == round(value, 12) for value in got.values())
    assert got["N07"] == round(7 / 19 - 0.5, 12)


def test_every_month_gives_the_combination_of_the_months_own_two():
    names = [f"N{i:02d}" for i in range(20)]
    given = tables([rd(key, float(i)) for i, key in enumerate(names)] + [cf(key, float(-i)) for i, key in enumerate(names)])
    frame = own.every_month([MONTH], {"2020-03": names}, given)
    both = dict(zip(frame["key"], frame["WS18-ALL"]))
    assert all(value == 0.0 for value in both.values()) and len(both) == 20          # the two rank the names in opposite order


# ---- the rule of the comparison


def test_two_versions_agree_when_names_values_and_ranks_are_the_same():
    mine = {"A": 0.05, "B": 0.07, "C": 0.07}
    assert own.differences(mine, dict(mine), close=1e-12) == []


def test_each_kind_of_difference_is_named():
    mine, theirs = {"A": 0.05, "B": 0.07}, {"B": 0.07, "C": 0.01}
    assert own.differences(mine, theirs, close=1e-12) == [("A", "a value here only", 0.05, None), ("C", "a value in the features only", None, 0.01)]
    apart = own.differences({"A": 0.05, "B": 0.07}, {"A": 0.05, "B": 0.0701}, close=1e-12)
    assert apart == [("B", "values apart", 0.07, 0.0701)]


def test_a_tie_in_one_that_is_not_a_tie_in_the_other_is_a_difference_of_rank():
    mine, theirs = {"A": 0.05, "B": 0.05, "C": 0.09}, {"A": 0.05, "B": 0.05 + 1e-17 + 7e-18, "C": 0.09}
    theirs["B"] = 0.05000000000000001                       # the next number after 0.05: inside any closeness, and no longer equal
    assert theirs["B"] != mine["B"]
    kinds = [kind for _, kind, _, _ in own.differences(mine, theirs, close=1e-9)]
    assert kinds == ["ranks apart", "ranks apart"]
