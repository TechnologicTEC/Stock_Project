"""
What the bars would miss (research/workstreams/phase_2/bars_power.py): the arithmetic, on made-up series. No recorded
figure is read here.
"""
from __future__ import annotations

import math

import numpy as np
import pytest

from research.workstreams.phase_2 import bars_power as power


def test_with_no_true_ic_the_chance_is_half_the_bars_level():
    """The control: at a true IC of 0 a 5% two-sided bar is cleared on the predicted side 2.5% of the time."""
    from research.lab import stats

    assert power.chance(0.0, sd=0.15, n=90, bar=stats.students_t_bar(89)) == pytest.approx(0.025, abs=1e-9)


def test_the_chance_is_what_drawing_months_gives():
    rng = np.random.default_rng(1)
    x = 0.03 + 0.15 * rng.standard_normal((40_000, 90))
    t = x.mean(axis=1) / (x.std(axis=1, ddof=1) / math.sqrt(90))

    assert power.chance(0.03, sd=0.15, n=90, bar=2.2) == pytest.approx((t > 2.2).mean(), abs=0.01)


def test_the_ic_a_chance_needs_gives_that_chance_back():
    ic = power.ic_needed(0.8, sd=0.15, n=90, bar=2.2)

    assert power.chance(ic, sd=0.15, n=90, bar=2.2) == pytest.approx(0.8, abs=1e-6)


def _entry(corr: float = 0.5, n: int = 96) -> dict:
    rng = np.random.default_rng(2)
    a = rng.standard_normal(n)
    b = corr * a + math.sqrt(1 - corr ** 2) * rng.standard_normal(n)
    days = [f"{2016 + (m // 12)}-{m % 12 + 1:02d}-01" for m in range(n)]
    one = lambda x: {"by_date": dict(zip(days, x)), "sd": float(np.std(x, ddof=1)), "n": n,  # noqa: E731
                     "students_5": 1.985, "noise_5": 2.2, "students_half": 2.87, "noise_half": 3.2}
    return {"id": "MADE-UP", "sp500": one(0.15 * a), "sp400": one(0.12 * b)}


def test_both_bars_means_the_higher_of_the_two():
    entry = _entry()

    assert power.bar_of(entry["sp500"], "A") == 2.2 and power.bar_of(entry["sp500"], "B") == 3.2
    entry["sp500"]["noise_half"] = 2.5
    assert power.bar_of(entry["sp500"], "B") == 2.87


def test_the_drawn_months_agree_with_the_formula_and_the_rules_are_harder_than_the_bars():
    entry = _entry()

    got = power.drawn(entry, [0.0, 0.03], draws=20_000, seed=5)

    for ic in (0.0, 0.03):
        assert got[ic]["bar_A"] == pytest.approx(power.chance(ic, sd=entry["sp500"]["sd"], n=96, bar=2.2), abs=0.012)
        assert got[ic]["bar_B"] == pytest.approx(power.chance(ic, sd=entry["sp500"]["sd"], n=96, bar=3.2), abs=0.012)
        assert got[ic]["rule_A"] <= got[ic]["bar_A"] and got[ic]["rule_B"] <= got[ic]["bar_B"]
    assert got[0.03]["rule_A"] > got[0.0]["rule_A"]


def test_a_true_ic_that_is_very_large_passes_everything():
    """The control for the rules: they can be passed."""
    got = power.drawn(_entry(), [0.5], draws=500, seed=5)[0.5]

    assert (got["bar_A"], got["bar_B"], got["rule_A"], got["rule_B"]) == (1.0, 1.0, 1.0, 1.0)


def test_the_recorded_months_drawn_in_blocks_are_centred_on_the_true_ic():
    entry = _entry()
    for index in ("sp500", "sp400"):                                        # a recorded mean that must not leak into the answer
        entry[index]["by_date"] = {day: x + 0.4 for day, x in entry[index]["by_date"].items()}

    got = power.resampled(entry, [0.0, 0.5], draws=2_000, seed=5)

    assert got[0.0]["bar_A"] < 0.06 and got[0.5]["bar_A"] == 1.0


def test_two_indexes_with_other_months_are_refused():
    entry = _entry()
    entry["sp400"]["by_date"].pop("2016-01-01")

    with pytest.raises(ValueError, match="months"):
        power.drawn(entry, [0.0], draws=10, seed=1)


def test_the_fdr_steps_bar_for_a_lone_discovery():
    """Benjamini-Hochberg at 10% over 54 tests: one that stands alone needs a p of 0.10 / 54."""
    from research.lab import stats

    bar = power.lone_fdr_bar(n=90, tests=54)

    assert stats.students_p(bar, 89) == pytest.approx(0.10 / 54, rel=1e-9)


def test_a_recorded_t_that_does_not_come_back_stops_the_run():
    entry = _entry()["sp500"]
    good = {**entry, "t": power.t_of(list(entry["by_date"].values()))}

    power.check_recorded("X", good)
    with pytest.raises(ValueError, match="does not come back"):
        power.check_recorded("X", {**good, "t": good["t"] + 0.01})
