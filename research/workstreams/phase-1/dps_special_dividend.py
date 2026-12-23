"""DPS: is the July 2018 special dividend in the fully adjusted ("all") price
series? (the owner, 4 Dec 2026; HANDOFF step 2. If it is not: STOP and bring it to
him.)

Dr Pepper Snapple is kept whole by its ruling (series_rulings.csv): the same
company carried on as Keurig Dr Pepper. The 2016-2021 test is registered on
total return, so the special dividend paid when the deal closed has to be in
the series the returns are computed from.

THE DIVIDEND'S AMOUNT AND DATES COME FROM THE COMPANY'S OWN FILINGS, read by
this script from SEC and saved once (research/data/raw/edgar_phase1/
filings_read/). Nothing about it is taken from memory. The facts are entered
below, under STATED, only after the filings were read, each with the filing
it comes from.

HOW "IN THE SERIES" IS JUDGED. Written before the price files were opened:
  - The adjustment factor of a day is its fully adjusted close divided by its
    raw close: one day, two files. A cash dividend shows as a step in that
    factor on the first day the shares trade without it.
  - A dividend of D on a share whose last close with the dividend was P scales
    every earlier adjusted close by (1 - D / P). So the step expected is
    factor(day before) / factor(first day without) = 1 - D / P.
  - PASS: one step in the window from the declaration to five trading days
    after the payment date whose size is within 2% of (1 - D / P), with P the
    raw close of the day before the step.
  - Anything else is a FAIL, and the work stops.
The check reads adjustment factors and one raw close. It prints no pair of
closes and computes no return.

    RESEARCH_DATA_ROOT=<data> RESEARCH_ENV_FILE=<main .env> python research/workstreams/phase-1/dps_special_dividend.py
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab import pull  # noqa: E402

pull.start_up_sec()

import json  # noqa: E402
import os  # noqa: E402
import re  # noqa: E402
from datetime import datetime, timezone  # noqa: E402
from pathlib import Path  # noqa: E402

from research.lab import annual_reports as reports  # noqa: E402
from research.lab import engine_pin, paths  # noqa: E402
from research.lab0 import guard, manifest, past_prices  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "dps_special_dividend.json"
REPO_RAW = HERE.parents[1] / "data" / "raw"
CIK = "0001418135"                       # Keurig Dr Pepper Inc., formerly Dr Pepper Snapple Group, Inc.
# The company's 8-K reports of late June and July 2018, from its saved SEC filing index.
FILINGS = [
    {"filed": "2018-06-26", "accession": "0001104659-18-042081", "document": "a18-16019_28k.htm"},
    {"filed": "2018-06-26", "accession": "0001104659-18-042333", "document": "a18-16019_18k.htm"},
    {"filed": "2018-07-02", "accession": "0001104659-18-043578", "document": "a18-16312_18k.htm"},
    {"filed": "2018-07-09", "accession": "0001104659-18-044357", "document": "a18-16509_38k.htm"},
    {"filed": "2018-07-10", "accession": "0001104659-18-044526", "document": "a18-17059_38k.htm"},
]
WORDS = re.compile(r"special\s+(?:cash\s+)?dividend|ex-dividend|due[- ]bill|record date", re.IGNORECASE)

# Entered after reading the filings above. None until then: the price files are not opened without it.
# ENTERED 4 Dec 2026, after the first run printed the two sentences and before any price file was opened:
#   8-K filed 2018-07-09 (0001104659-18-044357): "on June 29, 2018, the board of directors of the Company
#   ... declared a special cash dividend ..., payable on July 10, 2018, in an amount equal to $103.75 in
#   respect of each share of the Company's common stock held by a holder of record as of the close of
#   business on July 6, 2018."
#   8-K filed 2018-06-26 (0001104659-18-042333): the record date of July 6, 2018 and $103.75 per share.
# Neither sentence gives the first day the shares traded without the dividend, so the window below runs
# from the declaration to five trading days after the payment date and the step is looked for inside it.
STATED: dict | None = {"amount": 103.75, "declared": "2018-06-29", "record": "2018-07-06", "paid": "2018-07-10",
                       "source": "8-K filed 2018-07-09, accession 0001104659-18-044357"}

TOLERANCE = 0.02                         # the step must be within 2% of (1 - D / P)
DAYS_AFTER_PAYMENT = 5                   # trading days


def filing_text(filing: dict, folder: Path, counter: dict) -> str:
    """One filing's main document as text. Fetched once and saved."""
    from engine.data_sources import edgar_client

    path = folder / f"CIK{CIK}_{filing['accession']}_{filing['document']}"
    if not path.is_file():
        url = (f"https://www.sec.gov/Archives/edgar/data/{int(CIK)}/"
               f"{filing['accession'].replace('-', '')}/{filing['document']}")
        body = edgar_client._throttled_get(url).content
        partial = path.with_name(path.name + ".part")
        partial.write_bytes(body)
        os.replace(partial, path)
        counter["filings"] += 1
    return reports.as_text(path.read_text(encoding="utf-8", errors="replace"))


def sentences(text: str) -> list[str]:
    found = []
    for part in re.split(r"(?<=[.;])\s+", text):
        if WORDS.search(part) and part.strip() not in found:
            found.append(" ".join(part.split())[:600])
    return found


def load(kind: str) -> dict:
    path = paths.must_exist(paths.raw("alpaca", "phase1_2016", kind) / f"{past_prices.file_stem('DPS')}.json")
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    folder = paths.raw("edgar_phase1", "filings_read")
    folder.mkdir(parents=True, exist_ok=True)
    calls = {"filings": 0}
    read = []
    for filing in FILINGS:
        found = sentences(filing_text(filing, folder, calls))
        read.append({**filing, "sentences": found})
        print(f"\n8-K filed {filing['filed']} ({filing['accession']}): {len(found)} sentence(s) about the dividend")
        for sentence in found[:12]:
            print(f"   - {sentence}")
    if calls["filings"]:
        files = sorted(p.name for p in folder.glob("*") if p.is_file() and p.name != manifest.MANIFEST)
        made = manifest.record(folder, pulled_at=datetime.now(timezone.utc),
                               source="SEC EDGAR, single filings read for a fact (research/workstreams/phase-1)",
                               entries=[{"file": f, "rows": 1, "query": "GET sec.gov/Archives, see the script"} for f in files])
        home = REPO_RAW / "edgar_phase1" / "filings_read"
        if home.resolve() != folder.resolve():
            home.mkdir(parents=True, exist_ok=True)
            os.replace(made, home / manifest.MANIFEST)
    print(f"\nSEC calls made now: {calls['filings']}")

    out = {"run": engine_pin.stamp(), "sec_calls": calls["filings"], "filings_read": read, "stated": STATED}
    if STATED is None:
        print("the dividend's facts are not entered yet: the price files were not opened")
        guard.assert_scratch(paths.scratch_db())
        return 1

    raw = {d: c for d, c, _ in load("raw")["rows"]}
    adjusted = {d: c for d, c in load("all")["rows"]}
    days = sorted(d for d in raw if d in adjusted)
    lo = STATED["declared"]
    after_payment = [d for d in days if d > STATED["paid"]]
    hi = after_payment[DAYS_AFTER_PAYMENT - 1]
    window = [d for d in days if lo <= d <= hi]
    before_window = max(d for d in days if d < lo)
    steps = []
    for previous, day in zip([before_window] + window, window):
        size = (adjusted[previous] / raw[previous]) / (adjusted[day] / raw[day])
        if abs(size - 1) > 0.002:
            expected = 1 - STATED["amount"] / raw[previous]
            steps.append({"first_day_without": day, "day_before": previous,
                          "factor_before": round(adjusted[previous] / raw[previous], 6),
                          "factor_after": round(adjusted[day] / raw[day], 6),
                          "step": round(size, 6), "expected_for_this_dividend": round(expected, 6),
                          "within_tolerance": abs(size / expected - 1) <= TOLERANCE})
    passed = sum(step["within_tolerance"] for step in steps) == 1
    out.update({"rule": {"tolerance": TOLERANCE, "window": [lo, hi]},
                "factor_at_window_start": round(adjusted[window[0]] / raw[window[0]], 6),
                "factor_at_window_end": round(adjusted[window[-1]] / raw[window[-1]], 6),
                "steps_in_window": steps, "in_the_series": passed})
    OUT.parent.mkdir(parents=True, exist_ok=True)
    from research.lab import results  # noqa: E402  (the one door for a result file: it never writes over an earlier run)
    results.write_new(OUT, out)
    guard.assert_scratch(paths.scratch_db())

    print(f"\nstated by the company: {STATED}")
    print(f"window {lo} to {hi} ({len(window)} trading days); adjustment factor {out['factor_at_window_start']} at its "
          f"start, {out['factor_at_window_end']} at its end")
    for step in steps:
        print(f"   step on {step['first_day_without']}: factor {step['factor_before']} -> {step['factor_after']}, "
              f"size {step['step']}; expected for this dividend {step['expected_for_this_dividend']}; "
              f"within {TOLERANCE:.0%}: {step['within_tolerance']}")
    print(f"THE SPECIAL DIVIDEND IS IN THE FULLY ADJUSTED SERIES: {passed}")
    print(f"wrote {OUT}")
    return 0 if passed else 2


if __name__ == "__main__":
    raise SystemExit(main())
