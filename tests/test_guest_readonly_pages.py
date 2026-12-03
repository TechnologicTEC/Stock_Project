"""
The Screener, Validation and Trading Bot pages, opened read-only by the guest
demo (Tane, 3 Dec 2026; plan in docs/guest-readonly-pages-plan.md).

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
