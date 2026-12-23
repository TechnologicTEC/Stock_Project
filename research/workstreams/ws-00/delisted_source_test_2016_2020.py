"""
The Alpaca price-source test for companies that left an index in 2016-2020
(registry WS00-H2016, gate 0; the WS00-U4 source test repeated).

Question: does Alpaca's free data hold daily bars for a company that left the
S&P 500 or the S&P 400 in 2016-2020, from before it left to its last trading day?

Two steps, run one after the other, so the sample is on disk before any price
is asked for:

    python research/workstreams/ws-00/delisted_source_test_2016_2020.py sample 2026-12-02
    python research/workstreams/ws-00/delisted_source_test_2016_2020.py ask

`sample` reads the saved change logs only (no network). The rule is WS00-U4's:
in each index, the 3 most recent takeovers and the 3 most recent failures among
removals dated 1 Jan 2016 to 31 Dec 2020, as the log's own reason words them
(research/lab0/membership.exit_kind). It also applies the same rule to the
dates of the first test and says whether it gives the first test's sample.

`ask` asks Alpaca for each sampled name's daily bars, by the ticker it had,
resolved as of the days before it left. It records bar counts and dates.
It reads no price and computes no return, score or IC.

`reread` (added after the answers were seen) judges the saved answers a second
way, with no network: on the answers asked while each company still traded.

    python research/workstreams/ws-00/delisted_source_test_2016_2020.py reread

Later the same day the owner replaced "keep the longest answer" with an identity
rule, and extended the test to the 3 earliest leavers of each index (2016-2018,
any reason):

    python research/workstreams/ws-00/delisted_source_test_2016_2020.py reread-identity
    python research/workstreams/ws-00/delisted_source_test_2016_2020.py sample-earliest 2026-12-02
    python research/workstreams/ws-00/delisted_source_test_2016_2020.py ask-earliest

The owner then replaced the earliest-leavers sample, which tested almost nothing
(all six left by 1 Feb 2016), with names that were members through 2016 and
left in 2017-2018:

    python research/workstreams/ws-00/delisted_source_test_2016_2020.py sample-standing 2026-12-02
    python research/workstreams/ws-00/delisted_source_test_2016_2020.py ask-standing

Before 2021 there are no dated SEC ticker lists on disk, so here the identity
rule rests on the change log: a name is asked only as of days when it was still
an index member, and those answers must be one series. `ask` above still shows
the first run's "longest answer" reading; it is kept as the record of that run.

Writes results/delisted_sample_2016_2020.json and
results/delisted_price_test_2016_2020.json.
"""
from __future__ import annotations

import json
import os
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, ".")

from research.lab0 import guard  # noqa: E402

guard.use_scratch()
os.environ["PRICE_HISTORY_SOURCE"] = "alpaca"

from research.lab0 import membership, past_prices  # noqa: E402

HERE = Path(__file__).resolve().parent
RAW = HERE.parents[1] / "data" / "raw"
RESULTS = HERE / "results"
SAMPLE_FILE = RESULTS / "delisted_sample_2016_2020.json"
RESULT_FILE = RESULTS / "delisted_price_test_2016_2020.json"

LO, HI = date(2016, 1, 1), date(2020, 12, 31)
PER_KIND = 3
PAGES = {"sp500": "sp500_changes.wikitext", "sp400": "sp400.wikitext"}
# The first test (2 Dec 2026) drew from the membership rebuild: each index's
# stored validation window, up to the day the project's list files were last
# refreshed (membership_stage1.LIST_DATE). Later log rows were not in it.
FIRST_TEST_FROM = {"sp500": date(2021, 9, 1), "sp400": date(2021, 7, 28)}
FIRST_TEST_TO = date(2026, 11, 17)
BARS_FROM = date(2015, 1, 1)             # before Alpaca's stated start (2016), so the true first bar shows
AS_OF_DAYS_BEFORE = (1, 15, 45)          # as pull_past_members.py: a removal is often dated after the last trade


def changes_for(index: str, wiki_date: str) -> list[membership.Change]:
    text = (RAW / "wikipedia" / wiki_date / PAGES[index]).read_text(encoding="utf-8")
    changes, unread = membership.parse_changes(text, with_unread=True)
    if unread:
        raise SystemExit(f"{index}: {len(unread)} change-log rows could not be read")
    return changes


def as_rows(sample: dict[str, list[membership.Change]]) -> dict[str, list[list[str]]]:
    return {kind: [[c.date.isoformat(), c.removed, c.removed_name or "", c.reason] for c in changes]
            for kind, changes in sample.items()}


def make_sample(wiki_date: str) -> int:
    if SAMPLE_FILE.exists():
        raise SystemExit(f"{SAMPLE_FILE.name} already exists: the sample is fixed once and not redrawn")
    first_test = json.loads((RESULTS / "delisted_sample.json").read_text(encoding="utf-8"))
    out = {"rule": f"per index, the {PER_KIND} most recent takeovers and the {PER_KIND} most recent failures among "
                   f"removals dated {LO} to {HI}, by the change log's own reason (membership.exit_kind)",
           "change_logs_saved_on": wiki_date, "made_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "prices_asked_before_this_file_was_written": False, "indexes": {}, "rule_gives_the_first_tests_sample": {}}
    for index in PAGES:
        changes = changes_for(index, wiki_date)
        inside = [c for c in changes if c.removed and LO <= c.date <= HI]
        kinds = [membership.exit_kind(c) for c in inside]
        sample = membership.most_recent_exits(changes, LO, HI, per_kind=PER_KIND)
        out["indexes"][index] = {
            "removals_in_the_dates": len(inside),
            "read_as_takeovers": kinds.count(membership.TAKEN_OVER),
            "read_as_failures": kinds.count(membership.FAILED),
            "read_as_neither": kinds.count(None),
            "sample": as_rows(sample),
            "slots_filled": sum(len(v) for v in sample.values()), "slots": 2 * PER_KIND,
        }
        again = membership.most_recent_exits(changes, FIRST_TEST_FROM[index], FIRST_TEST_TO, per_kind=PER_KIND)
        mine = {kind: [c.removed for c in again[kind]] for kind in again}
        theirs = {kind: [row[1] for row in first_test[index].get(kind, [])] for kind in again}
        out["rule_gives_the_first_tests_sample"][index] = {"same": mine == theirs, "rule": mine, "first_test": theirs}
        print(f"{index}: {len(inside)} removals {LO}..{HI} | takeovers {kinds.count(membership.TAKEN_OVER)}, "
              f"failures {kinds.count(membership.FAILED)}, neither {kinds.count(None)}")
        for kind, picked in sample.items():
            for c in picked:
                print(f"   {kind:22} {c.date} {c.removed:6} {c.removed_name} | {c.reason}")
        print(f"   same sample as the first test on its dates: {mine == theirs}")
        if mine != theirs:
            print(f"      rule: {mine}\n      first test: {theirs}")
    SAMPLE_FILE.write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
    guard.assert_scratch()
    print(f"wrote {SAMPLE_FILE.name}: {sum(i['slots_filled'] for i in out['indexes'].values())} names. No price was asked for.")
    return 0


def ask() -> int:
    from engine import config  # noqa: F401  (loads the keys)
    from engine.data_sources import alpaca_client

    sample = json.loads(SAMPLE_FILE.read_text(encoding="utf-8"))
    client = alpaca_client._data_client()
    today = date.today()
    rows, calls = [], 0
    for index, block in sample["indexes"].items():
        for kind, picked in block["sample"].items():
            for removed_text, ticker, name, reason in picked:
                removed = date.fromisoformat(removed_text)
                asofs = [removed - timedelta(days=n) for n in AS_OF_DAYS_BEFORE]
                answers = []
                for asof in asofs:                      # one question per as-of date, each recorded
                    try:
                        frame = past_prices.plain_bars(ticker, BARS_FROM, today, client, adjustment="raw", asof=asof)
                        calls += 1
                        days = list(frame.index)
                        answers.append({"asof": asof.isoformat(), "bars": len(days),
                                        "first": days[0].isoformat() if days else None,
                                        "last": days[-1].isoformat() if days else None,
                                        "bars_before_removal": sum(1 for d in days if d < removed)})
                    except Exception as exc:  # noqa: BLE001 - recorded, and counted as not covered
                        calls += 1
                        answers.append({"asof": asof.isoformat(), "bars": 0, "first": None, "last": None,
                                        "bars_before_removal": 0, "error": f"{type(exc).__name__}: {str(exc)[:160]}"})
                best = max(answers, key=lambda a: a["bars"])          # the longest answer; the earliest as-of on a tie
                first = date.fromisoformat(best["first"]) if best["first"] else None
                last = date.fromisoformat(best["last"]) if best["last"] else None
                ok, why = past_prices.bars_cover_exit(kind, removed, first, last)
                rows.append({"index": index, "exit": kind, "removed": removed_text, "ticker": ticker, "name": name,
                             "reason": reason, "alpaca": best, "every_answer": answers, "covered": ok, "why_not": why})
                print(f"{index} {kind:22} {ticker:6} removed {removed_text} | bars {best['bars']:5} "
                      f"{best['first']} -> {best['last']} | before removal {best['bars_before_removal']:5} | "
                      f"{'COVERED' if ok else 'NOT COVERED: ' + why}", flush=True)
    failed = [f"{r['ticker']} ({r['index']}, {r['exit']}, removed {r['removed']}): {r['why_not']}"
              for r in rows if not r["covered"]]
    out = {"asked_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "source": "Alpaca daily bars, raw, by as-of date",
           "bars_asked_from": BARS_FROM.isoformat(), "bars_asked_to": today.isoformat(), "alpaca_calls": calls,
           "what_was_read": "bar dates and counts only; no price, return, score or IC",
           "pass_rule": "first bar before the removal date; last bar no more than 10 calendar days before it; "
                        "for a takeover, also no more than 10 days after it (past_prices.bars_cover_exit)",
           "rows": rows,
           "summary": {"sample": len(rows), "covered": sum(1 for r in rows if r["covered"]), "not_covered": failed,
                       "passed": not failed}}
    RESULT_FILE.write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
    guard.assert_scratch()
    print(f"\n{len(rows)} names asked, {out['summary']['covered']} covered, {len(failed)} not. Alpaca calls: {calls}.")
    for line in failed:
        print("  NOT COVERED:", line)
    return 0 if not failed else 1


def reread() -> int:
    """A second reading of the answers already saved. No network.

    Added after the answers were seen (3 Dec 2026), and labelled so. The rule
    written beforehand keeps the longest of the three answers. For two names
    the longest was the one asked as of the day before the removal, which is
    AFTER the last trade: Alpaca then answered for the symbol, not the company
    (DLPH came back joined to the earlier company that used the ticker). So the
    names are judged again on the answers asked 15 and 45 days before the
    removal only, when each company was still trading."""
    out = json.loads(RESULT_FILE.read_text(encoding="utf-8"))
    not_covered = []
    for row in out["rows"]:
        removed = date.fromisoformat(row["removed"])
        early = [a for a in row["every_answer"] if (removed - date.fromisoformat(a["asof"])).days >= 15]
        best = max(early, key=lambda a: a["bars"])
        first = date.fromisoformat(best["first"]) if best["first"] else None
        last = date.fromisoformat(best["last"]) if best["last"] else None
        ok, why = past_prices.bars_cover_exit(row["exit"], removed, first, last)
        row["asked_while_it_still_traded"] = {**best, "covered": ok, "why_not": why,
                                              "same_as_the_longest_answer": best["bars"] == row["alpaca"]["bars"]}
        if not ok:
            not_covered.append(f"{row['ticker']}: {why}")
        print(f"{row['ticker']:6} longest {row['alpaca']['bars']:5} from {row['alpaca']['first']} | asked while it traded "
              f"{best['bars']:5} {best['first']} -> {best['last']} | {'COVERED' if ok else 'NOT COVERED: ' + why}")
    out["summary"]["second_reading_added_after_the_answers"] = {
        "what": "judged on the answers asked 15 and 45 days before the removal only",
        "covered": sum(1 for r in out["rows"] if r["asked_while_it_still_traded"]["covered"]),
        "not_covered": not_covered,
        "names_where_the_longest_answer_was_a_different_series": [
            r["ticker"] for r in out["rows"] if not r["asked_while_it_still_traded"]["same_as_the_longest_answer"]],
        "earliest_first_bar": min(r["asked_while_it_still_traded"]["first"] for r in out["rows"]),
    }
    RESULT_FILE.write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
    guard.assert_scratch()
    print(out["summary"]["second_reading_added_after_the_answers"])
    return 0 if not not_covered else 1


# --- the identity rule (the owner, 3 Dec 2026): it replaces "keep the longest answer" ---

EARLIEST_LO, EARLIEST_HI, EARLIEST_N = date(2016, 1, 1), date(2018, 12, 31), 3
EARLIEST_SAMPLE_FILE = RESULTS / "delisted_sample_2016_2018_earliest.json"
EARLIEST_RESULT_FILE = RESULTS / "delisted_price_test_2016_2018_earliest.json"
ALPACA_FIRST_BAR = date(2016, 1, 4)      # measured 3 Dec 2026 (delisted_price_test_2016_2020.json)
USED_DAYS_BEFORE = (15, 45)              # as-of dates on which the name was still an index member


def used_asofs(removed: date) -> list[date]:
    """The as-of dates the identity rule accepts answers from: 15 and 45 days
    before the removal, when the change log says the ticker meant this company.
    None earlier than Alpaca's first bar; none on or after the removal."""
    days = {max(removed - timedelta(days=n), ALPACA_FIRST_BAR) for n in USED_DAYS_BEFORE}
    return sorted(d for d in days if d < removed)


def identity_verdict(kind: str, removed: date, answers: list[dict]) -> dict:
    """Judge a name on the answers asked while it was still a member. They must
    be one series (past_prices.same_series); then its dates must cover the exit
    (past_prices.bars_cover_exit). Length plays no part."""
    wanted = {d.isoformat() for d in used_asofs(removed)}
    used = [a for a in answers if a["asof"] in wanted]
    if not used:
        return {"answers_used": [], "one_series": False, "covered": False,
                "why_not": "it left before Alpaca's first bar: no day to ask as of"}
    if not past_prices.same_series(used):
        return {"answers_used": used, "one_series": False, "covered": False, "why_not": "the answers are not one series"}
    first = date.fromisoformat(used[0]["first"]) if used[0]["first"] else None
    last = date.fromisoformat(used[0]["last"]) if used[0]["last"] else None
    ok, why = past_prices.bars_cover_exit(kind, removed, first, last)
    return {"answers_used": used, "one_series": True, "covered": ok, "why_not": why, "bars": used[0]["bars"],
            "first": used[0]["first"], "last": used[0]["last"], "bars_before_removal": used[0]["bars_before_removal"]}


def one_answer(ticker: str, asof: date, removed: date, client, today: date) -> dict:
    try:
        frame = past_prices.plain_bars(ticker, BARS_FROM, today, client, adjustment="raw", asof=asof)
        days = list(frame.index)
        return {"asof": asof.isoformat(), "bars": len(days), "first": days[0].isoformat() if days else None,
                "last": days[-1].isoformat() if days else None, "bars_before_removal": sum(1 for d in days if d < removed)}
    except Exception as exc:  # noqa: BLE001 - recorded, and counted as not covered
        return {"asof": asof.isoformat(), "bars": 0, "first": None, "last": None, "bars_before_removal": 0,
                "error": f"{type(exc).__name__}: {str(exc)[:160]}"}


def reread_by_identity() -> int:
    """The first test's saved answers, judged by the identity rule. No network."""
    out = json.loads(RESULT_FILE.read_text(encoding="utf-8"))
    for row in out["rows"]:
        row["identity_rule"] = identity_verdict(row["exit"], date.fromisoformat(row["removed"]), row["every_answer"])
        v = row["identity_rule"]
        print(f"{row['ticker']:6} one series: {v['one_series']} | {v.get('bars')} bars {v.get('first')} -> {v.get('last')} | "
              f"{'COVERED' if v['covered'] else 'NOT COVERED: ' + v['why_not']}")
    failed = [f"{r['ticker']}: {r['identity_rule']['why_not']}" for r in out["rows"] if not r["identity_rule"]["covered"]]
    out["summary"]["identity_rule"] = {
        "what": "answers asked 15 and 45 days before the removal must be one series whose dates cover the exit; "
                "replaces 'keep the longest answer' (the owner, 3 Dec 2026)",
        "covered": sum(1 for r in out["rows"] if r["identity_rule"]["covered"]), "not_covered": failed, "passed": not failed}
    RESULT_FILE.write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
    guard.assert_scratch()
    print(out["summary"]["identity_rule"])
    return 0 if not failed else 1


def make_earliest_sample(wiki_date: str) -> int:
    if EARLIEST_SAMPLE_FILE.exists():
        raise SystemExit(f"{EARLIEST_SAMPLE_FILE.name} already exists: the sample is fixed once and not redrawn")
    out = {"rule": f"per index, the {EARLIEST_N} earliest removals dated {EARLIEST_LO} to {EARLIEST_HI}, whatever the "
                   "reason; a tie keeps the page's order (membership.earliest_exits)",
           "change_logs_saved_on": wiki_date, "made_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "prices_asked_before_this_file_was_written": False, "indexes": {}}
    for index in PAGES:
        picked = membership.earliest_exits(changes_for(index, wiki_date), EARLIEST_LO, EARLIEST_HI, n=EARLIEST_N)
        out["indexes"][index] = [{"removed": c.date.isoformat(), "ticker": c.removed, "name": c.removed_name or "",
                                  "reason": c.reason, "exit": membership.exit_kind(c) or "other reason",
                                  "asked_as_of": [d.isoformat() for d in used_asofs(c.date)]} for c in picked]
        for row in out["indexes"][index]:
            print(f"{index} {row['removed']} {row['ticker']:6} {row['name']} | {row['exit']} | {row['reason'][:90]} | "
                  f"as of {row['asked_as_of']}")
    EARLIEST_SAMPLE_FILE.write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
    guard.assert_scratch()
    print(f"wrote {EARLIEST_SAMPLE_FILE.name}. No price was asked for.")
    return 0


def ask_earliest() -> int:
    from engine import config  # noqa: F401  (loads the keys)
    from engine.data_sources import alpaca_client

    sample = json.loads(EARLIEST_SAMPLE_FILE.read_text(encoding="utf-8"))
    client, today, rows, calls = alpaca_client._data_client(), date.today(), [], 0
    for index, picked in sample["indexes"].items():
        for item in picked:
            removed = date.fromisoformat(item["removed"])
            answers = []
            for asof in item["asked_as_of"]:
                answers.append(one_answer(item["ticker"], date.fromisoformat(asof), removed, client, today))
                calls += 1
            verdict = identity_verdict(item["exit"], removed, answers)
            rows.append({"index": index, **item, "every_answer": answers, "identity_rule": verdict})
            print(f"{index} {item['ticker']:6} removed {item['removed']} ({item['exit']}) | {verdict.get('bars')} bars "
                  f"{verdict.get('first')} -> {verdict.get('last')} | before removal {verdict.get('bars_before_removal')} | "
                  f"{'COVERED' if verdict['covered'] else 'NOT COVERED: ' + verdict['why_not']}", flush=True)
    failed = [f"{r['ticker']} ({r['index']}, removed {r['removed']}): {r['identity_rule']['why_not']}"
              for r in rows if not r["identity_rule"]["covered"]]
    out = {"asked_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "source": "Alpaca daily bars, raw, by as-of date", "bars_asked_from": BARS_FROM.isoformat(),
           "bars_asked_to": today.isoformat(), "alpaca_calls": calls,
           "what_was_read": "bar dates and counts only; no price, return, score or IC",
           "pass_rule": "identity rule: the answers asked while it was a member must be one series; first bar before the "
                        "removal date; last bar no more than 10 calendar days before it; for a takeover, also no more "
                        "than 10 days after it",
           "rows": rows,
           "summary": {"sample": len(rows), "covered": sum(1 for r in rows if r["identity_rule"]["covered"]),
                       "not_covered": failed, "passed": not failed}}
    EARLIEST_RESULT_FILE.write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
    guard.assert_scratch()
    print(f"\n{len(rows)} names asked, {out['summary']['covered']} covered, {len(failed)} not. Alpaca calls: {calls}.")
    for line in failed:
        print("  NOT COVERED:", line)
    return 0 if not failed else 1


# --- the replacement for the earliest-leavers sample (the owner, 3 Dec 2026) -------------
#
# The six earliest leavers all left by 1 Feb 2016, within a month of Alpaca's
# first bar, so they tested almost nothing. Replaced by names that were members
# through the whole of 2016 and left in 2017-2018.

STANDING_FROM = date(2016, 1, 1)
STANDING_LO, STANDING_HI, STANDING_N = date(2017, 1, 1), date(2018, 12, 31), 3
STANDING_SAMPLE_FILE = RESULTS / "delisted_sample_2017_2018_members_through_2016.json"
STANDING_RESULT_FILE = RESULTS / "delisted_price_test_2017_2018_members_through_2016.json"


def make_standing_sample(wiki_date: str) -> int:
    if STANDING_SAMPLE_FILE.exists():
        raise SystemExit(f"{STANDING_SAMPLE_FILE.name} already exists: the sample is fixed once and not redrawn")
    out = {"rule": f"per index, the {STANDING_N} earliest removals dated {STANDING_LO} to {STANDING_HI}, whatever the "
                   f"reason, of names with no row adding them from {STANDING_FROM} to their removal (members through "
                   "2016); a tie keeps the page's order (membership.earliest_exits_of_standing_members)",
           "change_logs_saved_on": wiki_date, "made_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "prices_asked_before_this_file_was_written": False, "indexes": {}}
    for index in PAGES:
        changes = changes_for(index, wiki_date)
        in_dates = [c for c in changes if c.removed and STANDING_LO <= c.date <= STANDING_HI]
        picked = membership.earliest_exits_of_standing_members(
            changes, member_from=STANDING_FROM, lo=STANDING_LO, hi=STANDING_HI, n=STANDING_N)
        eligible = membership.earliest_exits_of_standing_members(
            changes, member_from=STANDING_FROM, lo=STANDING_LO, hi=STANDING_HI, n=len(in_dates))
        out["indexes"][index] = {
            "removals_in_the_dates": len(in_dates), "of_which_members_through_2016": len(eligible),
            "sample": [{"removed": c.date.isoformat(), "ticker": c.removed, "name": c.removed_name or "",
                        "reason": c.reason, "exit": membership.exit_kind(c) or "other reason",
                        "asked_as_of": [d.isoformat() for d in used_asofs(c.date)]} for c in picked]}
        print(f"{index}: {len(in_dates)} removals {STANDING_LO}..{STANDING_HI}, {len(eligible)} of them members through 2016")
        for row in out["indexes"][index]["sample"]:
            print(f"   {row['removed']} {row['ticker']:6} {row['name']} | {row['exit']} | {row['reason'][:100]} | "
                  f"as of {row['asked_as_of']}")
    STANDING_SAMPLE_FILE.write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
    guard.assert_scratch()
    print(f"wrote {STANDING_SAMPLE_FILE.name}. No price was asked for.")
    return 0


def ask_standing() -> int:
    from engine import config  # noqa: F401  (loads the keys)
    from engine.data_sources import alpaca_client

    sample = json.loads(STANDING_SAMPLE_FILE.read_text(encoding="utf-8"))
    client, today, rows, calls = alpaca_client._data_client(), date.today(), [], 0
    for index, block in sample["indexes"].items():
        for item in block["sample"]:
            removed = date.fromisoformat(item["removed"])
            answers = []
            for asof in item["asked_as_of"]:
                answers.append(one_answer(item["ticker"], date.fromisoformat(asof), removed, client, today))
                calls += 1
            verdict = identity_verdict(item["exit"], removed, answers)
            rows.append({"index": index, **item, "every_answer": answers, "identity_rule": verdict})
            print(f"{index} {item['ticker']:6} removed {item['removed']} ({item['exit']}) | {verdict.get('bars')} bars "
                  f"{verdict.get('first')} -> {verdict.get('last')} | before removal {verdict.get('bars_before_removal')} | "
                  f"{'COVERED' if verdict['covered'] else 'NOT COVERED: ' + verdict['why_not']}", flush=True)
    failed = [f"{r['ticker']} ({r['index']}, removed {r['removed']}): {r['identity_rule']['why_not']}"
              for r in rows if not r["identity_rule"]["covered"]]
    out = {"asked_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "source": "Alpaca daily bars, raw, by as-of date", "bars_asked_from": BARS_FROM.isoformat(),
           "bars_asked_to": today.isoformat(), "alpaca_calls": calls,
           "what_was_read": "bar dates and counts only; no price, return, score or IC",
           "pass_rule": "identity rule: the answers asked 15 and 45 days before the removal must be one series; first "
                        "bar before the removal date; last bar no more than 10 calendar days before it; for a "
                        "takeover, also no more than 10 days after it",
           "rows": rows,
           "summary": {"sample": len(rows), "covered": sum(1 for r in rows if r["identity_rule"]["covered"]),
                       "not_covered": failed, "passed": not failed,
                       "first_bars": sorted({r["identity_rule"].get("first") or "none" for r in rows})}}
    STANDING_RESULT_FILE.write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
    guard.assert_scratch()
    print(f"\n{len(rows)} names asked, {out['summary']['covered']} covered, {len(failed)} not. Alpaca calls: {calls}.")
    for line in failed:
        print("  NOT COVERED:", line)
    return 0 if not failed else 1


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "sample-standing":
        raise SystemExit(make_standing_sample(sys.argv[2]))
    if len(sys.argv) == 2 and sys.argv[1] == "ask-standing":
        raise SystemExit(ask_standing())
    if len(sys.argv) == 2 and sys.argv[1] == "reread-identity":
        raise SystemExit(reread_by_identity())
    if len(sys.argv) >= 3 and sys.argv[1] == "sample-earliest":
        raise SystemExit(make_earliest_sample(sys.argv[2]))
    if len(sys.argv) == 2 and sys.argv[1] == "ask-earliest":
        raise SystemExit(ask_earliest())
    if len(sys.argv) >= 3 and sys.argv[1] == "sample":
        raise SystemExit(make_sample(sys.argv[2]))
    if len(sys.argv) == 2 and sys.argv[1] == "ask":
        raise SystemExit(ask())
    if len(sys.argv) == 2 and sys.argv[1] == "reread":
        raise SystemExit(reread())
    raise SystemExit(__doc__)
