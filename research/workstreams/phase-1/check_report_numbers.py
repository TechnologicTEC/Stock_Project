"""Check each number quoted in research/reports/01-factor-lab.md against its
result file or its record, as research/workstreams/ws-00/check_report_numbers.py
does for Phase 0's report. It reads JSON, CSV and text only. It computes
nothing new, reads no price and makes no call.

A quoted figure passes when:
  chk    a numeric leaf of the named result file, on a path that contains
         every hint, rounds to the figure; AND the report holds the figure
         as it is shown
  said   the phrase is in the named record (white space folded), for a
         figure that is in the registry or the changelog and in no result
         file; AND the report holds the figure as it is shown
  rows   the named table has that many rows (and that many where a column
         holds a value); AND the report holds the figure as it is shown
  a count of a result file's own entries (added 12 Dec 2026, for "how many
         secondary figures the run gave"): the entries are counted, and each
         entry's own level is added up; no figure of a run is computed again

It reads the files of the working copy it is in, wherever it is run from.

    python research/workstreams/phase-1/check_report_numbers.py
"""
from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from research.lab import pull  # noqa: E402

R = HERE / "results"
REPORT = REPO / "research" / "reports" / "01-factor-lab.md"
_cache: dict = {}
FAILS: list = []
N = 0


def leaves(obj, path=""):
    if isinstance(obj, dict):
        for key, value in obj.items():
            yield from leaves(value, f"{path}/{key}")
    elif isinstance(obj, list):
        for i, value in enumerate(obj):
            yield from leaves(value, f"{path}/{i}")
    else:
        yield path, obj


def load(name: str) -> list:
    if name not in _cache:
        _cache[name] = list(leaves(json.loads((R / name).read_text(encoding="utf-8"))))
    return _cache[name]


def folded(text: str) -> str:
    return re.sub(r"\s+", " ", text)


def report() -> str:
    if "report" not in _cache:
        _cache["report"] = folded(REPORT.read_text(encoding="utf-8"))
    return _cache["report"]


def quoted(shown: str | None, what) -> bool:
    """Whether the report holds the figure as shown. None: the figure is not looked for in the report."""
    if shown is None or folded(shown) in report():
        return True
    FAILS.append(("not in the report as shown", shown, what))
    print(f"FAIL the report does not hold {shown!r} ({what})")
    return False


def chk(name: str, hints: list, value: float, dec: int = 4, *, scale: float = 1.0, shown: str | None = None) -> list:
    """A numeric leaf on a path containing every hint must round to `value`."""
    global N
    N += 1
    hits = [path for path, found in load(name)
            if not isinstance(found, bool) and isinstance(found, (int, float)) and all(hint in path for hint in hints)
            and abs(round(found * scale, dec) - value) < 10 ** (-dec) / 2]
    if not hits:
        FAILS.append((name, hints, value))
        print(f"FAIL {name} {hints} {value}: no leaf rounds to it")
    quoted(shown, (name, hints, value))
    return hits


def said(record: str, phrase: str, *, shown: str | None = None) -> None:
    """The phrase is in the record (a path from the repository's root)."""
    global N
    N += 1
    if record not in _cache:
        _cache[record] = folded((REPO / record).read_text(encoding="utf-8"))
    if folded(phrase) not in _cache[record]:
        FAILS.append((record, phrase))
        print(f"FAIL {record} does not hold {phrase!r}")
    quoted(shown, (record, phrase))


def rows(table: str, count: int, *, where: tuple | None = None, shown: str | None = None) -> None:
    """The table (a path from the repository's root) has `count` rows; with `where` (column, value), that many rows
    whose column holds the value."""
    global N
    N += 1
    with open(REPO / table, encoding="utf-8", newline="") as handle:
        found = [row for row in csv.DictReader(handle) if where is None or row[where[0]].strip() == where[1]]
    if len(found) != count:
        FAILS.append((table, where, count, len(found)))
        print(f"FAIL {table} {where}: {len(found)} rows, not {count}")
    quoted(shown, (table, where, count))


P1 = "research/workstreams/phase-1/"
REG = "research/registry/phase-1.yaml"
WS00 = "research/registry/ws-00.yaml"
ARCHIVE = "research/registry/ws-00-archive.yaml"
LOG = "research/CHANGELOG.md"
GC = "gate_checks.json"


def section_1_the_bottom_line() -> None:
    result, again, earlier = "ws00_h2016.json", "fixes_to_12_dec_baseline_effect.json", "corrections_together_effect.json"
    chk(result, ["indexes", "sp500", "primary_test", "mean_ic"], -0.0066, 4, shown="S&P 500 mean rank IC -0.0066, t -0.44, 68 months")
    chk(result, ["indexes", "sp400", "primary_test", "mean_ic"], -0.0192, 4, shown="S&P 400 -0.0192, t -1.34, 66 months")
    chk(again, ["phase0_reported", "sp500", "mean"], 0.0274, 4, shown="S&P 500 +0.0274, t 1.80; S&P 400 +0.0226, t 1.66. The bar is 2.00")
    chk(again, ["phase0_reported", "sp500", "/t"], 1.80, 2)
    chk(again, ["phase0_reported", "sp400", "mean"], 0.0226, 4)
    chk(again, ["phase0_reported", "sp400", "/t"], 1.66, 2)
    chk(again, ["tables", "sp500", "saved_panel", "composite", "t_bar"], 2.00, 2)
    chk(again, ["tables", "sp400", "saved_panel", "composite", "t_bar"], 2.00, 2)
    chk(again, ["tables", "sp500", "with_the_returns_too", "composite", "mean_ic"], 0.0275, 4, shown="the S&P 500 reads +0.0275, t 1.81")
    chk(again, ["tables", "sp500", "with_the_returns_too", "composite", "/t"], 1.81, 2)
    chk(again, ["tables", "sp400", "with_the_returns_too", "composite", "mean_ic"], 0.0203, 4, shown="The S&P 400 reads +0.0203, t 1.49 on the 59 months")
    chk(again, ["tables", "sp400", "with_the_returns_too", "composite", "/t"], 1.49, 2)
    chk(again, ["tables", "sp400", "with_the_returns_too", "composite", "months"], 59, 0)
    chk(again, ["tables", "sp400", "saved_panel", "composite", "mean_ic"], 0.0200, 4, shown="the saved panel reads +0.0200, t 1.47")
    chk(again, ["tables", "sp400", "saved_panel", "composite", "/t"], 1.47, 2)
    chk(earlier, ["indexes", "sp500", "with_every_correction", "composite", "mean_ic"], 0.0268, 4, shown="+0.0268, t 1.78 and +0.0207, t 1.53")
    chk(earlier, ["indexes", "sp500", "with_every_correction", "composite", "/t"], 1.78, 2)
    chk(earlier, ["indexes", "sp400", "with_every_correction", "composite", "mean_ic"], 0.0207, 4)
    chk(earlier, ["indexes", "sp400", "with_every_correction", "composite", "/t"], 1.53, 2)
    half = "p1g2_sp400_60_months.json"
    chk(half, ["on_all_60_months", "the_labs_figure", "mean_ic"], 0.0226, 4, shown="On all 60 months it is +0.0226, t 1.66")
    chk(half, ["on_all_60_months", "the_labs_figure", "/t"], 1.66, 2)
    chk(half, ["on_all_60_months", "the_labs_figure", "months"], 60, 0)
    chk(half, ["on_all_60_months", "points"], 23730, 0, shown="23,730 points")
    chk(half, ["on_the_59_months_entered_from_1_september_2021", "the_labs_figure", "mean_ic"], 0.0200, 4, shown="+0.0200, t 1.47")
    chk(half, ["on_the_59_months_entered_from_1_september_2021", "the_labs_figure", "/t"], 1.47, 2)
    said(HERE.relative_to(REPO).as_posix() + "/results/p1g2_sp400_60_months.json", "2021-08-02", shown="the month entered on 2 August 2021")
    chk("p1g7_real_returns_4000.json", ["sticky, 21 trading days", "/share"], 0.07, 2, shown="about 7 times in 100 where 5 is honest")


def section_6_the_data() -> None:
    rows(P1 + "series_rulings.csv", 20, shown="`series_rulings.csv`, 20 rows")
    rows(P1 + "price_pieces.csv", 47, shown="`price_pieces.csv`, 47 rows in 27 keys")
    chk("cor_doc_moves_count.json", ["membership", "sp400", "came", "COR@2021-12-28", "rows"], 52, 0, shown="52 and 46 S&P 400 member months")
    chk("cor_doc_moves_count.json", ["membership", "sp400", "came", "DOC@2024-03-01", "rows"], 46, 0)
    rows(P1 + "split_list_fixes.csv", 48, shown="`split_list_fixes.csv`, 48 rows: 32 take the spin-off factor")
    rows(P1 + "split_list_fixes.csv", 32, where=("price_series", "spin-off factor"))
    rows(P1 + "spin_offs_in_no_list.csv", 26, shown="`spin_offs_in_no_list.csv`, 26 rows in 24 keys: 25 take the factor")
    rows(P1 + "spin_offs_in_no_list.csv", 25, where=("price_series", "spin-off factor"))
    rows(P1 + "spin_offs_in_no_list.csv", 1, where=("price_series", "as is"))
    rows(P1 + "dividends_listed_twice.csv", 48, shown="`dividends_listed_twice.csv`, 48 rows: 46 fixed, 2 that cannot be settled")
    rows(P1 + "dividends_listed_twice.csv", 46, where=("fix", "take out once"))
    rows(P1 + "dividends_of_another_company.csv", 196, shown="196 days: BNY 122, DOC 33, COR 24, CADE 17")
    for key, count in (("BNY", 122), ("DOC", 33), ("COR", 24), ("CADE", 17)):
        rows(P1 + "dividends_of_another_company.csv", count, where=("key", key))
    rows(P1 + "dividends_at_the_filed_amount.csv", 1, shown="1 day: Macerich, 21 April 2020, listed 1.40 and 0.50, filed 0.50")
    chk("dividends_at_the_filed_amount_check.json", ["the_lists_rows_that_day"], 1.4, 2)
    chk("dividends_at_the_filed_amount_check.json", ["filed_rate"], 0.5, 2)
    chk("dividends_at_the_filed_amount_check.json", ["too_high_by_pct"], 28.78, 2, shown="28.78% too high")
    chk("seven_first_closes.json", ["calls_made_this_run"], 3, 0, shown="Nine Alpaca calls")
    chk("seven_closes_on_the_day.json", ["calls_made_this_run"], 6, 0)
    touched = "eight_days_months_touched.json"
    for split, count in (("discovery", 13), ("validation", 58), ("lockbox", 19)):
        chk(touched, ["momentum_months", "in_the_terms_table", split], count, 0)
    for split, count in (("discovery", 1), ("validation", 6), ("lockbox", 1)):
        chk(touched, ["holds_at_21_trading_days", "in_the_terms_table", split], count, 0)
    quoted("90 member months of momentum and 8 member holds of 21 days", touched)
    chk("cade_by_ruling.json", ["secs_dated_lists", "copies_under_the_other_company"], 11, 0, shown="11 copies of 2021")
    level = "price_door_level_check.json"
    for part, count in (("spin_offs_in_no_list", 26), ("dividends_of_another_company", 196), ("dividends_listed_twice", 46), ("dividends_at_the_filed_amount", 1)):
        chk(level, [part, "rows_checked"], count, 0)
        chk(level, [part, "/hold"], count, 0)
    quoted("26 spin-off rows, 196 days of another company's dividends, 46 doubled dividends and 1 filed amount", level)
    global N
    N += 1
    found = json.loads((R / level).read_text(encoding="utf-8"))
    runs_kept = sorted(path.name for path in R.glob("price_door_level_check_run*.json"))
    # 15 earlier runs kept from 14 Dec 2026: the sixteenth run (the owner's ruling 2.5 on report 01a) is the file above.
    if not found["passes"] or found["failed"] or len(runs_kept) != 15:
        FAILS.append((level, "passes", len(runs_kept)))
        print(f"FAIL {level}: passes {found['passes']}, failed {found['failed']}, {len(runs_kept)} earlier runs kept (15 expected)")
    quoted("It has been run 15 times", level)
    quoted("the level check was run a sixteenth time", level)
    said(LOG, "THE LEVEL CHECK'S NINTH RUN FAILS, ON ONE ROW", shown="Run 9 failed on one row and run 10 on three")
    said(LOG, "THE LEVEL CHECK'S TENTH RUN FAILS ON THREE ROWS")


def section_3_the_gate_checks() -> None:
    chk(GC, ["P1-G1", "sp500", "the_labs_figure", "mean_ic"], 0.049865, 6, shown="+0.049865")
    chk(GC, ["P1-G1", "sp500", "the_labs_figure", "/t"], 2.0519, 4, shown="t 2.0519")
    chk(GC, ["P1-G1", "sp400", "the_labs_figure", "mean_ic"], 0.014838, 6, shown="+0.014838")
    chk(GC, ["P1-G1", "sp400", "the_labs_figure", "/t"], 0.7319, 4, shown="t 0.7319")
    chk(GC, ["P1-G1", "sp500", "dates"], 61, 0, shown="61 dates each")
    chk(GC, ["P1-G1", "sp400", "dates"], 61, 0)
    chk(GC, ["P1-G1", "sp500", "registered_stored_figure"], 0.050, 3, shown="stored +0.050, t 2.05")
    chk(GC, ["P1-G1", "sp500", "registered_stored_figure"], 2.05, 2)
    chk(GC, ["P1-G1", "sp400", "registered_stored_figure"], 0.015, 3, shown="stored +0.015, t 0.72")
    chk(GC, ["P1-G1", "sp400", "registered_stored_figure"], 0.72, 2)
    chk(GC, ["P1-G2", "sp500"], 0.0274, 4, shown="S&P 500 +0.0274, t 1.80, 60 months")
    chk(GC, ["P1-G2", "sp500"], 1.80, 2)
    chk(GC, ["P1-G2", "sp500"], 60, 0)
    chk(GC, ["P1-G2", "sp400"], 0.0200, 4, shown="S&P 400 +0.0200, t 1.47, 59 months")
    chk(GC, ["P1-G2", "sp400"], 1.47, 2)
    chk(GC, ["P1-G2", "sp400"], 59, 0)
    chk(GC, ["P1-G3", "mean_ic_by_hold", "/21"], 0.2806, 4, shown="+0.2806 at 21 trading days")
    chk(GC, ["P1-G4", "name_months_handed"], 15607, 0, shown="15,607 name-months")
    chk(GC, ["P1-G5", "i_the_returns_door", "refused"], 30, 0, shown="30 of 30 lockbox months")
    chk(GC, ["P1-G6", "a_the_registry_as_it_is", "refused"], 543, 0, shown="543 of 543 refused")
    chk(GC, ["P1-G6", "b_a_result_recorded", "allowed"], 56, 0, shown="56 of 56 allowed")
    chk(GC, ["P1-G7", "the_six_counts", "plain, 63 trading days, the platform's t"], 0, 0, shown="cleared 0 times by the platform's t")
    chk(GC, ["P1-G7", "the_six_counts", "sticky, 63 trading days", "Newey"], 40, 0, shown="sticky noise 40 times by the Newey-West t")
    chk("split_list_count.json", ["/events"], 197, 0, shown="of 197 events, 133 follow and 21 do not")
    chk("split_list_count.json", ["by_verdict"], 133, 0)
    chk("split_list_count.json", ["by_verdict"], 21, 0)
    chk("wrapped_match_phase0.json", ["run_2_corrected_inputs", "rows_that_differ_from_the_saved_panel", "sp500"], 318, 0,
        shown="318 and 232 rows differ where 318 and 233 were expected")
    chk("wrapped_match_phase0.json", ["run_2_corrected_inputs", "rows_that_differ_from_the_saved_panel", "sp400"], 232, 0)
    chk("wrapped_match_phase0.json", ["run_2_corrected_inputs", "expected", "sp400"], 233, 0)
    for kind, counts in (("plain", (19, 24, 18)), ("sticky", (15, 21, 20))):
        for hold, count in zip((21, 63, 126), counts):
            chk("p1g8_placebo_bar.json", ["counts_that_clear_both", f"{kind}, {hold} trading days"], count, 0)
    quoted("plain 19, 24 and 18; sticky 15, 21 and 20", "P1-G8")
    chk("p1c4_faster_path.json", ["parts", "d_t_incremental_21", "largest"], 1.6, 1, scale=1e15, shown="1.6e-15")
    chk("p1c4_faster_path.json", ["seconds", "fast"], 9.5, 1, shown="9.5 seconds where the exact way took 233")
    chk("p1c4_faster_path.json", ["seconds", "exact"], 233, 0)
    for row, sticky, plain in (("discovery", 26, 14), ("validation", 16, 14), ("incremental", 21, 11)):
        chk("p1g9_row_bars.json", ["rows", row, "fresh", "sticky", "clear_both"], sticky, 0)
        chk("p1g9_row_bars.json", ["rows", row, "fresh", "plain", "clear_both"], plain, 0)
    quoted("26, 16 and 21; plain 14, 14 and 11", "P1-G9")
    chk("p1g10_tier_b_bar.json", ["headline", "fresh", "sticky", "clear_both"], 17, 0, shown="sticky 17 and plain 8 clear both bars")
    chk("p1g10_tier_b_bar.json", ["headline", "fresh", "plain", "clear_both"], 8, 0)
    chk("p1g10_tier_b_bar.json", ["headline", "students_bar_at_half_a_percent"], 2.8707, 4, shown="2.8707")
    chk("p1g10_tier_b_bar.json", ["headline", "noise_bar_at_half_a_percent"], 3.2405, 4, shown="3.2405")
    chk("p1g10_tier_b_bar.json", ["headline", "noise_features"], 20000, 0, shown="20,000 noise features")
    chk("p1g10_tier_b_bar.json", ["headline", "fresh", "sticky", "features"], 4000, 0, shown="Of 4,000 fresh features")


def section_4_what_the_process_caught() -> None:
    said(LOG, "by a fresh subagent: 17 points", shown="It listed 17 points")
    said(LOG, "13 of 68 and 13 of 66, **19.1% and 19.7%", shown="13 of 68, 19.1%")
    said(LOG, "2 months of 68", shown="2 of 68 months")
    said(LOG, "**MEASURED: 0.064 s a parse**, on about 350,000 returns of stage 2: some six hours",
         shown="0.064 seconds a read, on about 350,000 returns, that is some six hours")
    said(LOG, "350,000 checks now take 7.6 s", shown="350,000 checks take 7.6 seconds")
    said(ARCHIVE, "3,041", shown="3,041 values, 0 differences")
    said(REG, "33 of 36", shown="33 of 36 counts inside the range")
    chk("p1g7_real_returns_4000.json", ["sticky, 21 trading days", "clear_the_bar"], 290, 0, shown="290 clear the Student's bar, 7.25%")
    chk("p1g7_real_returns_4000.json", ["sticky, 21 trading days", "/share"], 0.0725, 4)
    chk("p1g7_real_returns_4000.json", ["sticky, 21 trading days", "share_95pct_interval_exact_binomial"], 6.47, 2, scale=100.0,
        shown="(6.47% to 8.10%)")
    chk("p1g7_real_returns_4000.json", ["sticky, 21 trading days", "share_95pct_interval_exact_binomial"], 8.10, 2, scale=100.0)


def section_5_the_one_time_test() -> None:
    gates, result = "ws00_h2016_gates.json", "ws00_h2016.json"
    said(WS00, "68 of 68", shown="68 of 68 months for the S&P 500 and 66 of 66 for the S&P 400")
    said(WS00, "66 of 66")
    chk(gates, ["sp500", "comparability_check", "valuation_coverage"], 71.6, 1, scale=100.0, shown="71.6% and 75.5% of names")
    chk(gates, ["sp400", "comparability_check", "valuation_coverage"], 75.5, 1, scale=100.0)
    chk(gates, ["sp500", "comparability_check", "share_of_months"], 19.1, 1, scale=100.0, shown="19.1% and 19.7% of months")
    chk(gates, ["sp400", "comparability_check", "share_of_months"], 19.7, 1, scale=100.0)
    for index, mean, t, months, students, noise in (("sp500", -0.0066, -0.44, 68, 1.9960, 2.2887), ("sp400", -0.0192, -1.34, 66, 1.9971, 1.9965)):
        chk(result, ["indexes", index, "primary_test", "mean_ic"], mean, 4, shown=f"{mean:.4f}")
        chk(result, ["indexes", index, "primary_test", "/t"], t, 2, shown=f"{t:.2f}")
        chk(result, ["indexes", index, "primary_test", "n_dates"], months, 0)
        chk(result, ["indexes", index, "primary_test", "students_bar"], students, 4, shown=f"{students:.4f}")
        chk(result, ["indexes", index, "primary_test", "noise_bar"], noise, 4, shown=f"{noise:.4f}")
    said(WS00, "not shown in 2016-2021", shown="\"not shown in 2016-2021\"")
    for index, factor, mean, t in (("sp500", "valuation", 0.0113, 0.55), ("sp400", "valuation", 0.0068, 0.37),
                                   ("sp500", "momentum", -0.0230, -0.91), ("sp400", "momentum", -0.0236, -1.05)):
        chk(result, ["indexes", index, "secondary_tests", "a_each_factor_alone", factor], mean, 4)
        chk(result, ["indexes", index, "secondary_tests", "a_each_factor_alone", factor], t, 2)
    quoted("valuation +0.0113 (t 0.55) and +0.0068 (t 0.37); momentum -0.0230 (t -0.91) and -0.0236 (t -1.05)", "each factor alone")
    for index, mean, t in (("sp500", 0.0025, 0.14), ("sp400", -0.0119, -0.73)):
        chk(result, ["indexes", index, "secondary_tests", "h_months_entered_from_february_2017"], mean, 4)
        chk(result, ["indexes", index, "secondary_tests", "h_months_entered_from_february_2017"], t, 2)
    quoted("+0.0025 (t 0.14) and -0.0119 (t -0.73)", "(h)")
    chk(result, ["indexes", "sp400", "secondary_tests", "c_sector_neutral"], -0.0246, 4, shown="-0.0246 (t -2.06)")
    chk(result, ["indexes", "sp400", "secondary_tests", "c_sector_neutral"], -2.06, 2)
    said(WS00, "WS00-H2016 counts 2 and the program 41", shown="the program's count of tests is 41, and `WS00-H2016` counts 2")
    the_secondary_figures_counted(result)
    said_with_the_result(result)


def _figures(found) -> list[dict]:
    """Every figure in one part of the result file's secondary tests that has a t and a Student's bar of its own."""
    if not isinstance(found, dict):
        return []
    here = [found] if found.get("t") is not None and found.get("students_bar_shown") is not None else []
    return here + [figure for key, inner in found.items() if key not in ("other_offsets", "on_every_month_not_calibrated", "offsets")
                   for figure in _figures(inner)]


def the_secondary_figures_counted(result: str) -> None:
    """Added 12 Dec 2026 (the owner: "how many secondary figures the run gave, and how many past the bar chance alone
    would give"). A COUNT of the result file's own entries, and each entry's own level added up (5% over the number
    its bar is shared between): no figure of the run is computed again."""
    global N
    found = json.loads((R / result).read_text(encoding="utf-8"))["indexes"]
    own, failure_runs = [], []
    for index in ("sp500", "sp400"):
        for name, part in found[index]["secondary_tests"].items():
            (failure_runs if name.startswith("g_") else own).extend(_figures(part))
    past = [figure for figure in own if abs(figure["t"]) > figure["students_bar_shown"]]
    by_chance = sum(0.05 / figure.get("shared_between", 1) for figure in own)
    for what, got, expected, shown in (
            ("secondary figures with a t and a bar of their own", len(own), 24, "24 secondary figures with a t and a Student's bar of their own, 12 for each index"),
            ("held to a bar shared between four", sum(figure.get("shared_between", 1) == 4 for figure in own), 8, "Sixteen were held to a 5% bar and eight"),
            ("past their Student's bar", len(past), 1, "and one is past it"),
            ("by chance, each figure's own level added up", round(by_chance, 1), 0.9, "(16 x 0.05 + 8 x 0.0125 = 0.9)"),
            ("with the failure runs' figures", len(own) + len(failure_runs), 30, "it is 30 figures, and 1.2 by chance"),
            ("by chance with them", round(by_chance + 0.05 * len(failure_runs), 1), 1.2, None)):
        N += 1
        if got != expected:
            FAILS.append((result, what, expected, got))
            print(f"FAIL {result}: {what}: {got}, not {expected}")
        quoted(shown, (result, what))
    quoted("It is one of 24 secondary figures the run gave", "Section 1")


def said_with_the_result(result: str) -> None:
    """Added 12 Dec 2026: what the registry fixed to be said with the result (Section 5), and the limits that bear
    on the test (Section 7), each held to the result file or the registry's own words."""
    global N
    as_text = P1 + "results/" + result
    for index, mean, t, shown in (("sp500", -0.0020, -0.14, "S&P 500 -0.0020 (t -0.14) on 68 months"), ("sp400", -0.0171, -1.19, "S&P 400 -0.0171 (t -1.19) on 66")):
        chk(result, ["indexes", index, "secondary_tests", "i_price_only_beside_the_composite", "mean_ic"], mean, 4, shown=shown)
        chk(result, ["indexes", index, "secondary_tests", "i_price_only_beside_the_composite", "/t"], t, 2)
    chk(result, ["indexes", "sp500", "secondary_tests", "i_price_only_beside_the_composite", "n_dates"], 68, 0)
    chk(result, ["indexes", "sp400", "secondary_tests", "i_price_only_beside_the_composite", "n_dates"], 66, 0)
    said(ARCHIVE, "closes, which hold no dividend", shown="returns that hold no dividend")
    failure = ["indexes", "sp400", "secondary_tests", "g_failure_sensitivity"]
    for hold, reached in (("21", 1), ("63", 3), ("126", 7), ("252", 23)):
        chk(result, failure + [f"/{hold}/rows_reached"], reached, 0)
        chk(result, ["indexes", "sp500", "secondary_tests", "g_failure_sensitivity", f"/{hold}/rows_reached"], 0, 0)
    quoted("it reaches 1, 3, 7 and 23 member rows at 21, 63, 126 and 252 trading days", "(g)")
    for hold, mean, t in (("21", -0.0192, -1.34), ("63", -0.0385, -1.69), ("126", -0.0409, -1.25)):
        for run in ("-30%", "-100%"):
            chk(result, failure + [f"/{hold}/{run}/mean_ic"], mean, 4)
            chk(result, failure + [f"/{hold}/{run}/t"], t, 2)
        chk(result, failure + [f"/{hold}/the_result_it_stands_beside_mean_ic"], mean, 4)
    quoted("at 21 trading days -0.0192 (t -1.34), the result itself; at 63, -0.0385 (t -1.69); at 126, -0.0409 (t -1.25, where it was t -1.24)", "(g)")
    chk(result, ["indexes", "sp400", "secondary_tests", "e_longer_holds", "/126/t"], -1.24, 2)
    said(as_text, "That the failure check moves little is not 'failures do not matter'", shown="that the check moves little is not \"failures do not matter\"")
    said(as_text, "Most names that failed had left their index, for size, before their shares stopped trading",
         shown="Most names that failed had left their index, for size, before their shares stopped trading")
    said(WS00, "January 2016 is in the window on a composite of two factors, growth and profitability. It is scored on 31 December 2015, "
               "the day before the first bar, so no name has a valuation or a momentum score that month. By the registered words it "
               "passes the gates, and it stands as registered (the owner, 10 Dec 2026).",
         shown="January 2016 is in the window on a composite of two factors, growth and profitability. It is scored on 31 December 2015, "
               "the day before the first bar, so no name has a valuation or a momentum score that month. By the registered words it "
               "passes the gates, and it stands as registered (the owner, 10 Dec 2026).")
    said(WS00, "A pass would have been supporting evidence, not a clean holdout; this is not a pass.",
         shown="A pass would have been supporting evidence, not a clean holdout; this is not a pass.")
    said(ARCHIVE, "A pass is SUPPORTING EVIDENCE. It is not a clean holdout", shown="A pass is SUPPORTING EVIDENCE. It is not a clean holdout")
    said(ARCHIVE, "MAY HAVE BEEN SEEN", shown="MAY HAVE BEEN SEEN")
    # Section 7: the limits that bear on the test
    N += 1
    lines = json.loads((R / result).read_text(encoding="utf-8"))["said_with_the_result"]
    if len(lines) != 22:
        FAILS.append((result, "said_with_the_result", len(lines)))
        print(f"FAIL {result}: said_with_the_result holds {len(lines)} lines, not 22")
    quoted("`said_with_the_result` in `results/ws00_h2016.json`: 22 lines", result)
    chk(result, ["indexes", "sp500", "sector_source_of_the_scored_member_rows", "share_on_the_fallback"], 9.1, 1, scale=100.0,
        shown="9.1% of the scored S&P 500 member rows are on the fallback, and 24.9% of the S&P 400's")
    chk(result, ["indexes", "sp400", "sector_source_of_the_scored_member_rows", "share_on_the_fallback"], 24.9, 1, scale=100.0)
    said(as_text, "Sectors are today's labels applied to the past; names that left before 2021 are on the fallback")
    said(as_text, "OZK, CADE, SBNY and FRC have no facts file (235 member months)", shown="OZK, CADE, SBNY and FRC | 235 member months")
    said(as_text, "Before 2021 which company a ticker meant rests on the change log alone",
         shown="Before 2021, which company a ticker meant rests on the change log alone")
    said(ARCHIVE, "A ticker reused inside 2016-2020 by a company the log does not name would not be seen",
         shown="A ticker reused inside 2016-2020 by a company the log does not name would not be seen")
    said(as_text, "67 member months have no twelve-month momentum because of the lab's cuts: 32 by the three passes with no same-company join",
         shown="67 member months: 32 by the three passes with no same-company join, and 35 by a cut the engine may not read across")
    said(as_text, "35 by a cut the engine may not read across")
    said(as_text, "Coty's count from before its deal (13 member months)", shown="Coty's count is from before its deal (13 member months)")
    said(as_text, "Where a split's factor is close to 1 (SL Green, 0.97) whether a share count already stands on it",
         shown="Where a split's factor is close to 1 (SL Green, 0.97), whether a share count already stands on it can go either way: the size of that is the 3%")
    said(as_text, "the size of that is the 3%")


def section_7_known_limits() -> None:
    limits = "research/data/LIMITS.md"
    said(limits, "of 10,388 dividends or years", shown="Of 10,388 filed dividends or years checked, 249 were flagged (2.4%)")
    said(limits, "249 are flagged (2.4%)")
    said(limits, "about 6 times in 10", shown="about 6 times in 10")
    chk("other_companys_dividends_by_ruling.json", ["cades_own_dividend_the_series_lacks", "the_dividend_over_the_close_pct"], 0.69, 2,
        shown="0.20 a share, 0.69% of the close")
    chk("other_companys_dividends_by_ruling.json", ["cades_own_dividend_the_series_lacks", "member_months_whose_hold_contains_the_day",
                                                    "sp400", "/21/validation"], 1, 0, shown="One S&P 400 hold of 21 days")
    said(LOG, "cannot be shown to be under 1%", shown="it cannot be shown to be under 1%")
    said(LOG, "0.74%", shown="0.74% too high")
    rows(P1 + "dividends_listed_twice.csv", 2, where=("fix", "none"), shown="Two doubled-dividend days cannot be settled")
    said(LOG, "4 under COR and 31 under DOC", shown="4 and 31 rows")
    chk("p1g9_row_bars.json", ["rows", "discovery", "fresh", "sticky", "clear_both"], 26, 0, shown="26 where 20 is expected")


def section_8_what_was_found_after_the_test() -> None:
    sort = "data_check_2016_2021_sort.json"
    chk(sort, ["/rows"], 1137, 0, shown="1,137 holds differed")
    chk(sort, ["/names"], 75, 0, shown="in 75 names")
    said(LOG, "(960 rows with no other kind)", shown="960 of them")


def section_10_for_phase_2() -> None:
    check = "run_settings_check.json"
    for index in ("sp500", "sp400"):
        chk(check, ["what_the_settings_hold", index, "/months"], 132, 0)
        for split, count in (("discovery", 70), ("validation", 31), ("lockbox", 31)):
            chk(check, ["what_the_settings_hold", index, "months_by_split", split], count, 0)
    quoted("132 months: 70 of discovery, 31 of validation and 31 of the lockbox", "run_settings_check.json")
    global N
    N += 1
    found = json.loads((R / check).read_text(encoding="utf-8"))
    if not (found["passes"] and all(found["sp500_against_gate_checks_world"].values())):
        FAILS.append((check, "passes"))
        print(f"FAIL {check}: the S&P 500's settings are not the gate checks'")


def section_11_the_phase_4_list() -> None:
    import yaml

    listed = yaml.safe_load((REPO / WS00).read_text(encoding="utf-8"))["phase_4_list"]
    global N
    N += 1
    # 16 from 14 Dec 2026: items 14 to 16 added on the owner's rulings on report 01a (8.2, 8.6, 7.6), dated in the report.
    # 17 from 22 Dec 2026: item 17 added on his ruling on the check before the merge (M1's point 3), dated in the report.
    # 19 from 23 Dec 2026: items 18 and 19 added on his word of that day, dated in the report.
    if len(listed) != 19:
        FAILS.append(("phase_4_list", len(listed)))
        print(f"FAIL the Phase 4 list holds {len(listed)} items, not 19")
    quoted("holds 13 production items", "the Phase 4 list")
    quoted("The list now holds 16", "the Phase 4 list")
    quoted("so the list holds 17", "the Phase 4 list")
    quoted("so the list holds 19", "the Phase 4 list")
    said(WS00, "20 of 1,154 names", shown="20 of 1,154 names")


SECTIONS = [section_1_the_bottom_line, section_3_the_gate_checks, section_4_what_the_process_caught, section_5_the_one_time_test,
            section_6_the_data, section_7_known_limits,
            section_8_what_was_found_after_the_test, section_10_for_phase_2, section_11_the_phase_4_list]


def main() -> int:
    # It reads JSON, CSV and text only, so the network is closed while it runs (the owner, 14 Dec 2026, his word on C1's
    # reading 4: "bring it in line (with pull.no_network(): around its main)").
    with pull.no_network():
        for section in SECTIONS:
            section()
        print(f"{N} checks, {len(FAILS)} failed")
        return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
