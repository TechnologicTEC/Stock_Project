"""Fetch S&P Dow Jones Indices' index-change press releases, December 2015 to
August 2021 (the owner, 4 Dec 2026: read all of them, after one more title search).

The reading list, built from the 1,201 titles in the saved listing pages:
  1. every title that says a company will "Join" an index (290);
  2. two named by hand: Tesla's addition (30 Nov 2020) and the "Changes to U.S.
     Indices" notice (10 Mar 2017);
  3. every other title with membership wording: "replace", "added to",
     "removed from", "Changes to". Counted and listed before anything is read.

Each release is saved once under research/data/raw/spglobal_press/releases/ and
never asked for again. Three seconds between requests. Nothing is parsed here.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/press_release_fetch.py [--list-only]
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab import paths  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import json  # noqa: E402
import os  # noqa: E402
import re  # noqa: E402
import time  # noqa: E402
import urllib.request  # noqa: E402
from datetime import datetime, timezone  # noqa: E402
from pathlib import Path  # noqa: E402

from research.lab import engine_pin  # noqa: E402
from research.lab0 import manifest  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "press_release_fetch.json"
REPO_RAW = HERE.parents[1] / "data" / "raw"
FIRST, LAST = "2015-12-01", "2021-08-31"
PAUSE_SECONDS = 3.0
RELEASE = re.compile(r'href="(https://press\.spglobal\.com/((?:19|20)\d\d-\d\d-\d\d)-([^"?#]+))"')
INDEX_MARKS = ("S-P-500", "MidCap-400", "SmallCap-600")
BY_HAND = ("Announces-Implementation-of-Teslas-Addition-to-S-P-500",
           "Announces-Changes-to-U-S-Indices-and-Updates-to-U-S-Indices-Methodology")
# The owner's wording, as it appears in a title's address (words joined by dashes).
OTHER_WORDING = {"replace": re.compile(r"(?i)replace"), "added to": re.compile(r"(?i)added-to"),
                 "removed from": re.compile(r"(?i)removed-from"), "Changes to": re.compile(r"(?i)changes-to")}


def titles() -> dict[str, tuple[str, str]]:
    folder = paths.must_exist(paths.raw("spglobal_press", "listings"))
    out: dict[str, tuple[str, str]] = {}
    for path in sorted(folder.glob("listing_*.html")):
        for url, day, slug in RELEASE.findall(path.read_text(encoding="utf-8", errors="replace")):
            if FIRST <= day <= LAST:
                out[url] = (day, slug)
    return out


def reading_list(all_titles: dict) -> tuple[dict[str, str], dict]:
    """({url: why it is on the list}, counts). A title is listed once, under the
    first reason that applies."""
    chosen: dict[str, str] = {}
    for url, (_, slug) in all_titles.items():
        if "Join" in slug and any(mark in slug for mark in INDEX_MARKS):
            chosen[url] = "join"
    for url, (_, slug) in all_titles.items():
        if url not in chosen and any(mark in slug for mark in BY_HAND):
            chosen[url] = "named by hand"
    wording_hits = {name: [] for name in OTHER_WORDING}
    for url, (day, slug) in sorted(all_titles.items(), key=lambda item: item[1]):
        for name, pattern in OTHER_WORDING.items():
            if pattern.search(slug):
                wording_hits[name].append({"date": day, "slug": slug, "already_listed_as": chosen.get(url)})
    for url, (_, slug) in all_titles.items():
        if url not in chosen and any(pattern.search(slug) for pattern in OTHER_WORDING.values()):
            chosen[url] = "other membership wording"
    counts = {"join": sum(v == "join" for v in chosen.values()),
              "named_by_hand": sum(v == "named by hand" for v in chosen.values()),
              "other_membership_wording_added": sum(v == "other membership wording" for v in chosen.values()),
              "titles_matching_each_wording": {name: len(rows) for name, rows in wording_hits.items()},
              "wording_matches": wording_hits}
    return chosen, counts


def file_name(day: str, slug: str) -> str:
    return f"{day}-{slug[:120]}.html"


def main(argv: list[str]) -> int:
    all_titles = titles()
    chosen, counts = reading_list(all_titles)
    print(f"titles in the window: {len(all_titles)}")
    print(f"reading list: {len(chosen)} = {counts['join']} 'Join' + {counts['named_by_hand']} named by hand + "
          f"{counts['other_membership_wording_added']} added by the wording search")
    print(f"titles matching each wording (some are already on the list): {counts['titles_matching_each_wording']}")
    for url, why in sorted(chosen.items(), key=lambda item: all_titles[item[0]]):
        if why != "join":
            day, slug = all_titles[url]
            print(f"   {why:26s} {day} {slug[:110]}")
    if "--list-only" in argv:
        return 0

    folder = paths.raw("spglobal_press", "releases")
    folder.mkdir(parents=True, exist_ok=True)
    fetched, errors = 0, {}
    todo = sorted(chosen, key=lambda url: all_titles[url])
    for i, url in enumerate(todo, start=1):
        day, slug = all_titles[url]
        path = folder / file_name(day, slug)
        if path.is_file():
            continue
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (research script)"})
            with urllib.request.urlopen(request, timeout=60) as response:
                body = response.read()
            partial = path.with_name(path.name + ".part")
            partial.write_bytes(body)
            os.replace(partial, path)
            fetched += 1
        except Exception as exc:  # noqa: BLE001 - named in the report; asked again on the next run
            errors[url] = f"{type(exc).__name__}: {str(exc)[:120]}"
        time.sleep(PAUSE_SECONDS)
        if i % 50 == 0:
            print(f"  {i}/{len(todo)} | fetched {fetched} | errors {len(errors)}", flush=True)

    files = sorted(p.name for p in folder.glob("*.html"))
    by_name = {file_name(*all_titles[url]): url for url in chosen}
    made = manifest.record(folder, pulled_at=datetime.now(timezone.utc),
                           source="S&P Dow Jones Indices press releases (press.spglobal.com), one page each, "
                                  "by research/workstreams/phase-1/press_release_fetch.py",
                           entries=[{"file": f, "rows": 1, "query": f"GET {by_name.get(f, '?')}"} for f in files])
    home = REPO_RAW / "spglobal_press" / "releases"
    if home.resolve() != folder.resolve():
        home.mkdir(parents=True, exist_ok=True)
        os.replace(made, home / manifest.MANIFEST)
    missing = [url for url in chosen if not (folder / file_name(*all_titles[url])).is_file()]
    out = {"run": engine_pin.stamp(), "window": [FIRST, LAST], "titles_in_window": len(all_titles),
           "reading_list": len(chosen), **{k: v for k, v in counts.items()},
           "saved": len(files), "fetched_this_run": fetched, "not_saved": missing, "errors": errors,
           "list": [{"date": all_titles[url][0], "why": why, "url": url}
                    for url, why in sorted(chosen.items(), key=lambda item: all_titles[item[0]])]}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    from research.lab import results  # noqa: E402  (the one door for a result file: it never writes over an earlier run)
    results.write_new(OUT, out)
    guard.assert_scratch(paths.scratch_db())
    print(f"saved {len(files)} releases ({fetched} fetched now) | not saved: {len(missing)} | errors: {len(errors)}")
    print(f"wrote {OUT}")
    return 0 if not missing else 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
