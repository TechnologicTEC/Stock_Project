"""The owner's rule for a wrong share count, measured BEFORE it is adopted (5 Dec
2026, about 4:20pm NZ): "A flagged count falls back to the last unflagged
count while it is under 200 days old. Compare against the last unflagged
count ... but measure that it removes the 20 false flags before adopting it.
Lasting jumps: where the cover page and the engine's tag disagree by more
than 2x, use the one consistent with the company's earlier counts; if neither
is, no market cap, and list the name."

NOTHING IS CHANGED BY THIS SCRIPT. Written and committed before it is run.

THE RULE AS MEASURED, for one company's counts in the order each became the
rule's count (share_count_checks.counts_through_time):
  - The first count is taken as it is: there is nothing to check it against.
  - A count is FLAGGED when it is more than 2 times, or less than half of,
    the LAST UNFLAGGED count, scaled by every known split between the two
    days. An unflagged count becomes the last unflagged count. A flagged one
    does not, so the count after a wrong one is checked against the last good
    one, not against the wrong one.
  - A name-month whose count is flagged uses the last unflagged count if that
    describes a day no more than 200 days before the month's as-of day;
    otherwise it has no market cap.
  - A LASTING JUMP is a flagged count whose next count is flagged too and
    within 2x of it. For one, the OTHER source's newest count public on the
    day it was filed is looked at (cover page for an engine-tag count and the
    other way; only if it describes a day within 200 days of the count's):
      the two sources disagree by more than 2x, and the other is within 2x of
        the last unflagged count      -> the other source is the one to use
      they disagree, and neither is   -> no market cap; the name is listed
      they AGREE with each other      -> NOT SETTLED by the owner's words: listed
      there is no other source        -> NOT SETTLED by the owner's words: listed
    The last two are counted with the name-months that would be left with no
    market cap if the rule were applied as written, so that he can see it.

WHAT MUST HOLD BEFORE IT IS ADOPTED (his condition): the 20 good counts that
the previous-count check wrongly flagged (each right after a spike;
results/share_count_checks.json) are NOT flagged by this rule.

Lists, saved SEC facts files and the lab's split events. No call. No price
change, return or score.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/share_count_fallback_check.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import share_count_checks as checks  # noqa: E402  (starts on the scratch database)

import json  # noqa: E402
from collections import Counter  # noqa: E402
from datetime import date  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import company_numbers as numbers  # noqa: E402
from research.lab import engine_pin, market_cap, paths, prices, results, share_counts  # noqa: E402
from research.lab0 import guard  # noqa: E402

cover, against, far = checks.cover, checks.against, checks.far
HERE = cover.HERE
OUT = HERE / "results" / "share_count_fallback_check.json"
MAX_AGE = market_cap.MAX_AGE_DAYS
OTHER = {"cover page": "engine tag", "engine tag": "cover page"}


def walked(counts: list[dict], sources: dict, events: list) -> list[dict]:
    """Each count with whether the rule flags it, the last unflagged count at that point, and for a
    lasting jump what the other source says."""
    out, good = [], None
    for count in counts:
        flagged = good is not None and far(against(count, good, events))
        out.append({**count, "flagged": flagged, "last_unflagged": good, "vs_last_unflagged": against(count, good, events) if good else None})
        if not flagged:
            good = count
    for i, item in enumerate(out):
        after = out[i + 1] if i + 1 < len(out) else None
        item["lasting"] = bool(item["flagged"] and after and after["flagged"] and not far(against(after, item, events)))
        if not item["lasting"]:
            continue
        other = share_counts.as_of(sources[OTHER[item["source"]]], item["filed"])
        if other is None or abs((item["on"] - other["on"]).days) > MAX_AGE:
            item["lasting_outcome"] = "only one source: not settled by the owner's words"
        elif not far(against(other, item, events)):
            item["lasting_outcome"] = "the two sources agree with each other: not settled by the owner's words"
        elif not far(against(other, item["last_unflagged"], events)):
            item["lasting_outcome"] = "the sources disagree; the other one fits the earlier counts: use it"
        else:
            item["lasting_outcome"] = "the sources disagree and neither fits the earlier counts: no market cap"
    return out


def main() -> int:
    earlier_run = json.loads((HERE / "results" / "share_count_checks.json").read_text(encoding="utf-8"))
    wrongly = {(c["cik"], c["source"], c["on"]) for c in earlier_run["every_count_flagged_by_either_check"]
               if c["kind"] == "the count after a spike (good)"}
    spikes = {(c["cik"], c["source"], c["on"]) for c in earlier_run["every_count_flagged_by_either_check"]
              if c["kind"] == "a spike (wrong)"}

    today, _ = cover.company_numbers()
    earlier = numbers.read_earlier([HERE / "predecessors.csv", HERE / "earlier_numbers.csv"])
    files = prices.default_files()
    company: dict[str, dict] = {}
    months = Counter()
    names_left: dict[str, Counter] = {}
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
                    walk = walked(checks.counts_through_time(sources), sources, events)
                    company[cik] = {"key": item.key, "sources": sources,
                                    "by_count": {(c["source"], c["on"], c["value"]): c for c in walk}, "walk": walk}
            got = company[cik]
            if not got:
                continue
            used = share_counts.newest_of([("cover page", got["sources"]["cover page"]), ("engine tag", got["sources"]["engine tag"])],
                                          as_of, MAX_AGE)
            if used is None:
                continue
            months["with a count today"] += 1
            count = got["by_count"][(used["source"], used["on"], used["value"])]
            count["rows"] = count.get("rows", 0) + 1
            if not count["flagged"]:
                months["count not flagged: unchanged"] += 1
                continue
            good = count["last_unflagged"]
            if (as_of - good["on"]).days <= MAX_AGE:
                what = "flagged: falls back to the last unflagged count"
            else:
                what = "flagged: the last unflagged count is over 200 days old, so no market cap"
            months[what] += 1
            kind = count.get("lasting_outcome") or "not a lasting jump"
            months[f"   of flagged, {kind}"] += 1
            if what.endswith("no market cap"):
                names_left.setdefault(kind, Counter())[item.key] += 1

    used_counts = [c for got in company.values() if got for c in got["walk"] if c.get("rows")]
    flagged = [c for c in used_counts if c["flagged"]]
    key_of = {id(c): cik for cik, got in company.items() if got for c in got["walk"]}
    ident = lambda c: (key_of[id(c)], c["source"], c["on"].isoformat())  # noqa: E731
    still_wrongly = [ident(c) for c in flagged if ident(c) in wrongly]
    spikes_flagged = sum(ident(c) in spikes for c in flagged)
    lasting = [c for c in flagged if c["lasting"]]
    out = {"run": engine_pin.stamp(), "what_this_is": "a measurement before adoption; nothing is changed",
           "distinct_counts_used": len(used_counts), "flagged_counts": len(flagged), "flagged_rows": sum(c["rows"] for c in flagged),
           "the_20_good_counts_after_a_spike": {"in_the_earlier_measurement": len(wrongly), "still_flagged_by_this_rule": len(still_wrongly),
                                               "which": still_wrongly},
           "the_23_spikes": {"in_the_earlier_measurement": len(spikes), "flagged_by_this_rule": spikes_flagged},
           "lasting_jumps": {"counts": len(lasting), "by_outcome": dict(Counter(c["lasting_outcome"] for c in lasting).most_common())},
           "name_months": dict(months),
           "names_left_with_no_market_cap_by_kind": {kind: {"names": len(names), "name_months": sum(names.values()),
                                                            "the_most": names.most_common(30)} for kind, names in names_left.items()},
           "his_condition_holds": len(still_wrongly) == 0}
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())

    print(f"distinct counts used: {len(used_counts)} | flagged against the last unflagged count: {len(flagged)} counts, {out['flagged_rows']} name-months")
    print(f"the 20 good counts after a spike: {out['the_20_good_counts_after_a_spike']}")
    print(f"the 23 spikes: {out['the_23_spikes']}")
    print(f"lasting jumps: {out['lasting_jumps']}")
    for what, n in months.items():
        print(f"   {n:7d}  {what}")
    for kind, got in out["names_left_with_no_market_cap_by_kind"].items():
        print(f"\nLEFT WITH NO MARKET CAP, {kind}: {got['names']} names, {got['name_months']} name-months: {got['the_most'][:24]}")
    print(f"\nHIS CONDITION HOLDS (none of the 20 is flagged): {out['his_condition_holds']}")
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
