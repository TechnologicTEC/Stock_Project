"""For each key of the sorted data check (2016-2021) with a day on which a
dividend IS listed under its symbol and the series does not agree with it:
which company SEC's dated ticker lists carried under that symbol, and how
the series' step compares with the listed rate. NO PRICE FILE IS READ, NO
RETURN, NO SCORE, NO CALL: every figure is worked out from the steps already
in results/data_check_2016_2021_sort.json and from SEC's saved dated lists.
Written and committed before it is run.

WHY (10 Dec 2026). Read in the sort's result before this was written: on the
keys BNY, COR, DOC and CADE the series steps on days when Alpaca's list holds
a dividend under the key's symbol, by a size that is not the listed rate over
the key's own close. Seen with one command, from SEC's dated lists: BNY was
BlackRock New York Municipal Income Trust's ticker to January 2026, COR
CoreSite Realty's to January 2022, DOC Physicians Realty Trust's to March
2024 and CADE Cadence Bancorporation's to November 2021. This script writes
that down for every such key, from files, so that the figures have a source.

WHAT IS WRITTEN FOR EACH KEY AND INDEX whose days read "BOTH STEP, BY
DIFFERENT SIZES (...)" or "LISTED, THE SERIES DOES NOT STEP (...)":
  - the days, by what they read, first and last, and the smallest and the
    largest step the series carries on them, in percent;
  - for a day where both step: THE PRICE THE SERIES' STEP IMPLIES for the
    listed cash, cash / (1 - 1 / the series' step), over the key's own close
    the day before as the listed step implies it, cash / (1 - 1 / the listed
    step). Near 1: the series took this dividend out at this key's price.
    Near one half: the step is about the listed step squared, as if the
    dividend were taken out twice. Anything else: the cash was taken out at
    some other price;
  - every company number SEC's dated lists (58 copies, 3 January 2021 on)
    carry under the symbol the key's dividends were matched by, with the name
    on the list and the first and last copy that shows it; and the number
    SEC's current file gives the symbol.

WHAT IT DOES NOT SAY. Whose dividend a step is. A ratio is arithmetic on two
steps, and "a guess from amounts is not a finding" (RULES.md): what each is
needs a filing, or Alpaca's list asked under the earlier ticker. Before
January 2021 there is no dated list: who held a ticker then is not in it.
NOTHING IS FIXED. WS00-H2016's result stands as recorded.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/data_check_2016_2021_whose_ticker.py
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab import paths, pull  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import json  # noqa: E402
from collections import Counter  # noqa: E402
from pathlib import Path  # noqa: E402
from statistics import median  # noqa: E402

from research.lab import engine_pin, results  # noqa: E402
from research.lab0 import edgar_raw, identity  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "data_check_2016_2021_whose_ticker.json"
SORTED = HERE / "results" / "data_check_2016_2021_sort.json"
BOTH, LISTED_ONLY = "BOTH STEP, BY DIFFERENT SIZES", "LISTED, THE SERIES DOES NOT STEP"


def main() -> int:
    sort = json.loads(SORTED.read_text(encoding="utf-8"))
    names = sort["names_off_by_a_point_or_more"]["each"] + sort["smaller_names"]["each"]
    history = identity.load_history(paths.must_exist(paths.raw("sec_ticker_history")))
    listing = json.loads(paths.must_exist(paths.raw("edgar", "company_tickers.json")).read_text(encoding="utf-8"))
    today = dict(edgar_raw.ticker_map(listing))

    def spans(symbol: str) -> dict:
        found: dict[str, dict] = {}
        for day, copy in history:
            if symbol in copy:
                cik, title = copy[symbol]
                item = found.setdefault(cik, {"name_on_the_list": title, "first_copy": day.isoformat(), "last_copy": day.isoformat(), "copies": 0})
                item["last_copy"], item["name_on_the_list"], item["copies"] = day.isoformat(), title, item["copies"] + 1
        return found

    each = []
    for item in sorted(names, key=lambda item: (item["key"], item["index"])):
        days = {day: found for day, found in item["days"].items() if found["reads"].startswith((BOTH, LISTED_ONLY))}
        if not days:
            continue
        both = {day: found for day, found in days.items() if found["reads"].startswith(BOTH) and found["dividend_a_share"]
                and found["the_series_step"] > 1.0 and found["the_listed_step"] > 1.0}
        ratios = {day: (found["dividend_a_share"] / (1.0 - 1.0 / found["the_series_step"])) / (found["dividend_a_share"] / (1.0 - 1.0 / found["the_listed_step"]))
                  for day, found in both.items()}
        steps = [100.0 * (found["the_series_step"] - 1.0) for found in days.values()]
        symbol = item["dividends_matched_by_the_symbol"]
        each.append({"key": item["key"], "index": item["index"], "symbol_the_dividends_were_matched_by": symbol,
                     "days": len(days), "first": min(days), "last": max(days), "days_by_what_they_read": dict(Counter(found["reads"] for found in days.values())),
                     "the_series_step_pct_smallest_and_largest": [round(min(steps), 4), round(max(steps), 4)],
                     "days_where_the_series_steps_by_more_than_1_pct": sum(step > 1.0 for step in steps),
                     "implied_price_over_the_keys_own_close": {"days": len(ratios), "median": round(median(ratios.values()), 4) if ratios else None,
                                                               "smallest": round(min(ratios.values()), 4) if ratios else None,
                                                               "largest": round(max(ratios.values()), 4) if ratios else None},
                     "secs_dated_lists_under_the_symbol": spans(symbol), "secs_current_file_gives_the_symbol": today.get(symbol),
                     "each_day": {day: {"reads": found["reads"], "the_series_step": found["the_series_step"], "the_listed_step": found["the_listed_step"],
                                        "dividend_a_share": found["dividend_a_share"], "implied_price_over_the_keys_own_close": round(ratios[day], 4) if day in ratios else None}
                                  for day, found in sorted(days.items())}})
    results.write_new(OUT, {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
                            "what_this_is": "arithmetic on steps already measured, and SEC's dated lists beside it; a ratio is not a finding; nothing "
                                            "is fixed; no price file, no return, no score",
                            "sec_dated_copies": len(history), "first_copy": history[0][0].isoformat(), "last_copy": history[-1][0].isoformat(),
                            "keys_and_indexes": len(each), "each": each}, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"SEC's dated lists: {len(history)} copies, {history[0][0]} to {history[-1][0]} | keys and indexes with such a day: {len(each)}")
    for item in each:
        ratio = item["implied_price_over_the_keys_own_close"]
        held = "; ".join(f"{cik} {found['name_on_the_list']} {found['first_copy']} to {found['last_copy']}" for cik, found in item["secs_dated_lists_under_the_symbol"].items())
        print(f"   {item['key']:5s} {item['index']} ({item['symbol_the_dividends_were_matched_by']}): {item['days']} days {item['first']} to {item['last']} "
              f"{item['days_by_what_they_read']} | series step {item['the_series_step_pct_smallest_and_largest']}%, over 1% on "
              f"{item['days_where_the_series_steps_by_more_than_1_pct']} | implied price over own close: median {ratio['median']} "
              f"({ratio['smallest']} to {ratio['largest']}, {ratio['days']} days) | SEC: {held or 'in no copy'}")
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
