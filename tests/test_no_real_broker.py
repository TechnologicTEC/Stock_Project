"""
No test can reach a real broker (the owner, 3 Dec 2026).

`engine.config` loads the developer's `.env` into the environment at import, and
on the project's own PC that file holds the paper accounts' real Alpaca keys.
Until this was added the shared set-up left them there, so a bot-runner test
that got past the rails would have talked to the real paper broker, and one
price-history test passed only because the keys happened to be present.

`tests/conftest.py` now removes every `ALPACA_*` variable before each test. A
test that needs Alpaca "configured" sets a made-up key itself.

To see these fail without the fixture, run them with a key in the environment:
    ALPACA_GOLDEN_CROSS_KEY=x ALPACA_GOLDEN_CROSS_SECRET=y ALPACA_API_KEY=a ALPACA_SECRET_KEY=b pytest tests/test_no_real_broker.py
"""
import os

import pytest


def test_no_alpaca_variable_survives_into_a_test():
    assert sorted(k for k in os.environ if k.upper().startswith("ALPACA_")) == []


def test_a_bots_keys_cannot_be_found_so_no_broker_client_can_be_built():
    from engine.bot import accounts

    for prefix in ("ALPACA_GOLDEN_CROSS", "ALPACA_COMPOSITE_REBALANCE", "ALPACA_SCORE_THRESHOLD",
                   "ALPACA_CREATOR_CONVICTION", "ALPACA_TOP_DECILE_LONG"):
        with pytest.raises(accounts.BotAccountError):
            accounts.clients_for(prefix)


def test_the_manual_paper_account_and_market_data_keys_are_gone_too():
    from engine.data_sources import alpaca_client

    assert alpaca_client.is_configured() is False
    assert alpaca_client.is_market_data_configured() is False


def test_a_test_that_needs_a_key_can_still_set_its_own(monkeypatch):
    from engine.data_sources import alpaca_client

    monkeypatch.setenv("ALPACA_API_KEY", "made-up")
    monkeypatch.setenv("ALPACA_SECRET_KEY", "made-up")
    assert alpaca_client.is_market_data_configured() is True
