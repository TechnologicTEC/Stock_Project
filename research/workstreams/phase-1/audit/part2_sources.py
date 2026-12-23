"""Does every row of Phase 1's ruled tables cite its source? (The audit's part
2, job A, 13 Dec 2026. RULES.md: "Every ruling on what an event is cites a
filing and a sentence.") It counts; it rules nothing. No return, no price, no
call.

THE TABLES. Every .csv file in research/workstreams/phase-1 itself, as
committed (35 tables, 1,234 rows when this was written).

THE SOURCE COLUMNS of each table are named in SOURCE_COLUMNS below, by the
audit, from the tables' headings: the columns that say where a row comes from
(accession, form, filed, says, evidence, why, reason, cites, link, report,
ruled_by, note and the like). A table not named there stops the run.

EACH ROW is put in the FIRST class it meets, in this order, on the text of its
source columns joined:

  empty         every source column is empty
  filing        an SEC accession number (ten digits, two, six), or a form and
                a filing date (a form column and a filed column both set, or a
                form such as 10-K, 8-K, N-30D written next to a date)
  saved record  a saved file's name (.xml, .json, .htm, .html, .xlsx, .txt,
                .gz) that is not a lab result, a URL or a web address, or a
                named outside record (State Street's file, SEC's dated ticker
                lists, SEC's list of names, S&P's press release, the S&P log)
  lab result    a lab result file (results/....json) or another ruled table
                (a .csv name)
  ruling only   a ruling of the owner's (his name and a date) and nothing above
  prose only    none of the above

For each table: its rows, the count in each class, and the row numbers (from
1 in file order, as part2_sample.py numbers them) of every row in the last
four classes, with its key, so a person can read them.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/audit/part2_sources.py
"""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, ".")

from research.lab import engine_pin, paths, pull, results  # noqa: E402
from research.lab0 import guard  # noqa: E402

HERE = Path(__file__).resolve().parent
TABLES = HERE.parent
OUT = HERE / "results" / "part2_sources.json"

SOURCE_COLUMNS = {
    "aliases_2016_2021.csv": ["evidence"],
    "berkshire_class_b_terms.csv": ["report", "evidence"],
    "big_steps_read.csv": ["accession", "says"],
    "bkh_nwe_numbers.csv": ["evidence"],
    "carried_on.csv": ["form", "filed", "accession", "what_the_new_companys_filing_shows"],
    "dividends_at_the_filed_amount.csv": ["accession", "says", "why"],
    "dividends_listed_twice.csv": ["reads", "why", "carried"],
    "dividends_of_another_company.csv": ["why"],
    "earlier_numbers.csv": ["how", "evidence"],
    "extra_changes_2016_2021.csv": ["reason", "evidence"],
    "identity_filed_prices.csv": ["form", "filed", "accession", "what_the_filing_says"],
    "identity_same_shares.csv": ["form", "filed", "accession", "what_the_filing_shows"],
    "new_members.csv": ["evidence"],
    "no_return_months.csv": ["ruled_by", "reason"],
    "predecessors.csv": ["how", "evidence"],
    "price_pieces.csv": ["link", "evidence"],
    "price_requests_earlier.csv": ["evidence"],
    "series_rulings.csv": ["reason", "evidence"],
    "settled_names.csv": ["candidate_found_by", "evidence"],
    "share_class_rulings.csv": ["report_read", "evidence"],
    "spin_off_symbol_companies.csv": ["parent_accession", "says"],
    "spin_off_terms.csv": ["rate_accession", "says_rate", "symbol_accession", "says_symbol"],
    "spin_off_terms_as_is.csv": ["rate_accession", "says_rate", "symbol_accession", "says_symbol"],
    "spin_off_terms_big_steps.csv": ["rate_accession", "says_rate", "symbol_accession", "says_symbol"],
    "spin_off_terms_no_list.csv": ["rate_accession", "says_rate", "symbol_accession", "says_symbol"],
    "spin_off_terms_not_a_first_bar.csv": ["rate_accession", "says_rate", "second_rate_accession", "says_second_rate",
                                           "symbol_accession", "says_symbol", "state"],
    "spin_off_terms_seven_new.csv": ["rate_accession", "says_rate", "symbol_accession", "says_symbol"],
    "spin_off_terms_seven_trading.csv": ["rate_accession", "says_rate", "second_rate_accession", "says_second_rate",
                                         "says_one_distribution", "symbol_accession", "says_symbol", "symbol_source"],
    "spin_offs_in_no_list.csv": ["why"],
    "split_list_fixes.csv": ["why"],
    "split_list_rulings.csv": ["form", "filed", "accession", "says", "note"],
    "spy_series_rulings.csv": ["cites"],
    "spy_stated_totals.csv": ["form", "filed", "filing", "row_label"],
    "unchecked_jump_rulings.csv": ["form", "filed", "accession", "says", "note"],
    "visa_as_converted.csv": ["report", "evidence"],
}

ACCESSION = re.compile(r"\b\d{10}-\d{2}-\d{6}\b")
FORM_AND_DATE = re.compile(r"\b(?:10-K|10-Q|8-K|8-K12B|8-K12G3|10-K405|20-F|40-F|S-4|S-1|N-30D|N-CSR|DEFM14A|DEF 14A|425|Form 25|25-NSE|15-12G)"
                           r"\b[^.;]{0,40}?\b(?:\d{4}-\d{2}-\d{2}|\d{1,2} [A-Z][a-z]+ \d{4}|[A-Z][a-z]+ \d{1,2}, \d{4})")
SAVED_FILE = re.compile(r"\b[\w\-]+\.(?:xml|htm|html|xlsx|txt|gz)\b|\b(?!results/)[\w\-]+/[\w\-./]+\.json\b")
WEB = re.compile(r"https?://|www\.|\b[\w\-]+\.(?:com|org|gov)\b")
OUTSIDE_RECORD = re.compile(r"State Street|SEC's dated (?:ticker )?lists|SEC's list|press release|S&P's release|S&P 500 log|S&P 400 log|"
                            r"the log's own|the log row|same log row|SEC filing index|annual report", re.I)
LAB_RESULT = re.compile(r"results/[\w\-]+\.json|\b[\w\-]+\.csv\b")
RULING = re.compile(r"the owner[^.]{0,40}?\d{1,2} Dec(?:ember)? 2026|\d{1,2} Dec(?:ember)? 2026[^.]{0,40}?The owner|the owner's (?:word|rule|ruling)", re.I)

CLASSES = ("empty", "filing", "saved record", "lab result", "ruling only", "prose only")


def rows_of(path: Path) -> list[dict]:
    with open(path, encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def classify(row: dict, columns: list[str]) -> str:
    values = {column: (row.get(column) or "").strip() for column in columns}
    text = " | ".join(value for value in values.values() if value)
    if not text:
        return "empty"
    if ACCESSION.search(text) or FORM_AND_DATE.search(text) or (values.get("form") and values.get("filed")):
        return "filing"
    if SAVED_FILE.search(text) or WEB.search(text) or OUTSIDE_RECORD.search(text):
        return "saved record"
    if LAB_RESULT.search(text):
        return "lab result"
    if RULING.search(text):
        return "ruling only"
    return "prose only"


def main() -> int:
    guard.use_scratch(paths.scratch_db())
    found = sorted(path.name for path in TABLES.glob("*.csv"))
    unnamed = [name for name in found if name not in SOURCE_COLUMNS]
    if unnamed:
        print(f"STOPPED: no source columns named for {unnamed}. Nothing written.")
        return 2
    tables = []
    for name in found:
        rows = rows_of(TABLES / name)
        columns = SOURCE_COLUMNS[name]
        missing = [column for column in columns if rows and column not in rows[0]]
        if missing:
            print(f"STOPPED: {name} has no column {missing}. Nothing written.")
            return 2
        counts = {cls: 0 for cls in CLASSES}
        flagged = []
        for number, row in enumerate(rows, start=1):
            cls = classify(row, columns)
            counts[cls] += 1
            if cls not in ("filing", "saved record"):
                key = row.get("key") or row.get("ticker") or row.get("ex_date") or row.get("period_end") or ""
                flagged.append({"row": number, "key": key, "class": cls})
        tables.append({"table": name, "rows": len(rows), "source_columns": columns, "by_class": counts, "rows_not_citing_a_filing_or_record": flagged})
    totals = {cls: sum(t["by_class"][cls] for t in tables) for cls in CLASSES}
    out = {"run": engine_pin.stamp(), "rule": "this script's docstring, written before it was run",
           "what_this_is": "a count of what each row of each ruled table cites; it judges no value",
           "tables": len(tables), "rows_in_all": sum(t["rows"] for t in tables), "by_class_in_all": totals, "by_table": tables}
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())
    for t in tables:
        print(f"   {t['table']:40s} {t['rows']:4d} | " + ", ".join(f"{cls} {n}" for cls, n in t["by_class"].items() if n))
    print(f"   {len(tables)} tables, {out['rows_in_all']} rows | {totals} | wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
