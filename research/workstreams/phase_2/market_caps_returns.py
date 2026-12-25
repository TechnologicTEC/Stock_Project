"""
THE RETURNS BEHIND THREE FINDINGS OF THE MARKET CAP REVIEW, and whether any other name has a split missing in the same way (25 Dec 2026).
Written and committed before it is run. NOTHING IS CHANGED: no price, list or table. No call is made and no feature is read.

RETURNS ARE READ HERE, through the lab's own door, for members of the index and for the purpose "existing_score", as Phase 1's checks of the
price series read them. None is entered after May 2024. No IC is made.

1. UNDER ARMOUR (UAA). What the review found: from 8 Apr to 6 Dec 2016 the lab's file for the key looks like the class C share, and from 7 Dec
   2016 like class A. The other file on disk (asked as UA) is the other way round.
   THE RIGHT RETURN, if the key is class A throughout, reads class A's closes: the file asked as UA to 6 Dec 2016 and the lab's own file from
   7 Dec, one share for one across that night. The cut the lab already has on 8 Apr 2016 (the class C shares were handed out) stays, so a hold
   over that day has no return either way.
   TOUCHED is every member hold, of 21, 63, 126 and 252 trading days, that has a day from 8 Apr to 6 Dec 2016 in it. Both returns are given.
   WHAT THE RIGHT ONE RESTS ON is given with it: how the two files stand on the days they share; the closes either side of the night, read
   straight and crosswise; the trading symbols in the company's own data files on disk; the lab's list of index changes; Alpaca's typed list. No
   filing on disk names the change of symbol, so THE RIGHT RETURN IS NOT YET RULED: it is what the prices say.
2. ARCONIC. Its one-for-three reverse split took effect on 6 Oct 2016 (8-K of 7 Oct 2016, split_list_rulings.csv), under the key AA. Every member
   hold of AA over that day is set beside a return built from the closes as traded, the filing's 1/3 and the dividends on Alpaca's list
   (research.lab.event_returns.total_return), which does not read the adjusted series. The key ARNC begins on 1 Nov 2016: does any of its own
   days come before the split?
3. CALATLANTIC. Its one-for-five reverse split took effect on 1 Oct 2015. The first day of its own bars, and the first entry of a member month,
   say whether any hold spans it.
   A return is called DIFFERENT where the two are over 0.05 percentage points apart (closes are kept to the cent).

4. ANY OTHER NAME, three ways, each over every key of both indexes. Arconic and CalAtlantic must be found by 4b, and Under Armour by 4c, or the
   way is said not to work.
   4a. In the price series (a return would be wrong). Every day inside a stretch, or across a join a return crosses, from January 2016 to May 2024,
       on which the fully adjusted series moves by 1.4 times or more, either way. Each is held to the company's share counts on both sides
       (research.lab.split_lists.before_and_after and verdict, as Phase 1 did): a count that FOLLOWS the price step is a split the series
       lacks. The others are real moves, or have no counts and are listed.
   4b. In the share counts (a market cap would be wrong). A quarter's or a year's average number of shares that a later report files again at a
       split's ratio (within 1% of 1.5, 2, 3, 4, 5, 6, 7, 8, 10, 15, 20, 25, 30, 40 or 50 to one, either way) shows a split between the two
       filings. Where the key's own list holds none of that size in that time, a member month is TOUCHED if its count in use was filed on
       or before the last filing on the old basis and its as-of day is on or after the first on the new.
   4c. Two files that change places, as Under Armour's do: a key with two price files, or two answers, that share days, where one is the lower of
       the two before some day and the higher after it, on 95% of at least 20 days on each side, with a median gap of 2% or more on each.

5. THE FILINGS that would settle Under Armour's symbols and Carnival's share count, from SEC's filing lists on disk, with which are on disk
   already. One call a filing. Under Armour: its 8-Ks of 1 Nov to 31 Dec 2016 and the first 10-K after. Carnival: every 10-K and 10-Q whose cover
   count is in use in a member month, and the 8-K of 7 May 2026 (item 2.01).

STARTED TWICE. The first start was stopped after ten minutes with nothing printed and nothing written: it read a name's split list from disk again for
every member month. Since then the companies' files are read once, by four workers. No rule above changed.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.market_caps_returns
"""
from __future__ import annotations

import json
import re
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
RESULT = HERE / "results" / "market_caps_returns.json"
TABLES = HERE.parent / "phase-1"
INDEXES = ("sp500", "sp400")
PURPOSE = "existing_score"
WRONG_FROM, CROSSED = date(2016, 4, 8), date(2016, 12, 7)
AA_SPLIT, CAA_SPLIT = date(2016, 10, 6), date(2015, 10, 1)
LAST_ENTRY = date(2024, 5, 31)
DIFFERENT = 0.05
BIG_STEP = 1.4
SPLIT_SIZES = (1.5, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 10.0, 15.0, 20.0, 25.0, 30.0, 40.0, 50.0)
SPLIT_WITHIN = 0.01
WORKERS = 4
SIDE_DAYS, SIDE_SHARE, SIDE_GAP = 20, 0.95, 0.02
AVERAGES = ("WeightedAverageNumberOfSharesOutstandingBasic", "WeightedAverageNumberOfDilutedSharesOutstanding")
DIVIDEND_LISTS = ("cash_dividends_2016-01-01_to_2026-11-30.json", "cash_dividends_earlier_tickers_2016-01-01_to_2026-11-30.json")


def like_a_split(ratio: float) -> float | None:
    """The split's ratio a ratio of two counts is within 1% of, or None."""
    for size in SPLIT_SIZES:
        for known in (size, 1 / size):
            if abs(ratio / known - 1) <= SPLIT_WITHIN:
                return known
    return None


def restated(rows: list[dict]) -> list[dict]:
    """The splits that a company's averages show, filed again on a new basis: [{"ratio", "after", "by", "figures"}], oldest first. `after` is the last
    filing still on the old basis and `by` the first on the new, over all the figures that show it.
    rows   [{"tag", "start", "end", "filed", "val"}]"""
    series: dict[tuple, dict] = {}
    for row in rows:
        series.setdefault((row["tag"], row["start"], row["end"]), {}).setdefault(row["filed"], float(row["val"]))
    seen: dict[float, list] = {}
    for by_filing in series.values():
        filed = sorted(by_filing.items())
        for (first, old), (second, new) in zip(filed, filed[1:]):
            size = like_a_split(new / old) if old > 0 and new > 0 else None
            if size is not None:
                seen.setdefault(size, []).append((date.fromisoformat(first), date.fromisoformat(second)))
    out = []
    for size, spans in seen.items():
        groups: list[dict] = []
        for after, by in sorted(spans):
            if groups and after < groups[-1]["by"]:
                last = groups[-1]
                last["after"], last["by"], last["figures"] = max(last["after"], after), min(last["by"], by), last["figures"] + 1
            else:
                groups.append({"ratio": size, "after": after, "by": by, "figures": 1})
        out += groups
    return sorted(out, key=lambda one: (one["by"], one["ratio"]))


def change_places(one: dict, two: dict) -> dict | None:
    """Where two price files change places: {"day": the first day after, "before": days, "after": days, "gap_before", "gap_after"}, or None.
    one, two   {day: close}"""
    days = sorted(day for day in one.keys() & two.keys() if one[day] and two[day] and one[day] != two[day])
    if len(days) < 2 * SIDE_DAYS:
        return None
    lower = [one[day] < two[day] for day in days]
    total, seen, best = sum(lower), 0, None
    for at in range(1, len(days)):
        seen += lower[at - 1]
        if at < SIDE_DAYS or len(days) - at < SIDE_DAYS:
            continue
        before, after = seen / at, (total - seen) / (len(days) - at)
        agree = max(seen + (len(days) - at) - (total - seen), (at - seen) + (total - seen))
        if min(max(before, 1 - before), max(after, 1 - after)) >= SIDE_SHARE and (before > 0.5) != (after > 0.5) and (best is None or agree > best[0]):
            best = (agree, at)
    if best is None:
        return None
    at = best[1]
    gaps = [abs(one[day] / two[day] - 1) for day in days]
    if median(gaps[:at]) < SIDE_GAP or median(gaps[at:]) < SIDE_GAP:
        return None
    return {"day": days[at], "before": at, "after": len(days) - at, "gap_before": round(median(gaps[:at]), 4), "gap_after": round(median(gaps[at:]), 4)}


_HELD: list = []                         # the block on the network lasts as long as its holder is kept


def _stay_offline() -> None:
    from research.lab import pull

    _HELD.append(pull.no_network())
    _HELD[-1].__enter__()


def _offline() -> None:
    """A worker is a process of its own: it refuses the network and opens the scratch database, as its parent does."""
    from research.lab import paths
    from research.lab0 import guard

    _stay_offline()
    guard.use_scratch(paths.scratch_db())


def company_facts(cik: str) -> dict | None:
    """One company's share counts, averages and restated averages from its facts file, or None where none is held."""
    from research.lab import market_cap, paths, share_classes
    from research.lab import share_count_candidates as rules
    from research.lab0 import edgar_raw

    whole = next((edgar_raw.read_json(path) for path in (paths.raw(folder, "companyfacts") / f"CIK{cik}.json.gz" for folder in ("edgar", "edgar_phase1")) if path.is_file()), None)
    if whole is None:
        return None
    averages = [{"tag": tag, **{word: fact[word] for word in ("start", "end", "filed", "val")}} for tag in AVERAGES
                for fact in ((whole.get("facts") or {}).get("us-gaap", {}).get(tag, {}).get("units", {}) or {}).get("shares", [])
                if fact.get("start") and fact.get("end") and fact.get("filed") and fact.get("val")]
    return {"sources": rules.without_zero_counts(market_cap.counts_from(whole)), "restated": restated(averages), "averages": share_classes.quarters_average(whole)}


def price_facts(key: str) -> dict:
    """One key's stretches, closes as traded and splits; "none" says why where it has no series."""
    from research.lab import prices

    files = prices.default_files()
    try:
        stretches = prices.stretches_for(key, files)
    except (ValueError, FileNotFoundError) as exc:
        return {"none": str(exc)[:80], "splits": []}
    if not stretches:
        return {"none": "no price file", "splits": []}
    return {"none": None, "stretches": stretches, "raw": {day: close for day, close, _ in prices.own_bars(key, files)}, "splits": prices.share_splits(key, files)}


def main() -> None:
    import pandas as pd

    from research.lab import company_numbers, engine_pin, event_returns, market_cap, paths, prices, results, returns, run_settings, share_classes, split_lists
    from research.lab import share_count_candidates as rules
    from research.lab0 import edgar_raw, guard, past_prices
    from research.workstreams.phase_2 import market_caps_deals as deals

    guard.use_scratch(paths.scratch_db())
    files = prices.default_files()
    settings = {index: run_settings.for_index(index) for index in INDEXES}
    out: dict = {"what_it_is": __doc__, "run": engine_pin.stamp()}

    def file_of(folder: Path, kind: str, key: str, rows: str = "rows") -> dict:
        path = folder / kind / f"{past_prices.file_stem(key)}.json"
        got = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
        return {date.fromisoformat(row[0]): float(row[1]) for row in got.get(rows) or [] if row[1]}

    def member_holds(key: str):
        for index in INDEXES:
            own = settings[index]
            place = {day: at for at, day in enumerate(own.days)}
            for month in own.months:
                if key in own.members[month.label] and month.entry in place and month.entry <= LAST_ENTRY:
                    for hold in returns.HORIZONS:
                        if place[month.entry] + hold < len(own.days):
                            yield index, own, month, hold, own.days[place[month.entry] + hold]

    def lab_return(index, own, month, hold, key):
        if (key, index, month.label) in own.no_return:
            return {"return_pct": None, "why": "ruled: no return for this name-month"}
        return returns.forward_return(own.load_name(key), month.entry, hold, own.days, universe=index, purpose=PURPOSE)

    # 1 Under Armour
    asked_as_ua, own_file = file_of(files.earlier, "all", "UAA"), file_of(files.first, "all", "UAA")
    raw_ua, raw_own = file_of(files.earlier, "raw", "UAA"), file_of(files.first, "raw", "UAA")
    night = max(day for day in raw_ua if day < CROSSED)

    def part(closes: dict, first: date | None, last: date | None):
        return pd.Series({day: close for day, close in sorted(closes.items()) if (first is None or day >= first) and (last is None or day <= last)})

    class_a = [{"closes": part(asked_as_ua, None, date(2016, 4, 7)), "ends": "no return across", "link": None, "why": "the class C shares were handed out"},
               {"closes": part(asked_as_ua, WRONG_FROM, night), "ends": "joins the next", "link": raw_own[CROSSED] / raw_ua[night]},
               {"closes": part(own_file, CROSSED, None), "ends": "its last bar", "link": None}]
    holds = []
    for index, own, month, hold, end in member_holds("UAA"):
        if month.entry > night or end < WRONG_FROM:
            continue
        lab = lab_return(index, own, month, hold, "UAA")
        right = returns.forward_return(class_a, month.entry, hold, own.days, universe=index, purpose=PURPOSE)
        a, b = lab["return_pct"], right["return_pct"]
        holds.append({"index": index, "month": month.label, "as_of": month.as_of, "entry": month.entry, "exit": end, "hold": hold, "lab_pct": a, "right_pct": b,
                      "lab_less_right": None if a is None or b is None else round(a - b, 4),
                      "what": "no return either way: it holds 8 Apr 2016" if a is None and b is None else "it holds the night of 6 to 7 Dec 2016" if end >= CROSSED else "it ends before the change"})
    shared = sorted(day for day in raw_ua.keys() & raw_own.keys() if raw_ua[day] != raw_own[day])
    before, after = [day for day in shared if WRONG_FROM <= day <= night], [day for day in shared if CROSSED <= day <= date(2017, 12, 31)]
    symbols = {}
    for path in sorted(paths.raw("edgar_phase1", "filings_read").glob("CIK0001336917*.xml.gz")):
        import gzip

        with gzip.open(path, "rt", encoding="utf-8", errors="replace") as handle:
            symbols[path.name.split("_", 1)[1]] = re.findall(r"<dei:TradingSymbol[^>]*>([^<]*)<", handle.read())
    typed = json.loads(paths.must_exist(paths.raw("alpaca", "corporate_actions", "typed_2016-01-01_to_2026-11-30.json")).read_text(encoding="utf-8"))

    def typed_rows(node, names: set) -> list:
        if isinstance(node, dict):
            if any(isinstance(value, str) and value in names for value in node.values()):
                return [node]
            return [row for value in node.values() for row in typed_rows(value, names)]
        return [row for value in node for row in typed_rows(value, names)] if isinstance(node, list) else []

    aliases = [line for line in (TABLES / "aliases_2016_2021.csv").read_text(encoding="utf-8").splitlines() if re.search(r"\b(UA|UAA|UA\.C)\b", line)]
    out["1_under_armour"] = {
        "member_holds_touched": len(holds), "by_hold_and_what": {str(hold): dict(Counter(one["what"] for one in holds if one["hold"] == hold)) for hold in returns.HORIZONS},
        "different": sum(1 for one in holds if one["lab_less_right"] is not None and abs(one["lab_less_right"]) > DIFFERENT),
        "largest_lab_less_right": {str(hold): max((abs(one["lab_less_right"]) for one in holds if one["hold"] == hold and one["lab_less_right"] is not None), default=None) for hold in returns.HORIZONS},
        "holds": holds,
        "what_the_right_one_rests_on": {
            "closes_as_traded": {"the_day_before": night, "the_day": CROSSED, "asked_as_UA": [raw_ua[night], raw_ua[CROSSED]], "the_labs_file": [raw_own[night], raw_own[CROSSED]]},
            "step_read_straight": {"asked_as_UA": raw_ua[CROSSED] / raw_ua[night] - 1, "the_labs_file": raw_own[CROSSED] / raw_own[night] - 1},
            "step_read_crosswise": {"the_dearer": raw_own[CROSSED] / raw_ua[night] - 1, "the_cheaper": raw_ua[CROSSED] / raw_own[night] - 1},
            "days_the_labs_file_is_the_lower": {"8 Apr to 6 Dec 2016": [sum(1 for day in before if raw_own[day] < raw_ua[day]), len(before)],
                                                "7 Dec 2016 to 31 Dec 2017": [sum(1 for day in after if raw_own[day] < raw_ua[day]), len(after)]},
            "adjusted_closes_equal_the_closes_as_traded": {"asked_as_UA": all(abs(asked_as_ua[day] - raw_ua[day]) < 0.006 for day in raw_ua if day in asked_as_ua),
                                                           "the_labs_file": all(abs(own_file[day] - raw_own[day]) < 0.006 for day in raw_own if day in own_file)},
            "trading_symbols_in_the_companys_data_files": symbols, "the_labs_list_of_index_changes": aliases, "alpacas_typed_list": typed_rows(typed, {"UA", "UAA", "UA.C"})[:20]}}
    print("UAA", out["1_under_armour"]["by_hold_and_what"], out["1_under_armour"]["different"], out["1_under_armour"]["largest_lab_less_right"], flush=True)

    # 2 Arconic, 3 CalAtlantic
    dividends: dict = {}
    for name in DIVIDEND_LISTS:
        saved = json.loads(paths.must_exist(paths.raw("alpaca", "corporate_actions", name)).read_text(encoding="utf-8"))
        for symbol, listed in event_returns.dividends_by_symbol(saved["rows"]).items():
            dividends.setdefault(symbol, dict(listed))
    raw_aa = pd.Series({day: close for day, close, _ in prices.own_bars("AA", files)})
    over_split = []
    for index, own, month, hold, end in member_holds("AA"):
        if not month.entry < AA_SPLIT <= end:
            continue
        lab = lab_return(index, own, month, hold, "AA")
        right = None if lab["return_pct"] is None else event_returns.total_return(raw_aa, month.entry, end, dividends=sorted(dividends.get("AA", {}).items()), splits=[(AA_SPLIT, 1 / 3)])
        over_split.append({"index": index, "month": month.label, "entry": month.entry, "exit": end, "hold": hold, "lab_pct": lab["return_pct"], "from_events_pct": right, "why_none": lab["why"] or None,
                           "lab_less_right": None if right is None else round(lab["return_pct"] - right, 4)})
    first_bar = {key: min(day for day, _, _ in prices.own_bars(key, files)) for key in ("ARNC", "CAA")}
    first_entry = {key: min((month.entry for _, _, month, _, _ in member_holds(key)), default=None) for key in ("ARNC", "CAA")}
    out["2_arconic"] = {"holds_of_AA_over_the_split": over_split, "with_a_return": sum(1 for one in over_split if one["lab_pct"] is not None),
                        "different": sum(1 for one in over_split if one["lab_less_right"] is not None and abs(one["lab_less_right"]) > DIFFERENT),
                        "dividends_of_AA_in_2016": [[day, cash] for day, cash in sorted(dividends.get("AA", {}).items()) if day.year == 2016],
                        "closes_as_traded_over_the_split": [[day, float(raw_aa[day])] for day in raw_aa.index if date(2016, 10, 4) <= day <= date(2016, 10, 7)],
                        "ARNC_first_own_bar": first_bar["ARNC"], "ARNC_first_member_entry": first_entry["ARNC"]}
    out["3_calatlantic"] = {"split": CAA_SPLIT, "first_own_bar": first_bar["CAA"], "first_member_entry": first_entry["CAA"], "holds_over_the_split": sum(1 for _, _, month, _, end in member_holds("CAA") if month.entry < CAA_SPLIT <= end)}
    print("AA", {word: out["2_arconic"][word] for word in ("with_a_return", "different")}, len(over_split), out["3_calatlantic"], flush=True)

    # 4 any other name
    rows = {index: deals.table_rows(index) for index in INDEXES}
    ciks_of: dict[str, dict] = {}
    for index in INDEXES:
        for row in rows[index]:
            if row["cik"]:
                ciks_of.setdefault(row["ticker"], {}).setdefault(row["cik"], []).append(row["date"])
    keys, ciks = sorted(ciks_of), sorted({cik for one in ciks_of.values() for cik in one} | {"0000815097"})
    with ProcessPoolExecutor(WORKERS, initializer=_offline) as pool:
        facts_of = dict(zip(ciks, pool.map(company_facts, ciks, chunksize=10)))
        price_of = dict(zip(keys, pool.map(price_facts, keys, chunksize=10)))
    facts = facts_of.get

    steps, no_series = [], []
    for key in keys:
        if price_of[key]["none"] is not None:
            no_series.append(f"{key}: {price_of[key]['none']}")
            continue
        stretches, raw = price_of[key]["stretches"], price_of[key]["raw"]
        for at, stretch in enumerate(stretches):
            closes = stretch["closes"]
            pairs = list(zip(closes.index, closes.index[1:], [float(b) / float(a) if a else 1.0 for a, b in zip(closes, closes.iloc[1:])]))
            if stretch["ends"] == "joins the next" and stretch["link"]:
                pairs.append((closes.index[-1], stretches[at + 1]["closes"].index[0], float(stretch["link"])))
            for day_before, day, step in pairs:
                if day > LAST_ENTRY or 1 / BIG_STEP < step < BIG_STEP or step <= 0:
                    continue
                cik = min(ciks_of[key], key=lambda one: min(abs((day - other).days) for other in ciks_of[key][one]))
                got, factor = facts(cik), 1 / step
                verdicts = {}
                for source, series in (got["sources"] if got else {}).items():
                    earlier, later = split_lists.before_and_after(series, day)
                    verdicts[source] = split_lists.verdict(earlier, later, factor)
                said = split_lists.of_event({source: one["verdict"] for source, one in verdicts.items()}) if verdicts else split_lists.NO_COUNTS
                steps.append({"key": key, "day": day, "the_day_before": day_before, "adjusted_step": round(step, 4), "closes_as_traded": [raw.get(day_before), raw.get(day)], "counts": said,
                              "count_ratios": {source: None if one["ratio"] is None else round(one["ratio"], 4) for source, one in verdicts.items()},
                              "a_member_within_a_year": any(abs((day - other).days) <= 366 for one in ciks_of[key].values() for other in one)})
    out["4a_in_the_price_series"] = {"steps_of_1.4_times_or_more": len(steps), "by_what_the_counts_say": dict(Counter(one["counts"] for one in steps)),
                                     "the_count_follows": [one for one in steps if one["counts"] == split_lists.FOLLOWS],
                                     "not_settled_by_the_counts": [one for one in steps if one["counts"] not in (split_lists.FOLLOWS, split_lists.DOES_NOT_FOLLOW)], "keys_with_no_series": no_series}
    print("4a", len(steps), out["4a_in_the_price_series"]["by_what_the_counts_say"], [(one["key"], str(one["day"])) for one in out["4a_in_the_price_series"]["the_count_follows"]], flush=True)

    rulings = share_classes.read_rulings(TABLES / "share_class_rulings.csv")
    walks: dict = {}
    missing: dict[tuple, dict] = {}
    checked = 0
    for index in INDEXES:
        for row in rows[index]:
            key, cik, as_of = row["ticker"], row["cik"], row["date"]
            if row["market_cap"] is None or facts(cik) is None:
                continue
            splits = price_of[key]["splits"]
            if row["share_count_source"] in market_cap.SOURCES:
                if (cik, key) not in walks:
                    walks[(cik, key)] = market_cap.accepted_counts(facts(cik)["sources"], splits)
                in_use = rules.count_on(walks[(cik, key)]["log"], walks[(cik, key)]["sources"], as_of)["count"]
            elif rulings.get(key) == "average":
                in_use = next((one for one in facts(cik)["averages"] if one["on"] == row["share_count_on"]), None)
            else:
                continue
            if in_use is None:
                raise SystemExit(f"{key} {as_of}: the count in use is not found again. Nothing is written.")
            checked += 1
            for split in facts(cik)["restated"]:
                if not (in_use["filed"] <= split["after"] and split["by"] <= as_of):
                    continue
                if any(split["after"] < day <= split["by"] and abs(factor / split["ratio"] - 1) <= 0.05 for day, factor in splits):
                    continue
                one = missing.setdefault((index, key, split["by"], split["ratio"]), {"index": index, "key": key, "cik": cik, "ratio": split["ratio"], "last_filing_on_the_old_basis": split["after"], "first_on_the_new": split["by"],
                                                                                      "figures_filed_again": split["figures"], "the_keys_own_list": [[day, factor] for day, factor in splits], "member_months_touched": []})
                one["member_months_touched"].append(as_of)
    out["4b_in_the_share_counts"] = {"member_months_checked": checked, "splits_no_list_of_the_key_holds_and_a_member_month_needs": list(missing.values()),
                                     "the_two_known_are_found": {key: any(one["key"] == key for one in missing.values()) for key in ("ARNC", "CAA")}}
    print("4b", checked, [(one["key"], one["ratio"], len(one["member_months_touched"])) for one in missing.values()], flush=True)

    places, compared = [], 0
    for key in sorted(ciks_of):
        first, earlier = file_of(files.first, "raw", key), file_of(files.earlier, "raw", key)
        for name, other in (("the earlier ticker's file", earlier), ("the first pull's second answer", file_of(files.first, "raw", key, "other_rows"))):
            if first and other:
                compared += 1
                got = change_places(first, other)
                if got:
                    places.append({"key": key, "against": name, **got})
    out["4c_files_that_change_places"] = {"pairs_compared": compared, "found": places, "under_armour_is_found": any(one["key"] == "UAA" for one in places)}
    print("4c", compared, places, flush=True)

    # 5 the filings
    held = {path.name for folder in ("filings_read", "annual_reports") for path in paths.raw("edgar_phase1", folder).glob("*")}

    def listing(cik: str) -> list[dict]:
        got: dict = {}
        pages = [json.loads(path.read_text(encoding="utf-8")) for path in sorted(paths.raw("edgar_phase1", "submissions_older").glob(f"CIK{cik}-*.json"))]
        pages += [edgar_raw.read_json(path)["filings"]["recent"] for path in (paths.raw(folder, "submissions") / f"CIK{cik}.submissions.json.gz" for folder in ("edgar", "edgar_phase1")) if path.is_file()]
        for page in pages:
            for accession, filed, form, items, document in zip(page["accessionNumber"], page["filingDate"], page["form"], page["items"], page["primaryDocument"]):
                got[accession] = {"filed": date.fromisoformat(filed), "form": form, "items": items, "accession": accession, "document": document, "on_disk": any(accession in name for name in held)}
        return sorted(got.values(), key=lambda one: (one["filed"], one["accession"]))

    armour = listing("0001336917")
    wanted = [one for one in armour if one["form"] == "8-K" and date(2016, 11, 1) <= one["filed"] <= date(2016, 12, 31)] + [next(one for one in armour if one["form"] == "10-K" and one["filed"] > CROSSED)]
    carnival_rows = [row for index in INDEXES for row in rows[index] if row["ticker"] == "CCL" and row["market_cap"] is not None]
    walked = market_cap.accepted_counts(facts("0000815097")["sources"], prices.share_splits("CCL", files))
    used = sorted({rules.count_on(walked["log"], walked["sources"], row["date"])["count"]["filed"] for row in carnival_rows if row["share_count_source"] in market_cap.SOURCES})
    carnival = listing("0000815097")
    covers = [one for one in carnival if one["filed"] in used and one["form"] in ("10-K", "10-Q")]
    out["5_filings_needed"] = {"under_armour": wanted, "under_armour_calls": sum(1 for one in wanted if not one["on_disk"]),
                               "carnival_reports_in_use": covers, "carnival_calls_for_every_report": sum(1 for one in covers if not one["on_disk"]),
                               "carnival_filing_days_in_use_with_no_report_found": [day for day in used if day not in {one["filed"] for one in covers}],
                               "carnival_the_8k_of_7_may_2026": [one for one in carnival if one["filed"] == date(2026, 5, 7) and one["form"] == "8-K"]}
    print("5", out["5_filings_needed"]["under_armour_calls"], out["5_filings_needed"]["carnival_calls_for_every_report"], flush=True)
    guard.assert_scratch(paths.scratch_db())
    print(results.write_new(RESULT, out, default=str).name)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
