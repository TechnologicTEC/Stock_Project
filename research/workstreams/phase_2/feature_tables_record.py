"""The record that holds the lab's SIC codes to a file (the owner, 23 Dec 2026, his ruling 7 on WS-06's places: "The lab gives
features two ready-made tables, each held to its hash: SIC codes, and SPY's closes"). Run once, by the lead.

WHY IT IS NEEDED. SPY's closes are already held to the hashes of phase-1/results/spy_series.json. The SIC codes are a column
of the lab's two universe tables, and no committed file named those by a hash.

THE CHECK. The files are taken as the ones the lab's settings were checked on (12 Dec 2026,
phase-1/results/run_settings_check.json) if they hold as many rows with a sector and with a market cap as that result
counted, in both indexes. If a count differs nothing is written. (The lead had looked at the sector counts and the two hashes by
hand before writing this, and the counts agreed: it is a record with a guard, not a blind test.) It also counts what a feature
will be handed: the member months with a code and without one.

RUN AGAIN FOR THE SIXTH BUILD (the owner's ruling M, 26 Dec 2026: "its rule may say that the market cap counts move by exactly 720 blanks and 6 new figures,
and by nothing else"). The fifth build is beside it as universe_<index>_build5.parquet, whose counts must still be the ones of 12 Dec 2026. The two hold the same rows (day and
name), with the same sector and SIC code in each; and over both indexes exactly 720 rows lose their market cap and 6 gain one. If anything else moved, nothing is written.
(That run is feature_tables_run2.json, made by this script as it stood at ee00fd7.)

RUN AGAIN FOR THE SEVENTH BUILD (ruling L1, 28 Dec 2026: "The script that records the tables' hashes gets a new rule: the counts that move are the ones the row-by-row
comparison explains by name, and nothing else"). The sixth build is beside it as universe_<index>_build6.parquet, and must be the file its own record names. The
two hold the same rows, with the same sector and SIC code in each. The comparison (market_caps_seventh_changes.json) must have passed on these two very files, and the rows that
lose their market cap, and those that gain one, must be the ones it names, each by index, name and day. If anything else moved, nothing is written.

It reads no price and no return, and makes no call.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.feature_tables_record
"""
from __future__ import annotations

import hashlib
import io
import json
from pathlib import Path

import pandas as pd

SETTINGS_CHECK = Path(__file__).resolve().parents[1] / "phase-1" / "results" / "run_settings_check.json"
SEARCHED_TO = "2024-05"                          # the last month a new feature may be measured on


COMPARISON = Path(__file__).resolve().parent / "results" / "market_caps_seventh_changes.json"
BEFORE = Path(__file__).resolve().parent / "results" / "feature_tables_run2.json"         # the sixth build's record


def moves(before: pd.DataFrame, after: pd.DataFrame) -> dict:
    """What the new build moved of what this record counts, row by row: {"rows_the_same", "sectors_the_same", "blanked", "new"}, the last two the rows by name and day."""
    one, two = (frame.set_index(["date", "ticker"]).sort_index() for frame in (before, after))
    if not one.index.equals(two.index):
        return {"rows_the_same": False, "sectors_the_same": False, "blanked": None, "new": None}
    same = all((one[name].fillna("") == two[name].fillna("")).all() for name in ("sector", "sic"))
    had, has = one["market_cap"].notna(), two["market_cap"].notna()

    def named(which) -> list[str]:
        return sorted(f"{key} {day}" for day, key in one.index[which])

    return {"rows_the_same": True, "sectors_the_same": bool(same), "blanked": named(had & ~has), "new": named(~had & has)}


def as_ruled(moved: dict[str, dict], comparison: dict) -> bool:
    """Whether the rows that lost or gained a market cap are the very ones the row-by-row comparison names, and it passed (ruling L1). moved: {index: moves()}."""
    if not comparison["passes"] or not all(one["rows_the_same"] and one["sectors_the_same"] for one in moved.values()):
        return False
    return all({(index, row) for index, one in moved.items() for row in one[what]} == {(index, f"{key} {day}") for index, key, day in comparison[what]} for what in ("blanked", "new"))


def record(path: Path, counted: dict) -> dict:
    """What the record says of one index's universe table, and whether its counts are the ones of 12 Dec 2026."""
    body = path.read_bytes()
    facts = pd.read_parquet(io.BytesIO(body))
    text = facts["sic"].map(lambda code: isinstance(code, str))
    searched = facts["month"] <= SEARCHED_TO
    now = {"universe_rows_with_a_sector": int(facts["sector"].map(lambda value: isinstance(value, str)).sum()),
           "universe_rows_with_a_market_cap": int(facts["market_cap"].notna().sum())}
    return {"file": path.name, "sha256": hashlib.sha256(body).hexdigest(), "rows": int(len(facts)), "rows_with_a_code": int(text.sum()),
            "in_the_months_a_feature_is_measured_on": {"rows": int(searched.sum()), "with_no_code": int((searched & ~text).sum())},
            "counts_now": now, "counts_of_12_dec_2026": {name: counted[name] for name in now},
            "the_counts_are_the_same": all(now[name] == counted[name] for name in now)}


def main() -> int:
    from research.lab import feature_tables, paths, results, run_settings
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    counted = json.loads(SETTINGS_CHECK.read_text(encoding="utf-8"))["the_tables_read_directly"]
    comparison, sixths = json.loads(COMPARISON.read_text(encoding="utf-8")), json.loads(BEFORE.read_text(encoding="utf-8"))["sic_codes"]
    now, sixth = ({index: paths.must_exist(paths.panels("phase1", f"universe_{index}{ending}.parquet")) for index in run_settings.INDEXES} for ending in ("", "_build6"))
    found = {index: {**record(now[index], counted[index]), "the_sixth_build": record(sixth[index], counted[index]),
                     "moved_from_the_sixth_build": moves(pd.read_parquet(sixth[index]), pd.read_parquet(now[index]))} for index in run_settings.INDEXES}
    wrong = [f"{index}: {what} is not the file its record names" for index, one in found.items()
             for what, held in (("the sixth build", (one["the_sixth_build"]["sha256"], sixths[index]["sha256"], comparison["hashes"]["before"][index])), ("the table in use", (one["sha256"], comparison["hashes"]["after"][index])))
             if len(set(held)) != 1]
    wrong += [] if as_ruled({index: one["moved_from_the_sixth_build"] for index, one in found.items()}, comparison) else ["the counts that move are not the ones the comparison names"]
    for index, one in found.items():
        moved = one["moved_from_the_sixth_build"]
        print(index, one["file"], one["sha256"][:12], one["rows"], "rows,", one["rows_with_a_code"], "with a code; moved from the sixth build: blanked", len(moved["blanked"] or []), "new", len(moved["new"] or []))
    if wrong:
        print("Nothing is written: bring it to the owner.", wrong)
        return 1
    results.write_new(feature_tables.RESULT, {"what_it_is": __doc__, "sic_codes": found})
    print("wrote", feature_tables.RESULT.name)
    return 0


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        raise SystemExit(main())
