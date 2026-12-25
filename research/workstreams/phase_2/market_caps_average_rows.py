"""
The months outside the band of the check beside the quarter's average, as they were read on 26 Dec 2026 (the owner's ruling F), written into market_caps_average_read.csv. It
takes what the check asked to have read (results/market_caps_check_average_build6_to_read.json, `to_read`: a line for each count of a name) and writes a row where the
line is settled. NOTHING IS LET THROUGH BY A RULE ALONE: every line was looked at, and what settles it is one of these.

  by the next average   the count is within 0.9 to 1.1 of the first quarter's average that begins after the day it describes (or a thousand times that, where the average is
                        filed in thousands). The average beside it was simply older than the count. The filing is the one that holds that next average
  by hand               BY_HAND: the lines the next average does not settle, each with its filing and what it says
  left                  LEFT: the lines where the lab's figure is wrong, or where it cannot be shown to be right. No row is written: they wait for the owner (ruling H)

A line that is none of the three stops the script. It writes over nothing: the record has to be empty.

    (from the working copy's top) python -m research.workstreams.phase_2.market_caps_average_rows
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

from research.workstreams.phase_2.market_caps_checks import AVERAGE_FIELDS, AVERAGE_READ, HERE

ASKED = HERE / "results" / "market_caps_check_average_build6_to_read.json"
SETTLED = (0.9, 1.1)
OLDER, SCALE = "the average is older than the count", "the average is filed at another scale"
# {(name, first as-of day): why no row is written}
LEFT = {
    ("CPAY", "2018-11-30"): "the cover gives the shares issued, 122,850,784; the balance sheet of the same report has 88,648,486 outstanding",
    ("GXO", "2023-05-31"): "the cover gives 181,072,412; the balance sheet of the same report has 118,889,000",
    ("JBHT", "2021-02-26"): "the cover gives 83,657,096; the balance sheet of the same report has 105,653,644",
    ("RGA", "2020-05-29"): "the balance sheet's count is the shares issued, 79,137,758, with no treasury shares, where the report before has 16,481,656 of them",
    ("PCG", "2023-07-31"): "the cover counts 477.7 million shares that the balance sheet of the same report does not",
    ("PCG", "2025-02-28"): "the same",
    ("PR", "2023-09-29"): "the cover's count and the balance sheet's are not of the same shares, and the table goes from one to the other",
    ("PR", "2024-02-29"): "the same: the balance sheet's count, 540,789,758, between covers of 565,955,410 and 769,949,894",
    ("PR", "2024-05-31"): "the same",
    ("PR", "2024-08-30"): "the same",
    ("AA", "2024-10-31"): "the count is of 29 Apr 2024, from before the deal reported on 1 Aug 2024, which had no S-4",
}
ONLY_TO = {("CZR", "2020-08-31"): ("2020-09-30", 2)}               # the third month, 30 Oct 2020, is left: the next cover, of that day, is 1.295 times this count
# {(name, first as-of day): (cause, form, filed, accession, evidence)}
AMCOR = "The average is filed as {}, and the same company's cover counts and its earnings per share give the lab's figure."
BY_HAND = {
    ("AMCR", "2025-11-28"): (SCALE, "10-Q", "2025-11-06", None, AMCOR.format("10,000,000") + " Issued on the balance sheet: 2,308,000,000, 4,000,000 of them in treasury."),
    ("AMCR", "2026-02-27"): (SCALE, "10-Q", "2026-02-04", None, AMCOR.format("1,600,000") + " Issued on the balance sheet: 462,100,000."),
    ("AMCR", "2026-05-29"): (SCALE, "10-Q", "2026-05-07", None, AMCOR.format("1,500,000") + " Issued on the balance sheet: 462,300,000."),
    ("AMCR", "2026-08-31"): (SCALE, "10-K", "2026-08-14", None, AMCOR.format("1,500,000") + " Issued on the balance sheet: 462,300,000."),
    ("AMCR", "2026-11-30"): (SCALE, "10-Q", "2026-11-05", None, AMCOR.format("1,500,000") + " Issued on the balance sheet: 462,300,000."),
    ("COHR", "2020-05-29"): (SCALE, "10-Q", "2020-05-11", "0000820318-20-000006", "The quarter's average and its net income are both filed in thousands, so the earnings cannot tell. The covers before and after are 91,059,636 and 103,668,355."),
    ("COHR", "2020-08-31"): (SCALE, "10-K", "2020-08-26", "0000820318-20-000023", "The same average, filed in thousands. The cover after this one is 103,726,262."),
    ("CZR", "2020-08-31"): (OLDER, "10-Q", "2020-08-06", "0001590895-20-000007", "The cover of 31 Jul 2020, 160,833,608, is after the deal reported on 21 Jul 2020 and before the next sale of shares. Right for its day and to 30 Sep 2020."),
    ("LITE", "2026-08-31"): (OLDER, "10-K", "2026-08-17", None, "The balance sheet of the same report, 27 Jun 2026: 88,600,000. The next cover: 90,700,000."),
    ("LOPE", "2022-02-28"): (OLDER, "10-Q", "2022-05-04", "0001558370-22-007041", "The company was buying its shares back: 43,054,000 on 30 Sep, 37,722,000 on 31 Dec 2021, 35,326,730 on this cover, 33,278,000 on 31 Mar 2022."),
    ("OMC", "2026-02-27"): (OLDER, "10-K", "2026-02-20", "0000029989-26-000006", "The balance sheet of the same report, 31 Dec 2025, after the deal reported on 26 Nov: 313,100,000. The covers after it fall: 285,006,196 and 274,345,967."),
    ("RYN", "2026-02-27"): (OLDER, "10-Q", "2026-05-08", "0000052827-26-000078", "The balance sheet of 31 Mar 2026, after the deal reported on 2 Feb 2026: 301,675,323."),
    ("SWKS", "2026-11-30"): (OLDER, "8-K", "2026-10-05", "0001104659-26-113538", "The deal was reported as completed on 5 Oct 2026 (item 2.01), after an S-4. The cover of 4 Nov 2026, 234,854,620, is after it; the balance sheet of 2 Oct, 149,100,000, before."),
    ("WAT", "2026-02-27"): (OLDER, "10-Q", "2026-05-12", "0001193125-26-219487", "The balance sheet of 4 Apr 2026, after the deal reported on 9 Feb 2026: 98,166,000. (The next whole quarter's average is filed a thousand times too large.)"),
    ("WAB", "2019-05-31"): (OLDER, "10-Q", "2019-05-09", "0001628280-19-006382", "The balance sheet of the same report, 31 Mar 2019: 162,817,600, as on the cover. More shares came later: 188,155,130 on the cover of 29 Jul."),
}


def row_of(line: dict) -> dict | None:
    """The row a line gives, or None where it is left for the owner."""
    at = (line["key"], line["first_as_of"])
    if at in LEFT:
        return None
    row = {name: line[name] for name in ("index", "key", "cik", "first_as_of", "last_as_of", "months", "ratio_from", "ratio_to")}
    if at in ONLY_TO:
        row["last_as_of"], row["months"] = ONLY_TO[at]
    if at in BY_HAND:
        cause, form, filed, accession, evidence = BY_HAND[at]
        filing = line["count_filing"]
        if accession is None and (filing["form"], filing["filed"]) != (form, filed):
            raise SystemExit(f"{at}: the count's own filing is {filing['form']} of {filing['filed']}, not {form} of {filed}")
        return {**row, "cause": cause, "form": form, "filed": filed, "accession": accession or filing["accn"], "evidence": evidence}
    after = line["first_whole_quarter_after_the_count"]
    over = next((after["the_count_over_it"] / scale for scale in (1, 1e3) if SETTLED[0] <= after["the_count_over_it"] / scale <= SETTLED[1]), None) if after else None
    if over is None:
        raise SystemExit(f"{at}: neither settled by the next average, nor read by hand, nor left")
    filing, reported = after["filing"], line["deals_reported_from_the_averages_quarter_to_the_count"]
    evidence = (f"The count of {line['count_on']} is {over:.3f} times the average of the quarter to {after['ends']}, the first that begins after it. "
                + (f"A completed deal was reported on {reported[-1]}." if reported else "No completed deal was reported between: shares were issued, or bought back."))
    return {**row, "cause": SCALE + ", and older than the count" if line["ratio_from"] > 100 else OLDER, "form": filing["form"], "filed": filing["filed"], "accession": filing["accn"], "evidence": evidence}


def main() -> None:
    with open(AVERAGE_READ, encoding="utf-8", newline="") as handle:
        if list(csv.DictReader(handle)):
            raise SystemExit(f"{AVERAGE_READ.name} holds rows already: nothing is written over them")
    lines = json.loads(ASKED.read_text(encoding="utf-8"))["found"]["to_read"]
    rows = [row for line in lines if (row := row_of(line)) is not None]
    named = {(line["key"], line["first_as_of"]) for line in lines}
    unused = [at for at in (*LEFT, *BY_HAND, *ONLY_TO) if at not in named]
    if unused:
        raise SystemExit(f"named here and not asked for by the check: {unused}")
    with open(AVERAGE_READ, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, AVERAGE_FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(len(lines), "lines of", sum(line["months"] for line in lines), "member months;", len(rows), "rows let through", sum(row["months"] for row in rows), "of them")


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
