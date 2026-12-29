"""The red team's own arithmetic for WS-18's key numbers (research/reviews/ws_18/numbers_again.py), on made-up figures
with answers worked out by hand. No report, noise file or return is read here."""
import hashlib
import math

import numpy as np
import pytest

from research.reviews.ws_18 import numbers_again as again


def test_a_summary_is_the_mean_the_spread_and_the_t_of_the_months():
    got = again.summary([0.1, 0.2, 0.3, 0.4])
    assert got["n"] == 4 and got["mean"] == pytest.approx(0.25)
    assert got["sd"] == pytest.approx(math.sqrt(0.05 / 3))                       # n - 1 below
    assert got["t"] == pytest.approx(0.25 / (math.sqrt(0.05 / 3) / 2))


def test_students_bar_and_p_are_the_tables():
    assert again.students_bar(0.05, 10) == pytest.approx(2.228138851986274, abs=1e-9)
    assert again.students_bar(0.01, 5) == pytest.approx(4.032142983557536, abs=1e-9)
    assert again.students_p(2.228138851986274, 10) == pytest.approx(0.05, abs=1e-9)
    assert again.students_p(-2.228138851986274, 10) == pytest.approx(0.05, abs=1e-9)


def test_the_noise_bar_is_the_size_that_the_share_is_beyond_whatever_the_side():
    ts = np.array([-(k + 1) if k % 2 else (k + 1) for k in range(100)], dtype=float)       # sizes 1 to 100
    assert again.noise_bar(ts, 0.05) == pytest.approx(95.05)
    assert again.share_at_or_beyond(ts, -96.0) == pytest.approx(0.05)
    assert again.share_at_or_beyond(ts, 96.0) == pytest.approx(0.05)


def test_the_t_values_are_read_from_ten_thousandths_and_the_digest_is_of_the_rows_in_order_of_name():
    assert list(again.ts_of("-6491 7941 300")) == [-0.6491, 0.7941, 0.03]
    rows = {"b": "1 2", "a": "3 4"}
    assert again.digest(rows) == hashlib.sha256(b"a: 3 4\nb: 1 2").hexdigest()


def test_a_month_is_in_discovery_or_validation_and_a_lockbox_month_is_an_error():
    assert again.split_of("2016-02-01") == "discovery" and again.split_of("2021-10-01") == "discovery"
    assert again.split_of("2021-11-01") == "validation" and again.split_of("2024-05-01") == "validation"
    with pytest.raises(ValueError):
        again.split_of("2024-06-03")
    with pytest.raises(ValueError):
        again.split_of("2015-12-01")


def test_the_verdict_needs_a_t_above_both_bars():
    assert again.reads(2.19, 1.98, 2.40) == "not shown"
    assert again.reads(2.50, 1.98, 2.40) == "clears both bars"
    assert again.reads(2.40, 1.98, 2.40) == "not shown"                           # at the bar is not above it
    assert again.reads(1.50, 1.98, 1.20) == "not shown"


def test_the_chance_by_formula_is_half_the_level_with_no_effect_and_rises_with_the_true_ic():
    bar = again.students_bar(0.05, 99)
    assert again.chance_by_formula(0.0, sd=0.15, n=100, bar=bar) == pytest.approx(0.025, abs=1e-9)
    assert again.chance_by_formula(0.03, sd=0.15, n=100, bar=bar) > again.chance_by_formula(0.01, sd=0.15, n=100, bar=bar) > 0.025
    wanted = again.true_ic_for(0.80, sd=0.15, n=100, bar=bar)
    assert again.chance_by_formula(wanted, sd=0.15, n=100, bar=bar) == pytest.approx(0.80, abs=1e-6)


def test_the_blocks_are_six_months_in_their_own_order_going_round_the_end():
    rng = np.random.default_rng(1)
    drawn = again.drawn_in_blocks(np.arange(12, dtype=float), rng, draws=50, block=6)
    assert drawn.shape == (50, 12)
    for row in drawn:
        for start in (0, 6):
            piece = row[start:start + 6]
            assert all((piece[k + 1] - piece[k]) % 12 == 1 for k in range(5))


def test_the_chances_by_blocks_are_near_the_formula_on_months_with_no_order():
    rng = np.random.default_rng(2)
    months = rng.normal(0.0, 0.15, 100)
    bar = again.students_bar(0.05, 99)
    got = again.chances_by_blocks(months, bar, np.random.default_rng(3), draws=4000)
    assert set(got) == set(again.TRUE_ICS)
    sd = float(np.std(months, ddof=1))
    for true, chance in got.items():
        assert abs(chance - again.chance_by_formula(true, sd=sd, n=100, bar=bar)) < 0.08


def test_students_interval_is_the_mean_and_the_bar_times_the_error_on_each_side():
    low, high = again.interval_students(0.02, 0.015, 100, 0.05)
    assert low == pytest.approx(0.02 - again.students_bar(0.05, 99) * 0.015) and high == pytest.approx(0.02 + again.students_bar(0.05, 99) * 0.015)


def test_the_interval_by_blocks_moves_with_the_mean_and_is_near_students_on_months_with_no_order():
    months = np.random.default_rng(4).normal(0.0, 0.15, 100)
    one = again.interval_by_blocks(months, 0.05, np.random.default_rng(5), draws=4000)
    moved = again.interval_by_blocks(months + 0.05, 0.05, np.random.default_rng(5), draws=4000)
    assert moved[0] == pytest.approx(one[0] + 0.05) and moved[1] == pytest.approx(one[1] + 0.05)
    got = again.summary(months)
    se = got["sd"] / 10
    low, high = again.interval_students(got["mean"], se, 100, 0.05)
    assert abs(one[0] - low) < 0.5 * se and abs(one[1] - high) < 0.5 * se


def test_a_size_is_inside_outside_or_at_the_edge():
    ways = [(-0.01, 0.03), (-0.02, 0.04), (0.001, 0.035)]
    assert again.word_for_size(0.02, ways) == "inside"
    assert again.word_for_size(0.05, ways) == "outside"
    assert again.word_for_size(0.0, ways) == "at the edge"                         # inside two and outside one


def test_the_words_for_a_chance_are_the_reports_lines():
    assert again.word_for_chances(0.96, 0.95) == "almost surely seen"
    assert again.word_for_chances(0.96, 0.94) == "neither"
    assert again.word_for_chances(0.49, 0.30) == "mostly missed"
    assert again.word_for_chances(0.49, 0.50) == "neither"


def test_the_chance_that_another_draw_gives_a_bar_at_or_below_the_t():
    assert again.chance_another_draws_bar_is_at_or_below(0.05, features=4000, level=0.05) == pytest.approx(0.5, abs=0.03)
    assert again.chance_another_draws_bar_is_at_or_below(0.074, features=4000, level=0.05) < 1e-6
    assert again.chance_another_draws_bar_is_at_or_below(0.03, features=4000, level=0.05) > 0.999


def test_the_tables_of_a_page_are_read_with_their_first_row():
    text = "words\n\n| Entry | Mean IC |\n|---|---|\n| WS18-ONE | +0.0329 |\n| WS18-TWO | -0.0003 |\n\nmore\n\n| Index | Both |\n|---|---|\n| S&P 500 | 14,850 (39.4%) |\n"
    got = again.tables(text)
    assert [head for head, _ in got] == [["Entry", "Mean IC"], ["Index", "Both"]]
    assert got[0][1] == [["WS18-ONE", "+0.0329"], ["WS18-TWO", "-0.0003"]]
    assert again.table_headed(got, "Index")[1] == [["S&P 500", "14,850 (39.4%)"]]
    with pytest.raises(LookupError):
        again.table_headed(got, "Nothing")


def test_the_numbers_of_a_cell_keep_their_decimals_and_commas_are_dropped():
    assert again.numbers_in("+0.0190 (+1.32)") == [(0.019, 4), (1.32, 2)]
    assert again.numbers_in("14,850 (39.4%)") == [(14850.0, 0), (39.4, 1)]
    assert again.numbers_in("-0.0031 to +0.0690") == [(-0.0031, 4), (0.069, 4)]
    assert again.numbers_in("WS18-RDM") == []                                     # a name's digits are not a figure
    assert again.numbers_in("S&P 500") == []


def test_a_printed_figure_agrees_when_it_is_the_value_at_its_own_rounding():
    assert again.printed_agrees(0.0738, 4, 0.07385) and again.printed_agrees(0.0739, 4, 0.07385)      # a half is either way
    assert not again.printed_agrees(0.0740, 4, 0.07385)
    assert again.printed_agrees(2.40, 2, 2.399238) and not again.printed_agrees(2.41, 2, 2.399238)
    assert again.printed_agrees(30.0, 1, 30.9, within=1.5) and not again.printed_agrees(30.0, 1, 32.0, within=1.5)


def test_what_is_held_is_counted_and_what_does_not_come_back_is_named():
    held = again.Held()
    held.number("a mean", 0.0329, 0.0329, 1e-9)
    held.number("a bar", 2.40, 2.45, 1e-4)
    held.same("a word", "not shown", "not shown")
    held.same("a side", True, False)
    assert held.count == 4 and [one["where"] for one in held.not_back] == ["a bar", "a side"]
