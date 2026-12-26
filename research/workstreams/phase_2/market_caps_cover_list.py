"""
RULING L'S LIST for the returns session: every name and report whose cover count is over 10% from its own balance sheet's, with its months, both counts, and which looks right.
It puts the method's word (results/market_caps_cover_beside.json) and what was read by hand after it (market_caps_cover_read.csv, 26 Dec 2026) in one file,
market_caps_cover_list.csv. NOTHING IS RULED HERE, and nothing in the lab reads the list.

WHY A READING BY HAND. The method said "cannot say" or "balance sheet" for 175 of the 436 lines. Most are a balance sheet tag that holds the shares issued, or a count filed
in thousands, which the method's rules, written before its run, did not tell apart. They are not changed: the readings stand beside them, each with what shows it, and each is held to the
figures of its line:
  treasury               the balance sheet's count less the report's treasury shares is within 5% of the cover's
  issued less treasury   the report's shares issued less its treasury shares are within 1% of the cover's
  scale                  the two are within 2.5% once a thousand or a million is taken out
  average                the first whole quarter's average after the cover's day is within 5% of the cover's
  between                the cover's count lies between the report's balance sheet and the next report's
  deal read              a completed deal was reported between the two days, and the month was read for the check beside the average
  cover is issued        the cover's count is the report's shares issued, within 0.1%, and the next balance sheet is within 2% of this one
  neighbours             the covers before and after and the next average are all within 2% of the balance sheet's count
  ruling J               the owner has ruled on it (26 Dec 2026)
  nothing later          no later count or average is on disk to tell by
Where the method and a reading both say the cover, the method's word stands. A line nobody read, a reading that does not hold, or one that opens no line, stops the script.

    (from the working copy's top) python -m research.workstreams.phase_2.market_caps_cover_list
"""
from __future__ import annotations

import csv
import io
import json

from research.workstreams.phase_2 import market_caps_checks as checks
from research.workstreams.phase_2 import market_caps_cover_beside as beside

READ, LIST = checks.HERE / "market_caps_cover_read.csv", checks.HERE / "market_caps_cover_list.csv"
READ_FIELDS = ("index", "key", "first_as_of", "last_as_of", "looks_right", "shown_by", "note")
FIELDS = ("index", "key", "cik", "first_as_of", "last_as_of", "months", "in_the_test_window", "form", "filed", "accession", "cover_on", "cover", "balance_sheet_on", "balance_sheet", "off_by",
          "the_method_says", "looks_right", "shown_by", "note", "ruling_j_has_it")


def near(one: float | None, two: float | None, within: float) -> bool:
    return bool(one and two and one > 0 and two > 0 and max(one / two, two / one) <= 1 + within)


def without_scale(value: float | None, beside_it: float) -> float | None:
    """A count with the thousand or the million between it and another taken out."""
    if not value:
        return value
    return value / (checks.scale_of(value / beside_it) or 1.0)


def _value(count: dict | None) -> float | None:
    return count["value"] if count else None


def holds(shown_by: str, line: dict) -> bool:
    """Whether a line's own figures bear out what a reading says shows it."""
    cover, sheet, treasury, issued = line["cover"], line["balance_sheet"], line["treasury"], line["issued"]
    average, following = _value(line["next_whole_quarters_average"]), _value(line["next_balance_sheet"])
    if shown_by == "treasury":
        return near(sheet - (treasury or 0), cover, 0.05)
    if shown_by == "issued less treasury":
        return near((issued or 0) - (treasury or 0), cover, 0.01)
    if shown_by == "scale":
        return checks.scale_of(cover / sheet) is not None and near(without_scale(sheet, cover), cover, 0.025)
    if shown_by == "average":
        return near(average, cover, 0.05)
    if shown_by == "between":
        return following is not None and sheet < cover < following
    if shown_by == "cover is issued":
        return near(without_scale(issued, cover), cover, 0.001) and near(without_scale(following, sheet), sheet, 0.02)
    if shown_by == "neighbours":
        return all(near(_value(line[name]), sheet, 0.02) for name in ("cover_before", "cover_after", "next_whole_quarters_average"))
    if shown_by == "deal read":
        return bool(line["deals_reported_between"])
    if shown_by == "ruling J":
        return line["ruling_j_has_it"]
    return shown_by == "nothing later" and average is None and following is None


def by_the_method(line: dict) -> str:
    """What decided the method's word for the cover."""
    if line["by_issued"]:
        return "its own issued and treasury shares"
    said = [name for name, count in (("the next whole quarter's average", line["next_whole_quarters_average"]), ("the next balance sheet", line["next_balance_sheet"])) if count and count["sides"]]
    return " and ".join(said)


def listed(lines: list[dict], readings: list[dict]) -> list[dict]:
    out, opened = [], set()
    for line in lines:
        first, last = line["months"][0], line["months"][-1]
        rows = [n for n, row in enumerate(readings) if (row["index"], row["key"]) == (line["index"], line["key"]) and row["first_as_of"] <= first and last <= row["last_as_of"]]
        if len(rows) > 1:
            raise SystemExit(f"{line['key']} {first}: two readings")
        opened |= set(rows)
        row, method = (readings[rows[0]] if rows else None), line["looks_right"]
        if row is None and method != beside.COVER:
            raise SystemExit(f"{line['key']} {first}: the method says {method}, and nobody read it")
        stands = row is None or (method == beside.COVER and row["looks_right"] == beside.COVER)
        if not stands and not holds(row["shown_by"], line):
            raise SystemExit(f"{line['key']} {first}: the figures do not bear out '{row['shown_by']}'")
        out.append({**{name: line[name] for name in ("index", "key", "cik", "in_the_test_window", "form", "filed", "cover_on", "balance_sheet_on", "off_by")},
                    "first_as_of": first, "last_as_of": last, "months": len(line["months"]), "accession": line["accn"], "cover": round(line["cover"]), "balance_sheet": f"{line['balance_sheet']:.15g}",
                    "the_method_says": method, "looks_right": method if stands else row["looks_right"], "shown_by": by_the_method(line) if stands else row["shown_by"], "note": "" if stands else row["note"],
                    "ruling_j_has_it": "yes" if line["ruling_j_has_it"] else ""})
    unused = [f"{row['key']} {row['first_as_of']}" for n, row in enumerate(readings) if n not in opened]
    if unused:
        raise SystemExit(f"readings that open no line: {unused}")
    return out


def made() -> list[dict]:
    return listed(json.loads(beside.RESULT.read_text(encoding="utf-8"))["found"]["over_10_percent"], checks.read_rows(READ, READ_FIELDS))


def text(rows: list[dict]) -> str:
    out = io.StringIO()
    writer = csv.DictWriter(out, FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


def main() -> None:
    from research.lab import paths
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    if LIST.exists():
        raise SystemExit(f"{LIST.name} is there already: nothing is written over it")
    rows = made()
    LIST.write_text(text(rows), encoding="utf-8", newline="\n")
    for side in (beside.COVER, beside.SHEET, beside.UNSAID):
        some = [row for row in rows if row["looks_right"] == side]
        print(side, sum(row["months"] for row in some), "months,", sum(row["in_the_test_window"] for row in some), "in the test window,", len({(row["index"], row["key"]) for row in some}), "names")


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
