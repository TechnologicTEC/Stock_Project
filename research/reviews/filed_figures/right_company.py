"""
THE RIGHT COMPANY: whose filings does each month of the table `filed_for` hand
over, and is it the company the name meant on that as-of day? A red-team screen.
No return, no price, no call. Written, with its rule, before `filed_for` was set
beside any other source.

THE QUESTION. For names that changed ticker, merged, split off or reused a ticker:
is any month handed
  (a) another company's filings,
  (b) a later company's filings before the name was that company, or
  (c) an earlier company's filings after the name moved on, where that was not ruled
      "carried on"?

WHAT IS HELD AGAINST WHAT. `filed_for` (a key, an as-of day, and "A" or "A+B to D")
is set beside sources the lab did not make: SEC's dated ticker lists, SEC's own
record of each company (its names with their days, its filings with theirs), the
report dates inside SEC's facts files, the index change logs and today's lists on
the saved Wikipedia pages (names, and today's company numbers), and S&P's saved
press releases (a name beside a ticker on a day).

WHAT IS BORROWED FROM THE LAB, said so that nobody takes it for independent: the
reading of the change-log tables (research.lab0.membership), the extra log rows,
and the lists that say which log ticker means which key (the aliases, and
`traded_as` in the lists of earlier companies). They are used ONLY to look a key up
under the ticker it had. research.lab.company_numbers, the code under review, is not
imported, and names are compared by this file's own function.

THIS IS A SCREEN, NOT A VERDICT. Everything that does not agree is LISTED FOR
READING. A listed case is a finding only once a filing or a dated list shows it. A
count of listed months is never reported as a count of wrong months.

THE RULE, part by part. "First company" is A in "A+B to D". A month is one key on one
as-of day in one index. Lists are collapsed: unbroken as-of days with the same facts
are one row, with the first day, the last day and the number of months.

1 STRUCTURE, from `filed_for` alone. Every key whose set changes, with each set's
  days; every company number that stands for more than one key, and whether in the
  same month; the joined sets; every key that is absent for at least one as-of day and
  comes back with another first company; any key given two sets on one day.

2 SEC'S DATED TICKER LISTS, for as-of days on or after the first copy. The copy used
  is the newest dated on or before the as-of day. A key's own tickers are its letters
  before "@" (for "VSCO (NOW VSXY)" and "UA/UAA", each part). Its other tickers are
  those the borrowed lists give it.
    agrees                the copy gives an own ticker to the set's first company
    agrees, other ticker  it does not, but gives one of the other tickers to it
    differs               the copy gives an own or other ticker to another company
                          and none to the set's first company
    not in the list       the copy has none of the key's tickers
  Every month that is not "agrees" is listed, with the number SEC gives, whether
  that is another company of the same key (in its set, or in another month) or one the
  key never has, the tickers the copy gives the set's first company, and whether the
  next copy agrees (a change between two copies cannot be dated closer than that).
  WHY A TICKER ALONE DOES NOT SETTLE IT: a key is today's ticker, so in an earlier
  month the same letters can rightly be another company's.

3 NAMES, all months. The index's name for a key in a month is taken from the change
  log's rows of that key in that index: the name in the last row on or before the day
  (if it added the key) and the name in the first row after it (if it removed it), or
  today's list's name where no row follows. The two ends are judged apart, because a
  key that changed company inside a stay has a different name at each. SEC's name on
  the day is the former name with the earliest last day on or after it, or else
  today's name.
  Two names are compared as sets of words: upper case, marks and bracketed text and
  state tags dropped, single letters in a row joined, legal words dropped wherever
  they stand. Grades: "same" (the same words, or the same letters run together);
  "within" (every word of one is in the other, and that one has a word that is not in
  the list of common business words, or run together one begins the other and the
  shorter has 5 letters); "shares a word" (4 letters or more, not a common business
  word); "none". "same" and "within" agree.
  An end is
    day      SEC's name on the day agrees
    other    it does not, but another name the same number has had does (a renaming)
    differs  no name of that number agrees
    absent   the source gives no name
  Months are counted by the pair of ends. LISTED: every month with an end that
  "differs", with its best grade; apart from them, every one with an end that is
  "other"; and apart, every one that agrees only by "within", since a merged company
  often keeps a word of the old name. A month with both ends absent is counted and
  listed as not checked.
  Two more, by the same grades: each "Name (NYSE: XYZ)" in a press release, for each
  key that had that ticker and is in `filed_for` on the as-of day nearest the release
  and within 45 days of it, agrees if any such key's company does, else is listed; and
  on the last as-of day the company number on today's lists beside the set's first.

4 DAYS. A report is a 10-K, 10-Q, 20-F or 40-F with their variants, not an amendment.
  Reports come from SEC's filing lists on disk and, since many of those do not reach
  back to 2015, from the report numbers in the facts files too.
  At each change of set inside a key: the earlier company's last report on or before
  the last day it is handed and its first after; the later company's first report,
  first filing of any kind and first successor notice (8-K12B or 8-K12G3). FLAGGED
    later too early     the later set is handed on a day before its first company's
                        first report
    earlier too long    the earlier set is handed on or after the day of the later
                        company's first report
    in between          the earlier set is handed on or after the later company's
                        first successor notice, and before its first report: counted,
                        since old figures then stand beside a new company's price
  For every month, change or not (this is what finds a change that was MISSED):
    no report yet       no company of the set has a report on or before the as-of day
                        (for B, on or before D as well)
    old report          the newest such report is more than 200 days old
    not said            neither can be said: the filing list on disk does not reach
                        back to the day and there is no facts file
  And every successor notice a set's first company filed after the first day that set
  is handed, with no change of set there: the name may have changed company earlier
  than the table says.

5 JOINED SETS. For "A+B to D": B's last report on or before D and its reports after D
  (which must not be read), A's first report, how long after B's last one, B's reports
  that fall after D but before A's first (lost to both, late and never early), and every
  period end for which both filed a report, with whether B's was on or before D.

6 NO ROW. Every member month of the universe table with no row in `filed_for`, by key,
  with the number the universe table has.

WHAT IT CANNOT SEE. Before 2021 there is no dated ticker list, so a month in the
middle of a stay rests on the names at its two ends and on the days of the reports. A
change between two companies of nearly one name shows only by its days. SEC's days for
a former name are days of filings, not of the change. The logs are edited by
volunteers.

    RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.filed_figures.right_company
"""
from __future__ import annotations

import csv
import gzip
import html
import json
import re
from bisect import bisect_right
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

INDEXES = ("sp500", "sp400")
OUT = Path(__file__).resolve().parent / "results" / "right_company.json"
_WS = Path(__file__).resolve().parents[2] / "workstreams"
ALIASES = (_WS / "ws-00" / "aliases.csv", _WS / "phase-1" / "aliases_2016_2021.csv")
EXTRA = (_WS / "ws-00" / "extra_changes.csv", _WS / "phase-1" / "extra_changes_2016_2021.csv")
EARLIER = (_WS / "phase-1" / "predecessors.csv", _WS / "phase-1" / "earlier_numbers.csv")
WIKI_DATE = "2026-12-02"
WIKI_LOG = {"sp500": "sp500_changes.wikitext", "sp400": "sp400.wikitext"}
WIKI_LIST = {"sp500": "sp500.wikitext", "sp400": "sp400.wikitext"}

REPORTS = {"10-K", "10-K405", "10-KT", "10-Q", "10-QT", "20-F", "40-F"}
SUCCESSOR = {"8-K12B", "8-K12G3"}
OLD_DAYS = 200
PRESS_DAYS = 45


# --- names ----------------------------------------------------------------------

LEGAL = {"THE", "AND", "OF", "INC", "INCORPORATED", "CORP", "CORPORATION", "CO", "COS", "COMPANY", "COMPANIES", "LTD", "LIMITED", "PLC", "LLC",
         "LP", "NV", "SA", "SE", "AG", "BV", "NEW", "DE"}
COMMON = {"HOLDINGS", "HOLDING", "GROUP", "INTERNATIONAL", "INDUSTRIES", "ENTERPRISES", "GLOBAL", "WORLDWIDE", "FINANCIAL", "TRUST", "REALTY",
          "PROPERTIES", "PROPERTY", "REIT", "ENERGY", "RESOURCES", "TECHNOLOGIES", "TECHNOLOGY", "SYSTEMS", "SERVICES", "SOLUTIONS", "AMERICAN",
          "AMERICA", "NATIONAL", "UNITED", "FIRST", "GENERAL", "BANCORP", "BANCSHARES", "BANK", "HEALTH", "HEALTHCARE", "PHARMACEUTICALS",
          "MEDICAL", "COMMUNICATIONS", "NETWORKS", "PRODUCTS", "BRANDS", "PARTNERS", "CAPITAL", "INSURANCE", "ELECTRIC", "POWER", "GAS", "OIL",
          "PETROLEUM", "MATERIALS", "CHEMICAL", "FOODS", "STORES", "CLASS", "US", "USA", "ENTERTAINMENT", "MEDIA", "LABORATORIES", "SCIENCES"}
GRADES = ("none", "shares a word", "within", "same")
AGREE = {"same", "within"}


def words(name: str) -> tuple[str, ...]:
    """A name's words, in order, less the legal ones. If nothing else is left, all of them."""
    text = re.sub(r"\([^)]*\)", " ", (name or "").upper())
    text = re.sub(r"[\\/][A-Z]{2,5}[\\/]?\s*$", " ", text)               # "AETNA INC /PA/"
    text = re.sub(r"['’`]", "", text).replace("&", " AND ")
    joined: list[str] = []
    run = ""
    for word in re.sub(r"[^A-Z0-9]+", " ", text).split() + [""]:
        if len(word) == 1:
            run += word                                                  # "C R BARD", "U.S. BANCORP"
            continue
        if run:
            joined.append(run)
            run = ""
        if word:
            joined.append(word)
    return tuple(word for word in joined if word not in LEGAL) or tuple(joined)


def grade(one: str, other: str) -> str:
    """How nearly two company names agree: one of GRADES."""
    a, b = words(one), words(other)
    if not a or not b:
        return "none"
    if set(a) == set(b) or "".join(a) == "".join(b):
        return "same"
    small, large = sorted((set(a), set(b)), key=len)
    if small <= large and small - COMMON:
        return "within"
    short, long = sorted(("".join(a), "".join(b)), key=len)
    if len(short) >= 5 and long.startswith(short) and set(small) - COMMON:
        return "within"
    if any(len(word) >= 4 for word in (set(a) & set(b)) - COMMON):
        return "shares a word"
    return "none"


def best(name: str, others) -> str:
    return max((grade(name, other) for other in others), key=GRADES.index, default="none")


def name_on(record: dict | None, day: str) -> str | None:
    """SEC's name for a company on a day: the former name with the earliest last day on or after it, else today's."""
    if record is None:
        return None
    for last, name in sorted((last, name) for name, _, last in record["former"] if last):
        if last >= day:
            return name
    return record["name"]


def names_of(record: dict | None) -> list[str]:
    return [] if record is None else [record["name"]] + [name for name, _, _ in record["former"]]


# --- the table --------------------------------------------------------------------

def parts_of(filings: str) -> list[tuple[str, str | None]]:
    """"A+B to 2020-01-31" as [(A, None), (B, "2020-01-31")]."""
    out: list[tuple[str, str | None]] = []
    for piece in filings.split("+"):
        found = re.fullmatch(r"(\d{10})(?: to (\d{4}-\d{2}-\d{2}))?", piece.strip())
        if not found:
            raise ValueError(f"not a set of filings: {filings!r}")
        out.append((found.group(1), found.group(2)))
    return out


def first_of(filings: str) -> str:
    return parts_of(filings)[0][0]


def collapse(rows: list[dict], calendar: list[str]) -> list[dict]:
    """Rows with a `day` made into one for each unbroken run of as-of days with the same other facts."""
    place = {day: n for n, day in enumerate(calendar)}
    groups: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        groups[json.dumps({k: v for k, v in row.items() if k != "day"}, sort_keys=True)].append(row)
    out = []
    for same in groups.values():
        run: list[dict] = []
        for row in sorted(same, key=lambda r: r["day"]) + [None]:
            if run and (row is None or place[row["day"]] != place[run[-1]["day"]] + 1):
                facts = {k: v for k, v in run[0].items() if k != "day"}
                out.append({**facts, "first": run[0]["day"], "last": run[-1]["day"], "months": len(run)})
                run = []
            if row is not None:
                run.append(row)
    return sorted(out, key=lambda r: (r.get("key") or "", r["first"], r.get("index") or ""))


def runs_of(days: dict[str, str]) -> list[dict]:
    """A key's sets in time order: [{"filings", "first", "last", "months"}], a new row at each change of set."""
    out: list[dict] = []
    for day in sorted(days):
        if out and out[-1]["filings"] == days[day]:
            out[-1]["last"], out[-1]["months"] = day, out[-1]["months"] + 1
        else:
            out.append({"filings": days[day], "first": day, "last": day, "months": 1})
    return out


def structure(table: dict[str, dict[tuple[str, str], str]], calendar: list[str]) -> tuple[dict, dict, dict]:
    """(counts, lists, {key: {day: set}}) of part 1. `table` is {index: {(day, key): set}}."""
    by_key: dict[str, dict[str, str]] = defaultdict(dict)
    clashes = []
    for index in table:
        for (day, key), filings in table[index].items():
            if by_key[key].setdefault(day, filings) != filings:
                clashes.append({"key": key, "day": day, "sets": sorted({by_key[key][day], filings})})
    place = {day: n for n, day in enumerate(calendar)}
    changes = {key: runs_of(days) for key, days in by_key.items()}
    changes = {key: runs for key, runs in sorted(changes.items()) if len(runs) > 1}
    back = []
    for key, days in sorted(by_key.items()):
        ordered = sorted(days)
        for before, after in zip(ordered, ordered[1:]):
            if place[after] > place[before] + 1 and first_of(days[before]) != first_of(days[after]):
                back.append({"key": key, "left_after": before, "with": days[before], "back_on": after, "now": days[after]})
    holders: dict[str, dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
    for key, days in by_key.items():
        for day, filings in days.items():
            holders[first_of(filings)][key].append(day)
    shared = []
    for number, keys in sorted(holders.items()):
        if len(keys) > 1:
            seen = Counter(day for days in keys.values() for day in days)
            together = sum(n > 1 for n in seen.values())
            shared.append({"company": number, "keys": {key: [min(days), max(days), len(days)] for key, days in sorted(keys.items())},
                           "as_of_days_with_two_keys": together})
    joined: dict[str, dict] = {}
    for index in table:
        for (day, key), filings in table[index].items():
            if len(parts_of(filings)) > 1:
                row = joined.setdefault(filings, {"filings": filings, "keys": set(), "first": day, "last": day, "member_months": Counter()})
                row["keys"].add(key)
                row["first"], row["last"] = min(row["first"], day), max(row["last"], day)
                row["member_months"][index] += 1
    joined_rows = [{**row, "keys": sorted(row["keys"]), "member_months": dict(row["member_months"])} for _, row in sorted(joined.items())]
    counts = {"keys": len(by_key), "member months": {index: len(rows) for index, rows in table.items()},
              "keys whose set changes": len(changes),
              "keys whose first company changes": sum(len({first_of(run["filings"]) for run in runs}) > 1 for runs in changes.values()),
              "companies that stand for more than one key": len(shared),
              "of them, in the same month": sum(row["as_of_days_with_two_keys"] > 0 for row in shared),
              "joined sets": len(joined_rows), "keys back with another company": len(back), "keys with two sets on one day": len(clashes)}
    lists = {"changes": changes, "companies_of_more_than_one_key": shared, "joined_sets": joined_rows, "back_with_another_company": back,
             "two_sets_on_one_day": clashes}
    return counts, lists, dict(by_key)


# --- SEC's dated ticker lists -------------------------------------------------------

def own_tickers(key: str) -> list[str]:
    return [part for part in re.split(r"[^A-Z0-9-]+", key.split("@")[0]) if part and part != "NOW"]


def by_ticker_list(table, by_key, copies: list[tuple[str, dict[str, set[str]]]], other: dict[str, set[str]], calendar) -> tuple[dict, list]:
    """Part 2. `copies` is [(day, {ticker: {company number}})], oldest first."""
    days = [day for day, _ in copies]
    reverse = []
    for _, copy in copies:
        back: dict[str, list[str]] = defaultdict(list)
        for ticker, numbers in copy.items():
            for number in numbers:
                back[number].append(ticker)
        reverse.append(back)
    companies = {key: {number for filings in held.values() for number, _ in parts_of(filings)} for key, held in by_key.items()}

    def judge(place: int, key: str, number: str) -> tuple[str, set[str]]:
        copy = copies[place][1]
        own = set().union(*(copy.get(ticker, set()) for ticker in own_tickers(key)))
        others = set().union(*(copy.get(ticker, set()) for ticker in other.get(key, ())))
        if number in own:
            return "agrees", own
        if number in others:
            return "agrees, other ticker", own
        if own | others:
            return "differs", own | others
        return "not in the list", set()

    counts = {index: Counter() for index in table}
    rows = []
    for index in table:
        for (day, key), filings in table[index].items():
            place = bisect_right(days, day) - 1
            if place < 0:
                counts[index]["before the first copy"] += 1
                continue
            number = first_of(filings)
            verdict, found = judge(place, key, number)
            counts[index][verdict] += 1
            if verdict == "agrees":
                continue
            nxt = None if place + 1 == len(copies) else judge(place + 1, key, number)[0].startswith("agrees")
            mine = {n for n, _ in parts_of(filings)}
            whose = {n: ("in the set" if n in mine else "the key's in another month" if n in companies[key] else "never the key's")
                     for n in sorted(found)}
            rows.append({"day": day, "index": index, "key": key, "filings": filings, "verdict": verdict, "sec_gives": whose,
                         "the_companys_tickers": sorted(reverse[place].get(number, []))[:6], "next_copy_agrees": nxt})
    listed = collapse(rows, calendar)
    return {index: dict(count) for index, count in counts.items()}, listed


# --- names, month by month --------------------------------------------------------------

def ends(events: list[tuple[str, str, str]], today: str | None, day: str) -> tuple[str | None, str | None]:
    """(the name when it was last added, the name when it is next removed or today's), for one key of one index.
    `events` is [(day, "added" | "removed", name)], oldest first."""
    before = [event for event in events if event[0] <= day]
    after = [event for event in events if event[0] > day]
    start = before[-1][2] if before and before[-1][1] == "added" else None
    if after:
        return start, after[0][2] if after[0][1] == "removed" else None
    return start, today


def by_name(table, events, today, record_of, calendar) -> tuple[dict, dict]:
    """Part 3 for the change logs. `events` and `today` are {(index, key): ...}."""
    counts = {index: Counter() for index in table}
    differs, other, within, unchecked = [], [], [], []
    memo: dict = {}

    def end(name: str | None, number: str, day_name: str | None) -> tuple[str, str]:
        if not name:
            return "absent", "none"
        asked = (name, number, day_name)
        if asked not in memo:
            on_day = grade(name, day_name) if day_name else "none"
            ever = best(name, names_of(record_of(number)))
            memo[asked] = ("day", on_day) if on_day in AGREE else ("other", ever) if ever in AGREE else ("differs", ever)
        return memo[asked]

    for index in table:
        for (day, key), filings in table[index].items():
            number = first_of(filings)
            sec = name_on(record_of(number), day)
            start, finish = ends(events.get((index, key), []), today.get((index, key)), day)
            (one, grade_one), (two, grade_two) = end(start, number, sec), end(finish, number, sec)
            counts[index][f"{one} / {two}"] += 1
            row = {"day": day, "index": index, "key": key, "filings": filings, "sec_name": sec, "name_when_added": start,
                   "name_when_removed_or_today": finish, "ends": [one, two], "grades": [grade_one, grade_two]}
            if "differs" in (one, two):
                differs.append(row)
            elif "other" in (one, two):
                other.append(row)
            elif one == two == "absent":
                unchecked.append(row)
            elif "same" not in (grade_one, grade_two):
                within.append(row)
    lists = {"differs": collapse(differs, calendar), "agrees_by_another_name_of_the_company": collapse(other, calendar),
             "agrees_only_within": collapse(within, calendar), "no_name_to_check": collapse(unchecked, calendar)}
    return {index: dict(count) for index, count in counts.items()}, lists


_MENTION = re.compile(r"\(\s*(?:NYSE|NASD|NASDAQ|NasdaqGS|Nasdaq|NYSE American|NYSE MKT|BATS)\s*:\s*([A-Z][A-Z.\-]{0,6})\s*\)")


def mentions(text: str) -> list[tuple[str, str]]:
    """[(company name, ticker)] for each "Name Inc. (NYSE: XYZ)": the run of capitalised words before the bracket."""
    out = []
    for found in _MENTION.finditer(text):
        run: list[str] = []
        for word in reversed(text[max(0, found.start() - 140):found.start()].split()):
            follows_on = bool(run) and run[-1].strip(".,").upper() in LEGAL - {"AND", "OF", "THE"}       # "Coherent, Inc."
            if ")" in word or run and not follows_on and (word.endswith(",") or re.search(r"[a-z0-9]{3}\.$", word)
                                           and word.strip(".").upper() not in LEGAL):          # the end of a clause or a sentence
                break
            if re.match(r"[A-Z0-9]", word) or word in {"&", "and", "of", "the", "de"}:
                run.append(word)
            elif re.match(r"[a-z][A-Z]", word) or word in {"j2", "comScore"}:                    # "eBay", "j2 Global"
                run.append(word)
            else:
                break
            if len(run) >= 9:
                break
        while run and run[-1] in {"&", "and", "of", "the", "de"}:
            run.pop()
        if run:
            out.append((" ".join(reversed(run)), found.group(1).replace(".", "-")))
    return out


def by_press(table, said: list[tuple[str, str, str]], keys_of_ticker: dict[str, set[str]], record_of, calendar) -> tuple[dict, list]:
    """Part 3 for the press releases. `said` is [(day, name, ticker)]."""
    counts: Counter = Counter()
    rows = []
    for day, name, ticker in sorted(set(said)):
        nearest = min(calendar, key=lambda other: abs((date.fromisoformat(other) - date.fromisoformat(day)).days))
        if abs((date.fromisoformat(nearest) - date.fromisoformat(day)).days) > PRESS_DAYS:
            counts["no as-of day near"] += 1
            continue
        held = sorted({(key, table[index][(nearest, key)]) for index in table for key in keys_of_ticker.get(ticker, ())
                       if (nearest, key) in table[index]})
        if not held:
            counts["not a member then"] += 1
            continue
        seen = []
        for key, filings in held:
            number = first_of(filings)
            sec = name_on(record_of(number), nearest)
            on_day, ever = grade(name, sec) if sec else "none", best(name, names_of(record_of(number)))
            seen.append({"key": key, "filings": filings, "sec_name": sec, "grade_on_the_day": on_day, "best_grade": ever})
        if any(one["grade_on_the_day"] in AGREE for one in seen):
            counts["agrees"] += 1
        elif any(one["best_grade"] in AGREE for one in seen):
            counts["agrees by another name"] += 1
            rows.append({"released": day, "as_of": nearest, "name": name, "ticker": ticker, "how": "another name", "held": seen})
        else:
            counts["differs"] += 1
            rows.append({"released": day, "as_of": nearest, "name": name, "ticker": ticker, "how": "differs", "held": seen})
    return dict(counts), rows


def by_todays_number(table, listed: dict[tuple[str, str], str | None], last_day: str) -> tuple[dict, list]:
    """Part 3, last: the company number on today's lists beside the first company of the last as-of day."""
    counts = {index: Counter() for index in table}
    rows = []
    for index in table:
        for (day, key), filings in table[index].items():
            if day != last_day:
                continue
            number = listed.get((index, key))
            verdict = "no number on the list" if not number else "agrees" if number == first_of(filings) else "differs"
            counts[index][verdict] += 1
            if verdict == "differs":
                rows.append({"index": index, "key": key, "filings": filings, "the_list_gives": number})
    return {index: dict(count) for index, count in counts.items()}, rows


# --- days ---------------------------------------------------------------------------------

def reports_by(record: dict | None, upto: str) -> list[str]:
    return [] if record is None else [day for day, _, _ in record["reports"] if day <= upto]


def reports_after(record: dict | None, day: str) -> list[str]:
    return [] if record is None else [filed for filed, _, _ in record["reports"] if filed > day]


def _first(days: list[str]) -> str | None:
    return min(days) if days else None


def at_changes(changes: dict[str, list[dict]], by_key, record_of) -> tuple[dict, list]:
    """Part 4 at each change of set inside a key."""
    counts: Counter = Counter()
    rows = []
    for key, runs in changes.items():
        for before, after in zip(runs, runs[1:]):
            old, new = first_of(before["filings"]), first_of(after["filings"])
            if old == new:
                continue
            was, now = record_of(old), record_of(new)
            first_report = _first([day for day, _, _ in now["reports"]]) if now else None
            notice = _first(now["notices"]) if now else None
            handed = [day for day in by_key[key] if before["first"] <= day <= before["last"]]
            handed_later = [day for day in by_key[key] if after["first"] <= day <= after["last"]]
            too_long = sum(first_report is not None and day >= first_report for day in handed)
            between = sum(notice is not None and day >= notice and (first_report is None or day < first_report) for day in handed)
            too_early = sum(first_report is None or day < first_report for day in handed_later)
            last_old = reports_by(was, before["last"])
            row = {"key": key, "earlier": before["filings"], "later": after["filings"],
                   "earlier_name": name_on(was, before["last"]), "later_name": name_on(now, after["first"]),
                   "earlier_handed": [before["first"], before["last"]], "later_handed": [after["first"], after["last"]],
                   "earlier_last_report": last_old[-1] if last_old else None, "earlier_next_report": _first(reports_after(was, before["last"])),
                   "later_first_filing": now["first_filing"] if now else None, "later_list_is_whole": now["whole"] if now else None,
                   "later_first_successor_notice": notice, "later_first_report": first_report,
                   "earlier_number_is_in_the_later_set": old in {number for number, _ in parts_of(after["filings"])},
                   "months_later_too_early": too_early, "months_earlier_too_long": too_long, "months_in_between": between}
            counts["changes of company"] += 1
            for what in ("later_too_early", "earlier_too_long", "in_between"):
                counts[f"changes with months {what.replace('_', ' ')}"] += row[f"months_{what}"] > 0
                counts[f"as-of days {what.replace('_', ' ')}"] += row[f"months_{what}"]
            rows.append(row)
    return dict(counts), rows


def every_month(by_key, table, record_of, calendar) -> tuple[dict, list]:
    """Part 4 for every month: a set with no report yet, or whose newest one is old."""
    counts = {index: Counter() for index in table}
    memo: dict = {}

    def judge(day: str, filings: str) -> tuple[str, str | None]:
        if (day, filings) not in memo:
            filed, sure = [], True
            for number, upto in parts_of(filings):
                record = record_of(number)
                filed += reports_by(record, min(day, upto) if upto else day)
                sure = sure and record is not None and (record["whole"] or record["has_facts"] or (record["first_filing"] or "9999") <= day)
            newest = max(filed, default=None)
            if newest is None:
                said = "no report yet" if sure else "not said"
            else:
                old = (date.fromisoformat(day) - date.fromisoformat(newest)).days > OLD_DAYS
                said = "in order" if not old else "old report" if sure else "not said"
            memo[(day, filings)] = (said, newest)
        return memo[(day, filings)]

    rows = []
    for index in table:
        for (day, key), filings in table[index].items():
            said, newest = judge(day, filings)
            counts[index][said] += 1
            if said != "in order":
                number = first_of(filings)
                record = record_of(number)
                rows.append({"day": day, "index": index, "key": key, "filings": filings, "said": said, "newest_report": newest,
                             "sec_name": name_on(record, day), "first_company_first_report": _first([d for d, _, _ in record["reports"]]) if record else None})
    return {index: dict(count) for index, count in counts.items()}, collapse(rows, calendar)


def missed_notices(by_key, record_of) -> list[dict]:
    """Every successor notice a set's first company filed after the first day it is handed for a key: a change not in the table there."""
    out = []
    for key, days in sorted(by_key.items()):
        spans: dict[str, list[str]] = defaultdict(list)
        for day in sorted(days):
            spans[first_of(days[day])].append(day)
        for number, handed in spans.items():
            record = record_of(number)
            for notice in record["notices"] if record else []:
                if handed[0] < notice <= handed[-1]:
                    out.append({"key": key, "company": number, "name": name_on(record, notice), "handed": [handed[0], handed[-1]], "successor_notice": notice,
                                "its_first_report": _first([day for day, _, _ in record["reports"]]), "as_of_days_before_it": sum(day < notice for day in handed)})
    return out


def joined_days(joined: list[dict], record_of) -> list[dict]:
    """Part 5."""
    out = []
    for row in joined:
        parts = parts_of(row["filings"])
        now = record_of(parts[0][0])
        own = now["reports"] if now else []
        first_own = _first([day for day, _, _ in own])
        for number, upto in parts[1:]:
            was = record_of(number)
            theirs = was["reports"] if was else []
            last = [day for day, _, _ in theirs if day <= upto]
            after = [[day, form, end] for day, form, end in theirs if day > upto]
            ends_own = {end: day for day, _, end in reversed(own) if end}
            both = [{"period_end": end, "earlier_filed": day, "later_filed": ends_own[end], "earlier_is_read": day <= upto}
                    for day, _, end in theirs if end in ends_own]
            out.append({"filings": row["filings"], "keys": row["keys"], "handed": [row["first"], row["last"]],
                        "earlier_name": name_on(was, upto), "later_name": name_on(now, row["first"]),
                        "earlier_last_report_read": last[-1] if last else None, "earlier_reports_after_the_day": after[:4], "how_many_after": len(after),
                        "later_first_report": first_own, "later_first_successor_notice": _first(now["notices"]) if now else None,
                        "days_from_the_last_read_to_the_later_first": ((date.fromisoformat(first_own) - date.fromisoformat(last[-1])).days
                                                                       if first_own and last else None),
                        "earlier_reports_read_by_neither": [day for day, _, _ in after if first_own is None or day < first_own],
                        "one_period_from_both": both})
    return out


# --- what is read from disk ------------------------------------------------------------------

class Records:
    """SEC's own record of a company, from the files on disk, read once each: {"name", "former": [(name, from, to)],
    "reports": [(filing day, form, period end)] oldest first, "notices": [filing day], "first_filing", "whole" (the
    lists on disk hold every filing), "has_facts"}. None for a number with no file."""

    def __init__(self):
        from research.lab import paths

        self._raw = paths.raw
        self._held: dict[str, dict | None] = {}

    def __call__(self, number: str) -> dict | None:
        if number not in self._held:
            self._held[number] = self._read(number)
        return self._held[number]

    def _read(self, number: str) -> dict | None:
        heads = [path for folder in ("edgar", "edgar_phase1") if (path := self._raw(folder, "submissions") / f"CIK{number}.submissions.json.gz").is_file()]
        if not heads:
            return None
        loaded = []
        for path in heads:
            with gzip.open(path, "rt", encoding="utf-8") as handle:
                loaded.append(json.load(handle))
        blocks, wanted, missing = [], set(), False
        for one in loaded:
            blocks.append(one["filings"]["recent"])
            wanted |= {row["name"] for row in one["filings"].get("files") or []}
        for name in sorted(wanted):
            path = self._raw("edgar_phase1", "submissions_older") / name
            if path.is_file():
                blocks.append(json.loads(path.read_text(encoding="utf-8")))
            else:
                missing = True
        filings: dict[str, tuple[str, str, str | None]] = {}
        for block in blocks:
            for accession, day, form, end in zip(block["accessionNumber"], block["filingDate"], block["form"], block["reportDate"]):
                filings[accession] = (day, form, end or None)
        facts = self._facts_reports(number)
        first = _first([day for day, _, _ in filings.values()])
        for accession, row in (facts or {}).items():
            filings.setdefault(accession, row)
        latest = max(loaded, key=lambda one: max(one["filings"]["recent"]["filingDate"], default=""))
        former = {(row["name"], (row.get("from") or "")[:10], (row.get("to") or "")[:10]) for row in latest.get("formerNames") or []}
        return {"name": latest.get("name") or "", "former": sorted(former), "first_filing": first, "whole": not missing, "has_facts": facts is not None,
                "reports": sorted((row for row in filings.values() if row[1] in REPORTS), key=lambda row: (row[0], row[2] or "")),
                "notices": sorted(day for day, form, _ in filings.values() if form in SUCCESSOR)}

    def _facts_reports(self, number: str) -> dict[str, tuple[str, str, str | None]] | None:
        """{accession: (filing day, form, the period end most of its facts have)} from the facts file; None with no file."""
        for folder in ("edgar", "edgar_phase1"):
            path = self._raw(folder, "companyfacts") / f"CIK{number}.json.gz"
            if path.is_file():
                break
        else:
            return None
        with gzip.open(path, "rt", encoding="utf-8") as handle:
            facts = json.load(handle)
        seen: dict[str, tuple[str, str]] = {}
        ends_of: dict[str, Counter] = defaultdict(Counter)
        for tags in (facts.get("facts") or {}).values():
            for node in tags.values():
                for rows in (node.get("units") or {}).values():
                    for row in rows:
                        if row.get("form") in REPORTS and row.get("filed") and row.get("accn"):
                            seen[row["accn"]] = (row["filed"], row["form"])
                            ends_of[row["accn"]][row.get("end")] += 1
        return {accession: (day, form, ends_of[accession].most_common(1)[0][0]) for accession, (day, form) in seen.items()}


def read_copies() -> list[tuple[str, dict[str, set[str]]]]:
    """[(day, {ticker: {company number}})]: a ticker given twice in a copy keeps both numbers."""
    from research.lab import paths

    out = []
    for path in sorted(paths.must_exist(paths.raw("sec_ticker_history")).glob("[0-9]*.json")):
        copy: dict[str, set[str]] = defaultdict(set)
        for row in json.loads(path.read_text(encoding="utf-8")).values():
            copy[str(row["ticker"]).upper().replace(".", "-")].add(str(row["cik_str"]).zfill(10))
        stem = path.stem
        out.append((f"{stem[:4]}-{stem[4:6]}-{stem[6:8]}", dict(copy)))
    return out


def _dash(ticker: str | None) -> str | None:
    return ticker.replace(".", "-") if ticker else None


def read_logs() -> tuple[dict, dict, dict]:
    """({(index, key): [(day, side, name)]}, {(index, key): today's name}, {(index, key): today's number}), keys as the lab has them."""
    from research.lab import membership as lab_membership
    from research.lab import paths
    from research.lab0 import membership

    folder = paths.must_exist(paths.raw("wikipedia", WIKI_DATE))
    events, today, numbers = defaultdict(list), {}, {}
    for index in INDEXES:
        aliases = lab_membership.read_aliases(list(ALIASES), index)
        logged = [membership.Change(c.date, _dash(c.added), c.added_name, _dash(c.removed), c.removed_name, c.reason)
                  for c in membership.parse_changes((folder / WIKI_LOG[index]).read_text(encoding="utf-8"))]
        logged += lab_membership.read_extra_changes(list(EXTRA), index)
        for change in membership.canonicalise(logged, aliases):
            for key, name, side in ((change.removed, change.removed_name, "removed"), (change.added, change.added_name, "added")):
                if key:
                    events[(index, key)].append((change.date.isoformat(), side, name or ""))
        plain = {alias.ticker: alias.canonical for alias in aliases if alias.on is None}
        for row in membership.parse_constituents((folder / WIKI_LIST[index]).read_text(encoding="utf-8")):
            key = plain.get(_dash(row["ticker"]), _dash(row["ticker"]))
            today[(index, key)], numbers[(index, key)] = row["name"], row["cik"]
    return {key: sorted(rows, key=lambda row: row[0]) for key, rows in events.items()}, today, numbers


def read_other_tickers() -> dict[str, set[str]]:
    """{key: the tickers the borrowed lists give it, besides its own letters}."""
    out: dict[str, set[str]] = defaultdict(set)
    for path in ALIASES:
        with open(path, encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                out[row["canonical"]].add(row["ticker"])
    for path in EARLIER:
        with open(path, encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                out[row["key"]] |= set(row["traded_as"].split("/"))
    return {key: {ticker for ticker in tickers if ticker and ticker not in own_tickers(key)} for key, tickers in out.items()}


def read_press() -> list[tuple[str, str, str]]:
    from research.lab import paths

    out = []
    for path in sorted(paths.must_exist(paths.raw("spglobal_press", "releases")).glob("*.html")):
        text = re.sub(r"<(script|style)\b.*?</\1>", " ", path.read_text(encoding="utf-8", errors="replace"), flags=re.S | re.I)
        text = html.unescape(re.sub(r"<[^>]+>", " ", text))
        out += [(path.name[:10], name, ticker) for name, ticker in mentions(re.sub(r"\s+", " ", text))]
    return out


def read_table() -> tuple[dict, dict]:
    """({index: {(as-of day, key): set}}, {index: {(as-of day, key): the universe table's number}})."""
    import pandas as pd

    from research.lab import paths

    table, universe = {}, {}
    for index in INDEXES:
        frame = pd.read_parquet(paths.must_exist(paths.panels("phase2", f"filed_for_{index}.parquet")))
        table[index] = {(str(row.date)[:10], row.key): row.filings for row in frame.itertuples()}
        if len(table[index]) != len(frame):
            raise ValueError(f"filed_for of the {index} has a name twice on one day")
        frame = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"universe_{index}.parquet")), columns=["date", "ticker", "cik"])
        universe[index] = {(str(row.date)[:10], row.ticker): row.cik if isinstance(row.cik, str) else None for row in frame.itertuples()}
    return table, universe


def main() -> None:
    from research.lab import paths, results
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    table, universe = read_table()
    calendar = sorted({day for rows in universe.values() for day, _ in rows})
    record_of = Records()
    copies, other = read_copies(), read_other_tickers()
    events, today, numbers = read_logs()
    said = read_press()

    shape, shape_lists, by_key = structure(table, calendar)
    ticker_counts, ticker_rows = by_ticker_list(table, by_key, copies, other, calendar)
    name_counts, name_lists = by_name(table, events, today, record_of, calendar)
    keys_of_ticker: dict[str, set[str]] = defaultdict(set)
    for key in by_key:
        for ticker in own_tickers(key) + sorted(other.get(key, ())):
            keys_of_ticker[ticker].add(key)
    press_counts, press_rows = by_press(table, said, keys_of_ticker, record_of, calendar)
    number_counts, number_rows = by_todays_number(table, numbers, calendar[-1])
    change_counts, change_rows = at_changes(shape_lists["changes"], by_key, record_of)
    month_counts, month_rows = every_month(by_key, table, record_of, calendar)
    notices = missed_notices(by_key, record_of)
    joined = joined_days(shape_lists["joined_sets"], record_of)
    no_row = collapse([{"day": day, "index": index, "key": key, "number_in_the_universe_table": number} for index in INDEXES
                       for (day, key), number in universe[index].items() if (day, key) not in table[index]], calendar)
    strangers = {index: sum(place not in universe[index] for place in table[index]) for index in INDEXES}
    held = {number for days in by_key.values() for filings in days.values() for number, _ in parts_of(filings)}

    counts = {
        "sources": {"as-of days": len(calendar), "copies of SEC's ticker list": len(copies), "first and last copy": [copies[0][0], copies[-1][0]],
                    "company numbers handed": len(held), "with no record of SEC's on disk": sum(record_of(n) is None for n in held),
                    "whose filing lists on disk are not whole": sum(bool(record_of(n)) and not record_of(n)["whole"] for n in held),
                    "with no facts file": sum(bool(record_of(n)) and not record_of(n)["has_facts"] for n in held),
                    "names beside a ticker in press releases": len(set(said))},
        "1 structure": shape,
        "2 SEC's ticker lists, member months": ticker_counts, "2 rows listed": len(ticker_rows),
        "3 names, member months by the two ends (when added / when removed or today)": name_counts,
        "3 rows listed": {what: len(rows) for what, rows in name_lists.items()},
        "3 press releases, mentions": press_counts, "3 today's numbers, names on the last day": number_counts,
        "4 changes of company": change_counts, "4 every month": month_counts, "4 rows listed": len(month_rows), "4 successor notices with no change": len(notices),
        "5 joined sets": {"sets": len(joined), "with a period from both": sum(bool(row["one_period_from_both"]) for row in joined),
                          "with reports read by neither": sum(bool(row["earlier_reports_read_by_neither"]) for row in joined)},
        "6 member months with no row": {index: sum(row["months"] for row in no_row if row["index"] == index) for index in INDEXES},
        "6 rows of the table that are not a member month": strangers}
    path = results.write_new(OUT, {
        "what_it_is": __doc__, "no_return_read": True, "counts": counts,
        "1_structure": shape_lists, "2_ticker_lists": ticker_rows, "3_names": name_lists, "3_press": press_rows, "3_todays_numbers": number_rows,
        "4_changes": change_rows, "4_every_month": month_rows, "4_successor_notices": notices, "5_joined": joined, "6_no_row": no_row})
    print(path.name)
    print(json.dumps(counts, indent=1))


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
