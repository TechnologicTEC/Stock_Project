"""
WHAT THE FIRST SEARCH TURNED UP, LOOKED FOR EVERYWHERE (25 Dec 2026). Written and committed before it is run. market_caps_returns.py found, among the
price steps of 1.4 times or more:
  DWDP, 3 June 2019   the step is DuPont's one-for-three reverse split and the hand-out of Corteva. Both are ruled and put right under the key DD
                      (split_list_fixes.csv) and not under DWDP, the same company's other key
  YUM, 1 Nov 2016     down 30% with nothing in any list
  ENOV, 5 Apr 2022    the reverse split is in the list; the hand-out "the same days", which split_list_rulings.csv names, is not
Phase 1 looked for steps the adjusted series carries and no list explains. A hand-out that the series does NOT carry was never searched for. NOTHING IS
CHANGED, nothing is ruled, no call is made, no feature is read. Returns are read as in market_caps_returns.py; none is entered after May 2024.

6. TWO KEYS, ONE COMPANY'S BARS. Every pair of keys whose own bars share 20 days or more at the same close as traded (to the cent) on 95% of the days
   they share. Every such day on which the two fully adjusted series move by more than 0.5% differently is listed: one of the two is wrong there. DWDP and
   DD must be found, or the way does not work.
7. A HAND-OUT OR A SPLIT THE SERIES DOES NOT CARRY. A completed distribution is reported on form 8-K under item 2.01. For each such report of a member's own
   company number: the adjusted closes on the report's day and the two traded days after it. A day is listed where the name moved by 10% or more
   against the middle move (median) of every key that day, either way. Where the company also filed results (item 2.02) from a day before to a day
   after, the move has another likely cause: counted apart, not listed. YUM and ENOV must be found, or the way does not work.
   WHAT IT CANNOT SEE: a hand-out worth less than 10%; a report under another item; a page of the filing list that is not on disk (counted).
   A LISTED DAY IS A CANDIDATE, NOT A FINDING: what it was is read in the filing, which is a pull. The filing is named for each.
8. THE HOLDS. For DWDP the right return is the one the lab hands over for DD on the same days: the same bars, with the rulings already made. For YUM and
   ENOV the right one needs the new company's first close, which is not on disk: the holds are counted and the lab's return is given alone.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.market_caps_returns_more
"""
from __future__ import annotations

import json
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from datetime import date, timedelta
from pathlib import Path
from statistics import median

from research.workstreams.phase_2.market_caps_returns import LAST_ENTRY, PURPOSE, WORKERS, _offline, price_facts

HERE = Path(__file__).resolve().parent
RESULT = HERE / "results" / "market_caps_returns_more.json"
INDEXES = ("sp500", "sp400")
SAME_CLOSE, SHARED_DAYS, SHARED_SHARE, STEP_APART = 0.005, 20, 0.95, 0.005
MOVE = 0.10
FOUND_FIRST = {"DWDP": date(2019, 6, 3), "YUM": date(2016, 11, 1), "ENOV": date(2022, 4, 5)}


def steps_of(stretches: list[dict]) -> dict:
    """{day: (the traded day before, the adjusted close over that day's)} inside each stretch, and across a join a return crosses."""
    out = {}
    for at, stretch in enumerate(stretches):
        closes = stretch["closes"]
        days, values = list(closes.index), [float(one) for one in closes]
        out.update({day: (before, new / old) for before, day, old, new in zip(days, days[1:], values, values[1:]) if old})
        if stretch["ends"] == "joins the next" and stretch["link"]:
            out[stretches[at + 1]["closes"].index[0]] = (days[-1], float(stretch["link"]))
    return out


def same_bars(one: dict, two: dict) -> list[date]:
    """The days two keys share, where they are one company's bars: at least 20, at the same close as traded on 95% of them. Else []."""
    days = sorted(one.keys() & two.keys())
    alike = [day for day in days if abs(one[day] - two[day]) < SAME_CLOSE]
    return alike if len(days) >= SHARED_DAYS and len(alike) >= SHARED_SHARE * len(days) else []


def apart(one: dict, two: dict, days: list[date]) -> list[dict]:
    """The shared days, each with the same shared day before it in both, on which the two adjusted series move differently."""
    kept = set(days)
    return [{"day": day, "one": one[day][1], "two": two[day][1]} for day in days
            if day in one and day in two and one[day][0] == two[day][0] and one[day][0] in kept and abs(one[day][1] / two[day][1] - 1) > STEP_APART]


def big_against(step: float, middle: float) -> bool:
    """Whether a step is 10% or more from the middle one of the day, either way."""
    against = step / middle
    return against <= 1 - MOVE or against >= 1 / (1 - MOVE)


def main() -> None:
    from research.lab import engine_pin, paths, results, returns, run_settings
    from research.lab0 import edgar_raw, guard
    from research.workstreams.phase_2 import market_caps_deals as deals

    guard.use_scratch(paths.scratch_db())
    settings = {index: run_settings.for_index(index) for index in INDEXES}
    ciks_of: dict[str, dict] = {}
    for index in INDEXES:
        for row in deals.table_rows(index):
            if row["cik"]:
                ciks_of.setdefault(row["ticker"], {}).setdefault(row["cik"], []).append(row["date"])
    keys = sorted(ciks_of)
    with ProcessPoolExecutor(WORKERS, initializer=_offline) as pool:
        price_of = {key: got for key, got in zip(keys, pool.map(price_facts, keys, chunksize=10)) if got["none"] is None}
    steps = {key: steps_of(got["stretches"]) for key, got in price_of.items()}
    out: dict = {"what_it_is": __doc__, "run": engine_pin.stamp()}

    # 6 two keys, one company's bars: candidates are keys that share ten closes on ten fixed days or a company number
    marks: dict = {}
    for key, got in price_of.items():
        for day, close in got["raw"].items():
            if day.day <= 7 and day.weekday() == 2:                              # the first Wednesday of each month: enough to meet once
                marks.setdefault((day, round(close, 2)), []).append(key)
    met = Counter(pair for names in marks.values() if len(names) > 1 for pair in ((a, b) for i, a in enumerate(names) for b in names[i + 1:]))
    by_number: dict = {}
    for key, numbers in ciks_of.items():
        for cik in numbers:
            by_number.setdefault(cik, set()).add(key)
    pairs = {pair for pair, times in met.items() if times >= 2} | {(a, b) for names in by_number.values() for a in names for b in names if a < b}
    twins = []
    for a, b in sorted({tuple(sorted(pair)) for pair in pairs}):
        if a in price_of and b in price_of:
            days = same_bars(price_of[a]["raw"], price_of[b]["raw"])
            if days:
                twins.append({"keys": [a, b], "days": len(days), "first": days[0], "last": days[-1], "steps_apart": apart(steps[a], steps[b], days)})
    out["6_two_keys_one_companys_bars"] = {"pairs": len(twins), "with_a_step_apart": [one for one in twins if one["steps_apart"]], "the_others": [one["keys"] for one in twins if not one["steps_apart"]],
                                           "DWDP_and_DD_are_found": any(set(one["keys"]) == {"DD", "DWDP"} and one["steps_apart"] for one in twins)}
    print("6", len(twins), [(one["keys"], [(str(x["day"]), round(x["one"], 3), round(x["two"], 3)) for x in one["steps_apart"]][:6]) for one in out["6_two_keys_one_companys_bars"]["with_a_step_apart"]], flush=True)

    # 7 a hand-out or a split the series does not carry
    on_day: dict = {}
    for of_key in steps.values():
        for day, (_, step) in of_key.items():
            on_day.setdefault(day, []).append(step)
    middle = {day: median(values) for day, values in on_day.items()}
    listing: dict = {}

    def filings(cik: str) -> list[dict]:
        if cik not in listing:
            got: dict = {}
            pages = [edgar_raw.read_json(path)["filings"]["recent"] for path in (paths.raw(folder, "submissions") / f"CIK{cik}.submissions.json.gz" for folder in ("edgar", "edgar_phase1")) if path.is_file()]
            pages += [json.loads(path.read_text(encoding="utf-8")) for path in sorted(paths.raw("edgar_phase1", "submissions_older").glob(f"CIK{cik}-*.json"))]
            for page in pages:
                deals.FilingLists._add(got, page)
            listing[cik] = sorted(got.values(), key=lambda one: one["filed"])
        return listing[cik]

    lists = deals.FilingLists()
    candidates, with_results, read, holes = [], 0, 0, set()
    for key in sorted(price_of):
        days = sorted(steps[key])
        for cik, member_days in ciks_of[key].items():
            first, last = min(member_days) - timedelta(days=366), max(member_days) + timedelta(days=366)
            if deals.not_on_disk(lists.of(cik)["pages_not_on_disk"], max(first, date(2016, 1, 1)), min(last, LAST_ENTRY)):
                holes.add(key)
            told = [one["filed"] for one in filings(cik) if (one["form"] or "").startswith("8-K") and "2.02" in (one["items"] or "")]
            for deal in lists.of(cik)["deals"]:
                if deal["report_day"] is None or not max(first, date(2016, 1, 4)) <= deal["report_day"] <= min(last, LAST_ENTRY):
                    continue
                read += 1
                for day in [day for day in days if deal["report_day"] <= day <= deal["report_day"] + timedelta(days=7)][:3]:
                    if day > LAST_ENTRY or not big_against(steps[key][day][1], middle[day]):
                        continue
                    if any(abs((day - other).days) <= 1 for other in told):
                        with_results += 1
                        continue
                    if any(one["key"] == key and one["day"] == day for one in candidates):
                        continue
                    raw = price_of[key]["raw"]
                    candidates.append({"key": key, "day": day, "adjusted_step": round(steps[key][day][1], 4), "against_the_middle": round(steps[key][day][1] / middle[day], 4),
                                       "closes_as_traded": [raw.get(steps[key][day][0]), raw.get(day)], "splits_listed_that_day": [factor for when, factor in price_of[key]["splits"] if when == day],
                                       "cik": cik, "accession": deal["accession"], "filed": deal["filed"], "report_day": deal["report_day"], "items": deal["items"],
                                       "member_from_to": [min(member_days), max(member_days)]})
    out["7_a_handout_the_series_does_not_carry"] = {"reports_of_a_completed_deal_read": read, "moves_beside_results_not_listed": with_results, "keys_with_part_of_the_filing_list_not_on_disk": len(holes),
                                                    "candidates": candidates, "the_two_known_are_found": {key: any(one["key"] == key and one["day"] == FOUND_FIRST[key] for one in candidates) for key in ("YUM", "ENOV")}}
    print("7", read, with_results, len(holes), len(candidates), out["7_a_handout_the_series_does_not_carry"]["the_two_known_are_found"], flush=True)
    for one in candidates:
        print("  ", one["key"], one["day"], one["adjusted_step"], one["against_the_middle"], one["closes_as_traded"], one["items"], one["accession"], flush=True)

    # 8 the holds
    out["8_holds"] = {}
    for key, event in FOUND_FIRST.items():
        rows = []
        for index in INDEXES:
            own = settings[index]
            place = {day: at for at, day in enumerate(own.days)}
            for month in own.months:
                if key not in own.members[month.label] or month.entry not in place or month.entry > LAST_ENTRY:
                    continue
                for hold in returns.HORIZONS:
                    if place[month.entry] + hold >= len(own.days):
                        continue
                    end = own.days[place[month.entry] + hold]
                    if not month.entry < event <= end:
                        continue
                    lab = returns.forward_return(own.load_name(key), month.entry, hold, own.days, universe=index, purpose=PURPOSE)["return_pct"]
                    right = returns.forward_return(own.load_name("DD"), month.entry, hold, own.days, universe=index, purpose=PURPOSE)["return_pct"] if key == "DWDP" else None
                    rows.append({"index": index, "month": month.label, "entry": month.entry, "exit": end, "hold": hold, "lab_pct": lab, "right_pct": right})
        out["8_holds"][key] = {"day": event, "member_holds_over_it": dict(Counter(str(one["hold"]) for one in rows)), "holds": rows}
        print("8", key, out["8_holds"][key]["member_holds_over_it"], [(str(one["entry"]), one["hold"], round(one["lab_pct"], 1), None if one["right_pct"] is None else round(one["right_pct"], 1)) for one in rows if one["lab_pct"] is not None][:12], flush=True)
    guard.assert_scratch(paths.scratch_db())
    print(results.write_new(RESULT, out, default=str).name)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
