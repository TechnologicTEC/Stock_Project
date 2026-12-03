"""How big is each part of a stored raw-numbers record? (feature audit, row 38)

Reads the by-hand copy of 3 Dec 2026 on this PC, never production. Counts
bytes only: no value is printed or kept. Each part is sized as compact JSON in
UTF-8, so the figures are the size of the content, not of the saved file
(whose lines carry extra escape characters).

    python research/workstreams/ws-00/raw_numbers_parts.py
"""
from research.lab0 import guard
guard.use_scratch()

import json
from pathlib import Path

COPY = Path("research/data/raw/prod_snapshot/2026-12-03/table.fundamentals_cache.jsonl")
OUT = Path("research/workstreams/ws-00/results/raw_numbers_parts.json")
KB = 1024
MB = 1024 ** 2


def size(value) -> int:
    return len(json.dumps(value, separators=(",", ":")).encode("utf-8"))


def main() -> None:
    names = 0
    part_bytes: dict[str, int] = {}
    current_values = []
    empty = 0
    with COPY.open(encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            record = row["data_json"]
            if isinstance(record, str):
                record = json.loads(record)
            names += 1
            for key, value in record.items():
                part_bytes[key] = part_bytes.get(key, 0) + size(value)
            current_values.append(len(record.get("metric") or {}))
            if not record.get("series"):
                empty += 1
    if names == 0:
        raise SystemExit("the copy holds no rows: nothing measured")

    total = sum(part_bytes.values())
    result = {
        "source": str(COPY).replace("\\", "/"),
        "what": "bytes of each top-level part of Finnhub's stored answer, as compact JSON",
        "names": names,
        "parts": sorted(part_bytes),
        "total_mb": round(total / MB, 1),
        "mean_kb_a_name": {key: round(value / names / KB, 1) for key, value in sorted(part_bytes.items())},
        "total_mb_by_part": {key: round(value / MB, 1) for key, value in sorted(part_bytes.items())},
        "history_block_share_pct": round(100 * part_bytes.get("series", 0) / total, 1),
        "metric_keys_a_name_median": sorted(current_values)[len(current_values) // 2],
        "names_with_no_history_block": empty,
    }

    OUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    guard.assert_scratch()
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
