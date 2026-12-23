"""Is the projection's lean off for every viewer? (the owner's review, 3 Dec 2026)

The lean is decided by engine.projections.outlook_evidence. It reads one stored
result, the S&P 500 validation, and nothing about who is looking. So it is off
for everyone exactly when that stored result is not significant, as the engine
itself re-checks it on every read.

This reads the by-hand copy of the stored results taken on 3 Dec 2026 (never
production), puts them in a scratch database, and asks the engine.

    python research/workstreams/ws-00/lean_check.py <folder holding the 3 Dec copy>
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab0 import guard  # noqa: E402

guard.use_scratch()

import json  # noqa: E402
from pathlib import Path  # noqa: E402

OUT = Path(__file__).resolve().parent / "results" / "lean_check.json"


def main(copy_folder: str) -> int:
    from db import session as db_session
    from engine import cache, projections, screener_validation, universe

    db_session.init_db()
    stored = {}
    with (Path(copy_folder) / "api_cache.universe_validation.jsonl").open(encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            value = row["value_json"]
            stored[row["cache_key"]] = json.loads(value) if isinstance(value, str) else value
    if not stored:
        raise SystemExit("the copy holds no stored validation result")
    for key, value in stored.items():
        cache.set_value(key, value)

    result = {"source": "by-hand copy of production's stored results, 3 Dec 2026", "indexes": {}}
    for name in ("sp500", "sp400"):
        overall = (screener_validation.load_universe_result(name) or {}).get("overall") or {}
        result["indexes"][name] = {k: overall.get(k) for k in ("mean_ic", "t_stat", "n_dates", "n_dates_eff",
                                                               "significant")}
    members = sorted(universe.tickers("sp500"))
    leaning = [t for t in members if projections.outlook_evidence(t)[0] > 0]
    reasons = sorted({projections.outlook_evidence(t)[2] for t in members})
    outsider = projections.outlook_evidence("NOT_IN_ANY_INDEX")
    result.update({
        "sp500_names_checked": len(members),
        "sp500_names_with_a_lean": len(leaning),
        "reasons_given": reasons,
        "a_name_outside_the_sp500": {"confidence": outsider[0], "reason": outsider[2]},
        "depends_on_the_viewer": False,
        "why_not": "outlook_evidence takes a ticker only; it reads the shared stored result and the index list",
    })
    OUT.write_text(json.dumps(result, indent=2) + chr(10), encoding="utf-8", newline=chr(10))
    guard.assert_scratch()
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
