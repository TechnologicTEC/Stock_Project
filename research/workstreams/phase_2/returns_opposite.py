"""
THE OPPOSITE: an event the lab takes out twice, or one it takes out that did not happen. Part A of the returns (26 Dec 2026). The rules are Section 4 of
returns_method.md, committed first. NOTHING IS CHANGED, no call is made and no return is computed.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.returns_opposite
"""
from __future__ import annotations

import json
import math
import re
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULT = HERE / "results" / "returns_opposite.json"
LEFT, TOLD, CASH, NEAR_DAYS = 0.01, 0.03, 0.05, 10


def did_not_happen(adjustment: float, against: float) -> bool | None:
    """Whether the close as traded moved with an adjustment. adjustment: what is taken out of the closes before (2 for a two-for-one split); against: the day's
    close as traded over the day before's and over the middle move. None under 3%, where the day's noise hides it."""
    size = -math.log(adjustment)
    if abs(size) < math.log(1 + TOLD):
        return None
    return abs(math.log(against)) < abs(math.log(against) - size)


def ruled_events() -> dict[tuple[str, date], dict]:
    """The events the lab's tables rule a price by, or name and leave as they are: the spin-offs and the splits."""
    from research.workstreams.phase_2.returns_same_company import read

    out = {}
    for table in ("split_list_fixes.csv", "spin_offs_in_no_list.csv"):
        for row in read(table):
            # what the event is, and not the note after it: the notes of the older tables hold words no new file may repeat (RULES.md, "Where the work happens")
            out[row["key"], date.fromisoformat(row["day"])] = {"table": table, "price_series": row["price_series"], "why": re.sub(r"\s*\([^)]*\bDec\b[^)]*\)", "", re.split(r";|\. The owner", row["why"])[0]), "file_step": row.get("the_series_step") or row.get("list_factor")}
    from research.lab import days_as_ruled, prices

    for key, rows in days_as_ruled.read_table(prices.default_days_ruled()).items():                # part B, 26 Dec 2026
        for row in rows:
            out[key, row["day"]] = {"table": "days_as_ruled.csv", "price_series": row["kind"], "why": re.split(r"; |\. ", row["why"])[0], "file_step": row["the_series_step"], "new_shares": row["new_shares"], "cash": row["cash"]}
    return out


def what_of(row: dict, ruled: dict | None, factor: float | None, typed: list | None, filed: float | None) -> tuple[str, float | None]:
    """(what a day with something left is, what is left beyond its ruling: 1 where the event is taken out once). A holder's day is held to what one old share became."""
    if ruled is None:
        return ("a spin-off on Alpaca's typed list" if typed and "spin_offs" in typed else "a cash dividend in the company's own filings" if filed else "NOTHING EXPLAINS IT"), None
    beyond = None
    if ruled["price_series"] == "holder":
        beyond = round(row["carried"] * row["raw"] / (ruled["new_shares"] * row["raw"] + ruled["cash"]), 6)
    elif factor and "factor" in ruled["price_series"]:
        beyond = round(row["left"] * factor, 6)
    if beyond is None:
        return "ruled, at the vendor's own amount or by a split", None
    return ("TWICE OR ANOTHER AMOUNT" if abs(beyond - 1) > LEFT else "ruled, once"), beyond


def factors() -> dict:
    """{(key, day): the engine's factor for a spin-off}, as the lab applies it."""
    from research.lab import prices

    return {(key, day): factor for key, days in prices.spin_off_factors(prices.default_spin_off_factors()).items() for day, factor in days.items()}


PER_SHARE = ("CommonStockDividendsPerShareDeclared", "CommonStockDividendsPerShareCashPaid")
RATE_WITHIN, RATE_CENTS, NEAR = 0.03, 0.015, 200


def implied(left: float, close_before: float) -> float:
    """The cash a share that would leave what is left on a day."""
    return close_before * (1 - 1 / left)


def filed_as(rate: float, day: date, filed: list[tuple[date, float]]) -> float | None:
    """A dividend a share in the company's own filings that is the rate, for a period that ends within 200 days of the day."""
    return next((value for end, value in filed if abs((end - day).days) <= NEAR and abs(value - rate) <= max(RATE_CENTS, RATE_WITHIN * value)), None)


def filed_rates(ciks: tuple[str, ...]) -> list[tuple[date, float]]:
    """The dividends a share a company files for periods of 100 days or less, and of a year."""
    from research.lab import paths
    from research.lab0 import edgar_raw

    out = set()
    for cik in ciks:
        path = next((path for path in (paths.raw(folder, "companyfacts") / f"CIK{cik}.json.gz" for folder in ("edgar", "edgar_phase1")) if path.is_file()), None)
        facts = (edgar_raw.read_json(path).get("facts") or {}).get("us-gaap", {}) if path else {}
        for tag in PER_SHARE:
            for rows in facts.get(tag, {}).get("units", {}).values():
                out |= {(date.fromisoformat(row["end"]), float(row["val"])) for row in rows if row.get("start") and row.get("val")
                        and (date.fromisoformat(row["end"]) - date.fromisoformat(row["start"])).days <= 370}
    return sorted(out)


def typed_rows() -> dict[tuple[str, date], list[str]]:
    """{(symbol, day): what Alpaca's typed lists say of it}, under every name the symbol had."""
    from research.lab import paths

    lists = json.loads((paths.raw("alpaca", "corporate_actions") / "typed_2016-01-01_to_2026-11-30.json").read_text(encoding="utf-8"))["corporate_actions"]
    renamed = {row["old_symbol"]: row["new_symbol"] for row in lists["name_changes"]}
    out: dict = {}
    for kind, rows in lists.items():
        for row in rows:
            symbol, day = row.get("source_symbol") or row.get("symbol"), row.get("ex_date")
            if symbol and day:
                for name in {symbol, renamed.get(symbol, symbol)}:
                    out.setdefault((name, date.fromisoformat(day)), []).append(kind)
    return out


def main() -> None:
    from research.lab import engine_pin, paths, results
    from research.lab0 import guard
    from research.workstreams.phase_2 import returns_carried
    from research.workstreams.phase_2.market_caps_deals import table_rows

    guard.use_scratch(paths.scratch_db())
    frame = returns_carried.frame()
    ruled, engine = ruled_events(), factors()
    at = {}
    for key, part in frame.groupby("key"):
        at[key] = {day: place for place, day in enumerate(sorted(part["day"]))}

    def facts(row) -> dict:
        return {"key": row["key"], "day": row["day"], "closes_as_traded": [row["raw_before"], row["raw"]], "split": row["split"], "dividend": row["dividend"], "carried": round(row["carried"], 6),
                "left": round(row["left"], 6), "against_the_middle": round(row["against"], 4)}

    typed = typed_rows()
    numbers: dict[str, set] = {}
    for index in ("sp500", "sp400"):
        for row in table_rows(index):
            if row["cik"]:
                numbers.setdefault(row["ticker"], set()).add(row["cik"])
    over = frame[(frame["left"] - 1).abs() > LEFT]
    asked = sorted(set(over["key"]))
    with ProcessPoolExecutor(4) as pool:
        filed = dict(zip(asked, pool.map(filed_rates, [tuple(sorted(numbers.get(key, ()))) for key in asked], chunksize=5)))
    listed = []
    for row in over.to_dict("records"):
        one = {**facts(row), "ruled": ruled.get((row["key"], row["day"]))}
        factor = engine.get((row["key"], row["day"]))
        one["engines_factor"] = factor
        one["did_not_happen"] = did_not_happen(row["left"], row["against"])
        one["cash_it_would_be"] = round(implied(row["left"], row["raw_before"]), 4)
        one["filed_as_a_dividend"] = filed_as(one["cash_it_would_be"], row["day"], filed[row["key"]]) if row["left"] > 1 else None
        one["typed"] = next((typed[row["key"], day] for day in (row["day"],) if (row["key"], day) in typed), None)
        one["what"], one["beyond_the_ruling"] = what_of(row, one["ruled"], factor, one["typed"], one["filed_as_a_dividend"])
        listed.append(one)
    # one event on two days, and a large cash dividend beside a ruled event
    beside = []
    by_key: dict = {}
    for one in listed:
        by_key.setdefault(one["key"], []).append(one)
    cash = frame[(frame["dividend"] / frame["raw_before"] >= CASH)].to_dict("records")
    for key, day in ruled:
        place = at.get(key, {})
        if day not in place:
            continue
        for other in by_key.get(key, []):
            if other["day"] != day and abs(place[other["day"]] - place[day]) <= NEAR_DAYS:
                beside.append({"key": key, "event": day, "kind": "another day holds something too", **{word: other[word] for word in ("day", "left", "against_the_middle", "dividend")}})
        for row in cash:
            if row["key"] == key and abs(place[row["day"]] - place[day]) <= NEAR_DAYS:
                beside.append({"key": key, "event": day, "kind": "a cash dividend of 5% or more", "day": row["day"], "dividend": row["dividend"], "of_the_close": round(row["dividend"] / row["raw_before"], 4),
                               "carried": round(row["carried"], 6), "against_the_middle": round(row["against"], 4)})
    # every single adjustment of 3% or more, splits and cash dividends too, that the close as traded does not show
    unseen, read = [], Counter()
    for row in frame[((frame["carried"] - 1).abs() > TOLD) | (frame["split"] != 1)].to_dict("records"):
        middle = row["step"] / row["against"]
        parts = {"split": row["split"], "dividend": row["carried"] / row["split"] / row["left"], "event": row["left"]}
        for kind, adjustment in parts.items():
            others = row["carried"] / adjustment
            said = did_not_happen(adjustment, row["raw"] / row["raw_before"] / middle * others)
            if said is None:
                continue
            read[kind] += 1
            if said:
                unseen.append({**facts(row), "kind": kind, "adjustment": round(adjustment, 6), "the_close_moved_against_the_middle": round(row["raw"] / row["raw_before"] / middle * others, 4)})
    # not asked for by the method, and measured since it shows on the same days: an adjusted close takes a dividend out by dividing by the close less the dividend, so the
    # day's own move is counted on that smaller base. A holder's own figure is the close plus the dividend, over the close before.
    large = []
    for row in frame[(frame["carried"] > 1 + CASH) & (frame["split"] == 1)].to_dict("records"):
        if (row["key"], row["day"]) in ruled or (row["key"], row["day"]) in typed:
            continue
        cash = implied(row["carried"], row["raw_before"])
        off = row["carried"] * row["raw"] / row["raw_before"] - (row["raw"] + cash) / row["raw_before"]
        if abs(off) > LEFT:
            large.append({**facts(row), "cash": round(cash, 4), "the_series_is_over_a_holders_figure_by": round(off, 4)})
    out = {"what_it_is": __doc__, "run": engine_pin.stamp(), "a_large_dividend_on_a_smaller_base": large, "key_days_read": len(frame), "keys": int(frame["key"].nunique()), "left_over_1_percent": len(listed),
           "by_what": dict(Counter(one["what"] for one in listed)), "listed": listed, "near_a_ruled_event": beside, "adjustments_of_3_percent_or_more_read": dict(read), "not_seen_in_the_close": unseen}
    print(len(frame), "key days;", len(listed), "left over 1%", out["by_what"], "| read", dict(read), "| not seen", len(unseen), "| beside", len(beside))
    print(results.write_new(RESULT, out, default=str).name)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
