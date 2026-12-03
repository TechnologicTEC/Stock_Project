"""
Index membership by date, rebuilt from public change logs.

The platform applies today's S&P 500 and S&P 400 lists to every past date
(engine/universe.py:20-24). To measure what that costs, membership on a past
date is rebuilt by starting from today's list and undoing, newest first, every
logged change that took effect after that date.

Sources (raw wikitext, cached under research/data/raw/wikipedia/<date>/):
- "Historical components of the S&P 500": the S&P 500 change log.
- "List of S&P 400 companies": the mid-cap list and its change log.
- "List of S&P 500 companies": today's list with date added and CIK.

A change log is a volunteer-edited table. `members_on` therefore reports every
change that does not fit (an addition that is not a member when undone, a removal
that already is), and the caller checks the rebuilt member count against the
tolerance registered in research/registry/ws-00.yaml (WS00-U0). The log does not
record ticker renames, so those are passed in separately.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, datetime

_DATE_FORMATS = ("%B %d, %Y", "%b %d, %Y", "%Y-%m-%d", "%d %B %Y", "%B %d %Y")


@dataclass(frozen=True)
class Change:
    date: date
    added: str | None
    added_name: str | None
    removed: str | None
    removed_name: str | None
    reason: str


@dataclass(frozen=True)
class Alias:
    """`ticker` in the log means the company keyed `canonical`.

    Unscoped: every row (a company logged under an old ticker when it joined and
    a new one when it left). Scoped by `on` and `side` ("added" or "removed"):
    that one row only, for a ticker that was later reused by another company."""
    ticker: str
    canonical: str
    on: date | None = None
    side: str | None = None


@dataclass(frozen=True)
class Rename:
    old: str
    new: str
    date: date


# --- wikitext -----------------------------------------------------------------

def _strip_noise(text: str) -> str:
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    text = re.sub(r"<ref[^>]*/\s*>", "", text)
    return re.sub(r"<ref[^>]*>.*?</ref>", "", text, flags=re.S)


def _table(wikitext: str, table_id: str) -> str:
    match = re.search(r'\{\|[^\n]*id="%s"[^\n]*\n(.*?)\n\|\}' % re.escape(table_id), wikitext, flags=re.S)
    if not match:
        raise ValueError(f'no table with id="{table_id}" in the page')
    return _strip_noise(match.group(1))


# Cell attributes before the text: rowspan="2" | text, style="..." | text, and
# the unquoted form the S&P 400 page uses, rowspan=10 | text.
_ATTRS = re.compile(r'^\s*((?:[\w-]+\s*=\s*(?:"[^"]*"|[^\s|"\[\]{}]+)\s*)+)\|(?!\|)(.*)$', flags=re.S)


def _cell(raw: str) -> tuple[str, int]:
    """(text, rowspan) of one raw cell, attributes peeled off."""
    rowspan = 1
    attrs = _ATTRS.match(raw)
    if attrs:
        span = re.search(r'rowspan\s*=\s*"?(\d+)', attrs.group(1))
        rowspan = int(span.group(1)) if span else 1
        raw = attrs.group(2)
    return raw.strip(), rowspan


def _rows(table: str) -> list[tuple[str, list[str]]]:
    """[(kind, cells)] per table row; kind is "header" or "data". Rowspans are
    expanded, so every data row has a value in every column."""
    out: list[tuple[str, list[str]]] = []
    carried: dict[int, tuple[int, str]] = {}          # column -> (rows still to fill, text)
    for block in re.split(r"^\|-[^\n]*$", table, flags=re.M):
        kind, raw_cells = "data", []
        for line in block.split("\n"):
            if line.startswith("!"):
                kind = "header"
                raw_cells += re.split(r"!!|\|\|", line[1:])
            elif line.startswith("|") and not line.startswith(("|}", "|+")):
                raw_cells += line.lstrip("|").split("||") if line.startswith("||") else line[1:].split("||")
            elif raw_cells and line.strip():
                raw_cells[-1] += "\n" + line            # a cell that continues on the next line
        if not raw_cells:
            continue
        if kind == "header":
            out.append((kind, [_cell(c)[0] for c in raw_cells]))
            continue
        cells, queue, column = [], [_cell(c) for c in raw_cells], 0
        while queue or column in carried:
            if column in carried:
                left, text = carried[column]
                cells.append(text)
                if left > 1:
                    carried[column] = (left - 1, text)
                else:
                    del carried[column]
            else:
                text, rowspan = queue.pop(0)
                cells.append(text)
                if rowspan > 1:
                    carried[column] = (rowspan - 1, text)
            column += 1
        out.append((kind, cells))
    return out


def _clean(text: str) -> str:
    text = re.sub(r"\{\{\s*\w*[Ss]ymbol\s*\|([^}|]+)[^}]*\}\}", r"\1", text)      # {{NyseSymbol|MMM}}
    text = re.sub(r"\{\{[^{}]*\}\}", "", text)                                     # any other template
    text = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", text)                  # [[A|B]] -> B
    text = re.sub(r"\[https?://\S+\s+([^\]]*)\]", r"\1", text)                     # [url text] -> text
    text = re.sub(r"<[^>]+>", "", text)
    return re.sub(r"\s+", " ", text.replace("'''", "").replace("''", "")).strip()


def _date(text: str) -> date | None:
    text = _clean(text).replace(" ", " ")
    for fmt in _DATE_FORMATS:
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            pass
    return None


def _ticker(text: str) -> str | None:
    # A ticker cell is one exchange-link template: {{NyseSymbol|MMM}},
    # {{NasdaqSymbol|AAPL}}, {{BZX link|CBOE}}. Whatever the template is called,
    # the ticker is its first argument.
    text = re.sub(r"\{\{[^{}|]+\|\s*([^{}|]+?)\s*(?:\|[^{}]*)?\}\}", r"\1", text)
    ticker = _clean(text).upper()
    if "/" in ticker:       # a dual-class cell, written "UA/UAA" in one row and "UAA/UA" in another
        ticker = "/".join(sorted(part.strip() for part in ticker.split("/") if part.strip()))
    return ticker or None


# --- the change log -------------------------------------------------------------

def parse_changes(wikitext: str, *, with_unread: bool = False):
    """The page's change log, newest first as the page lists it.

    With `with_unread`, returns (changes, unread): unread holds each data row
    that could not be read, as text, so a parsing gap is seen and not swallowed."""
    changes, unread = [], []
    for kind, cells in _rows(_table(wikitext, "changes")):
        if kind != "data":
            continue
        when = _date(cells[0]) if cells else None
        if when is None or len(cells) < 5:
            unread.append(" | ".join(cells))
            continue
        cells = cells + [""] * (6 - len(cells))
        changes.append(Change(
            date=when, added=_ticker(cells[1]), added_name=_clean(cells[2]) or None,
            removed=_ticker(cells[3]), removed_name=_clean(cells[4]) or None, reason=_clean(cells[5])))
    return (changes, unread) if with_unread else changes


def parse_constituents(wikitext: str) -> list[dict]:
    """Today's list from the page: ticker, name, sector, sub_industry, date_added
    (S&P 500 page only) and cik (10 digits, where the page gives one)."""
    rows = _rows(_table(wikitext, "constituents"))
    header = [_clean(h).lower() for kind, cells in rows if kind == "header" for h in cells]

    def column(*names: str) -> int | None:
        for i, title in enumerate(header):
            if any(title == n or title.endswith(" " + n) for n in names):
                return i
        return None

    col = {"ticker": column("symbol"), "name": column("security"), "sector": column("gics sector", "sector"),
           "sub_industry": column("gics sub-industry", "sub-industry"), "date_added": column("date added"),
           "cik": column("cik"), "filings": column("sec filings")}
    out = []
    for kind, cells in rows:
        if kind != "data" or col["ticker"] is None or len(cells) <= col["ticker"]:
            continue

        def cell(key: str) -> str:
            i = col[key]
            return cells[i] if i is not None and i < len(cells) else ""

        cik = re.sub(r"\D", "", _clean(cell("cik")))
        if not cik:
            link = re.search(r"CIK=(\d+)", cell("filings"))
            cik = link.group(1) if link else ""
        out.append({"ticker": _ticker(cell("ticker")), "name": _clean(cell("name")),
                    "sector": _clean(cell("sector")), "sub_industry": _clean(cell("sub_industry")),
                    "date_added": _date(cell("date_added")) if col["date_added"] is not None else None,
                    "cik": cik.zfill(10) if cik else None})
    return out


def canonicalise(changes: list[Change], aliases: list[Alias], *, with_unused: bool = False):
    """The log with each aliased ticker replaced by its canonical key, so one
    company has one key however many tickers the log used for it. A scoped alias
    wins over an unscoped one for the same ticker.

    With `with_unused`, returns (changes, unused): aliases that matched no row,
    which usually means a typo in the alias table."""
    used: set[Alias] = set()

    def key(ticker: str | None, when: date, side: str) -> str | None:
        if ticker is None:
            return None
        scoped = [a for a in aliases if a.ticker == ticker and a.on == when and a.side == side]
        general = [a for a in aliases if a.ticker == ticker and a.on is None]
        for alias in scoped or general:
            used.add(alias)
            return alias.canonical
        return ticker

    out = [Change(date=c.date, added=key(c.added, c.date, "added"), added_name=c.added_name,
                  removed=key(c.removed, c.date, "removed"), removed_name=c.removed_name,
                  reason=c.reason) for c in changes]
    unused = [a for a in aliases if a not in used]
    return (out, unused) if with_unused else out


# --- membership on a date -------------------------------------------------------

def members_on(as_of: date, current: set[str], changes: list[Change],
               renames: list[Rename] | tuple = ()) -> tuple[set[str], list[str]]:
    """(members on `as_of`, problems), by undoing every change and rename that
    took effect after `as_of`, newest first. A change takes effect on its date:
    on that day the added name is a member and the removed one is not.

    Tickers are the ones in use on `as_of` (a renamed company appears under its
    old ticker before the rename)."""
    events = [(c.date, 0, c) for c in changes if c.date > as_of]
    events += [(r.date, 1, r) for r in renames if r.date > as_of]
    members = {t.upper() for t in current}
    problems: list[str] = []
    for when, _, event in sorted(events, key=lambda e: (e[0], e[1]), reverse=True):
        if isinstance(event, Rename):
            if event.new in members:
                members.remove(event.new)
                members.add(event.old)
            continue
        if event.added:
            if event.added in members:
                members.remove(event.added)
            else:
                problems.append(f"{when}: {event.added} was added but is not a member when the change is undone")
        if event.removed:
            if event.removed in members:
                problems.append(f"{when}: {event.removed} was removed but is already a member before the change")
            else:
                members.add(event.removed)
    return members, problems


# --- why a name left ------------------------------------------------------------

TAKEN_OVER, FAILED = "taken over or merged", "failed or delisted"

_FAILURE_WORDS = re.compile(r"bankrupt|chapter 11|receivership|delist|liquidat", re.IGNORECASE)
_TAKEOVER_VERB = r"(?:acquired|acquires|acquire|purchased|bought|merged with|merger with|acquisition of|took private)"
_PASSIVE = r"(?:was acquired|were acquired|acquired by|was purchased|purchased by|was bought|bought by|taken private)"


def _plain(text: str) -> str:
    """Letters, digits and single spaces only ("E*Trade" and "E-Trade" both
    become "ETrade"; "SVB's" becomes "SVB")."""
    text = re.sub(r"['\u2019]s\b", " ", text)
    return re.sub(r"\s+", " ", re.sub(r"[^A-Za-z0-9\s]+", "", text)).strip()


def _names_for(change: Change) -> list[str]:
    """How a reason may refer to the removed company: the first word of its name
    (after a leading "The") and its ticker. Each as a whole-word pattern."""
    words = _plain(change.removed_name or "").split()
    if words and words[0].lower() == "the":
        words = words[1:]
    out = []
    if words and len(words[0]) >= 2:
        out.append(r"(?i:\b" + re.escape(words[0]) + r"\b)")
    ticker = _plain(change.removed or "")
    if len(ticker) >= 2:
        out.append(r"\b" + re.escape(ticker) + r"\b")
    return out


def exit_kind(change: Change) -> str | None:
    """TAKEN_OVER, FAILED or None, read from the log's own reason for a removal.

    A reason describes the whole row, so it often tells the story of the company
    that was ADDED ("Wabtec acquired GE transportation business" on the row that
    removed Goodyear). A removal therefore only counts when the reason names the
    removed company itself: as the thing acquired, or beside a failure word.
    Anything else (size changes, spin-offs, renames, an empty reason) is None.
    Nothing is guessed from prices or from what happened to the company later."""
    if not change.removed:
        return None
    reason, names = _plain(change.reason or ""), _names_for(change)
    if not reason or not names:
        return None
    named = "(?:" + "|".join(names) + ")"
    if _FAILURE_WORDS.search(reason) and re.search(named, reason):
        return FAILED
    # The name must sit right beside the verb ("acquired Kenvue", "Allergan was
    # acquired"). A long reason can tell someone else's takeover first and only
    # mention the removed company later ("ACE acquired Chubb. ... Extra Space
    # Storage replaced ..."): that row is not a takeover of the removed company.
    if re.search(r"(?i:" + _TAKEOVER_VERB + r")\s+(?i:the\s+)?" + named, reason) or \
            re.search(named + r"(?:\s+\w+){0,3}\s+(?i:" + _PASSIVE + r")\b", reason):
        return TAKEN_OVER
    return None


def most_recent_exits(changes: list[Change], lo: date, hi: date, *, per_kind: int = 3) -> dict[str, list[Change]]:
    """The `per_kind` most recent takeovers and the `per_kind` most recent
    failures among removals dated lo..hi, newest first (the WS00-U4 sample
    rule). A kind with fewer than `per_kind` in the dates returns what there is."""
    inside = sorted((c for c in changes if c.removed and lo <= c.date <= hi), key=lambda c: c.date, reverse=True)
    out: dict[str, list[Change]] = {TAKEN_OVER: [], FAILED: []}
    for change in inside:
        kind = exit_kind(change)
        if kind and len(out[kind]) < per_kind:
            out[kind].append(change)
    return out


def earliest_exits(changes: list[Change], lo: date, hi: date, *, n: int = 3) -> list[Change]:
    """The `n` earliest removals dated lo..hi, whatever the reason, oldest first.
    Removals on the same date keep the order the page lists them in."""
    inside = [c for c in changes if c.removed and lo <= c.date <= hi]
    return sorted(inside, key=lambda c: c.date)[:n]


def earliest_exits_of_standing_members(changes: list[Change], *, member_from: date, lo: date, hi: date,
                                       n: int = 3) -> list[Change]:
    """The `n` earliest removals dated lo..hi, whatever the reason, of names that
    had been members since before `member_from`: the log has no row adding that
    ticker from `member_from` up to its removal. Oldest first; removals on the
    same date keep the page's order.

    With member_from = 1 Jan 2016 and lo = 1 Jan 2017 these are names that were
    in the index through the whole of 2016 and then left."""
    def joined_late(removal: Change) -> bool:
        return any(c.added == removal.removed and member_from <= c.date <= removal.date for c in changes)

    inside = [c for c in changes if c.removed and lo <= c.date <= hi and not joined_late(c)]
    return sorted(inside, key=lambda c: c.date)[:n]
