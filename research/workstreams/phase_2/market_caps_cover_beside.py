"""
THE COVER COUNT BESIDE THE SAME REPORT'S OWN BALANCE SHEET (the owner's ruling L, 26 Dec 2026: "measure and change nothing: for every member month on a cover count,
compare it with the same report's own balance sheet count, on the files on disk. Commit the method first"). This text is the method, committed before the first run.
It changes no table, reads no price and no return, and makes no call. The list it gives waits for rulings in the returns session, before the seventh build.

THE MONTHS. Every row of the universe table in use whose share count comes from a cover page, both indexes. All of them are counted; those that do have a market cap are
counted by themselves too. The test window ends with the as-of day of 30 Apr 2024, as in the other scripts on the market caps.

THE REPORT is the one whose value stood on the as-of day: of the facts under EntityCommonStockSharesOutstanding for the count's own day, the first filed, or an amendment's
from the day it was filed, as the lab reads them.

ITS BALANCE SHEET COUNT is the fact under CommonStockSharesOutstanding (us-gaap) with the same accession number and the latest day, since a report repeats older days.
  - A report with no such fact, or a zero, is NOT COMPARED, and counted.
  - Where the report's balance sheet (total assets, or total liabilities and equity) has a later day than its latest count, the count is an older day's and not this
    report's own: NOT COMPARED, and counted.
  - Two values for the one day: the one nearer the cover's is taken, and such reports are counted.

HOW FAR APART. The cover's count over the balance sheet's, less one; "over 5%" is over 5% either way. The two days are some weeks apart, so a sale of shares, a buyback or a
deal between them is a real difference and no fault. Where a split falls between the balance sheet's day and the filing day either count may stand on the new basis or the old:
of the three ways the one nearest to no difference is used. Months where the two are about a thousand or a million times apart (within 0.8 to 1.25 once that is out)
are counted by themselves as well.

WHICH LOOKS RIGHT, for a report over 10%, from what the company filed and nothing else. "Within 5% of it, and nearer to it than to the other" is what taking a side means.
  1. The report's own shares issued and treasury shares, for the balance sheet's day. The cover within 0.1% of the shares issued, with the balance sheet's count within 1% of
     issued less treasury: the balance sheet looks right. The balance sheet's count within 0.1% of the shares issued, with the cover within 5% of issued less treasury: the
     cover does. Where this speaks it decides.
  2. The average of the first whole quarter that begins on or after the cover's day, and the next report's balance sheet count (the same tag, the first day after the
     cover's), each ending within 250 days of it and put on the cover's share basis. One of them on a side, or both on the same: that side. One on each: cannot say.
  3. A balance sheet that only 2 speaks for becomes "cannot say" where others hold 5% or more of the equity (MinorityInterest over the whole equity, same report and day): the
     balance sheet and the average may then both be of one class of share out of two.
  4. Otherwise: cannot say. "Looks right" is what the figures say. It is no reading of a filing's text, and rules nothing.

HELD TO WHAT WAS READ BY HAND. For each of the known months whose balance sheet count ruling J names (market_caps_known_wrong.csv: CPAY, GXO, JBHT and PCG) the method must find
that very count. If one differs nothing is written.

THE LIST. A line for each name and report over 10%, with its months, both counts and what was read beside them, and whether it is one of ruling J's. Permian's eight months of
ruling N are listed by themselves, whatever their difference.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.market_caps_cover_beside [as=<name>]
"""
from __future__ import annotations

import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import date, timedelta
from pathlib import Path

from research.workstreams.phase_2 import market_caps_checks as checks

RESULT = checks.HERE / "results" / "market_caps_cover_beside.json"
COVER, SHEET, UNSAID = "cover", "balance sheet", "cannot say"
NO_COUNT, OLDER_DAY = "the report has no count under the balance sheet's tag", "its latest count is of a day before its balance sheet's"
NO_REPORT = "the report of the cover count was not found"
LINES = (0.05, 0.10, 0.25)
LISTED_OVER = 0.10
SIDE_WITHIN, SAME, NET_WITHIN, OTHERS_HOLD, LATER_WITHIN = 0.05, 0.001, 0.01, 0.05, 250
WINDOW_END = "2024-04-30"
OUTSTANDING = "CommonStockSharesOutstanding"
SHEET_DAY = ("Assets", "LiabilitiesAndStockholdersEquity")
WHOLE_EQUITY, OTHERS = "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest", "MinorityInterest"
DOLLARS = (*SHEET_DAY, WHOLE_EQUITY, OTHERS)
MARK = "not confirmed in a filing"                       # ruling N's, in market_caps_average_read.csv


def _facts_of(companyfacts: dict, tag: str) -> list[dict]:
    node = ((companyfacts.get("facts") or {}).get("us-gaap") or {}).get(tag) or {}
    return [fact for fact in (node.get("units") or {}).get("USD" if tag in DOLLARS else "shares", []) if fact.get("end") and fact.get("val") is not None and "start" not in fact]


def _of_the_report(companyfacts: dict, tag: str, accn: str, day: date) -> float | None:
    """What one report files under a tag for one day; None where it files nothing, or two values."""
    found = {float(fact["val"]) for fact in _facts_of(companyfacts, tag) if fact.get("accn") == accn and fact["end"] == day.isoformat()}
    return found.pop() if len(found) == 1 else None


def cover_in_use(companyfacts: dict, on: date, as_of: date) -> dict | None:
    """The cover-page fact of the day `on` whose value stood on `as_of`, as the lab reads it."""
    from research.lab import share_counts

    some = [fact for fact in share_counts._rows(companyfacts, "dei", "EntityCommonStockSharesOutstanding") if fact["end"] == on.isoformat()]
    stood = [fact for fact in share_counts._as_filed(some, share_counts.RULINGS) if fact["filed"] <= as_of.isoformat()]
    return stood[-1] if stood else None


def balance_sheet(companyfacts: dict, accn: str, cover: float) -> dict:
    """The report's own balance sheet count: {"on", "value", "values", "why_not"}."""
    def none(why: str) -> dict:
        return {"on": None, "value": None, "values": 0, "why_not": why}

    own = [fact for fact in _facts_of(companyfacts, OUTSTANDING) if fact.get("accn") == accn and fact["val"] > 0]
    if not own:
        return none(NO_COUNT)
    day = max(fact["end"] for fact in own)
    if any(fact["end"] > day for tag in SHEET_DAY for fact in _facts_of(companyfacts, tag) if fact.get("accn") == accn):
        return none(OLDER_DAY)
    values = {float(fact["val"]) for fact in own if fact["end"] == day}
    return {"on": date.fromisoformat(day), "value": min(values, key=lambda value: _far(cover / value)), "values": len(values), "why_not": None}


def _far(ratio_: float) -> float:
    return max(ratio_, 1 / ratio_)


def ratio(cover: float, sheet: float, split: float) -> float:
    """The cover's count over the balance sheet's, on one share basis. split: the factor of the splits between the balance sheet's day and the filing day."""
    return min((cover / sheet / basis for basis in (1.0, split, 1 / split)), key=_far)


def lines_over(ratio_: float) -> list[float]:
    return [line for line in LINES if abs(ratio_ - 1) > line + 1e-9]


def another_scale(ratio_: float) -> bool:
    return checks.scale_of(ratio_) is not None


def sides(later: float | None, cover: float, sheet: float) -> str | None:
    """Which of the two a later figure is within 5% of, the nearer where it is within 5% of both; None where of neither."""
    if not later:
        return None
    far, side = min((_far(later / cover), COVER), (_far(later / sheet), SHEET))
    return side if far <= 1 + SIDE_WITHIN else None


def by_issued(cover: float, sheet: float, *, issued: float | None, treasury: float | None) -> str | None:
    """Which looks right by the report's own shares issued and treasury shares; None where they do not say."""
    if not issued or not treasury or issued <= treasury:
        return None
    net = issued - treasury
    if abs(cover / issued - 1) <= SAME and abs(sheet / net - 1) <= NET_WITHIN:
        return SHEET
    if abs(sheet / issued - 1) <= SAME and abs(cover / net - 1) <= SIDE_WITHIN:
        return COVER
    return None


def looks_right(issued: str | None, average: str | None, following: str | None, held_by_others: float | None) -> str:
    if issued:
        return issued
    said = {side for side in (average, following) if side}
    if len(said) != 1:
        return UNSAID
    side = said.pop()
    return UNSAID if side == SHEET and (held_by_others or 0) >= OTHERS_HOLD else side


def witnesses(companyfacts: dict, fact: dict, sheet: dict, splits: list, averages: list | None = None) -> dict:
    """What the company filed beside a cover's count and its report's balance sheet count, and which of the two that speaks for."""
    from research.lab import share_classes, share_counts
    from research.lab0.splits import factor_between

    on, cover = date.fromisoformat(fact["end"]), float(fact["val"])
    until = on + timedelta(days=LATER_WITHIN)

    def later(count: dict | None) -> dict | None:
        if count is None:
            return None
        value = count["value"] / factor_between(splits, on, count["on"])
        return {"on": count["on"], "filed": count["filed"], "value": value, "sides": sides(value, cover, sheet["value"])}

    own = {tag: _of_the_report(companyfacts, tag, fact["accn"], sheet["on"]) for tag in ("CommonStockSharesIssued", "TreasuryStockCommonShares", "TreasuryStockShares", OTHERS, WHOLE_EQUITY)}
    treasury = own["TreasuryStockCommonShares"] if own["TreasuryStockCommonShares"] is not None else own["TreasuryStockShares"]
    others = own[OTHERS] / own[WHOLE_EQUITY] if own[OTHERS] and own[WHOLE_EQUITY] and own[WHOLE_EQUITY] > 0 else None
    following = later(next((one for one in share_counts.point_series(companyfacts, "us-gaap", OUTSTANDING) if on < one["on"] <= until and one["value"] > 0), None))
    averages = share_classes.quarters_average(companyfacts) if averages is None else averages
    average = later(next((one for one in averages if one["on"] - timedelta(days=one["days"] - 1) >= on and one["on"] <= until), None))
    say = by_issued(cover, sheet["value"], issued=own["CommonStockSharesIssued"], treasury=treasury)
    return {"issued": own["CommonStockSharesIssued"], "treasury": treasury, "held_by_others": others, "by_issued": say, "next_whole_quarters_average": average, "next_balance_sheet": following,
            "looks_right": looks_right(say, average and average["sides"], following and following["sides"], others)}


def counted(months: list[dict]) -> dict:
    """The counts ruling L asks for, over every month and in the test window."""
    def of(some: list[dict]) -> dict:
        both = [one for one in some if one["ratio"] is not None]
        over = {line: [one for one in both if line in lines_over(one["ratio"])] for line in LINES}
        return {"on_a_cover_count": len(some), "compared": len(both), "not_compared": dict(Counter(one["why_not"] for one in some if one["ratio"] is None)),
                **{f"over_{round(line * 100)}_percent": len(over[line]) for line in LINES}, "names_over_10_percent": len({(one["index"], one["key"]) for one in over[LISTED_OVER]}),
                "of_them_a_thousand_or_a_million_times": sum(another_scale(one["ratio"]) for one in over[LISTED_OVER])}

    return {"every month": of(months), "in the test window": of([one for one in months if one["as_of"] <= WINDOW_END])}


def by_report(months: list[dict]) -> list[tuple[tuple, list[dict]]]:
    """The months over 10%, one group a name and report, each in the order of its days."""
    groups = defaultdict(list)
    for one in sorted(months, key=lambda one: one["as_of"]):
        if one["ratio"] is not None and LISTED_OVER in lines_over(one["ratio"]):
            groups[(one["index"], one["key"], one["cik"], one["accn"])].append(one)
    return sorted(groups.items(), key=lambda group: (group[0][0], group[0][1], group[1][0]["as_of"]))


def not_as_read(months: list[dict], known: list[dict]) -> list[dict]:
    """The rows of ruling J's list that name a balance sheet count, and where this method did not find that very count in every one of their months."""
    bad = []
    for row in known:
        if row["seventh_build"] in (checks.BLANK, checks.AS_IT_IS):
            continue
        some = [one for one in months if (one["index"], one["key"]) == (row["index"], row["key"]) and row["first_as_of"] <= one["as_of"] <= row["last_as_of"]]
        if len(some) != int(row["months"]) or any(one["balance_sheet"] != float(row["seventh_build"]) for one in some):
            bad.append({"key": row["key"], "first_as_of": row["first_as_of"], "read": row["seventh_build"], "found": sorted({str(one["balance_sheet"]) for one in some})})
    return bad


def set_beside(rows: list[dict]) -> list[dict]:
    """Some companies' member months, each cover's count beside its report's balance sheet: a job for a worker. What is read beside them is there where they are over 10% apart,
    or the month is one of ruling N's."""
    from research.lab import deals, prices, share_classes, share_counts
    from research.lab0.splits import factor_between

    files, splits_of, out, cik, reports = prices.default_files(), {}, [], None, {}
    for row in rows:
        if row["cik"] != cik:
            cik, reports = row["cik"], {}
            whole = checks._facts(cik)
            averages, filed_deals, covers = share_classes.quarters_average(whole), deals.on_disk(cik), share_counts.point_series(whole, "dei", "EntityCommonStockSharesOutstanding")
        key = row["key"]
        if key not in splits_of:
            splits_of[key] = prices.share_splits(key, files)
        month = {name: row[name] for name in ("index", "key", "cik", "as_of", "has_a_market_cap")}
        empty = {"accn": None, "ratio": None, "balance_sheet": None, "values": 0}
        fact = cover_in_use(whole, row["on"], date.fromisoformat(row["as_of"]))
        if fact is None:
            out.append({**month, **empty, "why_not": NO_REPORT})
            continue
        at = (key, fact["accn"], fact["end"])
        if at not in reports:
            sheet, cover = balance_sheet(whole, fact["accn"], float(fact["val"])), float(fact["val"])
            found = {"accn": fact["accn"], "form": fact["form"], "filed": fact["filed"], "cover_on": fact["end"], "cover": cover, "balance_sheet_on": sheet["on"], "balance_sheet": sheet["value"],
                     "values": sheet["values"], "why_not": sheet["why_not"], "ratio": None}
            if sheet["why_not"] is None:
                found["ratio"] = ratio(cover, sheet["value"], factor_between(splits_of[key], sheet["on"], date.fromisoformat(fact["filed"])))
                if row["ruling_n"] or LISTED_OVER in lines_over(found["ratio"]):
                    near = [one for one in covers if one["on"] != row["on"]]
                    found["beside"] = {**witnesses(whole, fact, sheet, splits_of[key], averages),
                                       "cover_before": next((one for one in reversed(near) if one["on"] < row["on"]), None), "cover_after": next((one for one in near if one["on"] > row["on"]), None),
                                       "deals_reported_between": [day for day in (filed_deals or {"deals": []})["deals"] if sheet["on"] < day <= date.fromisoformat(fact["filed"])]}
            reports[at] = found
        out.append({**month, **reports[at]})
    return out


def line_of(place: tuple, some: list[dict], known: list[dict]) -> dict:
    index, key, cik, accn = place
    first = some[0]
    ruled = any((one["index"], one["key"]) == (index, key) and one["first_as_of"] <= month["as_of"] <= one["last_as_of"] for one in known for month in some)
    return {"index": index, "key": key, "cik": cik, "months": [one["as_of"] for one in some], "in_the_test_window": sum(one["as_of"] <= WINDOW_END for one in some),
            "with_a_market_cap": sum(one["has_a_market_cap"] for one in some), **{name: first[name] for name in ("form", "filed", "accn", "cover_on", "cover", "balance_sheet_on", "balance_sheet")},
            "off_by": round(first["ratio"] - 1, 4) if first["ratio"] is not None else None, "ruling_j_has_it": ruled, **first.get("beside", {})}


def main() -> None:
    from research.lab import engine_pin, paths, results
    from research.lab0 import guard
    from research.workstreams.phase_2.market_caps_deals import result_path
    from research.workstreams.phase_2.market_caps_table_changes import WORKERS, _offline

    guard.use_scratch(paths.scratch_db())
    path = result_path(sys.argv[1:], RESULT)
    if path.exists():
        raise SystemExit(f"{path.name} is there already: a second run takes a name of its own (as=<name>)")
    known = checks.read_rows(checks.KNOWN_WRONG, checks.KNOWN_FIELDS)
    marked = [row for row in checks.read_rows(checks.AVERAGE_READ, checks.AVERAGE_FIELDS) if MARK in row["cause"]]
    rows, hashes = [], {}
    for index in checks.INDEXES:
        hashes[index] = checks.hashlib.sha256(paths.panels("phase1", f"universe_{index}.parquet").read_bytes()).hexdigest()
        for row in checks.table(index, "").to_dict("records"):
            if row["share_count_source"] == "cover page":
                as_of = row["date"].isoformat()
                rows.append({"index": index, "key": row["ticker"], "cik": row["cik"], "as_of": as_of, "on": row["share_count_on"], "has_a_market_cap": row["market_cap"] == row["market_cap"],
                             "ruling_n": any((one["index"], one["key"]) == (index, row["ticker"]) and one["first_as_of"] <= as_of <= one["last_as_of"] for one in marked)})
    if not checks.is_the_sixth(hashes):
        raise SystemExit("the table in use is not the sixth build")
    with ProcessPoolExecutor(WORKERS, initializer=_offline) as pool:
        months = [one for part in pool.map(set_beside, checks.by_company(rows, WORKERS * 4)) for one in part]
    bad = not_as_read(months, known)
    if bad or len(months) != len(rows):
        raise SystemExit(f"nothing is written: {len(months)} of {len(rows)} months, and the counts read by hand not found: {bad}")
    lines = [line_of(place, some, known) for place, some in by_report(months)]
    eight = defaultdict(list)
    for one in sorted((one for one in months for row in marked if (one["index"], one["key"]) == (row["index"], row["key"]) and row["first_as_of"] <= one["as_of"] <= row["last_as_of"]),
                      key=lambda one: one["as_of"]):
        eight[(one["index"], one["key"], one["cik"], one["accn"])].append(one)
    found = {"member_months": {"every index": counted(months), **{index: counted([one for one in months if one["index"] == index]) for index in checks.INDEXES}},
             "of_them_with_a_market_cap": counted([one for one in months if one["has_a_market_cap"]]),
             "months_with_two_values_for_the_day": sum(one["values"] > 1 for one in months),
             "looks_right_by_member_month": {side: sum(len(line["months"]) for line in lines if line["looks_right"] == side) for side in (COVER, SHEET, UNSAID)},
             "over_10_percent": lines, "permian_ruling_n": [line_of(place, some, known) for place, some in eight.items()]}
    guard.assert_scratch(paths.scratch_db())
    print("wrote", results.write_new(path, {"what_it_is": __doc__, "run": engine_pin.stamp(), "table": hashes, "found": found}, default=str).name)
    for name in ("member_months", "of_them_with_a_market_cap", "months_with_two_values_for_the_day", "looks_right_by_member_month"):
        print(name, found[name])
    print(len(lines), "lines of", len({(line["index"], line["key"]) for line in lines}), "names")


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
