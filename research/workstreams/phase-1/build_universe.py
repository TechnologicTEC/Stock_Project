"""Build the universe table (plan task 2.12; PROGRAM.md Section 5): one row
for each index member each month from January 2016, keyed on the SEC company
number, with its sector, price, dollar volume, stale-price flag and market
cap. The rules are research.lab.universe's; this script only gathers the
inputs, writes the two tables and counts what is missing.

THE SECOND BUILD (5 Dec 2026, evening; written before it is run). The first
build of 5 Dec, 3:45pm, is kept beside it (the tables and its result renamed
"_build1"): it was made before the split scaling was fixed and with no check
on a share count. This one has every fix together, and its market cap is the
lab's VERSION 1 (research.lab.market_cap.v1_on_day):
  - the corrected company numbers (number_for) and the fixed split scaling;
  - a zero count is no count; rule C with the owner's change decides when a new
    level of share count is accepted, each KEY walked with its own splits
    and each company number on its own;
  - names with more than one class of share by their ruling
    (research.lab.share_classes): the 73 names by the quarter's average, at
    most 280 days old, and never by an ordinary count; Berkshire and Visa by
    the counts read from their reports; 16 names no market cap;
  - the plausibility check: outside $0.2 billion to $6 trillion, no market
    cap, the unchecked figure kept in market_cap_unchecked.

THE THIRD BUILD (7 Dec 2026; written before it is run). The second build is
kept beside it ("_build2"). One thing changes, by the owner's ruling of 7 Dec on
the split lists (registry phase-1.yaml, P1-C2; split_list_rulings.csv and
split_list_fixes.csv): a share count is scaled by research.lab.prices
.share_splits, not by everything the price files carry. The 35 spin-offs'
factors, the data error (CMD) and the merger and bankruptcy factors scale no
count; three splits that came with spin-offs scale by the split's own one
for three; Silgan's two for one of May 2017, which the price files lack, is
added. The plausibility check's upper line is $20 trillion (the same 53
name-months as at 6).

THE FOURTH BUILD (7 Dec 2026, evening; written before it is run). The third
build is kept beside it ("_build3"). One thing changes: three two-for-one
splits of 2015, each read in the company's own filing, are added to the
table of fixes (Global Payments, Edwards Lifesciences, Ross Stores;
unchecked_jump_rulings.csv; the owner, 7 Dec 2026: "A split scales the count from
its date"). Each is before the first price bar, so no price file's list holds
it. COUNTED BEFORE THE BUILD (results/jump_splits_effect.json): ONE name-month
of the lab's market cap changes, Edwards in February 2016, from 8.44 to
16.87 billion dollars. If the build changes anything else, that is said.

THE FIFTH BUILD (11 Dec 2026, night; written before it is run). The fourth
build is kept beside it ("_build4"). One thing changes, on the owner's word of 11
Dec ("Two new keys for CoreSite Realty and Physicians Realty Trust"): the
S&P 400's member months of those two companies are keyed COR@2021-12-28
(0001490892) and DOC@2024-03-01 (0001574540), with their own bars and
their own filings, where they were read as Cencora and Healthpeak. EXPECTED,
written before the build (research/CHANGELOG.md, 11 Dec 2026, "POINT 1"): 52
and 46 rows of the S&P 400's table change their company number; no row of
the S&P 500's moves; no other row moves. What the build does change is
counted by cor_doc_moves_count.py, committed before this build. SAID WITH
IT: the fixes made to the lab's tables since the fourth build (7 Dec,
evening) are in this build too; if any of them moves a row of this table,
the count shows it and it is said.

THE SIXTH BUILD (25 Dec 2026, night; written before it is run). It is made to
a NEW FILE (universe_<index>_build6.parquet) and the fifth is kept. What
changes, by the owner's rulings of 25 Dec on the review of the market caps
(research/HANDOFF.md; research/lab/market_cap.py, RULINGS), and nothing else:
  market cap  none while a count waits; none on a count from before a deal
              completed within 24 months of an S-4 (research/lab/deals.py); an
              amendment's value from the day it is filed; 10-KT and 10-QT
              read; no count dated after its filing day; Carnival by the
              quarter's average to 7 May 2026
  UAA         class A's closes from 8 Apr to 6 Dec 2016 (price_pieces.csv): the
              8 as-of days from 29 Apr to 30 Nov 2016 may move in `close` and
              `adv_dollar` too, and no other row may
Whether that is all is held row by row, each to one ruling, by
research/workstreams/phase_2/market_caps_table_changes.py. The build stops if
a company's filing list, or a page of it a month needs, is not on disk. One
index a process, to take about a minute.

THE SEVENTH BUILD (28 Dec 2026; written before it is run). It is made to a NEW
FILE (universe_<index>_build7.parquet) and the sixth is kept. What changes, by
rulings J, O, L1 and L2, and nothing else:
  counts      in the 81 member months of market_cap_count_rulings.csv the same
              report's balance sheet count is used (CPAY, GXO, JBHT, PCG, GNW,
              DLTR), or there is no market cap (RGA, PR, AA)
              (research/lab/ruled_counts.py). The build stops if a row of that
              table does not open exactly its months
  splits      the share counts of CBSH, TR, MDC, CHTR, DWDP and AIV follow the
              stock dividends, the exchange and the reverse splits put right
              with the returns (split_list_fixes.csv, 26 and 27 Dec 2026)
No price moves, so `close` and `adv_dollar` may not differ in any row. Whether
that is all is held row by row by
research/workstreams/phase_2/market_caps_seventh_changes.py.

INPUTS, each already on disk (no call is made):
  members   the lab's monthly membership tables
  company   research.lab.company_numbers.number_for, with predecessors.csv
            and earlier_numbers.csv (the corrected mapping)
  sector    the company's SEC industry code, from its saved filing index
  prices    the name's own traded bars and its splits
            (research.lab.prices.own_bars, own_splits)
  counts    the company's SEC facts file (research.lab.market_cap.counts_from,
            accepted_counts); share_class_rulings.csv, visa_as_converted.csv
            and berkshire_class_b_terms.csv; market_cap_count_rulings.csv

A PRICE LEVEL on a day is read, for every month back to January 2016. No
price change, no return and no score: the pre-September-2021 lock is about
returns and is not touched.

WRITES research/data/panels/phase1/universe_<index>_build7.parquet (refused if
the file is already there) and results/build_universe_7.json: rows in, rows out,
what is missing by year and by sector (PROGRAM.md principle 7), where each
share count came from, every name the plausibility check took a market cap
from, and, for the 73 names, how the average sits against the ordinary count
it replaces.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/build_universe.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import share_counts_cover as cover  # noqa: E402  (starts on the scratch database)

from collections import Counter  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from datetime import date, timedelta  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import company_numbers as numbers  # noqa: E402
from research.lab import deals, engine_pin, market_cap, paths, prices, results, ruled_counts, share_classes, universe  # noqa: E402
from research.lab import share_count_candidates as rules  # noqa: E402
from research.lab0 import edgar_raw, guard  # noqa: E402

HERE = cover.HERE
OUT = HERE / "results" / "build_universe_7.json"
DEALS_REACH = timedelta(days=share_classes.AVERAGE_MAX_AGE_DAYS + deals.WITHIN)       # from the oldest count there can be back to its S-4
NOT_KNOWN = "sector not known"
BANDS = ("within 2%", "between 2% and 10%", "between 10% and 2x", "beyond 2x")


def band(ratio: float) -> str:
    off = abs(ratio - 1)
    return BANDS[0] if off <= 0.02 else BANDS[1] if off <= 0.10 else BANDS[3] if ratio > 2 or ratio < 0.5 else BANDS[2]


def frames(plausible=market_cap.PLAUSIBLE, *, holds: frozenset = market_cap.RULINGS, indexes=cover.INDEXES, keys=None, files=None,
           class_rulings=None) -> tuple[dict[str, pd.DataFrame], dict]:
    """({index: the table}, what was noted on the way). plausible=None leaves the plausibility check off:
    that is only for measuring what the check would flag (plausibility_check.py).

    holds, indexes, keys, files, class_rulings   the rulings of 25 Dec 2026 that hold, the indexes and the keys to make rows for (None: every
    member), the price files and the table of class rulings: only for putting a changed row down to one ruling, and for the two processes"""
    rulings = share_classes.read_rulings(class_rulings or HERE / "share_class_rulings.csv")
    from_reports = {"visa": share_classes.read_as_converted(HERE / "visa_as_converted.csv"),
                    "berkshire": share_classes.read_class_b_terms(HERE / "berkshire_class_b_terms.csv")}
    counts_ruled = ruled_counts.read()
    today, _ = cover.company_numbers()
    earlier = numbers.read_earlier([HERE / "predecessors.csv", HERE / "earlier_numbers.csv"])
    files = files or prices.default_files()
    deals_of: dict[str, dict | None] = {}
    page_missing: list[str] = []
    bars_of: dict[str, list] = {}
    splits_of: dict[str, list] = {}
    facts_of: dict[str, dict | None] = {}
    counts_of: dict[tuple[str, str], dict | None] = {}            # (company number, key): a key is walked with its own splits
    index_of: dict[str, dict] = {}
    no_split_file: set[str] = set()
    average_against_ordinary: Counter = Counter()
    by_ruling: dict[str, Counter] = {}

    def company(cik: str) -> dict:
        if cik not in index_of:
            index_of[cik] = {}
            for folder in (paths.raw("edgar", "submissions"), paths.raw("edgar_phase1", "submissions")):
                path = folder / f"CIK{cik}.submissions.json.gz"
                if path.is_file():
                    index_of[cik] = edgar_raw.read_json(path)
                    break
        return index_of[cik]

    tables, rows_in = {}, {}
    for index in indexes:
        members = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet")))
        if keys is not None:
            members = members[members["key"].isin(keys)]
        rows = []
        for item in members.itertuples():
            key = item.key
            as_of, entry = date.fromisoformat(str(item.as_of)[:10]), date.fromisoformat(str(item.entry)[:10])
            if key not in bars_of:
                bars_of[key] = prices.own_bars(key, files)
                try:
                    splits_of[key] = prices.share_splits(key, files)      # the third build: by the rulings on the split lists
                except FileNotFoundError:
                    splits_of[key] = []
                    no_split_file.add(key)
            cik = numbers.number_for(key, as_of, entry, today, earlier)
            if cik and cik not in facts_of:
                facts_of[cik] = cover.facts_file(cik)
            facts = facts_of.get(cik) if cik else None
            if cik and (cik, key) not in counts_of:
                counts_of[(cik, key)] = market_cap.accepted_counts(market_cap.counts_from(facts, rulings=holds), splits_of[key]) if facts is not None else None
            counts = counts_of.get((cik, key)) if cik else None
            if cik and market_cap.DEAL in holds:
                if cik not in deals_of:
                    deals_of[cik] = deals.on_disk(cik)
                if deals_of[cik] is None or any(first <= as_of and last > as_of - DEALS_REACH for first, last in deals_of[cik]["pages_not_on_disk"]):
                    page_missing.append(f"{index} {as_of} {key} {cik}")
            ruling = share_classes.ruling_on(rulings, key, as_of)
            class_count = None
            if ruling is not None and ruling != "none":
                class_count = share_classes.count_on(key, as_of, rulings=rulings, companyfacts=facts, from_reports=from_reports,
                                                     splits=splits_of[key], reading=holds)
            filing_index = company(cik) if cik else {}
            row = universe.row(key=key, universe=index, month=item.month, as_of=as_of, cik=cik,
                               sic=filing_index.get("sic") or None, industry=filing_index.get("sicDescription") or None,
                               counts=counts, bars=bars_of[key], splits=splits_of[key], class_ruling=ruling, class_count=class_count,
                               plausible=plausible, deals=deals_of.get(cik), rulings=holds,
                               ruled=ruled_counts.on(counts_ruled, index=index, key=key, as_of=as_of, cik=cik, companyfacts=facts))
            rows.append(row)
            if ruling is not None:
                mine = by_ruling.setdefault(ruling, Counter())
                mine["name_months"] += 1
                mine["with a count from its ruling" if class_count is not None else "no count from its ruling"] += 1
                if ruling == "average" and class_count is not None and counts is not None:
                    ordinary = rules.count_on(counts["log"], counts["sources"], as_of)["count"]
                    if ordinary is not None:
                        since = market_cap.split_scaling(ordinary, market_cap.count_before(ordinary, counts["sources"][ordinary["source"]]),
                                                         splits_of[key], as_of)["factor"]
                        average_against_ordinary["name_months_with_both"] += 1
                        average_against_ordinary[f"ordinary over average {band(ordinary['value'] * since / class_count['value'])}"] += 1
        tables[index] = pd.DataFrame(rows, columns=list(universe.COLUMNS))
        rows_in[index] = len(members)
    return tables, {"no_split_file": sorted(no_split_file), "splits_of": splits_of, "rows_in": rows_in, "page_missing": page_missing,
                    "average_against_ordinary": dict(average_against_ordinary),
                    "by_ruling": {kind: dict(counter) for kind, counter in by_ruling.items()}}


def _of_one(index: str) -> tuple[dict[str, pd.DataFrame], dict]:
    return frames(indexes=(index,))


def _offline() -> None:
    """A worker refuses the network for as long as it lives: the block is lifted when its holder is thrown away, so the holder is kept."""
    from research.lab import pull

    _HELD.append(pull.no_network())
    _HELD[-1].__enter__()


_HELD: list = []


def together(noted: list[dict]) -> dict:
    """What the two processes noted, as one: lists joined, counts added up."""
    by_ruling: dict[str, Counter] = {}
    for one in noted:
        for kind, counted in one["by_ruling"].items():
            by_ruling.setdefault(kind, Counter()).update(counted)
    return {"no_split_file": sorted({name for one in noted for name in one["no_split_file"]}), "rows_in": {index: n for one in noted for index, n in one["rows_in"].items()},
            "page_missing": [line for one in noted for line in one["page_missing"]],
            "average_against_ordinary": dict(sum((Counter(one["average_against_ordinary"]) for one in noted), Counter())),
            "by_ruling": {kind: dict(counted) for kind, counted in by_ruling.items()}}


def main() -> int:
    paths_of = {index: paths.panels("phase1", f"universe_{index}_build7.parquet") for index in cover.INDEXES}
    for path in (OUT, *paths_of.values()):
        if path.is_file():
            raise results.ResultExistsError(f"{path} is already there. Nothing is written over: move it aside first.")

    with ProcessPoolExecutor(len(cover.INDEXES), initializer=_offline) as pool:
        got_of = list(pool.map(_of_one, cover.INDEXES))
    tables, noted = {index: frame for one, _ in got_of for index, frame in one.items()}, together([one for _, one in got_of])
    if noted["page_missing"]:
        raise SystemExit(f"{len(noted['page_missing'])} member months need a filing list, or a page of one, that is not on disk. Nothing is written. First: {noted['page_missing'][:5]}")
    not_opened = ruled_counts.not_opened(ruled_counts.read(), [(index, row.ticker, row.date) for index, frame in tables.items() for row in frame.itertuples()])
    if not_opened:
        raise SystemExit(f"the table of ruled counts does not open the months it says. Nothing is written: {not_opened}")
    report = {"run": engine_pin.stamp(), "market_cap_version": market_cap.VERSION, "acceptance_rule": market_cap.ACCEPTANCE_RULE,
              "shell_under_shares": market_cap.SHELL_UNDER, "plausible_dollars": list(market_cap.PLAUSIBLE),
              "average_max_age_days": share_classes.AVERAGE_MAX_AGE_DAYS,
              "adv_days": universe.ADV_DAYS, "max_price_age_days": universe.MAX_PRICE_AGE_DAYS, "indexes": {}}
    for index, frame in tables.items():
        frame.to_parquet(paths_of[index], index=False)

        def missing(chosen: pd.DataFrame) -> dict:
            n = len(chosen)
            pct = lambda count: round(100 * int(count) / n, 1) if n else None  # noqa: E731
            return {"rows": n, "no_company_number_pct": pct(chosen["cik"].isna().sum()),
                    "no_price_pct": pct(chosen["close"].isna().sum()),
                    "stale_price_pct": pct((chosen["price_stale"] == True).sum()),  # noqa: E712
                    "no_market_cap_pct": pct(chosen["market_cap"].isna().sum()),
                    "no_dollar_volume_pct": pct(chosen["adv_dollar"].isna().sum())}

        per_month = frame.groupby("month").size()
        implausible = frame[frame["no_market_cap_why"] == market_cap.IMPLAUSIBLE]
        report["indexes"][index] = {
            "rows_in": noted["rows_in"][index], "rows_out": len(frame), "months": int(frame["month"].nunique()),
            "members_a_month": [int(per_month.min()), int(per_month.max())],
            "companies": int(frame["cik"].nunique()), "names": int(frame["ticker"].nunique()),
            "all": missing(frame),
            "no_market_cap_why": dict(Counter(frame["no_market_cap_why"].dropna()).most_common()),
            "share_count_source": dict(Counter(frame["share_count_source"].dropna()).most_common()),
            "share_count_how": dict(Counter(frame["share_count_how"].dropna()).most_common()),
            "the_plausibility_check_took_the_market_cap_from": {
                "name_months": len(implausible), "names": int(implausible["ticker"].nunique()),
                "under_the_range": int((implausible["market_cap_unchecked"] < market_cap.PLAUSIBLE[0]).sum()),
                "over_the_range": int((implausible["market_cap_unchecked"] > market_cap.PLAUSIBLE[1]).sum()),
                "by_name": Counter(implausible["ticker"]).most_common()},
            "by_year": {year: missing(frame[frame["month"].str[:4] == year]) for year in sorted(frame["month"].str[:4].unique())},
            "by_sector": {sector: missing(frame[frame["sector"].fillna(NOT_KNOWN) == sector])
                          for sector in sorted(frame["sector"].fillna(NOT_KNOWN).unique())},
            "the_names_with_no_price_most": Counter(frame[frame["close"].isna()]["ticker"]).most_common(15),
            "the_names_with_a_stale_price_most": Counter(frame[frame["price_stale"] == True]["ticker"]).most_common(15)}  # noqa: E712
    report["names_with_more_than_one_class_by_ruling"] = noted["by_ruling"]
    report["the_73_names_average_against_the_ordinary_count_it_replaces"] = noted["average_against_ordinary"]
    report["names_with_a_piece_that_has_no_split_adjusted_file"] = noted["no_split_file"]
    results.write_new(OUT, report, default=str)
    guard.assert_scratch(paths.scratch_db())

    for index, got in report["indexes"].items():
        print(f"\n{index}: rows in {got['rows_in']}, rows out {got['rows_out']}, {got['months']} months, members a month "
              f"{got['members_a_month']}, {got['names']} names, {got['companies']} companies")
        print(f"   missing, all rows: {got['all']}")
        print(f"   no market cap, why: {got['no_market_cap_why']}")
        print(f"   share count from: {got['share_count_source']}")
        print(f"   share count how: {got['share_count_how']}")
        took = got["the_plausibility_check_took_the_market_cap_from"]
        print(f"   the plausibility check: {took['name_months']} name-months, {took['names']} names (under {took['under_the_range']}, "
              f"over {took['over_the_range']}): {took['by_name'][:40]}")
        for year, row in got["by_year"].items():
            print(f"   {year}: no price {row['no_price_pct']}% | stale {row['stale_price_pct']}% | no market cap "
                  f"{row['no_market_cap_pct']}% | no company number {row['no_company_number_pct']}%")
        for sector, row in got["by_sector"].items():
            print(f"   {sector:26s} rows {row['rows']:6d} | no price {row['no_price_pct']}% | no market cap {row['no_market_cap_pct']}%")
        print(f"   no price, the most: {got['the_names_with_no_price_most'][:10]}")
        print(f"   stale price, the most: {got['the_names_with_a_stale_price_most'][:10]}")
    print(f"\nnames with more than one class, by ruling: {report['names_with_more_than_one_class_by_ruling']}")
    print(f"the 73 names, the average against the ordinary count it replaces: {report['the_73_names_average_against_the_ordinary_count_it_replaces']}")
    print(f"names with a piece that has no split-adjusted file: {report['names_with_a_piece_that_has_no_split_adjusted_file']}")
    print(f"wrote {OUT.name} and {[path.name for path in paths_of.values()]}")
    return 0


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        raise SystemExit(main())
