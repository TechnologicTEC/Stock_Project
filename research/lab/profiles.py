"""
The sector profile the engine scores a name on, for the lab's own source
(the owner, 12 Dec 2026, session 3: the control table is "the four existing
factors, scored by the engine's own code").

WHY IT IS HERE. The engine's scoring curves are by sector, so a name with no
profile is not scored (research.lab.features.existing.score_names leaves it
out and names it). Which profile a name gets is registered under WS00-H2016
(registry ws-00.yaml, sector_source_confirmed). Until 12 Dec 2026 that rule
was written only inside run scripts (wrapped_match_phase0.py and the run
script of WS00-H2016, which is never called or imported again). This module
is that rule, moved into the lab so that the control table is scored with
it. What it does is not changed.

THE RULE, for a key of the membership tables:
  1. A PAST MEMBER (a row of ws-00/past_members.csv with status "ok"):
     the Finnhub industry held for it (raw/finnhub/past_members), where one
     is held and the company name it carries agrees with one of SEC's names
     for the company (research.lab0.identity.names_agree). Else Phase 0's
     fallback by SEC industry code: the bucket most common among today's
     names with the same code (research.lab0.sectors.bucket_for_sic), or
     the engine's "General" bucket where no code matches.
  2. ANY OTHER NAME: the platform's own profile, as Phase 0 saved it from
     production on 2 December 2026 (raw/prod_snapshot). Else, for a member
     new to the lab in 2016-2021 that has a company number
     (phase-1/new_members.csv), the fallback of 1.
  3. A NAME WITH NONE OF THESE has no profile: None. It is not scored.

`Rule.source` says, for every key asked, which of these it got.

A profile is (the engine's sector bucket, the raw industry, the company
name), the triple the engine's scoring is handed.

THE LIMIT, as Phase 0 stated it (registry WS00-L1): a profile is today's
label applied to the past. There is no dated history of industries.

Nothing here fetches: every file is read from the data folder.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Callable

SNAPSHOT = "2026-12-02"                          # the platform's profiles, as Phase 0 read them
PLATFORM = "the platform's profile"
FINNHUB_HELD = "the Finnhub industry held for a past member"
FALLBACK = "Phase 0's fallback by SEC industry code"
NONE = "none: the name is not scored"
_TABLES = Path(__file__).resolve().parents[1] / "workstreams"


class Rule:
    """The rule, on what it is given. `rule(key, cik)` is the profile or None (the loader's `profile_of`); `rule.source`
    is {key: which part of the rule it got}; `rule.ticker_of(key)` is the symbol to show for a key.

    past            {key: its row of past_members.csv} (cik, sec_title, log_name, ticker), the rows with status "ok"
    new             {key: its row of new_members.csv} (cik, sec_name, log_name, ticker)
    todays          the tickers of the lab's two lists of today's names (research.lab.stock_lists)
    live            {ticker: company number} from SEC's current ticker file
    profile_rows    the platform's saved `profile:<TICKER>` rows
    filing_index    filing_index(cik) -> the company's SEC filing index ({} where none is held): sic, sicDescription, name
    finnhub_held    finnhub_held(key) -> the Finnhub profile held for a past member ({} where none is held): sector, name"""

    def __init__(self, *, past: dict, new: dict, todays: list, live: dict, profile_rows: list, filing_index: Callable, finnhub_held: Callable):
        from research.lab0 import sectors as phase0_sectors

        self.past, self.new, self.profile_rows = past, new, profile_rows
        self.filing_index, self.finnhub_held = filing_index, finnhub_held
        self.todays_profiles = phase0_sectors.profile_inputs(sorted(todays), profile_rows)
        known = [(str(filing_index(live[ticker]).get("sic") or ""), self.todays_profiles[ticker][0])
                 for ticker in sorted(todays) if ticker in live and ticker in self.todays_profiles]
        self.known = [(sic, bucket) for sic, bucket in known if sic]      # (SEC industry code, bucket) of today's names that have both
        self.source: dict[str, str] = {}
        self._found: dict[str, tuple | None] = {}

    def _by_code(self, key: str, cik: str, names: list) -> tuple:
        from engine import screener
        from research.lab0 import sectors as phase0_sectors

        entry = self.filing_index(cik)
        bucket, _ = phase0_sectors.bucket_for_sic(entry.get("sic"), self.known)
        self.source[key] = FALLBACK
        return (bucket or screener.DEFAULT_SECTOR_BUCKET, entry.get("sicDescription") or None, entry.get("name") or next((n for n in names if n), None))

    def __call__(self, key: str, _cik=None) -> tuple | None:
        if key not in self._found:
            from engine import screener
            from research.lab0 import identity as phase0_identity
            from research.lab0 import sectors as phase0_sectors

            if key in self.past:
                row = self.past[key]
                held = self.finnhub_held(key) or {}
                sec_names = [self.filing_index(row["cik"]).get("name") or "", row["sec_title"], row["log_name"]]
                if held.get("sector") and phase0_identity.names_agree(held.get("name") or "", sec_names):
                    self._found[key] = (screener.classify_sector_bucket(held["sector"]), held["sector"], held["name"])
                    self.source[key] = FINNHUB_HELD
                else:
                    self._found[key] = self._by_code(key, row["cik"], [row["sec_title"], row["log_name"]])
            else:
                found = self.todays_profiles.get(key) or phase0_sectors.profile_inputs([key], self.profile_rows).get(key)
                if found is not None:
                    self._found[key] = found
                    self.source[key] = PLATFORM
                elif key in self.new and self.new[key]["cik"]:
                    self._found[key] = self._by_code(key, self.new[key]["cik"], [self.new[key]["sec_name"], self.new[key]["log_name"]])
                else:
                    self._found[key] = None
                    self.source[key] = NONE
        return self._found[key]

    def ticker_of(self, key: str) -> str:
        """The symbol to show for a key: a past member's, else a new member's, else the key itself."""
        from research.lab import h2016

        return h2016.ticker_of(self.past, self.new)(key)


def _rows_of(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def lab_rule() -> Rule:
    """The rule on the lab's own files: the platform's profiles of the snapshot, SEC's current ticker file, the filing
    indexes of both pulls, the Finnhub files held for past members, the lab's two tables of members, and the lab's own
    copy of the two lists (research.lab.stock_lists: the site's as they were on 17 Nov 2026, not as they are today). A
    file that is not there is an error, never "no profile"."""
    from research.lab import paths, stock_lists
    from research.lab0 import edgar_raw, manifest, past_prices

    listing = json.loads(paths.must_exist(paths.raw("edgar", "company_tickers.json")).read_text(encoding="utf-8"))
    profile_rows = manifest.read_rows(paths.must_exist(paths.raw("prod_snapshot", SNAPSHOT)), "api_cache.profile")
    past = {row["key"]: row for row in _rows_of(_TABLES / "ws-00" / "past_members.csv") if row["status"] == "ok"}
    new = {row["key"]: row for row in _rows_of(_TABLES / "phase-1" / "new_members.csv")}
    indexes: dict[str, dict] = {}

    def filing_index(cik: str) -> dict:
        if cik not in indexes:
            indexes[cik] = {}
            for folder in ("edgar", "edgar_phase1"):
                path = paths.raw(folder, "submissions") / f"CIK{cik}.submissions.json.gz"
                if path.is_file():
                    indexes[cik] = edgar_raw.read_json(path)
                    break
        return indexes[cik]

    def finnhub_held(key: str) -> dict:
        path = paths.raw("finnhub", "past_members") / f"{past_prices.file_stem(key)}.json"
        return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}

    todays = sorted(set(stock_lists.tickers("sp500")) | set(stock_lists.tickers("sp400")))
    return Rule(past=past, new=new, todays=todays, live=dict(edgar_raw.ticker_map(listing)), profile_rows=profile_rows,
                filing_index=filing_index, finnhub_held=finnhub_held)
