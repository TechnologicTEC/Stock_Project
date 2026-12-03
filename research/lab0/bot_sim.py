"""
A simulated broker and journal around the bots' REAL decision code (WS00-BT).

What is real here, imported and called unchanged:

    strategies.build, strategies.notes        what to hold
    executor.plan                             the orders that get there
    executor.cushion_for, executor.fund       what the cash allows
    risk.check_order                          the per-order rails
    journal.client_order_id                   the idempotency key

What is simulated, and only this:

    the broker    orders queue, and fill at the next session's opening price
                  (`Book`). A dollar buy gets dollars / price shares. A sale by
                  shares gets shares x price. Cost, if any, makes a buy fill
                  dearer and a sale cheaper by that many basis points.
    the journal   a list of dicts in exactly the shape
                  engine.bot.journal.recent_decisions returns, because that is
                  what the strategies read back as their own history.

`decide` mirrors scripts/run_bot.py's `run()` from the point where the account
has been read to the point where orders are submitted, step for step and in
the same order: build, plan, notes, the unfilled-order filter, cash committed
to unfilled buys, the cushion, funding, the "nothing to do" row, then each
order through the duplicate check and the rails. What it leaves out is the I/O
around that: the kill switches, the split diagnostic, fill sync, the equity
snapshot. A run that cannot see its inputs journals the same error row and
places nothing.

Not modelled: partial fills, intraday fills, margin, dividends, corporate
actions inside the broker. The backtest script deals with prices; this module
only moves cash and shares.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime

from engine.bot import executor, journal, risk, strategies

_ROW_KEYS = ("run_id", "strategy", "ticker", "decided_at", "action", "reason", "status",
             "blocked_by", "qty", "notional", "filled_qty", "filled_avg_price", "filled_at",
             "inputs", "client_order_id")


@dataclass
class Run:
    """What one simulated run did."""
    equity: float
    rows: list[dict]                       # journal rows this run wrote, oldest first
    submitted: list[executor.Order]        # orders that cleared every rail
    refused: list[str] = field(default_factory=list)      # buys refused for cash
    held_back: list[str] = field(default_factory=list)    # waiting on an unfilled order
    error: str | None = None
    targets: list = field(default_factory=list)


def recent(rows: list[dict], limit: int = 400) -> list[dict]:
    """Journal rows newest first, as journal.recent_decisions gives them."""
    return sorted(rows, key=lambda r: r["decided_at"], reverse=True)[:limit]


def _row(run_id, strategy, now, *, action, reason, status, ticker=None, inputs=None,
         blocked_by=None, order_id=None, qty=None, notional=None) -> dict:
    return {"run_id": run_id, "strategy": strategy, "ticker": (ticker or None) and ticker.upper(),
            "decided_at": now, "action": action, "reason": reason, "status": status,
            "blocked_by": blocked_by, "qty": qty, "notional": notional, "filled_qty": None,
            "filled_avg_price": None, "filled_at": None, "inputs": inputs,
            "client_order_id": order_id}


def decide(strategy: str, *, today: date, now: datetime, config: dict, cash: float,
           positions: list[executor.Position], open_orders: list[dict], extras: dict,
           journal_rows: list[dict], run_id: str, equity: float | None = None) -> Run:
    """One run's decisions, by the real code. `open_orders` are the broker's
    unfilled orders as {"ticker", "side", "notional"}. `journal_rows` is the
    strategy's journal so far (any order); only its submitted and filled rows
    are read here, for the duplicate check. `equity` defaults to cash plus the
    positions' value, which is what the broker reports."""
    if equity is None:
        equity = float(cash) + sum(p.market_value for p in positions)
    rows: list[dict] = []

    def note(**kw):
        rows.append(_row(run_id, strategy, now, **kw))

    try:
        ctx = strategies.Context(strategy=strategy, equity=equity, cash=cash, config=config,
                                 today=today, positions=tuple(positions), extras=extras)
        targets = strategies.build(strategy, ctx)
    except strategies.StrategyDataError as exc:
        note(action=journal.SKIP, reason=str(exc), status=journal.ERROR,
             blocked_by=risk.INSUFFICIENT_DATA)
        return Run(equity=equity, rows=rows, submitted=[], error=str(exc))

    orders = executor.plan(targets, positions, equity=equity)

    for n in strategies.notes(strategy, ctx):
        note(ticker=n.get("ticker"), action=n.get("action") or journal.SKIP,
             reason=n.get("reason") or "Declined.", status=n.get("status") or journal.BLOCKED,
             blocked_by=n.get("blocked_by", risk.LIQUIDITY), inputs=n)

    pending = {o["ticker"].upper() for o in open_orders}
    held_back = [o for o in orders if o.ticker.upper() in pending]
    for order in held_back:
        note(ticker=order.ticker, action=order.side, status=journal.BLOCKED,
             blocked_by=risk.PENDING_ORDER, qty=order.qty, notional=order.notional,
             reason=f"An order for {order.ticker} is still unfilled; not stacking another "
                    "on top of it.")
    orders = [o for o in orders if o.ticker.upper() not in pending]

    committed = sum(float(o["notional"]) for o in open_orders
                    if o["side"] == "buy" and o.get("notional") is not None)
    cash_now = cash - committed
    keep = executor.cushion_for(orders, equity=equity, cash=cash_now)
    orders, short = executor.fund(orders, positions, cash=cash_now, keep=keep)
    for gap in short:
        note(ticker=gap.order.ticker, action=gap.order.side, status=journal.BLOCKED,
             blocked_by=risk.INSUFFICIENT_CASH, notional=gap.order.notional,
             reason=f"Not enough cash: ${gap.order.notional:,.2f} wanted, "
                    f"${gap.available:,.2f} available.")

    if not orders and not held_back and not short:
        note(action=journal.HOLD, status=journal.SKIPPED,
             reason="Book already matches the target inside the rebalance band.",
             inputs={"targets": [t.ticker for t in targets], "equity": equity})

    acted = {r["client_order_id"] for r in journal_rows
             if r.get("client_order_id") and r["status"] in (journal.SUBMITTED, journal.FILLED)}
    submitted: list[executor.Order] = []
    for order in orders:
        order_id = journal.client_order_id(strategy, order.ticker, order.side, today)
        if order_id in acted:
            note(ticker=order.ticker, action=order.side, status=journal.BLOCKED,
                 blocked_by=risk.DUPLICATE, order_id=order_id,
                 reason=f"Already submitted today as {order_id}.")
            continue
        if order.notional is not None:
            blocked = risk.check_order(notional=order.notional, equity=equity, config=config,
                                       orders_this_run=len(submitted))
            if blocked:
                note(ticker=order.ticker, action=order.side, status=journal.BLOCKED,
                     blocked_by=blocked.rail, order_id=order_id, notional=order.notional,
                     reason=blocked.reason)
                continue
        note(ticker=order.ticker, action=order.side, status=journal.SUBMITTED,
             order_id=order_id, qty=order.qty, notional=order.notional, reason=order.reason,
             inputs={"equity": equity})
        acted.add(order_id)
        submitted.append(order)

    return Run(equity=equity, rows=rows, submitted=submitted,
               refused=[g.order.ticker for g in short],
               held_back=[o.ticker for o in held_back], targets=list(targets))


@dataclass
class Book:
    """A paper account: cash, shares, and orders waiting for the next open."""
    cash: float
    qty: dict = field(default_factory=dict)
    queued: list = field(default_factory=list)        # (Order, its journal row)
    cancelled: list = field(default_factory=list)
    cost_paid: float = 0.0
    traded: float = 0.0

    def positions(self, marks: dict) -> list[executor.Position]:
        """Holdings valued at `marks`. A held name with no mark raises KeyError:
        valuing it at zero would look like a loss and trigger trades."""
        return [executor.Position(ticker=t, qty=q, market_value=q * float(marks[t]))
                for t, q in sorted(self.qty.items()) if q]

    def equity(self, marks: dict) -> float:
        return self.cash + sum(p.market_value for p in self.positions(marks))

    def open_orders(self) -> list[dict]:
        return [{"ticker": o.ticker, "side": o.side, "notional": o.notional}
                for o, _row_ in self.queued]

    def queue(self, run: Run) -> None:
        """Take a run's submitted orders, each tied to its journal row."""
        waiting = [r for r in run.rows if r["status"] == journal.SUBMITTED]
        for order in run.submitted:
            row = next(r for r in waiting
                       if r["ticker"] == order.ticker.upper() and r["action"] == order.side)
            waiting.remove(row)
            self.queued.append((order, row))

    def fill_at_open(self, opens: dict, *, when: datetime, cost_bps: float = 0.0) -> list[dict]:
        """Fill every queued order at its opening price. An order whose name has
        no opening price that session is cancelled (a DAY order that never
        filled), recorded, and not carried to the next day."""
        cost = cost_bps / 1e4
        fills = []
        queued, self.queued = self.queued, []
        for order, row in queued:
            ticker = order.ticker.upper()
            price = opens.get(ticker)
            if not price:
                row["status"] = journal.CANCELLED
                self.cancelled.append(ticker)
                continue
            price = float(price)
            if order.side == "buy":
                paid = price * (1.0 + cost)
                shares = float(order.notional) / paid
                self.qty[ticker] = self.qty.get(ticker, 0.0) + shares
                self.cash -= float(order.notional)
                dollars, this_cost = float(order.notional), shares * price * cost
            else:
                got = price * (1.0 - cost)
                held = self.qty.get(ticker, 0.0)
                shares = min(held, float(order.qty) if order.qty is not None
                             else float(order.notional) / price)
                self.qty[ticker] = held - shares
                if self.qty[ticker] <= 1e-9:
                    del self.qty[ticker]
                self.cash += shares * got
                dollars, this_cost = shares * price, shares * price * cost
            self.cost_paid += this_cost
            self.traded += dollars
            row.update(status=journal.FILLED, filled_qty=shares, filled_avg_price=price,
                       filled_at=when)
            fills.append({"ticker": ticker, "side": order.side, "shares": shares, "price": price,
                          "dollars": dollars, "cost": this_cost})
        return fills
