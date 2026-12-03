"""
Split test (WS00-S1), cross-check: do the splits read off the raw and adjusted
closes agree with Alpaca's own list of corporate actions?

The two are different endpoints. The closes give a date and a factor per split
(research/lab0/splits.py); the corporate-actions list gives an ex-date and the
old and new share rates. Checked for today's names only, by today's ticker (the
list is keyed by symbol and has no "as of").

No price or return is used beyond the closes already saved.

Run from the repo root, after pull_split_bars.py:
    python research/workstreams/ws-00/check_splits_against_alpaca.py 2026-12-02
"""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, ".")

from research.lab0 import guard  # noqa: E402

guard.use_scratch()

import requests  # noqa: E402

from engine import config  # noqa: F401,E402
from engine import universe  # noqa: E402
from engine.data_sources import alpaca_client  # noqa: E402
from research.lab0 import splits  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pull_past_members import RAW, wide_span  # noqa: E402
from s1_split_test import load_closes  # noqa: E402

HERE = Path(__file__).resolve().parent
TYPES = {"forward_split": "forward_splits", "reverse_split": "reverse_splits"}


def listed_splits(tickers: list[str], start: date, end: date) -> list[tuple[str, date, float]]:
    key, secret = alpaca_client._require_keys()
    symbols = sorted({alpaca_client.to_alpaca(t) for t in tickers})
    out = []
    for kind, field in TYPES.items():
        for i in range(0, len(symbols), alpaca_client._CA_SYMBOLS_PER_CALL):
            params = {"symbols": ",".join(symbols[i:i + alpaca_client._CA_SYMBOLS_PER_CALL]),
                      "start": start.isoformat(), "end": end.isoformat(), "types": kind, "limit": 1000}
            while True:
                resp = requests.get(alpaca_client._CORPORATE_ACTIONS_URL, params=params, timeout=30,
                                    headers={"APCA-API-KEY-ID": key, "APCA-API-SECRET-KEY": secret})
                resp.raise_for_status()
                body = resp.json()
                for action in (body.get("corporate_actions") or {}).get(field) or []:
                    out.append((alpaca_client.from_alpaca(action["symbol"]), date.fromisoformat(action["ex_date"]),
                                float(action["new_rate"]) / float(action["old_rate"])))
                if not body.get("next_page_token"):
                    break
                params = {**params, "page_token": body["next_page_token"]}
    return out


def main(snapshot_date: str) -> int:
    lo, hi = wide_span(RAW / "prod_snapshot" / snapshot_date)
    tickers = sorted(set(universe.tickers("sp500")) | set(universe.tickers("sp400")))
    listed = listed_splits(tickers, lo, hi)
    derived = []
    for ticker in tickers:
        loaded = load_closes(ticker)
        if loaded is not None:
            derived += [(ticker, day, factor) for day, factor in splits.split_events(*loaded)]

    def matched(one, others) -> bool:
        return any(o[0] == one[0] and abs((o[1] - one[1]).days) <= 3 and abs(o[2] / one[2] - 1) < 0.02 for o in others)

    only_listed = [e for e in listed if not matched(e, derived)]
    only_derived = [e for e in derived if not matched(e, listed)]
    out = {"names": len(tickers), "span": [lo.isoformat(), hi.isoformat()],
           "listed_by_alpaca": len(listed), "read_from_closes": len(derived),
           "in_both": len(listed) - len(only_listed),
           "listed_but_not_read": [(t, d.isoformat(), round(f, 4)) for t, d, f in only_listed],
           "read_but_not_listed": [(t, d.isoformat(), round(f, 4)) for t, d, f in only_derived]}
    (HERE / "results" / "s1_splits_crosscheck.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=1))
    guard.assert_scratch()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
