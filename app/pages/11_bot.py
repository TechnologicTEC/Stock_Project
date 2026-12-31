"""
Trading Bot — the automated sibling of the Paper Trading page.

Five strategies, each trading its own $10k Alpaca **paper** account on a daily
GitHub Actions cron. This page never trades: it reads what the bot did and gives
you one control, the per-strategy Stop.

Comparison on top, per-strategy detail in tabs underneath. That layout follows
from the question you actually open this to answer — "which one is winning, and
why" — which is a comparison, and would become a clicking exercise if the five
strategies lived on five pages.

Two things it deliberately refuses to do:

  * **It won't rank on a few weeks of data.** The banner computes the standard
    error on an annualised Sharpe at the current sample size, which is presently
    several times any difference in the table. The leaderboard is a
    scoreboard-in-progress, and the page says so in numbers rather than in a
    disclaimer.
  * **It won't fall over without Alpaca credentials.** Every column that matters
    is read from the database, which the bot writes on each run. The live
    position detail is additive: it needs the strategy's key pair in this
    environment (GitHub Actions, .env locally, and the Space's secrets since
    28 Oct 2026 — the owner only), and its absence costs one panel rather than
    the page.
"""
import html
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

import plotly.graph_objects as go
import streamlit as st

from app import _bot_panels, _cache, _theme
from app._auth import demo_banner, gate
from db.session import init_db
from engine import auth
from engine.bot import journal, performance, risk
from engine.bot import positions as bot_positions
from engine.bot import strategies as bot_strategies
from engine.time_utils import nz_time

st.set_page_config(page_title="Trading Bot — Investment Co-Pilot", page_icon="📊", layout="wide")
_theme.apply()
init_db()
identity = gate("bot")   # open to the guest demo since 3 Dec 2026, read-only (see demo_banner)
# Friends may watch; only the owner may stop or resume a strategy. They are
# the owner's paper accounts, and Resume arms an autonomous trader.
can_control = identity.role == auth.OWNER

BENCHMARK_LABEL = "SPY buy & hold"
SPY_LINE_NOTE = (
    "This SPY line is price-only and starts at the 1 Sep close. On a total-return basis from the "
    "31 Aug close, SPY returned -3.41% over the same period, against -2.98% shown. "
    "(Both figures are to 1 Dec 2026.)"
)
# Both runs in .github/workflows/trade-bot.yml, as (hour, minute, weekdays) in
# UTC with Monday = 0. Must match the two cron lines; a test checks they do.
AFTER_CLOSE_RUN = (21, 45, (6, 0, 1, 2, 3))   # "45 21 * * 0-4": Sun-Thu
PRE_MARKET_RUN = (12, 30, (0, 1, 2, 3, 4))    # "30 12 * * 1-5": Mon-Fri
JOURNAL_LIMIT = 400                          # per strategy, for the trade count and reasons


# --------------------------------------------------------------------------
# Formatting helpers. Every one of them renders None as an em dash rather than
# as 0 — "no data yet" and "zero" are different answers and the page must not
# blur them.
# --------------------------------------------------------------------------

def _money(v, dp: int = 0) -> str:
    """The sign goes OUTSIDE the dollar sign — "-$4.02", not "$-4.02". Cosmetic
    everywhere else on the page, but the holdings table now puts a signed dollar
    P&L under every percentage, so it appears on every row."""
    if v is None:
        return "—"
    return f"{'-' if v < 0 else ''}${abs(v):,.{dp}f}"


def _tidy_pct(v: float) -> str:
    """A percentage with a decimal only where it earns one: 5% and 6.7%, not
    "5.0%" beside "6.7%"."""
    return f"{v:.1%}".replace(".0%", "%")


def _pct(v, dp: int = 1) -> str:
    return f"{v * 100:.{dp}f}%" if v is not None else "—"


def _signed_pct(v, dp: int = 1) -> str:
    return f"{v * 100:+.{dp}f}%" if v is not None else "—"


def _num(v, dp: int = 2) -> str:
    return f"{v:,.{dp}f}" if v is not None else "—"


def _cls(v) -> str:
    """up/down/dim classes for a signed number."""
    if v is None:
        return "dim"
    return "up" if v > 0 else "down" if v < 0 else ""


def _esc(text) -> str:
    return html.escape(str(text if text is not None else ""))


def _sparkline(values: list[float], *, color: str, dashed: bool = False) -> str:
    """A 70x20 inline SVG of one equity curve, for the comparison table.

    Flat or single-point series render as a straight midline rather than as
    nothing — an account that hasn't moved should look like an account that
    hasn't moved, not like a missing cell.
    """
    if not values:
        return '<span class="dim">—</span>'
    lo, hi = min(values), max(values)
    span = (hi - lo) or 1.0
    step = 70 / max(1, len(values) - 1) if len(values) > 1 else 70
    points = " ".join(
        f"{i * step:.1f},{18 - (v - lo) / span * 16:.1f}" for i, v in enumerate(values)
    ) if len(values) > 1 else "0,10 70,10"
    dash = ' stroke-dasharray="2 2"' if dashed else ""
    return (
        f'<svg width="70" height="20" viewBox="0 0 70 20" fill="none" aria-hidden="true">'
        f'<polyline points="{points}" stroke="{color}" stroke-width="1.3"{dash} '
        f'stroke-linejoin="round"/></svg>'
    )


def _next_scheduled_run(now: datetime) -> tuple[datetime, str]:
    """The next scheduled run after `now` and which one it is — computed from
    the two crons in trade-bot.yml rather than written as a sentence, so it
    can't drift out of date on the page. This used to assume one run on
    weekdays; the after-close run is Sunday-Thursday (UTC) and there is a
    pre-market run Monday-Friday."""
    best = None
    for (hour, minute, days), kind in ((AFTER_CLOSE_RUN, "after-close run"),
                                       (PRE_MARKET_RUN, "pre-market run")):
        target = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
        if target <= now:
            target += timedelta(days=1)
        while target.weekday() not in days:
            target += timedelta(days=1)
        if best is None or target < best[0]:
            best = (target, kind)
    return best


# The Supabase timer starts runs on time, but its backup (GitHub's own schedule)
# has started them up to ~10 h late, so a slot this
# recent with no decision since it is still coming, not missed.
RUN_LATE_WINDOW = timedelta(hours=12)


def _due_run(now: datetime, last_decided: datetime | None) -> tuple[datetime, str] | None:
    """The scheduled run whose time has passed but which hasn't run yet, if any.

    `_next_scheduled_run` only looks forward, so for the hours GitHub sits on a
    run it named tomorrow's slot as "next" while tonight's was still to come
    (3 Nov 2026: 7pm NZ, the 5:30pm pre-market run not yet started, and the page
    said Wed 10:45am). `last_decided` is naive UTC, as the journal stores it."""
    latest = None
    for (hour, minute, days), kind in ((AFTER_CLOSE_RUN, "after-close run"),
                                       (PRE_MARKET_RUN, "pre-market run")):
        slot = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
        if slot > now:
            slot -= timedelta(days=1)
        while slot.weekday() not in days:
            slot -= timedelta(days=1)
        if latest is None or slot > latest[0]:
            latest = (slot, kind)
    slot, _kind = latest
    if now - slot > RUN_LATE_WINDOW:
        return None
    if last_decided is not None and last_decided.replace(tzinfo=timezone.utc) >= slot:
        return None
    return latest


def _days_live(first_date, now: datetime) -> int | None:
    """Calendar days since the strategy's first recorded session (the owner, 3 Nov
    2026: "days live" means days, not the count of trading sessions)."""
    if first_date is None:
        return None
    return (now.date() - first_date).days


_STATUS_BADGE = {
    journal.FILLED: "sb", journal.SUBMITTED: "b",
    journal.BLOCKED: "s", journal.ERROR: "s",
    journal.SKIPPED: "h", journal.DRY_RUN: "faint",
    journal.CANCELLED: "faint",     # reached the broker, pulled before it filled
}


def _status_badge(status: str) -> str:
    return _theme.badge_html(status or "—", _STATUS_BADGE.get(status, "h"))


# --------------------------------------------------------------------------
# The stat strip — six numbers in one band, replacing six metric cards.
# --------------------------------------------------------------------------

def _stat(key: str, value: str, *, cls: str = "", se: str | None = None) -> str:
    """One cell. `value` and `se` are pre-formatted HTML, `key` is escaped."""
    se_html = f' <span class="se">{se}</span>' if se else ""
    return (f'<div class="st"><span class="k">{_esc(key)}</span>'
            f'<span class="v {cls}">{value}{se_html}</span></div>')


def _strip(*cells: str) -> None:
    st.markdown(f'<div class="cp-strip">{"".join(c for c in cells if c)}</div>',
                unsafe_allow_html=True)


# Above this many slots the pips stop being countable and become a texture —
# 50 of them wrap to five rows and say less than the bar they replaced. The
# threshold is where "how many are filled" is still answerable at a glance.
MAX_PIPS = 30


def _slots_cell(held: int, slots: int) -> str:
    """One pip per slot where they can be counted, the old bar where they can't."""
    if slots and slots <= MAX_PIPS:
        pips = "".join(f'<i class="cp-pip{" f" if i < held else ""}"></i>' for i in range(slots))
        inner = f'<div class="cp-pips">{pips}</div>'
    else:
        fill = min(100.0, (held / slots * 100.0) if slots else 0.0)
        inner = (f'<span class="cp-wbar" style="width:150px">'
                 f'<i style="width:{fill:.0f}%"></i></span>')
    return ('<div class="cp-slots"><div>'
            '<span class="k" style="font-family:var(--cp-mono);font-size:9.5px;'
            'letter-spacing:.13em;text-transform:uppercase;color:var(--cp-muted);'
            'display:block;margin-bottom:5px">Slots</span>'
            f'{inner}</div></div>')


# --------------------------------------------------------------------------
# The holdings table. Columns appear only when some row can fill them: a
# strategy with no ranking behind it (golden cross, creator conviction) would
# otherwise carry a Score column of em dashes, and a book rebuilt from the
# journal has no intraday move to report.
# --------------------------------------------------------------------------

# The buy reason is history, kept short so it never outweighs the line above
# it; the whole text rides along as the tooltip. Creator's buy reasons carry a
# liquidity sentence and run past 250 characters.
BOUGHT_REASON_CHARS = 110


def _why_cell(r: dict) -> str:
    """Why it's held now, then — smaller, underneath — why it was bought.

    The first line is the strategy's own rule applied today
    (`strategies.why_held`), so it says what the next run will do. The second
    is the journalled reason on the buy that opened the holding: true when it
    was written and dated so, never passed off as current.
    """
    now = _esc(r.get("reason") or "—")
    bought = r.get("bought_reason")
    if not bought:
        return now
    since = r.get("since")
    label = f"Bought {since:%d %b}" if since else "Bought"
    short = bought if len(bought) <= BOUGHT_REASON_CHARS else (
        bought[:BOUGHT_REASON_CHARS].rsplit(" ", 1)[0] + "…")
    return (f'{now}<span class="sub" style="margin-top:4px" title="{_esc(bought)}">'
            f'{label}: {_esc(short)}</span>')


def _positions_table(rows: list[dict]) -> str:
    has_today = any(r.get("change_today_pct") is not None for r in rows)
    has_score = any(r.get("score") is not None for r in rows)
    has_reason = any(r.get("reason") or r.get("bought_reason") for r in rows)
    has_held = any(r.get("days_held") is not None for r in rows)

    head = ['<th>Holding</th>', '<th class="num">Value</th>', '<th class="num">P&amp;L</th>']
    if has_today:
        head.append(f'<th class="num">{_theme.move_label()}</th>')
    head.append('<th class="num">Weight</th>')
    head.append('<th class="num">Shares</th>')
    head.append('<th class="num">Entry &rarr; now</th>')
    if has_held:
        head.append('<th class="num">Held</th>')
    if has_score:
        head.append('<th class="num">Score</th>')
    if has_reason:
        head.append("<th>Why it's held</th>")

    body = []
    for r in rows:
        name = r.get("name")
        weight = r.get("weight")
        cells = [
            f'<td><span class="tick">{_esc(r["ticker"])}</span>'
            + (' <span class="cp-badge faint">ordered</span>' if r.get("pending") else "")
            + (f'<span class="sub">{_esc(name)}</span>' if name else "")
            + "</td>",
            f'<td class="num big">{_money(r.get("market_value"), 2)}</td>',
            f'<td class="num {_cls(r.get("unrealized_pl"))}">'
            f'{_signed_pct(r.get("unrealized_plpc"), 2)}'
            f'<span class="sub {_cls(r.get("unrealized_pl"))}">'
            f'{_money(r.get("unrealized_pl"), 2)}</span></td>',
        ]
        if has_today:
            cells.append(f'<td class="num {_cls(r.get("change_today_pct"))}">'
                         f'{_signed_pct(r.get("change_today_pct"), 1)}</td>')
        # The weight bar is scaled to a QUARTER of the book, not to 100%: at
        # 50 slots every position is 2% and a bar scaled to the whole book would
        # be one pixel on every row, encoding nothing.
        bar = (f'<div class="cp-wbar" style="display:block;width:54px;margin-top:5px">'
               f'<i style="width:{min(100.0, weight * 400):.0f}%"></i></div>'
               ) if weight is not None else ""
        cells.append(f'<td class="num dim">{_pct(weight, 1)}{bar}</td>')
        cells.append(f'<td class="num dim">{_num(r.get("qty"), 4)}</td>')
        cells.append(f'<td class="num dim">{_money(r.get("avg_entry_price"), 2)} &rarr; '
                     f'{_money(r.get("current_price"), 2)}</td>')
        if has_held:
            days = r.get("days_held")
            cells.append(f'<td class="num dim">{days}d</td>' if days is not None
                         else '<td class="num dim">—</td>')
        if has_score:
            score, rank = r.get("score"), r.get("rank")
            if score is None:
                cells.append('<td class="num dim">—</td>')
            else:
                rank_html = f'<span class="sub">rank {rank}</span>' if rank else ""
                cells.append(f'<td class="num">{_theme.badge_html(f"{score:.1f}", "sb")}'
                             f"{rank_html}</td>")
        if has_reason:
            cells.append(f'<td class="dim" style="max-width:230px;font-size:12px">'
                         f'{_why_cell(r)}</td>')
        body.append(f"<tr>{''.join(cells)}</tr>")

    return ('<div class="cp-scroll"><table class="cp-table"><thead><tr>'
            f'{"".join(head)}</tr></thead><tbody>{"".join(body)}</tbody></table></div>')


def _open_orders_html(orders: list[dict]) -> str:
    """The broker's open orders, under the live holdings. An after-close order
    is not a position until the next open, so without this the live book shows
    the account as if the run had done nothing. "" when there are none."""
    if not orders:
        return ""
    rows = []
    for o in sorted(orders, key=lambda o: (o.get("side") != "sell", o.get("ticker") or "")):
        side = (o.get("side") or "").lower()
        amount = (_money(o["notional"], 2) if o.get("notional") is not None
                  else f'{_num(o.get("qty"), 4)} shares')
        if o.get("status") == "partially_filled":
            # The filled part is already in the holdings above; the amount is the whole order.
            amount += ' <span class="sub">part filled</span>'
        rows.append(f'<tr><td class="{"down" if side == "sell" else "up"}">{_esc(side.title())}</td>'
                    f'<td><span class="tick">{_esc(o.get("ticker") or "")}</span></td>'
                    f'<td class="num">{amount}</td></tr>')
    return ('<p class="cp-foot" style="margin-top:12px"><b>Orders waiting to fill.</b> Placed at '
            "the broker but not traded yet. Market orders only fill while the US market is "
            "open, so these go through at the next open and the holdings above change then."
            '</p><div class="cp-scroll"><table class="cp-table"><thead><tr><th>Order</th>'
            '<th>Stock</th><th class="num">Amount</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div>')


def _view_error(view: dict) -> str:
    """Why the live view is missing, for the reader. The runner's message says
    "add them as GitHub secrets", which is right for the bot and wrong here: the
    keys are in place, they just aren't lent to this sign-in (only the owner's)."""
    if view.get("missing_keys"):
        return ("Live positions need this strategy's Alpaca key pair, and only the owner's "
                "sign-in can read it here — so this is the journal's version.")
    return view.get("error") or ""


def _orders_error_html(view: dict) -> str:
    """Say when the order read failed — otherwise it looks exactly like 'no orders'."""
    error = view.get("orders_error")
    return (f'<p class="cp-foot">Orders waiting to fill could not be read: {_esc(error)}</p>'
            if error else "")


def _orders_clause(orders: list[dict]) -> str:
    n = len(orders or ())
    return f" · {n} order{'s' if n != 1 else ''} waiting to fill" if n else ""


def _last_run_summary(decisions: list[dict]) -> str:
    """What the newest run did, in one line — so a COLLAPSED journal still
    answers the daily question. Hiding the panel must not hide the fact that it
    ran, or the fold saves pixels by costing information."""
    if not decisions:
        return "no runs yet"
    newest = decisions[0]
    run = [d for d in decisions if d.get("run_id") == newest.get("run_id")]
    traded = [d for d in run if d["status"] in (journal.SUBMITTED, journal.FILLED)]
    buys = sum(1 for d in traded if (d.get("action") or "").lower() == "buy")
    sells = len(traded) - buys
    blocked = sum(1 for d in run if d["status"] in (journal.BLOCKED, journal.ERROR))

    did = []
    if buys:
        did.append(f"{buys} buy{'s' if buys != 1 else ''}")
    if sells:
        did.append(f"{sells} sell{'s' if sells != 1 else ''}")
    if blocked:
        did.append(f"{blocked} blocked")
    return (f"last run {nz_time(newest['decided_at'])} · "
            + (", ".join(did) if did else "nothing to do"))


# --------------------------------------------------------------------------
# Gather. One pass over the strategies; everything below reads from `rows`.
# --------------------------------------------------------------------------

_theme.page_header(
    "Trading Bot",
    eyebrow="Execution",
    sub="Autonomous paper trading · one Alpaca account per strategy · after each close, "
        "plus a pre-market run",
)
st.caption(
    "Personal, educational tool — not financial advice. Every account here is **paper money** "
    "(Alpaca's paper endpoint, asserted before each order). This page is read-only apart from the "
    "owner's per-strategy **Stop**; the bot itself runs on a GitHub Actions schedule, not from this "
    "browser."
)
demo_banner()      # for a guest: read-only, and the Stop and Resume controls are the owner's alone

configs = _cache.bot_configs()

if not configs:
    _theme.panel(
        "No strategies configured",
        '<p class="cp-note">Nothing has been seeded into <code>bot_config</code> yet. Run '
        "<code>python scripts/seed_bot_config.py</code> to register the strategies, then run "
        "<code>python scripts/run_bot.py --strategy &lt;name&gt; --dry-run</code> to see what one "
        "would do.</p>",
    )
    st.stop()

# Two switched-on bots on one account. The runner refuses both (rail
# shared_account) and the job goes red; without this the page showed them as armed.
for clash in risk.account_clashes(configs):
    st.error(
        "**" + " and ".join(f"`{name}`" for name in clash) + " share one Alpaca account. Neither is trading.** "
        "Both are switched on in `bot_config` with the same keys, so each run is refused until one of them "
        "is switched off. Their positions are untouched.",
        icon="⛔",
    )

_NO_VIEW = {"available": False, "error": None, "missing_keys": False, "equity": None, "cash": None,
            "status": None, "positions": [], "open_orders": [], "orders_error": None}

rows = []
for cfg in configs:
    name = cfg["strategy"]
    curve = _cache.bot_equity_curve(name)
    decisions = _cache.bot_decisions(name, JOURNAL_LIMIT)
    # Counted from the FULL trade history, not the JOURNAL_LIMIT window above:
    # top_decile_long passed 400 rows in October and adds ~110 a rebalance, so
    # counting the window would quietly drop its oldest trades from the total.
    # journal.fills is every submitted or filled order, which is what a trade is.
    trades = len(_cache.bot_fills(name))
    rows.append({
        "config": cfg,
        "name": name,
        "label": bot_strategies.label(name),
        "curve": curve,
        "decisions": decisions,
        # Fetched once here and reused by the tab below — same cached call.
        # SLOTS and CASH are present-tense questions and have to be answered
        # from the broker, not from the last snapshot. The snapshot is written
        # the moment a run finishes submitting, which is BEFORE its orders
        # fill: after the close they queue until the next open, and on an
        # intraday run they are still filling. Reading it as "slots filled now"
        # showed 9 of 15 while the account actually held all 15.
        # A disabled strategy has no account of its own to read: the retired SPY
        # harness shares golden cross's key pair, so its tab showed golden
        # cross's live position as its own.
        "view": (_cache.bot_account_view(cfg.get("key_env_prefix") or "") if cfg.get("enabled")
                 else dict(_NO_VIEW)),
        "summary": performance.summarise(
            curve, starting_equity=cfg.get("starting_equity"), trades=trades),
    })

rows.sort(key=lambda r: (r["summary"]["total_return"] is None,
                         -(r["summary"]["total_return"] or 0.0)))

# The SPY row is built from whichever strategy has been running longest — its
# `benchmark_equity` series IS SPY buy-and-hold from that strategy's inception,
# anchored by the bot on the same date. Any shorter strategy's benchmark is the
# same series over a later window, so the longest one is the honest choice.
_bench_source = max(
    (r for r in rows if any(p.get("benchmark_equity") is not None for p in r["curve"])),
    key=lambda r: len(r["curve"]),
    default=None,
)
bench_curve = [p for p in (_bench_source["curve"] if _bench_source else [])
               if p.get("benchmark_equity") is not None]
bench_values = [float(p["benchmark_equity"]) for p in bench_curve]
bench_summary = performance.summarise(
    [{"date": p["date"], "equity": p["benchmark_equity"]} for p in bench_curve]
) if bench_curve else None


# --------------------------------------------------------------------------
# Run status + the global stop
# --------------------------------------------------------------------------

now = datetime.now(timezone.utc)
last_decided = max((d["decided_at"] for r in rows for d in r["decisions"][:1]), default=None)
max_days = max((r["summary"]["days"] for r in rows), default=0)   # sessions, for the Sharpe error
calendar_days = max((d for r in rows
                     if (d := _days_live(r["summary"]["first_date"], now)) is not None), default=0)

# BOT_TRADING_ENABLED is a GitHub Actions *repo variable*, so it is normally
# absent from the app's own environment. Absent must not be reported as "off" —
# that would be a confident wrong answer about whether the bot is armed.
_switch = risk.trading_switch_state()
if _switch == risk.SWITCH_UNSET:
    switch_html = _theme.badge_html("set in Actions", "faint")
    switch_note = (f"<code>{risk.TRADING_ENABLED_VAR}</code> is a GitHub Actions repository "
                   "variable and isn't visible from the app — check it in the repo's settings.")
elif _switch == risk.SWITCH_ON:
    switch_html = _theme.badge_html("armed", "sb")
    switch_note = f"<code>{risk.TRADING_ENABLED_VAR}=true</code> in this environment."
else:
    switch_html = _theme.badge_html("global stop", "s")
    switch_note = (f"<code>{risk.TRADING_ENABLED_VAR}</code> is not <code>true</code> here, so no "
                   "order would be placed from this environment.")

_next_run = _next_scheduled_run(now)
_due = _due_run(now, last_decided)
if _due:
    _run_html = (f'the {_due[1]} due {_esc(nz_time(_due[0]))} '
                 '<span class="dim">· no decisions from it yet — the after-close run waits up to '
                 "40 min for the nightly price refresh, and if the timer missed it, GitHub's backup "
                 f'schedule starts it, often hours late · then the {_next_run[1]}, '
                 f'{_esc(nz_time(_next_run[0]))}</span>')
else:
    _run_html = (f'{_esc(nz_time(_next_run[0]))} '
                 f'<span class="dim">· the {_next_run[1]} · a timer starts it on time (GitHub\'s '
                 "own schedule is the backup, often hours late), and the after-close run waits "
                 "for the nightly price refresh</span>")
killed = [r["label"] for r in rows if r["config"].get("killed")]
disabled = [r["label"] for r in rows if not r["config"].get("enabled")]

_theme.panel(
    "Run status",
    '<table class="cp-table"><tbody>'
    f'<tr><td class="dim">Strategies</td><td class="val">{len(rows)} registered'
    + (f' · <span class="down">{len(killed)} stopped</span>' if killed else "")
    + (f' · <span class="dim">{len(disabled)} disabled</span>' if disabled else "")
    + "</td></tr>"
    f'<tr><td class="dim">Last decision</td><td class="val">'
    f'{_esc(nz_time(last_decided)) if last_decided else "never"}</td></tr>'
    f'<tr><td class="dim">Next scheduled run</td><td class="val">{_run_html}</td></tr>'
    f'<tr><td class="dim">Global switch</td><td>{switch_html} '
    f'<span class="dim">{switch_note}</span></td></tr>'
    "</tbody></table>",
    tag=f"as of {nz_time(now, date=False)}",
)


# --------------------------------------------------------------------------
# The honesty banner — computed, not asserted.
# --------------------------------------------------------------------------

# Gate on the NUMBER, not on a day count that stands in for it. `max_days >= 2`
# looked like the same condition and wasn't: `sharpe_stderr` needs two returns,
# and `max_days` days give `max_days - 1` of them, so on the single day the bot
# had exactly two snapshots this branch ran with se_at_one None and took the
# whole page down formatting it. Day 1 was safe and day 3 would have been; the
# window was one day wide, which is why it survived every run before today.
se_at_one = performance.sharpe_stderr(max_days - 1, 1.0) if max_days >= 2 else None

if se_at_one is not None:
    days_needed = performance.days_for_sharpe_precision(0.5, 1.0)
    # One <span> wrapper, not bare text: .cp-advice is display:flex, so each
    # top-level child becomes its own column — several <b>s would lay the
    # sentence out as a row of narrow blocks instead of a paragraph.
    _theme.advice(
        f"<span><b>Day {calendar_days}</b> ({max_days} trading sessions). At this sample size the "
        "standard error on an annualised "
        f"Sharpe of 1.0 is <b>±{se_at_one:.1f}</b> — several times any gap in the table below. Read "
        f"the ranking as a scoreboard in progress, not a result: pinning a Sharpe to ±0.5 takes "
        f"about <b>{days_needed:,} trading days</b> (~{days_needed / 252:.0f} years). Return and "
        "drawdown are descriptive and true today; Sharpe is an estimate and isn't.</span>"
    )
else:
    _theme.advice(
        "<span><b>Not enough history to compare yet.</b> The bot writes one equity snapshot per "
        "strategy per weekday run — the table fills in as those accumulate.</span>"
    )


# --------------------------------------------------------------------------
# Comparison table. SPY sits in rank order among the strategies, not as a
# footnote, so "we beat the market" has to be read rather than assumed.
# --------------------------------------------------------------------------

def _strategy_row(r: dict) -> tuple[float, str]:
    s, cfg, view = r["summary"], r["config"], r["view"]
    slots = cfg.get("target_slots") or 1

    # Live where we can reach the broker, the last snapshot where we can't (no
    # key pair here, e.g. a friend). Both halves from the SAME source, so
    # the cash percentage is never a live number divided by a stale one.
    if view.get("available"):
        held, cash_now, equity_now = len(view["positions"]), view["cash"], view["equity"]
    else:
        held, cash_now, equity_now = s["positions_count"], s["cash"], s["equity"]
    cash_pct = (cash_now / equity_now) if (cash_now is not None and equity_now) else None
    stopped = ' <span class="cp-badge s">stopped</span>' if cfg.get("killed") else ""
    curve_values = [float(p["equity"]) for p in r["curve"]]

    # The Sharpe never appears without its error bar. A naked "5.04" in a table
    # reads as a fact; "5.04 ±2.9" reads as what it is. And when the error
    # exceeds the estimate the number itself goes dim — the app's existing idiom
    # of rendering uncertainty as faintness rather than as a footnote.
    if s["sharpe"] is None:
        sharpe = (f'<span class="dim" title="Needs {performance.MIN_POINTS_FOR_SHARPE} daily '
                  'returns before it means anything">—</span>')
    else:
        se = s["sharpe_se"]
        faint = " dim" if (se is not None and se >= abs(s["sharpe"])) else ""
        sharpe = (f'<span class="{faint.strip()}">{s["sharpe"]:.2f}</span>'
                  + (f' <span class="dim">±{se:.1f}</span>' if se is not None else ""))

    html_row = (
        f'<tr><td><span class="tick">{_esc(r["label"])}</span>{stopped}</td>'
        f'<td class="num">{_money(s["equity"])}</td>'
        f'<td class="num {_cls(s["total_return"])}">{_signed_pct(s["total_return"])}</td>'
        f'<td class="num {_cls(s["excess_return"])}">{_signed_pct(s["excess_return"])}</td>'
        f'<td class="num">{sharpe}</td>'
        f'<td class="num {"down" if s["max_drawdown"] else "dim"}">{_pct(s["max_drawdown"])}</td>'
        f'<td class="num dim">{held if held is not None else "—"} / {slots}</td>'
        f'<td class="num dim">{_pct(cash_pct, 0)}</td>'
        f'<td class="num dim">{s["trades"]}</td>'
        f'<td>{_sparkline(curve_values, color=_theme.UP if (s["total_return"] or 0) >= 0 else _theme.DOWN)}</td>'
        "</tr>"
    )
    return (s["total_return"] if s["total_return"] is not None else -9e9), html_row


# Disabled strategies are named in Run status; a row of the old account would
# read as a strategy that is still running.
ranked = [_strategy_row(r) for r in rows if r["config"].get("enabled")]
_latest_snapshot = max((r["summary"]["last_date"] for r in rows
                        if r["config"].get("enabled") and r["summary"]["last_date"]), default=None)

if bench_summary:
    ranked.append((
        bench_summary["total_return"] if bench_summary["total_return"] is not None else -9e9,
        f'<tr><td><span class="tick dim">{BENCHMARK_LABEL}</span></td>'
        f'<td class="num dim">{_money(bench_summary["equity"])}</td>'
        f'<td class="num dim">{_signed_pct(bench_summary["total_return"])}</td>'
        f'<td class="num dim">—</td>'
        f'<td class="num dim">'
        f'{_num(bench_summary["sharpe"]) if bench_summary["sharpe"] is not None else "—"}</td>'
        f'<td class="num dim">{_pct(bench_summary["max_drawdown"])}</td>'
        f'<td class="num dim">—</td><td class="num dim">0%</td><td class="num dim">1</td>'
        f'<td>{_sparkline(bench_values, color=_theme.MUTED, dashed=True)}</td></tr>',
    ))

ranked.sort(key=lambda pair: -pair[0])

_theme.panel(
    "How they compare",
    '<div class="cp-scroll"><table class="cp-table"><thead><tr>'
    '<th>Strategy</th><th class="num">Equity</th><th class="num">Return</th>'
    '<th class="num">vs SPY</th><th class="num">Sharpe</th><th class="num">Max DD</th>'
    '<th class="num">Slots</th><th class="num">Cash</th><th class="num">Trades</th>'
    "<th>Curve</th></tr></thead>"
    f'<tbody>{"".join(h for _, h in ranked)}</tbody></table></div>'
    '<p class="cp-foot">Drawdown and cash sit beside return on purpose — a leader holding half its '
    "book in cash after a deep drawdown is a different result from the same return earned fully "
    "invested, and a return column alone hides that. <b>vs SPY</b> is percentage points of return "
    "against SPY bought on that strategy's own first day. Each <b>Sharpe</b> carries its standard "
    "error, and goes dim where that error is larger than the estimate itself. <b>Equity</b>, "
    "return, Sharpe and drawdown are at the last close the bot recorded"
    + (f" ({_latest_snapshot:%d %b})" if _latest_snapshot else "")
    + "; <b>slots</b> and <b>cash</b> are read live from the broker where it can be, so the "
    "two can differ by a session until the next run records it.</p>",
    tag=f"{len(ranked) - (1 if bench_summary else 0)} strategies · SPY pinned in rank order",
)


# --------------------------------------------------------------------------
# Combined chart — every account rebased to 100 so five books that started on
# different days at different equities share one axis.
# --------------------------------------------------------------------------

plottable = [r for r in rows if len(r["curve"]) >= 2 and r["config"].get("enabled")]

if plottable:
    with _theme.section("Account value since inception", tag="rebased to 100 at each start"):
        fig = go.Figure()
        for r in plottable:
            values = [float(p["equity"]) for p in r["curve"]]
            fig.add_trace(go.Scatter(
                x=[p["date"] for p in r["curve"]],
                y=performance.rebased(values),
                name=r["label"], mode="lines",
                hovertemplate="%{x|%d %b} · %{y:.2f}<extra>" + _esc(r["label"]) + "</extra>",
            ))
        if len(bench_values) >= 2:
            fig.add_trace(go.Scatter(
                x=[p["date"] for p in bench_curve],
                y=performance.rebased(bench_values),
                name=BENCHMARK_LABEL, mode="lines",
                line=dict(color=_theme.MUTED, dash="dash", width=1.6),
                hovertemplate="%{x|%d %b} · %{y:.2f}<extra>SPY</extra>",
            ))
        fig.add_hline(y=100, line_width=1, line_color=_theme.LINE)
        fig.update_layout(height=340, hovermode="x unified",
                          legend=dict(orientation="h", y=-0.16))
        fig.update_yaxes(title_text="Rebased (start = 100)")
        st.plotly_chart(fig, width="stretch", key="bot_combined", theme=None)
        if len(bench_values) >= 2:
            # Research audit, Dec 2026. The line itself is fixed in Phase 5 (it
            # means recomputing stored history); until then the page says what it
            # is. The two figures are fixed measurements, so they carry their date.
            st.caption(SPY_LINE_NOTE)


# --------------------------------------------------------------------------
# Per-strategy tabs
# --------------------------------------------------------------------------

st.markdown("### Per strategy")

# Tabs use the SHORT labels and the blueprint's build order, not the table's
# ranking. Two separate fixes: the full labels run to 40 characters and pushed
# the last tabs off the row behind a scroll chevron, and a tab that changes
# position because a curve crossed overnight makes the page harder to use every
# day. The comparison table above is already ranked; this is navigation.
tab_rows = sorted(rows, key=lambda r: bot_strategies.display_index(r["name"]))
tabs = st.tabs([bot_strategies.short_label(r["name"]) for r in tab_rows])

# The ranking the screener strategies trade off, fetched once for all tabs. It
# carries a company name, score and rank per ticker, which is what turns the
# holdings table from a list of symbols into something you can read. Strategies
# that don't trade the S&P (golden cross, creator conviction) simply find no
# match and their columns drop out.
leaderboard_rows = list(_cache.bot_leaderboard().get("rows") or [])

for tab, r in zip(tabs, tab_rows):
    with tab:
        name, cfg, s, curve = r["name"], r["config"], r["summary"], r["curve"]
        _theme.eyebrow(r["label"])

        if cfg.get("killed"):
            st.warning(f"**{r['label']} is stopped.** Its runs will halt at the rails and place no "
                       "orders until it's resumed. Existing positions are left untouched — a stop "
                       "stops trading, it doesn't liquidate.")
        elif not cfg.get("enabled"):
            st.info(f"**{r['label']} is disabled** in `bot_config` and won't run. It has no "
                    "account of its own to show, so its tab stops here.")
            continue

        # ---- quick numbers ----
        # Six st.metric cards became one strip. Same six figures, 66px instead
        # of 110, and the height is what buys the holdings table its place. The
        # Sharpe keeps its error bar inline rather than in a delta slot, so the
        # estimate and its uncertainty stay one number rather than two rows.
        if s["sharpe"] is None:
            sharpe_html, sharpe_cls, sharpe_se = "—", "dim", None
        else:
            se = s["sharpe_se"]
            sharpe_html = f'{s["sharpe"]:.2f}'
            sharpe_cls = "dim" if (se is not None and se >= abs(s["sharpe"])) else ""
            sharpe_se = f"±{se:.1f}" if se is not None else None

        _strip(
            # The last recorded close, not now — the holdings below are live.
            _stat("Equity", _money(s["equity"], 0),
                  se=f'at {s["last_date"]:%d %b}' if s["last_date"] else None),
            _stat("Return", _signed_pct(s["total_return"]), cls=_cls(s["total_return"])),
            _stat("vs SPY", _signed_pct(s["excess_return"]), cls=_cls(s["excess_return"])),
            _stat("Sharpe", sharpe_html, cls=sharpe_cls, se=sharpe_se),
            _stat("Max drawdown", _pct(s["max_drawdown"]),
                  cls="down" if s["max_drawdown"] else "dim"),
            _stat("Days live", f"{_days_live(s['first_date'], now) or 0}",
                  se=f"{s['days']} sessions"),
        )

        # ---- this strategy's own account value, with SPY dashed behind it ----
        if len(curve) >= 2:
            with _theme.section("Account value", tag=f"since {curve[0]['date']:%d %b %Y}"):
                own_bench = [p for p in curve if p.get("benchmark_equity") is not None]
                start = cfg.get("starting_equity")

                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=[p["date"] for p in curve],
                    y=[float(p["equity"]) for p in curve],
                    name=r["label"], mode="lines", fill="tozeroy",
                    line=dict(color=_theme.ACCENT_INK, width=2),
                    fillcolor="rgba(232,178,74,.10)",
                    hovertemplate="%{x|%d %b} · $%{y:,.0f}<extra></extra>",
                ))
                if len(own_bench) >= 2:
                    fig.add_trace(go.Scatter(
                        x=[p["date"] for p in own_bench],
                        y=[float(p["benchmark_equity"]) for p in own_bench],
                        name=BENCHMARK_LABEL, mode="lines",
                        line=dict(color=_theme.MUTED, dash="dash", width=1.6),
                        hovertemplate="%{x|%d %b} · $%{y:,.0f}<extra>SPY</extra>",
                    ))
                if start:
                    fig.add_hline(y=float(start), line_width=1, line_dash="dot",
                                  line_color=_theme.LINE)

                # Frame the y-axis on the data, not on zero. `fill="tozeroy"`
                # would otherwise drag the axis to $0 and squash a whole year's
                # movement into the top few percent of the plot — a +16% run
                # rendered as a flat line. The fill still reaches the bottom of
                # the frame; it's simply clipped there, which is the filled-area
                # look the design asked for. Includes the benchmark and the
                # starting line so neither can fall outside the window.
                span_values = [float(p["equity"]) for p in curve]
                span_values += [float(p["benchmark_equity"]) for p in own_bench]
                if start:
                    span_values.append(float(start))
                lo, hi = min(span_values), max(span_values)
                pad = (hi - lo) * 0.08 or max(1.0, hi * 0.005)

                fig.update_layout(height=280, hovermode="x unified",
                                  legend=dict(orientation="h", y=-0.2))
                fig.update_yaxes(title_text="Account value (USD)",
                                 range=[lo - pad, hi + pad])
                # The caption that used to sit here now lives in "How this
                # strategy works" at the foot of the tab. It explains the chart
                # rather than reading it, and an explanation you have already
                # read is just something between you and the next panel.
                st.plotly_chart(fig, width="stretch", key=f"bot_curve_{name}", theme=None)
        else:
            _theme.panel("Account value",
                         '<p class="cp-note">Needs at least two daily snapshots to draw a line. '
                         "The bot writes one per weekday run.</p>")

        # ---- a split the broker never applied ----
        # Read from the JOURNAL, not the broker, because the runner is the only
        # place with Alpaca keys — the deployed Space has none, and this note
        # matters most exactly where the numbers cannot be checked by hand. It
        # sits directly under the chart it explains: the artefact is in that
        # line, and a reader who scrolls past to the holdings has already drawn
        # the wrong conclusion about the strategy.
        split_notes = [d for d in r["decisions"] if d.get("blocked_by") == "unapplied_split"]
        seen_tickers, unique_notes = set(), []
        for note in split_notes:                      # newest first; one per name
            if note.get("ticker") not in seen_tickers:
                seen_tickers.add(note.get("ticker"))
                unique_notes.append(note)
        if unique_notes:
            # The journalled reason is written in the present tense ("still 1.2682
            # shares"). Once the name is sold that stops being true, but the loss
            # stays in the equity — APH was sold on 1 Oct 2026 and the note kept
            # describing a position the account no longer held.
            held_now_set = _bot_panels._held(r["name"], r["view"])
            exits = {}
            for fill in _cache.bot_fills(r["name"]):       # oldest first
                t = (fill.get("ticker") or "").upper()
                if fill.get("action") == "sell" and fill.get("qty"):
                    exits[t] = fill.get("decided_at")
            body = ""
            for n in unique_notes:
                t = (n.get("ticker") or "").upper()
                body += f'<p class="cp-note">{_esc(n["reason"])}</p>'
                if t not in held_now_set:
                    sold = exits.get(t)
                    when = f" on {sold:%d %b %Y}" if sold else ""
                    body += (f'<p class="cp-note"><b>Since sold{_esc(when)}</b> at that halved '
                             "ledger value, so the shortfall is now a permanent part of this "
                             "account's equity rather than an open position.</p>")
            _theme.panel(
                "Account value includes a broker artefact",
                body + '<p class="cp-foot">Alpaca\'s paper accounts do not process stock '
                       "splits (confirmed with their support, 16 Sep 2026). The shares are "
                       "missing from the broker's ledger, so no order recovers them — buying "
                       "the difference would spend cash to rebuild the position, not undo the "
                       "write-down. It is recorded here so this strategy's curve is not read "
                       "as a result it did not produce.</p>",
                tag=f"{len(unique_notes)} position(s) affected",
            )

        # ---- live account: positions, or an honest note about why not ----
        view = r["view"]
        slots = cfg.get("target_slots") or 1

        # Take cash and equity from the SAME source. Mixing live cash with the
        # last snapshot's equity would divide two numbers measured a day apart
        # and print a cash percentage that was never true of either.
        if view["available"]:
            held_now = len(view["positions"])
            cash_now, equity_now = view["cash"], view["equity"]
        else:
            held_now = s["positions_count"] or 0
            cash_now, equity_now = s["cash"], s["equity"]
        cash_pct = (cash_now / equity_now) if (cash_now is not None and equity_now) else None
        invested_pct = (1.0 - cash_pct) if cash_pct is not None else None

        # ---- slots, filled, cash ----
        _strip(
            _slots_cell(held_now, slots),
            _stat("Filled", f"{held_now}", se=f"/ {slots}"),
            _stat("Cash", _money(cash_now, 0), se=_pct(cash_pct, 0)),
            _stat("Invested", _pct(invested_pct, 0)),
            _stat("Position size",
                  f'equity × {_tidy_pct((1 - risk.CASH_CUSHION) * min(1 / slots, cfg.get("max_position_pct") or 1.0))}'
                  if slots else "—",
                  # The rule for a NEW buy. "kept as cash" read as a description
                  # of the account, beside golden cross's $0 of cash: its SPY was
                  # bought at 100% on 1 Sep and is held, never resized.
                  se=f"new buys leave {_tidy_pct(risk.CASH_CUSHION)} in cash"),
        )

        # ---- open positions ----
        # Two sources, one table. Live from the broker where the key pair is in
        # the environment; otherwise replayed from the journal and priced at the
        # last cached close, which is what anyone without the key pair gets (a
        # friend on the Space; everyone there before 28 Oct 2026). The reconstruction is weaker (it
        # assumes a submitted order filled, and a close is not "now") so it is
        # labelled as such rather than passed off as live.
        if view["available"]:
            raw, live_book = view["positions"], True
        else:
            raw, live_book = _cache.bot_reconstructed_book(name), False

        if raw:
            fills = _cache.bot_fills(name)
            enriched = bot_positions.enrich(
                raw,
                equity=equity_now,
                names=_cache.bot_position_names(tuple(p["ticker"] for p in raw)),
                ranks=bot_positions.rank_index(leaderboard_rows),
                # Why it's held NOW, in the strategy's own rule — and, below
                # it, why it was bought, from the full trade history.
                reasons=_cache.bot_why_held(
                    name, tuple(sorted(p["ticker"].upper() for p in raw)), cfg),
                bought=bot_positions.bought_reasons(fills),
                since=bot_positions.held_since(fills),
                # The timestamp, not just the date: a run during market hours
                # fills before that evening's snapshot. See positions._is_pending.
                opened_at=bot_positions.opened_at(fills),
                # A fill the broker confirmed is held, whatever the timing says.
                filled=bot_positions.confirmed(fills),
                today=now.date(),
                # Live rows are positions by definition; only a replayed book can
                # be holding an order that hasn't filled.
                confirmed_through=None if live_book else s["last_date"],
            )
            held_rows, pending_rows = bot_positions.split_pending(enriched)
            invested = sum(p.get("market_value") or 0.0 for p in held_rows)

            if live_book:
                orders = view.get("open_orders") or []
                tag = (f"{len(enriched)} held · {_money(invested)} invested · live from Alpaca"
                       + _orders_clause(orders))
                footer = _open_orders_html(orders) + _orders_error_html(view)
            else:
                priced = next((p.get("priced_at") for p in raw if p.get("priced_at")), None)
                # Count what is HELD, so this agrees with the slots strip above
                # rather than contradicting it. Orders still in flight get their
                # own clause instead of being folded into the holdings count.
                tag = (f"{len(held_rows)} held"
                       + (f" · {len(pending_rows)} ordered, not filled yet" if pending_rows else "")
                       + " · rebuilt from the journal"
                       + (f" · priced {priced:%d %b}" if priced else ""))
                footer = (
                    '<p class="cp-foot"><b>Reconstructed, not live.</b> No Alpaca key pair for '
                    "this strategy in this environment, so these are the bot's own filled "
                    "quantities priced at the last cached close — not the broker's position "
                    "list, and not an intraday value. Everything else on this tab is read from "
                    "the database and is unaffected.</p>"
                    + ('<p class="cp-foot"><b>Ordered</b> marks a buy from the latest run, which '
                       "no account snapshot has confirmed yet — the run writes its snapshot "
                       "after submitting and before anything can fill. An order from the "
                       "after-close run waits for the next open; one from the pre-market run "
                       "fills at the open, or straight away if GitHub started that run after "
                       "the bell. They are not counted as holdings above; the next run "
                       "settles it.</p>" if pending_rows else "")
                    + f'<p class="cp-foot">{_esc(_view_error(view))}</p>')

            _theme.panel("Open positions", _positions_table(enriched) + footer, tag=tag)
        elif view["available"] and view.get("open_orders"):
            _theme.panel("Open positions",
                         '<p class="cp-note">The account holds nothing yet.</p>'
                         + _open_orders_html(view["open_orders"]),
                         tag="live from Alpaca" + _orders_clause(view["open_orders"]))
        elif view["available"]:
            _theme.panel("Open positions",
                         '<p class="cp-note">The account holds nothing right now — all cash.</p>'
                         + _orders_error_html(view))
        else:
            _theme.panel(
                "Open positions",
                '<p class="cp-note">No Alpaca key pair for this strategy here, and the journal '
                "has no filled orders to rebuild a book from — so this strategy has not bought "
                "anything yet. Everything above is read from the database and is unaffected."
                f'</p><p class="cp-foot">{_esc(_view_error(view))}</p>',
                tag="nothing to show",
            )

        # ---- the panel only this strategy can have ----
        _bot_panels.render(name, cfg, view)

        # ---- what it decided, including the runs where nothing happened ----
        # Folded away, but the LABEL carries the last run's outcome. Collapsing
        # a panel is only free if the collapsed state still answers the question
        # the panel existed for — "did it run today, and what did it do" —
        # otherwise the fold saves pixels by costing information.
        recent = r["decisions"][:15]
        with st.expander(f"Recent decisions — {_last_run_summary(r['decisions'])}"):
            if recent:
                body = "".join(
                    f'<tr><td class="dim num">{nz_time(d["decided_at"], weekday=False, zone=False)}</td>'
                    f'<td><span class="tick">{_esc(d["ticker"] or "—")}</span></td>'
                    f'<td>{_esc((d["action"] or "").title())}</td>'
                    f'<td>{_esc(d["reason"])}</td>'
                    f'<td>{_status_badge(d["status"])}'
                    + (f' <span class="dim">{_esc(d["blocked_by"])}</span>'
                       if d["blocked_by"] else "")
                    + "</td></tr>"
                    for d in recent
                )
                _theme.panel(
                    "Recent decisions",
                    '<div class="cp-scroll"><table class="cp-table"><thead><tr>'
                    '<th>When (NZ)</th><th>Ticker</th><th>Action</th><th>Reason</th><th>Result</th>'
                    f"</tr></thead><tbody>{body}</tbody></table></div>",
                    tag=f"{len(recent)} of {len(r['decisions'])}",
                )
            else:
                _theme.panel("Recent decisions",
                             '<p class="cp-note">This strategy hasn\'t run yet.</p>')

        # ---- the prose that used to sit between every panel ----
        # Six explanatory captions per tab were six things to scroll past on the
        # 250th day of reading the same tab. Gathered here so the tab is numbers
        # by default and an explanation on request.
        with st.expander("How this strategy works"):
            # Counted, not written: "all six" outlived the retired SPY harness.
            n_trading = sum(1 for c in configs if c.get("enabled"))
            st.markdown(
                f"**Sizing.** A new position is `equity × {1 - risk.CASH_CUSHION:.0%} × "
                f"min(1/{slots}, {(cfg.get('max_position_pct') or 1.0):.0%})` — "
                f"{_tidy_pct(risk.CASH_CUSHION)} of the account is kept as cash, and a buy may dip "
                f"into up to {risk.CUSHION_BUYS_MAY_USE:.0%} of that when the same run sells something, "
                f"or all of it when nothing is being sold, leaving at least {risk.MIN_CASH_LEFT:.0%} of the "
                "account in cash (since 26 Dec 2026; before that, half either way). The size grows "
                "with the account instead of being pinned to a dollar figure. The same rule "
                f"runs on all {n_trading} trading strategies on purpose — these curves are meant "
                "to compare the *rules*, not different sizing schemes.\n\n"
                f"**Unfilled slots stay in cash.** {held_now} of {slots} are working. A slot "
                "stays empty for one of two reasons, and the journal below says which: nothing "
                "qualifies (the strategy declining to buy something it doesn't rate), or a name "
                "qualifies but the cash for the whole position isn't there yet — it is never "
                "bought in part, and waits for a sale to free the money. A monthly strategy also "
                "retries, on later runs that month, a buy its rebalance couldn't pay for.\n\n"
                "**The chart.** Every tab uses the same y-axis convention — framed on the data, "
                "not on zero — so flipping between tabs is a fair visual comparison. It answers a "
                "different question from the chart at the top of the page: not *which is ahead* "
                "but *how this one got here* — a steady grind or one lucky week, and where the "
                "drawdown actually happened.\n\n"
                "**Holdings.** Value, P&L and today's move come from the broker where its keys "
                "are available; otherwise the book is rebuilt from the journal and priced at the "
                "last cached close, and the panel says so. The company "
                "name, score and rank come from the cached S&P ranking the bot trades off, so "
                "the score you see is the one it will act on next run. *Held* counts from the "
                "first buy of the current holding — a name bought, sold and bought again dates "
                "from the second buy."
            )

        # ---- the one control on the page ----
        with st.expander("Controls"):
            st.caption(
                f"`{name}` · account keys `{cfg.get('key_env_prefix') or '—'}` · "
                f"{cfg.get('target_slots')} slots · "
                f"max {(cfg.get('max_position_pct') or 0):.0%} per position · "
                f"started at {_money(cfg.get('starting_equity'), 2)}"
            )
            if not can_control:
                st.caption("Only the owner can stop or resume a strategy.")
            elif cfg.get("killed"):
                # Resuming ARMS an autonomous trader, so it takes two deliberate
                # actions; stopping takes one. The asymmetry is the same
                # fail-safe principle as BOT_TRADING_ENABLED in risk.py — the
                # accidental outcome should always be the safe one.
                confirm = st.checkbox(
                    "I want this strategy to start placing orders again on the next scheduled run.",
                    key=f"bot_confirm_{name}",
                )
                if st.button("Resume trading", key=f"bot_resume_{name}", disabled=not confirm):
                    journal.set_killed(name, False)
                    _cache.clear()
                    st.rerun()
            else:
                st.caption(
                    "Stop halts this strategy at the rails on its next run — no orders, existing "
                    "positions untouched. It's a database flag, so it takes effect without a "
                    "deploy. The global stop is the `BOT_TRADING_ENABLED` repo variable."
                )
                if st.button("⏸ Stop this strategy", key=f"bot_stop_{name}", type="primary"):
                    journal.set_killed(name, True)
                    _cache.clear()
                    st.rerun()


# --------------------------------------------------------------------------
# The global journal. The rows worth having are the ones where nothing happened
# — but that is a question you ask occasionally, not a table you want between
# you and the page every day. Folded, with the last run named on the label so
# the collapsed state still says whether the bot ran at all.
#
# Worth knowing: Streamlit runs an expander's body whether or not it is open, so
# this saves screen space rather than query time. That's fine — every read
# inside it goes through _cache — but it does mean the filters below are
# evaluated on every rerun regardless.
# --------------------------------------------------------------------------

# Deliberately NOT _last_run_summary here: that summarises one run_id, which
# belongs to a single strategy. "7 buys" on a label that says "every strategy"
# would be a wrong number rather than a short one.
_journal_label = (f"newest {nz_time(last_decided)}" if last_decided
                  else "nothing journalled yet")

with st.expander(f"Decision journal — every strategy · {_journal_label}"):
    st.caption(
        "Newest first. The interesting rows are the ones where **nothing happened** — an order "
        "blocked by a full slot list, a name skipped by a filter, a duplicate refused on a "
        "workflow retry. A log of fills tells you what the bot did; this tells you what it decided."
    )

    f1, f2, f3 = st.columns([2, 2, 1])
    pick = f1.selectbox("Strategy", ["All strategies"] + [r["label"] for r in rows], index=0)
    statuses = f2.multiselect(
        "Result",
        [journal.SUBMITTED, journal.FILLED, journal.CANCELLED, journal.BLOCKED,
         journal.SKIPPED, journal.DRY_RUN, journal.ERROR],
        default=[],
        placeholder="Any result",
    )
    limit = f3.number_input("Rows", min_value=10, max_value=500, value=60, step=10)

    _selected = next((r["name"] for r in rows if r["label"] == pick), None)
    entries = _cache.bot_decisions(_selected, int(limit) * (1 if _selected else 3))
    if statuses:
        entries = [d for d in entries if d["status"] in statuses]
    entries = entries[: int(limit)]

    _label_by_name = {r["name"]: r["label"] for r in rows}

    if entries:
        body = "".join(
            f'<tr><td class="dim num">{nz_time(d["decided_at"], weekday=False, zone=False)}</td>'
            f'<td class="dim">{_esc(_label_by_name.get(d["strategy"], d["strategy"]))}</td>'
            f'<td><span class="tick">{_esc(d["ticker"] or "—")}</span></td>'
            f'<td>{_esc((d["action"] or "").title())}</td>'
            f'<td>{_esc(d["reason"])}</td>'
            f'<td>{_status_badge(d["status"])}'
            + (f' <span class="dim">{_esc(d["blocked_by"])}</span>' if d["blocked_by"] else "")
            + "</td></tr>"
            for d in entries
        )
        _theme.panel(
            "All decisions",
            '<div class="cp-scroll"><table class="cp-table"><thead><tr>'
            '<th>When (NZ)</th><th>Strategy</th><th>Ticker</th><th>Action</th><th>Reason</th>'
            f"<th>Result</th></tr></thead><tbody>{body}</tbody></table></div>",
            tag=f"{len(entries)} rows",
        )
    else:
        _theme.panel("All decisions",
                     '<p class="cp-note">No decisions match those filters yet.</p>')
