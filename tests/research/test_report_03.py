"""The closing report (research/reports/03-closing.md) is held to the result files: its tables cell by cell, worked out again here from the entries' own reports, and the figures of its words one by one. Nothing
is run and no return is read."""
from __future__ import annotations

import csv
import hashlib
import json
import re
import subprocess
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parents[2]
AT = REPO / "research" / "workstreams"
REPORT = REPO / "research" / "reports" / "03-closing.md"
SIDES = ("sp500", "sp400")


def load(path: str) -> dict:
    return json.loads((AT / path).read_text(encoding="utf-8"))


# The report is a record of its day: what it quotes from the site is read as the site's files stood when it was written.
SITE, WRITTEN_AT = ("README.md", "app/", "engine/"), "2c9844d"


def text(path: str) -> str:
    if path.startswith(SITE):
        return " ".join(subprocess.run(["git", "show", f"{WRITTEN_AT}:{path}"], cwd=REPO, capture_output=True, check=True).stdout.decode("utf-8").split())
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
    ("The best Deflated Sharpe Ratio on corrected scores is 0.18 (0.88 on the site's), and the bar is 0.95", "0.88 on the platform's scores and 0.18 on corrected ones. The bar is 0.95", "research/reports/00-audit.md"),
    ("130 of golden cross's 131 decisions", "golden cross 130 of 131 runs", "research/reports/00-audit.md"),
    ("Orders queued for the open cost 17.9 basis points on average against the official open (224 fills): 7.2 when filled in the first minute and 32.0 later. The middle one cost 2.0.", "Fills cost 17.9 basis points on average** against the official open (224 fills; median 2.0). Filled inside the first minute: 7.2. Filled later: 32.0.", "research/reports/00-audit.md"),
    ("Orders queued for the open", "224 fills queued for the open cost +17.9 basis points on average", "research/registry/ws-00.yaml"),
    ("Over 58 months to 31 Jul 2026, backtests on the corrected scores", "Top 15, Strong Buy, top decile, 58 months to 31 Jul 2026.", "research/reports/00-audit.md"),
    ("They are backtests of the four-factor score, and the bots trade the six-factor one: a stand-in, as report 00 says.", "These are four-factor backtests of six-factor bots. They are a proxy.", "research/reports/00-audit.md"),
    ("42 of 42 of creator's, and 6 of 6 for each of the three bots that buy on the score. Six runs each is a thin check.", "top 15, Strong Buy and top decile 6 of 6 each; creator 42 of 42.", "research/reports/00-audit.md"),
    ("Its -3.00% is before a SPY dividend of 0.25 points that the account was owed and not paid.", "$24.79 was due. That is 0.25 points on $10,000. It had not been paid", "research/reports/00-audit.md"),
    ("Those are the waits for an even chance. The note calls 16 years optimistic.", "would produce t = 2 *on average*", "research/literature/ws-15-portfolio.md"),
    ("The note calls 16 years optimistic.", "So 16 years is optimistic.", "research/literature/ws-15-portfolio.md"),
    ("for 37% of the companies that were in an index in 2021 to 2026", "These are names that were in an index in 2021-26, not the members of each earlier year.", "research/reports/00-audit.md"),
    ("(WS00-R1: -5.64)", "Composite S&P 500 -0.0041 (-3.97) and -0.0029 (-5.64)", "research/registry/ws-00.yaml"),
    ("(Phase 0 measured the first as +0.0274, t 1.80, which is what Section 2 reads.)", "S&P 500 composite +0.0327 (2.09), +0.0274 (1.80)", "research/registry/ws-00.yaml"),
    ("+0.023 by the site's method at one month (today's lists, its market cap, prices alone)", "Platform version (today's lists, engine cap, price-only): S&P 500 composite +0.0298 (t 1.90), S&P 400 +0.0071 (0.54); gap +0.0227 (t 1.90).", "research/registry/ws-00.yaml"),
    ("In large companies 0.02 to 0.05 that holds up on new data is good.", "+0.02 to +0.05 that holds up out of sample is a good result", "research/PROGRAM.md"),
    ("a sixth on 25 and 26 Dec, mostly for the deals, and a seventh on 28 Dec for ruled share counts and the returns", "952 of 119,347 rows changed, each put down to one ruling: a deal 634", "research/LOG.md"),
    ("a seventh on 28 Dec for ruled share counts and the returns", "115 of 119,347 rows changed, 81 by the ruled counts and 34 by the returns", "research/LOG.md"),
    ("five by 11 Dec", "- **The universe table, the fifth build** (the fourth kept as `_build4`).", "research/CHANGELOG.md"),
    ("from 5 to 28 Dec 2026", "## 2026-12-05 · Lead · Task 2.12, the universe table: built", "research/archive/LOG-archive.md"),
    ("Phase 4 lists the pages and the words from the site itself.", "Which pages and words is for Phase 4 to list from the site itself.", "research/registry/ws-00.yaml"),
    ("WS-18 took three ideas from two of them.", "The last ideas of the search, two of WS-07's and one of WS-01's", "research/PROGRAM.md"),
    ("which is no part of a tier's rule", "The verdicts at 63 and 126 trading days stay**, by both bars on the fixed offset. They are not part of a tier's rule.", "research/PROGRAM.md"),
    ("The rate was measured on the monthly job's figures, with both errors in. The lean is switched off in the code", "OUTLOOK_LEAN_LOCKED = True", "engine/projections.py"),
    ("One stock's own dates cannot say, as the page itself says", "so this is too noisy to judge the rating by", "engine/screener_validation.py"),
    ("news sentiment only if its box is ticked", "Include news sentiment (queries GDELT on BigQuery — slower, uses your free quota)\", value=False,", "app/pages/6_validation.py"),
    ("on what the page itself calls a small sample.", "It's a single ticker and a small sample", "app/pages/6_validation.py"),
    ("though its \"the edge is smaller\" still speaks of an edge", "On corrected data the edge is smaller and not statistically significant.", "app/pages/6_validation.py"),
    ("at its 1% point", "Top 15 is at the 1% point", "research/reports/00-audit.md"),
    ("and +0.001 on the true members", "+0.023 as the platform measures it and +0.001 on the corrected universe", "research/reports/00-audit.md"),
    ("They carry 25% of its weight", "Those two carry 25% of the live score's weight and have never been tested", "research/reports/00-audit.md"),
    ("In 2016 to 2021 it is 0.55", "valuation +0.0113, t 0.55", "research/registry/ws-00.yaml"),
    ("its t is 1.05 on the job's own dates", "valuation, falls from t 3.11 to t 1.05", "research/reports/00-audit.md"),
    ("7.25% of made-up signals passed it where 5% is honest", "290 clear the Student's bar, 7.25%", "research/reports/01-factor-lab.md"),
    ("in 2012 the filings gave all three of the score's accounting parts for 37%", "37% in 2012", "research/PROGRAM.md"),
    ("it takes about 16 years to reach a t of 2, and at 0.3 about 44", "| 0.5 (top-quartile manager) | 16 | 36 | | 0.3 (realistic long-only score after costs) | 44 | 100 |", "research/literature/ws-15-portfolio.md"),
    ("The owner approved labels for 38 features", "38 rows labelled", "research/reports/00-audit.md"),
    ("on about 84% of name-dates", "about 84% of name-dates", "research/HANDOFF.md"),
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
def test_the_sites_words_it_quotes_are_the_files_own_on_its_day(path, says):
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


# --- the eighteen issues of its check, settled by rulings L10 and L12 (research/reviews/closing_report_review.md) --------------

@pytest.mark.parametrize("issue, at, says, gone", [
    (1, 1, "That is all it means. Which reading of the rule to use was settled after every result was known, and that choice decides the whole list: by the other reading, which asks for three more signs in the S&P 400, neither would be on it.", "slightly stricter"),
    (2, 6, "These three are examples, not the whole list. The check of this report found 37 places: `research/reviews/closing_report/site_words.csv`. Phase 4 lists the pages and the words from the site itself.", None),
    (2, 6, "is not significant, though its \"the edge is smaller\" still speaks of an edge. It also says", "is not significant. It also says"),
    (2, 6, "| \"A point of score has been worth about +0.28% a year\" (the projection's lean) | No | The rate was measured on the monthly job's figures, with both errors in. The lean is switched off in the code, and the words still stand |", None),
    (2, 6, "| \"The score has shown predictive power for this stock\" | No | One stock's own dates cannot say, as the page itself says, and the program did not test it |", None),
    (3, 6, "| \"In 2016 to 2021 the score pointed the wrong way and since 2021 the right way, each time by no more than luck alone could give\" | Yes, with both periods given together |", "Yes, with both halves"),
    (3, 6, "| \"Two of its six parts, news sentiment and analysts, are left out of the index validation and were not tested by the research program\" | Yes |", "have never been tested against returns"),
    (3, 6, "(report 00, Section 1). The site's own test of one stock uses analysts, and news sentiment only if its box is ticked, on what the page itself calls a small sample. |", "too few to judge by"),
    (4, 4, "held for one month. At 63 and 126 trading days each report also gives a verdict, on dates whose holds do not overlap, which is no part of a tier's rule. Of those 96 verdicts 7 clear both bars, where luck alone gives about 5: 2 on the predicted side (WS02-NOA in the S&P 500 and WS06-REVIND in the S&P 400, both at 126 trading days) and 5 on the other. Small companies and other definitions were not judged.", "Longer holds, small companies"),
    (5, 7, "The simulator gives back 130 of golden cross's 131 decisions, 42 of 42 of creator's, and 6 of 6 for each of the three bots that buy on the score. Six runs each is a thin check.", "every one of the other four's that was checked"),
    (5, 7, "and the bar is 0.95. They are backtests of the four-factor score, and the bots trade the six-factor one: a stand-in, as report 00 says.", None),
    (6, 10, "| Seven builds of the universe table, from 5 to 28 Dec 2026: five by 11 Dec, a sixth on 25 and 26 Dec, mostly for the deals, and a seventh on 28 Dec for ruled share counts and the returns |", "Seven builds of the universe table, 25 to 28 Dec 2026"),
    (7, 11, "skip a quarter on about 84% of name-dates", "84% of dates"),
    (8, 2, "The second reading covers both. Some of the 39 have a large t of their own as a paired difference (WS00-R1: -5.64). Each measures an error in the data and not a signal, and the second reading covers them too.", None),
    (9, 6, "where the bar is 2.00. (Phase 0 measured the first as +0.0274, t 1.80, which is what Section 2 reads.) |", None),
    (10, 6, "The gap was +0.023 by the site's method at one month (today's lists, its market cap, prices alone), and +0.001 on the true members", "as the monthly job measures it"),
    (11, 7, "Over 58 months to 31 Jul 2026, backtests on the corrected scores", "The best Deflated Sharpe Ratio is 0.18"),
    (12, 7, "Orders queued for the open cost 17.9 basis points on average against the official open (224 fills): 7.2 when filled in the first minute and 32.0 later. The middle one cost 2.0.", "Orders filled at the open"),
    (13, 7, "Section 10). Those are the waits for an even chance. The note calls 16 years optimistic.", None),
    (14, 7, "so its result is SPY's. Its -3.00% is before a SPY dividend of 0.25 points that the account was owed and not paid.", None),
    (15, 4, "It is no answer about the ideas of the workstreams that never opened: valuation, debt, earnings surprises, analysts, investment and issuance, insiders, filing text, news, short interest, macro and events. WS-18 took three ideas from two of them.", "ideas that were never tested"),
    (16, 1, "In large companies 0.02 to 0.05 that holds up on new data is good.", "held for years"),
    (17, 8, "for 37% of the companies that were in an index in 2021 to 2026.", "for 37% of the companies."),
    (18, 1, "Then 24 new signals, two of them averages of the others: 13 from prices", None),
    (18, 10, "for six of them the bound turns on a move that is not known, and for four of those it settles nothing", "nothing narrower is known")])
def test_each_of_the_eighteen_issues_is_settled_where_it_was_found(raw, words, issue, at, says, gone):
    assert says in " ".join(section(raw, at).replace("**", "").split()), f"issue {issue}"
    assert gone is None or gone not in words.replace("**", ""), f"issue {issue}: the old words are still there"


def test_the_longer_holds_are_counted_again_from_the_48_reports(reports):
    each = [(name, side, hold, one[side]["by_horizon"][hold]["ic"]["non_overlapping"]["both_bars"], one["sp500"]["registered"]["predicted_sign"]) for name, one in reports.items() for side in SIDES for hold in ("63", "126")]
    clear = [(name, side, hold, bars["t"] * sign > 0) for name, side, hold, bars, sign in each if bars["clears_both"]]
    assert (len(each), len(clear), round(0.05 * len(each))) == (96, 7, 5)
    assert {row[:3] for row in clear if row[3]} == {("WS02-NOA", "sp500", "126"), ("WS06-REVIND", "sp400", "126")} and sum(not row[3] for row in clear) == 5


def test_the_words_on_longer_holds_say_no_more_than_was_found(raw):
    """Said with rulings L10 and L11: they are not evidence for any entry, and no second look follows from them."""
    said = section(raw, 4).partition("At 63 and 126 trading days")[2].partition("Small companies")[0]
    assert said and not re.search(r"evidence|promising|suggest|worth|works|look again|second look", said)
    assert raw.count("WS06-REVIND in the S&P 400") == 1


def test_the_counts_the_new_words_give():
    with open(REPO / "research/reviews/closing_report/site_words.csv", encoding="utf-8", newline="") as handle:
        assert len(list(csv.DictReader(handle))) == 37
    bound = load("phase_2/results/returns_d_bound.json")["indexes"]
    nine = [bound["sp500"]["entries"][name] for name in ("WS06-INDMOM", "WS06-RESMOM", "WS06-REVIND", "WS06-SEASON", "WS02-ACCR", "WS02-NOA", "P1-KNOWN-NULL-3", "WS00-H2016")] + [bound["sp400"]["entries"]["WS00-H2016"]]
    assert all(one["headline_21"]["the_verdict_could_change"] for one in nine) and sum(one["headline_21"]["of_it_from_the_features_unknown_moves"] > 0 for one in nine) == 6
    assert "For INDMOM, RESMOM, REVIND and SEASON the bound settles nothing" in text("research/LOG.md")
    asked = load("phase_3/results/watchlist.json")["entries"]["WS02-NOA"]["asked_by_the_other_reading_too"]
    assert len(asked) == 3 and all(name.startswith("S&P 400") for name in asked)


def test_the_ideas_named_are_those_of_the_workstreams_that_never_opened():
    plan = text("research/PROGRAM.md")
    for heading in ("WS-01: Valuation", "WS-03: Debt", "WS-04: Earnings, surprises", "WS-05: Analysts", "WS-07: Investment, issuance", "WS-08: Insiders", "WS-09: Text and filings", "WS-10: News", "WS-11: Short interest", "WS-12: Macro", "WS-13: Events"):
        assert f"### {heading}" in plan and not list((REPO / "research/registry").glob(f"ws_{heading[3:5]}*")), heading
