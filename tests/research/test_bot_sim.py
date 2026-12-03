"""
research/lab0/bot_sim.py: a simulated broker and journal around the bots' REAL
decision code (strategies.build, executor.plan, cushion_for, fund,
risk.check_order). Nothing here stubs those; the strategies used are the
project's own.
"""
from datetime import date, datetime

import pytest

from engine.bot import executor, journal, risk
from research.lab0 import bot_sim

TODAY = date(2026, 11, 3)
NOW = datetime(2026, 11, 3, 21, 45)
HARNESS = {"target_slots": 1, "max_position_pct": 1.0, "max_orders_per_run": 5}
TOP3 = {"target_slots": 3, "max_position_pct": 0.5, "max_orders_per_run": 40}


def decide(strategy="spy_harness", **kw):
    args = dict(today=TODAY, now=NOW, config=HARNESS, cash=10_000.0, positions=[],
                open_orders=[], extras={}, journal_rows=[], run_id="sim-1")
    args.update(kw)
    return bot_sim.decide(strategy, **args)


def rows_of(n=5, score=80.0):
    return [{"ticker": f"T{i}", "rank": i, "score": score - i} for i in range(1, n + 1)]


def by(rows, **match):
    return [r for r in rows if all(r.get(k) == v for k, v in match.items())]


# --- one run -------------------------------------------------------------------

def test_an_empty_account_buys_the_book_at_the_real_sizing_rule():
    run = decide()
    (order,) = run.submitted
    assert (order.ticker, order.side) == ("SPY", "buy")
    assert order.notional == pytest.approx(risk.position_notional(10_000.0, 1, 1.0))


def test_a_submitted_order_is_journalled_in_the_shape_the_strategies_read():
    (row,) = by(decide().rows, status=journal.SUBMITTED)
    assert row["action"] == "buy" and row["ticker"] == "SPY" and row["decided_at"] == NOW
    assert row["notional"] == pytest.approx(9_500.0) and row["qty"] is None
    assert row["inputs"]["equity"] == pytest.approx(10_000.0)
    # the keys journal.recent_decisions returns, no more and no fewer
    assert set(row) == {"run_id", "strategy", "ticker", "decided_at", "action", "reason",
                        "status", "blocked_by", "qty", "notional", "filled_qty",
                        "filled_avg_price", "filled_at", "inputs", "client_order_id"}


def test_equity_is_cash_plus_what_the_positions_are_worth():
    held = [executor.Position("SPY", 10.0, 9_400.0)]
    run = decide(cash=600.0, positions=held)
    assert run.equity == pytest.approx(10_000.0)


def test_a_book_that_already_matches_writes_one_hold_row_and_no_order():
    held = [executor.Position("SPY", 10.0, 9_500.0)]
    run = decide(cash=500.0, positions=held)
    assert run.submitted == []
    (row,) = run.rows
    assert (row["action"], row["status"]) == (journal.HOLD, journal.SKIPPED)
    assert row["inputs"]["targets"] == ["SPY"]


def test_an_unfilled_order_for_the_same_name_blocks_a_second_one():
    run = decide(open_orders=[{"ticker": "SPY", "side": "buy", "notional": 9_500.0}])
    assert run.submitted == []
    (row,) = run.rows
    assert (row["status"], row["blocked_by"]) == (journal.BLOCKED, risk.PENDING_ORDER)


def test_cash_promised_to_an_unfilled_buy_cannot_be_spent_twice():
    run = decide(open_orders=[{"ticker": "QQQ", "side": "buy", "notional": 9_000.0}])
    assert run.submitted == []
    (row,) = run.rows
    assert (row["ticker"], row["blocked_by"]) == ("SPY", risk.INSUFFICIENT_CASH)
    assert run.refused == ["SPY"]


def test_an_order_already_submitted_today_is_refused_as_a_duplicate():
    first = decide()
    again = decide(journal_rows=first.rows, run_id="sim-2")
    assert again.submitted == []
    assert by(again.rows, blocked_by=risk.DUPLICATE)


def test_the_real_order_cap_stops_the_run_at_its_limit():
    config = dict(TOP3, max_orders_per_run=2)
    run = decide("composite_rebalance", config=config, extras={"rows": rows_of(), "decisions": []})
    assert [o.ticker for o in run.submitted] == ["T1", "T2"]
    assert [r["ticker"] for r in by(run.rows, blocked_by=risk.ORDER_CAP)] == ["T3"]


def test_a_strategy_that_cannot_see_its_inputs_places_nothing_and_says_why():
    run = decide("composite_rebalance", config=TOP3, extras={})
    assert run.submitted == []
    (row,) = run.rows
    assert (row["status"], row["blocked_by"]) == (journal.ERROR, risk.INSUFFICIENT_DATA)


def test_a_sale_in_the_same_run_pays_for_the_buy():
    held = [executor.Position("QQQ", 20.0, 9_800.0)]
    run = decide(cash=200.0, positions=held)
    assert [(o.ticker, o.side) for o in run.submitted] == [("QQQ", "sell"), ("SPY", "buy")]
    assert run.submitted[0].qty == 20.0


def test_the_journalled_equity_can_be_given_when_the_live_run_recorded_it():
    # Cash 11,800 with equity stated as 12,000: the buy is sized off the stated
    # equity (95% of it), and still has to fit in the cash left after the cushion.
    run = decide(cash=11_800.0, equity=12_000.0)
    assert run.submitted[0].notional == pytest.approx(11_400.0)


# --- the broker ------------------------------------------------------------------

def book_after(run, cash=10_000.0, qty=None):
    book = bot_sim.Book(cash=cash, qty=dict(qty or {}))
    book.queue(run)
    return book


def test_a_dollar_buy_fills_at_the_open_for_that_many_dollars():
    book = book_after(decide())
    fills = book.fill_at_open({"SPY": 500.0}, when=datetime(2026, 11, 4, 14, 30))
    assert book.qty["SPY"] == pytest.approx(9_500.0 / 500.0)
    assert book.cash == pytest.approx(500.0)
    assert fills[0]["price"] == 500.0


def test_cost_makes_a_buy_fill_dearer_and_a_sale_cheaper():
    book = book_after(decide())
    book.fill_at_open({"SPY": 500.0}, when=NOW, cost_bps=10.0)
    assert book.qty["SPY"] == pytest.approx(9_500.0 / (500.0 * 1.001))

    held = [executor.Position("QQQ", 20.0, 9_800.0)]
    seller = book_after(decide(cash=200.0, positions=held), cash=200.0, qty={"QQQ": 20.0})
    seller.fill_at_open({"QQQ": 490.0, "SPY": 500.0}, when=NOW, cost_bps=10.0)
    assert "QQQ" not in seller.qty
    assert seller.cost_paid == pytest.approx(20.0 * 490.0 * 0.001 + 9_500.0 * 0.001 / 1.001)


def test_a_fill_marks_its_journal_row_filled_with_what_happened():
    run = decide()
    book = book_after(run)
    when = datetime(2026, 11, 4, 14, 30)
    book.fill_at_open({"SPY": 500.0}, when=when)
    (row,) = by(run.rows, ticker="SPY")
    assert row["status"] == journal.FILLED and row["filled_at"] == when
    assert row["filled_avg_price"] == 500.0 and row["filled_qty"] == pytest.approx(19.0)


def test_an_order_with_no_opening_price_is_cancelled_not_carried():
    run = decide()
    book = book_after(run)
    fills = book.fill_at_open({}, when=NOW)
    assert fills == [] and book.queued == [] and book.cash == 10_000.0
    assert run.rows[0]["status"] == journal.CANCELLED
    assert book.cancelled == ["SPY"]


def test_positions_are_marked_at_the_prices_given():
    book = bot_sim.Book(cash=0.0, qty={"SPY": 2.0})
    (pos,) = book.positions({"SPY": 510.0})
    assert (pos.ticker, pos.qty, pos.market_value) == ("SPY", 2.0, 1_020.0)
    assert book.equity({"SPY": 510.0}) == 1_020.0


def test_a_held_name_with_no_mark_is_an_error_not_a_zero():
    book = bot_sim.Book(cash=0.0, qty={"SPY": 2.0})
    with pytest.raises(KeyError):
        book.positions({})


def test_open_orders_lists_what_is_still_queued():
    book = book_after(decide())
    assert book.open_orders() == [{"ticker": "SPY", "side": "buy", "notional": pytest.approx(9_500.0)}]


def test_recent_returns_the_newest_rows_first_up_to_the_limit():
    rows = [{"decided_at": datetime(2026, 11, d), "n": d} for d in (1, 2, 3)]
    assert [r["n"] for r in bot_sim.recent(rows, limit=2)] == [3, 2]
