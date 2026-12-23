"""The 12 features registered together on 23 Dec 2026 (registry ws_06.yaml), by step 4 of the evaluate-factor skill: what each
gives on closes worked out by hand, its edges, that nothing after the scoring day moves it, and the script that runs them.
Made-up closes only (made_up.py)."""
from __future__ import annotations

from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

from research.lab import registry
from research.lab.features.ws_06 import boll, golden, high52, indmom, lowivol, lowvol, macd, resmom, revind, rsi, season, steady
from research.workstreams.ws_06 import candidate_shapes, run_entry
from tests.research.ws_06 import made_up
from tests.research.ws_06.made_up import AS_OF, DAYS, KNOWN, LATER, last, series, view, walk

MODULES = {"LOWVOL": lowvol, "SEASON": season, "HIGH52": high52, "REVIND": revind, "INDMOM": indmom, "GOLDEN": golden, "RSI": rsi,
           "MACD": macd, "BOLL": boll, "LOWIVOL": lowivol, "STEADY": steady, "RESMOM": resmom}
FEATURES = {name: module.FEATURE for name, module in MODULES.items()}
EVERY = pytest.mark.parametrize("name", list(FEATURES))
SCRIPT = Path(run_entry.__file__)


def _market(count: int = 10, **more) -> dict:
    """`count` names on walks of their own, in two industries of five, and SPY's closes: enough for every feature."""
    keys = [f"N{place:02d}" for place in range(count)]
    return {"closes": {key: walk(place) for place, key in enumerate(keys)}, "spy": walk(99, size=0.01),
            "codes": {key: "3571" if place % 2 else "6021" for place, key in enumerate(keys)}, **more}


def _values(name: str, tmp_path, **made) -> pd.Series:
    return FEATURES[name].values(view(tmp_path, made.pop("closes"), **made))


# --- what holds for every one of them ---------------------------------------------------------------------

@EVERY
def test_a_close_changed_after_the_scoring_day_changes_nothing(name, tmp_path):
    made = _market()
    seen = _values(name, tmp_path / "as_it_was", **made)
    after = {key: closes.where([day <= AS_OF for day in closes.index], 999.0) for key, closes in made["closes"].items()}
    spy = made["spy"].where([day <= AS_OF for day in made["spy"].index], 1.0)
    later_codes = made_up.table_of_codes({key: "9999" for key in made["codes"]}, on=LATER[0])
    codes = pd.concat([made_up.table_of_codes(made["codes"]), later_codes], ignore_index=True)
    changed = _values(name, tmp_path / "changed", closes=after, spy=spy, codes=codes)
    cut = {key: closes[[day <= AS_OF for day in closes.index]] for key, closes in made["closes"].items()}
    never_there = _values(name, tmp_path / "cut", closes=cut, spy=made["spy"][[day <= AS_OF for day in made["spy"].index]], codes=made["codes"])

    assert seen.notna().all() and len(seen) == 10
    pd.testing.assert_series_equal(seen, changed, check_exact=True)
    pd.testing.assert_series_equal(seen, never_there, check_exact=True)


@EVERY
def test_and_closes_changed_before_it_do_change_the_value(name, tmp_path):
    made = _market()
    seen = _values(name, tmp_path / "a", **made)
    other = _values(name, tmp_path / "b", **{**made, "closes": {**made["closes"], "N00": walk(500)}})
    assert np.isfinite(seen["N00"]) and np.isfinite(other["N00"]) and other["N00"] != seen["N00"]


@EVERY
def test_a_newest_close_15_days_old_gives_no_value_and_14_days_does(name, tmp_path):
    made = _market(12)
    ends = {"N00": date(2019, 5, 16), "N02": date(2019, 5, 17)}                           # 15 and 14 days before 31 May
    # LOWIVOL wants 15 days of the month, and a name that stopped on 17 May has 13: it is blank for that reason
    made["closes"] = {key: closes[[day <= ends.get(key, AS_OF) for day in closes.index]] for key, closes in made["closes"].items()}
    got = _values(name, tmp_path, **made)

    assert np.isnan(got["N00"])
    assert np.isnan(got["N02"]) if name == "LOWIVOL" else np.isfinite(got["N02"])


@EVERY
def test_a_name_with_no_closes_is_blank_and_stays_in_the_answer(name, tmp_path):
    made = _market()
    got = _values(name, tmp_path, **made, members=[*made["closes"], "NOFILE"])

    assert np.isnan(got["NOFILE"]) and got.drop("NOFILE").notna().all() and len(got) == 11


@EVERY
def test_it_is_the_definition_the_list_was_committed_with(name, tmp_path):
    made = _market(14)
    got = _values(name, tmp_path, **made)
    rows = [{"key": key, "group": made["codes"][key][:2],
             **candidate_shapes.values(closes[[day <= AS_OF for day in closes.index]], AS_OF, made["spy"])} for key, closes in made["closes"].items()]
    want = candidate_shapes.with_groups(pd.DataFrame(rows)).set_index("key")[name]

    assert want.notna().all()
    assert got.to_dict() == pytest.approx(want.to_dict(), abs=1e-12)


# --- too few closes ---------------------------------------------------------------------------------------

@pytest.mark.parametrize("name, needs", [("LOWVOL", 253), ("HIGH52", 253), ("STEADY", 253), ("GOLDEN", 200), ("RSI", 100), ("MACD", 100), ("BOLL", 20)])
def test_one_close_too_few_gives_no_value(name, needs, tmp_path):
    got = _values(name, tmp_path, closes={"ENOUGH": last(needs), "SHORT": last(needs - 1)})

    assert np.isfinite(got["ENOUGH"]) and np.isnan(got["SHORT"])


def test_season_needs_the_month_end_before_the_month_it_reads(tmp_path):
    listed = {"ENOUGH": date(2018, 5, 31), "SHORT": date(2018, 6, 1)}                     # June 2018 is read, from May's last close
    got = _values("SEASON", tmp_path, closes={key: series(100.0, [day for day in DAYS if day >= first]) for key, first in listed.items()})

    assert got["ENOUGH"] == 0.0 and np.isnan(got["SHORT"])


def test_lowivol_needs_15_days_of_the_month(tmp_path):
    # The first close of a name has no change: 16 closes in May are 15 days, 15 closes are 14.
    got = _values("LOWIVOL", tmp_path, closes={"FIFTEEN": last(16), "FOURTEEN": last(15)}, spy=walk(99))

    assert np.isfinite(got["FIFTEEN"]) and np.isnan(got["FOURTEEN"])


def test_lowivol_counts_the_days_spy_has_too(tmp_path):
    may = [day for day in KNOWN if day >= date(2019, 5, 1)]
    spy = walk(99)
    whole = _values("LOWIVOL", tmp_path / "a", closes={"AAA": walk(1)}, spy=spy[[day not in may[:8] for day in spy.index]])
    fewer = _values("LOWIVOL", tmp_path / "b", closes={"AAA": walk(1)}, spy=spy[[day not in may[:9] for day in spy.index]])

    assert len(may) == 23 and np.isfinite(whole["AAA"]) and np.isnan(fewer["AAA"])


def test_resmom_needs_36_months(tmp_path):
    # 36 months' changes want 37 month ends: May 2016's is the oldest.
    listed = {"THIRTY_SIX": date(2016, 5, 31), "THIRTY_FIVE": date(2016, 6, 1)}
    closes = {key: walk(5)[[day >= first for day in DAYS]] for key, first in listed.items()}
    got = _values("RESMOM", tmp_path, closes=closes, spy=walk(99))

    assert np.isfinite(got["THIRTY_SIX"]) and np.isnan(got["THIRTY_FIVE"])


def test_resmom_needs_a_close_in_every_one_of_them(tmp_path):
    gap = walk(5)[[(day.year, day.month) != (2017, 3) for day in DAYS]]
    assert np.isnan(_values("RESMOM", tmp_path, closes={"GAP": gap}, spy=walk(99))["GAP"])


@pytest.mark.parametrize("name", ["LOWIVOL", "RESMOM"])
def test_with_no_row_of_spy_there_is_no_value(name, tmp_path):                             # the month scored on 31 December 2015
    assert _values(name, tmp_path, closes={"AAA": walk(1)}, spy=walk(99)[[day > AS_OF for day in DAYS]]).isna().all()


# --- industries --------------------------------------------------------------------------------------------

@pytest.mark.parametrize("name", ["REVIND", "INDMOM"])
def test_an_industry_of_four_has_no_value_and_one_of_five_has(name, tmp_path):
    codes = {**{f"F{n}": "3571" for n in range(5)}, **{f"G{n}": "6021" for n in range(4)}}
    got = _values(name, tmp_path, closes={key: walk(place) for place, key in enumerate(codes)}, codes=codes)

    assert got[[f"F{n}" for n in range(5)]].notna().all() and got[[f"G{n}" for n in range(4)]].isna().all()


@pytest.mark.parametrize("name", ["REVIND", "INDMOM"])
def test_the_five_are_names_with_a_value(name, tmp_path):
    codes = {f"F{n}": "3571" for n in range(5)}
    closes = {key: walk(place) for place, key in enumerate(codes)}
    closes["F4"] = last(5)                                                                # in the index, with no month end to look back on
    assert _values(name, tmp_path, closes=closes, codes=codes).isna().all()


@pytest.mark.parametrize("name", ["REVIND", "INDMOM"])
def test_a_name_with_no_code_is_blank_and_in_nobodys_mean(name, tmp_path):
    codes = {f"F{n}": "3571" for n in range(5)}
    closes = {key: walk(place) for place, key in enumerate(codes)}
    without = _values(name, tmp_path / "a", closes=closes, codes=codes)
    beside = _values(name, tmp_path / "b", closes={**closes, "NOCODE": walk(70)}, codes=codes)

    assert np.isnan(beside["NOCODE"]) and beside.drop("NOCODE").to_dict() == without.to_dict()


@pytest.mark.parametrize("name", ["REVIND", "INDMOM"])
def test_two_digits_make_an_industry_and_only_the_scoring_days_codes_are_read(name, tmp_path):
    closes = {f"F{n}": walk(n) for n in range(5)}
    now = made_up.table_of_codes(dict(zip(closes, ["3571", "3559", "3500", "3599", "3510"])))
    before = made_up.table_of_codes({key: "6021" for key in closes}, on=date(2019, 4, 30))
    assert _values(name, tmp_path / "a", closes=closes, codes=pd.concat([before, now], ignore_index=True)).notna().all()
    assert _values(name, tmp_path / "b", closes=closes, codes=before).isna().all()


# --- by hand, and the way each points ----------------------------------------------------------------------

def test_revind_is_the_months_fall_against_the_industrys(tmp_path):
    ends = {"A": 80.0, "B": 90.0, "C": 100.0, "D": 110.0, "E": 120.0}                     # the industry's month is flat
    closes = {key: series(lambda day, end=end: end if day == AS_OF else 100.0) for key, end in ends.items()}
    got = _values("REVIND", tmp_path, closes=closes, codes=dict.fromkeys(ends, "3571"))
    assert got.to_dict() == pytest.approx({"A": 0.20, "B": 0.10, "C": 0.0, "D": -0.10, "E": -0.20})

    closes = {key: series(lambda day, end=end: end - 10 if day == AS_OF else 100.0) for key, end in ends.items()}
    fell = _values("REVIND", tmp_path / "fell", closes=closes, codes=dict.fromkeys(ends, "3571"))
    assert fell.to_dict() == pytest.approx(got.to_dict())                                 # the industry's own 10% is taken out


def test_indmom_is_the_industrys_mean_six_months_and_one_value(tmp_path):
    ends = {"A": 110.0, "B": 120.0, "C": 130.0, "D": 140.0, "E": 150.0}
    closes = {key: series(lambda day, end=end: end if day > date(2018, 11, 30) else 100.0) for key, end in ends.items()}
    got = _values("INDMOM", tmp_path, closes=closes, codes=dict.fromkeys(ends, "3571"))

    assert got["A"] == pytest.approx(0.30) and got.nunique() == 1


def test_season_is_the_same_month_a_year_before(tmp_path):
    level = lambda day: 100.0 if day <= date(2018, 5, 31) else 125.0 if day <= date(2018, 6, 29) else 7.0        # noqa: E731
    assert _values("SEASON", tmp_path, closes={"AAA": series(level)})["AAA"] == pytest.approx(0.25)


def test_high52_is_the_close_over_the_highest_of_252(tmp_path):
    peak = lambda back: series([200.0 if place == len(KNOWN) - back else 100.0 for place in range(len(DAYS))])   # noqa: E731
    got = _values("HIGH52", tmp_path, closes={"IN": peak(252), "OUT": peak(253), "AT": series(100.0)})
    assert got.to_dict() == {"IN": 0.5, "OUT": 1.0, "AT": 1.0}


def test_lowvol_reads_252_changes_and_the_calmer_name_is_higher(tmp_path):
    calm, wild = (series([100.0 * (1 + size * (place % 2)) for place in range(len(DAYS))]) for size in (0.01, 0.05))
    got = _values("LOWVOL", tmp_path, closes={"CALM": calm, "WILD": wild})
    steps = np.diff(calm[KNOWN[-253:]]) / calm[KNOWN[-253:]].to_numpy()[:-1]

    assert len(steps) == 252 and got["CALM"] == pytest.approx(-steps.std(ddof=1)) and got["CALM"] > got["WILD"]


def test_golden_is_above_zero_when_the_short_average_is_above_the_long(tmp_path):
    step = lambda high: series([high if place >= len(KNOWN) - 50 else 100.0 for place in range(len(DAYS))])      # noqa: E731
    got = _values("GOLDEN", tmp_path, closes={"UP": step(120.0), "DOWN": step(80.0)})
    assert got.to_dict() == pytest.approx({"UP": 120.0 / 105.0 - 1, "DOWN": 80.0 / 95.0 - 1})


def test_rsi_is_highest_for_the_most_oversold_and_blank_for_a_price_that_never_moved(tmp_path):
    line = lambda step: series([1000.0 + step * place for place in range(len(DAYS))])                            # noqa: E731
    even = series([100.0 + place % 2 for place in range(len(DAYS))])
    got = _values("RSI", tmp_path, closes={"FELL": line(-0.5), "ROSE": line(0.5), "EVEN": even, "STILL": series(100.0)})

    assert got["FELL"] == 0.0 and got["ROSE"] == -100.0 and np.isnan(got["STILL"])
    assert got["EVEN"] == pytest.approx(-50.0, abs=4)


def test_macd_is_above_zero_when_a_rise_quickens(tmp_path):
    turn = lambda step: series([100.0 + step * max(0, place - (len(KNOWN) - 6)) for place in range(len(DAYS))])  # noqa: E731
    got = _values("MACD", tmp_path, closes={"UP": turn(1.0), "DOWN": turn(-1.0), "STILL": series(100.0)})

    assert got["UP"] > 0 > got["DOWN"] and got["STILL"] == 0.0


def test_boll_is_highest_far_below_the_average_and_blank_with_no_width(tmp_path):
    end = lambda value: series(lambda day: value if day == AS_OF else 100.0)                                     # noqa: E731
    got = _values("BOLL", tmp_path, closes={"LOW": end(80.0), "HIGH": end(120.0), "STILL": series(100.0)})

    assert got["LOW"] == pytest.approx(np.sqrt(19)) and got["HIGH"] == pytest.approx(-np.sqrt(19)) and np.isnan(got["STILL"])


def test_lowivol_takes_the_markets_part_out_and_the_quieter_name_is_higher(tmp_path):
    spy = walk(99, size=0.01)
    moves = np.concatenate([[0.0], np.diff(spy) / spy.to_numpy()[:-1]])
    twice = series(50 * np.cumprod(1 + 0.001 + 2 * moves))                                # twice the market and a constant: nothing of its own
    noisy = series(50 * np.cumprod(1 + 2 * moves + np.random.default_rng(3).normal(0, 0.02, len(DAYS))))
    got = _values("LOWIVOL", tmp_path, closes={"TWICE": twice, "NOISY": noisy}, spy=spy)

    assert got["TWICE"] == pytest.approx(0.0, abs=1e-12) and got["NOISY"] < -0.005


def test_steady_is_up_days_less_down_days_and_leaves_the_latest_month_out(tmp_path):
    first, stop = len(KNOWN) - 253, len(KNOWN) - 22                                       # from 252 to 21 trading days ago: 231 steps
    window = lambda step: series([1000.0 + step * min(max(place - first, 0), stop - first) for place in range(len(DAYS))])   # noqa: E731
    latest = series([1000.0 + max(0, place - stop) for place in range(len(DAYS))])
    three = np.cumsum([[1, 1, -1][place % 3] for place in range(len(DAYS))]) + 1000.0
    got = _values("STEADY", tmp_path, closes={"UP": window(1.0), "DOWN": window(-1.0), "LATEST": latest, "TWO_OF_THREE": series(three)})

    assert got.to_dict() == pytest.approx({"UP": 1.0, "DOWN": -1.0, "LATEST": 0.0, "TWO_OF_THREE": 1 / 3})


def test_resmom_reads_the_eleven_months_before_this_one(tmp_path):
    spy, quiet = walk(99, size=0.01), walk(5, size=0.005)
    step = lambda first, end, size: quiet * np.cumprod([1 + size if first <= day <= end else 1.0 for day in DAYS])           # noqa: E731
    closes = {"BASE": quiet, "THEN": step(date(2018, 9, 3), date(2018, 9, 28), 0.005), "LATEST": step(date(2019, 5, 1), AS_OF, 0.01)}
    got = _values("RESMOM", tmp_path, closes=closes, spy=spy)

    assert got["THEN"] > got["BASE"] > got["LATEST"]                                      # this month is in the line and not in the sum


# --- the entries and the run script --------------------------------------------------------------------------

def _entries() -> tuple[str, dict]:
    blocks = yaml.safe_load((registry.FOLDER / "ws_06.yaml").read_text(encoding="utf-8"))
    return blocks["workstream"], {entry["id"]: entry for entry in blocks["questions"]}


@EVERY
def test_its_label_is_the_entrys(name):
    workstream, entries = _entries()
    label = FEATURES[name].label

    assert label.id == f"WS06-{name}" and label.id in entries and label.workstream == workstream
    assert label.expected_sign == entries[label.id]["predicted_sign"] == 1


def test_the_tiers_and_the_seeds_are_as_registered():
    _, entries = _entries()
    order = ["REV1M", *FEATURES]

    assert list(entries) == [f"WS06-{name}" for name in order]
    assert [entry["noise_seed"] for entry in entries.values()] == list(range(6000101, 6000114))
    assert {name for name in order if entries[f"WS06-{name}"]["tier"] == "A"} == {"REV1M", "LOWVOL", "SEASON", "HIGH52", "INDMOM"}


def test_the_script_runs_the_twelve_in_the_lists_order_and_never_the_first():
    assert list(run_entry.ENTRIES) == [f"WS06-{name}" for name in FEATURES]
    assert all(run_entry.ENTRIES[f"WS06-{name}"][0] is feature for name, feature in FEATURES.items())


@EVERY
def test_the_script_asks_for_the_tables_the_feature_reads_and_no_other(name, tmp_path):
    asked = run_entry.ENTRIES[f"WS06-{name}"][1]
    made = _market()
    given = {"spy_closes": {"spy": made["spy"]}, "sic_codes": {"codes": made["codes"]}}
    assert _values(name, tmp_path / "all", closes=made["closes"], **{word: held for table in asked for word, held in given[table].items()}).notna().all()
    for table in asked:                                                                   # and it cannot do without any one of them
        rest = {word: held for other in asked if other != table for word, held in given[other].items()}
        with pytest.raises(KeyError, match=table):
            _values(name, tmp_path / table, closes=made["closes"], **rest)
    assert set(asked) == {part for part in FEATURES[name].label.inputs if part != "prices"}


def test_the_run_is_the_skills_lines_and_passes_nothing_by_hand():
    code = " ".join(SCRIPT.read_text(encoding="utf-8").split('"""', 2)[2].split())

    assert "guard.use_scratch(paths.scratch_db())" in code and "with pull.no_network():" in code
    assert "settings = run_settings.for_index(index)" in code and "report = harness.evaluate(feature, config)" in code
    assert ('config = settings.config(settings.months_in(), purpose="new_feature", source=settings.source(), '
            "tables=settings.lab_tables(*tables) if tables else None)") in code
