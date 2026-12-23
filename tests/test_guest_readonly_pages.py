"""
The Screener, Validation and Trading Bot pages, opened read-only by the guest
demo (the owner, 3 Dec 2026; plan in docs/guest-readonly-pages-plan.md).

A guest sees what a scheduled job already stored and nothing else: no control
that runs a screen or a validation, no control that writes, and no call to any
outside service. An owner sees every control they saw before.

"No outside call" is checked at the socket: `no_outside_calls` refuses every
connection and keeps a list of the attempts. The in-memory test database opens
no socket, so the list stays empty unless a page reaches for the network.
"""
from __future__ import annotations

import socket
from datetime import date
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from engine import auth, screener, screener_validation
from engine.bot import journal

PAGES = Path(__file__).resolve().parent.parent / "app" / "pages"
SCREENER, VALIDATION, BOT = "2_screener.py", "6_validation.py", "11_bot.py"

BANNER = "Demo view: read-only. Running screens and validations is turned off for guests."
NOT_ADVICE = "Research project, not investment advice"
AUDIT_LINE = ("A research audit (Dec 2026) found this result overstated by survivorship bias and a market-cap "
              "error. On corrected data the edge is smaller and not statistically significant. A corrected test "
              "is being built.")
TURNED_AWAY = "isn't available on your account"


@pytest.fixture
def no_outside_calls(monkeypatch):
    attempts = []

    def refuse(self, address, *args, **kwargs):
        attempts.append(address)
        raise OSError("no outside calls in this test")

    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket.socket, "connect_ex", refuse)
    return attempts


@pytest.fixture
def guest(monkeypatch):
    monkeypatch.setenv("DEV_LOGIN_EMAIL", "stranger@example.com")     # on no allowlist: a guest


def _open(page: str) -> AppTest:
    at = AppTest.from_file(str(PAGES / page))
    at.run(timeout=60)
    return at


def _text(at: AppTest) -> str:
    """Everything the page wrote as text, joined."""
    parts = []
    for kind in ("markdown", "caption", "info", "warning", "error", "success"):
        parts += [str(e.value) for e in getattr(at, kind)]
    return " ".join(parts)


def _button_labels(at: AppTest) -> list[str]:
    return [b.label for b in at.button]


def _factors(score: float) -> dict:
    return {name: screener.FactorResult(score, ["test"]) for name in screener.FACTOR_WEIGHTS}


def _store_leaderboard() -> None:
    screener.save_leaderboard(screener.build_leaderboard([
        screener.ScreenerResult("AAA", 88.0, "Strong Buy", _factors(90.0), []),
        screener.ScreenerResult("BBB", 55.0, "Hold", _factors(50.0), []),
    ]))


def _store_validation(significant: bool = False) -> None:
    factor = {"label": "Valuation", "mean_ic": 0.03, "t_stat": 1.2, "ic_ir": 0.2, "hit_rate": 0.6,
              "significant": False, "n_dates": 61, "n_dates_eff": 20}
    t_stat = 3.4 if significant else 1.2
    screener_validation.save_universe_result({
        "universe": "sp500", "n_tickers": 493, "n_points": 29760, "horizon_days": 91, "step_days": 30,
        "generated_at": "2026-12-02", "n_tests": 4, "t_threshold": 2.5, "include_analyst": False,
        "overall": {"mean_ic": 0.05, "t_stat": t_stat, "n_dates": 61, "n_dates_eff": 20, "hit_rate": 0.69,
                    "ic_ir": 0.479, "significant": significant},
        "factor_ic": {"valuation": factor}})


# --------------------------------------------------------------------------
# Who may open what
# --------------------------------------------------------------------------

def test_a_guest_may_open_the_three_pages_and_no_other_closed_one():
    for page in ("screener", "validation", "bot"):
        assert auth.can_access(auth.GUEST, page)
    for page in ("news", "paper_trading", "creator_signals", "settings"):
        assert not auth.can_access(auth.GUEST, page)


def test_a_guest_turned_away_elsewhere_is_told_the_pages_that_are_open(guest):
    at = _open("4_news.py")
    assert TURNED_AWAY in _text(at)
    told = _text(at)
    for name in ("Screener", "Validation", "Trading Bot"):
        assert name in told


# --------------------------------------------------------------------------
# Screener
# --------------------------------------------------------------------------

def test_a_guest_sees_the_stored_leaderboard_with_its_factor_scores(guest, no_outside_calls):
    _store_leaderboard()
    at = _open(SCREENER)
    assert not at.exception
    text = _text(at)
    assert TURNED_AWAY not in text
    assert BANNER in text and NOT_ADVICE in text
    assert "AAA" in text and "BBB" in text
    assert "Strong Buy" in text
    assert "VAL" in text and "ANA" in text                       # the six factor columns
    assert no_outside_calls == []


def test_a_guest_has_no_control_that_runs_a_screen_or_writes(guest, no_outside_calls):
    _store_leaderboard()
    at = _open(SCREENER)
    labels = " | ".join(_button_labels(at))
    assert "Run screener" not in labels and "Save" not in labels and "Add" not in labels and "Remove" not in labels
    assert len(at.text_input) == 0 and len(at.multiselect) == 0
    assert no_outside_calls == []


def test_a_guest_is_told_how_the_score_is_built_and_that_the_reasons_are_not_stored(guest, no_outside_calls):
    _store_leaderboard()
    at = _open(SCREENER)
    text = _text(at)
    assert "The figures behind each factor score are not stored" in text
    assert any("Nominal weight" in str(df.value.columns.tolist()) for df in at.dataframe)
    assert no_outside_calls == []


def test_a_guest_with_no_leaderboard_stored_still_gets_a_page(guest, no_outside_calls):
    at = _open(SCREENER)
    assert not at.exception
    assert BANNER in _text(at)
    assert no_outside_calls == []


def test_an_owner_still_has_every_screener_control_and_no_demo_banner():
    _store_leaderboard()
    at = _open(SCREENER)
    assert not at.exception
    labels = " | ".join(_button_labels(at))
    assert "Run screener" in labels and "Add" in labels
    assert len(at.text_input) >= 1
    assert BANNER not in _text(at)


# --------------------------------------------------------------------------
# Validation
# --------------------------------------------------------------------------

def test_a_guest_sees_the_stored_index_result_under_the_audit_line(guest, no_outside_calls):
    _store_validation(significant=False)
    at = _open(VALIDATION)
    assert not at.exception
    text = _text(at)
    assert TURNED_AWAY not in text
    assert BANNER in text and NOT_ADVICE in text
    assert AUDIT_LINE in text
    assert "Not statistically significant." in text               # the protected label stays
    assert text.index(AUDIT_LINE) < text.index("Not statistically significant.")
    assert any(m.label == "Cross-sectional IC" and m.value == "+0.050" for m in at.metric)
    assert no_outside_calls == []


def test_the_audit_line_is_shown_even_when_the_stored_result_reads_as_significant(guest, no_outside_calls):
    _store_validation(significant=True)
    at = _open(VALIDATION)
    assert AUDIT_LINE in _text(at)
    assert no_outside_calls == []


def test_a_guest_has_no_control_that_runs_a_validation(guest, no_outside_calls):
    _store_validation()
    at = _open(VALIDATION)
    labels = " | ".join(_button_labels(at))
    assert "Run validation" not in labels and "Run pooled validation" not in labels
    assert len(at.text_input) == 0 and len(at.selectbox) == 0 and len(at.checkbox) == 0
    assert no_outside_calls == []


def test_a_guest_with_no_validation_stored_is_told_so_plainly(guest, no_outside_calls):
    at = _open(VALIDATION)
    assert not at.exception
    text = _text(at)
    assert BANNER in text and "No index validation is stored yet" in text
    assert no_outside_calls == []


def test_an_owner_sees_the_audit_line_too_and_keeps_the_run_buttons():
    from engine import portfolio

    portfolio.add_holding("AAPL", 10, 150.0, date(2022, 1, 1))
    _store_validation()
    at = _open(VALIDATION)
    assert not at.exception
    assert AUDIT_LINE in _text(at) and BANNER not in _text(at)
    assert any("Run validation" in label for label in _button_labels(at))


# --------------------------------------------------------------------------
# Trading Bot
# --------------------------------------------------------------------------

def _a_running_bot() -> None:
    journal.upsert_config("golden_cross", key_env_prefix="ALPACA_GOLDEN_CROSS", target_slots=1,
                          max_position_pct=1.0, enabled=True)
    for offset, equity in enumerate((10_000.0, 10_050.0, 9_980.0)):
        journal.snapshot_equity("golden_cross", equity=equity, cash=20.0, day=date(2026, 12, 1 + offset),
                                benchmark_equity=10_000.0 + offset)
    journal.record(run_id="r1", strategy="golden_cross", action=journal.HOLD, ticker="SPY",
                   reason="The 50-day average is above the 200-day.", status=journal.SKIPPED)


def test_a_guest_sees_the_bot_page_with_no_stop_or_resume_control(guest, no_outside_calls):
    _a_running_bot()
    at = _open(BOT)
    assert not at.exception
    text = _text(at)
    assert TURNED_AWAY not in text
    assert BANNER in text and NOT_ADVICE in text
    labels = " | ".join(_button_labels(at))
    assert "Stop" not in labels and "Resume" not in labels
    assert no_outside_calls == []


def test_a_guest_on_the_bot_page_before_any_bot_exists_still_gets_a_page(guest, no_outside_calls):
    at = _open(BOT)
    assert not at.exception
    assert BANNER in _text(at)
    assert no_outside_calls == []


def test_an_owner_on_the_bot_page_sees_no_demo_banner():
    _a_running_bot()
    at = _open(BOT)
    assert BANNER not in _text(at)


# --------------------------------------------------------------------------
# Counting
# --------------------------------------------------------------------------

def test_a_guests_view_of_each_page_is_counted_once_as_a_guest(guest, no_outside_calls):
    from sqlalchemy import select

    from db.models import PageView
    from db.session import get_session

    _store_leaderboard()
    _store_validation()
    for page in (SCREENER, VALIDATION, BOT):
        _open(page)
    with get_session() as session:
        rows = {(r.page, r.role): r.views for r in session.execute(select(PageView)).scalars()}
    assert rows == {("screener", "guest"): 1, ("validation", "guest"): 1, ("bot", "guest"): 1}


def test_the_tripwire_itself_catches_a_connection(no_outside_calls):
    # Proof the check above can fail: any connection attempt is refused and listed.
    with pytest.raises(OSError):
        socket.create_connection(("127.0.0.1", 9), timeout=1)
    assert no_outside_calls == [("127.0.0.1", 9)]


# --------------------------------------------------------------------------
# Found by opening the pages on a copy of the real stored results, 3 Dec 2026:
# the bot page looked up a holding's company name (Finnhub) and its prices
# (Alpaca) when they were not in the cache. A guest's view must read what is
# stored and never fetch.
# --------------------------------------------------------------------------

def _a_bot_holding_a_name_nothing_has_cached() -> None:
    _a_running_bot()
    journal.record(run_id="r0", strategy="golden_cross", action=journal.BUY, ticker="ZZZT",
                   reason="Bought at launch.", status=journal.SUBMITTED, notional=9_999.0,
                   order_id="golden_cross-2026-12-01-ZZZT-buy")


def test_a_guest_on_the_bot_page_never_fetches_a_name_or_a_price_that_is_not_stored(guest, no_outside_calls):
    _a_bot_holding_a_name_nothing_has_cached()
    at = _open(BOT)
    assert not at.exception
    assert "ZZZT" in _text(at)                                   # the holding is shown, without its extras
    assert no_outside_calls == []


def _report_the_switch(page_key):
    """A one-line page: pass the gate as the real pages do, then say what the
    switch reads. It is read inside the page run because that is where it lives."""
    import streamlit as st

    from app._auth import gate
    from engine import cache

    gate(page_key)
    st.text(f"stored_only={cache.is_stored_only()}")


def _switch_on(page_key: str) -> str:
    at = AppTest.from_function(_report_the_switch, args=(page_key,))
    at.run(timeout=60)
    assert not at.exception
    return " ".join(t.value for t in at.text)


def test_the_gate_switches_stored_only_on_for_a_guest_on_the_three_pages_and_off_elsewhere(guest):
    for page in ("screener", "validation", "bot"):
        assert _switch_on(page) == "stored_only=True"
    for page in ("backtest", "chat", "health", "portfolio", "main"):     # ordinary guest pages may fetch
        assert _switch_on(page) == "stored_only=False"


def test_the_gate_never_switches_stored_only_on_for_an_owner():
    for page in ("screener", "validation", "bot", "health"):
        assert _switch_on(page) == "stored_only=False"


def test_stored_only_serves_what_is_stored_whatever_its_age_and_never_fetches():
    from datetime import timedelta

    from db.models import ApiCache
    from db.session import get_session
    from engine import cache
    from engine.time_utils import utcnow

    def must_not_fetch():
        raise AssertionError("fetched while stored-only")

    assert cache.get_or_fetch("profile:OLD", 60, lambda: {"name": "Old Co"}) == {"name": "Old Co"}
    with get_session() as session:
        session.get(ApiCache, "profile:OLD").fetched_at = utcnow() - timedelta(days=90)

    cache.set_stored_only(True)
    try:
        assert cache.get_or_fetch("profile:OLD", 60, must_not_fetch) == {"name": "Old Co"}   # expired, still served
        assert cache.get_or_fetch("profile:NEVER", 60, must_not_fetch) is None               # nothing stored
        assert cache.get_or_fetch_fundamentals("NEVER", 60, must_not_fetch) is None
        assert cache.get_value("profile:NEVER") is None                                      # and nothing written
    finally:
        cache.set_stored_only(False)
    assert cache.get_or_fetch("profile:NEVER", 60, lambda: {"name": "New Co"}) == {"name": "New Co"}


def test_stored_only_leaves_the_price_cache_as_it_is_and_marks_no_attempt(monkeypatch):
    from engine import cache, price_history

    def must_not_fetch(*args, **kwargs):
        raise AssertionError("fetched prices while stored-only")

    monkeypatch.setattr(price_history, "_fetch_bars", must_not_fetch)
    cache.set_stored_only(True)
    try:
        price_history.ensure_cached("SPY", date(2026, 11, 1), date(2026, 12, 1), "alpaca")
        assert price_history.refresh("SPY", date(2026, 11, 1), date(2026, 12, 1), "alpaca") == 0
    finally:
        cache.set_stored_only(False)
    assert cache.get_value("pricefetch:SPY:alpaca:2026-12-01") is None


def test_a_guests_leaderboard_is_open_because_it_is_the_whole_page_for_them(guest, no_outside_calls):
    _store_leaderboard()
    at = _open(SCREENER)
    board = next(e for e in at.expander if "Leaderboard" in e.label)
    assert board.proto.expanded is True


def test_an_owners_leaderboard_stays_folded_as_before():
    _store_leaderboard()
    at = _open(SCREENER)
    board = next(e for e in at.expander if "Leaderboard" in e.label)
    assert board.proto.expanded is False


# --------------------------------------------------------------------------
# The page cache is kept apart by who is looking (the owner, 3 Dec 2026). A guest on
# a read-only page computes its results without fetching, so they can be
# thinner than an owner's. Neither may be handed to the other.
# --------------------------------------------------------------------------

def _become(role: str) -> None:
    """Set up the engine the way the page gate does for this kind of viewer."""
    from db import session as db_session
    from engine import cache

    if role == "guest":
        auth.apply_login(None)
        cache.set_stored_only(True)
    else:
        email = db_session.BOOTSTRAP_EMAIL if role == "owner" else "friend@example.com"
        auth.apply_login(email)
        cache.set_stored_only(False)


@pytest.fixture
def a_friend(monkeypatch):
    monkeypatch.setenv("FRIEND_EMAILS", "friend@example.com")
    yield
    from engine import cache

    cache.set_stored_only(False)


def test_every_cached_page_read_is_keyed_by_who_is_looking():
    import ast

    source = (PAGES.parent / "_cache.py").read_text(encoding="utf-8")
    unkeyed = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.FunctionDef) and any("cache_data" in ast.unparse(d) for d in node.decorator_list):
            if not {a.arg for a in node.args.args} & {"user_id", "access", "viewer"}:
                unkeyed.append(node.name)
    assert unkeyed == []


def test_a_guest_is_never_handed_the_owners_cached_read_nor_the_owner_a_guests(a_friend, monkeypatch):
    from app import _cache
    from engine.bot import journal as bot_journal

    reads = []
    real = bot_journal.list_configs
    monkeypatch.setattr(bot_journal, "list_configs", lambda: reads.append(1) or real())

    _become("owner")
    _cache.bot_configs()
    assert len(reads) == 1
    _become("guest")
    _cache.bot_configs()
    assert len(reads) == 2                  # read again: the owner's cached answer was not handed over
    _become("owner")
    _cache.bot_configs()
    assert len(reads) == 2                  # the owner still has their own
    _become("guest")
    _cache.bot_configs()
    assert len(reads) == 2                  # and so does the guest
    _become("friend")
    _cache.bot_configs()
    assert len(reads) == 3                  # a friend is a third viewer


def test_an_owner_is_not_shown_the_thinner_result_a_guest_computed_without_fetching(monkeypatch):
    from app import _cache
    from engine.data_sources import finnhub_client

    fetched = []
    monkeypatch.setattr(finnhub_client, "get_company_profile",
                        lambda ticker: fetched.append(ticker) or {"name": "Zed Corp", "ticker": ticker})

    _become("guest")
    assert _cache.bot_position_names(("ZZZT",)).get("ZZZT") != "Zed Corp"     # nothing stored, nothing fetched
    assert fetched == []
    _become("owner")
    assert _cache.bot_position_names(("ZZZT",)).get("ZZZT") == "Zed Corp"     # the owner's view does fetch
    assert fetched == ["ZZZT"]


def test_a_guest_is_not_pointed_at_a_pooled_run_they_cannot_see(guest, no_outside_calls):
    _store_validation()
    text = _text(_open(VALIDATION))
    assert "pooled run below" not in text
    assert "ranks names **against each other on each date**" in text


def test_an_owner_still_reads_the_index_result_against_the_pooled_run():
    from engine import portfolio

    portfolio.add_holding("AAPL", 10, 150.0, date(2022, 1, 1))
    _store_validation()
    text = _text(_open(VALIDATION))
    assert "Unlike the pooled run below" in text and "Read against the pooled run below" in text
