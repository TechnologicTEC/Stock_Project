"""Write down the engine's sector classification as the lab found it (the owner, 4 Dec 2026).

Collects every Finnhub industry word in the saved profiles (today's names in the
production copy, and the past members' one pull) and records the bucket the
engine gives each, with the engine's keyword lists and default bucket, in
research/lab/engine_sector_snapshot.json. research/lab/engine_pin.py compares
the live engine with that file.

It will not overwrite an existing snapshot unless told to: the snapshot is meant
to stay as it is until WS00-H2016's result is recorded.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/engine_sector_snapshot.py [--replace]

No price, score or return is read.
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab import paths  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import json  # noqa: E402

from research.lab import engine_pin  # noqa: E402
from research.lab0 import manifest  # noqa: E402

SNAPSHOT_DATE = "2026-12-02"
ALWAYS = ("Biotechnology", "Pharmaceuticals")      # the quirk and its neighbour, whatever the files hold


def industries() -> tuple[set[str], dict]:
    found: set[str] = set(ALWAYS)
    rows = manifest.read_rows(paths.must_exist(paths.raw("prod_snapshot", SNAPSHOT_DATE)), "api_cache.profile")
    blank_today = 0
    for row in rows:
        word = ((json.loads(row["value_json"]) or {}).get("sector") or "").strip()
        blank_today += not word
        if word:
            found.add(word)
    past = sorted(p for p in paths.must_exist(paths.raw("finnhub", "past_members")).glob("*.json")
                  if p.name != "MANIFEST.json")
    blank_past = 0
    for path in past:
        word = (json.loads(path.read_text(encoding="utf-8")).get("sector") or "").strip()
        blank_past += not word
        if word:
            found.add(word)
    return found, {"profiles_today": len(rows), "blank_today": blank_today,
                   "profiles_past": len(past), "blank_past": blank_past}


def main(argv: list[str]) -> int:
    if engine_pin.SNAPSHOT.exists() and "--replace" not in argv:
        print(f"{engine_pin.SNAPSHOT} already exists. It stays as it is until WS00-H2016's result is "
              "recorded. Pass --replace only for a change written in research/CHANGELOG.md.")
        return 1
    words, coverage = industries()
    snapshot = {
        "what": "engine.screener's sector classification as the lab found it. Compared with the live "
                "engine by research/lab/engine_pin.py.",
        "made_on": "2026-12-04",
        "engine_tree": engine_pin._git("rev-parse", "HEAD:engine"),
        "sources": coverage,
        **engine_pin.live_classification(words),
    }
    engine_pin.SNAPSHOT.write_text(json.dumps(snapshot, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    guard.assert_scratch(paths.scratch_db())
    buckets: dict[str, int] = {}
    for bucket in snapshot["industries"].values():
        buckets[bucket] = buckets.get(bucket, 0) + 1
    print(f"{len(words)} industry words from {coverage}")
    for bucket, n in sorted(buckets.items(), key=lambda item: -item[1]):
        print(f"  {n:3d}  {bucket}")
    print(f"engine tree {snapshot['engine_tree']}; wrote {engine_pin.SNAPSHOT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
