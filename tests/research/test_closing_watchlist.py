"""The watchlist's one rule, ruling L5 as ruling L7 reads it (research/workstreams/phase_3/watchlist.py), on made-up reports. It is not applied to a real entry here: a test of the result file is in
test_report_03.py."""
from __future__ import annotations

import copy

import pytest

from research.workstreams.phase_3 import watchlist


def _report(index="sp500", t=1.8, months=101, mean=0.01, discovery=0.01, validation=0.01, incremental=0.01, clears=False) -> dict:
    return {"universe": index, "registered": {"id": "WS99-X", "predicted_sign": 1}, "verdict_at_the_registered_tier": {"clears_both": clears, "reads": "not shown"} if index == "sp500" else None,
            "by_horizon": {"21": {"ic": {"mean": mean, "t": t, "n_dates": months, "n_dates_eff": float(months)}, "incremental": {"ic": {"mean": incremental}},
                                  "by_split": {"discovery": {"mean": discovery}, "validation": {"mean": validation}}}}}


def _read(large=None, mid=None, passes=False, sign=1) -> dict:
    both = _report(**(large or {})), _report("sp400", **(mid or {}))
    for report in both:
        report["registered"]["predicted_sign"] = sign
    return watchlist.read_entry("WS99-X", sign, *both, passes)


def test_an_entry_that_meets_all_six_is_on_the_list_in_both_readings():
    found = _read()
    assert found["on_the_list"] and found["on_the_list_in_the_other_reading"] and all(one["holds"] for one in found["conditions"].values())
    assert list(found["conditions"]) == ["not promoted", "discovery", "validation", "incremental row", "S&P 400 headline", "S&P 500 t at or above its line"]


@pytest.mark.parametrize("large, mid, fails", [
    ({"discovery": -0.01}, {}, "discovery"), ({"validation": -0.01}, {}, "validation"), ({"incremental": -0.0001}, {}, "incremental row"),
    ({}, {"mean": -0.0001}, "S&P 400 headline"), ({"t": 1.65}, {}, "S&P 500 t at or above its line"), ({"validation": 0.0}, {}, "validation")])
def test_one_condition_that_fails_keeps_it_off_and_is_named(large, mid, fails):
    found = _read(large, mid)
    assert not found["on_the_list"] and [name for name, one in found["conditions"].items() if not one["holds"]] == [fails]


@pytest.mark.parametrize("row", ["discovery", "validation", "incremental"])
def test_the_other_reading_asks_three_more_rows_of_the_sp400_and_the_first_does_not(row):
    found = _read(mid={row: -0.0003})
    assert found["on_the_list"] and not found["on_the_list_in_the_other_reading"]
    assert [name for name, one in found["asked_by_the_other_reading_too"].items() if not one["holds"]] == [f"S&P 400 {'incremental row' if row == 'incremental' else row}"]


def test_the_line_is_the_one_sided_5_percent_t_at_the_entrys_own_months():
    from scipy import stats

    assert watchlist.line(101) == pytest.approx(stats.t.ppf(0.95, 100)) == pytest.approx(1.660, abs=5e-4)
    assert watchlist.line(64) > watchlist.line(101)
    assert _read({"t": watchlist.line(101)})["on_the_list"] and not _read({"t": watchlist.line(101) - 1e-9})["on_the_list"]


def test_a_t_as_large_on_the_side_that_was_not_predicted_does_not_count():
    assert not _read({"t": -3.0, "mean": -0.03})["conditions"]["S&P 500 t at or above its line"]["holds"]
    assert _read({"t": -3.0, "mean": -0.03, "discovery": -0.01, "validation": -0.01, "incremental": -0.01}, {"mean": -0.01, "discovery": -0.01, "validation": -0.01, "incremental": -0.01}, sign=-1)["on_the_list"]


def test_clearing_the_bars_alone_or_the_step_alone_is_no_promotion_and_both_stop_the_script():
    assert _read({"clears": True})["on_the_list"] and _read(passes=True)["on_the_list"]
    with pytest.raises(SystemExit, match="WS99-X"):
        _read({"clears": True}, passes=True)


@pytest.mark.parametrize("change", ["index", "name", "sign"])
def test_a_report_that_is_not_the_entrys_own_is_refused(change):
    large, mid = _report(), _report("sp400")
    if change == "index":
        mid = copy.deepcopy(large)
    elif change == "name":
        mid["registered"]["id"] = "WS99-Y"
    else:
        large["registered"]["predicted_sign"] = -1
    with pytest.raises(ValueError, match="WS99-X"):
        watchlist.read_entry("WS99-X", 1, large, mid, False)


def test_a_range_crosses_the_line_where_its_two_ends_fall_on_two_sides_of_it():
    assert [watchlist.crosses(low, high, 1.66) for low, high in ((1.3, 2.5), (1.2, 1.66), (0.4, 1.6), (1.7, 2.4), (float("-inf"), float("inf")), (None, None))] == [True, True, False, False, True, True]
