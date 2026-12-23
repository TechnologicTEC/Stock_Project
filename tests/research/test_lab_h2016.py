"""
The rules of the one-time 2016-2021 test of the existing score (registry
ws-00.yaml, WS00-H2016), as functions on small made-up tables. Nothing here
reads a real price, score or return: the test itself runs once, on the owner's go.
"""
from __future__ import annotations

from datetime import date, timedelta

import pandas as pd
import pytest

from research.lab import calendar, h2016

DAYS = list(pd.bdate_range("2021-01-01", "2021-12-31").date)           # weekdays stand in for the market's days


def _month(label: str) -> calendar.Month:
    first = next(day for day in DAYS if day.isoformat()[:7] == label)
    return calendar.Month(label, DAYS[DAYS.index(first) - 1] if DAYS.index(first) else first, first)


# --- which months count ---------------------------------------------------------------------------------------

def test_a_month_counts_only_if_its_whole_hold_ends_before_the_stored_window_starts():
    months = [_month(label) for label in ("2021-06", "2021-07", "2021-08", "2021-09")]

    sp500 = h2016.months_that_count(months, DAYS, 21, h2016.STORED_WINDOW_STARTS["sp500"])
    sp400 = h2016.months_that_count(months, DAYS, 21, h2016.STORED_WINDOW_STARTS["sp400"])

    assert [month.label for month in sp500] == ["2021-06", "2021-07", "2021-08"]      # 2 August + 21 days is 31 August
    assert [month.label for month in sp400] == ["2021-06"]                            # 1 July + 21 days is past 28 July
    assert [month.label for month in h2016.months_that_count(months, DAYS, 63, h2016.STORED_WINDOW_STARTS["sp500"])] == ["2021-06"]


def test_a_hold_that_ends_on_the_day_the_stored_window_starts_does_not_count():
    month = _month("2021-06")
    last = DAYS[DAYS.index(month.entry) + 21]

    assert h2016.months_that_count([month], DAYS, 21, last) == []
    assert h2016.months_that_count([month], DAYS, 21, DAYS[DAYS.index(last) + 1]) == [month]


def test_a_month_whose_hold_runs_off_the_calendar_does_not_count():
    december = _month("2021-12")

    assert h2016.months_that_count([december], DAYS, 63, date(2030, 1, 1)) == []       # 63 trading days from 1 December is past the calendar
    assert h2016.months_that_count([december], DAYS, 21, date(2030, 1, 1)) == [december]


# --- an entry price ---------------------------------------------------------------------------------------------

def _stretch(days, ends="end of the bars"):
    return {"closes": pd.Series(10.0, index=[date.fromisoformat(day) for day in days]), "ends": ends, "link": None}


def test_a_name_has_an_entry_price_when_its_latest_stretch_holds_a_bar_within_ten_days_of_the_entry_day():
    entry = date(2021, 6, 1)

    assert h2016.has_entry_price([_stretch(["2021-05-20", "2021-06-01"])], entry) is True
    assert h2016.has_entry_price([_stretch(["2021-05-24"])], entry) is True            # eight days before
    assert h2016.has_entry_price([_stretch(["2021-05-20"])], entry) is False           # twelve days before
    assert h2016.has_entry_price([_stretch(["2021-06-02"])], entry) is False           # its first bar is after the entry day
    assert h2016.has_entry_price([], entry) is False


# --- the gates --------------------------------------------------------------------------------------------------

COLUMNS = ["month", "key", "status", "score_corrected", "f_valuation_corrected", "f_growth", "f_profitability", "f_momentum", "sector_bucket",
           "bars_handed"]


def _scores(rows) -> pd.DataFrame:
    """Rows of nine fields are names with a full year of bars handed to the engine (300); a tenth field is the count itself."""
    frame = pd.DataFrame(rows, columns=COLUMNS[:len(rows[0])])
    if "bars_handed" not in frame:
        frame["bars_handed"] = 300
    return frame


def test_the_membership_gate_counts_companies_and_a_second_share_class_is_not_a_company():
    members = {"2016-02": [f"N{i:03d}" for i in range(499)] + ["GOOGL", "GOOG"], "2016-03": [f"N{i:03d}" for i in range(480)]}

    got = h2016.membership_gate("sp500", members)

    assert got["2016-02"] == {"keys": 501, "companies": 500, "passes": True}           # GOOG is Alphabet's second class
    assert got["2016-03"] == {"keys": 480, "companies": 480, "passes": False}          # more than 5 from 500


def test_the_coverage_gate_needs_ninety_percent_of_the_companies_with_a_score_and_an_entry_price():
    keys = [f"N{i:02d}" for i in range(10)]
    scores = _scores([("2016-02", key, "scored", 50.0, 50.0, 50.0, 50.0, 50.0, "x") for key in keys[:9]]
                     + [("2016-02", "N09", "no_score", None, None, None, None, None, "x")]
                     + [("2016-03", key, "scored", 50.0, 50.0, 50.0, 50.0, 50.0, "x") for key in keys])
    priced = {("2016-02", key): True for key in keys} | {("2016-03", key): key != "N00" for key in keys} | {("2016-03", "N01"): False}

    got = h2016.coverage_gate({"2016-02": keys + ["GOOG"], "2016-03": keys}, scores, priced)

    assert got["2016-02"] == {"companies": 10, "with_a_score": 9, "with_an_entry_price": 10, "with_both": 9, "coverage": 0.9, "passes": True}
    assert got["2016-03"]["with_both"] == 8 and got["2016-03"]["passes"] is False


def test_months_that_fail_a_gate_before_the_windows_first_month_are_listed_and_do_not_count():
    """The owner, 10 Dec 2026: "months that fail a gate before the window's first month are not in the window and do not count;
    they are listed. Every month from the start onward counts, failures included." """
    membership = {f"2016-{m:02d}": {"passes": m != 2} for m in range(1, 13)}
    coverage = {label: {"passes": label not in ("2016-01", "2016-05", "2016-06")} for label in membership}

    got = h2016.gates(membership, coverage)

    assert got["before_the_window"] == ["2016-01", "2016-02"] and got["first_month"] == "2016-03"
    assert got["months"] == 12 and got["months_in_the_window"] == 10                      # March to December
    assert got["failing"] == ["2016-05", "2016-06"] and got["passing"][0] == "2016-03" and len(got["passing"]) == 8
    assert got["share_failing"] == 0.2 and got["reliable"] is True                        # a fifth is not more than a fifth
    assert got["which_gate_failed"] == {"2016-01": ["coverage"], "2016-02": ["membership"], "2016-05": ["coverage"], "2016-06": ["coverage"]}
    assert h2016.why_not_reliable(got) is None


def test_an_index_with_more_than_a_fifth_of_its_windows_months_failing_is_not_reliable_and_says_why():
    membership = {f"2016-{m:02d}": {"passes": True} for m in range(1, 13)}
    coverage = {label: {"passes": label not in ("2016-01", "2016-02", "2016-05", "2016-06", "2016-07")} for label in membership}

    got = h2016.gates(membership, coverage)

    assert got["before_the_window"] == ["2016-01", "2016-02"] and got["failing"] == ["2016-05", "2016-06", "2016-07"]
    assert got["share_failing"] == 0.3 and got["reliable"] is False                       # 3 of the window's 10, not 5 of 12
    assert h2016.why_not_reliable(got) == ("3 of the 10 months from the window's first month (2016-03) fail a gate, more than a fifth: "
                                           "2016-05, 2016-06, 2016-07")


def test_with_no_month_passing_there_is_no_window():
    membership = {f"2016-{m:02d}": {"passes": False} for m in range(1, 4)}
    coverage = {label: {"passes": True} for label in membership}

    got = h2016.gates(membership, coverage)

    assert got["first_month"] is None and got["passing"] == [] and got["failing"] == [] and got["months_in_the_window"] == 0
    assert got["before_the_window"] == ["2016-01", "2016-02", "2016-03"] and got["share_failing"] is None and got["reliable"] is False
    assert h2016.why_not_reliable(got) == "no month passes the gates, so there is no window"


# --- comparability ----------------------------------------------------------------------------------------------

def test_valuation_coverage_under_sixty_percent_fails_the_comparability_check():
    rows = [("2016-02", f"N{i}", "scored", 50.0, 50.0 if i < 5 else None, 1.0, 1.0, 1.0, "x") for i in range(10)]

    got = h2016.comparability(_scores(rows))

    assert got["valuation_coverage"] == 0.5 and got["valuation_passes"] is False and got["passes"] is False
    assert got["label"] == h2016.NOT_COMPARABLE


def test_momentum_missing_is_no_twelve_month_momentum_fewer_than_253_bars_handed_to_the_engine():
    """The owner, 10 Dec 2026: "'momentum missing' means no twelve-month momentum (fewer than 253 bars handed to the engine)".
    A name the engine scored on its six-month fallback HAS a momentum score and still counts as missing."""
    def month(label, short):
        # the first `short` names have 252 bars and a momentum score all the same (the engine's fallback); the rest have 253
        return [(label, f"N{i}", "scored", 50.0, 50.0, 1.0, 1.0, 1.0, "x", 252 if i < short else 253) for i in range(10)]

    one_bad_of_five = _scores(month("2016-02", 3) + month("2016-03", 2) + month("2016-04", 0) + month("2016-05", 0) + month("2016-06", 0))
    two_bad_of_five = _scores(month("2016-02", 3) + month("2016-03", 3) + month("2016-04", 0) + month("2016-05", 0) + month("2016-06", 0))

    assert h2016.comparability(one_bad_of_five)["momentum_passes"] is True             # one month in five is a fifth, not more
    got = h2016.comparability(two_bad_of_five)
    assert got["momentum_missing_by_month"]["2016-02"] == 0.3 and got["momentum_missing_by_month"]["2016-04"] == 0.0
    assert got["months_with_momentum_missing_for_more_than_a_fifth"] == ["2016-02", "2016-03"] and got["share_of_months"] == 0.4
    assert got["momentum_passes"] is False and got["passes"] is False and got["label"] == h2016.NOT_COMPARABLE
    assert "fewer than 253 bars handed to the engine" in got["momentum_missing_means"]
    assert got["scored_rows_without_a_full_year_that_have_a_momentum_score"] == 6


def test_the_count_by_no_momentum_score_at_all_is_shown_beside_and_judges_nothing():
    def month(label, no_score):
        # every name has a full year of bars; the first `no_score` have no momentum score at all
        return [(label, f"N{i}", "scored", 50.0, 50.0, 1.0, 1.0, None if i < no_score else 1.0, "x", 300) for i in range(10)]

    got = h2016.comparability(_scores(month("2016-02", 3) + month("2016-03", 3) + month("2016-04", 0)))

    beside = got["beside_it_no_momentum_score_at_all"]
    assert beside["months_over_a_fifth"] == ["2016-02", "2016-03"] and beside["by_month"]["2016-02"] == 0.3
    assert got["months_with_momentum_missing_for_more_than_a_fifth"] == [] and got["momentum_passes"] is True and got["passes"] is True
    assert got["scored_rows_with_a_full_year_of_bars_and_no_momentum_score"] == 6


def test_a_scored_row_with_no_count_of_its_bars_stops_the_comparability_check():
    rows = [("2016-02", f"N{i}", "scored", 50.0, 50.0, 1.0, 1.0, 1.0, "x", None if i == 0 else 300) for i in range(10)]

    with pytest.raises(ValueError, match="bars handed"):
        h2016.comparability(_scores(rows))


def test_the_bars_handed_to_the_engine_are_a_names_bars_inside_the_engines_own_look_back():
    from engine import screener

    as_of = date(2017, 1, 31)
    days = list(pd.bdate_range("2015-06-01", "2017-02-28").date)
    prices = pd.DataFrame({"close": 10.0}, index=days)
    inside = [day for day in days if as_of - timedelta(days=screener.MOMENTUM_LOOKBACK_DAYS) <= day <= as_of]

    assert 0 < len(inside) < len(days)
    assert h2016.bars_handed(prices, as_of) == len(inside)                              # nothing before the look-back, nothing after the day
    assert h2016.bars_handed(prices[[day >= date(2017, 1, 3) for day in days]], as_of) == 21      # the weekdays of 3 to 31 January 2017
    assert h2016.bars_handed(prices.iloc[0:0], as_of) == 0 and h2016.bars_handed(None, as_of) == 0


def test_twelve_month_momentum_starts_at_the_engines_own_253_bars():
    """The line is the engine's, measured on the engine's own function, not believed."""
    from engine import screener

    def bars(n):
        return pd.DataFrame({"close": [10.0 + 0.01 * i for i in range(n)]}, index=list(pd.bdate_range("2015-01-01", periods=n).date))

    assert h2016.TWELVE_MONTH_BARS == 253 == screener.MOMENTUM_12_1_LOOKBACK_DAYS + 1
    assert "momentum_12_1_pct" in screener._compute_momentum_raw(bars(253))
    short = screener._compute_momentum_raw(bars(252))
    assert "momentum_12_1_pct" not in short and short.get("period_return_pct") is not None       # the six-month fallback: a score all the same


def _registered_text() -> str:
    """The registry file and its archive, one after the other. The settled blocks of WS00-H2016 (its
    registration and every ruling) were moved, line for line, into ws-00-archive.yaml on 11 Dec 2026
    (the owner's housekeeping); the entry's result stays in ws-00.yaml."""
    archive = h2016.REGISTRY.with_name("ws-00-archive.yaml")
    return h2016.REGISTRY.read_text(encoding="utf-8") + archive.read_text(encoding="utf-8")


def test_the_registry_holds_the_corrected_sentence_and_the_two_figures_added():
    text = " ".join(_registered_text().split())

    assert ("if twelve-month momentum is missing (fewer than 253 bars handed to the engine) for more than 20% of the scored names in more "
            "than 20% of the months, the check fails") in text
    assert h2016.FULL_YEAR_FROM == "2017-02" and "on the months entered from February 2017 to the window's end that pass the gates" in text
    assert "against PRICE-ONLY returns at 21 trading days" in text


def test_a_comparable_index_has_no_label():
    rows = [("2016-02", f"N{i}", "scored", 50.0, 50.0, 1.0, 1.0, 1.0, "x") for i in range(10)]

    got = h2016.comparability(_scores(rows))

    assert got["passes"] is True and got["label"] is None


# --- the failure sensitivity check ---------------------------------------------------------------------------------

def test_the_failure_figure_goes_on_top_of_the_return_to_the_last_traded_price():
    assert h2016.with_failure_figure(-40.0, 0.30) == pytest.approx(-58.0)               # (1 - 0.40) x (1 - 0.30) - 1
    assert h2016.with_failure_figure(-40.0, 1.00) == pytest.approx(-100.0)
    assert h2016.with_failure_figure(10.0, 1.00) == pytest.approx(-100.0)


def test_a_going_is_a_failure_by_the_log_or_at_a_gap_unless_a_removal_reads_as_a_takeover_or_a_rename():
    sets = {"failed_by_log": {"SCOR"}, "shut_out": {"SNDK", "DOW"}, "ruled_gone": {"CIVI"}}

    assert h2016.failure_reading("SCOR", ends="end of the bars", why=None, **sets) == "a failure by the log"
    assert h2016.failure_reading("EXE", ends="gone", why="a gap of 228 days", **sets) == "a failure at a gap"
    assert h2016.failure_reading("CIVI", ends="gone", why="ruled on the split lists", **sets) == "a failure at a gap"
    assert h2016.failure_reading("SNDK", ends="gone", why="a gap of 400 days", **sets) is None        # a takeover by the log
    assert h2016.failure_reading("XYZ", ends="gone", why="another company's bars follow", **sets) is None
    assert h2016.failure_reading("XYZ", ends="end of the bars", why=None, **sets) is None


# --- the figures and the one verdict --------------------------------------------------------------------------------

def _ics(values, first=(2016, 2)) -> dict:
    out, (year, month) = {}, first
    for value in values:
        out[date(year, month, 1)] = value
        year, month = (year, month + 1) if month < 12 else (year + 1, 1)
    return out


def test_the_primary_result_is_held_to_both_bars_and_carries_what_the_owner_asked_to_be_reported():
    ics = _ics([0.05, 0.03, 0.06, 0.04, 0.05, 0.02, 0.06, 0.05, 0.04, 0.03])
    noise = [0.5, -1.0, 2.0, -2.5, 3.0] * 20

    got = h2016.primary(ics, noise)

    assert got["n_dates"] == 10 and got["mean_ic"] == pytest.approx(0.043)
    assert got["students_bar"] == pytest.approx(2.2622, abs=1e-4) and got["engines_bar"] is not None
    assert got["noise_bar"] == pytest.approx(3.0) and got["clears_both"] is True          # its t is about 10
    assert got["share_of_noise_beyond_the_t"] == 0.0 and got["share_of_noise_beyond_the_students_bar"] == 0.4
    assert got["t_newey_west"] is not None


def test_the_verdict_is_one_of_the_three_sentences_the_owner_fixed_before_the_run():
    """The owner, 10 Dec 2026, before the run (registry, rulings_before_stage_1_10_dec, j)."""
    worked = "the composite worked in 2016-2021 (supporting evidence, not a clean holdout)"
    not_shown = "not shown in 2016-2021"
    wrong_way = "the composite worked the wrong way in 2016-2021"

    assert h2016.reading(0.03, clears_both=True, comparable=True, reliable=True) == worked
    assert h2016.reading(0.03, clears_both=False, comparable=True, reliable=True) == not_shown        # not beyond both bars,
    assert h2016.reading(-0.01, clears_both=False, comparable=True, reliable=True) == not_shown       # either sign
    assert h2016.reading(-0.03, clears_both=True, comparable=True, reliable=True) == wrong_way
    assert h2016.reading(0.03, clears_both=True, comparable=False, reliable=True) == h2016.NOT_COMPARABLE
    assert h2016.reading(0.03, clears_both=True, comparable=True, reliable=False) == h2016.NOT_RELIABLE
    assert h2016.reading(None, clears_both=False, comparable=True, reliable=True) == "not run: no mean IC"     # "reported as not run, with the reason"


def test_an_index_that_is_not_reliable_shows_no_number_and_keeps_its_figures_under_the_label():
    """The owner, 10 Dec 2026: "an index that is 'not reliable' prints 'not reliable' and why, not its number; the number is kept
    in the result file under that label." """
    made = {"months": {21: {"months": 10}}, "primary_test": {"mean_ic": 0.03, "t": 2.5}, "label": None, "reading": h2016.NOT_RELIABLE,
            "secondary_tests": {"b_valuation_alone": {"mean_ic": 0.02}}, "data_check_returns_from_events": {"compared": 7}}
    found = {"reliable": False, "first_month": "2016-03", "months_in_the_window": 10, "failing": ["2016-05", "2016-06", "2016-07"]}

    got = h2016.kept_as_not_reliable(made, found)

    assert got["primary_test"] is None and got["secondary_tests"] is None and got["reading"] == h2016.NOT_RELIABLE == got["label"]
    assert got["why"] == h2016.why_not_reliable(found) and "3 of the 10 months" in got["why"]
    kept = got["kept_under_the_label_not_reliable"]
    assert kept["primary_test"] == {"mean_ic": 0.03, "t": 2.5} and kept["secondary_tests"] == {"b_valuation_alone": {"mean_ic": 0.02}}
    assert "not a result" in kept["what_this_is"] and kept["the_comparability_label"] is None
    also = h2016.kept_as_not_reliable({**made, "label": h2016.NOT_COMPARABLE}, found)       # where both labels apply, "not reliable" is given
    assert also["label"] == h2016.NOT_RELIABLE and also["kept_under_the_label_not_reliable"]["the_comparability_label"] == h2016.NOT_COMPARABLE
    assert got["months"] == made["months"] and got["data_check_returns_from_events"] == {"compared": 7}      # not figures of the test
    assert made["primary_test"] == {"mean_ic": 0.03, "t": 2.5}                             # what was handed in is not changed
    with pytest.raises(ValueError, match="reliable"):
        h2016.kept_as_not_reliable(made, {**found, "reliable": True})


def test_coverage_is_reported_for_every_member_of_a_sector_not_only_the_scored_ones():
    """gates_checked_before_any_return_is_read (3): "Coverage is reported per factor, per date and per sector"."""
    rows = ([("2016-02", f"A{i}", "scored", 50.0, 50.0, 1.0, 1.0, 1.0, "banks") for i in range(3)]
            + [("2016-02", "A3", "no_score", None, None, None, None, None, "banks")]
            + [("2016-02", "B0", "scored", 50.0, None, 1.0, 1.0, 1.0, "retail")]
            + [("2016-02", "C0", "no sector profile", None, None, None, None, None, None)])

    got = h2016.coverage_tables(_scores(rows))

    assert got["members_by_sector"] == {"banks": {"member_rows": 4, "with_a_composite_score": 3, "share_with_a_composite_score": 0.75},
                                        "retail": {"member_rows": 1, "with_a_composite_score": 1, "share_with_a_composite_score": 1.0},
                                        "no sector": {"member_rows": 1, "with_a_composite_score": 0, "share_with_a_composite_score": 0.0}}
    assert got["by_sector"]["banks"]["rows"] == 3 and got["by_sector"]["retail"]["valuation"] == 0.0     # of the scored, as before


def test_the_verdicts_words_in_the_code_are_the_ones_in_the_registry():
    text = " ".join(_registered_text().split())

    assert (h2016.WORKED, h2016.NOT_SHOWN, h2016.WRONG_WAY) == (
        "the composite worked in 2016-2021 (supporting evidence, not a clean holdout)", "not shown in 2016-2021",
        "the composite worked the wrong way in 2016-2021")
    for words in (h2016.WORKED, h2016.NOT_SHOWN, h2016.WRONG_WAY):
        assert f"'{words}'" in text


def test_a_secondary_test_is_figures_with_its_t_and_its_students_bar_shown_and_no_verdict():
    """The owner, 10 Dec 2026: "each secondary figure shows its t with its Student's bar". One t: no Newey-West t."""
    ics = _ics([0.05, 0.03, 0.06, 0.04, 0.05, 0.02, 0.06, 0.05, 0.04, 0.03])

    got = h2016.figures(ics, hold=21, first_month="2016-02")

    assert set(got) >= {"n_dates", "mean_ic", "t", "students_bar_shown", "engines_bar_shown", "verdict"}
    assert not any("newey" in key or "platform" in key for key in got)
    assert got["verdict"] == h2016.NO_VERDICT
    assert not any("significant" in key or "clears" in key for key in got)
    shared = h2016.figures(ics, hold=21, first_month="2016-02", shared_between=4)
    assert shared["students_bar_shown"] > got["students_bar_shown"]                       # 5% shared between four factors


def test_at_63_and_126_trading_days_the_figure_is_the_fixed_offsets_and_the_overlapping_ts_are_marked():
    ics = _ics([0.05, 0.03, 0.06, 0.04, 0.05, 0.02, 0.06, 0.05, 0.04, 0.03, 0.02, 0.05])

    got = h2016.figures(ics, hold=63, first_month="2016-02", noise_ts=[0.5, -1.0, 2.0, -2.5, 3.0] * 20)

    assert got["judged_on"] == "the fixed offset: the window's first month and every 3rd month after it"
    assert got["n_dates"] == 4 and got["mean_ic"] == pytest.approx((0.05 + 0.04 + 0.06 + 0.03) / 4)
    assert [one["offset"] for one in got["other_offsets"]] == [1, 2] and all("t_bar" not in one for one in got["other_offsets"])
    assert got["noise_bar_shown"] == pytest.approx(3.0) and got["share_of_noise_beyond_the_t"] is not None
    assert got["on_every_month_not_calibrated"]["calibration"] == "not calibrated" and got["verdict"] == h2016.NO_VERDICT
    # the figure itself shows ONE t, the fixed offset's; the two overlapping t's are in the kept part only (result file, not the report)
    assert not any("newey" in key or "platform" in key for key in got)
    assert {"t_platform", "t_newey_west"} <= set(got["on_every_month_not_calibrated"])


def test_at_252_trading_days_there_are_figures_only():
    ics = _ics([0.01 * (i % 5) for i in range(30)])

    got = h2016.figures(ics, hold=252, first_month="2016-02")

    assert got["judged_on"] == "figures only: the mean IC at each offset"
    assert len(got["offsets"]) == 12 and all(set(one) == {"offset", "first_month", "n_dates", "mean_ic"} for one in got["offsets"])
    assert "t" not in got and got["verdict"] == h2016.NO_VERDICT


# --- the noise seed, as registered ------------------------------------------------------------------------------------

def test_the_noise_seed_is_the_registered_one_in_its_parts():
    assert h2016.SEED == 20162021
    assert h2016.seed_for("sp500") == [20162021, 500] and h2016.seed_for("sp400") == [20162021, 400]
    with pytest.raises(KeyError):
        h2016.seed_for("russell")


def test_the_seed_in_the_code_is_the_one_in_the_registry():
    text = _registered_text()

    assert "THE SEED IS 20162021" in text and "[20162021, 500, c]" in text and "[20162021, 400, c]" in text


# --- what the fix of 10 Dec (night) moved here so that it can be tested ----------------------------------------------------
# Stage 2 stopped at its data check: a name's ticker was only known to a World after stage 1's scoring had been set up.

def test_a_key_has_its_ticker_from_the_two_tables_of_members_alone():
    past = {"TWX-2016": {"ticker": "TWX"}, "BOTH": {"ticker": "PAST"}}
    new = {"BRK.B": {"ticker": "BRK-B"}, "BOTH": {"ticker": "NEW"}}

    ticker_of = h2016.ticker_of(past, new)

    assert ticker_of("TWX-2016") == "TWX"            # a past member: its row's ticker
    assert ticker_of("BRK.B") == "BRK-B"             # a new member: its row's ticker
    assert ticker_of("AAPL") == "AAPL"               # in neither table: the key is the ticker
    assert ticker_of("BOTH") == "PAST"               # the past members' table is asked first, as the run script has done since 8 Dec


def test_the_run_script_is_asked_for_the_plan_a_stage_or_one_command_of_the_smoke():
    assert h2016.asked([]) == {"mode": "plan"}
    assert h2016.asked(["--go", "gates"]) == {"mode": "go", "stage": "gates"}
    assert h2016.asked(["--go", "run"]) == {"mode": "go", "stage": "run"}
    assert h2016.asked(["--smoke", "gates", "--folder", "C:/somewhere"]) == {"mode": "smoke", "stage": "gates", "folder": "C:/somewhere"}
    assert h2016.asked(["--smoke", "run", "--folder", "C:/somewhere"]) == {"mode": "smoke", "stage": "run", "folder": "C:/somewhere"}


@pytest.mark.parametrize("args", [
    ["--smoke"],                                      # the one-process smoke is gone: it hid a fault between the stages
    ["--smoke", "run"], ["--smoke", "gates", "--folder"], ["--smoke", "both", "--folder", "x"], ["--smoke", "--folder", "x"],
    ["--smoke", "run", "--folder", "--go"], ["--smoke", "run", "--folder", "x", "more"],
    ["--smoke", "--go", "run"], ["--go", "run", "--smoke", "run", "--folder", "x"], ["--smoke", "run", "--folder", "x", "--go", "run"],
    ["--go"], ["--go", "both"], ["--go", "run", "--folder", "x"], ["--go", "gates", "run"], ["--folder", "x"], ["run"], ["--run"],
])
def test_words_the_run_script_does_not_know_stop_it_and_a_slip_in_the_smokes_words_is_never_a_real_run(args):
    got = h2016.asked(args)

    assert got["mode"] == "stop" and got["why"]
    assert "stage" not in got


def test_two_results_are_the_same_but_for_the_values_that_name_the_run():
    first = {"commit": "aaa", "tag": "t", "minutes": 9.0, "run": {"repo_commit": "aaa", "engine_tree": "e"},
             "indexes": {"sp500": {"gates": {"passing": ["2016-01", "2016-02"], "reliable": True}, "coverage": 0.716}},
             "scores_files": {"sp500": {"rows": 3, "sha256": "abc"}}}
    second = {"commit": "bbb", "tag": "t-2", "minutes": 8.7, "run": {"repo_commit": "bbb", "engine_tree": "e"},
              "indexes": {"sp500": {"gates": {"passing": ["2016-01", "2016-02"], "reliable": True}, "coverage": 0.716}},
              "scores_files": {"sp500": {"rows": 3, "sha256": "abc"}}}
    names_the_run = ("commit", "tag", "minutes", "run.repo_commit")

    got = h2016.same_but_for(first, second, names_the_run)

    assert got["differences"] == [] and got["the_same"] is True
    assert got["values_compared"] == 7               # engine_tree, two months, reliable, coverage, rows, sha256
    assert got["not_compared"] == ["commit", "minutes", "run.repo_commit", "tag"]


def test_any_other_difference_is_named_with_both_values_and_there_is_no_tolerance():
    first = {"commit": "aaa", "run": {"repo_commit": "aaa", "engine_tree": "e"}, "a": {"share": 0.191, "months": ["2016-01", "2016-02"]},
             "only_in_the_first": 1, "scores_files": {"sp500": {"sha256": "abc"}}}
    second = {"commit": "bbb", "run": {"repo_commit": "bbb", "engine_tree": "f"}, "a": {"share": 0.1910000001, "months": ["2016-01"]},
              "only_in_the_second": [2], "scores_files": {"sp500": {"sha256": "abd"}}}

    got = h2016.same_but_for(first, second, ("commit", "run.repo_commit"))

    assert got["the_same"] is False
    assert {found["where"] for found in got["differences"]} == {
        "run.engine_tree", "a.share", "a.months[1]", "only_in_the_first", "only_in_the_second[0]", "scores_files.sp500.sha256"}
    by_place = {found["where"]: found for found in got["differences"]}
    assert by_place["a.share"]["first"] == 0.191 and by_place["a.share"]["second"] == 0.1910000001
    assert by_place["only_in_the_first"]["second"] == "not there" and by_place["a.months[1]"]["second"] == "not there"


def test_a_number_and_the_same_number_as_text_are_not_the_same_and_nor_are_true_and_one():
    got = h2016.same_but_for({"a": 1, "b": True, "c": None}, {"a": "1", "b": 1, "c": 0}, ())

    assert [found["where"] for found in got["differences"]] == ["a", "b", "c"]
