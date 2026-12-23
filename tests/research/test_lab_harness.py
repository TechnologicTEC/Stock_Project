"""
The harness (plan task 2.15): `evaluate(feature, config)` gives every metric
of PROGRAM.md Section 6.2 as one report, written as JSON and Markdown.

What it must refuse: a new feature on a lockbox month (gate check P1-G5), any
month entered before 1 September 2021 while the one-time test has no result
(P1-G6), and a feature that reads past its day (P1-G4). What it must flag: a
mean rank IC of 0.10 or more (P1-G3), stamped "suspect: treat as a bug until
explained".

SINCE 12 DEC 2026 (the owner's point 3a) a new feature runs from its registry
entry: under purpose "new_feature" the harness takes the noise seed and the
tier from the entry and refuses a seed, a Tier B switch or a size of noise
passed by hand. This file describes the report's figures with settings a run
passes by hand (a seed, no seed, a Tier B switch, a feature with no predicted
sign). Those are now the other purposes' only. So the runs here are made
under "existing_score", and each test's made-up feature STANDS FOR one of
the existing score's own (the fixture below says so to the harness). The
registry rule, and what "new_feature" refuses, are tested in
test_lab_harness_registry.py, on a made-up registry asked of real git.
"""
from __future__ import annotations

import json
from datetime import date

import numpy as np
import pandas as pd
import pytest

from research.lab import calendar, harness, loader, locks, returns, stats
from research.lab.features import existing, interface

DAYS = list(pd.bdate_range("2022-06-01", "2025-06-30").date)
NAMES = [f"N{i:02d}" for i in range(40)]
SECTORS = {key: ("Tech" if i < 20 else "Utilities") for i, key in enumerate(NAMES)}


def _closes(seed: int = 7) -> dict[str, pd.Series]:
    rng = np.random.default_rng(seed)
    return {key: pd.Series(100.0 * np.exp(np.cumsum(rng.normal(0.0, 0.02, len(DAYS)))), index=DAYS) for key in NAMES}


CLOSES = _closes()


class _Source:
    def name(self, key, as_of, entry):
        return loader.hand_over(key=key, ticker=key, as_of=as_of, cik=None, pit={}, closes=CLOSES[key], raw=CLOSES[key].to_dict(),
                                splits=[], profile=(SECTORS[key], None, key))


def _months(first: str, count: int) -> list[calendar.Month]:
    return calendar.month_grid(DAYS, first=first)[:count]


def _config(months, **changes) -> harness.Config:
    panel = interface.Panel(_Source(), months, {month.label: NAMES for month in months}, universe="sp500")
    given = dict(panel=panel, months=months, trading_days=DAYS, purpose="existing_score", horizons=(21, 63),
                 load_name=lambda key: [{"closes": CLOSES[key], "ends": "end of the bars", "link": None, "piece": "first", "why": ""}],
                 sectors={(month.label, key): SECTORS[key] for month in months for key in NAMES},
                 market_caps={(month.label, key): float(i + 1) * 1e9 for month in months for i, key in enumerate(NAMES)},
                 spy_closes=CLOSES["N00"], run={"note": "a test"})
    given.update(changes)
    return harness.Config(**given)


def _label(name: str = "TEST") -> interface.Label:
    return interface.Label(id=name, workstream="ws-00", inputs=("prices",), lag_rule="the close of the as-of day", expected_sign=1,
                           literature_ref="none")


def _noise(seed: int = 3) -> interface.Feature:
    rng = np.random.default_rng(seed)
    return interface.Feature(_label("NOISE"), lambda view, as_of: pd.Series(rng.normal(size=len(view.keys())), index=view.keys()))


def _forward(months, horizon: int = 21) -> dict:
    """{(month label, key): the return over the hold}, straight from the returns door."""
    out = {}
    for month in months:
        for key in NAMES:
            got = returns.forward_return([{"closes": CLOSES[key], "ends": "end of the bars", "link": None}], month.entry, horizon, DAYS,
                                         universe="sp500", purpose="new_feature")
            out[(month.label, key)] = got["return_pct"]
    return out


def _planted(months) -> interface.Feature:
    """Built from the NEXT month's return, mixed with noise: what a lookahead bug looks like."""
    ahead = _forward(months)
    rng = np.random.default_rng(5)
    return interface.Feature(_label("PLANTED"), lambda view, as_of: pd.Series(
        {key: ahead[(view.month.label, key)] + rng.normal(0.0, 6.0) for key in view.keys()}))


VALIDATION = _months("2023-01", 8)

# What the module ships, read before any test changes it.
SHIPPED = {"both_bars": harness.BOTH_BARS_ON, "the_fixed_offsets_verdict": harness.NON_OVERLAPPING_VERDICT_ON,
           "the_rows_noise_bars": getattr(harness, "ROW_BARS_ON", None), "tier_b": getattr(harness, "TIER_B_ON", None)}


@pytest.fixture(autouse=True)
def _both_switches_off_unless_a_test_switches_one_on(monkeypatch):
    """Most tests in this file describe the report with both switches off, as it was before gate P1-G8 passed
    (8 Dec 2026). A test of the rule now in force switches it on for itself, and
    test_both_bars_are_switched_on_since_gate_p1_g8_passed checks what the module ships. The rows' noise bars
    (11 Dec 2026) have a switch of their own, off here unless a test switches it on."""
    monkeypatch.setattr(harness, "BOTH_BARS_ON", False)
    monkeypatch.setattr(harness, "NON_OVERLAPPING_VERDICT_ON", False)
    monkeypatch.setattr(harness, "ROW_BARS_ON", False, raising=False)
    monkeypatch.setattr(harness, "TIER_B_ON", False, raising=False)


@pytest.fixture(autouse=True)
def _every_feature_of_this_file_stands_for_one_of_the_existing_scores_own(monkeypatch):
    """The runs of this file are made under "existing_score" (see the module's docstring), which accepts only the
    features research.lab.features.existing has made. The made-up features here stand for those. What the harness
    does with a feature that is NOT one of them is tested, without this, in test_lab_harness_registry.py."""
    monkeypatch.setattr(existing, "is_own", lambda feature: True)


def test_both_bars_are_switched_on_since_gate_p1_g8_passed():
    """The owner, 8 Dec 2026: "Once P1-G8 passes, both bars become the harness's rule for every verdict." The switch
    is tied to the registry: it is on, and the gate's entry reads PASSES."""
    from pathlib import Path

    import yaml

    registry = yaml.safe_load((Path(__file__).resolve().parents[2] / "research" / "registry" / "phase-1.yaml").read_text(encoding="utf-8"))
    gate = [entry for entry in registry["checks_added_after_registration"] if entry["id"] == "P1-G8"][0]

    assert gate["status"].startswith("tested") and gate["status"].endswith("PASSES") and gate["result"].startswith("PASSES")
    assert (SHIPPED["both_bars"], SHIPPED["the_fixed_offsets_verdict"]) == (True, True)


# --- the report --------------------------------------------------------------------------------------------

def test_the_report_holds_every_metric_of_section_6_2_for_each_holding_period():
    report = harness.evaluate(_noise(), _config(VALIDATION))

    assert report["feature"]["id"] == "NOISE" and report["universe"] == "sp500" and report["purpose"] == "existing_score"
    assert sorted(report["by_horizon"]) == [21, 63]
    one = report["by_horizon"][21]
    for metric in ("ic", "quintiles", "top_quintile", "incremental", "by_three_year_block", "by_sector", "by_market_direction",
                   "by_split", "sector_neutral", "size_neutral", "months"):
        assert metric in one, metric
    for metric in ("ic_decay", "turnover", "coverage", "factor_exposure", "alarm", "may_be_recorded_as_tested"):
        assert metric in report, metric
    assert one["ic"]["n_dates"] == 8 and one["ic"]["t_bar"] > 1.96
    assert report["ic_decay"] == {21: one["ic"]["mean"], 63: report["by_horizon"][63]["ic"]["mean"]}
    assert report["coverage"]["all"] == {"names": 320, "with_a_value": 320, "pct": 100.0}
    assert report["factor_exposure"] == {"computed": False, "why": "no factor file"}


def test_the_ic_in_the_report_is_the_rank_ic_of_the_features_values_and_the_doors_returns():
    months = VALIDATION[:2]
    values = {(month.label, key): float(i * (1 if n == 0 else -1)) for n, month in enumerate(months) for i, key in enumerate(NAMES)}
    feature = interface.Feature(_label(), lambda view, as_of: pd.Series({key: values[(view.month.label, key)] for key in view.keys()}))
    ahead = _forward(months)

    report = harness.evaluate(feature, _config(months, horizons=(21,)))

    by_hand = [stats.rank_ic([values[(month.label, key)] for key in NAMES], [ahead[(month.label, key)] for key in NAMES]) for month in months]
    assert report["by_horizon"][21]["ic"]["mean"] == pytest.approx(sum(by_hand) / 2)
    assert list(report["by_horizon"][21]["ic"]["by_date"].values()) == pytest.approx(by_hand)


# --- a hold longer than the step is not calibrated (the owner, 8 Dec 2026) ----------------------------------------
#
# Gate P1-G7 did not pass at 63 trading days. "Until it is settled, any figure at a hold longer than 21
# trading days is reported with both t's, marked "not calibrated", with no verdict."

def _summaries_in(found) -> list[dict]:
    """Every summary of a per-date series anywhere inside one holding period's part of a report."""
    if not isinstance(found, dict):
        return []
    here = [found] if "t_newey_west" in found else []
    return here + [one for inner in found.values() for one in _summaries_in(inner)]


def test_a_hold_longer_than_the_step_carries_both_ts_is_marked_not_calibrated_and_gets_no_verdict():
    report = harness.evaluate(_noise(), _config(VALIDATION, controls={"other": _noise(9)}))

    long = _summaries_in(report["by_horizon"][63])
    assert len(long) > 8                                             # the IC, and every stability, neutral and incremental figure
    assert report["by_horizon"][63]["ic"]["t"] is not None and report["by_horizon"][63]["ic"]["t_newey_west"] is not None
    for one in long:
        assert one["calibration"] == "not calibrated"
        assert one["significant"] is None and one["significant_newey_west"] is None
    assert report["calibration"]["not_calibrated_holds"] == [63]
    assert "P1-G7" in report["calibration"]["why"]


def test_a_hold_of_one_step_keeps_its_verdict():
    report = harness.evaluate(_noise(), _config(VALIDATION))

    for one in _summaries_in(report["by_horizon"][21]):
        assert "calibration" not in one
        assert one["significant"] in (True, False) and one["significant_newey_west"] in (True, False)


# THE TWO OVERLAPPING t's LEAVE THE WRITTEN REPORT (the owner, 8 Dec 2026, later: "Take the platform's t and the
# Newey-West t at long holds out of the report; keep them in the result files only."). The bar they were held
# to goes with them. The result file is not changed.

def _cells(row: str) -> list[str]:
    return [cell.strip() for cell in row.strip().strip("|").split("|")]


def test_the_markdown_leaves_the_two_overlapping_ts_and_their_bar_out_at_a_long_hold():
    report = harness.evaluate(_noise(), _config(VALIDATION))
    text = harness.markdown(report)

    rows = [line for line in text.splitlines() if line.startswith("| 63 trading days |") or line.startswith("| 21 trading days |")]
    head = _cells(harness._HEADLINE_HEAD.splitlines()[0])           # the headline's table has its own head (14 Dec, item 8)
    short, long = dict(zip(head, _cells(rows[0]))), dict(zip(head, _cells(rows[1])))
    assert short["t"] not in ("left out", "-") and short["Newey-West t"] != "left out" and short["Clears the bar"] in ("yes", "no")
    assert (long["t"], long["Newey-West t"], long["Bar (Student's t)"], long["Clears the bar"]) == ("left out", "left out", "left out", "no verdict")
    assert long["Mean IC"] == f"{report['by_horizon'][63]['ic']['mean']:+.4f}" and long["Dates"] == str(report["by_horizon"][63]["ic"]["n_dates"])
    assert f"{report['by_horizon'][63]['ic']['t']:.2f}" not in rows[1] and f"{report['by_horizon'][63]['ic']['t_newey_west']:.2f}" not in rows[1]
    assert "At 63 trading days the platform's t and the Newey-West t are left out of this report" in text and "result file" in text
    stability = text.split("### 63 trading days")[1].split("## 9. Coverage")[0]          # the stability tables of the long hold
    assert "| yes |" not in stability and "| no |" not in stability
    rows = [line for line in stability.splitlines() if line.startswith("| ") and "Mean IC" not in line]
    assert len(rows) >= 5 and all(_cells(line)[2:4] == ["left out", "left out"] and _cells(line)[-1] == "no verdict" for line in rows)


def test_the_incremental_figure_at_a_long_hold_leaves_both_ts_out_of_its_sentence():
    text = harness.markdown(harness.evaluate(_noise(), _config(VALIDATION, controls={"other": _noise(9)})))

    short, long = [line for line in text.splitlines() if ", beyond other: mean IC" in line]
    assert short.startswith("21 trading days") and "Newey-West t" in short and "left out" not in short
    assert long.startswith("63 trading days") and "(t " not in long and "bar " not in long
    assert long.endswith("dates; the platform's t and the Newey-West t are left out: they are in the result file).")


def test_the_result_file_keeps_both_ts_and_their_bar_at_a_long_hold(tmp_path):
    report = harness.evaluate(_noise(), _config(VALIDATION))

    json_path, md_path = harness.write(report, tmp_path, "noise")

    saved = json.loads(json_path.read_text(encoding="utf-8"))["by_horizon"]["63"]["ic"]
    assert saved["t"] == pytest.approx(report["by_horizon"][63]["ic"]["t"]) and saved["t_newey_west"] is not None and saved["t_bar"] is not None
    assert saved["calibration"] == "not calibrated" and saved["significant"] is None
    assert "are left out of this report" in md_path.read_text(encoding="utf-8")


# --- the remedy at a long hold: only dates whose holds do not overlap (the owner, 8 Dec 2026) ---------------------
#
# "At 63 and 126 trading days: only dates whose holds do not overlap. The offset is fixed now, before any
# result: holds that start in the window's first month. The other offsets are shown beside it, with no verdict
# from them. ... At 252 trading days: figures only." The verdict stays blank until the second calibration run
# has passed and the owner has said so.

def test_a_long_holds_figures_carry_the_dates_whose_holds_do_not_overlap_from_the_windows_first_month():
    report = harness.evaluate(_noise(), _config(VALIDATION, controls={"other": _noise(9)}))

    part = report["by_horizon"][63]
    block = part["ic"]["non_overlapping"]
    direct = stats.non_overlapping(part["ic"]["by_date"], first_month="2023-01", step=21, horizon=63)
    assert (block["every"], block["first_month"], block["fixed_offset"], block["t_given"]) == (3, VALIDATION[0].label, 0, True)
    assert [one["n_dates"] for one in block["by_offset"]] == [3, 3, 2]             # Jan Apr Jul; Feb May Aug; Mar Jun
    for got, want in zip(block["by_offset"], direct["by_offset"]):
        assert {key: got[key] for key in ("offset", "first_month", "n_dates", "dates", "mean", "sd", "t", "t_bar")} == \
               {key: want[key] for key in ("offset", "first_month", "n_dates", "dates", "mean", "sd", "t", "t_bar")}
    for other in (part["incremental"]["ic"], part["sector_neutral"]["ic"], part["size_neutral"]["ic"], *part["by_sector"].values()):
        assert other["non_overlapping"]["first_month"] == "2023-01" and other["non_overlapping"]["every"] == 3
    assert "non_overlapping" not in report["by_horizon"][21]["ic"]                   # holds of one step do not overlap


def test_with_both_switches_off_the_fixed_offsets_verdict_is_blank():
    block = harness.evaluate(_noise(), _config(VALIDATION))["by_horizon"][63]["ic"]["non_overlapping"]

    fixed = block["by_offset"][0]
    assert fixed["t"] is not None and fixed["t_bar"] == pytest.approx(4.3027, abs=5e-5)   # 3 dates: 2 degrees of freedom
    assert fixed["significant"] is None and block["calibration"] == "not calibrated"


def test_switched_on_only_the_fixed_offset_has_a_verdict_and_the_overlapping_ts_still_have_none(monkeypatch):
    monkeypatch.setattr(harness, "NON_OVERLAPPING_VERDICT_ON", True)

    part = harness.evaluate(_noise(), _config(VALIDATION))["by_horizon"][63]

    block = part["ic"]["non_overlapping"]
    assert block["by_offset"][0]["significant"] in (True, False) and "calibration" not in block
    assert all(other["significant"] is None and other["t_bar"] is None for other in block["by_offset"][1:])
    assert (part["ic"]["significant"], part["ic"]["significant_newey_west"], part["ic"]["calibration"]) == (None, None, "not calibrated")


def test_at_252_days_the_report_gives_the_mean_ic_at_each_offset_and_no_t():
    months = _months("2023-01", 17)                                                  # January 2023 to May 2024
    report = harness.evaluate(_noise(), _config(months, horizons=(21, 252)))

    block = report["by_horizon"][252]["ic"]["non_overlapping"]
    assert block["every"] == 12 and block["t_given"] is False and len(block["by_offset"]) == 12
    assert all(one["t"] is None and one["t_bar"] is None and one["significant"] is None for one in block["by_offset"])
    assert block["by_offset"][0]["n_dates"] >= 1 and block["by_offset"][0]["mean"] is not None


def _remedy_rows(text: str, hold: int) -> list[str]:
    """The rows of one hold in the remedy's own table of a report's Markdown."""
    section = text.split("### Dates whose holds do not overlap")[1].split("Months that count at each holding period")[0]
    return [line for line in section.splitlines() if line.startswith(f"| {hold} | ")]


def test_the_markdown_shows_every_offset_and_takes_a_verdict_from_none_but_the_fixed_one(monkeypatch):
    text = harness.markdown(harness.evaluate(_noise(), _config(VALIDATION)))

    assert "the window's first month, 2023-01" in text
    rows = _remedy_rows(text, 63)
    assert [row.split(" | ")[1] for row in rows] == ["0 (fixed)", "1", "2"]
    assert rows[0].endswith("| not calibrated |") and all(row.endswith("| no verdict |") for row in rows[1:])
    assert all(row.split(" | ")[6] == "-" for row in rows[1:])                       # no bar is held against the other offsets

    monkeypatch.setattr(harness, "NON_OVERLAPPING_VERDICT_ON", True)
    on = _remedy_rows(harness.markdown(harness.evaluate(_noise(), _config(VALIDATION))), 63)
    assert on[0].endswith(("| yes |", "| no |")) and all(row.endswith("| no verdict |") for row in on[1:])


def test_the_markdown_at_252_days_has_no_t_and_says_figures_only():
    text = harness.markdown(harness.evaluate(_noise(), _config(_months("2023-01", 17), horizons=(21, 252))))

    rows = _remedy_rows(text, 252)
    assert len(rows) == 12 and all(row.split(" | ")[5] == "-" and row.endswith("| figures only |") for row in rows)


def test_the_offsets_table_names_the_first_month_that_has_a_value():
    """The owner, 23 Dec 2026, his ruling 18 on WS-06's places. A feature with no value in the window's first two months."""
    late = {month.as_of for month in VALIDATION[:2]}
    noise = _noise()
    feature = interface.Feature(_label("LATE"), lambda view, as_of: noise.compute(view, as_of) * (float("nan") if as_of in late else 1.0))

    text = harness.markdown(harness.evaluate(feature, _config(VALIDATION)))

    rows = _remedy_rows(text, 63)
    assert [row.split(" | ")[2] for row in rows] == ["2023-04", "2023-05", "2023-03"]
    assert "| First month with a value |" in text and "Its first month" not in text
    assert f"The fixed offset is 0: the window's first month, {VALIDATION[0].label}" in text         # the offset does not move


def test_a_report_with_the_remedy_in_it_can_be_written(tmp_path):
    report = harness.evaluate(_noise(), _config(VALIDATION))

    json_path, _ = harness.write(report, tmp_path, "noise")

    saved = json.loads(json_path.read_text(encoding="utf-8"))
    assert saved["by_horizon"]["63"]["ic"]["non_overlapping"]["by_offset"][0]["dates"][0] == str(VALIDATION[0].entry)


# --- equal values at the edge of a fifth (the owner, 23 Dec 2026, his ruling 2 on WS-06's places) ------------------
# "Ties: change no figure. The report says in how many months equal values cross the edge of a fifth."

def _yes_or_no() -> interface.Feature:
    """1 for the first half of the names, 0 for the rest: only the ticker parts the names of one value."""
    return interface.Feature(_label("YES-OR-NO"), lambda view, as_of: pd.Series(
        [float(i < len(NAMES) // 2) for i in range(len(NAMES))], index=NAMES))


def test_the_report_says_in_how_many_months_equal_values_cross_the_edge_of_a_fifth():
    report = harness.evaluate(_yes_or_no(), _config(VALIDATION))
    months, long = len(VALIDATION), report["by_horizon"][63]["quintiles"]["n_dates"]

    assert report["by_horizon"][21]["ties"] == {"n_dates": months, "any_edge": months, "top_edge": months}
    assert report["by_horizon"][63]["ties"] == {"n_dates": long, "any_edge": long, "top_edge": long}
    assert report["turnover"]["ties"] == {"n_dates": months, "any_edge": months, "top_edge": months}
    text = harness.markdown(report)
    fifths, turned = text.split("## 3. Quintile")[1].split("\n## 4")[0], text.split("## 6. Turnover")[1].split("\n## 7")[0]
    assert (f"Months in which equal values cross the edge of a fifth: at 21 trading days {months} of {months} (the top fifth's edge: {months}); "
            f"at 63 trading days {long} of {long} (the top fifth's edge: {long}).") in fifths
    assert "in order by ticker" in fifths
    assert f"Months in which equal values cross the edge of the top fifth: {months} of {months}." in turned


def test_a_feature_with_no_two_values_alike_reads_nought_and_no_figure_moves():
    report = harness.evaluate(_noise(), _config(VALIDATION))
    months = len(VALIDATION)

    assert report["by_horizon"][21]["ties"] == {"n_dates": months, "any_edge": 0, "top_edge": 0}
    text = harness.markdown(report)
    assert f"at 21 trading days 0 of {months} (the top fifth's edge: 0)" in text
    assert "in order by ticker" not in text                                          # nothing was decided by the ticker
    assert f"Months in which equal values cross the edge of the top fifth: 0 of {months}." in text


# --- both bars: the Student's bar and the noise bar (the owner, 8 Dec 2026; gate P1-G8) ---------------------------
#
# "At every hold that gets a verdict, the composite must clear BOTH the exact Student's t bar and the t that 5%
# of that noise clears ... Once P1-G8 passes, both bars become the harness's rule for every verdict." The lead's
# reading (registry phase-1.yaml, both_bars_become_the_harnesss_rule): a verdict is given only where there is a
# noise bar; the harness makes one for the headline IC at each hold that gets a verdict; the noise takes a value
# only where the feature has one; every other row keeps its t and its Student's bar and has no verdict.

NOISE = dict(noise_seed=41, noise_blocks=2, noise_block=5)         # 10 sticky noise features: enough to test the wiring


def _returns_table(months, horizon: int, members: dict | None = None) -> pd.DataFrame:
    """The returns of one hold as the placebo functions take them, straight from the returns door."""
    ahead = _forward(months, horizon)
    return pd.DataFrame([{"month": month.label, "date": month.entry, "key": key, "ret": ahead[(month.label, key)]}
                         for month in months for key in (members[month.label] if members else NAMES)])


def test_with_the_switch_off_a_noise_seed_changes_nothing(monkeypatch):
    monkeypatch.setattr(harness, "BOTH_BARS_ON", False)

    plain = harness.evaluate(_noise(), _config(VALIDATION))
    seeded = harness.evaluate(_noise(), _config(VALIDATION, **NOISE))

    assert "both_bars" not in seeded["by_horizon"][21]["ic"] and "verdict" not in seeded["by_horizon"][21]["ic"]
    assert seeded["by_horizon"][21]["ic"]["significant"] == plain["by_horizon"][21]["ic"]["significant"]
    assert seeded["calibration"]["both_bars"]["on"] is False


def test_switched_on_the_headline_ic_is_held_to_both_bars_and_the_noise_bar_is_the_placebos_own(monkeypatch):
    from research.lab import placebo

    monkeypatch.setattr(harness, "BOTH_BARS_ON", True)

    report = harness.evaluate(_noise(), _config(VALIDATION, **NOISE))

    labels = [month.label for month in VALIDATION]
    ts = placebo.sticky_ts(41, labels, {label: NAMES for label in labels}, _returns_table(VALIDATION, 21), first_month=labels[0],
                           step=21, horizon=21, blocks=2, block=5, path=harness.NOISE_PATH)     # the path the harness uses (P1-C4)
    ic = report["by_horizon"][21]["ic"]
    assert ic["both_bars"] == {**placebo.judged(ic["t"], ic["t_bar"], ts), "seed": 41}
    assert ic["both_bars"]["noise_features"] == 10 and ic["both_bars"]["noise_bar"] is not None
    assert ic["significant"] is ic["both_bars"]["clears_both"] and ic["significant_newey_west"] is ic["both_bars"]["clears_both"]
    assert report["calibration"]["both_bars"]["on"] is True and "P1-G8" in report["calibration"]["both_bars"]["why"]


def test_switched_on_a_t_above_the_students_bar_and_under_the_noise_bar_does_not_clear(monkeypatch):
    from research.lab import placebo

    monkeypatch.setattr(harness, "BOTH_BARS_ON", True)
    monkeypatch.setattr(placebo, "sticky_ts", lambda *args, **kwargs: [50.0, -60.0, 70.0, 80.0])     # a noise bar no real t reaches

    ic = harness.evaluate(_planted(VALIDATION), _config(VALIDATION, horizons=(21,), **NOISE))["by_horizon"][21]["ic"]

    assert abs(ic["t"]) > ic["t_bar"]                                     # the feature is built from the return: far above the Student's bar
    assert ic["both_bars"]["noise_bar"] > abs(ic["t"]) and ic["significant"] is False


def test_switched_on_the_fixed_offset_at_a_long_hold_is_held_to_both_bars_and_the_overlapping_ts_still_have_no_verdict(monkeypatch):
    from research.lab import placebo

    monkeypatch.setattr(harness, "BOTH_BARS_ON", True)

    part = harness.evaluate(_noise(), _config(VALIDATION, **NOISE))["by_horizon"][63]

    labels = [month.label for month in VALIDATION]
    counted = [month for month in VALIDATION if month.entry in part["ic"]["by_date"]]
    ts = placebo.sticky_ts(41, labels, {label: NAMES for label in labels}, _returns_table(counted, 63), first_month=labels[0],
                           step=21, horizon=63, blocks=2, block=5, path=harness.NOISE_PATH)
    block = part["ic"]["non_overlapping"]
    fixed = block["by_offset"][0]
    assert block["both_bars"] == {**placebo.judged(fixed["t"], fixed["t_bar"], ts), "seed": 41}
    assert fixed["significant"] is block["both_bars"]["clears_both"] and "calibration" not in block
    assert all(other["significant"] is None for other in block["by_offset"][1:])
    assert (part["ic"]["significant"], part["ic"]["significant_newey_west"], part["ic"]["calibration"]) == (None, None, "not calibrated")


def test_switched_on_every_row_with_no_noise_bar_keeps_its_t_and_has_no_verdict(monkeypatch):
    monkeypatch.setattr(harness, "BOTH_BARS_ON", True)

    report = harness.evaluate(_noise(), _config(VALIDATION, controls={"other": _noise(9)}, **NOISE))

    short = report["by_horizon"][21]
    others = [one for one in _summaries_in(short) if one is not short["ic"]]
    assert len(others) > 8                                               # every stability, neutral and incremental figure
    for one in others:
        assert one["significant"] is None and one["significant_newey_west"] is None and one["verdict"] == "no verdict: no noise bar"
        assert "both_bars" not in one
    assert any(one["t"] is not None and one["t_bar"] is not None for one in others)
    long = report["by_horizon"][63]
    for other in (long["incremental"]["ic"], long["sector_neutral"]["ic"], long["size_neutral"]["ic"], *long["by_sector"].values()):
        block = other["non_overlapping"]
        assert block["by_offset"][0]["significant"] is None and block["verdict"] == "no verdict: no noise bar" and "both_bars" not in block


def test_switched_on_with_no_noise_seed_nothing_has_a_verdict(monkeypatch):
    monkeypatch.setattr(harness, "BOTH_BARS_ON", True)

    report = harness.evaluate(_noise(), _config(VALIDATION))

    ic = report["by_horizon"][21]["ic"]
    assert ic["significant"] is None and ic["verdict"] == "no verdict: no noise bar" and "both_bars" not in ic
    block = report["by_horizon"][63]["ic"]["non_overlapping"]
    assert block["by_offset"][0]["significant"] is None and block["verdict"] == "no verdict: no noise bar"
    assert report["calibration"]["both_bars"]["seed"] is None


def test_switched_on_the_noise_takes_a_value_only_where_the_feature_has_one(monkeypatch):
    from research.lab import placebo

    monkeypatch.setattr(harness, "BOTH_BARS_ON", True)
    rng = np.random.default_rng(3)
    blank = set(NAMES[30:])                                              # ten names the feature never has a value for

    def compute(view, as_of):
        values = pd.Series(rng.normal(size=len(view.keys())), index=view.keys())
        values[[key for key in view.keys() if key in blank]] = np.nan
        return values

    report = harness.evaluate(interface.Feature(_label("PART"), compute), _config(VALIDATION, horizons=(21,), **NOISE))

    labels = [month.label for month in VALIDATION]
    members = {label: NAMES[:30] for label in labels}
    ts = placebo.sticky_ts(41, labels, members, _returns_table(VALIDATION, 21, members), first_month=labels[0], step=21, horizon=21,
                           blocks=2, block=5, path=harness.NOISE_PATH)
    ic = report["by_horizon"][21]["ic"]
    assert ic["both_bars"]["noise_bar"] == placebo.noise_bar(ts)["noise_bar"]
    assert report["coverage"]["all"]["with_a_value"] == 30 * len(VALIDATION)


def test_switched_on_a_hold_with_figures_only_has_no_noise_bar(monkeypatch):
    monkeypatch.setattr(harness, "BOTH_BARS_ON", True)

    report = harness.evaluate(_noise(), _config(_months("2023-01", 17), horizons=(21, 252), **NOISE))

    block = report["by_horizon"][252]["ic"]["non_overlapping"]
    assert "both_bars" not in block and all(one["significant"] is None for one in block["by_offset"])


def test_switched_on_the_markdown_shows_both_bars_the_t_and_the_share_of_noise_beyond_it(monkeypatch):
    monkeypatch.setattr(harness, "BOTH_BARS_ON", True)
    report = harness.evaluate(_noise(), _config(VALIDATION, **NOISE))

    text = harness.markdown(report)

    section = text.split("### Both bars")[1].split("\n## ")[0].split("\n### ")[0]
    rows = [line for line in section.splitlines() if line.startswith("| 21 |") or line.startswith("| 63 |")]
    assert len(rows) == 2
    head = _cells([line for line in section.splitlines() if line.startswith("| Holding period")][0])
    assert head == ["Holding period", "Judged on", "t", "Student's bar", "Noise bar", "Noise beyond the t", "Noise beyond the Student's bar",
                    "Noise features", "Clears both"]
    short = dict(zip(head, _cells(rows[0])))
    both = report["by_horizon"][21]["ic"]["both_bars"]
    assert short["t"] == f"{both['t']:.2f}" and short["Student's bar"] == f"{both['students_bar']:.2f}"
    assert short["Noise bar"].startswith(f"{both['noise_bar']:.2f}") and short["Clears both"] in ("yes", "no")
    assert short["Noise beyond the t"] == f"{100 * both['share_of_noise_beyond_the_t']:.2f}%" and short["Noise features"] == "10"
    assert dict(zip(head, _cells(rows[1])))["Judged on"].startswith("the fixed offset")
    ic_rows = [line for line in text.splitlines() if line.startswith("| 21 trading days |")]
    assert _cells(ic_rows[0])[-1] in ("yes", "no")                       # the headline row's verdict is by both bars
    stability = text.split("### 21 trading days")[1].split("### 63 trading days")[0]
    rows = [line for line in stability.splitlines() if line.startswith("| ") and "Mean IC" not in line]
    assert len(rows) >= 5 and all(_cells(line)[-1] == "no verdict: no noise bar" and _cells(line)[2] != "left out" for line in rows)
    assert _remedy_rows(text, 63)[0].endswith(("| yes |", "| no |"))


def test_switched_on_a_report_with_both_bars_can_be_written(monkeypatch, tmp_path):
    monkeypatch.setattr(harness, "BOTH_BARS_ON", True)
    report = harness.evaluate(_noise(), _config(VALIDATION, **NOISE))

    json_path, md_path = harness.write(report, tmp_path, "noise")

    saved = json.loads(json_path.read_text(encoding="utf-8"))
    assert saved["by_horizon"]["21"]["ic"]["both_bars"]["noise_bar"] == pytest.approx(report["by_horizon"][21]["ic"]["both_bars"]["noise_bar"])
    assert saved["by_horizon"]["63"]["ic"]["non_overlapping"]["both_bars"]["seed"] == 41
    assert "### Both bars" in md_path.read_text(encoding="utf-8")


# --- the alarm (P1-G3) -------------------------------------------------------------------------------------

def test_a_planted_lookahead_trips_the_alarm_and_cannot_be_recorded_as_tested():
    report = harness.evaluate(_planted(VALIDATION), _config(VALIDATION))

    assert abs(report["by_horizon"][21]["ic"]["mean"]) >= 0.10
    assert report["alarm"]["tripped"] is True and 21 in report["alarm"]["at"]
    assert report["stamp"] == "suspect: treat as a bug until explained"
    assert report["may_be_recorded_as_tested"] is False
    assert "suspect: treat as a bug until explained" in harness.markdown(report)


def test_noise_does_not_trip_the_alarm():
    report = harness.evaluate(_noise(), _config(VALIDATION))

    assert report["alarm"] == {"tripped": False, "at": []} and report["stamp"] is None
    assert report["may_be_recorded_as_tested"] is True


# --- the locks (P1-G5, P1-G6) and the structural guard (P1-G4) --------------------------------------------------

# A NEW FEATURE IS REFUSED ON A LOCKBOX MONTH BEFORE ANYTHING IS COMPUTED: that test moved on 12 Dec 2026 to
# test_lab_harness_registry.py (test_the_lockbox_is_still_refused_for_a_registered_feature), where a new feature is run as
# it now must be, from a registry entry and (since 14 Dec 2026) from the lab's own settings. The lock itself, purpose by
# purpose, is in test_lab_locks.py.

def test_a_made_up_feature_under_new_feature_is_refused_for_want_of_the_labs_own_settings(tmp_path):
    """What this file's own Configs meet under "new_feature": built by hand, so no run (the owner, 14 Dec 2026, 6.2: "Under
    "new_feature" a run's Config is exactly what run_settings makes"). Until that day they met the registry first."""
    asked = []
    feature = interface.Feature(_label(), lambda view, as_of: asked.append(as_of) or pd.Series(0.0, index=view.keys()))

    with pytest.raises(harness.NotTheLabsSettings, match="settings"):
        harness.evaluate(feature, _config(VALIDATION, purpose="new_feature", registry_folder=tmp_path, run=None))   # no stamp by hand (4.4)

    assert asked == []


def test_the_existing_score_is_not_refused_on_a_lockbox_month():
    report = harness.evaluate(_noise(), _config(_months("2024-06", 3), purpose="existing_score", horizons=(21,)))

    assert report["by_horizon"][21]["ic"]["n_dates"] == 3


def test_a_month_entered_before_september_2021_is_refused_while_the_one_time_test_has_no_result(tmp_path):
    early_days = list(pd.bdate_range("2021-05-03", "2022-06-30").date)
    months = calendar.month_grid(early_days, first="2021-08")[:2]
    registry = tmp_path / "ws-00.yaml"
    registry.write_text("pre_registered_for_phase_1:\n  - id: WS00-H2016\n    result: not run\n", encoding="utf-8")
    feature = interface.Feature(_label(), lambda view, as_of: pd.Series(0.0, index=view.keys()))

    with pytest.raises(locks.Locked, match="1 September 2021"):
        harness.evaluate(feature, _config(months, trading_days=early_days, purpose="existing_score", registry=registry))


def test_a_feature_that_reads_past_its_day_stops_the_run_with_an_error():
    later = VALIDATION[3].as_of
    leak = interface.Feature(_label("LEAK"), lambda view, as_of: pd.Series(
        {key: view.name(key, on=later).prices["close"].iloc[-1] for key in view.keys()}))

    with pytest.raises(interface.Lookahead):
        harness.evaluate(leak, _config(VALIDATION))


# --- the boundary rule ---------------------------------------------------------------------------------------

def test_a_hold_that_crosses_into_the_next_split_is_dropped_and_counted():
    months = _months("2024-03", 3)                                   # March, April, May 2024: the last validation months

    report = harness.evaluate(_noise(), _config(months, purpose="existing_score"))

    assert report["by_horizon"][21]["months"] == {"counted": 3, "dropped": {}}
    assert report["by_horizon"][63]["months"] == {"counted": 1, "dropped": {"crosses into lockbox": 2}}
    assert report["by_horizon"][63]["ic"]["n_dates"] == 1


# --- what a feature adds, and the neutral versions ---------------------------------------------------------------

def test_a_feature_that_is_its_own_control_adds_nothing():
    ahead = _forward(VALIDATION)                                     # the same values each time it is asked
    feature = interface.Feature(_label(), lambda view, as_of: pd.Series({key: ahead[(view.month.label, key)] for key in view.keys()}))

    report = harness.evaluate(feature, _config(VALIDATION, controls={"itself": feature}, horizons=(21,)))

    assert report["by_horizon"][21]["incremental"]["controls"] == ["itself"]
    assert report["by_horizon"][21]["incremental"]["ic"]["n_dates"] == 0     # a residual of nothing has no spread: no IC


def test_the_sector_neutral_and_size_neutral_versions_say_how_many_names_they_left_out():
    report = harness.evaluate(_noise(), _config(VALIDATION, horizons=(21,)))

    one = report["by_horizon"][21]
    assert one["sector_neutral"]["names_left_out"] == 0 and one["sector_neutral"]["ic"]["n_dates"] == 8
    assert one["size_neutral"]["names_left_out"] == 0 and one["size_neutral"]["ic"]["n_dates"] == 8
    assert sorted(one["by_sector"]) == ["Tech", "Utilities"]


# --- why a by-sector row is blank (project decision, 23 Dec 2026, on the fifth of WS-06's seven new places) --------

def _sectors_with(small: int) -> dict:
    """The last `small` names are Utilities, the rest Tech, in every month."""
    return {(month.label, key): ("Utilities" if i >= len(NAMES) - small else "Tech") for month in VALIDATION for i, key in enumerate(NAMES)}


def _stability(text: str, hold: int = 21) -> str:
    return text.split("## 8. Stability")[1].split(f"### {hold} trading days")[1].split("\n##")[0]


def test_a_sector_with_too_few_names_says_so_and_a_row_with_a_figure_says_nothing():
    report = harness.evaluate(_noise(), _config(VALIDATION, sectors=_sectors_with(5)))

    for hold in (21, 63):                                              # a hold whose t is left out has the same rows
        rows = report["by_horizon"][hold]["by_sector"]
        months = report["by_horizon"][hold]["months"]["counted"]
        assert rows["Utilities"]["mean"] is None
        assert rows["Utilities"]["why_blank"] == (f"in each of its {months} months fewer than 20 of its names have both a value and a return "
                                                  "(the most is 5)")
        assert rows["Tech"]["mean"] is not None and "why_blank" not in rows["Tech"]
    said = _stability(harness.markdown(report))
    assert "Blank because there is no rank IC: sector: Utilities: in each of its 8 months fewer than 20 of its names" in said
    assert "sector: Tech: " not in said


def test_a_sector_whose_names_all_have_one_value_says_that_and_not_that_it_is_small():
    rng = np.random.default_rng(3)
    feature = interface.Feature(_label(), lambda view, as_of: pd.Series(
        [float(rng.normal()) if i < 20 else 7.0 for i in range(len(NAMES))], index=NAMES))

    report = harness.evaluate(feature, _config(VALIDATION, horizons=(21,)))

    rows = report["by_horizon"][21]["by_sector"]
    assert rows["Utilities"]["why_blank"] == "in each of its 8 months its names all have the same value, so there is nothing to rank"
    assert "why_blank" not in rows["Tech"]
    assert "sector: Utilities: in each of its 8 months its names all have the same value" in _stability(harness.markdown(report))


def test_a_sector_blank_for_one_reason_in_some_months_and_another_in_the_rest_gives_both_with_their_counts():
    small = {month.label for month in VALIDATION[:3]}
    feature = interface.Feature(_label(), lambda view, as_of: pd.Series(
        [float(i) if i < 20 else np.nan if view.month.label in small and i < 30 else 7.0 for i in range(len(NAMES))], index=NAMES))

    report = harness.evaluate(feature, _config(VALIDATION, horizons=(21,)))

    assert report["by_horizon"][21]["by_sector"]["Utilities"]["why_blank"] == (
        "in 3 of its 8 months fewer than 20 of its names have both a value and a return (the most is 10); "
        "in 5 of its 8 months its names all have the same value, so there is nothing to rank")


def test_a_report_with_no_blank_sector_row_has_no_such_line():
    assert "Blank because" not in harness.markdown(harness.evaluate(_noise(), _config(VALIDATION, horizons=(21,))))


# --- known factors ------------------------------------------------------------------------------------------------

FACTOR_SOURCE = {"library": "the Kenneth French Data Library", "downloaded_utc": "2026-12-07T22:49:43+00:00",
                 "downloaded_nz": "8 December 2026, 11:49am NZ", "crsp_vintage": "202609",
                 "known_limit": "the Kenneth French Data Library revises past values when it rebuilds its files",
                 "files": [{"file": "made_up.zip", "downloaded_at_utc": "2026-12-07T22:49:43+00:00", "sha256": "0" * 64}]}


def test_exposure_is_fitted_on_the_factors_compounded_over_each_hold():
    factor_days = {day: {"Mkt-RF": 0.1} for day in DAYS}

    report = harness.evaluate(_noise(), _config(VALIDATION, factor_days=factor_days, factor_source=FACTOR_SOURCE, horizons=(21,)))

    got = report["factor_exposure"]
    assert got["computed"] is True and got["n_dates"] == 8 and list(got["betas"]) == ["Mkt-RF"]
    assert harness.compounded(factor_days, DAYS[0], DAYS[2]) == {"Mkt-RF": pytest.approx((1.001 ** 2 - 1) * 100)}
    assert got["source"] == FACTOR_SOURCE                                 # every report states where the factors came from, and when


def test_a_factor_table_given_with_no_download_date_is_refused_before_anything_is_computed():
    """The owner, 12 Dec 2026, session 3: "Every report states the download date, since the library revises past values: a
    known limit." So a run that hands the harness factors and no date for them is not made."""
    factor_days = {day: {"Mkt-RF": 0.1} for day in DAYS}
    asked = []
    rng = np.random.default_rng(3)
    feature = interface.Feature(_label("NOISE"), lambda view, as_of: asked.append(as_of) or pd.Series(rng.normal(size=len(view.keys())), index=view.keys()))

    for source in (None, {"library": "the Kenneth French Data Library"}):
        with pytest.raises(ValueError, match="download date"):
            harness.evaluate(feature, _config(VALIDATION, factor_days=factor_days, factor_source=source, horizons=(21,)))

    assert asked == []


def test_a_hold_with_a_trading_day_the_factor_table_lacks_is_an_error_not_a_shorter_hold():
    """`compounded` multiplies the days it is given. A day the table lacks would silently make a hold's factor return a
    shorter one, so it is refused, with the first such day."""
    entry = VALIDATION[2].entry
    inside = DAYS[DAYS.index(entry) + 5]                                  # a trading day inside the third month's hold
    factor_days = {day: {"Mkt-RF": 0.1} for day in DAYS if day != inside}

    with pytest.raises(ValueError, match=f"no row.*{inside.isoformat()}"):
        harness.evaluate(_noise(), _config(VALIDATION, factor_days=factor_days, factor_source=FACTOR_SOURCE, horizons=(21,)))


def test_the_written_report_states_the_download_date_and_the_known_limit():
    factor_days = {day: {"Mkt-RF": 0.1, "SMB": 0.05 * (i % 3)} for i, day in enumerate(DAYS)}
    report = harness.evaluate(_noise(), _config(VALIDATION, factor_days=factor_days, factor_source=FACTOR_SOURCE, horizons=(21,)))

    section = harness.markdown(report).split("## 10. Known factors")[1]

    assert "The factors are the Kenneth French Data Library's daily files, downloaded 8 December 2026, 11:49am NZ " \
           "(2026-12-07T22:49:43+00:00), made from the CRSP database of 202609." in section
    assert "A known limit: the Kenneth French Data Library revises past values when it rebuilds its files." in section


def test_a_report_made_with_no_factor_table_says_so_and_names_no_download():
    report = harness.evaluate(_noise(), _config(VALIDATION, horizons=(21,)))

    assert report["factor_exposure"] == {"computed": False, "why": "no factor file"}
    assert "downloaded" not in harness.markdown(report).split("## 10. Known factors")[1]


# --- the rows Section 6.4 judges (the owner, 11 Dec 2026) -----------------------------------------------------------------
# "the rows that get a noise bar and a verdict are exactly those PROGRAM's Tier A and Tier B rules judge; every other
# row is figures, no verdict." At the hold of one step: by split, discovery and validation ("has the predicted sign
# in discovery and validation"), and the incremental IC ("has positive incremental IC"). Each gets its own noise bar,
# from the same sticky noise features as the headline's, scored as the row is. Behind a switch of its own, which is
# on only once gate P1-G9 has passed.

def test_the_rows_noise_bars_follow_gate_p1_g9():
    """The switch is tied to the registry: it is on only where the gate's entry reads PASSES."""
    from pathlib import Path

    import yaml

    registry = yaml.safe_load((Path(__file__).resolve().parents[2] / "research" / "registry" / "phase-1.yaml").read_text(encoding="utf-8"))
    gate = [entry for entry in registry["checks_added_11_dec_2026_night"] if entry["id"] == "P1-G9"][0]
    passed = str(gate["status"]).startswith("tested") and str(gate["status"]).endswith("PASSES") and str(gate["result"]).startswith("PASSES")

    assert SHIPPED["the_rows_noise_bars"] is passed


def test_the_noise_path_follows_gate_check_p1_c4():
    """The faster path is used only where gate check P1-C4 reads PASSES; until then the exact path."""
    from pathlib import Path

    import yaml

    registry = yaml.safe_load((Path(__file__).resolve().parents[2] / "research" / "registry" / "phase-1.yaml").read_text(encoding="utf-8"))
    check = [entry for entry in registry["checks_added_11_dec_2026_night"] if entry["id"] == "P1-C4"][0]
    passed = str(check["status"]).startswith("tested") and str(check["status"]).endswith("PASSES") and str(check["result"]).startswith("PASSES")

    assert harness.NOISE_PATH == ("fast" if passed else "exact")


def _rows_on(monkeypatch) -> None:
    monkeypatch.setattr(harness, "BOTH_BARS_ON", True)
    monkeypatch.setattr(harness, "ROW_BARS_ON", True)


# OVERRULED ON 12 DEC 2026 (the owner: "Overruled on the split rows and the incremental row: where Section 6.4 judges a row
# by its sign, it is judged by its sign; the noise bar is shown beside it, no verdict from it. Where the section asks
# for a bar, both bars."). The three rows keep their own noise bar, as figures beside them; what is judged is the sign.

def _beside(t, bar, ts) -> dict:
    """What a sign row shows beside it: the figures of both bars, and no verdict from them."""
    from research.lab import placebo

    return {**{name: found for name, found in placebo.judged(t, bar, ts).items() if name != "clears_both"}, "seed": 41}


def test_switched_on_the_validation_row_and_the_incremental_row_are_judged_by_their_sign_with_their_bars_beside(monkeypatch):
    from research.lab import placebo

    _rows_on(monkeypatch)
    other = _noise(9)

    report = harness.evaluate(_noise(), _config(VALIDATION, controls={"other": other}, **NOISE))

    short = report["by_horizon"][21]
    labels = [month.label for month in VALIDATION]
    table = _returns_table(VALIDATION, 21)
    again = _noise(9)                                                     # the control's values again, drawn in the same order
    panel = interface.Panel(_Source(), VALIDATION, {month.label: NAMES for month in VALIDATION}, universe="sp500")
    held = {}
    for month in VALIDATION:
        values = again.values(panel.at(month.as_of))
        held.update({(month.label, key): values.get(key) for key in NAMES})
    table["control:other"] = [held[(month, key)] for month, key in zip(table["month"], table["key"])]
    split_of = {month.entry: "validation" for month in VALIDATION}
    want = placebo.sticky_row_ts(41, labels, {label: NAMES for label in labels}, table, step=21, horizon=21, group_of=split_of,
                                 groups=("validation",), controls=["control:other"], blocks=2, block=5, path=harness.NOISE_PATH)
    row = short["by_split"]["validation"]
    assert row["bars_beside"] == _beside(row["t"], row["t_bar"], want["group:validation"]) and "both_bars" not in row
    assert row["significant"] is None and row["significant_newey_west"] is None and row["verdict"] == harness.JUDGED_BY_ITS_SIGN
    assert row["sign"] == {"asks": harness.THE_PREDICTED_SIGN, "predicted_sign": 1, "mean": row["mean"], "holds": bool(row["mean"] > 0)}
    inc = short["incremental"]["ic"]
    assert inc["bars_beside"] == _beside(inc["t"], inc["t_bar"], want["incremental"]) and "both_bars" not in inc
    assert inc["significant"] is None and inc["significant_newey_west"] is None and inc["verdict"] == harness.JUDGED_BY_ITS_SIGN
    assert inc["sign"] == {"asks": harness.IN_THE_PREDICTED_DIRECTION, "predicted_sign": 1, "mean": inc["mean"], "holds": bool(inc["mean"] > 0)}
    ic = short["ic"]                                                      # the headline is held to both bars, as before
    assert ic["both_bars"] == {**placebo.judged(ic["t"], ic["t_bar"], want["every month"]), "seed": 41}
    assert ic["significant"] is ic["both_bars"]["clears_both"] and "sign" not in ic
    assert report["calibration"]["both_bars"]["rows_with_a_noise_bar"] == ["by split: validation", "incremental"]
    assert report["calibration"]["both_bars"]["rows_judged_by_their_sign"] == ["by split: validation", "incremental"]


def _signed(expected_sign) -> interface.Feature:
    rng = np.random.default_rng(3)
    label = interface.Label(id="SIGNED", workstream="ws-00", inputs=("prices",), lag_rule="the close of the as-of day",
                            expected_sign=expected_sign, literature_ref="none")
    return interface.Feature(label, lambda view, as_of: pd.Series(rng.normal(size=len(view.keys())), index=view.keys()))


def test_a_split_row_has_the_predicted_sign_when_its_mean_ic_is_on_the_predicted_side(monkeypatch):
    """ "has the predicted sign in discovery and validation": for a feature predicted to be negative, a mean IC below
    zero. The same values, predicted the other way, read the other way."""
    _rows_on(monkeypatch)

    up = harness.evaluate(_signed(1), _config(VALIDATION, horizons=(21,), **NOISE))["by_horizon"][21]["by_split"]["validation"]
    down = harness.evaluate(_signed(-1), _config(VALIDATION, horizons=(21,), **NOISE))["by_horizon"][21]["by_split"]["validation"]

    assert up["mean"] == down["mean"] and up["mean"] != 0
    assert up["sign"]["holds"] is bool(up["mean"] > 0) and down["sign"]["holds"] is bool(down["mean"] < 0)
    assert up["sign"]["holds"] is not down["sign"]["holds"] and down["sign"]["predicted_sign"] == -1


def test_a_split_row_of_a_feature_with_no_predicted_sign_has_no_sign_to_hold(monkeypatch):
    _rows_on(monkeypatch)

    row = harness.evaluate(_signed(None), _config(VALIDATION, horizons=(21,), **NOISE))["by_horizon"][21]["by_split"]["validation"]

    assert row["sign"] == {"asks": harness.THE_PREDICTED_SIGN, "predicted_sign": None, "mean": row["mean"], "holds": None}
    assert row["verdict"] == harness.JUDGED_BY_ITS_SIGN and row["significant"] is None


def test_the_incremental_row_reads_in_the_predicted_direction(monkeypatch):
    """The owner, 12 Dec 2026, later that morning: "Incremental row: 'in the predicted direction'." The harness does not
    orient a feature, so for one predicted to be negative "has positive incremental IC" is a mean incremental IC
    BELOW zero. The same values, predicted the other way, read the other way; with no predicted sign there is no
    direction to hold."""
    _rows_on(monkeypatch)

    def row(expected_sign):
        config = _config(VALIDATION, horizons=(21,), controls={"other": _noise(9)}, **NOISE)
        return harness.evaluate(_signed(expected_sign), config)["by_horizon"][21]["incremental"]["ic"]

    up, down, none = row(1), row(-1), row(None)

    assert up["mean"] == down["mean"] == none["mean"] and up["mean"] != 0
    assert down["sign"] == {"asks": harness.IN_THE_PREDICTED_DIRECTION, "predicted_sign": -1, "mean": down["mean"], "holds": bool(down["mean"] < 0)}
    assert up["sign"]["holds"] is bool(up["mean"] > 0) and up["sign"]["holds"] is not down["sign"]["holds"]
    assert none["sign"] == {"asks": harness.IN_THE_PREDICTED_DIRECTION, "predicted_sign": None, "mean": none["mean"], "holds": None}
    assert not hasattr(harness, "POSITIVE")                               # the reading of that morning ("above zero") is gone


def test_switched_on_every_other_row_is_figures_with_no_verdict(monkeypatch):
    _rows_on(monkeypatch)

    report = harness.evaluate(_noise(), _config(VALIDATION, controls={"other": _noise(9)}, **NOISE))

    short, long = report["by_horizon"][21], report["by_horizon"][63]
    for one in (short["sector_neutral"]["ic"], short["size_neutral"]["ic"], *short["by_sector"].values(),
                *short["by_three_year_block"].values(), *short["by_market_direction"].values()):
        assert one["significant"] is None and one["verdict"] == "no verdict: no noise bar" and "both_bars" not in one
    for one in (*long["by_split"].values(), long["incremental"]["ic"]):   # "on the 1-month horizon": no row's bar at a longer hold
        assert "both_bars" not in one and "both_bars" not in (one.get("non_overlapping") or {})


def test_switched_on_with_no_controls_there_is_no_incremental_row_to_judge(monkeypatch):
    _rows_on(monkeypatch)

    report = harness.evaluate(_noise(), _config(VALIDATION, horizons=(21,), **NOISE))

    assert report["by_horizon"][21]["incremental"]["ic"] is None
    assert report["calibration"]["both_bars"]["rows_with_a_noise_bar"] == ["by split: validation"]


def test_the_rows_switch_off_leaves_the_report_as_it_was(monkeypatch):
    monkeypatch.setattr(harness, "BOTH_BARS_ON", True)
    monkeypatch.setattr(harness, "ROW_BARS_ON", False)

    report = harness.evaluate(_noise(), _config(VALIDATION, controls={"other": _noise(9)}, **NOISE))

    short = report["by_horizon"][21]
    assert short["by_split"]["validation"]["verdict"] == "no verdict: no noise bar" and "both_bars" not in short["by_split"]["validation"]
    assert short["incremental"]["ic"]["verdict"] == "no verdict: no noise bar"
    assert report["calibration"]["both_bars"]["rows_with_a_noise_bar"] == []


def test_switched_on_discovery_and_validation_each_have_their_own_bar_and_the_lockbox_has_none(monkeypatch):
    """A run across the boundary: months of discovery (to October 2021) and of validation. Made-up closes."""
    from research.lab import placebo

    _rows_on(monkeypatch)
    days = list(pd.bdate_range("2021-01-04", "2022-12-30").date)
    rng = np.random.default_rng(17)
    closes = {key: pd.Series(100.0 * np.exp(np.cumsum(rng.normal(0.0, 0.02, len(days)))), index=days) for key in NAMES}

    class Source:
        def name(self, key, as_of, entry):
            return loader.hand_over(key=key, ticker=key, as_of=as_of, cik=None, pit={}, closes=closes[key], raw=closes[key].to_dict(),
                                    splits=[], profile=(SECTORS[key], None, key))

    months = calendar.month_grid(days, first="2021-06")[:10]              # June to October 2021, then November 2021 to March 2022
    config = harness.Config(panel=interface.Panel(Source(), months, {month.label: NAMES for month in months}, universe="sp500"),
                            months=months, trading_days=days, purpose="existing_score", horizons=(21,),
                            load_name=lambda key: [{"closes": closes[key], "ends": "end of the bars", "link": None, "piece": "first", "why": ""}],
                            sectors={(month.label, key): SECTORS[key] for month in months for key in NAMES}, run={"note": "a test"}, **NOISE)

    report = harness.evaluate(_noise(), config)

    rows = report["by_horizon"][21]["by_split"]
    assert sorted(rows) == ["discovery", "validation"]
    assert rows["discovery"]["n_dates"] == 5 and rows["validation"]["n_dates"] == 5
    assert all("bars_beside" in rows[name] and rows[name]["bars_beside"]["noise_features"] == 10 for name in rows)
    assert rows["discovery"]["bars_beside"]["noise_bar"] != rows["validation"]["bars_beside"]["noise_bar"]   # each on its own months
    assert all(rows[name]["verdict"] == harness.JUDGED_BY_ITS_SIGN and rows[name]["sign"]["holds"] in (True, False) for name in rows)
    assert report["calibration"]["both_bars"]["rows_with_a_noise_bar"] == ["by split: discovery", "by split: validation"]
    assert placebo.EVERY_MONTH == "every month"


def test_switched_on_the_markdown_shows_the_rows_bars_beside_the_headlines(monkeypatch):
    _rows_on(monkeypatch)
    report = harness.evaluate(_noise(), _config(VALIDATION, controls={"other": _noise(9)}, **NOISE))

    text = harness.markdown(report)

    section = text.split("### Both bars")[1].split("\n## ")[0].split("\n### ")[0]
    head = _cells([line for line in section.splitlines() if line.startswith("| Holding period")][0])
    at_21 = [dict(zip(head, _cells(line))) for line in section.splitlines() if line.startswith("| 21 |")]
    assert [one["Judged on"] for one in at_21] == ["every month", "by split: validation", "incremental"]
    assert at_21[0]["Clears both"] in ("yes", "no")                       # the headline: where the section asks for a bar, both bars
    assert [one["Clears both"] for one in at_21[1:]] == ["no verdict from it: judged by its sign"] * 2
    stability = text.split("### 21 trading days")[1].split("### 63 trading days")[0]
    by_name = {_cells(line)[0]: _cells(line)[-1] for line in stability.splitlines() if line.startswith("| ") and "Mean IC" not in line}
    assert by_name["split: validation"] in ("the predicted sign: yes", "the predicted sign: no")
    assert by_name["sector-neutral"] == "no verdict: no noise bar" and by_name["size-neutral"] == "no verdict: no noise bar"
    assert "PROGRAM.md Section 6.4" in section and "judged by its sign" in section
    incremental = [line for line in text.split("## 7. Incremental value")[1].split("## 8.")[0].splitlines() if line.startswith("21 trading days")][0]
    assert "In the predicted direction: " in incremental and "Positive: " not in incremental
    assert "clears both bars" not in incremental and "no verdict is taken from" in incremental


# --- Tier B's bar at 0.5% (the owner, 12 Dec 2026; registry phase-1.yaml, decisions_added_12_dec_2026, and gate P1-G10) ----
# "Build Tier B's 0.5% bar on about 20,000 noise features with the faster path, its calibration check registered before
# it runs. ... Where the section asks for a bar, both bars." PROGRAM.md Section 6.4, Tier B: "the same, but at the 0.5%
# two-sided critical value". A setting of the run (Config.tier_b), for the headline at the hold of one step; behind a
# switch that is on only once gate P1-G10 has passed.

def test_the_tier_b_bar_follows_gate_p1_g10():
    """The switch is tied to the registry: it is on only where the gate's entry reads PASSES."""
    from pathlib import Path

    import yaml

    registry = yaml.safe_load((Path(__file__).resolve().parents[2] / "research" / "registry" / "phase-1.yaml").read_text(encoding="utf-8"))
    gate = [entry for entry in registry["checks_added_12_dec_2026"] if entry["id"] == "P1-G10"][0]
    passed = str(gate["status"]).startswith("tested") and str(gate["status"]).endswith("PASSES") and str(gate["result"]).startswith("PASSES")

    assert SHIPPED["tier_b"] is passed


TIER_B = dict(tier_b=True, tier_b_blocks=4)                           # 4 blocks of 5: 20 sticky noise features


def _tier_b_on(monkeypatch) -> None:
    monkeypatch.setattr(harness, "BOTH_BARS_ON", True)
    monkeypatch.setattr(harness, "TIER_B_ON", True, raising=False)


def test_asked_for_tier_b_the_headline_is_held_to_both_bars_at_half_a_percent(monkeypatch):
    from research.lab import placebo, stats

    _tier_b_on(monkeypatch)

    report = harness.evaluate(_noise(), _config(VALIDATION, **NOISE, **TIER_B))
    plain = harness.evaluate(_noise(), _config(VALIDATION, **NOISE))

    ic = report["by_horizon"][21]["ic"]
    labels = [month.label for month in VALIDATION]
    ts = placebo.sticky_ts(41, labels, {label: NAMES for label in labels}, _returns_table(VALIDATION, 21), first_month=labels[0], step=21,
                           horizon=21, blocks=4, block=5, path=harness.NOISE_PATH)
    students = stats.students_t_bar(ic["n_dates_eff"] - 1, alpha=0.005)
    assert ic["tier_b"] == {**placebo.judged(ic["t"], students, ts, share=0.005), "seed": 41, "alpha": 0.005}
    assert ic["tier_b"]["noise_features"] == 20 and ic["tier_b"]["students_bar"] > ic["t_bar"]         # 0.5% is the higher bar
    assert ic["tier_b"]["clears_both"] is placebo.clears_both(ic["t"], students, ic["tier_b"]["noise_bar"])
    assert ic["both_bars"] == plain["by_horizon"][21]["ic"]["both_bars"]                               # the 5% verdict is as it was
    assert report["calibration"]["tier_b"] == {"asked": True, "on": True, "alpha": 0.005, "noise_features": 20, "why": harness.TIER_B_WHY}


def test_tier_b_is_for_the_hold_of_one_step_only(monkeypatch):
    """ "on the 1-month horizon": no Tier B figure at 63 trading days, on every date or on the fixed offset."""
    _tier_b_on(monkeypatch)

    long = harness.evaluate(_noise(), _config(VALIDATION, **NOISE, **TIER_B))["by_horizon"][63]["ic"]

    assert "tier_b" not in long and "tier_b" not in (long.get("non_overlapping") or {})


def test_a_run_that_does_not_ask_for_tier_b_has_no_tier_b_figure(monkeypatch):
    _tier_b_on(monkeypatch)

    report = harness.evaluate(_noise(), _config(VALIDATION, **NOISE))

    assert "tier_b" not in report["by_horizon"][21]["ic"]
    assert report["calibration"]["tier_b"] == {"asked": False, "on": True, "alpha": 0.005, "noise_features": None, "why": None}
    assert "Tier B" not in harness.markdown(report)


def test_asking_for_tier_b_before_its_gate_has_passed_is_refused(monkeypatch):
    monkeypatch.setattr(harness, "BOTH_BARS_ON", True)
    monkeypatch.setattr(harness, "TIER_B_ON", False, raising=False)

    with pytest.raises(ValueError, match="P1-G10"):
        harness.evaluate(_noise(), _config(VALIDATION, **NOISE, **TIER_B))


def test_asking_for_tier_b_with_no_noise_seed_is_refused(monkeypatch):
    _tier_b_on(monkeypatch)

    with pytest.raises(ValueError, match="noise seed"):
        harness.evaluate(_noise(), _config(VALIDATION, **TIER_B))


def test_asked_for_tier_b_the_markdown_shows_both_bars_at_half_a_percent(monkeypatch):
    _tier_b_on(monkeypatch)
    report = harness.evaluate(_noise(), _config(VALIDATION, **NOISE, **TIER_B))

    text = harness.markdown(report)

    section = text.split("### Tier B: both bars at 0.5%")[1].split("\n## ")[0].split("\n### ")[0]
    head = _cells([line for line in section.splitlines() if line.startswith("| Holding period")][0])
    rows = [dict(zip(head, _cells(line))) for line in section.splitlines() if line.startswith("| 21 |")]
    assert len(rows) == 1 and rows[0]["Clears both at 0.5%"] in ("yes", "no") and rows[0]["Noise features"] == "20"
    assert "P1-G10" in section and "Section 6.4" in section


# --- costs (the owner, 7 Dec 2026; registry phase-1.yaml, decisions_added_7_dec_2026, costs) -------------------------------

def _on(universe: str, months, **changes) -> harness.Config:
    panel = interface.Panel(_Source(), months, {month.label: NAMES for month in months}, universe=universe)
    return _config(months, panel=panel, **changes)


def test_the_sp500_is_costed_at_10_basis_points_a_side_with_nothing_beside_it():
    turn = harness.evaluate(_noise(), _config(VALIDATION, horizons=(21,)))["turnover"]

    assert turn["mean"] > 0
    assert turn["cost_bps_per_side"] == 10.0 and turn["beside"] == []
    assert turn["cost_drag_pct_a_year"] == pytest.approx(turn["mean"] * 2 * 10 / 100 * 12)      # sold and bought, twelve times a year


def test_the_sp400_is_costed_at_20_basis_points_a_side_with_the_10_figure_beside_it():
    report = harness.evaluate(_noise(), _on("sp400", VALIDATION, horizons=(21,)))

    turn = report["turnover"]
    assert turn["cost_bps_per_side"] == 20.0
    assert turn["cost_drag_pct_a_year"] == pytest.approx(turn["mean"] * 2 * 20 / 100 * 12)
    assert len(turn["beside"]) == 1 and turn["beside"][0]["cost_bps_per_side"] == 10.0
    assert turn["beside"][0]["cost_drag_pct_a_year"] == pytest.approx(turn["mean"] * 2 * 10 / 100 * 12)
    text = harness.markdown(report)
    assert "at 20 basis points a side" in text and "at 10 basis points a side" in text


def test_an_index_with_no_registered_cost_is_refused_and_not_costed_at_a_default():
    with pytest.raises(ValueError, match="no registered cost"):
        harness.evaluate(_noise(), _on("sp600", VALIDATION, horizons=(21,)))


def test_the_cost_a_side_cannot_be_set_for_one_run():
    with pytest.raises(TypeError):
        _config(VALIDATION, cost_bps_per_side=5.0)


# --- the files ------------------------------------------------------------------------------------------------------

def test_a_report_is_written_as_json_and_markdown_and_never_over_an_earlier_one(tmp_path):
    report = harness.evaluate(_noise(), _config(VALIDATION, horizons=(21,)))

    json_path, md_path = harness.write(report, tmp_path, "noise_sp500")

    saved = json.loads(json_path.read_text(encoding="utf-8"))
    assert saved["feature"]["id"] == "NOISE" and saved["by_horizon"]["21"]["ic"]["n_dates"] == 8
    text = md_path.read_text(encoding="utf-8")
    for heading in ("Mean rank IC", "Quintile", "Long-only top quintile", "IC decay", "Turnover", "Incremental", "Stability", "Coverage",
                    "Known factors"):
        assert heading in text, heading
    assert "1.96" not in text
    # The owner, 14 Dec 2026, his answer on 4.10: "the report test checks the first JSON is unchanged." A later report, which
    # would show if it were written over the first, is refused, and both files are as they were, byte for byte; and so
    # where the JSON alone is there.
    first_json, first_md = json_path.read_bytes(), md_path.read_bytes()
    later = harness.evaluate(_noise(seed=8), _config(VALIDATION, horizons=(21,)))
    assert later["by_horizon"][21]["ic"]["mean"] != report["by_horizon"][21]["ic"]["mean"]
    with pytest.raises(FileExistsError):
        harness.write(later, tmp_path, "noise_sp500")
    assert json_path.read_bytes() == first_json and md_path.read_bytes() == first_md
    md_path.unlink()
    with pytest.raises(FileExistsError):
        harness.write(later, tmp_path, "noise_sp500")
    assert json_path.read_bytes() == first_json and not md_path.exists()
