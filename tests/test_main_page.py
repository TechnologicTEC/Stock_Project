"""
Guards the app entry point (app/main.py) — the file `streamlit run` and the HF
Space actually launch. It's not under app/pages/, so the page tests don't cover
it; a missing import here (e.g. `gate`) crashes the whole home page on startup,
which is exactly the kind of break this catches.
"""
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

_MAIN = str(Path(__file__).resolve().parent.parent / "app" / "main.py")


def test_main_page_boots_without_exception():
    at = AppTest.from_file(_MAIN)
    at.run(timeout=30)
    assert not at.exception, at.exception
    # Brand now lives in the terminal top bar (markdown), not a giant st.title.
    body = " ".join(m.value for m in at.markdown)
    assert "Investment Co-Pilot" in body
    assert "Dashboard" in body                       # the page-header eyebrow rendered


def _summary(total=9461.78, gl=-410.73, pct=-4.82, day=-155.42):
    return {"total_value": total, "invested_value": total - 1346.06, "total_gain_loss": gl,
            "total_gain_loss_pct": pct, "total_day_change": day, "wallet_balance": 1346.06,
            "holdings_with_errors": []}


def test_dashboard_shows_getting_started_when_no_holdings():
    with patch("engine.portfolio.list_holdings", return_value=[]):
        at = AppTest.from_file(_MAIN)
        at.run(timeout=30)
    assert not at.exception
    md = " ".join(m.value for m in at.markdown)
    assert "add a holding" in md
    assert "coming in later phases" not in md          # the stale line is gone
    # Named as the sidebar names them (app/_theme._NAV): there is no "Portfolio" page.
    assert "open the **Holdings** page" in md and "**Portfolio**" not in md
    assert "**Trading Bot**" in md and "**Settings**" in md


def test_dashboard_shows_snapshot_movers_and_creator_signals():
    valuation = [
        {"ticker": "NVDA", "day_change_pct": 2.1, "day_change_value": 30.0},
        {"ticker": "BBAI", "day_change_pct": -3.5, "day_change_value": -20.0},
        {"ticker": "ASML", "day_change_pct": None, "day_change_value": None},   # ignored
    ]
    board = [{"ticker": "PLTR", "mentions": 3, "last_seen": datetime(2026, 7, 8)}]
    with patch("engine.portfolio.list_holdings", return_value=[{"ticker": "NVDA"}]), \
         patch("engine.portfolio.get_portfolio_summary", return_value=_summary()), \
         patch("engine.portfolio.get_live_valuation", return_value=valuation), \
         patch("engine.creator_signals.mention_leaderboard", return_value=board):
        at = AppTest.from_file(_MAIN)
        at.run(timeout=30)

    assert not at.exception
    metrics = {m.label: m.value for m in at.metric}
    # KPI row is holdings-value led (invested_value = total - wallet), not "Total value".
    assert metrics["Holdings value"] == "$8,115.72"
    assert "Cash / wallet" in metrics and "In NZD" in metrics
    md = " ".join(m.value for m in at.markdown)
    assert "Your holdings" in md                        # the holdings panel rendered
    assert "NVDA" in md and "BBAI" in md                # ...with the positions in it
    assert "PLTR" in md and "3×" in md                  # creator repeat mention


def test_nzd_card_states_the_rate_one_way_round():
    # It read "@ 0.5627 USD/NZD" under a grey up arrow (Nov 2026): backwards by
    # the market convention, and a rate isn't a move. Worded as the Holdings page.
    fx = {"usd_per_nzd": 0.5627, "nzd_per_usd": 1 / 0.5627, "as_of": "2026-11-02",
          "source": "ECB (frankfurter.app)"}
    with patch("engine.portfolio.list_holdings", return_value=[{"ticker": "NVDA"}]), \
         patch("engine.portfolio.get_portfolio_summary", return_value=_summary()), \
         patch("engine.portfolio.get_live_valuation", return_value=[]), \
         patch("engine.creator_signals.mention_leaderboard", return_value=[]), \
         patch("engine.currency.get_rate", return_value=1 / 0.5627), \
         patch("engine.currency.rate_info", return_value=fx):
        at = AppTest.from_file(_MAIN)
        at.run(timeout=30)
    assert not at.exception
    card = next(m for m in at.metric if m.label == "In NZD")
    assert card.value == "NZ$14,422.82"                 # $8,115.72 / 0.5627
    assert card.delta == "1 USD = 1.7771 NZD"
    assert card.proto.direction == card.proto.MetricDirection.NONE   # no arrow


def test_dashboard_shows_upcoming_earnings():
    from datetime import date, timedelta
    soon = (date.today() + timedelta(days=2)).isoformat()
    with patch("engine.portfolio.list_holdings", return_value=[{"ticker": "AAPL"}]), \
         patch("engine.portfolio.get_portfolio_summary", return_value=_summary()), \
         patch("engine.portfolio.get_live_valuation", return_value=[]), \
         patch("engine.creator_signals.mention_leaderboard", return_value=[]), \
         patch("engine.earnings.next_earnings",
               return_value={"date": soon, "eps_estimate": 1.93, "hour": "amc", "days_until": 2}):
        at = AppTest.from_file(_MAIN)
        at.run(timeout=30)
    assert not at.exception
    body = " ".join(m.value for m in at.markdown)
    assert "Reporting soon" in body and "AAPL" in body
    assert "2d" in body                                 # days-until, terminal-style
    # The free data plan has no past results at all (none cached for any ticker, Nov
    # 2026), so the note must not send anyone to look for beats and misses elsewhere.
    assert "isn't shown anywhere in the app" in body or "isn&#x27;t shown anywhere" in body


def test_dashboard_handles_missing_prices_and_no_creator_signals():
    # No live price change and nothing repeated by a creator: the panels must
    # render their empty states rather than blowing up or showing a bare zero.
    flat = [{"ticker": "NVDA", "day_change_pct": None, "day_change_value": None}]
    with patch("engine.portfolio.list_holdings", return_value=[{"ticker": "NVDA"}]), \
         patch("engine.portfolio.get_portfolio_summary", return_value=_summary()), \
         patch("engine.portfolio.get_live_valuation", return_value=flat), \
         patch("engine.creator_signals.mention_leaderboard", return_value=[]):
        at = AppTest.from_file(_MAIN)
        at.run(timeout=30)
    assert not at.exception
    md = " ".join(m.value for m in at.markdown)
    assert "Nothing a creator has repeated" in md
    assert "add channels" not in md                     # only the owner can; guests see this panel
    assert "Leaderboards (weekly live" in md            # the workflow's name since 2 Nov 2026
    assert "Your holdings" in md and "NVDA" in md       # still listed, just without a move


def test_dashboard_screener_read_is_opt_in():
    # screen_tickers runs FinBERT + per-ticker analyst calls, so it must NOT fire
    # on a plain dashboard load — the card offers a button instead.
    with patch("engine.portfolio.list_holdings", return_value=[{"ticker": "NVDA"}]), \
         patch("engine.portfolio.get_portfolio_summary", return_value=_summary()), \
         patch("engine.portfolio.get_live_valuation", return_value=[]), \
         patch("engine.creator_signals.mention_leaderboard", return_value=[]), \
         patch("app._cache.screener_ratings") as rate:
        at = AppTest.from_file(_MAIN)
        at.run(timeout=30)
    assert not at.exception
    assert not rate.called                              # the expensive call was skipped
    assert {m.label for m in at.metric} >= {"Screener read"}
    assert any("Rate holdings" in b.label for b in at.button)



def test_from_the_switch_the_dashboard_shows_the_ranking_the_bots_trade(monkeypatch):
    from engine import screener
    from engine.bot.strategies import screener_common

    def lb(rows, universe="sp500"):
        return {"universe": universe, "generated_at": "2026-11-01",
                "rows": [{"ticker": t, "score": s, "rank": i, "recommendation": "Buy"}
                         for i, (t, s) in enumerate(rows, 1)]}
    screener.save_leaderboard(lb([("BIG", 70.0)]))
    screener.save_leaderboard(lb([("MID", 80.0)], "sp400"))
    for switch, title, first in ((datetime(2100, 1, 1).date(), "S&P 500 leaderboard", "BIG"),
                                 (datetime(2000, 1, 1).date(), "S&P 500 + S&P 400 leaderboard", "MID")):
        monkeypatch.setattr(screener_common, "MERGE_FROM", switch)
        with patch("engine.portfolio.list_holdings", return_value=[{"ticker": "NVDA"}]), \
             patch("engine.portfolio.get_portfolio_summary", return_value=_summary()), \
             patch("engine.portfolio.get_live_valuation", return_value=[]), \
             patch("engine.creator_signals.mention_leaderboard", return_value=[]):
            at = AppTest.from_file(_MAIN)
            at.run(timeout=30)
        assert not at.exception
        md = " ".join(m.value for m in at.markdown)
        assert title in md
        assert md.index(first) < md.index("BIG" if first == "MID" else "Ranking, not a buy list")


def test_the_confidence_panel_gives_both_indexes_corrected_results(monkeypatch):
    """Mid caps fill the top of the merged leaderboard beside it, so the S&P 400's
    own result is always there too. Both come from the corrected tests, never
    from a stored run (tests/test_score_words.py holds the panel's words)."""
    from engine import screener, screener_validation
    from engine.bot.strategies import screener_common

    def lb(ticker, universe):
        return {"universe": universe, "generated_at": "2026-11-01",
                "rows": [{"ticker": ticker, "score": 80.0, "rank": 1, "recommendation": "Strong Buy"}]}

    def result(universe, ic, t, significant):
        return {"universe": universe, "n_tickers": 400,
                "overall": {"mean_ic": ic, "t_stat": t, "hit_rate": 0.6, "significant": significant}}

    screener.save_leaderboard(lb("BIG", "sp500"))
    screener.save_leaderboard(lb("MID", "sp400"))
    screener_validation.save_universe_result(result("sp500", 0.051, 2.15, True))

    def render():
        with patch("engine.portfolio.list_holdings", return_value=[{"ticker": "NVDA"}]), \
             patch("engine.portfolio.get_portfolio_summary", return_value=_summary()), \
             patch("engine.portfolio.get_live_valuation", return_value=[]), \
             patch("engine.creator_signals.mention_leaderboard", return_value=[]):
            at = AppTest.from_file(_MAIN)
            at.run(timeout=30)
        assert not at.exception
        return " ".join(m.value for m in at.markdown)

    for switch in (datetime(2100, 1, 1).date(), datetime(2000, 1, 1).date()):      # before the merge, and after
        monkeypatch.setattr(screener_common, "MERGE_FROM", switch)
        md = render()
        assert "+0.0275 (t 1.81)" in md and "+0.0205 (t 1.51)" in md
        assert "+0.051" not in md and "not been validated" not in md

    screener_validation.save_universe_result(result("sp400", 0.015, 0.72, False))
    md = render()
    assert "+0.0205 (t 1.51)" in md and "+0.015" not in md
