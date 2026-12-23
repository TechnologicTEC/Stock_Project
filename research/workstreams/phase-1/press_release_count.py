"""Count S&P Dow Jones Indices' press releases about index changes, 2016-2021
(asked for by the owner on 4 Dec 2026, before any of them is read).

Reads only the yearly LISTING pages of press.spglobal.com (titles and dates),
never a release itself. Each listing page is saved once and not asked for
again. A release counts as an index-change release when its title says a
company is "Set to Join" or will "Join" the S&P 500, the S&P MidCap 400 or the
S&P SmallCap 600.

The 2016-2021 test's months run from January 2016 to August 2021, and a change
is announced a few days before it takes effect, so releases are counted from
December 2015 to August 2021.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/press_release_count.py
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab import paths  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import json  # noqa: E402
import re  # noqa: E402
import time  # noqa: E402
import urllib.request  # noqa: E402
from pathlib import Path  # noqa: E402

from research.lab import engine_pin  # noqa: E402

OUT = Path(__file__).resolve().parent / "results" / "press_release_count.json"
LISTING = "https://press.spglobal.com/index.php?s=2429&year={year}&l=100&o={offset}"
YEARS = range(2015, 2022)
FIRST, LAST = "2015-12-01", "2021-08-31"
PAUSE_SECONDS = 3.0
MAX_PAGES_A_YEAR = 15
RELEASE = re.compile(r'href="(https://press\.spglobal\.com/((?:19|20)\d\d-\d\d-\d\d)-([^"?#]+))"')
INDEXES = {"sp500": "S-P-500", "sp400": "MidCap-400", "sp600": "SmallCap-600"}


def listing_page(year: int, offset: int, folder: Path) -> tuple[str, bool]:
    """(page text, fetched now). Saved once; never asked for twice."""
    path = folder / f"listing_{year}_o{offset:04d}.html"
    if path.is_file():
        return path.read_text(encoding="utf-8", errors="replace"), False
    request = urllib.request.Request(LISTING.format(year=year, offset=offset),
                                     headers={"User-Agent": "Mozilla/5.0 (research script)"})
    with urllib.request.urlopen(request, timeout=60) as response:
        body = response.read()
    folder.mkdir(parents=True, exist_ok=True)
    path.write_bytes(body)
    return body.decode("utf-8", errors="replace"), True


def releases_on(page: str) -> list[tuple[str, str, str]]:
    """[(url, date, slug)] in page order, each once."""
    seen, out = set(), []
    for url, day, slug in RELEASE.findall(page):
        if url not in seen:
            seen.add(url)
            out.append((url, day, slug))
    return out


def is_index_change(slug: str) -> bool:
    return "Join" in slug and any(mark in slug for mark in INDEXES.values())


def main() -> int:
    folder = paths.raw("spglobal_press", "listings")
    releases: dict[str, tuple[str, str]] = {}
    pages = fetched = 0
    per_year_pages = {}
    for year in YEARS:
        offset = 0
        while offset < 100 * MAX_PAGES_A_YEAR:
            page, was_fetched = listing_page(year, offset, folder)
            pages += 1
            fetched += was_fetched
            found = releases_on(page)
            in_year = [row for row in found if row[1].startswith(str(year))]
            for url, day, slug in in_year:
                releases[url] = (day, slug)
            if was_fetched:
                time.sleep(PAUSE_SECONDS)
            if len(in_year) < 100:
                break
            offset += 100
        else:
            raise SystemExit(f"{year}: more than {MAX_PAGES_A_YEAR} listing pages; stopping to look")
        per_year_pages[str(year)] = offset // 100 + 1

    in_window = {url: v for url, v in releases.items() if FIRST <= v[0] <= LAST}
    changes = {url: v for url, v in in_window.items() if is_index_change(v[1])}
    by_year, by_title = {}, {}
    for day, slug in changes.values():
        by_year[day[:4]] = by_year.get(day[:4], 0) + 1
        named = "+".join(name for name, mark in INDEXES.items() if mark in slug)
        by_title[named] = by_title.get(named, 0) + 1
    # Titles that name an index but do not say "Join": shown so a second pattern is not missed.
    other = sorted((day, slug) for day, slug in in_window.values()
                   if not is_index_change(slug) and any(mark in slug for mark in INDEXES.values()))

    out = {
        "run": engine_pin.stamp(),
        "what": "press.spglobal.com listing pages only; no release was opened",
        "window": [FIRST, LAST],
        "listing_pages_read": pages, "listing_pages_fetched_this_run": fetched,
        "listing_pages_by_year": per_year_pages,
        "releases_listed_in_window": len(in_window),
        "index_change_releases": len(changes),
        "index_change_releases_by_year": dict(sorted(by_year.items())),
        "index_change_releases_by_indexes_named_in_the_title": dict(sorted(by_title.items())),
        "naming_the_sp500_or_the_sp400": sum(1 for _, slug in changes.values()
                                             if INDEXES["sp500"] in slug or INDEXES["sp400"] in slug),
        "titles_naming_an_index_without_join": [{"date": day, "slug": slug} for day, slug in other],
        "index_change_release_urls": sorted(changes),
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    from research.lab import results  # noqa: E402  (the one door for a result file: it never writes over an earlier run)
    results.write_new(OUT, out)
    guard.assert_scratch(paths.scratch_db())

    print(f"listing pages read: {pages} ({fetched} fetched now), by year {per_year_pages}")
    print(f"releases listed {FIRST} to {LAST}: {len(in_window)}")
    print(f"index-change releases: {len(changes)}  by year {out['index_change_releases_by_year']}")
    print(f"  by the indexes the title names: {out['index_change_releases_by_indexes_named_in_the_title']}")
    print(f"  naming the S&P 500 or the S&P 400: {out['naming_the_sp500_or_the_sp400']}")
    print(f"titles naming an index without 'Join': {len(other)}")
    for day, slug in other[:25]:
        print(f"   {day} {slug[:120]}")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
