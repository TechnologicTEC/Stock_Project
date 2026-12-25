"""WS-02's power script (research/workstreams/ws_02/power.py): the method is WS-06's review's, so on WS-06's own reports it gives
that review's committed figures again; each entry is held to the higher of its two bars at its own tier; and the words the
findings report may use of a chance are settled here, before any chance is known."""
from __future__ import annotations

import json

import numpy as np
import pytest

from research.workstreams.ws_02 import power

ROOT = power.ROOT


def _review_of_ws06() -> dict:
    return json.loads((ROOT / "research/reviews/ws_06/results/power_check.json").read_text(encoding="utf-8"))["each"]


def _ic(months, *, bars=(1.98, 2.3), tier_b=(2.87, 3.3)) -> dict:
    """A report's headline block, as the harness writes it, on made-up months."""
    months = np.asarray(months, dtype="float64")
    t = float(months.mean() / (months.std(ddof=1) / len(months) ** 0.5))
    return {"by_date": {f"{2016 + k // 12}-{k % 12 + 1:02d}-01": float(x) for k, x in enumerate(months)}, "n_dates": len(months),
            "both_bars": {"t": t, "students_bar": bars[0], "noise_bar": bars[1]}, "tier_b": {"students_bar": tier_b[0], "noise_bar": tier_b[1]}}


@pytest.mark.parametrize("name", ["WS06-REV1M", "WS06-LOWVOL", "WS06-BOLL", "WS06-RESMOM"])
def test_on_ws06s_reports_it_gives_the_reviews_own_figures(name):
    theirs = _review_of_ws06()[name]
    ic = json.loads((ROOT / f"research/workstreams/ws_06/results/{name}_sp500.json").read_text(encoding="utf-8"))["by_horizon"]["21"]["ic"]
    mine = power.of_one_row(ic, theirs["tier"], np.random.default_rng(1))
    assert mine["bar"] == theirs[f"bar_{theirs['tier']}"] and mine["months"] == theirs["months"]
    for true_ic in ("0.01", "0.02", "0.03", "0.05"):
        assert mine["by_formula"][true_ic] == pytest.approx(theirs["formula"][true_ic][theirs["tier"]], abs=1e-9)
        # two runs of 20,000 draws with different seeds: about half a point apart at most
        assert mine["by_recorded_months"][true_ic] == pytest.approx(theirs["recorded_months"]["circular blocks of 6"][true_ic][theirs["tier"]], abs=0.015)
    assert mine["true_ic_for_a_chance_of"]["80%"] == pytest.approx(theirs["ic_needed"][f"80% {theirs['tier']}"], abs=1e-8)


def test_the_bar_is_the_higher_of_the_two_at_the_rows_own_tier():
    ic = _ic(np.random.default_rng(5).normal(0.0, 0.1, 101))
    assert power.of_one_row(ic, "A", np.random.default_rng(1))["bar"] == 2.3
    assert power.of_one_row(ic, "B", np.random.default_rng(1))["bar"] == 3.3
    higher_students = _ic(np.random.default_rng(5).normal(0.0, 0.1, 101), bars=(1.98, 1.5))
    assert power.of_one_row(higher_students, "A", np.random.default_rng(1))["bar"] == 1.98


def test_the_mean_that_was_measured_does_not_move_a_chance():
    """The chance is asked of a supposed true IC: only the spread, the order of the months and the bars go in."""
    months = np.random.default_rng(5).normal(0.0, 0.1, 101)
    one, other = (power.of_one_row(_ic(x), "A", np.random.default_rng(1)) for x in (months, months + 0.04))
    for what in ("by_formula", "by_recorded_months"):
        assert one[what] == pytest.approx(other[what], abs=1e-3)


def test_a_t_that_does_not_come_back_from_the_months_is_an_error():
    ic = _ic(np.random.default_rng(5).normal(0.0, 0.1, 101))
    ic["both_bars"]["t"] += 0.01
    with pytest.raises(ValueError, match="does not come back"):
        power.of_one_row(ic, "A", np.random.default_rng(1))


@pytest.mark.parametrize("by_formula, by_recorded_months, word", [
    (0.95, 0.95, "ruled out"), (0.99, 0.949, "neither"), (0.949, 0.99, "neither"), (0.499, 0.499, "mostly missed"),
    (0.499, 0.5, "neither"), (0.5, 0.499, "neither"), (0.7, 0.7, "neither"), (0.01, 0.0, "mostly missed")])
def test_a_word_is_earned_by_both_ways_of_working_it_out(by_formula, by_recorded_months, word):
    assert power.word_for(by_formula, by_recorded_months) == word


def test_every_entry_is_there_with_its_registered_tier_and_the_sp400_for_tier_b_alone():
    assert list(power.entries()) == [f"WS02-{name}" for name in ("GPA", "NOA", "INVCH", "PACC", "ACCR", "CFOA", "DGPA", "ALL")]
    assert "".join(power.entries().values()) == "AAAAABBB"
