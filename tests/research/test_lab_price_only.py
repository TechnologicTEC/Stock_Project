"""
A price-only headline beside the total-return one (the owner, 14 Dec 2026, his
ruling 1.2 on report 01a): "Every report gives a price-only headline beside
the total-return one: a figure, no verdict. One line in Section 6.2."

His standing decision, which the ruling carries into the harness: "total
return as the main figure, price-only beside it" (10 Dec 2026; built then in
the WS00-H2016 run script only). The price-only closes are the price door's
split-adjusted ones (research.lab.prices.stretches_for, adjusted="split"), as
that script read them. The figure is the headline's: the rank IC at the hold
of one step, on every month that counts there, on the same names and values.
It has no bar and no verdict.

Made-up closes; nothing here reads a real return.
"""
from __future__ import annotations

import dataclasses

import pytest

from research.lab import harness, prices, run_settings
from research.lab.features import existing
from tests.research.test_lab_harness import NAMES, VALIDATION, _closes
from tests.research.test_lab_harness_registry import THE_FILES, _config, _lab, _noise, _small_noise, folder  # noqa: F401  (fixtures)

PRICE_ONLY = _closes(seed=8)                    # another walk: the price-only closes differ from the total-return ones


def _stretch(closes) -> list:
    return [{"closes": closes, "ends": "end of the bars", "link": None, "piece": "first", "why": ""}]


def _with_price_only(settings: run_settings.Settings, refused=()) -> run_settings.Settings:
    """What the real settings read once from the split-adjusted files, put where they keep it; and in the made-up
    world's files, which the harness reads again at the run (the owner, 20 Dec 2026, 2c)."""
    def put(made: run_settings.Settings) -> run_settings.Settings:
        made._price_only = {key: _stretch(PRICE_ONLY[key]) for key in NAMES if key not in refused}
        return made

    files = THE_FILES[settings.index]
    THE_FILES[settings.index] = lambda: put(files())
    return put(settings)


def _new_features_config(refused=()):
    settings = _with_price_only(_lab(VALIDATION), refused)
    return settings, settings.config(settings.months_in(), purpose="new_feature")


# --- the settings read the split-adjusted closes ------------------------------------------------------------------------

def test_the_settings_read_a_names_price_only_closes_once_from_the_split_adjusted_files(monkeypatch):
    asked = []

    def door(key, files, **more):
        asked.append((key, more))
        return _stretch(PRICE_ONLY[key])

    monkeypatch.setattr(prices, "stretches_for", door)
    settings = _lab(VALIDATION)
    settings._price_only = {}                                            # nothing read yet

    first = settings.load_price_only("N03")
    again = settings.load_price_only("N03")

    assert asked == [("N03", {"adjusted": "split"})]
    assert first is again and first[0]["closes"] is PRICE_ONLY["N03"]


@pytest.mark.parametrize("answer, reason", [([], harness.NO_PRICE_FILE),
                                            (FileNotFoundError("N03: no split-adjusted file for its first piece"),
                                             "FileNotFoundError: N03: no split-adjusted file for its first piece")],
                         ids=["no price file", "an error"])
def test_a_name_the_price_only_door_refuses_is_kept_with_the_reason(monkeypatch, answer, reason):
    def door(key, files, **more):
        if isinstance(answer, Exception):
            raise answer
        return answer

    monkeypatch.setattr(prices, "stretches_for", door)
    settings = _lab(VALIDATION)
    settings._price_only = {}                                            # nothing read yet

    assert settings.load_price_only("N03") == []
    assert settings.not_loaded_price_only == {"N03": reason}
    assert settings.not_loaded == {}                                     # the total-return record is its own


def test_the_config_run_settings_makes_carries_the_settings_price_only_loader():
    settings, config = _new_features_config()

    assert config.load_price_only == settings.load_price_only


# --- the figure in every report -----------------------------------------------------------------------------------------

def test_a_new_features_report_gives_the_price_only_headline_a_figure_with_no_verdict(folder, monkeypatch):
    settings, config = _new_features_config()

    report = harness.evaluate(_noise(), config)

    got = report["price_only_headline"]
    # The same feature, the same months and names, through the harness's own total-return path fed the price-only closes:
    # its headline is what the price-only figure must be.
    feature = _noise()
    monkeypatch.setattr(existing, "_MADE", [feature])                    # this made-up feature stands for one `existing.features` made
    monkeypatch.setattr(harness, "_RUNS", {})
    beside = harness.evaluate(feature, dataclasses.replace(config, purpose="existing_score", horizons=(21,), controls={},
                                                           load_name=settings.load_price_only, run={"note": "a test"}))
    expected = beside["by_horizon"][21]

    assert got["computed"] is True and got["hold"] == 21 and got["verdict"] == harness.NO_VERDICT
    assert got["what"] == harness.PRICE_ONLY_WHAT
    assert got["mean"] == pytest.approx(expected["ic"]["mean"]) and got["t"] == pytest.approx(expected["ic"]["t"])
    assert got["n_dates"] == expected["ic"]["n_dates"] and got["n_dates_eff"] == pytest.approx(expected["ic"]["n_dates_eff"])
    assert got["names_with_a_value_and_a_return"] == expected["names_with_a_value_and_a_return"]
    assert got["mean"] != pytest.approx(report["by_horizon"][21]["ic"]["mean"])          # not the total-return headline
    assert not {"t_bar", "significant", "both_bars", "clears_both"} & set(got)          # no bar, no verdict
    assert got["names_the_door_refused"] == {}


def test_the_written_report_prints_the_price_only_figure_beside_the_headline(folder):
    _, config = _new_features_config()

    report = harness.evaluate(_noise(), config)
    text = harness.markdown(report)

    got = report["price_only_headline"]
    line = (f"Price-only, beside the total-return headline (a figure, no verdict): mean rank IC {got['mean']:+.4f} at 21 trading days, "
            f"t {got['t']:.2f}, {got['n_dates']} dates.")
    assert line in text
    assert text.index(line) < text.index("## 3. Quintile forward excess returns")


def test_a_name_the_price_only_door_refused_is_listed_beside_the_figure(folder, monkeypatch):
    settings, config = _new_features_config(refused=("N05",))

    def door(key, files, **more):
        return []

    monkeypatch.setattr(prices, "stretches_for", door)
    report = harness.evaluate(_noise(), config)

    assert report["price_only_headline"]["names_the_door_refused"] == {"N05": harness.NO_PRICE_FILE}
    assert "The price-only door refused 1 name(s): N05: no price file." in harness.markdown(report)


def test_a_run_with_no_price_only_loader_says_the_figure_is_not_computed(folder, monkeypatch):
    feature = _noise()
    monkeypatch.setattr(existing, "_MADE", [feature])                    # a run of the lead's, with a Config built by hand

    report = harness.evaluate(feature, _config(VALIDATION, folder, purpose="existing_score", controls={}))

    assert report["price_only_headline"] == {"what": harness.PRICE_ONLY_WHAT, "hold": 21, "verdict": harness.NO_VERDICT, "computed": False,
                                             "why": harness.NO_PRICE_ONLY_LOADER}
    assert f"Price-only, beside the total-return headline: not computed: {harness.NO_PRICE_ONLY_LOADER}." in harness.markdown(report)


def test_a_new_features_run_with_a_price_only_loader_passed_by_hand_is_refused(folder):
    _, config = _new_features_config()
    asked: list = []

    with pytest.raises(harness.NotTheLabsSettings, match="load_price_only"):
        harness.evaluate(_noise(asked=asked), dataclasses.replace(config, load_price_only=lambda key: _stretch(PRICE_ONLY[key])))

    assert asked == []
