"""
Research statistics. Thin wrappers over the engine's own (per-date rank IC, the
effective number of independent dates, Student's t), plus the two things the
engine has no committed code for: a paired per-date comparison, and returns by
score group.
"""
from __future__ import annotations

from datetime import date, timedelta

import pytest

from engine import screener_validation as validation
from research.lab0 import stats


def _points(day: date, scores: list[float], returns: list[float], factor: list[float] | None = None) -> list[dict]:
    factor = factor or scores
    return [{"date": day, "ticker": f"T{i:02d}", "score": s, "forward_return_pct": r,
             "factors": {"valuation": f}} for i, (s, r, f) in enumerate(zip(scores, returns, factor))]


D1, D2, D3 = date(2024, 1, 1), date(2024, 1, 31), date(2024, 3, 1)
UP = list(range(1, 21))                    # 20 names, scores 1..20
SAME = [float(x) for x in UP]              # returns in the same order: IC +1
REVERSED = [float(x) for x in reversed(UP)]  # IC -1


def test_ic_by_date_keeps_each_date_with_its_ic_and_matches_the_engine():
    points = _points(D1, UP, SAME) + _points(D2, UP, REVERSED)

    by_date = stats.ic_by_date(points)

    assert by_date == {D1: pytest.approx(1.0), D2: pytest.approx(-1.0)}
    assert list(by_date.values()) == pytest.approx(validation.per_date_ics(points))


def test_a_date_with_too_few_names_has_no_ic_rather_than_a_noisy_one():
    points = _points(D1, UP, SAME) + _points(D2, UP[:19], SAME[:19])

    assert list(stats.ic_by_date(points)) == [D1]


def test_ic_by_date_can_use_one_factor():
    points = _points(D1, UP, SAME, factor=[float(x) for x in reversed(UP)])

    assert stats.ic_by_date(points, factor="valuation") == {D1: pytest.approx(-1.0)}


def test_summary_uses_the_engines_effective_dates_and_students_t_bar():
    # 40 non-overlapping dates with ICs alternating 0.10 and 0.02: mean 0.06,
    # sample sd 0.040509..., t = 0.06 / (0.040509 / sqrt(40)) = 9.367
    ics = {date(2020, 1, 1) + timedelta(days=30 * i): (0.10 if i % 2 == 0 else 0.02) for i in range(40)}

    s = stats.summarise(ics, step_days=30, horizon_days=30)

    assert s["n_dates"] == 40 and s["n_dates_eff"] == pytest.approx(40.0)
    assert s["mean"] == pytest.approx(0.06)
    assert s["t_stat"] == pytest.approx(9.367, abs=0.001)
    assert s["t_bar"] == pytest.approx(2.0227, abs=0.001)       # Student's t, 39 df, two-sided 5%
    assert s["hit_rate"] == 1.0 and s["significant"] is True


def test_overlapping_returns_shrink_the_effective_dates_and_the_t():
    ics = {date(2020, 1, 1) + timedelta(days=30 * i): (0.10 if i % 2 == 0 else 0.02) for i in range(40)}

    s = stats.summarise(ics, step_days=30, horizon_days=91)

    assert s["n_dates_eff"] == pytest.approx(40 * 30 / 91)      # 13.19
    assert s["t_stat"] == pytest.approx(9.367 * (30 / 91) ** 0.5, abs=0.001)     # 5.378
    assert s["t_bar"] == pytest.approx(2.176, abs=0.005)        # 12.19 df


def test_a_paired_comparison_uses_only_dates_both_sides_have():
    a = {D1: 0.05, D2: 0.07, D3: 0.01}
    b = {D1: 0.03, D2: 0.04, date(2024, 4, 1): 0.99}

    paired = stats.paired(a, b, step_days=30, horizon_days=30)

    assert paired["n_dates"] == 2
    assert paired["mean_a"] == pytest.approx(0.06) and paired["mean_b"] == pytest.approx(0.035)
    assert paired["mean"] == pytest.approx(0.025)               # mean of (0.02, 0.03)
    assert paired["only_a"] == 1 and paired["only_b"] == 1


def test_a_paired_difference_can_be_significant_when_the_two_levels_are_not():
    """The point of pairing: two noisy IC series that move together differ by a
    steady amount. Each alone has a huge spread; the difference has almost none."""
    days = [date(2020, 1, 1) + timedelta(days=30 * i) for i in range(30)]
    a = {d: (0.30 if i % 2 == 0 else -0.26) for i, d in enumerate(days)}        # mean 0.02, wild
    b = {d: a[d] - (0.012 if i % 3 == 0 else 0.008) for i, d in enumerate(days)}

    alone = stats.summarise(a, step_days=30, horizon_days=30)
    paired = stats.paired(a, b, step_days=30, horizon_days=30)

    assert alone["significant"] is False
    assert paired["mean"] == pytest.approx(0.009333, abs=1e-5)
    assert paired["significant"] is True


def test_group_returns_are_excess_over_the_equal_weight_universe_per_date():
    # scores 1..20, returns equal to the score: the top fifth (17..20) averages
    # 18.5, the universe 10.5, the bottom fifth (1..4) 2.5
    points = _points(D1, UP, SAME) + _points(D2, UP, SAME)

    g = stats.group_returns(points, groups=5)

    assert g["universe_mean_return"] == pytest.approx(10.5)
    assert g["top_minus_universe"] == pytest.approx(8.0)
    assert g["bottom_minus_universe"] == pytest.approx(-8.0)
    assert g["top_minus_bottom"] == pytest.approx(16.0)
    assert g["n_dates"] == 2


# --- sector-neutral and incremental views (registry WS00-F1, WS00-F2) ----------

from datetime import date as _date  # noqa: E402

DAY = _date(2024, 1, 31)


def _pt(key, sector, score, ret, **factors):
    return {"date": DAY, "ticker": key, "sector": sector, "score": score, "forward_return_pct": ret,
            "factors": factors}


def test_sector_neutral_ranks_the_score_and_demeans_the_return_inside_each_sector():
    points = [_pt(f"T{i}", "Tech", 10.0 * (i + 1), float(i + 1)) for i in range(5)]

    got, left_out = stats.sector_neutral(points)

    assert [p["score"] for p in got] == [0.0, 0.25, 0.5, 0.75, 1.0]
    assert [p["forward_return_pct"] for p in got] == [-2.0, -1.0, 0.0, 1.0, 2.0]
    assert left_out == 0 and [p["ticker"] for p in got] == [f"T{i}" for i in range(5)]


def test_sector_neutral_removes_a_gap_that_is_only_between_sectors():
    # Tech scores high and returns high, Utilities low and low; inside each sector the
    # score says nothing (returns alternate). Raw IC is strongly positive, neutral is not.
    tech = [_pt(f"T{i}", "Tech", 80.0 + i, 10.0 + (1 if i % 2 else -1)) for i in range(12)]
    util = [_pt(f"U{i}", "Utilities", 20.0 + i, -10.0 + (1 if i % 2 else -1)) for i in range(12)]

    raw = stats.ic_by_date(tech + util)[DAY]
    neutral = stats.ic_by_date(stats.sector_neutral(tech + util)[0])[DAY]

    assert raw > 0.7 and abs(neutral) < 0.2


def test_sector_neutral_leaves_out_small_groups_and_counts_them():
    points = ([_pt(f"T{i}", "Tech", float(i), float(i)) for i in range(5)]
              + [_pt(f"E{i}", "Energy", float(i), float(i)) for i in range(4)])

    got, left_out = stats.sector_neutral(points, min_group=5)

    assert {p["ticker"][0] for p in got} == {"T"} and left_out == 4


def test_sector_neutral_can_rank_one_factor_instead_of_the_composite():
    points = [_pt(f"T{i}", "Tech", 50.0, float(i), valuation=float(10 - i)) for i in range(5)]

    got, _ = stats.sector_neutral(points, factor="valuation")

    assert [p["score"] for p in got] == [1.0, 0.75, 0.5, 0.25, 0.0]


def test_sector_neutral_gives_tied_scores_the_same_rank_and_skips_missing_ones():
    points = [_pt("A", "Tech", 1.0, 0.0), _pt("B", "Tech", 1.0, 0.0), _pt("C", "Tech", 2.0, 0.0),
              _pt("D", "Tech", 3.0, 0.0), _pt("E", "Tech", 4.0, 0.0), _pt("F", "Tech", None, 0.0),
              _pt("G", "Tech", 5.0, None)]

    got, left_out = stats.sector_neutral(points)

    assert [p["ticker"] for p in got] == ["A", "B", "C", "D", "E"] and left_out == 0
    assert got[0]["score"] == got[1]["score"] == 0.125          # ranks 1 and 2 shared: (1.5 - 1) / 4


def test_residual_points_remove_what_the_other_factors_already_say():
    # momentum's rank is exactly valuation's rank: nothing is left of it.
    points = [_pt(f"N{i}", "Tech", 50.0, float(i), valuation=float(i), momentum=float(i) * 3 + 1,
                  growth=float((i * 7) % 5)) for i in range(10)]

    got = stats.residual_points(points, "momentum", ["valuation", "growth"])

    assert len(got) == 10 and all(abs(p["score"]) < 1e-9 for p in got)


def test_residuals_are_uncorrelated_with_the_other_factors_ranks():
    import pandas as pd

    values = [3, 9, 1, 7, 5, 8, 2, 6, 4, 0]
    points = [_pt(f"N{i}", "Tech", 50.0, float(i), valuation=float(i), momentum=float(values[i]))
              for i in range(10)]

    got = stats.residual_points(points, "momentum", ["valuation"])

    residual = pd.Series([p["score"] for p in got])
    valuation_rank = pd.Series([float(i) for i in range(10)]).rank()
    assert abs(residual.mean()) < 1e-9 and abs(residual.corr(valuation_rank)) < 1e-9
    assert residual.abs().max() > 1.0                                  # something is left


def test_residual_points_use_only_names_with_every_factor():
    points = [_pt(f"N{i}", "Tech", 50.0, float(i), valuation=float(i), momentum=float((i * 3) % 7))
              for i in range(8)]
    points.append(_pt("GAP", "Tech", 50.0, 1.0, valuation=None, momentum=2.0))
    points.append(_pt("GAP2", "Tech", 50.0, 1.0, valuation=2.0))

    got = stats.residual_points(points, "momentum", ["valuation"])

    assert sorted(p["ticker"] for p in got) == [f"N{i}" for i in range(8)]
