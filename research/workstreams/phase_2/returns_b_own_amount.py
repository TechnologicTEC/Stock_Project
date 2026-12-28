"""
TWO THINGS MEASURED AND LEFT, on the files on disk, for part B of the returns (26 Dec 2026). No call, no change.

  ruling V    "Kellogg, MDU and W. P. Carey are measured on the files on disk, and put right only if they are over 1 point off." The lab's day carries Alpaca's own amount.
              Where the new company's close is on disk, a holder's day is worked out from it and the typed rate. Where it is not, what is said is how far that close would have
              to be from the price Alpaca's amount implies for the day to be 1 point off
  other keys  FBHS, Fortune Brands' key until 14 Dec 2022, has bars across the day of FBIN's ruling and lacks it: what of its own it touches

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.returns_b_own_amount
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULT = HERE / "results" / "returns_b_own_amount.json"
# key, day, the new company, its rate a share on Alpaca's typed list
ASKED = (("K", "2023-10-02", "KLG", 0.25), ("MDU", "2023-06-01", "KNF", 0.25), ("WPC", "2023-11-02", "NLOP", 0.066666667))
POINT = 0.01


def measured(before: float, close: float, step: float, rate: float, new_close: float | None) -> dict:
    """The lab's day, a holder's where the new company's close is known, and what the vendor's amount implies for one new share."""
    amount = before * (1 - 1 / step)
    out = {"the_labs_day": step * close / before - 1, "the_vendors_price_of_one_new_share": amount / rate, "one_point_is_this_much_of_a_new_share": POINT * before / rate}
    if new_close is not None:
        out |= {"a_holders_day": (close + rate * new_close) / before - 1}
        out |= {"gap": out["the_labs_day"] - out["a_holders_day"], "over_one_point": abs(out["the_labs_day"] - out["a_holders_day"]) > POINT}
    return {name: value if isinstance(value, bool) else round(value, 4) for name, value in out.items()}


def main() -> None:
    from research.lab import engine_pin, paths, prices, results, run_settings
    from research.lab0 import guard
    from research.workstreams.phase_2.returns_events import touched

    guard.use_scratch(paths.scratch_db())
    files, spin_offs = prices.default_files(), []
    for key, day, symbol, rate in ASKED:
        step = prices.series_step(key, date.fromisoformat(day), files)
        path = files.first / "raw" / f"{symbol}.json"
        close = next((row[1] for row in json.loads(path.read_text(encoding="utf-8"))["rows"] if row[0] == day), None) if path.is_file() else None
        spin_offs.append({"key": key, "day": day, "new_company": symbol, "typed_rate": rate, "its_close_on_disk": close,
                          **measured(step["close_as_traded_the_day_before"], step["close_as_traded_on_the_day"], step["fully_adjusted_step"], rate, close)})
    other, day = {}, date(2022, 12, 15)
    for index in ("sp500", "sp400"):
        own = run_settings.for_index(index)
        place = {one: at for at, one in enumerate(own.days)}
        months = [month for month in own.months if "FBHS" in own.members[month.label] and month.entry in place]
        other[index] = {"member_months": len(months), "last": months[-1].label if months else None, **(touched(day, [one.as_of for one in months], [one.entry for one in months], place, own.days) if months else {})}
    out = {"what_it_is": __doc__, "run": engine_pin.stamp(), "spin_offs": spin_offs, "FBHS": other}
    print(spin_offs, other)
    print(results.write_new(RESULT, out, default=str).name)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
