"""The review of the returns fixes: the script that shows the reviewer a saved filing's own sentences (research/reviews/returns/filing_words.py)."""
from research.reviews.returns import filing_words


def test_the_mark_up_is_taken_out_and_the_words_stay_in_order():
    body = "<html><body><p>Each holder received&nbsp;<b>one</b> share</p><td>for every&#160;ten shares.</td></body></html>"
    assert filing_words.plain_text(body) == "Each holder received one share for every ten shares."


def test_a_snippet_is_the_words_around_each_match_and_the_same_words_are_shown_once():
    text = "aaaa one share for every ten shares bbbb. " * 2 + "cccc one share for every two shares dddd."
    assert filing_words.snippets(text, r"for every \w+ shares", width=0, most=5) == ["for every ten shares", "for every two shares"]
    assert filing_words.snippets(text, r"for every two shares", width=10, most=5) == ["one share for every two shares dddd."]


def test_no_more_snippets_than_asked_for_and_none_where_nothing_matches():
    text = " ".join(f"record date {n}" for n in range(9))
    assert len(filing_words.snippets(text, r"record date \d", width=0, most=3)) == 3
    assert filing_words.snippets(text, r"payable on", width=20, most=3) == []


def test_a_filing_is_found_by_its_accession_number_and_a_missing_one_is_an_error(tmp_path):
    (tmp_path / "CIK0000000001_0000000001-20-000001_whole.txt").write_text("<p>paid on the Record Date</p>", encoding="utf-8")
    (tmp_path / "CIK0000000001_0000000001-20-000002_a8k.htm").write_text("<p>other</p>", encoding="utf-8")
    assert filing_words.text_of("0000000001-20-000001", tmp_path) == "paid on the Record Date"
    try:
        filing_words.text_of("0000000001-20-000009", tmp_path)
    except FileNotFoundError:
        return
    raise AssertionError("a filing that is not on disk was read as empty")
