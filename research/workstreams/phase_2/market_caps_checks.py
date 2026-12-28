"""
THE FOUR STANDING CHECKS OF THE LAB'S MARKET CAPS (the owner, 25 Dec 2026, on issue 8 of the review: "They run when the table is made, not in the hook"). The rules are
this text, committed before the first run. A table made again passes all four before it is used. NO RETURN IS READ, NO CALL IS MADE. Each is a run of its
own with a result of its own, so the four can run beside each other.

  rebuild    the table is what today's code and files give: the build's own function makes every row again, and no row differs in any column
  average    an ordinary count beside the quarter's average the same company filed (at most 280 days old, on one share basis). REWRITTEN ON 26 DEC 2026 to the owner's
             ruling F. EVERY MEMBER MONTH whose count is outside 0.8 to 1.25 times the average is flagged, however few its name has, and no name passes whole.
             A flagged month passes as ANOTHER SCALE only where all of this holds:
               the two differ by about a thousand or a million times, within the same 0.8 to 1.25 once that is taken out;
               the lab's count is in line with the company's OTHER FILED COUNTS (cover page and balance sheet, days within 400 days of this one's, on one share basis, three
               or more): within 0.8 to 1.25 of the middle one. So the average is the one at fault;
               and, stricter than the ruling, net income over earnings per share for the average's own quarter, where both are filed, is nearer to the lab's
               count than to the average. A company whose every count is a thousand times off agrees with itself, and this alone tells it. Where neither is filed
               the first two decide, and such months are counted
             Every other flagged month is read, and let through by market_caps_average_read.csv: its name, company number, months, the lowest and highest ratio, the cause and the
             filing that shows the lab's figure is right. A row opens exactly the months it says. THE MONTHS KNOWN TO BE WRONG (the owner's rulings I and J, 26 Dec 2026;
             market_caps_known_wrong.csv, 76 of eight names) are listed under a heading of their own, and never as read and right. They are listed on the sixth build alone, told
             by its hashes, where each must hold the very count that was listed. On any other table each must be what ruling J makes it, the balance sheet's count or blank,
             and one that is still wrong fails the check; CZR's one month is left as it is and stays listed. So must the 6 months ruling O put right
             (market_caps_known_wrong_by_o.csv, Genworth and Dollar Tree; added 28 Dec 2026), which the average alone does not flag.
             PASSES where no flagged month is left beside those listed, every row fits, every known month is as it must be, and the plants are seen
  close      the close beside another pull of the same day (raw/alpaca/raw_and_split, Phase 0's, from 10 Nov 2020). PASSES where no close is more than 0.1%
             off. A name or a day with nothing beside it is counted, not passed
  filings    whose company number each row has, held to what the lab's lists were not made from, by the sixth check of the filed figures
             (filed_check_right_company, its screen and its record of what was read) put to this table's numbers. The member months a ruling already
             gives another company in the filed figures (filed_for_rulings.csv) are left out and counted. Of what was not read before, the cases that say who a company IS
             (the ticker lists, the names, the press releases, today's numbers) are ALL written out (the owner's ruling G, 26 Dec 2026: the first 200 were, before), and
             each is read once and let through by market_caps_filings_read.csv: its name, company number and months, with the filing. A new month or another
             number is flagged again. The other lists speak of gaps between reports, which this table does not carry filings across, and are counted alone.
             PASSES where no such case is left, every row fits, and the plants are seen

THE PLANTS, made again at every run, in memory and never in a file.
  average    in every member month with an average beside it, one at a time: the count in use a thousand times too large, and a thousand times too small. Each must be flagged
             and not let through, unless the average is itself about a thousand times off the same way and hides it: those are named. Counted and deciding nothing: every
             count the company filed a thousand times too large (told by its earnings alone), and the count of the next name in the alphabet, another company's filings: this
             check sees that one only where the two are not of a size
  filings    another company's filings: (1) each of the red team's eight names is handed the number its ticker has today, in every month; (2) each of the eight, and each name
             market_caps_filings_read.csv lets through, is handed the next name's number. Every name must be told. A count at another scale is not this check's to see: it reads
             no count
A failure is brought to the owner, but for a case where the lab's figure is right and the filing that shows it is named (ruling H): that one is read and recorded.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.market_caps_checks rebuild|average|close|filings [<ending>] [as=<name>]
where the ending names a table not in use yet (build6); with none, the table in use. as= gives the result a name of its own
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import date, timedelta
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
INDEXES = ("sp500", "sp400")
BAND = (0.8, 1.25)
SCALES = (1e3, 1e6, 1e-3, 1e-6)
OTHERS_WITHIN, OTHERS_AT_LEAST = 400, 3                                                        # days either side of the count's own; how many it takes
CLOSE_OFF = 0.001
WHO_IT_IS = ("SEC's ticker list: ", "name: ", "press release: ", "today's number: ")          # the lists of the sixth check that say who a company is
AVERAGE_READ, FILINGS_READ = HERE / "market_caps_average_read.csv", HERE / "market_caps_filings_read.csv"
MONTHS_OF_A_ROW = ("index", "key", "cik", "first_as_of", "last_as_of", "months")
SHOWN_BY = ("cause", "form", "filed", "accession", "evidence")
AVERAGE_FIELDS, FILINGS_FIELDS = (*MONTHS_OF_A_ROW, "ratio_from", "ratio_to", *SHOWN_BY), (*MONTHS_OF_A_ROW, *SHOWN_BY)
KNOWN_WRONG, KNOWN_BY_O = HERE / "market_caps_known_wrong.csv", HERE / "market_caps_known_wrong_by_o.csv"
KNOWN_FIELDS = (*MONTHS_OF_A_ROW, "wrong_count", "seventh_build", "form", "filed", "accession", "what_is_wrong")
BLANK, AS_IT_IS, SAME_COUNT = "blank", "as it is", 0.001
SIXTH_BUILD = {"sp500": "dc8c674437e1bcf93e27d3d84045d232c9ce79a3b74249b35246346c5eea3980", "sp400": "7612f111958fa9437194f209790bb24de28f2e9fbb6b32ee55596a02f6d1a797"}
INCOMES, PER_SHARE =("NetIncomeLossAvailableToCommonStockholdersBasic", "NetIncomeLoss"), ("EarningsPerShareBasic", "EarningsPerShareBasicAndDiluted")


def says_who(case: tuple) -> bool:
    return case[0].startswith(WHO_IT_IS)


def in_band(ratio: float) -> bool:
    return BAND[0] <= ratio <= BAND[1]


def scale_of(ratio: float) -> float | None:
    """The thousand or the million two counts are apart, within the check's own band once that is taken out; None where they are not."""
    return next((scale for scale in SCALES if in_band(ratio / scale)), None)


def in_line(count: float, others: list[float]) -> bool:
    """Whether a count is within the band of the middle one of the company's other filed counts. Fewer than three of them cannot say it."""
    return len(others) >= OTHERS_AT_LEAST and in_band(count / median(others))


def sides_with_the_average(by_earnings: float | None, count: float, average: float) -> bool:
    """Whether the count that net income and earnings per share give is no nearer to the lab's count than to the average: halfway does not clear the lab's.
    False where neither is filed."""
    return by_earnings is not None and abs(math.log(by_earnings / average)) <= abs(math.log(by_earnings / count)) + 1e-9


def another_scale(month: dict) -> bool:
    """Whether a flagged month passes as another scale: the average, and not the lab's count, is the one at fault."""
    return (scale_of(month["ratio"]) is not None and in_line(month["shares"], month["others"])
            and not sides_with_the_average(month["by_earnings"], month["shares"], month["average"]))


def implied_by_earnings(companyfacts: dict, average: dict) -> float | None:
    """Net income over earnings per share for the average's own quarter, each as first filed. None where one is not filed, or either is zero."""
    end, start = average["on"].isoformat(), (average["on"] - timedelta(days=average["days"] - 1)).isoformat()

    def first(tags: tuple, unit: str) -> float | None:
        for tag in tags:
            rows = [fact for fact in ((((companyfacts.get("facts") or {}).get("us-gaap") or {}).get(tag) or {}).get("units") or {}).get(unit, [])
                    if fact.get("start") == start and fact.get("end") == end and fact.get("filed") and fact.get("val")]
            if rows:
                return float(min(rows, key=lambda fact: fact["filed"])["val"])
        return None

    income, each = first(INCOMES, "USD"), first(PER_SHARE, "USD/shares")
    return income / each if income and each and income / each > 0 else None


def read_rows(path: Path, fields: tuple) -> list[dict]:
    """A record of months read by a person: every field of every row filled in."""
    with open(path, encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    for row in rows:
        empty = [name for name in fields if not (row.get(name) or "").strip()]
        if empty:
            raise ValueError(f"{path.name}, {row.get('key')}: nothing under {', '.join(empty)}. A month let through names its filing and says why it is right")
    return rows


def opens(row: dict, place: dict) -> bool:
    """Whether a row of a record lets a member month through: its index, name and company number, its months, and, where the row has them, its ratios."""
    return (all(row[name] == place[name] for name in ("index", "key", "cik")) and row["first_as_of"] <= place["as_of"] <= row["last_as_of"]
            and ("ratio_from" not in row or float(row["ratio_from"]) * 0.999 <= place["ratio"] <= float(row["ratio_to"]) * 1.001))


def let_through(places: list[dict], rows: list[dict]) -> tuple[list[dict], list[dict]]:
    """(the places no row lets through, the rows that do not open exactly as many member months as they say)."""
    opened, left = defaultdict(set), []
    for place in places:
        at = next((n for n, row in enumerate(rows) if opens(row, place)), None)
        if at is None:
            left.append(place)
        else:
            opened[at].add(place["as_of"])
    return left, [{**{name: row[name] for name in ("index", "key", "first_as_of", "last_as_of")}, "months": int(row["months"]), "found": len(opened[n])}
                  for n, row in enumerate(rows) if len(opened[n]) != int(row["months"])]


def is_the_sixth(hashes: dict) -> bool:
    """Whether the table being checked is the sixth build, by its two files' hashes: the known months are listed on that one alone."""
    return hashes == SIXTH_BUILD


def known_wrong(rows: list[dict], known: list[dict], *, sixth: bool) -> tuple[list[dict], list[dict]]:
    """(the member months to list as known to be wrong, those that are not as they must be). rows: the table's, {"index", "key", "cik", "as_of", "shares", "market_cap"}.

    On the sixth build each month must hold the very count that was listed. On any other table ruling J has been carried out: a month holds the count it names, or no market
    cap where it says blank, and only a month left "as it is" may still hold the old one."""
    listed, bad = [], []
    for one in known:
        some = [row for row in rows if opens(one, row)]
        for row in some:
            def holds(count: str, row=row) -> bool:
                return row["market_cap"] is not None and abs(row["shares"] / float(count) - 1) <= SAME_COUNT

            told = {**{name: row[name] for name in ("index", "key", "cik", "as_of", "shares")}, "seventh_build": one["seventh_build"]}
            if sixth or one["seventh_build"] == AS_IT_IS:
                (listed if holds(one["wrong_count"]) else bad).append(told)
            elif not (row["market_cap"] is None if one["seventh_build"] == BLANK else holds(one["seventh_build"])):
                bad.append(told)
        if len(some) != int(one["months"]):
            bad.append({**{name: one[name] for name in MONTHS_OF_A_ROW}, "found": len(some)})
    return listed, bad


def place_of(case: tuple) -> dict:
    """The member month a case of the sixth check speaks of. A press release has the day it was released, and today's number no day."""
    if case[0].startswith("press release: "):
        return {"index": "a release", "key": case[3], "as_of": case[1], "cik": case[4]}
    if case[0].startswith("today's number: "):
        return {"index": case[1], "key": case[2], "as_of": "today", "cik": case[3]}
    return {"index": case[1], "key": case[2], "as_of": case[3], "cik": case[4]}


def closes_off(pairs: list[tuple]) -> list[tuple]:
    """The rows whose close is more than 0.1% from the other pull's. pairs: [(what, the table's close, the other's)]."""
    return [pair for pair in pairs if abs(pair[1] / pair[2] - 1) > CLOSE_OFF]


def table(index: str, ending: str):
    import pandas as pd

    from research.lab import paths

    return pd.read_parquet(paths.must_exist(paths.panels("phase1", f"universe_{index}{ending}.parquet")))


def _made_again(keys: tuple) -> dict:
    from research.workstreams.phase_2.market_caps_table_changes import ReadOnce, _rows

    with ReadOnce() as build:
        return {index: _rows(frame) for index, frame in build.frames(keys=set(keys))[0].items()}


def rebuild(ending: str) -> tuple[bool, dict]:
    from research.workstreams.phase_2.market_caps_table_changes import WORKERS, _offline, _rows, differs, in_groups

    held = {index: _rows(table(index, ending)) for index in INDEXES}
    again: dict = {index: {} for index in INDEXES}
    with ProcessPoolExecutor(WORKERS, initializer=_offline) as pool:
        for group in pool.map(_made_again, in_groups({key for rows in held.values() for _, key in rows})):
            for index, rows in group.items():
                again[index].update(rows)
    got = {index: {"rows": len(held[index]), "rows_on_one_side_alone": len(set(again[index]) ^ set(held[index])),
                   "columns_that_differ": dict(Counter(name for place in set(again[index]) & set(held[index]) for name in differs(held[index][place], again[index][place])))}
           for index in INDEXES}
    return all(not one["columns_that_differ"] and not one["rows_on_one_side_alone"] for one in got.values()), got


def _facts(cik: str) -> dict | None:
    from research.lab import paths
    from research.lab0 import edgar_raw

    return next((edgar_raw.read_json(path) for path in (paths.raw(folder, "companyfacts") / f"CIK{cik}.json.gz" for folder in ("edgar", "edgar_phase1")) if path.is_file()), None)


class Company:
    """What one company filed of its share count, kept small: its averages, its counts, and what its earnings per share say of each average's quarter."""

    def __init__(self, cik: str):
        from research.lab import market_cap, share_classes

        whole = _facts(cik)
        self.averages = share_classes.quarters_average(whole) if whole else []
        self.counts = [(source, count) for source, series in (market_cap.counts_from(whole).items() if whole else ()) for count in series if count["value"] > 0]
        self.by_earnings = {(one["on"], one["filed"]): implied_by_earnings(whole, one) for one in self.averages}


def beside(row: dict, company: Company, splits: list) -> dict | None:
    """A member month's count beside the average, both on the as-of day's share basis, with what decides which is at fault; None with no average in age."""
    from research.lab import market_cap, share_classes, share_counts
    from research.lab0.splits import factor_between

    as_of = row["date"]
    average = share_counts.as_of(company.averages, as_of, share_classes.AVERAGE_MAX_AGE_DAYS)
    if average is None:
        return None
    since = market_cap.split_scaling(average, market_cap.count_before(average, company.averages), splits, as_of)["factor"]
    others = [count["value"] * (factor_between(splits, count["on"], as_of) if count["on"] <= as_of else 1 / factor_between(splits, as_of, count["on"]))
              for source, count in company.counts if abs((count["on"] - row["share_count_on"]).days) <= OTHERS_WITHIN and (source, count["on"]) != (row["share_count_source"], row["share_count_on"])]
    earned = company.by_earnings[(average["on"], average["filed"])]
    value = average["value"] * since
    return {"index": row["universe"], "key": row["ticker"], "cik": row["cik"], "as_of": as_of.isoformat(), "ratio": row["shares"] / value, "shares": row["shares"], "average": value,
            "others": others, "by_earnings": earned * since if earned else None, "count_on": row["share_count_on"], "source": row["share_count_source"], "average_on": average["on"],
            "average_filed": average["filed"]}


def planted_counts(month: dict, next_shares: float | None) -> dict:
    """The month with each wrong count in turn."""
    def with_count(shares: float, others=month["others"]) -> dict:
        return {**month, "shares": shares, "ratio": shares / month["average"], "others": others}

    out = {"a thousand times too large": with_count(month["shares"] * 1e3), "a thousand times too small": with_count(month["shares"] / 1e3),
           "every count filed a thousand times too large": with_count(month["shares"] * 1e3, [other * 1e3 for other in month["others"]])}
    return out if next_shares is None else {**out, "the next name's count": with_count(next_shares)}


def is_caught(month: dict, rows: list[dict]) -> bool:
    return not in_band(month["ratio"]) and not another_scale(month) and not any(opens(row, month) for row in rows)


MUST_BE_CAUGHT = ("a thousand times too large", "a thousand times too small")


def to_read(months: list[dict], splits_of: dict) -> list[dict]:
    """The flagged months of one name with one count and one average, in a line each, with the filings to read them by."""
    from engine.data_sources import edgar_fundamentals as engine
    from research.lab import deals, share_classes
    from research.lab0.splits import factor_between

    groups, out, last = defaultdict(list), [], (None, None, None)
    for month in months:
        groups[tuple(month[name] for name in ("cik", "index", "key", "count_on", "source", "average_on"))].append(month)
    for (cik, index, key, on, source, average_on), some in sorted(groups.items(), key=str):
        if last[0] != cik:
            last = (cik, _facts(cik), deals.on_disk(cik))
        whole, filed_deals = last[1], last[2]

        def filing(tags, end: date, filed_by: str) -> dict | None:
            found = [fact for taxonomy, tag in tags for fact in ((((whole.get("facts") or {}).get(taxonomy) or {}).get(tag) or {}).get("units") or {}).get("shares", [])
                     if fact.get("end") == end.isoformat() and fact["filed"] <= filed_by]
            return {name: max(found, key=lambda fact: fact["filed"])[name] for name in ("val", "form", "filed", "accn")} if found else None

        first, splits = some[0], splits_of[key]
        basis = date.fromisoformat(first["as_of"])
        tags = [("dei", "EntityCommonStockSharesOutstanding")] if source == "cover page" else [("us-gaap", tag) for tag in engine.METRIC_SPEC["shares"][0]]
        after = next((one for one in share_classes.quarters_average(whole) if one["on"] - timedelta(days=one["days"] - 1) >= on), None)
        put = None if after is None else after["value"] * (1 / factor_between(splits, basis, after["on"]) if after["on"] > basis else factor_between(splits, after["on"], basis))
        out.append({"index": index, "key": key, "cik": cik, "first_as_of": first["as_of"], "last_as_of": some[-1]["as_of"], "months": len(some),
                    "ratio_from": round(min(one["ratio"] for one in some), 5), "ratio_to": round(max(one["ratio"] for one in some), 5), "shares": first["shares"], "count_on": on, "source": source,
                    "count_filing": filing(tags, on, some[-1]["as_of"]), "average": first["average"], "average_on": average_on,
                    "average_filing": filing([("us-gaap", "WeightedAverageNumberOfSharesOutstandingBasic")], average_on, some[-1]["as_of"]),
                    "middle_of_the_other_counts": median(first["others"]) if first["others"] else None, "other_counts": len(first["others"]), "by_earnings": first["by_earnings"],
                    "first_whole_quarter_after_the_count": None if after is None else {
                        "ends": after["on"], "filed": after["filed"], "average": put, "the_count_over_it": round(first["shares"] / put, 5),
                        "filing": filing([("us-gaap", "WeightedAverageNumberOfSharesOutstandingBasic")], after["on"], after["filed"].isoformat())},
                    "deals_reported_from_the_averages_quarter_to_the_count": [day for day in (filed_deals or {"deals": []})["deals"] if average_on - timedelta(days=100) <= day <= on + timedelta(days=10)]})
    return sorted(out, key=lambda one: (one["index"], one["key"], one["first_as_of"]))


def set_beside(ordinary: list[dict]) -> dict:
    """Some companies' member months set beside their averages: a job for a worker. {"none", "plants", "hidden"} by index, and the months outside the band."""
    from research.lab import prices

    files, companies, splits_of, rows = prices.default_files(), {}, {}, read_rows(AVERAGE_READ, AVERAGE_FIELDS)
    counted, plants, outside, hidden = defaultdict(Counter), defaultdict(Counter), [], []
    for row in ordinary:
        index, key, cik = row["universe"], row["ticker"], row["cik"]
        if cik not in companies:
            companies = {cik: Company(cik)}                                        # the rows come company by company: one is held at a time
        if key not in splits_of:
            splits_of[key] = prices.share_splits(key, files)
        month = beside(row, companies[cik], splits_of[key])
        counted[index]["none" if month is None else "beside"] += 1
        if month is None:
            continue
        if not in_band(month["ratio"]):
            outside.append(month)
        own_rows = [one for one in rows if one["index"] == index and one["key"] == key]
        for name, planted in planted_counts(month, row["next_shares"]).items():
            caught = is_caught(planted, own_rows)
            plants[(index, name)]["planted"] += 1
            plants[(index, name)]["caught"] += caught
            if name in MUST_BE_CAUGHT and not caught:
                hidden.append({"index": index, "plant": name, "key": key, "as_of": month["as_of"], "the average hides it": in_band(planted["ratio"]) and scale_of(month["ratio"]) is not None})
    return {"counted": dict(counted), "plants": dict(plants), "outside": outside, "hidden": hidden}


def _to_read(months: list[dict]) -> list[dict]:
    from research.lab import prices

    files = prices.default_files()
    return to_read(months, {key: prices.share_splits(key, files) for key in {one["key"] for one in months}})


def by_company(rows: list[dict], parts: int) -> list[list[dict]]:
    """The rows in so many parts of about one size, no company in two of them, and each part company by company."""
    of = defaultdict(list)
    for row in rows:
        of[row["cik"]].append(row)
    out: list[list[dict]] = [[] for _ in range(parts)]
    for cik in sorted(of, key=lambda cik: (-len(of[cik]), cik)):
        min(out, key=len).extend(of[cik])
    return [part for part in out if part]


def average(ending: str) -> tuple[bool, dict]:
    from research.lab import market_cap, paths
    from research.workstreams.phase_2.market_caps_table_changes import WORKERS, _offline

    rows, ordinary, places = read_rows(AVERAGE_READ, AVERAGE_FIELDS), [], []
    hashes = {index: hashlib.sha256(paths.panels("phase1", f"universe_{index}{ending}.parquet").read_bytes()).hexdigest() for index in INDEXES}
    for index in INDEXES:
        whole = table(index, ending).to_dict("records")
        places += [{"index": index, "key": row["ticker"], "cik": row["cik"], "as_of": row["date"].isoformat(), "shares": row["shares"],
                    "market_cap": None if row["market_cap"] != row["market_cap"] else row["market_cap"]} for row in whole]
        some = [row for row in whole if row["market_cap"] is not None and row["market_cap"] == row["market_cap"] and row["share_count_source"] in market_cap.SOURCES]
        some.sort(key=lambda row: (row["date"], row["ticker"]))
        for row, other in zip(some, [*some[1:], None]):
            row["next_shares"] = other["shares"] if other is not None and other["date"] == row["date"] else None
        ordinary += some
    with ProcessPoolExecutor(WORKERS, initializer=_offline) as pool:
        done = list(pool.map(set_beside, by_company(ordinary, WORKERS * 4)))
        outside = sorted((month for one in done for month in one["outside"]), key=lambda month: (month["index"], month["key"], month["as_of"]))
        scale = [month for month in outside if another_scale(month)]
        flagged = [month for month in outside if not another_scale(month)]
        left, misfits = let_through(flagged, rows)
        by_o = [] if is_the_sixth(hashes) else read_rows(KNOWN_BY_O, KNOWN_FIELDS)
        listed, not_as_ruled = known_wrong(places, read_rows(KNOWN_WRONG, KNOWN_FIELDS) + by_o, sixth=is_the_sixth(hashes))
        known, not_read = {(one["index"], one["key"], one["as_of"]) for one in listed}, {id(one) for one in left}
        let = [one for one in flagged if id(one) not in not_read]
        left = [one for one in left if (one["index"], one["key"], one["as_of"]) not in known]
        lines = sorted((line for some in pool.map(_to_read, by_company(left, WORKERS)) for line in some), key=lambda one: (one["index"], one["key"], one["first_as_of"]))
    hidden, out = [one for part in done for one in part["hidden"]], {}
    for index in INDEXES:
        def of(months: list[dict], index=index) -> list[dict]:
            return [one for one in months if one["index"] == index]

        plants = defaultdict(Counter)
        for part in done:
            for (where, name), counted in part["plants"].items():
                if where == index:
                    plants[name].update(counted)
        counted = sum((part["counted"].get(index, Counter()) for part in done), Counter())
        out[index] = {"member_months_beside_an_average": counted["beside"], "with_none_to_set_beside": counted["none"], "passed_as_another_scale": len(of(scale)),
                      "passed_as_another_scale_by_name": dict(sorted(Counter(one["key"] for one in of(scale)).items())), "of_them_with_no_earnings_to_ask": sum(one["by_earnings"] is None for one in of(scale)),
                      "flagged": len(of(flagged)), "flagged_by_name": dict(sorted(Counter(one["key"] for one in of(flagged)).items())), "let_through_as_read": len(of(let)), "left": len(of(left)),
                      "plants": {name: dict(counted) for name, counted in plants.items()},
                      "plants_not_caught": {"hidden_by_an_average_at_another_scale": dict(Counter(one["key"] for one in of(hidden) if one["the average hides it"])),
                                            "for_another_reason": [one for one in of(hidden) if not one["the average hides it"]]}}
    out["known to be wrong, for the seventh build"] = {"the table is the sixth build": is_the_sixth(hashes), "member_months": len(listed), "in_the_test_window": sum(one["as_of"] <= "2024-04-30" for one in listed),
                                                       "by_name": dict(Counter(one["key"] for one in listed)), "flagged_by_this_check": len(known & {(one["index"], one["key"], one["as_of"]) for one in flagged}),
                                                       "every_month": listed}
    out["known_months_not_as_they_must_be"] = not_as_ruled
    out["rows_that_do_not_fit"], out["to_read"] = misfits, lines
    return not misfits and not not_as_ruled and all(not out[index]["left"] and not out[index]["plants_not_caught"]["for_another_reason"] and out[index]["member_months_beside_an_average"] for index in INDEXES), out


def close(ending: str) -> tuple[bool, dict]:
    from research.lab import paths
    from research.lab0 import past_prices

    other, out = {}, {}
    for index in INDEXES:
        pairs, nothing = [], Counter()
        for row in table(index, ending).to_dict("records"):
            if row["close"] is None or row["close"] != row["close"]:
                continue
            key = row["ticker"]
            if key not in other:
                path = paths.raw("alpaca", "raw_and_split") / f"{past_prices.file_stem(key)}.json"
                other[key] = {bar[0]: bar[1] for bar in json.loads(path.read_text(encoding="utf-8"))["rows"]} if path.is_file() else None
            beside_it = None if other[key] is None else other[key].get(row["price_day"].isoformat())
            if beside_it:
                pairs.append((f"{row['date']} {key}", row["close"], beside_it))
            else:
                nothing["no file for the name" if other[key] is None else "before the pull's first bar" if row["price_day"] < date(2020, 11, 10) else "no bar that day"] += 1
        out[index] = {"closes_beside_another_pull": len(pairs), "with_nothing_beside": dict(nothing), "more_than_a_tenth_of_a_percent_off": closes_off(pairs)}
    return all(not one["more_than_a_tenth_of_a_percent_off"] and one["closes_beside_another_pull"] for one in out.values()), out


def filings(ending: str) -> tuple[bool, dict]:
    from research.lab import company_numbers, feature_tables
    from research.workstreams.phase_2 import filed_check_right_company as sixth

    rulings = company_numbers.read_filed_for_rulings(feature_tables.FILED_FOR_RULINGS)
    numbers, ruled = {}, 0
    for index in INDEXES:
        numbers[index] = {}
        for as_of, key, cik in table(index, ending)[["date", "ticker", "cik"]].itertuples(index=False):
            if company_numbers.ruling_on(key, as_of, rulings) is not None:
                ruled += 1
            elif isinstance(cik, str):
                numbers[index][(as_of.isoformat(), key)] = cik
    beside_it, rows = sixth.sources(), read_rows(FILINGS_READ, FILINGS_FIELDS)
    beside_it.calendar = calendar = sorted({day for held in numbers.values() for day, _ in held})
    read, since = sixth.cases_of(json.loads(sixth.READ_THEN.read_text(encoding="utf-8")), calendar), sixth.read_since(sixth.READ_SINCE)

    def told(held: dict) -> tuple[dict, set, list]:
        """(the screen's lists, today's cases, those not read before) for a table of company numbers."""
        lists = sixth.screen(held, held, beside_it)                        # each row's own company number is all the filings it is handed
        now = sixth.cases_of(lists, calendar)
        return lists, now, sixth.unread(now, read, rulings, calendar, since)

    lists, now, new = told(numbers)
    who = [{**place_of(case), "case": case[0]} for case in new if says_who(case)]
    left, misfits = let_through(who, rows)

    today = {(index, key): numbers[index][(day, key)] for index in INDEXES for day, key in sorted(numbers[index])}          # the last number each name has in the table
    eight = sorted({(job["index"], job["key"]) for job in json.loads(sixth.PLANTED_THEN.read_text(encoding="utf-8"))["jobs"] if job["plant"] == "another company"})
    means_today = _numbers_today()
    plants = []
    for what, names in (("the number its ticker has today", eight), ("the next name's number", sorted({*eight, *((row["index"], row["key"]) for row in rows if row["index"] in INDEXES)}))):
        for index, key in names:
            of_index = sorted(name for place, name in today if place == index)
            at = of_index.index(key)
            following = next(today[(index, name)] for name in of_index[at + 1:] + of_index[:at] if today[(index, name)] != today[(index, key)])
            own = {place: number for place, number in numbers[index].items() if place[1] == key}
            handed = {place: means_today.get(key) if names is eight else following for place in own}
            moved = [place for place in own if handed[place] and handed[place] != own[place]]
            if not moved:
                plants.append({"plant": what, "index": index, "key": key, "months_handed_another_number": 0, "seen": None})
                continue
            cases = [{**place_of(case), "case": case[0]} for case in told({index: {place: number for place, number in handed.items() if number}})[2] if says_who(case)]
            still, _ = let_through(cases, rows)
            plants.append({"plant": what, "index": index, "key": key, "months_handed_another_number": len(moved),
                           "months_told": len({one["as_of"] for one in still if (one["as_of"], key) in set(moved)}), "seen": bool(still)})
    good = not left and not misfits and all(one["seen"] for one in plants if one["seen"] is not None) and any(one["seen"] for one in plants)
    names = {(one["index"], one["key"]) for one in left}
    return good, {"member_months": {index: len(held) for index, held in numbers.items()}, "left_out_as_ruled": ruled, "cases_today": dict(Counter(str(case[0]) for case in now)),
                  "not_read_before": dict(Counter(str(case[0]) for case in new)), "of_them_who_a_company_is": len(who), "let_through_as_read": len(who) - len(left),
                  "left": len(left), "left_by_name": dict(Counter(f"{one['index']} {one['key']} {one['cik']}" for one in left)), "every_case_left": left, "rows_that_do_not_fit": misfits,
                  "as_the_screen_names_them": [{"what": what, **row} for what, some in lists["3_names"].items() for row in some if (row["index"], row["key"]) in names], "plants": plants}


def _numbers_today() -> dict[str, str]:
    """{key: the company number its ticker has today}, from the lab's own list."""
    sys.path.insert(0, str(HERE.parent / "phase-1"))
    import share_counts_cover as cover

    return cover.company_numbers()[0]


CHECKS = {"rebuild": rebuild, "average": average, "close": close, "filings": filings}


def asked(words: list[str]) -> tuple[str, str, Path]:
    """(the check, the table's ending, where its result goes) from the words after the script's name."""
    from research.workstreams.phase_2.market_caps_deals import result_path

    if not words or words[0] not in CHECKS:
        raise SystemExit(f"one of {', '.join(CHECKS)}")
    endings, named = [word for word in words[1:] if not word.startswith("as=")], [word for word in words[1:] if word.startswith("as=")]
    if len(endings) > 1:
        raise SystemExit("one ending at most")
    ending = "".join(f"_{word}" for word in endings)
    return words[0], ending, result_path(named, HERE / "results" / f"market_caps_check_{words[0]}{ending}.json")


def main() -> None:
    from research.lab import engine_pin, paths, results
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    name, ending, path = asked(sys.argv[1:])
    if path.exists():
        raise SystemExit(f"{path.name} is there already: a second run takes a name of its own (as=<name>)")
    good, found = CHECKS[name](ending)
    out = {"what_it_is": __doc__, "run": engine_pin.stamp(), "check": name, "table": f"universe_<index>{ending}.parquet", "passes": good, "found": found}
    guard.assert_scratch(paths.scratch_db())
    print(results.write_new(path, out, default=str).name, "PASSES" if good else "DOES NOT PASS")
    print(json.dumps({word: value for word, value in found.items() if word not in ("to_read", "every_case_left", "as_the_screen_names_them")}, default=str)[:3000])


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
