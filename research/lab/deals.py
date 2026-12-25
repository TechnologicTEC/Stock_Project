"""
A share count from before a deal (the owner, 25 Dec 2026, ruling 1 on the market caps: "rule (b) with 24 months").

A market cap is a count as filed times today's close. When a company issues shares in a merger the close moves at once, and the count only when the next
report is filed. So a member month has NO MARKET CAP where the company filed a completed deal after the day its count describes and on or before the as-of
day, and that deal was filed no more than 730 days after an S-4 of the company (the form that registers shares to be issued in a merger). It ends by itself,
once a count that describes a later day is in use.

A COMPLETED DEAL is a form 8-K whose items hold 2.01, or an 8-K12B or 8-K12G3 that does. An amendment (8-K/A) is not one. An S-4 counts with its amendments.
WHOSE FILINGS: the company number the member month has, and no other. So a deal registered under another number is not seen: Pinnacle Financial, January and
February 2026, a known limit.

Measured before it was adopted, on the full filing lists (research/workstreams/phase_2/results/market_caps_deals_full_lists.json). The two functions that say
what a deal is, and which S-4 counts, are the ones that measurement ran on.
"""
from __future__ import annotations

import json
from datetime import date

DEAL_FORMS = frozenset({"8-K", "8-K12B", "8-K12G3"})
DEAL_ITEM = "2.01"
S4_FORMS = ("S-4", "S-4/A")
WITHIN = 730                                    # days between the S-4 and the deal: the owner's 24 months


def is_deal(form, items, *, amendments: bool = False) -> bool:
    """Whether a filing is a report of a completed deal, by its form and the item codes SEC's list gives it."""
    form = form or ""
    known = form in DEAL_FORMS or (amendments and form.endswith("/A") and form[:-2] in DEAL_FORMS)
    return known and DEAL_ITEM in {item.strip() for item in (items or "").split(",")}


def after_an_s4(deal: date, s4_days: list[date], within: int) -> bool:
    """Whether an S-4 was filed on the deal's day or in the `within` days before it."""
    return any(0 <= (deal - day).days <= within for day in s4_days)


def read(filings: list[dict]) -> dict:
    """One company's filings, [{"form", "filed", "items"}], as `since` reads them: {"deals", "s4"}, each a list of filing days."""
    return {"deals": sorted(one["filed"] for one in filings if is_deal(one["form"], one["items"])),
            "s4": sorted(one["filed"] for one in filings if one["form"] in S4_FORMS)}


def since(listed: dict, counted_on: date, as_of: date) -> date | None:
    """The filing day of the last completed deal after the day the count describes and on or before `as_of`, filed within 24 months of an S-4. None where
    there is none: the count stands."""
    return next((day for day in reversed(listed["deals"]) if counted_on < day <= as_of and after_an_s4(day, listed["s4"], WITHIN)), None)


def on_disk(cik: str) -> dict | None:
    """A company's deals and S-4s from SEC's filing lists as saved (raw/edgar and raw/edgar_phase1, the older pages in submissions_older), with
    "pages_not_on_disk", [(first filing day, last)]: what the list names and nobody fetched. None where no list is on disk."""
    from research.lab import paths
    from research.lab0 import edgar_raw

    filings, named, read_one = {}, {}, False

    def add(block: dict) -> None:
        for accession, filed, form, items in zip(block["accessionNumber"], block["filingDate"], block["form"], block["items"]):
            filings[accession] = {"filed": date.fromisoformat(filed), "form": form, "items": items}

    for folder in ("edgar", "edgar_phase1"):
        path = paths.raw(folder, "submissions") / f"CIK{cik}.submissions.json.gz"
        if path.is_file():
            read_one, listed = True, edgar_raw.read_json(path)["filings"]
            add(listed["recent"])
            named.update({page["name"]: page for page in listed.get("files") or []})
    if not read_one:
        return None
    missing = []
    for name, page in named.items():
        path = paths.raw("edgar_phase1", "submissions_older") / name
        if path.is_file():
            add(json.loads(path.read_text(encoding="utf-8")))
        else:
            missing.append((date.fromisoformat(page["filingFrom"]), date.fromisoformat(page["filingTo"])))
    return {**read(list(filings.values())), "pages_not_on_disk": sorted(missing)}
