"""
Are the dividends in the companies' own SEC filings in the fully adjusted
price series? (Plan task 2.9; registry WS00-H2016, added_4_dec_2026 (b):
"dividends first". The 2016-2021 test is registered on total return.)

Three pure steps:

  filed_quarters  the dividends a share a company's filings declare, quarter
                  by quarter, from its XBRL facts (the us-gaap tag
                  CommonStockDividendsPerShareDeclared), as first reported
  implied         the dividends the adjusted series implies. A cash dividend
                  shows as a step in the series' dividend factor (the fully
                  adjusted close over the split-adjusted close of the same
                  day) on the first day the shares trade without it; the
                  amount is the size of the step times the raw close of the
                  day before
  matched         each filed dividend against the implied ones

The series is read as adjustment FACTORS, one day at a time, and one raw close
for each step. No price change is read and no return is computed.

What cent rounding does to it. Closes are saved to the cent. A factor made
from two rounded closes is out by up to about a cent in a share's price, so an
implied amount is good to a cent or two whatever the share costs. That sets
the three figures below: a step under 2.5 cents is not told from rounding; a
filed dividend under 5 cents is set aside as too small to judge; a match is
within 2 cents, or 5% of the dividend if that is more.
"""
from __future__ import annotations

from datetime import date, timedelta
from statistics import median

QUARTER_DAYS = (80, 100)          # a period this long is a quarter
YEAR_DAYS = (350, 380)            # and this long a year
MIN_STEP = 0.025                  # dollars a share: a smaller step is not told from cent rounding
SIDE = 5                          # trading days each side of a step that its size is read from
TOO_SMALL = 0.05                  # dollars a share: a filed dividend under this is set aside
WITHIN = 0.02                     # dollars a share ...
WITHIN_SHARE = 0.05               # ... or this share of the filed dividend, whichever is more
DAYS_AFTER = 100                  # an ex-date may fall this long after the quarter the dividend was declared in
NOTHING = 0.0005                  # a filed amount under this is no dividend


def _day(value) -> date:
    return value if isinstance(value, date) else date.fromisoformat(str(value))


def filed_quarters(facts: list[dict]) -> list[dict]:
    """The dividends a share declared, quarter by quarter, from one company's
    XBRL facts for the tag: [{"start", "end", "val", "filed", ...}].

    A period of 80 to 100 days is a quarter. Where the same period was filed
    more than once the FIRST filed value is kept: a later report may restate
    it for a split, and the first is what a holder was paid. Where a year (350
    to 380 days) has exactly three quarters filed inside it, the fourth is the
    year less the three: an annual report seldom gives it on its own."""
    first: dict[tuple[date, date], tuple[str, float]] = {}
    for fact in facts:
        if fact.get("start") is None or fact.get("end") is None or fact.get("val") is None:
            continue
        period = (_day(fact["start"]), _day(fact["end"]))
        filed = str(fact.get("filed") or "")
        if period not in first or filed < first[period][0]:
            first[period] = (filed, float(fact["val"]))

    def length(period) -> int:
        return (period[1] - period[0]).days + 1

    quarters = {p: v[1] for p, v in first.items() if QUARTER_DAYS[0] <= length(p) <= QUARTER_DAYS[1]}
    out = [{"start": p[0], "end": p[1], "amount": amount, "how": "filed"} for p, amount in quarters.items()]
    for year, (_, total) in ((p, v) for p, v in first.items() if YEAR_DAYS[0] <= length(p) <= YEAR_DAYS[1]):
        inside = sorted(p for p in quarters if year[0] <= p[0] and p[1] <= year[1])
        if len(inside) != 3:
            continue
        # The one stretch of the year the three quarters leave uncovered.
        edges = [year[0]] + [day for p in inside for day in (p[0], p[1])] + [year[1]]
        holes = [(edges[i] if i == 0 else edges[i] + timedelta(days=1),
                  edges[i + 1] if i + 1 == len(edges) - 1 else edges[i + 1] - timedelta(days=1))
                 for i in range(0, len(edges), 2)]
        holes = [hole for hole in holes if QUARTER_DAYS[0] <= length(hole) <= QUARTER_DAYS[1]]
        rest = total - sum(quarters[p] for p in inside)
        if len(holes) != 1 or rest < -0.005 or holes[0] in quarters:
            continue
        out.append({"start": holes[0][0], "end": holes[0][1], "amount": max(round(rest, 6), 0.0),
                    "how": "the year less its three filed quarters"})
    return sorted(out, key=lambda quarter: (quarter["end"], quarter["start"]))


def implied(days: list[date], raw: list[float], split: list[float], adjusted: list[float]) -> list[dict]:
    """The dividends a fully adjusted series implies: [{"ex_date", "amount"}],
    the amount per share as the share then traded.

    days, raw, split, adjusted   one name's days and its three closes on each
                                 (as traded; split-adjusted; fully adjusted)

    The dividend factor of a day is its fully adjusted close over its
    split-adjusted close, so a split moves nothing here. A dividend of D on a
    share that closed at P the day before scales every earlier factor by
    (1 - D / P). The size of each step is read from the middle factor of up to
    SIDE days each side of it, which takes most of the cent rounding out."""
    factor = [a / s if s else None for a, s in zip(adjusted, split)]
    steps = [i for i in range(1, len(days))
             if factor[i] and factor[i - 1] and (1 - factor[i - 1] / factor[i]) * raw[i - 1] > MIN_STEP]
    out = []
    for n, i in enumerate(steps):
        lo = max(steps[n - 1] if n else 0, i - SIDE)
        hi = min(steps[n + 1] if n + 1 < len(steps) else len(days), i + SIDE)
        before = [f for f in factor[lo:i] if f]
        after = [f for f in factor[i:hi] if f]
        if not before or not after:
            continue
        amount = (1 - median(before) / median(after)) * raw[i - 1]
        if amount > MIN_STEP:
            # split_factor: the raw close over the split-adjusted close of the day before. After a later
            # 4-for-1 split it is 4, and a cent of rounding in the adjusted closes is 4 cents in `amount`.
            out.append({"ex_date": days[i], "amount": amount,
                        "split_factor": raw[i - 1] / split[i - 1] if split[i - 1] else None})
    return out


def filed_years(facts: list[dict]) -> list[dict]:
    """The dividends a share a company's filings give for whole years (periods
    of 350 to 380 days), the first filed value of each kept. For a company
    whose filings give the year and not its quarters. An extension of the
    dividend check (4 Dec 2026)."""
    first: dict[tuple[date, date], tuple[str, float]] = {}
    for fact in facts:
        if fact.get("start") is None or fact.get("end") is None or fact.get("val") is None:
            continue
        period = (_day(fact["start"]), _day(fact["end"]))
        if not YEAR_DAYS[0] <= (period[1] - period[0]).days + 1 <= YEAR_DAYS[1]:
            continue
        filed = str(fact.get("filed") or "")
        if period not in first or filed < first[period][0]:
            first[period] = (filed, float(fact["val"]))
    return sorted(({"start": p[0], "end": p[1], "amount": v[1], "how": "a year, as filed"} for p, v in first.items()),
                  key=lambda year: (year["end"], year["start"]))


def matched(filed: list[dict], implied_dividends: list[dict], *, days_before: int = 0,
            days_after: int = DAYS_AFTER) -> dict:
    """Each filed quarter's dividend against the implied ones.

    days_before, days_after   how far outside the filed period an ex-date may
                              fall. The defaults are for dividends DECLARED in
                              the period (the ex-date follows). For dividends
                              PAID in the period the ex-date comes weeks
                              before the payment: days_before=75, days_after=0.

    matched             the filed dividend, with the step that answers it: an
                        ex-date from the quarter's first day to DAYS_AFTER days
                        after its last, an amount within WITHIN (or
                        WITHIN_SHARE of the dividend), each step used once.
                        Where no one step answers it, two (then three, ...)
                        steps in that window together may: a filed quarter is
                        the total declared in it
    missing             a filed dividend with no such step
    too_small_to_judge  a filed dividend under TOO_SMALL: cent rounding hides it
    not_in_the_filings  steps that answer no filed dividend (a special
                        dividend, or a company that files under another tag)

    A PERIOD CANNOT BORROW ANOTHER PERIOD'S STEP (the owner, 4 Dec 2026). Two things
    hold that, and the second is the caller's:
      1. Every period is first given the one step that answers it by itself.
         Only then may a period that has none add steps together, and only
         steps that no period took by itself. Before this, a quarter short of
         its total reached 100 days on and took the NEXT quarter's own step
         (Cracker Barrel's 4.40 of July 2016: 3.24 in July and October's 1.15).
      2. Give this function a company's WHOLE filed history, not one year of
         it, and read a year out with of_year. Each step answers one period, so
         a period that takes a later period's step leaves a later period
         short, and that one is reported. The count cannot lose a missing
         dividend. It can report it on a LATER period than the one truly
         short: with the same dividend every quarter, each quarter takes the
         next one's step until the amount changes or the history ends."""
    def in_window(quarter: dict, step: dict) -> bool:
        return (quarter["start"] - timedelta(days=days_before) <= step["ex_date"]
                <= quarter["end"] + timedelta(days=days_after))

    def in_date_order(periods: list[dict]) -> list[dict]:
        return sorted(periods, key=lambda q: (q["end"], q["start"]))

    used: set[int] = set()
    out = {"matched": [], "missing": [], "too_small_to_judge": [], "not_in_the_filings": []}
    no_one_step = []
    for quarter in in_date_order(filed):
        amount = quarter["amount"]
        if amount < NOTHING:
            continue
        if amount < TOO_SMALL:
            out["too_small_to_judge"].append(quarter)
            continue
        allowed = max(WITHIN, WITHIN_SHARE * amount)
        # The EARLIEST step of its size, not the nearest in amount: quarters are taken in date order, and
        # with the same dividend every quarter the nearest in amount can be the next quarter's step.
        candidates = [(d["ex_date"], n) for n, d in enumerate(implied_dividends)
                      if n not in used and in_window(quarter, d) and abs(d["amount"] - amount) <= allowed]
        if candidates:
            _, n = min(candidates)
            used.add(n)
            out["matched"].append({**quarter, "ex_date": implied_dividends[n]["ex_date"],
                                   "implied": implied_dividends[n]["amount"], "steps": 1})
        else:
            no_one_step.append(quarter)
    # No one step answers these. A filed quarter is the total declared in it, so two or more dividends
    # declared in one quarter (a regular and a special, say) show as that many steps: try the first two
    # steps in the window together, then the first three, and so on. Only steps that no period took by
    # itself above: every period has had its turn by now.
    for quarter in no_one_step:
        amount = quarter["amount"]
        window = sorted((d["ex_date"], n) for n, d in enumerate(implied_dividends)
                        if n not in used and in_window(quarter, d))
        for size in range(2, len(window) + 1):
            together = [n for _, n in window[:size]]
            total = sum(implied_dividends[n]["amount"] for n in together)
            if abs(total - amount) <= max(WITHIN * size, WITHIN_SHARE * amount):
                used.update(together)
                out["matched"].append({**quarter, "ex_date": window[0][0], "implied": total, "steps": size})
                break
        else:
            out["missing"].append(quarter)
    out["matched"] = in_date_order(out["matched"])
    out["not_in_the_filings"] = [d for n, d in enumerate(implied_dividends) if n not in used]
    return out


def of_year(result: dict, year: int) -> dict:
    """The periods that END in one year, out of a match made over a company's
    whole filed history (see `matched`): {"matched", "missing",
    "too_small_to_judge"}. The steps that answer no period are not a year's and
    are left out."""
    return {kind: [period for period in result[kind] if period["end"].year == year]
            for kind in ("matched", "missing", "too_small_to_judge")}
