"""
THE LIST OF EVERY EVENT, with what each one touches. Part A of the returns (26 Dec 2026). The rules are Sections 1, 5, 6 and 7 of returns_method.md, committed first.
NOTHING IS CHANGED, no call is made and NO RETURN IS READ: holds are counted, and each size is a level on two days that follow each other.

What was read by hand is in three tables beside this file, and this script holds them to the files:
  returns_said.csv      each sentence cited, held word for word to the saved filing
  returns_43_days.csv   the 43 days of market_caps_returns_more.json, one row each
  returns_events.csv    every event: its class, its evidence, and how its size is worked out (size_way):
      close   `rate` shares of `symbol` for each share, at that company's close as traded that day, on disk
      cash    `rate` dollars a share           ratio   each old share is `rate` new ones           shares   `rate` shares of a kind with no close on disk
      step    no close on disk: the day's fall of the close as traded against the middle move of every key. It holds the day's own news too

For each event: the lab's day (the adjusted close over the day before's), a holder's day where it can be worked out, and the gap. The holds: a member month, the entry before the day and
the exit on or after it. A feature's window is in traded days back from the as-of day, from its code; "from" leaves the latest days out.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.returns_events
"""
from __future__ import annotations

import csv
import html
import json
import re
from collections import Counter
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULT = HERE / "results" / "returns_events.json"
SAID, EVENTS, DAYS = HERE / "returns_said.csv", HERE / "returns_events.csv", HERE / "returns_43_days.csv"
CLASSES = ("confirmed", "likely", "cannot be said")
GROUPS = ("missing", "another amount", "did not happen", "other key")
HOLDS = (21, 63, 126, 252)
TRUE_SPLIT = {("DWDP", date(2019, 6, 3)): 1 / 3}          # ruled under DD (split_list_fixes.csv); the lab does not have it under this key
# (from, to) in traded days before the as-of day: the closes a feature reads
WINDOWS = {"momentum (the score, the control table)": (21, 252), "WS06-REV1M": (0, 21), "WS06-REVIND": (0, 21), "WS06-BOLL": (0, 20), "WS06-LOWIVOL": (0, 21), "WS06-RSI": (0, 100), "WS06-MACD": (0, 100),
           "WS06-INDMOM": (0, 126), "WS06-GOLDEN": (0, 200), "WS06-HIGH52": (0, 252), "WS06-LOWVOL": (0, 252), "WS06-STEADY": (21, 252), "WS06-SEASON": (231, 252), "WS06-RESMOM": (0, 756)}


def plain(body: bytes) -> str:
    """A saved page's words on one line, its marks taken out."""
    text = re.sub(r"(?is)<ix:header.*?</ix:header>|<script.*?</script>|<style.*?</style>", " ", body.decode("utf-8", "replace"))
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", text)).split())


def tight(text: str) -> str:
    """Words alone, without the spaces a page's marks leave beside a sign."""
    return re.sub(r"\s+", "", text)


def rows_of(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    for row in rows:
        if None in row or None in row.values():
            raise ValueError(f"{path.name}: a row with too many or too few columns: {list(row.values())[:3]}")
    return rows


def holders_day(way: str, rate: float | None, close: float | None, split: float, cash: float, new_close: float | None) -> float | None:
    """What one old share became by the day's close, in dollars; None where no figure on disk gives it."""
    kept = close * split
    if way == "close" and new_close is not None:
        return kept + rate * new_close + cash
    if way == "ratio":
        return close * rate + cash
    if way == "cash":
        return kept + rate + cash
    return None


STILL = 0.005


def still_wrong(rows: list[dict], ruled: set[tuple[str, str]]) -> list[str]:
    """The events that go in by part B's rulings and are not as a holder's day is, by over half a point, or for which no figure is to be had. rows: {"key", "day", "gap"}."""
    gaps = {(row["key"], row["day"]): row["gap"] for row in rows}
    return [f"{key} {day}" for key, day in sorted(ruled) if gaps.get((key, day)) is None or abs(gaps[key, day]) > STILL]


def ruled_gaps(at: dict) -> list[dict]:
    """For each row of returns_b_ruled.csv, the lab's day less a holder's. at {(key, day): the row of returns_carried}."""
    from research.workstreams.phase_2 import returns_b_every_key as every

    terms = {(row["key"], row["day"]): row["rate_after_the_day"] for row in rows_of(every.TERMS)}
    closes = {(one["key"], one["day"]): one["the_check"]["close_on_the_day"] for one in json.loads((HERE / "results" / "returns_b_first_closes.json").read_text(encoding="utf-8"))["each"]}
    out = []
    for row in rows_of(every.RULED):
        place, bar = (row["key"], row["day"]), at.get((row["key"], date.fromisoformat(row["day"])))
        handed = row["how"] == "handed out"
        out.append({"key": place[0], "day": place[1], "gap": None if bar is None else bar["carried"] * bar["raw"] / bar["raw_before"]
                    - every.holders_day({**row, "rate_after_the_day": terms[place] if handed else ""}, bar["raw_before"], bar["raw"], closes[place] if handed else None)})
    return out


def touched(day: date, as_of: list[date], entries: list[date], place: dict, days: list[date]) -> dict:
    """Of a key's member months in one index: how many holds cross the day, by length, and how many months' windows hold it, by feature.
    place   {day: its place among the traded days}"""
    at = place[day]
    holds = {hold: sum(place[entry] < at <= place[entry] + hold and place[entry] + hold < len(days) for entry in entries) for hold in HOLDS}
    seen = {name: sum(at <= place[month] - near and at > place[month] - far for month in as_of if month in place) for name, (near, far) in WINDOWS.items()}
    return {"holds": holds, "features": {name: count for name, count in seen.items() if count}}


def main() -> None:
    from research.lab import engine_pin, paths, prices, results, run_settings
    from research.lab0 import guard
    from research.workstreams.phase_2 import returns_carried
    from research.workstreams.phase_2.market_caps_returns import LAST_ENTRY

    guard.use_scratch(paths.scratch_db())
    # 1 and 7: each sentence cited is in the filing
    folder = paths.raw("edgar_phase1", "filings_read")
    text: dict[str, str] = {}
    said = rows_of(SAID)
    for row in said:
        if row["accession"] not in text:
            found = sorted(folder.glob(f"CIK*_{row['accession']}_*.htm"))
            text[row["accession"]] = tight(" ".join(plain(path.read_bytes()) for path in found))
        if tight(row["says"]) not in text[row["accession"]]:
            raise SystemExit(f"{row['subject']}, {row['fact']}: the sentence is not in {row['accession']}")
    # 5: the 43 days, each once
    asked = {(one["key"], one["day"]) for one in json.loads((HERE / "results" / "market_caps_returns_more.json").read_text(encoding="utf-8"))["7_a_handout_the_series_does_not_carry"]["candidates"]}
    days43 = rows_of(DAYS)
    if {(row["key"], row["day"]) for row in days43} != asked or len(days43) != len(asked):
        raise SystemExit("the 43 days read are not the 43 days listed")

    frame = returns_carried.frame()
    events = rows_of(EVENTS)
    by_ruling = rows_of(HERE / "returns_b_ruled.csv")
    at = {(row["key"], row["day"]): row for row in frame[frame["key"].isin({row["key"] for row in events + by_ruling})].to_dict("records")}
    gaps = ruled_gaps(at)
    wrong = still_wrong(gaps, {(row["key"], row["day"]) for row in by_ruling})
    files = prices.default_files()

    def close_on(symbol: str, day: date) -> float | None:
        """As traded, from the lab's price files, or from the pulls of a new company's first closes."""
        for path in [files.first / "raw" / f"{symbol}.json", *sorted(paths.raw("alpaca").glob(f"phase1_spin_off_closes*/{symbol}.first.json"))]:
            for row in (json.loads(path.read_text(encoding="utf-8")).get("rows") or []) if path.is_file() else []:
                found, close = (row[0], row[1]) if isinstance(row, list) else (row.get("day", row.get("date")), row.get("close"))
                if found == day.isoformat():
                    return float(close)
        return None

    settings = {index: run_settings.for_index(index) for index in ("sp500", "sp400")}
    named_days = {}
    out_events = []
    for row in events:
        key, day = row["key"], date.fromisoformat(row["day"])
        if row["class"] not in CLASSES or row["group"] not in GROUPS or (key, day) in named_days:
            raise SystemExit(f"{key} {day}: a class or a group this script does not know, or the event twice")
        named_days[key, day] = row
        bar = at[key, day]
        split = TRUE_SPLIT.get((key, day), bar["split"])
        rate = float(row["rate"]) if row["rate"] else None
        cash = bar["dividend"]
        if row["group"] == "another amount" or (row["size_way"] == "cash" and row["group"] == "other key"):
            cash = round(cash - rate, 4) if row["size_way"] == "ratio" and cash >= rate else cash if row["size_way"] == "ratio" else 0.0                 # the multiplier listed as cash is no cash; a dividend's own amount is in `rate`
        new_close = close_on(row["symbol"], day) if row["size_way"] == "close" else None
        if row["size_way"] == "close" and new_close is None:
            raise SystemExit(f"{key} {day}: no close of {row['symbol']} on disk")
        right = holders_day(row["size_way"], rate, bar["raw"], split, cash, new_close)
        lab_day = bar["carried"] * bar["raw"] / bar["raw_before"]
        gap = None if right is None else lab_day - right / bar["raw_before"]
        one = {**row, "close_before": bar["raw_before"], "close": bar["raw"], "new_companys_close": new_close, "carried": round(bar["carried"], 5), "against_the_middle": round(bar["against"], 4), "the_labs_day": round(lab_day - 1, 4),
               "a_holders_day": None if right is None else round(right / bar["raw_before"] - 1, 4), "gap": None if gap is None else round(gap, 4),
               "size": round(abs(gap), 4) if gap is not None else rate if row["size_way"] == "shares" else round(1 - bar["against"], 4), "size_from": "the terms and a close" if new_close is not None else "the terms" if gap is not None else "the most it can be" if row["size_way"] == "shares" else "the step"}
        for index, own in settings.items():
            place = {day_: spot for spot, day_ in enumerate(own.days)}
            months = [month for month in own.months if key in own.members[month.label] and month.entry in place]
            if months and day in place:
                early, late = [month for month in months if month.entry <= LAST_ENTRY], [month for month in months if month.entry > LAST_ENTRY]
                one[index] = {"to_may_2024": touched(day, [month.as_of for month in early], [month.entry for month in early], place, own.days),
                              "holds_from_june_2024": touched(day, [], [month.entry for month in late], place, own.days)["holds"]}
        held = sum(sum(one[index]["to_may_2024"]["holds"].values()) + sum(one[index]["holds_from_june_2024"].values()) for index in settings if index in one)
        looked = sum(sum(one[index]["to_may_2024"]["features"].values()) for index in settings if index in one)
        one["touches"] = "holds" if held else "features alone" if looked else "nothing"
        out_events.append(one)
        print(key, day, row["group"], row["class"], "size", one["size"], one["size_from"], "| lab", one["the_labs_day"], "holder", one["a_holders_day"], "|", one["touches"],
              {index: list(one[index]["to_may_2024"]["holds"].values()) + list(one[index]["holds_from_june_2024"].values()) for index in settings if index in one}, flush=True)
    live = [one for one in out_events if one["touches"] != "nothing"]
    first_closes = sorted({one["alpaca_close"] for one in live if one["alpaca_close"]})
    out = {"what_it_is": __doc__, "run": engine_pin.stamp(), "ruled_in": len(by_ruling), "ruled_in_and_still_wrong": wrong, "the_largest_gap_of_those_ruled_in": max(gaps, key=lambda one: abs(one["gap"])),
           "left_as_they_are": [f"{one['key']} {one['day']}" for one in out_events if (one["key"], one["day"]) not in {(row["key"], row["day"]) for row in by_ruling}], "sentences_held": len(said), "days_43": dict(Counter(row["verdict"] for row in days43)), "events": out_events,
           "count": {f"{group}, {kind}": sum(one["group"] == group and one["class"] == kind for one in out_events) for group in GROUPS for kind in CLASSES},
           "touch": dict(Counter(one["touches"] for one in out_events)), "holds_to_may_2024": {str(hold): sum(one[index]["to_may_2024"]["holds"][hold] for one in out_events for index in settings if index in one) for hold in HOLDS},
           "first_closes_needed": first_closes, "alpaca_calls": len(first_closes), "sec_filings_needed": sorted(f"{one['key']} {one['day']}" for one in live if int(one["sec_calls"])), "sec_calls": sum(int(one["sec_calls"]) for one in live)}
    print({word: value for word, value in out.items() if word not in ("what_it_is", "run", "events")})
    guard.assert_scratch(paths.scratch_db())
    print(results.write_new(RESULT, out, default=str).name)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
