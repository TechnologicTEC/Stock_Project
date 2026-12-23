"""WS06-REV1M, one-month reversal: its feature, by step 4 of the evaluate-factor skill, and its run script, by steps 5 and 6.
Made-up price files, read through the lab's own loader and price door: no price of the lab's and no return is read."""
from __future__ import annotations

from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

from research.lab import calendar, loader, registry
from research.lab.features import interface
from research.lab.features.ws_06 import rev1m
from research.workstreams.ws_06 import candidate_shapes
from tests.research.test_lab_prices import _files, _three_files

SCRIPT = Path(__file__).resolve().parents[3] / "research" / "workstreams" / "ws_06" / "rev1m_run.py"
MAY = calendar.Month("2016-05", date(2016, 4, 29), date(2016, 5, 2))           # the hold is entered in May: April is read
JUNE = calendar.Month("2016-06", date(2016, 5, 31), date(2016, 6, 1))          # the hold is entered in June: May is read
DAYS = [day.date().isoformat() for day in pd.bdate_range("2016-03-28", "2016-06-10") if day.date() != date(2016, 5, 30)]
feature = rev1m.FEATURE


def _bars(level, days=DAYS) -> list:
    """[(day, close as traded, split-adjusted close, fully adjusted close)]; level(day) is the split-adjusted close."""
    return [(day, level(day), level(day), level(day)) for day in days]


def _panel(tmp_path, bars: dict, *, june: list, may: list = (), fixes: str = "") -> interface.Panel:
    for key, rows in bars.items():
        _three_files(tmp_path / "first", key, rows)
    source = loader.Lab(_files(tmp_path, fixes=fixes), today={}, earlier={}, carried=set(), facts_of=lambda cik: None, profile_of=lambda key, cik: None)
    return interface.Panel(source, [MAY, JUNE], {"2016-05": list(may), "2016-06": list(june)}, universe="sp500")


def _june(panel) -> pd.Series:
    return feature.values(panel.at(JUNE.as_of))


def _step(before, may, after=None):
    """Closes of `before` up to 29 April, `may` in May, and `after` from June."""
    return lambda day: before if day < "2016-05-01" else may if day < "2016-06-01" else (may if after is None else after)


def test_it_is_less_last_months_return_and_the_biggest_faller_is_highest(tmp_path):
    got = _june(_panel(tmp_path, {"FELL": _bars(_step(100.0, 80.0)), "FLAT": _bars(_step(100.0, 100.0)), "ROSE": _bars(_step(100.0, 125.0))},
                       june=["FELL", "FLAT", "ROSE"]))

    assert got.to_dict() == pytest.approx({"FELL": 0.20, "FLAT": 0.0, "ROSE": -0.25})
    assert list(got.sort_values(ascending=False).index) == ["FELL", "FLAT", "ROSE"]


def test_nothing_after_the_scoring_day_is_seen(tmp_path):
    seen = _june(_panel(tmp_path / "a", {"AAA": _bars(_step(100.0, 80.0, after=999.0))}, june=["AAA"]))
    never_there = _june(_panel(tmp_path / "b", {"AAA": _bars(_step(100.0, 80.0), [day for day in DAYS if day <= "2016-05-31"])}, june=["AAA"]))

    assert seen.to_dict() == never_there.to_dict() == pytest.approx({"AAA": 0.20})


def test_only_the_two_month_ends_are_read(tmp_path):
    wild = lambda day: 100.0 if day == "2016-04-29" else 110.0 if day == "2016-05-31" else 37.0                 # noqa: E731
    assert _june(_panel(tmp_path, {"AAA": _bars(wild)}, june=["AAA"])).to_dict() == pytest.approx({"AAA": -0.10})


# --- the three cases the owner asked for, 23 Dec 2026 -------------------------------------------------------

def test_a_split_inside_the_month_is_not_a_fall(tmp_path):
    # Four for one on 16 May: 400 as traded at the end of April is 100 on today's shares, and it ends May at 110.
    # Read from the closes as traded the month would be a fall of 72.5%, and the name would top the list.
    bars = [(day, 400.0 if day < "2016-05-16" else 110.0, 100.0 if day < "2016-05-16" else 110.0, 0.0) for day in DAYS]
    bars = [(day, raw, split, split * 0.97) for day, raw, split, _ in bars]                                      # and dividends in the third series
    panel = _panel(tmp_path, {"SPLT": bars, "FLAT": _bars(_step(100.0, 100.0))}, june=["SPLT", "FLAT"])

    handed = panel.at(JUNE.as_of).name("SPLT")
    assert handed.splits == ((date(2016, 5, 16), 4.0),) and handed.raw_close == 110.0                            # the split is there to be got wrong
    assert _june(panel).to_dict() == pytest.approx({"SPLT": -0.10, "FLAT": 0.0})


def test_a_name_whose_newest_close_is_too_old_has_no_value(tmp_path):
    old, fresh = [day for day in DAYS if day <= "2016-05-16"], [day for day in DAYS if day <= "2016-05-17"]      # 15 and 14 days before 31 May
    got = _june(_panel(tmp_path, {"OLD": _bars(_step(100.0, 80.0), old), "FRESH": _bars(_step(100.0, 80.0), fresh)}, june=["OLD", "FRESH"]))

    assert np.isnan(got["OLD"]) and got["FRESH"] == pytest.approx(0.20)


def test_a_name_that_joined_the_index_that_month_is_scored_on_its_whole_month(tmp_path):
    bars = {"OLDER": _bars(_step(100.0, 90.0)), "JOINED": _bars(_step(50.0, 60.0))}
    panel = _panel(tmp_path, bars, may=["OLDER"], june=["OLDER", "JOINED"])

    assert list(feature.values(panel.at(MAY.as_of)).index) == ["OLDER"]                                          # not a member yet: not scored
    assert _june(panel).to_dict() == pytest.approx({"OLDER": 0.10, "JOINED": -0.20})                             # its closes before it joined are used


# --- where there is no month to read ------------------------------------------------------------------

def test_a_name_with_no_month_end_before_has_no_value(tmp_path):
    listed = [day for day in DAYS if day >= "2016-05-03"]
    got = _june(_panel(tmp_path, {"LISTED": _bars(_step(100.0, 80.0), listed), "NONE": _bars(_step(1.0, 1.0), ["2016-06-02"])}, june=["LISTED", "NONE", "NOFILE"]))

    assert list(got.index) == ["LISTED", "NONE", "NOFILE"] and got.isna().all()


def test_no_month_is_read_across_a_cut(tmp_path):
    cut = "AAA,2016-05-10,0.5,none,no return across,a merger's exchange ratio; not one for one\n"
    level = lambda day: 100.0 if day < "2016-05-10" else 80.0                                                    # noqa: E731
    merged = [(day, 50.0 if day < "2016-05-10" else 80.0, level(day), level(day)) for day in DAYS]               # the listed factor, 0.5, on the day
    bars = {"AAA": merged, "BBB": _bars(level)}
    got = _june(_panel(tmp_path, bars, june=["AAA", "BBB"], fixes=cut))

    assert np.isnan(got["AAA"]) and got["BBB"] == pytest.approx(0.20)


# --- the entry, the list and the run script -----------------------------------------------------------

def test_it_is_the_definition_the_list_was_committed_with(tmp_path):
    rng = np.random.default_rng(6)
    closes = {f"N{i:02d}": dict(zip(DAYS, 50 * np.cumprod(1 + rng.normal(0, 0.03, len(DAYS))))) for i in range(12)}
    got = _june(_panel(tmp_path, {key: _bars(level.get) for key, level in closes.items()}, june=sorted(closes)))

    for key, level in closes.items():
        upto = pd.Series([v for day, v in level.items() if day <= "2016-05-31"], index=[date.fromisoformat(day) for day in level if day <= "2016-05-31"])
        assert got[key] == pytest.approx(candidate_shapes.values(upto, JUNE.as_of, None)["REV1M"]), key


def test_its_label_is_the_entrys():
    blocks = yaml.safe_load((registry.FOLDER / "ws_06.yaml").read_text(encoding="utf-8"))
    entry = next(one for one in blocks["questions"] if one["id"] == "WS06-REV1M")

    assert (feature.label.id, feature.label.expected_sign, feature.label.workstream) == (entry["id"], entry["predicted_sign"], blocks["workstream"])
    assert (entry["tier"], entry["noise_seed"], entry["n_variants_tried"]) == ("A", 6000101, 1)
    assert "Jegadeesh (1990)" in feature.label.literature_ref and "Jegadeesh (1990)" in entry["reference"]


def test_the_run_is_the_skills_lines_and_passes_nothing_by_hand():
    code = " ".join(SCRIPT.read_text(encoding="utf-8").split('"""', 2)[2].split())

    assert "guard.use_scratch(paths.scratch_db())" in code and "with pull.no_network():" in code
    assert "settings = run_settings.for_index(index)" in code and "report = harness.evaluate(rev1m.FEATURE, config)" in code
    assert 'config = settings.config(settings.months_in(), purpose="new_feature", source=settings.source())' in code
