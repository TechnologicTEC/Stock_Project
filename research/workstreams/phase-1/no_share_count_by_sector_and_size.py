"""Which name-dates have no market cap under the owner's share-count rule, by sector
and by size? (the owner, 5 Dec 2026: "Report the 8% of name-dates with no market
cap by sector and size, and add it to the lab README.")

A name-date has no market cap when it has no share count under the rule: the
newer of the cover-page count and the engine's tag, no more than 200 days old
(research.lab.market_cap, registry phase_1_decisions, share_count_rule). No
fallback. This counts where those name-dates sit. Written and committed before
it is run. Nothing is chosen or changed by it.

WHAT IS COUNTED. Every row of the two monthly membership tables, 2016-01 to
2026-12. The company a key was in a month is research.lab.company_numbers
.number_for, with predecessors.csv and earlier_numbers.csv: the CORRECTED
mapping. So the total without a count is a little under the 8.1% measured on
5 Dec with the old mapping; both are printed.

BY SECTOR: the lab's one sector source, the SEC industry code of the month's
company (research.lab.sectors.bucket_for_sic; the code from the company's
saved filing index). A company with no saved index or no code is "sector not
known", counted apart from "General".

BY SIZE, two ways:
  1. The index: S&P 500 (large companies) and S&P 400 (mid-sized).
  2. Inside each index, thirds by a ROUGH market cap, cut each month over all
     of that index's members. Rough, because a name with no count under the
     rule has no real market cap to rank it by:
       rough count   the newest count public on the day at ANY age, from the
                     cover page or the engine's tag; where there is none, the
                     basic average count at any age. Not scaled for a split.
       price         the close as traded on or within 10 days before the
                     as-of day, from the name's own raw price file (the first
                     pull's; the earlier-ticker pull's for days before it).
                     The rulings on which bars are a company's own are not
                     applied here; the universe table (task 2.12) applies them.
     A name-date with no rough count or no price is "cannot be sized".
     A price level on a day is read; no price change and no return.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/no_share_count_by_sector_and_size.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import share_counts_cover as cover  # noqa: E402  (starts on the scratch database)

import json  # noqa: E402
from bisect import bisect_right  # noqa: E402
from collections import Counter  # noqa: E402
from datetime import date, timedelta  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import company_numbers as numbers  # noqa: E402
from research.lab import engine_pin, market_cap, paths, sectors, share_counts  # noqa: E402
from research.lab0 import edgar_raw, guard, past_prices  # noqa: E402

HERE = cover.HERE
OUT = HERE / "results" / "no_share_count_by_sector_and_size.json"
PRICE_WITHIN_DAYS = 10
THIRDS = ("largest third", "middle third", "smallest third")
NOT_KNOWN, NOT_SIZED = "sector not known", "cannot be sized"


def main() -> int:
    today, _ = cover.company_numbers()
    earlier = numbers.read_earlier([HERE / "predecessors.csv", HERE / "earlier_numbers.csv"])
    facts_cache: dict[str, dict | None] = {}
    sic_cache: dict[str, str | None] = {}
    price_cache: dict[str, tuple[list, list]] = {}

    def sources(cik: str) -> dict | None:
        if cik not in facts_cache:
            facts = cover.facts_file(cik)
            if facts is None:
                facts_cache[cik] = None
            else:
                got = market_cap.counts_from(facts)
                got["average"] = share_counts.average_series(facts, "us-gaap", "WeightedAverageNumberOfSharesOutstandingBasic")
                facts_cache[cik] = got
        return facts_cache[cik]

    def sector(cik: str | None) -> str:
        if not cik:
            return NOT_KNOWN
        if cik not in sic_cache:
            sic_cache[cik] = None
            for folder in (paths.raw("edgar", "submissions"), paths.raw("edgar_phase1", "submissions")):
                path = folder / f"CIK{cik}.submissions.json.gz"
                if path.is_file():
                    sic_cache[cik] = edgar_raw.read_json(path).get("sic")
                    break
        return sectors.bucket_for_sic(sic_cache[cik]) or NOT_KNOWN

    def close_on(key: str, day: date) -> float | None:
        if key not in price_cache:
            rows = {}
            for folder in ("phase1_2016_earlier", "phase1_2016"):          # the first pull wins on a shared day
                path = paths.raw("alpaca", folder, "raw") / f"{past_prices.file_stem(key)}.json"
                if path.is_file():
                    rows.update({row[0]: row[1] for row in json.loads(path.read_text(encoding="utf-8"))["rows"] if row[1]})
            days = sorted(rows)
            price_cache[key] = (days, [rows[d] for d in days])
        days, closes = price_cache[key]
        i = bisect_right(days, day.isoformat())
        if not i or days[i - 1] < (day - timedelta(days=PRICE_WITHIN_DAYS)).isoformat():
            return None
        return float(closes[i - 1])

    rows = []
    for index in cover.INDEXES:
        table = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet")))
        for item in table.itertuples():
            as_of, entry = date.fromisoformat(str(item.as_of)[:10]), date.fromisoformat(str(item.entry)[:10])
            cik = numbers.number_for(item.key, as_of, entry, today, earlier)
            got = sources(cik) if cik else None
            row = {"index": index, "month": item.month, "key": item.key, "sector": sector(cik), "has_count": False,
                   "why": None, "rough_cap": None}
            if got is None:
                row["why"] = "no SEC company number" if not cik else "no facts file"
            else:
                order = [("cover page", got["cover page"]), ("engine tag", got["engine tag"])]
                count = share_counts.newest_of(order, as_of, market_cap.MAX_AGE_DAYS)
                any_age = share_counts.newest_of(order, as_of)
                row["has_count"] = count is not None
                if count is None:
                    row["why"] = (f"the newest count is over {market_cap.MAX_AGE_DAYS} days old" if any_age is not None
                                  else "no count filed by the day under either source")
                rough = any_age or share_counts.as_of(got["average"], as_of)
                price = close_on(item.key, as_of)
                if rough is not None and price is not None and rough["value"] > 0:
                    row["rough_cap"] = rough["value"] * price
            rows.append(row)

    # thirds by rough market cap, cut each month inside each index
    by_month: dict[tuple, list[dict]] = {}
    for row in rows:
        by_month.setdefault((row["index"], row["month"]), []).append(row)
    for members in by_month.values():
        sized = sorted((r for r in members if r["rough_cap"] is not None), key=lambda r: -r["rough_cap"])
        for rank, row in enumerate(sized):
            row["size"] = THIRDS[min(2, rank * 3 // len(sized))]
        for row in members:
            row.setdefault("size", NOT_SIZED)

    def cut(chosen: list[dict], field: str, order=None) -> dict:
        total, without = Counter(r[field] for r in chosen), Counter(r[field] for r in chosen if not r["has_count"])
        names = order or sorted(total, key=lambda name: -without[name])
        return {name: {"name_dates": total[name], "no_share_count": without[name],
                       "pct": round(100 * without[name] / total[name], 1) if total[name] else None} for name in names if total[name]}

    def whole(chosen: list[dict]) -> dict:
        without = [r for r in chosen if not r["has_count"]]
        return {"name_dates": len(chosen), "no_share_count": len(without), "pct": round(100 * len(without) / len(chosen), 1),
                "names_with_one": len({r["key"] for r in without}),
                "why": dict(Counter(r["why"] for r in without).most_common()),
                "by_sector": cut(chosen, "sector"), "by_size_third": cut(chosen, "size", (*THIRDS, NOT_SIZED)),
                "the_names_with_the_most": Counter(r["key"] for r in without).most_common(20)}

    out = {"run": engine_pin.stamp(),
           "what_this_is": "where the name-dates with no share count under the owner's rule sit; the corrected company-number "
                           "mapping; no price change, return or score read",
           "measured_on_5_dec_with_the_old_mapping": {"name_dates": 119347, "no_share_count": 119347 - 109628, "pct": 8.1},
           "all": whole(rows), **{index: whole([r for r in rows if r["index"] == index]) for index in cover.INDEXES},
           "before_2021_09": {index: whole([r for r in rows if r["index"] == index and r["month"] < cover.LOCK_MONTH])
                              for index in cover.INDEXES}}
    from research.lab import results  # noqa: E402  (the one door for a result file: it never writes over an earlier run)
    results.write_new(OUT, out)
    guard.assert_scratch(paths.scratch_db())

    for name in ("all", *cover.INDEXES):
        got = out[name]
        print(f"\n{name.upper()}: {got['no_share_count']} of {got['name_dates']} name-dates have no share count ({got['pct']}%), "
              f"{got['names_with_one']} names | why: {got['why']}")
        print("   by sector:")
        for sector_name, row in got["by_sector"].items():
            print(f"      {sector_name:26s} {row['no_share_count']:5d} of {row['name_dates']:6d}  {row['pct']:5.1f}%")
        print("   by size third (rough market cap, cut each month):")
        for size, row in got["by_size_third"].items():
            print(f"      {size:26s} {row['no_share_count']:5d} of {row['name_dates']:6d}  {row['pct']:5.1f}%")
        print(f"   the names with the most: {got['the_names_with_the_most'][:12]}")
    print(f"\nwrote {OUT.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
