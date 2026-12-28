"""
The universe table (plan task 2.12; PROGRAM.md Section 5): one row for each
index member each month. Keyed on the SEC company number, not the ticker,
because tickers get reused.

    date, month, cik, ticker, universe, in_universe, sector, sic, industry,
    price_day, close, price_stale, adv_dollar, adv_days,
    market_cap, shares, share_count_source, share_count_on,
    share_count_age_days, no_market_cap_why

What each column rests on:
  cik          the company the key was that month
               (research.lab.company_numbers.number_for)
  sector       the lab's one sector source: the company's SEC industry code,
               mapped once (research.lab.sectors). None is "not known", which
               is not the "General" sector.
  close        the close as traded on the newest of the name's OWN bars on or
               before the day (the rulings on whose bars are whose are applied
               by research.lab.prices.own_bars)
  price_stale  True when that bar is more than 14 days before the day: the
               leaderboard's own rule (engine.screener.MAX_PRICE_AGE_DAYS,
               imported, so the two cannot drift apart)
  adv_dollar   average daily dollar volume: the mean of close x volume over
               the last 21 traded bars up to the price day. THE 21 IS THE
               LEAD'S FIGURE (one month of trading; PROGRAM.md does not give a
               window) and is for the owner to confirm. None when the price is
               stale.
  market_cap   the lab's market cap, VERSION 1 (research.lab.market_cap
               .v1_on_day; its limits are in research/lab/README.md): the
               newer of the cover-page count and the engine's tag, at most
               200 days old, a zero count no count, a jump held until it is
               accepted (rule C); for a name with more than one class of
               share the count its ruling gives; scaled for any split since,
               times the close. None, with the reason in no_market_cap_why,
               where there is no count, the price is stale, or the figure is
               outside $0.2 billion to $20 trillion (6 trillion in the tables
               built on 5 Dec 2026; the same name-months either way).
  market_cap_unchecked
               the same figure before the plausibility check, so that what
               the check took away can be listed and the check undone
  share_count_how
               "the newest count, accepted", "the last accepted count: the
               newest is pending", or the ruling for names with more than
               one class of share

A price LEVEL on a day is read. No price change and no return, so the
pre-September-2021 lock is not touched.
"""
from __future__ import annotations

from bisect import bisect_right
from datetime import date

from engine.screener import MAX_PRICE_AGE_DAYS
from research.lab import market_cap, sectors

ADV_DAYS = 21
COLUMNS = ("date", "month", "cik", "ticker", "universe", "in_universe", "sector", "sic", "industry",
           "price_day", "close", "price_stale", "adv_dollar", "adv_days",
           "market_cap", "market_cap_unchecked", "shares", "share_count_source", "share_count_how", "share_count_on",
           "share_count_age_days", "no_market_cap_why")


def price_on(bars: list[tuple], as_of: date) -> dict:
    """The name's price facts on `as_of` from its own traded bars, [(day, close as traded, volume)] in
    date order: {"price_day", "close", "price_stale", "adv_dollar", "adv_days"}. A bar after the day is
    never used. Every value is None (and adv_days 0) where there is no bar on or before the day."""
    i = bisect_right([bar[0] for bar in bars], as_of)
    if not i:
        return {"price_day": None, "close": None, "price_stale": None, "adv_dollar": None, "adv_days": 0}
    day, close, _ = bars[i - 1]
    stale = (as_of - day).days > MAX_PRICE_AGE_DAYS
    window = [] if stale else bars[max(0, i - ADV_DAYS):i]
    return {"price_day": day, "close": float(close), "price_stale": stale,
            "adv_dollar": sum(c * v for _, c, v in window) / len(window) if window else None, "adv_days": len(window)}


def row(*, key: str, universe: str, month: str, as_of: date, cik: str | None, sic, industry: str | None,
        counts: dict | None, bars: list[tuple], splits: list[tuple], class_ruling: str | None = None,
        class_count: dict | None = None, plausible: tuple[float, float] | None = market_cap.PLAUSIBLE, deals: dict | None = None,
        rulings: frozenset = market_cap.RULINGS, ruled: dict | None = None) -> dict:
    """One member's row for one month.

    counts         research.lab.market_cap.accepted_counts of the month's company, walked with this
                   key's splits; None where it has no SEC company number or no facts file
    bars           its own traded bars (research.lab.prices.own_bars)
    splits         its splits, [(first day on the new basis, factor)]
    class_ruling   the key's ruling where it has more than one class of share, else None
    class_count    research.lab.share_classes.count_on's answer for the month
    plausible      the plausibility check's range; None leaves it off (only to measure the check)
    deals          the month's company's deals and S-4s (research.lab.deals.on_disk)
    rulings        the rulings of 25 Dec 2026 and after that hold (research.lab.market_cap.RULINGS)
    ruled          research.lab.ruled_counts.on's answer for the month, or None"""
    price = price_on(bars, as_of)
    if price["price_stale"]:
        cap = {"market_cap": None, "why": f"the price is over {MAX_PRICE_AGE_DAYS} days old"}
    else:
        cap = market_cap.v1_on_day(counts=counts, as_of=as_of, raw_close=price["close"], splits=splits,
                                   class_ruling=class_ruling, class_count=class_count, plausible=plausible, deals=deals, rulings=rulings, ruled=ruled)
    return {"date": as_of, "month": month, "cik": cik, "ticker": key, "universe": universe, "in_universe": True,
            "sector": sectors.bucket_for_sic(sic) if cik else None, "sic": str(sic) if sic is not None else None,
            "industry": industry,
            "price_day": price["price_day"], "close": price["close"], "price_stale": price["price_stale"],
            "adv_dollar": price["adv_dollar"], "adv_days": price["adv_days"],
            "market_cap": cap["market_cap"], "market_cap_unchecked": cap.get("market_cap_unchecked"), "shares": cap.get("shares"),
            "share_count_source": cap.get("source"), "share_count_how": cap.get("how"),
            "share_count_on": cap.get("counted_on"), "share_count_age_days": cap.get("age_days"),
            "no_market_cap_why": cap.get("why")}
