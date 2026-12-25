"""
THE SEC CALLS THE RULINGS ON THE MARKET CAPS NAME (the owner, 25 Dec 2026, rulings 1 to 3). NOTHING IS DECIDED HERE: it saves, and says what it saved.

  under_armour   2 filings: the 8-K of 28 Nov 2016 and the 10-K of 23 Feb 2017
  carnival       3 filings: the 10-Q of 27 Mar 2026, the 8-K of 7 May 2026 and the 10-Q of 26 Jun 2026
  lists          the older pages of SEC's filing lists that are not on disk, for the company number the table on disk has in each member month: every
                 page that reaches into the days from 730 before the count's day up to the as-of day (rule b with 24 months reads no others).
                 "wide" takes each month's count at the oldest a count can be, 280 days, and takes the months with no market cap too: a table made
                 again can rest on another count, and no page is then missing for it. NO MORE THAN 900 CALLS, or it stops

The dry run and the run work out the same list of jobs with the same function (`jobs_of`), and the run fetches that list and no other. 0.11 s apart,
through the engine's own client. A file already saved is never asked for again. No price, score or return is read.

    (from the working copy's top) RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env>
    python -m research.workstreams.phase_2.market_caps_filings under_armour|carnival|lists|lists_wide [--dry-run]
"""
from __future__ import annotations

import json
import os
import sys
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO_RAW = HERE.parents[1] / "data" / "raw"
INDEXES = ("sp500", "sp400")
S4_WITHIN, OLDEST_COUNT = 730, 280
MOST = {"under_armour": 2, "carnival": 3, "lists": 900, "lists_wide": 900}
FILINGS = {"under_armour": [("0001336917", "0001336917-16-000116", "november282016form8-k.htm"), ("0001336917", "0001336917-17-000017", "ua-20161231x10k.htm")],
           "carnival": [("0000815097", "0000815097-26-000037", "ccl-20260228.htm"), ("0000815097", "0001104659-26-057200", "tm2613680d1_8k.htm"),
                        ("0000815097", "0000815097-26-000096", "ccl-20260531.htm")]}


def span_of(as_of: date, counted_on: date | None) -> tuple[date, date]:
    """The days whose filings rule (b) with 24 months may read for a month: after the first, up to the second. With no count given, the oldest one there can be."""
    counted_on = counted_on or as_of - timedelta(days=OLDEST_COUNT)
    return counted_on - timedelta(days=S4_WITHIN), as_of


def pages_wanted(named: list[dict], on_disk: set[str], spans: list[tuple[date, date]]) -> list[str]:
    """The names of the pages of one company's list that reach into any of the spans and are not on disk."""
    return [page["name"] for page in named if page["name"] not in on_disk
            and any(date.fromisoformat(page["filingFrom"]) <= upto and date.fromisoformat(page["filingTo"]) > after for after, upto in spans)]


def to_fetch(jobs: list[dict]) -> list[dict]:
    """The jobs whose file is not saved yet. The dry run counts this, and the run fetches it."""
    return [job for job in jobs if not job["path"].is_file()]


def fetch(jobs: list[dict], get, *, most: int | None = None) -> list[dict]:
    """Every file not saved yet, asked for once with get(url) -> bytes and saved whole or not at all."""
    wanted = to_fetch(jobs)
    if most is not None and len(wanted) > most:
        raise SystemExit(f"{len(wanted)} calls, where no more than {most} were allowed. None was made.")
    done = []
    for job in wanted:
        body = get(job["url"])
        if job["json"]:
            json.loads(body)
        elif not body.strip():
            raise ValueError(f"{job['url']}: an empty answer")
        partial = job["path"].with_name(job["path"].name + ".part")
        partial.write_bytes(body)
        os.replace(partial, job["path"])
        done.append({"file": job["path"].name, "bytes": len(body)})
    return done


def filing_jobs(name: str) -> list[dict]:
    from research.lab import paths

    folder = paths.raw("edgar_phase1", "filings_read")
    return [{"url": f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accession.replace('-', '')}/{document}", "path": folder / f"CIK{cik}_{accession}_{document}", "json": False}
            for cik, accession, document in FILINGS[name]]


def list_jobs(*, wide: bool) -> tuple[list[dict], dict]:
    """(the jobs for the pages not on disk, what was looked at)."""
    import pandas as pd

    from research.lab import paths
    from research.lab0 import edgar_raw

    spans: dict[str, list] = {}
    for index in INDEXES:
        frame = pd.read_parquet(paths.must_exist(paths.panels("phase1", f"universe_{index}.parquet")), columns=["date", "cik", "market_cap", "share_count_on"])
        for as_of, cik, cap, counted_on in frame.itertuples(index=False):
            if cik and cik == cik and (wide or cap == cap):
                spans.setdefault(cik, []).append(span_of(as_of, None if wide else counted_on))
    folder = paths.raw("edgar_phase1", "submissions_older")
    on_disk = {path.name for path in folder.glob("*.json")}
    jobs, no_list = [], []
    for cik, wanted in sorted(spans.items()):
        named = {}
        for home in ("edgar", "edgar_phase1"):
            path = paths.raw(home, "submissions") / f"CIK{cik}.submissions.json.gz"
            if path.is_file():
                named[home] = edgar_raw.read_json(path)["filings"].get("files") or []
        if not named:
            no_list.append(cik)
        pages = {page["name"]: page for one in named.values() for page in one}
        jobs += [{"url": f"https://data.sec.gov/submissions/{name}", "path": folder / name, "json": True} for name in pages_wanted(list(pages.values()), on_disk, wanted)]
    return jobs, {"companies": len(spans), "companies_with_no_filing_list_on_disk": no_list, "companies_with_a_page_to_fetch": len({job["path"].name[:13] for job in jobs})}


def jobs_of(name: str) -> tuple[list[dict], dict]:
    return list_jobs(wide=name == "lists_wide") if name.startswith("lists") else (filing_jobs(name), {})


def record(folder: Path, name: str) -> None:
    """The saved files into the folder's manifest, the one that git tracks (as Phase 1's pulls did)."""
    from datetime import datetime, timezone

    from research.lab0 import manifest

    files = sorted(path.name for path in folder.glob("*") if path.is_file() and path.name != manifest.MANIFEST)
    source = {"filings_read": "SEC EDGAR, single filings read for a fact (research/workstreams)", "submissions_older": "SEC EDGAR, submissions_older (research/workstreams)"}[name]
    made = manifest.record(folder, pulled_at=datetime.now(timezone.utc), source=source, entries=[{"file": file, "rows": 1, "query": "GET sec.gov, see the script"} for file in files])
    home = REPO_RAW / "edgar_phase1" / name
    if home.resolve() != folder.resolve():
        home.mkdir(parents=True, exist_ok=True)
        os.replace(made, home / manifest.MANIFEST)


def main(argv: list[str]) -> None:
    from research.lab import engine_pin, pull, results

    words = [word for word in argv if word != "--dry-run"]
    if len(words) != 1 or words[0] not in MOST:
        raise SystemExit(f"one of {', '.join(MOST)}")
    name = words[0]
    pull.start_up_sec()
    jobs, looked_at = jobs_of(name)
    wanted = to_fetch(jobs)
    print(json.dumps({"what": name, "calls": len(wanted), "allowed": MOST[name], "already_saved": len(jobs) - len(wanted), **looked_at}))
    if "--dry-run" in argv:
        return
    from engine.data_sources import edgar_client

    done = fetch(jobs, lambda url: edgar_client._throttled_get(url).content, most=MOST[name])
    if done:
        record(jobs[0]["path"].parent, jobs[0]["path"].parent.name)
    out = {"what_it_is": __doc__, "run": engine_pin.stamp(), "asked_for": name, "calls": len(done), "allowed": MOST[name], **looked_at, "saved": done}
    print(results.write_new(HERE / "results" / f"market_caps_filings_{name}.json", out).name, len(done), "calls")


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network_on_a_dry_run(sys.argv):
        main(sys.argv[1:])
