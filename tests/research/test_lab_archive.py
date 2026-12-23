"""
Moving settled records into an archive file (the owner, 11 Dec 2026: "Nothing is
deleted"). The functions cut a text into pieces and change no character of
any piece: what is moved and what is left always join back to the original.
"""
from datetime import date

import pytest
import yaml

from research.lab import archive

LOG = ("# Research log\r\n\r\nShort entries.\r\n\r\n"
       "## 2026-12-08 · Lead · an older step\r\n\r\n- did a thing (10:14am)\r\n\r\n"
       "## 2026-12-08 · Lead · a second older step\r\n\r\n- another\r\n\r\n"
       "## 2026-12-10 · Lead · a newer step\r\n\r\n- the newest\r\n")


def test_sections_dated_before_the_day_are_moved_and_the_pieces_join_back_to_the_original():
    header, moved, kept = archive.split_sections(LOG, date(2026, 12, 10))

    assert header == "# Research log\r\n\r\nShort entries.\r\n\r\n"
    assert moved.startswith("## 2026-12-08 · Lead · an older step\r\n") and moved.count("## ") == 2
    assert kept == "## 2026-12-10 · Lead · a newer step\r\n\r\n- the newest\r\n"
    assert header + moved + kept == LOG


def test_a_section_headed_with_the_day_itself_stays():
    _, moved, kept = archive.split_sections(LOG, date(2026, 12, 8))

    assert moved == "" and kept.count("## ") == 3


def test_an_older_section_after_a_newer_one_is_an_error_not_a_reordering():
    text = LOG + "\r\n## 2026-12-07 · Lead · out of order\r\n\r\n- late\r\n"

    with pytest.raises(ValueError, match="2026-12-07"):
        archive.split_sections(text, date(2026, 12, 10))


def test_a_heading_with_no_date_is_an_error():
    with pytest.raises(ValueError, match="no date"):
        archive.split_sections(LOG.replace("## 2026-12-08 · Lead · a second", "## A second"), date(2026, 12, 10))


REGISTRY = ("workstream: ws-00\r\n"
            "questions:\r\n"
            "  - id: WS00-A\r\n"
            "    name: an earlier entry\r\n"
            "    hypothesis: >\r\n"
            "      its own words\r\n"
            "    result: >\r\n"
            "      its result\r\n"
            "later:\r\n"
            "  - id: WS00-H\r\n"
            "    name: the test\r\n"
            "    hypothesis: >\r\n"
            "      the score predicts returns:\r\n"
            "      in two lines\r\n"
            "\r\n"
            "    # a comment between two blocks\r\n"
            "    rulings: >\r\n"
            "      (a) one. (b) two.\r\n"
            "    status: tested\r\n"
            "    result: >\r\n"
            "      not shown\r\n"
            "    report_path: a/report.md\r\n"
            "\r\n"
            "# a comment after the entry\r\n"
            "decisions:\r\n"
            "  one: >\r\n"
            "    kept\r\n")


def test_the_blocks_not_kept_are_taken_from_one_entry_only_and_no_character_changes():
    left, taken = archive.take_blocks(REGISTRY, "WS00-H", keep={"name", "status", "result", "report_path"})

    assert taken == ("    hypothesis: >\r\n      the score predicts returns:\r\n      in two lines\r\n\r\n"
                     "    # a comment between two blocks\r\n    rulings: >\r\n      (a) one. (b) two.\r\n")
    assert sorted(left.splitlines(keepends=True) + taken.splitlines(keepends=True)) == sorted(REGISTRY.splitlines(keepends=True))
    before, after = yaml.safe_load(REGISTRY), yaml.safe_load(left)
    assert after["questions"] == before["questions"] and after["decisions"] == before["decisions"]
    assert after["later"] == [{"id": "WS00-H", "name": "the test", "status": "tested", "result": "not shown\n", "report_path": "a/report.md"}]
    # the taken blocks, under a key of their own, read as they did inside the entry
    moved = yaml.safe_load("moved:\r\n" + taken)["moved"]
    assert moved == {key: before["later"][0][key] for key in ("hypothesis", "rulings")}


def test_an_entry_that_is_not_there_or_a_block_it_lacks_is_an_error():
    with pytest.raises(ValueError, match="WS00-X"):
        archive.take_blocks(REGISTRY, "WS00-X", keep={"name"})
    with pytest.raises(ValueError, match="no_such_block"):
        archive.take_blocks(REGISTRY, "WS00-H", keep={"name", "no_such_block"})


def test_text_is_put_in_before_a_block_of_one_entry_only():
    new = "    pointer: >\r\n      see the archive\r\n"

    got = archive.insert_before_block(REGISTRY, "WS00-H", "status", new)

    assert got == REGISTRY.replace("    status: tested\r\n", new + "    status: tested\r\n")
    assert yaml.safe_load(got)["later"][0]["pointer"] == "see the archive\n"
    with pytest.raises(ValueError, match="status"):
        archive.insert_before_block(REGISTRY, "WS00-A", "status", new)       # the earlier entry has a result and no status
