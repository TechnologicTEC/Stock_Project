"""Does the adjusted series' own spin-off factor use the NEW COMPANY'S OPEN?
(the owner, 8 Dec 2026, that night: "Yes, the 13 calls for the opens (noon to
midnight NZ), to confirm that the series' factor uses the new company's open.
If they show otherwise, bring it to me.") Written and committed before it is
run. Registered first: research/registry/phase-1.yaml,
decisions_added_8_dec_2026_night, and research/CHANGELOG.md ("a fresh
session, 8:30pm").

THE 13 are the spin-offs whose engine's factor was worked out on 8 Dec from a
new listing's first close, and whose saved answer holds a close and a volume
for each bar and NO OPEN (results/spin_off_as_is_first_closes.json): Fortive,
Versum, Quality Care Properties, Lamb Weston, Conduent, JBG SMITH, Apergy,
Perspecta, Garrett Motion, Resideo, Kontoor Brands, Vontier and Apartment
Income REIT. If the tables do not give exactly these 13, nothing is asked.

WHAT IS ASKED OF ALPACA, read only: for each of the 13 symbols ONE call, the
request its saved answer came from (bars as traded from seven days before the
listed day to seven days after, asked as of seven days after), kept this time
with each bar's open. 13 CALLS. An answer that is saved is not asked again.
THE NEW ANSWER MUST BE THE SAVED ONE: the same days, closes and volumes
(research.lab.spin_off_rules.one_series). A symbol where it is not is listed
and not judged.

WHAT IS COMPARED, levels on two days, no price change of one series:
  THE SERIES' FACTOR   what the split-adjusted file multiplies the closes
                       before the day by: one over the factor it carries on
                       the day (research.lab.prices.own_splits, measured)
  THE IMPLIED PRICE    parent's close as traded the day before x (1 - the
                       series' factor) / the cited rate: the price of one
                       new share the series' factor stands for, IF it was
                       worked out from the parent's close the day before
                       (research.lab.spin_off_rules.implied_price)
  ROUNDING             what half a cent on each of the four closes the
                       factor is measured from, and on the parent's close,
                       may move the implied price by
THE RULE (research.lab.spin_off_rules.reads_as_the_open, tested). THE LINE is
1% plus the rounding. A symbol reads
  TOO SMALL TO TELL   where rounding alone is over 1% (a factor near one)
  TOO CLOSE TO TELL   where the day's open and close are less than twice the
                      line apart
  THE OPEN            where the implied price is within the line of the open
                      and nearer the open than the day's close
  NOT THE OPEN        otherwise
THE 13 CONFIRM IT when at least one reads THE OPEN and none reads NOT THE
OPEN. Any that reads NOT THE OPEN is brought to the owner with its figures. Those
too small or too close to tell say nothing either way and are counted.

SEEN BEFORE THIS RULE WAS WRITTEN (CHANGELOG.md, 8 Dec 2026, "the 13 closes
pulled and judged by his two rules"): for eight OTHER companies, whose saved
answers hold an open, the implied price against the open: CVET 42.97 and
42.96, DXC 69.09 and 69.22, MFGP 29.49 and 29.52, LTHM 12.83 and 13.00, VMW
124.80 and 125.59, BHF 64.49 and 62.75, PKY 23.52 and 22.75, DOW 53.47 and
55.12. They are put through the same rule from the saved answers, with no
call, and shown BESIDE the 13, marked as seen before. No open of the 13 had
been read.

NOTHING IS APPLIED TO ANY SERIES and no row of the table is changed. No
return, no score.

    RESEARCH_DATA_ROOT=<data> python research/workstreams/phase-1/spin_off_opens.py --dry-run
    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/spin_off_opens.py
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

DRY_RUN = "--dry-run" in sys.argv

from research.lab import paths, pull  # noqa: E402
from research.lab0 import guard  # noqa: E402

if DRY_RUN:
    guard.use_scratch(paths.scratch_db())      # no keys are read for a dry run
else:
    pull.start_up()

import csv  # noqa: E402
import json  # noqa: E402
import os  # noqa: E402
from datetime import date, datetime, timedelta, timezone  # noqa: E402
from pathlib import Path  # noqa: E402

from research.lab import engine_pin, prices, results, split_lists  # noqa: E402
from research.lab import spin_off_rules as rules  # noqa: E402
from research.lab0 import manifest, past_prices  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "spin_off_opens.json"
REPO_RAW = HERE.parents[1] / "data" / "raw"
SAVED_PULL = "phase1_spin_off_closes"                 # the answers of 7 and 8 Dec: close and volume, no open
BY_RULE_PULL = "phase1_spin_off_closes_by_rule"       # the answers of 8 Dec that hold an open
PULL = "phase1_spin_off_opens"
DAYS_BEFORE = DAYS_AFTER = 7
THE_13 = ("FTV", "VSM", "QCP", "LW", "CNDT", "JBGS", "APY", "PRSP", "GTX", "REZI", "KTB", "VNT", "AIRC")
# (parent's key, the day, the symbol, where its terms are, the saved answer that holds its open)
SEEN_BEFORE = (
    ("CUZ", "2016-10-07", "PKY", "spin_off_terms_as_is.csv", "PKY.second.json"),
    ("MET", "2017-08-07", "BHF", "spin_off_terms_as_is.csv", "BHF.second.json"),
    ("DD", "2019-04-02", "DOW", "spin_off_terms_as_is.csv", "DOW.second.json"),
    ("HSIC", "2019-02-08", "CVET", "spin_off_terms_not_a_first_bar.csv", "CVET.first.json"),
    ("HPE", "2017-04-03", "DXC", "spin_off_terms_not_a_first_bar.csv", "DXC.first.json"),
    ("HPE", "2017-09-01", "MFGP", "spin_off_terms_not_a_first_bar.csv", "MFGP.first.json"),
    ("FMC", "2019-03-04", "LTHM", "spin_off_terms_not_a_first_bar.csv", "LTHM.first.json"),
    ("DELL", "2021-11-02", "VMW", "spin_off_terms_not_a_first_bar.csv", "VMW.first.json"),
)


def rows_of(name: str) -> list[dict]:
    with open(HERE / name, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def the_events() -> list[dict]:
    """The 13: the rows of the terms of the spin-offs left as is on 8 Dec whose symbol is one of THE_13."""
    found = [row for row in rows_of("spin_off_terms_as_is.csv") if row["new_symbol"] in THE_13]
    return [{"key": row["key"], "day": row["day"], "symbol": row["new_symbol"], "company": row["new_company"],
             "rate": split_lists._ratio(row["rate_per_share_after_the_day"]), "rate_in_the_filing": row["rate"],
             "rate_accession": row["rate_accession"]} for row in found]


def compared(key: str, day: str, rate: float, bar: dict | None, files) -> dict:
    """One event's figures: the series' factor as measured, the price it implies, the rounding, and the reading."""
    at = date.fromisoformat(day)
    holder = next(((piece, raw_rows, own) for piece, raw_rows, own in prices._own_pieces(key, files) if at in own), None)
    listed = dict(prices.own_splits(key, files)).get(at)
    if holder is None or listed is None or listed <= 1.0 or bar is None:
        return {"reads": "not read", "why": "no own bar of the parent on the day, no factor over one in its series that day, or no bar of the company"}
    piece, raw_rows, own = holder
    raw = {date.fromisoformat(row[0]): float(row[1]) for row in raw_rows}
    before = max(d for d in own if d < at)
    split = {date.fromisoformat(row[0]): float(row[1])
             for row in prices._load({"first": files.first, "earlier": files.earlier}[piece], "split", key)["rows"] if row[1]}
    series_factor = 1.0 / listed
    implied = rules.implied_price(raw[before], series_factor, rate)
    rounding = (series_factor / (1.0 - series_factor) * rules.step_rounding(raw[before], split[before], raw[at], split[at])
                + rules.HALF_A_CENT / raw[before])
    judged = rules.reads_as_the_open(implied, open_=bar["open"], close=bar["close"], rounding=rounding)
    return {"the_day_before": before.isoformat(), "parents_close_as_traded_the_day_before": raw[before], "the_factor_the_series_carries": listed,
            "the_series_factor_one_over_it": series_factor, "the_implied_price": implied, "rounding": rounding,
            "the_companys_open_on_the_day": bar["open"], "the_companys_close_on_the_day": bar["close"], **judged}


def main() -> int:
    events = the_events()
    if sorted(event["symbol"] for event in events) != sorted(THE_13):
        print(f"STOP: the terms give {sorted(event['symbol'] for event in events)}, not the 13. Nothing is asked.")
        return 2
    saved, folder = paths.raw("alpaca", SAVED_PULL), paths.raw("alpaca", PULL)
    lacking = [event["symbol"] for event in events if not (saved / f"{event['symbol']}.json").is_file()]
    with_an_open = [event["symbol"] for event in events if (saved / f"{event['symbol']}.json").is_file()
                    and any(len(row) > 3 for row in json.loads((saved / f"{event['symbol']}.json").read_text(encoding="utf-8"))["rows"])]
    if lacking or with_an_open:
        print(f"STOP: no saved answer for {lacking}; a saved answer that already holds an open for {with_an_open}. Nothing is asked.")
        return 2
    to_ask = [event for event in events if not (folder / f"{event['symbol']}.json").is_file()]
    now = datetime.now(timezone.utc)
    print(f"events: {len(events)} | symbols: {len({event['symbol'] for event in events})} | calls to make now: {len(to_ask)} (one a symbol)")
    print(f"now {now.astimezone(pull.NZ):%a %d %b %H:%M} NZ | inside the noon-to-midnight window: {pull.in_window(now)}")
    if DRY_RUN:
        for event in to_ask:
            at = date.fromisoformat(event["day"])
            print(f"   would ask {event['symbol']:5s} as traded, {at - timedelta(days=DAYS_BEFORE)} to {at + timedelta(days=DAYS_AFTER)}, "
                  f"as of the later day, each bar with its open")
        print("dry run: no key was read and no call was made")
        return 0

    made = 0
    if to_ask:
        if not pull.in_window(now):
            print("outside the window: nothing asked")
            return 3
        from engine.data_sources import alpaca_client

        client = alpaca_client._data_client()
        pacer = pull.Pacer()
        folder.mkdir(parents=True, exist_ok=True)
        for event in to_ask:
            if not pull.in_window(datetime.now(timezone.utc)):
                print("the window closed part-way")
                break
            at = date.fromisoformat(event["day"])
            first, last = at - timedelta(days=DAYS_BEFORE), at + timedelta(days=DAYS_AFTER)
            pacer.wait()
            frame = past_prices.plain_bars(pull.alpaca_symbol(event["symbol"]), first, last, client, adjustment="raw", asof=last)
            rows = [[d.isoformat(), float(row.close), float(row.volume), float(row.open)] for d, row in frame.iterrows()]
            path = folder / f"{event['symbol']}.json"
            partial = path.with_name(path.name + ".part")
            partial.write_text(json.dumps({"symbol": event["symbol"], "asked_from": first.isoformat(), "asked_to": last.isoformat(),
                                           "asof": last.isoformat(), "adjustment": "raw", "columns": ["day", "close", "volume", "open"],
                                           "rows": rows}), encoding="utf-8")
            os.replace(partial, path)
            print(f"   {event['symbol']:5s} {len(rows)} bars, first {rows[0][0] if rows else None}", flush=True)
        made = pacer.calls
        home = REPO_RAW / "alpaca" / PULL
        home.mkdir(parents=True, exist_ok=True)
        entries = [{"file": path.name, "rows": len(json.loads(path.read_text(encoding="utf-8"))["rows"]),
                    "query": "StockBarsRequest(adjustment=raw, 7 days before the listed day to 7 days after, asof the later day), with the open"}
                   for path in sorted(folder.glob("*.json")) if path.name != manifest.MANIFEST]
        recorded = manifest.record(folder, pulled_at=datetime.now(timezone.utc),
                                   source="Alpaca daily bars as traded, read only, for the opens of 13 new companies on their listed days "
                                          "(the owner, 8 Dec 2026), by research/workstreams/phase-1/spin_off_opens.py",
                                   entries=entries)
        if home.resolve() != folder.resolve():
            os.replace(recorded, home / manifest.MANIFEST)
    not_saved = [event["symbol"] for event in events if not (folder / f"{event['symbol']}.json").is_file()]
    if not_saved:
        print(f"STOP: not every answer is saved ({not_saved}). Nothing is worked out.")
        return 4

    files = prices.default_files()
    out_rows = []
    for event in events:
        new = json.loads((folder / f"{event['symbol']}.json").read_text(encoding="utf-8"))["rows"]
        old = json.loads((saved / f"{event['symbol']}.json").read_text(encoding="utf-8"))["rows"]
        same = rules.one_series(old, new)
        row = {**event, "the_new_answer_is_the_saved_one": same}
        if not same["one_series"] or same["days_compared"] != len(old):
            row.update({"reads": "not read", "why": "the new answer is not the saved one"})
        else:
            row.update(compared(event["key"], event["day"], event["rate"], rules.bar_on(new, event["day"]), files))
        out_rows.append(row)
    beside = []
    by_rule = paths.raw("alpaca", BY_RULE_PULL)
    for key, day, symbol, table, name in SEEN_BEFORE:
        found = [row for row in rows_of(table) if row["key"] == key and row["day"] == day and row.get("new_symbol", row.get("symbol")) == symbol]
        if len(found) != 1:
            raise RuntimeError(f"{key} {day} {symbol}: {len(found)} rows in {table}, not one")
        rate = split_lists._ratio(found[0].get("rate_per_share_after_the_day") or found[0]["rate"])
        bars = json.loads(paths.must_exist(by_rule / name).read_text(encoding="utf-8"))["rows"]
        beside.append({"key": key, "day": day, "symbol": symbol, "rate": rate, "SEEN_BEFORE_THE_RULE_WAS_WRITTEN": True,
                       **compared(key, day, rate, rules.bar_on(bars, day), files)})

    tally: dict[str, int] = {}
    for row in out_rows:
        tally[row["reads"]] = tally.get(row["reads"], 0) + 1
    not_the_open = [(row["key"], row["day"], row["symbol"]) for row in out_rows if row["reads"] not in ("the open", "too small to tell", "too close to tell")]
    confirmed = tally.get("the open", 0) >= 1 and not not_the_open
    results.write_new(OUT, {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
                            "what_this_is": "price levels on two days; nothing is applied to a series and no row of the table is changed",
                            "calls_made_this_run": made, "events": len(out_rows), "reads": tally,
                            "the_13_confirm_that_the_series_factor_uses_the_open": confirmed, "brought_to_the_owner": not_the_open,
                            "each": out_rows, "beside_seen_before_the_rule_was_written": beside}, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"calls made this run: {made}")
    for row in out_rows + beside:
        mark = " (seen before)" if row.get("SEEN_BEFORE_THE_RULE_WAS_WRITTEN") else ""
        if "the_implied_price" not in row:
            print(f"   {row['key']:5s} {row['day']} {row['symbol']:5s} NOT READ: {row.get('why')}{mark}")
            continue
        print(f"   {row['key']:5s} {row['day']} {row['symbol']:5s} the series' factor {row['the_series_factor_one_over_it']:.4f} | implied "
              f"{row['the_implied_price']:.2f} | open {row['the_companys_open_on_the_day']} ({100 * row['off_the_open']:.2f}% off) | close "
              f"{row['the_companys_close_on_the_day']} ({100 * row['off_the_close']:.2f}% off) | line {100 * row['line']:.2f}% | "
              f"{row['reads'].upper()}{mark}")
    print(f"the 13 read: {tally} | THE 13 CONFIRM THAT THE SERIES' FACTOR USES THE OPEN: {confirmed} | brought to the owner: {not_the_open}")
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    from research.lab import pull as _pull  # noqa: E402

    with _pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main())
