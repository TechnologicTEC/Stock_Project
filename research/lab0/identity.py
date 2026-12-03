"""
Which company a ticker meant at the time.

SEC's live ticker list (company_tickers.json) only has companies that trade
today. A past index member is not in it, and its old ticker may now belong to
someone else ("FB" is an ETF today). Dated copies of the list, saved at the
time, say which company number (CIK) held a ticker then.

Nothing here picks between two candidates. `cik_at` reports every CIK seen for
the ticker inside the span, with how many copies showed it, and the caller
decides what counts as settled.
"""
from __future__ import annotations

import json
import re
from datetime import date, datetime, timedelta
from pathlib import Path

# Words too common in company names to count as agreement on their own.
_FILLER = {
    "a", "and", "bank", "co", "common", "companies", "company", "corp", "corporation", "first", "financial",
    "group", "holding", "holdings", "inc", "incorporated", "international", "limited", "llc", "lp", "ltd",
    "national", "new", "of", "plc", "sa", "stock", "the", "trust", "united", "us", "usa",
}


def _norm(ticker: str) -> str:
    return ticker.strip().upper().replace(".", "-").replace("/", "-")


def load_history(folder: Path) -> list[tuple[date, dict[str, tuple[str, str]]]]:
    """[(copy date, {TICKER: (10-digit CIK, company title)})], oldest first, from
    files named <YYYYMMDD>.json in `folder`."""
    out = []
    for path in sorted(Path(folder).glob("*.json")):
        if not re.fullmatch(r"\d{8}", path.stem):
            continue
        listing = json.loads(path.read_text(encoding="utf-8"))
        out.append((datetime.strptime(path.stem, "%Y%m%d").date(),
                    {_norm(str(e["ticker"])): (str(e["cik_str"]).zfill(10), e.get("title") or "")
                     for e in listing.values()}))
    return out


def cik_at(ticker: str, lo: date, hi: date, history, *, slack_days: int = 45) -> dict:
    """Every CIK `ticker` pointed to in the copies dated within `slack_days` of
    [lo, hi]: {"ciks": {cik: copies showing it}, "titles": {cik: latest title},
    "copies_in_span": copies looked at}."""
    wanted = _norm(ticker)
    first, last = lo - timedelta(days=slack_days), hi + timedelta(days=slack_days)
    ciks: dict[str, int] = {}
    titles: dict[str, str] = {}
    copies = 0
    for day, listing in history:
        if not first <= day <= last:
            continue
        copies += 1
        if wanted in listing:
            cik, title = listing[wanted]
            ciks[cik] = ciks.get(cik, 0) + 1
            titles[cik] = title
    return {"ciks": ciks, "titles": titles, "copies_in_span": copies}


def _words(name: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", name.lower()) if w not in _FILLER and len(w) > 1}


def names_agree(log_name: str, sec_names: list[str]) -> bool:
    """Whether the change log's company name shares a distinctive word with any
    of the SEC names. A check for a human to act on, not proof either way."""
    wanted = _words(log_name or "")
    return any(wanted & _words(name or "") for name in sec_names)


# --- is a price series the company's own? ---------------------------------------
#
# A price source answers for a symbol. Asked as of a day after a company's last
# trade, Alpaca answered for whatever the symbol has ever meant: Delphi
# Technologies came back joined to the earlier company on "DLPH" (measured 3 Dec
# 2026). "Keep the longest answer" then keeps the wrong one. The rule here does
# not look at length. A series is the company's own only if its traded bars fall
# on dates when SEC's dated lists carry that company's number.
#
# Alpaca's own asset list cannot do this job: a record has no dates, a reused
# symbol carries one name, and 85 of the 254 past members of 2021-26 have no
# record at all (measured 3 Dec 2026).

OWN, PADDED, SPLICED, NOT_COVERED = "own", "padded", "spliced", "not covered"


def listed_span(cik: str, history) -> dict | None:
    """When SEC's dated lists carried this company number, under any ticker:
    {"first_seen", "last_seen", "absent_before", "absent_after", "copies"}.

    `absent_before` is the last copy before `first_seen` that does not have it
    (None if the first copy already has it); `absent_after` the first copy after
    `last_seen` that does not (None if the newest copy still has it). The
    company's listing began after `absent_before` and ended before
    `absent_after`; inside those two nothing is known to be wrong. None if no
    copy has the number."""
    wanted = str(cik).zfill(10)
    days = [day for day, _ in history]
    seen = [day for day, listing in history if any(c == wanted for c, _ in listing.values())]
    if not seen:
        return None
    first, last = seen[0], seen[-1]
    return {"first_seen": first, "last_seen": last, "copies": len(seen),
            "absent_before": max((d for d in days if d < first), default=None),
            "absent_after": min((d for d in days if d > last), default=None)}


def series_verdict(bars: list[tuple[date, float | None]], member_first: date, member_last: date,
                   span: dict) -> dict:
    """Judge a daily series, given as (day, volume) pairs, against the company's
    listing dates (`listed_span`) and the dates it was an index member.

    NOT_COVERED: no traded bar while it was a member.
    SPLICED: traded bars on dates when SEC's lists no longer, or not yet, carried
             the company: they are someone else's.
    PADDED: nothing foreign, but the series runs on after the last trade as bars
            with no volume.
    OWN: none of the above.
    A bar counts as traded when its volume is above zero. Dates and volumes
    only: no price is read."""
    days = sorted(bars)
    traded = [day for day, volume in days if volume and volume > 0]
    out = {"bars": len(days), "first": days[0][0] if days else None, "last": days[-1][0] if days else None,
           "first_traded": traded[0] if traded else None, "last_traded": traded[-1] if traded else None,
           "padded_bars": sum(1 for day, _ in days if traded and day > traded[-1]),
           "traded_before_listing": 0, "traded_after_listing": 0, "first_foreign_bar": None}
    before = [d for d in traded if span["absent_before"] and d < span["absent_before"]]
    after = [d for d in traded if span["absent_after"] and d > span["absent_after"]]
    out["traded_before_listing"], out["traded_after_listing"] = len(before), len(after)
    if after:
        out["first_foreign_bar"] = after[0]
    if not any(member_first <= d <= member_last for d in traded):
        out["verdict"] = NOT_COVERED
    elif before or after:
        out["verdict"] = SPLICED
    elif out["padded_bars"]:
        out["verdict"] = PADDED
    else:
        out["verdict"] = OWN
    return out


def own_bars(frame, span: dict | None, *, left_on: date | None = None):
    """The part of a daily frame (indexed by date, with a `volume` column) that
    is the company's own, by the identity rule:

    - nothing before SEC's lists could have carried the company, and nothing
      after the first copy that no longer does (`listed_span`; `span` None when
      no dated list covers the company, as before 2021);
    - nothing on or after `left_on`, the day the company is known to have left
      (a change-log or extra_changes.csv date), when the caller has one. SEC's
      copies are weeks apart, so this is the sharper cut;
    - and the series ends at its last bar with volume
      (`past_prices.end_at_last_trade`): padding never counts as trading."""
    from research.lab0 import past_prices

    keep = frame
    if span and span.get("absent_before"):
        keep = keep[keep.index >= span["absent_before"]]
    if span and span.get("absent_after"):
        keep = keep[keep.index <= span["absent_after"]]
    if left_on:
        keep = keep[keep.index < left_on]
    return past_prices.end_at_last_trade(keep)
