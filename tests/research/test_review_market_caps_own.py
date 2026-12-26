"""
The red team's own market cap (research/reviews/market_caps/own_caps.py): each test is one sentence of the lab's
written rule (research/lab/README.md, "Market cap, version 1") as a second reader took it. Nothing of the lab is
imported here, and no file of data is read.
"""
from __future__ import annotations

from datetime import date

import pytest

from research.reviews.market_caps import own_caps as O


def count(filed, end, value, source="cover", accn="a"):
    return O.Count(filed=date.fromisoformat(filed), end=date.fromisoformat(end), value=float(value), source=source, accn=accn)


def d(text):
    return date.fromisoformat(text)


# --- the price file of a key -------------------------------------------------------------------------------------

@pytest.mark.parametrize("key, stem", [("AAPL", "AAPL"), ("BRK-B", "BRK-B"), ("UA/UAA", "UA_UAA"),
                                       ("VSCO (NOW VSXY)", "VSCO_NOW_VSXY_"), ("COR@2021-12-28", "COR@2021-12-28")])
def test_a_keys_file_name(key, stem):
    assert O.file_stem(key) == stem


def test_the_close_is_the_newest_traded_bar_on_or_before_the_day():
    bars = [(d("2020-01-02"), 10.0, 5.0), (d("2020-01-03"), 11.0, 7.0), (d("2020-01-06"), 12.0, 9.0)]
    assert O.close_on(bars, d("2020-01-05")) == (d("2020-01-03"), 11.0)
    assert O.close_on(bars, d("2020-01-06")) == (d("2020-01-06"), 12.0)
    assert O.close_on(bars, d("2020-01-01")) is None


def test_a_bar_with_no_volume_is_not_a_traded_bar():
    bars = O.traded([("2020-01-02", 10.0, 5.0), ("2020-01-03", 11.0, 0.0), ("2020-01-06", 12.0, None)])
    assert bars == [(d("2020-01-02"), 10.0, 5.0)]


def test_a_price_is_stale_after_14_days_and_not_on_the_14th():
    assert not O.stale(d("2020-01-01"), d("2020-01-15"))
    assert O.stale(d("2020-01-01"), d("2020-01-16"))


def test_pieces_an_earlier_file_gives_the_bars_up_to_its_last_day_and_the_first_file_the_rest():
    earlier = [(d("2020-01-02"), 1.0, 1.0), (d("2020-01-03"), 2.0, 1.0), (d("2020-01-06"), 3.0, 1.0)]
    first = [(d("2020-01-03"), 20.0, 1.0), (d("2020-01-06"), 30.0, 1.0), (d("2020-01-07"), 40.0, 1.0)]
    rows = [{"piece": "earlier", "not_before": None, "not_after": d("2020-01-03")},
            {"piece": "first", "not_before": d("2020-01-06"), "not_after": None}]
    assert O.own_bars(first, earlier, rows, None) == [earlier[0], earlier[1], first[1], first[2]]


def test_pieces_with_no_days_the_first_file_wins_where_it_has_bars():
    earlier = [(d("2020-01-02"), 1.0, 1.0), (d("2020-01-03"), 2.0, 1.0), (d("2020-01-06"), 3.0, 1.0)]
    first = [(d("2020-01-03"), 20.0, 1.0), (d("2020-01-06"), 30.0, 1.0)]
    rows = [{"piece": "earlier", "not_before": None, "not_after": None}]
    assert O.own_bars(first, earlier, rows, None) == [earlier[0], first[0], first[1]]


def test_a_series_ruled_to_end_has_no_bar_after_its_last_day():
    first = [(d("2020-01-02"), 1.0, 1.0), (d("2020-01-03"), 2.0, 1.0), (d("2020-01-06"), 3.0, 1.0)]
    assert O.own_bars(first, [], [], d("2020-01-03")) == first[:2]


# --- splits, from the price files ----------------------------------------------------------------------------------

def test_a_split_is_read_from_the_step_in_raw_over_split_adjusted():
    days = [d("2020-08-2%d" % i) for i in range(1, 9)] + [d("2020-08-31"), d("2020-09-01"), d("2020-09-02")]
    raw = [400.0] * 8 + [100.0, 101.0, 102.0]
    split = [100.0] * 8 + [100.0, 101.0, 102.0]
    assert O.splits_in(list(zip(days, raw)), list(zip(days, split))) == [(d("2020-08-31"), 4.0)]


def test_a_reverse_split_and_rounding_noise():
    days = [d("2021-03-%02d" % i) for i in range(1, 21)]
    raw = [1.03, 1.01, 0.99, 1.02, 1.0, 1.04, 0.98, 1.01, 1.02, 1.0] + [10.1, 10.3, 9.9, 10.0, 10.2, 10.4, 10.1, 9.8, 10.0, 10.2]
    split = [round(p * 10, 2) for p in raw[:10]] + raw[10:]
    assert O.splits_in(list(zip(days, raw)), list(zip(days, split))) == [(d("2021-03-11"), 0.1)]


def test_no_step_no_split():
    days = [d("2021-03-%02d" % i) for i in range(1, 11)]
    raw = [float(20 + i) for i in range(10)]
    assert O.splits_in(list(zip(days, raw)), list(zip(days, raw))) == []


def test_the_fixes_what_scales_a_count():
    listed = [(d("2016-05-02"), 0.25), (d("2016-10-06"), 0.125), (d("2018-01-10"), 2.0)]
    fixes = [{"day": d("2016-05-02"), "count_scaling": "none"}, {"day": d("2016-10-06"), "count_scaling": "1/3"},
             {"day": d("2017-05-30"), "count_scaling": "2"}]
    assert O.share_splits(listed, fixes) == [(d("2016-10-06"), pytest.approx(1 / 3)), (d("2017-05-30"), 2.0), (d("2018-01-10"), 2.0)]


def test_a_fix_names_its_day_within_three_days_of_the_step_found():
    assert O.share_splits([(d("2016-05-03"), 0.25)], [{"day": d("2016-05-02"), "count_scaling": "none"}]) == []


def test_scaling_takes_the_splits_after_the_counts_day_up_to_the_day():
    splits = [(d("2020-08-31"), 4.0), (d("2022-06-01"), 2.0)]
    assert O.factor(splits, after=d("2020-08-30"), to=d("2020-08-31")) == 4.0
    assert O.factor(splits, after=d("2020-08-31"), to=d("2022-05-31")) == 1.0
    assert O.factor(splits, after=d("2020-01-01"), to=d("2022-06-01")) == 8.0


# --- the ordinary count --------------------------------------------------------------------------------------------

def test_the_newer_of_the_two_counts_by_the_day_each_describes():
    cover = [count("2020-02-01", "2020-01-25", 100)]
    sheet = [count("2020-02-01", "2019-12-31", 90, "sheet")]
    got = O.ordinary(cover, sheet, [], d("2020-03-31"))
    assert (got.count.value, got.count.source, got.how) == (100.0, "cover", "newest")
    got = O.ordinary([], sheet, [], d("2020-03-31"))
    assert (got.count.value, got.count.source) == (90.0, "sheet")


def test_nothing_filed_after_the_day_is_used():
    cover = [count("2020-02-01", "2020-01-25", 100), count("2020-05-01", "2020-04-25", 120)]
    assert O.ordinary(cover, [], [], d("2020-04-30")).count.value == 100.0
    assert O.ordinary(cover, [], [], d("2020-05-01")).count.value == 120.0
    assert O.ordinary(cover, [], [], d("2020-01-31")).why == O.NONE_FILED


def test_a_count_of_zero_is_no_count():
    cover = [count("2020-02-01", "2020-01-25", 100), count("2020-05-01", "2020-04-25", 0)]
    assert O.ordinary(cover, [], [], d("2020-05-31")).count.value == 100.0


def test_no_more_than_200_days_old_measured_from_the_day_the_count_describes():
    cover = [count("2020-02-01", "2020-01-01", 100)]
    assert O.ordinary(cover, [], [], d("2020-07-19")).count.value == 100.0          # 200 days
    assert O.ordinary(cover, [], [], d("2020-07-20")).why == O.TOO_OLD              # 201 days


M = 1_000_000          # the counts of rule C's tests are in millions: under 100,000 shares is a shell company's


def test_rule_c_a_count_over_twice_the_last_accepted_is_pending_and_the_last_accepted_is_used():
    cover = [count("2020-02-01", "2020-01-25", 100 * M), count("2020-05-01", "2020-04-25", 201 * M)]
    got = O.ordinary(cover, [], [], d("2020-05-31"))
    assert (got.count.value, got.how) == (100.0 * M, "last accepted, newest pending")
    cover[1] = count("2020-05-01", "2020-04-25", 200 * M)                           # exactly twice is not "more than"
    assert O.ordinary(cover, [], [], d("2020-05-31")).count.value == 200.0 * M
    cover[1] = count("2020-05-01", "2020-04-25", 49 * M)                            # less than half
    assert O.ordinary(cover, [], [], d("2020-05-31")).how == "last accepted, newest pending"


def test_rule_c_pending_and_the_last_accepted_over_200_days_old_is_no_count():
    cover = [count("2020-02-01", "2020-01-25", 100 * M), count("2020-05-01", "2020-04-25", 500 * M)]
    assert O.ordinary(cover, [], [], d("2020-08-31")).why == O.PENDING_TOO_OLD


def test_rule_c_a_known_split_explains_it_on_the_day_it_is_filed():
    cover = [count("2020-02-01", "2020-01-25", 100 * M), count("2020-05-01", "2020-04-25", 400 * M)]
    assert O.ordinary(cover, [], [], d("2020-05-31")).how == "last accepted, newest pending"
    got = O.ordinary(cover, [], [(d("2020-03-10"), 4.0)], d("2020-05-31"))
    assert (got.count.value, got.how) == (400.0 * M, "newest")


def test_rule_c_the_other_source_agrees_on_that_day():
    cover = [count("2020-02-01", "2020-01-25", 100 * M), count("2020-05-01", "2020-04-25", 500 * M)]
    sheet = [count("2020-05-01", "2020-03-31", 480 * M, "sheet")]
    assert O.ordinary(cover, sheet, [], d("2020-05-31")).count.value == 500.0 * M
    sheet = [count("2020-02-01", "2019-12-31", 480 * M, "sheet")]                   # older than the last accepted: says nothing
    assert O.ordinary(cover, sheet, [], d("2020-05-31")).count.value == 100.0 * M


def test_rule_c_after_a_shell_company_any_count_is_accepted():
    cover = [count("2020-02-01", "2020-01-25", 99_999), count("2020-05-01", "2020-04-25", 5_000_000)]
    assert O.ordinary(cover, [], [], d("2020-05-31")).count.value == 5_000_000.0
    cover[0] = count("2020-02-01", "2020-01-25", 100_000)
    assert O.ordinary(cover, [], [], d("2020-05-31")).count.value == 100_000.0


def test_rule_c_the_next_filing_repeats_it():
    cover = [count("2020-02-01", "2020-01-25", 100 * M), count("2020-05-01", "2020-04-25", 500 * M), count("2020-08-01", "2020-07-25", 510 * M)]
    assert O.ordinary(cover, [], [], d("2020-07-31")).count.value == 100.0 * M
    got = O.ordinary(cover, [], [], d("2020-08-31"))
    assert (got.count.value, got.how) == (510.0 * M, "newest")


def test_rule_c_unless_the_other_source_contradicts_the_repeat():
    cover = [count("2020-02-01", "2020-01-25", 100 * M), count("2020-05-01", "2020-04-25", 500 * M), count("2020-08-01", "2020-07-25", 510 * M)]
    sheet = [count("2020-08-01", "2020-06-30", 101 * M, "sheet")]
    got = O.ordinary(cover, sheet, [], d("2020-08-10"))
    assert (got.count.value, got.how) == (100.0 * M, "last accepted, newest pending")


def test_rule_c_a_pending_count_is_dropped_when_the_next_filing_is_back_at_the_accepted_level():
    cover = [count("2020-02-01", "2020-01-25", 100 * M), count("2020-05-01", "2020-04-25", 500_000 * M), count("2020-08-01", "2020-07-25", 102 * M)]
    got = O.ordinary(cover, [], [], d("2020-08-31"))
    assert (got.count.value, got.how) == (102.0 * M, "newest")


def test_a_count_dated_after_the_day_it_was_filed_is_not_read():
    cover = [count("2020-02-01", "2020-01-25", 100), count("2020-05-01", "2021-04-25", 120)]
    assert O.ordinary(cover, [], [], d("2020-05-31")).count.value == 100.0


# --- more than one class -------------------------------------------------------------------------------------------

def test_the_quarters_average_up_to_280_days_old_and_only_a_quarter():
    rows = [O.Average(filed=d("2020-05-01"), start=d("2020-01-01"), end=d("2020-03-31"), value=50.0, accn="q1"),
            O.Average(filed=d("2021-02-20"), start=d("2020-01-01"), end=d("2020-12-31"), value=70.0, accn="fy")]
    assert O.average(rows, [], d("2021-01-05")).count.value == 50.0                  # 280 days
    assert O.average(rows, [], d("2021-03-31")).why == O.AVERAGE_NONE_IN_AGE         # the year is not a quarter
    assert O.average(rows, [], d("2020-04-30")).why == O.AVERAGE_NONE_IN_AGE         # not filed yet


def test_a_list_of_dated_totals_berkshire_and_visa():
    rows = [O.Count(filed=d("2020-05-01"), end=d("2020-04-20"), value=7.0, source="berkshire", accn="x"),
            O.Count(filed=d("2020-08-01"), end=d("2020-07-20"), value=9.0, source="berkshire", accn="y")]
    assert O.dated_total(rows, d("2020-07-31")).count.value == 7.0
    assert O.dated_total(rows, d("2020-08-01")).count.value == 9.0
    assert O.dated_total(rows, d("2021-02-06")).why == O.TOO_OLD


# --- the market cap ------------------------------------------------------------------------------------------------

def test_market_cap_is_the_count_scaled_for_splits_since_it_was_made_times_the_close():
    got = O.market_cap(O.Chosen(count=count("2020-02-01", "2020-01-25", 1_000_000_000), how="newest"), [(d("2020-02-10"), 2.0)],
                       close=10.0, price_day=d("2020-02-28"), day=d("2020-02-28"))
    assert (got.shares, got.unchecked, got.market_cap, got.why) == (2_000_000_000.0, 20_000_000_000.0, 20_000_000_000.0, None)


def test_the_plausibility_check_keeps_the_unchecked_figure():
    low = O.market_cap(O.Chosen(count=count("2020-02-01", "2020-01-25", 1_000_000), how="newest"), [], 10.0, d("2020-02-28"), d("2020-02-28"))
    assert (low.market_cap, low.unchecked, low.why) == (None, 10_000_000.0, O.OUTSIDE)
    edge = O.market_cap(O.Chosen(count=count("2020-02-01", "2020-01-25", 20_000_000), how="newest"), [], 10.0, d("2020-02-28"), d("2020-02-28"))
    assert edge.market_cap == 200_000_000.0                                           # "under" 0.2 billion: the line itself stays


def test_no_close_or_a_stale_one_is_no_market_cap():
    chosen = O.Chosen(count=count("2020-02-01", "2020-01-25", 1_000_000_000), how="newest")
    assert O.market_cap(chosen, [], None, None, d("2020-02-28")).why == O.NO_CLOSE
    assert O.market_cap(chosen, [], 10.0, d("2020-02-01"), d("2020-02-28")).why == O.STALE


# --- the rule of the comparison ------------------------------------------------------------------------------------

@pytest.mark.parametrize("mine, labs, kind", [
    (None, None, "agree: both none"), (1e9, 1e9 * (1 + 5e-7), "agree"), (1e9, None, "this side has one, the lab none"),
    (None, 1e9, "the lab has one, this side none"), (1.01e9, 1e9, "within 2%"), (1.5e9, 1e9, "2% to 2 times"),
    (2.5e9, 1e9, "over 2 times"), (0.3e9, 1e9, "over 2 times"), (1e9, 1.03e9, "2% to 2 times")])
def test_the_rule_of_the_comparison(mine, labs, kind):
    assert O.compare(mine, labs) == kind
