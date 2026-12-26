"""
THE ENGINE'S FACTOR FOR EACH HAND-OUT THAT GOES IN BY RULINGS CC AND GG (the owner, 26 and 27 Dec 2026), from closes already saved. No call is made and nothing is applied to
a series here. Closes on single days: no return.

THE EVENTS are the rows of returns_cc_decided.csv that go in and hand out a company, with their terms in returns_b_terms.csv. WHERE EACH CLOSE IS:
  VTRS (Pfizer)          part B's pull asked it and its check passed (returns_b_first_closes.json); the event stayed out for its day
  ILG (Starwood)         the lab's own price file, whose two answers were one series when they were pulled: a company that already traded
  ONL (Realty Income)    returns_cc_closes.json, judged by ruling CC
The factor is the engine's (split_lists.spin_off_factor). A close whose check does not pass stops the script.

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.workstreams.phase_2.returns_cc_first_closes
"""
from __future__ import annotations

import json
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULT = HERE / "results" / "returns_cc_first_closes.json"


def going_in(decided: list[dict], terms: list[dict]) -> list[dict]:
    """The terms of each event that goes in, once. An event that goes in with no terms, or with terms that say it stays out, is an error."""
    of = {(row["key"], row["day"]): row for row in terms}
    out = []
    for row in decided:
        if row["goes_in"] == "yes":
            mine = of.get((row["key"], row["day"]))
            if mine is None or mine["goes_in"] != "yes":
                raise ValueError(f"{row['key']} {row['day']}: goes in, and its terms are missing or say it stays out")
            out.append(mine)
    return out


def main() -> None:
    from research.lab import engine_pin, paths, prices, results
    from research.lab import spin_off_rules as rules
    from research.workstreams.phase_2 import returns_b_first_closes as part_b
    from research.workstreams.phase_2.returns_events import rows_of

    files = prices.default_files()
    pulled = {(one["key"], one["day"]): one["the_check"] for one in json.loads(part_b.RESULT.read_text(encoding="utf-8"))["each"]}
    judged_path = HERE / "results" / "returns_cc_closes.json"
    judged = {(one["key"], str(one["day"])[:10]): one["the_check"] for one in json.loads(judged_path.read_text(encoding="utf-8"))["each"]} if judged_path.is_file() else {}

    def check_of(row: dict) -> tuple[dict, str]:
        at, day = (row["key"], row["day"]), date.fromisoformat(row["day"])
        if at in judged:
            return judged[at], "the last calls, by ruling CC (returns_cc_closes.json)"
        if at in pulled:
            return pulled[at], "part B's pull (returns_b_first_closes.json)"
        whole = json.loads((files.first / "raw" / f"{row['symbol']}.json").read_text(encoding="utf-8"))
        if whole.get("one_series") is not True or row["kind"] != "trades":
            raise SystemExit(f"{at}: no saved answer that can be checked")
        near = [one for one in whole["rows"] if day - timedelta(days=part_b.BEFORE) <= date.fromisoformat(one[0]) <= day + timedelta(days=part_b.FIRST_AFTER)]
        return rules.already_trades(near, near, day), "the lab's file, whose two answers were one series when they were pulled"

    each = []
    for row in going_in(rows_of(HERE / "returns_cc_decided.csv"), rows_of(part_b.TERMS)):
        check, where = check_of(row)
        if not check["passes"]:
            raise SystemExit(f"{row['key']} {row['day']}: its close does not pass its check: {check['why_not']}")
        step = prices.series_step(row["key"], date.fromisoformat(row["day"]), files)
        factor = part_b.factor_of(row, step["close_as_traded_on_the_day"], check)
        each.append({"key": row["key"], "day": row["day"], "symbol": row["symbol"], "new_company": row["new_company"], "rate_after_the_day": row["rate_after_the_day"], "goes_in": row["goes_in"], "answers_from": where,
                     "the_check": check, "the_series": {**step, "the_day_before": step["the_day_before"].isoformat()}, "the_engines_spin_off_factor": factor})
        print(row["key"], row["day"], row["symbol"], "parent", step["close_as_traded_on_the_day"], "close", check["close_on_the_day"], "factor", round(factor, 6), "| the file's step", f"{step['fully_adjusted_step']:.6f}")
    print(results.write_new(RESULT, {"what_it_is": __doc__, "run": engine_pin.stamp(), "events": len(each), "each": each}, default=str).name)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        from research.lab import paths
        from research.lab0 import guard

        guard.use_scratch(paths.scratch_db())
        main()
