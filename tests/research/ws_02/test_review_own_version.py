"""
The checker's own version of WS-02's seven features and WS02-ALL (research/reviews/ws_02/own_version.py), on made-up
tables in the lab's own columns. Written before the version itself, and before the workstream's features, its
candidate_values.py or the lab's helper were opened: each test says how a second reader took the registry's words.
No return is computed or read here.
"""
from __future__ import annotations

import math
from datetime import date

import numpy as np
import pandas as pd
import pytest

from research.reviews.ws_02 import own_version as own

D = date.fromisoformat
COLUMNS = ["date", "item", "tag", "period_end", "kind", "value"]
GROUP = "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"
AS_OF = D("2020-03-31")
Y0, Y1 = "2018-12-31", "2019-12-31"          # the year before and the newest year; each public on 20 February after
P0, P1 = "2019-02-20", "2020-02-20"


def plain() -> list[tuple]:
    """A company with a December year end and every line the seven need, each year's figures public on one day."""
    out = []
    for item, tag, kind, before, now in (
            ("assets", "Assets", "balance", 1000.0, 1200.0),
            ("gross_profit", "GrossProfit", "full year", 300.0, 420.0),
            ("operating_cash_flow", "NetCashProvidedByUsedInOperatingActivities", "full year", 120.0, 150.0),
            ("net_income", "NetIncomeLoss", "full year", 90.0, 100.0),
            ("inventory", "InventoryNet", "balance", 50.0, 80.0),
            ("long_term_debt", "LongTermDebtNoncurrent", "balance", 280.0, 300.0),
            ("minority_interest", "MinorityInterest", "balance", 15.0, 20.0),
            ("equity", "StockholdersEquity", "balance", 450.0, 500.0),
            ("cash", "CashAndCashEquivalentsAtCarryingValue", "balance", 90.0, 100.0),
            ("short_term_investments", "ShortTermInvestments", "balance", 30.0, 40.0),
            ("current_assets", "AssetsCurrent", "balance", 400.0, 460.0),
            ("current_liabilities", "LiabilitiesCurrent", "balance", 200.0, 230.0),
            ("current_debt_all", "DebtCurrent", "balance", 20.0, 35.0),
            ("depreciation", "DepreciationDepletionAndAmortization", "full year", 12.0, 15.0)):
        out += [(D(P0), item, tag, D(Y0), kind, before), (D(P1), item, tag, D(Y1), kind, now)]
    return out


def company(lines: list[tuple]) -> own.Company:
    return own.Company(pd.DataFrame(lines, columns=COLUMNS))


def without(lines: list[tuple], item: str, end: str | None = None) -> list[tuple]:
    return [one for one in lines if not (one[1] == item and (end is None or one[3] == D(end)))]


def seven(lines: list[tuple], as_of: date = AS_OF) -> dict:
    return own.the_seven(company(lines), as_of)


def blank(value) -> bool:
    return value is None or (isinstance(value, float) and math.isnan(value))


# ---- the seven, on the plain company: each formula and its sign --------------------------------------------------

def test_the_seven_on_a_plain_company():
    got = seven(plain())
    assert got["WS02-GPA"] == pytest.approx(420 / 1200)
    assert got["WS02-CFOA"] == pytest.approx(150 / 1200)
    assert got["WS02-DGPA"] == pytest.approx(420 / 1200 - 300 / 1000)
    assert got["WS02-INVCH"] == pytest.approx(-(80 - 50) / 1100)            # inventory grew: a low value
    assert got["WS02-PACC"] == pytest.approx(-(100 - 150) / 100)             # cash above profit: a high value
    assert got["WS02-NOA"] == pytest.approx(-(300 + 20 + 500 - 100 - 40) / 1000)
    # 60 of current assets, less 10 of cash and 10 of investments, less 30 of current liabilities, plus 15 of the debt in them, less 15
    assert got["WS02-ACCR"] == pytest.approx(-(60 - (10 + 10) - 30 + 15 - 15) / 1100)


def test_a_higher_value_is_the_better_side_of_each():
    base = seven(plain())
    more_stock = seven([(a, b, c, d, e, 95.0 if (b, d) == ("inventory", D(Y1)) else f) for a, b, c, d, e, f in plain()])
    assert more_stock["WS02-INVCH"] < base["WS02-INVCH"]
    less_cash = seven([(a, b, c, d, e, 60.0 if (b, d) == ("operating_cash_flow", D(Y1)) else f) for a, b, c, d, e, f in plain()])
    assert less_cash["WS02-PACC"] < base["WS02-PACC"] and less_cash["WS02-CFOA"] < base["WS02-CFOA"]
    more_debt = seven([(a, b, c, d, e, 700.0 if (b, d) == ("long_term_debt", D(Y1)) else f) for a, b, c, d, e, f in plain()])
    assert more_debt["WS02-NOA"] < base["WS02-NOA"]
    more_working_capital = seven([(a, b, c, d, e, 520.0 if (b, d) == ("current_assets", D(Y1)) else f) for a, b, c, d, e, f in plain()])
    assert more_working_capital["WS02-ACCR"] < base["WS02-ACCR"]


# ---- the figures: the day, the age, the tag ---------------------------------------------------------------------

def test_a_figure_made_public_after_the_day_is_not_seen():
    before_it_was_public = seven(plain(), D("2020-02-19"))
    assert all(blank(value) for value in before_it_was_public.values())      # 2018's figures are over 200 days old by then
    assert seven(plain(), D("2020-02-20"))["WS02-GPA"] == pytest.approx(0.35)


def test_a_period_ended_over_200_days_before_is_blank():
    assert not blank(seven(plain(), D("2020-07-18"))["WS02-GPA"])            # 200 days after 31 December 2019
    assert all(blank(value) for value in seven(plain(), D("2020-07-19")).values())


def test_the_first_tag_with_a_figure_in_date_is_used_and_two_are_never_mixed():
    lines = plain() + [(D("2020-03-10"), "cash", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents", D(Y1), "balance", 900.0)]
    assert seven(lines)["WS02-NOA"] == pytest.approx(-(300 + 20 + 500 - 100 - 40) / 1000)
    only_the_second = without(lines, "cash") + [one for one in lines if one[2].startswith("CashCashEquivalentsRestricted")]
    assert seven(only_the_second)["WS02-NOA"] == pytest.approx(-(300 + 20 + 500 - 900 - 40) / 1000)


def test_a_row_with_no_value_keeps_a_later_tag_and_an_older_period_out():
    lines = without(plain(), "gross_profit", Y1) + [
        (D(P1), "gross_profit", "GrossProfit", D(Y1), "two bases", float("nan")),
        (D(P1), "gross_profit", "Revenues less CostOfRevenue", D(Y1), "full year", 400.0)]
    got = seven(lines)
    assert blank(got["WS02-GPA"]) and blank(got["WS02-DGPA"])
    assert got["WS02-CFOA"] == pytest.approx(150 / 1200)


def test_before_is_the_same_tags_figure_a_year_earlier():
    other_tag_before = without(plain(), "inventory", Y0) + [(D(P0), "inventory", "SomeOtherInventoryTag", D(Y0), "balance", 50.0)]
    assert blank(seven(other_tag_before)["WS02-INVCH"])
    not_a_year_earlier = without(plain(), "inventory", Y0) + [(D(P0), "inventory", "InventoryNet", D("2018-09-30"), "balance", 50.0)]
    assert blank(seven(not_a_year_earlier)["WS02-INVCH"])
    a_52_week_year = without(plain(), "inventory", Y0) + [(D(P0), "inventory", "InventoryNet", D("2018-12-29"), "balance", 50.0)]
    assert blank(seven(a_52_week_year)["WS02-INVCH"])                        # assets a year before ended on another day: one day for all
    made_public_later = without(plain(), "inventory", Y0) + [(D("2020-04-01"), "inventory", "InventoryNet", D(Y0), "balance", 50.0)]
    assert blank(seven(made_public_later)["WS02-INVCH"])


def test_a_year_of_52_or_53_weeks_has_its_year_before():
    lines = [(a, b, c, D("2018-12-29") if d == D(Y0) else D("2019-12-28"), e, f) for a, b, c, d, e, f in plain()]
    assert seven(lines)["WS02-INVCH"] == pytest.approx(-(80 - 50) / 1100)


def test_every_figure_has_the_period_end_of_assets():
    newer_balance_sheet = plain() + [(D("2020-03-20"), "assets", "Assets", D("2020-02-29"), "balance", 1300.0)]
    got = seven(newer_balance_sheet)
    assert all(blank(value) for value in got.values())                       # no other figure is of 29 February; PACC needs the day too
    stale_inventory = without(plain(), "inventory", Y1) + [(D("2019-11-01"), "inventory", "InventoryNet", D("2019-09-30"), "balance", 70.0)]
    got = seven(stale_inventory)
    assert blank(got["WS02-INVCH"]) and got["WS02-GPA"] == pytest.approx(0.35)


def test_percent_accruals_need_the_period_end_of_assets_too():
    assert blank(seven(without(plain(), "assets"))["WS02-PACC"])


def test_what_a_value_is_divided_by_must_be_above_zero():
    no_assets = [(a, b, c, d, e, 0.0 if b == "assets" else f) for a, b, c, d, e, f in plain()]
    got = seven(no_assets)
    assert all(blank(got[entry]) for entry in own.IDS if entry != "WS02-PACC")
    assert got["WS02-PACC"] == pytest.approx(0.5)
    none_before = [(a, b, c, d, e, 0.0 if (b, d) == ("assets", D(Y0)) else f) for a, b, c, d, e, f in plain()]
    got = seven(none_before)
    assert blank(got["WS02-NOA"]) and blank(got["WS02-DGPA"])
    assert got["WS02-INVCH"] == pytest.approx(-(80 - 50) / 600)              # the average of 1,200 and nil is above zero


# ---- a blank, and a zero ----------------------------------------------------------------------------------------

def test_a_blank_stays_blank_where_no_definition_reads_it_as_zero():
    for item, entries in (("gross_profit", ("WS02-GPA", "WS02-DGPA")), ("inventory", ("WS02-INVCH",)), ("cash", ("WS02-NOA", "WS02-ACCR")),
                          ("equity", ("WS02-NOA",)), ("depreciation", ("WS02-ACCR",)), ("current_assets", ("WS02-ACCR",)),
                          ("net_income", ("WS02-PACC",)), ("operating_cash_flow", ("WS02-PACC", "WS02-CFOA"))):
        got = seven(without(plain(), item))
        assert all(blank(got[entry]) for entry in entries), item


def test_a_filed_zero_is_a_zero_and_not_a_blank():
    no_stock = [(a, b, c, d, e, 0.0 if b == "inventory" else f) for a, b, c, d, e, f in plain()]
    assert seven(no_stock)["WS02-INVCH"] == 0.0
    no_debt = [(a, b, c, d, e, 0.0 if b == "long_term_debt" else f) for a, b, c, d, e, f in plain()]
    no_debt += [(D(P1), "long_term_debt_total", "LongTermDebt", D(Y1), "balance", 999.0)]
    assert seven(no_debt)["WS02-NOA"] == pytest.approx(-(0 + 20 + 500 - 100 - 40) / 1000)
    no_cash_flow = [(a, b, c, d, e, 0.0 if b == "operating_cash_flow" else f) for a, b, c, d, e, f in plain()]
    got = seven(no_cash_flow)
    assert got["WS02-CFOA"] == 0.0 and got["WS02-PACC"] == pytest.approx(-1.0)


def test_nil_net_income_is_divided_by_a_cent():
    nil = [(a, b, c, d, e, 0.0 if (b, d) == ("net_income", D(Y1)) else f) for a, b, c, d, e, f in plain()]
    assert seven(nil)["WS02-PACC"] == pytest.approx(-(0 - 150) / 0.01)
    a_loss = [(a, b, c, d, e, -100.0 if (b, d) == ("net_income", D(Y1)) else f) for a, b, c, d, e, f in plain()]
    assert seven(a_loss)["WS02-PACC"] == pytest.approx(-(-100 - 150) / 100)


def test_a_blank_is_read_as_zero_only_in_the_lines_named_and_only_where_it_may_be():
    no_investments = without(plain(), "short_term_investments")
    got = seven(no_investments)
    assert got["WS02-NOA"] == pytest.approx(-(300 + 20 + 500 - 100 - 0) / 1000)
    assert got["WS02-ACCR"] == pytest.approx(-(60 - (10 + 0) - 30 + 15 - 15) / 1100)       # its figure a year before is zero too
    # a figure other than zero was filed for the line inside the cash flow's twelve months: not a zero
    marked = no_investments + [(D("2019-08-01"), "short_term_investments", "MarketableSecuritiesCurrent", D("2019-06-30"), "filed, not zero", float("nan"))]
    got = seven(marked)
    assert blank(got["WS02-NOA"]) and blank(got["WS02-ACCR"])
    # a mark made public after the day is not seen
    later = no_investments + [(D("2020-04-01"), "short_term_investments", "MarketableSecuritiesCurrent", D(Y1), "filed, not zero", float("nan"))]
    assert seven(later)["WS02-NOA"] == pytest.approx(-(300 + 20 + 500 - 100 - 0) / 1000)
    # no operating cash flow to say so by
    assert blank(seven(without(no_investments, "operating_cash_flow"))["WS02-NOA"])
    # the operating cash flow is of another day than assets
    other_day = without(no_investments, "operating_cash_flow", Y1) + [
        (D("2019-11-01"), "operating_cash_flow", "NetCashProvidedByUsedInOperatingActivities", D("2019-09-30"), "twelve months", 140.0)]
    assert blank(seven(other_day)["WS02-NOA"])


def test_the_day_the_twelve_months_began_on_is_not_in_them():
    """How this reader took "in its twelve months": the balance sheet a year before is the day before they begin."""
    no_investments = without(plain(), "short_term_investments")
    opening = no_investments + [(D(P0), "short_term_investments", "ShortTermInvestments", D(Y0), "filed, not zero", float("nan"))]
    assert seven(opening)["WS02-NOA"] == pytest.approx(-(300 + 20 + 500 - 100 - 0) / 1000)


def test_long_term_debt_falls_back_to_the_total_only_where_it_may_not_be_zero():
    no_line = without(plain(), "long_term_debt")
    assert seven(no_line)["WS02-NOA"] == pytest.approx(-(0 + 20 + 500 - 100 - 40) / 1000)
    marked = no_line + [(D(P1), "long_term_debt", "LongTermDebt", D(Y1), "filed, not zero", float("nan"))]
    assert blank(seven(marked)["WS02-NOA"])
    with_the_total = marked + [(D(P1), "long_term_debt_total", "LongTermDebt", D(Y1), "balance", 350.0)]
    assert seven(with_the_total)["WS02-NOA"] == pytest.approx(-(350 + 20 + 500 - 100 - 40) / 1000)
    of_another_day = marked + [(D("2019-11-01"), "long_term_debt_total", "LongTermDebt", D("2019-09-30"), "balance", 350.0)]
    assert blank(seven(of_another_day)["WS02-NOA"])


def test_minority_interest_is_not_added_to_the_whole_groups_equity():
    group = [(a, b, GROUP if b == "equity" else c, d, e, f) for a, b, c, d, e, f in plain()]
    assert seven(group)["WS02-NOA"] == pytest.approx(-(300 + 0 + 500 - 100 - 40) / 1000)
    assert seven(without(group, "minority_interest"))["WS02-NOA"] == pytest.approx(-(300 + 0 + 500 - 100 - 40) / 1000)
    parent_and_none = without(plain(), "minority_interest")
    assert seven(parent_and_none)["WS02-NOA"] == pytest.approx(-(300 + 0 + 500 - 100 - 40) / 1000)        # may be read as zero
    marked = parent_and_none + [(D(P1), "minority_interest", "MinorityInterest", D(Y1), "filed, not zero", float("nan"))]
    assert blank(seven(marked)["WS02-NOA"])


def test_the_debt_in_current_liabilities_is_its_two_parts_where_the_whole_has_not_both_years():
    parts = [(D(P0), "debt_due_in_a_year", "LongTermDebtCurrent", D(Y0), "balance", 10.0),
             (D(P1), "debt_due_in_a_year", "LongTermDebtCurrent", D(Y1), "balance", 18.0),
             (D(P0), "short_term_borrowings", "ShortTermBorrowings", D(Y0), "balance", 5.0),
             (D(P1), "short_term_borrowings", "ShortTermBorrowings", D(Y1), "balance", 9.0)]
    both_years = plain() + parts
    assert seven(both_years)["WS02-ACCR"] == pytest.approx(-(60 - 20 - 30 + 15 - 15) / 1100)         # the whole comes first
    one_year = without(plain(), "current_debt_all", Y0) + parts
    assert seven(one_year)["WS02-ACCR"] == pytest.approx(-(60 - 20 - 30 + (8 + 4) - 15) / 1100)
    no_borrowings = without(plain(), "current_debt_all") + parts[:2]
    assert seven(no_borrowings)["WS02-ACCR"] == pytest.approx(-(60 - 20 - 30 + (8 + 0) - 15) / 1100)     # a blank read as zero, both years
    neither = without(plain(), "current_debt_all")
    assert seven(neither)["WS02-ACCR"] == pytest.approx(-(60 - 20 - 30 + 0 - 15) / 1100)
    a_part_with_one_year = without(plain(), "current_debt_all") + parts[1:]
    assert blank(seven(a_part_with_one_year)["WS02-ACCR"])                    # a value this year and none before: blank, not zero


# ---- whose figures, and financial companies ---------------------------------------------------------------------

def tables() -> own.Tables:
    bank = [(a, b, c, d, e, f * 2) for a, b, c, d, e, f in plain()]
    other = [(a, b, c, d, e, f * 3 if b == "gross_profit" else f) for a, b, c, d, e, f in plain()]
    figures = pd.concat([pd.DataFrame(lines, columns=COLUMNS).assign(filings=name) for name, lines in (("F1", plain()), ("F2", bank), ("F9", other))])
    months = [("2020-04", D("2020-03-31")), ("2020-05", D("2020-04-30"))]
    members = pd.DataFrame([(label, day, key) for label, day in months for key in ("AAA", "BBB", "CCC", "DDD")], columns=["month", "as_of", "key"])
    filed_for = pd.DataFrame([(D("2020-03-31"), "AAA", "F1"), (D("2020-03-31"), "BBB", "F2"), (D("2020-03-31"), "DDD", "F1"),
                              (D("2020-04-30"), "AAA", "F9"), (D("2020-04-30"), "BBB", "F2"), (D("2020-04-30"), "DDD", "F1")],
                             columns=["date", "key", "filings"])
    sic = pd.DataFrame([(label, key, code) for label, _ in months for key, code in (("AAA", "3571"), ("BBB", "6021"), ("CCC", "2834"))],
                       columns=["month", "key", "sic"])
    return own.Tables(figures, filed_for, members, sic)


def test_a_name_reads_the_filings_that_stand_for_it_that_month():
    got = tables()
    april, may = got.the_seven("2020-04"), got.the_seven("2020-05")
    assert list(april.index) == ["AAA", "BBB", "CCC", "DDD"] and list(april.columns) == list(own.IDS)
    assert april.loc["AAA", "WS02-GPA"] == pytest.approx(0.35)
    assert may.loc["AAA", "WS02-GPA"] == pytest.approx(1.05)                  # the ticker is another company's by then
    assert april.loc["CCC"].isna().all()                                      # no company number that month: no value


def test_a_financial_company_has_no_value_and_a_name_with_no_code_is_kept():
    april = tables().the_seven("2020-04")
    assert april.loc["BBB"].isna().all()
    assert april.loc["DDD", "WS02-GPA"] == pytest.approx(0.35)
    assert own.is_financial("6000") and own.is_financial("6999") and own.is_financial("6798")
    assert not own.is_financial("5999") and not own.is_financial("7000") and not own.is_financial(None)


# ---- the combination --------------------------------------------------------------------------------------------

def frame(values: dict) -> pd.DataFrame:
    return pd.DataFrame(values, columns=list(own.IDS), dtype="float64")


def test_ranks_run_from_minus_a_half_to_plus_a_half_and_equal_values_share_one():
    names = [f"N{i:02d}" for i in range(21)]
    values = pd.Series([float(i) for i in range(21)], index=names)
    ranks = own.ranks(values)
    assert ranks["N00"] == -0.5 and ranks["N20"] == 0.5 and ranks["N10"] == 0.0
    values["N01"] = 0.0                                                       # equal to N00
    ranks = own.ranks(values)
    assert ranks["N00"] == ranks["N01"] == pytest.approx(0.5 / 20 - 0.5)
    values["N05"] = float("nan")
    assert own.ranks(values).index.tolist() == [name for name in names if name != "N05"]


def test_the_combination_is_the_sum_of_ranks_over_seven_and_a_blank_adds_nothing():
    names = [f"N{i:02d}" for i in range(25)]
    same = pd.Series(np.arange(25.0), index=names)
    every = frame({entry: same for entry in own.IDS})
    got = own.combination(every)
    assert got["N00"] == pytest.approx(-0.5) and got["N24"] == pytest.approx(0.5) and got["N12"] == pytest.approx(0.0)
    four = every.copy()
    four.loc["N24", list(own.IDS[4:])] = np.nan                               # a rank in four of the seven
    assert own.combination(four)["N24"] == pytest.approx(4 * 0.5 / 7)
    three = every.copy()
    three.loc["N24", list(own.IDS[3:])] = np.nan                              # in three: fewer than half
    assert "N24" not in own.combination(three).index


def test_an_entry_with_fewer_than_20_names_counts_as_blank_for_all():
    names = [f"N{i:02d}" for i in range(25)]
    same = pd.Series(np.arange(25.0), index=names)
    every = frame({entry: same for entry in own.IDS})
    thin = every.copy()
    thin.loc[names[19:], "WS02-GPA"] = np.nan                                 # 19 names have one
    got = own.combination(thin)
    with_six = frame({entry: same for entry in own.IDS[1:]})
    with_six["WS02-GPA"] = np.nan
    expected = own.combination(with_six[list(own.IDS)])
    assert got["N00"] == pytest.approx(6 * -0.5 / 7) and got.to_dict() == pytest.approx(expected.to_dict())
    twenty = every.copy()
    twenty.loc[names[20:], "WS02-GPA"] = np.nan
    assert own.combination(twenty)["N00"] == pytest.approx(-0.5)


def test_equal_totals_reached_by_different_members_are_equal_to_the_last_digit():
    names = [f"N{i:02d}" for i in range(23)]
    held = [0.0, 3.0, 7.0, 11.0, 15.0, 19.0, 22.0]                            # N00's seven values; N01 holds the same seven, one entry on
    columns = {}
    for j, entry in enumerate(own.IDS):
        first, second = held[j], held[(j + 1) % 7]
        rest = [value for value in map(float, range(23)) if value not in (first, second)]
        columns[entry] = pd.Series([first, second] + rest[j:] + rest[:j], index=names)
    got = own.combination(frame(columns))
    assert got["N00"] == got["N01"]
    assert all(value == round(value, 12) for value in got)
