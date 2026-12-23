"""The record that holds the lab's SIC codes to a file (the owner, 23 Dec 2026, his ruling 7 on WS-06's places: "The lab gives
features two ready-made tables, each held to its hash: SIC codes, and SPY's closes"). Run once, by the lead.

WHY IT IS NEEDED. SPY's closes are already held to the hashes of phase-1/results/spy_series.json. The SIC codes are a column
of the lab's two universe tables, and no committed file named those by a hash.

THE CHECK. The files are taken as the ones the lab's settings were checked on (12 Dec 2026,
phase-1/results/run_settings_check.json) if they hold as many rows with a sector and with a market cap as that result
counted, in both indexes. If a count differs nothing is written. (The lead had looked at the sector counts and the two hashes by
hand before writing this, and the counts agreed: it is a record with a guard, not a blind test.) It also counts what a feature
will be handed: the member months with a code and without one.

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
    found = {index: record(paths.must_exist(paths.panels("phase1", f"universe_{index}.parquet")), counted[index]) for index in run_settings.INDEXES}
    for index, one in found.items():
        print(index, one["file"], one["sha256"][:12], one["rows"], "rows,", one["rows_with_a_code"], "with a code; the counts of 12 Dec:",
              "the same" if one["the_counts_are_the_same"] else "NOT THE SAME")
    if not all(one["the_counts_are_the_same"] for one in found.values()):
        print("Nothing is written: bring it to the owner.")
        return 1
    results.write_new(feature_tables.RESULT, {"what_it_is": __doc__, "sic_codes": found})
    print("wrote", feature_tables.RESULT.name)
    return 0


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        raise SystemExit(main())
