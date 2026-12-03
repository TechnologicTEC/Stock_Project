"""
Every test gets a fresh, isolated in-memory SQLite database — no test can
leak state into another, and none of them touch your real db/investment.db.

It also gets a neutral *identity*: `engine.config` loads `.env` into os.environ
at import, so without this a developer's own `.env` decided who the app thought
was signed in.
"""
import os

import pytest
import streamlit as st

from db import session as db_session
from engine import credentials

# Env vars that change *who the app thinks you are*. `app/_auth.gate()` reads
# these on every page, so a developer's .env would otherwise silently re-point
# the pages at a different user than the fixtures seed data for.
# AUTH_* is in here because `_login_required()` now treats the mere PRESENCE of
# an AUTH_* var as "this deployment wants a login" (fail-closed). A developer
# whose .env carries the Space's OIDC config would otherwise send every page test
# to the sign-in screen.
_IDENTITY_ENV = ("DEV_LOGIN_EMAIL", "REQUIRE_LOGIN", "OWNER_EMAILS", "FRIEND_EMAILS",
                 "AUTH_CLIENT_ID", "AUTH_CLIENT_SECRET", "AUTH_REDIRECT_URI",
                 "AUTH_COOKIE_SECRET")


@pytest.fixture(autouse=True)
def neutral_identity(monkeypatch):
    """Pin every test to the bootstrap owner.

    Without this, `.env`'s DEV_LOGIN_EMAIL made `gate()` resolve to that personal
    account while the fixtures wrote holdings as the bootstrap user — so every
    page test rendered its empty-portfolio branch and failed on a missing widget.
    Tests that care about roles set these vars themselves (monkeypatch inside the
    test wins, since fixtures run first).
    """
    for key in _IDENTITY_ENV:
        monkeypatch.delenv(key, raising=False)
    # GitHub sets GITHUB_SHA in every job, and a leaderboard saved while it is
    # set records it (screener.save_leaderboard). A test that compares a saved
    # leaderboard with the one it built must not depend on where the suite runs.
    monkeypatch.delenv("GITHUB_SHA", raising=False)


@pytest.fixture(autouse=True)
def no_real_broker(monkeypatch):
    """Remove every Alpaca key before each test, so no test can reach a real broker.

    `engine.config` loads `.env` at import, and on the project's own PC that file
    holds the paper accounts' real keys: one pair per bot (`ALPACA_<BOT>_KEY` /
    `_SECRET`), plus the manual paper account's and the market-data pair
    (`ALPACA_API_KEY` / `ALPACA_SECRET_KEY`). Left in place, a bot-runner test
    that got past the rails would have traded on the real paper account, and a
    test could pass only because a key happened to be there (one did).

    A test that needs Alpaca "configured" sets a made-up key itself; monkeypatch
    inside the test wins, since fixtures run first.
    """
    for name in [k for k in os.environ if k.upper().startswith("ALPACA_")]:
        monkeypatch.delenv(name, raising=False)


@pytest.fixture(autouse=True)
def pin_price_source(monkeypatch):
    """Pin price history to yfinance for the whole suite.

    `price_history.canonical_source()` prefers Alpaca whenever its keys are present
    — and `.env` (loaded by engine.config at import) makes them present even under
    pytest. Without this pin the suite would leave its mocked-yfinance path and try
    real Alpaca. Tests that specifically exercise Alpaca override it themselves.
    """
    monkeypatch.setenv("PRICE_HISTORY_SOURCE", "yfinance")


@pytest.fixture(autouse=True)
def isolated_test_db():
    db_session.configure("sqlite:///:memory:")
    db_session.init_db()
    db_session.set_current_user(None)  # start each test at the bootstrap-owner default
    db_session.set_read_only(False)    # a guest test leaves its session read-only
    credentials.clear()                # start with env-fallback credentials (no user keys)
    st.cache_data.clear()              # app/_cache.py memoizes page reads process-globally
    yield
    db_session.set_current_user(None)  # don't leak a set current-user into the next test
    db_session.set_read_only(False)
    credentials.clear()                # don't leak a set credentials context into the next test
    st.cache_data.clear()              # don't leak a cached page result into the next test
    db_session.get_engine().dispose()
