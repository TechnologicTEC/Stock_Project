"""Two scans of every saved price series (plan task 2.8). First run inline on
4 Dec 2026, when they found that VAL's file held three companies' bars and
today's DD file held Dow Chemical's. Saved here so they are run again after
every pull.

  1. GAPS. A stretch of more than 30 days with no traded bar, starting before
     September 2021. A ticker that passed to another company, and a bankruptcy
     whose shares stopped and later traded again, both look like this.
  2. THE SAME BARS IN TWO FILES. Pairs of files that hold the same bar (day,
     close and volume) on 20 days or more. One company's history filed under
     another name looks like this.

Both folders are read: the first pull (phase1_2016) and the earlier-ticker
pull (phase1_2016_earlier, named here as "KEY (earlier, asked XXX)").

DATES, VOLUMES AND SAME-DAY COMPARISONS ONLY. No two days' closes are compared,
so no price change and no return is read.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/scan_series.py
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab import paths  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

import csv  # noqa: E402
import json  # noqa: E402
from datetime import date  # noqa: E402
from pathlib import Path  # noqa: E402

from research.lab import engine_pin, series  # noqa: E402
from research.lab0 import manifest  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "scan_series.json"
GAP_DAYS = 30
BEFORE = date(2021, 9, 1)
SAME_BARS_AT_LEAST = 20


def read(folder: Path, label) -> dict[str, dict]:
    files = {}
    for path in sorted(folder.glob("*.json")):
        if path.name == manifest.MANIFEST:
            continue
        payload = json.loads(path.read_text(encoding="utf-8"))
        rows = list(payload["rows"]) + list(payload.get("other_rows", []))
        files[label(payload)] = {d: (c, v) for d, c, v in rows if v and v > 0}
    return files


def ruled_keys() -> set[str]:
    keys = set()
    for name in ("series_rulings.csv", "price_pieces.csv"):
        path = HERE / name
        if path.is_file():
            with open(path, encoding="utf-8", newline="") as handle:
                keys |= {row["key"] for row in csv.DictReader(handle)}
    return keys


def main() -> int:
    files = read(paths.must_exist(paths.raw("alpaca", "phase1_2016", "raw")), lambda p: p["key"])
    n_first = len(files)
    files.update(read(paths.must_exist(paths.raw("alpaca", "phase1_2016_earlier", "raw")),
                      lambda p: f"{p['key']} (earlier, asked {p['symbol']})"))
    ruled = ruled_keys()

    gaps = {}
    for name, bars in files.items():
        found = series.gaps(sorted(date.fromisoformat(d) for d in bars), longer_than_days=GAP_DAYS, starting_before=BEFORE)
        if found:
            gaps[name] = {"has_a_ruling": name.split(" ")[0] in ruled, "gaps": found}
    pairs = series.files_sharing_bars(files, at_least=SAME_BARS_AT_LEAST)
    for pair in pairs:
        pair["has_a_ruling"] = pair["one"].split(" ")[0] in ruled or pair["other"].split(" ")[0] in ruled

    out = {"run": engine_pin.stamp(), "files": {"first_pull": n_first, "earlier_pull": len(files) - n_first},
           "gap_rule": f"more than {GAP_DAYS} days with no traded bar, starting before {BEFORE}",
           "names_with_a_gap": len(gaps), "gaps": gaps,
           "same_bars_rule": f"the same day, close and volume on {SAME_BARS_AT_LEAST} days or more",
           "pairs_with_the_same_bars": len(pairs), "pairs": pairs}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    from research.lab import results  # noqa: E402  (the one door for a result file: it never writes over an earlier run)
    results.write_new(OUT, out)
    guard.assert_scratch(paths.scratch_db())

    print(f"files read: {n_first} from the first pull, {len(files) - n_first} from the earlier-ticker pull")
    print(f"\nnames with a gap over {GAP_DAYS} days before {BEFORE}: {len(gaps)}")
    for name, got in sorted(gaps.items()):
        text = "; ".join(f"{g['last_bar_before']} to {g['first_bar_after']} ({g['days']} days)" for g in got["gaps"])
        print(f"   {name:34s} {'ruled' if got['has_a_ruling'] else 'NO RULING':9s} {text}")
    print(f"\npairs of files with the same bars on {SAME_BARS_AT_LEAST} days or more: {len(pairs)}")
    for pair in pairs:
        print(f"   {pair['one']:34s} = {pair['other']:34s} {pair['same']:5d} days {pair['first_same']} to {pair['last_same']} "
              f"{'ruled' if pair['has_a_ruling'] else 'NO RULING'}")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
