"""Which names had a cash dividend go ex between the price pulls? (the owner, 4 Dec
2026, after the match against Phase 0 found four names off by up to 0.08
percentage points.)

Why it matters. A fully adjusted close depends on the day it is asked for:
once a dividend has gone ex, every earlier adjusted close is scaled down by it
and rounded to cents again. Phase 0's adjusted closes were pulled on 2 Dec
2026 (09:57 UTC) and the lab's on 4 Dec 2026 (02:36 to 03:15 UTC for the first
run; later the same day for the names added since). A name with an ex-date in
between sits on a different base in the two pulls, and its returns can differ
in the second decimal for no other reason.

The owner's rule: the wider tolerance in the match (0.1 percentage points) is
allowed ONLY for a name where Alpaca's own corporate actions show such a
dividend. This script asks Alpaca for the cash dividends with an ex-date from
1 to 4 December 2026 for every symbol the lab has a price file for, saves the
answer once, and lists the names. The four names the match flagged (J, QCOM,
HRB, CRI) are reported one by one.

Rules as for every pull (research/lab/pull.py): the scratch database first;
the two Alpaca market-data keys and nothing else from the main folder's .env;
only between noon and midnight NZ; no faster than 100 calls a minute. Alpaca
is read only. No price change and no return is read: the one figure taken
from the price files is each name's close of ONE day, 30 November 2026, to
show the size of the dividend beside the size of the shift.

    RESEARCH_DATA_ROOT=<data> python research/workstreams/phase-1/dividends_between_pulls.py --dry-run
    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/dividends_between_pulls.py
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

import json  # noqa: E402
import os  # noqa: E402
from collections import Counter  # noqa: E402
from datetime import datetime, timezone  # noqa: E402
from pathlib import Path  # noqa: E402
from zoneinfo import ZoneInfo  # noqa: E402

NEW_YORK = ZoneInfo("America/New_York")

from research.lab import engine_pin  # noqa: E402
from research.lab0 import manifest, past_prices  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "dividends_between_pulls.json"
REPO_RAW = HERE.parents[1] / "data" / "raw"
# WHAT THE FIRST ASK TAUGHT (4 Dec 2026, 9:33pm NZ). Alpaca's `start` and `end` are matched against the
# day a dividend is PROCESSED (its payable day), not its ex-date: the 88 rows that came back have
# ex-dates from 20 October to 1 December and process dates of 1 to 4 December. So that ask could not
# show an ex-date of 2 to 4 December, whose pay day is later. The second ask covers pay days to the end
# of March 2027; whether Alpaca lists a dividend before it is paid is what it finds out.
ASKS = (("cash_dividends_2026-12-01_to_2026-12-04.json", "2026-12-01", "2026-12-04"),
        ("cash_dividends_2026-12-05_to_2027-03-31.json", "2026-12-05", "2027-03-31"))
PHASE0_PULLED_UTC = "2026-12-02T09:57:33+00:00"  # research/data/raw/alpaca/all_adjusted/MANIFEST.json
FIRST_EX_DATE_BETWEEN = "2026-12-02"            # an ex-date of 1 Dec was already past when Phase 0 pulled
SYMBOLS_PER_CALL = 100
FLAGGED = ("J", "QCOM", "HRB", "CRI")           # the plain names the match found differing
LAST_BAR = "2026-11-30"


def folder() -> Path:
    return paths.raw("alpaca", "corporate_actions")


def lab_symbols() -> dict[str, dict]:
    """{key: {"symbol", "pulled_utc"}} for every name with a fully adjusted file from the first pull."""
    out = {}
    for path in sorted(paths.must_exist(paths.raw("alpaca", "phase1_2016", "all")).glob("*.json")):
        if path.name == manifest.MANIFEST:
            continue
        payload = json.loads(path.read_text(encoding="utf-8"))
        out[payload["key"]] = {"symbol": payload["symbol"], "pulled_utc": payload.get("pulled_utc"),
                               "last_bar": payload["rows"][-1][0] if payload["rows"] else None}
    return out


def main() -> int:
    names = lab_symbols()
    symbols = sorted({name["symbol"] for name in names.values()})
    to_ask = [ask for ask in ASKS if not (folder() / ask[0]).is_file()]
    calls = len(to_ask) * -(-len(symbols) // SYMBOLS_PER_CALL)
    now = datetime.now(timezone.utc)
    print(f"names with a fully adjusted file: {len(names)} | symbols: {len(symbols)} | calls to make now: {calls} "
          f"(one for each {SYMBOLS_PER_CALL} symbols; more only if an answer runs past 1,000 rows)")
    print(f"now {now.astimezone(pull.NZ):%a %d %b %H:%M} NZ | inside the noon-to-midnight window: {pull.in_window(now)}")
    if DRY_RUN:
        print("dry run: no key was read and no call was made")
        return 0

    made = 0
    if to_ask:
        if not pull.in_window(now):
            print("outside the window: nothing asked")
            return 3
        import requests

        from engine.data_sources import alpaca_client

        key, secret = alpaca_client._require_keys()
        pacer = pull.Pacer()
        for name, start, end in to_ask:
            rows = []
            for i in range(0, len(symbols), SYMBOLS_PER_CALL):
                params = {"symbols": ",".join(symbols[i:i + SYMBOLS_PER_CALL]), "start": start, "end": end,
                          "types": "cash_dividend", "limit": 1000}
                while True:
                    pacer.wait()
                    response = requests.get(alpaca_client._CORPORATE_ACTIONS_URL, params=params, timeout=20,
                                            headers={"APCA-API-KEY-ID": key, "APCA-API-SECRET-KEY": secret})
                    response.raise_for_status()          # an outage must not read as "no dividends"
                    body = response.json()
                    rows += (body.get("corporate_actions") or {}).get("cash_dividends") or []
                    token = body.get("next_page_token")
                    if not token:
                        break
                    params = {**params, "page_token": token}
            saved = folder() / name
            saved.parent.mkdir(parents=True, exist_ok=True)
            partial = saved.with_name(saved.name + ".part")
            partial.write_text(json.dumps({"asked_utc": datetime.now(timezone.utc).isoformat(), "start": start, "end": end,
                                           "types": "cash_dividend", "symbols_asked": len(symbols), "rows": rows},
                                          indent=1), encoding="utf-8")
            os.replace(partial, saved)
        made = pacer.calls
        entries = []
        for name, start, end in ASKS:
            if (folder() / name).is_file():
                held = json.loads((folder() / name).read_text(encoding="utf-8"))
                entries.append({"file": name, "rows": len(held["rows"]),
                                "query": f"types=cash_dividend, start={start}, end={end}, {held['symbols_asked']} symbols"})
        recorded = manifest.record(folder(), pulled_at=datetime.now(timezone.utc),
                                   source="Alpaca corporate actions (v1beta1), cash dividends; start and end are matched "
                                          "against the process (pay) day; read only, by "
                                          "research/workstreams/phase-1/dividends_between_pulls.py",
                                   entries=entries)
        home = REPO_RAW / "alpaca" / "corporate_actions"
        if home.resolve() != folder().resolve():
            home.mkdir(parents=True, exist_ok=True)
            os.replace(recorded, home / manifest.MANIFEST)

    answers = [json.loads((folder() / name).read_text(encoding="utf-8")) for name, _, _ in ASKS]
    answer = {"asked_utc": [a["asked_utc"] for a in answers], "rows": [row for a in answers for row in a["rows"]]}
    by_symbol: dict[str, list[dict]] = {}
    for row in answer["rows"]:
        by_symbol.setdefault(row.get("symbol", ""), []).append(row)

    def pulled(name: dict) -> str:
        # The first run stamped no file; it ran from 02:36 to 03:15 UTC on 4 Dec (results/pull_prices_2016.json).
        return name["pulled_utc"] or "2026-12-04T03:14:51+00:00"

    between = {}
    for key, name in names.items():
        # The lab's pull was on 4 Dec UTC: the evening of 3 Dec in New York for the first run, the small
        # hours of 4 Dec in New York for the later one. An ex-date counts as between the pulls when it is
        # on or after 2 Dec (the day Phase 0 pulled, at 04:57 in New York) and no later than the New York
        # date of the lab's own pull of that name.
        last = datetime.fromisoformat(pulled(name)).astimezone(NEW_YORK).date().isoformat()
        rows = [row for row in by_symbol.get(name["symbol"], [])
                if FIRST_EX_DATE_BETWEEN <= row.get("ex_date", "") <= last]
        if rows and name["last_bar"] == LAST_BAR:
            between[key] = [{"ex_date": row.get("ex_date"), "rate": row.get("rate"), "special": row.get("special"),
                             "record_date": row.get("record_date"), "payable_date": row.get("payable_date")} for row in rows]

    flagged = {}
    for key in FLAGGED:
        new = json.loads((paths.raw("alpaca", "phase1_2016", "all") / f"{past_prices.file_stem(key)}.json").read_text(encoding="utf-8"))
        old = json.loads((paths.raw("alpaca", "all_adjusted") / f"{past_prices.file_stem(key)}.json").read_text(encoding="utf-8"))
        raw = json.loads((paths.raw("alpaca", "phase1_2016", "raw") / f"{past_prices.file_stem(key)}.json").read_text(encoding="utf-8"))
        new_close = {row[0]: row[1] for row in new["rows"]}[LAST_BAR]
        old_close = {row[0]: row[1] for row in old["rows"]}[LAST_BAR]
        raw_close = {row[0]: row[1] for row in raw["rows"]}[LAST_BAR]
        rows = between.get(key, [])
        rate = sum(float(row["rate"]) for row in rows) if rows else None
        flagged[key] = {"dividends_between_the_pulls": rows, "confirmed": bool(rows),
                        "all_dividends_alpaca_lists_1_to_4_dec": by_symbol.get(names[key]["symbol"], []),
                        "shift_seen_on_30_nov": round(new_close / old_close, 5),
                        "shift_a_dividend_of_that_size_gives": round(1 - rate / raw_close, 5) if rate else None}

    out = {"run": engine_pin.stamp(), "alpaca_calls_made_now": made, "asked_utc": answer["asked_utc"],
           "asks_by_process_day": [list(ask) for ask in ASKS], "phase0_adjusted_closes_pulled_utc": PHASE0_PULLED_UTC,
           "ex_dates_in_the_answers": dict(sorted(Counter(row.get("ex_date") for row in answer["rows"]).items())),
           "rule": f"between the pulls = an ex-date from {FIRST_EX_DATE_BETWEEN} to the New York date of the lab's own pull "
                   "of that name (3 Dec for the first run, 4 Dec for the names pulled later), for a name whose bars run "
                   "to 30 Nov 2026",
           "cash_dividend_rows": len(answer["rows"]), "symbols_with_one": len(by_symbol),
           "names_with_a_dividend_between_the_pulls": len(between), "the_four_flagged": flagged, "names": between}
    from research.lab import results  # noqa: E402  (the one door for a result file: it never writes over an earlier run)
    results.write_new(OUT, out)
    guard.assert_scratch(paths.scratch_db())

    print(f"Alpaca calls made now: {made} | cash dividends processed {ASKS[0][1]} to {ASKS[-1][2]}: {len(answer['rows'])} rows "
          f"for {len(by_symbol)} symbols | names with an ex-date between the pulls: {len(between)}")
    print(f"ex-dates from 1 Dec in the answers: "
          f"{ {d: n for d, n in out['ex_dates_in_the_answers'].items() if d and d >= '2026-12-01'} }")
    for key, got in flagged.items():
        shown = "; ".join(f"ex {row['ex_date']} rate {row['rate']}" for row in got["dividends_between_the_pulls"]) or "NONE"
        print(f"   {key:5s} confirmed: {got['confirmed']} | {shown} | shift seen on 30 Nov {got['shift_seen_on_30_nov']}, "
              f"a dividend of that size gives {got['shift_a_dividend_of_that_size_gives']}")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    from research.lab import pull as _pull  # noqa: E402

    with _pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main())
