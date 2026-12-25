"""
A SHARE COUNT FROM BEFORE A DEAL (the review of the market caps, issue 1): two rules that would leave such a month blank, measured
beside each other (25 Dec 2026). Written and committed before it is run. NOTHING IS CHANGED, NO RULE IS ADOPTED, no return is read
and no call is made. The table read is the one on disk, of 11 Dec 2026.

THE RULES. Each uses only what was public on the as-of day.
  a   no market cap where the company filed a completed deal after the day the count in use describes, and on or before the as-of day.
      It ends by itself: once a count that describes the deal's filing day or a later one is in use, nothing was filed after it.
  b   the same, and only for a deal filed no more than 365 days after an S-4 of the company (form S-4 or S-4/A, on or before the deal's
      own filing day). An S-4 registers shares to be issued in a merger.
  A COMPLETED DEAL is a form 8-K whose items hold 2.01 ("Completion of Acquisition or Disposition of Assets": a sale counts too), or an
  8-K12B or 8-K12G3, the same report from a company that takes another's place. An amendment (8-K/A) is left out: it adds accounts to a deal
  reported up to 75 days before.
READ ANOTHER WAY, each counted beside them, so that a choice of words is seen for what it moves:
  a, amendments too        8-K/A with item 2.01 counts as a deal
  a, by the report's day   the deal's own report day, and not its filing day, must be after the count's day
  b, S-4 alone             an S-4/A does not count
  b, two years             730 days and not 365
WHOSE FILINGS: the company number the table has for the member month, and no other.

WHAT IS READ: SEC's filing lists as saved (raw/edgar and raw/edgar_phase1, submissions, with the older pages in submissions_older). A page the
list names that is not on disk is a hole: a month whose days after the count, up to the as-of day, fall in one is counted under
"part of the filing list is not on disk". There a rule can miss a deal; what it does find still counts.

HOW A BLANKED MONTH IS JUDGED. By counts filed later, which NO RULE MAY READ. The judge is the earliest count of the same company, from
either source, that describes the last such deal's filing day or a later one, within 400 days of it. It is put on one share basis with the count
in use by the lab's own split scaling. For a name on a quarter's average the judge is an average whose whole quarter began on or after that
day. A count over 20 times away is one at another scale and is passed over. With no such count, the key's own next member months are read, under
whatever company number they stand.
  right         the count in use is within 5% of the judge
  near          within 1.25 times
  wrong         further off: the review's line for a wrong figure
  cannot say    no later count
The judge is the first count AFTER the deal, so a share sale between the two is laid at the deal's door. That makes "wrong" a little too large and
never too small.

WHAT A RULE SHOULD HAVE CAUGHT
  the 44        the member months the review found wrong by hand (by_hand/jumps.json), one by one
  the 170       the month-to-month changes of the count beyond 1.25 times that neither price nor split explains (its measures.py, part 4).
                THE CONTROL: this script must find 85 and 85, and 73 and 74 in the test window, or it stops. A jump is caught where the month
                before it, the month of it, or both, are blank
  shown old     every member month on an ordinary count where a count filed AFTER the as-of day describes a day after the one in use and on or
                before the as-of day, and is over 1.25 times away: the true count had already changed. It is the whole table's own list of wrong
                months, by the same measure for every name. It misses a month where no later count describes a day that early
BESIDE THEM: how many of the same months the ruling on issue 2 (no market cap while a count waits) blanks by itself, since it is already made.

COUNTED over every member month with a market cap, less Johnson Controls' eight already ruled blank, for each index, and for the test window apart
(as-of days to 30 April 2024); by year and by sector for the share left blank.

MEASURED AGAIN ON THE FULL LISTS (ruling 1, 25 Dec 2026), once the pages that were not on disk are fetched (market_caps_filings.py), still on the table of 11 Dec
2026: as=<name> gives the new result a name of its own. No rule above is changed; the two indexes now run in a process each. RULING 1'S LIMITS, for rule (b)
with 24 months ("b, two years"): it comes back to the owner if it blanks over 1% of the member months in the test window, or catches fewer than 39 of the 44
(with the ruling on issue 2 or without is given for both; the 39 of report 02c is the rule by itself).

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.market_caps_deals [as=<name>]
"""
from __future__ import annotations

import json
import math
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULT = HERE / "results" / "market_caps_deals.json"
JUMPS_BY_HAND = HERE.parents[1] / "reviews" / "market_caps" / "by_hand" / "jumps.json"
TABLES = HERE.parent / "phase-1"
INDEXES = ("sp500", "sp400")
WINDOW_END = date(2024, 4, 30)
DEAL_FORMS = frozenset({"8-K", "8-K12B", "8-K12G3"})
DEAL_ITEM = "2.01"
A_YEAR, TWO_YEARS, JUDGE_WITHIN = 365, 730, 400
WITHIN_RIGHT, WITHIN_NEAR, ANOTHER_SCALE = 1.05, 1.25, 20.0
RIGHT, NEAR, WRONG, CANNOT_SAY = "right", "near", "wrong", "cannot say"
RULES = {"a": "a", "b": "b", "a, amendments too": "a_amended", "a, by the report's day": "a_report_day", "b, S-4 alone": "b_alone",
         "b, two years": "b_two_years"}
JUMPS_EXPECTED = {"sp500": (85, 73), "sp400": (85, 74)}
_EDGE = 1e-9


def result_path(words: list[str], default: Path) -> Path:
    """Where the result goes: the script's own name, or the one given as as=<name>. A second measurement never takes the first one's file."""
    if not words:
        return default
    name = words[0].removeprefix("as=")
    if len(words) > 1 or not words[0].startswith("as=") or not name.replace("_", "").isalnum():
        raise SystemExit("the one word this script knows is as=<a name of letters, figures and _>")
    return default.with_name(f"{name}.json")


def is_deal(form, items, *, amendments: bool = False) -> bool:
    """Whether a filing is a report of a completed deal, by its form and the item codes SEC's list gives it."""
    form = form or ""
    known = form in DEAL_FORMS or (amendments and form.endswith("/A") and form[:-2] in DEAL_FORMS)
    return known and DEAL_ITEM in {item.strip() for item in (items or "").split(",")}


def between(filed: list[date], after: date, upto: date) -> list[date]:
    """The days after `after` and on or before `upto`."""
    return [day for day in filed if after < day <= upto]


def after_an_s4(deal: date, s4_days: list[date], within: int) -> bool:
    """Whether an S-4 was filed on the deal's day or in the `within` days before it."""
    return any(0 <= (deal - day).days <= within for day in s4_days)


def not_on_disk(pages: list[tuple[date, date]], after: date, upto: date) -> bool:
    """Whether any missing page, [(its first filing day, its last)], reaches into the days after `after` and up to `upto`."""
    return any(first <= upto and last > after for first, last in pages)


def judged(ratio: float | None) -> str:
    """What a judge's count over the count in use says of the count in use."""
    if ratio is None:
        return CANNOT_SAY
    off = max(ratio, 1 / ratio)
    return RIGHT if off <= WITHIN_RIGHT + _EDGE else NEAR if off <= WITHIN_NEAR + _EDGE else WRONG


def _one_scale(ratio: float) -> bool:
    return 1 / ANOTHER_SCALE <= ratio <= ANOTHER_SCALE


def judge(counts: list[dict], from_day: date, over) -> dict | None:
    """The earliest count that describes `from_day` or a later day, within 400 days of it, and is not at another scale.
    counts   [{"on", ...}], oldest first
    over     over(count): the count over the one in use, on one share basis"""
    for count in counts:
        if from_day <= count["on"] <= from_day + timedelta(days=JUDGE_WITHIN) and _one_scale(over(count)):
            return count
    return None


def newest_true(counts: list[dict], after: date, upto: date, over) -> dict | None:
    """The count, whenever it was filed, that describes the latest day after `after` and on or before `upto`, not at another scale."""
    for count in reversed(counts):
        if after < count["on"] <= upto and _one_scale(over(count)):
            return count
    return None


class FilingLists:
    """SEC's filing lists as saved: each company's deals and S-4s by filing day, and the pages of its list that are not on disk."""

    def __init__(self):
        from research.lab import paths
        from research.lab0 import edgar_raw

        self._paths, self._read = paths, edgar_raw.read_json
        self._kept: dict[str, dict] = {}

    def of(self, cik: str) -> dict:
        if cik not in self._kept:
            filings, named, read = {}, {}, 0
            for folder in ("edgar", "edgar_phase1"):
                path = self._paths.raw(folder, "submissions") / f"CIK{cik}.submissions.json.gz"
                if path.is_file():
                    listed = self._read(path)["filings"]
                    read += 1
                    self._add(filings, listed["recent"])
                    named.update({page["name"]: page for page in listed.get("files") or []})
            pages = []
            for name, page in named.items():
                path = self._paths.raw("edgar_phase1", "submissions_older") / name
                if path.is_file():
                    self._add(filings, json.loads(path.read_text(encoding="utf-8")))
                else:
                    pages.append((date.fromisoformat(page["filingFrom"]), date.fromisoformat(page["filingTo"])))
            ordered = sorted(filings.values(), key=lambda one: (one["filed"], one["accession"]))
            self._kept[cik] = {
                "lists_read": read, "pages_not_on_disk": sorted(pages),
                "deals": [one for one in ordered if is_deal(one["form"], one["items"])],
                "deals_amended": [one for one in ordered if is_deal(one["form"], one["items"], amendments=True)],
                "s4": [one["filed"] for one in ordered if one["form"] in ("S-4", "S-4/A")],
                "s4_alone": [one["filed"] for one in ordered if one["form"] == "S-4"]}
        return self._kept[cik]

    @staticmethod
    def _add(filings: dict, listed: dict) -> None:
        for accession, filed, form, items, report in zip(listed["accessionNumber"], listed["filingDate"], listed["form"], listed["items"], listed["reportDate"]):
            filings[accession] = {"accession": accession, "filed": date.fromisoformat(filed), "form": form, "items": items,
                                  "report_day": date.fromisoformat(report) if report else None}


def blanks(listed: dict, counted_on: date, as_of: date) -> dict:
    """Which of the rules blank a member month, from one company's filings alone: {rule: bool}, and "last_deal", the last completed deal rule a
    sees (None where it sees none)."""
    found = [one for one in listed["deals"] if counted_on < one["filed"] <= as_of]
    return {"a": bool(found), "b": any(after_an_s4(one["filed"], listed["s4"], A_YEAR) for one in found),
            "b_alone": any(after_an_s4(one["filed"], listed["s4_alone"], A_YEAR) for one in found),
            "b_two_years": any(after_an_s4(one["filed"], listed["s4"], TWO_YEARS) for one in found),
            "a_amended": any(counted_on < one["filed"] <= as_of for one in listed["deals_amended"]),
            "a_report_day": any(one["report_day"] is not None and one["report_day"] > counted_on for one in found),
            "last_deal": found[-1] if found else None}


def table_rows(index: str) -> list[dict]:
    """The universe table's rows with a market cap, a missing value as None, with whether the month is ruled blank for a feature already."""
    import pandas as pd

    from research.lab import company_numbers, feature_tables, paths

    rulings = company_numbers.read_filed_for_rulings(paths.must_exist(feature_tables.FILED_FOR_RULINGS))
    frame = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"universe_{index}.parquet")))
    rows = [{name: (None if value != value else value) for name, value in row.items()} for row in frame.to_dict("records")]
    for row in rows:
        row["ruled_blank"] = (company_numbers.ruling_on(row["ticker"], row["date"], rulings) or {}).get("market_cap") == "blank"
    return rows


def _offline() -> None:
    from research.workstreams.phase_2 import market_caps_returns

    market_caps_returns._offline()


def by_hand_months() -> dict[tuple, dict]:
    return {(one["index"], one["key"], date.fromisoformat(day)): one for one in json.loads(JUMPS_BY_HAND.read_text(encoding="utf-8"))
            for day in one["as_of_days_at_the_wrong_level"]}


def of_the_indexes(indexes: tuple[str, ...]) -> tuple[dict, dict]:
    """(each index's part of the result, the months found wrong by hand as measured). One index a process, so that the whole takes about a minute."""
    from research.lab import market_cap, paths, prices, share_classes
    from research.lab import share_count_candidates as rules
    from research.lab0 import edgar_raw

    files = prices.default_files()
    lists = FilingLists()
    rulings = share_classes.read_rulings(TABLES / "share_class_rulings.csv")
    from_reports = {"visa": share_classes.read_as_converted(TABLES / "visa_as_converted.csv"),
                    "berkshire": share_classes.read_class_b_terms(TABLES / "berkshire_class_b_terms.csv")}
    facts_of, splits_of, walks = {}, {}, {}

    def facts(cik: str):
        if cik not in facts_of:
            whole = next((edgar_raw.read_json(path) for path in (paths.raw(folder, "companyfacts") / f"CIK{cik}.json.gz" for folder in ("edgar", "edgar_phase1"))
                          if path.is_file()), None)
            facts_of[cik] = {"sources": market_cap.counts_from(whole), "averages": share_classes.quarters_average(whole)} if whole else None
        return facts_of[cik]

    def splits(key: str) -> list:
        if key not in splits_of:
            splits_of[key] = prices.share_splits(key, files)
        return splits_of[key]

    def walk(cik: str, key: str) -> dict:
        if (cik, key) not in walks:
            got = market_cap.accepted_counts(facts(cik)["sources"], splits(key))
            walks[(cik, key)] = {**got, "in_order": sorted(({**count, "source": name} for name, series in got["sources"].items() for count in series),
                                                           key=lambda count: (count["on"], count["source"] != "cover page"))}
        return walks[(cik, key)]

    def on_basis(count: dict, series: list, key: str, day: date) -> float:
        return count["value"] * market_cap.split_scaling(count, market_cap.count_before(count, series), splits(key), day)["factor"]

    by_hand = by_hand_months()
    out: dict = {"indexes": {}}
    measured: dict[tuple, dict] = {}
    for index in indexes:
        rows = table_rows(index)
        with_cap = [row for row in rows if row["market_cap"] is not None]
        of_key: dict[str, list] = {}
        for row in with_cap:
            of_key.setdefault(row["ticker"], []).append(row)

        # the 170, by the review's own rule, and the control
        place = {day: at for at, day in enumerate(sorted({row["date"] for row in rows}))}
        jumps = []
        for key, months in of_key.items():
            at = {place[row["date"]]: row for row in months}
            for month, now in at.items():
                before = at.get(month - 1)
                if before is None:
                    continue
                by = market_cap.split_events.factor_between(splits(key), before["date"], now["date"])
                size = abs(math.log(now["market_cap"] / before["market_cap"]) - math.log(now["close"] / before["close"]) - math.log(by))
                if size > math.log(WITHIN_NEAR):
                    jumps.append({"key": key, "before": before["date"], "now": now["date"], "times": round(math.exp(size), 3)})
        found = (len(jumps), sum(1 for one in jumps if one["now"] <= WINDOW_END))
        if found != JUMPS_EXPECTED[index]:
            raise SystemExit(f"THE CONTROL FAILED: {index} has {found} jumps beyond 1.25 times, where the review counted {JUMPS_EXPECTED[index]}. Nothing is written.")

        kept = []
        for row in with_cap:
            if row["ruled_blank"]:
                continue
            key, cik, as_of, counted_on = row["ticker"], row["cik"], row["date"], row["share_count_on"]
            listed = lists.of(cik)
            got = blanks(listed, counted_on, as_of)
            ordinary = row["share_count_source"] in market_cap.SOURCES
            if ordinary:
                walked = walk(cik, key)
                in_use = rules.count_on(walked["log"], walked["sources"], as_of)["count"]
                if in_use is None or in_use["on"] != counted_on:
                    raise SystemExit(f"THE CONTROL FAILED: {key} {as_of}: the walk gives another count than the table's. Nothing is written.")
                counts = walked["in_order"]

                def over(count, in_use=in_use, sources=walked["sources"], key=key, as_of=as_of):
                    return rules.ratio(count, in_use, sources, splits(key), max(count["filed"], in_use["filed"], as_of))
            else:
                kind = rulings[key]
                series = facts(cik)["averages"] if kind == "average" else from_reports[kind]
                counts = series

                def over(count, series=series, key=key, as_of=as_of, shares=row["shares"]):
                    day = max(count["filed"], as_of)
                    return on_basis(count, series, key, day) / (shares * market_cap.split_events.factor_between(splits(key), as_of, day))

            ratio, by = None, None
            if got["last_deal"] is not None:
                since = got["last_deal"]["filed"]
                pool = counts if ordinary or kind != "average" else [one for one in counts if one["on"] - timedelta(days=one["days"] - 1) >= since]
                one = judge(pool, since, over)
                if one is not None:
                    ratio, by = over(one), "a later count"
                else:
                    later = next((other for other in of_key[key] if other["date"] > as_of and since <= other["share_count_on"] <= since + timedelta(days=JUDGE_WITHIN)), None)
                    if later is not None:
                        ratio = later["shares"] / (row["shares"] * market_cap.split_events.factor_between(splits(key), as_of, later["date"]))
                        ratio, by = (ratio, "a later member month") if _one_scale(ratio) else (None, None)
            true = newest_true(counts, counted_on, as_of, over) if ordinary else None
            one = {"index": index, "date": as_of, "key": key, "sector": row["sector"] or "not known", "in_window": as_of <= WINDOW_END, "ordinary": ordinary,
                   "waits": row["share_count_how"] == rules.THE_LAST_ACCEPTED, "ratio": ratio, "judged": judged(ratio), "judged_by": by,
                   "shown_old": true is not None and judged(over(true)) == WRONG, "by_hand": (index, key, as_of) in by_hand,
                   "hole": not listed["lists_read"] or not_on_disk(listed["pages_not_on_disk"], counted_on, as_of), "counted_on": counted_on, **got}
            kept.append(one)
            measured[(index, key, as_of)] = one

        def of_a_rule(name: str, chosen: list, moves: list) -> dict:
            blank = [one for one in chosen if one[name]]
            words = Counter(one["judged"] for one in blank)
            old = [one for one in chosen if one["shown_old"]]
            hand = [one for one in chosen if one["by_hand"]]
            is_blank = lambda key, day: bool(measured.get((index, key, day), {}).get(name))  # noqa: E731
            return {"member_months_blanked": len(blank), "of": len(chosen), "pct": round(100 * len(blank) / len(chosen), 2), "names": len({one["key"] for one in blank}),
                    "of_the_blanked": {word: words[word] for word in (RIGHT, NEAR, WRONG, CANNOT_SAY)},
                    "of_the_blanked_already_blank_by_the_ruling_on_issue_2": sum(1 for one in blank if one["waits"]),
                    "of_the_44": {"caught": sum(1 for one in hand if one[name]), "of": len(hand), "caught_by_it_or_issue_2": sum(1 for one in hand if one[name] or one["waits"])},
                    "of_the_170_jumps": {"of": len(moves), "caught": sum(1 for one in moves if is_blank(one["key"], one["before"]) or is_blank(one["key"], one["now"])),
                                         "the_month_before_is_blank": sum(1 for one in moves if is_blank(one["key"], one["before"])),
                                         "the_month_of_it_is_blank": sum(1 for one in moves if is_blank(one["key"], one["now"]))},
                    "of_the_months_shown_old": {"caught": sum(1 for one in old if one[name]), "of": len(old),
                                                "caught_by_it_or_issue_2": sum(1 for one in old if one[name] or one["waits"])}}

        parts = {"every month": (kept, jumps), "in the test window": ([one for one in kept if one["in_window"]], [one for one in jumps if one["now"] <= WINDOW_END])}
        share = lambda group, name: {"member_months": len(group), **{rule: round(100 * sum(1 for one in group if one[rule]) / len(group), 2) for rule in name}}  # noqa: E731
        window = parts["in the test window"][0]
        out["indexes"][index] = {
            "rules": {label: {word: of_a_rule(name, *parts[label]) for word, name in RULES.items()} for label in parts},
            "the_ruling_on_issue_2_by_itself": {label: {"member_months": sum(1 for one in parts[label][0] if one["waits"]), "of_the_44": sum(1 for one in parts[label][0] if one["waits"] and one["by_hand"]),
                                                       "of_the_months_shown_old": sum(1 for one in parts[label][0] if one["waits"] and one["shown_old"])} for label in parts},
            "part_of_the_filing_list_is_not_on_disk": {label: {"member_months": sum(1 for one in parts[label][0] if one["hole"]), "names": len({one["key"] for one in parts[label][0] if one["hole"]}),
                                                               "shown_old": sum(1 for one in parts[label][0] if one["hole"] and one["shown_old"])} for label in parts},
            "judged_by": dict(Counter(one["judged_by"] for one in kept if one["a"])),
            "pct_blanked_by_year": {year: share([one for one in kept if one["date"].year == year], ("a", "b")) for year in sorted({one["date"].year for one in kept})},
            "pct_blanked_by_sector_in_the_test_window": {sector: share([one for one in window if one["sector"] == sector], ("a", "b")) for sector in sorted({one["sector"] for one in window})},
            "jumps": [{**one, **{word: bool(measured.get((index, one["key"], one["before"]), {}).get(word) or measured.get((index, one["key"], one["now"]), {}).get(word)) for word in ("a", "b", "waits")}} for one in jumps],
            "shown_old_and_not_blanked_by_a": [f"{one['date']} {one['key']}{' waits' if one['waits'] else ''}{' hole' if one['hole'] else ''}" for one in kept if one["shown_old"] and not one["a"]],
            "blanked_by_a": [f"{one['date']} {one['key']} count of {one['counted_on']} deal filed {one['last_deal']['filed']} {one['last_deal']['accession']} "
                             f"{one['judged']} {'' if one['ratio'] is None else format(one['ratio'], '.3f')}{' b' if one['b'] else ''}{' waits' if one['waits'] else ''}" for one in kept if one["a"]]}
        for label in parts:
            for word in ("a", "b"):
                print(index, label, word, json.dumps(out["indexes"][index]["rules"][label][word]), flush=True)
    return out["indexes"], {month: measured[month] for month in by_hand if month[0] in indexes}


def main() -> None:
    from research.lab import engine_pin, paths, results
    from research.lab0 import guard

    result = result_path(sys.argv[1:], RESULT)
    guard.use_scratch(paths.scratch_db())
    by_hand, measured = by_hand_months(), {}
    out: dict = {"what_it_is": __doc__, "run": engine_pin.stamp(), "indexes": {}}
    with ProcessPoolExecutor(len(INDEXES), initializer=_offline) as pool:
        for part, hand in pool.map(of_the_indexes, [(index,) for index in INDEXES]):
            out["indexes"].update(part)
            measured.update(hand)
    out["the_44_one_by_one"] = [{"index": index, "key": key, "as_of": day, "in_window": day <= WINDOW_END, "verdict_by_hand": one["verdict"],
                                 **{name: measured[(index, key, day)][name] for name in ("a", "b", "b_two_years", "waits", "hole", "shown_old")},
                                 "count_of": measured[(index, key, day)]["counted_on"],
                                 "last_deal": measured[(index, key, day)]["last_deal"]} for (index, key, day), one in sorted(by_hand.items())]
    guard.assert_scratch(paths.scratch_db())
    print(results.write_new(result, out, default=str).name)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
