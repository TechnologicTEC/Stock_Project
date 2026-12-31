"""
Exercises app/pages/6_validation.py via AppTest. walk_forward is mocked (its
engine logic is covered in test_screener_validation.py) so the page stays
network-free — this catches UI-wiring mistakes only.
"""
from datetime import date
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from engine import portfolio

PAGE_PATH = str(Path(__file__).resolve().parent.parent / "app" / "pages" / "6_validation.py")


def _factors(sentiment):
    return {"valuation": 50.0, "growth": 40.0, "profitability": 60.0,
            "momentum": 55.0, "analyst_confidence": 65.0, "sentiment": sentiment}


def _canned_points():
    return [
        {"date": date(2022, 1, 1), "score": 32.0, "recommendation": "Sell", "forward_return_pct": -6.0, "factors": _factors(40.0)},
        {"date": date(2022, 3, 1), "score": 48.0, "recommendation": "Hold", "forward_return_pct": 1.0, "factors": _factors(45.0)},
        {"date": date(2022, 5, 1), "score": 55.0, "recommendation": "Hold", "forward_return_pct": 3.0, "factors": _factors(50.0)},
        {"date": date(2022, 7, 1), "score": 66.0, "recommendation": "Buy", "forward_return_pct": 9.0, "factors": _factors(60.0)},
        {"date": date(2022, 9, 1), "score": 78.0, "recommendation": "Strong Buy", "forward_return_pct": 14.0, "factors": _factors(70.0)},
        {"date": date(2022, 11, 1), "score": 82.0, "recommendation": "Strong Buy", "forward_return_pct": 17.0, "factors": _factors(72.0)},
    ]


def test_validation_page_prompts_when_no_ticker():
    at = AppTest.from_file(PAGE_PATH)
    at.run(timeout=30)
    assert not at.exception
    assert any("validate the Screener" in el.value for el in at.info)


def _universe_result(**overrides):
    factor = {"label": "Valuation", "mean_ic": 0.03, "t_stat": 1.2, "ic_ir": 0.2,
              "hit_rate": 0.6, "significant": False, "n_dates": 61}
    return {"universe": "sp500", "n_tickers": 493, "n_points": 29760, "horizon_days": 91,
            "step_days": 30, "generated_at": "2026-10-02", "n_tests": 4, "t_threshold": 2.5,
            "include_analyst": False,
            "overall": {"mean_ic": 0.051, "t_stat": 2.15, "n_dates": 61, "n_dates_eff": 20,
                        "hit_rate": 0.69, "ic_ir": 0.479, "significant": True},
            "factor_ic": {"valuation": factor}, **overrides}


def test_the_universe_section_states_what_the_stored_run_tested():
    """The multiple-testing sentence follows the run's own test count (4 here,
    not the 6 it used to assume), and a run with analyst switched off says so
    rather than calling that factor 'thin'."""
    from engine import screener_validation

    portfolio.add_holding("AAPL", 10, 150.0, date(2022, 1, 1))
    screener_validation.save_universe_result(_universe_result())
    at = AppTest.from_file(PAGE_PATH)
    at.run(timeout=30)
    assert not at.exception
    captions = " ".join(c.value for c in at.caption)
    assert "With 4 factors there's a ~19% chance" in captions
    assert "6 factors" not in captions
    assert "**not included**" in captions and "will be thin" not in captions
    assert "**S&P 500**" in captions and "SP500" not in captions


def test_validation_page_runs_and_renders_verdict():
    portfolio.add_holding("AAPL", 10, 150.0, date(2022, 1, 1))

    with patch("engine.screener_validation.walk_forward", return_value=_canned_points()) as mock_wf:
        at = AppTest.from_file(PAGE_PATH)
        at.run(timeout=30)
        next(b for b in at.button if "Run validation" in b.label).click()
        at.run(timeout=30)

    assert not at.exception
    labels = {m.label for m in at.metric}
    assert "Information coefficient" in labels
    assert "Observations" in labels
    # the monotonic canned data should read as a positive relationship
    assert any("Positive" in str(m.value) for m in at.markdown)
    # the per-factor breakdown (showing news sentiment is used) renders
    assert any("Factor breakdown" in str(h.value) for h in at.subheader)
    # news sentiment is opt-in, so a default run must NOT query GDELT
    assert mock_wf.call_args.kwargs.get("include_news") is False


def test_validation_page_draws_a_trend_line_and_explains_it_against_the_ic():
    """The scatter's trend line is a raw least-squares fit, while the headline IC
    is a rank correlation — the caption must say so, or the two get conflated."""
    portfolio.add_holding("AAPL", 10, 150.0, date(2022, 1, 1))

    with patch("engine.screener_validation.walk_forward", return_value=_canned_points()):
        at = AppTest.from_file(PAGE_PATH)
        at.run(timeout=30)
        next(b for b in at.button if "Run validation" in b.label).click()
        at.run(timeout=30)

    assert not at.exception
    captions = " ".join(c.value for c in at.caption)
    assert "least-squares fit" in captions
    assert "per score point" in captions       # the slope is quoted, not just drawn
    assert "rank" in captions                  # ...and distinguished from the IC


def test_validation_page_pooled_per_factor_ic():
    portfolio.add_holding("AAPL", 10, 150.0, date(2022, 1, 1))
    pooled_summary = {
        "n": 40, "n_tickers": 3, "insufficient_data": False, "information_coefficient": 0.06,
        "bands": [], "trend": None,
        "factor_ic": {
            "momentum": {"label": "Momentum / Technical", "ic": 0.09, "n": 40},
            "valuation": {"label": "Valuation", "ic": -0.01, "n": 38},
        },
    }
    with patch("engine.screener_validation.pooled_walk_forward", return_value=[{"ticker": "AAPL"}]) as run, \
         patch("engine.screener_validation.summarize_pooled", return_value=pooled_summary):
        at = AppTest.from_file(PAGE_PATH)
        at.run(timeout=30)
        next(b for b in at.button if "Run pooled validation" in b.label).click()
        at.run(timeout=30)

    assert not at.exception
    run.assert_called_once()
    labels = {m.label for m in at.metric}
    assert "Pooled overall IC" in labels and "Tickers pooled" in labels
    # The per-factor IC is now a terminal table (markdown), not a dataframe.
    body = " ".join(m.value for m in at.markdown)
    assert "Per-factor IC" in body
    assert "Momentum / Technical" in body and "Valuation" in body
    # Neither factor is significant here, so both must be flagged as not beating
    # zero. Matched on the rendered badge markup, not the bare words: the injected
    # stylesheet is itself a markdown element, so its comments are in `body` too.
    assert body.count(">NO<") >= 2
    assert ">YES<" not in body


def test_validation_page_news_toggle_opts_into_gdelt():
    portfolio.add_holding("AAPL", 10, 150.0, date(2022, 1, 1))

    with patch("engine.screener_validation.walk_forward", return_value=_canned_points()) as mock_wf:
        at = AppTest.from_file(PAGE_PATH)
        at.run(timeout=30)
        next(cb for cb in at.checkbox if "news sentiment" in cb.label).set_value(True)
        at.run(timeout=30)
        next(b for b in at.button if "Run validation" in b.label).click()
        at.run(timeout=30)

    assert not at.exception
    assert mock_wf.call_args.kwargs.get("include_news") is True


def test_validation_page_remembers_ic_for_projections():
    from engine import projections
    portfolio.add_holding("AAPL", 10, 150.0, date(2022, 1, 1))

    assert projections.cached_validation_ic("AAPL") is None
    with patch("engine.screener_validation.walk_forward", return_value=_canned_points()):
        at = AppTest.from_file(PAGE_PATH)
        at.run(timeout=30)
        next(b for b in at.button if "Run validation" in b.label).click()
        at.run(timeout=30)

    assert not at.exception
    # The monotonic canned data yields a strong positive IC, now cached so the
    # Health page's projection tilt can reuse it.
    assert projections.cached_validation_ic("AAPL") is not None


def test_validation_page_handles_empty_result():
    portfolio.add_holding("XYZ", 1, 10.0, date(2022, 1, 1))
    with patch("engine.screener_validation.walk_forward", return_value=[]):
        at = AppTest.from_file(PAGE_PATH)
        at.run(timeout=30)
        next(b for b in at.button if "Run validation" in b.label).click()
        at.run(timeout=30)

    assert not at.exception
    assert any("Couldn't reconstruct any scored dates" in w.value for w in at.warning)


def test_a_significant_stored_run_is_not_proof_and_no_reweighting_basis():
    """With the overall result past the bar, the "not a reweighting mandate"
    warning stopped showing. The stored run overstates the score, so clearing
    its bar is said to be no proof."""
    from engine import screener_validation

    portfolio.add_holding("AAPL", 10, 150.0, date(2022, 1, 1))
    screener_validation.save_universe_result(_universe_result())
    at = AppTest.from_file(PAGE_PATH)
    at.run(timeout=30)
    assert not at.exception
    assert any("Clearing this bar is not proof" in w.value for w in at.warning)
    assert not any("justify reweighting" in e.label for e in at.expander)


def test_the_not_proof_note_stays_when_a_factor_clears_the_bar_too():
    """Until Dec 2026 nothing at all was said in this state."""
    from engine import screener_validation

    portfolio.add_holding("AAPL", 10, 150.0, date(2022, 1, 1))
    strong = {"label": "Momentum", "mean_ic": 0.06, "t_stat": 3.1, "ic_ir": 0.6,
              "hit_rate": 0.7, "significant": True, "n_dates": 61}
    screener_validation.save_universe_result(_universe_result(factor_ic={"momentum": strong}))
    at = AppTest.from_file(PAGE_PATH)
    at.run(timeout=30)
    assert any("Clearing this bar is not proof" in w.value for w in at.warning)
    assert any("A YES here is not proof" in c.value for c in at.caption)


def test_a_factor_that_was_switched_off_reads_not_tested():
    """Analyst and sentiment were off for the run (0 dates); "NO" read as tested and failed."""
    from engine import screener_validation

    portfolio.add_holding("AAPL", 10, 150.0, date(2022, 1, 1))
    off = {"label": "Sentiment", "mean_ic": None, "t_stat": None, "ic_ir": None,
           "hit_rate": None, "significant": False, "n_dates": 0}
    screener_validation.save_universe_result(_universe_result(
        factor_ic={"valuation": _universe_result()["factor_ic"]["valuation"], "sentiment": off}))
    at = AppTest.from_file(PAGE_PATH)
    at.run(timeout=30)
    body = " ".join(m.value for m in at.markdown)
    assert "NOT TESTED" in body
