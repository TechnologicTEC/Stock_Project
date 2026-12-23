"""What the owner's plausibility check flags, MEASURED BEFORE IT IS ADOPTED (the owner,
5 Dec 2026, about 7:25pm NZ: "Add a final plausibility check on every count,
ordinary or average: if price x count is outside $0.2 billion to $6
trillion, no market cap that month, and list the name. Measure what it flags
before adopting it"). No table is written. Written and committed before it
is run.

WHAT IS MEASURED. Every row the universe build would make (build_universe
.frames, the same code path as the build) with the check LEFT OFF, so that
every name-month has the market cap version 1 gives it before the check. A
name-month is FLAGGED when that figure is under 200,000,000 or over
6,000,000,000,000 dollars.

HOW IT IS READ, written before the run (CHANGELOG.md, the owner's seven answers).
He has ruled the check and set no condition on it, so this is a report to
him and not a gate, with two things fixed beforehand:
  (a) A TRIPWIRE. If the check flags more than 1% of the name-months that
      have a market cap, something is broken (a price or a count in the
      wrong units across the board) and the work STOPS.
  (b) TWO LISTS. For each flagged name-month, the name's NEAREST UNFLAGGED
      month is found (nearest in time, earlier on a tie) and the two share
      counts are put on one share basis by the name's known splits.
        LEVEL        the flagged month's count is within 2x of that month's.
                     The count is the name's usual one, and it is the PRICE
                     that puts the market cap outside the range: a small
                     company that fell under $0.2 billion. This is what the
                     check costs in right counts.
        OUT OF LINE  the count is not within 2x of it, or the name has no
                     unflagged month at all. A wrong count, a shell
                     company's count, an average in thousands. Also a real
                     company that issued or cancelled more than half its
                     shares between the two months: the list is by name so
                     that it can be read.
      Both lists go to the owner by name, and the LEVEL list goes in the lab's
      README as a limit of the market cap.

ALSO PRINTED: the flagged name-months by index, by year, by sector, by where
the count came from, and under or over the range; and the known wrong counts
(Hexcel, Dow, EchoStar) looked up by name.

Lists and saved files only. A price LEVEL on a day is read; no price change,
no return, no score. No call.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/plausibility_check.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import build_universe as build  # noqa: E402  (starts on the scratch database)

from collections import Counter  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import engine_pin, market_cap, paths, results  # noqa: E402
from research.lab0 import guard, splits as split_events  # noqa: E402

OUT = build.HERE / "results" / "plausibility_check.json"
LOW, HIGH = market_cap.PLAUSIBLE
TRIPWIRE = 0.01
KNOWN = ("HXL", "DOW", "ECHO")


def main() -> int:
    tables, noted = build.frames(plausible=None)
    out = {"run": engine_pin.stamp(), "what_this_is": "what the plausibility check would flag, measured with the check off; no table is written",
           "range_dollars": [LOW, HIGH], "indexes": {}}
    flagged_all, with_cap_all = 0, 0
    lists = {"LEVEL": [], "OUT OF LINE": []}
    for index, frame in tables.items():
        have = frame[frame["market_cap"].notna()].copy()
        have["flagged"] = (have["market_cap"] < LOW) | (have["market_cap"] > HIGH)
        flagged = have[have["flagged"]]
        flagged_all += len(flagged)
        with_cap_all += len(have)
        kinds = Counter()
        for key, mine in have.groupby("ticker"):
            if not mine["flagged"].any():
                continue
            events = noted["splits_of"].get(key, [])
            fine = mine[~mine["flagged"]]
            runs = {"LEVEL": [], "OUT OF LINE": []}
            for row in mine[mine["flagged"]].itertuples():
                kind, beside = "OUT OF LINE", None
                if len(fine):
                    gaps = fine["date"].map(lambda day: abs((day - row.date).days))
                    near = fine.loc[gaps.idxmin()]                      # the nearest in time; the earlier one on a tie
                    later = max(row.date, near["date"])                 # both counts on the share basis of the later day
                    ratio = (row.shares * split_events.factor_between(events, row.date, later)) / \
                        (near["shares"] * split_events.factor_between(events, near["date"], later))
                    beside = {"month": near["month"], "shares": float(near["shares"]), "flagged_over_it": round(float(ratio), 4)}
                    if 0.5 <= ratio <= 2.0:
                        kind = "LEVEL"
                kinds[kind] += 1
                runs[kind].append({"month": row.month, "close": float(row.close), "shares": float(row.shares),
                                   "market_cap_unchecked": float(row.market_cap), "source": row.share_count_source,
                                   "how": row.share_count_how, "nearest_unflagged_month": beside})
            for kind, rows in runs.items():
                if rows:
                    lists[kind].append({"key": key, "index": index, "name_months": len(rows), "first": rows[0]["month"], "last": rows[-1]["month"],
                                        "under_or_over": "under" if rows[0]["market_cap_unchecked"] < LOW else "over",
                                        "smallest": min(r["market_cap_unchecked"] for r in rows), "largest": max(r["market_cap_unchecked"] for r in rows),
                                        "sources": dict(Counter(r["source"] for r in rows)), "rows": rows})
        out["indexes"][index] = {
            "name_months_with_a_market_cap_before_the_check": len(have), "flagged": len(flagged),
            "flagged_pct": round(100 * len(flagged) / len(have), 3) if len(have) else None,
            "under_the_range": int((flagged["market_cap"] < LOW).sum()), "over_the_range": int((flagged["market_cap"] > HIGH).sum()),
            "names": int(flagged["ticker"].nunique()), "by_kind": dict(kinds),
            "by_year": dict(Counter(flagged["month"].str[:4]).most_common()),
            "by_sector": dict(Counter(flagged["sector"].fillna(build.NOT_KNOWN)).most_common()),
            "by_source": dict(Counter(flagged["share_count_source"]).most_common()),
            "by_how": dict(Counter(flagged["share_count_how"]).most_common())}
    share = flagged_all / with_cap_all if with_cap_all else 0.0
    everything = pd.concat(tables.values())
    known = {key: {"name_months_with_a_market_cap": int(everything[(everything["ticker"] == key) & everything["market_cap"].notna()].shape[0]),
                   "flagged": int(((everything["ticker"] == key) & ((everything["market_cap"] < LOW) | (everything["market_cap"] > HIGH))).sum()),
                   "months_flagged": sorted(everything[(everything["ticker"] == key) & ((everything["market_cap"] < LOW) | (everything["market_cap"] > HIGH))]["month"])}
             for key in KNOWN}
    out.update({"flagged_name_months": flagged_all, "name_months_with_a_market_cap_before_the_check": with_cap_all,
                "flagged_share": round(share, 5), "tripwire_share": TRIPWIRE, "the_tripwire_holds": share <= TRIPWIRE,
                "level": {"name_months": sum(r["name_months"] for r in lists["LEVEL"]), "names": len(lists["LEVEL"]),
                          "each": sorted(lists["LEVEL"], key=lambda r: -r["name_months"])},
                "out_of_line": {"name_months": sum(r["name_months"] for r in lists["OUT OF LINE"]), "names": len(lists["OUT OF LINE"]),
                                "each": sorted(lists["OUT OF LINE"], key=lambda r: -r["name_months"])},
                "the_known_wrong_counts": known})
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())

    print(f"name-months with a market cap before the check: {with_cap_all} | flagged: {flagged_all} ({100 * share:.3f}%) | "
          f"the tripwire (1%) holds: {out['the_tripwire_holds']}")
    for index, got in out["indexes"].items():
        print(f"\n{index}: {got}")
    for title, key in (("LEVEL (a right count, flagged for its price)", "level"), ("OUT OF LINE", "out_of_line")):
        got = out[key]
        print(f"\n{title}: {got['name_months']} name-months, {got['names']} names")
        for r in got["each"]:
            beside = r["rows"][0]["nearest_unflagged_month"]
            print(f"   {r['key']:6s} {r['index']} {r['name_months']:3d} months {r['first']} to {r['last']} {r['under_or_over']:5s} "
                  f"${r['smallest']:,.0f} to ${r['largest']:,.0f} | shares {r['rows'][0]['shares']:,.0f} | {r['sources']} | beside: {beside}")
    print(f"\nTHE KNOWN WRONG COUNTS: {known}")
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
