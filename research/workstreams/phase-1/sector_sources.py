"""How often the lab's sector source (SEC industry codes) and the platform's
(Finnhub) disagree (plan tasks 2.4 and 2.5; asked for by the owner on 4 Dec 2026).

Names compared: today's S&P 500 and S&P 400 lists, and the 254 past members of
2021-26 that Phase 0 identified. Those are all the names for which a Finnhub
industry is saved. Nothing is downloaded: a name whose SEC filing index is not
already on disk is counted as "no SEC code" and named.

No price, score or return is read.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/sector_sources.py
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab import paths  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import csv  # noqa: E402
import gzip  # noqa: E402
import json  # noqa: E402
from pathlib import Path  # noqa: E402

from engine import universe  # noqa: E402
from research.lab import engine_pin, sectors  # noqa: E402
from research.lab0 import edgar_raw, manifest, past_prices  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "sector_sources.json"
PAST_MEMBERS = HERE.parent / "ws-00" / "past_members.csv"
SNAPSHOT = "2026-12-02"


def sic_of(cik: str | None) -> tuple[str | None, str | None]:
    """(code, SEC's description) from the saved filing index, or (None, None)
    when there is no company number or no saved file. Never downloads."""
    if not cik:
        return None, None
    path = paths.raw("edgar", "submissions", f"CIK{cik}.submissions.json.gz")
    if not path.is_file():
        return None, None
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        index = json.load(handle)
    return (str(index.get("sic") or "").strip() or None), index.get("sicDescription") or None


def todays_rows(tickers, ciks: dict[str, str], industries: dict[str, str | None]) -> tuple[list[dict], dict]:
    rows, missing = [], {"no_company_number": [], "no_filing_index": [], "no_profile": []}
    for ticker in tickers:
        cik = ciks.get(ticker) or ciks.get(ticker.replace(".", "-"))
        sic, description = sic_of(cik)
        if not cik:
            missing["no_company_number"].append(ticker)
        elif sic is None:
            missing["no_filing_index"].append(ticker)
        if ticker not in industries:
            missing["no_profile"].append(ticker)
        rows.append({"key": ticker, "sic": sic, "sic_description": description,
                     "finnhub_industry": industries.get(ticker)})
    return rows, missing


def past_rows() -> tuple[dict[str, list[dict]], dict]:
    by_index: dict[str, list[dict]] = {"sp500": [], "sp400": []}
    missing = {"no_filing_index": [], "no_profile": []}
    folder = paths.must_exist(paths.raw("finnhub", "past_members"))
    with open(PAST_MEMBERS, encoding="utf-8", newline="") as handle:
        members = [row for row in csv.DictReader(handle) if row["status"] == "ok"]
    for member in members:
        key = member["key"]
        sic, description = sic_of(member["cik"])
        if sic is None:
            missing["no_filing_index"].append(key)
        profile_path = folder / f"{past_prices.file_stem(key)}.json"
        industry = None
        if profile_path.is_file():
            industry = json.loads(profile_path.read_text(encoding="utf-8")).get("sector") or None
        else:
            missing["no_profile"].append(key)
        row = {"key": key, "sic": sic, "sic_description": description, "finnhub_industry": industry}
        for index in by_index:
            if index in member["indexes"]:
                by_index[index].append(row)
    return by_index, missing


def general_codes(rows: list[dict]) -> dict:
    """The SEC codes the table sends to "General", with how many names hold each."""
    tally: dict[str, dict] = {}
    for row in rows:
        if sectors.bucket_for_sic(row["sic"]) == sectors.GENERAL:
            entry = tally.setdefault(row["sic"], {"n": 0, "description": row["sic_description"], "names": []})
            entry["n"] += 1
            entry["names"].append(row["key"])
    return dict(sorted(tally.items(), key=lambda item: (-item[1]["n"], item[0])))


def fallback_compared(todays: list[dict], past: list[dict]) -> dict:
    """For the past members with no Finnhub industry: the bucket Phase 0's
    fallback gave (lab0.sectors.bucket_for_sic: the most common Finnhub bucket
    among today's names with the same code) against the lab's table."""
    from engine import screener
    from research.lab0 import sectors as lab0_sectors

    known = [(row["sic"], screener.classify_sector_bucket(row["finnhub_industry"]))
             for row in todays if row["sic"] and row["finnhub_industry"]]
    names, same, rows = 0, 0, []
    for row in past:
        if row["finnhub_industry"]:
            continue
        names += 1
        old, digits = lab0_sectors.bucket_for_sic(row["sic"], known)
        old = old or screener.DEFAULT_SECTOR_BUCKET
        new = sectors.bucket_for_sic(row["sic"]) or sectors.GENERAL
        same += old == new
        if old != new:
            rows.append({"key": row["key"], "sic": row["sic"], "sic_description": row["sic_description"],
                         "phase0_fallback": old, "digits_matched": digits, "lab_table": new})
    return {"names_with_no_finnhub_industry": names, "same_bucket": same, "different": rows}


def main() -> int:
    listing =json.loads(paths.must_exist(paths.raw("edgar", "company_tickers.json")).read_text(encoding="utf-8"))
    ciks = edgar_raw.ticker_map(listing)
    profile_rows = manifest.read_rows(paths.must_exist(paths.raw("prod_snapshot", SNAPSHOT)), "api_cache.profile")
    industries = {}
    for row in profile_rows:
        profile = json.loads(row["value_json"]) or {}
        industries[row["cache_key"].split(":", 1)[1].strip().upper()] = profile.get("sector") or None

    groups: dict[str, list[dict]] = {}
    missing: dict[str, dict] = {}
    for index, tickers in (("sp500", universe.sp500()), ("sp400", universe.sp400())):
        groups[f"{index}_today"], missing[f"{index}_today"] = todays_rows(tickers, ciks, industries)
    past, missing["past_members"] = past_rows()
    groups["sp500_past_members"], groups["sp400_past_members"] = past["sp500"], past["sp400"]

    everyone: dict[str, dict] = {}
    for rows in groups.values():
        for row in rows:
            everyone.setdefault(row["key"], row)
    groups["all_names"] = list(everyone.values())
    todays = {row["key"]: row for name in ("sp500_today", "sp400_today") for row in groups[name]}
    past_unique = {row["key"]: row for name in ("sp500_past_members", "sp400_past_members") for row in groups[name]}
    fallback = fallback_compared(list(todays.values()), list(past_unique.values()))
    fallback["past_members"] = len(past_unique)
    biotech = sorted(row["key"] for row in groups["all_names"]
                     if (row["finnhub_industry"] or "").strip().lower() == "biotechnology")

    out = {
        "run": engine_pin.stamp(),
        "what": "SEC industry code bucket (research/lab/sectors.py) against the Finnhub bucket "
                "(engine.screener.classify_sector_bucket), name by name",
        "sources": {"finnhub_today": f"prod_snapshot/{SNAPSHOT}/api_cache.profile ({len(profile_rows)} rows)",
                    "finnhub_past": "raw/finnhub/past_members (the one pull of 2 Dec 2026)",
                    "sec": "raw/edgar/submissions (saved filing indexes)",
                    "lists": "engine/data/sp500.txt and sp400.txt in this working copy; "
                             "research/workstreams/ws-00/past_members.csv"},
        "missing": missing,
        "groups": {name: sectors.compare(rows) for name, rows in groups.items()},
        "sec_codes_sent_to_general": general_codes(groups["all_names"]),
        "past_members_with_no_finnhub_industry": fallback,
        "finnhub_biotechnology_names": {
            "n": len(biotech), "names": biotech,
            "engine_bucket": __import__("engine.screener", fromlist=["x"]).classify_sector_bucket("Biotechnology")},
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    from research.lab import results  # noqa: E402  (the one door for a result file: it never writes over an earlier run)
    results.write_new(OUT, out)
    guard.assert_scratch(paths.scratch_db())

    for name, got in out["groups"].items():
        counts = got["counts"]
        share = got["share_same_of_both"]
        print(f"\n{name}: {got['n']} names")
        for outcome in sectors.OUTCOMES:
            print(f"  {outcome:30s} {counts[outcome]:5d}  {counts[outcome] / got['n']:6.1%}")
        print(f"  both name a sector: {got['both_name_a_sector']}, same bucket: "
              + ("n/a" if share is None else f"{share:.1%}"))
    allnames = out["groups"]["all_names"]
    print("\nall names, by Finnhub bucket (names both sources place): same / n")
    for bucket, tally in allnames["by_finnhub_bucket"].items():
        print(f"  {bucket:26s} {tally['same']:4d} / {tally['n']:4d}  {tally['same'] / tally['n']:6.1%}")
    print("\nlargest disagreement cells, Finnhub -> SEC:")
    for cell, n in list(allnames["cells"].items())[:12]:
        print(f"  {n:4d}  {cell}")
    print("\nSEC codes sent to General (top 10):")
    for code, entry in list(out["sec_codes_sent_to_general"].items())[:10]:
        print(f"  {entry['n']:4d}  {code}  {entry['description']}")
    print(f"\npast members: {fallback['past_members']}; with no Finnhub industry: "
          f"{fallback['names_with_no_finnhub_industry']}; of those, Phase 0's fallback and the lab's table "
          f"give the same bucket for {fallback['same_bucket']}")
    for row in fallback["different"]:
        print(f"  {row['key']:6s} {row['sic']} {row['sic_description']}: Phase 0 {row['phase0_fallback']} "
              f"({row['digits_matched']} digits) | table {row['lab_table']}")
    print(f"\nFinnhub 'Biotechnology' names: {len(biotech)}; the engine files them under "
          f"{out['finnhub_biotechnology_names']['engine_bucket']!r}")
    print("\nmissing:", {group: {k: len(v) for k, v in what.items()} for group, what in missing.items()})
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
