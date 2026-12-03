"""
Two switched-on bots must never trade one Alpaca account (Tane, 3 Dec 2026).

The SPY harness and golden cross share one paper account by design: the
harness was the plumbing test, and it was switched off when golden cross took
the account over. If both were ever on, they would fight over the same SPY
position. Two layers stop that:

  1. The settings code refuses to switch a bot on (or to move its keys) while
     another switched-on bot uses the same keys.
  2. The runner refuses to trade when it finds two switched-on bots on one
     account anyway, for example after a row was changed straight in the
     database. That is what `_both_on_directly` sets up.

A stopped bot ("killed") still holds its account: stopping is a pause, and the
other bot would be trading its position the moment it was un-stopped.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path
from unittest.mock import patch

import pytest

from db.models import BotConfig
from db.session import get_session
from engine.bot import journal, risk
from engine.bot.executor import Target
from engine.bot.strategies import screener_common as common

ROOT = Path(__file__).resolve().parents[1]
KEYS = "ALPACA_GOLDEN_CROSS"


def _script(name: str):
    spec = importlib.util.spec_from_file_location(f"{name}_shared_account_test", ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _config(strategy: str, **overrides) -> dict:
    base = {"strategy": strategy, "enabled": True, "killed": False, "target_slots": 1, "max_position_pct": 1.0,
            "max_orders_per_run": 5, "key_env_prefix": KEYS, "starting_equity": 10_000.0}
    base.update(overrides)
    return base


@pytest.fixture
def armed(monkeypatch):
    monkeypatch.setenv(risk.TRADING_ENABLED_VAR, "true")


# --------------------------------------------------------------------------
# The runner's rail
# --------------------------------------------------------------------------

def test_two_switched_on_bots_on_one_account_are_both_refused(armed):
    harness, cross = _config("spy_harness"), _config("golden_cross")

    blocked = risk.check_run(harness, strategy="spy_harness", all_configs=[harness, cross])
    assert blocked is not None and blocked.rail == risk.SHARED_ACCOUNT
    assert "golden_cross" in blocked.reason and KEYS in blocked.reason

    blocked = risk.check_run(cross, strategy="golden_cross", all_configs=[harness, cross])
    assert blocked is not None and blocked.rail == risk.SHARED_ACCOUNT
    assert "spy_harness" in blocked.reason


def test_a_retired_row_on_the_same_account_blocks_nothing(armed):
    # Today's real state: the harness is switched off and golden cross runs.
    harness, cross = _config("spy_harness", enabled=False), _config("golden_cross")
    assert risk.check_run(cross, strategy="golden_cross", all_configs=[harness, cross]) is None
    assert risk.check_run(harness, strategy="spy_harness", all_configs=[harness, cross]).rail == risk.STRATEGY_DISABLED


def test_a_stopped_bot_still_holds_its_account(armed):
    harness, cross = _config("spy_harness"), _config("golden_cross", killed=True)
    blocked = risk.check_run(harness, strategy="spy_harness", all_configs=[harness, cross])
    assert blocked is not None and blocked.rail == risk.SHARED_ACCOUNT


def test_bots_on_their_own_accounts_do_not_block_each_other(armed):
    cross, top = _config("golden_cross"), _config("composite_rebalance", key_env_prefix="ALPACA_COMPOSITE_REBALANCE")
    assert risk.check_run(cross, strategy="golden_cross", all_configs=[cross, top]) is None


def test_the_same_keys_written_differently_are_still_the_same_account(armed):
    harness, cross = _config("spy_harness", key_env_prefix=" alpaca_golden_cross "), _config("golden_cross")
    assert risk.check_run(cross, strategy="golden_cross", all_configs=[harness, cross]).rail == risk.SHARED_ACCOUNT


def test_a_dry_run_is_refused_on_a_shared_account_too(monkeypatch):
    monkeypatch.delenv(risk.TRADING_ENABLED_VAR, raising=False)
    harness, cross = _config("spy_harness"), _config("golden_cross")
    blocked = risk.check_run(harness, strategy="spy_harness", require_global=False, all_configs=[harness, cross])
    assert blocked is not None and blocked.rail == risk.SHARED_ACCOUNT


def test_a_run_refused_for_a_shared_account_does_not_count_as_a_run():
    import datetime as dt

    class Ctx:
        today = dt.date(2026, 12, 3)
        extras = {"decisions": [{"decided_at": dt.datetime(2026, 12, 3), "ticker": None, "action": journal.SKIP,
                                 "status": journal.BLOCKED, "blocked_by": risk.SHARED_ACCOUNT}]}

    assert common.run_dates(Ctx()) == []


# --------------------------------------------------------------------------
# The settings code
# --------------------------------------------------------------------------

def _handed_over() -> None:
    """Production's state: the harness retired, golden cross on, one set of keys."""
    journal.upsert_config("spy_harness", key_env_prefix=KEYS, enabled=False)
    journal.upsert_config("golden_cross", key_env_prefix=KEYS, enabled=True)


def test_the_harness_cannot_be_switched_on_while_golden_cross_is_active_on_its_keys():
    _handed_over()
    with pytest.raises(journal.SharedAccountError, match="golden_cross"):
        journal.upsert_config("spy_harness", enabled=True)
    assert journal.get_config("spy_harness")["enabled"] is False


def test_a_refused_change_saves_none_of_its_other_fields():
    _handed_over()
    with pytest.raises(journal.SharedAccountError):
        journal.upsert_config("spy_harness", enabled=True, target_slots=9)
    assert journal.get_config("spy_harness")["target_slots"] == 1


def test_a_new_bot_cannot_be_created_switched_on_over_an_active_bots_keys():
    journal.upsert_config("golden_cross", key_env_prefix=KEYS, enabled=True)
    with pytest.raises(journal.SharedAccountError):
        journal.upsert_config("spy_harness", key_env_prefix=KEYS)        # a new row is switched on unless told otherwise
    assert journal.get_config("spy_harness") is None


def test_an_active_bots_keys_cannot_be_moved_onto_another_active_bots_account():
    journal.upsert_config("golden_cross", key_env_prefix=KEYS, enabled=True)
    journal.upsert_config("composite_rebalance", key_env_prefix="ALPACA_COMPOSITE_REBALANCE", enabled=True)
    with pytest.raises(journal.SharedAccountError, match="golden_cross"):
        journal.upsert_config("composite_rebalance", key_env_prefix=KEYS)
    assert journal.get_config("composite_rebalance")["key_env_prefix"] == "ALPACA_COMPOSITE_REBALANCE"


def test_the_handover_still_works_the_other_way_once_the_active_bot_is_switched_off():
    _handed_over()
    journal.upsert_config("golden_cross", enabled=False)
    journal.upsert_config("spy_harness", enabled=True)
    assert journal.get_config("spy_harness")["enabled"] is True


def test_a_stopped_bot_cannot_be_displaced_either():
    _handed_over()
    journal.set_killed("golden_cross", True)
    with pytest.raises(journal.SharedAccountError):
        journal.upsert_config("spy_harness", enabled=True)


def _both_on_directly(prefix: str = KEYS) -> None:
    """Two switched-on rows on one account, written past the settings code."""
    with get_session() as session:
        session.add(BotConfig(strategy="spy_harness", key_env_prefix=prefix, enabled=True))
        session.add(BotConfig(strategy="golden_cross", key_env_prefix=prefix, enabled=True))


def test_the_stop_button_and_other_settings_still_work_when_two_rows_already_clash():
    _both_on_directly()
    journal.set_killed("golden_cross", True)                   # Stop must never be refused
    journal.upsert_config("spy_harness", target_slots=2)
    journal.upsert_config("spy_harness", enabled=False)        # and switching one off is the way out
    assert journal.get_config("golden_cross")["killed"] is True
    assert journal.get_config("spy_harness") ["enabled"] is False


def test_the_seed_never_switches_on_two_bots_with_the_same_keys():
    seed = _script("seed_bot_config").SEED
    on = [row["key_env_prefix"] for row in seed if row["enabled"]]
    assert len(on) == len(set(on))
    assert {row["strategy"]: row["enabled"] for row in seed if row["key_env_prefix"] == KEYS} == {
        "spy_harness": False, "golden_cross": True}


# --------------------------------------------------------------------------
# The runner
# --------------------------------------------------------------------------

def test_the_runner_places_no_order_and_says_why_when_two_active_bots_share_an_account(monkeypatch):
    run_bot = _script("run_bot")
    _both_on_directly()
    monkeypatch.setattr(run_bot, "init_db", lambda: None)
    monkeypatch.setenv(risk.TRADING_ENABLED_VAR, "true")
    asked_for_keys = []

    with patch.object(run_bot.accounts, "clients_for", side_effect=lambda prefix: asked_for_keys.append(prefix)), \
         patch.object(run_bot.strategies, "build", return_value=[Target("SPY", 1.0, "test")]):
        code = run_bot.run("spy_harness")

    assert code == 0
    assert asked_for_keys == []                                 # it never reached the broker
    rows = journal.recent_decisions("spy_harness")
    assert [(r["status"], r["blocked_by"]) for r in rows] == [(journal.BLOCKED, risk.SHARED_ACCOUNT)]
    assert "golden_cross" in rows[0]["reason"]
