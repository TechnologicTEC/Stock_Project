"""
Total returns built from the closes as traded plus events (plan task 2.17,
added by the owner on 4 Dec 2026).

A fully adjusted close depends on the day it is asked for: every later
dividend rescales it and rounds it to a cent again. The closes as traded and
the events do not change from one pull to the next, so a return built from
them is the same whenever it is computed.

THE RULE, one traded day at a time after the entry day, up to the exit day.
A holder of one share at the entry close holds a STAKE that is multiplied on
the day of
  a split        by its factor (two for one: 2)
  a dividend     by 1 / (1 - D / P), the convention the adjusted series
                 follows: D is the cash a share AS IT TRADES ON THE EX-DAY,
                 and P is the close before on that same share basis (the
                 close before divided by a split of the same day)
  a spin-off     by 1 / factor, where factor is the engine's
                 (engine.spinoffs.factor): the parent's close over the
                 parent's close plus what was handed out
The return is the stake times the exit close over the entry close, less one.
An event on the entry day itself belongs to the holder before it.

WHOSE SPIN-OFF FACTOR (the owner, 7 Dec 2026, decision C). The engine's factor
where the new company's first close was pulled (13 events on 7 Dec; 35 rows
of the table of fixes and two spin-offs in no list since 10 Dec 2026). For a
spin-off left "as is" (23 on 7 Dec; HSIC, TT and TechnipFMC since 10 Dec),
the factor Alpaca's own series carries: one over the listed factor, or one
over the step the fully adjusted file carries. SAID BESIDE ANY CHECK THAT
USES THEM: for those it compares Alpaca with itself.

For the one-time 2016-2021 test these returns are a DATA CHECK beside the
fully adjusted series it is registered on (registry WS00-H2016,
returns_series_confirmed). Not a second test and not a second result.

Nothing here knows about the locks: it is arithmetic on what it is handed. A
script that calls it for a hold that starts before 1 September 2021 must go
through research.lab.locks first.
"""
from __future__ import annotations

from datetime import date


def total_return(raw, entry: date, exit_day: date, *, dividends=(), splits=(), spin_offs=()) -> float | None:
    """The total return in percent from the close of `entry` to the close of `exit_day`.

    raw         the closes as traded, a series indexed by day (the name's own traded days)
    dividends   [(ex-day, cash a share as it trades that day)]
    splits      [(first day on the new share basis, factor)]: what scales a share count
    spin_offs   [(day, the factor for the closes before it)]

    None where either day has no bar or a close is zero. An event dated inside the hold on a day with
    no bar is an error: it would otherwise be dropped without a word."""
    if entry not in raw.index or exit_day not in raw.index:
        return None
    days = [day for day in raw.index if entry <= day <= exit_day]
    closes = [float(raw[day]) for day in days]
    if not closes[0] or not closes[-1] or any(close != close for close in closes):
        return None
    held = set(days)
    for what, events in (("dividend", dividends), ("split", splits), ("spin-off", spin_offs)):
        stray = sorted(day for day, _ in events if entry < day <= exit_day and day not in held)
        if stray:
            raise ValueError(f"a {what} of {stray[0]} falls inside the hold on a day with no bar")
    split_on, dividend_on, spin_on = dict(splits), {}, dict(spin_offs)
    for day, cash in dividends:
        dividend_on[day] = dividend_on.get(day, 0.0) + float(cash)
    stake = 1.0
    for before, day in zip(days, days[1:]):
        factor = float(split_on.get(day, 1.0))
        stake *= factor
        if day in dividend_on:
            close_before = float(raw[before]) / factor
            if not close_before or dividend_on[day] >= close_before:
                return None
            stake /= 1.0 - dividend_on[day] / close_before
        if day in spin_on:
            stake /= float(spin_on[day])
    return (stake * closes[-1] / closes[0] - 1.0) * 100.0


def spin_off_factors(fixes: list[dict], *, engine: dict, no_list=()) -> dict:
    """{"factors": [(day, factor)], "from_alpacas_own_series": [days]} for one key, from its rows of the
    table of fixes (research.lab.split_lists.read_fixes) and the engine's factors for it ({day: factor},
    research.lab.prices.spin_off_factors).

    "spin-off factor", and a split that came with a spin-off: the engine's factor, which must be there.
    "as is" with a listed factor: one over the listed factor, Alpaca's own adjustment (a row with no
    listed factor is a split the price files lack, not a spin-off). "remove" puts nothing in. "no return
    across" is a cut, not a factor.

    no_list   the key's rows of the table of spin-offs that no list holds (research.lab.prices.read_no_list;
              the owner, 10 Dec 2026). "spin-off factor": the engine's factor, which must be there. "as is": one
              over the step the fully adjusted file carries on the day, Alpaca's own adjustment."""
    factors, own = [], []
    for fix in sorted(fixes, key=lambda fix: fix["day"]):
        kind, day = fix["price_series"], fix["day"]
        if "spin-off factor" in kind:
            if day not in engine:
                raise ValueError(f"the ruling of {day} asks for the engine's spin-off factor, and there is none for that day")
            factors.append((day, float(engine[day])))
        elif kind == "as is" and fix.get("list_factor") and fix.get("count_scaling") is None:
            factors.append((day, 1.0 / float(fix["list_factor"])))
            own.append(day)
    for row in no_list:
        day = row["day"]
        if row["price_series"] == "spin-off factor":
            if day not in engine:
                raise ValueError(f"the ruling of {day} asks for the engine's spin-off factor, and there is none for that day")
            factors.append((day, float(engine[day])))
        elif row["price_series"] == "as is":
            factors.append((day, 1.0 / float(row["the_series_step"])))
            own.append(day)
    return {"factors": sorted(factors), "from_alpacas_own_series": sorted(own)}


def dividends_by_symbol(rows: list[dict], *, counted_once=frozenset()) -> dict[str, list[tuple[date, float]]]:
    """{symbol: [(ex-day, cash a share)]}, oldest first, from the rows of Alpaca's saved list of cash
    dividends. Two dividends of one symbol with one ex-day are added up.

    counted_once   {(symbol, ex-day)} ruled ONE dividend that the list holds more than once (the owner, 8 Dec 2026:
                   "where Alpaca's list holds one dividend twice, take it out once";
                   research.lab.double_dividends.counted_once). Its rows must all hold one rate, and that
                   rate is counted once. Rows that hold different rates are not one dividend: an error."""
    found: dict[str, dict[date, float]] = {}
    rates: dict[tuple[str, date], set] = {}
    for row in rows:
        day = date.fromisoformat(str(row["ex_date"])[:10])
        mine = found.setdefault(row["symbol"], {})
        if (row["symbol"], day) in counted_once:
            rates.setdefault((row["symbol"], day), set()).add(float(row["rate"]))
            mine[day] = float(row["rate"])
        else:
            mine[day] = mine.get(day, 0.0) + float(row["rate"])
    for (symbol, day), held in rates.items():
        if len(held) != 1:
            raise ValueError(f"{symbol} {day}: ruled one dividend held more than once, and its rows hold {len(held)} rates")
    return {symbol: sorted(mine.items()) for symbol, mine in found.items()}
