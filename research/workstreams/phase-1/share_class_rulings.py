"""The owner's ruling on names with more than one class of share (5 Dec 2026),
written out name by name as share_class_rulings.csv from the measurement
(results/share_classes_cover.json):

  add the classes up   only for a name whose classes' cover-page counts add
                       up to its own average share count (within 10%, as
                       measured on its newest report)
  by hand              Berkshire Hathaway and Visa: from the conversion
                       ratios in their own filings, each cited below
  no market cap        the other 16 whose classes do not add up or cannot be
                       tested: listed, and left with no market cap
  not a class matter   a name with one count on its cover, or none found:
                       not settled by this ruling, listed

No call is made. Nothing is computed with these yet: the per-class counts of
every report are not on disk (the pull is costed in CHANGELOG.md, not made).

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/share_class_rulings.py
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, ".")

from research.lab import paths  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

HERE = Path(__file__).resolve().parent
TABLE = HERE / "share_class_rulings.csv"
BY_HAND = {
    "BRK-B": ("by hand: shares in class B terms = class A x 1,500 + class B",
              "Its quarterly report filed 2026-11-09 (0001193125-26-452412): 'Each share of Class A common stock is convertible, at "
              "the option of the holder, into 1,500 shares of Class B common stock. Class B common stock is not convertible into "
              "Class A common stock. On an equivalent Class A common stock basis, there were 1,418,900 shares outstanding as of "
              "September 30, 2026'. The key BRK-B is priced on the class B share, so the count is put in class B terms. Check on "
              "that report's cover: 480,476 x 1,500 + 1,403,805,594 = 2,124,519,594 class B, which is 1,416,346 class A."),
    "V": ("by hand: class A as converted = class A + each other common class x that report's own conversion rate",
          "Its quarterly report filed 2026-07-29 (0001403161-26-000104), Note 11, 'As-converted class A common stock', gives the "
          "'Conversion Rate Into Class A Common Stock' at 30 June 2026: class B-1 1.5445, class B-2 1.5014, class B-3 1.4953, "
          "class C 4.0000. THE RATES CHANGE: the same table gives 1.5549 for class B-1 at 30 September 2025. So each report's own "
          "rates must be used, never one rate for all dates. FOR THE OWNER: the company's own as-converted total (1,880 million) also "
          "counts three series of preferred stock (about 10 million as converted, at rates of 100.0000, 0.5830 and 0.7140); the "
          "common classes alone come to about 1,870 million. Whether the preferred is in the count is not decided here."),
}


def main() -> int:
    saved = json.loads((HERE / "results" / "share_classes_cover.json").read_text(encoding="utf-8"))
    rows = []
    for row in sorted(saved["rows"], key=lambda r: r["key"]):
        classes = "; ".join(f"{c['class']} {c['shares']:,.0f}" for c in row.get("counts", []))
        if row["key"] in BY_HAND:
            ruling, evidence = BY_HAND[row["key"]]
        elif row["read"] == "more than one class; the classes add up to the average":
            ruling, evidence = "add the classes up", f"sum over its average count {row['sum_over_average']} on its newest report"
        elif row["read"].startswith("more than one class"):
            ruling = "no market cap"
            evidence = ("its classes do not add up to its average count: " + str(row["sum_over_average"])
                        if row["sum_over_average"] is not None else "more than one class and no average count to test the sum against")
        else:
            ruling, evidence = "not a class matter: not settled", row["read"]
        rows.append([row["key"], row["cik"], ruling, row["name_months_without_a_count"], row["report"], classes, evidence])
    with open(TABLE, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["key", "cik", "ruling", "name_months_without_a_count", "report_read", "classes_on_its_cover", "evidence"])
        writer.writerows(rows)
    guard.assert_scratch(paths.scratch_db())
    counts: dict[str, list[str]] = {}
    for row in rows:
        counts.setdefault(row[2].split(":")[0], []).append(row[0])
    for ruling, keys in counts.items():
        print(f"{len(keys):3d}  {ruling}: {keys if len(keys) <= 20 else keys[:20] + ['...']}")
    print(f"wrote {TABLE.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
