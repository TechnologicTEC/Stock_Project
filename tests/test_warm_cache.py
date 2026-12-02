"""
scripts/warm_cache.py — the scheduled (GitHub Actions) warm-up. These cover the
news pass added on top of prices+fundamentals: it runs per ticker with
force=True, is skipped when WARM_NEWS is off, and one ticker's failure doesn't
abort the run. Every engine call is mocked — no network, no real DB reads.
"""
import importlib.util
import pathlib
from contextlib import ExitStack
from unittest.mock import patch

_PATH = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "warm_cache.py"
_spec = importlib.util.spec_from_file_location("warm_cache_mod", _PATH)
warm_cache = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(warm_cache)


def _common(stack, news_warm=True):
    """Patch out everything main() touches except news, and return nothing —
    news.ensure_fresh is patched by each test so it can assert on it."""
    stack.enter_context(patch.object(warm_cache, "configure"))
    stack.enter_context(patch.object(warm_cache, "all_tickers", return_value=["AAA", "BBB"]))
    stack.enter_context(patch.object(warm_cache, "bot_tickers", return_value=[]))
    stack.enter_context(patch.object(warm_cache.price_history, "refresh", return_value=5))
    stack.enter_context(patch.object(warm_cache.cache, "get_or_fetch_fundamentals"))
    stack.enter_context(patch.object(warm_cache.time, "sleep"))
    stack.enter_context(patch.object(warm_cache, "WARM_NEWS", news_warm))


def test_main_warms_news_for_each_ticker():
    with ExitStack() as stack:
        _common(stack, news_warm=True)
        ensure = stack.enter_context(patch.object(warm_cache.news, "ensure_fresh", return_value=2))
        warm_cache.main()
    assert sorted(c.args[0] for c in ensure.call_args_list) == ["AAA", "BBB"]
    assert all(c.kwargs.get("force") is True for c in ensure.call_args_list)


def test_main_skips_news_when_disabled():
    with ExitStack() as stack:
        _common(stack, news_warm=False)
        ensure = stack.enter_context(patch.object(warm_cache.news, "ensure_fresh"))
        warm_cache.main()
    ensure.assert_not_called()


def test_main_news_failure_is_isolated():
    with ExitStack() as stack:
        _common(stack, news_warm=True)
        ensure = stack.enter_context(
            patch.object(warm_cache.news, "ensure_fresh", side_effect=RuntimeError("boom")))
        warm_cache.main()  # must not raise — a bad ticker can't sink the whole run
    assert ensure.call_count == 2  # attempted for both tickers despite the error


# --------------------------------------------------------------------------
# Bot-traded names. check_fills grades a fill against that day's OPEN, which
# needs a cached bar — and nothing was fetching one for the names the bot
# trades, because it holds neither holdings nor watchlist.
# --------------------------------------------------------------------------

def test_bot_traded_names_get_their_prices_warmed():
    with ExitStack() as stack:
        _common(stack, news_warm=False)
        stack.enter_context(patch.object(warm_cache, "bot_tickers",
                                         return_value=["MU", "GOOG"]))
        refresh = stack.enter_context(
            patch.object(warm_cache.price_history, "refresh", return_value=5))
        warm_cache.main()
    warmed = [c.args[0] for c in refresh.call_args_list]
    assert warmed == ["AAA", "BBB", "MU", "GOOG"]


def test_a_bot_name_already_held_is_not_warmed_twice():
    with ExitStack() as stack:
        _common(stack, news_warm=False)
        stack.enter_context(patch.object(warm_cache, "bot_tickers",
                                         return_value=["AAA", "MU"]))
        refresh = stack.enter_context(
            patch.object(warm_cache.price_history, "refresh", return_value=5))
        warm_cache.main()
    warmed = [c.args[0] for c in refresh.call_args_list]
    assert warmed == ["AAA", "BBB", "MU"]


def test_bot_names_skip_fundamentals_and_news():
    """Prices only. The full treatment is ~10s a name — across a 50-name decile
    book that turns a 3-minute job into a 20-minute one for data nothing reads."""
    with ExitStack() as stack:
        _common(stack, news_warm=True)
        stack.enter_context(patch.object(warm_cache, "bot_tickers", return_value=["MU"]))
        stack.enter_context(patch.object(warm_cache.price_history, "refresh", return_value=5))
        funds = stack.enter_context(
            patch.object(warm_cache.cache, "get_or_fetch_fundamentals"))
        newsed = stack.enter_context(
            patch.object(warm_cache.news, "ensure_fresh", return_value=1))
        warm_cache.main()
    assert [c.args[0] for c in funds.call_args_list] == ["AAA", "BBB"]
    assert [c.args[0] for c in newsed.call_args_list] == ["AAA", "BBB"]


def test_one_bot_price_failure_does_not_abort_the_rest():
    def flaky(ticker, *a, **k):
        if ticker == "MU":
            raise RuntimeError("upstream 500")
        return 5

    with ExitStack() as stack:
        _common(stack, news_warm=False)
        stack.enter_context(patch.object(warm_cache, "bot_tickers",
                                         return_value=["MU", "GOOG"]))
        refresh = stack.enter_context(
            patch.object(warm_cache.price_history, "refresh", side_effect=flaky))
        warm_cache.main()
    assert "GOOG" in [c.args[0] for c in refresh.call_args_list]


# --------------------------------------------------------------------------
# bot_tickers itself, against real journal rows (the tests above stub it out).
#
# It used to cover only names ORDERED in the last 30 days, so a name bought
# once and held dropped off a month later: NVTS (bought 3 Sep) stopped
# updating on 6 Oct, and the keyless bot page valued it at a week-old price.
# --------------------------------------------------------------------------

def _journal(ticker, action, days_ago, *, qty=None, notional=None, strategy="creator_conviction"):
    from datetime import datetime, timedelta
    from db.models import BotDecision
    from db.session import get_session
    with get_session() as s:
        s.add(BotDecision(
            run_id="r", strategy=strategy, ticker=ticker, action=action, reason="t",
            status="submitted", qty=qty, notional=notional,
            decided_at=datetime.utcnow() - timedelta(days=days_ago)))


def test_a_name_still_held_is_warmed_however_long_ago_it_was_bought():
    _journal("NVTS", "buy", 40, notional=2_750.0)                 # held, bought long ago
    _journal("CF", "buy", 60, notional=500.0, strategy="score_threshold")
    _journal("CF", "sell", 45, qty=4.0, strategy="score_threshold")  # closed long ago
    _journal("MU", "buy", 2, notional=600.0, strategy="composite_rebalance")
    got = warm_cache.bot_tickers()
    assert "NVTS" in got            # the bug: dropped 30 days after its only buy
    assert "MU" in got              # recent orders still covered
    assert "CF" not in got          # sold and outside the window: nothing to price


# --------------------------------------------------------------------------
# The nightly news prune keeps news_cache bounded on a free-plan database.
# --------------------------------------------------------------------------

def test_main_prunes_old_headlines_after_warming(capsys):
    with ExitStack() as stack:
        _common(stack, news_warm=True)
        stack.enter_context(patch.object(warm_cache.news, "ensure_fresh", return_value=0))
        prune = stack.enter_context(patch.object(warm_cache.cache, "prune_news", return_value=7))
        warm_cache.main()
    prune.assert_called_once_with(keep_newest=warm_cache.news.NEWS_DISPLAY_LIMIT,
                                  keep_days=warm_cache.NEWS_KEEP_DAYS)
    assert "news prune: 7 old headline(s) removed" in capsys.readouterr().out


def test_a_failing_prune_never_fails_the_job(capsys):
    with ExitStack() as stack:
        _common(stack, news_warm=True)
        stack.enter_context(patch.object(warm_cache.news, "ensure_fresh", return_value=0))
        stack.enter_context(patch.object(warm_cache.cache, "prune_news",
                                         side_effect=RuntimeError("locked")))
        warm_cache.main()                                   # must not raise
    assert "news prune FAILED: RuntimeError: locked" in capsys.readouterr().out


def test_main_marks_the_session_done_when_it_finishes():
    """The bot waits for this marker rather than trusting the 15 minutes the
    schedule puts between the two jobs."""
    from datetime import datetime, timezone

    from engine.time_utils import latest_closed_session

    with ExitStack() as stack:
        _common(stack, news_warm=False)
        warm_cache.main()
    marker = warm_cache.cache.get_value(warm_cache.cache.WARM_DONE_KEY)
    assert marker["session"] == latest_closed_session(datetime.now(timezone.utc)).isoformat()


# --------------------------------------------------------------------------
# all_tickers reads each user's rows as that user, so it works under the
# least-privilege role, where RLS hides other users' rows from one query.
# (The Postgres half of this is tests/test_app_role_postgres.py.)
# --------------------------------------------------------------------------

def test_all_tickers_unions_every_users_holdings_and_watchlist(capsys):
    from datetime import date

    from db import session as db_session
    from engine import auth, portfolio, watchlist

    for email, held, watched in (("a@example.com", "aapl", "NVDA"), ("b@example.com", "KO", "AAPL")):
        with db_session.using_user(auth.ensure_user(email, "friend")):
            portfolio.add_holding(held, 1, 100.0, date(2024, 1, 2))
            watchlist.add_to_watchlist(watched)

    assert warm_cache.all_tickers() == ["AAPL", "KO", "NVDA"]
    # Coverage is printed: the bootstrap owner plus the two users above.
    assert "read holdings and watchlists of 3 user(s)" in capsys.readouterr().out
