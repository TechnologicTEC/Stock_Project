"""
The shared month-end calendar and the three time splits (plan task 2.2).

One calendar for both indexes (registry, phase_1_conventions). A month is named
by its entry day: "2016-01" is the observation entered at the close of the first
trading day of January 2016, on information as of the trading day before.

The splits are PROGRAM.md Section 6.3 as the owner confirmed them on 4 Dec 2026:
discovery 2016-01 to 2021-10, validation 2021-11 to 2024-05, lockbox from
2024-06, growing until the Phase 3 freeze.

The boundary rule (same day): a month counts in a split only if its whole
holding period ends before the next split starts. Here that is read as: the
holding period's last close is no later than the next split's first entry
close, so no part of the return is earned inside the next split's own returns.

The calendar used here is every weekday, with no holidays, so the counts can be
checked by hand. The hand counts are in the tests.
"""
from __future__ import annotations

from datetime import date

import pandas as pd
import pytest

from research.lab import calendar

DAYS = list(pd.bdate_range("2015-12-01", "2026-12-03").date)


def _month(label):
    return next(m for m in calendar.month_grid(DAYS) if m.label == label)


def test_a_month_is_its_entry_day_and_the_trading_day_before():
    grid = calendar.month_grid(DAYS)

    first = grid[0]
    assert (first.label, first.as_of, first.entry) == ("2016-01", date(2015, 12, 31), date(2016, 1, 1))
    assert [m.label for m in grid[:3]] == ["2016-01", "2016-02", "2016-03"]
    assert grid[-1].label == "2026-12"                       # 1 Dec 2026 is a weekday inside DAYS
    assert all(a.entry < b.entry for a, b in zip(grid, grid[1:]))


def test_the_grid_does_not_start_before_january_2016():
    assert "2015-12" not in [m.label for m in calendar.month_grid(DAYS)]
    assert calendar.split_of_month("2015-12") is None


@pytest.mark.parametrize("label, split", [
    ("2016-01", "discovery"), ("2021-10", "discovery"),
    ("2021-11", "validation"), ("2024-05", "validation"),
    ("2024-06", "lockbox"), ("2026-11", "lockbox"), ("2031-01", "lockbox"),
])
def test_each_month_is_in_the_split_section_6_3_gives_it(label, split):
    assert calendar.split_of_month(label) == split


def test_the_lockbox_grows_until_the_freeze_and_later_months_are_live_forward():
    assert calendar.split_of_month("2027-02", freeze="2027-03") == "lockbox"
    assert calendar.split_of_month("2027-03", freeze="2027-03") == "live"
    assert calendar.split_of_month("2021-10", freeze="2027-03") == "discovery"


def test_the_months_to_november_2026_are_70_31_and_30():
    labels = [m.label for m in calendar.month_grid(DAYS) if m.label <= "2026-11"]

    counts = {}
    for label in labels:
        counts[calendar.split_of_month(label)] = counts.get(calendar.split_of_month(label), 0) + 1
    assert counts == {"discovery": 70, "validation": 31, "lockbox": 30}


def test_a_holding_period_that_ends_exactly_where_the_next_split_begins_still_counts():
    # October 2021 has 21 weekdays: entered at the close of Fri 1 Oct, 21 trading
    # days later is the close of Mon 1 Nov, which is validation's first entry
    # close. No part of the return is earned inside a validation return.
    got = calendar.place(_month("2021-10"), 21, DAYS)

    assert got == {"split": "discovery", "exit": date(2021, 11, 1), "dropped": None}


def test_a_holding_period_that_runs_into_the_next_split_is_dropped_not_moved():
    # Entered Fri 1 Oct 2021, 63 weekdays later is late December 2021.
    got = calendar.place(_month("2021-10"), 63, DAYS)

    assert got["split"] is None
    assert got["dropped"] == "crosses into validation"
    assert got["exit"] > date(2021, 11, 1)


def test_a_holding_period_that_has_not_finished_is_not_counted_yet():
    got = calendar.place(_month("2026-11"), 63, DAYS)       # the calendar stops on 3 Dec 2026

    assert got == {"split": None, "exit": None, "dropped": "not finished"}


def test_the_freeze_is_a_boundary_too():
    # January 2027 is in the lockbox when the freeze is February 2027. It has 21
    # weekdays, so a 21-day return entered Fri 1 Jan ends on Mon 1 Feb, the first
    # live entry close, and counts. A 63-day return runs past the freeze.
    days = list(pd.bdate_range("2015-12-01", "2027-12-31").date)
    month = next(m for m in calendar.month_grid(days) if m.label == "2027-01")

    assert calendar.place(month, 21, days, freeze="2027-02")["split"] == "lockbox"
    assert calendar.place(month, 63, days, freeze="2027-02")["dropped"] == "crosses into live"


def test_a_short_month_just_before_a_boundary_is_dropped_even_at_21_days():
    # What the rule costs. February 2027 has 20 weekdays: entered Mon 1 Feb, 21
    # trading days later is Tue 2 Mar, one day past March's first entry close.
    # If March 2027 were a boundary, February would be dropped at 21 days.
    days = list(pd.bdate_range("2015-12-01", "2027-12-31").date)
    month = next(m for m in calendar.month_grid(days) if m.label == "2027-02")

    got = calendar.place(month, 21, days, freeze="2027-03")

    assert got == {"split": None, "exit": date(2027, 3, 2), "dropped": "crosses into live"}


# --- where the calendar ends (the owner, 4 Dec 2026) -------------------------------------------
# "The calendar ends at the last complete month covered by the price files, worked out
# from the data, not a fixed date." The market's own days ran to 2 Dec 2026 and the price
# files to 30 Nov, and 1,161 holds ending on 1 or 2 December were called finished.

MARKET = list(pd.bdate_range("2026-09-01", "2026-12-02").date)       # weekdays; the last is Wed 2 Dec


def test_price_files_that_run_to_a_months_last_trading_day_end_the_calendar_there():
    got = calendar.covered(MARKET, last_price_day=date(2026, 11, 30))

    assert got[-1] == date(2026, 11, 30)
    assert got == [day for day in MARKET if day <= date(2026, 11, 30)]


def test_price_files_that_stop_inside_a_month_end_the_calendar_at_the_month_before():
    got = calendar.covered(MARKET, last_price_day=date(2026, 11, 27))

    assert got[-1] == date(2026, 10, 30)          # 31 October 2026 is a Saturday


def test_price_files_that_run_into_a_new_month_do_not_make_that_month_count():
    got = calendar.covered(MARKET, last_price_day=date(2026, 12, 1))

    assert got[-1] == date(2026, 11, 30)


def test_a_month_is_complete_only_when_the_market_shows_a_later_trading_day():
    # With no market day after 30 November, nothing shows that 30 November was the month's last
    # trading day, so November does not count yet.
    market = [day for day in MARKET if day <= date(2026, 11, 30)]

    got = calendar.covered(market, last_price_day=date(2026, 11, 30))

    assert got[-1] == date(2026, 10, 30)


def test_price_files_that_cover_no_complete_month_are_an_error():
    with pytest.raises(ValueError, match="no complete month"):
        calendar.covered(MARKET, last_price_day=date(2026, 9, 15))


def test_months_per_split_and_holding_period_match_the_hand_count():
    table = calendar.split_table(DAYS, horizons=(21, 63, 126, 252))

    # Discovery, 70 months entered Jan 2016 to Oct 2021; validation starts at the
    # close of Mon 1 Nov 2021.
    #   21 days: every month ends by 1 Nov 2021 (October's ends on it)           70
    #   63 days: entered Mon 2 Aug 2021 ends Thu 28 Oct; Sep and Oct cross       68
    #  126 days: entered Mon 3 May 2021 ends Tue 26 Oct; Jun to Oct cross        65
    #  252 days: entered Mon 2 Nov 2020 ends Wed 20 Oct 2021; the next 11 cross  59
    assert table["discovery"] == {21: 70, 63: 68, 126: 65, 252: 59}
    # Validation, 31 months entered Nov 2021 to May 2024; the lockbox starts at
    # the close of Mon 3 Jun 2024.
    #   21 days: entered Wed 1 May 2024 ends Thu 30 May                          31
    #   63 days: entered Fri 1 Mar 2024 ends Wed 29 May; Apr and May cross       29
    assert table["validation"][21] == 31
    assert table["validation"][63] == 29
    # Lockbox, entered Jun 2024 on, no freeze yet: only "not finished" removes a
    # month. The calendar ends Thu 3 Dec 2026; entered Mon 2 Nov 2026, 21 weekdays
    # later is Tue 1 Dec. December's own holding period is not finished.
    assert table["lockbox"][21] == 30
    assert table["dropped"][63]["crosses into validation"] == 2
