"""Does the share count follow each factor in the split lists? (registry
phase-1.yaml, P1-C2; the owner, 7 Dec 2026.) A COUNT for him to rule on. NOTHING
IS FIXED HERE and no table is written. Written and committed before it is
run.

WHY. The lab reads a split from the price series (the close as traded against
the split-adjusted close). Two events found by looking on 5 Dec 2026 are not
splits of the company's shares: Community Health, 0.25 on 2 May 2016, and
Arconic, 0.25 on 1 April 2020. Phase 0's market-cap correction reads the same
kind of list, and WS00-H2016 is registered on it.

WHAT IT DOES, by the rule fixed in the registry before any count was read
(research.lab.split_lists, tested):
  1. THE EVENTS: every event of research.lab.prices.own_splits for every key
     of the lab's two monthly membership tables; and which of them Phase 0's
     own lists also hold.
  2. FOR EACH EVENT: the company the key was on the day (and on the day
     before, in case the key changes company there); BEFORE and AFTER from
     the cover-page counts and from the engine's tag, each on its own, zeros
     left out; for a key with a class ruling its ruling's count too; one
     verdict a source and one for the event: FOLLOWS, DOES NOT FOLLOW,
     NEITHER, TOO CLOSE, NO COUNTS, or THE SOURCES DISAGREE.
  3. WHAT GOES ON TO THE FILINGS: every event that is not FOLLOWS, and every
     event with a factor under 1 whatever its verdict.
  4. THE SELF-CHECK, fixed beforehand: Community Health (CYH, 2 May 2016) and
     Arconic (ARNC, 1 April 2020) must both come out DOES NOT FOLLOW. If
     either does not, the script says so and STOPS WITHOUT A RESULT.
  5. THE OPPOSITE FAULT (the owner's addition): share counts that jump by a
     split-like ratio (2, 3, 4, 5, 10 or their inverses) with no listed event
     within 200 days. Every company number a key had in a member month, each
     source on its own, only jumps whose later count describes a day from the
     key's first own bar to its last. Each jump once; explained if any key
     that covers it lists an event. Split-like is within 10% (the lead's
     figure); every jump within 20% is saved with its band. A LIST TO READ:
     it also catches mergers paid in shares, wrong counts and shells.

Share counts, the days of listed events and the days of a name's own bars
are read. NO PRICE CHANGE, NO RETURN, NO SCORE. No call.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/split_list_count.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import share_counts_cover as cover  # noqa: E402  (starts on the scratch database)

import json  # noqa: E402
from collections import Counter  # noqa: E402
from datetime import date, timedelta  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import company_numbers as numbers  # noqa: E402
from research.lab import engine_pin, market_cap, paths, prices, results, share_classes, split_lists  # noqa: E402
from research.lab import share_count_candidates as rules  # noqa: E402
from research.lab0 import guard, past_prices, splits  # noqa: E402

HERE = cover.HERE
OUT = HERE / "results" / "split_list_count.json"
LOCK = date(2021, 9, 1)
KNOWN = (("CYH", date(2016, 5, 2)), ("ARNC", date(2020, 4, 1)))       # the self-check: both must be DOES NOT FOLLOW
ORDINARY = ("cover page", "engine tag")
MEMBER_NEAR_DAYS = 31


def phase0_events() -> dict[str, list[tuple[date, float]]]:
    """{file stem: its events} from Phase 0's own lists (raw and split-adjusted closes, as Phase 0 read them)."""
    out = {}
    for path in sorted(paths.must_exist(paths.raw("alpaca", "raw_and_split")).glob("*.json")):
        if path.name == "MANIFEST.json":
            continue
        rows = json.loads(path.read_text(encoding="utf-8")).get("rows") or []
        if not rows:
            continue
        days = [date.fromisoformat(r[0]) for r in rows]
        out[path.stem] = splits.split_events(pd.Series([r[1] for r in rows], index=days, dtype="float64"),
                                             pd.Series([r[2] for r in rows], index=days, dtype="float64"))
    return out


def plain(count: dict | None) -> dict | None:
    return None if count is None else {"on": count["on"].isoformat(), "filed": count["filed"].isoformat(), "value": count["value"]}


def main() -> int:
    today, _ = cover.company_numbers()
    earlier = numbers.read_earlier([HERE / "predecessors.csv", HERE / "earlier_numbers.csv"])
    files = prices.default_files()
    rulings = share_classes.read_rulings(HERE / "share_class_rulings.csv")
    from_reports = {"visa": share_classes.read_as_converted(HERE / "visa_as_converted.csv"),
                    "berkshire": share_classes.read_class_b_terms(HERE / "berkshire_class_b_terms.csv")}

    # every key, the company numbers it had in a member month, and the days its member months are scored on
    ciks_of: dict[str, set[str]] = {}
    member_days: dict[str, list[date]] = {}
    indexes_of: dict[str, set[str]] = {}
    for index in cover.INDEXES:
        table = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet")))
        for item in table.itertuples():
            as_of, entry = date.fromisoformat(str(item.as_of)[:10]), date.fromisoformat(str(item.entry)[:10])
            cik = numbers.number_for(item.key, as_of, entry, today, earlier)
            ciks_of.setdefault(item.key, set())
            if cik:
                ciks_of[item.key].add(cik)
            member_days.setdefault(item.key, []).append(as_of)
            indexes_of.setdefault(item.key, set()).add(index)

    facts_of: dict[str, dict | None] = {}
    sources_of: dict[str, dict | None] = {}

    def facts(cik: str | None) -> dict | None:
        if cik is None:
            return None
        if cik not in facts_of:
            facts_of[cik] = cover.facts_file(cik)
        return facts_of[cik]

    def sources(cik: str | None) -> dict | None:
        """The two ordinary sources of one company number, zeros left out; None with no number or no facts file."""
        if cik is None:
            return None
        if cik not in sources_of:
            got = facts(cik)
            sources_of[cik] = rules.without_zero_counts(market_cap.counts_from(got)) if got is not None else None
        return sources_of[cik]

    def member_near(key: str, lo: date, hi: date) -> bool:
        return any(lo - timedelta(days=MEMBER_NEAR_DAYS) <= day <= hi + timedelta(days=MEMBER_NEAR_DAYS) for day in member_days[key])

    in_phase0 = phase0_events()
    phase0_matched: set[tuple[str, date]] = set()

    events_of: dict[str, list[tuple[date, float]]] = {}
    span_of: dict[str, tuple[date, date] | None] = {}
    rows = []
    for key in sorted(ciks_of):
        events_of[key] = prices.own_splits(key, files)
        bars = prices.own_bars(key, files)
        span_of[key] = (bars[0][0], bars[-1][0]) if bars else None
        stem = past_prices.file_stem(key)
        for day, factor in events_of[key]:
            cik_on = numbers.number_for(key, day, day, today, earlier)
            the_day_before = day - timedelta(days=1)
            cik_before = numbers.number_for(key, the_day_before, the_day_before, today, earlier)
            changes = cik_on != cik_before
            after_from, before_from = sources(cik_on), sources(cik_before)
            by_source, verdicts = {}, {}

            def judge(name: str, series_before: list[dict] | None, series_after: list[dict] | None, *, averages: bool = False) -> None:
                before = split_lists.before_and_after(series_before, day, averages=averages)[0] if series_before else None
                after = split_lists.before_and_after(series_after, day, averages=averages)[1] if series_after else None
                others = split_lists.others_between(events_of[key], day, before, after)
                got = split_lists.verdict(before, after, factor, others=others)
                verdicts[name] = got["verdict"]
                by_source[name] = {"verdict": got["verdict"], "ratio": got["ratio"], "before": plain(before), "after": plain(after),
                                   "other_events_divided_out": others}

            for name in ORDINARY:
                judge(name, before_from[name] if before_from else None, after_from[name] if after_from else None)
            kind = rulings.get(key)
            if kind == "average":
                judge(share_classes.AVERAGE, share_classes.quarters_average(facts(cik_before)) if facts(cik_before) else None,
                      share_classes.quarters_average(facts(cik_on)) if facts(cik_on) else None, averages=True)
            elif kind in ("visa", "berkshire"):
                judge(share_classes.VISA if kind == "visa" else share_classes.BERKSHIRE, from_reports[kind], from_reports[kind])

            event_verdict = split_lists.of_event(verdicts)
            also_phase0 = any(when == day and abs(size / factor - 1.0) < 0.01 for when, size in in_phase0.get(stem, []))
            if also_phase0:
                phase0_matched.add((stem, day))
            rows.append({"key": key, "day": day.isoformat(), "factor": factor, "fewer_shares": factor < 1.0,
                         "before_the_lock_date": day < LOCK, "indexes": sorted(indexes_of[key]),
                         "a_member_within_a_month_of_the_day": member_near(key, day, day),
                         "company_on_the_day": cik_on, "company_the_day_before": cik_before, "the_key_changes_company": changes,
                         "class_ruling": kind, "sources": by_source, "verdict": event_verdict,
                         "goes_to_the_filings": split_lists.goes_to_the_filings(event_verdict, factor),
                         "also_in_phase0s_lists": also_phase0})

    # the self-check, before anything is written
    failed = []
    for key, day in KNOWN:
        found = [row for row in rows if row["key"] == key and row["day"] == day.isoformat()]
        if len(found) != 1 or found[0]["verdict"] != split_lists.DOES_NOT_FOLLOW:
            failed.append((key, day.isoformat(), [(row["verdict"], row["sources"]) for row in found]))
    if failed:
        for item in failed:
            print("THE SELF-CHECK FAILS:", item)
        print("STOP: the rule does not see a case it was written for. No result is written.")
        guard.assert_scratch(paths.scratch_db())
        return 2

    # the opposite fault
    jumps: dict[tuple, dict] = {}
    for key in sorted(ciks_of):
        if span_of[key] is None:
            continue
        first_bar, last_bar = span_of[key]
        for cik in sorted(ciks_of[key]):
            got = sources(cik)
            if got is None:
                continue
            for name in ORDINARY:
                every = split_lists.unexplained_jumps(got[name], [], first_bar=first_bar, last_bar=last_bar)
                left = split_lists.unexplained_jumps(got[name], events_of[key], first_bar=first_bar, last_bar=last_bar)
                unexplained = {(jump["before"]["on"], jump["after"]["on"]) for jump in left}
                for jump in every:
                    at = (cik, name, jump["before"]["on"], jump["after"]["on"])
                    item = jumps.setdefault(at, {"company": cik, "source": name, "before": plain(jump["before"]), "after": plain(jump["after"]),
                                                 "ratio": jump["ratio"], "nearest": jump["nearest"], "off": jump["off"], "band": jump["band"],
                                                 "keys": [], "a_key_lists_an_event_within_200_days": False, "a_member_then": False})
                    item["keys"].append(key)
                    item["a_key_lists_an_event_within_200_days"] |= (jump["before"]["on"], jump["after"]["on"]) not in unexplained
                    item["a_member_then"] |= member_near(key, jump["before"]["on"], jump["after"]["on"])
    opposite = sorted((item for item in jumps.values() if not item["a_key_lists_an_event_within_200_days"]),
                      key=lambda item: (item["off"], item["company"], item["after"]["on"]))
    listed = [item for item in opposite if item["off"] <= split_lists.SPLIT_LIKE_WITHIN + 1e-9]

    phase0_all = [(stem, day) for stem, events in in_phase0.items() for day, _ in events]
    lab_days = {(row["day"], round(row["factor"], 3)) for row in rows}
    to_read = [row for row in rows if row["goes_to_the_filings"]]
    out = {
        "run": engine_pin.stamp(),
        "what_this_is": "a count from share counts and the days of listed events; nothing is fixed, no table is written, no return is read",
        "rule": {"max_days": split_lists.MAX_DAYS, "within": split_lists.WITHIN, "too_close_band": list(split_lists.TOO_CLOSE_BAND),
                 "split_like_ratios": list(split_lists.HIS_RATIOS), "split_like_within_for_the_list": split_lists.SPLIT_LIKE_WITHIN},
        "keys": len(ciks_of), "events": len(rows), "names_with_an_event": len({row["key"] for row in rows}),
        "by_verdict": dict(Counter(row["verdict"] for row in rows).most_common()),
        "by_verdict_fewer_shares": dict(Counter(row["verdict"] for row in rows if row["fewer_shares"]).most_common()),
        "by_verdict_more_shares": dict(Counter(row["verdict"] for row in rows if not row["fewer_shares"]).most_common()),
        "by_verdict_before_1_september_2021": dict(Counter(row["verdict"] for row in rows if row["before_the_lock_date"]).most_common()),
        "by_verdict_from_1_september_2021": dict(Counter(row["verdict"] for row in rows if not row["before_the_lock_date"]).most_common()),
        "the_key_changes_company_on_the_day": sum(row["the_key_changes_company"] for row in rows),
        "go_to_the_filings": {"events": len(to_read), "names": len({row["key"] for row in to_read}),
                              "not_follows": sum(row["verdict"] != split_lists.FOLLOWS for row in to_read),
                              "follows_but_fewer_shares": sum(row["verdict"] == split_lists.FOLLOWS for row in to_read),
                              "before_1_september_2021": sum(row["before_the_lock_date"] for row in to_read),
                              "from_1_september_2021": sum(not row["before_the_lock_date"] for row in to_read)},
        "phase0s_lists": {"events": len(phase0_all), "also_in_the_labs_under_the_same_key": len(phase0_matched),
                          "in_the_labs_by_day_and_factor_only": sum(
                              1 for stem, events in in_phase0.items() for day, size in events
                              if (stem, day) not in phase0_matched and (day.isoformat(), round(size, 3)) in lab_days),
                          "not_in_the_labs": sorted(
                              (stem, day.isoformat(), round(size, 4)) for stem, events in in_phase0.items() for day, size in events
                              if (stem, day) not in phase0_matched and (day.isoformat(), round(size, 3)) not in lab_days)},
        "the_self_check": {f"{key} {day.isoformat()}": split_lists.DOES_NOT_FOLLOW for key, day in KNOWN},
        "events_each": rows,
        "the_opposite_fault": {
            "split_like_jumps_inside_a_keys_own_bars": len(jumps),
            "with_a_listed_event_within_200_days": sum(item["a_key_lists_an_event_within_200_days"] for item in jumps.values()),
            "with_none": len(opposite),
            "with_none_by_band": dict(Counter(item["band"] for item in opposite).most_common()),
            "with_none_within_10_percent": {"jumps": len(listed), "companies": len({item["company"] for item in listed}),
                                            "by_nearest_ratio": dict(Counter(str(round(item["nearest"], 4)) for item in listed).most_common()),
                                            "of_a_member_then": sum(item["a_member_then"] for item in listed)},
            "each_within_20_percent": opposite},
    }
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())

    print(f"keys {out['keys']} | events {out['events']} in {out['names_with_an_event']} names | the key changes company on the day: "
          f"{out['the_key_changes_company_on_the_day']}")
    print(f"THE SELF-CHECK: {out['the_self_check']}")
    for title in ("by_verdict", "by_verdict_fewer_shares", "by_verdict_more_shares", "by_verdict_before_1_september_2021",
                  "by_verdict_from_1_september_2021"):
        print(f"   {title}: {out[title]}")
    print(f"GO TO THE FILINGS: {out['go_to_the_filings']}")
    print(f"PHASE 0'S LISTS: {out['phase0s_lists']}")
    print("\nEVERY EVENT THAT GOES TO THE FILINGS (key, day, factor, verdict; each source's ratio):")
    for row in sorted(to_read, key=lambda row: (row["verdict"], row["day"])):
        ratios = "; ".join(f"{name} {got['verdict']}" + (f" r={got['ratio']:.4f}" if got["ratio"] is not None else "")
                           for name, got in row["sources"].items())
        marks = ("  [the key changes company]" if row["the_key_changes_company"] else "") + ("  [Phase 0's lists too]" if row["also_in_phase0s_lists"] else "")
        print(f"   {row['key']:10s} {row['day']} f={row['factor']:.4f} {row['verdict']:16s} | {ratios}{marks}")
    fault = out["the_opposite_fault"]
    print(f"\nTHE OPPOSITE FAULT: split-like jumps inside a key's own bars {fault['split_like_jumps_inside_a_keys_own_bars']}; with a listed "
          f"event within 200 days {fault['with_a_listed_event_within_200_days']}; with none {fault['with_none']} {fault['with_none_by_band']}")
    print(f"   within 10%: {fault['with_none_within_10_percent']}")
    for item in listed:
        print(f"   {'/'.join(item['keys']):14s} {item['company']} {item['source']:10s} {item['before']['on']} {item['before']['value']:>16,.0f} -> "
              f"{item['after']['on']} {item['after']['value']:>16,.0f}  x{item['ratio']:.4f} (near {item['nearest']:.4g}, {item['band']})"
              f"{'' if item['a_member_then'] else '  [not a member then]'}")
    print(f"\nwrote {OUT.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
