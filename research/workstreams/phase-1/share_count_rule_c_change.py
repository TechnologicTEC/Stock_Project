"""Rule C with the owner's change, MEASURED BEFORE IT IS BUILT (the owner, 5 Dec 2026,
about 6:10pm NZ: "Rule C, with one change: the 'last accepted count' must be
from the same SEC company number. After a company-number change, or a shell
company's first real count, accept the first count at once. Measure that
this lets none of the known errors through, then build it.") NOTHING IS
CHANGED BY THIS SCRIPT. Written and committed before it is run.

THE CHANGE, MADE EXACT. The lead's reading, for the owner to see with the numbers:
  the same company   A walk is the counts of ONE SEC company number (one
  number             facts file). Nothing is carried across a change of
                     number, so the last accepted count is always the same
                     company's, and the first count filed under a new number
                     is that walk's first count, taken as it is. That is how
                     the walk was already made; nothing new is needed for it.
  a shell company's  The last accepted count is a shell company's when it is
  count              UNDER 100,000 SHARES. Why that figure, said before the
                     run: a new holding company files 100 or 1,000 shares
                     before it holds anything, and no member of either index
                     is known to have so few real shares. The run prints
                     every name-month whose count is under 100,000, and the
                     same measurement with the line at 10,000 and at
                     1,000,000 beside it, so that the figure can be judged.
  its first real     The next count that is far from a shell's count AND
  count              larger than it is accepted the day it is filed
                     (research.lab.share_count_candidates.walk, shell_under;
                     tested). A count that falls to a shell's size is a jump
                     like any other and waits.

ONE THING IS DIFFERENT FROM THE FIRST MEASUREMENT, and it is not the rule:
each KEY is walked with its own splits, as the build will do it. The first
measurement took a company's splits from the first key it met, and for
Alphabet that was GOOG, which has no price file. So rule C is measured again
here on the same footing, and the two are set side by side.

WHAT MUST HOLD BEFORE THE RULE IS BUILT (his condition: "this lets none of
the known errors through"). Written before the run. Under rule C with the
change:
  (1) none of the 22 wrong spikes of 5 Dec is used by a name-month;
  (2) no count of the four lasting errors rule C holds (Garmin's two runs,
      Arthur J. Gallagher's, TXNM Energy's) is used by a name-month;
  (3) the name-months on a WRONG count (a spike or a lasting error by the
      labels) are no more, name by name, than under rule C without the
      change. Those are Hexcel's and Dow's, which the owner has ruled known
      limits;
  (4) no count accepted "because the last accepted count was a shell
      company's" is labelled WRONG.
If any of the four fails: STOP, nothing is built, and it goes to the owner.

ALSO PRINTED: every count accepted after a shell's, by name; the name-months
that change between the two versions; the real changes still waiting; the
name-months left with no count.

THE SECOND RUN (5 Dec 2026, after the owner's answers of about 7:25pm NZ; the
first is kept as results/share_count_rule_c_change_run1.json). One thing
changes, and it is his ruling: "A zero count is no count: never accepted,
never the reference for the next count." Every count of zero is left out of
a company's counts before anything else is done
(share_count_candidates.without_zero_counts, tested), for all four versions.
The four conditions are the same and are judged on "C with the change" as
before. The first run failed condition (4) on one count that followed a
count of zero. He has said to build rule C as measured; this run is made so
that what is built has been measured as it is built. If a condition fails
again it is reported with the result and the build goes on as he ruled,
because he ruled with the first failure in front of him; a NEW kind of
failure (a wrong spike used, a held error used, more name-months on a wrong
count) STOPS the build.

Lists, saved SEC facts files and the lab's split events only. No call. No
price, no return, no score.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/share_count_rule_c_change.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import share_count_acceptance as base  # noqa: E402  (starts on the scratch database)

import json  # noqa: E402
from bisect import bisect_right  # noqa: E402
from collections import Counter  # noqa: E402
from datetime import date  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import company_numbers as numbers  # noqa: E402
from research.lab import engine_pin, market_cap, paths, prices, results, share_counts  # noqa: E402
from research.lab import share_count_candidates as rules  # noqa: E402
from research.lab0 import guard  # noqa: E402

cover = base.cover
HERE = cover.HERE
OUT = HERE / "results" / "share_count_rule_c_change.json"
SHELL_UNDER = 100_000
BESIDE = (10_000, 1_000_000)
PLAIN, CHANGED = "C as measured", "C with the change"
VERSIONS = {PLAIN: None, CHANGED: SHELL_UNDER, **{f"C with the line at {n:,}": n for n in BESIDE}}
HELD_BY_C = {("GRMN", "2016-04-25"), ("GRMN", "2018-07-30"), ("AJG", "2020-03-31"), ("TXNM", "2019-07-26")}   # (key, first day of the run)


def company_of(cik: str, key: str, files) -> dict:
    facts = cover.facts_file(cik)
    if facts is None:
        return {}
    sources = rules.without_zero_counts(market_cap.counts_from(facts))          # the second run: a zero count is no count
    try:
        events = prices.own_splits(key, files)
    except FileNotFoundError:
        events = []
    counts = rules.candidates(sources)
    return {"key": key, "cik": cik, "sources": sources, "splits": events, "counts": counts,
            "index": {(c["source"], c["on"], c["value"]): i for i, c in enumerate(counts)},
            "labels": rules.labels(sources, events), "jumps": rules.jumps(sources, events),
            "logs": {version: rules.walk(sources, events, "C", shell_under=line) for version, line in VERSIONS.items()}}


def main() -> int:
    earlier_run = json.loads(base.EARLIER.read_text(encoding="utf-8"))
    the_23 = {(c["cik"], c["source"], c["on"]): c for c in earlier_run["every_count_flagged_by_either_check"] if c["kind"] == "a spike (wrong)"}

    today, _ = cover.company_numbers()
    earlier = numbers.read_earlier([HERE / "predecessors.csv", HERE / "earlier_numbers.csv"])
    files = prices.default_files()
    company: dict[tuple[str, str], dict] = {}
    outcome = {version: Counter() for version in VERSIONS}
    used_rows = {version: Counter() for version in VERSIONS}                 # [(cik, key, index of the count used)]
    wrong = {version: Counter() for version in VERSIONS}                     # [key] name-months on a WRONG count
    lost = {version: Counter() for version in VERSIONS}
    held = {version: Counter() for version in VERSIONS}
    waiting_real = {version: Counter() for version in VERSIONS}              # [what is used] where the cause is a new level
    moved: Counter = Counter()                                               # [(key, under C, under the change)]
    small: Counter = Counter()                                               # [key] name-months whose count under the change is under the line
    name_months = 0
    for index in cover.INDEXES:
        table = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet")))
        for item in table.itertuples():
            as_of, entry = date.fromisoformat(str(item.as_of)[:10]), date.fromisoformat(str(item.entry)[:10])
            cik = numbers.number_for(item.key, as_of, entry, today, earlier)
            if not cik:
                continue
            if (cik, item.key) not in company:
                company[(cik, item.key)] = company_of(cik, item.key, files)
            got = company[(cik, item.key)]
            if not got:
                continue
            newest = share_counts.newest_of([(name, got["sources"][name]) for name in market_cap.SOURCES], as_of, market_cap.MAX_AGE_DAYS)
            if newest is None:
                continue
            name_months += 1
            k = got["index"][(newest["source"], newest["on"], newest["value"])]
            at = bisect_right(got["jumps"], k)
            cause = got["labels"][got["jumps"][at - 1]] if at else "no jump before it"
            said = {}
            for version in VERSIONS:
                gives = rules.count_on(got["logs"][version], got["sources"], as_of)
                if gives["count"] is None:
                    said[version] = "no count"
                    outcome[version][("no count", "", cause)] += 1
                    lost[version][item.key] += 1
                else:
                    u = got["index"][(gives["count"]["source"], gives["count"]["on"], gives["count"]["value"])]
                    verdict = base.judged(got["labels"][u])
                    as_today = gives["how"] == rules.AS_THE_RULE_STANDS
                    said[version] = "the newest count, as today" if as_today else "the last accepted count instead"
                    outcome[version][(said[version], verdict, "" if as_today else cause)] += 1
                    used_rows[version][(cik, item.key, u)] += 1
                    wrong[version][item.key] += verdict == "WRONG"
                    held[version][item.key] += not as_today
                    if version == CHANGED and gives["count"]["value"] < SHELL_UNDER:
                        small[item.key] += 1
                if said[version] != "the newest count, as today" and cause == rules.L_NEW_LEVEL:
                    waiting_real[version][said[version]] += 1
            if said[PLAIN] != said[CHANGED]:
                moved[(item.key, said[PLAIN], said[CHANGED])] += 1

    def used(version: str, got: dict, indexes) -> int:
        return sum(used_rows[version][(got["cik"], got["key"], i)] for i in indexes)

    spikes = []
    for (cik, source, on), was in sorted(the_23.items(), key=lambda kv: (kv[1]["key"], kv[0][2])):
        if (was["key"], on) == base.SPLIT_TIMING:
            continue
        total = Counter()
        for got in company.values():
            if got and got["cik"] == cik:
                hits = [i for i, c in enumerate(got["counts"]) if c["source"] == source and c["on"].isoformat() == on]
                for version in VERSIONS:
                    total[version] += used(version, got, hits)
        spikes.append({"key": was["key"], "on": on, "name_months_using_it": {version: total[version] for version in VERSIONS}})

    lasting, after_a_shell = [], []
    for got in company.values():
        if not got:
            continue
        labels, counts = got["labels"], got["counts"]
        i = 0
        while i < len(counts):
            if labels[i] == rules.L_LASTING_ERROR:
                run = [i]
                while run[-1] + 1 < len(counts) and labels[run[-1] + 1] == rules.L_LASTING_ERROR:
                    run.append(run[-1] + 1)
                lasting.append({"key": got["key"], "on": counts[i]["on"].isoformat(), "counts_in_the_run": len(run), "value": counts[i]["value"],
                                "held_by_rule_c_on_5_dec": (got["key"], counts[i]["on"].isoformat()) in HELD_BY_C,
                                "name_months_using_a_count_of_it": {version: used(version, got, run) for version in VERSIONS}})
                i = run[-1] + 1
            else:
                i += 1
        before = None
        for e in got["logs"][CHANGED]:
            if e["what"] == "accepted":
                if e["why"] == rules.AFTER_A_SHELL:
                    at = got["index"][(e["count"]["source"], e["count"]["on"], e["count"]["value"])]
                    after_a_shell.append({"key": got["key"], "cik": got["cik"], "on": e["count"]["on"].isoformat(), "filed": e["day"].isoformat(),
                                          "value": e["count"]["value"], "the_shells_count": before["value"], "label": labels[at],
                                          "that_count_is": base.judged(labels[at]),
                                          "name_months_using_it": used(CHANGED, got, [at])})
                before = e["count"]

    def table(counter: Counter) -> list[dict]:
        return [{"what_is_used": what, "that_count_is": verdict, "the_jump_that_made_the_newest_pending": cause, "name_months": n}
                for (what, verdict, cause), n in sorted(counter.items(), key=lambda kv: -kv[1])]

    held_runs = [r for r in lasting if r["held_by_rule_c_on_5_dec"]]
    must = {"1_no_wrong_spike_is_used": all(s["name_months_using_it"][CHANGED] == 0 for s in spikes),
            "2_no_count_of_the_four_held_lasting_errors_is_used": len({(r["key"], r["on"]) for r in held_runs}) == len(HELD_BY_C)
            and all(r["name_months_using_a_count_of_it"][CHANGED] == 0 for r in held_runs),
            "3_no_more_name_months_on_a_wrong_count_than_rule_c_name_by_name": all(n <= wrong[PLAIN][key] for key, n in wrong[CHANGED].items()),
            "4_no_count_accepted_after_a_shell_is_wrong": all(a["that_count_is"] != "WRONG" for a in after_a_shell)}
    out = {"run": engine_pin.stamp(), "what_this_is": "rule C with the owner's change, measured before it is built; nothing is changed",
           "shell_under_shares": SHELL_UNDER, "name_months_with_a_count_today": name_months,
           "what_must_hold": must, "all_four_hold": all(must.values()),
           "every_name_month": {version: table(outcome[version]) for version in VERSIONS},
           "name_months_on_a_wrong_count": {version: {"name_months": sum(wrong[version].values()), "by_name": dict(+wrong[version])} for version in VERSIONS},
           "name_months_with_no_count": {version: {"name_months": sum(lost[version].values()), "names": len(lost[version]),
                                                    "the_most": lost[version].most_common(30)} for version in VERSIONS},
           "name_months_on_the_last_accepted_count": {version: {"name_months": sum(held[version].values()), "names": len(+held[version]),
                                                                 "the_most": (+held[version]).most_common(30)} for version in VERSIONS},
           "real_changes_waiting_name_months": {version: dict(waiting_real[version]) for version in VERSIONS},
           "the_22_wrong_spikes": spikes, "lasting_errors_that_touch_a_name_month":
               [r for r in sorted(lasting, key=lambda r: (r["key"], r["on"])) if any(r["name_months_using_a_count_of_it"].values()) or r["held_by_rule_c_on_5_dec"]],
           "counts_accepted_after_a_shells_count": {"counts": len(after_a_shell), "used_by_a_name_month": sum(bool(a["name_months_using_it"]) for a in after_a_shell),
                                                    "each": sorted(after_a_shell, key=lambda a: (a["key"], a["on"]))},
           "counts_accepted_after_a_shell_with_the_line_elsewhere": {
               version: sum(e["what"] == "accepted" and e["why"] == rules.AFTER_A_SHELL for got in company.values() if got for e in got["logs"][version])
               for version in VERSIONS},
           "name_months_that_change_between_the_two": [{"key": key, "under_c": a, "with_the_change": b, "name_months": n}
                                                        for (key, a, b), n in sorted(moved.items())],
           "name_months_whose_count_is_under_the_line_with_the_change": {"name_months": sum(small.values()), "by_name": dict(small.most_common())}}
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())

    print(f"name-months with a count today: {name_months} | keys walked: {sum(bool(c) for c in company.values())}")
    for version in VERSIONS:
        print(f"\nEVERY NAME-MONTH, {version}:")
        for row in out["every_name_month"][version]:
            print(f"   {row['name_months']:7d}  {row['what_is_used']:32s} {row['that_count_is']:10s} {row['the_jump_that_made_the_newest_pending']}")
        print(f"   on a WRONG count: {out['name_months_on_a_wrong_count'][version]} | real changes waiting: {out['real_changes_waiting_name_months'][version]}")
        print(f"   no count: {out['name_months_with_no_count'][version]['name_months']} name-months: {out['name_months_with_no_count'][version]['the_most'][:18]}")
    print(f"\nTHE 22 WRONG SPIKES used under the change: {[(s['key'], s['on']) for s in spikes if s['name_months_using_it'][CHANGED]]}")
    print("LASTING ERRORS:")
    for r in out["lasting_errors_that_touch_a_name_month"]:
        print(f"   {r['key']:5s} from {r['on']} ({r['counts_in_the_run']} counts) held by C on 5 Dec: {r['held_by_rule_c_on_5_dec']} | used: {r['name_months_using_a_count_of_it']}")
    got = out["counts_accepted_after_a_shells_count"]
    print(f"\nCOUNTS ACCEPTED AFTER A SHELL'S COUNT: {got['counts']} ({got['used_by_a_name_month']} used by a name-month); with the line elsewhere: "
          f"{out['counts_accepted_after_a_shell_with_the_line_elsewhere']}")
    for a in got["each"]:
        print(f"   {a['key']:6s} {a['on']} filed {a['filed']} value {a['value']:,.0f} after a count of {a['the_shells_count']:,.0f} | {a['label']} | used {a['name_months_using_it']}")
    print("\nNAME-MONTHS THAT CHANGE between rule C and rule C with the change:")
    for row in out["name_months_that_change_between_the_two"]:
        print(f"   {row['key']:6s} {row['name_months']:3d}  {row['under_c']} -> {row['with_the_change']}")
    print(f"\nname-months whose count is under {SHELL_UNDER:,} shares with the change: {out['name_months_whose_count_is_under_the_line_with_the_change']}")
    print(f"\nWHAT MUST HOLD: {must}")
    print(f"ALL FOUR HOLD: {out['all_four_hold']}")
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
