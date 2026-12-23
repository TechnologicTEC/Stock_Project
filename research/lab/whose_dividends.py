"""
Whose dividends a fully adjusted series carries, where another dividend payer
used the ticker before (the owner, 11 Dec 2026: "BNY, COR, DOC, CADE: check the
reading first. Ask Alpaca's dividend list under the earlier tickers (count
first, my go) and match the dates.").

THE READING TO BE CHECKED (the lead's of 10 Dec 2026, not a ruling): the
fully adjusted series Alpaca gives for a symbol takes out the dividends
recorded under that symbol, whoever paid them, so the series of a company
that took over a ticker carries the dividends of the company that used the
ticker before.

THE RULE OF THE MATCH (research/CHANGELOG.md, 11 Dec 2026, "How it is read",
point 2: written before any row of the list under the earlier tickers was
seen). For a key:

  (a) THE KEY'S DAYS, the days on which its series steps beside a dividend
      listed under its symbol, are NOT the own company's ex-days under its
      earlier ticker, but for the few both companies share. A day is held
      against the own company's list (`sort_day`):
        OWN      the own company lists a dividend that day at the same rate
        SHARED   it lists one that day at another rate: both went ex
        OTHERS   it lists none that day
  (b) ON THE OWN COMPANY'S EX-DAYS under the earlier ticker THE SERIES STEPS
      TOO, by that dividend over the key's own close. An own ex-day that is
      not listed under the key's symbol is read in the files
      (`own_day_reads`), by what rounding allows
      (research.lab.double_dividends.allowed):
        ONCE          the step is one dividend at the key's own close
        NO STEP       the series does not step
        CANNOT TELL   rounding allows both: the dividend is too small
        ANOTHER SIZE  it is neither

  CONFIRMED   no day of (a) is OWN, and of the own ex-days of (b) at least
              one reads ONCE and none reads NO STEP or ANOTHER SIZE
  WRONG       every day of (a) is OWN: "the reading is WRONG for that key and
              nothing is taken out of it"
  BETWEEN     anything else: "brought to him as it is"

No share of days is written into the rule ("the few both companies share"
are the SHARED days, which do not count against (a); "anything between" is
not sorted further). Pure functions on rates and price LEVELS: nothing here
computes a return.
"""
from __future__ import annotations

OWN, SHARED, OTHERS = "the own company's", "a day both companies share", "not the own company's"
ONCE, NO_STEP, ANOTHER_SIZE, CANNOT_TELL = "once", "no step", "another size", "cannot be told"
CONFIRMED, WRONG, BETWEEN = "confirmed", "wrong", "between: brought to the owner as it is"
SAME_RATE = 1e-9


def sort_day(rate: float, own_rates: list) -> str:
    """One day of the key's (a dividend of `rate` listed under its symbol), held against the rates the own
    company lists that day under its earlier ticker ([] where it lists none)."""
    if not own_rates:
        return OTHERS
    return OWN if any(abs(float(rate) - float(own)) <= SAME_RATE for own in own_rates) else SHARED


def own_day_reads(the_step: float, the_once: float, *, allowed: float) -> str:
    """One own ex-day read in the series: `the_step` is what the series takes out on the day
    (research.lab.double_dividends.step), `the_once` what one dividend at the key's own close would
    (research.lab.double_dividends.once), `allowed` what rounding allows."""
    near_once = abs(the_step / the_once - 1.0) <= allowed
    near_none = abs(the_step - 1.0) <= allowed
    if near_once and near_none:
        return CANNOT_TELL
    if near_once:
        return ONCE
    return NO_STEP if near_none else ANOTHER_SIZE


def verdict(days: list, own_reads: list) -> dict:
    """The reading for one key, by THE RULE OF THE MATCH.

    days        how each of the key's days was sorted (`sort_day`)
    own_reads   how each own ex-day not listed under the key's symbol reads (`own_day_reads`)"""
    by_day = {kind: sum(day == kind for day in days) for kind in (OWN, SHARED, OTHERS)}
    by_read = {kind: sum(read == kind for read in own_reads) for kind in (ONCE, NO_STEP, ANOTHER_SIZE, CANNOT_TELL)}
    a_holds = bool(days) and by_day[OWN] == 0
    b_holds = by_read[ONCE] > 0 and by_read[NO_STEP] == 0 and by_read[ANOTHER_SIZE] == 0
    if days and by_day[OWN] == len(days):
        reading = WRONG
    elif a_holds and b_holds:
        reading = CONFIRMED
    else:
        reading = BETWEEN
    return {"reading": reading, "a_no_day_is_the_own_companys": a_holds, "b_the_own_ex_days_step_once": b_holds,
            "days": by_day, "own_ex_days": by_read}


THE_OTHER_COMPANYS, THE_KEYS_OWN, DAY_NOT_SETTLED = "the other company's", "the key's own", "not settled"
NO_CLOSE = "the other company has no own close the day before"


def rule_day(sort: str, at_the_keys_own_close: str, *, at_the_other_companys_close: str | None = None) -> str:
    """ONE DAY UNDER THE KEY'S SYMBOL, RULED: the other company's, the key's own, or not settled.

    sort                          how the own company's list under its earlier ticker holds the day (`sort_day`)
    at_the_keys_own_close         how the step reads against ONE dividend of the listed rate at the key's own close
                                  the day before (`own_day_reads`)
    at_the_other_companys_close   None: THE RULE OF 11 DEC 2026 (other_companys_dividends.py, written before any
                                  step from September 2021 on was measured):
                                    THE OTHER COMPANY'S   the own company lists nothing that day and the step is
                                                          ANOTHER SIZE at the key's own close
                                    THE KEY'S OWN         the step reads ONCE at the key's own close
                                    NOT SETTLED           anything else
                                  Given: THE RULE OF 12 DEC 2026, for a key whose other company's own closes are
                                  on disk (the owner, of COR: "hold the step to CoreSite's own close"). How the step
                                  reads against one dividend at THE OTHER COMPANY'S own close the day before, or
                                  NO_CLOSE where it has none:
                                    THE OTHER COMPANY'S   the own company lists nothing that day AND the step
                                                          reads ONCE at the other company's close, whatever it
                                                          reads at the key's own
                                    THE KEY'S OWN         not that, and the step reads ONCE at the key's own
                                                          close
                                    NOT SETTLED           anything else"""
    if at_the_other_companys_close is None:
        if at_the_keys_own_close == ONCE:
            return THE_KEYS_OWN
        return THE_OTHER_COMPANYS if sort == OTHERS and at_the_keys_own_close == ANOTHER_SIZE else DAY_NOT_SETTLED
    if sort == OTHERS and at_the_other_companys_close == ONCE:
        return THE_OTHER_COMPANYS
    return THE_KEYS_OWN if at_the_keys_own_close == ONCE else DAY_NOT_SETTLED


def in_order(the_other_companys: list, the_keys_own: list) -> bool:
    """THE ORDER: a ticker changes hands once, so every day ruled the other company's is before every day ruled
    the key's own. True with no day of either kind."""
    return not the_other_companys or not the_keys_own or max(the_other_companys) < min(the_keys_own)


def read_table(path) -> dict[str, list[dict]]:
    """{key: [{"symbol", "day", "rate", "the_series_step", "why"}]}, each key's days oldest first, from THE TABLE
    of the days on which a fully adjusted series takes out ANOTHER COMPANY'S dividend
    (research/workstreams/phase-1/dividends_of_another_company.csv; the owner, 11 Dec 2026: "If confirmed, take the
    other company's dividends out of the adjusted series as the doubled dividends were"). One row a key and
    day: key, symbol, ex_day, rate (what the list holds under the symbol that day), the_series_step (what the
    fully adjusted file takes out on the day, which the price door puts back), why.

    A day twice for one key, a row with no step, or a step that takes nothing out, is an error."""
    import csv
    from datetime import date

    out: dict[str, list[dict]] = {}
    with open(path, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            key, day = row["key"], date.fromisoformat(row["ex_day"])
            if any(one["day"] == day for one in out.get(key, [])):
                raise ValueError(f"{key} {day}: the day is in the table of another company's dividends twice")
            if not row["the_series_step"] or not float(row["the_series_step"]) > 1.0:
                raise ValueError(f"{key} {day}: a row of the table of another company's dividends needs the step the series carries, "
                                 f"above 1; it has {row['the_series_step']!r}")
            out.setdefault(key, []).append({"symbol": row["symbol"], "day": day, "rate": float(row["rate"]),
                                            "the_series_step": float(row["the_series_step"]), "why": row["why"]})
    return {key: sorted(rows, key=lambda one: one["day"]) for key, rows in out.items()}
