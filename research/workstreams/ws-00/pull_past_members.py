"""
Survivorship, stages 3 and 4, step 2: pull what the past members need.

For each identified past member (past_members.csv, status "ok"):
- SEC filing index and company facts, by CIK (cached with the others);
- daily bars from Alpaca, asked for as of the name's last member date and 15 and
  45 days before it, keeping the longest answer (a removal is often dated after
  the last trade, and Alpaca then returns a cut-short history)
  (research/data/raw/alpaca/past_members/);
- a Finnhub profile for its sector, asked by the ticker the company has today
  where SEC's live list shows one, otherwise by its old ticker
  (research/data/raw/finnhub/past_members/). At most one call per name, 1.5
  seconds apart; a name already saved is not asked again.

Nothing is computed here: no score, no return.

Run from the repo root, after past_members_identity.py:
    python research/workstreams/ws-00/pull_past_members.py 2026-12-02
"""
from __future__ import annotations

import csv
import json
import os
import sys
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, ".")

from research.lab0 import guard  # noqa: E402

guard.use_scratch()
os.environ["PRICE_HISTORY_SOURCE"] = "alpaca"

from engine import config  # noqa: F401,E402
from engine import screener_validation as validation  # noqa: E402
from engine.data_sources import alpaca_client, finnhub_client  # noqa: E402
from research.lab0 import edgar_raw, manifest, past_prices  # noqa: E402

HERE = Path(__file__).resolve().parent
RAW = HERE.parents[1] / "data" / "raw"
HORIZON = 91
FINNHUB_PAUSE = 1.5


def past_members() -> list[dict]:
    with open(HERE / "past_members.csv", encoding="utf-8", newline="") as handle:
        return [row for row in csv.DictReader(handle) if row["status"] == "ok"]


def wide_span(snapshot: Path) -> tuple[date, date]:
    """The same span the stage 2 run loaded: both stored windows, with the
    momentum warm-up before and the horizon after."""
    stored = [json.loads(r["value_json"]) for r in manifest.read_rows(snapshot, "api_cache.universe_validation")]
    starts = [date.fromisoformat(s["window_start"]) for s in stored]
    ends = [date.fromisoformat(s["window_end"]) for s in stored]
    return (min(starts) - timedelta(days=validation._PRICE_WARMUP_DAYS),
            min(max(ends) + timedelta(days=HORIZON), date.today()))


def main(snapshot_date: str) -> int:
    rows = past_members()
    lo, hi = wide_span(RAW / "prod_snapshot" / snapshot_date)
    live = json.loads((RAW / "edgar" / "company_tickers.json").read_text(encoding="utf-8"))
    ticker_today: dict[str, str] = {}
    for entry in live.values():                                    # file order: SEC lists the main class first
        ticker_today.setdefault(str(entry["cik_str"]).zfill(10), str(entry["ticker"]).upper())
    print(f"{len(rows)} past members | bars {lo} -> {hi}", flush=True)

    facts_folder, subs_folder = RAW / "edgar" / "companyfacts", RAW / "edgar" / "submissions"
    bars_folder, profile_folder = RAW / "alpaca" / "past_members", RAW / "finnhub" / "past_members"
    profile_folder.mkdir(parents=True, exist_ok=True)
    client = alpaca_client._data_client()
    report = {"facts_error": {}, "submissions_error": {}, "price_error": {}, "no_bars": [], "profile_error": {},
              "finnhub_calls": 0}
    done_ciks: set[str] = set()

    for i, row in enumerate(rows, start=1):
        key, ticker, cik = row["key"], row["ticker"], row["cik"]
        asof = date.fromisoformat(row["last_member"])
        if cik not in done_ciks:
            done_ciks.add(cik)
            try:
                edgar_raw.companyfacts_path(cik, facts_folder)
            except Exception as exc:  # noqa: BLE001 - named in the report
                report["facts_error"][key] = f"{type(exc).__name__}: {str(exc)[:120]}"
            try:
                edgar_raw.submissions_path(cik, subs_folder)
            except Exception as exc:  # noqa: BLE001
                report["submissions_error"][key] = f"{type(exc).__name__}: {str(exc)[:120]}"
        try:
            first = date.fromisoformat(row["first_member"])
            asofs = [asof] + [d for d in (asof - timedelta(days=15), asof - timedelta(days=45)) if d >= first]
            frame, _ = past_prices.cached_bars(
                key, bars_folder, lambda: past_prices.longest_bars(ticker, asofs, lo, hi, client)[:2])
            if frame.empty:
                report["no_bars"].append(key)
        except Exception as exc:  # noqa: BLE001
            report["price_error"][key] = f"{type(exc).__name__}: {str(exc)[:120]}"

        profile_path = profile_folder / f"{past_prices.file_stem(key)}.json"
        if not profile_path.is_file():
            asked = ticker_today.get(cik, ticker)
            try:
                profile = finnhub_client.get_company_profile(asked)
                report["finnhub_calls"] += 1
                profile_path.write_bytes(json.dumps(
                    {"key": key, "asked_ticker": asked, "name": profile.get("name"),
                     "sector": profile.get("sector")}).encode("utf-8"))
            except Exception as exc:  # noqa: BLE001
                report["profile_error"][key] = f"{type(exc).__name__}: {str(exc)[:120]}"
            time.sleep(FINNHUB_PAUSE)
        if i % 25 == 0:
            print(f"  {i}/{len(rows)}", flush=True)

    pulled_at = datetime.now(timezone.utc)
    for folder, source, query in (
            (facts_folder, "SEC EDGAR companyfacts API (data.sec.gov)",
             lambda f: f"https://data.sec.gov/api/xbrl/companyfacts/{f[:-8]}.json"),
            (subs_folder, "SEC EDGAR submissions API (data.sec.gov)",
             lambda f: f"https://data.sec.gov/submissions/{f.split('.')[0]}.json"),
            (bars_folder, "Alpaca daily bars, asof = the name's last member date (or 15 or 45 days before; longest kept), split-adjusted (engine rule)",
             lambda f: f"StockBarsRequest(asof=last_member, {lo}..{hi})"),
            (profile_folder, "Finnhub company_profile2", lambda f: "company_profile2(symbol=asked_ticker)")):
        files = sorted(p.name for p in folder.iterdir() if p.is_file() and p.name != manifest.MANIFEST)
        manifest.record(folder, source=source, pulled_at=pulled_at,
                        entries=[{"file": f, "rows": 1, "query": query(f)} for f in files])
        print(f"{folder.relative_to(RAW)}: {len(files)} files")

    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "past_members_pull.json").write_text(json.dumps(
        {"pulled_at": pulled_at.isoformat(), "n_names": len(rows), "bars_span": [lo.isoformat(), hi.isoformat()],
         **report}, indent=2), encoding="utf-8")
    print({k: (v if isinstance(v, int) else len(v)) for k, v in report.items()})
    for k in ("facts_error", "submissions_error", "price_error", "profile_error"):
        if report[k]:
            print(k, report[k])
    print("no bars:", report["no_bars"])
    guard.assert_scratch()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
