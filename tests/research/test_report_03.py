"""The closing report (research/reports/03-closing.md) is held to the result files: its tables cell by cell, worked out again here from the entries' own reports, and the figures of its words one by one. Nothing
is run and no return is read."""
from __future__ import annotations

import csv
import hashlib
import json
import re
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parents[2]
AT = REPO / "research" / "workstreams"
REPORT = REPO / "research" / "reports" / "03-closing.md"
SIDES = ("sp500", "sp400")


def load(path: str) -> dict:
    return json.loads((AT / path).read_text(encoding="utf-8"))


def text(path: str) -> str:
    return " ".join((REPO / path).read_text(encoding="utf-8").split())


@pytest.fixture(scope="module")
def raw() -> str:
    return REPORT.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def words(raw) -> str:
    return " ".join(raw.split())


def section(raw: str, number: int) -> str:
    return raw.partition(f"\n## {number}. ")[2].partition("\n## ")[0]


def tables(part: str) -> list[list[list[str]]]:
    out, some = [], []
    for line in [*part.splitlines(), ""]:
        if line.startswith("|"):
            some.append([cell.strip() for cell in line.strip().strip("|").split("|")])
        elif some:
            out.append(some[2:])
            some = []
    return out


@pytest.fixture(scope="module")
def reports() -> dict:
    """{entry: {index: its recorded report}}, from the registry's own list of entries and files."""
    out = {}
    for name in ("ws_06", "ws_02", "ws_18"):
        for entry in yaml.safe_load((REPO / "research" / "registry" / f"{name}.yaml").read_text(encoding="utf-8"))["questions"]:
            out[entry["id"]] = {side: load(f"{name}/results/{entry['id']}_{side}.json") for side in SIDES}
    assert len(out) == 24
    return out


# --- the two result files ----------------------------------------------------------------------------------------

@pytest.mark.parametrize("name", ["false_discovery", "watchlist"])
def test_the_rule_and_the_files_read_are_still_as_they_were_when_the_step_was_made(name):
    found = load(f"phase_3/results/{name}.json")
    assert found["what_it_is"].strip().startswith("THE ") and f"research/workstreams/phase_3/{name}.py" in found["read"]
    for path, stands in found["read"].items():
        assert hashlib.sha256((REPO / path).read_bytes().replace(b"\r\n", b"\n")).hexdigest() == stands, path


def test_the_step_again_by_another_way(reports):
    found = load("phase_3/results/false_discovery.json")
    theirs = {name: one["sp500"]["fdr_input"]["p"] for name, one in reports.items()}
    for reading, ws00 in (("as_recorded", {name: one["p"] for name, one in found["readings"]["as_recorded"].items() if name.startswith("WS00")}), ("ws00_at_0", None)):
        ws00 = ws00 or dict.fromkeys([name for name in found["readings"][reading] if name.startswith("WS00")], 0.0)
        ps = {**ws00, **theirs}
        assert len(ws00) == 41 and len(ps) == 65 == found["tests"]
        in_order = sorted(ps.values())
        last = max((n for n, p in enumerate(in_order, 1) if p <= 0.10 * n / 65), default=0)
        assert {name for name, one in found["readings"][reading].items() if one["passes"]} == {name for name, p in ps.items() if last and p <= in_order[last - 1]}
        assert {name: one["p"] for name, one in found["readings"][reading].items()} == ps
        assert not any(found["readings"][reading][name]["passes"] for name in theirs)
    assert found["the_two_readings_part_on"] == [] and found["the_work_stops"] is False


def test_the_watchlist_again_by_another_way(reports):
    from scipy import stats

    found, on, other = load("phase_3/results/watchlist.json"), [], []
    for name, one in reports.items():
        large, mid = (one[side]["by_horizon"]["21"] for side in SIDES)
        sign = one["sp500"]["registered"]["predicted_sign"]
        rows = lambda at: [at["by_split"]["discovery"]["mean"], at["by_split"]["validation"]["mean"], at["incremental"]["ic"]["mean"]]      # noqa: E731
        if one["sp500"]["verdict_at_the_registered_tier"]["reads"] == "not shown" and all(sign * mean > 0 for mean in [*rows(large), mid["ic"]["mean"]]) and stats.t.sf(sign * large["ic"]["t"], large["ic"]["n_dates"] - 1) <= 0.05:
            on.append(name)
            other += [name] if all(sign * mean > 0 for mean in rows(mid)) else []
    assert found["on_the_list"] == {"ruling_l5_as_l7_reads_it": on, "the_other_reading": other} and on == ["WS02-NOA", "WS18-RDM"] and other == []
    assert found["changed_by_the_choice"] == on


# --- the report's tables --------------------------------------------------------------------------------------------

def test_the_report_is_what_its_words_and_the_result_files_make(raw):
    from research.workstreams.phase_3 import closing_report

    assert raw == closing_report.build() and "{{" not in raw


def test_the_table_of_the_step(raw, reports):
    found, (entries, ones) = load("phase_3/results/false_discovery.json"), tables(section(raw, 2))
    first, second = found["readings"]["as_recorded"], found["readings"]["ws00_at_0"]
    shown = [name for name in first if first[name]["p"] < 1]
    assert [row[0] for row in entries] == sorted(shown, key=lambda name: first[name]["p"]) and len(entries) == 26 and set(reports) < set(shown)
    for name, p, rank, line, passes, p0, rank0, line0, passes0 in entries:
        a, b = first[name], second[name]
        assert [p, rank, line, passes] == [f"{a['p']:.4f}", str(a["rank"]), f"{a['line']:.4f}", "yes" if a["passes"] else "no"]
        assert [p0, rank0, line0] == [f"{b['p']:.4f}", str(b["rank"]), f"{b['line']:.4f}"] and passes0 == ("no" if name in reports else "yes, set to 0")
    with open(AT / "phase_3" / "ws00_tests.csv", encoding="utf-8", newline="") as handle:
        rows = [row for row in csv.DictReader(handle) if row["has_a_headline"] == "no"]
    assert {row[0]: int(row[1]) for row in ones} == {name: sum(row["entry"] == name for row in rows) for name in {row["entry"] for row in rows}} and sum(int(row[1]) for row in ones) == 39
    assert all(first[row["test"]] == {"p": 1.0, "rank": 65, "line": pytest.approx(0.1), "passes": False} and second[row["test"]]["rank"] == 41 for row in rows)
    assert f"{second['WS00-S2']['line']:.4f}" == "0.0631"


def test_the_table_of_the_watchlist(raw, reports):
    rows, ranges = tables(section(raw, 3))
    found = load("phase_3/results/watchlist.json")
    assert [row[0] for row in rows] == list(reports)
    for name, *cells in rows:
        large, mid = (reports[name][side]["by_horizon"]["21"] for side in SIDES)
        means = [large["by_split"]["discovery"]["mean"], large["by_split"]["validation"]["mean"], large["incremental"]["ic"]["mean"], mid["ic"]["mean"]]
        more = [mid["by_split"]["discovery"]["mean"], mid["by_split"]["validation"]["mean"], mid["incremental"]["ic"]["mean"]]
        at = found["entries"][name]["conditions"]["S&P 500 t at or above its line"]["line"]
        cell = lambda mean, digits=4: f"{'yes' if mean > 0 else 'no'} ({mean:+.{digits}f})"      # noqa: E731
        assert cells[:4] == [cell(mean) for mean in means]
        assert cells[4] == f"{'yes' if large['ic']['t'] >= at else 'no'} ({large['ic']['t']:+.2f}; line {at:.2f})"
        assert cells[5] == " / ".join(f"{mean:+.4f}" for mean in more)
        assert cells[6] == {(True, False): "**on**; not on", (False, False): "not on; not on"}[found["entries"][name]["on_the_list"], found["entries"][name]["on_the_list_in_the_other_reading"]]
    bound = load("phase_2/results/returns_d_bound.json")["indexes"]["sp500"]["entries"]
    crossing = [name for name in reports if name in bound and bound[name]["headline_21"]["t_lowest"] < found["entries"][name]["conditions"]["S&P 500 t at or above its line"]["line"] <= bound[name]["headline_21"]["t_highest"]]
    assert [row[0] for row in ranges] == crossing == found["ranges_that_cross_the_line"]
    assert set(crossing) == {"WS02-NOA", "WS02-CFOA", *(f"WS06-{name}" for name in ("HIGH52", "INDMOM", "LOWVOL", "RESMOM", "REVIND", "RSI", "STEADY"))}
    for name, t, line, could in ranges:
        low, high = bound[name]["headline_21"]["t_lowest"], bound[name]["headline_21"]["t_highest"]
        assert t == f"{bound[name]['headline_21']['t']:+.2f}" and could == ("any" if high == float("inf") else f"{low:+.2f} to {high:+.2f}")
        assert line == f"{found['entries'][name]['conditions']['S&P 500 t at or above its line']['line']:.2f}"


def test_the_table_of_what_could_have_been_missed(raw):
    ws06 = json.loads((REPO / "research/reviews/ws_06/results/power_check.json").read_text(encoding="utf-8"))["each"]
    groups = {}
    for name, one in ws06.items():
        groups.setdefault(("WS-06", one["tier"]), []).append({size: one["formula"][size][one["tier"]] for size in ("0.01", "0.02", "0.03", "0.05")})
    for key, folder in (("WS-02", "ws_02"), ("WS-18", "ws_18")):
        for one in load(f"{folder}/results/power.json")["each"].values():
            groups.setdefault((key, one["tier"]), []).append(one["sp500"]["by_formula"])
    rows = tables(section(raw, 4))[0]
    assert [(row[0], row[1], int(row[2])) for row in rows] == [(key, tier, len(each)) for (key, tier), each in groups.items()] and sum(int(row[2]) for row in rows) == 24
    for row, each in zip(rows, groups.values()):
        for cell, size in zip(row[3:], ("0.01", "0.02", "0.03", "0.05")):
            low, high = min(one[size] for one in each), max(one[size] for one in each)
            assert cell == (f"{100 * low:.1f}%" if len(each) == 1 else f"{100 * low:.1f}% to {'over 99.9' if high > 0.999 else f'{100 * high:.1f}'}%")


def test_the_nine_verdicts_by_name_and_never_the_other_words(raw, words):
    indexes = load("phase_2/results/returns_d_bound.json")["indexes"]
    want = [(name, side) for side in SIDES for name, one in indexes[side]["entries"].items() if one["headline_21"]["the_verdict_could_change"] and (side == "sp500" or name == "WS00-H2016")]
    rows = tables(section(raw, 5))[0]
    assert sorted((row[0].partition(",")[0], row[1].replace("S&P ", "sp")) for row in rows) == sorted(want) and len(want) == 9
    assert "could have changed in the worst case" in words and not re.search(r"could not have changed", words)
    at = indexes["sp500"]["entries"]
    assert f"{at['WS06-SEASON']['headline_21']['t_highest']:+.2f}" == "+0.98" and f"{at['WS02-NOA']['headline_21']['t_highest']:+.2f}" == "+2.49"
    assert "its t reaches +0.98 at most" in words and "could reach +2.49, over both of its bars (1.98 and 2.25)" in words


# --- the figures of its words ------------------------------------------------------------------------------------------

def _held() -> list[tuple[str, bool]]:
    """(the report's words, whether their figure is the result file's)."""
    from research.lab import stats

    step = load("phase_3/results/false_discovery.json")
    as_is, at_0, lone = step["readings"]["as_recorded"], step["readings"]["ws00_at_0"], step["a_lone_entry_needs"]
    h2016 = {side: load("phase-1/results/ws00_h2016.json")["indexes"][side]["primary_test"] for side in SIDES}
    since = load("phase_2/results/returns_baseline_compare.json")["rule_2"]["tables"]
    now = {side: next(one["figures"]["composite"] for name, one in since.items() if name.startswith(side) and "with_the_returns_too" in name) for side in SIDES}
    monthly = load("ws-00/results/factor_tables.json")["sp500"]["M_21d"]
    dgpa = load("ws_02/results/WS02-DGPA_sp400.json")["by_horizon"]["21"]["ic"]
    lists = load("phase_3/results/watchlist.json")["entries"]
    months = load("phase_2/results/next_workstream_chances.json")["months_needed"]
    of = lambda one: f"{one['mean_ic']:+.4f} (t {one['t']:.2f})"                                 # noqa: E731
    pair = lambda one, n: (f"{one['mean_ic'][n]:+.4f}", f"{one['t'][n]:.2f}")                      # noqa: E731
    return [
        ("0 of the 65 pass", not any(one["passes"] for one in as_is.values())),
        ("The smallest p is WS18-RDM's, 0.0738, where a result that stands alone needs 0.0015 or less", min(as_is, key=lambda name: as_is[name]["p"]) == "WS18-RDM" and f"{as_is['WS18-RDM']['p']:.4f}" == "0.0738" and f"{lone['p']:.4f}" == "0.0015"),
        ("0.0738 against a line of 0.0646", f"{at_0['WS18-RDM']['line']:.4f}" == "0.0646"),
        ("41 of WS-00's, 13 of WS-06's, 8 of WS-02's and 3 of WS-18's", {name: count for name, count in step["counted_by_the_registry"].items() if count} == {"ws-00.yaml": 41, "ws_06.yaml": 13, "ws_02.yaml": 8, "ws_18.yaml": 3}),
        ("whose validation months there are at -0.0151", f"{lists['WS02-NOA']['asked_by_the_other_reading_too']['S&P 400 validation']['figure']:+.4f}" == "-0.0151"),
        ("whose incremental row there is at -0.0003", f"{lists['WS18-RDM']['asked_by_the_other_reading_too']['S&P 400 incremental row']['figure']:+.4f}" == "-0.0003"),
        ("(-0.0230, t -2.32)", of(dgpa | {"mean_ic": dgpa["mean"]}) == "-0.0230 (t -2.32)"),
        (f"S&P 500 {of(h2016['sp500'])}, S&P 400 {of(h2016['sp400'])}", not any(one["clears_both"] for one in h2016.values())),
        (f"2021 to 2026: {pair(now['sp500'], 1)[0]} (t {pair(now['sp500'], 1)[1]}) and {pair(now['sp400'], 1)[0]} (t {pair(now['sp400'], 1)[1]}), where the bar is 2.00", now["sp500"]["bar"] == 2.0),
        (f"at {pair(now['sp500'], 0)[0]} in the S&P 500, and moved it from {pair(now['sp400'], 0)[0]} to {pair(now['sp400'], 1)[0]} in the S&P 400", pair(now["sp500"], 0)[0] == pair(now["sp500"], 1)[0]),
        ("and 1.17 at one month", f"{monthly['baseline_total']['valuation']['raw']['t_stat']:.2f}" == "1.17"),
        ("somewhere between 155 and 370", (months["filed tier A"]["0.02"]["0.5"], months["price tier A"]["0.02"]["0.5"]) == (155, 370)),
        ("whose largest one-month t is 2.01, and WS00-M1, 1.60", "+0.0296 (t 2.01)" in text("research/registry/ws-00.yaml") and "+0.0244 (1.60)" in text("research/registry/ws-00.yaml")),
        ("over 65 tests, at 10%",step["level"] == 0.10 and stats.students_p(lone["t"], 100) == pytest.approx(0.10 / 65)),
    ]


@pytest.mark.parametrize("n", range(14))
def test_a_figure_of_its_words(words, n):
    says, stands = _held()[n]
    assert says in words and stands, says


@pytest.mark.parametrize("ours, theirs, where", [
    ("8.6 points a year lower, on average", "by 8.6 points a year on average", "research/reports/00-audit.md"),
    ("5.9% to 18.9% a year against 17.2% to 25.7%, where SPY gave 13.4%", "17.2% to 25.7% a year. On corrected scores and true members: 5.9% to 18.9%", "research/reports/00-audit.md"),
    ("9.21% a year against SPY's 10.68%, with a largest fall of -32.3% against -55.2%", "9.21% a year against SPY's 10.68%. Largest fall -32.3% against -55.2%", "research/reports/00-audit.md"),
    ("The best Deflated Sharpe Ratio is 0.18, and the bar is 0.95", "0.88 on the platform's scores and 0.18 on corrected ones. The bar is 0.95", "research/reports/00-audit.md"),
    ("130 of golden cross's 131 decisions", "golden cross 130 of 131 runs", "research/reports/00-audit.md"),
    ("cost 17.9 basis points on average against the official open; the middle one cost 2.0", "Fills cost 17.9 basis points on average** against the official open (224 fills; median 2.0)", "research/reports/00-audit.md"),
    ("at its 1% point", "Top 15 is at the 1% point", "research/reports/00-audit.md"),
    ("The gap was +0.023 as the monthly job measures it, and +0.001 on the true members", "+0.023 as the platform measures it and +0.001 on the corrected universe", "research/reports/00-audit.md"),
    ("They carry 25% of its weight", "Those two carry 25% of the live score's weight and have never been tested", "research/reports/00-audit.md"),
    ("In 2016 to 2021 it is 0.55", "valuation +0.0113, t 0.55", "research/registry/ws-00.yaml"),
    ("its t is 1.05 on the job's own dates", "valuation, falls from t 3.11 to t 1.05", "research/reports/00-audit.md"),
    ("7.25% of made-up signals passed it where 5% is honest", "290 clear the Student's bar, 7.25%", "research/reports/01-factor-lab.md"),
    ("in 2012 the filings gave all three of the score's accounting parts for 37%", "37% in 2012", "research/PROGRAM.md"),
    ("it takes about 16 years to reach a t of 2, and at 0.3 about 44", "| 0.5 (top-quartile manager) | 16 | 36 | | 0.3 (realistic long-only score after costs) | 44 | 100 |", "research/literature/ws-15-portfolio.md"),
    ("The owner approved labels for 38 features", "38 rows labelled", "research/reports/00-audit.md"),
    ("on about 84% of dates", "about 84% of name-dates", "research/HANDOFF.md"),
    ("gives no second run, no place in the score, the site or a bot, and no claim. It names what to look at first if the search opens again.", "gives no second run, no place in the score, the site or a bot, and no claim. It names what to look at first if the search opens again.", "research/LOG.md")])
def test_what_it_takes_from_a_report_is_there(words, ours, theirs, where):
    assert ours in words.replace("**", "") and theirs.replace("**", "") in text(where).replace("**", "")


def test_the_bots_table_is_report_00s(raw):
    theirs = (REPO / "research/reports/00-audit.md").read_text(encoding="utf-8").partition("### 6.1 Live")[2]
    assert tables(section(raw, 7))[0] == tables(theirs)[0] and len(tables(theirs)[0]) == 5
    assert sum(row[2].startswith("-") for row in tables(theirs)[0]) == 4 and "**Four trail SPY." in raw


@pytest.mark.parametrize("path, says", [
    ("README.md", ["Real, but faint", "About **two-thirds is genuine stock selection**", "The composite works"]),
    ("app/pages/2_screener.py", ["where the S&P 500 shows a \" \"faint but real tilt"]), ("app/pages/6_validation.py", ["A corrected test \" \"is being built."])])
def test_the_sites_words_it_quotes_are_the_files_own_today(path, says):
    assert all(one in text(path) for one in says)


def test_the_rest_of_the_count_and_the_calls():
    log, hand = text("research/LOG.md"), text("research/reports/02d-returns.md")
    assert "67 calls were made at SEC" in hand and 67 + 30 + 40 + 3 == 140 and 26 + 3 == 29 and "SEC" in log
    assert len(yaml.safe_load((REPO / "research/registry/ws-00.yaml").read_text(encoding="utf-8"))["phase_4_list"]) == 20


def test_it_has_what_the_hand_over_asked_for(raw, words):
    for says in ("when every result was known", "with the results of WS-06 and WS-02 known and those of WS-18 not", "Phase 3 ends with this report", "The lockbox stays closed and unread for a later search",
                 "On the side that was not predicted".lower(), "None is proposed here", "No second look at any signal is proposed"):
        assert says in words
    assert len(tables(section(raw, 12))[0]) == 6 and [row[1].split("**")[1] for row in tables(section(raw, 12))[0]] == [
        "Met", "Met for the three that ran, and no longer asked for the rest", "Not met", "Not met", "Not met", "Not met on the site"]
    first = section(raw, 1)
    assert len(first.split()) < 620 and not re.search(r"WS-?\d\d|\bIC\b|lockbox|incremental|discovery|Student", first), "the first page is for a reader who has not followed the program"
