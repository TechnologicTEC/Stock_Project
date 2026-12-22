"""Every row of the two change logs, held against the names of the company
the lab reads for its key. A SCREEN FOR A PERSON TO READ, NOT A RULING. NO
PRICE, NO RETURN, NO SCORE, NO CALL. Written and committed before it is run.

WHY (10 Dec 2026). The keys COR and DOC each stand for two companies: the
S&P 400's log means CoreSite Realty and Physicians Realty Trust, and the lab
reads both keys as the companies that use those tickers today (Cencora and
Healthpeak; results/one_key_two_indexes.json). They were seen only because
each is in both indexes in the same months. A key that meant one company in
one stretch of months and another company later, with no month in both,
would not show that way. This screen looks for it by NAME.

THE SCREEN. For every key of the lab's two membership tables, and every row
of either index's change log that adds or removes it (as logged, after the
lab's aliases): does the name THE LOG gives share a distinctive word with any
name of a company the lab reads for the key
(research.lab0.identity.names_agree: "a check for a human to act on, not
proof either way")? The lab's names for a key, from saved files:
  - the name, and every former name, in SEC's saved filing index of each
    company number the lab holds for the key: the number SEC's current
    ticker file gives it, the numbers of its rows in the two lists of
    earlier companies (predecessors.csv, earlier_numbers.csv), and the
    number of its row among Phase 0's past members or the lab's new members;
  - the SEC name written in those rows.
The log's own name for a row is NOT counted among the lab's names.

WHAT IS WRITTEN. Every row whose logged name agrees with none of the lab's
names, by key, with the lab's numbers and names beside it; and, apart, the
keys for which the lab holds no name at all. A row is flagged for a renamed
company whose earlier name SEC's index does not hold, as well as for a key
that means two companies: WHICH IT IS IS NOT SAID HERE. Each flagged key is
read by hand, and nothing is ruled without a filing or SEC's dated lists.

NOTHING IS FIXED and no table is changed. WS00-H2016's result stands as
recorded, with the data it ran on.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/logged_names_against_the_labs_company.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import failures_exe_civi as logs  # noqa: E402  (starts on the scratch database; the two change logs as logged)

import csv  # noqa: E402
import json  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import company_numbers as numbers  # noqa: E402
from research.lab import engine_pin, paths, pull, results  # noqa: E402
from research.lab0 import edgar_raw, guard, identity  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "logged_names_against_the_labs_company.json"
INDEXES = ("sp500", "sp400")


def rows_of(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def main() -> int:
    tables = {index: pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet"))) for index in INDEXES}
    keys = sorted(set(tables["sp500"]["key"]) | set(tables["sp400"]["key"]))
    months_of = {index: tables[index].groupby("key")["month"].agg(["count", "min", "max"]).to_dict("index") for index in INDEXES}
    listing = json.loads(paths.must_exist(paths.raw("edgar", "company_tickers.json")).read_text(encoding="utf-8"))
    today = dict(edgar_raw.ticker_map(listing))
    past = {row["key"]: row for row in rows_of(HERE.parent / "ws-00" / "past_members.csv")}
    new = {row["key"]: row for row in rows_of(HERE / "new_members.csv")}
    earlier = numbers.read_earlier([HERE / "predecessors.csv", HERE / "earlier_numbers.csv"])

    indexes: dict[str, dict | None] = {}

    def filing_index(cik: str) -> dict | None:
        if cik not in indexes:
            indexes[cik] = None
            for folder in ("edgar", "edgar_phase1"):
                path = paths.raw(folder, "submissions") / f"CIK{cik}.submissions.json.gz"
                if path.is_file():
                    indexes[cik] = edgar_raw.read_json(path)
                    break
        return indexes[cik]

    def the_labs(key: str) -> dict:
        found: dict[str, list[str]] = {}
        written = []
        ciks = [today.get(key)] + [row["cik"] for row in earlier.get(key, [])]
        for table, column in ((past, "sec_title"), (new, "sec_name")):
            if key in table:
                ciks.append(table[key].get("cik"))
                written.append(table[key].get(column) or "")
        written += [row.get("sec_name") or "" for row in earlier.get(key, [])]
        for cik in [cik for cik in dict.fromkeys(ciks) if cik]:
            index = filing_index(cik)
            found[cik] = [] if index is None else [index.get("name") or ""] + [former.get("name") or "" for former in index.get("formerNames") or []]
        return {"numbers": found, "names": sorted({name for names in found.values() for name in names if name} | {name for name in written if name})}

    logged = logs.log_rows(tuple(keys))
    flagged: dict[str, dict] = {}
    no_name, rows_judged = set(), 0
    for row in logged:
        if not row["logged_name"]:
            continue
        mine = the_labs(row["key"])
        if not mine["names"]:
            no_name.add(row["key"])
            continue
        rows_judged += 1
        if identity.names_agree(row["logged_name"], mine["names"]):
            continue
        item = flagged.setdefault(row["key"], {"key": row["key"], "the_labs_numbers_and_their_names": mine["numbers"], "the_labs_names": mine["names"],
                                               "member_months": {index: months_of[index].get(row["key"]) for index in INDEXES}, "rows": []})
        item["rows"].append({k: row[k] for k in ("index", "date", "side", "logged_ticker", "logged_name", "reason")})
    each = sorted(flagged.values(), key=lambda item: item["key"])
    results.write_new(OUT, {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the run",
                            "what_this_is": "a screen by name for a person to read; a flag is not a finding; nothing is ruled, nothing is fixed; no "
                                            "price, no return, no score",
                            "keys": len(keys), "log_rows_for_those_keys": len(logged), "log_rows_judged": rows_judged,
                            "keys_flagged": len(each), "rows_flagged": sum(len(item["rows"]) for item in each),
                            "keys_with_no_name_in_the_labs_files": sorted(no_name), "each": each}, default=str)
    guard.assert_scratch(paths.scratch_db())
    print(f"keys {len(keys)} | log rows for them {len(logged)}, judged {rows_judged} | flagged: {len(each)} keys, "
          f"{sum(len(item['rows']) for item in each)} rows | keys with no name in the lab's files: {len(no_name)}")
    for item in each:
        said = "; ".join(f"{row['index']} {row['date']} {row['side']} '{row['logged_name']}'" for row in item["rows"])
        print(f"   {item['key']:14s} log: {said} | lab: {' / '.join(item['the_labs_names'])[:150]}")
    print(f"wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
