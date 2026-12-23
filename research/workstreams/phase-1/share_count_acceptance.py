"""Three rules for accepting a new share-count level, MEASURED (the owner, 5 Dec
2026, about 4:50pm NZ: "measure three rules ... and bring me the numbers
before changing anything"; registry phase_1_decisions,
share_count_acceptance). NOTHING IS CHANGED: no count is dropped or
corrected, no rule is adopted, the lab's market cap and the universe tables
are as they were. Written and committed before it is run.

THE RULES, and how his words are made exact: the opening note of
research/lab/share_count_candidates.py (tested; committed with this script).
  A  a jump is accepted once the other source agrees with it
  B  a jump is accepted once the company's next count confirms it
  C  the owner's: pending beyond 2x or 0.5x of the last accepted count; accepted
     at once if a known split explains it or the other source agrees on that
     date; otherwise when the next filing repeats it, unless the other
     source contradicts it
Each is walked by the day a count was FILED. What a rule gives a name-month
is read from the walk up to that month's as-of day and nothing later.

WHAT IS LOOKED AT. As share_count_checks.py (5 Dec): every row of the two
monthly membership tables, 2016-01 to the last month built; the company of
the month by research.lab.company_numbers.number_for (the corrected
mapping); that company's saved SEC facts file, on its own (filings are not
carried across a change of number here: no loader does that yet); the name's
own splits, which the lab knows only from 2016. A company's counts are
walked from its FIRST filed count (2009 for most), because what a rule has
accepted is carried forward. A name-month is counted where the share-count
rule as it stands gives it a count (the newer of the two sources, no more
than 200 days old): the 110,450 of 5 Dec.

HOW A RULE IS SCORED. Nobody has labelled the counts, and the lead does not
judge them one by one. Written here before the run:

(1) THE 23 SPIKES are exactly the 23 counts that results/
    share_count_checks.json calls "a spike (wrong)", found again by company,
    source and day. A spike is LET THROUGH when at least one name-month uses
    that very count as its share count under the rule. Known already: one of
    the 23 (Sherwin-Williams, 31 March 2021) is not a wrong count but a
    count filed on the after-split basis for a day before the split. The
    rules compare on the lab's FIXED split scaling, so they should accept
    it; it is reported apart from the other 22.

(2) A KNOWN LASTING ERROR is a run of TWO OR MORE counts in a row that jump
    away from the count before the run and then come back to it: the count
    after the run is within 2x of the count before it
    (share_count_candidates.labels, "a lasting error"). That is Garmin's
    shape: 208 billion shares on three covers of 2016, then 198 million
    again. It is the same test as a spike's, for more than one count. It
    reads later counts, so it is for scoring only. LET THROUGH: at least one
    name-month uses a count of the run. Garmin's count of 25 April 2016 and
    the three other known examples (Packaging Corp, Public Storage, NetApp)
    are looked up by name and printed for each rule, whatever their label.

(3) A REAL CHANGE is a jump the company never comes back from: the count
    after it agrees with it (within 2x) and no later jump returns to the old
    level ("a new level that lasts"). Mergers, large issues, a split the lab
    does not know (any split before 2016), and the first real count after a
    shell company's 100 shares are all of this kind.
    THE LIMIT OF THIS LABEL, said before the run: it is read from the
    counts' neighbours, not from a filing. An error that is never corrected
    would be scored as a real change. As a second witness, for each one the
    script prints whether the company's first AVERAGE share count for a
    period that starts on or after the day the count describes is within 2x
    of it (us-gaap WeightedAverageNumberOfSharesOutstandingBasic, scaled by
    known splits between the two days). It is printed beside the label and
    does not change it. (Garmin's averages are filed in thousands, so an
    average is not proof either.)
    For each real change, under each rule:
      ACCEPTED   the walk accepts that count, or a later count of the same
                 level (any count before the company's next jump)
      THE WAIT   days from the day the jump was filed to the day of that
                 acceptance; 0 is "at once"
      NEVER      not accepted before the company's next jump or its last
                 count
      and the name-months spent waiting: those whose newest count is pending
      and whose last jump is this one, split into "the last accepted count
      is used" and "no count".
    Reported in two groups: jumps filed before 2016 (no name-month waits on
    them unless the level is never accepted) and jumps filed from 2016.

(4) NOT JUDGED, counted and listed by name: a count far from both its
    neighbours, which are far from each other; a far count that is the
    company's last; and a single count that comes back but is not one of the
    23 (the 5 Dec list was made without the fixed split scaling, so the two
    lists can differ by a few counts; the difference is printed).

(5) EVERY NAME-MONTH with a count today gets one outcome under each rule:
      the newest count, as today          (good / WRONG / not judged, by the
      the last accepted count instead      label of the count that is used)
      no count
    with, where the newest count is pending, the label of the jump that
    made it so. "WRONG" is a spike or a lasting error by (1) to (2) above.
    The same table is made for the rule as it stands today.
    Also: of the 20 good counts that sit right after a spike (5 Dec), how
    many are used as today; and the names that lose the most name-months.

THE SECOND RUN (5 Dec 2026; the first is kept as
results/share_count_acceptance_run1.json). One line is fixed and nothing
else changes: the listing of Garmin's counts from 2015 to 2019 printed 0
name-months for every count under every rule, because it looked each count
up under another company's number. No rule, label or score is touched by
it, and every other figure of the two runs must be the same; that is
checked after the run.

NOT DECIDED HERE: which rule. Lists, saved SEC facts files and the lab's
split events only. No call. No price, no return, no score.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/share_count_acceptance.py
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
from datetime import date  # noqa: E402
from statistics import median  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import company_numbers as numbers  # noqa: E402
from research.lab import engine_pin, market_cap, paths, prices, results, share_counts  # noqa: E402
from research.lab import share_count_candidates as rules  # noqa: E402
from research.lab0 import guard, splits as split_events  # noqa: E402

HERE = cover.HERE
OUT = HERE / "results" / "share_count_acceptance.json"
EARLIER = HERE / "results" / "share_count_checks.json"
NAME_MONTHS_5_DEC = 110450
KNOWN_BAD = {"GRMN": "2016-04-25", "PKG": "2023-04-28", "PSA": "2016-05-05", "NTAP": "2024-02-23"}   # key: the day the count describes
SPLIT_TIMING = ("SHW", "2021-03-31")                 # one of the 23: not a wrong count
LAB_KNOWS_SPLITS_FROM = date(2016, 1, 1)
NOT_JUDGED = (rules.L_FAR_BOTH, rules.L_LAST)
TODAY = "as it stands today"


def judged(label: str) -> str:
    return "WRONG" if label in rules.WRONG else "not judged" if label in NOT_JUDGED else "good"


def shown(ratio: float):
    """A ratio for the result file: a count over a count of zero is written as a word, not as a number."""
    return "infinite" if ratio == float("inf") else float(f"{ratio:.6g}")


def later_average_agrees(count: dict, averages: list[dict], events: list) -> bool | None:
    """Whether the first average for a period starting on or after the day the count describes is
    within 2x of it; None with no such average. A second witness for the scoring, never for a rule."""
    after = [a for a in averages if a["on"].toordinal() - a["days"] + 1 >= count["on"].toordinal() and a["value"]]
    if not after:
        return None
    first = min(after, key=lambda a: a["on"])
    return not rules.far(count["value"] * split_events.factor_between(events, count["on"], first["on"]) / first["value"])


def company_of(cik: str, key: str, files) -> dict:
    facts = cover.facts_file(cik)
    if facts is None:
        return {}
    sources = market_cap.counts_from(facts)
    try:
        events = prices.own_splits(key, files)
    except FileNotFoundError:
        events = []
    counts = rules.candidates(sources)
    return {"key": key, "sources": sources, "splits": events, "counts": counts,
            "index": {(c["source"], c["on"], c["value"]): i for i, c in enumerate(counts)},
            "labels": rules.labels(sources, events), "jumps": rules.jumps(sources, events),
            "logs": {rule: rules.walk(sources, events, rule) for rule in rules.RULES},
            "average": share_counts.average_series(facts, "us-gaap", "WeightedAverageNumberOfSharesOutstandingBasic")}


def main() -> int:
    earlier_run = json.loads(EARLIER.read_text(encoding="utf-8"))
    flagged_5_dec = earlier_run["every_count_flagged_by_either_check"]
    the_23 = {(c["cik"], c["source"], c["on"]): c for c in flagged_5_dec if c["kind"] == "a spike (wrong)"}
    the_20 = {(c["cik"], c["source"], c["on"]): c for c in flagged_5_dec if c["kind"] == "the count after a spike (good)"}

    today, _ = cover.company_numbers()
    earlier = numbers.read_earlier([HERE / "predecessors.csv", HERE / "earlier_numbers.csv"])
    files = prices.default_files()
    company: dict[str, dict] = {}
    every = (TODAY, *rules.RULES)
    outcome = {which: Counter() for which in every}                         # [(what is used, its label's verdict, cause)]
    used_rows = {which: Counter() for which in every}                       # [(cik, index of the count used)]
    newest_rows: Counter = Counter()                                        # [(cik, index of the newest count)] today
    waiting = {rule: Counter() for rule in rules.RULES}                     # [(cik, jump index, what is used)]
    lost = {rule: Counter() for rule in rules.RULES}                        # [key] name-months with no count
    held = {rule: Counter() for rule in rules.RULES}                        # [key] name-months on the last accepted count
    name_months = 0
    for index in cover.INDEXES:
        table = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet")))
        for item in table.itertuples():
            as_of, entry = date.fromisoformat(str(item.as_of)[:10]), date.fromisoformat(str(item.entry)[:10])
            cik = numbers.number_for(item.key, as_of, entry, today, earlier)
            if not cik:
                continue
            if cik not in company:
                company[cik] = company_of(cik, item.key, files)
            got = company[cik]
            if not got:
                continue
            newest = share_counts.newest_of([(name, got["sources"][name]) for name in market_cap.SOURCES], as_of, market_cap.MAX_AGE_DAYS)
            if newest is None:
                continue
            name_months += 1
            k = got["index"][(newest["source"], newest["on"], newest["value"])]
            newest_rows[(cik, k)] += 1
            used_rows[TODAY][(cik, k)] += 1
            outcome[TODAY][("the newest count, as today", judged(got["labels"][k]), "")] += 1
            at = bisect_right(got["jumps"], k)
            last_jump = got["jumps"][at - 1] if at else None
            for rule in rules.RULES:
                gives = rules.count_on(got["logs"][rule], got["sources"], as_of)
                if gives["how"] == rules.AS_THE_RULE_STANDS:
                    used_rows[rule][(cik, k)] += 1
                    outcome[rule][("the newest count, as today", judged(got["labels"][k]), "")] += 1
                    continue
                cause = got["labels"][last_jump] if last_jump is not None else "no jump before it"
                if gives["count"] is None:
                    what = "no count"
                    outcome[rule][(what, "", cause)] += 1
                    lost[rule][item.key] += 1
                else:
                    u = got["index"][(gives["count"]["source"], gives["count"]["on"], gives["count"]["value"])]
                    used_rows[rule][(cik, u)] += 1
                    what = "the last accepted count instead"
                    outcome[rule][(what, judged(got["labels"][u]), cause)] += 1
                    held[rule][item.key] += 1
                if last_jump is not None:
                    waiting[rule][(cik, last_jump, what)] += 1

    def show(got: dict, i: int) -> dict:
        c = got["counts"][i]
        return {"key": got["key"], "source": c["source"], "on": c["on"].isoformat(), "filed": c["filed"].isoformat(), "value": c["value"]}

    def rows_of(which: str, cik: str, indexes) -> int:
        return sum(used_rows[which][(cik, i)] for i in indexes)

    # --- (1) the 23 spikes, and the 20 good counts after them
    def find(cik: str, source: str, on: str) -> int | None:
        got = company.get(cik) or {}
        hits = [i for i, c in enumerate(got.get("counts", [])) if c["source"] == source and c["on"].isoformat() == on]
        return hits[0] if len(hits) == 1 else None

    spikes = []
    for (cik, source, on), was in sorted(the_23.items(), key=lambda kv: (kv[1]["key"], kv[0][2])):
        i = find(cik, source, on)
        spikes.append({"key": was["key"], "source": source, "on": on, "value": was["value"], "found": i is not None,
                       "split_timing_not_a_wrong_count": (was["key"], on) == SPLIT_TIMING,
                       "label_now": company[cik]["labels"][i] if i is not None else None,
                       "name_months_using_it": {which: (used_rows[which][(cik, i)] if i is not None else None) for which in every}})
    after_spike = []
    for (cik, source, on), was in sorted(the_20.items(), key=lambda kv: (kv[1]["key"], kv[0][2])):
        i = find(cik, source, on)
        after_spike.append({"key": was["key"], "on": on, "found": i is not None,
                            "name_months_using_it": {which: (used_rows[which][(cik, i)] if i is not None else None) for which in every}})

    # --- (2) lasting errors, (3) real changes, (4) not judged
    lasting, real, not_judged, single_not_in_23 = [], [], [], []
    for cik, got in company.items():
        if not got:
            continue
        labels, counts, jump_at = got["labels"], got["counts"], got["jumps"]
        i = 0
        while i < len(counts):
            if labels[i] == rules.L_LASTING_ERROR:
                run = [i]
                while run[-1] + 1 < len(counts) and labels[run[-1] + 1] == rules.L_LASTING_ERROR:
                    run.append(run[-1] + 1)
                lasting.append({**show(got, i), "counts_in_the_run": len(run), "last_of_the_run_filed": counts[run[-1]]["filed"].isoformat(),
                                "over_the_count_before": shown(rules.ratio(counts[i], counts[i - 1], got["sources"], got["splits"], counts[i]["filed"])),
                                "name_months_using_a_count_of_it": {which: rows_of(which, cik, run) for which in every}})
                i = run[-1] + 1
                continue
            if labels[i] == rules.L_SPIKE and (cik, counts[i]["source"], counts[i]["on"].isoformat()) not in the_23:
                single_not_in_23.append({**show(got, i), "name_months_using_it": {which: used_rows[which][(cik, i)] for which in every}})
            if labels[i] in NOT_JUDGED:
                not_judged.append({**show(got, i), "label": labels[i],
                                   "name_months_using_it": {which: used_rows[which][(cik, i)] for which in every}})
            if labels[i] == rules.L_NEW_LEVEL:
                later = [j for j in jump_at if j > i]
                end = later[0] if later else len(counts)
                item = {**show(got, i), "count_before": counts[i - 1]["value"],
                        "over_the_count_before": shown(rules.ratio(counts[i], counts[i - 1], got["sources"], got["splits"], counts[i]["filed"])),
                        "filed_from_2016": counts[i]["filed"] >= LAB_KNOWS_SPLITS_FROM,
                        "a_later_average_agrees": later_average_agrees(counts[i], got["average"], got["splits"]),
                        "name_months_on_this_level_today": sum(newest_rows[(cik, j)] for j in range(i, end)), "under": {}}
                for rule in rules.RULES:
                    day = next((e["day"] for e in got["logs"][rule] if e["what"] == "accepted"
                                and i <= got["index"][(e["count"]["source"], e["count"]["on"], e["count"]["value"])] < end), None)
                    item["under"][rule] = {"accepted_on": day.isoformat() if day else None,
                                           "wait_days": (day - counts[i]["filed"]).days if day else None,
                                           "name_months_waiting_on_the_last_accepted_count": waiting[rule][(cik, i, "the last accepted count instead")],
                                           "name_months_waiting_with_no_count": waiting[rule][(cik, i, "no count")]}
                real.append(item)
            i += 1

    def spread(days: list[int]) -> dict:
        ordered = sorted(days)
        if not ordered:
            return {"n": 0}
        return {"n": len(ordered), "median": median(ordered), "p90": ordered[min(len(ordered) - 1, int(0.9 * len(ordered)))], "longest": ordered[-1]}

    def real_summary(chosen: list[dict]) -> dict:
        out = {"real_changes": len(chosen), "a_later_average": dict(Counter(str(c["a_later_average_agrees"]) for c in chosen))}
        for rule in rules.RULES:
            under = [c["under"][rule] for c in chosen]
            waits = [u["wait_days"] for u in under if u["wait_days"] is not None]
            out[rule] = {"accepted_the_day_filed": sum(w == 0 for w in waits), "accepted_later": sum(w > 0 for w in waits),
                         "never_accepted": sum(u["wait_days"] is None for u in under),
                         "wait_days_of_those_accepted_later": spread([w for w in waits if w > 0]),
                         "name_months_waiting_on_the_last_accepted_count": sum(u["name_months_waiting_on_the_last_accepted_count"] for u in under),
                         "name_months_waiting_with_no_count": sum(u["name_months_waiting_with_no_count"] for u in under)}
        return out

    touching = [c for c in real if c["name_months_on_this_level_today"]]
    wrong_spikes = [s for s in spikes if not s["split_timing_not_a_wrong_count"]]

    def table(counter: Counter) -> list[dict]:
        return [{"what_is_used": what, "that_count_is": verdict, "the_jump_that_made_the_newest_pending": cause, "name_months": n}
                for (what, verdict, cause), n in sorted(counter.items(), key=lambda kv: -kv[1])]

    def why_counts(rule: str, since: date | None = None) -> dict:
        return dict(Counter(f"{e['what']}: {e['why']}" for got in company.values() if got for e in got["logs"][rule]
                            if since is None or e["day"] >= since).most_common())

    known = []
    for cik, got in company.items():
        if got and got["key"] in KNOWN_BAD:
            for i, c in enumerate(got["counts"]):
                if c["on"].isoformat() == KNOWN_BAD[got["key"]]:
                    known.append({**show(got, i), "label": got["labels"][i],
                                  "name_months_using_it": {which: used_rows[which][(cik, i)] for which in every}})
    garmin = [{**show(got, i), "label": got["labels"][i], "name_months_using_it": {which: used_rows[which][(cik, i)] for which in every}}
              for cik, got in company.items() if got and got["key"] == "GRMN" for i, c in enumerate(got["counts"])
              if date(2015, 7, 1) <= c["on"] <= date(2019, 12, 31)]

    out = {"run": engine_pin.stamp(), "what_this_is": "a measurement of three candidate rules; none is adopted; nothing is changed",
           "companies": sum(bool(c) for c in company.values()), "name_months_with_a_count_today": name_months,
           "the_same_name_months_as_5_dec": name_months == NAME_MONTHS_5_DEC,
           "counts_walked": sum(len(got["counts"]) for got in company.values() if got),
           "labels_of_every_count_walked": dict(Counter(label for got in company.values() if got for label in got["labels"]).most_common()),
           "every_name_month": {which: table(outcome[which]) for which in every},
           "the_23_spikes": {"found_again": sum(s["found"] for s in spikes),
                             "let_through_of_the_22_wrong_counts": {which: sum(bool(s["name_months_using_it"][which]) for s in wrong_spikes) for which in every},
                             "name_months_using_one_of_the_22": {which: sum(s["name_months_using_it"][which] or 0 for s in wrong_spikes) for which in every},
                             "each": spikes},
           "the_20_good_counts_after_a_spike": {"found_again": sum(s["found"] for s in after_spike),
                                               "name_months_using_them": {which: sum(s["name_months_using_it"][which] or 0 for s in after_spike) for which in every},
                                               "each": after_spike},
           "single_counts_that_come_back_and_are_not_among_the_23": single_not_in_23,
           "known_lasting_errors": {"runs": len(lasting), "runs_used_by_a_name_month_today": sum(bool(r["name_months_using_a_count_of_it"][TODAY]) for r in lasting),
                                    "let_through": {which: sum(bool(r["name_months_using_a_count_of_it"][which]) for r in lasting) for which in every},
                                    "name_months_using_a_count_of_one": {which: sum(r["name_months_using_a_count_of_it"][which] for r in lasting) for which in every},
                                    "each": sorted(lasting, key=lambda r: (r["key"], r["on"]))},
           "the_known_examples": known, "garmin_2015_to_2019": garmin,
           "real_changes": {"all": real_summary(real), "that_a_name_month_sits_on_today": real_summary(touching),
                            "of_those_filed_before_2016": real_summary([c for c in touching if not c["filed_from_2016"]]),
                            "of_those_filed_from_2016": real_summary([c for c in touching if c["filed_from_2016"]]),
                            "each_that_a_name_month_sits_on_today": sorted(touching, key=lambda c: (c["key"], c["on"]))},
           "not_judged": {"counts": len(not_judged), "each_used_by_a_name_month_today": [c for c in not_judged if c["name_months_using_it"][TODAY]]},
           "how_each_rule_accepted_or_held_a_count_whole_history": {rule: why_counts(rule) for rule in rules.RULES},
           "how_each_rule_accepted_or_held_a_count_from_2016": {rule: why_counts(rule, LAB_KNOWS_SPLITS_FROM) for rule in rules.RULES},
           "names_with_the_most_name_months_with_no_count": {rule: {"names": len(lost[rule]), "name_months": sum(lost[rule].values()),
                                                                     "the_most": lost[rule].most_common(40)} for rule in rules.RULES},
           "names_with_the_most_name_months_on_the_last_accepted_count": {rule: {"names": len(held[rule]), "name_months": sum(held[rule].values()),
                                                                                  "the_most": held[rule].most_common(40)} for rule in rules.RULES}}
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())

    print(f"companies: {out['companies']} | name-months with a count today: {name_months} (5 Dec: {NAME_MONTHS_5_DEC}) | counts walked: {out['counts_walked']}")
    print(f"labels of every count walked: {out['labels_of_every_count_walked']}")
    for which in every:
        print(f"\nEVERY NAME-MONTH, rule {which}:")
        for row in out["every_name_month"][which]:
            print(f"   {row['name_months']:7d}  {row['what_is_used']:32s} {row['that_count_is']:10s} {row['the_jump_that_made_the_newest_pending']}")
    got = out["the_23_spikes"]
    print(f"\nTHE 23 SPIKES: found again {got['found_again']} | of the 22 wrong counts, let through: {got['let_through_of_the_22_wrong_counts']} "
          f"| name-months using one: {got['name_months_using_one_of_the_22']}")
    for s in spikes:
        if s["split_timing_not_a_wrong_count"] or any(s["name_months_using_it"][rule] for rule in rules.RULES):
            print(f"   {s['key']:5s} {s['on']} value {s['value']:,.0f} label now: {s['label_now']} | used: {s['name_months_using_it']}")
    print(f"THE 20 GOOD COUNTS AFTER A SPIKE: found again {out['the_20_good_counts_after_a_spike']['found_again']} | name-months using them: "
          f"{out['the_20_good_counts_after_a_spike']['name_months_using_them']}")
    print(f"single counts that come back and are not among the 23: {len(single_not_in_23)}; used by a name-month today: "
          f"{[(c['key'], c['on']) for c in single_not_in_23 if c['name_months_using_it'][TODAY]]}")
    got = out["known_lasting_errors"]
    print(f"\nKNOWN LASTING ERRORS: {got['runs']} runs ({got['runs_used_by_a_name_month_today']} used by a name-month today) | let through: "
          f"{got['let_through']} | name-months using a count of one: {got['name_months_using_a_count_of_one']}")
    for r in got["each"]:
        if r["name_months_using_a_count_of_it"][TODAY]:
            print(f"   {r['key']:5s} from {r['on']} ({r['counts_in_the_run']} counts, last filed {r['last_of_the_run_filed']}) value {r['value']:,.0f} "
                  f"x{r['over_the_count_before']} | used: {r['name_months_using_a_count_of_it']}")
    print("THE KNOWN EXAMPLES:")
    for c in known:
        print(f"   {c['key']:5s} {c['on']} value {c['value']:,.0f} | {c['label']} | used: {c['name_months_using_it']}")
    print("GARMIN, 2015 to 2019:")
    for c in garmin:
        print(f"   {c['on']} filed {c['filed']} value {c['value']:,.0f} | {c['label']} | used: {c['name_months_using_it']}")
    for title, key in (("REAL CHANGES that a name-month sits on today", "that_a_name_month_sits_on_today"),
                       ("   of those, filed before 2016", "of_those_filed_before_2016"), ("   of those, filed from 2016", "of_those_filed_from_2016")):
        got = out["real_changes"][key]
        print(f"\n{title}: {got['real_changes']} | a later average agrees: {got['a_later_average']}")
        for rule in rules.RULES:
            print(f"   rule {rule}: {got[rule]}")
    print(f"\nreal changes in the whole history: {out['real_changes']['all']['real_changes']}")
    print(f"NOT JUDGED: {out['not_judged']['counts']} counts; used by a name-month today: "
          f"{[(c['key'], c['on'], c['label']) for c in out['not_judged']['each_used_by_a_name_month_today']]}")
    for rule in rules.RULES:
        print(f"\nRULE {rule}, how counts were accepted or held, from 2016: {out['how_each_rule_accepted_or_held_a_count_from_2016'][rule]}")
        got = out["names_with_the_most_name_months_with_no_count"][rule]
        print(f"   no count: {got['name_months']} name-months, {got['names']} names: {got['the_most'][:20]}")
        got = out["names_with_the_most_name_months_on_the_last_accepted_count"][rule]
        print(f"   on the last accepted count: {got['name_months']} name-months, {got['names']} names: {got['the_most'][:20]}")
    print(f"\nwrote {OUT.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
