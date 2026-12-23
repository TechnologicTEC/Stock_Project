"""WHAT MOVES when CoreSite Realty and Physicians Realty Trust get keys of
their own (the owner, 11 Dec 2026: "Two new keys for CoreSite Realty and
Physicians Realty Trust ... Record before any change; count what moves.").
Written and committed BEFORE the membership and the universe table are built
again. It only compares tables: the ones kept from before the change with
the ones built after it.

WHAT IS COMPARED, for each index:
  THE MEMBERSHIP  membership_monthly_<index>_run1.parquet (kept) against
                  membership_monthly_<index>.parquet (built again): the rows
                  (month, key) only in the one and only in the other, by key
                  and by split (discovery to October 2021, validation to May
                  2024, the lockbox after); and whether every month has as
                  many members as it had.
  THE UNIVERSE    universe_<index>_build4.parquet (kept) against
                  universe_<index>.parquet (the fifth build): the rows
                  (month, company number) only in the one and only in the
                  other, by company number; and, for the rows in both, how
                  many differ in any column, by column.

WHAT IS EXPECTED, written before the builds (research/CHANGELOG.md, 11 Dec
2026, "POINT 1"; from results/one_key_two_indexes.json): in the S&P 400, 52
member months (2017-09 to 2021-12) leave the key COR for COR@2021-12-28 and
46 (2020-06 to 2024-03) leave DOC for DOC@2024-03-01; in the universe table
the same 98 rows change their company number (0001140859 to 0001490892;
0000765880 to 0001574540); nothing of the S&P 500 moves; no other row
moves. `as_expected` says whether that is what the tables show. It is a
count, not a pass mark: anything else is listed.

THE FIRST ATTEMPT, said plainly (11 Dec 2026, after the builds). As first
written and committed (c1df1af) this script took (month, company number)
for a row of the universe table. It stopped with an error before writing
any result: the table has rows with no company number, and a row's identity
is (month, key), the key being the table's `ticker` column
(research.lab.universe). Only the comparison of the universe table was
rewritten, on that identity: the rows only in the one build and only in the
other, by key and by company number; and, for the rows in both, which
differ, by column and by key. WHAT IS EXPECTED is unchanged, and nothing of
a build had been compared when it was written. Seen before the rewrite, by
the lead's own check of what identifies a row: the S&P 400's table held 255
rows with no company number before and holds none now; so more than the 98
rows move, which the count will show and which is said with it.

A PRICE LEVEL and a market cap are columns of the universe table; they are
compared for equality only. No return, no score. No call.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/cor_doc_moves_count.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")

from research.lab import paths, pull  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import pandas as pd  # noqa: E402

from research.lab import engine_pin, results  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "cor_doc_moves_count.json"
INDEXES = ("sp500", "sp400")
DISCOVERY_TO, VALIDATION_TO = "2021-10", "2024-05"
EXPECTED = {"sp500": {"left": {}, "came": {}},
            "sp400": {"left": {"COR": 52, "DOC": 46}, "came": {"COR@2021-12-28": 52, "DOC@2024-03-01": 46}}}
EXPECTED_NUMBERS = {"sp500": {"left": {}, "came": {}},
                    "sp400": {"left": {"0001140859": 52, "0000765880": 46}, "came": {"0001490892": 52, "0001574540": 46}}}


def split_of(month: str) -> str:
    return "discovery" if month <= DISCOVERY_TO else "validation" if month <= VALIDATION_TO else "lockbox"


def by(rows: set) -> dict:
    out: dict[str, dict] = {}
    for month, name in sorted(rows):
        one = out.setdefault(str(name), {"rows": 0, "first": month, "last": month, "discovery": 0, "validation": 0, "lockbox": 0})
        one["rows"] += 1
        one["last"] = month
        one[split_of(month)] += 1
    return out


def same(a, b) -> bool:
    if pd.isna(a) and pd.isna(b):
        return True
    return bool(a == b)


def main() -> int:
    out = {"run": engine_pin.stamp(), "rule": "this script's docstring, committed before the builds",
           "what_this_is": "two builds of two tables compared for equality; no return, score or IC", "membership": {}, "universe": {}}
    expected = True
    for index in INDEXES:
        was = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}_run1.parquet")))
        now = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"membership_monthly_{index}.parquet")))
        old = {(str(month), str(key)) for month, key in zip(was["month"], was["key"])}
        new = {(str(month), str(key)) for month, key in zip(now["month"], now["key"])}
        left, came = by(old - new), by(new - old)
        counts_was, counts_now = was.groupby("month").size(), now.groupby("month").size()
        months_same = bool(counts_was.equals(counts_now))
        out["membership"][index] = {"rows_before": int(len(was)), "rows_now": int(len(now)), "left": left, "came": came,
                                    "every_month_has_as_many_members_as_it_had": months_same}
        expected = expected and months_same and {k: v["rows"] for k, v in left.items()} == EXPECTED[index]["left"] \
            and {k: v["rows"] for k, v in came.items()} == EXPECTED[index]["came"]

        u_was = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"universe_{index}_build4.parquet")))
        u_now = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"universe_{index}.parquet")))
        # A ROW IS (month, key): the table's `ticker` column holds the lab's key (research.lab.universe). See THE
        # FIRST ATTEMPT in the docstring: (month, company number) is not a row's identity.
        a = u_was.assign(_k=u_was["month"].astype(str) + "|" + u_was["ticker"].astype(str)).set_index("_k")
        b = u_now.assign(_k=u_now["month"].astype(str) + "|" + u_now["ticker"].astype(str)).set_index("_k")
        if a.index.has_duplicates or b.index.has_duplicates:
            raise ValueError(f"{index}: (month, key) is not one row in a universe table")
        k_was = {tuple(k.split("|", 1)) for k in a.index}
        k_now = {tuple(k.split("|", 1)) for k in b.index}
        u_left, u_came = by(k_was - k_now), by(k_now - k_was)
        both = sorted(set(a.index) & set(b.index))
        numbers_left = by({(k.split("|", 1)[0], str(a.at[k, "cik"])) for k in set(a.index) - set(b.index)})
        numbers_came = by({(k.split("|", 1)[0], str(b.at[k, "cik"])) for k in set(b.index) - set(a.index)})
        columns = [column for column in u_was.columns if column in u_now.columns]
        differ: dict[str, int] = {}
        a2, b2 = a.loc[both, columns], b.loc[both, columns]
        flags = pd.DataFrame({column: [not same(x, y) for x, y in zip(a2[column], b2[column])] for column in columns}, index=both)
        for column in columns:
            if flags[column].any():
                differ[column] = int(flags[column].sum())
        changed = flags[flags.any(axis=1)]
        rows_differ = int(len(changed))
        by_key: dict[str, dict] = {}
        for k, row in changed.iterrows():
            month, key = k.split("|", 1)
            one = by_key.setdefault(key, {"rows": 0, "first": month, "last": month, "columns": set(),
                                          "number_before": set(), "number_now": set()})
            one["rows"] += 1
            one["first"], one["last"] = min(one["first"], month), max(one["last"], month)
            one["columns"] |= {column for column in columns if row[column]}
            one["number_before"].add(str(a.at[k, "cik"]))
            one["number_now"].add(str(b.at[k, "cik"]))
        by_key = {key: {**one, "columns": sorted(one["columns"]), "number_before": sorted(one["number_before"]),
                        "number_now": sorted(one["number_now"])} for key, one in sorted(by_key.items())}
        out["universe"][index] = {"rows_before": int(len(u_was)), "rows_now": int(len(u_now)), "left": u_left, "came": u_came,
                                  "company_numbers_of_the_rows_that_left": numbers_left, "company_numbers_of_the_rows_that_came": numbers_came,
                                  "rows_in_both": len(both), "rows_in_both_that_differ_in_any_column": rows_differ,
                                  "differing_rows_by_column": differ, "keys_with_a_differing_row": len(by_key),
                                  "differing_rows_by_key": by_key,
                                  "rows_with_no_company_number": {"before": int(u_was["cik"].isna().sum()), "now": int(u_now["cik"].isna().sum())}}
        expected = expected and rows_differ == 0 and {k: v["rows"] for k, v in u_left.items()} == EXPECTED[index]["left"] \
            and {k: v["rows"] for k, v in u_came.items()} == EXPECTED[index]["came"] \
            and {k: v["rows"] for k, v in numbers_left.items()} == EXPECTED_NUMBERS[index]["left"] \
            and {k: v["rows"] for k, v in numbers_came.items()} == EXPECTED_NUMBERS[index]["came"]
    out["as_expected"] = bool(expected)
    results.write_new(OUT, out, default=str)
    guard.assert_scratch(paths.scratch_db())
    for index in INDEXES:
        m, u = out["membership"][index], out["universe"][index]
        print(f"   {index} membership {m['rows_before']:,} -> {m['rows_now']:,} | left {({k: v['rows'] for k, v in m['left'].items()})} | "
              f"came {({k: v['rows'] for k, v in m['came'].items()})} | every month as many members: {m['every_month_has_as_many_members_as_it_had']}")
        print(f"   {index} universe   {u['rows_before']:,} -> {u['rows_now']:,} | left {({k: v['rows'] for k, v in u['left'].items()})} | "
              f"came {({k: v['rows'] for k, v in u['came'].items()})} | rows in both that differ {u['rows_in_both_that_differ_in_any_column']} "
              f"{u['differing_rows_by_column']}")
    print(f"AS EXPECTED: {out['as_expected']} | wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call
        raise SystemExit(main())
