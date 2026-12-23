"""
Which company's annual report shows the traded ticker (the owner's rules of 4 Dec
2026 for names with more than one candidate company).

- Parent against subsidiary: the company that issued the listed shares, whose
  annual report cover shows the traded ticker.
- Old company against successor: the company filing reports under that ticker
  during the membership months.

From 2019 a report's cover has a "Trading Symbol(s)" column. Before that the
cover names the class of stock and the exchange, and the report says further
in that the stock trades "under the symbol ...". Either is the company saying,
in its own filing, which ticker is its own.

Everything here reads text. Nothing fetches, and nothing decides: the calling
script applies the rules and a person reads what it cannot settle.
"""
from __future__ import annotations

import html
import re

COVER_CHARS = 30_000            # a report's cover and its first pages, as text
_TAG = re.compile(r"<[^>]+>")
_EXCHANGES = r"(?:NYSE American|NYSE|NASDAQ|NASD|Nasdaq|AMEX|BATS|CBOE|OTC)"


def as_text(page: str) -> str:
    """A filing's HTML as plain text on one line of single spaces."""
    text = re.sub(r"(?is)<script.*?</script>|<style.*?</style>|<ix:header.*?</ix:header>", " ", page)
    text = html.unescape(_TAG.sub(" ", text)).replace("\xa0", " ")
    return re.sub(r"\s+", " ", text).strip()


def _ticker_pattern(ticker: str) -> str:
    """The ticker as a whole word; a share class may be written with a dot, a dash or a space."""
    parts = re.split(r"[.\-/ ]", ticker.upper())
    body = r"[.\-/ ]?".join(re.escape(part) for part in parts)
    return r"(?<![A-Za-z0-9.])" + body + r"(?![A-Za-z0-9]|[.\-][A-Za-z])"


def states_ticker(text: str, ticker: str) -> list[dict]:
    """Places where the text says `ticker` is the company's trading symbol:
    within 200 characters after the word "symbol" in the same sentence, or as
    "(EXCHANGE: TICKER)". Each is {"where": "cover" | "body", "snippet"}."""
    wanted = _ticker_pattern(ticker)
    # Up to 260 characters on from the word "symbol", stopping at the end of a sentence (a full stop,
    # a space and a capital) so that a ticker in the NEXT sentence does not count. "$0.01" is not one.
    patterns = (r"(?i:symbols?)\b(?:(?!\.\s+[A-Z])[^;]){0,260}?" + wanted,
                r"\(\s*" + _EXCHANGES + r"\s*:\s*" + wanted + r"\s*\)")
    hits, seen = [], set()
    for pattern in patterns:
        for match in re.finditer(pattern, text):
            start = max(0, match.start() - 60)
            snippet = text[start:match.end() + 20].strip()
            if match.start() // 200 in seen:
                continue
            seen.add(match.start() // 200)
            hits.append({"where": "cover" if match.start() < COVER_CHARS else "body", "at": match.start(),
                         "snippet": snippet[:240]})
    return sorted(hits, key=lambda hit: hit["at"])


def registered_shares_section(text: str, *, length: int = 900) -> str:
    """The cover's "registered pursuant to Section 12(b)" passage, for a person
    to read which registrant's shares are listed. "" when there is none."""
    match = re.search(r"(?i)registered\s+pursuant\s+to\s+section\s+12\s*\(b\)", text[:COVER_CHARS * 2])
    return text[match.start():match.start() + length] if match else ""


def names_for_ticker(page_text: str, ticker: str) -> list[str]:
    """The phrase before each "(EXCHANGE: TICKER)" in a text: the name the
    writer gave the company with that ticker. The phrase may start with other
    words ("S&P MidCap 400 constituent ..."); `name_tails` deals with that."""
    pattern = r"([A-Z0-9][^()]{1,90}?)\s*\(\s*" + _EXCHANGES + r"\s*:\s*" + re.escape(ticker) + r"\s*\)"
    out = []
    for match in re.finditer(pattern, page_text):
        # Cut at a verb that introduces the company, never at "and": a name can hold one
        # ("Apartment Investment and Management Co."). Leading words are left for `name_tails`.
        phrase = re.split(r"\bwill replace\s+|\breplace\s+|\bacquire[ds]?\s+|\bacquiring\s+",
                          match.group(1))[-1].strip()
        if phrase and phrase not in out:
            out.append(phrase)
    return out


def name_tails(phrase: str) -> list[str]:
    """The phrase, then the phrase without its first word, and so on: the
    company's name is the longest tail that SEC's name list knows."""
    words = phrase.split()
    return [" ".join(words[i:]) for i in range(len(words))]


COVER_COLUMN_FROM = "2019-07-01"     # covers carry a trading-symbol column in reports filed from about here


def companies_stating(candidates: list[dict]) -> list[dict]:
    """The candidates whose own annual reports state the ticker, each with the
    reports that do: [{"cik", "reports": [{"filed", "accession", "where"}]}].

    A report filed from COVER_COLUMN_FROM counts only if the ticker is on its
    cover: those covers have a trading-symbol column, and a mention further in
    is then usually about another company. An earlier report counts wherever
    it says it, because its cover has no such column."""
    out = []
    for candidate in candidates:
        stating = []
        for report in candidate.get("annual_reports", []):
            places = {hit["where"] for hits in report.get("states_ticker", {}).values() for hit in hits}
            if not places or (report["filed"] >= COVER_COLUMN_FROM and "cover" not in places):
                continue
            stating.append({"filed": report["filed"], "accession": report["accession"],
                            "where": "cover" if "cover" in places else "body"})
        if stating:
            out.append({"cik": candidate["cik"], "reports": stating})
    return out
