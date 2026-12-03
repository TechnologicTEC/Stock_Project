"""
Survivorship, stages 3 and 4, step 1: who are the past members?

For every key that was a member of either index on a grid date and is in
neither of today's lists, find the SEC company number (CIK) its ticker pointed
to at the time, from the archived monthly copies of SEC's ticker list, and check
the company name against the change log's.

No price, score or return is read here.

Writes results/past_members_identity.json and past_members.csv (the table the
next step loads). Rows that need a human decision are settled in
past_members_overrides.csv, each with its evidence.

Run from the repo root, after membership_stage1.py and pull_ticker_history.py:
    python research/workstreams/ws-00/past_members_identity.py 2026-12-02
"""
from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, ".")

from research.lab0 import guard  # noqa: E402

guard.use_scratch()

import pandas as pd  # noqa: E402

from research.lab0 import edgar_raw, identity, manifest  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import membership_stage1 as stage1  # noqa: E402

HERE = Path(__file__).resolve().parent
RAW = stage1.RAW
PANELS = stage1.PANELS
SECOND_CLASSES = stage1.SECOND_CLASSES
FIELDS = ["key", "ticker", "cik", "sec_title", "log_name", "indexes", "first_member", "last_member",
          "n_member_dates", "status", "evidence"]


def ticker_of(key: str) -> str:
    """The ticker inside a membership key: "HR@2022-07-21" -> HR, "UA/UAA" -> UAA,
    "VSCO (NOW VSXY)" -> VSCO."""
    ticker = key.split("@")[0].split(" ")[0]
    return ticker.split("/")[-1]


def overrides() -> dict[str, dict]:
    path = HERE / "past_members_overrides.csv"
    if not path.is_file():
        return {}
    with open(path, encoding="utf-8", newline="") as handle:
        return {row["key"]: row for row in csv.DictReader(handle)}


def main(snapshot_date: str) -> int:
    history_folder = RAW / "sec_ticker_history"
    if problems := manifest.verify(history_folder):
        print("ticker-history files changed since they were recorded:", problems)
        return 1
    history = identity.load_history(history_folder)
    print(f"{len(history)} dated copies of SEC's ticker list, {history[0][0]} to {history[-1][0]}")

    todays = {name: stage1.project_list(name) for name in stage1.TARGET}
    union = todays["sp500"] | todays["sp400"]
    live = edgar_raw.ticker_map(json.loads((RAW / "edgar" / "company_tickers.json").read_text(encoding="utf-8")))
    today_by_cik = {live[t]: t for t in sorted(union) if t in live}

    wiki = RAW / "wikipedia" / snapshot_date
    pages = {"sp500": (wiki / "sp500_changes.wikitext").read_text(encoding="utf-8"),
             "sp400": (wiki / "sp400.wikitext").read_text(encoding="utf-8")}
    log_names: dict[str, str] = {}
    for name in stage1.TARGET:
        changes, _, _ = stage1.load_log(pages[name], stage1.load_aliases(name), stage1.extra_changes(name))
        for change in sorted(changes, key=lambda c: c.date):
            if change.added and change.added_name:
                log_names.setdefault(change.added, change.added_name)
            if change.removed and change.removed_name:
                log_names[change.removed] = change.removed_name

    members = pd.concat([pd.read_parquet(PANELS / f"membership_{name}.parquet") for name in stage1.TARGET])
    past = members[~members["key"].isin(union)]
    fixed = overrides()

    rows = []
    for key, group in past.groupby("key"):
        first, last = group["date"].min(), group["date"].max()
        ticker = ticker_of(key)
        row = {"key": key, "ticker": ticker, "cik": "", "sec_title": "", "log_name": log_names.get(key, ""),
               "indexes": "+".join(sorted(set(group["universe"]))), "first_member": first.isoformat(),
               "last_member": last.isoformat(), "n_member_dates": len(group), "status": "", "evidence": ""}
        found = identity.cik_at(ticker, first, last, history)
        ciks = found["ciks"]
        if key in SECOND_CLASSES:
            row["status"] = "second_class"
            row["evidence"] = "second share class of a company already in through its other class"
        elif key in fixed:
            row.update({k: fixed[key][k] for k in ("cik", "sec_title", "status", "evidence")})
        elif not ciks:
            row["status"] = "no_cik"
            row["evidence"] = f"ticker in none of the {found['copies_in_span']} copies inside its member span"
        elif len(ciks) > 1:
            row["status"] = "several_ciks"
            row["evidence"] = "; ".join(f"{c} {found['titles'][c]} ({n} copies)" for c, n in ciks.items())
        else:
            (cik, n), = ciks.items()
            row["cik"], row["sec_title"] = cik, found["titles"][cik]
            row["evidence"] = f"{n} of {found['copies_in_span']} copies inside its member span"
            if not identity.names_agree(row["log_name"], [row["sec_title"]]):
                row["status"] = "name_differs"
            else:
                row["status"] = "ok"
        if row["cik"] in today_by_cik and row["status"] in ("ok", "name_differs"):
            row["status"] = f"rename_of:{today_by_cik[row['cik']]}"
        rows.append(row)

    with open(HERE / "past_members.csv", "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    counts = Counter(r["status"].split(":")[0] for r in rows)
    print(f"{len(rows)} past-member keys: {dict(counts)}")
    for status in ("rename_of", "several_ciks", "no_cik", "name_differs"):
        for r in rows:
            if r["status"].startswith(status):
                print(f"  {r['status']:16} {r['key']:18} {r['log_name'][:34]:34} {r['first_member']}..{r['last_member']} "
                      f"{r['cik']} {r['sec_title'][:30]} | {r['evidence'][:90]}")
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "past_members_identity.json").write_text(json.dumps({
        "copies": len(history), "first_copy": history[0][0].isoformat(), "last_copy": history[-1][0].isoformat(),
        "n_keys": len(rows), "by_status": dict(counts),
        "needing_a_decision": [r for r in rows if r["status"].split(":")[0] not in ("ok", "second_class")],
    }, indent=2), encoding="utf-8")
    guard.assert_scratch()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
