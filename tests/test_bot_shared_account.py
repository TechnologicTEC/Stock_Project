"""
Two switched-on bots must never trade one Alpaca account (the owner, 3 Dec 2026).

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

import pytest

from db.models import BotConfig
from db.session import get_session
from engine.bot import journal, risk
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

def _trip_if_the_broker_is_reached(monkeypatch, run_bot) -> None:
    """Not a stand-in for the broker: a tripwire. The test set-up does not clear
    broker keys, so on a PC whose .env holds the paper keys a run that got past
    the rails would reach the real paper account. This fails the test first."""
    def reached(_prefix):
        raise AssertionError("the run got past the rails and reached the broker")

    monkeypatch.setattr(run_bot.accounts, "clients_for", reached)


def test_the_runner_places_no_order_goes_red_and_says_why_when_two_active_bots_share_an_account(monkeypatch):
    run_bot = _script("run_bot")
    _both_on_directly()
    monkeypatch.setattr(run_bot, "init_db", lambda: None)
    monkeypatch.setenv(risk.TRADING_ENABLED_VAR, "true")
    _trip_if_the_broker_is_reached(monkeypatch, run_bot)

    code = run_bot.run("spy_harness")

    assert code == 1                                            # a misconfiguration: the job must go red
    rows = journal.recent_decisions("spy_harness")
    assert [(r["status"], r["blocked_by"]) for r in rows] == [(journal.BLOCKED, risk.SHARED_ACCOUNT)]
    assert "golden_cross" in rows[0]["reason"]


def test_a_deliberate_stop_still_leaves_the_job_green(monkeypatch):
    run_bot = _script("run_bot")
    journal.upsert_config("golden_cross", key_env_prefix=KEYS, enabled=True, killed=True)
    monkeypatch.setattr(run_bot, "init_db", lambda: None)
    monkeypatch.setenv(risk.TRADING_ENABLED_VAR, "true")
    _trip_if_the_broker_is_reached(monkeypatch, run_bot)
    assert run_bot.run("golden_cross") == 0


# --------------------------------------------------------------------------
# Found in code review, 3 Dec 2026.
# --------------------------------------------------------------------------

def test_a_trailing_underscore_in_the_key_name_is_still_the_same_account(armed):
    # accounts.keys_for strips it before reading the secrets, so the guard must too.
    harness, cross = _config("spy_harness", key_env_prefix="ALPACA_GOLDEN_CROSS_"), _config("golden_cross")
    assert risk.check_run(cross, strategy="golden_cross", all_configs=[harness, cross]).rail == risk.SHARED_ACCOUNT


def test_the_rail_uses_the_strategy_it_was_asked_about_not_a_key_in_the_config(armed):
    harness, cross = _config("spy_harness"), _config("golden_cross")
    asked = {k: v for k, v in harness.items() if k != "strategy"}
    blocked = risk.check_run(asked, strategy="spy_harness", all_configs=[harness, cross])
    assert blocked is not None and blocked.rail == risk.SHARED_ACCOUNT and "golden_cross" in blocked.reason


def _two_names_one_key(monkeypatch, *, same: bool) -> None:
    """Two switched-on rows with DIFFERENT key names. `same` says whether the
    two names hold the same Alpaca key, as a copied secret would."""
    journal.upsert_config("golden_cross", key_env_prefix=KEYS, enabled=True)
    journal.upsert_config("spy_harness", key_env_prefix="ALPACA_SPY_BENCHMARK", enabled=True)
    monkeypatch.setenv("ALPACA_GOLDEN_CROSS_KEY", "PKTESTKEYONE")
    monkeypatch.setenv("ALPACA_GOLDEN_CROSS_SECRET", "secret-one")
    monkeypatch.setenv("ALPACA_SPY_BENCHMARK_KEY", "PKTESTKEYONE" if same else "PKTESTKEYTWO")
    monkeypatch.setenv("ALPACA_SPY_BENCHMARK_SECRET", "secret-one" if same else "secret-two")


def test_two_key_names_holding_the_same_key_are_the_same_account(monkeypatch):
    from engine.bot import accounts
    _two_names_one_key(monkeypatch, same=True)
    rows = journal.list_configs()
    harness = journal.get_config("spy_harness")
    assert accounts.strategies_on_the_same_key(harness, rows) == ["golden_cross"]


def test_two_key_names_holding_different_keys_are_different_accounts(monkeypatch):
    from engine.bot import accounts
    _two_names_one_key(monkeypatch, same=False)
    assert accounts.strategies_on_the_same_key(journal.get_config("spy_harness"), journal.list_configs()) == []


def test_a_row_whose_keys_are_not_set_here_is_not_called_the_same_account(monkeypatch):
    from engine.bot import accounts
    journal.upsert_config("golden_cross", key_env_prefix=KEYS, enabled=True)
    journal.upsert_config("spy_harness", key_env_prefix="ALPACA_SPY_BENCHMARK", enabled=True)
    for name in ("ALPACA_GOLDEN_CROSS_KEY", "ALPACA_SPY_BENCHMARK_KEY"):
        monkeypatch.delenv(name, raising=False)
    assert accounts.strategies_on_the_same_key(journal.get_config("spy_harness"), journal.list_configs()) == []


def test_the_runner_refuses_two_key_names_that_hold_the_same_key_and_never_prints_the_key(monkeypatch):
    run_bot = _script("run_bot")
    _two_names_one_key(monkeypatch, same=True)
    monkeypatch.setattr(run_bot, "init_db", lambda: None)
    monkeypatch.setenv(risk.TRADING_ENABLED_VAR, "true")
    _trip_if_the_broker_is_reached(monkeypatch, run_bot)

    assert run_bot.run("spy_harness") == 1
    rows = journal.recent_decisions("spy_harness")
    assert [(r["status"], r["blocked_by"]) for r in rows] == [(journal.BLOCKED, risk.SHARED_ACCOUNT)]
    assert "golden_cross" in rows[0]["reason"] and "PKTESTKEYONE" not in rows[0]["reason"]


def test_the_seed_checks_the_whole_list_before_it_writes_any_row(monkeypatch):
    seed = _script("seed_bot_config")
    rows = [dict(r) for r in seed.SEED]
    next(r for r in rows if r["strategy"] == "spy_harness")["enabled"] = True
    rows.sort(key=lambda r: r["strategy"] in ("spy_harness", "golden_cross"))    # the clash comes last
    monkeypatch.setattr(seed, "SEED", rows)

    with pytest.raises(journal.SharedAccountError):
        seed.apply()
    assert journal.list_configs() == []
