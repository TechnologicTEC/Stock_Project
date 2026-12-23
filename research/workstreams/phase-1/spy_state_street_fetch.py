"""State Street's own published history of SPDR distributions, downloaded
once. The owner, 12 Dec 2026, session 4: "if the filings do not give each
quarter's ex-date and amount, up to 2 calls for State Street's own published
distribution history. Save that download under research/data/raw/ with a
manifest (address, time fetched, what it holds). Nothing behind a sign-in."
Written and committed before it is run.

WHY IT IS REACHED. The trust's SEC filings were read first, as he ruled
(results/spy_distribution_filings.json, 15 documents): each yearly report to
holders gives one total a unit for the year, and the prospectus says in
words when the ex-dividend dates fall. None states a quarter's amount. So
the fund's own record of each quarter is State Street's.

WHAT IS FETCHED, each once, from State Street's own site and nowhere else:
  1. THE PAGE. Its US page of ETF dividend distributions (PAGE). The page
     was found by a web search held to State Street's own sites; no figure
     was read from a search result.
  2. THE FILE. The file of historical distributions that page links
     (`history_link`): the one link to a spreadsheet whose address or words
     say "historical distributions". ITS ADDRESS IS READ FROM THE PAGE,
     NEVER TYPED: no link, two different links, or a link to another site
     is an error and nothing more is fetched.
TWO CALLS, his cap. A call that fails is a call made.

Both are saved as they come under the data folder (raw/statestreet/), with a
manifest that gives each its address, the time it was fetched, what it holds,
its size and its hash (research.lab.downloads). A file the manifest holds is
never fetched again. A copy of the manifest is kept with the working copy.

NOTHING BEHIND A SIGN-IN. The request carries no cookie, no account and no
name: a plain client name. If the page shows no such link, or the file that
comes is not a workbook, the script stops and says so; it does not look for
another way in.

AFTER THE DOWNLOAD, THE SHAPE ONLY (`shape`): the file's sheets, their rows
and columns, their first rows, and how many rows name SPY. Nothing is
compared and nothing is ruled here.

No Alpaca, SEC or production call. No price, no return, no score.

    --count-only   a dry run: what the manifest holds and what a run would fetch. NO CALL.
    (nothing)      fetch what the manifest does not hold

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/spy_state_street_fetch.py --count-only
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, ".")

import re  # noqa: E402
import shutil  # noqa: E402
import urllib.error  # noqa: E402
import urllib.parse  # noqa: E402
import urllib.request  # noqa: E402
from datetime import date, datetime, timezone  # noqa: E402

from research.lab import downloads, paths, pull, results  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "spy_state_street_fetch.json"
HOME = HERE.parents[1] / "data" / "raw" / "statestreet"          # the working copy's copy of the manifest
MOST_CALLS = 2                       # the owner's cap, 12 Dec 2026
CLIENT = "factor-lab-research/1.0"
OWN_SITES = ("ssga.com", "statestreet.com")
PAGE = {"name": "etf-dividend-distributions.html",
        "url": "https://www.ssga.com/us/en/intermediary/resources/documents/etf-dividend-distributions",
        "what": "State Street's US page of ETF dividend distributions, which links its file of historical distributions"}
HISTORY_WHAT = ("State Street's own file of the historical distributions of its SPDR ETFs: for each distribution the fund, its "
                "ex-date, record date, payable date and the amount a share")
_ANCHOR = re.compile(r"<a\b[^>]*?href\s*=\s*[\"']([^\"']+)[\"'][^>]*>(.*?)</a>", re.IGNORECASE | re.DOTALL)
_QUOTED = re.compile(r"[\"']([^\"'\s<>]+\.xlsx(?:\?[^\"'\s<>]*)?)[\"']", re.IGNORECASE)
_TAG = re.compile(r"<[^>]+>")
FIRST_ROWS = 3


def get(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": CLIENT})
    with urllib.request.urlopen(request, timeout=60) as answer:
        return answer.read()


def _is_a_spreadsheet(address: str) -> bool:
    return urllib.parse.urlparse(address).path.lower().endswith(".xlsx")


def history_link(page: str, base: str) -> str:
    """The address of the one spreadsheet the page links whose address or words say "historical distributions". No
    such link, two different ones, or one that is not on State Street's own site is an error."""
    found = set()
    for href, words in _ANCHOR.findall(page):
        said = (href + " " + _TAG.sub(" ", words)).lower()
        if _is_a_spreadsheet(href) and "histor" in said and "distribution" in said:
            found.add(urllib.parse.urljoin(base, href))
    for address in _QUOTED.findall(page):                      # a link written outside an anchor (a button's data)
        if "histor" in address.lower() and "distribution" in address.lower():
            found.add(urllib.parse.urljoin(base, address))
    if not found:
        raise ValueError("the page holds no link to a spreadsheet of historical distributions. Nothing more is fetched.")
    if len(found) > 1:
        raise ValueError(f"the page holds {len(found)} links to a spreadsheet of historical distributions, not one: {sorted(found)}. "
                         "None is chosen here.")
    address = found.pop()
    host = urllib.parse.urlparse(address).hostname or ""
    if not any(host == site or host.endswith("." + site) for site in OWN_SITES):
        raise ValueError(f"the link goes to {host}, which is not State Street's own site. It is not fetched.")
    return address


def calls_to_make(have: dict) -> int:
    """One call for the page if the manifest does not hold it, and one for the file of historical distributions if it
    holds none: what a run would make."""
    return (PAGE["name"] not in have) + (not any(entry.get("what") == HISTORY_WHAT for entry in have.values()))


def _cell(value) -> str:
    if value is None:
        return ""
    if isinstance(value, datetime):
        return value.date().isoformat()
    if isinstance(value, date):
        return value.isoformat()
    return str(value).strip()


def shape(path) -> dict:
    """The shape of the saved file: each sheet with its rows and columns (blank rows left out), its first rows as
    text, and how many rows name SPY in a cell of their own. A file that does not open as a workbook is an error."""
    import zipfile

    import openpyxl

    try:
        book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    except (zipfile.BadZipFile, KeyError, OSError, ValueError) as exc:
        raise ValueError(f"{Path(path).name} is not a workbook ({type(exc).__name__}): it is not read as an empty one") from exc
    sheets = []
    for sheet in book.worksheets:
        rows = []
        for row in sheet.iter_rows(values_only=True):
            cells = [_cell(value) for value in row]
            while cells and not cells[-1]:
                cells.pop()
            if cells:
                rows.append(cells)
        sheets.append({"sheet": sheet.title, "rows": len(rows), "columns": max((len(row) for row in rows), default=0),
                       "rows_that_name_spy": sum("SPY" in row for row in rows), "first_rows": rows[:FIRST_ROWS]})
    book.close()
    return {"sheets": sheets}


def main(argv: list[str]) -> int:
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    folder = paths.raw("statestreet")
    manifest_path = folder / downloads.MANIFEST
    have = downloads.held(manifest_path)
    counted = calls_to_make(have)
    print(f"State Street's own site | the manifest holds {len(have)} file(s) | TO FETCH NOW: {counted} (the cap is {MOST_CALLS})")
    if PAGE["name"] not in have:
        print(f"   GET {PAGE['url']}")
    if counted and (PAGE["name"] not in have or counted == 1):
        print("   GET the file of historical distributions that page links (its address is read from the page)")
    if "--count-only" in argv:
        print("DRY RUN, no call made.")
        guard.assert_scratch(paths.scratch_db())
        return 0
    if counted > MOST_CALLS:
        print("STOP: over the cap. Nothing is fetched.")
        return 2

    now = lambda: datetime.now(timezone.utc)  # noqa: E731
    made, fetched, stopped, the_shape, address = 0, [], None, None, None
    try:
        if PAGE["name"] not in have:
            made += 1
            fetched.append(downloads.fetch_once(PAGE, folder, manifest_path, get=get, now=now))
        address = history_link((folder / PAGE["name"]).read_text(encoding="utf-8", errors="replace"), PAGE["url"])
        held_history = [entry for entry in downloads.held(manifest_path).values() if entry.get("what") == HISTORY_WHAT]
        if not held_history:
            made += 1
            name = Path(urllib.parse.urlparse(address).path).name
            held_history = [downloads.fetch_once({"name": name, "url": address, "what": HISTORY_WHAT}, folder, manifest_path, get=get, now=now)]
            fetched.append(held_history[0])
        the_shape = shape(folder / held_history[0]["file"])
    except (ValueError, urllib.error.URLError) as exc:           # said in the result; nothing else is tried
        stopped = f"{type(exc).__name__}: {str(exc)[:400]}"
    if manifest_path.is_file() and HOME.resolve() != folder.resolve():
        HOME.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(manifest_path, HOME / downloads.MANIFEST)
    out = {"what_this_is": "State Street's own page of ETF dividend distributions and the file of historical distributions it links, "
                           "downloaded once; the shape only; nothing is compared or ruled here",
           "rule": "this script's docstring, committed before the run", "cap": MOST_CALLS, "calls_counted_beforehand": counted,
           "calls_made": made, "held_before": sorted(have), "fetched": fetched, "the_files_address_read_from_the_page": address,
           "shape": the_shape, "stopped": stopped, "the_manifest": "raw/statestreet/MANIFEST.json"}
    results.write_new(OUT, out)
    guard.assert_scratch(paths.scratch_db())
    for entry in fetched:
        print(f"fetched {entry['file']}: {entry['bytes']} bytes, sha256 {entry['sha256'][:16]}..., at {entry['downloaded_at_utc']}")
    if the_shape:
        for sheet in the_shape["sheets"]:
            print(f"   sheet {sheet['sheet']!r}: {sheet['rows']} rows, {sheet['columns']} columns, rows that name SPY: {sheet['rows_that_name_spy']}")
    print(f"calls made: {made} (counted beforehand: {counted}) | {'STOPPED: ' + stopped if stopped else 'the file is saved'} | wrote {OUT.name}")
    return 2 if stopped else 0


if __name__ == "__main__":
    with pull.no_network_on_a_dry_run(sys.argv):          # a dry run cannot reach the network
        raise SystemExit(main(sys.argv[1:]))
