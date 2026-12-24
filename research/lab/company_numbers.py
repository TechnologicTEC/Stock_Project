"""
SEC company numbers for names that left an index before 2021 (the owner, 4 Dec 2026).

SEC has no dated ticker lists before 2021, and the current ticker file is no
guide to dead companies or reused tickers. So:

1. A name is matched by COMPANY NAME, former names included, against SEC's
   full company-name list (cik-lookup-data.txt: one line per name a registrant
   has ever had).
2. Each match is confirmed with the company's own filings: it must have filed
   an annual or quarterly report during its membership years.
3. Exactly one confirmed company is a match. None, or more than one, is listed
   for a person to look at. Nothing is guessed.

Names are compared by a key: upper case, punctuation dropped, a leading "THE"
and trailing legal words dropped, and the remaining words sorted, because
SEC's older names are written surname first ("PENNEY J C CO INC"). The loose
key also drops trailing words like HOLDINGS and GROUP; it is used only when the
tight key finds nothing.
"""
from __future__ import annotations

import re
from datetime import date, timedelta

_LEGAL = {"INC", "INCORPORATED", "CORP", "CORPORATION", "CO", "COMPANY", "LTD", "LIMITED", "PLC", "LLC",
          "LP", "NV", "SA", "AG", "AND"}
_LOOSE = _LEGAL | {"HOLDINGS", "HOLDING", "GROUP", "FINANCIAL", "INTERNATIONAL", "INDUSTRIES", "ENTERPRISES",
                   "COMPANIES", "WORLDWIDE", "GLOBAL", "TRUST"}
_SPELT_OUT = {"NV", "SA", "LP", "AG"}                  # a legal form written as separate letters
CONTAINS_MOST = 20                                    # more names than this containing it: not searched
_STATE_TAG = re.compile(r"/[A-Z]{2,5}/?\s*$")           # "AETNA INC /PA/", "XYZ CORP /NEW/"
ANNUAL_OR_QUARTERLY = {"10-K", "10-K405", "10-KT", "10-Q", "10-QT", "20-F", "40-F"}
OTHER_COMPANY_FILINGS = {"8-K", "DEF 14A", "DEFM14A", "S-4", "15-12B", "15-12G", "25", "25-NSE"}
# A member's reports can fall a little outside its member months: the last
# annual report before the first month, and the last quarter after a takeover.
BEFORE, AFTER = timedelta(days=370), timedelta(days=120)


def name_key(name: str, *, loose: bool = False) -> str:
    text = re.sub(r"\([^)]*\)", " ", (name or "").upper())        # "Westar Energy (renamed Evergy)"
    text = _STATE_TAG.sub(" ", text).replace("&", " AND ")
    text = re.sub(r"['’`]", "", text)                         # "Sotheby's" is SOTHEBYS, one word
    words = re.sub(r"[^A-Z0-9 ]+", " ", text).split()
    while len(words) >= 2 and words[-2] + words[-1] in _SPELT_OUT:      # "N V", "S A", "L P"
        words[-2:] = [words[-2] + words[-1]]
    if words and words[0] == "THE":
        words = words[1:]
    drop = _LOOSE if loose else _LEGAL
    kept = list(words)
    while kept and kept[-1] in drop:
        kept.pop()
    return " ".join(sorted(kept or words))


def read_name_list(lines) -> dict:
    """SEC's name list as {"tight": {key: {cik}}, "loose": {key: {cik}},
    "lines", "names"}. Each line is NAME:NUMBER: in bytes; a few have no name."""
    tight: dict[str, set[str]] = {}
    loose: dict[str, set[str]] = {}
    n_lines = n_names = 0
    for raw in lines:
        n_lines += 1
        name, cik, _ = raw.rstrip(b"\r\n").rsplit(b":", 2)
        text = name.decode("latin-1").strip()
        if not text:
            continue
        n_names += 1
        number = cik.decode("ascii").zfill(10)
        tight.setdefault(name_key(text), set()).add(number)
        loose.setdefault(name_key(text, loose=True), set()).add(number)
    return {"tight": tight, "loose": loose, "lines": n_lines, "names": n_names}


def candidates(log_names: list[str], index: dict) -> dict:
    """{"tier": "exact" | "loose" | None, "ciks": sorted numbers} for a company
    the change log called any of `log_names`."""
    for tier, table, is_loose in (("exact", index["tight"], False), ("loose", index["loose"], True)):
        found: set[str] = set()
        for name in log_names:
            found |= table.get(name_key(name, loose=is_loose), set())
        if found:
            return {"tier": tier, "ciks": sorted(found)}
    return {"tier": None, "ciks": []}


def candidates_at(log_names: list[str], index: dict, tier: str) -> list[str] | None:
    """The company numbers one tier finds, sorted.

    exact     the same tight key as one of the log's names
    loose     the same loose key
    contains  every word of the log's name is in SEC's name, which has at most
              two more words. Only for a name with two or more words, or one
              word of six letters or more; None when the name is too short to
              search for inside other names, or more than CONTAINS_MOST
              companies contain it.
    """
    if tier in ("exact", "loose"):
        table, is_loose = (index["tight"], False) if tier == "exact" else (index["loose"], True)
        found: set[str] = set()
        for name in log_names:
            found |= table.get(name_key(name, loose=is_loose), set())
        return sorted(found)
    if tier != "contains":
        raise ValueError(f"unknown tier {tier!r}")
    wanted = [set(name_key(name).split()) for name in log_names]
    wanted = [words for words in wanted if len(words) >= 2 or any(len(w) >= 6 for w in words)]
    if not wanted:
        return None
    found = set()
    for key, ciks in index["tight"].items():
        words = set(key.split())
        if any(w <= words and len(words) - len(w) <= 2 for w in wanted):
            found |= ciks
            if len(found) > CONTAINS_MOST:
                return None
    return sorted(found)


def reports_in_span(filing_index: dict, first: date, last: date) -> dict:
    """What the company filed between `first` and `last` (widened by BEFORE and
    AFTER), from the filings its index lists. `older_filings_not_listed_here`
    is True when the index names older files that could hold filings in the
    span and the listed ones do not reach back to its start."""
    recent = filing_index.get("filings", {}).get("recent", {})
    forms, days = recent.get("form", []), recent.get("filingDate", [])
    lo, hi = first - BEFORE, last + AFTER
    periodic = other = 0
    for form, day in zip(forms, days):
        if lo.isoformat() <= day <= hi.isoformat():
            periodic += form in ANNUAL_OR_QUARTERLY
            other += form in OTHER_COMPANY_FILINGS
    oldest = min(days) if days else None
    older = [f for f in filing_index.get("filings", {}).get("files", [])
             if f.get("filingFrom", "9999") <= hi.isoformat() and f.get("filingTo", "0000") >= lo.isoformat()]
    return {"annual_or_quarterly": periodic, "other_company_filings": other, "oldest_listed": oldest,
            "older_filings_not_listed_here": bool(older) and (oldest is None or oldest > lo.isoformat())}


def resolve(log_names: list[str], ciks: list[str], filing_indexes: dict[str, dict], first: date, last: date) -> dict:
    """One name's verdict from its candidates' filing indexes.

    matched              exactly one candidate filed an annual or quarterly report in the span
    ambiguous            more than one did: not chosen between
    needs older filings  no candidate is confirmed yet, and at least one has older filings not listed
    unmatched            none did, or there was no candidate
    """
    if not ciks:
        return {"status": "unmatched", "cik": None, "confirmed": [], "rejected": {},
                "why": "no company of that name in SEC's list"}
    confirmed, rejected, needs = [], {}, []
    for cik in ciks:
        index = filing_indexes.get(cik)
        if index is None:
            rejected[cik] = "no filing index"
            continue
        seen = reports_in_span(index, first, last)
        if seen["annual_or_quarterly"]:
            confirmed.append(cik)
        elif seen["older_filings_not_listed_here"]:
            needs.append(cik)
        else:
            rejected[cik] = "no annual or quarterly report filed in its membership years"
    if len(confirmed) == 1 and not needs:
        return {"status": "matched", "cik": confirmed[0], "confirmed": confirmed, "rejected": rejected}
    if len(confirmed) > 1 and not needs:
        # More than one registrant of that name reported in those years: an old company and the one that
        # took its name, often. The company that was in the index for the whole span was filing reports
        # both when its membership began and when it ended.
        at_both_ends = [cik for cik in confirmed
                        if reports_in_span(filing_indexes[cik], first, first)["annual_or_quarterly"]
                        and reports_in_span(filing_indexes[cik], last, last)["annual_or_quarterly"]]
        if len(at_both_ends) == 1:
            return {"status": "matched", "cik": at_both_ends[0], "confirmed": confirmed, "rejected": rejected,
                    "decided_by": "the only one filing reports both when its membership began and when it ended"}
    if len(confirmed) > 1:
        return {"status": "ambiguous", "cik": None, "confirmed": confirmed, "rejected": rejected, "needs": needs}
    if needs:
        return {"status": "needs older filings", "cik": None, "confirmed": confirmed, "rejected": rejected,
                "needs": needs}
    return {"status": "unmatched", "cik": None, "confirmed": [], "rejected": rejected,
            "why": "no candidate filed an annual or quarterly report in its membership years"}


def set_aside_shared(rows: list[dict]) -> list[dict]:
    """Rows with any company number that was matched to two names set aside
    (status "shared number", no number). One registrant under two keys means a
    company took another's name or seat part-way: a person has to split it."""
    holders: dict[str, list[str]] = {}
    for row in rows:
        if row.get("status") == "matched":
            holders.setdefault(row["cik"], []).append(row["key"])
    out = []
    for row in rows:
        keys = holders.get(row.get("cik") or "", [])
        if row.get("status") == "matched" and len(keys) > 1:
            row = {**row, "status": "shared number", "shared_number": row["cik"], "cik": None,
                   "shared_with": [key for key in keys if key != row["key"]]}
        out.append(row)
    return out


def read_earlier(files) -> dict[str, list[dict]]:
    """{key: its rows} from the lists of EARLIER companies (predecessors.csv, earlier_numbers.csv): a row
    says that from first_day to last_day the key's company was this SEC number. A row with no number
    (not settled) settles nothing and is left out."""
    import csv

    out: dict[str, list[dict]] = {}
    for path in files:
        with open(path, encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                if row.get("cik"):
                    out.setdefault(row["key"], []).append(row)
    return out


def number_for(key: str, as_of: date, entry: date, today: dict[str, str], earlier: dict[str, list[dict]]) -> str | None:
    """The SEC company number a key meant for one month of the lab's calendar.

    as_of, entry   the day the month is scored on and the day it is entered
    today          {key: the number the key has today}
    earlier        read_earlier's rows

    An earlier company's row covers the month when the month is entered on or after its first day and
    scored on or before its last. So the month scored on the last day is still the earlier company's
    (what was public that day is its filings), and January 2016, scored on 31 December 2015 and entered
    on the first bar, is covered by a row that starts on the first bar. Otherwise today's number; None
    for a key with neither. Two rows that name different companies for one month are an error: a company
    is never chosen between.

    ONE CASE IS NOT A CHOICE (8 Dec 2026, for NWE's two companies, one after the other): the month entered
    on a successor's first day is scored before that day, so the earlier company's row and the successor's
    both cover it. What was public on the score day is the earlier company's. So where rows of different
    companies cover a month and EXACTLY ONE of them holds the score day inside its own days (first_day to
    last_day), that one is the company. Two that both hold it, or neither, are still the error."""
    covering = [row for row in earlier.get(key, [])
                if row["first_day"] <= entry.isoformat() and as_of.isoformat() <= row["last_day"]]
    found = {row["cik"] for row in covering}
    if len(found) > 1:
        holding = {row["cik"] for row in covering if row["first_day"] <= as_of.isoformat() <= row["last_day"]}
        if len(holding) == 1:
            return holding.pop()
    if len(found) > 1:
        raise ValueError(f"{key}: the lists of earlier companies give {sorted(found)} for the month scored on {as_of}")
    return found.pop() if found else today.get(key)


def read_carried_on(path) -> set[tuple[str, str]]:
    """{(key, the earlier company's number)} for the changes of number RULED "carried on" in
    carried_on.csv. The owner, 5 Dec 2026: an earlier company's filings are carried across a change only
    where the new company's own filing shows a holding-company reorganisation (it took over as
    successor issuer and each old share became one new share). Never for a merger. Every row cites the
    filing. A row ruled "for the owner" or "not carried on" carries nothing."""
    import csv

    with open(path, encoding="utf-8", newline="") as handle:
        return {(row["key"], row["earlier_cik"]) for row in csv.DictReader(handle) if row["ruling"] == "carried on"}


def filings_for(key: str, as_of: date, entry: date, today: dict[str, str], earlier: dict[str, list[dict]],
                carried: set[tuple[str, str]]) -> list[tuple[str, date | None]]:
    """Whose filings stand for a key in one month: [(company number, last filing day to read or None)].

    In an earlier company's month: that company's, all of them. In today's company's month: today's,
    and also the filings an earlier company filed ON OR BEFORE ITS LAST DAY, where that change is in
    `carried` (read_carried_on). A filing the earlier company made after the change is never read: it
    may live on as a subsidiary that still reports. [] for a key with no number.

    A SUCCESSOR THAT IS ITSELF A ROW OF THE EARLIER LIST (the owner, 8 and 10 Dec 2026, for NWE, a key with no
    number today whose two companies are both such rows): in its months the filings of a row that ENDS
    BEFORE ITS OWN FIRST DAY are carried in the same way, where that change is in `carried`. A row whose
    days run into the successor's, and any row after it, carry nothing into it."""
    number = number_for(key, as_of, entry, today, earlier)
    if number is None:
        return []
    out: list[tuple[str, date | None]] = [(number, None)]
    if number == today.get(key):
        for row in earlier.get(key, []):
            last = date.fromisoformat(row["last_day"])
            if (key, row["cik"]) in carried and last < as_of and (row["cik"], last) not in out:
                out.append((row["cik"], last))
        return out
    own_first = min((row["first_day"] for row in earlier.get(key, []) if row["cik"] == number), default=None)
    if own_first is not None:
        for row in earlier.get(key, []):
            last = date.fromisoformat(row["last_day"])
            if row["cik"] != number and row["last_day"] < own_first and (key, row["cik"]) in carried and last < as_of \
                    and (row["cik"], last) not in out:
                out.append((row["cik"], last))
    return out


def read_filed_for_rulings(path) -> dict[str, list[dict]]:
    """{key: its rows} from filed_for_rulings.csv (the owner, 24 Dec 2026, on issue 1 of the red team's review of the filed figures): the
    months, by the days they are scored on, for which the lists of earlier companies gave a name another company or a later one too
    early. "blank": the name has no filings that month. "own company": those of `cik`. `market_cap` "blank": the lab's own is not handed
    over either. FOR THE TABLES OF FILED FIGURES ALONE: the loader, the universe table and the controls do not read it."""
    import csv

    out: dict[str, list[dict]] = {}
    with open(path, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            if (row["ruling"], bool(row["cik"])) not in (("blank", False), ("own company", True)):
                raise ValueError(f"{row['key']}: a ruling is \"blank\" with no company number, or \"own company\" with one")
            out.setdefault(row["key"], []).append(row)
    return out


def ruling_on(key: str, as_of: date, rulings: dict[str, list[dict]]) -> dict | None:
    """The row of read_filed_for_rulings that covers the month scored on `as_of`, or None."""
    return next((row for row in rulings.get(key, ()) if row["first_as_of"] <= as_of.isoformat() <= row["last_as_of"]), None)


def as_ruled(key: str, as_of: date, parts: list, rulings: dict[str, list[dict]]) -> list:
    """filings_for's answer for the month, or what was ruled in its place."""
    row = ruling_on(key, as_of, rulings)
    return parts if row is None else [] if row["ruling"] == "blank" else [(row["cik"], None)]


def facts_together(parts: list[tuple[dict, date | None]]) -> dict:
    """One SEC company-facts dict from several companies' (filings_for's answer, each number's facts
    read): every fact of each, less the facts a company filed after its last day to read. The first
    part gives the name and number. What is handed in is not changed. The engine's own reader then
    keeps the first filed value of each period, as it does for one company."""
    out: dict = {key: value for key, value in parts[0][0].items() if key != "facts"} if parts else {}
    out["facts"] = {}
    for facts, upto in parts:
        for taxonomy, tags in (facts.get("facts") or {}).items():
            for tag, node in tags.items():
                for unit, rows in (node.get("units") or {}).items():
                    kept = [row for row in rows if upto is None or (row.get("filed") or "9999") <= upto.isoformat()]
                    if kept:
                        target = out["facts"].setdefault(taxonomy, {}).setdefault(
                            tag, {key: value for key, value in node.items() if key != "units"} | {"units": {}})
                        target["units"].setdefault(unit, []).extend(kept)
    return out
