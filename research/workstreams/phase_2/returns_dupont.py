"""
DUPONT, 1 FEB 2021: DOES THE UNIVERSE TABLE'S SHARE COUNT FOLLOW THE 197,410,113 SHARES TAKEN IN BY THE EXCHANGE OFFER, AND FROM WHICH MONTH? (The owner, 27 Dec 2026: on the
files on disk alone; "Change nothing. If any member month is over 10% off, list it for a ruling.") The review read the offer in the filing and did not look at the count.

For each member month as of October 2020 to September 2021, the table's count beside the count that is right for the as-of day: of the company's own filed counts (the cover
and the balance sheet, SEC's facts on disk), the one that describes the day nearest the as-of day on the same side of 1 Feb 2021, WHENEVER IT WAS FILED. So a table that
still used an old cover after the offer would show. It is a check of the count and not a rule for making one: it reads what was filed later.

No call, no price, no return. The table is not touched.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.returns_dupont
"""
from __future__ import annotations

from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULT = HERE / "results" / "returns_dupont.json"
KEY, CIK, DAY, TAKEN_IN, OVER = "DD", "0001666700", date(2021, 2, 1), 197_410_113, 0.10
SPAN = (date(2020, 10, 1), date(2021, 9, 30))


def right_for(as_of: date, counts: list[tuple[date, float]], day: date = DAY) -> tuple[date, float]:
    """The filed count that describes the day nearest the as-of day, among those on its side of the offer's day."""
    return min((one for one in counts if (one[0] >= day) == (as_of >= day)), key=lambda one: (abs((one[0] - as_of).days), one[0]))


def main() -> None:
    from research.lab import engine_pin, paths, results
    from research.lab0 import edgar_raw, guard
    from research.workstreams.phase_2.market_caps_deals import table_rows

    guard.use_scratch(paths.scratch_db())
    facts = edgar_raw.read_json(paths.raw("edgar", "companyfacts") / f"CIK{CIK}.json.gz")["facts"]
    counts = sorted({(date.fromisoformat(row["end"]), float(row["val"])) for space, tag in (("dei", "EntityCommonStockSharesOutstanding"), ("us-gaap", "CommonStockSharesIssued"))
                     for row in facts[space][tag]["units"]["shares"] if "2020-01-01" <= row["end"] <= "2022-03-31"})
    each = []
    for index in ("sp500", "sp400"):
        for row in table_rows(index):
            if row["ticker"] == KEY and SPAN[0] <= row["date"] <= SPAN[1]:
                on, right = right_for(row["date"], counts)
                each.append({"index": index, "month": row["month"], "as_of": row["date"], "the_tables_count": row["shares"], "it_describes": row["share_count_on"], "right_for_the_day": right, "which_describes": on, "off": round(row["shares"] / right - 1, 4)})
    after = [one for one in each if one["as_of"] >= DAY]
    drop = each[[one["as_of"] >= DAY for one in each].index(True) - 1]["the_tables_count"] - after[0]["the_tables_count"]
    out = {"what_it_is": __doc__, "run": engine_pin.stamp(), "taken_in": TAKEN_IN, "the_first_month_as_of_after_the_offer": after[0], "the_tables_count_falls_by": drop, "over_10_percent_off": [one for one in each if abs(one["off"]) > OVER], "each": each}
    for one in each:
        print(one["index"], one["month"], one["as_of"], f"{one['the_tables_count']:,.0f} of {one['it_describes']} | right {one['right_for_the_day']:,.0f} of {one['which_describes']} | off {one['off']:+.2%}")
    print("falls by", f"{drop:,.0f}", "| over 10%:", out["over_10_percent_off"])
    print(results.write_new(RESULT, out, default=str).name)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
