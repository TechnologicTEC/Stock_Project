"""
THE SEC CALLS OF THE RETURNS SESSION (the owner, 26 Dec 2026). NOTHING IS DECIDED HERE: it saves, and says what it saved.

  events    10 filings: the 8-K, with item 2.01, of each candidate day of report 02c, Section 5: YUM, CTXS, PNR, ASH, SNX, XPO, ZD, VYX, KAR and TNL (WYN's is TNL's)
  permian   3 filings: the 10-Qs whose cover counts are in use in Permian's 8 months (rulings N and P)
  pge       2 filings: the 10-Q of 27 Oct 2022, the first of ruling J's months, and the 10-Q of 27 Jul 2023, whose cover is 506 million over and not 477.7
  indexes   SEC's list of every filing by form, one file a quarter, compressed: 2014 to today, 52 quarters. A Form 10-12B comes before the hand-out, most often by
            months, so the first two years are there for the events of early 2016. NO MORE THAN 60 CALLS

Each set is run after its own dry run, which counts with the function that fetches. 0.11 s apart, through the engine's own client. A file already saved is
never asked for again. No price is read, and no call is made to any other source.

    (from the working copy's top) RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env>
    python -m research.workstreams.phase_2.returns_filings events|permian|pge|indexes [--dry-run]
"""
from __future__ import annotations

import gzip
import json
import os
import sys
from pathlib import Path

from research.workstreams.phase_2.market_caps_filings import to_fetch

HERE = Path(__file__).resolve().parent
REPO_RAW = HERE.parents[1] / "data" / "raw"
MOST = {"events": 10, "permian": 3, "pge": 2, "indexes": 60}
FIRST_QUARTER, LAST_QUARTER = (2014, 1), (2026, 4)
FILINGS = {
    "events": [("0001041061", "0001041061-16-000097", "form8k11316.htm"), ("0000877890", "0001193125-17-031807", "d261814d8k.htm"),
               ("0000077360", "0000077360-18-000018", "pentairproformafinancials-.htm"), ("0001674862", "0001674862-17-000033", "form8k.htm"),
               ("0001177394", "0001564590-20-055926", "snx-8k_20201130.htm"), ("0001166003", "0001628280-21-015382", "xpo-20210730.htm"),
               ("0001084048", "0001193125-21-294838", "d218119d8k.htm"), ("0000070866", "0001193125-23-257806", "d569776d8k.htm"),
               ("0001395942", "0001140361-19-011966", "nc10002893x1_8k.htm"), ("0001361658", "0001104659-18-037246", "a18-14563_18k.htm")],
    "permian": [("0001658566", "0001658566-23-000079", "cdev-20230630.htm"), ("0001658566", "0001658566-24-000053", "pr-20240331.htm"),
                ("0001658566", "0001658566-24-000080", "pr-20240630.htm")],
    "pge": [("0001004980", "0001004980-22-000133", "pcg-20220930.htm"), ("0001004980", "0001004980-23-000135", "pcg-20230630.htm")]}
INDEX_SAYS = b"Form Type"


def quarters() -> list[tuple[int, int]]:
    first, last = FIRST_QUARTER[0] * 4 + FIRST_QUARTER[1] - 1, LAST_QUARTER[0] * 4 + LAST_QUARTER[1] - 1
    return [(one // 4, one % 4 + 1) for one in range(first, last + 1)]


def filing_jobs(name: str, folder: Path) -> list[dict]:
    return [{"url": f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accession.replace('-', '')}/{document}", "path": folder / f"CIK{cik}_{accession}_{document}"}
            for cik, accession, document in FILINGS[name]]


def index_jobs(folder: Path) -> list[dict]:
    return [{"url": f"https://www.sec.gov/Archives/edgar/full-index/{year}/QTR{quarter}/form.gz", "path": folder / f"form_{year}Q{quarter}.gz"} for year, quarter in quarters()]


def packed(body: bytes) -> bytes:
    """An index as it is saved, compressed, whether or not the client unpacked it on the way. Anything that is not an index is an error."""
    text = gzip.decompress(body) if body[:2] == b"\x1f\x8b" else body
    if INDEX_SAYS not in text[:5000]:
        raise ValueError(f"not a list of filings by form: it begins {text[:60]!r}")
    return body if body[:2] == b"\x1f\x8b" else gzip.compress(text, mtime=0)


def record(folder: Path) -> None:
    """The saved files into the folder's manifest, the one that git tracks (as Phase 1's pulls did)."""
    from datetime import datetime, timezone

    from research.lab0 import manifest

    files = sorted(path.name for path in folder.glob("*") if path.is_file() and path.name != manifest.MANIFEST)
    source = {"filings_read": "SEC EDGAR, single filings read for a fact (research/workstreams)", "form_indexes": "SEC EDGAR, full-index, every filing of a quarter by form"}[folder.name]
    made = manifest.record(folder, pulled_at=datetime.now(timezone.utc), source=source, entries=[{"file": file, "rows": 1, "query": "GET sec.gov, see the script"} for file in files])
    home = REPO_RAW / "edgar_phase1" / folder.name
    if home.resolve() != folder.resolve():
        home.mkdir(parents=True, exist_ok=True)
        os.replace(made, home / manifest.MANIFEST)


def main(argv: list[str]) -> None:
    from research.lab import engine_pin, paths, pull, results

    words = [word for word in argv if word != "--dry-run"]
    if len(words) != 1 or words[0] not in MOST:
        raise SystemExit(f"one of {', '.join(MOST)}")
    name = words[0]
    pull.start_up_sec()
    folder = paths.raw("edgar_phase1", "form_indexes" if name == "indexes" else "filings_read")
    jobs = index_jobs(folder) if name == "indexes" else filing_jobs(name, folder)
    wanted = to_fetch(jobs)
    print(json.dumps({"what": name, "calls": len(wanted), "allowed": MOST[name], "already_saved": len(jobs) - len(wanted)}))
    if "--dry-run" in argv:
        return
    if len(wanted) > MOST[name]:
        raise SystemExit("more calls than were approved. None was made.")
    from engine.data_sources import edgar_client

    folder.mkdir(parents=True, exist_ok=True)
    done = []
    for job in wanted:
        body = edgar_client._throttled_get(job["url"]).content
        if not body.strip():
            raise ValueError(f"{job['url']}: an empty answer")
        if name == "indexes":
            body = packed(body)
        partial = job["path"].with_name(job["path"].name + ".part")
        partial.write_bytes(body)
        os.replace(partial, job["path"])
        done.append({"file": job["path"].name, "bytes": len(body)})
    if done:
        record(folder)
    out = {"what_it_is": __doc__, "run": engine_pin.stamp(), "asked_for": name, "calls": len(done), "allowed": MOST[name], "saved": done}
    print(results.write_new(HERE / "results" / f"returns_filings_{name}.json", out).name, len(done), "calls", sum(one["bytes"] for one in done), "bytes")


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network_on_a_dry_run(sys.argv):
        main(sys.argv[1:])
