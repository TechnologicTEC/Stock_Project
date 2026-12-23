"""CADE: the 17 days on which its fully adjusted series takes out the dividend
of the company that used the ticker before, BY THE OWNER'S RULING of 12 Dec 2026
on SEC's dated lists, and what taking them out would touch. Written and
committed before it is run. NOTHING IS FIXED HERE: no table and no series is
changed. No pull.

HIS WORDS (research/CHANGELOG.md, 12 Dec 2026, "morning session, 11:33am"):
  "CADE: rule all 17 days the other company's, by SEC's dated lists: before
   October 2021 the ticker CADE was Cadence Bancorporation's, so any
   dividend listed under CADE before then is not the member's. Cite the
   lists; record first; no pull."

THE LISTS (raw/sec_ticker_history, read on disk; research.lab0.identity
.load_history), held to what was read before the ruling was recorded, else
STOP:
  - the ticker CADE under 0001614184, "Cadence Bancorporation", on 11
    copies, the first dated 3 January 2021 and the last 1 November 2021;
  - the ticker CADE under 0001299939 from the copy of 1 December 2021 on;
  - 0001299939 is the member: the lab's universe table carries the key CADE
    under that number and no other.

THE DAYS are taken from results/other_companys_dividends_by_ruling.json,
which measured every ex-day Alpaca's first list holds under CADE (33 days)
and is not measured again: every such day dated BEFORE the first copy that
carries CADE under the member's number. They must be the 17 put to him: the
15 the rule of 11 Dec read the other company's, and 28 February and 31 May
2018, which it read the key's own because the step is one dividend at the
key's own close to within rounding. On every one the own company (as BXS)
lists nothing, by that result. Every day from that copy on must read the
key's own. Anything else STOPS the script.

SAID PLAINLY: SEC's dated lists begin on 3 January 2021. The days of 2021
are inside their span; the days of 2018 to 2020 are before the first list
and rest on his ruling's words.

WHAT A FIX WOULD TOUCH, members only, by the calendar, and THE SIZE from
price levels only: as other_companys_dividends_by_ruling.py counts them (its
own function).

No price is read here beyond what that result holds; no return, no score.
No call: the whole run is inside research.lab.pull.no_network().

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/cade_by_ruling.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import other_companys_dividends_by_ruling as ruled  # noqa: E402  (starts on the scratch database; its main() is not run)

import json  # noqa: E402
from datetime import date  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import calendar, engine_pin, paths, prices, pull, results  # noqa: E402
from research.lab import whose_dividends as whose  # noqa: E402
from research.lab0 import guard, identity  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "cade_by_ruling.json"
MEASURED = ruled.OUT
KEY = "CADE"
THE_OTHER_COMPANY = ("0001614184", "Cadence Bancorporation")
THE_MEMBER = "0001299939"
EXPECTED_LISTS = {"copies_under_the_other_company": 11, "first": "2021-01-03", "last": "2021-11-01", "first_under_the_member": "2021-12-01"}
BY_HIS_RULING_ONLY = ("2018-02-28", "2018-05-31")            # the two days the rule of 11 Dec read the key's own
EXPECTED_DAYS = 17


def main() -> int:
    history = identity.load_history(paths.must_exist(paths.raw("sec_ticker_history")))
    carried = [(day, listing[KEY]) for day, listing in history if KEY in listing]
    others = [day for day, (cik, _) in carried if cik == THE_OTHER_COMPANY[0]]
    members = [day for day, (cik, _) in carried if cik == THE_MEMBER]
    titles = sorted({title for day, (cik, title) in carried if cik == THE_OTHER_COMPANY[0]})
    lists = {"copies_in_all": len(history), "first_copy": history[0][0].isoformat(),
             "copies_under_the_other_company": len(others), "first": others[0].isoformat() if others else None,
             "last": others[-1].isoformat() if others else None, "the_other_companys_name_on_the_lists": titles,
             "copies_under_the_member": len(members), "first_under_the_member": members[0].isoformat() if members else None,
             "last_under_the_member": members[-1].isoformat() if members else None,
             "the_members_names_on_the_lists": sorted({title for day, (cik, title) in carried if cik == THE_MEMBER}),
             "any_other_number_under_the_ticker": sorted({cik for _, (cik, _) in carried} - {THE_OTHER_COMPANY[0], THE_MEMBER})}
    in_the_lab = set()
    for index in ruled.INDEXES:
        table = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"universe_{index}.parquet")), columns=["ticker", "cik"])
        in_the_lab |= {str(cik) for cik in table[table["ticker"] == KEY]["cik"].dropna()}
    problems = [f"the lists: {name} is {lists[name]}, not {wanted}" for name, wanted in EXPECTED_LISTS.items() if lists[name] != wanted]
    if titles != [THE_OTHER_COMPANY[1]] or lists["any_other_number_under_the_ticker"]:
        problems.append(f"the lists carry {KEY} under {titles} and {lists['any_other_number_under_the_ticker']}")
    if in_the_lab != {THE_MEMBER}:
        problems.append(f"the lab's universe table carries {KEY} under {sorted(in_the_lab)}, not {THE_MEMBER} alone")

    measured = json.loads(MEASURED.read_text(encoding="utf-8"))
    mine = next(item for item in measured["each"] if item["key"] == KEY)
    days = mine["each_day"]
    changed_hands = lists["first_under_the_member"] or ""
    before = sorted(text for text in days if text < changed_hands)
    after = sorted(text for text in days if text >= changed_hands)
    by_the_rule = sorted(text for text in before if days[text]["ruled"] == whose.THE_OTHER_COMPANYS)
    by_ruling_only = sorted(text for text in before if days[text]["ruled"] != whose.THE_OTHER_COMPANYS)
    if len(before) != EXPECTED_DAYS or tuple(by_ruling_only) != BY_HIS_RULING_ONLY:
        problems.append(f"{len(before)} days before {changed_hands}, {by_ruling_only} not the other company's by the rule; expected {EXPECTED_DAYS} "
                        f"and {BY_HIS_RULING_ONLY}")
    listed_by_the_own = [text for text in before if days[text]["sorted"] != whose.OTHERS]
    if listed_by_the_own:
        problems.append(f"the own company lists a dividend on {listed_by_the_own}")
    not_own_after = [text for text in after if days[text]["ruled"] != whose.THE_KEYS_OWN]
    if not_own_after:
        problems.append(f"days from {changed_hands} that do not read the key's own: {not_own_after}")
    if problems:
        print(f"STOP: {problems}. Nothing is written.")
        return 2

    files = prices.default_files()
    spy = paths.must_exist(paths.raw("yfinance", "SPY", "SPY.jsonl"))            # the market's trading DAYS only; no price is read
    all_days = sorted(date.fromisoformat(json.loads(line)["date"]) for line in spy.read_text(encoding="utf-8").splitlines() if line.strip())
    market = calendar.covered(all_days, last_price_day=prices.last_price_day(files))
    membership = {index: pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet"))) for index in ruled.INDEXES}
    table_days = [date.fromisoformat(text) for text in before]
    step_of = {date.fromisoformat(text): days[text]["the_series_step"] for text in before}
    steps = [days[text]["the_series_step"] for text in before]
    in_the_lists_span = [text for text in before if text >= lists["first_copy"]]
    out = {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
           "what_this_is": "what SEC's dated lists carry under one ticker, the days of a committed result, and a count from days; no price "
                           "read here, no return, score or IC; nothing is fixed here",
           "key": KEY, "the_other_company": {"cik": THE_OTHER_COMPANY[0], "name": THE_OTHER_COMPANY[1]}, "the_member": THE_MEMBER,
           "secs_dated_lists": lists, "the_labs_universe_table_carries_the_key_under": sorted(in_the_lab),
           "days_under_the_symbol": len(days), "days_before_the_ticker_changed_hands": len(before),
           "the_other_companys_by_the_rule_of_11_dec": by_the_rule, "the_other_companys_by_his_ruling_only": by_ruling_only,
           "days_inside_the_lists_span": in_the_lists_span, "days_before_the_first_dated_list": [text for text in before if text < lists["first_copy"]],
           "days_from_the_change_all_the_keys_own": len(after),
           "first": before[0], "last": before[-1], "smallest_step_pct": 100.0 * (min(steps) - 1.0), "largest_step_pct": 100.0 * (max(steps) - 1.0),
           "to_august_2021": sum(text < "2021-09-01" for text in before), "from_september_2021": sum(text >= "2021-09-01" for text in before),
           "the_two_days_by_his_ruling_only": {text: {name: days[text][name] for name in (
               "rates_under_the_symbol", "close_as_traded_the_day_before", "the_series_step", "once_at_the_keys_own_close", "rounding_allows",
               "reads", "the_price_the_step_implies")} for text in by_ruling_only},
           "what_a_fix_would_touch": ruled.touched(KEY, table_days, step_of, membership, market),
           "rows_for_a_table": [{"key": KEY, "symbol": KEY, "ex_day": text, "rate": sum(days[text]["rates_under_the_symbol"]),
                                 "the_series_step": round(days[text]["the_series_step"], 6),
                                 "by": "the rule of 11 Dec" if text in by_the_rule else "his ruling only"} for text in before]}
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"   SEC's dated lists: {KEY} under {THE_OTHER_COMPANY[0]} {titles} on {lists['copies_under_the_other_company']} copies, {lists['first']} to "
          f"{lists['last']}; under the member {THE_MEMBER} on {lists['copies_under_the_member']} copies from {lists['first_under_the_member']}")
    print(f"   {KEY} days before the ticker changed hands {len(before)} ({before[0]} to {before[-1]}; by the rule {len(by_the_rule)}, by his ruling "
          f"only {by_ruling_only}); inside the lists' span {len(in_the_lists_span)}; steps {out['smallest_step_pct']:.3f}% to "
          f"{out['largest_step_pct']:.3f}%; {out['to_august_2021']} to Aug 2021 and {out['from_september_2021']} from Sept 2021 | days from the "
          f"change, all the key's own: {len(after)}")
    for index in ruled.INDEXES:
        got = out["what_a_fix_would_touch"][index]
        if got["member_months_of_the_key"]:
            print(f"         {index}: " + "; ".join(
                f"{hold}d {sum(one['member_months'].values())} months {list(one['member_months'].values())} largest "
                f"{round(one['too_high_by_pct_largest'], 2) if one['too_high_by_pct_largest'] is not None else None}% over 1%: "
                f"{one['holds_too_high_by_more_than_1_pct']}" for hold, one in got["by_hold"].items()))
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
