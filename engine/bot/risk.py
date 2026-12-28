"""
The rails every order must pass before it reaches Alpaca.

One rule shapes this whole module: **a breach refuses the order and says which
rail refused it — it never silently resizes.** A clamped order looks like a
successful one in the fill log, so the bug that produced it stays invisible;
a refusal shows up in the journal with a name attached.

Two independent stops, deliberately:

  BOT_TRADING_ENABLED   global, an Actions repo variable, must equal "true".
                        Works even when the database is unreachable.
  BotConfig.killed      per-strategy, a DB row, flipped from the bot page.

The env var is named positively and checked for equality with "true" so that
every accidental state — unset, empty, misspelt, deleted — halts the bot rather
than starting it. Fail-safe is the default you get by mistake, not the one you
have to remember.
"""
from __future__ import annotations

import os
from typing import NamedTuple

# Rail names, recorded in BotDecision.blocked_by. Keep them stable — the bot
# page groups by these, and they're how you answer "why didn't it trade?"
GLOBAL_SWITCH = "global_switch"
STRATEGY_DISABLED = "strategy_disabled"
STRATEGY_KILLED = "strategy_killed"
# Two switched-on strategies whose keys open the same Alpaca account. Neither
# may trade: they would fight over one book. See shares_account_with().
SHARED_ACCOUNT = "shared_account"
POSITION_CAP = "position_cap"
ORDER_CAP = "order_cap"
MIN_NOTIONAL = "min_notional"
DUPLICATE = "duplicate"
PENDING_ORDER = "pending_order"
# Not a refusal to protect the account either: the account simply does not
# have the money. See engine/bot/executor.fund.
INSUFFICIENT_CASH = "insufficient_cash"
# Not a risk rail like the others: nothing here protects the account, which
# is paper. It marks a name declined because a fill in it would not have
# been a believable price — see engine/bot/liquidity.
LIQUIDITY = "liquidity"
# Neither of these is a decision. A run that could not see its inputs stopped
# before deciding anything; a split note is a diagnostic written every run.
# screener_common.run_dates must not count either as "this strategy ran".
INSUFFICIENT_DATA = "insufficient_data"
UNAPPLIED_SPLIT = "unapplied_split"

# Alpaca accepts fractional orders down to about $1 of notional. Anything
# smaller is a rounding artifact of the sizing rule, not an intent to trade.
MIN_ORDER_NOTIONAL = 1.0

TRADING_ENABLED_VAR = "BOT_TRADING_ENABLED"


class Blocked(NamedTuple):
    """A refusal. `rail` goes in BotDecision.blocked_by, `reason` in the journal."""
    rail: str
    reason: str


def trading_enabled() -> bool:
    """The global stop. Must be exactly "true" (case-insensitive) to trade.

    Everything else — unset, "", "false", "off", "ture" — means halt. That
    asymmetry is the point: a typo in a repo variable should stop a bot, never
    start one.
    """
    return (os.environ.get(TRADING_ENABLED_VAR) or "").strip().lower() == "true"


# Switch states, for display only. `trading_enabled()` stays the single authority
# on whether to trade — this exists because "unset" and "off" are the same
# decision but different facts, and the bot page must not report one as the
# other. The variable lives in GitHub Actions, so the app's own environment
# usually has no opinion at all, and claiming "global stop" there would be a
# confident wrong answer about whether the bot is armed.
SWITCH_UNSET, SWITCH_ON, SWITCH_OFF = "unset", "on", "off"


def trading_switch_state() -> str:
    """SWITCH_UNSET when the variable is absent, SWITCH_ON/SWITCH_OFF otherwise."""
    raw = os.environ.get(TRADING_ENABLED_VAR)
    if raw is None:
        return SWITCH_UNSET
    return SWITCH_ON if raw.strip().lower() == "true" else SWITCH_OFF


def _account_keys(config: dict) -> str:
    """The name of the keys a strategy trades with, written one way. Tidied the
    way accounts.keys_for tidies it before reading the secrets (a trailing
    underscore is dropped), so two spellings of one name are one name here too."""
    return (config.get("key_env_prefix") or "").strip().rstrip("_").upper()


def shares_account_with(config: dict, all_configs, *, strategy: str | None = None) -> list[str]:
    """The OTHER switched-on strategies whose keys open the same Alpaca account.

    spy_harness and golden_cross share one account by design: the harness was
    the plumbing test and was switched off when golden_cross took the account
    over. That is only safe while one of them is off. A strategy that is
    stopped ("killed") still counts as holding its account: a stop is a pause,
    and the other strategy would be trading its position when it resumed.

    This compares key NAMES. Two different names that hold the same key are
    caught by the runner, which can read the keys: accounts.strategies_on_the_same_key.
    """
    keys = _account_keys(config)
    if not keys:
        return []
    me = strategy or config.get("strategy")
    return sorted(other["strategy"] for other in all_configs
                  if other.get("enabled") and other["strategy"] != me
                  and _account_keys(other) == keys)


def account_clashes(all_configs) -> list[list[str]]:
    """Each group of switched-on strategies whose key names open one account, for
    the bot page's warning. Empty when there is no clash. Compares key names, as
    shares_account_with does; two names holding one key show up in the journal."""
    groups = set()
    for config in all_configs:
        if config.get("enabled"):
            others = shares_account_with(config, all_configs)
            if others:
                groups.add(tuple(sorted([config["strategy"], *others])))
    return [list(group) for group in sorted(groups)]


def check_run(config: dict | None, *, strategy: str, require_global: bool = True,
              all_configs=None) -> Blocked | None:
    """Rails evaluated once per run, before any strategy logic executes.

    `all_configs` is every bot_config row. With it, a strategy is refused when
    another switched-on strategy uses the same account (SHARED_ACCOUNT). Both
    sides are refused: two bots trading one book is worse than neither trading.

    `require_global=False` is for `--dry-run`, which cannot place an order
    whatever the switch says — so demanding the switch be on would only stop you
    inspecting what the bot *would* do before arming it. Every other rail still
    applies, because a disabled or killed strategy shouldn't even be planned.
    """
    if require_global and not trading_enabled():
        return Blocked(
            GLOBAL_SWITCH,
            f"{TRADING_ENABLED_VAR} is not 'true' — global stop engaged, no orders this run.",
        )
    if config is None:
        return Blocked(
            STRATEGY_DISABLED,
            f"No bot_config row for '{strategy}'. Seed it with scripts/seed_bot_config.py.",
        )
    if not config.get("enabled", False):
        return Blocked(STRATEGY_DISABLED, f"'{strategy}' is disabled in bot_config.")
    if config.get("killed", False):
        return Blocked(STRATEGY_KILLED, f"'{strategy}' is killed in bot_config (Stop button).")
    sharing = shares_account_with(config, all_configs or (), strategy=strategy)
    if sharing:
        return Blocked(
            SHARED_ACCOUNT,
            f"'{strategy}' and {', '.join(repr(s) for s in sharing)} are both switched on with the same keys "
            f"({_account_keys(config)}), so they would trade one Alpaca account. Neither runs until one is "
            "switched off in bot_config.",
        )
    return None


def check_order(
    *,
    notional: float,
    equity: float,
    config: dict,
    orders_this_run: int,
) -> Blocked | None:
    """Rails evaluated per order. Returns None when the order may proceed.

    Note what this does NOT do: it never returns a smaller size. If a position
    would exceed the cap, that means the strategy or the sizing rule is wrong,
    and quietly shrinking it would hide exactly the bug worth seeing.
    """
    max_orders = config.get("max_orders_per_run") or 0
    if max_orders and orders_this_run >= max_orders:
        return Blocked(
            ORDER_CAP,
            f"Already placed {orders_this_run} orders this run (cap {max_orders}).",
        )

    if notional < MIN_ORDER_NOTIONAL:
        return Blocked(
            MIN_NOTIONAL,
            f"${notional:,.2f} is below Alpaca's ~${MIN_ORDER_NOTIONAL:.0f} minimum notional.",
        )

    max_pct = config.get("max_position_pct") or 1.0
    if equity > 0:
        pct = notional / equity
        if pct > max_pct + 1e-9:
            return Blocked(
                POSITION_CAP,
                f"${notional:,.2f} is {pct:.1%} of ${equity:,.2f} equity, "
                f"over the {max_pct:.0%} per-position cap. Refused, not resized.",
            )
    return None


def position_notional(equity: float, target_slots: int, max_position_pct: float) -> float:
    """The sizing rule, in one place: `equity x (1 - CASH_CUSHION) x min(1/slots, max_pct)`.

    Identical for every strategy — that uniformity is what lets the five equity
    curves be compared as a test of the *signals* rather than of five different
    sizing schemes. The slot count varies per strategy; the rule does not.
    """
    slots = max(1, int(target_slots or 1))
    weight = min(1.0 / slots, max_position_pct if max_position_pct else 1.0)
    return max(0.0, equity * (1.0 - CASH_CUSHION) * weight)


# The cash cushion — the owner's rule, 29 Sep 2026, all five strategies. Positions are
# sized from 95% of the account, so a full book leaves 5% in cash. What a run's
# buys may spend of it (executor.cushion_for), by date, so a bot's results before
# and after can be told apart:
#
#   29 Sep 2026  none of it
#    3 Nov 2026  half of it (CUSHION_BUYS_MAY_USE); all of it, down to $0, on a
#                run of monthly retry buys alone
#   26 Dec 2026  a run with a sale: half of it, as before. A run with no sale:
#                all of it, but at least 1% of the account stays in cash
#                (MIN_CASH_LEFT). One rule for every bot, retries included. It
#                acts from the first run after its pull request was merged.
#
# Why it exists: when a sale pays for a buy in the same run, the sale's price
# isn't known until the next open, and the stock opens lower about half the
# time — for the creator bot's names by 1.06% typically and 5.65% on a bad day
# (1 in 20), for NVTS by 3.19% typically. Counting the sale at yesterday's close
# then leaves the account short when the orders fill. The cushion is what that
# shortfall comes out of, so the account doesn't go negative, while the bot
# still buys in the same run rather than waiting a trading day for the cash.
#
# Built as it goes, not taken up front: none of the accounts had it on the day
# this was added (creator -$314, composite -$5, top decile $3). Taking it first
# would have held back the next several buys — composite's whole October swap
# among them — so instead each sell-and-replace leaves ~5% of the sale behind.
CASH_CUSHION = 0.05

# How much of that cushion a run's buys may spend. The owner, 3 Nov 2026: the
# cushion is there so cash never goes NEGATIVE, and dipping slightly into it
# through price movement is fine. Half stays held back for the risk it was built
# for — a same-run sale filling below its counted price. Positions are still
# SIZED from 95% (position_notional), so the cushion is still built; this only
# lets a buy that would otherwise miss by a few dollars go through. On 2 Nov
# composite's ZION was refused $92 short with all $468 of cushion held back.
# Since 26 Dec 2026 this is the rule for a run that sells something; for one that
# doesn't, see MIN_CASH_LEFT.
CUSHION_BUYS_MAY_USE = 0.5

# The least cash, as a share of the account, that buys must leave on a run with no
# sale. The owner, 26 Dec 2026: with nothing being sold there is no sale to fill
# below its counted price, so the cushion has nothing to protect against, and a buy
# may use all of it but this. creator_conviction was refused BE on nine runs in a
# row (21-25 Dec), $36-$55 short each time with $208-$213 held back; eight of the
# nine sold nothing. Its older holdings had outgrown their slots by more than half
# the cushion, and nothing resizes them.
MIN_CASH_LEFT = 0.01


def cushion_to_keep(equity: float, cash: float) -> float:
    """How much of the current cash is cushion. Buys may dip into part of it —
    see executor.cushion_for for how much a given run must leave.

    Up to CASH_CUSHION of the account, but never more than the cash that is
    actually there — the cushion is protected once built, not demanded before
    anything else may happen. See CASH_CUSHION.
    """
    return max(0.0, min(CASH_CUSHION * max(equity, 0.0), cash))


def least_cash_to_leave(equity: float) -> float:
    """The cash a run with no sale must leave after its buys. See MIN_CASH_LEFT."""
    return MIN_CASH_LEFT * max(equity, 0.0)
