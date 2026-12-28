"""THE REPORTS THE TWO CHECKS OF THE SHARE COUNTS LACK, fetched from SEC (rulings F12, F13 and F14, 28 Dec 2026). A workstream does not pull: F14 is the one exception, and
this session makes both pulls as the lead.

WHAT IS ASKED FOR, 109 calls in all, one for each report, its main document by its address:
    the 69 of research/requests/ws_18_share_count_reports.md    results/share_counts_check_run1.json, "missing" (ruling F12)
    the 40 the second check lacks                               results/share_counts_second_lacks.json, "missing" (ruling F13: at most 40)
Nothing else: no index page, no list, no data file, no other company.

HOW. SEC only, 0.11 seconds apart (the engine's own client), one at a time, with the one line that says who is asking. EVERY TRY IS WRITTEN DOWN BEFORE IT IS MADE (tries.json
beside the reports), so one that fails is spent, is named here, and is not asked again without a new word. Each report is saved as it was sent, in
raw/edgar_phase1/filings_read/ws_18_share_counts/, under the name the checks look for. An answer that is no whole report (under 50,000 bytes, or with no end to its page) is
kept beside them under another name, which no check reads, and is named as failed.

NOTHING IS DECIDED FROM A REPORT HERE, and no figure of one goes into any table.

    (from the working copy's top) RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python -m research.workstreams.ws_18.share_counts_pull [--dry-run]
"""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

from research.workstreams.ws_18 import share_counts as first

MOST, LEAST_BYTES = 109, 50_000
FOLDER, TRIES = "ws_18_share_counts", "tries.json"


def _json(name: str) -> dict:
    return json.loads((first.RESULTS / name).read_text(encoding="utf-8"))


def asked() -> list[dict]:
    """The reports in the order they are asked: the request's 69 by index, key and filing day, then the second check's as its list has them."""
    out: dict = {}
    for name, missing in (("share_counts_draw", _json("share_counts_check_run1.json")["missing"]), ("share_counts_second_draw", _json("share_counts_second_lacks.json")["missing"])):
        whose: dict = {}
        for index in first.INDEXES:
            for row in _json(f"{name}_{index}.json")["drawn"]:
                for report in (row["report_now"], row["report_before"]):
                    whose.setdefault(report["accession"], (first.INDEXES.index(index), row["key"], row["company_numbers"]))
        rows = []
        for report in missing:
            place, key, numbers = whose[report["accession"]]
            if len(numbers) != 1:
                raise ValueError(f"{report['accession']}: filed under one of {numbers}, and nothing here says which")
            rows.append({"index": first.INDEXES[place], "key": key, "cik": numbers[0], **{part: report[part] for part in ("accession", "main_document", "form", "filed")}})
        if name == "share_counts_draw":
            rows.sort(key=lambda one: (first.INDEXES.index(one["index"]), one["key"], one["filed"]))
        out.update({one["accession"]: one for one in rows if one["accession"] not in out})
    return list(out.values())


def address(one: dict) -> str:
    return f"https://www.sec.gov/Archives/edgar/data/{int(one['cik'])}/{one['accession'].replace('-', '')}/{one['main_document']}"


def file_name(one: dict) -> str:
    return f"CIK{one['cik']}_{one['accession']}_{one['main_document']}"


def tried(folder: Path) -> list[dict]:
    path = Path(folder) / TRIES
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else []


def is_whole(body: bytes) -> bool:
    """Whether an answer is a whole report: long enough to be one, with the end of its page there."""
    return len(body) >= LEAST_BYTES and b"</html>" in body[-2000:].lower()


def _save(path: Path, body: bytes) -> None:
    partial = path.with_name(path.name + ".part")
    partial.write_bytes(body)
    os.replace(partial, path)


def left(reports: list[dict], folder: Path) -> list[dict]:
    """The reports not tried yet. Over the ruled number in all, nothing is asked."""
    done = [one["accession"] for one in tried(folder)]
    out = [one for one in reports if one["accession"] not in done]
    if len(done) + len(out) > MOST:
        raise SystemExit(f"{len(done)} tries made and {len(out)} asked for: more than the {MOST} ruled. None was made.")
    return out


def fetch(reports: list[dict], folder: Path, get) -> list[dict]:
    """Ask once for each report not tried yet, by get(address) -> bytes; the ones that failed, each with why."""
    folder, failed = Path(folder), []
    for one in left(reports, folder):
        _save(folder / TRIES, json.dumps(tried(folder) + [{"accession": one["accession"], "at": datetime.now(timezone.utc).isoformat(timespec="seconds")}], indent=1).encode("utf-8"))
        try:
            body = get(address(one))
        except Exception as wrong:                                   # spent, and said: the others are still asked
            failed.append({**one, "why": f"{type(wrong).__name__}: {str(wrong)[:120]}"})
            continue
        if is_whole(body):
            _save(folder / file_name(one), body)
        else:
            _save(folder / f"not_whole_{one['accession']}_{one['main_document']}", body)
            failed.append({**one, "why": f"not a whole report: {len(body)} bytes"})
    return failed


def main(argv: list[str]) -> None:
    from research.lab import paths, pull

    if [word for word in argv if word != "--dry-run"]:
        raise SystemExit(__doc__)
    pull.start_up_sec()
    folder, reports = paths.raw("edgar_phase1", "filings_read") / FOLDER, asked()
    ask = left(reports, folder)
    print(json.dumps({"calls": len(ask), "tried": len(tried(folder)), "allowed": MOST, "of the request": 69, "of the second check": len(reports) - 69,
                      "companies": len({one["cik"] for one in ask}), "by index": {index: sum(one["index"] == index for one in ask) for index in first.INDEXES}}))
    if "--dry-run" in argv:
        return
    from engine.data_sources import edgar_client
    from research.workstreams.phase_2.returns_cc_calls import _manifest

    folder.mkdir(parents=True, exist_ok=True)
    failed = fetch(reports, folder, lambda url: edgar_client._throttled_get(url).content)
    _manifest(folder, ("edgar_phase1", "filings_read", FOLDER), "SEC EDGAR, quarterly and annual reports read for the check of the share counts (research/workstreams/ws_18/share_counts_pull.py)")
    saved = sorted(folder.glob("CIK*"))
    print(len(saved), "reports saved,", sum(path.stat().st_size for path in saved), "bytes;", len(failed), "failed")
    for one in failed:
        print("FAILED", one["key"], one["accession"], one["main_document"], one["why"])


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network_on_a_dry_run(sys.argv):
        main(sys.argv[1:])
