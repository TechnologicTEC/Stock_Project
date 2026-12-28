"""
THE SEC CALLS OF PART B OF THE RETURNS (rulings R, S, T, Z and AA; the owner, 26 Dec 2026). NOTHING IS DECIDED HERE: it saves, and says what it saved.

  first     27 filings, one for each event: the 25 of report 02d, HR's (ruling S), and Aimco's report for the quarter in which it paid the dividend of February 2019,
            for the final amount (ruling AA). Each is the whole filing as sent, its exhibits too, in one call: the terms are as often in the press release as in the report
  second    a second try, for an event whose first filing does not give its terms and its day. The rows are added only once the first are read

NO MORE THAN 30 CALLS IN ALL (ruling Z), counted over both by the files saved. Over it, nothing is asked. Each is run after its own dry run, which counts with the
function that fetches. 0.11 s apart, through the engine's own client. A filing already saved whole is never asked for again. No price is read.

    (from the working copy's top) RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env>
    python -m research.workstreams.phase_2.returns_b_filings first|second [--dry-run]
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
MOST = 30
WHOLE = "whole.txt"
FILINGS = {
    "first": [("WYN 2018-06-01", "0001361658", "0001104659-18-037818"), ("HOT 2016-05-13", "0000316206", "0001104659-16-121436"), ("JCI 2016-10-31", "0000833444", "0001104659-16-153134"),
              ("BIIB 2017-02-02", "0000875045", "0000875045-17-000007"), ("KLXI 2018-09-17", "0001617898", "0001104659-18-057602"), ("SPWR 2020-08-27", "0000867773", "0001193125-20-231907"),
              ("PFE 2020-11-17", "0000078003", "0001193125-20-298356"), ("MRK 2021-06-03", "0000310158", "0001193125-21-180657"), ("IP 2021-10-01", "0000051434", "0001193125-21-288895"),
              ("IBM 2021-11-04", "0000051143", "0001558370-21-014643"), ("O 2021-11-15", "0000726728", "0001104659-21-139193"), ("ZBH 2022-03-01", "0001136869", "0001193125-22-061356"),
              ("BDX 2022-04-01", "0000010795", "0001193125-22-097657"), ("FNF 2022-12-01", "0001331875", "0001331875-22-000100"), ("FBIN 2022-12-15", "0001519751", "0001193125-22-306146"),
              ("JEF 2023-01-17", "0000096223", "0001193125-23-008896"), ("GME 2025-10-03", "0001326380", "0001326380-25-000091"), ("CHTR 2016-05-18", "0001091667", "0001193125-16-596195"),
              ("MDC 2016-12-02", "0000773141", "0001437749-17-001467"), ("LEN 2017-11-09", "0000920760", "0001193125-17-325037"), ("PK 2017-01-17", "0001617406", "0001193125-17-001898"),
              ("CHRD 2022-07-01", "0001486159", "0001193125-22-189506"), ("TT 2020-03-02", "0001466258", "0001140361-20-003238"), ("OXY 2020-08-03", "0000797468", "0001140361-20-017320"),
              ("AIV 2019-02-21", "0000922864", "0000922864-19-000005"), ("HR 2022-07-21", "0001360604", "0001193125-22-202185"), ("AIV 2019-02-21, the final amount", "0000922864", "0000922864-19-000024")],
    # HOT: its report gives ILG shares for each Vistana share, and not how many Vistana shares each Starwood share got: Vistana's own information statement (Form 10-12G/A).
    # O: its report of the day is of other notes: the annual report. OXY: its report gives the warrants in all and no rate: the report that announced them.
    # No try is left for PK, whose report of 4 Jan 2017 has no dividend in it; it crosses no hold
    "second": [("HOT 2016-05-13", "0001644949", "0001047469-16-011252"), ("O 2021-11-15", "0000726728", "0000726728-22-000046"), ("OXY 2020-08-03", "0000797468", "0001140361-20-014675")]}


def jobs(name: str, folder: Path) -> list[dict]:
    return [{"event": event, "url": f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accession.replace('-', '')}/{accession}.txt", "path": folder / f"CIK{cik}_{accession}_{WHOLE}"}
            for event, cik, accession in FILINGS[name]]


def wanted(name: str, folder: Path) -> tuple[list[dict], int]:
    """(the filings still to ask for, how many calls both sets have used). A file on disk is a call used: only this script saves whole filings."""
    seen, out = set(), []
    for job in jobs(name, folder):
        if job["path"] in seen:
            raise ValueError(f"{job['event']}: the same filing twice")
        seen.add(job["path"])
        if not job["path"].is_file():
            out.append(job)
    return out, len(list(folder.glob(f"CIK*_{WHOLE}")))


def is_whole(body: bytes) -> bool:
    """Whether an answer is a filing as sent: its header, and at least one document."""
    return b"<SEC-DOCUMENT>" in body[:2000] and b"<DOCUMENT>" in body


def main(argv: list[str]) -> None:
    from research.lab import engine_pin, paths, pull, results
    from research.workstreams.phase_2.returns_filings import record

    words = [word for word in argv if word != "--dry-run"]
    if len(words) != 1 or words[0] not in FILINGS:
        raise SystemExit(f"one of {', '.join(FILINGS)}")
    name = words[0]
    pull.start_up_sec()
    folder = paths.raw("edgar_phase1", "filings_read")
    ask, used = wanted(name, folder)
    print(json.dumps({"what": name, "calls": len(ask), "used": used, "allowed_in_all": MOST, "filings": len(FILINGS[name])}))
    if used + len(ask) > MOST:
        raise SystemExit("more calls than were ruled. None was made.")
    if "--dry-run" in argv:
        return
    from engine.data_sources import edgar_client

    done = []
    for job in ask:
        body = edgar_client._throttled_get(job["url"]).content
        if not is_whole(body):
            raise ValueError(f"{job['url']}: not a filing as sent; it begins {body[:80]!r}")
        partial = job["path"].with_name(job["path"].name + ".part")
        partial.write_bytes(body)
        os.replace(partial, job["path"])
        done.append({"event": job["event"], "file": job["path"].name, "bytes": len(body)})
        print(job["event"], len(body), flush=True)
    if done:
        record(folder)
    out = {"what_it_is": __doc__, "run": engine_pin.stamp(), "asked_for": name, "calls": len(done), "used_in_all": used + len(done), "allowed_in_all": MOST, "saved": done}
    print(results.write_new(HERE / "results" / f"returns_b_filings_{name}.json", out).name, len(done), "calls", sum(one["bytes"] for one in done), "bytes")


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network_on_a_dry_run(sys.argv):
        main(sys.argv[1:])
