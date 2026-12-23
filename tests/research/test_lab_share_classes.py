"""
The share count of a name with more than one class of share (the owner, 5 Dec
2026; registry phase_1_decisions, share_classes).

SEC's company-facts files hold no cover-page count for most such companies,
so the share-count rule gives them none. His ruling, for this group only:
  - the 73 names whose classes add up to their average: the QUARTER'S AVERAGE
    count, marked;
  - Berkshire Hathaway: its average is in class A shares, so it is multiplied
    by 1,500 for the class B price (the ratio cited in the rulings table);
  - Visa: the company's own as-converted total, read from each report;
  - the other 16 with more than one class: no market cap.
The general fallback to the average stays rejected. Every count from this
ruling carries its source.
"""
from __future__ import annotations

from datetime import date

import pytest

from research.lab import share_classes


def _average(start, end, value, filed, form="10-Q"):
    return {"start": start, "end": end, "val": value, "filed": filed, "form": form}


def _facts(rows):
    return {"facts": {"us-gaap": {"WeightedAverageNumberOfSharesOutstandingBasic": {"units": {"shares": rows}}}}}


QUARTERS = _facts([_average("2023-04-01", "2023-06-30", 635_000_000, "2023-08-03"),
                   _average("2023-01-01", "2023-06-30", 634_000_000, "2023-08-03"),          # the half year: not a quarter's
                   _average("2023-07-01", "2023-09-30", 638_000_000, "2023-11-02"),
                   _average("2023-01-01", "2023-12-31", 637_000_000, "2024-02-16", "10-K")])  # the year: not a quarter's
RULINGS = {"ABNB": "average", "BRK-B": "berkshire", "V": "visa", "TSN": "none"}


def _rulings_file(tmp_path):
    path = tmp_path / "share_class_rulings.csv"
    path.write_text("key,cik,ruling,name_months_without_a_count,report_read,classes_on_its_cover,evidence\n"
                    "ABNB,0001559720,add the classes up,39,r,c,e\n"
                    '"BRK-B",0001067983,"by hand: shares in class B terms = class A x 1,500 + class B",132,r,c,e\n'
                    "V,0001403161,by hand: class A as converted = class A + each other common class x that report's own conversion rate,132,r,c,e\n"
                    "TSN,0000100493,no market cap,132,r,c,e\n"
                    "SCHW,0000316709,not a class matter: not settled,40,r,c,e\n", encoding="utf-8")
    return path


def test_the_rulings_table_is_read_into_the_four_kinds_and_other_rows_are_left_out(tmp_path):
    assert share_classes.read_rulings(_rulings_file(tmp_path)) == RULINGS


def test_a_ruling_the_reader_does_not_know_is_an_error(tmp_path):
    path = tmp_path / "rulings.csv"
    path.write_text("key,cik,ruling,name_months_without_a_count,report_read,classes_on_its_cover,evidence\n"
                    "XYZ,1,by hand: something new,1,r,c,e\n", encoding="utf-8")

    with pytest.raises(ValueError):
        share_classes.read_rulings(path)


def test_a_quarters_average_is_one_over_75_to_100_days_and_no_other_period():
    got = share_classes.quarters_average(QUARTERS)

    assert [(a["on"], a["filed"], a["value"]) for a in got] == [(date(2023, 6, 30), date(2023, 8, 3), 635_000_000.0),
                                                              (date(2023, 9, 30), date(2023, 11, 2), 638_000_000.0)]


def test_a_quarters_average_of_zero_is_no_average():
    facts = _facts([_average("2023-04-01", "2023-06-30", 635_000_000, "2023-08-03"), _average("2023-07-01", "2023-09-30", 0, "2023-11-02")])

    assert [a["on"] for a in share_classes.quarters_average(facts)] == [date(2023, 6, 30)]


def test_a_name_of_the_group_gets_the_newest_quarters_average_public_on_the_day_marked():
    got = share_classes.count_on("ABNB", date(2023, 10, 31), rulings=RULINGS, companyfacts=QUARTERS, from_reports={}, splits=[])

    assert got == {"value": 635_000_000.0, "on": date(2023, 6, 30), "filed": date(2023, 8, 3), "age_days": 123,
                   "source": share_classes.AVERAGE, "split_since_the_count": 1.0}


def test_an_average_is_used_up_to_280_days_old_to_cover_the_gap_after_an_annual_report():
    # The owner, 5 Dec 2026, about 7:25pm NZ: an annual report gives no fourth-quarter average.
    assert share_classes.AVERAGE_MAX_AGE_DAYS == 280
    assert share_classes.count_on("ABNB", date(2024, 4, 18), rulings=RULINGS, companyfacts=QUARTERS, from_reports={}, splits=[])["age_days"] == 201
    assert share_classes.count_on("ABNB", date(2024, 7, 6), rulings=RULINGS, companyfacts=QUARTERS, from_reports={}, splits=[])["age_days"] == 280
    assert share_classes.count_on("ABNB", date(2024, 7, 7), rulings=RULINGS, companyfacts=QUARTERS, from_reports={}, splits=[]) is None


def test_an_average_is_scaled_for_a_split_since_its_period():
    got = share_classes.count_on("ABNB", date(2023, 10, 31), rulings=RULINGS, companyfacts=QUARTERS, from_reports={},
                                 splits=[(date(2023, 10, 2), 2.0)])

    assert got["value"] == 1_270_000_000.0 and got["split_since_the_count"] == 2.0


def test_berkshire_gets_the_count_read_from_its_newest_report_public_on_the_day_at_most_200_days_old(tmp_path):
    # The owner, 5 Dec 2026, about 7:25pm NZ: read from each report, as Visa's is. Its average covered 4 of 132 months.
    path = tmp_path / "berkshire_class_b_terms.csv"
    path.write_text("key,cik,describes,filed,class_a,class_b,class_b_terms,report,evidence\n"
                    "BRK-B,0001067983,2026-10-28,2026-11-09,480476,1403805594,2124519594,r,e\n", encoding="utf-8")
    counts = share_classes.read_class_b_terms(path)
    assert counts == [{"on": date(2026, 10, 28), "filed": date(2026, 11, 9), "value": 2_124_519_594.0}]
    given = dict(rulings=RULINGS, companyfacts=None, from_reports={"berkshire": counts}, splits=[])

    got = share_classes.count_on("BRK-B", date(2026, 11, 30), **given)

    assert got == {"value": 2_124_519_594.0, "on": date(2026, 10, 28), "filed": date(2026, 11, 9), "age_days": 33,
                   "source": share_classes.BERKSHIRE, "split_since_the_count": 1.0}
    assert share_classes.count_on("BRK-B", date(2026, 11, 8), **given) is None                 # not filed yet
    assert share_classes.count_on("BRK-B", date(2027, 5, 16), **given)["age_days"] == 200
    assert share_classes.count_on("BRK-B", date(2027, 5, 17), **given) is None                 # 201 days: only the average has 280


def test_berkshires_cover_counts_are_put_in_class_b_shares_at_1500_for_one_class_a():
    # Its report filed 9 November 2026: 480,476 class A and 1,403,805,594 class B on the cover.
    cover = [{"class": "CommonClassAMember", "shares": 480_476.0, "on": date(2026, 10, 27)},
             {"class": "CommonClassBMember", "shares": 1_403_805_594.0, "on": date(2026, 10, 27)}]

    assert share_classes.class_b_terms(cover) == {"on": date(2026, 10, 27), "class_a": 480_476.0, "class_b": 1_403_805_594.0,
                                                  "value": 2_124_519_594.0}


def test_a_cover_without_exactly_one_count_of_each_of_the_two_classes_gives_nothing():
    a = {"class": "CommonClassAMember", "shares": 480_476.0, "on": date(2026, 10, 27)}
    b = {"class": "CommonClassBMember", "shares": 1_403_805_594.0, "on": date(2026, 10, 27)}

    assert share_classes.class_b_terms([a]) is None
    assert share_classes.class_b_terms([a, b, {**b, "shares": 5.0}]) is None
    assert share_classes.class_b_terms([a, b, {"class": None, "shares": 7.0, "on": date(2026, 10, 27)}]) is None
    assert share_classes.class_b_terms([a, {**b, "on": date(2026, 9, 30)}]) is None
    assert share_classes.class_b_terms([a, b]) is not None


def test_visa_gets_its_own_as_converted_total_of_the_newest_report_public_on_the_day(tmp_path):
    path = tmp_path / "visa_as_converted.csv"
    path.write_text("key,cik,describes,filed,as_converted_total,report,evidence\n"
                    "V,0001403161,2026-03-31,2026-04-29,1890000000,r,e\nV,0001403161,2026-06-30,2026-07-29,1880000000,r,e\n", encoding="utf-8")
    totals = share_classes.read_as_converted(path)
    assert totals == [{"on": date(2026, 3, 31), "filed": date(2026, 4, 29), "value": 1_890_000_000.0},
                      {"on": date(2026, 6, 30), "filed": date(2026, 7, 29), "value": 1_880_000_000.0}]

    before = share_classes.count_on("V", date(2026, 7, 28), rulings=RULINGS, companyfacts=None, from_reports={"visa": totals}, splits=[])
    after = share_classes.count_on("V", date(2026, 7, 31), rulings=RULINGS, companyfacts=None, from_reports={"visa": totals}, splits=[])

    assert (before["value"], before["on"]) == (1_890_000_000.0, date(2026, 3, 31))
    assert after == {"value": 1_880_000_000.0, "on": date(2026, 6, 30), "filed": date(2026, 7, 29), "age_days": 31,
                     "source": share_classes.VISA, "split_since_the_count": 1.0}


def test_a_name_ruled_no_market_cap_and_a_name_with_no_ruling_get_no_count():
    assert share_classes.count_on("ABNB", date(2023, 10, 31), rulings=RULINGS, companyfacts=QUARTERS, from_reports={}, splits=[]) is not None
    assert share_classes.count_on("TSN", date(2023, 10, 31), rulings=RULINGS, companyfacts=QUARTERS, from_reports={}, splits=[]) is None
    assert share_classes.count_on("AAPL", date(2023, 10, 31), rulings=RULINGS, companyfacts=QUARTERS, from_reports={}, splits=[]) is None
    assert share_classes.count_on("ABNB", date(2023, 10, 31), rulings=RULINGS, companyfacts=None, from_reports={}, splits=[]) is None
