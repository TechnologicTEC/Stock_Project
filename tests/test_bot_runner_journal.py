"""
scripts/run_bot.py — what the runner writes to the journal.

These tests exist because a unit test of the helper was not enough. The rule
"a dry run must not change what a live run does" was covered by feeding a
DRY_RUN-status row straight to `screener_common.run_dates` — which asserted the
assumption rather than the behaviour. The runner actually wrote its
"book already matches" row as SKIPPED regardless of dry-run mode, so a dry run
counted as a real run and armed creator_conviction's entry watermark. It was
caught by running the thing against production, not by the suite.

So these drive `run_bot.run()` end to end against fakes and assert on the rows
that come out, which is the only level at which that bug is visible.
"""
import importlib.util
from datetime import date, datetime, timezone
from pathlib import Path
from unittest.mock import patch

import pytest

from engine.bot import journal, risk
from engine.bot.executor import Target
from engine.bot.strategies import screener_common as common

_SPEC = importlib.util.spec_from_file_location(
    "run_bot", Path(__file__).resolve().parent.parent / "scripts" / "run_bot.py")
run_bot = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(run_bot)

PAPER_URL = "https://paper-api.alpaca.markets"


class _Account:
    equity = 10_000.0
    cash = 10_000.0
    last_equity = 10_000.0
    status = "ACTIVE"
    trading_blocked = False


class _Client:
    def __init__(self, open_orders=()):
        self._base_url = PAPER_URL
        self._sandbox = True
        self._open_orders = list(open_orders)
        self.submitted = []

    def get_account(self):
        return _Account()

    def get_all_positions(self):
        return []

    def get_orders(self, filter=None):        # noqa: A002 — alpaca-py's kwarg name
        return self._open_orders

    def submit_order(self, req):
        self.submitted.append(req)
        return type("O", (), {"id": "fake-1"})()


CONFIG = {"strategy": "spy_harness", "key_env_prefix": "ALPACA_TEST",
          "target_slots": 1, "max_position_pct": 1.0, "max_orders_per_run": 5,
          "starting_equity": 10_000.0, "enabled": True, "killed": False}


@pytest.fixture
def recorded(monkeypatch):
    """Capture journal rows instead of writing them."""
    rows = []
    monkeypatch.setattr(journal, "record", lambda **kw: rows.append(kw))
    monkeypatch.setattr(journal, "snapshot_equity", lambda *a, **k: None)
    monkeypatch.setattr(journal, "already_acted", lambda _id: False)
    monkeypatch.setattr(journal, "get_config", lambda _s: dict(CONFIG))
    monkeypatch.setattr(run_bot, "init_db", lambda: None)
    monkeypatch.setattr(run_bot.journal, "record", lambda **kw: rows.append(kw))
    monkeypatch.setattr(run_bot.journal, "snapshot_equity", lambda *a, **k: None)
    monkeypatch.setattr(run_bot.journal, "get_config", lambda _s: dict(CONFIG))
    monkeypatch.setattr(run_bot, "_benchmark_equity", lambda *a, **k: None)
    monkeypatch.setattr(risk, "trading_enabled", lambda: True)
    return rows


def _run(rows, *, dry_run, targets=(), notes=(), open_orders=(), client=None,
         pre_market=False, now=None, synced=None):
    """`synced`, if given, collects the kwargs of each official-equity sync."""
    client = client or _Client(open_orders=open_orders)

    def _sync(strategy, config, client_, now_, **kw):
        if synced is not None:
            synced.append({"now": now_, **kw})

    with patch.object(run_bot.accounts, "clients_for", return_value=(client, None)), \
         patch.object(run_bot.accounts, "assert_paper", lambda _c: None), \
         patch.object(run_bot.strategies, "prepare", return_value={}), \
         patch.object(run_bot.strategies, "build", return_value=list(targets)), \
         patch.object(run_bot.strategies, "notes", return_value=list(notes)), \
         patch.object(run_bot, "_check_unapplied_splits", lambda *a, **k: None), \
         patch.object(run_bot, "_log_price_freshness", lambda *a, **k: None), \
         patch.object(run_bot, "_sync_official_equity", _sync):
        code = run_bot.run("spy_harness", dry_run=dry_run, pre_market=pre_market, now=now)
    return code, client


def _as_decisions(rows):
    """Journal kwargs -> the dict shape screener_common reads back."""
    import datetime as dt
    return [{"decided_at": dt.datetime(2026, 9, 1), "ticker": r.get("ticker"),
             "action": r.get("action"), "status": r.get("status"),
             "blocked_by": r.get("blocked_by")} for r in rows]


class _Ctx:
    def __init__(self, decisions):
        self.today = date(2026, 9, 1)
        self.extras = {"decisions": decisions}


# --------------------------------------------------------------------------
# The bug: a dry run that trades nothing must not look like a run.
# --------------------------------------------------------------------------

def test_a_dry_run_with_nothing_to_do_is_not_recorded_as_a_run(recorded):
    """The regression. This row used to be written as SKIPPED, which counts as
    a real run and arms creator_conviction's entry watermark — so `--dry-run`
    silently decided what a later live run would buy."""
    code, _ = _run(recorded, dry_run=True)
    assert code == 0
    assert [r["status"] for r in recorded] == [journal.DRY_RUN]
    assert common.run_dates(_Ctx(_as_decisions(recorded))) == []


def test_the_same_run_live_does_count_as_a_run(recorded):
    _run(recorded, dry_run=False)
    assert [r["status"] for r in recorded] == [journal.SKIPPED]
    assert common.run_dates(_Ctx(_as_decisions(recorded))) != []


def test_a_dry_run_that_declines_a_name_is_not_recorded_as_a_run(recorded):
    note = {"ticker": "FEED", "code": "penny", "reason": "too cheap"}
    _run(recorded, dry_run=True, notes=[note])
    assert {r["status"] for r in recorded} == {journal.DRY_RUN}
    assert common.run_dates(_Ctx(_as_decisions(recorded))) == []


def test_a_live_run_that_declines_a_name_records_the_liquidity_rail(recorded):
    note = {"ticker": "FEED", "code": "penny", "reason": "too cheap"}
    _run(recorded, dry_run=False, notes=[note])
    declined = [r for r in recorded if r.get("blocked_by") == risk.LIQUIDITY]
    assert len(declined) == 1
    assert declined[0]["ticker"] == "FEED"
    assert declined[0]["status"] == journal.BLOCKED


def test_a_dry_run_held_back_by_a_pending_order_is_not_recorded_as_a_run(recorded):
    class _Open:
        symbol = "SPY"

    targets = [Target(ticker="SPY", notional=10_000.0, reason="test")]
    _run(recorded, dry_run=True, targets=targets, open_orders=[_Open()])
    assert {r["status"] for r in recorded} == {journal.DRY_RUN}
    assert common.run_dates(_Ctx(_as_decisions(recorded))) == []


def test_a_dry_run_never_reaches_the_broker(recorded):
    targets = [Target(ticker="SPY", notional=10_000.0, reason="test")]
    _, client = _run(recorded, dry_run=True, targets=targets)
    assert client.submitted == []
    assert {r["status"] for r in recorded} == {journal.DRY_RUN}


def test_no_row_a_dry_run_writes_ever_counts_as_a_run(recorded):
    """The general property, rather than one case at a time: whatever path a
    dry run takes, `run_dates` must stay empty."""
    class _Open:
        symbol = "SPY"

    for targets, notes, orders in (
        ((), (), ()),
        ((Target(ticker="SPY", notional=10_000.0, reason="t"),), (), ()),
        ((Target(ticker="SPY", notional=10_000.0, reason="t"),), (), (_Open(),)),
        ((), ({"ticker": "FEED", "code": "penny", "reason": "r"},), ()),
    ):
        rows = []
        recorded.clear()
        _run(recorded, dry_run=True, targets=targets, notes=notes, open_orders=orders)
        rows.extend(recorded)
        assert rows, "a dry run should still journal something"
        assert common.run_dates(_Ctx(_as_decisions(rows))) == [], rows


# --------------------------------------------------------------------------
# Cash. The book is sized as shares of equity; the account pays in dollars.
# --------------------------------------------------------------------------

def _account_with(cash):
    class _Poor(_Client):
        def get_account(self):
            a = _Account()
            a.cash = cash
            return a
    return _Poor()


def test_the_runner_refuses_a_buy_the_cash_does_not_fully_cover(recorded):
    """creator_conviction, 24 Sep 2026: $2,526.59 of AMD ordered against
    $2,212.85 of cash, and the account ended the day $313.74 overdrawn. Since
    28 Sep the order is not placed at all — not cut down, not borrowed for."""
    client = _account_with(2_212.85)
    targets = [Target(ticker="AMD", notional=2_526.59, reason="conviction")]
    _run(recorded, dry_run=False, targets=targets, client=client)

    assert client.submitted == []
    blocked = [r for r in recorded if r.get("blocked_by") == risk.INSUFFICIENT_CASH]
    assert len(blocked) == 1 and blocked[0]["notional"] == pytest.approx(2_526.59)


def test_the_runner_places_a_buy_the_cash_covers_beyond_the_cushion(recorded):
    """$10,000 account: $500 of the cash is the cushion, so $3,100 leaves $2,600."""
    client = _account_with(3_100.00)
    targets = [Target(ticker="AMD", notional=2_526.59, reason="conviction")]
    _run(recorded, dry_run=False, targets=targets, client=client)
    assert len(client.submitted) == 1
    assert float(client.submitted[0].notional) == pytest.approx(2_526.59)


def test_a_buy_that_would_leave_under_one_percent_waits_and_says_why(recorded):
    """$2,600 of cash covers the $2,526.59, but would leave $73.41 of a $10,000
    account. With no sale in the run a buy may use the whole cushion, and at least
    1% ($100) stays (risk.MIN_CASH_LEFT, the owner, 26 Dec 2026). Refused, and the
    journal says what is held back rather than implying the money isn't there."""
    client = _account_with(2_600.00)
    targets = [Target(ticker="AMD", notional=2_526.59, reason="conviction")]
    _run(recorded, dry_run=False, targets=targets, client=client)
    assert client.submitted == []
    row = next(r for r in recorded if r.get("blocked_by") == risk.INSUFFICIENT_CASH)
    assert "$2,500.00 available" in row["reason"]
    assert "$100.00 more is held back as the cash cushion" in row["reason"]


def test_a_buy_with_no_sale_beside_it_may_use_most_of_the_cushion(recorded):
    """$2,650 of cash: the buy spends $376.59 of the $500 cushion, more than the
    half it could use before 26 Dec 2026, and leaves $123.41, over 1%."""
    client = _account_with(2_650.00)
    targets = [Target(ticker="AMD", notional=2_526.59, reason="conviction")]
    _run(recorded, dry_run=False, targets=targets, client=client)
    assert [getattr(o, "symbol", None) for o in client.submitted] == ["AMD"]
    assert not [r for r in recorded if r.get("blocked_by") == risk.INSUFFICIENT_CASH]


def test_the_runner_journals_a_buy_it_cannot_afford_at_all(recorded):
    client = _account_with(-313.70)
    targets = [Target(ticker="AMD", notional=2_526.59, reason="conviction")]
    _run(recorded, dry_run=False, targets=targets, client=client)

    assert client.submitted == []
    blocked = [r for r in recorded if r.get("blocked_by") == risk.INSUFFICIENT_CASH]
    assert len(blocked) == 1
    assert blocked[0]["ticker"] == "AMD" and blocked[0]["status"] == journal.BLOCKED
    # And it must not ALSO claim the book already matched the target — the two
    # rows would contradict each other about what happened.
    assert [r for r in recorded if r.get("action") == journal.HOLD] == []


def test_a_queued_buy_is_not_spent_twice_by_the_next_run(recorded):
    """Alpaca's cash only moves when an order fills. The evening run queued META
    with the last $1,282.77; the morning run lands before the open, sees the same
    $1,500 of cash, and has AMZN next in line. Buying it would spend the META
    money again — both fill at the open and the account goes $1,065 overdrawn."""
    class _Queued:
        symbol = "META"
        side = type("Side", (), {"value": "buy"})()
        notional = "1282.77"

    client = _account_with(1_500.00)
    client._open_orders = [_Queued()]
    targets = [Target(ticker="META", notional=1_282.77, reason="queued last night"),
               Target(ticker="AMZN", notional=1_282.77, reason="next in line")]
    _run(recorded, dry_run=False, targets=targets, client=client)

    assert client.submitted == []
    blocked = {r["ticker"]: r["blocked_by"] for r in recorded if r.get("blocked_by")}
    assert blocked == {"META": risk.PENDING_ORDER, "AMZN": risk.INSUFFICIENT_CASH}


def test_one_percent_must_be_left_after_a_buy_still_waiting_to_fill(recorded):
    """BE ($1,000) was queued by an earlier run and hasn't filled, so the $2,100 of
    cash still counts it. MU fits the $1,100 that is really free, and leaves $100,
    exactly 1%. With $1 less it is refused: the queued buy is spent money."""
    class _Queued:
        symbol = "BE"
        side = type("Side", (), {"value": "buy"})()
        notional = "1000.00"

    targets = [Target(ticker="BE", notional=1_000.0, reason="queued"),
               Target(ticker="MU", notional=1_000.0, reason="next in line")]
    client = _account_with(2_100.00)
    client._open_orders = [_Queued()]
    _run(recorded, dry_run=False, targets=targets, client=client)
    assert [o.symbol for o in client.submitted] == ["MU"]

    recorded.clear()
    client = _account_with(2_099.00)
    client._open_orders = [_Queued()]
    _run(recorded, dry_run=False, targets=targets, client=client)
    assert client.submitted == []
    blocked = {r["ticker"]: r["blocked_by"] for r in recorded if r.get("blocked_by")}
    assert blocked == {"BE": risk.PENDING_ORDER, "MU": risk.INSUFFICIENT_CASH}


def test_a_dry_run_shows_the_refusal_without_reaching_the_broker(recorded):
    """A preview that ignored cash would promise an order the live run won't place.
    Without the journal assertion this passes whether or not the runner checks
    cash at all, because a dry run never submits anything."""
    client = _account_with(2_212.85)
    targets = [Target(ticker="AMD", notional=2_526.59, reason="conviction")]
    _run(recorded, dry_run=True, targets=targets, client=client)
    assert client.submitted == []
    assert {r["status"] for r in recorded} == {journal.DRY_RUN}
    assert [r["blocked_by"] for r in recorded if r.get("ticker") == "AMD"] == [
        risk.INSUFFICIENT_CASH]


# --------------------------------------------------------------------------
# Price-cache freshness. The bot is scheduled 15 min after warm-cache, but
# GitHub's scheduled workflows have run 23 min to 8 HOURS late — so that
# ordering is an assumption, and a stale read has to be visible.
# --------------------------------------------------------------------------

def _utc(d, hour, minute=0):
    return datetime(d.year, d.month, d.day, hour, minute, tzinfo=timezone.utc)


def _freshness_log(bars, today=date(2026, 9, 1), now=None):      # a Tuesday
    """`now` defaults to after that day's close — the morning (NZ) run."""
    lines = []
    with patch("engine.cache.get_closes_for", return_value=bars), \
         patch.object(run_bot, "_log", lines.append):
        run_bot._log_price_freshness(today, now or _utc(today, 22))
    return " ".join(lines)


def test_a_current_cache_says_so_plainly():
    out = _freshness_log({"SPY": [(date(2026, 8, 31), 600.0), (date(2026, 9, 1), 601.0)]})
    assert "current" in out
    assert "may not have run" not in out


def test_a_stale_cache_names_the_age_and_the_likely_cause():
    """golden_cross would compute its 50/200 cross from yesterday's closes and
    nothing would say so.

    Counted in SESSIONS: Friday 28 Aug to Tuesday 1 Sep is four calendar days
    but only two missed closes, and the number worth printing is how many the
    strategies are actually behind.
    """
    out = _freshness_log({"SPY": [(date(2026, 8, 28), 600.0)]})       # a Friday
    assert "2026-08-28" in out and "2 session(s) behind" in out
    assert "warm-cache may not have run yet" in out


def test_no_bars_at_all_is_reported_rather_than_assumed_fresh():
    assert "no recent SPY bars" in _freshness_log({})


def test_a_failing_freshness_check_never_breaks_the_run():
    """It is a diagnostic. A missing bar is already handled by each strategy's
    own StrategyDataError."""
    lines = []
    with patch("engine.cache.get_closes_for", side_effect=RuntimeError("pooler down")), \
         patch.object(run_bot, "_log", lines.append):
        run_bot._log_price_freshness(date(2026, 9, 1))
    assert "freshness unknown" in " ".join(lines)


# --------------------------------------------------------------------------
# Waiting for warm-cache. On 30 Sep, 2 Oct, 13 Oct and 23 Oct the bot started
# before warm-cache had finished (both are scheduled 15 minutes apart and GitHub
# starts both hours late), and decided on the previous day's closes. The fix
# waits for the marker warm-cache writes when it finishes — the value itself,
# not the schedule that was meant to imply it.
# --------------------------------------------------------------------------

def _wait(marker_sessions, *, session=date(2026, 9, 1), timeout_minutes=3):
    """Drive _wait_for_warm_cache with the marker read returning each item of
    `marker_sessions` in turn (None = never written). Returns (waited, log, sleeps)."""
    reads = iter(marker_sessions)
    lines, sleeps = [], []

    def _get(key, ttl_seconds=None):
        value = next(reads, marker_sessions[-1] if marker_sessions else None)
        return None if value is None else {"session": value.isoformat()}

    with patch("engine.cache.get_value", _get), patch.object(run_bot, "_log", lines.append):
        waited = run_bot._wait_for_warm_cache(session, timeout_minutes=timeout_minutes,
                                              sleep=sleeps.append)
    return waited, " ".join(lines), sleeps


def test_no_wait_when_warm_cache_has_already_finished_the_session():
    waited, out, sleeps = _wait([date(2026, 9, 1)])
    assert waited is True and sleeps == []


def test_it_waits_until_warm_cache_marks_the_session_done():
    waited, out, sleeps = _wait([date(2026, 8, 31), date(2026, 8, 31), date(2026, 9, 1)])
    assert waited is True and len(sleeps) == 2
    assert "warm-cache finished" in out


def test_it_goes_ahead_after_the_timeout_and_says_so():
    """A failed warm-cache must not stop the bot trading — it only costs fresh closes."""
    waited, out, sleeps = _wait([None], timeout_minutes=3)
    assert waited is False and len(sleeps) == 3
    assert "going ahead" in out


def test_an_unreadable_marker_never_breaks_the_run():
    lines = []
    with patch("engine.cache.get_value", side_effect=RuntimeError("pooler down")),          patch.object(run_bot, "_log", lines.append):
        assert run_bot._wait_for_warm_cache(date(2026, 9, 1), sleep=lambda s: None) is False


@pytest.mark.parametrize("dry_run, pre_market, waits", [
    (False, False, True),      # the morning run — the one that raced warm-cache
    (False, True, False),      # pre-market: warm-cache finished hours earlier
    (True, False, False),      # a manual rehearsal must not sit for 40 minutes
])
def test_only_the_live_after_close_run_waits(recorded, dry_run, pre_market, waits):
    seen = []
    with patch.object(run_bot, "_log_price_freshness",
                      lambda *a, **k: seen.append(k.get("wait"))):
        client = _Client()
        with patch.object(run_bot.accounts, "clients_for", return_value=(client, None)),              patch.object(run_bot.accounts, "assert_paper", lambda _c: None),              patch.object(run_bot.strategies, "prepare", return_value={}),              patch.object(run_bot.strategies, "build", return_value=[]),              patch.object(run_bot.strategies, "notes", return_value=[]),              patch.object(run_bot, "_check_unapplied_splits", lambda *a, **k: None),              patch.object(run_bot, "_sync_official_equity", lambda *a, **k: None):
            run_bot.run("spy_harness", dry_run=dry_run, pre_market=pre_market,
                        now=_utc(date(2026, 9, 1), 22))
    assert seen == [waits]


# --------------------------------------------------------------------------
# Freshness across the weekend.
#
# The schedule moved from Mon-Fri UTC to Sun-Thu, so the bot now runs on a day
# with no close of its own. Friday's bar IS the newest data then, and a
# calendar-day count called that two days stale on every Sunday run — a warning
# that fires every week is one nobody reads.
# --------------------------------------------------------------------------

def test_fridays_close_is_current_on_a_sunday_run():
    out = _freshness_log({"SPY": [(date(2026, 9, 11), 600.0)]},      # Friday
                         today=date(2026, 9, 13))                    # Sunday
    assert "current" in out
    assert "may not have run" not in out


def test_fridays_close_is_stale_once_monday_has_closed():
    """The same bar, one day later, is genuinely a session behind."""
    out = _freshness_log({"SPY": [(date(2026, 9, 11), 600.0)]},      # Friday
                         today=date(2026, 9, 14))                    # Monday
    assert "1 session(s) behind" in out


def test_sessions_behind_ignores_weekends_entirely():
    friday, sunday = date(2026, 9, 11), date(2026, 9, 13)
    assert run_bot.sessions_behind(friday, friday) == 0
    assert run_bot.sessions_behind(friday, date(2026, 9, 12)) == 0    # Saturday
    assert run_bot.sessions_behind(friday, sunday) == 0
    assert run_bot.sessions_behind(friday, date(2026, 9, 14)) == 1    # Monday
    assert run_bot.sessions_behind(friday, date(2026, 9, 18)) == 5    # the next Friday


# --------------------------------------------------------------------------
# Which session a run is recording.
#
# Monday 14 Sep's run was scheduled 21:45 UTC and landed at 00:00 on the 15th.
# `date.today()` said Tuesday, so Monday's close was saved as Tuesday's — and
# Tuesday's own run overwrote it. Monday is simply absent from every curve.
# Runs land between 23:30 and 00:00, so that was a coin flip every night.
# --------------------------------------------------------------------------

MON, TUE, FRI, SAT, SUN = (date(2026, 9, 14), date(2026, 9, 15), date(2026, 9, 11),
                           date(2026, 9, 12), date(2026, 9, 13))


@pytest.mark.parametrize("now, expected, why", [
    (_utc(MON, 21, 45), MON, "an on-time after-close run records its own day"),
    (_utc(TUE, 0, 0),   MON, "THE BUG: past midnight, it is still Monday's close"),
    (_utc(TUE, 2, 30),  MON, "however late it lands before the next bell"),
    (_utc(SUN, 23, 59), FRI, "Sunday's run records Friday, not Sunday"),
    (_utc(TUE, 8, 30),  MON, "the pre-market run: Tuesday has not traded yet"),
    (_utc(MON, 8, 30),  FRI, "Monday before the bell looks back over the weekend"),
    (_utc(SAT, 12, 0),  FRI, "Saturday has no session"),
    (_utc(MON, 20, 30), FRI, "20:30 UTC may still be trading in EST, so not yet"),
])
def test_latest_closed_session(now, expected, why):
    assert run_bot.latest_closed_session(now) == expected, why


def test_an_evening_run_reading_yesterdays_close_is_current():
    """The one that proves the helper is not redundant.

    At 08:30 UTC on a Tuesday, Tuesday is a weekday. A count running up to
    TODAY would call Monday's bar a session behind and print "warm-cache may
    not have run" on every pre-market run — for a close that cannot exist yet.
    """
    out = _freshness_log({"SPY": [(MON, 600.0)]}, today=TUE, now=_utc(TUE, 8, 30))
    assert "current" in out
    assert "may not have run" not in out
    # ...and the date-only count really would have got it wrong:
    assert run_bot.sessions_behind(MON, TUE) == 1


@pytest.fixture
def snapshots(recorded, monkeypatch):
    """Capture equity snapshots instead of discarding them."""
    calls = []
    monkeypatch.setattr(run_bot.journal, "snapshot_equity",
                        lambda strategy, **kw: calls.append(kw))
    return calls


def test_a_dry_run_records_no_snapshot(recorded, snapshots):
    """The snapshot is an upsert on the session's date: a dry run would
    overwrite a session already settled to the official close, or set a new
    strategy's first date. Both kinds of dry run, after the close and pre-market."""
    _run(recorded, dry_run=True, now=_utc(MON, 21, 45))
    _run(recorded, dry_run=True, pre_market=True, now=_utc(TUE, 8, 30))
    assert snapshots == []
    _run(recorded, dry_run=False, now=_utc(MON, 21, 45))
    assert [s["day"] for s in snapshots] == [MON]


def test_a_run_that_crosses_midnight_records_the_session_it_measured(recorded, snapshots):
    _run(recorded, dry_run=False, now=_utc(TUE, 0, 0))
    assert [s["day"] for s in snapshots] == [MON]


def test_sundays_run_records_fridays_session(recorded, snapshots):
    """Friday was being recorded twice — once dated Friday, once Sunday."""
    _run(recorded, dry_run=False, now=_utc(SUN, 23, 59))
    assert [s["day"] for s in snapshots] == [FRI]


def test_the_pre_market_run_records_no_snapshot(recorded, snapshots):
    """No session has closed since the morning run recorded one. Writing here
    would overwrite Monday's close with a figure taken twelve hours later."""
    code, _ = _run(recorded, dry_run=False, pre_market=True, now=_utc(TUE, 8, 30))
    assert code == 0
    assert snapshots == []


def test_the_pre_market_run_still_trades(recorded, snapshots):
    """Skipping the snapshot is the ONLY difference — the whole point of the
    run is to place the order that a mid-afternoon mention calls for."""
    target = Target(ticker="NVTS", notional=2_500.0, reason="creator conviction")
    _, client = _run(recorded, dry_run=False, pre_market=True,
                     now=_utc(TUE, 8, 30), targets=[target])
    assert [o.symbol for o in client.submitted] == ["NVTS"]
    assert snapshots == []


def test_an_after_close_run_still_records_one(recorded, snapshots):
    _run(recorded, dry_run=False, now=_utc(MON, 21, 45))
    assert [s["day"] for s in snapshots] == [MON]


def test_the_workflow_and_the_runner_agree_on_the_pre_market_schedule():
    """The run step spots the pre-market run by comparing against the cron
    string itself, so the two copies must be identical. Edit one without the
    other and every evening run would silently start writing snapshots.

    Read with a regex rather than PyYAML, which parses the `on:` key as True.
    """
    import re

    text = (Path(__file__).resolve().parent.parent
            / ".github" / "workflows" / "trade-bot.yml").read_text(encoding="utf-8")
    crons = re.findall(r'^\s*-\s*cron:\s*"([^"]+)"', text, re.MULTILINE)
    matched = re.findall(r"\(github\.event\.schedule \|\| inputs\.slot\) == '([^']+)'", text)

    assert len(crons) == 2, crons
    assert len(matched) == 1, matched
    assert matched[0] in crons, f"run step checks {matched[0]!r}; schedules are {crons}"
    assert matched[0] != "45 21 * * 0-4", "the after-close run must not be the pre-market one"
    assert "--pre-market" in text


# --------------------------------------------------------------------------
# Syncing to the broker's official close.
#
# The post-close run reads equity at ~7:30pm New York, in after-hours trading,
# so every point it recorded was slightly off — golden_cross by $43 on 16 Sep.
# Both runs now reconcile settled sessions with the broker's own daily record.
# --------------------------------------------------------------------------

def test_every_live_run_syncs_after_its_own_work(recorded, snapshots):
    synced = []
    _run(recorded, dry_run=False, now=_utc(MON, 21, 45), synced=synced)
    _run(recorded, dry_run=False, pre_market=True, now=_utc(TUE, 8, 30), synced=synced)
    assert len(synced) == 2
    # The post-close run still writes its provisional reading; the pre-market
    # run still writes none of its own.
    assert [s["day"] for s in snapshots] == [MON]


def test_a_dry_run_is_passed_through_so_the_sync_can_skip_it(recorded, snapshots):
    synced = []
    _run(recorded, dry_run=True, now=_utc(MON, 21, 45), synced=synced)
    assert synced and synced[0]["dry_run"] is True


class _SyncClient:
    """The two broker reads the sync makes, honouring the dates asked for.

    The history behaves as Alpaca's was measured to on 26 Oct 2026: with no
    end it returns one month from the start (its default period), and with an
    end it returns everything up to the day before it. A fake that returned
    every point regardless hid exactly that for a month."""

    def __init__(self, official, sessions, *, fail=False):
        self.official, self.sessions, self.fail = official, sessions, fail

    def get_portfolio_history(self, req):
        if self.fail:
            raise RuntimeError("portfolio history down")
        start = req.start.date()
        stop = req.end.date() if req.end else date(start.year, start.month + 1, start.day)
        days = [d for d in sorted(self.official) if start <= d < stop]
        # 20:00 New York is 00:00 UTC the next day — the broker's own stamping.
        stamps = [int(datetime(d.year, d.month, d.day, tzinfo=timezone.utc).timestamp()) + 86_400
                  for d in days]
        return type("H", (), {"timestamp": stamps, "equity": [self.official[d] for d in days]})()

    def get_calendar(self, req):
        return [type("C", (), {"date": d})() for d in sorted(self.sessions)
                if req.start <= d <= req.end]


@pytest.fixture
def curve(monkeypatch):
    """An in-memory snapshot table behind the journal functions the sync uses."""
    table = {}

    def snapshot(strategy, *, equity, cash, positions_count=0, benchmark_equity=None, day=None):
        table[day] = {"date": day, "equity": equity, "cash": cash,
                      "positions_count": positions_count, "benchmark_equity": benchmark_equity}

    monkeypatch.setattr(run_bot.journal, "equity_curve",
                        lambda s: [table[d] for d in sorted(table)])
    monkeypatch.setattr(run_bot.journal, "snapshot_equity", snapshot)
    monkeypatch.setattr(run_bot.journal, "set_official_equity",
                        lambda s, d, e: table[d].__setitem__("equity", e) or True)
    monkeypatch.setattr(run_bot.journal, "delete_snapshot",
                        lambda s, d: table.pop(d, None) is not None)
    monkeypatch.setattr(run_bot, "_benchmark_equity", lambda *a, **k: 10_000.0)
    monkeypatch.setattr(run_bot, "_log", lambda _m: None)
    return table


def _seed(table, rows):
    for day, equity in rows.items():
        table[day] = {"date": day, "equity": equity, "cash": 25.0,
                      "positions_count": 1, "benchmark_equity": 10_000.0}


def test_the_sync_repairs_all_three_kinds_of_damage(curve):
    fri, labor, tue8 = date(2026, 9, 4), date(2026, 9, 7), date(2026, 9, 8)
    _seed(curve, {fri: 10_109.07, labor: 10_109.07, tue8: 10_060.00})   # MON missing
    official = {fri: 10_109.07, tue8: 10_053.55, MON: 9_986.87, TUE: 9_941.06}
    client = _SyncClient(official, {fri, tue8, MON, TUE})

    run_bot._sync_official_equity("golden_cross", dict(CONFIG), client,
                                  _utc(date(2026, 9, 16), 10, 30))

    assert sorted(curve) == [fri, tue8, MON, TUE]            # Labor Day gone
    assert curve[tue8]["equity"] == 10_053.55                 # after-hours -> close
    assert curve[MON]["equity"] == 9_986.87                   # filled in...
    assert curve[MON]["cash"] == 25.0                         # ...carrying cash forward
    assert curve[MON]["positions_count"] == 1


def test_the_sync_never_touches_todays_provisional_reading(curve):
    """At 7:52pm New York on the 15th the day is not settled."""
    _seed(curve, {MON: 9_986.87, TUE: 9_952.09})
    client = _SyncClient({MON: 9_986.87, TUE: 9_941.06}, {MON, TUE})
    run_bot._sync_official_equity("golden_cross", dict(CONFIG), client, _utc(TUE, 23, 52))
    assert curve[TUE]["equity"] == 9_952.09


def test_the_pre_market_run_is_the_one_that_settles_it(curve):
    _seed(curve, {MON: 9_986.87, TUE: 9_952.09})
    client = _SyncClient({MON: 9_986.87, TUE: 9_941.06}, {MON, TUE, date(2026, 9, 16)})
    run_bot._sync_official_equity("golden_cross", dict(CONFIG), client,
                                  _utc(date(2026, 9, 16), 10, 30))
    assert curve[TUE]["equity"] == 9_941.06


def test_the_sync_is_skipped_on_a_dry_run(curve):
    _seed(curve, {MON: 1.0})
    client = _SyncClient({MON: 9_986.87}, {MON})
    run_bot._sync_official_equity("golden_cross", dict(CONFIG), client,
                                  _utc(TUE, 10, 30), dry_run=True)
    assert curve[MON]["equity"] == 1.0


def test_the_sync_reaches_sessions_more_than_a_month_after_the_start(curve):
    """Every October 2026 session kept its after-hours reading — golden_cross
    $34 high on 21 Oct — because the sync only ever saw September."""
    sep1, oct21, oct22 = date(2026, 9, 1), date(2026, 10, 21), date(2026, 10, 22)
    _seed(curve, {sep1: 10_000.00, oct21: 10_113.27})
    official = {sep1: 10_000.00, oct21: 10_147.13, oct22: 10_027.29}
    client = _SyncClient(official, set(official))
    run_bot._sync_official_equity("golden_cross", dict(CONFIG), client,
                                  _utc(date(2026, 10, 23), 13, 41))
    assert curve[oct21]["equity"] == 10_147.13
    assert curve[oct22]["equity"] == 10_027.29                # and the gap filled


def test_the_sync_repairs_a_stale_spy_line(monkeypatch):
    """The real journal and price cache, not stand-ins. 22 Oct 2026 was stored
    with 21 Oct's SPY close (the run read the cache a minute before warm-cache
    wrote the new bar); by the next run the bar is there, so the line is fixed."""
    from engine import cache, price_history

    monkeypatch.setattr(run_bot, "_log", lambda _m: None)
    sep1, oct21, oct22 = date(2026, 9, 1), date(2026, 10, 21), date(2026, 10, 22)
    for day, equity, bench in [(sep1, 10_000.00, 10_000.00), (oct21, 10_147.13, 10_148.47),
                               (oct22, 10_027.29, 10_148.47)]:
        journal.snapshot_equity("golden_cross", equity=equity, cash=0.0, positions_count=1,
                                benchmark_equity=bench, day=day)
    cache.save_price_bars("SPY", price_history.canonical_source(), [
        {"date": d, "open": c, "high": c, "low": c, "close": c, "volume": 1}
        for d, c in [(sep1, 761.78), (oct21, 773.09), (oct22, 763.96)]])

    official = {sep1: 10_000.00, oct21: 10_147.13, oct22: 10_027.29}
    run_bot._sync_official_equity("golden_cross", dict(CONFIG), _SyncClient(official, set(official)),
                                  _utc(date(2026, 10, 23), 13, 41))

    line = {r["date"]: r["benchmark_equity"] for r in journal.equity_curve("golden_cross")}
    assert line[oct22] == pytest.approx(10_000 * 763.96 / 761.78)       # $10,028.62
    assert line[oct21] == 10_148.47 and line[sep1] == 10_000.00         # already right


def test_a_failing_broker_never_breaks_the_run(curve):
    _seed(curve, {MON: 9_986.87})
    client = _SyncClient({}, set(), fail=True)
    run_bot._sync_official_equity("golden_cross", dict(CONFIG), client, _utc(TUE, 10, 30))
    assert curve[MON]["equity"] == 9_986.87                   # untouched, no exception


# --------------------------------------------------------------------------
# The 1 Oct 2026 rebalance that never happened.
#
# top_decile_long held APH through a split Alpaca's paper account ignored, so
# every run journals a note about it — BEFORE prepare() reads the history. The
# monthly gate asked "has anything run this month?", saw that note, and held
# the September book. The runner tests above stub the split check out, which is
# why none of them could see it. This one runs the real check, the real
# strategy and the real history read, on the first of the month.
# --------------------------------------------------------------------------

OCT_1 = date(2026, 10, 1)


class _Oct1(date):
    @classmethod
    def today(cls):
        return OCT_1


class _HeldClient(_Client):
    def __init__(self, held):
        super().__init__()
        self._held = held

    def get_all_positions(self):
        return [type("P", (), {"symbol": t, "qty": 1.0, "market_value": 190.0})()
                for t in self._held]


def _september(held):
    """A month that rebalanced on the 1st, then held: a snapshot row, hold rows."""
    import datetime as dt
    from engine.bot import decile_spread
    snap = {"decided_at": dt.datetime(2026, 9, 1, 14, 28), "status": journal.SKIPPED,
            "action": journal.HOLD, "ticker": None, "blocked_by": None,
            "inputs": {decile_spread.SNAPSHOT_KEY: {"as_of": "2026-09-01",
                                                    "top": list(held), "bottom": []}}}
    holds = [{"decided_at": dt.datetime(2026, 9, d, 0, 50), "status": journal.SKIPPED,
              "action": journal.HOLD, "ticker": None, "blocked_by": None, "inputs": None}
             for d in range(2, 31)]
    return list(reversed([snap] + holds))           # newest first, like the journal


def _first_of_the_month(recorded, monkeypatch, *, history):
    import datetime as dt
    from engine.bot import corporate_actions, live

    held = ["APH"] + [f"OLD{i:02d}" for i in range(1, 50)]      # 50 names
    rows = [{"ticker": f"N{i:03d}", "rank": i, "score": 90 - i * 0.1}
            for i in range(1, 504)]                            # none of them held

    config = {**CONFIG, "strategy": "top_decile_long", "target_slots": 50,
              "max_position_pct": 0.20, "max_orders_per_run": 110}
    monkeypatch.setattr(run_bot.journal, "get_config", lambda _s: dict(config))
    monkeypatch.setattr(run_bot, "date_", _Oct1)

    # The split note, produced by the real detector from broker-shaped inputs.
    monkeypatch.setattr(live, "account_view", lambda _p: {"available": True, "positions": [
        {"ticker": "APH", "qty": 1.268, "avg_entry_price": 157.70, "current_price": 78.0}]})
    monkeypatch.setattr(corporate_actions, "fetch_splits", lambda *a, **k: {
        "APH": [{"ex_date": date(2026, 9, 3), "old_rate": 1, "new_rate": 2}]})
    monkeypatch.setattr(journal, "fills", lambda _s: [])

    # The history prepare() reads: last month, plus whatever this run has
    # already written — which is the whole point.
    def recent(_strategy, _limit=50):
        this_run = [{"decided_at": dt.datetime(2026, 10, 1, 0, 51), "inputs": r.get("inputs"),
                     **{k: r.get(k) for k in ("ticker", "action", "status", "blocked_by")}}
                    for r in reversed(recorded)]
        return this_run + history
    monkeypatch.setattr(journal, "recent_decisions", recent)
    monkeypatch.setattr("engine.screener.load_leaderboard",
                        lambda universe="sp500": {"rows": rows, "generated_at": "2026-09-27"})

    client = _HeldClient(held)
    with patch.object(run_bot.accounts, "clients_for", return_value=(client, None)), \
         patch.object(run_bot.accounts, "assert_paper", lambda _c: None), \
         patch.object(run_bot, "_log_price_freshness", lambda *a, **k: None), \
         patch.object(run_bot, "_sync_official_equity", lambda *a, **k: None):
        code = run_bot.run("top_decile_long", dry_run=False,
                           now=datetime(2026, 10, 1, 0, 51, tzinfo=timezone.utc))
    return code, client


def test_a_split_note_does_not_cost_the_month_its_rebalance(recorded, monkeypatch):
    code, client = _first_of_the_month(recorded, monkeypatch,
                                       history=_september(["APH"]))
    assert code == 0
    blocked = [r.get("blocked_by") for r in recorded]
    assert risk.UNAPPLIED_SPLIT in blocked, "the split note should still be written"

    from engine.bot import decile_spread
    snapshots = [r for r in recorded if decile_spread.SNAPSHOT_KEY in (r.get("inputs") or {})]
    assert len(snapshots) == 1, "a rebalance records its decile snapshot"
    sold = {r["ticker"] for r in recorded
            if r.get("action") == journal.SELL and r.get("status") == journal.SUBMITTED}
    assert "OLD01" in sold and "APH" in sold, "the September book is closed out"


def test_a_month_that_only_held_still_rebalances_on_the_next_run(recorded, monkeypatch):
    """What production looked like on 2 Oct: two October runs had already held
    (and journalled hold rows), but neither recorded a decile snapshot. The
    next run must rebalance now, not wait for November."""
    import datetime as dt
    held_in_october = [{"decided_at": dt.datetime(2026, 10, 1, h, 0), "status": journal.SKIPPED,
                        "action": journal.HOLD, "ticker": None, "blocked_by": None,
                        "inputs": {"targets": ["APH"], "equity": 9500.0}}
                       for h in (15, 0)]
    _first_of_the_month(recorded, monkeypatch,
                        history=held_in_october + _september(["APH"]))
    from engine.bot import decile_spread
    assert any(decile_spread.SNAPSHOT_KEY in (r.get("inputs") or {}) for r in recorded)


def test_once_the_month_is_rebalanced_the_next_run_holds(recorded, monkeypatch):
    import datetime as dt
    from engine.bot import decile_spread
    october = [{"decided_at": dt.datetime(2026, 10, 1, 0, 51), "status": journal.SKIPPED,
                "action": journal.HOLD, "ticker": None, "blocked_by": None,
                "inputs": {decile_spread.SNAPSHOT_KEY: {"as_of": "2026-10-01",
                                                        "top": [], "bottom": []}}}]
    _, client = _first_of_the_month(recorded, monkeypatch,
                                    history=october + _september(["APH"]))
    assert client.submitted == []
    assert not any(decile_spread.SNAPSHOT_KEY in (r.get("inputs") or {}) for r in recorded)


# --------------------------------------------------------------------------
# Class shares through a whole run. The bot thinks in BRK-B; Alpaca holds and
# reports BRK.B. If the two ever met unconverted, a held BRK.B would read as
# "not in the target book" and be sold.
# --------------------------------------------------------------------------

class _DotClient(_Client):
    def __init__(self, held=()):
        super().__init__()
        self._held = held

    def get_all_positions(self):
        return [type("P", (), {"symbol": s, "qty": 20.0, "market_value": 10_000.0})()
                for s in self._held]


def test_a_held_class_share_is_not_sold_as_missing_from_the_book(recorded):
    client = _DotClient(held=["BRK.B"])
    targets = [Target(ticker="BRK-B", notional=10_000.0, reason="t")]
    _run(recorded, dry_run=False, targets=targets, client=client)
    assert client.submitted == []
    assert not [r for r in recorded if r.get("action") == journal.SELL]


def test_a_class_share_is_ordered_in_alpacas_spelling_and_journalled_in_ours(recorded):
    client = _DotClient()
    targets = [Target(ticker="BRK-B", notional=5_000.0, reason="t")]
    _run(recorded, dry_run=False, targets=targets, client=client)
    assert [req.symbol for req in client.submitted] == ["BRK.B"]
    assert [r["ticker"] for r in recorded if r.get("action") == journal.BUY] == ["BRK-B"]


def test_an_open_class_share_order_holds_back_another_one(recorded):
    class _Open:
        symbol = "BRK.B"

    client = _DotClient()
    client._open_orders = [_Open()]
    targets = [Target(ticker="BRK-B", notional=5_000.0, reason="t")]
    _run(recorded, dry_run=False, targets=targets, client=client)
    assert client.submitted == []
    assert [r.get("blocked_by") for r in recorded] == [risk.PENDING_ORDER]



def test_a_failing_spy_line_repair_is_logged_on_its_own(curve, monkeypatch):
    """The official-close corrections are written before the SPY line is read; a
    failure in the second step must not make the log claim the first never ran."""
    logs = []
    monkeypatch.setattr(run_bot, "_log", logs.append)

    def boom(*a, **k):
        raise RuntimeError("pooler timeout")
    monkeypatch.setattr("engine.cache.get_closes_for", boom)
    _seed(curve, {MON: 9_986.87, TUE: 9_952.09})
    client = _SyncClient({MON: 9_986.87, TUE: 9_941.06}, {MON, TUE, date(2026, 9, 16)})
    run_bot._sync_official_equity("golden_cross", dict(CONFIG), client, _utc(date(2026, 9, 16), 10, 30))
    assert curve[TUE]["equity"] == 9_941.06
    text = " ".join(logs)
    assert "1 corrected to the official close" in text
    assert "SPY line: unavailable (RuntimeError: pooler timeout)" in text
    assert "equity sync: unavailable" not in text


def test_the_saturday_cron_is_the_one_that_screens_the_sp400():
    """SCREEN_UNIVERSE compares github.event.schedule with a literal; it has to be
    the Saturday cron line exactly, or the S&P 400 ranking silently stops
    refreshing and every bot run falls back to the S&P 500 alone."""
    import re
    text = (Path(__file__).resolve().parent.parent / ".github" / "workflows"
            / "screen-leaderboard.yml").read_text(encoding="utf-8")
    crons = re.findall(r'cron:\s*"([^"]+)"', text)
    picked = re.search(r"\(github\.event\.schedule \|\| inputs\.slot\) == '([^']+)' && 'sp400'", text).group(1)
    assert picked in crons and picked.split()[-1] == "6"
    assert len(crons) == 2 and picked != crons[0]


def test_the_leaderboard_runs_are_titled_after_the_list_they_screen():
    """The run title is how the Actions list says which index a run screened.
    It has to pick the S&P 400 on the same cron line SCREEN_UNIVERSE does."""
    import re
    text = (Path(__file__).resolve().parent.parent / ".github" / "workflows"
            / "screen-leaderboard.yml").read_text(encoding="utf-8")
    title = re.search(r"^run-name: >-\n((?:  .*\n)+)", text, re.MULTILINE).group(1)
    titled = re.search(r"\(github\.event\.schedule \|\| inputs\.slot\) == '([^']+)'", title).group(1)
    screened = re.search(r"\(github\.event\.schedule \|\| inputs\.slot\) == '([^']+)' && 'sp400'", text).group(1)
    assert titled == screened
    assert "inputs.universe == 'sp400'" in title
    assert "'S&P 400 leaderboard" in title and "'S&P 500 leaderboard'" in title



def test_the_bot_page_schedule_matches_both_crons():
    """The page computes "next scheduled run" from its own copy of the two
    schedules; it used to assume Mon-Fri at 21:45 and missed the pre-market run."""
    import importlib.util
    import re

    text = (Path(__file__).resolve().parent.parent
            / ".github" / "workflows" / "trade-bot.yml").read_text(encoding="utf-8")
    crons = set(re.findall(r'^\s*-\s*cron:\s*"([^"]+)"', text, re.MULTILINE))
    page = (Path(__file__).resolve().parent.parent / "app" / "pages" / "11_bot.py").read_text(
        encoding="utf-8")

    def cron_of(name):
        hour, minute, days = re.search(rf"{name} = \((\d+), (\d+), \(([^)]*)\)\)", page).groups()
        cron_days = sorted((int(d) + 1) % 7 for d in days.split(","))   # Mon=0 -> cron Mon=1
        lo, hi = cron_days[0], cron_days[-1]
        assert cron_days == list(range(lo, hi + 1)), cron_days
        return f"{int(minute)} {int(hour)} * * {lo}-{hi}"

    assert {cron_of("AFTER_CLOSE_RUN"), cron_of("PRE_MARKET_RUN")} == crons
