"""Are dividends in the fully adjusted price series back to January 2016?
(Plan task 2.9; registry WS00-H2016, added_4_dec_2026 (b): the 2016-2021 test
is registered on total return, and before it runs the lead confirms that
dividends are there. "STOP if any are missing.")

The dividends are taken from the companies' OWN SEC filings (the XBRL fact
CommonStockDividendsPerShareDeclared in the saved company-facts files), never
from the price provider, and each is looked for in Alpaca's fully adjusted
series (research.lab.dividends).

THE SAMPLE RULE, written and committed before any price file was opened for
this check:
  - Years 2016, 2017, 2018, 2019 and 2020, and both indexes: ten index-years.
  - In each, the index's members in January of that year (the lab's monthly
    membership table), their keys in alphabetical order, and 12 of them
    evenly spaced: positions floor((j + 0.5) * n / 12) for j = 0 to 11.
    120 name-years. Nothing about a name's prices or dividends enters the
    choice; a name that pays no dividend is as likely to be drawn as one that
    does.
  - For a drawn name-year, every quarter the company's filings give a
    dividend for that ENDS in that year and starts on or after 1 January 2016
    (the first bar is 4 January 2016) is judged.
WHAT IS JUDGED, and the figures, are research.lab.dividends's: a filed
dividend is in the series when a step in the series' dividend factor, with an
ex-date from the quarter's first day to 100 days after its last, implies its
amount within 2 cents or 5%. A filed dividend under 5 cents is set aside (cent
rounding hides it). Two or more dividends declared in one quarter are matched
by their steps together.
WHAT IS NOT JUDGED, and is counted and named instead:
  - a name-year with no price file, or whose year straddles a join between two
    price files, or falls outside the bars ruled to be the company's own;
  - a name-year whose company files no CommonStockDividendsPerShareDeclared
    fact for that year (it pays none, or files under another tag). The steps
    the series shows for such a name are counted, so a payer hidden here is
    seen.
THE RESULT: any filed dividend that is judged and not found is MISSING. If
there is one: STOP and bring the owner the list.

THE FIRST RUN (4 Dec 2026; kept as results/dividend_check_2016_run1.json)
reported 16 missing of 212. Fourteen were two faults in the lead's own code,
not missing dividends, and both are fixed here with the rule above unchanged:
  - the matching gave a quarter the step NEAREST in amount, which with the
    same dividend every quarter could be the next quarter's step (13 cases;
    each had a step of its own size in its window). It now takes the earliest
    step of its size. A test was added first.
  - the bars were read from 1 January, so the ex-date of a quarter that began
    in the autumn before could not be seen (Ross Stores, 1 case). They are now
    read from 100 days earlier.
The other two (Cracker Barrel 2017, Urban Edge 2017) are not explained by
either and are for the second run to show.

THE SECOND RUN (4 Dec 2026; kept as results/dividend_check_2016_run2.json):
212 of 213 filed dividends found, one missing (Cracker Barrel, July 2017).
It then turned out that the matching could HIDE a missing dividend: a quarter
short of its total took the next quarter's own step (Cracker Barrel's 2016 and
2018 fourth quarters; 4 of the 212 were matched only by steps added together).

THE MATCHING FIXED FOR THE THIRD RUN (the owner, 4 Dec 2026: "fix the check's
matching so a period can't borrow another period's step", test first; written
and committed on 5 Dec 2026 BEFORE this run). The sample, the window and the
figures above do not change. Two things do, both in research.lab.dividends:
  - a quarter may add steps together only from steps that no filed quarter
    answers for by itself;
  - the match is made ONCE over the company's whole filed history on the
    whole stretch of its own bars (every quarter its filings give from 1
    January 2016, or from the first day of the stretch if that is later, to
    the last bar), and the drawn year's quarters are read out of it. Each
    step answers one quarter. A quarter that takes a later quarter's step
    leaves a later quarter short, and that one is reported: the count cannot
    lose a missing dividend at the year's edge, as it could when each year
    was matched alone.
WHAT THIS RUN'S NUMBERS ARE, said before it is made:
  - "missing" is a FLAG from amounts and dates. It still includes how filings
    tag dividends and cent rounding after a split. It is not a count of
    missing dividends, and no declaration is read to sort it.
  - a flag can sit on a LATER quarter than the one truly short (the same
    dividend every quarter: each takes the next one's step until the amount
    changes), so it can fall in a year after the drawn one, or the other way.
  - which name-years are judged is decided exactly as before.

FACTORS ONLY. The series is read as adjustment factors, one day at a time, and
one raw close for each step. No price change is read and no return.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/dividend_check_2016.py
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab import paths  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import csv  # noqa: E402
import json  # noqa: E402
from datetime import date, timedelta  # noqa: E402
from pathlib import Path  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import dividends, engine_pin  # noqa: E402
from research.lab0 import edgar_raw, past_prices  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "dividend_check_2016.json"
YEARS = (2016, 2017, 2018, 2019, 2020)
PER_INDEX_YEAR = 12
TAG = "CommonStockDividendsPerShareDeclared"
FIRST_QUARTER_START = date(2016, 1, 1)
FIRST_BAR = date(2016, 1, 4)
QUARTER_REACH_BACK = 100          # days before 1 January that a year's stretch is taken from
FOLDER = {"first": "phase1_2016", "earlier": "phase1_2016_earlier"}


def rows_of(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def company_numbers() -> tuple[dict[str, str], dict[str, list[dict]]]:
    """({key: SEC company number}, {key: its predecessor rows}) from the lists the lab keeps."""
    number = {}
    listing = json.loads(paths.must_exist(paths.raw("edgar", "company_tickers.json")).read_text(encoding="utf-8"))
    number.update(edgar_raw.ticker_map(listing))                       # today's names, by today's ticker
    for row in rows_of(HERE.parent / "ws-00" / "past_members.csv"):
        if row["cik"]:
            number[row["key"]] = row["cik"]
    for row in rows_of(HERE / "new_members.csv"):
        if row["cik"]:
            number[row["key"]] = row["cik"]
    earlier: dict[str, list[dict]] = {}
    for row in rows_of(HERE / "predecessors.csv"):
        earlier.setdefault(row["key"], []).append(row)
    return number, earlier


def facts_for(cik: str) -> list[dict] | None:
    for folder in (paths.raw("edgar", "companyfacts"), paths.raw("edgar_phase1", "companyfacts")):
        path = folder / f"CIK{cik}.json.gz"
        if path.is_file():
            tag = edgar_raw.read_json(path).get("facts", {}).get("us-gaap", {}).get(TAG)
            return [fact for unit in (tag or {}).get("units", {}).values() for fact in unit]
    return None


def load(piece: str, kind: str, key: str) -> dict | None:
    path = paths.raw("alpaca", FOLDER[piece], kind) / f"{past_prices.file_stem(key)}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None


def series_for(key: str, lo: date, hi: date, pieces: dict, rulings: dict) -> tuple[dict | None, str]:
    """({"days", "raw", "split", "all"} over [lo, hi], "") from the one price file that holds the name's
    own bars for the whole stretch, or (None, why)."""
    piece, not_before, not_after = "first", None, None
    if key in pieces:
        chosen = None
        for row in pieces[key]:
            a = date.fromisoformat(row["not_before"]) if row["not_before"] else date.min
            b = date.fromisoformat(row["not_after"]) if row["not_after"] else date.max
            if a <= lo and hi <= b:
                chosen = row
        if chosen is None:
            return None, "the year straddles a join between two price files"
        piece = chosen["piece"]
    elif key in rulings:
        not_before = date.fromisoformat(rulings[key]["not_before"]) if rulings[key]["not_before"] else None
        not_after = date.fromisoformat(rulings[key]["not_after"]) if rulings[key]["not_after"] else None
        if (not_before and lo < not_before) or (not_after and hi > not_after):
            return None, "the year is not all inside the bars ruled to be the company's own"
    raw, split, adjusted = (load(piece, kind, key) for kind in ("raw", "split", "all"))
    if raw is None and piece == "earlier":                 # Bemis: its earlier raw answer is in the first file
        first = load("first", "raw", key)
        raw = {"rows": first["other_rows"]} if first and first.get("other_rows") else None
    if raw is None or split is None or adjusted is None:
        return None, "no price file"
    split_close = {row[0]: row[1] for row in split["rows"]}
    all_close = {row[0]: row[1] for row in adjusted["rows"]}
    days, raws, splits, alls = [], [], [], []
    for day, close, _ in raw["rows"]:
        if lo.isoformat() <= day <= hi.isoformat() and day in split_close and day in all_close:
            days.append(date.fromisoformat(day))
            raws.append(close)
            splits.append(split_close[day])
            alls.append(all_close[day])
    if len(days) < 60:
        return None, "fewer than 60 bars in the stretch"
    return {"days": days, "raw": raws, "split": splits, "all": alls}, ""


def own_stretch(key: str, lo: date, hi: date, pieces: dict, rulings: dict) -> tuple[date, date]:
    """The WHOLE stretch of the name's own bars that holds [lo, hi]: the piece, or the ruled bars, or
    the whole file. Call it only where series_for has given a series for [lo, hi]; the piece is chosen
    the same way."""
    first, last = date.min, date.max
    if key in pieces:
        for row in pieces[key]:
            a = date.fromisoformat(row["not_before"]) if row["not_before"] else date.min
            b = date.fromisoformat(row["not_after"]) if row["not_after"] else date.max
            if a <= lo and hi <= b:
                first, last = a, b
    elif key in rulings:
        first = date.fromisoformat(rulings[key]["not_before"]) if rulings[key]["not_before"] else date.min
        last = date.fromisoformat(rulings[key]["not_after"]) if rulings[key]["not_after"] else date.max
    return max(first, FIRST_BAR), last


def history_starts(stretch_first: date) -> date:
    """The first day a filed period may start on to be in the match: 1 January 2016 (the first bar is
    4 January), or the first day of the name's own stretch where that is later."""
    return FIRST_QUARTER_START if stretch_first <= FIRST_BAR else stretch_first


def main() -> int:
    number, earlier = company_numbers()
    pieces: dict[str, list[dict]] = {}
    for row in rows_of(HERE / "price_pieces.csv"):
        pieces.setdefault(row["key"], []).append(row)
    rulings = {row["key"]: row for row in rows_of(HERE / "series_rulings.csv")}

    sample = []
    for index in ("sp500", "sp400"):
        table = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet")))
        for year in YEARS:
            keys = sorted(table[table["month"] == f"{year}-01"]["key"])
            sample += [{"index": index, "year": year, "key": keys[int((j + 0.5) * len(keys) / PER_INDEX_YEAR)],
                        "members": len(keys)} for j in range(PER_INDEX_YEAR)]

    totals = {"name_years": len(sample), "judged": 0, "filed_dividends_judged": 0, "matched": 0,
              "matched_only_by_several_steps_together": 0, "missing": 0, "too_small_to_judge": 0, "not_judged": {}}
    out_rows, missing, hidden_payers = [], [], []
    for item in sample:
        key, year = item["key"], item["year"]
        row = {**item}
        # A quarter that ENDS in the year can start up to about 100 days before it, and its ex-date with it
        # (the first run started the bars on 1 January and so could not see Ross Stores' December 2019
        # ex-date for its quarter of November 2019 to January 2020).
        lo = date(year, 1, 1) - timedelta(days=QUARTER_REACH_BACK)
        hi = date(year, 12, 31) + timedelta(days=dividends.DAYS_AFTER + 10)
        got, why = series_for(key, max(lo, date(2016, 1, 4)), hi, pieces, rulings)
        ciks = [r["cik"] for r in earlier.get(key, []) if r["cik"] and r["first_day"][:4] <= str(year) <= r["last_day"][:4]]
        if key in number and number[key] not in ciks:
            ciks.append(number[key])
        row["ciks"] = ciks
        facts = [fact for cik in ciks for fact in (facts_for(cik) or [])]
        quarters = [q for q in dividends.filed_quarters(facts)
                    if q["end"].year == year and q["start"] >= FIRST_QUARTER_START]
        row["filed_quarters"] = len(quarters)
        if got is None:
            row["not_judged"] = why
        else:
            # The whole stretch of the name's own bars, and every quarter its filings give on it: the
            # match is made over the whole history and the year read out of it (the opening note).
            first, last = own_stretch(key, max(lo, date(2016, 1, 4)), hi, pieces, rulings)
            whole, _ = series_for(key, first, last, pieces, rulings)
            steps = dividends.implied(whole["days"], whole["raw"], whole["split"], whole["all"])
            history = [q for q in dividends.filed_quarters(facts)
                       if history_starts(first) <= q["start"] <= whole["days"][-1]]
            row["stretch"] = [whole["days"][0].isoformat(), whole["days"][-1].isoformat()]
            row["filed_quarters_in_the_match"] = len(history)
            in_year = [s for s in steps if s["ex_date"].year == year]
            row["steps_in_the_year"] = len(in_year)
            if not ciks:
                row["not_judged"] = "no SEC company number for the name"
            elif not quarters:
                row["not_judged"] = f"its filings give no {TAG} for a quarter ending that year"
                if in_year:
                    hidden_payers.append({"key": key, "index": item["index"], "year": year, "steps_in_the_year": len(in_year),
                                          "largest": round(max(s["amount"] for s in in_year), 4)})
            else:
                over_the_history = dividends.matched(history, steps)
                result = dividends.of_year(over_the_history, year)
                several = sum(m["steps"] > 1 for m in result["matched"])
                row.update({"matched": len(result["matched"]), "matched_only_by_several_steps_together": several,
                            "missing": len(result["missing"]),
                            "too_small_to_judge": len(result["too_small_to_judge"]),
                            "largest_distance": round(max((abs(m["implied"] - m["amount"]) for m in result["matched"]),
                                                          default=0.0), 4)})
                totals["judged"] += 1
                totals["filed_dividends_judged"] += len(result["matched"]) + len(result["missing"])
                totals["matched"] += len(result["matched"])
                totals["matched_only_by_several_steps_together"] += several
                totals["missing"] += len(result["missing"])
                totals["too_small_to_judge"] += len(result["too_small_to_judge"])
                for quarter in result["missing"]:
                    def near(some_steps: list[dict]) -> list[list]:
                        return [[s["ex_date"].isoformat(), round(s["amount"], 4)] for s in some_steps
                                if quarter["start"] <= s["ex_date"] <= quarter["end"] + timedelta(days=dividends.DAYS_AFTER)]
                    missing.append({"key": key, "index": item["index"], "year": year, "cik": ciks,
                                    "quarter": [quarter["start"].isoformat(), quarter["end"].isoformat()],
                                    "filed": quarter["amount"], "how": quarter["how"],
                                    "steps_in_its_window": near(steps),
                                    "of_them_answering_no_period": near(over_the_history["not_in_the_filings"])})
        if "not_judged" in row:
            totals["not_judged"][row["not_judged"]] = totals["not_judged"].get(row["not_judged"], 0) + 1
        out_rows.append(row)

    passed = totals["missing"] == 0
    out = {"run": engine_pin.stamp(), "rule": {"years": list(YEARS), "per_index_year": PER_INDEX_YEAR, "tag": TAG,
                                              "min_step": dividends.MIN_STEP, "too_small": dividends.TOO_SMALL,
                                              "within": dividends.WITHIN, "within_share": dividends.WITHIN_SHARE,
                                              "days_after": dividends.DAYS_AFTER,
                                              "matching": "run 3: over the company's whole filed history on its own "
                                                          "stretch of bars; steps are added together only where no "
                                                          "period took them by itself"},
           "what_missing_means": "a flag from amounts and dates, not a count of missing dividends; it can sit on a "
                                 "later quarter than the one truly short",
           "totals": totals, "passes": passed, "missing": missing,
           "not_judged_for_want_of_a_filed_fact_but_the_series_shows_steps": hidden_payers, "rows": out_rows}
    from research.lab import results  # noqa: E402  (the one door for a result file: it never writes over an earlier run)
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())

    print(f"name-years drawn: {totals['name_years']} | judged: {totals['judged']} | not judged: {totals['not_judged']}")
    print(f"filed dividends judged: {totals['filed_dividends_judged']} | found in the series: {totals['matched']} "
          f"({totals['matched_only_by_several_steps_together']} of them only by several steps together) | "
          f"FLAGGED MISSING: {totals['missing']} | too small to judge: {totals['too_small_to_judge']}")
    for item in missing:
        print(f"   FLAGGED {item['key']:6s} {item['index']} {item['year']} quarter {item['quarter']} filed {item['filed']} "
              f"({item['how']}); steps in its window: {item['steps_in_its_window']}; "
              f"answering no period: {item['of_them_answering_no_period']}")
    print(f"name-years not judged for want of a filed fact where the series shows steps: {len(hidden_payers)} "
          f"{[(h['key'], h['year'], h['steps_in_the_year']) for h in hidden_payers]}")
    print(f"THE FILED DIVIDENDS ARE ALL IN THE SERIES: {passed}")
    print(f"wrote {OUT}")
    return 0 if passed else 2


if __name__ == "__main__":
    raise SystemExit(main())
