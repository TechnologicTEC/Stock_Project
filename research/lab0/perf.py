"""
Backtest summary statistics (WS00-BT part C). Pure functions.

The Sharpe ratio and its standard error come from engine/bot/performance.py, so
a backtest is described by the same arithmetic as the bots page. This module
adds what that one does not have:

- growth per year;
- the Probabilistic and Deflated Sharpe Ratio of Bailey and Lopez de Prado
  (2014), "The Deflated Sharpe Ratio: Correcting for Selection Bias, Backtest
  Overfitting and Non-Normality". Everything in those two is in PER-PERIOD
  units (a daily Sharpe for daily returns), not annualised:

      PSR(SR*) = Phi( (SR - SR*) sqrt(n - 1) / sqrt(1 - skew SR + (kurt - 1)/4 SR^2) )
      SR*_N    = sqrt(V) ( (1 - g) Phi^-1(1 - 1/N) + g Phi^-1(1 - 1/(N e)) )
      DSR      = PSR(SR*_N)

  with V the variance of the N trials' Sharpe ratios and g the
  Euler-Mascheroni constant. `kurt` is plain kurtosis (3 for a normal).
  The DSR answers: given that N versions were tried, how likely is it that
  this one's true Sharpe is above what the luckiest of N worthless versions
  would be expected to show?
"""
from __future__ import annotations

import math
from datetime import date
from statistics import NormalDist

_NORMAL = NormalDist()
EULER_MASCHERONI = 0.5772156649015329


def growth_per_year(start_value: float, end_value: float, start: date, end: date) -> float:
    """Compound growth per year between two dated values."""
    years = (end - start).days / 365.25
    return (end_value / start_value) ** (1.0 / years) - 1.0


def sharpe_per_period(returns: list[float]) -> float | None:
    """Mean over sample standard deviation, not annualised. None if flat."""
    n = len(returns)
    if n < 2:
        return None
    mean = sum(returns) / n
    variance = sum((r - mean) ** 2 for r in returns) / (n - 1)
    return mean / math.sqrt(variance) if variance > 0 else None


def skew_kurtosis(returns: list[float]) -> tuple[float, float]:
    """(skewness, kurtosis) with population moments; kurtosis is 3 for a normal."""
    n = len(returns)
    mean = sum(returns) / n
    m2 = sum((r - mean) ** 2 for r in returns) / n
    m3 = sum((r - mean) ** 3 for r in returns) / n
    m4 = sum((r - mean) ** 4 for r in returns) / n
    return m3 / m2 ** 1.5, m4 / m2 ** 2


def probabilistic_sharpe(sharpe: float, benchmark: float, *, n: int, skew: float,
                         kurt: float) -> float:
    """Probability the true per-period Sharpe is above `benchmark`."""
    spread = math.sqrt(1.0 - skew * sharpe + (kurt - 1.0) / 4.0 * sharpe * sharpe)
    return _NORMAL.cdf((sharpe - benchmark) * math.sqrt(n - 1) / spread)


def expected_best_sharpe(n_trials: int, variance_of_trials: float) -> float:
    """The per-period Sharpe the best of `n_trials` worthless versions would be
    expected to show, given how much the trials' Sharpe ratios vary."""
    if n_trials <= 1:
        return 0.0
    g = EULER_MASCHERONI
    return math.sqrt(variance_of_trials) * (
        (1.0 - g) * _NORMAL.inv_cdf(1.0 - 1.0 / n_trials)
        + g * _NORMAL.inv_cdf(1.0 - 1.0 / (n_trials * math.e)))


def deflated_sharpe(returns: list[float], *, n_trials: int, variance_of_trials: float) -> float | None:
    """The Deflated Sharpe Ratio of a return series, one of `n_trials` tried."""
    sharpe = sharpe_per_period(returns)
    if sharpe is None:
        return None
    skew, kurt = skew_kurtosis(returns)
    return probabilistic_sharpe(sharpe, expected_best_sharpe(n_trials, variance_of_trials),
                                n=len(returns), skew=skew, kurt=kurt)


def percentile_rank(value: float, sample: list[float]) -> float:
    """Share of `sample` at or below `value`."""
    return sum(1 for s in sample if s <= value) / len(sample)


def rolling_growth(values: list[float], window: int) -> list[float]:
    """Growth over every stretch of `window` steps."""
    return [values[i + window] / values[i] - 1.0 for i in range(len(values) - window)]
