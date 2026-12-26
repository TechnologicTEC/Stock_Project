"""
THE WIDER SEARCH, THREE WAYS, AND HOW MANY EVENTS EACH WAY WOULD FIND. Part A of the returns (26 Dec 2026). The rules are Section 3 of returns_method.md, committed
first. NOTHING IS CHANGED, no call is made and no return is computed. A candidate is not a finding: returns_events.csv says what each one is.

  A  the spin-off tag in SEC's facts on disk       B  a completed deal (item 2.01) on the filing lists on disk       C  Form 10-12B in SEC's indexes
  and Alpaca's typed list of spin-offs, a fourth source, held to the series too and counted apart

returns_new_companies_read.csv ties the new companies of way C to the lab's names. How each tie is known is the best of: the lab's tables of terms, Alpaca's typed
list, the parent's number at the front of the filing's accession, a filing on disk that names the new company, and general knowledge, which confirms nothing.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.returns_ways
"""
from __future__ import annotations

import csv
import json
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULT = HERE / "results" / "returns_ways.json"
READ = HERE / "returns_new_companies_read.csv"
INDEXES = HERE / "results" / "returns_indexes.json"
TABLES = HERE.parent / "phase-1"
TAG = "StockholdersEquityNoteSpinoffTransaction"
LONGEST_EPISODE, SMALL_BOOK = 370, 0.001
FALLS = (0.10, 0.05, 0.01)
WORKERS = 4
FIRST_BAR = date(2016, 1, 4)


def episodes(facts: list[dict]) -> list[dict]:
    """The tag's values as episodes: periods of 370 days or less with a value that is not zero, each as first filed, and of several that hold each other the shortest."""
    first: dict = {}
    for fact in sorted((fact for fact in facts if fact.get("start") and fact.get("val")), key=lambda fact: fact["filed"]):
        first.setdefault((date.fromisoformat(fact["start"]), date.fromisoformat(fact["end"])), fact)
    spans = [span for span in first if (span[1] - span[0]).days <= LONGEST_EPISODE]
    kept = [span for span in spans if not any(other != span and span[0] <= other[0] and other[1] <= span[1] for other in spans)]
    return [{"start": start, "end": end, "value": first[start, end]["val"], "accession": first[start, end]["accn"], "filed": first[start, end]["filed"]} for start, end in sorted(kept)]


def holding(found: list[dict], day: date, leave: int = 7) -> dict | None:
    """The episode that holds a day, with some days' leave each side."""
    return next((one for one in found if one["start"] - timedelta(days=leave) <= day <= one["end"] + timedelta(days=leave)), None)


def report_near(deals: list[dict], day: date) -> dict | None:
    """The completed deal reported for a day within seven days before to three after, the nearest."""
    near = [one for one in deals if one["report_day"] and -7 <= (one["report_day"] - day).days <= 3]
    return min(near, key=lambda one: abs((one["report_day"] - day).days), default=None)


def days_after(days: list[date], report: date) -> list[date]:
    """The first three traded days from a report's day to seven days after."""
    return [day for day in days if report <= day <= report + timedelta(days=7)][:3]


def fall_reaches(against: float) -> float | None:
    """The largest of the three marks a fall reaches."""
    return next((mark for mark in FALLS if against <= 1 - mark), None)


def facts_of(cik: str) -> list[dict]:
    from research.lab import paths
    from research.lab0 import edgar_raw

    path = next((path for path in (paths.raw(folder, "companyfacts") / f"CIK{cik}.json.gz" for folder in ("edgar", "edgar_phase1")) if path.is_file()), None)
    if path is None:
        return []
    units = (edgar_raw.read_json(path).get("facts") or {}).get("us-gaap", {}).get(TAG, {}).get("units", {})
    return episodes([fact for unit, rows in units.items() if unit == "USD" for fact in rows])


def named_in(cik: str, company: str) -> str | None:
    """A filing of the parent's on disk that names the new company."""
    from research.lab import paths

    word = " ".join(company.split()[:2]).encode()
    for path in sorted(paths.raw("edgar_phase1", "filings_read").glob(f"CIK{cik}_*")):
        if word in path.read_bytes().replace(b"&#160;", b" "):
            return path.name.split("_")[1]
    return None


def main() -> None:
    from research.lab import engine_pin, paths, results, series
    from research.lab0 import guard
    from research.workstreams.phase_2 import returns_carried
    from research.workstreams.phase_2.market_caps_deals import FilingLists, not_on_disk, table_rows
    from research.workstreams.phase_2.returns_opposite import ruled_events
    from research.workstreams.phase_2.returns_same_company import read

    guard.use_scratch(paths.scratch_db())
    owned: dict[str, dict[str, list[date]]] = {}
    caps: dict[str, list] = {}
    for index in ("sp500", "sp400"):
        for row in table_rows(index):
            if row["cik"]:
                owned.setdefault(row["ticker"], {}).setdefault(row["cik"], []).append(row["date"])
            if row["market_cap"]:
                caps.setdefault(row["ticker"], []).append((row["date"], row["market_cap"]))
    # a key's bars from another company (a merger that is never joined) are read under the number the bars are of
    frame = returns_carried.frame()
    of_key = {key: {row["day"]: row for row in part.to_dict("records")} for key, part in frame.groupby("key")}
    lists = FilingLists()
    ciks = sorted({cik for numbers in owned.values() for cik in numbers})
    with ProcessPoolExecutor(WORKERS) as pool:
        tagged = dict(zip(ciks, pool.map(facts_of, ciks, chunksize=20)))

    def spans(key: str):
        """(company number, first day, last day looked at), from five years before the first member month to 366 days after the last."""
        for cik, months in owned[key].items():
            yield cik, max(FIRST_BAR, min(months) - timedelta(days=5 * 366)), max(months) + timedelta(days=366)

    def numbers_on(key: str, day: date) -> list[str]:
        return [cik for cik, first, last in spans(key) if first <= day <= last]

    # the events the lab already has: a spin-off in either table, one for each company and day
    ruled = ruled_events()
    spun = {at: row for at, row in ruled.items() if "spin-off" in row["why"] and at[0] in of_key and at[1] >= FIRST_BAR and not (at[0] == "SW")}
    typed: dict[tuple[str, date], dict] = {}
    for row in json.loads((paths.raw("alpaca", "corporate_actions") / "typed_2016-01-01_to_2026-11-30.json").read_text(encoding="utf-8"))["corporate_actions"]["spin_offs"]:
        typed[row["source_symbol"], date.fromisoformat(row["ex_date"])] = {"new_symbol": row["new_symbol"], "rate": row["new_rate"] / row["source_rate"]}
    terms: dict = {}
    for name in sorted(path.name for path in TABLES.glob("spin_off_terms*.csv")) + ["spin_off_symbol_companies.csv"]:
        for row in read(name):
            terms.setdefault((row["key"], date.fromisoformat(row["day"])), set()).add(row.get("new_symbol") or row.get("symbol") or row.get("handed_out"))
    index = {one["cik"]: one for one in json.loads(INDEXES.read_text(encoding="utf-8"))["each"]}
    with open(READ, encoding="utf-8", newline="") as handle:
        ties = [row for row in csv.DictReader(handle)]
    keys_of_number = {}
    for key, numbers in owned.items():
        for cik in numbers:
            keys_of_number.setdefault(cik, set()).add(key)

    # the days no return crosses by a ruling: a join that is not one for one, and the cuts of the table of fixes
    pieces = read("price_pieces.csv")
    crossed = {row["key"] for row in pieces if row["link"] in series.JOINED}
    cuts = {(row["key"], date.fromisoformat(row["not_before"])) for row in pieces if row["not_before"] and row["key"] not in crossed} | {at for at, row in ruled.items() if row["price_series"] in ("no return across", "gone")}

    # way C: the day of each new company's hand-out
    form10, no_day = [], []
    for tie in ties:
        new, key = index[tie["cik"]], tie["key"]
        rows = of_key.get(key, {})
        first, last = date.fromisoformat(new["first"]), date.fromisoformat(new["last"])
        listed = date.fromisoformat(new["certificates"][0]) if new["certificates"] else last
        window = (listed - timedelta(days=5), max(listed, last) + timedelta(days=120))
        entry = {"cik": tie["cik"], "new_company": tie["new_company"], "symbol": tie["symbol"], "key": key, "first_filed": first, "certificate": new["certificates"][:1], "came_of_it": tie["came_of_it"]}
        if tie["came_of_it"] != "handed out" or not rows:
            no_day.append({**entry, "why": tie["came_of_it"] if rows else "no bars"})
            continue
        days = sorted(day for day in rows if window[0] <= day <= window[1])
        cut = sorted(day for at, day in cuts if at == key and window[0] <= day <= window[1])
        if cut:
            no_day.append({**entry, "why": f"no return crosses {cut[0]} by a ruling"})
            continue
        same = {other for cik in owned.get(key, {}) for other in keys_of_number[cik]}                      # a day ruled under the company's other key is known
        known = [day for day in days if any((other, day) in at for other in same for at in (spun, typed, ruled))]
        reports = sorted(one["report_day"] for cik in owned[key] for one in lists.of(cik)["deals"] if one["report_day"] and window[0] - timedelta(days=3) <= one["report_day"] <= window[1])
        if known:
            day, how = known[0], "a list or a table has it"
            named = [one for one in known if any(tie["symbol"] in terms.get((other, one), set()) for other in same) or typed.get((key, one), {}).get("new_symbol", "").startswith(tie["symbol"] or "?")]
            day = named[0] if named else day
        elif reports:
            near = [day for report in reports for day in days_after(days, report)]
            day, how = min(near, key=lambda one: rows[one]["against"], default=None), "the largest fall of the three days from a completed deal"
        else:
            day, how = min(days, key=lambda one: rows[one]["against"], default=None), "the largest fall in the window"
        if day is None:
            no_day.append({**entry, "why": "no traded day in the window"})
            continue
        front = sorted({accession[:10] for accession in new["accessions"]} & set(owned[key]))
        in_filing = next((found for cik in owned[key] for found in [named_in(cik, tie["new_company"])] if found), None)
        known_by = ("the lab's tables of terms" if tie["symbol"] in terms.get((key, day), set()) else "Alpaca's typed list" if (key, day) in typed else "the parent's number on the filing" if front
                    else "a filing on disk" if in_filing else "general knowledge")
        form10.append({**entry, "day": day, "how_the_day_is_known": how, "tied_by": known_by, "a_filing_on_disk_names_it": in_filing})
    by_form10: dict = {}
    for one in form10:
        by_form10.setdefault((one["key"], one["day"]), []).append(one["symbol"])

    def signs(key: str, day: date) -> dict:
        row = of_key[key][day]
        numbers = numbers_on(key, day) or list(owned.get(key, {}))
        episode = next((one for cik in numbers for one in [holding(tagged.get(cik, []), day)] if one), None)
        report = next((one for cik in numbers for one in [report_near(lists.of(cik)["deals"], day)] if one), None)
        return {"tag": episode and {word: episode[word] for word in ("start", "end", "value", "accession")}, "deal": report and {word: report[word] for word in ("accession", "report_day", "items")},
                "form_10": sorted(set(by_form10.get((key, day), []))), "typed": typed.get((key, day)), "fall": round(row["against"], 4), "left": round(row["left"], 6), "carried": round(row["carried"], 6),
                "close_before": row["raw_before"], "close": row["raw"], "split": row["split"], "dividend": row["dividend"]}

    # how many of the events already right each way finds, one for each company and day
    measured = {}
    for (key, day), row in sorted(spun.items(), key=lambda one: (one[0][1], one[0][0])):
        if day not in of_key[key]:
            continue
        got = signs(key, day)
        company = (min(owned.get(key, {key: 0})), day)
        found = {"key": key, "day": day, "A": got["tag"] is not None, "B": got["deal"] is not None, "B_fall": fall_reaches(got["fall"]) if got["deal"] else None, "C": bool(got["form_10"]),
                 "typed": got["typed"] is not None, "what": row["why"].split(";")[0]}
        measured.setdefault(company, found)
    measure = list(measured.values())
    recall = {"events": len(measure), "A": sum(one["A"] for one in measure), "B": sum(one["B"] for one in measure), "C": sum(one["C"] for one in measure),
              **{f"B_and_a_fall_of_{mark:.0%}": sum(one["B_fall"] is not None and one["B_fall"] >= mark for one in measure) for mark in FALLS},
              "none_of_the_three": sum(not (one["A"] or one["B"] or one["C"]) for one in measure), "typed": sum(one["typed"] for one in measure),
              "by_the_ways_that_see_it": dict(Counter("".join(way for way in "ABC" if one[way]) or "none" for one in measure))}

    # the candidates: every day one of the sources names that the tables do not rule
    named: dict[tuple[str, date], set] = {}
    for at in by_form10:
        named.setdefault(at, set()).add("C")
    for key, day in typed:
        if key in of_key and day in of_key[key]:
            named.setdefault((key, day), set()).add("typed")
    reports_read, holes, unread = 0, set(), []
    for key in sorted(of_key):
        days = sorted(of_key[key])
        for cik, first, last in (spans(key) if key in owned else ()):
            if not_on_disk(lists.of(cik)["pages_not_on_disk"], first, last):
                holes.add(key)
            for deal in lists.of(cik)["deals"]:
                if deal["report_day"] is None or not first <= deal["report_day"] <= last:
                    continue
                reports_read += 1
                near = days_after(days, deal["report_day"])
                if not near:
                    continue
                day = min(near, key=lambda one: of_key[key][one]["against"])
                mark = fall_reaches(of_key[key][day]["against"])
                if mark == 0.10:
                    named.setdefault((key, day), set()).add("B")
                elif mark is not None:
                    unread.append({"key": key, "day": day, "mark": mark, "accession": deal["accession"], "items": deal["items"], "cik": cik})
    # way A: each episode, tied to a candidate or ruled day of the company inside it, or else to the largest fall beside a completed deal in it
    loose, small, held_by_other = [], 0, 0
    for key in sorted(owned):
        for cik, first, last in spans(key):
            for one in tagged.get(cik, []):
                if one["end"] < first or one["start"] > last or key not in of_key:
                    continue
                inside = [at for at in set(spun) | set(ruled) | set(named) if at[0] == key and holding([one], at[1])]
                strong = [at for at in inside if at in spun or named.get(at, set()) & {"C", "typed"} or at in ruled]
                if strong:
                    held_by_other += 1
                    for at in strong:
                        if at in named:
                            named[at].add("A")
                    continue
                before = [cap for day, cap in caps.get(key, []) if day <= one["end"]]
                share = abs(one["value"]) / before[-1] if before else None
                if share is not None and share < SMALL_BOOK:
                    small += 1
                    continue
                days = [day for day in of_key[key] if one["start"] <= day <= one["end"] + timedelta(days=7)]
                reports = [deal for deal in lists.of(cik)["deals"] if deal["report_day"] and one["start"] - timedelta(days=5) <= deal["report_day"] <= one["end"] + timedelta(days=5)]
                near = [day for deal in reports for day in days_after(sorted(days), deal["report_day"])]
                day = min(near or days, key=lambda at: of_key[key][at]["against"], default=None)
                loose.append({"key": key, "cik": cik, "start": one["start"], "end": one["end"], "book_value": one["value"], "of_the_market_cap": share and round(share, 5), "accession": one["accession"],
                              "completed_deals_in_it": [deal["accession"] for deal in reports], "largest_fall": day, "largest_fall_beside_a_deal": bool(near), "against": day and round(of_key[key][day]["against"], 4),
                              "left": day and round(of_key[key][day]["left"], 5)})
    candidates = []
    for (key, day), ways in sorted(named.items(), key=lambda one: (one[0][1], one[0][0])):
        if (key, day) in ruled:
            continue
        candidates.append({"key": key, "day": day, "ways": sorted(ways), **signs(key, day)})
    others = [one for one in index.values() if one["cik"] not in {tie["cik"] for tie in ties}]
    early = [one for one in others if (one["certificates"] or [one["last"]])[0] < "2015-12-20"]
    out = {"what_it_is": __doc__, "run": engine_pin.stamp(), "measure": recall, "measured_on": measure, "candidates": candidates, "tag": {"companies_with_an_episode": sum(bool(found) for found in tagged.values()), "episodes_inside_the_days": held_by_other + small + len(loose),
           "held_by_a_ruled_day_or_another_way": held_by_other, "set_aside_under_0.1_percent": small, "tied_to_nothing": loose},
           "deals": {"reports_read": reports_read, "keys_with_a_page_missing": len(holes), "fall_under_10_percent_not_read": {f"{mark:.0%}": sum(one["mark"] == mark for one in unread) for mark in FALLS[1:]}, "each": unread},
           "form_10": {"companies": len(index), "tied": len({tie["cik"] for tie in ties}), "each": form10, "no_day": no_day, "no_parent_among_the_labs_names": len(others), "of_them_listed_before_the_first_bar": len(early),
                       "names": [[one["cik"], one["names"][0], one["first"]] for one in others]}}
    print(recall)
    print(len(candidates), "candidates;", Counter("+".join(one["ways"]) for one in candidates))
    print({word: value if not isinstance(value, list) else len(value) for word, value in {**out["tag"], **out["deals"], **out["form_10"]}.items()})
    print(results.write_new(RESULT, out, default=str).name)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
