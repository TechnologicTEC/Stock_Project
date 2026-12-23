"""
An independent check of the change logs: S&P Dow Jones Indices' own press
releases (the owner, 4 Dec 2026).

Why: the registered gate counts companies. A row missing from a log, when the
row both adds and removes a name, leaves the count exactly right. Three such
rows were found for June 2018 by accident. The releases are the index
provider's own record, so they can show what the volunteer-edited logs lack.

`read_summary` reads the table at the end of a release. Two layouts exist:

- to mid-2020: "Following is a summary of the changes", then a heading per
  index with its effective date, and the companies ADDED and DELETED. No
  tickers. One saved release has this typed out in columns instead of a table.
- from July 2020: one table with a date, an index, an action, a company and a
  TICKER on every row.

`compare` matches each S&P 500 and S&P 400 event to a log row of the same index
and side: by ticker where the release gives one, otherwise by company name.
Names are compared strictly enough that "Wyndham Hotels & Resorts" is not
"Wyndham Destinations": one name's words must all be in the other's, or the
names must run together the same way ("du Pont" and "DuPont"). A match is a
pointer for a person, not proof. Everything that does not match is listed, and
nothing is added to a log without its own evidence.
"""
from __future__ import annotations

import html
import re
from datetime import date

_INDEX = {"500": "sp500", "400": "sp400", "600": "sp600", "100": "sp100"}
# "S&P MIDCAP 400 INDEX - JUNE 4, 2018", and the same written "S&P 400 INDEX - April 4, 2017".
_HEADING = re.compile(r"S&P\s+(?:MIDCAP\s+|SMALLCAP\s+)?(500|400|600|100)\s+INDEX\W{1,6}"
                      r"([A-Za-z]+\.?\s+\d{1,2},?\s+\d{4})", re.IGNORECASE)
_INDEX_NAME = re.compile(r"S&P\s+(?:MidCap\s+|SmallCap\s+)?(500|400|600|100)\b", re.IGNORECASE)
_ACTION = {"ADDED": "added", "DELETED": "removed"}
_STOP = re.compile(r"(?i)for more information about|additions to and deletions from")
_DATE = re.compile(r"([A-Za-z]{3})[A-Za-z]*\.?\s+(\d{1,2}),?\s+(\d{4})")
_MONTHS = {name: number for number, name in enumerate(
    ("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"), start=1)}
_TAG = re.compile(r"<[^>]+>")
_ROW = re.compile(r"(?is)<tr[^>]*>(.*?)</tr>")
_CELL = re.compile(r"(?is)<t[dh][^>]*>(.*?)</t[dh]>")
_PRE = re.compile(r"(?is)<pre[^>]*>(.*?)</pre>")
_KEPT_BREAK = "\x01"            # stands for a line break that must survive the flattening below
_FILLER = {"inc", "incorporated", "corp", "corporation", "co", "company", "companies", "the", "plc", "ltd",
           "holdings", "group", "and", "of", "nv", "sa"}
NEAR_DAYS, FAR_DAYS = 7, 21


# --- reading a release ----------------------------------------------------------------

def _typed_table_as_lines(match: re.Match) -> str:
    """A table typed out in columns (one saved release has it): each typed line
    that is a heading, or starts with ADDED or DELETED, becomes one line, its
    columns split where two or more spaces sit together. Other typed lines are
    dropped: column titles, rules of dashes, and the second line of a wrapped
    name. So a wrapped name keeps only its first line."""
    out = []
    for line in match.group(1).replace("\r", "").split("\n"):
        text = line.strip()
        if text.split(" ", 1)[0].upper() in _ACTION or "INDEX" in text.upper():
            out.append(" | ".join(re.split(r" {2,}|\t+", text)) + " |")
    return _KEPT_BREAK + _KEPT_BREAK.join(out) + _KEPT_BREAK


def _row_as_line(match: re.Match) -> str:
    cells = _CELL.findall(match.group(1))
    return "\n" + " | ".join(_TAG.sub(" ", cell) for cell in cells) + " |\n"


def _lines(page: str) -> list[str]:
    """The page as one line per table row or paragraph, cells split by " | ".
    A table row is one line whatever is inside its cells (the real pages put a
    paragraph in every cell, and the index heading in a row of its own)."""
    text = re.sub(r"(?is)<script.*?</script>|<style.*?</style>", " ", page)
    text = _PRE.sub(_typed_table_as_lines, text)
    text = re.sub(r"[\r\n\t]", " ", text).replace(_KEPT_BREAK, "\n")
    text = re.sub(r"(?i)<br\s*/?>", " ", text)
    text = _ROW.sub(_row_as_line, text)
    text = re.sub(r"(?i)</(p|div|h\d|table)>", "\n", text)
    text = html.unescape(_TAG.sub(" ", text)).replace("\xa0", " ")
    return [re.sub(r" +", " ", line).strip() for line in text.split("\n")]


def _day(text: str) -> date | None:
    """"June 4, 2018", "SEPTEMBER 7, 2016", "Sept. 21, 2020"."""
    match = _DATE.search(text or "")
    if not match or match.group(1).lower() not in _MONTHS:
        return None
    try:
        return date(int(match.group(3)), _MONTHS[match.group(1).lower()], int(match.group(2)))
    except ValueError:
        return None


def _newer_table(lines: list[str]) -> list[dict] | None:
    """Events from the layout used from July 2020, or None if the page has no such table."""
    head = next((i for i, line in enumerate(lines)
                 if "effective date" in line.lower() and "index name" in line.lower() and "|" in line), None)
    if head is None:
        return None
    titles = [cell.strip().lower() for cell in lines[head].split("|")]
    column = {name: titles.index(name) for name in ("effective date", "index name", "action", "company name")}
    column["ticker"] = titles.index("ticker") if "ticker" in titles else None
    events, when, index = [], None, None
    for line in lines[head + 1:]:
        if _STOP.search(line):
            break
        cells = [cell.strip() for cell in line.split("|")]
        if "|" not in line or len(cells) <= max(v for v in column.values() if v is not None):
            continue
        # Only the first row of a group names the date and the index: a blank cell means "as above".
        when = _day(cells[column["effective date"]]) or when
        named = _INDEX_NAME.search(cells[column["index name"]])
        index = _INDEX[named.group(1)] if named else index
        action = cells[column["action"]].lower()
        action = "added" if action.startswith("add") else "removed" if action.startswith("del") else None
        company = cells[column["company name"]]
        if when is None or index is None or action is None or not company:
            continue
        event = {"index": index, "date": when, "action": action, "company": company}
        if column["ticker"] is not None and cells[column["ticker"]]:
            event["ticker"] = cells[column["ticker"]].upper()
        events.append(event)
    return events


def read_summary(page: str) -> list[dict]:
    """[{"index", "date", "action", "company"[, "ticker"]}] from a release's
    summary table, in the order given. [] when the page has no such table."""
    lines = _lines(page)
    newer = _newer_table(lines)
    if newer is not None:
        return newer
    start = next((i for i, line in enumerate(lines) if "following is a summary" in line.lower()), None)
    if start is None:
        return []
    events, index, when, action = [], None, None, None
    for line in lines[start + 1:]:
        if _STOP.search(line):
            break
        heading = _HEADING.search(line)
        if heading:
            index = _INDEX[heading.group(1)]
            when, action = _day(heading.group(2)), None
            line = line[heading.end():]
        if "|" not in line or index is None or when is None:
            continue
        cells = [cell.strip() for cell in line.split("|")]
        first = cells[0].upper()
        if first in _ACTION:
            action, cells = _ACTION[first], cells[1:]
        filled = [cell for cell in cells if cell]
        if not filled or action is None or filled[0].upper() in ("COMPANY", "COMPANY NAME"):
            continue
        if not re.search(r"[A-Za-z0-9]", filled[0]):          # a typed rule of dashes
            continue
        events.append({"index": index, "date": when, "action": action, "company": filled[0]})
    return events


# --- comparing with the logs -----------------------------------------------------------

def _words(name: str) -> list[str]:
    text = re.sub(r"[.'’]", "", (name or "").lower()).replace("&", " ")
    return [word for word in re.split(r"[^a-z0-9]+", text) if word and word not in _FILLER]


def same_company(one: str, other: str) -> bool:
    """Whether two spellings name one company: all the words of one are in the
    other, or the two run together the same way from the start."""
    a, b = _words(one), _words(other)
    if not a or not b:
        return False
    if set(a) <= set(b) or set(b) <= set(a):
        return True
    joined_a, joined_b = "".join(a), "".join(b)
    return min(len(joined_a), len(joined_b)) >= 5 and (joined_a.startswith(joined_b) or joined_b.startswith(joined_a))


def _ticker(text: str | None) -> str:
    return (text or "").upper().replace(".", "-").strip()


def compare(events: list[dict], logs: dict, *, first: date, last: date) -> dict:
    """Release events against the change logs, for the indexes in `logs`.

    An event matches a log row of the same index and the same side (added or
    removed): by ticker when the release gives one, otherwise by company name
    (`same_company`). First within NEAR_DAYS, the nearest date winning; then,
    for what is left, within FAR_DAYS, reported apart. Each log row side is
    used at most once.
    """
    sides = []           # every (index, row, side) of the logs inside the dates
    for index, rows in logs.items():
        for row in rows:
            if first <= row.date <= last:
                for side, ticker, name in (("added", row.added, row.added_name),
                                           ("removed", row.removed, row.removed_name)):
                    if ticker:
                        sides.append({"index": index, "date": row.date, "side": side, "ticker": ticker,
                                      "name": name or "", "used": False})

    def find(event: dict, within: int) -> dict | None:
        wanted = _ticker(event.get("ticker"))
        near = [s for s in sides if not s["used"] and s["index"] == event["index"] and s["side"] == event["action"]
                and abs((s["date"] - event["date"]).days) <= within
                and ((wanted and _ticker(s["ticker"]) == wanted) or same_company(event["company"], s["name"]))]
        return min(near, key=lambda s: abs((s["date"] - event["date"]).days)) if near else None

    todo = [event for event in events if event["index"] in logs and first <= event["date"] <= last]
    matched, other_date, far, left = 0, [], [], []
    for event in todo:
        best = find(event, NEAR_DAYS)
        if best is None:
            left.append(event)
            continue
        best["used"] = True
        matched += 1
        if best["date"] != event["date"]:
            other_date.append({"index": event["index"], "company": event["company"], "action": event["action"],
                               "release_date": event["date"].isoformat(), "log_date": best["date"].isoformat(),
                               "log_ticker": best["ticker"]})
    missing = []
    for event in left:
        best = find(event, FAR_DAYS)
        if best is None:
            missing.append({**event, "date": event["date"].isoformat()})
            continue
        best["used"] = True
        matched += 1
        far.append({"index": event["index"], "company": event["company"], "action": event["action"],
                    "release_date": event["date"].isoformat(), "log_date": best["date"].isoformat(),
                    "log_ticker": best["ticker"], "days_apart": abs((best["date"] - event["date"]).days)})
    unused = sorted(({"index": s["index"], "date": s["date"].isoformat(), "side": s["side"], "ticker": s["ticker"],
                      "name": s["name"]} for s in sides if not s["used"]),
                    key=lambda row: (row["date"], row["index"], row["ticker"]))
    return {"events_checked": len(todo), "matched": matched, "matched_on_a_different_date": other_date,
            "matched_more_than_a_week_apart": far, "in_a_release_not_in_the_log": missing,
            "in_the_log_not_in_a_release": unused}
