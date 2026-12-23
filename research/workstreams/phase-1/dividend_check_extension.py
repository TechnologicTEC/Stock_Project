"""The dividend check, extended (the owner, 4 Dec 2026). AN EXTENSION, NOT A RULE
CHANGE: the registered check (dividend_check_2016.py), its sample, its rule and
its result stand as they are. This script adds two things beside it.

PART A. THE OTHER DIVIDEND FACTS, for the name-years the registered check
could not judge. The registered check reads one XBRL fact,
CommonStockDividendsPerShareDeclared, by quarter. 53 of its 120 name-years have
no such quarterly fact, and 22 of those pay dividends. For each of the 53,
in this order, the first that the company's filings give for the year:
  1. the same fact for a whole year (350 to 380 days), ending in the year;
  2. CommonStockDividendsPerShareCashPaid by quarter, ending in the year;
  3. CommonStockDividendsPerShareCashPaid for a whole year, ending in the year.
A PAID dividend went ex before it was paid, so for 2 and 3 the ex-date may
fall from 75 days before the period to its last day (for a declared one it is
from the period's first day to 100 days after). A period is judged only if
that whole window is on or after the first bar, 4 January 2016. Amounts are
judged by the registered check's own figures (research.lab.dividends: within 2
cents or 5%; under 5 cents set aside; several dividends in one period matched
by their steps together).

PART B. EVERY NAME, NOT A SAMPLE (the lead's addition, to count how far a
missing dividend goes). The same two steps, the registered rule and then Part
A, for every January member of each index in 2016 to 2020. It is a count for
the owner to decide on. It is not the registered check and does not replace it.
A missing dividend here is NOT yet a finding: each one is listed with the
steps in its window and how far a later split magnifies cent rounding, to be
looked at before it is called missing.

THE FIRST RUN (4 Dec 2026; kept as results/dividend_check_extension_run1.json):
the sample 261 of 265 found; every name 10,216 of 10,389 found, 173 flagged,
and 373 of the found matched only by steps added together. That matching
could HIDE a missing dividend: a period short of its total took the next
period's own step (Cracker Barrel's 2016 and 2018 fourth quarters).

THE MATCHING FIXED FOR THE SECOND RUN (the owner, 4 Dec 2026: "fix the check's
matching so a period can't borrow another period's step", test first; written
and committed on 5 Dec 2026 BEFORE this run). The routes, their order, the
windows and the figures above do not change. Two things do, both in
research.lab.dividends and the same as in the registered check's third run:
  - a period may add steps together only from steps that no filed period
    answers for by itself;
  - the match is made ONCE over the company's whole filed history on the
    whole stretch of its own bars, one match for each route (every period of
    that kind its filings give from the first one whose window the bars
    cover, to the last bar), and a year's periods are read out of it. Each
    step answers one period. A period that takes a later period's step
    leaves a later period short, and that one is reported.
Which name-years are judged, and by which route, is decided exactly as before.

WHAT THE SECOND RUN MUST SHOW, written before it is made. THE KNOWN CASES
MUST BE FLAGGED: Cracker Barrel (CBRL, S&P 400) in each of 2016, 2017, 2018
and 2019, and Ford (F, S&P 500) in 2016. If any of the five is not flagged the
fix has not worked: the script says so and exits with an error, and the work
stops for the owner.

PART C. HOW MUCH THE COUNT CAN SEE (the lead's addition, 5 Dec 2026; written
before the run). The flag count is only worth what the matching can catch, and
a lone regular dividend among equal ones is the hard case: its quarter can
take the next quarter's step, and the flag moves along until the amount
changes. So a fault is planted and looked for. For every judged name-year
that has a period answered by one step: the step that answers the FIRST such
period of the year is taken out of the list of steps (in memory; no file is
touched) and the name is matched again. Counted: is a period newly flagged
that ends in the same year; in another year of 2016 to 2020; only after 2020;
or nowhere (the fault is not seen). This is a measure of the check, on made-up
faults. It says nothing about how many real dividends are missing.

NOTHING IS CORRECTED. No series is changed. FACTORS ONLY: the series is read
as adjustment factors, one day at a time, and one raw close for each step. No
price change is read and no return.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/dividend_check_extension.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import dividend_check_2016 as base  # noqa: E402  (starts on the scratch database; holds the registered rule)

import json  # noqa: E402
from collections import Counter  # noqa: E402
from datetime import date, timedelta  # noqa: E402
from statistics import median  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import dividends, engine_pin, paths  # noqa: E402
from research.lab0 import edgar_raw, guard  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "dividend_check_extension.json"
DECLARED, PAID = "CommonStockDividendsPerShareDeclared", "CommonStockDividendsPerShareCashPaid"
FIRST_BAR = date(2016, 1, 4)
PAID_BEFORE = 75                 # days before a period that a dividend paid in it may have gone ex
REGISTERED = "declared, by quarter (the registered rule)"
PAID_WINDOW = {"days_before": PAID_BEFORE, "days_after": 0}
ROUTES = (REGISTERED, "declared, a year", "paid, by quarter", "paid, a year")     # in this order
KNOWN_CASES = (("sp400", 2016, "CBRL"), ("sp400", 2017, "CBRL"), ("sp400", 2018, "CBRL"), ("sp400", 2019, "CBRL"),
               ("sp500", 2016, "F"))

_facts_cache: dict[str, dict] = {}
_eligible_cache: dict[tuple, tuple] = {}
_stretch_cache: dict[tuple, tuple] = {}
_history_cache: dict[tuple, dict] = {}
_match_cache: dict[tuple, dict] = {}


def facts_for(cik: str, tag: str) -> list[dict]:
    if cik not in _facts_cache:
        found = {}
        for folder in (paths.raw("edgar", "companyfacts"), paths.raw("edgar_phase1", "companyfacts")):
            path = folder / f"CIK{cik}.json.gz"
            if path.is_file():
                us = edgar_raw.read_json(path).get("facts", {}).get("us-gaap", {})
                found = {t: [fact for unit in us.get(t, {}).get("units", {}).values() for fact in unit] for t in (DECLARED, PAID)}
                break
        _facts_cache[cik] = found
    return _facts_cache[cik].get(tag, [])


def looks_like(filed: float, steps: list[float], split_factor: float) -> str:
    """What a flagged period looks like, from its amounts alone. The lead's sorting, to say which of the
    flags are worth reading a filing for. It is not a finding about any of them."""
    if not steps:
        return "no step in its window at all"
    nearest = min(steps, key=lambda step: abs(step - filed))
    if split_factor >= 1.5 and abs(nearest - filed) <= 0.02 * split_factor + 0.05 * filed:
        return "a step is within the cent rounding a later split magnifies"
    typical = median(steps)
    n = round(filed / typical) if typical else 0
    if n >= 2 and abs(filed - n * typical) <= max(0.03 * n, 0.06 * filed):
        return "several payments filed as one (a year or half-year declared at once)"
    if filed < 0.77 * nearest:
        return "the filings give LESS than a step (a split restated, or another figure under the tag)"
    if filed > 1.3 * nearest:
        return "the filings give MORE than a step and not a whole number of steps: a dividend may not be in the series"
    return "close to a step but outside the tolerance, or timing at the edge of the period"


def histories(ciks: list[str], first: date, last: date) -> dict[str, list[dict]]:
    """{route: every period of that kind the companies' filings give on the stretch [first, last]}. A
    declared period is in from the day the stretch starts (1 January 2016 for a file that starts on the
    first bar, as the registered rule has it); a paid one only if the 75 days before it are on the
    stretch too."""
    cached = (tuple(ciks), first, last)
    if cached not in _history_cache:
        declared = [f for cik in ciks for f in facts_for(cik, DECLARED)]
        paid = [f for cik in ciks for f in facts_for(cik, PAID)]
        starts, reach = base.history_starts(first), timedelta(days=PAID_BEFORE)
        _history_cache[cached] = {
            REGISTERED: [q for q in dividends.filed_quarters(declared) if starts <= q["start"] <= last],
            "declared, a year": [y for y in dividends.filed_years(declared) if starts <= y["start"] <= last],
            "paid, by quarter": [q for q in dividends.filed_quarters(paid) if first <= q["start"] - reach and q["start"] <= last],
            "paid, a year": [y for y in dividends.filed_years(paid) if first <= y["start"] - reach and y["start"] <= last]}
    return _history_cache[cached]


def judge(key: str, year: int, ciks: list[str], first: date, last: date, steps: list[dict]) -> dict:
    """One name-year: the registered rule first, then Part A's three in order; the first route whose
    filings give a period ending in the year. The match is made over the route's whole history and the
    year read out of it. {"route", "result", "whole", "history", "window"} or {"route": None, "why"}."""
    by_route = histories(ciks, first, last)
    for route in ROUTES:
        history = by_route[route]
        if not any(period["end"].year == year for period in history):
            continue
        window = PAID_WINDOW if route.startswith("paid") else {}
        cached = (key, tuple(ciks), first, last, route)
        if cached not in _match_cache:
            _match_cache[cached] = dividends.matched(history, steps, **window)
        whole = _match_cache[cached]
        return {"route": route, "result": dividends.of_year(whole, year), "whole": whole, "history": history,
                "window": window}
    paid = [f for cik in ciks for f in facts_for(cik, PAID)]
    early = any(p["end"].year == year for p in dividends.filed_quarters(paid) + dividends.filed_years(paid))
    return {"route": None, "why": ("its paid-dividend facts for the year reach back before the first bar" if early
                                   else "its filings give no per-share dividend fact for the year under either tag")}


def planted(judged: dict, steps: list[dict], year: int) -> str | None:
    """Part C. Take out the step that answers the year's first period answered by one step, match the
    name again, and say where a period is newly flagged. None where the year has no such period."""
    alone = [m for m in judged["result"]["matched"] if m["steps"] == 1]
    if not alone:
        return None
    target = alone[0]
    cut = [s for s in steps if not (s["ex_date"] == target["ex_date"] and s["amount"] == target["implied"])]
    if len(cut) != len(steps) - 1:
        return None
    was = {(q["start"], q["end"]) for q in judged["whole"]["missing"]}
    new = [q for q in dividends.matched(judged["history"], cut, **judged["window"])["missing"]
           if (q["start"], q["end"]) not in was]
    if any(q["end"].year == year for q in new):
        return "flagged in the same year"
    if any(q["end"].year in base.YEARS for q in new):
        return "flagged in another year of 2016 to 2020"
    return "flagged only after 2020" if new else "not flagged at all"


def main() -> int:
    number, earlier = base.company_numbers()
    pieces: dict[str, list[dict]] = {}
    for row in base.rows_of(HERE / "price_pieces.csv"):
        pieces.setdefault(row["key"], []).append(row)
    rulings = {row["key"]: row for row in base.rows_of(HERE / "series_rulings.csv")}

    everyone, sample = [], set()
    for index in ("sp500", "sp400"):
        table = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet")))
        for year in base.YEARS:
            keys = sorted(table[table["month"] == f"{year}-01"]["key"])
            everyone += [(index, year, key) for key in keys]
            sample |= {(index, year, keys[int((j + 0.5) * len(keys) / base.PER_INDEX_YEAR)]) for j in range(base.PER_INDEX_YEAR)}

    rows = []
    for index, year, key in everyone:
        row = {"index": index, "year": year, "key": key, "in_the_sample": (index, year, key) in sample}
        # Whether the name-year can be judged is decided as in the first run: a YEAR that ends in this
        # calendar year can begin early in the year before (Brown-Forman's runs May to April), and a paid
        # dividend's ex-date 75 days before that, so the name's own bars must cover from 100 days before
        # 1 January of the year before to 110 days after 31 December.
        lo = max(date(year - 1, 1, 1) - timedelta(days=base.QUARTER_REACH_BACK), FIRST_BAR)
        hi = date(year, 12, 31) + timedelta(days=dividends.DAYS_AFTER + 10)
        if (key, year) not in _eligible_cache:
            _eligible_cache[(key, year)] = base.series_for(key, lo, hi, pieces, rulings)
        got, why = _eligible_cache[(key, year)]
        ciks = [r["cik"] for r in earlier.get(key, []) if r["cik"] and r["first_day"][:4] <= str(year) <= r["last_day"][:4]]
        if key in number and number[key] not in ciks:
            ciks.append(number[key])
        if got is None:
            row["not_judged"] = why
        elif not ciks:
            row["not_judged"] = "no SEC company number for the name"
        else:
            # The whole stretch of the name's own bars that holds the year, and its steps, read once.
            first, last = base.own_stretch(key, lo, hi, pieces, rulings)
            if (key, first, last) not in _stretch_cache:
                whole_series, _ = base.series_for(key, first, last, pieces, rulings)
                _stretch_cache[(key, first, last)] = (whole_series["days"][-1], dividends.implied(
                    whole_series["days"], whole_series["raw"], whole_series["split"], whole_series["all"]))
            last_bar, steps = _stretch_cache[(key, first, last)]
            row["steps_in_the_year"] = sum(s["ex_date"].year == year for s in steps)
            judged = judge(key, year, ciks, first, last_bar, steps)
            if judged["route"] is None:
                row["not_judged"] = judged["why"]
            else:
                result = judged["result"]
                row.update({"route": judged["route"], "matched": len(result["matched"]), "missing": len(result["missing"]),
                            "too_small_to_judge": len(result["too_small_to_judge"]),
                            # A period matched only by adding two or more steps together. Since the fix
                            # these are steps that no filed period answers for by itself.
                            "matched_by_several_steps": sum(m["steps"] > 1 for m in result["matched"]),
                            "planted": planted(judged, steps, year)})
                paid_route = judged["route"].startswith("paid")
                for period in result["missing"]:
                    a = period["start"] - timedelta(days=PAID_BEFORE if paid_route else 0)
                    b = period["end"] + timedelta(days=0 if paid_route else dividends.DAYS_AFTER)
                    near = [s for s in steps if a <= s["ex_date"] <= b]
                    spare = [s for s in judged["whole"]["not_in_the_filings"] if a <= s["ex_date"] <= b]
                    row.setdefault("missing_detail", []).append({
                        "period": [period["start"].isoformat(), period["end"].isoformat()], "filed": round(period["amount"], 4),
                        "how": period["how"],
                        "steps_in_its_window": [[s["ex_date"].isoformat(), round(s["amount"], 4)] for s in near],
                        "of_them_answering_no_period": [[s["ex_date"].isoformat(), round(s["amount"], 4)] for s in spare],
                        "steps_together": round(sum(s["amount"] for s in near), 4),
                        "largest_split_factor": round(max((s["split_factor"] or 1.0 for s in near), default=1.0), 2),
                        "looks_like": looks_like(period["amount"], [s["amount"] for s in near],
                                                 max((s["split_factor"] or 1.0 for s in near), default=1.0))})
        rows.append(row)

    def summary(chosen: list[dict]) -> dict:
        judged = [r for r in chosen if "route" in r]
        return {"name_years": len(chosen), "judged": len(judged),
                "by_route": dict(Counter(r["route"] for r in judged)),
                "filed_dividends_or_years_judged": sum(r["matched"] + r["missing"] for r in judged),
                "found_in_the_series": sum(r["matched"] for r in judged), "missing": sum(r["missing"] for r in judged),
                "of_the_found_matched_only_by_several_steps_together": sum(r["matched_by_several_steps"] for r in judged),
                "name_years_with_a_missing_one": sum(r["missing"] > 0 for r in judged),
                "names_with_a_missing_one": len({r["key"] for r in judged if r["missing"] > 0}),
                "too_small_to_judge": sum(r["too_small_to_judge"] for r in judged),
                "not_judged": dict(Counter(r["not_judged"] for r in chosen if "not_judged" in r)),
                "not_judged_but_the_series_shows_steps": sum(1 for r in chosen if "not_judged" in r and r.get("steps_in_the_year"))}

    def plants(chosen: list[dict]) -> dict:
        made = [r for r in chosen if r.get("planted")]
        return {"name_years_with_a_fault_planted": len(made), **dict(Counter(r["planted"] for r in made).most_common()),
                "by_route": {route: dict(Counter(r["planted"] for r in made if r["route"] == route).most_common())
                             for route in ROUTES}}

    by_name_year = {(r["index"], r["year"], r["key"]): r for r in rows}
    known = [{"index": index, "year": year, "key": key,
              "flagged": bool(by_name_year.get((index, year, key), {}).get("missing")),
              "row": {k: v for k, v in by_name_year.get((index, year, key), {}).items() if k != "planted"}}
             for index, year, key in KNOWN_CASES]
    known_all_flagged = all(case["flagged"] for case in known)

    in_sample = [r for r in rows if r["in_the_sample"]]
    extension = [r for r in in_sample if r.get("route") != REGISTERED]
    missing_rows = [r for r in rows if r.get("missing")]
    out = {"run": engine_pin.stamp(),
           "what_this_is": "an extension beside the registered dividend check; nothing is corrected. Run 2: the match "
                           "is made over each company's whole filed history, and steps are added together only where "
                           "no period took them by itself",
           "what_missing_means": "a flag from amounts and dates, not a count of missing dividends; it can sit on a "
                                 "later period than the one truly short",
           "the_known_cases_are_all_flagged": known_all_flagged, "the_known_cases": known,
           "part_a_the_name_years_the_registered_check_could_not_judge": summary(extension),
           "part_a_and_the_registered_check_together_on_the_sample": summary(in_sample),
           "part_b_every_name": summary(rows),
           "part_b_what_the_flagged_periods_look_like": dict(Counter(
               detail["looks_like"] for r in missing_rows for detail in r["missing_detail"]).most_common()),
           "part_b_by_route": {route: summary([r for r in rows if r.get("route") == route])
                               for route in sorted({r["route"] for r in rows if "route" in r})},
           "part_b_by_index": {index: summary([r for r in rows if r["index"] == index]) for index in ("sp500", "sp400")},
           "part_c_a_planted_fault_on_the_sample": plants(in_sample),
           "part_c_a_planted_fault_on_every_name": plants(rows),
           "missing": [{k: r[k] for k in ("index", "year", "key", "in_the_sample", "route", "matched", "missing", "missing_detail")}
                       for r in missing_rows],
           "sample_rows": in_sample}
    from research.lab import results  # noqa: E402  (the one door for a result file: it never writes over an earlier run)
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())

    for title, key in (("PART A, the 53 the registered check could not judge", "part_a_the_name_years_the_registered_check_could_not_judge"),
                       ("the sample, registered rule and Part A together", "part_a_and_the_registered_check_together_on_the_sample"),
                       ("PART B, every name", "part_b_every_name")):
        got = out[key]
        print(f"\n{title}: name-years {got['name_years']}, judged {got['judged']} {got['by_route']}")
        print(f"   filed dividends or years judged {got['filed_dividends_or_years_judged']}: found {got['found_in_the_series']} "
              f"({got['of_the_found_matched_only_by_several_steps_together']} of them only by several steps together), "
              f"FLAGGED {got['missing']} (in {got['name_years_with_a_missing_one']} name-years, "
              f"{got['names_with_a_missing_one']} names), too small {got['too_small_to_judge']}")
        print(f"   not judged: {got['not_judged']} | of them the series shows steps for {got['not_judged_but_the_series_shows_steps']}")
    print("\nwhat the flagged periods look like (every name; the lead's sorting by amounts, not a finding):")
    for what, n in out["part_b_what_the_flagged_periods_look_like"].items():
        print(f"   {n:4d}  {what}")
    print(f"\nPART C, a planted fault, the sample: {out['part_c_a_planted_fault_on_the_sample']}")
    print(f"PART C, a planted fault, every name: {out['part_c_a_planted_fault_on_every_name']}")
    print("\nTHE KNOWN CASES:")
    for case in known:
        detail = case["row"].get("missing_detail", [])
        print(f"   {case['key']:5s} {case['index']} {case['year']}: {'FLAGGED' if case['flagged'] else 'NOT FLAGGED'} "
              f"{[(d['period'], d['filed'], d['steps_in_its_window'][:3]) for d in detail] or case['row']}")
    print(f"THE KNOWN CASES ARE ALL FLAGGED: {known_all_flagged}")
    print(f"wrote {OUT}")
    return 0 if known_all_flagged else 2


if __name__ == "__main__":
    raise SystemExit(main())
