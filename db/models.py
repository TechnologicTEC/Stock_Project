"""
SQLAlchemy models — direct implementation of the schema sketch in
Section 8 of the blueprint, plus one extra table (`ApiCache`) that
isn't in that table but is needed to make the caching rule in
Section 5 ("dashboard pages never call external APIs directly")
actually enforceable for data sources that don't have their own
structured cache table (FRED series, EDGAR filings, Alpaca quotes).
"""
from __future__ import annotations

from datetime import date as date_, datetime

from sqlalchemy import Float, String, Text, UniqueConstraint, false
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from engine.time_utils import utcnow


class Base(DeclarativeBase):
    pass


# --------------------------------------------------------------------------
# Accounts (multi-user — see multi_user_plan.md)
#
# In single-user/local mode a single bootstrap "owner" row exists
# (email local@localhost) and everything is scoped to it, so the app behaves
# exactly as before. A multi-user deployment adds one row per signed-in email.
# --------------------------------------------------------------------------

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    role: Mapped[str] = mapped_column(String(20), default="friend", server_default="friend")
    display_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    created_at: Mapped[datetime] = mapped_column(default=utcnow)
    last_login_at: Mapped[datetime | None] = mapped_column(nullable=True)


class UserCredential(Base):
    """One per-user API credential, encrypted at rest (Phase C). Stored here
    rather than in .env so each user brings their own keys (Finnhub, Alpaca,
    Gemini, …). `ciphertext` is Fernet-encrypted; the plaintext never lands
    in the DB."""

    __tablename__ = "user_credentials"
    __table_args__ = (UniqueConstraint("user_id", "key_name", name="uq_user_credentials_user_key"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(index=True)
    key_name: Mapped[str] = mapped_column(String(64))
    ciphertext: Mapped[str] = mapped_column(Text)
    updated_at: Mapped[datetime] = mapped_column(default=utcnow)
    last_validated_at: Mapped[datetime | None] = mapped_column(nullable=True)
    valid: Mapped[bool | None] = mapped_column(nullable=True)


# --------------------------------------------------------------------------
# Portfolio tables
#
# Each user-owned table carries a nullable `user_id`; db/session.py's ORM
# scoping events filter every read by the current user and stamp `user_id`
# on every write, so the engine modules don't repeat the filter. Nullable +
# a bootstrap backfill keeps existing single-user data working; a later
# Alembic/Postgres migration makes it NOT NULL with RLS.
# --------------------------------------------------------------------------

class Holding(Base):
    """Your current positions (manual entry or CSV import — see Section 2:
    there's no free way to auto-sync a real brokerage account).

    `asset_type` isn't in the Section 8 schema sketch verbatim, but Section
    6.3 explicitly calls for an asset-type allocation pie chart, so it's
    added here (default "stock") — see db/session.py's lightweight
    migration if you already created the DB file before this column existed."""

    __tablename__ = "holdings"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(index=True)
    ticker: Mapped[str] = mapped_column(String(10), index=True)
    shares: Mapped[float] = mapped_column(Float)
    cost_basis: Mapped[float] = mapped_column(Float)
    purchase_date: Mapped[date_]
    asset_type: Mapped[str] = mapped_column(String(20), default="stock", server_default="stock")


class Transaction(Base):
    """Buy/sell history, used for performance tracking over time."""

    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(index=True)
    ticker: Mapped[str] = mapped_column(String(10), index=True)
    type: Mapped[str] = mapped_column(String(4))  # "buy" / "sell"
    shares: Mapped[float] = mapped_column(Float)
    price: Mapped[float] = mapped_column(Float)
    date: Mapped[date_]


class WatchlistItem(Base):
    """Stocks you're tracking but don't own."""

    __tablename__ = "watchlist"
    # Uniqueness is per-user, not global, so two users can each watch the same
    # ticker (before_flush stamps user_id, so this constraint sees the right one).
    __table_args__ = (UniqueConstraint("user_id", "ticker", name="uq_watchlist_user_ticker"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(index=True)
    ticker: Mapped[str] = mapped_column(String(10), index=True)
    added_at: Mapped[datetime] = mapped_column(default=utcnow)


class Wallet(Base):
    """Singleton cash balance (Phase 3.5, Section 6.10). Credited
    automatically when a holding is sold; manual deposit/withdraw covers
    everything else. engine/portfolio.py's `_get_or_create_wallet()` is the
    only place that should ever insert a row here — there's deliberately no
    DB-level constraint forcing a single row, since SQLite can't express
    "at most one row" directly, so don't insert into this table elsewhere.

    `balance` is the authoritative *current* balance (O(1) to read). For the
    *history* of cash held at any past date — what the value-over-time chart
    needs so a sold position becomes a flat cash pile rather than vanishing —
    sale proceeds come from the `transactions` ledger (already dated) and
    manual movements come from `CashFlow` below."""

    __tablename__ = "wallet"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(index=True)  # one wallet row per user now
    balance: Mapped[float] = mapped_column(Float, default=0.0)
    updated_at: Mapped[datetime] = mapped_column(default=utcnow)


class CashFlow(Base):
    """Dated record of *manual* wallet movements — deposits and withdrawals
    (Phase 3.5 follow-up). Sale proceeds are deliberately NOT stored here:
    they're already dated in the `transactions` ledger (a "sell" row's
    shares×price), so duplicating them would risk double-counting. Together,
    `transactions` (sells) + `CashFlow` (manual) let engine/portfolio.py
    reconstruct exactly how much cash was held on any past date, which is
    what keeps the value-over-time chart consistent through a sale.

    `amount` is always positive; the sign of its effect on cash is implied
    by `type` (deposit = +, withdraw = -)."""

    __tablename__ = "cash_flows"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(index=True)
    type: Mapped[str] = mapped_column(String(8))  # "deposit" / "withdraw"
    amount: Mapped[float] = mapped_column(Float)
    date: Mapped[date_]


# --------------------------------------------------------------------------
# Cache tables — everything engine/cache.py reads from / writes to.
# This is the layer that keeps the whole app inside free-tier rate limits.
# --------------------------------------------------------------------------

class PriceCache(Base):
    """TTL-checked cache for OHLCV bars. One row per (ticker, date, source) —
    `source` is kept distinct from `ticker` so Finnhub/yfinance/Alpaca data
    for the same ticker+date can coexist without clobbering each other."""

    __tablename__ = "price_cache"
    __table_args__ = (UniqueConstraint("ticker", "date", "source", name="uq_price_cache_ticker_date_source"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    ticker: Mapped[str] = mapped_column(String(10), index=True)
    date: Mapped[date_] = mapped_column(index=True)
    open: Mapped[float] = mapped_column(Float)
    high: Mapped[float] = mapped_column(Float)
    low: Mapped[float] = mapped_column(Float)
    close: Mapped[float] = mapped_column(Float)
    volume: Mapped[int]
    source: Mapped[str] = mapped_column(String(20))
    fetched_at: Mapped[datetime]


class FundamentalsCache(Base):
    """Cached fundamentals blob (P/E, margins, growth, debt ratios, ...),
    refreshed roughly daily. One row per ticker; the whole payload is
    stored as JSON since the shape varies by data source."""

    __tablename__ = "fundamentals_cache"

    ticker: Mapped[str] = mapped_column(String(10), primary_key=True)
    data_json: Mapped[str] = mapped_column(Text)
    fetched_at: Mapped[datetime]


class NewsCache(Base):
    """Cached headlines + FinBERT sentiment scores. Deduped by `url` so
    re-running a news fetch for the same ticker is always safe to repeat."""

    __tablename__ = "news_cache"

    id: Mapped[int] = mapped_column(primary_key=True)
    ticker: Mapped[str] = mapped_column(String(10), index=True)
    headline: Mapped[str] = mapped_column(Text)
    source: Mapped[str] = mapped_column(String(100))
    # Text, not String(500): Google News RSS "articles" URLs are ~600+ chars and
    # overflowed varchar(500) on Postgres (SQLite ignores the length, so it only
    # showed up once deployed). Deduped by url in cache.save_news_articles.
    url: Mapped[str] = mapped_column(Text, unique=True)
    published_at: Mapped[datetime]
    sentiment_score: Mapped[float | None] = mapped_column(Float, nullable=True)


class ApiCache(Base):
    """Generic TTL cache for anything that doesn't have its own structured
    table above — FRED series, EDGAR filing indexes, Alpaca snapshots, and
    (Section 6.6) misc tool-call results for the chat assistant later on.
    Also doubles as the staleness marker for news fetches (see cache.py),
    since news_cache itself has no fetched_at column in the Section 8 spec."""

    __tablename__ = "api_cache"

    cache_key: Mapped[str] = mapped_column(String(255), primary_key=True)
    value_json: Mapped[str] = mapped_column(Text)
    fetched_at: Mapped[datetime]


# --------------------------------------------------------------------------
# Screener / backtesting tables (written to starting Phase 2 / Phase 5,
# but defined now so the schema is stable from day one)
# --------------------------------------------------------------------------

class ScreenerScore(Base):
    """Historical record of screener outputs — also doubles as backtesting
    input, since you can replay how the score would have ranked things."""

    __tablename__ = "screener_scores"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(index=True)
    ticker: Mapped[str] = mapped_column(String(10), index=True)
    date: Mapped[date_] = mapped_column(index=True)
    overall_score: Mapped[float] = mapped_column(Float)
    sub_scores_json: Mapped[str] = mapped_column(Text)
    recommendation: Mapped[str] = mapped_column(String(20))


class BacktestRun(Base):
    """Saved backtest results, so you can compare strategy tweaks over time."""

    __tablename__ = "backtest_runs"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(index=True)
    strategy_config_json: Mapped[str] = mapped_column(Text)
    start_date: Mapped[date_]
    end_date: Mapped[date_]
    results_json: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(default=utcnow)


# --------------------------------------------------------------------------
# Creator Signals (docs/creator-signals-plan.md) — auto-screen the stocks a
# creator mentions in new YouTube videos. These tables are GLOBAL/shared (like
# the caches above): no user_id, so they're deliberately kept OUT of
# db.session._USER_SCOPED_MODELS and every user sees the same rows.
# --------------------------------------------------------------------------

class Creator(Base):
    """A YouTube channel we watch for new stock-related videos."""

    __tablename__ = "creators"

    id: Mapped[int] = mapped_column(primary_key=True)
    channel_id: Mapped[str] = mapped_column(String(32), unique=True)
    handle: Mapped[str | None] = mapped_column(String(120), nullable=True)
    display_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    active: Mapped[bool] = mapped_column(default=True)
    added_at: Mapped[datetime] = mapped_column(default=utcnow)


class CreatorVideo(Base):
    """One row per processed video. `video_id` (the YouTube id) is the dedup key
    so a video is never reprocessed. `transcript` holds the fetched captions for
    Phase 2 extraction; `transcript_status` is ok|no_captions|blocked|error."""

    __tablename__ = "creator_videos"

    id: Mapped[int] = mapped_column(primary_key=True)
    creator_id: Mapped[int] = mapped_column(index=True)
    video_id: Mapped[str] = mapped_column(String(20), unique=True)
    title: Mapped[str | None] = mapped_column(Text, nullable=True)
    url: Mapped[str | None] = mapped_column(Text, nullable=True)
    published_at: Mapped[datetime | None] = mapped_column(nullable=True)
    transcript_status: Mapped[str] = mapped_column(String(20))
    transcript: Mapped[str | None] = mapped_column(Text, nullable=True)
    processed_at: Mapped[datetime] = mapped_column(default=utcnow)
    # NULL until extraction+screening has run for this video. Left NULL on a
    # transient failure (e.g. LLM quota) so the next scan retries it.
    mentions_extracted_at: Mapped[datetime | None] = mapped_column(nullable=True)


class VideoMention(Base):
    """A ticker discussed in a video (Phase 2 populates this). One row per
    (video, ticker). `stance` is bullish|bearish|neutral|unknown; screener_score
    /recommendation snapshot the screener at extraction time."""

    __tablename__ = "video_mentions"

    id: Mapped[int] = mapped_column(primary_key=True)
    video_id: Mapped[str] = mapped_column(String(20), index=True)
    ticker: Mapped[str] = mapped_column(String(10), index=True)
    company_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    stance: Mapped[str] = mapped_column(String(12), default="unknown")
    confidence: Mapped[float | None] = mapped_column(Float, nullable=True)
    screener_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    recommendation: Mapped[str | None] = mapped_column(String(20), nullable=True)
    screened_at: Mapped[datetime | None] = mapped_column(nullable=True)
    # The creator was paid to present this stock (a "sponsored segment"). Kept
    # and shown, but never counted as the creator's view — see
    # engine/sponsorship.py and creator_signals.mention_leaderboard.
    sponsored: Mapped[bool] = mapped_column(default=False, server_default=false())


# --------------------------------------------------------------------------
# Trading bot (see the bot blueprint). Like the caches and creator tables
# above these are GLOBAL/shared — there is ONE bot, not one per user — so they
# carry no user_id and stay OUT of db.session._USER_SCOPED_MODELS. If the bot
# ever becomes per-user that's a migration, not a default.
# --------------------------------------------------------------------------

class BotConfig(Base):
    """One row per strategy — the whole control surface, editable without a deploy.

    `killed` is the per-strategy stop, checked immediately before every order.
    The GLOBAL stop is the BOT_TRADING_ENABLED env var (see engine/bot/risk.py),
    which must equal "true" or nothing trades at all; keeping both means the
    convenient switch and the reliable one are separate.

    `key_env_prefix` names the env vars holding this strategy's Alpaca keys —
    e.g. "ALPACA_GOLDEN_CROSS" resolves ALPACA_GOLDEN_CROSS_KEY / _SECRET. Each
    strategy has its own $10k paper account because Alpaca is then the source of
    truth for its equity curve, with no attribution logic of ours in between.
    """

    __tablename__ = "bot_config"

    id: Mapped[int] = mapped_column(primary_key=True)
    strategy: Mapped[str] = mapped_column(String(40), unique=True)
    enabled: Mapped[bool] = mapped_column(default=True)
    killed: Mapped[bool] = mapped_column(default=False)
    target_slots: Mapped[int] = mapped_column(default=1)
    max_position_pct: Mapped[float] = mapped_column(Float, default=0.20)
    max_orders_per_run: Mapped[int] = mapped_column(default=60)
    key_env_prefix: Mapped[str] = mapped_column(String(60))
    starting_equity: Mapped[float] = mapped_column(Float, default=10_000.0)
    updated_at: Mapped[datetime] = mapped_column(default=utcnow, onupdate=utcnow)


class BotDecision(Base):
    """The journal — one row per decision, whether or not it became an order.

    The rows that matter most are the ones where nothing happened: `status`
    'blocked' with `blocked_by` naming the rail that stopped it. A log of fills
    tells you what the bot did; this tells you what it decided.
    """

    __tablename__ = "bot_decisions"

    id: Mapped[int] = mapped_column(primary_key=True)
    run_id: Mapped[str] = mapped_column(String(64), index=True)
    strategy: Mapped[str] = mapped_column(String(40), index=True)
    ticker: Mapped[str | None] = mapped_column(String(10), index=True, nullable=True)
    decided_at: Mapped[datetime] = mapped_column(default=utcnow, index=True)
    action: Mapped[str] = mapped_column(String(10))          # buy | sell | hold | skip
    reason: Mapped[str] = mapped_column(Text)                # human-readable, shown on the page
    inputs_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(16))          # submitted|filled|blocked|skipped|error|dry_run
    blocked_by: Mapped[str | None] = mapped_column(String(40), nullable=True)
    # Deterministic per (strategy, day, ticker, side) — replaying a retried
    # workflow finds the order already exists and skips instead of double-buying.
    client_order_id: Mapped[str | None] = mapped_column(String(80), index=True, nullable=True)
    qty: Mapped[float | None] = mapped_column(Float, nullable=True)
    notional: Mapped[float | None] = mapped_column(Float, nullable=True)
    # What the broker actually did with the order, written back by the next
    # live run (engine/bot/fill_sync). `qty`/`notional` are what was ASKED for;
    # these are what happened. Null until then, and for good on a row that
    # never reached the broker.
    filled_qty: Mapped[float | None] = mapped_column(Float, nullable=True)
    filled_avg_price: Mapped[float | None] = mapped_column(Float, nullable=True)
    filled_at: Mapped[datetime | None] = mapped_column(nullable=True)


class BotEquitySnapshot(Base):
    """Daily account value per strategy — powers every chart on the bot page.

    (strategy, date) is unique so a re-run on the same day updates rather than
    duplicating, which keeps the workflow safely retryable.
    """

    __tablename__ = "bot_equity_snapshots"
    __table_args__ = (UniqueConstraint("strategy", "date", name="uq_bot_equity_strategy_date"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    strategy: Mapped[str] = mapped_column(String(40), index=True)
    date: Mapped[date_] = mapped_column(index=True)
    equity: Mapped[float] = mapped_column(Float)
    cash: Mapped[float] = mapped_column(Float)
    positions_count: Mapped[int] = mapped_column(default=0)
    # SPY rebased to this strategy's starting equity, so the dashed benchmark
    # line on the page needs no arithmetic at render time.
    benchmark_equity: Mapped[float | None] = mapped_column(Float, nullable=True)


# --------------------------------------------------------------------------
# Usage counts. GLOBAL/shared like the caches above: no user_id, on purpose.
# --------------------------------------------------------------------------

class PageView(Base):
    """How many times a page was opened (or a button pressed) on a day, by role.

    Added after the Phase 0 usage audit found that seven features leave no trace
    of being used, so nothing could say whether to keep them.

    It is a count and nothing else: no user id, no email, no ticker, no typed
    text. `role` is owner, friend or guest. `page` is a page key ("health") or
    an action name ("screener.run"), checked against a strict pattern before it
    is stored (engine/page_views.py). One row per (day, page, role), so the
    table cannot grow past pages x roles x days.
    """

    __tablename__ = "page_views"

    day: Mapped[date_] = mapped_column(primary_key=True)      # UTC date
    page: Mapped[str] = mapped_column(String(40), primary_key=True)
    role: Mapped[str] = mapped_column(String(8), primary_key=True)
    views: Mapped[int] = mapped_column(default=0)
