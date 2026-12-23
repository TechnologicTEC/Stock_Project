"""
Did a live job hit a Finnhub rate limit while research pulled sector profiles
on 2 Dec 2026? (the owner, 3 Dec 2026.)

Research and the live jobs share one Finnhub key (60 calls a minute). On 2 Dec
research made one paced pull of 254 profile calls (pull_past_members.py).

This script reads:
- when the pull ran: the write time of each saved profile file;
- which scheduled jobs ran around it: `gh run list` (read-only);
- each of those jobs' logs: `gh run view --log` (read-only), searched for a
  rate-limit line and for any Finnhub line that mentions an error.

It cannot see the website's own logs (the Hugging Face Space), and a job that
swallowed an error would print nothing. Both are said in the result.

Writes results/finnhub_pull_check.json. GitHub keeps job logs for a limited
time, so this can only be re-run while they exist.

Run from the repo root:
    python research/workstreams/ws-00/finnhub_pull_check.py
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, ".")

from research.lab0 import guard  # noqa: E402

guard.use_scratch()

HERE = Path(__file__).resolve().parent
PROFILES = HERE.parents[1] / "data" / "raw" / "finnhub" / "past_members"
REPO = "TechnologicTEC/Stock_Project"
HOURS_EITHER_SIDE = 13                    # every job from the evening before to the evening after
RATE_LIMIT = re.compile(r"rate.?limit|api limit|too many requests|FinnhubAPIException|"
                        r"(status|http|code|error)[^a-z0-9]{0,12}429|429[^a-z0-9]{0,6}(client error|too many)", re.IGNORECASE)
ERROR_WORD = re.compile(r"error|fail|exception|refus|limit", re.IGNORECASE)
STAMP = re.compile(r"\d{4}-\d{2}-\d{2}T[\d:.]+Z ")


def gh(*args: str) -> str:
    done = subprocess.run(["gh", *args, "-R", REPO], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if done.returncode:
        raise SystemExit(f"gh {' '.join(args)} failed: {done.stderr[:300]}")
    return done.stdout


def main() -> int:
    times = sorted(datetime.fromtimestamp(p.stat().st_mtime, timezone.utc)
                   for p in PROFILES.glob("*.json") if p.name != "MANIFEST.json")
    start, end = times[0], times[-1]
    minutes = (end - start).total_seconds() / 60
    pull_report = json.loads((HERE / "results" / "past_members_pull.json").read_text(encoding="utf-8"))
    lo, hi = start - timedelta(hours=HOURS_EITHER_SIDE), end + timedelta(hours=HOURS_EITHER_SIDE)

    listed = json.loads(gh("run", "list", "--created", f"{lo.date()}..{hi.date()}", "--limit", "200", "--json",
                           "databaseId,workflowName,displayTitle,createdAt,updatedAt,conclusion,event"))
    stamp = lambda text: datetime.fromisoformat(text.replace("Z", "+00:00"))  # noqa: E731
    runs = sorted((r for r in listed if lo <= stamp(r["createdAt"]) <= hi), key=lambda r: r["createdAt"])
    rows = []
    for r in runs:
        began, finished = stamp(r["createdAt"]), stamp(r["updatedAt"])
        lines = [STAMP.sub("", line) for line in gh("run", "view", str(r["databaseId"]), "--log").splitlines()]
        limited = [line for line in lines if RATE_LIMIT.search(line)]
        finnhub_errors = [line for line in lines if "finnhub" in line.lower() and ERROR_WORD.search(line)
                          and "FINNHUB_API_KEY" not in line]
        rows.append({"run": r["databaseId"], "job": r["workflowName"], "title": r["displayTitle"], "event": r["event"],
                     "began_utc": r["createdAt"], "finished_utc": r["updatedAt"], "conclusion": r["conclusion"],
                     "overlaps_the_pull": began <= end and finished >= start, "log_lines": len(lines),
                     "rate_limit_lines": [line[:200] for line in limited],
                     "about_finnhub": [line[:200] for line in limited if "finnhub" in line.lower()],
                     "finnhub_error_lines": [line[:200] for line in finnhub_errors]})
        print(f"{r['createdAt']} -> {r['updatedAt']} {r['workflowName'][:38]:38} overlaps: {rows[-1]['overlaps_the_pull']} | "
              f"rate-limit lines {len(limited)} (about Finnhub {len(rows[-1]['about_finnhub'])}) | Finnhub error lines "
              f"{len(finnhub_errors)}", flush=True)
    before = [r for r in rows if stamp(r["finished_utc"]) < start]
    after = [r for r in rows if stamp(r["began_utc"]) > end]
    out = {
        "pull": {"first_profile_written_utc": start.isoformat(timespec="seconds"),
                 "last_profile_written_utc": end.isoformat(timespec="seconds"), "profiles": len(times),
                 "minutes": round(minutes, 1), "calls_a_minute": round(len(times) / minutes, 1),
                 "calls_recorded_by_the_pull": pull_report["finnhub_calls"],
                 "errors_recorded_by_the_pull": len(pull_report["profile_error"])},
        "jobs_looked_at": len(rows), "from_utc": lo.isoformat(timespec="seconds"), "to_utc": hi.isoformat(timespec="seconds"),
        "jobs_running_during_the_pull": [r["run"] for r in rows if r["overlaps_the_pull"]],
        "last_job_before": {"finished_utc": before[-1]["finished_utc"], "job": before[-1]["job"]} if before else None,
        "first_job_after": {"began_utc": after[0]["began_utc"], "job": after[0]["job"], "event": after[0]["event"],
                            "finished_utc": after[0]["finished_utc"]} if after else None,
        "jobs_with_a_finnhub_rate_limit_line": [r["run"] for r in rows if r["about_finnhub"]],
        "jobs_with_a_finnhub_error_line": [r["run"] for r in rows if r["finnhub_error_lines"]],
        "rate_limit_lines_not_about_finnhub": sorted({line for r in rows for line in r["rate_limit_lines"]
                                                      if "finnhub" not in line.lower()}),
        "not_seen": ["the website's own logs (the Hugging Face Space)",
                     "the time of the six test calls made before the pull; the files do not record it",
                     "an error a job swallowed without printing it"],
        "rows": rows}
    (HERE / "results" / "finnhub_pull_check.json").write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
    guard.assert_scratch()
    print({k: v for k, v in out.items() if k != "rows"})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
