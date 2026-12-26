"""
THE REVIEW OF THE RETURNS FIXES, STEP 5: THE SAMPLE OF THE UNREAD REPORTS (ruling W: "The review of this work reads a sample"). The draw is as method.md fixed it
before any report was read: the 20 reports with the largest fall against the market that day, and 20 of the others by `random.Random(20261226)`.

  draw              the list (returns_ways.json, deals.each), each report's fall, and the two groups, to results/sample_draw.json. No call
  fetch [--dry-run] the whole filing of each drawn report, as sent, one call each, into the data folder's raw/edgar_phase1/filings_read/returns_review/ : a folder
                    of the review's own, so that the lab's count of its own whole filings stays what it was. AT MOST 45 TRIES IN ALL, second tries counted: each
                    try is written down in results/sample_calls/ BEFORE it is made, and the one that would be the 46th is refused. A filing already saved is not
                    asked for again. The dry run counts with the same function and makes no call. 0.11 s apart, through the engine's own client; only
                    EDGAR_USER_AGENT is read

A FALL: one less (the key's day in returns_part_b_after.parquet, the fully adjusted one, over the middle value of that figure across every key with a bar that day).
A level on two days that follow each other; no hold and no signal is touched.

    (from the working copy's top) RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<the main folder's .env> python -m research.reviews.returns.sample draw|fetch [--dry-run]
"""
from __future__ import annotations

import json
import os
import random
import sys
from datetime import date
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
WAYS = HERE.parents[1] / "workstreams" / "phase_2" / "results" / "returns_ways.json"
DRAW, CALLS = HERE / "results" / "sample_draw.json", HERE / "results" / "sample_calls"
SEED, LARGEST, AT_RANDOM, MOST = 20261226, 20, 20, 45


def falls(rows: list[dict], values: dict, middle: dict) -> dict[str, float]:
    """{accession: the largest fall of its rows}. values {(key, day): the lab's day}, middle {day: the middle of it over every key}. A row with no figure is an error."""
    out: dict[str, float] = {}
    for row in rows:
        day = date.fromisoformat(str(row["day"]))
        fall = 1.0 - values[row["key"], day] / middle[day]
        out[row["accession"]] = max(out.get(row["accession"], fall), fall)
    return out


def draw(falls: dict[str, float], *, seed: int, largest: int, at_random: int) -> tuple[list[str], list[str]]:
    """(the reports with the largest falls, a tie to the smaller accession number; so many of the others, sorted by accession number, drawn by the seed)."""
    ranked = sorted(falls, key=lambda accession: (-falls[accession], accession))
    first = ranked[:largest]
    return first, random.Random(seed).sample(sorted(set(falls) - set(first)), at_random)


def room_left(population: int, clean_draws: int, level: float = 0.05) -> int:
    """The most faults a population could hold and still show none in so many draws without replacement at least `level` of the time."""
    whole, most = comb(population, clean_draws), 0
    while most < population - clean_draws and comb(population - most - 1, clean_draws) / whole >= level:
        most += 1
    return most


def tries(folder: Path) -> int:
    return len(list(Path(folder).glob("try_*.json"))) if Path(folder).is_dir() else 0


def allowed(folder: Path, *, asking: int, most: int) -> None:
    if tries(folder) + asking > most:
        raise SystemExit(f"{tries(folder)} tries are written down and {asking} more are asked for: over the {most} allowed. None was made.")


def make_draw() -> None:
    import pandas as pd

    from research.lab import paths, results

    rows = json.loads(WAYS.read_text(encoding="utf-8"))["deals"]["each"]
    after = pd.read_parquet(paths.scratch_db().parent / "returns_part_b_after.parquet", columns=["key", "day", "returns"])
    wanted = {date.fromisoformat(str(row["day"])) for row in rows}
    near = after[after["day"].isin(wanted)]
    middle = near.groupby("day")["returns"].median().to_dict()
    keys = {row["key"] for row in rows}
    values = {(row.key, row.day): row.returns for row in near[near["key"].isin(keys)].itertuples(index=False)}
    fall = falls(rows, values, middle)
    first, second = draw(fall, seed=SEED, largest=LARGEST, at_random=AT_RANDOM)
    by = {}
    for row in rows:
        by.setdefault(row["accession"], []).append(row)
    each = [{"group": group, "accession": accession, "cik": by[accession][0]["cik"], "fall": round(fall[accession], 5), "items": by[accession][0]["items"],
             "rows": [{"key": row["key"], "day": str(row["day"])} for row in by[accession]]} for group, some in (("the largest falls", first), ("at random", second)) for accession in some]
    out = {"what_it_is": __doc__, "seed": SEED, "rows": len(rows), "reports": len(fall), "key_days": len({(row["key"], str(row["day"])) for row in rows}), "drawn": len(each),
           "the_smallest_fall_in_the_first_group": min(fall[a] for a in first), "falls_in_the_second_group": sorted(round(fall[a], 4) for a in second),
           "by_year": {group: sorted(row["rows"][0]["day"][:4] for row in each if row["group"] == group) for group in ("the largest falls", "at random")}, "each": each}
    for word in ("rows", "reports", "key_days", "drawn", "the_smallest_fall_in_the_first_group", "falls_in_the_second_group", "by_year"):
        print(word, "|", out[word])
    print(results.write_new(DRAW, out).name)


def jobs(folder: Path) -> list[dict]:
    return [{"accession": one["accession"], "cik": one["cik"], "url": f"https://www.sec.gov/Archives/edgar/data/{int(one['cik'])}/{one['accession'].replace('-', '')}/{one['accession']}.txt",
             "path": folder / f"CIK{one['cik']}_{one['accession']}_whole.txt"} for one in json.loads(DRAW.read_text(encoding="utf-8"))["each"]]


def is_whole(body: bytes) -> bool:
    """Whether an answer is a filing as sent: its header, and at least one document."""
    return b"<SEC-DOCUMENT>" in body[:2000] and b"<DOCUMENT>" in body


def fetch(argv: list[str]) -> None:
    from research.lab import paths, pull, results

    pull.start_up_sec()
    folder = paths.raw("edgar_phase1", "filings_read") / "returns_review"
    ask = [job for job in jobs(folder) if not job["path"].is_file()]
    print(json.dumps({"calls": len(ask), "tries_written_down": tries(CALLS), "allowed_in_all": MOST, "drawn": len(jobs(folder)), "on_disk_already": len(jobs(folder)) - len(ask)}))
    allowed(CALLS, asking=len(ask), most=MOST)
    if "--dry-run" in argv:
        return
    from engine.data_sources import edgar_client

    folder.mkdir(parents=True, exist_ok=True)
    saved, failed = 0, []
    for job in ask:
        allowed(CALLS, asking=1, most=MOST)
        results.write_new(CALLS / f"try_{tries(CALLS) + 1:02d}_{job['accession']}.json", {"accession": job["accession"], "cik": job["cik"]})          # written down before the call
        try:
            body = edgar_client._throttled_get(job["url"]).content
        except Exception as exc:                 # a try that fails is a try used: it is said, and the next one goes on
            failed.append([job["accession"], f"{type(exc).__name__}"])
            continue
        if not is_whole(body):
            failed.append([job["accession"], f"not a filing as sent: it begins {body[:60]!r}"])
            continue
        partial = job["path"].with_name(job["path"].name + ".part")
        partial.write_bytes(body)
        os.replace(partial, job["path"])
        saved += 1
    print(json.dumps({"saved": saved, "failed": failed, "tries_written_down": tries(CALLS), "megabytes": round(sum(job["path"].stat().st_size for job in jobs(folder) if job["path"].is_file()) / 1e6, 1)}))


def read(width: int) -> None:
    """What each drawn report says under item 2.01, shown to the reviewer: the words that follow the item's heading, where it is the body and not the list of items."""
    import re

    from research.lab import paths
    from research.reviews.returns.filing_words import text_of

    folder = paths.raw("edgar_phase1", "filings_read") / "returns_review"
    for one in json.loads(DRAW.read_text(encoding="utf-8"))["each"]:
        text = text_of(one["accession"], folder)
        found = [m.group(1).strip() for m in re.finditer(r"Item\s+2\.01\.?\s*(?:Completion of (?:the )?Acquisition or Disposition of Assets\.?)?(.{0,%d})" % width, text, flags=re.IGNORECASE)]
        body = max(found, key=lambda words: (not re.match(r"(Item|Completion|Regulation|Financial|Other|Entry|Results|\W)", words), len(words)), default="NO ITEM 2.01 FOUND")
        where = ", ".join(f"{row['key']} {row['day']}" for row in one["rows"])
        print(f"[{one['group'][:6]}] {where} fall {one['fall'] * 100:.1f}% {one['accession']} | {body}")


def main(argv: list[str]) -> None:
    if argv[0] == "read":
        from research.lab import paths
        from research.lab0 import guard

        guard.use_scratch(paths.scratch_db())
        read(int(argv[1]) if len(argv) > 1 else 380)
        return
    if argv[0] == "draw":
        from research.lab import paths
        from research.lab0 import guard

        guard.use_scratch(paths.scratch_db())
        make_draw()
    elif argv[0] == "fetch":
        fetch(argv[1:])
    else:
        raise SystemExit("draw, or fetch [--dry-run]")


if __name__ == "__main__":
    from research.lab import pull

    if sys.argv[1:2] == ["fetch"]:
        with pull.no_network_on_a_dry_run(sys.argv):
            main(sys.argv[1:])
    else:
        with pull.no_network():
            main(sys.argv[1:])
