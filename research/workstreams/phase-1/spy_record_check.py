"""Alpaca's 41 listed dividends of SPY held against the fund's own record.
The owner, 12 Dec 2026, session 4: "Hold ALL of Alpaca's 41 listed dividends
against that record, not only the two quarters, and bring me any other that
differs"; and, with his go: "Stop and bring me ... any listed dividend other
than March 2016 and June 2018 that differs from the record"; "Do not work
out a quarter's amount from a yearly total: a total may show a quarter is
missing, but each amount comes from a record that states it." Written and
committed before any row of SPY in the record is read.

THE RECORD: State Street's own file of the historical distributions of its
SPDR ETFs (raw/statestreet/, downloaded 12 Dec 2026), read only from the file
whose hash the manifest in git names (research.lab.spy_record.read). The
trust's SEC filings state no quarter's amount
(results/spy_distribution_filings.json).

THE LIST: Alpaca's list of SPY's cash dividends as pulled on 12 Dec 2026,
read only from the file whose hash results/pull_spy.json names.

THE RULE, written on 12 Dec 2026 at 9:04pm, before the record was read
(research.lab.spy_record.hold): a listed dividend AGREES when the record
holds a distribution on its ex-date, of its amount to the last decimal place
the record prints. Otherwise it DIFFERS (another amount; no such day). A
distribution of the record with an ex-date inside the bars that the list
does not hold is NOT LISTED.

WHAT LETS THE WORK CARRY ON (`what_follows`): no listed dividend differs; the
record holds exactly one distribution not listed in March 2016 and exactly
one in June 2018, and no other; no capital gain stands beside a
distribution inside the bars. ANYTHING ELSE STOPS IT and is brought to the owner.
Nothing is taken out by this script.

THE TOTALS, shown beside, with no pass mark. spy_stated_totals.csv holds the
total a unit each of the trust's eleven yearly reports and two half-yearly
reports states, with the filing and the row. Each figure is first held to
its own filing's passage (`not_cited`): a figure that is not the filing's
stops the script. Then the list, and the record, are each added up over each
period by ex-date and held to the stated total, to half a cent
(research.lab.spy_record.totals). A total may show that a quarter is
missing. NO AMOUNT IS MADE FROM ONE.

It makes no call (it runs inside pull.no_network). Amounts a unit only: no
price is read and no return is computed.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/spy_record_check.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")

import csv  # noqa: E402
import json  # noqa: E402
import re  # noqa: E402
from datetime import date  # noqa: E402

from research.lab import paths, pull, results, spy, spy_record  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "spy_record_check.json"
TOTALS = HERE / "spy_stated_totals.csv"
FILINGS = HERE / "results" / "spy_distribution_filings.json"
MANIFEST = HERE.parents[1] / "data" / "raw" / "statestreet" / "MANIFEST.json"      # the copy in git
RECORD_FILE = "spdr-etf-historical-distributions.xlsx"
EXPECTED = {"March 2016": "2016-03", "June 2018": "2018-06"}


def stated_totals(path) -> list[dict]:
    """The table of stated totals: {"period_end", "months", "a_unit", "form", "filed", "filing", "row_label"}."""
    with open(path, encoding="utf-8", newline="") as handle:
        return [{"period_end": date.fromisoformat(row["period_end"]), "months": int(row["months"]), "a_unit": float(row["a_unit"]),
                 "form": row["form"], "filed": row["filed"], "filing": row["filing"], "row_label": row["row_label"]}
                for row in csv.DictReader(handle)]


def not_cited(stated: list[dict], filings: dict) -> list[str]:
    """What is wrong with the table, row by row: a figure must be the first figure a unit after its row label in a
    passage gathered from its own filing. Empty when every row is the filing's."""
    passages = {doc["accession"]: doc["passages"] for doc in filings["documents"]}
    wrong = []
    for row in stated:
        if row["filing"] not in passages:
            wrong.append(f"{row['filing']}: no such filing among those read")
            continue
        pattern = re.compile(re.escape(row["row_label"]) + r"\s*\(\s*(\d+\.\d\d)\s*\)")
        found = [match.group(1) for passage in passages[row["filing"]] for match in pattern.finditer(passage)]
        if not found:
            wrong.append(f"{row['filing']}: its row label is not in the passages read")
        elif found[0] != f"{row['a_unit']:.2f}":
            wrong.append(f"{row['filing']}: the filing's row reads {found[0]}, the table {row['a_unit']:.2f}")
    return wrong


def what_follows(held: dict) -> dict:
    """{"carry_on", "stops"}: whether the work may carry on, and every reason it may not (the docstring)."""
    stops = [f"{row['ex_date']}: the listed dividend differs from the record ({row['reads']})" for row in held["differ"]]
    other = list(held["not_listed"])
    for name, month in EXPECTED.items():
        inside = [row for row in held["not_listed"] if row["ex_date"].startswith(month)]
        other = [row for row in other if row not in inside]
        if len(inside) != 1:
            stops.append(f"{name}: the record holds {len(inside)} distribution(s) the list does not hold, not one")
    stops += [f"{row['ex_date']}: in the record and not in the list" for row in other]
    if held["record_rows_with_a_capital_gain"]:
        stops.append(f"a capital gain stands beside a distribution inside the bars, which is not ruled: {held['record_rows_with_a_capital_gain']}")
    return {"carry_on": not stops, "stops": stops}


def main(argv: list[str]) -> int:
    from research.lab import engine_pin
    from research.lab0 import guard

    with pull.no_network():
        guard.use_scratch(paths.scratch_db())
        stated = stated_totals(TOTALS)
        wrong = not_cited(stated, json.loads(FILINGS.read_text(encoding="utf-8")))
        if wrong:
            print("STOP: the table of stated totals is not what the filings read state. Nothing is compared.")
            for line in wrong:
                print(f"   {line}")
            return 2

        pulled = json.loads(spy.RESULT.read_text(encoding="utf-8"))
        list_file = paths.must_exist(spy.dividends_file())
        if spy.file_hash(list_file) != pulled["files"]["dividends"]["sha256"]:
            print(f"STOP: {list_file.name} is not the list the pull's result names. Nothing is compared.")
            return 2
        listed = [row for row in json.loads(list_file.read_text(encoding="utf-8"))["rows"] if row.get("symbol") == spy.SYMBOL]
        first, last = date.fromisoformat(pulled["files"]["all"]["first"]), date.fromisoformat(pulled["files"]["all"]["last"])

        entry = {held["file"]: held for held in json.loads(MANIFEST.read_text(encoding="utf-8"))["files"]}[RECORD_FILE]
        record = spy_record.read(paths.raw("statestreet", RECORD_FILE), sha256=entry["sha256"])

        held = spy_record.hold(listed, record, first=first, last=last)
        follows = what_follows(held)
        of_the_list = spy_record.totals([(date.fromisoformat(row["ex_date"]), float(row["rate"])) for row in listed], stated)
        of_the_record = spy_record.totals([(row["ex_date"], row["amount"]) for row in record], stated)
        out = {"run": engine_pin.stamp(), "rule": "this script's docstring and research.lab.spy_record's, committed before the record's rows of SPY were read",
               "the_list": {"file": list_file.name, "sha256": pulled["files"]["dividends"]["sha256"], "rows": len(listed)},
               "the_record": {"file": RECORD_FILE, "address": entry["url"], "downloaded_at_utc": entry["downloaded_at_utc"],
                              "sha256": entry["sha256"], "rows_of_spy": len(record), "first_ex_date": record[0]["ex_date"].isoformat(),
                              "last_ex_date": record[-1]["ex_date"].isoformat(),
                              "decimal_places_printed": sorted({row["decimals"] for row in record})},
               "the_bars": [first.isoformat(), last.isoformat()], "held": held, "what_follows": follows,
               "stated_totals": {"table": TOTALS.name, "rows": len(stated), "each_is_its_filings_figure": True,
                                 "of_the_list": of_the_list, "of_the_record": of_the_record}}
        results.write_new(OUT, out)
        guard.assert_scratch(paths.scratch_db())

    print(f"the list: {held['listed_rows']} rows | the record: {len(record)} rows of SPY, {record[0]['ex_date']} to {record[-1]['ex_date']}, "
          f"{held['record_rows_inside_the_bars']} inside the bars")
    print(f"AGREE: {held['agree']} of {held['listed_rows']} | DIFFER: {len(held['differ'])} | NOT LISTED: {len(held['not_listed'])}")
    for row in held["differ"]:
        print(f"   differs {row['ex_date']}: listed {row['listed']}, the record {row['record']} ({row['reads']})")
    for row in held["not_listed"]:
        print(f"   not listed {row['ex_date']}: the record {row['record']}")
    for name, rows in (("the list", of_the_list), ("the record", of_the_record)):
        print(f"stated totals, {name}: agree {sum(row['agrees'] for row in rows)} of {len(rows)} | do not: "
              + "; ".join(f"{row['period_end']} ({row['months']} months) stated {row['stated']:.2f}, sum {row['sum']:.6f} of {row['dividends']}"
                          for row in rows if not row["agrees"]))
    print(f"CARRY ON: {follows['carry_on']}" + "".join(f"\n   STOP: {stop}" for stop in follows["stops"]) + f" | wrote {OUT.name}")
    return 0 if follows["carry_on"] else 3


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
