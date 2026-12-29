"""The days check of the checking session (research/reviews/ws_18/days.py), on made-up facts: the day the lab's table gives a figure
beside the filing day in SEC's facts. No file of the data folder is opened and no return is read."""
from datetime import date

import pandas as pd

from research.reviews.ws_18 import days

CF = "NetCashProvidedByUsedInOperatingActivities"


def fact(start, end, filed, form="10-Q", val=1.0, accn="a"):
    return {"start": start, "end": end, "filed": filed, "form": form, "val": val, "accn": accn}


def facts(*rows, tag=CF):
    return {"facts": {"us-gaap": {tag: {"units": {"USD": list(rows)}}}}}


def test_whose_filings_a_name_says():
    assert days.parts_of("0000001800") == [("0000001800", None)]
    assert days.parts_of("0001707925+0000884905 to 2018-10-30") == [("0001707925", None), ("0000884905", date(2018, 10, 30))]


def test_the_filing_day_of_a_year_as_filed_is_its_first():
    rows = days.rows_of([(facts(fact("2019-01-01", "2019-12-31", "2020-02-20", "10-K"), fact("2019-01-01", "2019-12-31", "2021-02-19", "10-K")), None)], CF)
    assert days.first_filed(rows, date(2019, 12, 31), "full year") == date(2020, 2, 20)


def test_twelve_months_put_together_go_by_the_part_that_ends_on_the_day():
    rows = days.rows_of([(facts(fact("2019-01-01", "2019-09-30", "2019-11-05"), fact("2019-07-01", "2019-09-30", "2019-11-05"),
                                fact("2018-10-01", "2019-09-30", "2019-12-01", "10-K")), None)], CF)
    assert days.first_filed(rows, date(2019, 9, 30), "twelve months") == date(2019, 11, 5)        # the nine months, not the three and not a year
    assert days.first_filed(rows, date(2019, 9, 30), "full year") == date(2019, 12, 1)
    assert days.first_filed(rows, date(2019, 6, 30), "twelve months") is None                     # no fact for that day: it cannot be held


def test_only_the_forms_the_lab_reads_and_no_report_filed_before_its_period_ended():
    rows = days.rows_of([(facts(fact("2019-01-01", "2019-12-31", "2020-01-15", "8-K"), fact("2019-01-01", "2019-12-31", "2019-06-01", "10-K"),
                                fact("2019-01-01", "2019-12-31", "2020-03-02", "10-K/A")), None)], CF)
    assert days.first_filed(rows, date(2019, 12, 31), "full year") == date(2020, 3, 2)


def test_an_earlier_companys_facts_are_read_up_to_its_last_day():
    earlier = facts(fact("2019-01-01", "2019-12-31", "2020-02-10", "10-K"), fact("2019-01-01", "2019-12-31", "2020-06-01", "10-K", accn="late"))
    later = facts(fact("2019-01-01", "2019-12-31", "2020-05-05", "10-K", accn="new"))
    rows = days.rows_of([(later, None), (earlier, date(2020, 3, 1))], CF)
    assert sorted(row["filed"] for row in rows) == ["2020-02-10", "2020-05-05"]


def test_what_is_said_of_a_figure():
    assert days.verdict(date(2020, 2, 20), date(2020, 2, 20), date(2020, 2, 28)) == "on the filing day"
    assert days.verdict(date(2020, 2, 21), date(2020, 2, 20), date(2020, 2, 28)) == "1 to 10 days after"
    assert days.verdict(date(2020, 3, 1), date(2020, 2, 20), date(2020, 3, 31)) == "1 to 10 days after"                # exactly ten
    assert days.verdict(date(2020, 3, 2), date(2020, 2, 20), date(2020, 3, 31)) == "more than ten days after"
    assert days.verdict(date(2020, 2, 19), date(2020, 2, 20), date(2020, 2, 28)) == "dated before its report was filed"
    assert days.verdict(date(2020, 2, 19), date(2020, 2, 20), date(2020, 2, 19)) == "used before its report was filed"  # a scoring day before the filing
    assert days.verdict(date(2020, 2, 20), None, date(2020, 2, 28)) == "no such fact on disk"


def values_frame():
    """Three member months of AAA on one cash flow figure, one of BBB on a research figure with no market value."""
    rows = []
    for month, as_of in (("2020-03", date(2020, 2, 28)), ("2020-04", date(2020, 3, 31)), ("2020-05", date(2020, 4, 30))):
        rows.append({"month": month, "as_of": as_of, "key": "AAA", "filings": "0000000001", "cf_state": "value", "cf_tag": CF, "cf_period_end": date(2019, 12, 31),
                     "cf_public": date(2020, 2, 19), "cf_kind": "full year", "rd_state": "none", "rd_tag": None, "rd_period_end": None, "rd_public": None,
                     "rd_kind": None, "WS18-RDM": float("nan"), "WS18-OCFP": 0.05, "WS18-ALL": 0.1})
    rows.append({"month": "2020-03", "as_of": date(2020, 2, 28), "key": "BBB", "filings": "0000000002", "cf_state": "none", "cf_tag": None, "cf_period_end": None,
                 "cf_public": None, "cf_kind": None, "rd_state": "value", "rd_tag": "ResearchAndDevelopmentExpense", "rd_period_end": date(2019, 12, 31),
                 "rd_public": date(2020, 2, 20), "rd_kind": "full year", "WS18-RDM": float("nan"), "WS18-OCFP": float("nan"), "WS18-ALL": float("nan")})
    return pd.DataFrame(rows)


def test_only_a_figure_behind_a_value_is_looked_at_and_its_values_are_counted():
    found = days.figures_behind(values_frame())
    assert len(found) == 1                                                             # BBB's figure is behind no value
    one = found[0]
    assert (one["item"], one["filings"], one["tag"], one["period_end"], one["kind"], one["public"]) == ("operating_cash_flow", "0000000001", CF, date(2019, 12, 31), "full year", date(2020, 2, 19))
    assert (one["first_used"], one["values"], one["values_of_the_combination"], one["keys"]) == (date(2020, 2, 28), 3, 3, ["AAA"])


def test_the_whole_check_names_a_figure_dated_before_its_filing():
    def read(cik):
        return facts(fact("2019-01-01", "2019-12-31", "2020-02-20", "10-K")) if cik == "0000000001" else None

    got = days.checked(values_frame(), read)
    assert got["figures"] == 1 and got["by_what_is_said"] == {"dated before its report was filed": 1}
    named = got["named"][0]
    assert (named["said"], named["filed"], named["public"], named["days_after"], named["values"]) == ("dated before its report was filed", "2020-02-20", "2020-02-19", -1, 3)
    assert got["values_touched"]["dated before its report was filed"] == {"WS18-OCFP": 3, "WS18-ALL": 3}
