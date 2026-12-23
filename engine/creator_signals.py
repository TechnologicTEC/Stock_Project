"""
Creator Signals orchestrator (docs/creator-signals-plan.md).

Phase 1: for each active creator, poll the channel feed, find videos we haven't
seen, fetch each transcript, and store a `creator_videos` row. Extraction +
screening (populating `video_mentions`) arrives in Phase 2.

Runs as a scheduled job (scripts/scan_creators.py) as the least-privilege
`copilot_app` role — these tables are global/shared, not per-user, and that role
has an all-rows policy on them. Idempotent: a video is
stored once (deduped by `video_id`), and transient failures (`blocked`/`error`)
are deliberately NOT persisted so the next run retries them.
"""
from __future__ import annotations

from datetime import datetime, timedelta

from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError

from db.models import Creator, CreatorVideo, VideoMention
from db.session import get_session
from engine import creator_digest, ticker_extraction
from engine.data_sources import youtube_client
from engine.time_utils import utcnow

# Seeded on first run; adding creators later is data, not code.
DEFAULT_CREATORS = [
    {"channel_id": "UC0BGhWsIbV7Dm-lsvhdlMbA", "handle": "@ZipTrader", "display_name": "ZipTrader"},
]

# transcript_status values we persist immediately (terminal). blocked/error are
# left unstored so the video is re-detected and retried on the next run.
# not_english is terminal: English was asked for by name, so asking again would
# only spend another Supadata credit on the same answer. Stored without a
# transcript, so it is never extracted from (extraction reads status "ok").
_PERSIST_STATUSES = {"ok", "no_captions", "not_english"}

# How long a video waits for Gemini when the model fails for a reason that is not
# obviously temporary (a broken SDK, a changed API). Each scan in that window
# retries it and logs a WARNING the daily log check reports; after it, the
# keyword match is stored so a lasting break can't leave a video unread forever.
# Two days: two daily log checks, and time to pin or fix a library. Measured
# from when the video was stored (processed_at).
MODEL_FAILURE_GRACE = timedelta(days=2)


def seed_default_creators() -> int:
    """Insert any DEFAULT_CREATORS not already present. Returns how many added.
    Idempotent and tolerant of a concurrent inserter — the page calls this on
    every render, so two tabs must not collide on the unique channel_id."""
    added = 0
    for spec in DEFAULT_CREATORS:
        with get_session() as s:
            if s.execute(select(Creator.id).where(Creator.channel_id == spec["channel_id"])).scalar_one_or_none():
                continue
        try:
            with get_session() as s:
                s.add(Creator(**spec))
            added += 1
        except IntegrityError:
            pass  # someone else seeded it between the check and the insert
    return added


def add_creator(url_or_handle: str) -> dict:
    """Resolve a channel URL/@handle and add it (or re-activate it if present).
    Returns {channel_id, display_name, reactivated}."""
    info = youtube_client.resolve_channel(url_or_handle)
    with get_session() as s:
        existing = s.execute(select(Creator).where(Creator.channel_id == info["channel_id"])).scalar_one_or_none()
        if existing is not None:
            existing.active = True
            if not existing.display_name and info.get("display_name"):
                existing.display_name = info["display_name"]
            return {"channel_id": existing.channel_id, "display_name": existing.display_name, "reactivated": True}
        s.add(Creator(channel_id=info["channel_id"], handle=info.get("handle"),
                      display_name=info.get("display_name")))
    return {"channel_id": info["channel_id"], "display_name": info.get("display_name"), "reactivated": False}


def set_creator_active(channel_id: str, active: bool) -> bool:
    """Enable/disable a creator (disabled ones are skipped by scans; their stored
    videos stay). Returns False if the channel isn't known."""
    with get_session() as s:
        c = s.execute(select(Creator).where(Creator.channel_id == channel_id)).scalar_one_or_none()
        if c is None:
            return False
        c.active = active
        return True


def list_creators() -> list[dict]:
    """All creators (for the management UI), oldest first."""
    with get_session() as s:
        return [{"channel_id": c.channel_id, "display_name": c.display_name or c.handle or c.channel_id,
                 "handle": c.handle, "active": c.active}
                for c in s.execute(select(Creator).order_by(Creator.added_at)).scalars()]


def _already_stored(video_id: str) -> bool:
    with get_session() as s:
        return s.execute(
            select(CreatorVideo.id).where(CreatorVideo.video_id == video_id)
        ).scalar_one_or_none() is not None


def _process_video(creator: Creator, video: dict, summary: dict) -> None:
    """Store a newly-seen video (extraction happens later in _extract_pending)."""
    if _already_stored(video["video_id"]):
        return
    status, transcript = youtube_client.get_transcript(video["video_id"])
    summary["new_videos"] += 1
    summary[status] = summary.get(status, 0) + 1

    if status not in _PERSIST_STATUSES:
        print(f"    {video['video_id']} {status} (not stored — will retry): {video['title'][:60]}", flush=True)
        return

    with get_session() as s:
        s.add(CreatorVideo(
            creator_id=creator.id, video_id=video["video_id"], title=video["title"], url=video["url"],
            published_at=video["published_at"], transcript_status=status, transcript=transcript,
            processed_at=utcnow(),
        ))
    chars = len(transcript) if transcript else 0
    print(f"    {video['video_id']} {status} ({chars} chars): {video['title'][:60]}", flush=True)


def _screen_and_store_mentions(video_id: str, transcript: str, *, allow_fallback: bool = True) -> int:
    """Extract tickers, snapshot each one's screener score, store `video_mentions`.
    Returns the count. Raises if extraction should be retried later (e.g. the LLM
    hit a transient quota error) — the caller then leaves the retry flag unset."""
    from engine import screener  # local: heavy import kept off module load

    # may raise TransientExtractionError (also for any model failure while allow_fallback is False)
    mentions = ticker_extraction.extract_mentions(transcript, allow_fallback=allow_fallback)
    if not mentions:
        print(f"    {video_id} mentions: none", flush=True)
        return 0
    # Before anything is stored: a mention from a paid segment must never be
    # stored as the creator's own view, even for one run. May raise
    # TransientExtractionError too, which defers the whole video.
    from engine import sponsorship
    paid = sponsorship.sponsored_tickers(transcript, mentions)
    for m in mentions:
        m.sponsored = m.ticker in paid

    scored = {}
    try:
        for r in screener.screen_tickers([m.ticker for m in mentions]):
            scored[r.ticker] = r
    except Exception as exc:
        print(f"    {video_id} screen FAILED (mentions kept, scores blank): {type(exc).__name__}: {exc}", flush=True)

    with get_session() as s:
        # Replace, never add to, this video's mentions. Saving them and marking
        # the video extracted are two steps (_extract_pending), so a run that
        # dies between them extracts the video again next time — and without
        # this the second save doubled its mentions, which the creator bot
        # counts toward a name's entry. Same transaction as the inserts.
        s.execute(delete(VideoMention).where(VideoMention.video_id == video_id))
        for m in mentions:
            r = scored.get(m.ticker)
            s.add(VideoMention(
                video_id=video_id, ticker=m.ticker, company_name=m.company_name, stance=m.stance,
                confidence=m.confidence, screener_score=(r.overall_score if r else None),
                recommendation=(r.recommendation if r else None), screened_at=utcnow(),
                sponsored=m.sponsored,
            ))
    labels = [f"{m.ticker}[{m.stance}{', sponsored' if m.sponsored else ''}]" for m in mentions]
    print(f"    {video_id} mentions: {', '.join(labels)}", flush=True)
    return len(mentions)


def _mark_extracted(video_id: str) -> None:
    with get_session() as s:
        v = s.execute(select(CreatorVideo).where(CreatorVideo.video_id == video_id)).scalar_one_or_none()
        if v is not None:
            v.mentions_extracted_at = utcnow()


def _extract_pending(summary: dict, limit: int = 25) -> list[str]:
    """Extract+screen every captioned video not yet extracted — this run's new
    videos plus any whose extraction failed before (retry). On success the retry
    flag is set; a transient/failed extraction leaves it unset to try again.
    Returns the ids of videos that yielded at least one mention (for the digest)."""
    with get_session() as s:
        pending = [(v.video_id, v.transcript, v.processed_at) for v in s.execute(
            select(CreatorVideo).where(
                CreatorVideo.transcript_status == "ok",
                CreatorVideo.transcript.is_not(None),
                CreatorVideo.mentions_extracted_at.is_(None),
            ).order_by(CreatorVideo.processed_at.desc()).limit(limit)
        ).scalars().all()]

    with_mentions: list[str] = []
    now = utcnow()
    for video_id, transcript, processed_at in pending:
        # Inside the grace period a model failure defers; after it, the keyword match is kept.
        past_grace = processed_at is None or now - processed_at >= MODEL_FAILURE_GRACE
        try:
            found = _screen_and_store_mentions(video_id, transcript, allow_fallback=past_grace)
            summary["mentions"] = summary.get("mentions", 0) + found
            _mark_extracted(video_id)
            if found:
                with_mentions.append(video_id)
        except Exception as exc:
            summary["extract_deferred"] = summary.get("extract_deferred", 0) + 1
            print(f"    {video_id} extract deferred (will retry): {type(exc).__name__}: {exc}", flush=True)
    return with_mentions


def scan_creators(video_limit: int = 15) -> dict:
    """Poll active creators for new videos, store them, then extract+screen any
    videos still pending. Returns a summary."""
    seed_default_creators()
    summary: dict = {"creators": 0, "new_videos": 0}
    with get_session() as s:
        creators = s.execute(select(Creator).where(Creator.active.is_(True))).scalars().all()

    for creator in creators:
        summary["creators"] += 1
        print(f"  {creator.display_name or creator.channel_id}:", flush=True)
        try:
            videos = youtube_client.latest_videos(creator.channel_id, limit=video_limit)
        except Exception as exc:
            print(f"    feed FAILED: {type(exc).__name__}: {exc}", flush=True)
            continue
        for video in videos:
            _process_video(creator, video, summary)

    newly_mentioned = _extract_pending(summary)
    # Only email when this run actually turned up new stock mentions.
    if newly_mentioned and creator_digest.send_digest(signals_for_videos(newly_mentioned)):
        summary["digest_sent"] = True

    print(f"\ndone: {summary}", flush=True)
    return summary


def _shape(s, video: CreatorVideo, creators: dict) -> dict:
    """One video + its mentions (best screener score first) in read-model form."""
    mentions = s.execute(select(VideoMention).where(VideoMention.video_id == video.video_id)).scalars().all()
    mentions.sort(key=lambda m: (m.screener_score is None, -(m.screener_score or 0.0), m.ticker))
    return {
        "video_id": video.video_id, "title": video.title, "url": video.url,
        "published_at": video.published_at, "creator": creators.get(video.creator_id, "Unknown"),
        "mentions": [{
            "ticker": m.ticker, "company_name": m.company_name, "stance": m.stance,
            "screener_score": m.screener_score, "recommendation": m.recommendation,
            "confidence": m.confidence, "sponsored": bool(m.sponsored),
        } for m in mentions],
    }


def _creator_names(s) -> dict:
    return {c.id: (c.display_name or c.handle or c.channel_id) for c in s.execute(select(Creator)).scalars()}


def recent_signals(limit_videos: int = 12) -> list[dict]:
    """Recent captioned videos and their screened mentions, newest first — the
    read model for the Creator Signals page. Global/shared data (no user scope)."""
    with get_session() as s:
        creators = _creator_names(s)
        rows = s.execute(
            select(CreatorVideo).where(CreatorVideo.transcript_status == "ok")
            .order_by(CreatorVideo.processed_at.desc()).limit(limit_videos * 3)
        ).scalars().all()
        rows.sort(key=lambda v: (v.published_at or v.processed_at), reverse=True)
        return [_shape(s, v, creators) for v in rows[:limit_videos]]


LEADERBOARD_DAYS = 90        # "the past 3 months"
LEADERBOARD_MIN_MENTIONS = 2  # a single mention is noise; twice is a pattern

# The shorter window shown beside the 90-day one. It is 30 because that is the
# window `creator_conviction` actually decides in — the page's job here is to
# show what the bot sees, so a name can be read as "nine mentions, but only two
# that count". Reading a 3-month tally as the bot's evidence is a live source of
# confusion: MU had nine mentions on record and two inside the bot's window, and
# of the nine, three were bearish. A test pins this equal to the strategy's
# WINDOW_DAYS rather than an import, which would drag alpaca-py into this page.
BOT_WINDOW_DAYS = 30

_STANCES = ("bullish", "bearish", "neutral", "unknown")


def _naive(value: datetime | None) -> datetime | None:
    """Guard the naive-UTC convention (engine/time_utils.py) at the comparison."""
    if value is None or value.tzinfo is None:
        return value
    return value.replace(tzinfo=None)


def mention_leaderboard(days: int = LEADERBOARD_DAYS,
                        min_mentions: int = LEADERBOARD_MIN_MENTIONS,
                        recent_days: int | None = None) -> list[dict]:
    """Tickers a creator keeps coming back to. `video_mentions` holds one row per
    (video, ticker), so the count *is* the number of distinct videos that
    discussed it, within `days` of the video's publish date.

    Repetition is attention, not conviction — the page says so. Nothing is
    backfilled: the window simply covers whatever has been scanned.

    `recent_days` adds a SECOND, shorter tally to every row — `recent_mentions`
    and `recent_stances`, counted the same way over the last `recent_days`. It
    is a parameter rather than a second call because this query reads every
    mention row and windows them in Python, so asking twice would double the
    scan to re-derive numbers the first pass already had in hand. Left None,
    the extra keys are absent and existing callers are untouched.
    """
    cutoff = utcnow() - timedelta(days=days)
    recent_cutoff = (utcnow() - timedelta(days=recent_days)) if recent_days else None
    with get_session() as s:
        rows = s.execute(
            select(VideoMention, CreatorVideo.published_at, CreatorVideo.processed_at,
                   CreatorVideo.title, CreatorVideo.url)
            .join(CreatorVideo, CreatorVideo.video_id == VideoMention.video_id)
            # A paid segment is an advert, not the creator coming back to a
            # stock — the owner, 16 Oct 2026. See engine/sponsorship.
            .where(VideoMention.sponsored.is_(False))
        ).all()

    tally: dict[str, dict] = {}
    for mention, published_at, processed_at, title, url in rows:
        when = _naive(published_at) or _naive(processed_at)
        if when is None or when < cutoff:
            continue

        entry = tally.setdefault(mention.ticker, {
            "ticker": mention.ticker, "company_name": None, "mentions": 0,
            "stances": dict.fromkeys(_STANCES, 0), "last_seen": None,
            "screener_score": None, "recommendation": None, "videos": [],
            "_scored_at": None,
            **({"recent_mentions": 0, "recent_stances": dict.fromkeys(_STANCES, 0)}
               if recent_cutoff else {}),
        })
        stance = mention.stance if mention.stance in _STANCES else "unknown"
        entry["mentions"] += 1
        entry["stances"][stance] += 1
        if recent_cutoff and when >= recent_cutoff:
            entry["recent_mentions"] += 1
            entry["recent_stances"][stance] += 1
        if not entry["company_name"] and mention.company_name:
            entry["company_name"] = mention.company_name
        if entry["last_seen"] is None or when > entry["last_seen"]:
            entry["last_seen"] = when
        # keep the most recent screener snapshot for the ticker
        scored_at = _naive(mention.screened_at)
        if scored_at and (entry["_scored_at"] is None or scored_at > entry["_scored_at"]):
            entry["_scored_at"] = scored_at
            entry["screener_score"] = mention.screener_score
            entry["recommendation"] = mention.recommendation
        entry["videos"].append({"title": title, "url": url, "published_at": when, "stance": mention.stance})

    board = [e for e in tally.values() if e["mentions"] >= min_mentions]
    for entry in board:
        entry.pop("_scored_at", None)
        entry["videos"].sort(key=lambda v: v["published_at"], reverse=True)
    board.sort(key=lambda e: (-e["mentions"], -(e["last_seen"].timestamp() if e["last_seen"] else 0), e["ticker"]))
    return board


def mention_history(tickers, since: datetime) -> dict[str, list[tuple[datetime, str]]]:
    """{TICKER: [(when, stance), ...]} for every mention at or after `since`,
    oldest first.

    For the creator bot's holding clock, which needs every mention since a
    position was bought — and a position kept alive by repeat mentions can have
    been bought long before the 30-day window `mention_leaderboard` reads. The
    date rule matches that function's: a video's publish time, falling back to
    when it was processed.
    """
    wanted = sorted({(t or "").upper() for t in tickers if t})
    if not wanted:
        return {}
    with get_session() as s:
        rows = s.execute(
            select(VideoMention.ticker, VideoMention.stance,
                   CreatorVideo.published_at, CreatorVideo.processed_at)
            .join(CreatorVideo, CreatorVideo.video_id == VideoMention.video_id)
            .where(VideoMention.ticker.in_(wanted))
            .where(VideoMention.sponsored.is_(False))   # a paid segment adds no days
        ).all()

    out: dict[str, list[tuple[datetime, str]]] = {}
    for ticker, stance, published_at, processed_at in rows:
        when = _naive(published_at) or _naive(processed_at)
        if when is None or when < since:
            continue
        out.setdefault(ticker.upper(), []).append(
            (when, stance if stance in _STANCES else "unknown"))
    for events in out.values():
        events.sort()
    return out


def ticker_stance(ticker: str, days: int = LEADERBOARD_DAYS) -> dict | None:
    """Recent creator sentiment for ONE ticker: {mentions, counts, stance} where
    `stance` is the leading bullish/bearish/neutral. None if not mentioned in the
    window. Used by the cross-signal summary (engine/signals.py)."""
    ticker = ticker.strip().upper()
    cutoff = utcnow() - timedelta(days=days)
    with get_session() as s:
        rows = s.execute(
            select(VideoMention.stance, CreatorVideo.published_at, CreatorVideo.processed_at)
            .join(CreatorVideo, CreatorVideo.video_id == VideoMention.video_id)
            .where(VideoMention.ticker == ticker)
            .where(VideoMention.sponsored.is_(False))   # an advert is not sentiment
        ).all()

    counts = {"bullish": 0, "bearish": 0, "neutral": 0}
    for stance, published_at, processed_at in rows:
        when = _naive(published_at) or _naive(processed_at)
        if when is None or when < cutoff:
            continue
        counts[stance if stance in counts else "neutral"] += 1
    total = sum(counts.values())
    if not total:
        return None
    return {"mentions": total, "counts": counts, "stance": max(counts, key=counts.get)}


def signals_for_videos(video_ids: list[str]) -> list[dict]:
    """The same read model, restricted to specific videos — used by the digest."""
    if not video_ids:
        return []
    with get_session() as s:
        creators = _creator_names(s)
        rows = s.execute(select(CreatorVideo).where(CreatorVideo.video_id.in_(video_ids))).scalars().all()
        rows.sort(key=lambda v: (v.published_at or v.processed_at), reverse=True)
        return [_shape(s, v, creators) for v in rows]
