"""
Sector coverage of a universe, from copied `profile:<TICKER>` rows.

A stock with no sector is scored on the generic valuation curves instead of its
sector's, with no error. The engine's historical rebuild falls back that way
silently (engine/screener_history.py:86-99), so research code (a) counts the
names it would happen to before scoring anything and (b) passes each name's
sector in explicitly, using the engine's own classifier.

Three different ways a name ends up on the generic curves, kept apart because
they have different fixes:
- no_profile: no row at all for the ticker;
- no_industry: a profile with an empty industry;
- unmatched_industry: a real industry string that none of the engine's sector
  keywords match (the "General" bucket by design or by a gap in the keywords).
"""
from __future__ import annotations

import json


def _profiles(profile_rows: list[dict]) -> dict[str, dict]:
    out = {}
    for row in profile_rows:
        ticker = row["cache_key"].split(":", 1)[1].strip().upper()
        out[ticker] = json.loads(row["value_json"]) or {}
    return out


def sector_coverage(tickers: list[str], profile_rows: list[dict]) -> dict:
    """Where each of `tickers` lands. Every ticker is in exactly one of
    no_profile, no_industry, unmatched_industry, or a matched bucket."""
    from engine import screener

    profiles = _profiles(profile_rows)
    out = {"n_tickers": 0, "no_profile": [], "no_industry": [], "unmatched_industry": {}, "buckets": {}}
    for raw in tickers:
        ticker = raw.strip().upper()
        out["n_tickers"] += 1
        profile = profiles.get(ticker)
        industry = (profile or {}).get("sector")
        bucket = screener.classify_sector_bucket(industry)
        if profile is None:
            out["no_profile"].append(ticker)
        elif not industry:
            out["no_industry"].append(ticker)
        elif bucket == screener.DEFAULT_SECTOR_BUCKET:
            out["unmatched_industry"][ticker] = industry
        out["buckets"][bucket] = out["buckets"].get(bucket, 0) + 1
    return out


def profile_inputs(tickers: list[str], profile_rows: list[dict]) -> dict[str, tuple]:
    """{TICKER: (sector bucket, raw industry, company name)} for the names that
    have a profile: the triple engine.screener_history._profile_bits builds, to be
    passed as inputs['profile']. A name with no profile is left out, so the
    caller has to decide what to do about it."""
    from engine import screener

    profiles = _profiles(profile_rows)
    out = {}
    for raw in tickers:
        ticker = raw.strip().upper()
        profile = profiles.get(ticker)
        if profile is None:
            continue
        industry = profile.get("sector") or None
        out[ticker] = (screener.classify_sector_bucket(industry), industry, profile.get("name"))
    return out


def bucket_for_sic(sic: str | None, known: list[tuple[str, str]]) -> tuple[str | None, int]:
    """(sector bucket, digits matched) for a name that has no profile, from its SEC
    industry code: the bucket most common among `known` (code, bucket) pairs of
    names that have both, matching on 4 digits, then 3, then 2. (None, 0) when
    nothing matches. A tie goes to the alphabetically first bucket, so the
    answer does not depend on the order of `known`.

    This is a fallback, and a rough one: measure how often it agrees with the
    profiles before leaning on it."""
    code = str(sic or "").strip()
    if not code:
        return None, 0
    for digits in (4, 3, 2):
        counts: dict[str, int] = {}
        for other, bucket in known:
            if str(other)[:digits] == code[:digits] and len(str(other)) >= digits and len(code) >= digits:
                counts[bucket] = counts.get(bucket, 0) + 1
        if counts:
            return min(counts, key=lambda b: (-counts[b], b)), digits
    return None, 0
