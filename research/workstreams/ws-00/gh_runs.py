"""The five scheduled jobs' run history (feature audit, Step 5).

Two parts.

`summarise` reads the five stored run lists and rebuilds
results/gh_runs_summary.json. It needs no network: this is the part that makes
the audit's job figures reproducible from the repo. It stops if what it
rebuilds differs from the stored summary, unless told to --write.

`pull` shows how the lists were fetched on 3 Dec 2026. It is not run here: the
lists it would fetch today hold later runs too, so it would not reproduce the
stored files. It is kept so the method is written down.

    python research/workstreams/ws-00/gh_runs.py summarise
    python research/workstreams/ws-00/gh_runs.py summarise --write
    python research/workstreams/ws-00/gh_runs.py pull          # prints the commands only
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab0 import guard  # noqa: E402

guard.use_scratch()

import json  # noqa: E402
from collections import Counter  # noqa: E402
from datetime import datetime, timedelta  # noqa: E402
from pathlib import Path  # noqa: E402
from statistics import median  # noqa: E402

R = Path(__file__).resolve().parent / "results"
JOBS = {"creator-signals": "creator-signals.yml", "screen-leaderboard": "screen-leaderboard.yml",
        "trade-bot": "trade-bot.yml", "validate-universe": "validate-universe.yml", "warm-cache": "warm-cache.yml"}
FIELDS = "conclusion,createdAt,databaseId,displayTitle,event,status,updatedAt"
# When the lists were fetched: 3 Dec 2026, 8:32am NZ. "The last 30 days" counts back from here.
PULLED = datetime(2026, 12, 2, 19, 32)


def _when(text: str) -> datetime:
    return datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ")


def _minutes(run: dict) -> float:
    return (_when(run["updatedAt"]) - _when(run["createdAt"])).total_seconds() / 60


def summary_of(runs: list[dict]) -> dict:
    created = sorted(_when(r["createdAt"]) for r in runs)
    recent = [r for r in runs if _when(r["createdAt"]) >= PULLED - timedelta(days=30)]
    succeeded = [r for r in runs if r["conclusion"] == "success"]
    return {
        "runs": len(runs),
        "first": created[0].strftime("%Y-%m-%d"),
        "last": created[-1].strftime("%Y-%m-%dT%H:%M"),
        "by_conclusion": dict(Counter(r["conclusion"] for r in runs)),
        "by_event": dict(Counter(r["event"] for r in runs)),
        "timer_titled": sum(1 for r in runs if "(timer" in (r.get("displayTitle") or "")),
        "last30": dict(Counter(r["conclusion"] for r in recent)),
        "median_min_success": round(median(_minutes(r) for r in succeeded), 1) if succeeded else None,
        "total_min_last30": round(sum(_minutes(r) for r in recent)),
    }


def main(argv: list[str]) -> int:
    if argv[:1] == ["pull"]:
        for name, workflow in JOBS.items():
            print(f"gh run list -R <owner>/<repo> --workflow {workflow} --limit 1000 --json {FIELDS} "
                  f"> research/workstreams/ws-00/results/gh_runs_{name}.json")
        print("Not run: today's lists hold later runs, so they would not reproduce the stored files.")
        return 0
    rebuilt = {name: summary_of(json.loads((R / f"gh_runs_{name}.json").read_text(encoding="utf-8")))
               for name in JOBS}
    stored = json.loads((R / "gh_runs_summary.json").read_text(encoding="utf-8"))
    different = [(name, key, stored.get(name, {}).get(key), value)
                 for name, cells in rebuilt.items() for key, value in cells.items()
                 if stored.get(name, {}).get(key) != value]
    for name, key, was, now in different:
        print(f"DIFFERENT {name}.{key}: stored {was}, rebuilt {now}")
    print(f"{sum(len(c) for c in rebuilt.values())} figures rebuilt from {len(JOBS)} stored run lists; "
          f"{len(different)} differ from the stored summary")
    if "--write" in argv:
        (R / "gh_runs_summary.json").write_text(json.dumps(rebuilt, indent=1) + chr(10), encoding="utf-8",
                                                newline=chr(10))
    guard.assert_scratch()
    return 1 if different and "--write" not in argv else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
