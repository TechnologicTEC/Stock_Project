"""
Share counts ruled for named months (rulings J and O of 26 Dec 2026 and L2 of 28 Dec 2026): where a report's cover counts shares that are not outstanding, the
balance sheet's count of the same report is used, and where no right count was known on the day the month has no market cap.

THE TABLE is research/workstreams/phase_2/market_cap_count_rulings.csv, one row a stretch of member months of one name in one index:

    index, key, cik, first_as_of, last_as_of, months, count, count_on, form, filed, accession, ruling

  count      the ruled count, or "blank"
  count_on   the day the balance sheet speaks for; `filed` and `accession` say in which report

WHAT IS REFUSED, so that a wrong row cannot pass quietly: a count that is not in that very report of the company's own filed facts, on that day
(CommonStockSharesOutstanding); a month whose company number is not the row's; a report filed after the first month it is used in; two rows for one month; and, in the
build, a row that does not open exactly the months it says (not_opened).

It reads no price and no return, and makes no call.
"""
from __future__ import annotations

import csv
from collections import Counter
from datetime import date
from pathlib import Path

TABLE = Path(__file__).resolve().parents[1] / "workstreams" / "phase_2" / "market_cap_count_rulings.csv"
BLANK, TAG = "blank", "CommonStockSharesOutstanding"


class NotAsRuled(ValueError):
    """The table of ruled counts is not whole, or does not fit the month or the report it speaks of."""


def _row(raw: dict) -> dict:
    who = f"{raw.get('index')} {raw.get('key')} {raw.get('first_as_of')}"
    if not all((raw.get(name) or "").strip() for name in ("index", "key", "cik", "first_as_of", "last_as_of", "months", "count", "ruling")):
        raise NotAsRuled(f"{who}: a row names its index, key, company number, months, count and ruling")
    row = {**{name: raw[name].strip() for name in ("index", "key", "cik", "accession", "ruling")}, "months": int(raw["months"]), "count": None, "on": None, "filed": None,
           "first_as_of": date.fromisoformat(raw["first_as_of"]), "last_as_of": date.fromisoformat(raw["last_as_of"])}
    if raw["count"].strip() != BLANK:
        if not raw["count"].strip().isdigit() or not row["accession"]:
            raise NotAsRuled(f"{who}: the count is a whole number with the report it stands in, or {BLANK}")
        row.update(count=float(raw["count"]), on=date.fromisoformat(raw["count_on"]), filed=date.fromisoformat(raw["filed"]))
        if row["filed"] > row["first_as_of"]:
            raise NotAsRuled(f"{who}: the report was filed after the first month it is used in")
    return row


def read(path: Path | None = None) -> list[dict]:
    with open(path or TABLE, encoding="utf-8", newline="") as handle:
        rows = [_row(raw) for raw in csv.DictReader(handle)]
    for at, one in enumerate(rows):
        if any((one["index"], one["key"]) == (two["index"], two["key"]) and one["first_as_of"] <= two["last_as_of"] and two["first_as_of"] <= one["last_as_of"] for two in rows[at + 1:]):
            raise NotAsRuled(f"{one['index']} {one['key']}: two rows for one month")
    return rows


def _row_for(rows: list[dict], index: str, key: str, as_of: date) -> dict | None:
    return next((row for row in rows if (row["index"], row["key"]) == (index, key) and row["first_as_of"] <= as_of <= row["last_as_of"]), None)


def on(rows: list[dict], *, index: str, key: str, as_of: date, cik: str | None, companyfacts: dict | None) -> dict | None:
    """What is ruled for a member month: {"count" (None: blank), "on", "filed", "ruling"}, or None where nothing is. The count is looked up in the report it is said to
    stand in, in the company's own filed facts."""
    row = _row_for(rows, index, key, as_of)
    if row is None:
        return None
    if cik != row["cik"]:
        raise NotAsRuled(f"{index} {key} {as_of}: ruled for company {row['cik']}, and the month's company is {cik}")
    if row["count"] is not None:
        filed = ((((companyfacts or {}).get("facts") or {}).get("us-gaap") or {}).get(TAG) or {}).get("units") or {}
        if not any(fact.get("accn") == row["accession"] and fact.get("end") == row["on"].isoformat() and fact.get("val") == row["count"]
                   and fact.get("filed") == row["filed"].isoformat() for fact in filed.get("shares", [])):
            raise NotAsRuled(f"{index} {key} {as_of}: report {row['accession']} does not hold a balance sheet count of {row['count']:.0f} on {row['on']}")
    return {name: row[name] for name in ("count", "on", "filed", "ruling")}


def not_opened(rows: list[dict], months: list[tuple[str, str, date]]) -> list[str]:
    """The rows that do not open exactly as many of the member months (index, key, as-of day) as they say."""
    opened: Counter = Counter()
    for index, key, as_of in months:
        row = _row_for(rows, index, key, as_of)
        if row is not None:
            opened[(index, key, row["first_as_of"])] += 1
    return [f"{row['index']} {row['key']} from {row['first_as_of']}: {row['months']} months ruled, {opened[(row['index'], row['key'], row['first_as_of'])]} found"
            for row in rows if opened[(row["index"], row["key"], row["first_as_of"])] != row["months"]]
