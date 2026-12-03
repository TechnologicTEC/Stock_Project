"""
Exercises app/pages/2_screener.py itself via Streamlit's AppTest framework.
engine/screener.py's scoring math already has thorough coverage in
test_screener.py; what these tests catch is UI-wiring mistakes.
"""
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import patch

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from engine import cache, screener, screener_validation, watchlist


def _full_factors(score: float) -> dict:
    """Every factor scored. The leaderboard withholds names covering less than
    MIN_FACTOR_WEIGHT, so a rendering fixture has to be fully scored or it
    never reaches the table it is meant to be rendering."""
    return {name: screener.FactorResult(score, []) for name in screener.FACTOR_WEIGHTS}



@pytest.fixture(autouse=True)
def _no_news_by_default():
    """The screener's sentiment factor now calls news.analyze_ticker (FinBERT);
    stub it to 'no recent news' so the page tests stay network- and model-free."""
    from engine import news
    empty = news.NewsAnalysis(ticker="", headlines=[], overall_score=None, has_sentiment=False, total_count=0)
    with patch("engine.news.analyze_ticker", return_value=empty):
        yield


@pytest.fixture(autouse=True)
def _no_watchlist_pricing():
    """The watchlist's since-added table costs a quote + a history lookup per
    ticker. These tests are about UI wiring, so stub the priced rows out — a
    31-name watchlist would otherwise sit on real network calls past the
    AppTest timeout."""
    def unpriced(items):
        return [dict(i, added_on=i["added_at"], days_held=0, added_price=None,
                     current_price=None, change_pct=None) for i in items]

    with patch("engine.watchlist.performance_since_added", side_effect=unpriced):
        yield

# Absolute, not relative - see test_portfolio_page.py's PAGE_PATH comment
# for why: AppTest.from_file()'s fallback path resolution is CWD-dependent
# and fragile, so this sidesteps it entirely.
PAGE_PATH = str(Path(__file__).resolve().parent.parent / "app" / "pages" / "2_screener.py")


def _raw(ticker, pe=20.0, revenue_growth=10.0):
    return screener.TickerRawData(
        ticker=ticker,
        fundamentals={"peTTM": pe, "revenueGrowthTTMYoy": revenue_growth},
        price_df=pd.DataFrame(columns=["open", "high", "low", "close", "volume"]),
        recommendation=None, price_target=None, insider_mspr=None,
        sector_bucket=screener.DEFAULT_SECTOR_BUCKET, raw_industry=None, errors=[],
    )


def test_screener_page_renders_empty_state_without_error():
    at = AppTest.from_file(PAGE_PATH)
    at.run(timeout=30)

    assert not at.exception
    assert any("Run screener" in el.value for el in at.info)


def test_screener_page_watchlist_add_remove_round_trip():
    at = AppTest.from_file(PAGE_PATH)
    at.run(timeout=30)

    at.text_input(key="wl_add_input").set_value("NVDA")
    at.run(timeout=30)
    at.button(key="wl_add_btn").click()
    at.run(timeout=30)

    assert not at.exception
    assert [w["ticker"] for w in watchlist.list_watchlist()] == ["NVDA"]

    at.multiselect(key="wl_remove_pick").set_value(["NVDA"])
    at.run(timeout=30)
    next(b for b in at.button if b.key == "wl_remove_btn").click()
    at.run(timeout=30)

    assert not at.exception
    assert watchlist.list_watchlist() == []


def _pick(at):
    """The screening selector, by label: the watchlist's "Remove" box comes first."""
    return next(m for m in at.multiselect if m.label == "From your holdings + watchlist")


def test_screener_page_full_run_and_save():
    watchlist.add_to_watchlist("AAPL")
    watchlist.add_to_watchlist("MSFT")

    raw = {"AAPL": _raw("AAPL", pe=15.0), "MSFT": _raw("MSFT", pe=35.0)}

    with patch("engine.screener._gather_raw_data", side_effect=lambda t: raw[t]):
        at = AppTest.from_file(PAGE_PATH)
        at.run(timeout=30)

        _pick(at).set_value(["AAPL", "MSFT"])
        at.run(timeout=30)

        run_button = next(b for b in at.button if "Run screener" in b.label)
        run_button.click()
        at.run(timeout=30)
        assert not at.exception

        save_buttons = [b for b in at.button if "Save" in b.label]
        assert save_buttons, "expected a save button once results are showing"
        save_buttons[0].click()
        at.run(timeout=30)

    assert not at.exception
    history = screener.get_score_history("AAPL")
    assert len(history) == 1


def test_screener_page_shows_validation_track_record_when_available():
    from engine import projections
    watchlist.add_to_watchlist("AAPL")
    projections.remember_validation_ic("AAPL", 0.20, n=18)      # a strong remembered IC
    raw = {"AAPL": _raw("AAPL", pe=15.0)}

    with patch("engine.screener._gather_raw_data", side_effect=lambda t: raw[t]):
        at = AppTest.from_file(PAGE_PATH)
        at.run(timeout=30)
        _pick(at).set_value(["AAPL"])
        at.run(timeout=30)
        next(b for b in at.button if "Run screener" in b.label).click()
        at.run(timeout=30)

    assert not at.exception
    md = " ".join(m.value for m in at.markdown)
    assert "Track record" in md and "+0.20" in md               # the recommendation carries its IC

    # And a ticker that's never been validated gets the "go validate it" nudge.
    caps = " ".join(c.value for c in at.caption)
    watchlist.add_to_watchlist("MSFT")
    raw["MSFT"] = _raw("MSFT")
    with patch("engine.screener._gather_raw_data", side_effect=lambda t: raw[t]):
        at2 = AppTest.from_file(PAGE_PATH)
        at2.run(timeout=30)
        _pick(at2).set_value(["MSFT"])
        at2.run(timeout=30)
        next(b for b in at2.button if "Run screener" in b.label).click()
        at2.run(timeout=30)
    captions = " ".join(c.value for c in at2.caption)
    assert "No current track record for this ticker" in captions
    assert "No single-stock check has been run on it" in captions
    assert "Not validated yet" not in captions


def test_screener_page_says_plainly_when_a_tickers_track_record_has_expired():
    # 3 Dec 2026: every stored result had passed its 120 days by 22 Nov, and the
    # page then said "Not validated yet" for tickers that had been validated.
    from db.models import ApiCache
    from db.session import get_session
    from engine import projections
    watchlist.add_to_watchlist("AAPL")
    projections.remember_validation_ic("AAPL", 0.20, n=18, as_of=date(2026, 7, 25))
    with get_session() as session:
        row = session.get(ApiCache, projections._validation_ic_cache_key("AAPL"))
        row.fetched_at = row.fetched_at - timedelta(days=131)
    raw = {"AAPL": _raw("AAPL", pe=15.0)}

    with patch("engine.screener._gather_raw_data", side_effect=lambda t: raw[t]):
        at = AppTest.from_file(PAGE_PATH)
        at.run(timeout=30)
        _pick(at).set_value(["AAPL"])
        at.run(timeout=30)
        next(b for b in at.button if "Run screener" in b.label).click()
        at.run(timeout=30)

    assert not at.exception
    captions = " ".join(c.value for c in at.caption)
    assert "No current track record for this ticker" in captions
    assert "last single-stock check was run on 25 Jul 2026" in captions
    assert "Not validated yet" not in captions
    assert "Track record:" not in " ".join(m.value for m in at.markdown)   # the expired number is not shown


def test_leaderboard_shows_empty_prompt_when_no_run_stored():
    at = AppTest.from_file(PAGE_PATH)
    at.run(timeout=30)
    assert not at.exception
    assert any("No leaderboard yet" in el.value for el in at.info)
    # The workflow was renamed on 2 Nov 2026; the prompt named the old one.
    assert any("**Leaderboards (weekly live screen)**" in el.value for el in at.info)


def test_leaderboard_renders_ranking_with_the_measured_ic():
    # Store a leaderboard AND its validation record; the page must show the ranking
    # and staple the IC to it so it can't read as a buy list.
    lb = screener.build_leaderboard([
        screener.ScreenerResult("AAA", 88.0, "Strong Buy",
                                _full_factors(90.0), []),
        screener.ScreenerResult("BBB", 55.0, "Hold",
                                _full_factors(50.0), []),
    ])
    screener.save_leaderboard(lb)
    screener_validation.save_universe_result({
        "overall": {"mean_ic": 0.046, "t_stat": 2.17, "hit_rate": 0.69, "significant": False},
        "factor_ic": {}, "n_tickers": 499, "horizon_days": 91,
    })

    at = AppTest.from_file(PAGE_PATH)
    at.run(timeout=30)
    assert not at.exception

    blob = " ".join(w.value for w in at.markdown) + " ".join(getattr(w, "value", "") for w in at.warning)
    assert "+0.046" in blob                       # the measured IC is shown...
    assert "not a prediction" in blob.lower()     # ...with the honest framing
    # the ranking now renders as a terminal table, not a dataframe
    assert "AAA" in blob and "Highest-scoring right now" in blob
    # The stored hit rate is a fraction; shown as a percentage like everywhere else.
    assert "hit rate 69%" in blob and "hit rate 0.69" not in blob


def test_the_page_does_not_call_its_thresholds_sector_agnostic():
    """Valuation and margin ARE scored against industry thresholds (the
    breakdown says so); the caption above the Run button used to deny it."""
    at = AppTest.from_file(PAGE_PATH)
    at.run(timeout=30)
    assert not at.exception
    captions = " ".join(c.value for c in at.caption)
    assert "sector-agnostic" not in captions
    assert "adjusted for the company's industry" in captions


def _two_name_leaderboard():
    screener.save_leaderboard(screener.build_leaderboard([
        screener.ScreenerResult("AAA", 88.0, "Strong Buy",
                                _full_factors(90.0), []),
        screener.ScreenerResult("BBB", 55.0, "Hold",
                                _full_factors(50.0), []),
    ]))


def test_each_leaderboard_row_has_its_own_add_button():
    _two_name_leaderboard()

    at = AppTest.from_file(PAGE_PATH)
    at.run(timeout=30)

    assert not at.exception
    assert {b.key for b in at.button if b.key and b.key.startswith("lb_add_")} == {"lb_add_AAA", "lb_add_BBB"}

    next(b for b in at.button if b.key == "lb_add_BBB").click()
    at.run(timeout=30)

    assert not at.exception
    assert [w["ticker"] for w in watchlist.list_watchlist()] == ["BBB"]


def test_a_watched_name_shows_a_tick_instead_of_another_add_button():
    _two_name_leaderboard()
    watchlist.add_to_watchlist("AAA")

    at = AppTest.from_file(PAGE_PATH)
    at.run(timeout=30)

    assert not at.exception
    keys = {b.key for b in at.button if b.key and b.key.startswith("lb_add_")}
    assert keys == {"lb_add_BBB"}                       # no second Add for AAA
    assert "✓ watching" in " ".join(m.value for m in at.markdown)


def test_watchlist_shows_percentage_change_since_each_ticker_was_added():
    watchlist.add_to_watchlist("NVDA")

    priced = [{"ticker": "NVDA", "added_at": date.today() - timedelta(days=30),
               "added_on": date.today() - timedelta(days=30), "days_held": 30,
               "added_price": 100.0, "current_price": 125.0, "change_pct": 25.0}]

    with patch("engine.watchlist.performance_since_added", return_value=priced):
        at = AppTest.from_file(PAGE_PATH)
        at.run(timeout=30)

    assert not at.exception
    md = " ".join(m.value for m in at.markdown)
    assert "+25.00%" in md and "Since you added it" in md
    assert "$100.00" in md and "$125.00" in md
    assert 'class="num up"' in md            # a gain is coloured as one


def test_watchlist_row_survives_a_ticker_whose_price_cannot_be_resolved():
    watchlist.add_to_watchlist("NVDA")
    watchlist.add_to_watchlist("BADTICKER")

    priced = [
        {"ticker": "BADTICKER", "added_at": date.today(), "added_on": date.today(),
         "days_held": 0, "added_price": None, "current_price": None, "change_pct": None},
        {"ticker": "NVDA", "added_at": date.today(), "added_on": date.today(),
         "days_held": 0, "added_price": 10.0, "current_price": 9.0, "change_pct": -10.0},
    ]

    with patch("engine.watchlist.performance_since_added", return_value=priced):
        at = AppTest.from_file(PAGE_PATH)
        at.run(timeout=30)

    assert not at.exception
    md = " ".join(m.value for m in at.markdown)
    assert "BADTICKER" in md and "-10.00%" in md   # the dead row doesn't blank the good one
    assert 'class="num down"' in md


def test_leaderboard_shows_the_company_name_beside_the_ticker():
    lb = screener.build_leaderboard([
        screener.ScreenerResult("AAPL", 88.0, "Strong Buy",
                                _full_factors(90.0), [],
                                company_name="Apple Inc"),
        screener.ScreenerResult("ZZZZ", 55.0, "Hold",
                                _full_factors(50.0), []),
    ])
    screener.save_leaderboard(lb)

    at = AppTest.from_file(PAGE_PATH)
    at.run(timeout=30)
    assert not at.exception

    blob = " ".join(m.value for m in at.markdown)
    assert "Apple Inc" in blob
    # A missing profile must degrade to a dash, not a blank or a crash.
    assert "—" in blob


def test_leaderboard_flags_stale_scores_instead_of_showing_them_as_current():
    # The job is weekly and the cache holds 3 weeks, so a missed run would leave
    # old scores looking exactly like fresh ones — the trap that hid an 11-day-old
    # FX rate. The page must call the age out.
    lb = screener.build_leaderboard([
        screener.ScreenerResult("AAA", 70.0, "Buy",
                                _full_factors(70.0), []),
    ])
    lb["generated_at"] = (date.today() - timedelta(days=17)).isoformat()
    screener.save_leaderboard(lb)

    at = AppTest.from_file(PAGE_PATH)
    at.run(timeout=30)
    assert not at.exception
    blob = " ".join(getattr(w, "value", "") for w in at.warning)
    assert "17 days old" in blob
    assert any("17 days ago" in c.value for c in at.caption)


def test_leaderboard_does_not_cry_stale_for_a_fresh_run():
    lb = screener.build_leaderboard([
        screener.ScreenerResult("AAA", 70.0, "Buy",
                                _full_factors(70.0), []),
    ])
    lb["generated_at"] = (date.today() - timedelta(days=2)).isoformat()
    screener.save_leaderboard(lb)

    at = AppTest.from_file(PAGE_PATH)
    at.run(timeout=30)
    assert not at.exception
    blob = " ".join(getattr(w, "value", "") for w in at.warning)
    assert "days old" not in blob                 # 2 days is normal for a weekly job
    assert any("2 days ago" in c.value for c in at.caption)


def test_screener_page_shows_known_limitations_banner():
    watchlist.add_to_watchlist("AAPL")
    raw = {"AAPL": _raw("AAPL")}

    # The exact trigger path (a real 403 setting this flag) is covered in
    # test_screener.py - this test only checks the page surfaces the note
    # correctly once the flag is present.
    cache.set_flag(screener.PRICE_TARGET_UNAVAILABLE_FLAG, True)

    with patch("engine.screener._gather_raw_data", side_effect=lambda t: raw[t]):
        at = AppTest.from_file(PAGE_PATH)
        at.run(timeout=30)
        _pick(at).set_value(["AAPL"])
        at.run(timeout=30)
        run_button = next(b for b in at.button if "Run screener" in b.label)
        run_button.click()
        at.run(timeout=30)

    assert not at.exception
    assert any("price-target endpoint" in el.value for el in at.info)


def test_screener_page_warns_on_large_candidate_lists():
    for i in range(31):
        watchlist.add_to_watchlist(f"T{i}")

    at = AppTest.from_file(PAGE_PATH)
    at.run(timeout=30)
    _pick(at).set_value([f"T{i}" for i in range(31)])
    at.run(timeout=30)

    assert not at.exception
    assert any("lot of Finnhub calls" in el.value for el in at.warning)


# --------------------------------------------------------------------------
# The S&P 400 leaderboard (mid caps): its own ranking, on this page only. The
# score was validated on the S&P 500 alone, so its view must say so.
# --------------------------------------------------------------------------

def _save_both_universes():
    screener.save_leaderboard(screener.build_leaderboard([
        screener.ScreenerResult("AAA", 88.0, "Strong Buy", _full_factors(88.0), []),
        screener.ScreenerResult("BBB", 55.0, "Hold", _full_factors(55.0), []),
    ]))
    screener.save_leaderboard(screener.build_leaderboard([
        screener.ScreenerResult("MID", 90.0, "Strong Buy", _full_factors(90.0), [],
                                company_name="Midco"),
    ], universe="sp400"))


def _lb_tickers(at):
    return [b.key.removeprefix("lb_add_") for b in at.button if b.key and b.key.startswith("lb_add_")]


def test_the_index_switch_defaults_to_the_sp500():
    _save_both_universes()
    at = AppTest.from_file(PAGE_PATH)
    at.run(timeout=30)
    assert not at.exception
    assert at.radio(key="lb_universe").value == "S&P 500"
    assert _lb_tickers(at) == ["AAA", "BBB"]


def test_the_sp400_view_shows_its_own_ranking_and_says_it_is_unvalidated():
    _save_both_universes()
    at = AppTest.from_file(PAGE_PATH)
    at.run(timeout=30)
    at.radio(key="lb_universe").set_value("S&P 400").run(timeout=30)
    assert not at.exception
    assert _lb_tickers(at) == ["MID"]
    warnings = " ".join(getattr(w, "value", "") for w in at.warning)
    assert "not been validated" in warnings
    assert any("S&P 400 names" in c.value for c in at.caption)


def test_the_sp400_view_before_its_first_run_explains_rather_than_errors():
    _two_name_leaderboard()                       # S&P 500 only
    at = AppTest.from_file(PAGE_PATH)
    at.run(timeout=30)
    at.radio(key="lb_universe").set_value("S&P 400").run(timeout=30)
    assert not at.exception
    assert any("No S&P 400 leaderboard yet" in el.value for el in at.info)
    assert _lb_tickers(at) == []


def test_both_merges_by_score_and_labels_each_row_with_its_index():
    """Valid because scoring is absolute: a mid cap's 90 means what a large cap's
    90 means, so one list sorted by score is honest."""
    _save_both_universes()
    at = AppTest.from_file(PAGE_PATH)
    at.run(timeout=30)
    at.radio(key="lb_universe").set_value("Both").run(timeout=30)
    assert not at.exception
    assert _lb_tickers(at) == ["MID", "AAA", "BBB"]
    md = " ".join(m.value for m in at.markdown)
    assert "S&amp;P 400" in md or "S&P 400" in md
    assert "not been validated" in " ".join(getattr(w, "value", "") for w in at.warning)


def test_the_sp400_view_shows_its_measured_result_once_one_exists():
    """After the S&P 400 validation runs, its number replaces "not tested yet" —
    and a result that is not significant is said plainly."""
    _save_both_universes()
    screener_validation.save_universe_result({
        "universe": "sp400", "n_tickers": 399, "horizon_days": 91, "factor_ic": {},
        "overall": {"mean_ic": 0.015, "t_stat": 0.72, "hit_rate": 0.57, "significant": False},
    })
    at = AppTest.from_file(PAGE_PATH)
    at.run(timeout=30)
    at.radio(key="lb_universe").set_value("S&P 400").run(timeout=30)
    assert not at.exception
    warnings = " ".join(getattr(w, "value", "") for w in at.warning)
    assert "+0.015" in warnings and "no measurable edge" in warnings
    assert "not been validated" not in warnings


def test_from_the_switch_date_the_sp400_note_says_the_bots_trade_it(monkeypatch):
    from engine.bot.strategies import screener_common

    _save_both_universes()
    screener_validation.save_universe_result({
        "universe": "sp400", "n_tickers": 399, "horizon_days": 91, "factor_ic": {},
        "overall": {"mean_ic": 0.015, "t_stat": 0.72, "hit_rate": 0.57, "significant": False},
    })
    for switch, expected, absent in ((date.today() + timedelta(days=1), "no bot buys", "trade them anyway"),
                                     (date.today(), "trade them anyway", "no bot buys")):
        monkeypatch.setattr(screener_common, "MERGE_FROM", switch)
        at = AppTest.from_file(PAGE_PATH)
        at.run(timeout=30)
        at.radio(key="lb_universe").set_value("S&P 400").run(timeout=30)
        assert not at.exception
        warnings = " ".join(getattr(w, "value", "") for w in at.warning)
        assert expected in warnings and absent not in warnings



def test_the_both_view_uses_the_shared_merge_and_shows_a_ticker_once():
    screener.save_leaderboard(screener.build_leaderboard([
        screener.ScreenerResult("TWLO", 70.0, "Buy", _full_factors(70.0), []),
    ]))
    screener.save_leaderboard(screener.build_leaderboard([
        screener.ScreenerResult("TWLO", 72.0, "Buy", _full_factors(72.0), []),
        screener.ScreenerResult("MID", 60.0, "Buy", _full_factors(60.0), []),
    ], universe="sp400"))
    at = AppTest.from_file(PAGE_PATH)
    at.run(timeout=30)
    at.radio(key="lb_universe").set_value("Both").run(timeout=30)
    assert not at.exception
    assert _lb_tickers(at) == ["TWLO", "MID"]


def test_the_screen_starts_with_your_holdings_not_the_whole_watchlist():
    """Ticking every holding and watchlist name set off the page's own
    "that's a lot of calls" warning before anything was chosen."""
    from datetime import date as _date

    from engine import portfolio as _portfolio, watchlist as _watchlist

    _portfolio.add_holding("AAPL", 1, 100.0, _date(2025, 1, 2))
    _watchlist.add_to_watchlist("MSFT")
    at = AppTest.from_file(PAGE_PATH)
    at.run(timeout=30)
    pick = next(m for m in at.multiselect if m.label == "From your holdings + watchlist")
    assert pick.value == ["AAPL"] and "MSFT" in pick.options
