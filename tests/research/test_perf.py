"""research/lab0/perf.py: backtest summary statistics (WS00-BT part C)."""
import math
import random
from datetime import date

import pytest

from research.lab0 import perf


def test_growth_per_year_of_a_doubling_over_two_years_is_root_two_minus_one():
    assert perf.growth_per_year(100.0, 200.0, date(2020, 1, 1), date(2022, 1, 1)) == pytest.approx(
        2 ** (1 / (731 / 365.25)) - 1)


def test_growth_per_year_of_no_change_is_zero():
    assert perf.growth_per_year(100.0, 100.0, date(2020, 1, 1), date(2021, 1, 1)) == 0.0


def test_daily_sharpe_is_mean_over_sample_deviation_not_annualised():
    returns = [0.01, -0.01, 0.02, 0.00]
    mean = sum(returns) / 4
    sd = math.sqrt(sum((r - mean) ** 2 for r in returns) / 3)
    assert perf.sharpe_per_period(returns) == pytest.approx(mean / sd)


def test_sharpe_of_a_flat_series_is_none():
    assert perf.sharpe_per_period([0.0, 0.0, 0.0]) is None


def test_skew_and_kurtosis_of_a_symmetric_two_point_series():
    skew, kurt = perf.skew_kurtosis([-1.0, 1.0, -1.0, 1.0])
    assert skew == pytest.approx(0.0) and kurt == pytest.approx(1.0)


# --- probabilistic and deflated Sharpe ratio (Bailey and Lopez de Prado 2014) ----

def test_a_sharpe_equal_to_the_benchmark_has_an_even_chance():
    assert perf.probabilistic_sharpe(0.05, 0.05, n=500, skew=0.0, kurt=3.0) == pytest.approx(0.5)


def test_more_data_makes_the_same_sharpe_more_convincing():
    short = perf.probabilistic_sharpe(0.05, 0.0, n=100, skew=0.0, kurt=3.0)
    long = perf.probabilistic_sharpe(0.05, 0.0, n=1000, skew=0.0, kurt=3.0)
    assert 0.5 < short < long < 1.0


def test_with_normal_returns_the_error_is_the_textbook_one():
    # sqrt((1 + SR^2/2) / (n - 1)) for skew 0, kurtosis 3
    sr, n = 0.1, 253
    z = sr * math.sqrt(n - 1) / math.sqrt(1 + sr * sr / 2)
    assert perf.probabilistic_sharpe(sr, 0.0, n=n, skew=0.0, kurt=3.0) == pytest.approx(
        0.5 * (1 + math.erf(z / math.sqrt(2))))


def test_fat_tails_and_negative_skew_make_a_positive_sharpe_less_convincing():
    plain = perf.probabilistic_sharpe(0.1, 0.0, n=250, skew=0.0, kurt=3.0)
    ugly = perf.probabilistic_sharpe(0.1, 0.0, n=250, skew=-1.0, kurt=8.0)
    assert ugly < plain


def test_one_trial_expects_no_luck_so_the_bar_is_zero():
    assert perf.expected_best_sharpe(n_trials=1, variance_of_trials=0.01) == 0.0


def test_more_trials_raise_the_bar_luck_alone_would_clear():
    few = perf.expected_best_sharpe(n_trials=4, variance_of_trials=0.01)
    many = perf.expected_best_sharpe(n_trials=16, variance_of_trials=0.01)
    assert 0.0 < few < many


def test_the_bar_matches_simulated_luck():
    """The expected best of N unrelated Sharpe ratios, checked by drawing them."""
    rng = random.Random(7)
    n_trials, sd = 16, 0.1
    best = [max(rng.gauss(0.0, sd) for _ in range(n_trials)) for _ in range(20_000)]
    assert perf.expected_best_sharpe(n_trials, sd ** 2) == pytest.approx(sum(best) / len(best), rel=0.03)


def test_deflated_sharpe_is_the_probabilistic_sharpe_against_that_bar():
    returns = [0.004, -0.002, 0.003, 0.001, -0.001, 0.002] * 40
    sr = perf.sharpe_per_period(returns)
    skew, kurt = perf.skew_kurtosis(returns)
    bar = perf.expected_best_sharpe(8, 0.002)
    assert perf.deflated_sharpe(returns, n_trials=8, variance_of_trials=0.002) == pytest.approx(
        perf.probabilistic_sharpe(sr, bar, n=len(returns), skew=skew, kurt=kurt))


def test_deflating_for_many_trials_lowers_the_figure():
    returns = [0.004, -0.002, 0.003, 0.001, -0.001, 0.002] * 40
    assert (perf.deflated_sharpe(returns, n_trials=16, variance_of_trials=0.002)
            < perf.deflated_sharpe(returns, n_trials=1, variance_of_trials=0.002))


def test_percentile_rank_is_the_share_of_the_sample_at_or_below():
    assert perf.percentile_rank(2.5, [1.0, 2.0, 3.0, 4.0]) == pytest.approx(0.5)
    assert perf.percentile_rank(0.0, [1.0, 2.0]) == 0.0
    assert perf.percentile_rank(9.0, [1.0, 2.0]) == 1.0


def test_rolling_growth_gives_one_figure_per_full_window():
    values = [100.0, 110.0, 121.0, 133.1]
    assert perf.rolling_growth(values, 2) == pytest.approx([0.21, 0.21])
