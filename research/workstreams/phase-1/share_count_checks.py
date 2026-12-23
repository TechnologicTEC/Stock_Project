"""Two checks for a wrong share count, measured (the owner, 5 Dec 2026: "measure
the share-count checks, and bring numbers before changing anything"). NOTHING
IS CHANGED: no count is dropped, capped or corrected, and the universe table
is not rebuilt. Written and committed before it is run.

Why: the share-count rule takes a count as filed, and a few are wrong by a
factor of a thousand or more (CHANGELOG.md, 5 Dec; found by looking at the
largest and smallest market caps): Garmin, Packaging Corp, Public Storage,
NetApp.

THE COUNTS LOOKED AT. For each company, the counts the rule would use through
time: at every day one of its counts was filed, the newer of the cover-page
count and the engine's tag public that day (no age limit here, so that a
count's neighbours are always there). A count is in the list once, in the
order it became the rule's count. Its "rows" are the name-months of the
universe that use it under the rule as it stands (200 days).

THE OWNER'S TWO CHECKS, each on a count C:
  P  against the company's PREVIOUS count (the one before it in that list).
  A  against the company's AVERAGE count: the newest basic average count
     (us-gaap WeightedAverageNumberOfSharesOutstandingBasic, any period
     length) that was public on the day C was filed.
Each compares C with the other figure scaled by every KNOWN split between the
two days (the lab's own splits, research.lab.prices.own_splits). C is FLAGGED
when it is more than 2 times, or less than half of, that figure. A check with
nothing to compare against says so and flags nothing.

WHAT IS "WRONG" AND WHAT IS "GOOD", so that a check can be scored. Nobody has
labelled the counts, and the lead does not judge them one by one. The
evidence used is a count's two neighbours in the list:
  a SPIKE             C is more than 2x or less than half of BOTH the count
                      before it and the count after it (splits allowed for),
                      and those two are within 2x of each other. It went
                      wrong and came back. Counted as WRONG.
  the count after a   it is as good as its other neighbours, and it is
  spike               flagged by check P only because the count before it was
                      wrong. Counted as GOOD, wrongly flagged.
  a LASTING CHANGE    C is more than 2x or less than half of the count before
                      it and the count after it agrees with C. A real change
                      (a merger, a large issue, a split the lab does not
                      know) or an error that lasts. NOT JUDGED: listed by
                      name for the owner.
  no later count      C is the company's last count: not judged.
The four known examples are looked up by name and each check's answer on
them is printed, whatever the neighbours say.

ALSO PRINTED: for every count flagged by either check, whether it came from
the cover page or from the engine's tag (the live score uses the engine's
tag: a wrong one there is a fault of the website's too).

Lists, saved SEC facts files and the lab's split events only. No call. No
price change, no return, no score.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/share_count_checks.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import share_counts_cover as cover  # noqa: E402  (starts on the scratch database)

from collections import Counter  # noqa: E402
from datetime import date  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import company_numbers as numbers  # noqa: E402
from research.lab import engine_pin, market_cap, paths, prices, results, share_counts  # noqa: E402
from research.lab0 import guard, splits as split_events  # noqa: E402

HERE = cover.HERE
OUT = HERE / "results" / "share_count_checks.json"
TIMES = 2.0
KNOWN_BAD = {"GRMN": "2016-04-25", "PKG": "2023-04-28", "PSA": "2016-05-05", "NTAP": "2024-02-23"}   # key: the day the count describes


def far(ratio: float | None) -> bool:
    return ratio is not None and (ratio > TIMES or ratio < 1 / TIMES)


def against(count: dict, other: dict | None, events: list) -> float | None:
    """count over `other` scaled by every known split between the two days; None with nothing to compare."""
    if other is None or not other["value"]:
        return None
    if count["on"] >= other["on"]:
        scaled = other["value"] * split_events.factor_between(events, other["on"], count["on"])
    else:
        scaled = other["value"] / split_events.factor_between(events, count["on"], other["on"])
    return count["value"] / scaled if scaled else None


def counts_through_time(sources: dict) -> list[dict]:
    """The counts the rule would use, in the order each became the rule's count (no age limit)."""
    order = [("cover page", sources["cover page"]), ("engine tag", sources["engine tag"])]
    out: list[dict] = []
    for day in sorted({c["filed"] for _, series in order for c in series}):
        now = share_counts.newest_of(order, day)
        if now and (not out or (now["source"], now["on"], now["value"]) != (out[-1]["source"], out[-1]["on"], out[-1]["value"])):
            out.append({k: now[k] for k in ("source", "on", "filed", "value")})
    return out


def main() -> int:
    today, _ = cover.company_numbers()
    earlier = numbers.read_earlier([HERE / "predecessors.csv", HERE / "earlier_numbers.csv"])
    files = prices.default_files()
    company: dict[str, dict] = {}           # cik -> {"key", "list", "average", "splits"}
    rows_using: Counter = Counter()         # (cik, source, on, value) -> name-months that use it under the rule
    name_months = 0
    for index in cover.INDEXES:
        table = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet")))
        for item in table.itertuples():
            as_of, entry = date.fromisoformat(str(item.as_of)[:10]), date.fromisoformat(str(item.entry)[:10])
            cik = numbers.number_for(item.key, as_of, entry, today, earlier)
            if not cik:
                continue
            if cik not in company:
                facts = cover.facts_file(cik)
                if facts is None:
                    company[cik] = {}
                else:
                    sources = market_cap.counts_from(facts)
                    try:
                        events = prices.own_splits(item.key, files)
                    except FileNotFoundError:
                        events = []
                    company[cik] = {"key": item.key, "sources": sources, "list": counts_through_time(sources), "splits": events,
                                    "average": share_counts.average_series(facts, "us-gaap", "WeightedAverageNumberOfSharesOutstandingBasic")}
            got = company[cik]
            if not got:
                continue
            used = share_counts.newest_of([("cover page", got["sources"]["cover page"]), ("engine tag", got["sources"]["engine tag"])],
                                          as_of, market_cap.MAX_AGE_DAYS)
            if used:
                name_months += 1
                rows_using[(cik, used["source"], used["on"], used["value"])] += 1

    judged = []
    for cik, got in company.items():
        if not got:
            continue
        counts, events = got["list"], got["splits"]
        for i, count in enumerate(counts):
            rows = rows_using.get((cik, count["source"], count["on"], count["value"]), 0)
            before, after = (counts[i - 1] if i else None), (counts[i + 1] if i + 1 < len(counts) else None)
            p = against(count, before, events)
            a = against(count, share_counts.as_of(got["average"], count["filed"]), events)
            to_after = against(count, after, events)
            if before is None:
                kind = "the company's first count"
            elif far(p) and after is None:
                kind = "far from the count before, and no later count"
            elif far(p) and far(to_after) and not far(against(after, before, events)):
                kind = "a spike (wrong)"
            elif far(p) and i >= 2 and judged and judged[-1]["cik"] == cik and judged[-1]["kind"] == "a spike (wrong)":
                kind = "the count after a spike (good)"
            elif far(p):
                kind = "a lasting change (not judged)"
            else:
                kind = "near the count before"
            judged.append({"cik": cik, "key": got["key"], "source": count["source"], "on": count["on"].isoformat(),
                           "filed": count["filed"].isoformat(), "value": count["value"], "rows": rows,
                           "vs_previous": None if p is None else round(p, 4), "vs_average": None if a is None else round(a, 4),
                           "flag_previous": far(p), "flag_average": far(a), "kind": kind})

    used_counts = [c for c in judged if c["rows"]]

    def tally(chosen: list[dict]) -> dict:
        return {"counts": len(chosen), "rows": sum(c["rows"] for c in chosen),
                "by_kind": {kind: {"counts": n, "rows": sum(c["rows"] for c in chosen if c["kind"] == kind)}
                            for kind, n in Counter(c["kind"] for c in chosen).most_common()},
                "by_source": dict(Counter(c["source"] for c in chosen))}

    spikes = [c for c in used_counts if c["kind"] == "a spike (wrong)"]
    out = {"run": engine_pin.stamp(), "what_this_is": "a measurement; nothing is dropped, capped or corrected",
           "times": TIMES, "companies": sum(bool(c) for c in company.values()), "name_months_with_a_count": name_months,
           "counts_used_by_a_name_month": tally(used_counts),
           "check_P_flags_against_the_previous_count": tally([c for c in used_counts if c["flag_previous"]]),
           "check_A_flags_against_the_average_count": tally([c for c in used_counts if c["flag_average"]]),
           "check_A_nothing_to_compare": tally([c for c in used_counts if c["vs_average"] is None]),
           "flagged_by_both": tally([c for c in used_counts if c["flag_previous"] and c["flag_average"]]),
           "the_spikes": {"counts": len(spikes), "rows": sum(c["rows"] for c in spikes),
                          "caught_by_P": sum(c["flag_previous"] for c in spikes), "caught_by_A": sum(c["flag_average"] for c in spikes),
                          "A_had_nothing_to_compare": sum(c["vs_average"] is None for c in spikes),
                          "by_source": dict(Counter(c["source"] for c in spikes))},
           "the_known_examples": [c for c in judged if KNOWN_BAD.get(c["key"]) == c["on"]],
           "every_count_flagged_by_either_check": sorted((c for c in used_counts if c["flag_previous"] or c["flag_average"]),
                                                         key=lambda c: (c["key"], c["on"]))}
    results.write_new(OUT, out)
    guard.assert_scratch(paths.scratch_db())

    print(f"companies: {out['companies']} | name-months with a count: {name_months} | distinct counts they use: {len(used_counts)}")
    for title, key in (("CHECK P, against the previous count: flagged", "check_P_flags_against_the_previous_count"),
                       ("CHECK A, against the average count: flagged", "check_A_flags_against_the_average_count"),
                       ("flagged by BOTH", "flagged_by_both"), ("check A had nothing to compare", "check_A_nothing_to_compare")):
        got = out[key]
        print(f"\n{title}: {got['counts']} counts, {got['rows']} rows | from {got['by_source']}")
        for kind, n in got["by_kind"].items():
            print(f"      {n['counts']:5d} counts {n['rows']:6d} rows  {kind}")
    print(f"\nTHE SPIKES (wrong by their neighbours): {out['the_spikes']}")
    print("\nTHE KNOWN EXAMPLES:")
    for c in out["the_known_examples"]:
        print(f"   {c['key']:5s} {c['source']:10s} describes {c['on']} value {c['value']:,.0f} rows {c['rows']} | against previous "
              f"{c['vs_previous']} flagged {c['flag_previous']} | against average {c['vs_average']} flagged {c['flag_average']} | {c['kind']}")
    print("\nEVERY FLAGGED COUNT FROM THE ENGINE'S TAG:")
    for c in out["every_count_flagged_by_either_check"]:
        if c["source"] == "engine tag":
            print(f"   {c['key']:6s} describes {c['on']} value {c['value']:,.0f} rows {c['rows']} | P {c['vs_previous']} A {c['vs_average']} | {c['kind']}")
    print("\nLASTING CHANGES AND UNJUDGED, flagged by P, with the most rows:")
    lasting = sorted((c for c in used_counts if c["flag_previous"] and c["kind"] != "a spike (wrong)"
                      and c["kind"] != "the count after a spike (good)"), key=lambda c: -c["rows"])
    for c in lasting[:25]:
        print(f"   {c['key']:6s} {c['source']:10s} {c['on']} value {c['value']:,.0f} rows {c['rows']} | P {c['vs_previous']} A {c['vs_average']} | {c['kind']}")
    print(f"\nwrote {OUT.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
