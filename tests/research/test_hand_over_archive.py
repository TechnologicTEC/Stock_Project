"""The hand-over shortened on 30 Dec 2026: what was moved is word for word in the archive, and PROGRAM.md points to the closing report with its Section 6 untouched."""
from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

from research.workstreams.phase_3 import hand_over_archive as move

REPO = Path(__file__).resolve().parents[2]
OLD = "# A title\n\nAn opening.\n\n## Open points for the lead\n\n- one\n\n## Done\n\nwords\n\n## Known limits that stand\n\n- two\n## For the lead\n\nthree\n\n## Done too\n\nmore\n"
# Of the opening and the fifteen sections as `git show 2c9844d:research/HANDOFF.md` gives them, and of PROGRAM.md's Section 6 there.
MOVED = "e66f616f9a13a7ed02e174eaaacce1dac6247582360175ca9ae68734e4b32d23"
SECTION_6 = "c4f5926a9fe3644f4ee9cdfbd80491b6820f334d81f5faa4c8f0113b1e0fbf32"


def _hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def test_the_two_parts_hold_every_line_once_and_in_order():
    moved, stays = move.split(OLD)
    assert moved == "# A title\n\nAn opening.\n\n## Done\n\nwords\n\n## Done too\n\nmore\n"
    assert stays == "## Open points for the lead\n\n- one\n\n## Known limits that stand\n\n- two\n## For the lead\n\nthree\n\n"


@pytest.mark.parametrize("text, says", [(OLD.replace("## Known limits that stand", "## Limits"), "Known limits"), (OLD.replace("## Done too", "## Done"), "one heading")])
def test_a_text_it_does_not_know_is_refused(text, says):
    with pytest.raises(ValueError, match=says):
        move.split(text)


def test_what_was_moved_is_word_for_word():
    text = move.ARCHIVE.read_text(encoding="utf-8")
    assert text.startswith(move.HEAD) and _hash(text[len(move.HEAD):]) == MOVED
    assert text.count("\n## ") == 15 and "\n## The closing report: what it has to do\n" in text


def test_the_hand_over_is_shorter_and_keeps_its_three_sections():
    text = (REPO / "research" / "HANDOFF.md").read_text(encoding="utf-8")
    assert all(f"\n## {name}\n" in text for name in move.KEPT) and len(text.splitlines()) < 450
    assert "research/reports/03-closing.md" in text and "research/archive/closing-handoff.md" in text and "CLOCK" not in text


def test_program_points_to_the_report_and_its_section_6_is_untouched():
    text = (REPO / "research" / "PROGRAM.md").read_text(encoding="utf-8")
    assert _hash("## 6. " + text.partition("\n## 6. ")[2].partition("\n## 7. ")[0]) == SECTION_6
    for number in ("5", "10", "12"):
        assert "research/reports/03-closing.md" in text.partition(f"\n## {number}. ")[2].partition("\n## ")[0], number
