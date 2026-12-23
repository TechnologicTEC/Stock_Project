"""
The fund's own record of SPY's distributions, and Alpaca's list held against
it. The owner, 12 Dec 2026, session 4: "Read the fund's own record of its
distributions: its SEC filings first ... or State Street's own published
distribution history if the filings do not give each quarter's ex-date and
amount. No aggregator site. Hold ALL of Alpaca's 41 listed dividends against
that record, not only the two quarters, and bring me any other that
differs." And: "Do not work out a quarter's amount from a yearly total: a
total may show a quarter is missing, but each amount comes from a record that
states it."

THE RECORD (`read`). The trust's SEC filings give a total a unit for a year
and no quarter's amount (results/spy_distribution_filings.json), so the
record is State Street's own file of the historical distributions of its SPDR
ETFs, saved under raw/statestreet/ and read only from the file whose hash its
manifest names. SPY's rows only: the ex-date and the dividend a unit, as the
file prints them. A row of SPY that cannot be read, or an ex-date held twice,
is an error: a row is never left out.

HELD AGAINST IT (`hold`), by the rule written on 12 Dec 2026 at 9:04pm,
before the record was read:
  AGREES            the record holds a distribution on the listed ex-date,
                    of the listed amount to the last decimal place the
                    record prints (half a unit of that place either way)
  ANOTHER AMOUNT    the record holds the day, at another amount
  NO SUCH DAY       the record holds no distribution on the listed ex-date
  NOT LISTED        a distribution of the record with an ex-date inside the
                    bars (after the first bar, to the last) that the list
                    does not hold
Nothing here decides what is done about a row.

THE TOTALS (`totals`). The trust's yearly and half-yearly reports state one
total a unit for the period. A list of dividends is added up over each
period by ex-date and held to the stated total, to half a cent. This shows
whether a quarter is missing. IT MAKES NO AMOUNT: nothing is ever taken from
a total.

Pure reading and counting on amounts a unit: no price, no return.
"""
from __future__ import annotations

import hashlib
from datetime import date, datetime
from pathlib import Path

from research.lab import paths

TICKER = "SPY"
COLUMNS = {"ticker": "TICKER", "ex_date": "EX-DATE", "amount": "DIVIDEND ($)", "short": "SHORT TERM CAPITAL GAIN ($)",
           "long": "LONG TERM CAPITAL GAIN ($)"}
AGREES, ANOTHER_AMOUNT, NO_SUCH_DAY = "agrees", "another amount", "no such day in the record"
HALF_A_CENT = 0.005
_ROUNDING = 1e-9                     # what a sum of floats may be off by; far under any printed place


class NotTheSavedRecord(RuntimeError):
    """The file is not the one its manifest names."""


def _day(value) -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    return datetime.strptime(str(value).strip(), "%m/%d/%Y").date()


def _money(value) -> float:
    text = "" if value is None else str(value).strip()
    return float(text) if text else 0.0


def read(path, *, sha256: str) -> list[dict]:
    """SPY's rows of State Street's file, oldest first: {"ex_date", "amount", "amount_as_printed", "decimals",
    "capital_gain"}. Only from the file with this hash."""
    import openpyxl

    path = paths.must_exist(Path(path))
    found = hashlib.sha256(path.read_bytes()).hexdigest()
    if found != sha256:
        raise NotTheSavedRecord(f"{path} is not the file its manifest names (its hash is {found[:12]}..., the manifest's "
                                f"{str(sha256)[:12]}...). Nothing was read from it.")
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        rows = [list(row) for sheet in book.worksheets[:1] for row in sheet.iter_rows(values_only=True)]
    finally:
        book.close()
    head = [str(cell).strip() if cell is not None else "" for cell in (rows[0] if rows else [])]
    missing = [name for name in COLUMNS.values() if name not in head]
    if missing:
        raise ValueError(f"{path.name} does not have the columns {missing}: it is not the file this reader knows")
    at = {key: head.index(name) for key, name in COLUMNS.items()}
    out, seen = [], set()
    for number, row in enumerate(rows[1:], start=2):
        row = row + [None] * (len(head) - len(row))
        if str(row[at["ticker"]] or "").strip() != TICKER:
            continue
        try:
            ex = _day(row[at["ex_date"]])
        except ValueError as exc:
            raise ValueError(f"{path.name}, row {number}: the ex-date {row[at['ex_date']]!r} of a row of {TICKER} cannot be read") from exc
        printed = str(row[at["amount"]] if row[at["amount"]] is not None else "").strip()
        try:
            amount = float(printed)
        except ValueError as exc:
            raise ValueError(f"{path.name}, row {number}: the amount {printed!r} of a row of {TICKER} cannot be read") from exc
        if ex in seen:
            raise ValueError(f"{path.name} holds {TICKER}'s ex-date {ex} twice")
        seen.add(ex)
        out.append({"ex_date": ex, "amount": amount, "amount_as_printed": printed,
                    "decimals": len(printed.split(".")[1]) if "." in printed else 0,
                    "capital_gain": _money(row[at["short"]]) + _money(row[at["long"]])})
    if not out:
        raise ValueError(f"{path.name} holds no row of {TICKER}: this is not read as a fund that paid nothing")
    return sorted(out, key=lambda row: row["ex_date"])


def hold(listed: list[dict], record: list[dict], *, first: date, last: date) -> dict:
    """Alpaca's rows ({"ex_date", "rate"}) held against the record's (from `read`): every listed row with how it
    reads, the rows that differ, and the record's distributions inside the bars that the list does not hold."""
    by_day = {row["ex_date"]: row for row in record}
    days = [date.fromisoformat(str(row["ex_date"])) for row in listed]
    twice = sorted({day.isoformat() for day in days if days.count(day) > 1})
    if twice:
        raise ValueError(f"the list holds an ex-date twice: {twice}")
    rows = []
    for day, row in sorted(zip(days, listed), key=lambda pair: pair[0]):
        rate, held = float(row["rate"]), by_day.get(day)
        if held is None:
            rows.append({"ex_date": day.isoformat(), "listed": rate, "record": None, "gap": None, "reads": NO_SUCH_DAY})
            continue
        gap = rate - held["amount"]
        within = 0.5 * 10 ** (-held["decimals"]) + _ROUNDING
        rows.append({"ex_date": day.isoformat(), "listed": rate, "record": held["amount_as_printed"], "gap": gap,
                     "reads": AGREES if abs(gap) <= within else ANOTHER_AMOUNT})
    inside = [row for row in record if first < row["ex_date"] <= last]
    not_listed = [{"ex_date": row["ex_date"].isoformat(), "record": row["amount_as_printed"], "capital_gain": row["capital_gain"]}
                  for row in inside if row["ex_date"] not in set(days)]
    return {"listed_rows": len(rows), "agree": sum(row["reads"] == AGREES for row in rows),
            "differ": [row for row in rows if row["reads"] != AGREES], "not_listed": not_listed, "record_rows": len(record),
            "record_rows_inside_the_bars": len(inside),
            "record_rows_with_a_capital_gain": [row["ex_date"].isoformat() for row in inside if row["capital_gain"]], "listed": rows}


def _first_day(period_end: date, months: int) -> date:
    index = period_end.year * 12 + (period_end.month - 1) - months + 1
    return date(index // 12, index % 12 + 1, 1)


def totals(dividends: list[tuple[date, float]], stated: list[dict]) -> list[dict]:
    """A list of (ex-date, amount) added up over each stated period ({"period_end", "months", "a_unit", "filing"}) and
    held to the total the filing states, to half a cent; the earliest period first. It shows whether a quarter is
    missing. No amount is made from it."""
    out = []
    for period in sorted(stated, key=lambda period: (period["period_end"], period["months"])):
        lo, hi = _first_day(period["period_end"], period["months"]), period["period_end"]
        inside = sorted((day, amount) for day, amount in dividends if lo <= day <= hi)
        added = sum(amount for _, amount in inside)
        out.append({"period_end": hi.isoformat(), "months": period["months"], "first_day": lo.isoformat(), "filing": period["filing"],
                    "stated": period["a_unit"], "dividends": len(inside), "ex_dates": [day.isoformat() for day, _ in inside],
                    "sum": round(added, 6), "stated_less_sum": round(period["a_unit"] - added, 6),
                    "agrees": abs(period["a_unit"] - added) <= HALF_A_CENT + _ROUNDING})
    return out
