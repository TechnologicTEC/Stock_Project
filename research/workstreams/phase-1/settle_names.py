"""Apply the owner's rules of 4 Dec 2026 to the names with no single SEC company
number, from the evidence settle_names_evidence.py gathered, and write
settled_names.csv.

The rules:
  1. Parent against subsidiary: the company that issued the listed shares,
     whose annual report cover shows the traded ticker (the cover's trading-
     symbol column from 2019; the cover's text before).
  2. Old company against successor: the company filing reports under that
     ticker during the membership months.
  3. A company number shared by two names: accepted as one company.

How they are applied here:
  - AUTOMATIC. If exactly one candidate's own annual reports state the ticker
    (research.lab.annual_reports.companies_stating), that is the company.
  - READ. Where two candidates' reports state it, the lead read the passages
    and wrote down which rule decides and why (READINGS below, each with the
    filing it rests on). These are for the owner to check, and are few.

Nothing is fetched. No price, score or return is read.

    python research/workstreams/phase-1/settle_names.py
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab import paths  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import csv  # noqa: E402
import json  # noqa: E402
from pathlib import Path  # noqa: E402

from research.lab import annual_reports as reports  # noqa: E402

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE / "results" / "settle_names_evidence.json"
TABLE = HERE / "settled_names.csv"

# key -> (company number, rule, what was read). Every one cites the filing(s) it rests on.
READINGS = {
    "CLI": ("0000924901", "1 parent against subsidiary",
            "One combined annual report for both (filed 2020-02-26, 0001562762-20-000075). Its cover lists "
            "'Mack-Cali Realty Corporation Common Stock ... CLI New York Stock Exchange' and, for Mack-Cali Realty, "
            "L.P., 'None'. 0000924901 is the corporation (SEC former name MACK CALI REALTY CORP)."),
    "CVC": ("0001053112", "1 parent against subsidiary",
            "One combined annual report for both (filed 2016-02-25, 0001628280-16-011667). Its cover lists "
            "Cablevision Systems Corporation's Class A common stock on the New York Stock Exchange and, for CSC "
            "Holdings, LLC, 'None'. The cover has no ticker (before 2019); the report says the stock trades 'under "
            "the symbol \"CVC\"'."),
    "WPG": ("0001594686", "1 parent against subsidiary",
            "One combined annual report for both (filed 2018-02-22, 0001594686-18-000009). Its cover lists "
            "Washington Prime Group Inc.'s common stock on the New York Stock Exchange and, for Washington Prime "
            "Group, L.P., 'None'. The report says 'WPG Inc.'s common shares are traded on the NYSE under the symbol "
            "\"WPG.\"'"),
    "NE": ("0001458891", "1 parent against subsidiary",
           "Annual report filed 2017-02-24 (0001628280-17-001689), a combined report. Its cover lists 'Noble "
           "Corporation plc ... England and Wales' with shares on the New York Stock Exchange, and for 'Noble "
           "Corporation ... Cayman Islands' says 'None'. 0001458891 is the plc (SEC former name Noble Corp plc); "
           "0001169055 is the Cayman company (now Noble Finance Co)."),
    "CNL": ("0001089819", "1 parent against subsidiary",
            "One combined annual report for both (filed 2016-02-26, 0001089819-16-000071). Its cover lists Cleco "
            "Corporation's common stock on the New York Stock Exchange; Cleco Power LLC, 'a wholly owned subsidiary "
            "of Cleco Corporation', lists only notes. 0001089819 is Cleco Corporation (SEC former name CLECO CORP). "
            "The ticker CNL itself was not found in the part of the report that was read."),
    "ARNC": ("0000004281", "2 old company against successor",
             "0000004281 (then Arconic Inc., now Howmet Aerospace) states ARNC in its annual reports filed 2017-02-28, "
             "2018-02-26, 2019-02-21 and 2020-02-27: every year of the membership. 0001790982 (Arconic Corp, the "
             "company spun off on 1 April 2020) states it in one report, filed 2020-03-30, two days before the name "
             "left the index."),
    "DLPH": ("0001707092", "2 old company against successor",
             "The name is in the index from January 2018. Delphi Technologies PLC (0001707092) states DLPH as its own "
             "symbol in its reports filed 2018-02-26 and 2019-02-21 and on the cover of the one filed 2020-02-13. "
             "Aptiv (0001521332, Delphi Automotive until December 2017) mentions DLPH in those years only as the "
             "symbol of the company it spun off; its own became APTV (its report filed 2018-02-05)."),
    "TCF": ("0000814184", "2 old company against successor",
            "TWO companies used this ticker, one after the other. 0000814184 (the old TCF Financial) says its stock "
            "trades under 'TCF' in its reports filed 2018-02-23 and 2019-02-26 ('TCB' before that). 0000019612 "
            "(Chemical Financial, which merged with it on 1 August 2019 and took the name) has TCF on its covers "
            "filed 2020-03-02 and 2021-02-26. S&P's release of 25 July 2019 deletes 'TCF Financial' from the S&P "
            "400 on 1 August 2019. So the membership rows are re-keyed (aliases_2016_2021.csv): this key is the old "
            "TCF and ends on 1 August 2019; CHFC is Chemical and runs on, as TCF, to 9 June 2021."),
    "CHFC": ("0000019612", "3 shared number, one company",
             "0000019612 states CHFC in its reports filed 2016-02-26 and 2019-02-28 and TCF on its covers from 2020: "
             "one company, Chemical Financial, renamed TCF Financial in August 2019. See TCF."),
    "TFCF": ("0001308161", "3 shared number, one company",
             "Twenty-First Century Fox, Inc. Its reports filed 2015-08-13 and 2018-08-13 say its two share classes "
             "trade 'under the symbols \"FOXA\" and \"FOX\"'. TFCF is the class B share (FOX until 19 March 2019). "
             "Found by the name in S&P's release table ('Twenty-First Century Fox'), not by the log's '21st Century "
             "Fox'."),
    "TFCFA": ("0001308161", "3 shared number, one company",
              "The class A share of the same company (FOXA until 19 March 2019). See TFCF."),
}


def main() -> int:
    rows = json.loads(EVIDENCE.read_text(encoding="utf-8"))["rows"]
    out, unsettled = [], []
    for row in rows:
        names = {c["cik"]: c.get("sec_name") for c in row["candidates"]}
        stating = reports.companies_stating(row["candidates"])
        if row["key"] in READINGS:
            cik, rule, why = READINGS[row["key"]]
            if cik not in names:
                raise SystemExit(f"{row['key']}: the reading names {cik}, which is not among its candidates")
            how = "read by the lead"
        elif len(stating) == 1:
            cik = stating[0]["cik"]
            cited = stating[0]["reports"]
            others = [c["cik"] for c in row["candidates"] if c["cik"] != cik and c["annual_reports"]]
            by_name_match = [c["cik"] for c in row["candidates"] if "name match" in " ".join(c["found_by"])]
            rule = ("3 shared number, one company" if row["was"] == "shared number" and cik in by_name_match
                    else "hard-to-match name: the same evidence" if row["was"] == "unmatched"
                    else "2 old company against successor")
            why = (f"The only candidate whose own annual report states {' or '.join(row['tickers_traded'])}: "
                   + "; ".join(f"filed {r['filed']} ({r['accession']}, {r['where']})" for r in cited[:3])
                   + (f". {len(others)} other candidate(s) with annual reports in those years do not state it."
                      if others else "."))
            how = "automatic"
        else:
            unsettled.append({"key": row["key"], "stating": [c["cik"] for c in stating]})
            continue
        found_by = next(c["found_by"][0] for c in row["candidates"] if c["cik"] == cik)
        out.append({"key": row["key"], "cik": cik, "sec_name": names[cik], "rule": rule, "how": how,
                    "candidate_found_by": found_by, "was": row["was"], "evidence": why})

    with open(TABLE, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["key", "cik", "sec_name", "rule", "how", "candidate_found_by",
                                                    "was", "evidence"], lineterminator="\n")
        writer.writeheader()
        writer.writerows(out)
    guard.assert_scratch(paths.scratch_db())
    print(f"settled: {len(out)} of {len(rows)} ({sum(r['how'] == 'automatic' for r in out)} automatic, "
          f"{sum(r['how'] != 'automatic' for r in out)} read) | not settled: {unsettled}")
    for r in out:
        print(f"  {r['key']:15s} {r['cik']} {str(r['sec_name'])[:38]:38s} [{r['rule'][:28]:28s}] {r['how']}")
    print(f"wrote {TABLE}")
    return 0 if not unsettled else 2


if __name__ == "__main__":
    raise SystemExit(main())
