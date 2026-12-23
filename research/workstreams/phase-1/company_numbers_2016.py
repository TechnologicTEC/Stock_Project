"""SEC company numbers for the names that were index members before September
2021 and are new to the lab (plan task 2.8; the owner's rule of 4 Dec 2026).

Matched by COMPANY NAME, former names included, against SEC's full company-name
list. Each candidate is then confirmed with its own filing index: it must have
filed an annual or quarterly report in the name's membership years. Exactly one
confirmed company is a match. Everything else is listed, never guessed
(research/lab/company_numbers.py).

SEC calls: one filing index per candidate company, saved once under
research/data/raw/edgar_phase1/submissions/ and never asked for again, through
the engine's own client (0.11 s between calls, declared identity). Start-up
reads the one identity line from the main folder's .env and nothing else.

No price, score or return is read.

    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/company_numbers_2016.py [--count-only]
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab import pull  # noqa: E402

pull.start_up_sec()

import csv  # noqa: E402
import json  # noqa: E402
import os  # noqa: E402
from datetime import date, datetime, timedelta, timezone  # noqa: E402
from pathlib import Path  # noqa: E402

from research.lab import company_numbers as numbers  # noqa: E402
from research.lab import engine_pin, paths  # noqa: E402
from research.lab0 import edgar_raw, guard, manifest  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "company_numbers_2016.json"
TABLE = HERE / "new_members.csv"
SETTLED = HERE / "settled_names.csv"
MEMBERSHIP = HERE / "results" / "membership_2016.json"
REPO_RAW = HERE.parents[1] / "data" / "raw"
LEFT_OUT = {"ACE": "the owner's ruling of 3 Dec 2026: a change-log quirk; it can never enter the test"}


def span_of(row: dict) -> tuple[date, date]:
    """From the day before the name's first member month to the day the log removes it."""
    first_month = min(months[0] for months in row["member_months_before_2021_09"].values())
    first = date(int(first_month[:4]), int(first_month[5:]), 1) - timedelta(days=1)
    return first, date.fromisoformat(row["last_removal"]["date"])


def older_filings(cik: str, index: dict, first: date, last: date, folder: Path) -> tuple[dict, int]:
    """The index with the older filing lists that overlap the span merged in.
    Each older list is one SEC call, saved once."""
    from engine.data_sources import edgar_client

    lo, hi = (first - numbers.BEFORE).isoformat(), (last + numbers.AFTER).isoformat()
    forms = list(index["filings"]["recent"].get("form", []))
    days = list(index["filings"]["recent"].get("filingDate", []))
    calls = 0
    for part in index["filings"].get("files", []):
        if part.get("filingFrom", "9999") > hi or part.get("filingTo", "0000") < lo:
            continue
        path = folder / part["name"]
        if not path.is_file():
            body = edgar_client._throttled_get(f"https://data.sec.gov/submissions/{part['name']}").content
            partial = path.with_name(path.name + ".part")
            partial.write_bytes(body)
            os.replace(partial, path)
            calls += 1
        older = json.loads(path.read_text(encoding="utf-8"))
        forms += older.get("form", [])
        days += older.get("filingDate", [])
    merged = {**index, "filings": {"recent": {"form": forms, "filingDate": days}, "files": []}}
    return merged, calls


TIERS = ("exact", "loose", "contains")


def main(argv: list[str]) -> int:
    new_names = json.loads(MEMBERSHIP.read_text(encoding="utf-8"))["names_before_2021_09"]["new_names"]
    names = [row for row in new_names if row["key"] not in LEFT_OUT]
    with open(paths.must_exist(paths.raw("edgar_names", "cik-lookup-data.txt")), "rb") as handle:
        name_list = numbers.read_name_list(handle)
    print(f"SEC's name list: {name_list['lines']} lines, {name_list['names']} with a name")
    folder = paths.raw("edgar_phase1", "submissions")
    older_folder = paths.raw("edgar_phase1", "submissions_older")
    older_folder.mkdir(parents=True, exist_ok=True)

    if "--count-only" in argv:
        first_tier = {row["key"]: numbers.candidates_at(row["logged_names"], name_list, "exact") for row in names}
        ciks = sorted({cik for found in first_tier.values() for cik in found})
        print(f"names: {len(names)} | with an exact name match: {sum(bool(v) for v in first_tier.values())} | "
              f"candidate companies at the first tier: {len(ciks)} | still to fetch: "
              f"{sum(not (folder / f'CIK{c}.submissions.json.gz').is_file() for c in ciks)}")
        return 0

    indexes: dict[str, dict] = {}
    fetch_errors: dict[str, str] = {}
    calls = {"filing_indexes": 0, "older_filing_lists": 0}

    def load(cik: str) -> None:
        if cik in indexes or cik in fetch_errors:
            return
        try:
            calls["filing_indexes"] += not (folder / f"CIK{cik}.submissions.json.gz").is_file()
            indexes[cik] = edgar_raw.read_json(edgar_raw.submissions_path(cik, folder))
        except Exception as exc:  # noqa: BLE001 - named in the report
            fetch_errors[cik] = f"{type(exc).__name__}: {str(exc)[:120]}"

    def judge(row: dict, ciks: list[str], first: date, last: date) -> dict:
        for cik in ciks:
            load(cik)
        verdict = numbers.resolve(row["logged_names"], ciks, indexes, first, last)
        if verdict["status"] == "needs older filings":
            for cik in verdict["needs"]:
                indexes[cik], used = older_filings(cik, indexes[cik], first, last, older_folder)
                calls["older_filing_lists"] += used
            verdict = numbers.resolve(row["logged_names"], ciks, indexes, first, last)
        return verdict

    rows = []
    for n, row in enumerate(names, start=1):
        first, last = span_of(row)
        tried, verdict, ciks, tier_used = [], None, [], None
        for tier in TIERS:
            found = numbers.candidates_at(row["logged_names"], name_list, tier)
            if found is None:
                tried.append({"tier": tier, "candidates": None, "note": "name too short, or too many companies contain it"})
                continue
            if found == ciks and verdict is not None:
                tried.append({"tier": tier, "candidates": len(found), "note": "the same companies as the tier before"})
                continue
            ciks, tier_used = found, tier
            verdict = judge(row, ciks, first, last)
            tried.append({"tier": tier, "candidates": len(ciks), "status": verdict["status"]})
            if verdict["status"] in ("matched", "ambiguous"):
                break
        if verdict is None:
            verdict = numbers.resolve(row["logged_names"], [], indexes, first, last)
        chosen = indexes.get(verdict["cik"] or "", {})
        rows.append({
            "key": row["key"], "ticker": row["last_removal"]["ticker"], "log_names": row["logged_names"],
            "removed": row["last_removal"]["date"], "how_it_left": row["last_removal"]["exit_kind"],
            "name_match": tier_used if verdict["status"] in ("matched", "ambiguous") else None,
            "tiers_tried": tried, "candidates": ciks, **verdict,
            "sec_name": chosen.get("name"), "sec_former_names": [f.get("name") for f in chosen.get("formerNames", [])],
            "sec_tickers_today": chosen.get("tickers"), "sic": chosen.get("sic"),
            "reports_in_span": numbers.reports_in_span(chosen, first, last) if chosen else None,
            "span": [first.isoformat(), last.isoformat()],
        })
        if n % 50 == 0:
            print(f"  {n}/{len(names)} names | SEC calls {calls} | errors {len(fetch_errors)}", flush=True)

    # A number matched to two names is set aside for both. Phase 0's past members count too.
    with open(HERE.parent / "ws-00" / "past_members.csv", encoding="utf-8", newline="") as handle:
        phase0 = [{"key": r["key"], "status": "matched", "cik": r["cik"], "phase0": True}
                  for r in csv.DictReader(handle) if r["status"] == "ok"]
    rows = [r for r in numbers.set_aside_shared(rows + phase0) if not r.get("phase0")]

    # Names settled by the owner's rules of 4 Dec 2026 (settle_names.py: each with the filing it rests on).
    settled = {}
    if SETTLED.is_file():
        with open(SETTLED, encoding="utf-8", newline="") as handle:
            settled = {row["key"]: row for row in csv.DictReader(handle)}
    for r in rows:
        if r["key"] in settled and r["status"] != "matched":
            decided = settled[r["key"]]
            r.update({"first_pass": r["status"], "status": "matched", "cik": decided["cik"],
                      "sec_name": decided["sec_name"], "settled_by": decided["rule"],
                      "settled_how": decided["how"], "settled_evidence": decided["evidence"]})

    tiers = {}
    for r in rows:
        if r["status"] == "matched":
            how = ("settled by the owner's rules" if r.get("settled_by") else
                   r["name_match"] + (" + both-ends rule" if r.get("decided_by") else ""))
            tiers[how] = tiers.get(how, 0) + 1

    by_status = {}
    for r in rows:
        by_status[r["status"]] = by_status.get(r["status"], 0) + 1
    shared = sorted({r["shared_number"] for r in rows if r["status"] == "shared number"})

    for name, where in (("submissions", folder), ("submissions_older", older_folder)):
        files = sorted(p.name for p in where.glob("*") if p.is_file() and p.name != manifest.MANIFEST)
        made = manifest.record(where, pulled_at=datetime.now(timezone.utc),
                               source=f"SEC EDGAR filing indexes (data.sec.gov/submissions), {name}, by "
                                      "research/workstreams/phase-1/company_numbers_2016.py",
                               entries=[{"file": f, "rows": 1, "query": "GET data.sec.gov/submissions/<file>"}
                                        for f in files])
        home = REPO_RAW / "edgar_phase1" / name
        if home.resolve() != where.resolve():
            home.mkdir(parents=True, exist_ok=True)
            os.replace(made, home / manifest.MANIFEST)

    with open(TABLE, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["key", "ticker", "cik", "status", "log_name", "sec_name", "removed", "name_match", "evidence"])
        for r in rows:
            seen = r["reports_in_span"] or {}
            evidence = (f"{seen.get('annual_or_quarterly', 0)} annual or quarterly reports filed in its membership "
                        f"years; {len(r['candidates'])} company(ies) of that name in SEC's list"
                        + (f"; {r['decided_by']}" if r.get("decided_by") else "")
                        if r["status"] == "matched" and not r.get("settled_by") else
                        (f"settled by rule {r['settled_by']} ({r['settled_how']}): {r['settled_evidence']}"
                         if r.get("settled_by") else None) or
                        (r.get("why") or (f"company number {r['shared_number']} was also matched to {r['shared_with']}"
                                          if r["status"] == "shared number" else
                                          f"confirmed candidates: {r['confirmed']}; not yet decided: {r.get('needs', [])}")))
            writer.writerow([r["key"], r["ticker"], r["cik"] or "", r["status"], " / ".join(r["log_names"]),
                             r["sec_name"] or "", r["removed"], r["name_match"] or "", evidence])

    out = {"run": engine_pin.stamp(), "names": len(names), "left_out": LEFT_OUT,
           "sec_calls": calls,
           "fetch_errors": fetch_errors, "matched_by": dict(sorted(tiers.items())), "by_status": dict(sorted(by_status.items())),
           "matched_numbers_shared_by_two_names": shared, "rows": rows}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    from research.lab import results  # noqa: E402  (the one door for a result file: it never writes over an earlier run)
    results.write_new(OUT, out)
    guard.assert_scratch(paths.scratch_db())

    print(f"SEC calls made this run: {calls} | fetch errors: {len(fetch_errors)}")
    print(f"matched, by how: {dict(sorted(tiers.items()))}")
    print(f"result: {dict(sorted(by_status.items()))} | company numbers matched to two names: {shared}")
    for status in sorted(by_status):
        if status != "matched":
            print(f"-- {status}:")
            for r in rows:
                if r["status"] == status:
                    print(f"   {r['key']:16s} {' / '.join(r['log_names'])[:44]:44s} left {r['removed']} | "
                          + (r.get("why") or (f"number {r['shared_number']} also matched {r['shared_with']}"
                                              if r["status"] == "shared number" else "confirmed " + str(r["confirmed"]))))
    print("-- matched by a weaker route (for a person to check):")
    for r in rows:
        if r["status"] == "matched" and not r.get("settled_by") and (r["name_match"] != "exact" or r.get("decided_by")):
            print(f"   {r['key']:16s} {' / '.join(r['log_names'])[:36]:36s} -> {r['cik']} {r['sec_name']} "
                  f"[{r['name_match']}{'; both-ends rule' if r.get('decided_by') else ''}]")
    print(f"wrote {OUT} and {TABLE}")
    return 0


if __name__ == "__main__":
    from research.lab import pull as _pull  # noqa: E402

    with _pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main(sys.argv[1:]))
