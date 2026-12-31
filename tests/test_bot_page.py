"""
Exercises app/pages/11_bot.py via AppTest.

The app/_cache wrappers are patched, so this is network-, key- and DB-free and
catches UI-wiring mistakes only — the arithmetic behind the page is covered in
test_bot_performance.py and the bot itself in test_bot_harness.py.

Two behaviours here are safety properties rather than cosmetics, and are tested
as such: the page must never report an *unset* global switch as "off", and
resuming a stopped strategy must take a deliberate second action.
"""
import re
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

import pytest
from streamlit.testing.v1 import AppTest

from engine.bot import journal, risk

PAGE_PATH = str(Path(__file__).resolve().parent.parent / "app" / "pages" / "11_bot.py")


def _config(strategy="spy_harness", **overrides):
    base = {
        "strategy": strategy, "enabled": True, "killed": False,
        "target_slots": 1, "max_position_pct": 1.0, "max_orders_per_run": 5,
        "key_env_prefix": "ALPACA_GOLDEN_CROSS", "starting_equity": 10_000.0,
        "updated_at": datetime(2026, 9, 1, tzinfo=timezone.utc),
    }
    base.update(overrides)
    return base


def _curve(n=30, start_equity=10_000.0, drift=1.001):
    out, equity, bench = [], start_equity, start_equity
    for i in range(n):
        out.append({
            "date": date(2026, 8, 1) + timedelta(days=i),
            "equity": equity, "cash": 25.0, "positions_count": 1,
            "benchmark_equity": bench,
        })
        equity *= drift
        bench *= 1.0005
    return out


def _decision(**overrides):
    base = {
        "run_id": "gha-123.1", "strategy": "spy_harness", "ticker": "SPY",
        "decided_at": datetime(2026, 9, 1, 3, 15, tzinfo=timezone.utc),
        "action": journal.BUY, "reason": "Harness holds SPY at full weight.",
        "status": journal.SUBMITTED, "blocked_by": None,
        "qty": None, "notional": 10_000.0, "inputs": None,
    }
    base.update(overrides)
    return base


def _account_view(available=True, **overrides):
    base = {
        "available": available, "error": None if available else "Missing credentials.",
        "equity": 10_400.0, "cash": 25.0, "status": "ACTIVE",
        "positions": [{
            "ticker": "SPY", "qty": 25.4, "avg_entry_price": 393.7,
            "current_price": 409.4, "market_value": 10_398.0,
            "unrealized_pl": 398.0, "unrealized_plpc": 0.0398,
            "change_today_pct": 0.0072,
        }] if available else [],
    }
    base.update(overrides)
    return base


def _fills():
    """What journal.fills returns — oldest first, only rows that moved something.

    `qty` is None because that is what a real buy looks like: the executor sizes
    buys as NOTIONAL orders and lets the broker work out the shares. A fixture
    that put a share count here would be testing a row the bot never writes.
    """
    return [{"ticker": "SPY", "decided_at": datetime(2026, 8, 18, 21, 45),
             "action": journal.BUY, "qty": None, "notional": 9_999.98,
             "reason": "Harness holds SPY at full weight.", "status": journal.SUBMITTED}]


def _leaderboard(n=60):
    return {"rows": [{"ticker": f"T{i:02d}", "name": f"Name {i}", "rank": i,
                      "score": round(90 - i * 0.4, 1)} for i in range(1, n + 1)]}


def _mentions():
    return [{"ticker": "NVTS", "mentions": 3, "company_name": "Navitas",
             "stances": {"bullish": 3, "bearish": 0, "neutral": 0, "unknown": 0},
             "last_seen": datetime(2026, 8, 26),
             "videos": [{"title": "Stocks to buy", "url": "https://x/1",
                         "published_at": datetime(2026, 8, 26), "stance": "bullish"}]}]


def _spread(days=30):
    return {"as_of": date(2026, 8, 2), "days": days, "top_return": 0.04,
            "bottom_return": 0.01, "spread": 0.03, "top_priced": 50,
            "bottom_priced": 50, "missing": 0, "universe": 503}


def _sma(n=260):
    return [{"date": date(2026, 1, 1) + timedelta(days=i), "close": 600.0 + i,
             "fast": 610.0 + i, "slow": 590.0 + i} for i in range(n)]


_UNSET = object()      # so `spread=None` can mean "no snapshot yet", not "default"


def _run(configs=None, curve=None, decisions=None, view=None, env=None,
         leaderboard=_UNSET, mentions=_UNSET, spread=_UNSET, sma=_UNSET,
         fills=_UNSET, names=_UNSET, rebuilt=_UNSET, clock=_UNSET, liquidity=_UNSET,
         why=_UNSET):
    """Render the page with every external read stubbed.

    The panel readers are stubbed here too. Without them the strategy panels
    reach the real leaderboard and price cache, which makes the suite depend on
    a warm database and quietly turns these into integration tests. The same
    applies to the holdings readers added with the redesign — `bot_fills`,
    `bot_position_names` and `bot_reconstructed_book` all hit the DB — and to
    `bot_why_held`, which runs each strategy's own `prepare`.
    """
    configs = [_config()] if configs is None else configs
    curve = _curve() if curve is None else curve
    decisions = [_decision()] if decisions is None else decisions
    view = _account_view() if view is None else view

    with patch("app._cache.bot_configs", return_value=configs), \
         patch("app._cache.bot_equity_curve", return_value=curve), \
         patch("app._cache.bot_decisions", return_value=decisions), \
         patch("app._cache.bot_account_view", return_value=view), \
         patch("app._cache.bot_fills",
               return_value=_fills() if fills is _UNSET else fills), \
         patch("app._cache.bot_position_names",
               return_value={"SPY": "SPDR S&P 500 ETF Trust"} if names is _UNSET else names), \
         patch("app._cache.bot_reconstructed_book",
               return_value=[] if rebuilt is _UNSET else rebuilt), \
         patch("app._cache.bot_leaderboard",
               return_value=_leaderboard() if leaderboard is _UNSET else leaderboard), \
         patch("app._cache.bot_creator_mentions",
               return_value=_mentions() if mentions is _UNSET else mentions),          patch("app._cache.bot_creator_clock_inputs",
               return_value=({}, {}) if clock is _UNSET else clock), \
         patch("app._cache.bot_decile_spread",
               return_value=_spread() if spread is _UNSET else spread), \
         patch("app._cache.bot_sma_frame",
               return_value=_sma() if sma is _UNSET else sma), \
         patch("app._cache.bot_liquidity_frames",
               side_effect=_liquid_frames if liquidity is _UNSET else liquidity),          patch("app._cache.bot_why_held",
               return_value={} if why is _UNSET else why), \
         patch.dict("os.environ", env or {}, clear=False):
        at = AppTest.from_file(PAGE_PATH)
        at.run(timeout=60)
    return at


def _body(at) -> str:
    return " ".join(m.value for m in at.markdown)


def _strip(at) -> dict[str, str]:
    """{label: value} from the quick-numbers strip.

    The six figures used to be st.metric widgets and are now HTML, so the
    assertions read the rendered page rather than a widget list. That is the
    right level anyway: the page's job is what it puts on screen, not which
    Streamlit primitive it reached for.
    """
    pairs = re.findall(r'<span class="k">(.*?)</span><span class="v ?[^"]*">(.*?)</span>',
                       _body(at))
    return {k: re.sub(r"<[^>]+>", "", v).strip() for k, v in pairs}


# --------------------------------------------------------------------------
# Rendering
# --------------------------------------------------------------------------

def test_page_renders_the_comparison_and_a_strategy_tab():
    at = _run()
    assert not at.exception

    body = _body(at)
    assert "How they compare" in body
    assert "SPY buy &amp; hold" in body or "SPY buy & hold" in body
    assert "SPY harness" in body                       # the strategy's label

    assert {"Equity", "Return", "vs SPY", "Sharpe", "Max drawdown",
            "Days live"} <= set(_strip(at))


# --------------------------------------------------------------------------
# What the SPY line is, said under the chart (the owner, 3 Dec 2026). The research
# audit found the line starts a day after the money arrived and leaves out
# dividends. The line itself is fixed in Phase 5; until then the page says so.
# --------------------------------------------------------------------------

SPY_LINE_NOTE = ("This SPY line is price-only and starts at the 1 Sep close. On a total-return basis from the "
                 "31 Aug close, SPY returned -3.41% over the same period, against -2.98% shown.")


def test_the_chart_says_what_its_spy_line_leaves_out():
    at = _run()
    captions = " ".join(c.value for c in at.caption)
    assert SPY_LINE_NOTE in captions
    assert "to 1 Dec 2026" in captions                         # the two figures are fixed; say when


def test_the_note_is_not_shown_when_no_spy_line_is_drawn():
    curve = [{**point, "benchmark_equity": None} for point in _curve()]
    at = _run(curve=curve)
    assert not at.exception
    assert SPY_LINE_NOTE not in " ".join(c.value for c in at.caption)


def test_the_trade_count_comes_from_the_full_history_not_the_journal_window():
    """The journal read is capped at JOURNAL_LIMIT rows; top_decile_long already
    has more than that. One trade inside the window, seven in the history: the
    table must count seven."""
    from engine.bot import performance

    history = [dict(_fills()[0], decided_at=datetime(2026, 8, 18 + i, 21, 45)) for i in range(7)]
    with patch("engine.bot.performance.summarise", wraps=performance.summarise) as summarise:
        at = _run(decisions=[_decision()], fills=history)
    assert not at.exception
    trades = [c.kwargs.get("trades") for c in summarise.call_args_list if "trades" in c.kwargs]
    assert trades == [7]


def test_the_journal_filter_offers_cancelled_orders():
    at = _run()
    picker = next(m for m in at.multiselect if m.label == "Result")
    assert journal.CANCELLED in picker.options


def test_empty_config_table_explains_how_to_seed_rather_than_erroring():
    at = _run(configs=[])
    assert not at.exception
    assert "seed_bot_config" in _body(at)


def test_sharpe_is_blank_on_a_short_run_but_return_still_shows():
    at = _run(curve=_curve(n=5))
    assert not at.exception
    strip = _strip(at)
    assert strip["Sharpe"] == "—"                      # withheld, not invented
    assert strip["Return"].startswith("+")             # descriptive, still reported


def test_banner_quantifies_the_error_bar_instead_of_just_warning():
    at = _run(curve=_curve(n=34))
    body = _body(at)
    # The day is a calendar day (the owner, 3 Nov 2026); the error bar still rests on
    # the sessions, and the banner says how many.
    assert re.search(r"Day \d+</b> \(34 trading sessions\)", body)
    assert "±" in body and "trading days" in body


def test_the_comparison_table_never_shows_a_naked_sharpe():
    """A bare "5.04" in a table reads as a fact; "5.04 ±2.9" reads as an
    estimate. The error bar travels with the number, not just in the banner."""
    at = _run(curve=_curve(n=34))
    body = _body(at)
    assert "±2." in body                               # the SE, in the Sharpe cell


def test_a_sharpe_smaller_than_its_own_error_bar_is_rendered_faint():
    """The number itself goes dim when its error bar exceeds it — the app's idiom
    of showing uncertainty as faintness rather than as a footnote."""
    # Alternating +0.5% / −0.6% has real variance (a constant drift would have
    # none, and no Sharpe at all) and a slightly negative mean: Sharpe ≈ −1.4
    # against a standard error of ≈ 2.8 at this length.
    from engine.bot import performance

    equity, equities = 10_000.0, []
    for i in range(35):
        equities.append(equity)
        equity *= 1.005 if i % 2 == 0 else 0.994

    curve = _curve(n=35)
    for row, value in zip(curve, equities):
        row["equity"] = value

    sharpe = performance.annualised_sharpe(equities)
    assert sharpe is not None and abs(sharpe) < performance.sharpe_stderr(len(equities) - 1, sharpe)

    body = _body(_run(curve=curve))
    assert f'<span class="dim">{sharpe:.2f}</span>' in body


def test_short_history_gets_the_not_enough_data_banner():
    at = _run(curve=_curve(n=1))
    assert not at.exception
    assert "Not enough history to compare yet" in _body(at)


@pytest.mark.parametrize("days", [1, 2, 3, 4, 5])
def test_the_banner_survives_every_length_of_short_history(days):
    """The bug this covers had a one-day window. `sharpe_stderr` needs two
    returns and N snapshots give N-1 of them, so on the single day the bot had
    exactly two snapshots the banner formatted a None and took the whole page
    down. Day 1 was fine and day 3 would have been — which is why it survived
    every run until the morning it didn't.

    Swept rather than pinned at 2: an off-by-one is not usually alone, and the
    interesting lengths here are all cheap to render.
    """
    at = _run(curve=_curve(n=days))
    assert not at.exception, at.exception
    body = _body(at)
    # Whichever branch it takes, it has to say something about the sample size.
    assert ("Not enough history to compare yet" in body) or (f"({days} trading sessions)" in body)


def test_the_error_bar_appears_as_soon_as_it_can_be_estimated():
    """Three snapshots is two returns, which is the first point sharpe_stderr
    answers — so that is the first day the real banner should appear rather
    than the placeholder."""
    body = _body(_run(curve=_curve(n=3)))
    assert "(3 trading sessions)" in body
    assert "±" in body and "trading days" in body


def test_decision_journal_shows_blocked_rows_with_the_rail_that_refused():
    at = _run(decisions=[
        _decision(status=journal.BLOCKED, blocked_by=risk.DUPLICATE,
                  reason="Already submitted today as spy_harness-2026-09-01-SPY-buy."),
    ])
    body = _body(at)
    assert "duplicate" in body
    assert "Already submitted today" in body


def test_why_its_held_leads_with_the_strategys_current_reason():
    at = _run(why={"SPY": "Golden cross: 50-day $600.00 is above the 200-day $580.00."})
    body = _body(at)
    assert "Why it&#x27;s held" in body or "Why it's held" in body
    assert "Golden cross: 50-day $600.00 is above the 200-day $580.00." in body


def test_the_buy_reason_comes_from_the_trade_history_not_the_decision_window():
    """The page loads only the newest few hundred decisions. A name bought on
    day one outlives that window — top_decile_long writes up to 110 orders a
    rebalance — so its buy reason is read from the full fills, and still shows
    when no recent decision mentions the ticker at all."""
    at = _run(decisions=[_decision(ticker=None, action=journal.HOLD,
                                   reason="Book already matches the target.")])
    body = _body(at)
    assert "Bought 18 Aug: Harness holds SPY at full weight." in body


def test_a_newer_journal_row_no_longer_poses_as_why_its_held():
    """The old column showed the newest row naming the ticker, so a refused
    top-up ("Not enough cash") or a blocked duplicate stood in for the reason
    the position is held."""
    at = _run(decisions=[_decision(status=journal.BLOCKED, blocked_by=risk.INSUFFICIENT_CASH,
                                   reason="Not enough cash: $324.79 wanted.")],
              why={"SPY": "Held for the test."})
    cell = re.search(r'<td class="dim" style="max-width:230px;font-size:12px">(.*?)</td>',
                     _body(at)).group(1)
    assert "Held for the test." in cell
    assert "Not enough cash" not in cell


def test_a_long_buy_reason_is_shortened_with_the_full_text_as_a_tooltip():
    reason = "Creator conviction: 3 bullish mentions in 30 days. " + "Liquid enough. " * 20
    fills = [{**_fills()[0], "reason": reason}]
    body = _body(_run(fills=fills))
    assert "…" in body
    assert f'title="{reason}"' in body


def _open_order(ticker, side, notional=None, qty=None):
    return {"ticker": ticker, "side": side, "notional": notional, "qty": qty,
            "status": "new", "submitted_at": datetime(2026, 10, 28, 8, 1, tzinfo=timezone.utc)}


def test_live_orders_waiting_for_the_open_are_listed_under_the_holdings():
    """With keys the book is the broker's position list, which an after-close
    order is not on until the next open. 28 Oct 2026: eight creator orders
    queued and the page showed four untouched holdings and nothing else."""
    view = _account_view(open_orders=[_open_order("SPY", "sell", notional=1163.15),
                                      _open_order("AMZN", "buy", notional=1125.0),
                                      _open_order("FSLR", "sell", qty=2.41458)])
    body = _body(_run(view=view))
    assert "3 orders waiting to fill" in body
    assert "Orders waiting to fill" in body
    assert "AMZN" in body and "$1,125.00" in body and "$1,163.15" in body
    assert "2.4146 shares" in body
    assert "next open" in body


def test_live_orders_show_even_when_the_account_holds_nothing():
    view = _account_view(positions=[], open_orders=[_open_order("AMZN", "buy", notional=1125.0)])
    body = _body(_run(view=view))
    assert "AMZN" in body and "$1,125.00" in body
    assert "all cash" not in body


def test_a_failed_order_read_is_said_not_silently_dropped():
    """Otherwise the page looks exactly like 'no orders', the confusion the
    order list was added to end."""
    body = _body(_run(view=_account_view(open_orders=[],
                                         orders_error="Alpaca order read failed: timeout")))
    assert "Alpaca order read failed: timeout" in body


def test_a_partly_filled_order_says_so():
    order = {**_open_order("AMZN", "buy", notional=1125.0), "status": "partially_filled"}
    body = _body(_run(view=_account_view(open_orders=[order])))
    assert "part filled" in body


def test_no_open_orders_adds_nothing():
    body = _body(_run(view=_account_view(open_orders=[])))
    assert "waiting to fill" not in body


def test_missing_alpaca_keys_costs_one_panel_not_the_page():
    """With no keys AND nothing journalled to rebuild from, the panel says so
    and the rest of the page is untouched."""
    at = _run(view=_account_view(available=False), fills=[], rebuilt=[])
    assert not at.exception
    body = _body(at)
    assert "has not bought anything yet" in body
    assert "Missing credentials." in body
    # Everything DB-backed is still there.
    assert "How they compare" in body
    assert set(_strip(at)) >= {"Equity", "Return"}


def test_without_keys_the_book_is_rebuilt_from_the_journal():
    """The deployed Space holds no bot key pairs, so this is its normal state —
    and it used to mean an empty panel. The bot writes a quantity on every order
    it places, so the holdings come back from the journal instead."""
    at = _run(
        view=_account_view(available=False),
        rebuilt=[{"ticker": "SPY", "qty": 25.4, "avg_entry_price": 393.7,
                  "current_price": 409.4, "market_value": 10_398.0,
                  "unrealized_pl": 398.0, "unrealized_plpc": 0.0398,
                  "change_today_pct": None, "priced_at": date(2026, 9, 1)}],
    )
    assert not at.exception
    body = _body(at)

    assert "SPDR S&amp;P 500 ETF Trust" in body or "SPDR S&P 500 ETF Trust" in body
    assert "10,398.00" in body
    assert "rebuilt from the journal" in body
    # And it must never pass itself off as the broker's own numbers.
    assert "Reconstructed, not live." in body
    assert "priced 01 Sep" in body


def test_a_reconstructed_book_never_claims_an_intraday_move():
    """A close cannot answer "how is it doing today", so the column drops out
    rather than rendering a column of dashes that looks like flat performance."""
    at = _run(
        view=_account_view(available=False),
        rebuilt=[{"ticker": "SPY", "qty": 25.4, "avg_entry_price": 393.7,
                  "current_price": 409.4, "market_value": 10_398.0,
                  "unrealized_pl": 398.0, "unrealized_plpc": 0.0398,
                  "change_today_pct": None, "priced_at": date(2026, 9, 1)}],
    )
    assert not re.search(r'<th class="num">(Today|Last session)</th>', _body(at))


def test_holdings_carry_the_company_name_and_todays_move():
    at = _run()
    body = _body(at)
    assert "SPDR S&amp;P 500 ETF Trust" in body or "SPDR S&P 500 ETF Trust" in body
    assert re.search(r'<th class="num">(Today|Last session)</th>', body)   # by market hours
    assert "+0.7%" in body                             # change_today_pct, 0.0072


def test_holdings_show_the_score_that_holds_them_where_there_is_a_ranking():
    """The column that says whether a holding is still earning its slot. It only
    appears when the strategy trades a ranked universe — golden cross and
    creator conviction have no leaderboard behind them and get no column."""
    ranked = _run(leaderboard={"rows": [{"ticker": "SPY", "name": "SPDR S&P 500 ETF Trust",
                                         "rank": 3, "score": 81.2}]})
    assert "81.2" in _body(ranked)
    assert "rank 3" in _body(ranked)

    unranked = _run(leaderboard={"rows": []})
    assert "<th class=\"num\">Score</th>" not in _body(unranked)


def test_holdings_show_how_long_each_name_has_been_held():
    at = _run()
    # Bought 18 Aug in _fills(); the page dates from "now", so just assert the
    # column exists and carries a day count rather than pinning today's date.
    body = _body(at)
    assert "<th class=\"num\">Held</th>" in body
    assert re.search(r'<td class="num dim">\d+d</td>', body)


def test_the_decision_journal_is_collapsed_but_still_says_what_happened():
    """It must not cost information to fold: the label carries the last run."""
    at = _run()
    labels = [e.label for e in at.expander]
    assert any(label.startswith("Decision journal") for label in labels)
    assert any("Recent decisions —" in label and "1 buy" in label for label in labels)


# --------------------------------------------------------------------------
# Safety properties
# --------------------------------------------------------------------------

@pytest.mark.parametrize("env,expected", [
    ({risk.TRADING_ENABLED_VAR: "true"}, "armed"),
    ({risk.TRADING_ENABLED_VAR: "false"}, "global stop"),
])
def test_switch_state_is_reported_from_the_environment(env, expected):
    at = _run(env=env)
    assert expected in _body(at)


def test_an_unset_switch_is_never_reported_as_off():
    """The variable lives in GitHub Actions, so the app usually can't see it.
    Saying "global stop" there would be a confident wrong answer about whether
    the bot is armed — the user would believe it was halted when it wasn't."""
    with patch.dict("os.environ", {}, clear=False):
        import os
        os.environ.pop(risk.TRADING_ENABLED_VAR, None)
        at = _run()

    body = _body(at)
    assert "set in Actions" in body
    assert "global stop" not in body
    assert "armed" not in body


def test_stop_is_one_click():
    with patch("engine.bot.journal.set_killed") as killed, \
         patch("app._cache.bot_configs", return_value=[_config()]), \
         patch("app._cache.bot_equity_curve", return_value=_curve()), \
         patch("app._cache.bot_decisions", return_value=[_decision()]), \
         patch("app._cache.bot_account_view", return_value=_account_view()), \
         patch("app._cache.clear"):
        at = AppTest.from_file(PAGE_PATH)
        at.run(timeout=60)
        at.button(key="bot_stop_spy_harness").click().run(timeout=60)

    killed.assert_called_once_with("spy_harness", True)


def test_resuming_needs_a_deliberate_confirmation_first():
    """Stopping is one click; resuming ARMS an autonomous trader and takes two.
    The accidental outcome must always be the safe one."""
    stopped = _config(killed=True)

    with patch("engine.bot.journal.set_killed") as killed, \
         patch("app._cache.bot_configs", return_value=[stopped]), \
         patch("app._cache.bot_equity_curve", return_value=_curve()), \
         patch("app._cache.bot_decisions", return_value=[_decision()]), \
         patch("app._cache.bot_account_view", return_value=_account_view()), \
         patch("app._cache.clear"):
        at = AppTest.from_file(PAGE_PATH)
        at.run(timeout=60)

        assert at.button(key="bot_resume_spy_harness").disabled      # gated
        at.checkbox(key="bot_confirm_spy_harness").check().run(timeout=60)
        assert not at.button(key="bot_resume_spy_harness").disabled
        at.button(key="bot_resume_spy_harness").click().run(timeout=60)

    killed.assert_called_once_with("spy_harness", False)


def test_a_stopped_strategy_says_positions_are_left_alone():
    at = _run(configs=[_config(killed=True)])
    warnings = " ".join(w.value for w in at.warning)
    assert "is stopped" in warnings
    assert "doesn't liquidate" in warnings


# --------------------------------------------------------------------------
# Tabs. The old strip used the full labels in ranked order, which pushed the
# last strategies off the row behind a scroll chevron and moved a tab whenever
# a curve crossed overnight.
# --------------------------------------------------------------------------

def _all_six():
    return [_config(s, key_env_prefix="ALPACA_X", target_slots=n)
            for s, n in (("top_decile_long", 50), ("creator_conviction", 4),
                         ("golden_cross", 1), ("composite_rebalance", 15),
                         ("score_threshold", 20), ("spy_harness", 1))]


def test_tabs_use_short_labels_not_the_full_ones():
    at = _run(configs=_all_six())
    labels = list(at.tabs[0].label for _ in [0]) if False else [t.label for t in at.tabs]
    assert "Composite 15" in labels
    assert "Composite rebalance (top 15 by rank)" not in labels
    assert max(len(l) for l in labels) <= 14


def test_tab_order_is_the_build_order_not_the_leaderboard():
    """A tab that moves because a curve crossed overnight makes the page harder
    to use every day. The comparison table above is the ranked view."""
    at = _run(configs=_all_six())
    labels = [t.label for t in at.tabs]
    assert labels == ["Golden cross", "Composite 15", "Strong Buy",
                      "Creator", "Top decile", "SPY harness"]


def test_the_full_label_still_appears_inside_the_tab():
    """Shortening the tab must not lose which strategy you are looking at."""
    at = _run(configs=[_config("composite_rebalance", target_slots=15)])
    assert any("Composite rebalance" in str(m.value) for m in at.markdown)


# --------------------------------------------------------------------------
# The per-strategy panels
# --------------------------------------------------------------------------

def _page_text(at) -> str:
    return " ".join(str(m.value) for m in at.markdown) + " ".join(
        str(c.value) for c in at.caption)


def test_the_decile_panel_reports_the_spread():
    at = _run(configs=[_config("top_decile_long", target_slots=50)])
    text = _page_text(at)
    assert "Top-minus-bottom decile spread" in text
    assert "+3.00%" in text and "never traded" in text


def test_the_decile_panel_refuses_a_verdict_before_prices_have_moved():
    """On the day of a rebalance every number is +0.00% by construction, and
    reading that as 'the ranking failed' would be nonsense dressed as a finding."""
    at = _run(configs=[_config("top_decile_long", target_slots=50)],
              spread={**_spread(days=1), "top_return": 0.0,
                      "bottom_return": 0.0, "spread": 0.0})
    text = _page_text(at)
    assert "far too early to read" in text
    assert "did not separate" not in text


@pytest.mark.parametrize("gap, says", [(0.03, "the top decile is ahead, but"), (-0.02, "the top decile is not ahead, but")])
def test_the_decile_panel_says_who_is_ahead_and_that_it_settles_nothing(gap, says):
    """A few weeks of two portfolios can't judge the ranking, whichever way they went."""
    at = _run(configs=[_config("top_decile_long", target_slots=50)], spread={**_spread(), "spread": gap})
    text = _page_text(at)
    assert says in text and "a window this short cannot say whether the ranking works" in text
    assert "separate" not in text.partition("On this reading")[2].partition("counted")[0]


def test_the_composite_panel_says_the_score_it_trades_is_not_shown():
    at = _run(configs=[_config("composite_rebalance", target_slots=15)])
    text = _page_text(at)
    assert "Rebalanced monthly. The score has been tested, and it is not shown to predict returns." in text
    assert "skill" not in text


def test_the_golden_cross_marks_are_crossings_not_trades():
    """The chart reaches back before the bot started, and the bot has placed no
    order of its own, so a mark is not an entry or an exit."""
    at = _run(configs=[_config("golden_cross")])
    text = _page_text(at)
    assert "green crossed above, red crossed below" in text and "green entered" not in text


def test_the_golden_cross_caption_shows_both_averages_as_plain_text():
    """Two bare dollar signs in one caption are read as maths: the first amount lost
    its sign and came out as code."""
    at = _run(configs=[_config("golden_cross")])
    caption = next(c.value for c in at.caption if "Invested while it is above" in c.value)
    assert r"\$869.00 vs \$849.00" in caption
    assert not re.search(r"(?<!\\)\$", caption)


def test_the_curves_compare_rules_not_a_signal():
    at = _run(configs=[_config("composite_rebalance", target_slots=15)])
    text = _page_text(at)
    assert "these curves are meant to compare the *rules*, not different sizing schemes" in text


def test_the_decile_panel_says_which_close_both_baskets_are_priced_to():
    at = _run(configs=[_config("top_decile_long", target_slots=50)],
              spread={**_spread(), "priced_to": date(2026, 10, 23)})
    assert "priced to the close of <b>23 Oct</b>" in _page_text(at)


def test_the_decile_panel_says_so_before_the_first_snapshot():
    at = _run(configs=[_config("top_decile_long", target_slots=50)], spread=None)
    assert "until the first rebalance" in _page_text(at)


def test_the_creator_panel_shows_the_window_and_links_the_videos():
    at = _run(configs=[_config("creator_conviction", target_slots=8)])
    text = _page_text(at)
    assert "Holdings and the queue" in text
    assert "https://x/1" in text and "NVTS" in text


def _creator_mention(ticker, days_ago, bullish=3):
    when = datetime.now() - timedelta(days=days_ago)
    return {"ticker": ticker, "mentions": bullish, "company_name": ticker,
            "stances": {"bullish": bullish, "bearish": 0, "neutral": 0, "unknown": 0},
            "last_seen": when,
            "videos": [{"title": "v", "url": f"https://x/{ticker}", "published_at": when,
                        "stance": "bullish"}] * bullish}


def _frame(close, volume, sessions=60):
    import pandas as pd
    days = pd.bdate_range(end=datetime.now().date(), periods=sessions).date
    return pd.DataFrame({"open": close, "high": close, "low": close, "close": close,
                         "volume": volume}, index=pd.Index(days, name="date"))


def _liquid_frames(tickers):
    """Every name trades $100M a day at $100, so it clears the liquidity screen."""
    return {t: _frame(100.0, 1_000_000) for t in tickers}


def _held(ticker):
    return {"ticker": ticker, "qty": 10.0, "avg_entry_price": 100.0,
            "current_price": 110.0, "market_value": 1_100.0, "unrealized_pl": 100.0,
            "unrealized_plpc": 0.1, "change_today_pct": 0.0}


def test_the_creator_panel_shows_each_holdings_clock_and_the_queue():
    """Days left is the clock the strategy acts on, and a qualifier that isn't
    held says where it stands in line."""
    mentions = [_creator_mention("NVTS", 3), _creator_mention("AMZN", 1)]
    view = _account_view(positions=[_held("NVTS")])
    clock = ({"NVTS": _utc_now() - timedelta(days=5)}, {})
    at = _run(configs=[_config("creator_conviction", target_slots=8)],
              mentions=mentions, view=view, clock=clock)
    text = _page_text(at)
    assert "1 held · 1 queued" in text
    assert "queued 1" in text
    assert '<td class="num">25</td>' in text           # 30 from the buy, 5 days ago


def test_with_live_keys_an_unfilled_buy_counts_as_held_not_queued():
    """The keyless Space read 'held' from the journal, which counts a submitted
    buy as held. With the keys in, the broker's position list doesn't have it
    until the open, so the creator panel put the bot's own new buys back in
    the queue for the whole NZ evening."""
    mentions = [_creator_mention("NVTS", 3), _creator_mention("AMZN", 3)]
    view = _account_view(positions=[_held("NVTS")],
                         open_orders=[_open_order("AMZN", "buy", notional=1125.0)])
    clock = ({"NVTS": _utc_now() - timedelta(days=5), "AMZN": _utc_now()}, {})
    at = _run(configs=[_config("creator_conviction", target_slots=8)],
              mentions=mentions, view=view, clock=clock)
    assert "2 held · 0 queued" in _page_text(at)


def test_with_live_keys_an_exit_waiting_to_fill_is_no_longer_held_but_a_trim_is():
    """Mirrors book_from_fills: a share-count sell is an exit, a dollar sell a trim."""
    from app import _bot_panels

    view = _account_view(
        positions=[_held("NVTS"), _held("AMCR"), _held("AMD")],
        open_orders=[_open_order("AMCR", "sell", qty=10.0),
                     _open_order("AMD", "sell", notional=500.0)])
    assert _bot_panels._held("creator_conviction", view) == {"NVTS", "AMD"}


def _utc_now():
    """Naive UTC, the journal's convention — and the day the clocks count in."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def test_the_creator_panels_days_left_counts_in_utc_not_the_local_date():
    """The bot and the 'Why it's held' column count the clock in UTC days. On a
    machine whose own date is a day ahead (NZ before 1pm), the panel used the
    local date and showed one day fewer than the column beside it."""
    import app._bot_panels as panels

    class _Utc(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime(2026, 10, 28, 1, 0, tzinfo=timezone.utc)

    class _LocalAhead(date):
        @classmethod
        def today(cls):
            return date(2026, 10, 29)

    mentions = [_creator_mention("NVTS", 3)]
    clock = ({"NVTS": datetime(2026, 10, 23, 22, 0)}, {})     # until 22 Nov
    with patch.object(panels, "datetime", _Utc), patch.object(panels, "date", _LocalAhead):
        at = _run(configs=[_config("creator_conviction", target_slots=8)], mentions=mentions,
                  view=_account_view(positions=[_held("NVTS")]), clock=clock)
    text = _page_text(at)
    assert '<td class="num">25</td>' in text           # 22 Nov less 28 Oct, the UTC day


def test_the_creator_panel_finds_the_holdings_without_broker_keys():
    """The deployed Space holds no bot keys. Reading 'held' from the broker
    alone would show nothing held and no clock at all there."""
    mentions = [_creator_mention("NVTS", 3)]
    fills = [{"ticker": "NVTS", "decided_at": _utc_now() - timedelta(days=5),
              "action": journal.BUY, "qty": None, "notional": 1_250.0,
              "reason": "entry", "status": journal.SUBMITTED}]
    clock = ({"NVTS": _utc_now() - timedelta(days=5)}, {})
    at = _run(configs=[_config("creator_conviction", target_slots=8)],
              mentions=mentions, view=_account_view(available=False),
              fills=fills, clock=clock)
    text = _page_text(at)
    assert "1 held · 0 queued" in text


def test_the_creator_panel_reports_a_stalled_scan_rather_than_going_blank():
    at = _run(configs=[_config("creator_conviction", target_slots=4)], mentions=[])
    assert "refuses to run" in _page_text(at)


def test_the_composite_panel_shows_the_ranking_and_the_buffer():
    at = _run(configs=[_config("composite_rebalance", target_slots=15)])
    text = _page_text(at)
    assert "buffer to rank 30" in text and "T01" in text


def test_the_threshold_panel_shows_who_is_queued_above_the_entry():
    at = _run(configs=[_config("score_threshold", target_slots=20)])
    assert "waiting for a slot" in _page_text(at)


def _keyless_fills(*tickers):
    """Journal buys for a keyless environment (the deployed Space): the panels
    must read what is held from these, since there is no broker list."""
    return [{"ticker": t, "decided_at": datetime(2026, 9, 1, 21, 45), "action": journal.BUY,
             "qty": None, "notional": 500.0, "filled_qty": 5.0, "filled_avg_price": 100.0,
             "reason": "Score crossed the entry.", "status": journal.FILLED} for t in tickers]


def test_the_threshold_panel_sees_holdings_without_broker_keys():
    """On the Space the broker list is empty. Reading only it, the panel said all
    20 slots were free and queued names the bot already held."""
    at = _run(configs=[_config("score_threshold", target_slots=20)],
              view=_account_view(available=False), fills=_keyless_fills("T01", "T02"))
    text = _page_text(at)
    assert "<b>18</b> of 20 slots free" in _body(at)
    waiting = text.split("waiting for a slot", 1)[1].split("names clear", 1)[0]
    assert "T01" not in waiting and "T03" in waiting


def test_the_threshold_panel_shows_the_hold_band_without_broker_keys():
    rows = _leaderboard()["rows"] + [{"ticker": "MID", "name": "Mid", "rank": 99, "score": 72.0}]
    at = _run(configs=[_config("score_threshold", target_slots=20)],
              view=_account_view(available=False), fills=_keyless_fills("MID"),
              leaderboard={"rows": rows})
    assert "In the hold band" in _page_text(at)


def test_the_composite_panel_marks_holdings_without_broker_keys():
    at = _run(configs=[_config("composite_rebalance", target_slots=15)],
              view=_account_view(available=False), fills=_keyless_fills("T01"))
    assert "held" in _body(at).split("T01", 1)[1][:120]


def test_a_panel_that_cannot_load_its_data_does_not_break_the_tab():
    """These are illustrations. The numbers above them come from the database
    and must survive a cold cache or a stale ranking."""
    at = _run(configs=[_config("composite_rebalance", target_slots=15)],
              leaderboard={"rows": [], "error": "leaderboard is 40 days old"})
    assert not at.exception
    assert "leaderboard is 40 days old" in _page_text(at)


def test_a_panel_raising_never_takes_the_page_down():
    def boom(cfg, view):
        raise RuntimeError("boom")

    from app import _bot_panels
    with patch.dict(_bot_panels._PANELS, {"top_decile_long": boom}):
        at = _run(configs=[_config("top_decile_long", target_slots=50)])
    assert not at.exception
    assert "could not be drawn" in _page_text(at)


def test_the_sizing_note_does_not_hardcode_a_strategy_count():
    at = _run(configs=_all_six())
    text = _page_text(at)
    assert "these five curves" not in text


# --------------------------------------------------------------------------
# Slots and cash are present-tense questions
# --------------------------------------------------------------------------

def test_the_table_reports_slots_from_the_broker_not_the_last_snapshot():
    """The snapshot is written the moment a run finishes submitting, before
    its orders fill — it showed 9 of 15 while the account held all 15."""
    view = _account_view(positions=[
        {"ticker": f"T{i}", "qty": 1.0, "avg_entry_price": 10.0, "current_price": 11.0,
         "market_value": 660.0, "unrealized_pl": 1.0, "unrealized_plpc": 0.01}
        for i in range(15)
    ], cash=0.0, equity=10_000.0)
    curve = _curve()
    for point in curve:                      # snapshot disagrees: 1 position, lots of cash
        point["positions_count"] = 1
        point["cash"] = 9_000.0
    at = _run(configs=[_config("composite_rebalance", target_slots=15)],
              curve=curve, view=view)
    body = _body(at)
    assert "15 / 15" in body
    assert "1 / 15" not in body


def test_the_cash_percentage_uses_the_same_source_as_the_slot_count():
    """Live cash over snapshot equity would be two numbers measured hours
    apart, and the percentage would be true of neither."""
    view = _account_view(positions=[], cash=10_000.0, equity=10_000.0)
    curve = _curve()
    for point in curve:
        point["cash"] = 0.0                  # snapshot says fully invested
    at = _run(configs=[_config("composite_rebalance", target_slots=15)],
              curve=curve, view=view)
    assert "100%" in _body(at)               # live: all cash


def test_it_falls_back_to_the_snapshot_when_the_broker_is_unreachable():
    """The deployed Space holds no bot keys, so the table must still fill in."""
    curve = _curve()
    for point in curve:
        point["positions_count"] = 12
    at = _run(configs=[_config("composite_rebalance", target_slots=15)],
              curve=curve, view=_account_view(available=False))
    assert not at.exception
    assert "12 / 15" in _body(at)


# --------------------------------------------------------------------------
# The slots strip and the holdings table must agree
#
# They read different sources on the no-keys path: the strip takes the last
# snapshot's positions_count, the table replays the journal. The journal never
# marks a SUBMITTED row FILLED, so an order placed in the latest run counted as
# a holding immediately — and the bot submits after the close, where those
# orders sit until the next open. Real case, 2026-09-07: score_threshold
# ordered ADI, FSLR and HPE, and the tab showed a 10-row holdings table above
# "Filled 7 / 20", for an account Alpaca said held seven.
# --------------------------------------------------------------------------

def _rebuilt(ticker, **over):
    row = {"ticker": ticker, "qty": 1.0, "avg_entry_price": 100.0,
           "current_price": 110.0, "market_value": 110.0, "unrealized_pl": 10.0,
           "unrealized_plpc": 0.1, "change_today_pct": None,
           "priced_at": date(2026, 8, 30)}
    row.update(over)
    return row


def _fills_at(*pairs):
    return [{"ticker": t, "decided_at": datetime(d.year, d.month, d.day, 21, 45),
             "action": journal.BUY, "qty": None, "notional": 500.0,
             "reason": "Score is above the threshold.", "status": journal.SUBMITTED}
            for t, d in pairs]


def test_an_order_from_the_latest_run_is_not_counted_as_a_holding():
    curve = _curve(n=30)                       # last snapshot is 2026-08-30
    at = _run(
        curve=curve,
        view=_account_view(available=False),
        fills=_fills_at(("MU", date(2026, 8, 20)), ("FSLR", date(2026, 8, 30))),
        names={},
        rebuilt=[_rebuilt("MU"), _rebuilt("FSLR")],
    )
    assert not at.exception
    body = _body(at)

    assert "1 held · 1 ordered, not filled yet" in body
    assert "ordered</span>" in body                     # the row carries a badge
    assert "not counted as holdings above" in body


def test_a_settled_book_says_nothing_about_orders():
    """No pending rows means no badge and no extra clause — the panel stays as
    it was for every strategy that did not trade in its last run."""
    at = _run(
        curve=_curve(n=30),
        view=_account_view(available=False),
        fills=_fills_at(("MU", date(2026, 8, 20)), ("FSLR", date(2026, 8, 21))),
        names={},
        rebuilt=[_rebuilt("MU"), _rebuilt("FSLR")],
    )
    body = _body(at)
    assert "2 held · rebuilt from the journal" in body
    assert "ordered, not filled yet" not in body
    assert "cp-badge faint\">ordered" not in body


def test_the_holdings_count_agrees_with_the_slots_strip():
    """The whole point: one book, two readouts, and they must not contradict."""
    at = _run(
        configs=[_config(target_slots=20)],          # as score_threshold is set up
        curve=_curve(n=30),
        view=_account_view(available=False),
        fills=_fills_at(("MU", date(2026, 8, 20)), ("FSLR", date(2026, 8, 30))),
        names={},
        rebuilt=[_rebuilt("MU"), _rebuilt("FSLR")],
    )
    # _curve() writes positions_count=1 on every snapshot, which is what the
    # strip reads; the table must land on the same number rather than on 2.
    assert _strip(at)["Filled"] == "1 / 20"
    assert "1 held ·" in _body(at)


# --------------------------------------------------------------------------
# The broker-artefact note.
#
# Alpaca's paper accounts do not process splits. APH's 2-for-1 left that
# account's equity ~$98 light for reasons nothing to do with top_decile_long's
# signal, and five accounts exist to be compared with one another.
# --------------------------------------------------------------------------

def _split_note(**overrides):
    base = _decision(
        ticker="APH", action=journal.SKIP, status=journal.SKIPPED,
        blocked_by="unapplied_split",
        reason="APH had a 2-for-1 forward split on 2026-09-03 that the broker has not "
               "applied: still 1.2682 shares at an entry of $157.70, when it should be "
               "2.5364 at $78.85.",
    )
    base.update(overrides)
    return base


def test_an_unapplied_split_is_called_out_on_the_tab():
    at = _run(decisions=[_split_note(), _decision()])
    body = _body(at)
    assert "Account value includes a broker artefact" in body
    assert "2-for-1 forward split" in body
    assert "do not process stock splits" in body


def test_a_split_note_for_a_name_since_sold_says_so():
    """APH was sold on 1 Oct 2026 and the note kept saying "still 1.2682 shares".
    The loss stays in the equity, so the note stays — in the past tense."""
    sold = _fills() + [{"ticker": "APH", "decided_at": datetime(2026, 10, 1, 21, 45),
                        "action": journal.SELL, "qty": 1.2682, "notional": None,
                        "reason": "No longer in the target book.", "status": journal.FILLED}]
    body = _body(_run(decisions=[_split_note(), _decision()], fills=sold))
    assert "Since sold on 01 Oct 2026" in body
    assert "permanent part of this account's equity" in body
    # Still held (the default view holds SPY only, so make it hold APH): no such line.
    held = _account_view(positions=[{"ticker": "APH", "qty": 1.2682, "avg_entry_price": 157.7,
                                     "current_price": 86.0, "market_value": 109.0,
                                     "unrealized_pl": -91.0, "unrealized_plpc": -0.45,
                                     "change_today_pct": 0.0}])
    assert "Since sold" not in _body(_run(decisions=[_split_note(), _decision()], view=held))


def test_the_note_says_no_order_can_recover_it():
    """The wrong reading is 'so buy the missing shares' — it does not undo the
    write-down, it spends cash to rebuild the position."""
    body = _body(_run(decisions=[_split_note(), _decision()]))
    assert "no order recovers them" in body


def _artefact_panel(at) -> str:
    """Just the note panel. The reason text also appears in the two decision
    journals further down the page, which is correct and not what is under
    test here."""
    return next(m.value for m in at.markdown
                if "Account value includes a broker artefact" in m.value)


def test_one_line_per_name_however_many_runs_recorded_it():
    """The runner journals it every run, so a fortnight of them must not stack
    fourteen identical paragraphs under the chart."""
    at = _run(decisions=[_split_note(), _split_note(), _split_note(), _decision()])
    assert _artefact_panel(at).count("2-for-1 forward split") == 1
    assert "1 position(s) affected" in _body(at)


def test_two_affected_names_both_appear():
    at = _run(decisions=[_split_note(),
                         _split_note(ticker="MNST", reason="MNST had a 2-for-1 split."),
                         _decision()])
    body = _body(at)
    assert "2-for-1 forward split" in body and "MNST had a 2-for-1 split" in body
    assert "2 position(s) affected" in body


def test_nothing_is_shown_when_no_split_was_missed():
    assert "broker artefact" not in _body(_run())


# --------------------------------------------------------------------------
# The queue goes through the same liquidity screen the bot does.
# --------------------------------------------------------------------------

def test_a_queued_name_the_bot_would_pass_over_is_shown_as_skipped():
    """VNRX traded around $0.38 while it was in the creator window. The bot's
    screen passes over anything under $1; the panel used to number it in line
    regardless, so a name the bot would never buy could read 'queued 1'."""
    def frames(tickers):
        out = _liquid_frames(tickers)
        out["VNRX"] = _frame(0.38, 50_000_000)          # $19M a day, but under $1
        return out

    mentions = [_creator_mention("VNRX", 1), _creator_mention("AMZN", 2)]
    at = _run(configs=[_config("creator_conviction", target_slots=8)],
              mentions=mentions, view=_account_view(positions=[]), liquidity=frames)
    text = _page_text(at)
    assert "skipped: under $1" in text
    assert "queued 1" in text and "queued 2" not in text   # AMZN is first in line
    assert "0 held · 1 queued · 1 skipped" in text


def test_every_reason_the_screen_can_give_has_a_label():
    from app import _bot_panels
    from engine.bot import liquidity
    codes = {liquidity.PENNY, liquidity.ILLIQUID, liquidity.UNMEASURED,
             liquidity.THIN_HISTORY, liquidity.PARTICIPATION}
    assert codes <= set(_bot_panels._SKIP_LABEL)



def _schedule_helpers():
    src = Path(PAGE_PATH).read_text(encoding="utf-8")
    # Only the schedule helpers: executing the whole page would render it.
    start = src.index("# Both runs in .github/workflows/trade-bot.yml")
    end = src.index("_STATUS_BADGE = {")
    head = src[start:end]
    ns = {"datetime": datetime, "timedelta": timedelta, "timezone": timezone}
    exec(head[:head.index("def _sparkline")] + head[head.index("def _next_scheduled_run"):], ns)
    return ns


def _next_run(now):
    return _schedule_helpers()["_next_scheduled_run"](now)


@pytest.mark.parametrize("now, expected, kind", [
    # Friday after the pre-market run: no Friday after-close run, no Saturday
    # runs; the next is SUNDAY 21:45 (the old code said Monday 21:45).
    (datetime(2026, 10, 30, 13, 0, tzinfo=timezone.utc),
     datetime(2026, 11, 1, 21, 45, tzinfo=timezone.utc), "after-close run"),
    # Tuesday morning UTC: the pre-market run comes before the evening one.
    (datetime(2026, 10, 27, 1, 0, tzinfo=timezone.utc),
     datetime(2026, 10, 27, 12, 30, tzinfo=timezone.utc), "pre-market run"),
    # Tuesday afternoon UTC, after the pre-market run: that evening's after-close run.
    (datetime(2026, 10, 27, 13, 0, tzinfo=timezone.utc),
     datetime(2026, 10, 27, 21, 45, tzinfo=timezone.utc), "after-close run"),
    # Thursday night after 21:45: Friday's pre-market run.
    (datetime(2026, 10, 29, 22, 0, tzinfo=timezone.utc),
     datetime(2026, 10, 30, 12, 30, tzinfo=timezone.utc), "pre-market run"),
])
def test_next_scheduled_run_follows_both_crons(now, expected, kind):
    assert _next_run(now) == (expected, kind)


def test_a_run_github_has_not_started_yet_is_named_as_due():
    """3 Nov 2026, 7pm NZ: the pre-market run hadn't started and the page
    named Wednesday 10:45am as the next run, as if none were coming tonight.
    (The slot was 04:30 UTC then; it is 12:30 since the Supabase timer.)"""
    due = _schedule_helpers()["_due_run"]
    now = datetime(2026, 11, 3, 14, 8, tzinfo=timezone.utc)
    before_slot = datetime(2026, 11, 3, 11, 12)         # naive UTC, as journalled
    slot = datetime(2026, 11, 3, 12, 30, tzinfo=timezone.utc)
    assert due(now, before_slot) == (slot, "pre-market run")
    # It has run: nothing is due, and the page goes back to the next slot.
    assert due(now, datetime(2026, 11, 3, 13, 50)) is None
    # Never run at all counts as not started.
    assert due(now, None) == (slot, "pre-market run")
    # The after-close slot (21:45) takes over once it passes, so a pre-market
    # run that never came is no longer named as due then.
    assert due(datetime(2026, 11, 3, 22, 0, tzinfo=timezone.utc), before_slot) == (
        datetime(2026, 11, 3, 21, 45, tzinfo=timezone.utc), "after-close run")


def test_days_live_counts_calendar_days():
    """The owner, 3 Nov 2026: days live are days. 1 Sep to 3 Nov is 63, not the 44
    trading sessions the page showed."""
    from datetime import date
    days = _schedule_helpers()["_days_live"]
    assert days(date(2026, 9, 1), datetime(2026, 11, 3, 6, 0, tzinfo=timezone.utc)) == 63
    assert days(None, datetime(2026, 11, 3, tzinfo=timezone.utc)) is None



def test_how_it_works_states_the_cash_cushion_and_counts_trading_strategies():
    """It said `equity x min(1/slots, cap)` — leaving out the 5% kept as cash —
    and "all six strategies" after one was retired."""
    at = _run(configs=[_config("score_threshold", target_slots=30, max_position_pct=0.2),
                       _config("spy_harness", enabled=False)])
    text = _page_text(at)
    assert "equity × 95% × min(1/30, 20%)" in text
    assert "all 1 trading strategies" in text or "all 1 trading" in text
    assert "cash for the whole position" in text
    assert "dip into up to 50% of that when the same run sells something" in text
    assert "all of it when nothing is being sold, leaving at least 1%" in text   # the owner, 26 Dec 2026
    assert "since 26 Dec 2026" in text
    assert "retries, on later runs that month" in text


def test_a_friend_can_watch_but_not_stop_or_resume():
    """They are the owner's paper accounts, and Resume arms an autonomous trader."""
    env = {"DEV_LOGIN_EMAIL": "friend@x.com", "FRIEND_EMAILS": "friend@x.com"}
    for cfg in (_config(), _config(killed=True)):
        at = _run(configs=[cfg], env=env)
        assert not at.exception
        keys = {b.key for b in at.button}
        assert "bot_stop_spy_harness" not in keys and "bot_resume_spy_harness" not in keys
        assert any("Only the owner can stop or resume" in c.value for c in at.caption)


def test_missing_keys_are_explained_to_the_reader_not_the_runner():
    """The runner's message says to add GitHub secrets — already done. On the
    website the keys just aren't lent to a friend's sign-in."""
    view = _account_view(available=False, missing_keys=True,
                         error="Missing Alpaca credentials ... Add them as GitHub repository secrets.")
    body = _body(_run(view=view, fills=[], rebuilt=[]))
    assert "sign-in can read it here" in body
    assert "GitHub repository secrets" not in body


def test_a_disabled_strategy_shows_a_note_not_another_strategys_account():
    """The retired SPY harness shares golden cross's key pair: its tab showed
    golden cross's live position as its own, and its SMA panel collided with
    golden cross's on a duplicate key."""
    with patch("app._cache.bot_account_view") as view:
        at = _run(configs=[_config("spy_harness", enabled=False)])
    assert not at.exception
    view.assert_not_called()
    body = _body(at)
    assert "is disabled" in body or any("is disabled" in i.value for i in at.info)
    assert "live from Alpaca" not in body
    assert '<span class="tick">SPY harness' not in body          # no row in the comparison table


def test_equity_says_which_close_it_is_from():
    """The holdings are live; the equity figure is the last recorded close."""
    body = _body(_run())
    last = _curve()[-1]["date"]
    assert f"at {last:%d %b}" in body
    assert f"({last:%d %b})" in body


def test_times_on_the_page_are_in_nz_time():
    """The page read every time in UTC."""
    at = _run()
    body = _body(at)
    assert not re.search(r"\d UTC", body)                       # no "21:45 UTC" left anywhere
    nz = r"\w{3} \d{1,2} \w{3}, \d{1,2}:\d{2}(am|pm) NZ"
    assert re.search(r"Last decision</td><td class=\"val\">" + nz, body)
    # A run whose slot has passed but GitHub hasn't started is named first.
    assert re.search(r"Next scheduled run</td><td class=\"val\">(the [\w-]+ run due )?" + nz, body)
    assert "<th>When (NZ)</th>" in body


# --------------------------------------------------------------------------
# Two switched-on bots on one account (code review of the guard, 3 Dec 2026).
# The runner refuses both; the page must say so rather than show them as armed.
# --------------------------------------------------------------------------

def _texts(at) -> str:
    return " ".join(str(e.value) for kind in ("error", "warning", "info", "markdown") for e in getattr(at, kind))


def test_the_page_warns_when_two_switched_on_bots_share_an_account():
    at = _run(configs=[_config(strategy="golden_cross"), _config(strategy="spy_harness")])
    assert not at.exception
    errors = " ".join(str(e.value) for e in at.error)
    assert "share one Alpaca account" in errors
    assert "golden_cross" in errors and "spy_harness" in errors
    assert "Neither is trading" in errors


def test_the_page_does_not_warn_when_the_retired_row_is_switched_off():
    at = _run(configs=[_config(strategy="golden_cross"), _config(strategy="spy_harness", enabled=False)])
    assert not at.exception
    assert "share one Alpaca account" not in _texts(at)


def test_the_page_does_not_warn_about_bots_on_their_own_accounts():
    at = _run(configs=[_config(strategy="golden_cross"),
                       _config(strategy="composite_rebalance", key_env_prefix="ALPACA_COMPOSITE_REBALANCE")])
    assert not at.exception
    assert "share one Alpaca account" not in _texts(at)
