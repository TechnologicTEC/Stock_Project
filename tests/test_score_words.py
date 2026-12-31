"""
What the site says about its score, held to the evidence (Dec 2026).

The research program tested the score on corrected data in two periods and two
indexes, and it is not shown to predict returns. These tests hold three things:
the figures the pages give are the research result files' own; the shared
sentences live in one place (app/_score_words.py); and no page, in any state a
stored run can put it in, says more than that.
"""
import csv
import importlib
import json
import re
from datetime import date
from pathlib import Path
from unittest.mock import patch

import pytest
from streamlit.testing.v1 import AppTest

from engine import portfolio, projections, screener, screener_validation

REPO = Path(__file__).resolve().parent.parent
RESEARCH = REPO / "research"
MAIN, PAGES = REPO / "app" / "main.py", REPO / "app" / "pages"
INDEXES = ("sp500", "sp400")
FACTORS = ("valuation", "growth", "profitability", "momentum")

TESTED = "The score has been tested, and it is not shown to predict returns."
COVERED = ("The tests covered four of the score's six parts: "
           "news sentiment and analyst view were not tested.")
FIGURES = {"sp500": ("-0.0066 (t -0.44)", "+0.0275 (t 1.81)"),
           "sp400": ("-0.0192 (t -1.34)", "+0.0205 (t 1.51)")}

# Words that claim an effect. None may be on a page, whatever is stored.
CLAIMS = ("faint tilt", "faint but real", "a faint", "supports using", "measured edge", "the edge",
          "no measurable edge", "predictive power for", "has actually been worth", "point of score has been worth",
          "live test", "distinguishable from zero", "is being built")


def _words():
    return importlib.import_module("app._score_words")


# --------------------------------------------------------------------------
# The figures are the research result files' own
# --------------------------------------------------------------------------

def _result(path: str) -> dict:
    return json.loads((RESEARCH / "workstreams" / path).read_text(encoding="utf-8"))


def _to_2021(index: str) -> dict:
    return _result("phase-1/results/ws00_h2016.json")["indexes"][index]


def _since_2021(index: str) -> dict:
    tables = _result("phase_2/results/returns_baseline_compare.json")["rule_2"]["tables"]
    return tables[f"{index} with_the_returns_too"]["figures"]


@pytest.mark.parametrize("index", INDEXES)
def test_the_corrected_figures_are_the_result_files_own(index):
    first, second = _to_2021(index)["primary_test"], _since_2021(index)["composite"]
    assert _words().CORRECTED[index] == (
        (round(first["mean_ic"], 4), round(first["t"], 2)),
        (second["mean_ic"][1], second["t"][1]))             # [1]: as it stands, [0] before the last correction
    assert _words().figures(index) == FIGURES[index]


@pytest.mark.parametrize("index", INDEXES)
def test_the_score_clears_its_bar_in_neither_period(index):
    first, second = _to_2021(index)["primary_test"], _since_2021(index)["composite"]
    assert first["clears_both"] is False and abs(first["t"]) < first["students_bar"]
    assert abs(second["t"][1]) < second["bar"]
    assert round(first["students_bar"], 1) == round(second["bar"], 1) == 2.0      # "a t of about 2"


@pytest.mark.parametrize("factor", FACTORS)
@pytest.mark.parametrize("index", INDEXES)
def test_no_factor_clears_its_bar_in_either_period(index, factor):
    """NO_FACTOR and the README name no period, so all sixteen results must be
    on file. The single-test bar is the lower one, so failing it fails both."""
    first = _to_2021(index)["secondary_tests"]["a_each_factor_alone"]
    second = _since_2021(index)
    assert set(first) == set(FACTORS) == set(second) - {"composite"}
    assert abs(first[factor]["t"]) < 1.99 < first[factor]["students_bar_shown"]
    assert abs(second[factor]["t"][1]) < second[factor]["bar"]
    assert "neither the score nor any of its four measured factors clears its bar" in _words().NO_FACTOR


# --------------------------------------------------------------------------
# One home for the sentences and the figures
# --------------------------------------------------------------------------

def _flat(text: str) -> str:
    """Text as a reader meets it: string pieces joined, comment marks and
    emphasis dropped, white space collapsed."""
    text = re.sub(r"[\"']\s*\n\s*f?[\"']", "", text)
    text = re.sub(r"\n\s*#", " ", text)
    return " ".join(text.replace("*", "").split())


def test_the_shared_sentences_are_as_agreed():
    w = _words()
    assert (w.TESTED, w.COVERED) == (TESTED, COVERED)
    assert w.HEADLINE == "Tested: not shown to predict returns"
    assert w.BOTS == "The bots' returns cannot say whether the score works."


def test_no_page_has_its_own_copy():
    w = _words()
    for path in [MAIN, *PAGES.glob("*.py"), REPO / "app" / "_bot_panels.py"]:
        text = _flat(path.read_text(encoding="utf-8"))
        for own in (w.TESTED, w.COVERED, w.LUCK, w.BOTS, w.HEADLINE, w.NO_FACTOR,
                    "0.0066", "0.0275", "0.0192", "0.0205"):
            assert own not in text, f"{path.name}: {own}"


def test_the_readme_gives_the_same_figures_as_the_pages_and_no_other_gap():
    """It gave the first audit's gap between the indexes, +0.001, under a table whose own gap is +0.0070."""
    readme = (REPO / "README.md").read_text(encoding="utf-8")
    for index, label in _words().LABELS.items():
        assert f"| {label} | {' | '.join(FIGURES[index])} |" in readme
    assert "+0.001" not in readme
    assert ("Mid caps give the same answer. The score is not shown to predict returns in the S&P 400 either. "
            "The trading bots have merged the S&P 400") in _flat(readme)


def test_none_of_the_37_places_still_says_what_it_said():
    with open(RESEARCH / "reviews" / "closing_report" / "site_words.csv", encoding="utf-8", newline="") as handle:
        places = list(csv.DictReader(handle))
    assert len(places) == 37
    still = [p["id"] for p in places if _flat(p["words"]) in _flat((REPO / p["file"]).read_text(encoding="utf-8"))]
    assert still == []


@pytest.mark.parametrize("path", [
    "README.md", "scripts/screen_universe.py", ".github/workflows/screen-leaderboard.yml",
    *sorted(p.relative_to(REPO).as_posix() for folder in ("app", "engine") for p in (REPO / folder).rglob("*.py"))])
def test_no_file_claims_an_effect(path):
    text = _flat((REPO / path).read_text(encoding="utf-8")).lower()
    for claim in ("faint tilt", "faint but real", "real, but faint", "measured edge", "genuine stock selection",
                  "the composite works", "has shown decent predictive power", "score has actually been worth",
                  "edge was only measured", "live test of", "the ic measured (~+0.05)"):
        assert claim not in text, claim


# --------------------------------------------------------------------------
# The pages, in every state a stored run can put them in
# --------------------------------------------------------------------------

def _run_result(universe: str, *, significant: bool, factor_significant: bool = False) -> dict:
    t_stat = 3.4 if significant else 1.2
    factor = {"label": "Valuation", "mean_ic": 0.08, "t_stat": 3.4 if factor_significant else 1.2, "ic_ir": 0.6,
              "hit_rate": 0.7, "significant": factor_significant, "n_dates": 61, "n_dates_eff": 20}
    return {"universe": universe, "n_tickers": 493, "n_points": 29760, "horizon_days": 91, "step_days": 30,
            "generated_at": "2026-12-02", "n_tests": 4, "t_threshold": 2.5, "include_analyst": False,
            "overall": {"mean_ic": 0.0512, "t_stat": t_stat, "n_dates": 61, "n_dates_eff": 20, "hit_rate": 0.69,
                        "ic_ir": 0.479, "significant": significant},
            "factor_ic": {"valuation": factor}}


STATES = {"nothing stored": None, "not significant": (False, False), "a factor alone": (False, True),
          "significant": (True, False), "significant with a factor": (True, True)}


def _store(state: str) -> None:
    if STATES[state] is None:
        return
    significant, factor = STATES[state]
    for universe in INDEXES:
        screener_validation.save_universe_result(
            _run_result(universe, significant=significant, factor_significant=factor))


def _text(at: AppTest) -> str:
    """Everything the page wrote for a reader (its style sheet is markdown too)."""
    return " ".join(str(e.value).replace(" ", " ") for kind in ("markdown", "caption", "info", "warning", "error", "success")
                    for e in getattr(at, kind) if "<style" not in str(e.value))


def _claims_nothing(text: str) -> None:
    low = text.lower().replace("*", "")
    assert [claim for claim in CLAIMS if claim in low] == []


def _leaderboards() -> None:
    def factors(score):
        return {name: screener.FactorResult(score, []) for name in screener.FACTOR_WEIGHTS}

    screener.save_leaderboard(screener.build_leaderboard(
        [screener.ScreenerResult("AAA", 88.0, "Strong Buy", factors(88.0), [])]))
    screener.save_leaderboard(screener.build_leaderboard(
        [screener.ScreenerResult("MID", 90.0, "Strong Buy", factors(90.0), [])], universe="sp400"))


@pytest.fixture(params=["owner", "guest"])
def viewer(request, monkeypatch):
    if request.param == "guest":
        monkeypatch.setenv("DEV_LOGIN_EMAIL", "stranger@example.com")     # on no allowlist: a guest
    return request.param


@pytest.mark.parametrize("state", STATES)
def test_the_dashboard_panel_gives_the_corrected_result_whatever_is_stored(state):
    _store(state)
    _leaderboards()
    summary = {"total_value": 1000.0, "invested_value": 900.0, "total_gain_loss": 0.0, "total_gain_loss_pct": 0.0,
               "total_day_change": 0.0, "wallet_balance": 100.0, "holdings_with_errors": []}
    with patch("engine.portfolio.list_holdings", return_value=[{"ticker": "NVDA"}]), \
         patch("engine.portfolio.get_portfolio_summary", return_value=summary), \
         patch("engine.portfolio.get_live_valuation", return_value=[]), \
         patch("engine.creator_signals.mention_leaderboard", return_value=[]):
        at = AppTest.from_file(str(MAIN)).run(timeout=60)
    assert not at.exception
    text = _text(at)
    assert "Signal confidence" in text and "Tested: not shown to predict returns" in text
    assert "not statistically significant" in text and COVERED in text
    assert all(one in text for index in INDEXES for one in FIGURES[index])
    assert "not a forecast" in text
    assert "0.051" not in text                                  # the stored, overstated figure is not repeated
    _claims_nothing(text)


@pytest.mark.parametrize("state", STATES)
def test_the_screener_note_gives_the_corrected_result_whatever_is_stored(state, viewer):
    _store(state)
    _leaderboards()
    at = AppTest.from_file(str(PAGES / "2_screener.py")).run(timeout=60)
    at.radio(key="lb_universe").set_value("Both").run(timeout=60)
    assert not at.exception
    warnings = " ".join(w.value for w in at.warning)
    assert "**Not a buy list.**" in warnings and TESTED in warnings and COVERED in warnings
    assert warnings.count("not statistically significant") == 2            # once for each index
    assert all(one in warnings for index in INDEXES for one in FIGURES[index])
    assert "not a prediction these names will outperform" in warnings and "Not financial advice" in warnings
    assert "cannot say whether the score works" in warnings                # the S&P 400 rows the bots trade
    assert (f"{FIGURES['sp500'][1]}, not statistically significant. A result counts at a t of about 2, "
            "up or down.") in warnings
    assert "0.051" not in warnings
    _claims_nothing(_text(at))


@pytest.mark.parametrize("state", STATES)
def test_the_validation_page_opens_with_the_corrected_result(state, viewer):
    """With or without a ticker picked: a signed-in user with none never reached
    the index section, so the note stands at the top of the page."""
    _store(state)
    at = AppTest.from_file(str(PAGES / "6_validation.py")).run(timeout=60)
    assert not at.exception
    note = at.warning[0].value.replace(" ", " ")
    assert note.startswith(f"**{TESTED}**") and COVERED in note
    assert "The corrected tests are finished" in note and "Not statistically significant" in note
    assert all(one in note for index in INDEXES for one in FIGURES[index])
    assert "for two reasons" in note and "survivorship bias" in note and "share splits" in note
    assert "not proof the score is worthless" in note
    _claims_nothing(_text(at))


@pytest.mark.parametrize("state", [s for s in STATES if STATES[s]])
def test_a_stored_run_is_never_called_proof(state, viewer):
    significant, factor = STATES[state]
    portfolio.add_holding("AAPL", 10, 150.0, date(2022, 1, 1))
    _store(state)
    at = AppTest.from_file(str(PAGES / "6_validation.py")).run(timeout=60)
    assert not at.exception
    text = _text(at)
    assert "This run overstates the score" in text                         # beside the stored figures, always
    assert ("**Clearing this bar is not proof.**" in text) is significant
    assert ("The binding constraint is *independent time" in text) is not significant   # today's warning stays
    assert ("buys more independent periods. This is no basis for reweighting." in text) is not significant
    assert "mandate" not in text                                           # "not yet" said it might come
    assert ("**A YES here is not proof.**" in text) is factor
    if significant or factor:
        assert "clears its bar" in text and "no basis for reweighting" in text
    assert any(m.label == "Cross-sectional IC" and m.value == "+0.051" for m in at.metric)   # the run is kept
    _claims_nothing(text)


@pytest.mark.parametrize("ic", [0.20, 0.05, 0.0, -0.12])
def test_one_stocks_record_has_the_same_neutral_icon_whatever_it_says(ic):
    """The words say that one stock is too noisy to judge by. A green or a red light said otherwise."""
    portfolio.add_holding("AAPL", 10, 100.0, date(2025, 1, 2))
    projections.remember_validation_ic("AAPL", ic, n=22)
    result = screener.ScreenerResult("AAPL", 66.0, "Buy", {}, [])
    with patch("engine.screener.screen_tickers", return_value=[result]):
        at = AppTest.from_file(str(PAGES / "2_screener.py")).run(timeout=60)
        next(b for b in at.button if "Run screener" in b.label).click()
        at.run(timeout=60)
    assert not at.exception
    line = next(m.value for m in at.markdown if "**Track record:**" in m.value)
    assert line.startswith("⚪ **Track record:** this Screener score ")
    assert screener_validation.track_record("AAPL")["text"] in line       # the words are as they were


def test_the_tables_of_the_dashboard_and_validation_page_fit_a_phone():
    """At 390 pixels the per-factor table was cut off before its 'Beats zero?' column, and the
    dashboard's holdings ran over their panel. The class
    is what tightens a table on a narrow screen (app/_theme.py); the look itself was checked by eye."""
    from app import _theme

    css = Path(_theme.__file__).read_text(encoding="utf-8")
    assert re.search(r"@media \(max-width: 640px\) \{\{[^@]*\.cp-table\.cp-fit", css)
    for path, tables in ((PAGES / "6_validation.py", 2), (MAIN, 1)):
        assert path.read_text(encoding="utf-8").count('class="cp-table cp-fit"') == tables, path.name


def test_the_note_keeps_each_figure_in_one_piece():
    """On a phone '(t -0.44)' and 'S&P 500' were split over two lines."""
    table = _words().table_markdown()
    assert "S&P 500" in table and "-0.0066 (t -0.44)" in table


def test_the_health_page_says_the_lean_is_switched_off():
    """Its words stand only while the lean is locked: unlock it and they go too."""
    assert projections.OUTLOOK_LEAN_LOCKED is True
    portfolio.add_holding("AAPL", 10, 100.0, date(2025, 1, 2))
    result = projections.ProjectionResult(
        label="Your portfolio", lookback_days=365, horizon_days=365, horizon_trading_days=252, n_return_days=10,
        start_value=100.0, daily_drift=0.0, daily_volatility=0.0, annualized_volatility_pct=0.0, insufficient_data=True)
    with patch("engine.portfolio.finnhub_client.get_quote", return_value={"c": 100.0, "pc": 99.0, "d": 1.0, "dp": 1.0}), \
         patch("engine.portfolio.finnhub_client.get_company_profile", side_effect=RuntimeError("no profile")), \
         patch("engine.price_history.yfinance_client.get_historical_ohlcv", return_value=[]), \
         patch("engine.health.fred_client.get_series", side_effect=RuntimeError("no FRED")), \
         patch("engine.projections.project_portfolio", return_value=result):
        at = AppTest.from_file(str(PAGES / "3_health.py")).run(timeout=60)
    assert not at.exception
    text = _text(at)
    assert "The lean on the **Screener's score** is switched off" in text and TESTED in text
    assert "0.28" not in text
    box = next(c for c in at.checkbox if "Screener's score" in c.label)
    assert box.label == "Show the Screener's score (the lean is switched off)"
    assert "not shown to predict returns" in box.help and "0.28" not in box.help
    _claims_nothing(text + " " + box.help)


# --------------------------------------------------------------------------
# engine/ cannot read app/, so its sentences are held to the same words here
# --------------------------------------------------------------------------

def test_the_projection_reasons_give_the_same_answer():
    assert _words().NOT_SHOWN == "not shown to predict returns"
    assert projections.LEAN_LOCKED_REASON == (
        "the lean is switched off, because the score is not shown to predict returns")
    outside = "not an S&P 500 company, and the score is not shown to predict returns"
    assert projections.outlook_evidence("ASML") == (0.0, None, outside)
    assert projections._portfolio_outlook_detail(2, 0, 0, "").endswith(
        "is an S&P 500 company, and the score is not shown to predict returns")


@pytest.mark.parametrize("ic, says", [(0.20, "went with higher returns on this stock's own past dates"),
                                      (0.05, "went with slightly higher returns on this stock's own past dates")])
def test_one_stocks_own_record_is_not_a_verdict_on_the_score(ic, says):
    projections.remember_validation_ic("NVDA", ic, n=18)
    track = screener_validation.track_record("NVDA")
    assert track["text"] == says
    assert track["scope_note"].endswith(
        "so this is too noisy to judge the rating by; the corrected index tests can, and there "
        "the score is not shown to predict returns.")
