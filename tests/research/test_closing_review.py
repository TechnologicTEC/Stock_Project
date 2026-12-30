"""
The check of the closing report (research/reviews/closing_report/checks.py): its own rules, on made-up cases. The real
files are read by the script, once, and what it found is in its result file. Nothing here reads a return.
"""
from __future__ import annotations

import pytest

from research.reviews.closing_report import checks as c


def test_the_step_passes_every_p_up_to_the_largest_one_under_its_own_line():
    out = c.step_up({"a": 0.001, "b": 0.03, "c": 0.04, "d": 0.5}, 0.10)          # the lines: 0.025, 0.05, 0.075, 0.1
    assert [out[k]["passes"] for k in "abcd"] == [True, True, True, False]
    assert out["b"]["rank"] == 2 and out["b"]["line"] == pytest.approx(0.05)


def test_a_p_over_its_own_line_passes_under_a_larger_one_that_is_under_its_own():
    out = c.step_up({"a": 0.04, "b": 0.05, "c": 0.9}, 0.10)                      # the lines: 0.0333, 0.0667, 0.1
    assert out["a"]["p"] > out["a"]["line"] and [out[k]["passes"] for k in "abc"] == [True, True, False]


def test_nothing_passes_when_every_p_is_over_its_line_and_equal_ps_share_the_highest_rank():
    out = c.step_up({"a": 0.2, "b": 0.2, "c": 1.0, "d": 1.0}, 0.10)
    assert not any(row["passes"] for row in out.values())
    assert out["a"]["rank"] == out["b"]["rank"] == 2 and out["c"]["rank"] == out["d"]["rank"] == 4
    assert all(row["passes"] for row in c.step_up({"a": 0.0, "b": 0.0, "c": 0.0}, 0.10).values())


def test_students_p_is_two_sided_at_the_months_less_one_and_the_line_is_one_sided():
    assert c.students_p(2.000298, 61) == pytest.approx(0.05, abs=1e-5) and c.students_p(-2.000298, 61) == c.students_p(2.000298, 61)
    assert c.students_p(0.0, 61) == pytest.approx(1.0)
    assert c.one_sided_line(101) == pytest.approx(1.660234, abs=1e-5)


def test_a_mean_is_on_the_predicted_side_only_above_zero_once_the_sign_is_in():
    assert c.on_side(0.01, 1) and c.on_side(-0.01, -1)
    assert not c.on_side(-0.01, 1) and not c.on_side(0.0, 1) and not c.on_side(0.01, -1)


def _entry(**changed):
    entry = {"sign": 1, "promoted": False, "discovery": 0.01, "validation": 0.01, "incremental": 0.01, "sp400": 0.01, "t": 2.0, "months": 101,
             "sp400_discovery": 0.01, "sp400_validation": 0.01, "sp400_incremental": 0.01}
    entry.update(changed)
    return entry


@pytest.mark.parametrize("changed, l7, other", [
    ({}, True, True),
    ({"sp400_validation": -0.0151}, True, False), ({"sp400_incremental": -0.0003}, True, False), ({"sp400_discovery": 0.0}, True, False),
    ({"validation": -0.0001}, False, False), ({"incremental": -0.01}, False, False), ({"discovery": -0.01}, False, False),
    ({"sp400": -0.002}, False, False), ({"t": 1.44}, False, False), ({"promoted": True}, False, False),
    ({"sign": -1}, False, False),
])
def test_the_watchlist_needs_every_condition_and_the_other_reading_three_more(changed, l7, other):
    assert c.on_the_list(_entry(**changed)) == {"as_l7_reads_it": l7, "the_other_reading": other}


def test_a_t_exactly_on_its_line_is_on_the_list():
    assert c.on_the_list(_entry(t=c.one_sided_line(101)))["as_l7_reads_it"]


def test_a_range_crosses_its_line_only_with_an_end_on_each_side_and_an_unknown_range_always_does():
    assert c.crosses(1.30, 2.49, 1.66) and c.crosses(float("-inf"), float("inf"), 1.66) and c.crosses(None, None, 1.66)
    assert not c.crosses(0.43, 1.34, 1.66) and not c.crosses(1.70, 2.50, 1.66)


def test_a_table_is_found_by_its_first_header_cell_and_ends_at_the_first_line_that_is_not_a_row():
    text = "words\n\n| Test | p |\n| --- | --- |\n| A | 0.1 |\n| B | 0.2 |\n\n| Entry | t |\n|---|---|\n| C | 1.0 |\nmore words\n"
    assert c.table_after(text, "Test") == [["A", "0.1"], ["B", "0.2"]] and c.table_after(text, "Entry") == [["C", "1.0"]]
    with pytest.raises(LookupError):
        c.table_after(text, "No such table")


def test_the_count_takes_a_number_or_a_later_dated_count_and_leaves_out_gates_and_harness_checks():
    registry = {"ws-00.yaml": {"gates": [{"id": "G1", "n_variants_tried": 5}],
                               "questions": [{"id": "S1", "n_variants_tried": 2}, {"id": "U0", "n_variants_tried": None},
                                             {"id": "BT", "n_variants_tried": "16 runs, 1 and 1"}],
                               "pre_registered": [{"id": "H", "n_variants_tried": 2}],
                               "counts_added_8_dec": {"BT": {"n_variants_tried": 18}, "U0": {"n_variants_tried": 0}}},
                "ws_06.yaml": {"questions": [{"id": "A", "n_variants_tried": 1}, {"id": "N", "n_variants_tried": 1, "harness_check": True}]}}
    count = c.count_tests(registry)
    assert count["total"] == 23 and count["by_file"] == {"ws-00.yaml": 22, "ws_06.yaml": 1}
    assert count["by_entry"] == {"S1": 2, "U0": 0, "BT": 18, "H": 2, "A": 1} and count["no_count"] == []
    assert c.count_tests({"x.yaml": {"questions": [{"id": "Q", "n_variants_tried": "some"}]}})["no_count"] == ["Q"]


def test_a_section_runs_from_its_heading_to_the_next_of_its_level_or_higher():
    text = "# top\n\n## 5. five\na\n\n## 6. six\nb\n### 6.1 inside\nc\n\n## 7. seven\nd\n"
    assert c.cut_section(text, "## 6. ") == "## 6. six\nb\n### 6.1 inside\nc\n\n"
    with pytest.raises(LookupError):
        c.cut_section(text, "## 8. ")


def test_the_moved_sections_are_word_for_word_and_one_changed_word_is_seen():
    old = "# title\nopening\n\n## one\na\n\n## kept\nk\n\n## two\nb\n"
    archive = "# archive\nnote\n\n---\n\n# title\nopening\n\n## one\na\n\n## two\nb\n"
    assert c.moved_word_for_word(old, archive, kept=("## kept",)) == {"word_for_word": True, "sections_moved": 2, "first_difference": None}
    changed = c.moved_word_for_word(old, archive.replace("\nb\n", "\nB\n"), kept=("## kept",))
    assert changed["word_for_word"] is False and changed["first_difference"] == {"line": 8, "expected": "b", "found": "B"}


def test_a_held_row_needs_the_reports_words_in_the_report_and_the_sources_in_the_source(tmp_path):
    (tmp_path / "source.md").write_text("The highest Deflated Sharpe\nRatio is 0.88 on the platform's scores and 0.18 on corrected ones.", encoding="utf-8")
    (tmp_path / "source.json").write_text('{"a": {"b": [1.0, 0.0738499]}}', encoding="utf-8")
    report = "The best Deflated Sharpe Ratio\nis 0.18, and the bar is 0.95."
    text = {"id": "1", "report_words": "The best Deflated Sharpe Ratio is 0.18", "kind": "text", "source": "source.md", "where": "", "expect": "Deflated Sharpe Ratio is 0.88 on the platform's scores"}
    assert c.held(text, report, tmp_path) == {"in_the_report": True, "in_the_source": True, "found": None}
    assert c.held({**text, "expect": "Ratio is 0.99"}, report, tmp_path)["in_the_source"] is False
    assert c.held({**text, "report_words": "The best ratio is 0.88"}, report, tmp_path)["in_the_report"] is False
    number = {"id": "2", "report_words": "", "kind": "json:.4f", "source": "source.json", "where": "a/b/1", "expect": "0.0738"}
    assert c.held(number, report, tmp_path) == {"in_the_report": True, "in_the_source": True, "found": "0.0738"}
    assert c.held({**number, "expect": "0.0739"}, report, tmp_path) == {"in_the_report": True, "in_the_source": False, "found": "0.0738"}
    assert c.held({**number, "where": "a/x"}, report, tmp_path)["found"] == "no such path"


def test_the_places_on_the_site_are_held_to_their_own_lines(tmp_path):
    (tmp_path / "page.py").write_text('x = 1\nst.warning(\n    f"shows a faint "\n    "but real tilt. "\n)\n', encoding="utf-8")
    row = {"id": "B9", "file": "page.py", "first_line": "3", "last_line": "4", "words": "shows a faint but real tilt."}
    assert c.site_words_held(row, tmp_path) is True
    assert c.site_words_held({**row, "first_line": "1", "last_line": "2"}, tmp_path) is False
    assert c.site_words_held({**row, "words": "shows a real tilt."}, tmp_path) is False
