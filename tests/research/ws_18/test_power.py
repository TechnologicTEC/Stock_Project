"""WS-18's two scripts on size: power.py (what each test could see) and left_possible.py (what each result leaves possible). Both take WS-02's methods and words unchanged, so on WS-02's own
committed reports they give WS-02's committed figures again. No entry is run and no return is read here."""
from __future__ import annotations

import json
import math

import numpy as np
import pytest

from research.workstreams.ws_18 import left_possible, power

ROOT = power.ROOT
THREE = ["WS18-RDM", "WS18-OCFP", "WS18-ALL"]
TRUE = ("0.01", "0.02", "0.03", "0.05")


def _file(path: str) -> dict:
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def _report(name: str, index: str = "sp500") -> dict:
    return _file(f"research/workstreams/{name[:4].lower()[:2]}_{name[2:4]}/results/{name}_{index}.json")


# --- what each test could see ------------------------------------------------------------------------------

def test_every_entry_is_there_with_its_registered_tier():
    assert list(power.entries()) == THREE and "".join(power.entries().values()) == "AAB"


@pytest.mark.parametrize("name, tier", [("WS02-NOA", "A"), ("WS02-ACCR", "A"), ("WS02-ALL", "B")])
def test_on_ws02s_reports_it_gives_ws02s_own_figures(name, tier):
    theirs = _file("research/workstreams/ws_02/results/power.json")["each"][name]["sp500"]
    mine = power.of_one_row(_report(name)["by_horizon"]["21"]["ic"], tier, np.random.default_rng(1))
    assert mine["bar"] == theirs["bar"] and mine["by_formula"] == pytest.approx(theirs["by_formula"], abs=1e-9)
    assert mine["by_recorded_months"] == pytest.approx(theirs["by_recorded_months"], abs=0.015)      # two runs of 20,000 draws, another seed
    assert mine["true_ic_for_a_chance_of"] == pytest.approx(theirs["true_ic_for_a_chance_of"], abs=1e-8)


def test_the_words_are_ws02s():
    from research.workstreams.ws_02 import power as theirs

    assert power.of_one_row is theirs.of_one_row and (power.SURE, power.MOSTLY_MISSED) == (theirs.RULED_OUT, theirs.MOSTLY_MISSED) == (0.95, 0.50)


def test_worked_out_gives_each_entry_at_its_tier_and_the_sp400_for_tier_b_alone():
    each = power.worked_out()
    assert list(each) == THREE
    for name in THREE:
        judged = _report(name)["verdict_at_the_registered_tier"]
        assert each[name]["sp500"]["bar"] == max(judged["students_bar"], judged["noise_bar"])
        assert (each[name]["sp400_at_5_percent"] is None) == (each[name]["tier"] == "A")
    bars = _report("WS18-ALL", "sp400")["by_horizon"]["21"]["ic"]["both_bars"]
    assert each["WS18-ALL"]["sp400_at_5_percent"]["bar"] == max(bars["students_bar"], bars["noise_bar"])


# --- what each result leaves possible ------------------------------------------------------------------------

@pytest.mark.parametrize("index", ["sp500", "sp400"])
@pytest.mark.parametrize("name", ["WS02-NOA", "WS02-ALL"])
def test_on_ws02s_reports_it_gives_the_reviews_own_intervals(name, index):
    theirs = _file("research/reviews/ws_02/results/left_possible.json")["each"][name][index]
    mine = left_possible.of_one(*left_possible.read(_report(name, index)), np.random.default_rng(1), at_once=8)
    for level, their_level in ((left_possible.ALONE, "95%"), (left_possible.AT_ONCE, "all eight at once")):
        for way in ("by_students_t", "by_the_noise_bars_width"):
            assert mine[level][way] == pytest.approx(theirs[their_level][way], abs=1e-12)
        assert mine[level]["by_blocks"] == pytest.approx(theirs[their_level]["by_blocks"], abs=0.002)      # drawn, with another seed
    assert mine["mean"] == pytest.approx(theirs["mean"], abs=1e-15)


def test_the_three_are_read_at_once_at_a_level_of_their_own():
    months = np.array([0.1, -0.1] * 50)
    noise = np.random.default_rng(3).standard_normal(20_000)
    one = left_possible.of_one(months, noise, 4_000, np.random.default_rng(1), at_once=3)
    from scipy import stats as st

    se = float(months.std(ddof=1)) / math.sqrt(100)
    assert one[left_possible.ALONE]["by_students_t"][1] == pytest.approx(float(st.t.ppf(0.975, 99)) * se, abs=1e-12)
    assert one[left_possible.AT_ONCE]["by_students_t"][1] == pytest.approx(float(st.t.ppf(1 - 0.05 / 6, 99)) * se, abs=1e-12)


def test_the_words_say_where_a_size_lies_by_all_three_ways():
    one = {left_possible.ALONE: {"by_students_t": [0.0, 0.02], "by_the_noise_bars_width": [0.0, 0.04], "by_blocks": [0.0, 0.01]}}
    assert [left_possible.word(one, left_possible.ALONE, size) for size in (0.01, 0.03, 0.05)] == ["inside", "at the edge", "outside"]


def test_a_report_whose_t_does_not_come_back_from_its_months_is_an_error():
    report = _report("WS18-RDM")
    report["by_horizon"]["21"]["ic"]["both_bars"]["t"] += 0.01
    with pytest.raises(ValueError, match="does not come back"):
        left_possible.read(report)


def test_the_noise_bar_is_made_again_and_must_be_the_reports():
    report = _report("WS18-RDM")
    report["by_horizon"]["21"]["ic"]["both_bars"]["noise_bar"] += 0.01
    with pytest.raises(ValueError, match="noise bar"):
        left_possible.read(report)
