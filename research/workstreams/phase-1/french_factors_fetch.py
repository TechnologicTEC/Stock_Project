"""The two Kenneth French factor files, downloaded once (the owner, 7 Dec 2026,
decision D: "go. Dry run with the count first. Keep the file with its download
date and hash in a manifest; never download it again silently"; and, the same
night: "both, one manifest, each file with its own date and hash"). Written
and committed before it is run.

WHY TWO. PROGRAM.md Section 6.2, metric 10, names six factors: market, size,
value, profitability, investment and momentum. The Kenneth French Data
Library keeps the first five in one daily file and momentum in another.

WHAT IS FETCHED: two files from the library's own address, each once:
  F-F_Research_Data_5_Factors_2x3_daily_CSV.zip   the five factors, daily
  F-F_Momentum_Factor_daily_CSV.zip               momentum, daily
They are saved as they come under the data folder (raw/french/), with one
manifest that gives each file its own address, day and time of download,
size and hash (research.lab.downloads). A file the manifest holds is refused:
it is never downloaded again by this script. A copy of the manifest is kept
with the working copy (research/data/raw/french/MANIFEST.json), as for the
other pulls.

AFTER THE DOWNLOAD, A LOOK AT THE SHAPE ONLY: that each file opens as a zip
holding one text file, and for its daily rows the first day, the last day
and how many there are. THE FACTORS' VALUES ARE NOT READ: a factor return is
a market return, and none dated before 1 September 2021 is read while the
lock stands. Nothing is parsed into the lab here; the reader the harness
needs (factor_days) is not built by this script.

No Alpaca, SEC or production call. The request names no person and no
project: it carries a plain client name.

    --count-only   a dry run: what the manifest holds and what a run would fetch. NO CALL.
    (nothing)      fetch what the manifest does not hold

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/french_factors_fetch.py --count-only
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")

from research.lab import downloads, paths, pull, results  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import io  # noqa: E402
import re  # noqa: E402
import shutil  # noqa: E402
import urllib.request  # noqa: E402
import zipfile  # noqa: E402
from datetime import datetime, timezone  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "french_factors_fetch.json"
LIBRARY = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
FILES = [
    {"name": "F-F_Research_Data_5_Factors_2x3_daily_CSV.zip", "url": LIBRARY + "F-F_Research_Data_5_Factors_2x3_daily_CSV.zip",
     "what": "Fama-French five factors (market, size, value, profitability, investment), daily"},
    {"name": "F-F_Momentum_Factor_daily_CSV.zip", "url": LIBRARY + "F-F_Momentum_Factor_daily_CSV.zip",
     "what": "momentum factor, daily"},
]
CLIENT = "factor-lab-research/1.0"
HOME = HERE.parents[1] / "data" / "raw" / "french"          # the working copy's copy of the manifest
DAILY_ROW = re.compile(r"^\s*(\d{8})\s*,")


def get(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": CLIENT})
    with urllib.request.urlopen(request, timeout=60) as answer:
        return answer.read()


def shape(path: Path) -> dict:
    """The shape of a saved file: what the zip holds, and the first day, last day and count of its daily
    rows. Only the date at the start of a row is read."""
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        text = io.TextIOWrapper(archive.open(names[0]), encoding="latin-1").read()
    days = [match.group(1) for line in text.splitlines() if (match := DAILY_ROW.match(line))]
    return {"holds": names, "daily_rows": len(days), "first_day": f"{days[0][:4]}-{days[0][4:6]}-{days[0][6:]}" if days else None,
            "last_day": f"{days[-1][:4]}-{days[-1][4:6]}-{days[-1][6:]}" if days else None}


def main(argv: list[str]) -> int:
    folder = paths.raw("french")
    manifest_path = folder / downloads.MANIFEST
    have, wanted = downloads.held(manifest_path), downloads.to_fetch(FILES, manifest_path)
    if "--count-only" in argv:
        print(f"DRY RUN, no call made. The manifest holds {len(have)} of the {len(FILES)} files. A run would fetch {len(wanted)}:")
        for file in wanted:
            print(f"   GET {file['url']}")
        guard.assert_scratch(paths.scratch_db())
        return 0
    counted, fetched = len(wanted), []
    for file in wanted:
        entry = downloads.fetch_once(file, folder, manifest_path, get=get, now=lambda: datetime.now(timezone.utc))
        fetched.append({**entry, "shape": shape(folder / file["name"])})
        print(f"fetched {entry['file']}: {entry['bytes']} bytes, sha256 {entry['sha256'][:16]}..., at {entry['downloaded_at_utc']} | "
              f"{fetched[-1]['shape']}", flush=True)
    if fetched and HOME.resolve() != folder.resolve():
        HOME.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(manifest_path, HOME / downloads.MANIFEST)
    results.write_new(OUT, {"what_this_is": "the two Kenneth French factor files, downloaded once; shape only, no factor value read",
                            "rule": "this script's docstring, committed before the run", "downloads_counted_beforehand": counted,
                            "downloads_made": len(fetched), "held_before": sorted(have), "fetched": fetched,
                            "the_manifest": "raw/french/MANIFEST.json"})
    guard.assert_scratch(paths.scratch_db())
    print(f"downloads made: {len(fetched)} (counted beforehand: {counted}) | wrote {OUT.name}")
    return 0


if __name__ == "__main__":
    with pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main(sys.argv[1:]))
