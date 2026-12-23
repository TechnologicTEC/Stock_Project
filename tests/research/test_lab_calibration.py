"""
The features the lab's own gate checks are run with (registry phase-1.yaml,
P1-G3 and P1-G7): 400 random features, drawn once from the registered seed in
an order written down before any number is drawn, and a planted lookahead.

What must hold: the draw is one generator's, the plain block first and the
sticky block after it, and does not depend on who is a member when; the
direct path that counts the 400 gives exactly the harness's own mean IC, t
and Newey-West t; a count is judged against the registered range; and the
planted feature is the next month's return mixed with noise.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

from research.lab import calendar, calibration, harness, loader, returns
from research.lab.features import interface

DAYS = list(pd.bdate_range("2022-06-01", "2025-06-30").date)
NAMES = [f"N{i:02d}" for i in range(40)]
REGISTRY = Path(__file__).resolve().parents[2] / "research" / "registry" / "phase-1.yaml"


def _closes(seed: int = 11) -> dict[str, pd.Series]:
    rng = np.random.default_rng(seed)
    return {key: pd.Series(100.0 * np.exp(np.cumsum(rng.normal(0.0, 0.02, len(DAYS)))), index=DAYS) for key in NAMES}


CLOSES = _closes()


class _Source:
    def name(self, key, as_of, entry):
        return loader.hand_over(key=key, ticker=key, as_of=as_of, cik=None, pit={}, closes=CLOSES[key], raw=CLOSES[key].to_dict(),
                                splits=[], profile=("Tech", None, key))


def _load_name(key: str) -> list[dict]:
    return [{"closes": CLOSES[key], "ends": "end of the bars", "link": None, "piece": "first", "why": ""}]


def _months(first: str, count: int) -> list[calendar.Month]:
    return calendar.month_grid(DAYS, first=first)[:count]


MONTHS = _months("2023-06", 12)                          # June 2023 to May 2024: the last twelve validation months
LABELS = [month.label for month in MONTHS]
# a name that is a member in some months only: the draw must not move with it
MEMBERS = {month.label: (NAMES[:-1] if n % 3 == 0 else NAMES) for n, month in enumerate(MONTHS)}


def _config(**changes) -> harness.Config:
    panel = interface.Panel(_Source(), MONTHS, MEMBERS, universe="sp500")
    given = dict(panel=panel, months=MONTHS, trading_days=DAYS, purpose="existing_score", horizons=(21, 63), load_name=_load_name,
                 run={"note": "a test"})
    given.update(changes)
    return harness.Config(**given)


@pytest.fixture(autouse=True)
def _a_gates_feature_stands_for_one_of_the_existing_scores_own(monkeypatch):
    """SINCE 12 DEC 2026 (the owner's point 3a) the harness runs a new feature only from its registry entry, with the
    entry's sign and seed. The gates' features (random numbers with no predicted sign, the planted lookahead) have no
    such entry: the gates ran before the rule, and their scripts stay as records. The three tests here that hold the
    direct path to the harness's own report make the harness's run under "existing_score", and this lets a gate's
    feature stand for one of the existing score's own. The returns are the same under either purpose on these
    months (none is in the lockbox). The rule itself is tested in test_lab_harness_registry.py."""
    from research.lab.features import existing

    monkeypatch.setattr(existing, "is_own", lambda feature: True)


def _gate(gate_id: str) -> dict:
    data = yaml.safe_load(REGISTRY.read_text(encoding="utf-8"))
    return next(entry for entry in data["gates"] if entry["id"] == gate_id)


# --- what is registered -----------------------------------------------------------------------------------

def test_the_seed_the_number_of_features_and_the_range_are_the_registered_ones():
    gate = _gate("P1-G7")

    assert str(calibration.SEED) in gate["seed"]
    assert f"{calibration.N_FEATURES} random features" in gate["check"]
    assert f"{calibration.ACCEPTED[0]} to {calibration.ACCEPTED[1]} of the {calibration.N_FEATURES}" in gate["accepted_range"]
    assert (calibration.SEED, calibration.N_FEATURES, calibration.ACCEPTED) == (20261204, 400, (12, 29))


# --- the draw ---------------------------------------------------------------------------------------------

def test_one_generator_draws_the_plain_block_first_and_the_sticky_block_after_it():
    drawn = calibration.draw(5, 3, LABELS, MEMBERS)

    rng = np.random.default_rng(5)
    plain = rng.standard_normal((3, len(LABELS), len(NAMES)))
    sticky = rng.standard_normal((3, len(NAMES)))
    assert drawn.labels == tuple(LABELS) and drawn.names == tuple(NAMES)
    assert np.array_equal(drawn.plain, plain) and np.array_equal(drawn.sticky, sticky)


def test_the_same_seed_gives_the_same_numbers_and_another_seed_gives_others():
    one, again, other = calibration.draw(5, 2, LABELS, MEMBERS), calibration.draw(5, 2, LABELS, MEMBERS), calibration.draw(6, 2, LABELS, MEMBERS)

    assert np.array_equal(one.plain, again.plain) and np.array_equal(one.sticky, again.sticky)
    assert not np.array_equal(one.plain, other.plain)


def test_the_names_are_every_key_of_the_months_in_sorted_order_whenever_each_is_a_member():
    members = {"2023-06": ["B", "A"], "2023-07": ["C", "A"]}

    drawn = calibration.draw(1, 2, ["2023-06", "2023-07"], members)

    assert drawn.names == ("A", "B", "C")
    assert drawn.plain.shape == (2, 2, 3) and drawn.sticky.shape == (2, 3)


def test_the_months_must_be_in_calendar_order_and_each_given_once():
    with pytest.raises(ValueError, match="calendar order"):
        calibration.draw(1, 2, ["2023-07", "2023-06"], {"2023-06": ["A"], "2023-07": ["A"]})
    with pytest.raises(ValueError, match="calendar order"):
        calibration.draw(1, 2, ["2023-06", "2023-06"], {"2023-06": ["A"]})


# --- the features -------------------------------------------------------------------------------------------

def test_a_plain_feature_hands_each_member_its_own_number_for_the_month_and_nothing_for_anyone_else():
    drawn = calibration.draw(5, 3, LABELS, MEMBERS)
    panel = interface.Panel(_Source(), MONTHS, MEMBERS, universe="sp500")
    feature = calibration.feature(drawn, "plain", 2)

    first, second = feature.values(panel.at(MONTHS[0].as_of)), feature.values(panel.at(MONTHS[1].as_of))

    assert list(first.index) == NAMES[:-1] and list(second.index) == NAMES            # the last name is no member in the first month
    assert list(first) == list(drawn.plain[2, 0, :-1]) and list(second) == list(drawn.plain[2, 1, :])
    assert feature.label.id == "P1-G7-PLAIN-002" and feature.label.expected_sign is None


def test_a_sticky_feature_gives_a_name_one_number_in_every_month():
    drawn = calibration.draw(5, 3, LABELS, MEMBERS)
    panel = interface.Panel(_Source(), MONTHS, MEMBERS, universe="sp500")
    feature = calibration.feature(drawn, "sticky", 1)

    by_month = [feature.values(panel.at(month.as_of)) for month in MONTHS]

    assert all(list(found[NAMES[:-1]]) == list(drawn.sticky[1, :-1]) for found in by_month)
    assert list(by_month[1].index) == NAMES and by_month[1]["N39"] == drawn.sticky[1, -1]


def test_a_month_that_was_not_drawn_and_a_kind_that_is_not_one_are_errors():
    drawn = calibration.draw(5, 3, LABELS[:6], MEMBERS)
    panel = interface.Panel(_Source(), MONTHS, MEMBERS, universe="sp500")

    with pytest.raises(KeyError, match="was not drawn"):
        calibration.feature(drawn, "plain", 0).values(panel.at(MONTHS[8].as_of))
    with pytest.raises(ValueError, match="plain or sticky"):
        calibration.feature(drawn, "noisy", 0)


# --- the returns of the months that count, and the direct path ---------------------------------------------

def test_the_returns_table_holds_the_months_that_count_at_a_hold_and_says_what_was_dropped():
    at_21, dropped_21 = calibration.returns_table(MEMBERS, MONTHS, DAYS, 21, _load_name, universe="sp500", purpose="new_feature")
    at_63, dropped_63 = calibration.returns_table(MEMBERS, MONTHS, DAYS, 63, _load_name, universe="sp500", purpose="new_feature")

    assert sorted(set(at_21["month"])) == LABELS and dropped_21 == {}
    assert sorted(set(at_63["month"])) == LABELS[:-2] and dropped_63 == {"crosses into lockbox": 2}     # April and May 2024
    assert len(at_21) == sum(len(MEMBERS[label]) for label in LABELS)
    one = at_21[(at_21["month"] == LABELS[0]) & (at_21["key"] == "N03")].iloc[0]
    door = returns.forward_return(_load_name("N03"), MONTHS[0].entry, 21, DAYS, universe="sp500", purpose="new_feature")
    assert one["date"] == MONTHS[0].entry and one["ret"] == pytest.approx(door["return_pct"])


def test_the_direct_path_gives_the_harnesss_own_mean_ic_t_and_newey_west_t():
    drawn = calibration.draw(5, 3, LABELS, MEMBERS)

    for kind in calibration.KINDS:
        report = harness.evaluate(calibration.feature(drawn, kind, 1), _config())
        for horizon in (21, 63):
            table, _ = calibration.returns_table(MEMBERS, MONTHS, DAYS, horizon, _load_name, universe="sp500", purpose="new_feature")
            direct = calibration.summaries(drawn, kind, table, step=21, horizon=horizon)[1]
            through = report["by_horizon"][horizon]["ic"]
            assert direct["n_dates"] == through["n_dates"] == (12 if horizon == 21 else 10)
            for part in ("mean", "sd", "t", "t_bar", "n_dates_eff", "t_newey_west"):
                assert direct[part] == pytest.approx(through[part], abs=1e-12), (kind, horizon, part)
            if horizon == 21:
                # Since gate P1-G8 passed (8 Dec 2026) the harness's verdict is by BOTH bars, and this run names no
                # noise seed: so its report gives no verdict. The direct path keeps the raw comparison with the
                # Student's bar, which is what the calibration counted.
                assert (through["significant"], through["significant_newey_west"], through["verdict"]) == (None, None, "no verdict: no noise bar")
                assert direct["significant"] == (abs(direct["t"]) > direct["t_bar"]) and direct["significant_newey_west"] in (True, False)
            else:
                # The owner, 8 Dec 2026: a hold longer than the step is not calibrated, so the harness's REPORT gives
                # no verdict there. The direct path keeps the raw comparison: the calibration counts it.
                assert (through["significant"], through["significant_newey_west"], through["calibration"]) == (None, None, "not calibrated")
                assert direct["significant"] in (True, False) and direct["significant_newey_west"] in (True, False)
            assert direct["newey_west_lag"] == (0 if horizon == 21 else 2)


def test_the_direct_path_of_the_remedy_gives_the_harnesss_own_figures_at_a_long_hold():
    # The second calibration run counts the remedy for a long hold (the owner, 8 Dec 2026): the dates whose holds do
    # not overlap, from the window's first month. It reads the raw verdict; the harness's report keeps it blank.
    drawn = calibration.draw(5, 3, LABELS, MEMBERS)

    for kind in calibration.KINDS:
        report = harness.evaluate(calibration.feature(drawn, kind, 2), _config(horizons=(21, 63, 126)))
        for horizon in (63, 126):
            table, _ = calibration.returns_table(MEMBERS, MONTHS, DAYS, horizon, _load_name, universe="sp500", purpose="new_feature")
            direct = calibration.non_overlapping(drawn, kind, table, first_month=LABELS[0], step=21, horizon=horizon)[2]
            through = report["by_horizon"][horizon]["ic"]["non_overlapping"]
            assert (direct["every"], direct["first_month"]) == (through["every"], through["first_month"]) == (horizon // 21, "2023-06")
            for mine, theirs in zip(direct["by_offset"], through["by_offset"]):
                assert (mine["n_dates"], mine["dates"]) == (theirs["n_dates"], theirs["dates"])
                for part in ("mean", "sd", "t", "t_bar"):
                    assert mine[part] == pytest.approx(theirs[part], abs=1e-12), (kind, horizon, part)
            assert direct["by_offset"][0]["significant"] in (True, False) and through["by_offset"][0]["significant"] is None
    assert calibration.non_overlapping(drawn, "plain", table, first_month=LABELS[0], step=21, horizon=126)[0]["by_offset"][0]["n_dates"] >= 2
    with pytest.raises(ValueError, match="plain or sticky"):
        calibration.non_overlapping(drawn, "loud", table, first_month=LABELS[0], step=21, horizon=126)


def test_the_direct_path_gives_one_summary_for_each_feature():
    drawn = calibration.draw(5, 3, LABELS, MEMBERS)
    table, _ = calibration.returns_table(MEMBERS, MONTHS, DAYS, 21, _load_name, universe="sp500", purpose="new_feature")

    found = calibration.summaries(drawn, "plain", table, step=21, horizon=21)

    assert len(found) == 3 and len({round(one["mean"], 12) for one in found}) == 3


# --- the counts ---------------------------------------------------------------------------------------------

def test_a_count_is_of_the_features_that_clear_the_bar_by_each_t():
    found = [{"significant": True, "significant_newey_west": False}, {"significant": True, "significant_newey_west": True},
             {"significant": False, "significant_newey_west": False}]

    assert calibration.counts(found) == {"features": 3, "platform_t": 2, "newey_west_t": 1}


@pytest.mark.parametrize("count, inside", [(11, False), (12, True), (20, True), (29, True), (30, False)])
def test_a_count_is_inside_the_range_from_12_to_29_both_ends_included(count, inside):
    assert calibration.inside(count) is inside


# --- the planted lookahead (P1-G3) ---------------------------------------------------------------------------

def _ahead() -> dict:
    table, _ = calibration.returns_table(MEMBERS, MONTHS, DAYS, 21, _load_name, universe="sp500", purpose="new_feature")
    return {(row.month, row.key): row.ret for row in table.itertuples()}


def test_the_planted_feature_is_the_next_months_return_plus_noise_scaled_to_the_months_own_spread():
    ahead = _ahead()
    panel = interface.Panel(_Source(), MONTHS, MEMBERS, universe="sp500")
    view = panel.at(MONTHS[1].as_of)

    with_none = calibration.planted(ahead, noise_multiple=0.0, seed=3).values(view)
    mixed = calibration.planted(ahead, noise_multiple=3.0, seed=3).values(view)
    again = calibration.planted(ahead, noise_multiple=3.0, seed=3).values(view)

    exact = pd.Series({key: ahead[(MONTHS[1].label, key)] for key in NAMES})
    assert list(with_none.index) == NAMES and list(with_none) == pytest.approx(list(exact))
    assert list(mixed) == list(again)                                             # a month's noise is the same whenever it is asked
    noise = mixed - exact
    assert 1.5 * exact.std(ddof=1) < noise.std(ddof=1) < 4.5 * exact.std(ddof=1)  # 40 draws at three times the month's spread


def test_a_name_with_no_return_has_no_planted_value():
    ahead = _ahead()
    ahead[(MONTHS[1].label, "N05")] = None
    panel = interface.Panel(_Source(), MONTHS, MEMBERS, universe="sp500")

    found = calibration.planted(ahead, noise_multiple=3.0, seed=3).values(panel.at(MONTHS[1].as_of))

    assert pd.isna(found["N05"]) and found.drop("N05").notna().all()


def test_the_planted_feature_trips_the_harnesss_alarm():
    report = harness.evaluate(calibration.planted(_ahead(), noise_multiple=3.0, seed=3), _config(horizons=(21,)))

    assert abs(report["by_horizon"][21]["ic"]["mean"]) >= 0.10
    assert report["alarm"]["tripped"] is True and report["may_be_recorded_as_tested"] is False
