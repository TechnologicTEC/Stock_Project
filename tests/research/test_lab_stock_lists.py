"""The lab's own copy of the two stock lists (research.lab.stock_lists): the site's lists as they were at cbb3b65, before
they were refreshed on 26 Dec 2026. The site's lists follow the index; the lab's stay as its results were made on.

The hashes and counts here were read from git at that commit, not from the copy."""
import shutil

import pytest

from research.lab import stock_lists

AT_CBB3B65 = {"sp500": "80e53b6a24f94fd6a8f02645a25a0cd6f6f56d25ef2fbe0926f9e095f862c289",
              "sp400": "b3622678fd7ce25f49d9a65b4481168e2a8eaff6c9fd36b34af0ae1090d8196c"}


@pytest.fixture
def a_copy(tmp_path, monkeypatch):
    """The lab's folder of lists, copied to a place a test may change."""
    folder = tmp_path / "lists"
    shutil.copytree(stock_lists.FOLDER, folder)
    monkeypatch.setattr(stock_lists, "FOLDER", folder)
    return folder


def test_the_hashes_are_those_of_the_sites_lists_at_cbb3b65():
    assert stock_lists.SHA256 == AT_CBB3B65


def test_the_copy_holds_the_names_that_left_on_26_dec_and_none_that_came_in():
    sp500, sp400 = set(stock_lists.tickers("sp500")), set(stock_lists.tickers("sp400"))
    assert {"AES", "TECH", "ARE", "MOS"} <= sp500 and not {"SN", "RKT", "LNG", "ROIV"} & sp500
    assert {"BKH", "NWE", "VAL", "SN", "ROIV", "WHR", "KBR"} <= sp400
    assert not {"HZN", "CHYM", "RIG", "PAYC", "LTH", "TGTX", "SSNC"} & sp400


def test_a_company_with_two_share_classes_is_one_ticker_and_both_are_constituents():
    listed, one_each = stock_lists.constituents("sp500"), stock_lists.tickers("sp500")
    assert {"GOOG", "FOX", "NWS"} == set(stock_lists.SECOND_CLASSES) == set(listed) - set(one_each)
    assert {"GOOGL", "FOXA", "NWSA"} <= set(one_each)
    assert not any(name.startswith("#") or name != name.strip().upper() for name in listed)


def test_a_changed_copy_is_refused(a_copy):
    path = a_copy / "sp400.txt"
    path.write_text(path.read_text(encoding="utf-8").replace("\nBKH\n", "\nHZN\n"), encoding="utf-8")
    with pytest.raises(stock_lists.NotTheLabsLists, match="sp400.txt"):
        stock_lists.tickers("sp400")
    assert "AES" in stock_lists.tickers("sp500")                     # the other list is held to its own hash


def test_a_change_to_a_comment_is_a_change_too(a_copy):
    path = a_copy / "sp500.txt"
    path.write_text(path.read_text(encoding="utf-8") + "# one more line\n", encoding="utf-8")
    with pytest.raises(stock_lists.NotTheLabsLists):
        stock_lists.constituents("sp500")


def test_a_copy_that_is_not_there_is_an_error_and_never_an_empty_list(a_copy):
    (a_copy / "sp500.txt").unlink()
    with pytest.raises(FileNotFoundError):
        stock_lists.tickers("sp500")


@pytest.mark.parametrize("ending", [b"\n", b"\r\n"], ids=["as git holds it", "as git writes it on Windows"])
def test_the_line_endings_of_the_checkout_are_not_a_change(a_copy, ending):
    path = a_copy / "sp500.txt"
    path.write_bytes(path.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", ending))
    assert "AES" in stock_lists.tickers("sp500")


def test_an_index_the_lab_has_no_list_of_is_refused():
    with pytest.raises(ValueError, match="sp600"):
        stock_lists.tickers("sp600")
