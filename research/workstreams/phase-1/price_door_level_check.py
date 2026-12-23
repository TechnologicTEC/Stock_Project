"""Does the price-series door put each event's adjusted closes where the closes
as traded say they belong? (the owner, 7 Dec 2026: "Test each kind of fix on one
real event, against the as-traded closes: after the fix, the adjusted close
the day before must equal the as-traded close times the right factor. Before
September 2021, compare levels only, no returns.")

LEVELS ONLY. NO RETURN IS COMPUTED. Two series are compared on the SAME day
(an adjusted close against the close as traded), on two days. Every event
here is dated before September 2021.

THE RULE, written and committed before this script read a close.

It is run on EVERY row of split_list_fixes.csv whose price series is changed
(21 of the 45 rows), not on one row a kind, and is reported by kind.

For a row on day E, in the price file that holds E, with B the name's last
own traded day before E:

  1. A ROW WITH A MULTIPLIER (spin-off factor; split 1/3 and spin-off factor;
     remove; split 2). After the fix,

         the split-adjusted close of B   must equal
         (the close as traded on B) x (the right factor)
                                    x (the split-adjusted close of E / the close as traded on E)

     The last term is every LATER split in the file, read on E itself. The
     right factor is stated here by kind, apart from the door's own code:
       spin-off factor                 the engine's spin-off factor for the day
                                       (results/spin_off_first_closes.json)
       split 1/3 and spin-off factor   3 x the engine's factor: a close before
                                       a one-for-three reverse split is three
                                       times the close as traded
       remove                          1: the close as traded
       split 2                         1/2
     "EQUAL" means within what rounding each of the four closes to a cent
     allows (each may be off by half a cent), worked out for the row, and no
     wider.
     ALSO: every close on or after E is unchanged, and every close before E is
     multiplied by the one figure.

  2. THE FULLY ADJUSTED FILE (the one returns are read from; the door changes
     it by the same multiplier). The same comparison is made on it and
     reported. Known before the run: a cash dividend that goes ex on E itself
     scales the closes before E in that file too and is not in the last term,
     so a row can differ there for an honest reason. Any row that differs
     beyond rounding is LISTED with the factor it implies and brought to
     the owner. It does not pass in silence, and it is not explained away here.

  3. A "NO RETURN ACROSS" ROW. No close is changed, in either file; and the
     name's stretches (research.lab.prices.stretches_for) hold one that ends
     on B with "no return across" and the ruling's reason, and one that
     starts on E.

  3b. A "GONE" ROW (ADDED 8 DEC 2026, before the check was run again: the kind
     was made that morning for Civitas, after this check's one run of 7 Dec,
     and the script stopped on it with an error). It is a cut like 3 and is
     held to the same: no close is changed, in either file; the name's
     stretches hold one that ends on B, as "gone", with the ruling's
     reason, and one that starts on E.

  4. A row whose day E is the first own bar of its file has no B: listed,
     nothing to compare.

  4b. A ROW THE DOOR PASSES OVER (ADDED 8 DEC 2026, before the check was run
     again; the script stopped on it with an error). A row dated on a traded
     day of the key's file that the rulings say is NOT the key's own is
     about another company's bars under the ticker, and the door does not
     act on it (research.lab.prices._fixes_for: Smurfit Westrock's key holds
     WestRock's spin-off of May 2016, and SW was cut at 8 July 2024 on the
     night of 7 Dec, after this check's one run). Listed; nothing to
     compare. A row on one of the key's OWN days that the door does not act
     on is a failure.

RUN AGAIN ON 8 DEC 2026 after 15 spin-off rows took the engine's factor
(the owner: "wherever a first close is cited and pulled, the engine's factor is
used"): 35 of the 48 rows now change a series (first written here as 36;
counted by the run: 35). The first run's result is
results/price_door_level_check_run1.json.

RUN A THIRD TIME ON THE NIGHT OF 8 DEC 2026, after seven more rows took the
engine's factor (CUZ, XRX, MET, DD, DWDP, AIV and DELL; the owner: "Wherever terms
and a close are cited and checked, the engine's factor is used, whatever the
gap", and his changed rule for bars before the listed day). The rule is
unchanged: they are "spin-off factor" rows, held to 1. The second run's
result is results/price_door_level_check_run2.json. DELL's day, 2 November
2021, is the one event here dated after August 2021; levels only, as for
every row.

  5. A DIVIDEND ALPACA'S LIST HOLDS TWICE (ADDED ON THE NIGHT OF 8 DEC 2026,
     before the check is run on such a row; the owner: "where Alpaca's list holds
     one dividend twice, take it out once ... then run the level check
     again"). For every row of dividends_listed_twice.csv ruled "take out
     once", on its ex-day E with B the name's last own traded day before it,
     the door's own stretches (research.lab.prices.stretches_for) are read
     WITH the table and WITHOUT it:
       a. every fully adjusted close from E on is the same with and without;
       b. every fully adjusted close before E IN THE FILE THAT HOLDS THE
          EX-DAY is the one without times the multipliers of every fixed
          ex-day of the name after that close in that file (a name can have
          several), and nothing else; the closes of an EARLIER FILE of the
          name are the same with and without.
          (THE WORDS OF b WERE CORRECTED ON 10 DEC 2026, on the owner's word:
          "correct the rule's words to 'in the file that holds the ex-day',
          recorded as a correction of the check's wording, not of the
          door." As the lead wrote it on 8 Dec it read "every fully
          adjusted close before E is the one without times the multipliers
          of every fixed ex-day of the name after that close", which does
          not allow for a name with two price files. The door has changed
          only the file that holds a day since 7 Dec: each file's closes
          sit on their own base and a return crosses a join by its link.
          The fourth run failed on this one part for one row, Linde's, the
          only fixed name with two files. THE DOOR IS NOT CHANGED.)
       c. after the fix the step the series carries on E, (close as traded /
          fully adjusted close) on B over the same on E, is ONCE (the close
          as traded on B over that close less the rate), within what
          rounding each of the four closes to half a cent allows
          (research.lab.double_dividends.allowed), and no wider;
          (THE WORDS OF c WERE CORRECTED ON 12 DEC 2026, on the owner's word:
          "rule 5c holds a row fixed by my ruling to the fit recorded with
          that ruling. SVC's row stays. ... record both as corrections of
          the check's words, not of the door." A ROW FIXED BY HIS RULING
          and not by the rule is held to THE FIT RECORDED WITH THAT RULING,
          not to rounding: it passes when its gap from ONCE, read to four
          decimal places of a percent as it was recorded, is no more than
          the recorded figure. The rows are named in FIXED_BY_HIS_RULING,
          each with its fit and where it was recorded. There is one: SVC,
          26 July 2019, off ONCE by 0.0554% where rounding allows 0.0518%
          (research/CHANGELOG.md, 11 Dec 2026, "THE FIX OF SVC BY HIS
          RULING"). The ninth and tenth runs failed on this one row, for
          the reason written before the ninth. Every other row is held to
          rounding, as before. THE DOOR IS NOT CHANGED.)
       d. the split-adjusted closes are the same with and without: they
          carry no dividend.
     A row that fails any of the four is a failure. KNOWN BEFORE THE RUN,
     from the check that made the table (results/double_dividend_check.json):
     for three rows (Aimco twice, Nabors) the adjusted closes are a few
     dollars or less, so what rounding allows under c is wide (0.8% to 2.4%).
     The fourth run. The third run's result is
     results/price_door_level_check_run3.json.

RUN A FIFTH TIME ON 10 DEC 2026, with rule 5b in its corrected words and
nothing else changed, after a count from days confirmed that nothing the lab
reads crosses from one of Linde's two files to the other over the ex-day
(linde_two_files_count.py). The fourth run's result is
results/price_door_level_check_run4.json.

  6. A SPIN-OFF THAT NO LIST HOLDS (ADDED ON 10 DEC 2026, before the check is
     run on such a row; the owner, of Varex and DT Midstream: "the engine's factor
     goes into both series, and the step in Alpaca's own adjusted series is
     taken out. Count what moves, record it under WS00-H2016, build, level
     check."). For every row of spin_offs_in_no_list.csv ruled "spin-off
     factor", on its day E with B the name's last own traded day before it,
     the door's own stretches (research.lab.prices.stretches_for) are read
     WITH the table and WITHOUT it, in the split-adjusted closes and in the
     fully adjusted closes:
       a. every close from E on is the same with and without;
       b. every close before E in the file that holds E is the one without
          times ONE figure, and the closes of another file of the name are
          the same with and without;
       c. after the fix the close of B equals
              (the close as traded on B) x (the engine's spin-off factor)
                                         x (the adjusted close of E / the close as traded on E)
          in both kinds of closes, within what rounding the four closes to
          half a cent allows (rule 1's allowance), and no wider. The engine's
          factor is read from results/spin_off_no_list_first_closes.json,
          apart from the door's own code. For the fully adjusted closes this
          can hold only where no cash dividend of the parent goes ex on E:
          the two rows have none (results/no_list_moves_count.json);
       d. without the table the split-adjusted file carries no step on E:
          its close of B is (the close as traded on B) x (its close of E /
          the close as traded on E), within the same rounding.
     A row ruled "as is" (Technip Energies): no close is changed, in either
     kind of closes.
     A row that fails any part is a failure. The sixth run. The fifth run's
     result is results/price_door_level_check_run5.json.
     (THE WORDS OF a, b AND c WERE CORRECTED ON 12 DEC 2026, on the owner's
     word: "Correct the level check's wording, as with Linde: rule 6 for a
     name with more than one day ... record both as corrections of the
     check's words, not of the door." As written on 10 Dec they are for a
     name with ONE day in the table. GE has more than one (4 January 2023
     and 2 April 2024, added on 11 Dec), and the tenth run failed on its two
     rows: the closes from its first day on are changed by its second day's
     row, and the closes before its first day carry two figures. The
     arithmetic of that run showed the door does what two rows ask. FOR A
     NAME WITH ANY NUMBER OF DAYS:
       a. every close from the name's LAST day in the table on is the same
          with and without;
       b. every close in the file that holds E is the one without times the
          door's multipliers of every day of the name's in the table after
          that close in that file, and nothing else; the closes of another
          file of the name are the same with and without;
       c. after the fix the close of B equals
              (the close as traded on B) x (the engine's spin-off factor)
                                         x (the adjusted close of E WITH the table / the close as traded on E)
          so that the name's later days in the table sit in the last term,
          as every later split does. The allowance is rule 1's, with the
          rounding of the adjusted close of E carried through the later
          days' multipliers.
     For a name with one day these are the words of 10 Dec. d is as it
     was. THE DOOR IS NOT CHANGED.)

  7. ANOTHER COMPANY'S DIVIDEND IN THE SERIES (ADDED ON 11 DEC 2026, before
     the check is run on such a row; the owner: "If confirmed, take the other
     company's dividends out of the adjusted series as the doubled dividends
     were, recorded first, then the level check."). For every row of
     dividends_of_another_company.csv, on its day E with B the name's last
     own traded day before it, the door's own stretches
     (research.lab.prices.stretches_for) are read WITH the table and WITHOUT
     it:
       a. every fully adjusted close from the name's last day in the table
          on is the same with and without;
       b. every fully adjusted close IN THE FILE THAT HOLDS E is the one
          without times the steps of every day of the name's in the table
          after that close in that file, and nothing else; the closes of
          another file of the name are the same with and without;
       c. after the fix the series carries NO step on E: (close as traded /
          fully adjusted close) on B over the same on E is 1, within what
          rounding each of the four closes to half a cent allows
          (research.lab.double_dividends.allowed), and no wider. The
          company whose series this is paid nothing that day;
       d. the split-adjusted closes are the same with and without: they
          carry no dividend.
     A row that fails any of the four is a failure. The step each row's day
     carried before the fix is shown beside it. The eighth run. The seventh
     run's result is results/price_door_level_check_run7.json.

RUN AN ELEVENTH TIME ON 12 DEC 2026, with rules 5c and 6 in their corrected
words and nothing else changed: no table, and no code of the door. The
ninth run (SVC's row added; it failed on that row) is
results/price_door_level_check_run9.json and the tenth (15 spin-offs added;
it failed on SVC's row and GE's two) is _run10.json.

  8. A DIVIDEND LISTED AT AN AMOUNT DIFFERENT FROM THE FILING (ADDED ON 12
     DEC 2026, before the check is run on such a row; the owner: "where Alpaca
     lists a dividend at an amount different from the filing, and the filing
     is cited, the filed amount is used. MAC's 21 April 2020: $0.50."). For
     every row of dividends_at_the_filed_amount.csv, on its ex-day E with B
     the name's last own traded day before it, the door's own stretches
     (research.lab.prices.stretches_for) are read WITH the table and WITHOUT
     it:
       a. every fully adjusted close from the name's last day in the table
          on is the same with and without;
       b. every fully adjusted close IN THE FILE THAT HOLDS E is the one
          without times the door's multipliers of every day of the name's
          in the table after that close in that file, and nothing else; the
          closes of another file of the name are the same with and without;
       c. after the fix the step the series carries on E, (close as traded
          / fully adjusted close) on B over the same on E, is ONE DIVIDEND
          OF THE FILED AMOUNT (the close as traded on B over that close
          less the filed amount), within what rounding each of the four
          closes to half a cent allows (research.lab.double_dividends
          .allowed), and no wider;
       d. the split-adjusted closes are the same with and without: they
          carry no dividend.
     A row that fails any of the four is a failure. The step the day
     carried before the fix is shown beside it. KNOWN BEFORE THE RUN
     (results/dividends_at_the_filed_amount_check.json): the one row is
     MAC's; its closes around the day are about six dollars, so what
     rounding allows under c is wide (about 0.4%). The thirteenth run. The
     twelfth run's result (COR's and DOC's rows added; it passed) is
     results/price_door_level_check_run12.json.

RUN A FOURTEENTH TIME ON 12 DEC 2026, after CADE's 17 rows were added to the
table of another company's dividends (it passed; no word of the rule
changed; this note was written after it, with the fifteenth's). RUN A
FIFTEENTH TIME that day, after the eight spin-off days whose closes were
pulled at noon were added to the table of spin-offs in no list: GE then has
THREE days in that table, which rule 6 in its corrected words covers. No
word of the rule is changed for it. The fourteenth run's result is
results/price_door_level_check_run14.json.

RUN A SIXTEENTH TIME ON 14 DEC 2026, on the owner's rulings on report 01a (2.5:
"Repair the rows and the heading, then run the level check again, inside
no_network, into a new result file"; 2.7: "The level check's script runs
inside no_network from now on"). Two tables were repaired first: the 45
rows of dividends_listed_twice.csv that had no field for `carried` got an
empty one (read as before), the table got a column `result_file`, and two
rows of price_requests_earlier.csv whose quotes split their evidence were
re-quoted. Citations in dividends_of_another_company.csv (58 rows) and a
note on MAC's row were corrected. No value the door reads changed. No word
of the rule is changed. From this run on the script runs inside
research.lab.pull.no_network(). The fifteenth run's result is
results/price_door_level_check_run15.json.

PASS: 1, 3, 5, 6, 7 and 8 hold for every row. Rows listed under 2 and 4 are
shown with the result. If anything under 1 or 3 fails: STOP and bring the owner
what failed.

SEEN BEFORE THIS RULE WAS WRITTEN (CHANGELOG.md, 7 Dec 2026): Community
Health's and Arconic's adjusted closes before the day at four times the close
as traded; Silgan's closes as traded of 62.79 and 31.47; and the steps the
price files carry on each of these days (research.lab.prices.own_splits),
which were printed while the door was designed. No other close of these rows
had been read beside its series.

    RESEARCH_DATA_ROOT=<the data folder> python research/workstreams/phase-1/price_door_level_check.py
"""
from __future__ import annotations

import sys

sys.path.insert(0, ".")

from research.lab import paths  # noqa: E402
from research.lab0 import guard  # noqa: E402

guard.use_scratch(paths.scratch_db())

from datetime import date  # noqa: E402
from pathlib import Path  # noqa: E402

import pandas as pd  # noqa: E402

from research.lab import engine_pin, prices, pull, results, split_lists  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "price_door_level_check.json"
HALF_A_CENT = 0.005
# Rule 5c, as corrected on 12 Dec 2026: a row fixed BY THE OWNER'S RULING and not by the rule is held to the fit recorded
# with that ruling. (key, ex-day): the gap from ONCE in percent, to four decimal places, and where it was recorded.
FIXED_BY_HIS_RULING = {
    ("SVC", "2019-07-26"): {"fit_pct": 0.0554,
                            "recorded": "research/CHANGELOG.md, 11 Dec 2026, \"THE FIX OF SVC BY HIS RULING\" (twice is off by 0.0554% "
                                        "where rounding allows 0.0518%); results/dividends_carried_twice.json"},
}


def right_factor(kind: str, engine_factor: float | None) -> float:
    """The factor the closes before the day should stand at, against the closes as traded. By kind, as
    the rule above states it; written apart from research.lab.split_lists.for_price_series on purpose."""
    if kind == "spin-off factor":
        return engine_factor
    if kind == "split 1/3 and spin-off factor":
        return 3.0 * engine_factor
    if kind == "remove":
        return 1.0
    if kind == "split 2":
        return 0.5
    raise ValueError(f"no right factor is stated for {kind!r}")


def allowed(raw_b: float, raw_e: float, adjusted_e: float, right: float, multiplier: float) -> float:
    """How far the fixed close of B may sit from the expected one when each of the four closes read from
    the files (the adjusted close of B, the close as traded on B and on E, the adjusted close of E) is
    off by up to half a cent."""
    of_the_fixed_close = HALF_A_CENT * multiplier
    of_the_expected = right * HALF_A_CENT * (adjusted_e / raw_e + raw_b / raw_e + raw_b * adjusted_e / raw_e ** 2)
    return of_the_fixed_close + of_the_expected


def closes_of(folder: Path, kind: str, key: str) -> dict[date, float]:
    got = prices._load(folder, kind, key)
    if got is None:
        raise FileNotFoundError(f"{key}: no {kind} file in {folder}")
    return {date.fromisoformat(row[0]): float(row[1]) for row in got["rows"] if row[1]}


def dividends_listed_twice(files) -> tuple[list[dict], list[dict]]:
    """Rule 5: every row of the table of dividends listed twice that is ruled "take out once", read through
    the door's own stretches with the table and without it. (rows, the rows that failed)."""
    import dataclasses

    from research.lab import double_dividends as dd

    without = dataclasses.replace(files, dividends_twice=None)
    rows_out, failed = [], []
    for key, found in sorted(dd.read_table(files.dividends_twice).items()):
        ruled = sorted((row for row in found if row["fix"]), key=lambda row: row["day"])
        if not ruled:
            continue
        changes = {change["day"]: change for change in prices.dividend_changes(key, files)}
        closes = {which: {name: pd.concat([s["closes"] for s in prices.stretches_for(key, use, adjusted=which)])
                          for name, use in (("with", files), ("without", without))} for which in ("all", "split")}
        raw = {day: close for day, close, _ in prices.own_bars(key, files)}
        full, plain = closes["all"]["with"], closes["all"]["without"]
        # which of the name's price files holds each day (rule 5b as corrected on 10 Dec 2026: a fixed ex-day acts in its own file)
        file_of = {d: stretch["piece"] for stretch in prices.stretches_for(key, without, adjusted="all") for d in stretch["closes"].index}
        for fix in ruled:
            day = fix["day"]
            row = {"key": key, "symbol": fix["symbol"], "day": day.isoformat(), "rows": fix["rows"], "rate": fix["rate"]}
            if day not in changes or day not in full.index:
                row["failed"] = "the door does not act on the row"
            else:
                before = max(d for d in full.index if d < day)
                multiplier = changes[day]["multiplier"]
                expected = {d: plain[d] * float(pd.Series([c["multiplier"] for c in changes.values()
                                                           if c["day"] > d and file_of[c["day"]] == file_of[d]]).prod()) for d in plain.index}
                elsewhere = [d for d in plain.index if file_of[d] != file_of[day]]
                row.update({"the_file_that_holds_the_ex_day": file_of[day], "files_of_the_name": sorted(set(file_of.values())),
                            "closes_in_another_file_of_the_name": len(elsewhere),
                            "closes_in_another_file_the_same_with_and_without": bool(all(full[d] == plain[d] for d in elsewhere))})
                the_once = dd.once(raw[before], fix["rate"])
                after = dd.step(raw[before], float(full[before]), raw[day], float(full[day]))
                allowed = dd.allowed(raw[before], float(plain[before]), raw[day], float(plain[day]))
                row.update({"the_day_before": before.isoformat(), "the_doors_multiplier": multiplier, "once": the_once,
                            "the_step_before_the_fix": dd.step(raw[before], float(plain[before]), raw[day], float(plain[day])),
                            "the_step_after_the_fix": after, "off_once": abs(after / the_once - 1.0), "rounding_allows": allowed,
                            "a_closes_from_the_day_unchanged_by_this_row": bool(all(
                                abs(full[d] / plain[d] - expected[d] / plain[d]) < 1e-9 for d in full.index if d >= day)),
                            "b_closes_before_the_day_in_its_file_multiplied_by_the_fixed_days_after_them_there_and_nothing_else": bool(
                                list(full.index) == list(plain.index) and all(abs(full[d] - expected[d]) < 1e-9 * max(1.0, abs(expected[d])) for d in full.index)),
                            "d_split_adjusted_closes_unchanged": bool(closes["split"]["with"].equals(closes["split"]["without"]))})
                by_ruling = FIXED_BY_HIS_RULING.get((key, row["day"]))
                if by_ruling is None:
                    row["c_the_step_after_the_fix_is_once_within_rounding"] = bool(abs(after / the_once - 1.0) <= allowed)
                else:                                    # rule 5c as corrected on 12 Dec 2026: held to the fit recorded with his ruling
                    row.update({"fixed_by_the_owners_ruling": by_ruling,
                                "c_the_step_after_the_fix_is_within_the_fit_recorded_with_his_ruling": bool(
                                    round(100.0 * abs(after / the_once - 1.0), 4) <= by_ruling["fit_pct"])})
                wrong = [name for name in row if name[:2] in ("a_", "b_", "c_", "d_") and not row[name]]
                if wrong:
                    row["failed"] = "; ".join(wrong)
            if "failed" in row:
                failed.append({"key": key, "day": row["day"], "kind": "a dividend listed twice", "failed": row["failed"]})
            rows_out.append(row)
    return rows_out, failed


def dividends_of_another_company(files) -> tuple[list[dict], list[dict]]:
    """Rule 7: every row of the table of another company's dividend days, read through the door's own stretches
    with the table and without it. (rows, the rows that failed)."""
    import dataclasses

    from research.lab import double_dividends as dd
    from research.lab import whose_dividends

    if files.dividends_of_others is None:
        return [], []
    without = dataclasses.replace(files, dividends_of_others=None)
    rows_out, failed = [], []
    for key, found in sorted(whose_dividends.read_table(files.dividends_of_others).items()):
        changes = {change["day"]: change for change in prices.others_dividend_changes(key, files)}
        closes = {which: {name: pd.concat([s["closes"] for s in prices.stretches_for(key, use, adjusted=which)])
                          for name, use in (("with", files), ("without", without))} for which in ("all", "split")}
        raw = {day: close for day, close, _ in prices.own_bars(key, files)}
        full, plain = closes["all"]["with"], closes["all"]["without"]
        file_of = {d: stretch["piece"] for stretch in prices.stretches_for(key, without, adjusted="all") for d in stretch["closes"].index}
        last_day = max(row["day"] for row in found)
        same_index = list(full.index) == list(plain.index)
        expected = {d: plain[d] * float(pd.Series([c["multiplier"] for c in changes.values()
                                                   if c["day"] > d and file_of.get(c["day"]) == file_of[d]]).prod()) for d in plain.index}
        whole_name = {"a_closes_from_the_names_last_day_in_the_table_unchanged": bool(same_index and all(full[d] == plain[d] for d in full.index if d >= last_day)),
                      "b_closes_multiplied_by_the_steps_of_the_table_days_after_them_in_their_file_and_nothing_else": bool(
                          same_index and all(abs(full[d] - expected[d]) < 1e-9 * max(1.0, abs(expected[d])) for d in full.index)),
                      "d_split_adjusted_closes_unchanged": bool(closes["split"]["with"].equals(closes["split"]["without"]))}
        for fix in found:
            day = fix["day"]
            row = {"key": key, "symbol": fix["symbol"], "day": day.isoformat(), "rate": fix["rate"]}
            if day not in changes or day not in full.index:
                row["failed"] = "the door does not act on the row"
            else:
                before = max(d for d in full.index if d < day)
                after = dd.step(raw[before], float(full[before]), raw[day], float(full[day]))
                allowed = dd.allowed(raw[before], float(plain[before]), raw[day], float(plain[day]))
                row.update({"the_day_before": before.isoformat(), "the_doors_multiplier": changes[day]["multiplier"],
                            "the_step_before_the_fix": dd.step(raw[before], float(plain[before]), raw[day], float(plain[day])),
                            "the_step_after_the_fix": after, "off_no_step": abs(after - 1.0), "rounding_allows": allowed, **whole_name,
                            "c_no_step_after_the_fix_within_rounding": bool(abs(after - 1.0) <= allowed)})
                wrong = [name for name in row if name[:2] in ("a_", "b_", "c_", "d_") and not row[name]]
                if wrong:
                    row["failed"] = "; ".join(wrong)
            if "failed" in row:
                failed.append({"key": key, "day": row["day"], "kind": "another company's dividend", "failed": row["failed"]})
            rows_out.append(row)
    return rows_out, failed


def dividends_at_the_filed_amount(files) -> tuple[list[dict], list[dict]]:
    """Rule 8: every row of the table of dividends that take their filed amount, read through the door's own
    stretches with the table and without it. (rows, the rows that failed)."""
    import dataclasses

    from research.lab import double_dividends as dd
    from research.lab import filed_dividends

    if files.dividends_filed is None:
        return [], []
    without = dataclasses.replace(files, dividends_filed=None)
    rows_out, failed = [], []
    for key, found in sorted(filed_dividends.read_table(files.dividends_filed).items()):
        changes = {change["day"]: change for change in prices.filed_amount_changes(key, files)}
        closes = {which: {name: pd.concat([s["closes"] for s in prices.stretches_for(key, use, adjusted=which)])
                          for name, use in (("with", files), ("without", without))} for which in ("all", "split")}
        raw = {day: close for day, close, _ in prices.own_bars(key, files)}
        full, plain = closes["all"]["with"], closes["all"]["without"]
        file_of = {d: stretch["piece"] for stretch in prices.stretches_for(key, without, adjusted="all") for d in stretch["closes"].index}
        last_day = max(row["day"] for row in found)
        same_index = list(full.index) == list(plain.index)
        expected = {d: plain[d] * float(pd.Series([c["multiplier"] for c in changes.values()
                                                   if c["day"] > d and file_of.get(c["day"]) == file_of[d]]).prod()) for d in plain.index}
        whole_name = {"a_closes_from_the_names_last_day_in_the_table_unchanged": bool(same_index and all(full[d] == plain[d] for d in full.index if d >= last_day)),
                      "b_closes_multiplied_by_the_doors_multipliers_of_the_table_days_after_them_in_their_file_and_nothing_else": bool(
                          same_index and all(abs(full[d] - expected[d]) < 1e-9 * max(1.0, abs(expected[d])) for d in full.index)),
                      "d_split_adjusted_closes_unchanged": bool(closes["split"]["with"].equals(closes["split"]["without"]))}
        for fix in found:
            day = fix["day"]
            row = {"key": key, "symbol": fix["symbol"], "day": day.isoformat(), "listed_rate": fix["listed_rate"], "filed_rate": fix["filed_rate"],
                   "accession": fix["accession"]}
            if day not in changes or day not in full.index:
                row["failed"] = "the door does not act on the row"
            else:
                before = max(d for d in full.index if d < day)
                as_filed = dd.once(raw[before], fix["filed_rate"])
                after = dd.step(raw[before], float(full[before]), raw[day], float(full[day]))
                allowed = dd.allowed(raw[before], float(plain[before]), raw[day], float(plain[day]))
                row.update({"the_day_before": before.isoformat(), "close_as_traded_the_day_before": raw[before],
                            "the_doors_multiplier": changes[day]["multiplier"],
                            "the_step_before_the_fix": dd.step(raw[before], float(plain[before]), raw[day], float(plain[day])),
                            "one_dividend_of_the_filed_amount": as_filed, "the_step_after_the_fix": after,
                            "off_the_filed_amount": abs(after / as_filed - 1.0), "rounding_allows": allowed, **whole_name,
                            "c_the_step_after_the_fix_is_one_dividend_of_the_filed_amount_within_rounding": bool(abs(after / as_filed - 1.0) <= allowed)})
                wrong = [name for name in row if name[:2] in ("a_", "b_", "c_", "d_") and not row[name]]
                if wrong:
                    row["failed"] = "; ".join(wrong)
            if "failed" in row:
                failed.append({"key": key, "day": row["day"], "kind": "a dividend at the filed amount", "failed": row["failed"]})
            rows_out.append(row)
    return rows_out, failed


def spin_offs_in_no_list(files) -> tuple[list[dict], list[dict]]:
    """Rule 6: every row of the table of spin-offs that no list holds, read through the door's own stretches
    with the table and without it, in both kinds of closes. (rows, the rows that failed)."""
    import dataclasses

    if files.no_list is None:
        return [], []
    without = dataclasses.replace(files, no_list=None)
    engine = prices.spin_off_factors(files.spin_off_factors)
    rows_out, failed = [], []
    for key, found in sorted(prices.read_no_list(files.no_list).items()):
        closes = {which: {name: pd.concat([s["closes"] for s in prices.stretches_for(key, use, adjusted=which)])
                          for name, use in (("with", files), ("without", without))} for which in ("all", "split")}
        file_of = {d: stretch["piece"] for stretch in prices.stretches_for(key, without, adjusted="all") for d in stretch["closes"].index}
        raw = {day: close for day, close, _ in prices.own_bars(key, files)}
        # Rule 6 as corrected on 12 Dec 2026, for a name with any number of days in the table: the door's own multiplier
        # for each of the name's days, in each kind of closes, and the name's last day there.
        of_the_door = {which: {change["day"]: change["multiplier"] for change in prices.no_list_changes(key, files, adjusted=which)}
                       for which in ("all", "split")}
        ruled_days = [one["day"] for one in found if one["price_series"] == "spin-off factor"]
        last_day = max(ruled_days) if ruled_days else None
        for fix in sorted(found, key=lambda row: row["day"]):
            day = fix["day"]
            row = {"key": key, "day": day.isoformat(), "kind": fix["price_series"], "new_symbol": fix["new_symbol"]}
            if fix["price_series"] == "as is":
                row["no_close_changed"] = {which: bool(closes[which]["with"].equals(closes[which]["without"])) for which in ("all", "split")}
                if not all(row["no_close_changed"].values()):
                    row["failed"] = "a close changed for a row left as is"
            elif day not in file_of or engine.get(key, {}).get(day) is None:
                row["failed"] = "the day is not one of the name's own traded days, or there is no engine's factor for it"
            else:
                factor = float(engine[key][day])
                before = max(d for d in file_of if d < day and file_of[d] == file_of[day])
                row.update({"the_day_before": before.isoformat(), "as_traded": {"the_day_before": raw[before], "the_day": raw[day]},
                            "the_engines_factor": factor, "the_file_that_holds_the_day": file_of[day], "files_of_the_name": sorted(set(file_of.values())),
                            "days_of_the_name_in_the_table": len(ruled_days), "the_names_last_day_in_the_table": last_day.isoformat()})
                for which, name in (("split", "split_adjusted"), ("all", "fully_adjusted")):
                    full, plain = closes[which]["with"], closes[which]["without"]
                    ratio = float(full[before]) / float(plain[before])          # every multiplier of the name's days after B, the day's own among them
                    later = float(full[day]) / float(plain[day])                # the multipliers of the name's days after E
                    here = [d for d in full.index if file_of[d] == file_of[day]]
                    multiplied = {d: float(plain[d]) * float(pd.Series([m for at, m in of_the_door[which].items()
                                                                         if at > d and file_of[at] == file_of[d]]).prod()) for d in here}
                    # c, as corrected: the adjusted close of E WITH the table, so the name's later days sit in the last term
                    expected = raw[before] * factor * float(full[day]) / raw[day]
                    limit = (HALF_A_CENT * ratio
                             + factor * HALF_A_CENT * (float(full[day]) / raw[day] + raw[before] * later / raw[day]
                                                       + raw[before] * float(full[day]) / raw[day] ** 2))
                    gap = abs(float(full[before]) - expected)
                    got = {"the_doors_multiplier_for_the_day": of_the_door[which].get(day),
                           "the_doors_multipliers_of_every_day_of_the_name_after_the_day_before": ratio,
                           "before_the_fix_the_day_before": float(plain[before]),
                           "after_the_fix_the_day_before": float(full[before]), "expected_the_day_before": expected, "gap": gap, "rounding_allows": limit,
                           "a_closes_from_the_names_last_day_in_the_table_unchanged": bool(all(full[d] == plain[d] for d in full.index if d >= last_day)),
                           "b_closes_in_its_file_multiplied_by_the_doors_multipliers_of_the_names_days_after_them_and_another_files_unchanged": bool(
                               list(full.index) == list(plain.index)
                               and all(abs(full[d] - multiplied[d]) < 1e-9 * max(1.0, abs(plain[d])) for d in here)
                               and all(full[d] == plain[d] for d in full.index if file_of[d] != file_of[day])),
                           "c_equal_within_rounding": bool(gap <= limit + 1e-12)}
                    if which == "split":
                        level = raw[before] * float(plain[day]) / raw[day]
                        got["d_no_step_in_the_file_before_the_fix"] = bool(
                            abs(float(plain[before]) - level) <= allowed(raw[before], raw[day], float(plain[day]), 1.0, 1.0) + 1e-12)
                    row[name] = got
                wrong = [f"{name}: {part}" for name in ("split_adjusted", "fully_adjusted") for part, held in row[name].items()
                         if part[:2] in ("a_", "b_", "c_", "d_") and not held]
                if wrong:
                    row["failed"] = "; ".join(wrong)
            if "failed" in row:
                failed.append({"key": key, "day": row["day"], "kind": "a spin-off in no list", "failed": row["failed"]})
            rows_out.append(row)
    return rows_out, failed


def main() -> int:
    files = prices.default_files()
    folder = {"first": files.first, "earlier": files.earlier}
    table = split_lists.read_fixes(files.fixes)
    engine = prices.spin_off_factors(files.spin_off_factors)
    rows_out, failed, listed_full, no_bar_before, passed_over = [], [], [], [], []
    for key in sorted(table):
        changes = {change["day"]: change for change in prices.price_changes(key, files)}
        for fix in table[key]:
            kind, day = fix["price_series"], fix["day"]
            if kind == "as is":
                continue
            row = {"key": key, "day": day.isoformat(), "kind": kind, "why": fix["why"][:120]}
            if day not in changes:
                if any(mine["day"] == day for mine in prices._fixes_for(key, files)):
                    row["failed"] = "the row is on one of the key's own days and the door does not act on it"
                    failed.append(row)
                else:
                    row["passed_over"] = "the day is not one of the key's own days: the row is about another company's bars under the ticker"
                    passed_over.append(row)
                rows_out.append(row)
                continue
            change = changes[day]
            holder = next(((piece, rows, own) for piece, rows, own in prices._own_pieces(key, files) if day in own), None)
            if holder is None:
                row["failed"] = "the day is not one of the name's own traded days"
                failed.append(row)
                rows_out.append(row)
                continue
            piece, raw_rows, own = holder
            raw = {date.fromisoformat(r[0]): float(r[1]) for r in raw_rows}
            before = sorted(d for d in own if d < day)
            row["file"] = piece
            if not before:
                row["no_bar_before_the_day"] = True
                no_bar_before.append(row)
                rows_out.append(row)
                continue
            b = before[-1]
            row["the_day_before"] = b.isoformat()
            row["as_traded"] = {"the_day_before": raw[b], "the_day": raw[day]}
            for which, name in (("split", "split_adjusted"), ("all", "fully_adjusted")):
                was = closes_of(folder[piece], which, key)
                series = pd.Series(was).sort_index()
                fixed = prices.fixed_closes(series, [change])
                unchanged_from = all(fixed[d] == series[d] for d in series.index if d >= day)
                scaled_before = all(abs(fixed[d] - series[d] * change["multiplier"]) < 1e-9 for d in series.index if d < day)
                got = {"before_the_fix": {"the_day_before": was[b], "the_day": was[day]},
                       "after_the_fix_the_day_before": round(float(fixed[b]), 6),
                       "closes_from_the_day_unchanged": bool(unchanged_from),
                       "closes_before_the_day_all_multiplied_by_the_one_figure": bool(scaled_before)}
                if kind in prices.CUTS:                      # "no return across" and "gone": a cut changes no close
                    got["no_close_changed"] = bool(all(fixed[d] == series[d] for d in series.index))
                    if not got["no_close_changed"]:
                        row["failed"] = f"a close changed in the {name} file"
                else:
                    right = right_factor(kind, engine.get(key, {}).get(day))
                    expected = raw[b] * right * was[day] / raw[day]
                    limit = allowed(raw[b], raw[day], was[day], right, change["multiplier"])
                    gap = abs(float(fixed[b]) - expected)
                    got.update({"the_right_factor": round(right, 6), "the_doors_multiplier": round(change["multiplier"], 8),
                                "expected_the_day_before": round(expected, 6), "gap": round(gap, 6),
                                "rounding_allows": round(limit, 6), "equal_within_rounding": bool(gap <= limit + 1e-12),
                                "ratio_of_fixed_to_expected": round(float(fixed[b]) / expected, 6)})
                    if which == "split" and not (got["equal_within_rounding"] and unchanged_from and scaled_before):
                        row["failed"] = "the split-adjusted close of the day before is not the close as traded x the right factor"
                    if which == "all" and not got["equal_within_rounding"]:
                        listed_full.append({"key": key, "day": day.isoformat(), "kind": kind,
                                            "the_factor_it_implies_on_the_day": got["ratio_of_fixed_to_expected"],
                                            "gap": got["gap"], "rounding_allows": got["rounding_allows"]})
                row[name] = got
            if kind in prices.CUTS:
                stretches = prices.stretches_for(key, files)
                ends_there = [s for s in stretches if s["closes"].index[-1] == b and s["ends"] == kind]
                starts_there = [s for s in stretches if s["closes"].index[0] == day]
                row["stretches"] = {"one_ends_on_the_day_before_with_no_return_across": bool(ends_there) if kind == "no return across" else None,
                                    "one_ends_on_the_day_before_as_gone": bool(ends_there) if kind == "gone" else None,
                                    "its_reason": ends_there[0]["why"] if ends_there else None,
                                    "one_starts_on_the_day": bool(starts_there), "stretches_of_the_name": len(stretches)}
                if not (ends_there and starts_there and fix["why"] in ends_there[0]["why"]):
                    row["failed"] = row.get("failed") or "the stretch before the day does not end there with the ruling's reason"
            if "failed" in row:
                failed.append(row)
            rows_out.append(row)

    dividend_rows, dividend_failed = dividends_listed_twice(files)
    failed += dividend_failed
    no_list_rows, no_list_failed = spin_offs_in_no_list(files)
    failed += no_list_failed
    others_rows, others_failed = dividends_of_another_company(files)
    failed += others_failed
    filed_rows, filed_failed = dividends_at_the_filed_amount(files)
    failed += filed_failed

    by_kind: dict[str, dict] = {}
    for row in rows_out:
        tally = by_kind.setdefault(row["kind"], {"rows": 0, "hold": 0, "failed": 0, "no_bar_before_the_day": 0, "passed_over": 0})
        tally["rows"] += 1
        tally["failed" if "failed" in row else "passed_over" if "passed_over" in row
              else ("no_bar_before_the_day" if row.get("no_bar_before_the_day") else "hold")] += 1
    out = {"run": engine_pin.stamp(),
           "what_this_is": "levels only: an adjusted close against the close as traded on the same day, on two days; no return",
           "rule": "this script's docstring, committed before the run",
           "rows_checked": len(rows_out), "by_kind": by_kind,
           "failed": [{"key": r["key"], "day": r["day"], "kind": r["kind"], "why": r["failed"]} for r in failed],
           "fully_adjusted_rows_that_differ_beyond_rounding": listed_full,
           "rows_with_no_bar_before_the_day": [{"key": r["key"], "day": r["day"], "kind": r["kind"]} for r in no_bar_before],
           "rows_the_door_passes_over": [{"key": r["key"], "day": r["day"], "kind": r["kind"], "why": r["passed_over"]} for r in passed_over],
           "dividends_listed_twice": {"rows_checked": len(dividend_rows), "hold": sum("failed" not in r for r in dividend_rows),
                                      "failed": len(dividend_failed), "each": dividend_rows},
           "spin_offs_in_no_list": {"rows_checked": len(no_list_rows), "hold": sum("failed" not in r for r in no_list_rows),
                                    "failed": len(no_list_failed), "each": no_list_rows},
           "dividends_of_another_company": {"rows_checked": len(others_rows), "hold": sum("failed" not in r for r in others_rows),
                                            "failed": len(others_failed),
                                            "by_key": {key: sum(r["key"] == key for r in others_rows) for key in sorted({r["key"] for r in others_rows})},
                                            "largest_step_left_after_the_fix": max((r.get("off_no_step", 0.0) for r in others_rows), default=None),
                                            "each": others_rows},
           "dividends_at_the_filed_amount": {"rows_checked": len(filed_rows), "hold": sum("failed" not in r for r in filed_rows),
                                             "failed": len(filed_failed), "each": filed_rows},
           "passes": not failed, "each": rows_out}
    results.write_new(OUT, out)
    guard.assert_scratch(paths.scratch_db())

    for row in rows_out:
        split = row.get("split_adjusted", {})
        full = row.get("fully_adjusted", {})
        if "expected_the_day_before" in split:
            print(f"{row['key']:5s} {row['day']} {row['kind']:30s} as traded {row['as_traded']['the_day_before']:8.2f} | split-adjusted "
                  f"{split['before_the_fix']['the_day_before']:9.4f} -> {split['after_the_fix_the_day_before']:9.4f}, expected "
                  f"{split['expected_the_day_before']:9.4f} (gap {split['gap']:.4f}, allowed {split['rounding_allows']:.4f}) "
                  f"{'OK' if split['equal_within_rounding'] else 'DIFFERS'} | fully adjusted {'OK' if full['equal_within_rounding'] else 'DIFFERS x' + str(full['ratio_of_fixed_to_expected'])}")
        else:
            print(f"{row['key']:5s} {row['day']} {row['kind']:30s} {row.get('stretches') or row.get('failed') or row.get('passed_over') or 'no bar before the day'}")
    for row in dividend_rows:
        print(f"{row['key']:5s} {row['day']} a dividend listed {row['rows']} times, rate {row['rate']:<7g} | x {row['the_doors_multiplier']:.6f} | step after the "
              f"fix {row.get('the_step_after_the_fix', float('nan')):.6f}, once {row.get('once', float('nan')):.6f} (off "
              f"{100 * row.get('off_once', float('nan')):.4f}%, allowed {100 * row.get('rounding_allows', float('nan')):.4f}%) | "
              f"{'OK' if 'failed' not in row else 'FAILED: ' + row['failed']}")
    print(f"dividends listed twice: {len(dividend_rows)} rows, {len(dividend_failed)} failed")
    for row in no_list_rows:
        if "split_adjusted" in row:
            split, full = row["split_adjusted"], row["fully_adjusted"]
            print(f"{row['key']:5s} {row['day']} a spin-off in no list ({row['new_symbol']}), the engine's factor {row['the_engines_factor']:.4f} | as traded "
                  f"{row['as_traded']['the_day_before']} -> {row['as_traded']['the_day']} | split-adjusted {split['before_the_fix_the_day_before']:.4f} -> "
                  f"{split['after_the_fix_the_day_before']:.4f}, expected {split['expected_the_day_before']:.4f} (gap {split['gap']:.4f}, allowed "
                  f"{split['rounding_allows']:.4f}) | fully adjusted x {full['the_doors_multiplier_for_the_day']:.6f}: {full['before_the_fix_the_day_before']:.4f} -> "
                  f"{full['after_the_fix_the_day_before']:.4f}, expected {full['expected_the_day_before']:.4f} (gap {full['gap']:.6f}, allowed "
                  f"{full['rounding_allows']:.4f}) | {'OK' if 'failed' not in row else 'FAILED: ' + row['failed']}")
        else:
            print(f"{row['key']:5s} {row['day']} a spin-off in no list, {row['kind']}: {row.get('no_close_changed') or row.get('failed')} | "
                  f"{'OK' if 'failed' not in row else 'FAILED: ' + row['failed']}")
    print(f"spin-offs in no list: {len(no_list_rows)} rows, {len(no_list_failed)} failed")
    print(f"another company's dividends: {len(others_rows)} rows {out['dividends_of_another_company']['by_key']}, {len(others_failed)} failed; "
          f"the largest step left after the fix {out['dividends_of_another_company']['largest_step_left_after_the_fix']}")
    for row in filed_rows:
        if "the_step_after_the_fix" in row:
            print(f"{row['key']:5s} {row['day']} a dividend at the filed amount: listed {row['listed_rate']:g}, filed {row['filed_rate']:g} | x "
                  f"{row['the_doors_multiplier']:.6f} | step before the fix {row['the_step_before_the_fix']:.6f}, after {row['the_step_after_the_fix']:.6f}, "
                  f"one dividend of the filed amount {row['one_dividend_of_the_filed_amount']:.6f} (off {100 * row['off_the_filed_amount']:.4f}%, allowed "
                  f"{100 * row['rounding_allows']:.4f}%) | {'OK' if 'failed' not in row else 'FAILED: ' + row['failed']}")
        else:
            print(f"{row['key']:5s} {row['day']} a dividend at the filed amount | FAILED: {row['failed']}")
    print(f"dividends at the filed amount: {len(filed_rows)} rows, {len(filed_failed)} failed")
    print(f"\nby kind: {by_kind}")
    print(f"fully adjusted rows that differ beyond rounding (listed for the owner): {listed_full}")
    print(f"failed: {out['failed']}")
    print(f"THE DOOR PUTS EVERY ROW WHERE THE CLOSES AS TRADED SAY: {out['passes']}")
    print(f"wrote {OUT}")
    return 0 if out["passes"] else 2


if __name__ == "__main__":
    with pull.no_network():                              # this script makes no call (the owner, 14 Dec 2026, ruling 2.7)
        raise SystemExit(main())
