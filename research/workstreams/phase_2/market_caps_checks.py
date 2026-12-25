"""
THE FOUR STANDING CHECKS OF THE LAB'S MARKET CAPS (the owner, 25 Dec 2026, on issue 8 of the review: "They run when the table is made, not in the hook"). The rules are
this text, committed before the first run. A table made again passes all four before it is used. NO RETURN IS READ, NO CALL IS MADE. Each is a run of its
own with a result of its own, so the four can run beside each other.

  rebuild    the table is what today's code and files give: the build's own function makes every row again, and no row differs in any column
  average    an ordinary count beside the quarter's average the same company filed (at most 280 days old, on one share basis). A name whose count is outside 0.8 to
             1.25 times it in SIX MEMBER MONTHS or more is read by a person. The review did that on 25 Dec 2026 for the names in its measures.json, part 5.
             PASSES where every such name today is one of those. It sees one class counted for several, and a count off by a quarter; a count newer than the
             average after a deal lands here too, and so does an average filed in thousands
  close      the close beside another pull of the same day (raw/alpaca/raw_and_split, Phase 0's, from 10 Nov 2020). PASSES where no close is more than 0.1%
             off. A name or a day with nothing beside it is counted, not passed
  filings    whose company number each row has, held to what the lab's lists were not made from, by the sixth check of the filed figures
             (filed_check_right_company, its screen and its record of what was read) put to this table's numbers. The member months a ruling already
             gives another company in the filed figures (filed_for_rulings.csv) are left out and counted. PASSES where every case that says who a company IS
             (the ticker lists, the names, the press releases, today's numbers) was read before; the other lists speak of gaps between reports, which this
             table does not carry filings across, and are counted alone
A failure is brought to the owner.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.market_caps_checks rebuild|average|close|filings [<ending>]
where the ending names a table not in use yet (build6); with none, the table in use
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
INDEXES = ("sp500", "sp400")
BAND, MONTHS = (0.8, 1.25), 6
CLOSE_OFF = 0.001
READ_THEN = HERE.parents[1] / "reviews" / "market_caps" / "results" / "measures.json"
WHO_IT_IS = ("SEC's ticker list: ", "name: ", "press release: ", "today's number: ")          # the lists of the sixth check that say who a company is


def says_who(case: tuple) -> bool:
    return case[0].startswith(WHO_IT_IS)


def outside(ratios: list[tuple[str, float]]) -> dict[str, int]:
    """{name: its member months outside the band} for the names with six or more. ratios: [(name, the count over the average)], a row a member month."""
    counted = Counter(name for name, ratio in ratios if not BAND[0] <= ratio <= BAND[1])
    return {name: n for name, n in sorted(counted.items()) if n >= MONTHS}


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


def average(ending: str) -> tuple[bool, dict]:
    from research.lab import market_cap, paths, prices, share_classes, share_counts
    from research.lab0 import edgar_raw

    files, averages, splits_of, out = prices.default_files(), {}, {}, {}
    record = json.loads(READ_THEN.read_text(encoding="utf-8"))["indexes"]
    for index in INDEXES:
        ratios, none = [], 0
        for row in table(index, ending).to_dict("records"):
            if row["market_cap"] != row["market_cap"] or row["market_cap"] is None or row["share_count_source"] not in market_cap.SOURCES:
                continue
            key, cik = row["ticker"], row["cik"]
            if cik not in averages:
                whole = next((edgar_raw.read_json(path) for path in (paths.raw(folder, "companyfacts") / f"CIK{cik}.json.gz" for folder in ("edgar", "edgar_phase1")) if path.is_file()), None)
                averages[cik] = share_classes.quarters_average(whole) if whole else []
            if key not in splits_of:
                splits_of[key] = prices.share_splits(key, files)
            count = share_counts.as_of(averages[cik], row["date"], share_classes.AVERAGE_MAX_AGE_DAYS)
            if count is None:
                none += 1
                continue
            since = market_cap.split_scaling(count, market_cap.count_before(count, averages[cik]), splits_of[key], row["date"])["factor"]
            ratios.append((key, row["shares"] / (count["value"] * since)))
        names, read = outside(ratios), set(record[index]["5_beside_the_average"]["names_outside_in_six_months_or_more"])
        out[index] = {"member_months_beside_an_average": len(ratios), "with_none_to_set_beside": none, "outside_in_six_months_or_more": names, "not_read_yet": sorted(set(names) - read),
                      "read_then_and_inside_now": sorted(read - set(names))}
    return all(not one["not_read_yet"] for one in out.values()), out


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
            beside = None if other[key] is None else other[key].get(row["price_day"].isoformat())
            if beside:
                pairs.append((f"{row['date']} {key}", row["close"], beside))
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
    beside = sixth.sources()
    beside.calendar = calendar = sorted({day for rows in numbers.values() for day, _ in rows})
    handed = {index: {place: {cik} for place, cik in rows.items()} for index, rows in numbers.items()}
    lists = sixth.screen(handed, numbers, beside)
    read, since = sixth.cases_of(json.loads(sixth.READ_THEN.read_text(encoding="utf-8")), calendar), sixth.read_since(sixth.READ_SINCE)
    now = sixth.cases_of(lists, calendar)
    new = sixth.unread(now, read, rulings, calendar, since)
    who = [case for case in new if says_who(case)]
    return not who, {"member_months": {index: len(rows) for index, rows in numbers.items()}, "left_out_as_ruled": ruled, "cases_today": dict(Counter(str(case[0]) for case in now)),
                     "not_read_before": dict(Counter(str(case[0]) for case in new)), "of_them_who_a_company_is": who[:200], "how_many": len(who)}


CHECKS = {"rebuild": rebuild, "average": average, "close": close, "filings": filings}


def main() -> None:
    from research.lab import engine_pin, paths, results
    from research.lab0 import guard

    if not sys.argv[1:] or sys.argv[1] not in CHECKS:
        raise SystemExit(f"one of {', '.join(CHECKS)}")
    guard.use_scratch(paths.scratch_db())
    name, ending = sys.argv[1], "".join(f"_{word}" for word in sys.argv[2:3])
    good, found = CHECKS[name](ending)
    out = {"what_it_is": __doc__, "run": engine_pin.stamp(), "check": name, "table": f"universe_<index>{ending}.parquet", "passes": good, "found": found}
    guard.assert_scratch(paths.scratch_db())
    print(results.write_new(HERE / "results" / f"market_caps_check_{name}{ending}.json", out, default=str).name, "PASSES" if good else "DOES NOT PASS")
    print(json.dumps(found, default=str)[:1800])


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
