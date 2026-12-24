"""
The red team's own reader of the filed figures (research/reviews/filed_figures/own_reader.py), held to the
words it was written from: research/plans/filed-figures-design.md (rules 1 to 13), filed-figures-items.md and
report 02b. Every company here is made up. Nothing is read from disk.
"""
from __future__ import annotations

from datetime import date

from research.reviews.filed_figures import own_reader as R

D = date.fromisoformat


def row(end, val, filed, start=None, accn="a-1", form="10-Q"):
    out = {"end": end, "val": val, "accn": accn, "form": form, "filed": filed}
    if start:
        out["start"] = start
    return out


def facts(tags, unit="USD", taxonomy="us-gaap"):
    return {"cik": 1, "entityName": "Made Up Inc", "facts": {taxonomy: {tag: {"units": {unit: rows}} for tag, rows in tags.items()}}}


def company(tags, acceptance=None, **more):
    return R.Company([(facts(tags, **more), None)], acceptance or {})


def a_flow(tag, *, year_filed="2019-02-20", q1_filed="2019-05-01", before_filed="2018-05-02", year=1000, q1=300, before=250, again=None):
    """A year (2018), the first quarter of 2019 and the first quarter of 2018 as first filed; `again` is the
    2018 quarter as the 2019 report gives it."""
    rows = [row("2018-03-31", before, before_filed, start="2018-01-01", accn="q1-18"),
            row("2018-12-31", year, year_filed, start="2018-01-01", accn="k-18", form="10-K"),
            row("2019-03-31", q1, q1_filed, start="2019-01-01", accn="q1-19")]
    if again is not None:
        rows.append(row("2018-03-31", again, q1_filed, start="2018-01-01", accn="q1-19"))
    return {tag: rows}


# --- rule 1: the day ---------------------------------------------------------------------------------------

def test_the_day_is_the_later_of_the_filing_day_and_the_acceptance_day_in_new_york():
    # 01:30 UTC on the 1st is 8:30pm in New York on the 31st: the filing day is the later one
    assert R.public_day(D("2020-08-03"), "2020-08-01T01:30:00.000Z") == D("2020-08-03")
    # accepted at 12:56 UTC on the 31st (8:56am in New York), dated as filed on the 30th: the acceptance day
    assert R.public_day(D("2020-07-30"), "2020-07-31T12:56:46.000Z") == D("2020-07-31")
    # 03:00 UTC on the 31st is still the 30th in New York
    assert R.public_day(D("2020-07-30"), "2020-07-31T03:00:00.000Z") == D("2020-07-30")


def test_with_no_acceptance_time_the_day_is_the_filing_day():
    assert R.public_day(D("2020-07-30"), None) == D("2020-07-30")
    assert R.public_day(D("2020-07-30"), "") == D("2020-07-30")


def test_a_figure_made_public_the_day_after_is_not_seen_and_one_made_public_that_day_is():
    one = company({"Assets": [row("2019-03-31", 500, "2019-05-01")]})

    assert one.handed(D("2019-04-30"))["assets"].value is None
    assert one.handed(D("2019-05-01"))["assets"].value == 500


def test_a_late_acceptance_moves_the_day_a_figure_is_seen():
    one = company({"Assets": [row("2019-03-31", 500, "2019-05-01", accn="late")]}, {"late": "2019-05-09T15:00:00.000Z"})

    assert one.handed(D("2019-05-08"))["assets"].value is None
    assert one.handed(D("2019-05-09"))["assets"].value == 500


# --- rule 2: twelve months ---------------------------------------------------------------------------------

def test_twelve_months_are_the_year_plus_the_year_to_date_less_the_same_part_of_the_year_before():
    one = company(a_flow("NetIncomeLoss"))

    before, after = one.handed(D("2019-04-30"))["net_income"], one.handed(D("2019-05-01"))["net_income"]

    assert (before.value, before.period_end, before.kind) == (1000, D("2018-12-31"), "full year")
    assert (after.value, after.period_end, after.kind) == (1050, D("2019-03-31"), "twelve months")


def test_twelve_months_are_dated_the_day_their_last_piece_was_made_public():
    # the year is first given under this tag months after the quarter: nothing can be put together before it
    one = company(a_flow("NetIncomeLoss", year_filed="2019-08-15"))

    assert one.handed(D("2019-08-14"))["net_income"].value is None
    assert one.handed(D("2019-08-15"))["net_income"].value == 1050


def test_a_year_given_again_later_with_its_days_a_little_off_does_not_replace_the_first_made_public():
    tags = a_flow("NetIncomeLoss")
    tags["NetIncomeLoss"].append(row("2018-12-29", 990, "2020-02-20", start="2017-12-31", accn="k-19", form="10-K"))
    one = company(tags)

    assert one.handed(D("2019-03-31"))["net_income"].value == 1000        # the year is known from February 2019, as first given
    assert one.handed(D("2019-05-01"))["net_income"].value == 1050
    assert one.handed(D("2020-02-25"))["net_income"].value is None        # and the later copy is not a newer period


# --- rule 10: two bases ------------------------------------------------------------------------------------

def test_twelve_months_are_blank_where_the_part_of_the_year_before_was_filed_again_over_a_tenth_away():
    one = company(a_flow("NetIncomeLoss", again=200))            # 250 at first, 200 a year later: 20% away

    got = one.handed(D("2019-05-01"))["net_income"]

    assert got.value is None and got.kind == "two bases" and got.period_end == D("2019-03-31")
    assert got.may_be_zero is False


def test_a_second_version_within_a_tenth_blanks_nothing():
    assert company(a_flow("NetIncomeLoss", again=240)).handed(D("2019-05-01"))["net_income"].value == 1050


def test_a_version_made_public_after_the_figures_day_never_blanks_it():
    tags = a_flow("NetIncomeLoss")
    tags["NetIncomeLoss"].append(row("2018-03-31", 100, "2019-09-01", start="2018-01-01", accn="later"))
    one = company(tags)

    assert one.handed(D("2019-05-01"))["net_income"].value == 1050
    assert one.handed(D("2019-10-10"))["net_income"].value == 1050


def test_no_later_tag_and_no_older_period_fills_a_blank_for_two_bases():
    tags = a_flow("NetIncomeLoss", again=200)
    tags.update(a_flow("ProfitLoss"))
    one = company(tags)

    assert one.handed(D("2019-05-01"))["net_income"].value is None


# --- rules 3 and 5: one tag at a time, and too old ---------------------------------------------------------

def test_the_first_tag_with_a_figure_in_date_is_used_even_where_a_later_tag_has_a_newer_period():
    one = company({"StockholdersEquity": [row("2018-12-31", 70, "2019-02-20")],
                   "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest": [row("2019-03-31", 90, "2019-05-01")]})

    got = one.handed(D("2019-05-31"))["equity"]

    assert (got.value, got.tag, got.period_end) == (70, "StockholdersEquity", D("2018-12-31"))


def test_a_later_tag_is_used_where_the_first_has_nothing_in_date():
    one = company({"StockholdersEquity": [row("2017-12-31", 70, "2018-02-20")],
                   "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest": [row("2019-03-31", 90, "2019-05-01")]})

    got = one.handed(D("2019-05-31"))["equity"]

    assert (got.value, got.tag) == (90, "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest")


def test_a_period_that_ended_200_days_before_is_in_date_and_one_that_ended_201_days_before_is_blank():
    one = company({"Assets": [row("2019-03-31", 500, "2019-05-01")]})

    assert one.handed(D("2019-10-17"))["assets"].value == 500      # 200 days after 31 March
    assert one.handed(D("2019-10-18"))["assets"].value is None


def test_a_dropped_tag_gives_no_figure():
    one = company({"Depreciation": [row("2018-12-31", 40, "2019-02-20", start="2018-01-01", form="10-K")]})

    assert one.handed(D("2019-03-31"))["depreciation"].value is None


# --- rule 6: revenue's last full year ----------------------------------------------------------------------

def test_revenue_falls_back_to_its_last_full_year_up_to_400_days_old_and_is_marked():
    one = company({"Revenues": [row("2018-12-31", 900, "2019-02-20", start="2018-01-01", form="10-K")]})

    near, far, too_far = (one.handed(D(day))["revenue"] for day in ("2019-07-19", "2020-02-04", "2020-02-05"))

    assert (near.value, near.stands_in) == (900, None)            # 200 days: a current figure
    assert (far.value, far.stands_in, far.kind) == (900, "no twelve months", "full year")
    assert too_far.value is None


def test_no_other_item_falls_back_to_a_full_year():
    one = company({"NetIncomeLoss": [row("2018-12-31", 900, "2019-02-20", start="2018-01-01", form="10-K")]})

    assert one.handed(D("2019-12-31"))["net_income"].value is None


def test_a_current_twelve_months_from_a_later_tag_comes_before_a_full_year_that_stands_in():
    tags = {"Revenues": [row("2018-12-31", 900, "2019-02-20", start="2018-01-01", form="10-K")]}
    tags.update(a_flow("SalesRevenueNet", q1_filed="2019-11-01"))
    tags["SalesRevenueNet"].append(row("2019-09-30", 800, "2019-11-01", start="2019-01-01", accn="q3-19"))
    tags["SalesRevenueNet"].append(row("2018-09-30", 700, "2018-11-01", start="2018-01-01", accn="q3-18"))
    one = company(tags)

    got = one.handed(D("2019-12-31"))["revenue"]

    assert (got.value, got.tag, got.stands_in) == (1100, "SalesRevenueNet", None)


def test_revenue_blank_for_two_bases_uses_its_last_full_year_from_the_same_tag():
    one = company(a_flow("Revenues", again=200))

    got = one.handed(D("2019-05-01"))["revenue"]

    assert (got.value, got.tag, got.period_end, got.stands_in) == (1000, "Revenues", D("2018-12-31"), "two bases")


# --- rule 9: a figure made from two others -----------------------------------------------------------------

def test_gross_profit_is_its_own_tag_or_else_revenue_less_cost_of_revenue_of_the_same_period_dated_by_the_later():
    tags = a_flow("Revenues")
    tags.update(a_flow("CostOfRevenue", year=600, q1=200, before=150, q1_filed="2019-05-06"))
    one = company(tags)

    early, made = one.handed(D("2019-05-03"))["gross_profit"], one.handed(D("2019-05-06"))["gross_profit"]

    assert (early.value, early.period_end) == (400, D("2018-12-31"))       # both lines have the year; one alone has the quarter
    assert (made.value, made.period_end, made.tag) == (1050 - 650, D("2019-03-31"), "Revenues less CostOfRevenue")


def test_gross_profits_own_tag_comes_first():
    tags = a_flow("Revenues")
    tags.update(a_flow("CostOfRevenue", year=600, q1=200, before=150))
    tags["GrossProfit"] = [row("2018-12-31", 333, "2019-02-20", start="2018-01-01", form="10-K")]
    one = company(tags)

    got = one.handed(D("2019-05-31"))["gross_profit"]

    assert (got.value, got.tag, got.period_end) == (333, "GrossProfit", D("2018-12-31"))


def test_gross_profit_does_not_follow_revenue_to_a_full_year_that_stands_in_for_two_bases():
    tags = a_flow("Revenues", again=200)
    tags.update(a_flow("CostOfRevenue", year=600, q1=200, before=150))
    one = company(tags)

    assert one.handed(D("2019-05-01"))["revenue"].value == 1000
    assert one.handed(D("2019-05-01"))["gross_profit"].value is None


def test_liabilities_are_made_from_assets_less_the_whole_groups_equity_where_that_is_filed_or_else_the_parents():
    group = "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"
    both = company({"Assets": [row("2019-03-31", 500, "2019-05-01")], "StockholdersEquity": [row("2019-03-31", 200, "2019-05-01")],
                    group: [row("2019-03-31", 230, "2019-05-01")]})
    parent = company({"Assets": [row("2019-03-31", 500, "2019-05-01")], "StockholdersEquity": [row("2019-03-31", 200, "2019-05-01")]})
    own = company({"Assets": [row("2019-03-31", 500, "2019-05-01")], "StockholdersEquity": [row("2019-03-31", 200, "2019-05-01")],
                   "Liabilities": [row("2019-03-31", 310, "2019-05-01")]})

    assert both.handed(D("2019-05-31"))["liabilities"].value == 270
    assert parent.handed(D("2019-05-31"))["liabilities"].value == 300
    assert own.handed(D("2019-05-31"))["liabilities"].value == 310


def test_long_term_debts_third_place_is_all_long_term_debt_less_the_part_due_in_a_year():
    one = company({"LongTermDebt": [row("2019-03-31", 900, "2019-05-01")], "LongTermDebtCurrent": [row("2019-03-31", 100, "2019-05-01")]})

    assert one.handed(D("2019-05-31"))["long_term_debt"].value == 800
    assert one.handed(D("2019-05-31"))["long_term_debt_total"].value == 900
    assert one.handed(D("2019-05-31"))["debt_due_in_a_year"].value == 100


# --- rules 11 to 13 ------------------------------------------------------------------------------------------

def test_a_period_that_ends_after_the_day_it_became_public_is_not_read():
    one = company({"Assets": [row("2019-06-30", 500, "2019-05-01")]})

    assert one.handed(D("2019-07-31"))["assets"].value is None


def test_a_transition_report_is_not_read():
    one = company({"Assets": [row("2019-03-31", 500, "2019-05-01", form="10-KT")]})

    assert one.handed(D("2019-05-31"))["assets"].value is None


def test_a_figure_below_zero_is_blank_in_a_line_that_can_never_be_and_stays_in_one_that_can():
    one = company({"Assets": [row("2019-03-31", -5, "2019-05-01")], "StockholdersEquity": [row("2019-03-31", -7, "2019-05-01")],
                   "NetCashProvidedByUsedInOperatingActivities": [row("2018-12-31", 50, "2019-02-20", start="2018-01-01", form="10-K")]})

    got = one.handed(D("2019-05-31"))

    assert got["assets"].value is None and got["assets"].kind == "below zero" and got["assets"].may_be_zero is False
    assert got["equity"].value == -7


def test_twelve_months_with_a_piece_below_zero_are_blank_whatever_they_add_up_to():
    listed = company(a_flow("PaymentsForRepurchaseOfCommonStock", before=-10))
    not_listed = company(a_flow("NetIncomeLoss", before=-10))

    assert listed.handed(D("2019-05-01"))["buybacks"].value is None
    assert listed.handed(D("2019-05-01"))["buybacks"].kind == "below zero"
    assert not_listed.handed(D("2019-05-01"))["net_income"].value == 1310


def test_no_older_period_fills_a_blank_below_zero():
    one = company({"Assets": [row("2018-12-31", 400, "2019-02-20"), row("2019-03-31", -5, "2019-05-01")]})

    assert one.handed(D("2019-05-31"))["assets"].value is None


# --- rule 7: a blank that may be read as zero ----------------------------------------------------------------

CASH_FLOW = {"NetCashProvidedByUsedInOperatingActivities": [row("2018-12-31", 50, "2019-02-20", start="2018-01-01", form="10-K")]}


def test_a_blank_beside_an_operating_cash_flow_and_without_the_mark_may_be_zero():
    got = company(dict(CASH_FLOW)).handed(D("2019-03-31"))

    assert got["buybacks"].value is None and got["buybacks"].may_be_zero is True
    assert got["operating_cash_flow"].may_be_zero is False            # a figure is never one


def test_a_blank_with_no_operating_cash_flow_beside_it_may_not_be_zero():
    got = company({"Assets": [row("2018-12-31", 400, "2019-02-20")]}).handed(D("2019-03-31"))

    assert got["buybacks"].value is None and got["buybacks"].may_be_zero is False


def test_a_figure_other_than_zero_under_a_tag_the_item_had_takes_the_zero_away_from_the_day_it_was_public():
    tags = dict(CASH_FLOW)
    tags["PaymentsForRepurchaseOfEquity"] = [row("2018-12-31", 12, "2019-03-15", start="2018-01-01", form="10-K/A", accn="amended")]
    one = company(tags)

    assert one.handed(D("2019-03-14"))["buybacks"].may_be_zero is True
    assert one.handed(D("2019-03-15"))["buybacks"].may_be_zero is False
    assert one.handed(D("2019-03-15"))["buybacks"].value is None


def test_a_zero_that_was_filed_is_a_figure_and_leaves_no_mark():
    tags = dict(CASH_FLOW)
    tags["PaymentsForRepurchaseOfCommonStock"] = [row("2018-12-31", 0, "2019-02-20", start="2018-01-01", form="10-K")]

    got = company(tags).handed(D("2019-03-31"))["buybacks"]

    assert got.value == 0 and got.may_be_zero is False


# --- rule 4: the figure a year before ----------------------------------------------------------------------

def test_the_figure_a_year_before_is_the_same_tags_at_the_period_a_year_earlier():
    one = company({"Assets": [row("2018-03-31", 450, "2018-05-01"), row("2019-03-30", 500, "2019-05-01")]})

    got = one.handed(D("2019-05-31"))["assets"]

    assert (got.value, got.year_before) == (500, 450)


def test_the_figure_a_year_before_is_blank_where_only_another_tag_has_it():
    group = "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"
    one = company({"StockholdersEquity": [row("2019-03-31", 200, "2019-05-01")], group: [row("2018-03-31", 180, "2018-05-01")]})

    got = one.handed(D("2019-05-31"))["equity"]

    assert (got.value, got.year_before) == (200, None)


def test_the_figure_a_year_before_must_be_public_by_the_day():
    one = company({"Assets": [row("2019-03-31", 500, "2019-05-01"), row("2018-03-31", 450, "2019-08-01")]})

    assert one.handed(D("2019-05-31"))["assets"].year_before is None
    assert one.handed(D("2019-08-01"))["assets"].year_before == 450


# --- the set of filings, and the units -----------------------------------------------------------------------

def test_a_joined_set_reads_the_earlier_company_only_up_to_its_day():
    new = facts({"Assets": [row("2019-03-31", 500, "2019-05-01")]})
    old = facts({"Assets": [row("2018-03-31", 450, "2018-05-01"), row("2019-03-31", 999, "2019-04-20"), row("2019-06-30", 777, "2019-08-01")]})
    one = R.Company([(new, None), (old, D("2019-04-25"))], {})

    got = one.handed(D("2019-08-31"))["assets"]

    assert (got.value, got.period_end) == (999, D("2019-03-31"))      # the earlier company's June figure is not read
    assert one.handed(D("2019-05-31"))["assets"].value == 999          # the first made public, whichever company gave it
    assert one.handed(D("2019-05-31"))["assets"].year_before == 450


def test_amounts_are_read_in_us_dollars_only_and_share_counts_in_shares():
    one = company({"Assets": [row("2019-03-31", 500, "2019-05-01")]}, unit="EUR")
    shares = R.Company([(facts({"EntityCommonStockSharesOutstanding": [row("2019-04-25", 1000, "2019-05-01")]}, unit="shares", taxonomy="dei"), None)], {})

    assert one.handed(D("2019-05-31"))["assets"].value is None
    assert shares.handed(D("2019-05-31"))["shares_cover_page"].value == 1000


# --- the switches: each moves one choice to the lab's, and the reading above is the default ------------------

def switched(tags, **choices):
    return R.Company([(facts(tags), None)], {}, R.Choices(**choices))


def test_the_switch_of_forms_leaves_out_what_no_annual_or_quarterly_report_gave():
    tags = {"Assets": [row("2019-03-31", 500, "2019-04-10", form="8-K")]}

    assert company(tags).handed(D("2019-04-30"))["assets"].value == 500
    assert switched(tags, forms="periodic").handed(D("2019-04-30"))["assets"].value is None


def test_the_switch_of_the_tenth_measures_it_on_the_larger_of_the_two_versions():
    tags = a_flow("NetIncomeLoss", before=100, again=111)             # 11 away: over a tenth of 100, not of 111

    assert company(tags).handed(D("2019-05-01"))["net_income"].value is None
    assert switched(tags, tenth_of="larger").handed(D("2019-05-01"))["net_income"].value == 1000 + 300 - 100


def test_the_switch_of_the_year_before_counts_days_and_not_the_date():
    tags = {"Assets": [row("2018-03-23", 450, "2018-05-01"), row("2019-03-31", 500, "2019-05-01")]}      # 373 days apart

    assert company(tags).handed(D("2019-05-31"))["assets"].year_before is None
    assert switched(tags, before="days").handed(D("2019-05-31"))["assets"].year_before == 450


def test_the_switch_of_the_zero_looks_at_the_twelve_months_and_not_the_period_end_alone():
    tags = dict(CASH_FLOW)
    tags["PaymentsForRepurchaseOfCommonStock"] = [row("2018-06-30", 12, "2018-08-01", start="2018-01-01")]

    assert company(tags).handed(D("2019-03-31"))["buybacks"].may_be_zero is True
    assert switched(tags, zero="twelve months").handed(D("2019-03-31"))["buybacks"].may_be_zero is False


def test_the_switch_of_the_pieces_keeps_a_year_given_again_with_other_days_as_a_period_of_its_own():
    tags = {"NetIncomeLoss": [row("2018-12-31", 1000, "2019-02-20", start="2018-01-01", form="10-K", accn="k-18"),
                              row("2018-12-29", 990, "2020-02-20", start="2017-12-31", form="10-K", accn="k-19"),
                              row("2019-12-28", 1200, "2020-02-20", start="2018-12-30", form="10-K", accn="k-19")]}

    assert company(tags).handed(D("2020-03-31"))["net_income"].year_before == 1000          # as first made public
    assert switched(tags, pieces="lab", before="days").handed(D("2020-03-31"))["net_income"].year_before == 990


def test_all_five_switches_together_are_the_labs_choices():
    assert R.THE_LABS == R.Choices("periodic", "lab", "larger", "days", "twelve months") and R.COMMITTED == R.Choices()


def test_there_are_forty_items_and_twenty_three_lines_that_can_never_be_below_zero():
    assert len(R.ITEMS) == 40
    assert sum(1 for item in R.ITEMS.values() if item.never_below_zero) == 23
    assert sum(1 for item in R.ITEMS.values() if item.flow) == 18
