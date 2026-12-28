"""The comparison of every member month's sector on the lab's own copy of the stock lists (research.workstreams.phase_2.stock_lists_sectors). Made-up names."""
import subprocess

from research.workstreams.phase_2 import stock_lists_sectors as script


def _run(sector_of_old: str = "Industrials", industry: str = "Heavy construction", votes=None) -> dict:
    return {"names": {"AAA": ["Software", "Software", "Aaa Inc", "the platform's profile"], "OLD@2019-12-31": [sector_of_old, industry, "Old Co", "the fallback"]},
            "codes": {"OLD@2019-12-31": "1600"}, "votes": votes or {"1600": {"Industrials": 2}}}


MONTHS = {"AAA": ["2016-01", "2016-02", "2016-03"], "OLD@2019-12-31": ["2016-01", "2016-02"]}


def test_two_runs_that_agree_have_no_difference():
    got = script.compared(_run(), _run(), MONTHS)
    assert (got["names"], got["member_months"], got["names_that_differ"], got["member_months_that_differ"], got["changed"]) == (2, 5, 0, 0, [])


def test_a_name_with_another_sector_is_counted_by_its_member_months_and_shown_with_its_votes():
    got = script.compared(_run(), _run("Utilities", votes={"1600": {"Utilities": 1, "Industrials": 1}}), MONTHS)
    assert (got["names_that_differ"], got["member_months_that_differ"], got["member_months_with_another_sector"]) == (1, 2, 2)
    row = got["changed"][0]
    assert (row["key"], row["first"], row["last"], row["what_differs"], row["code"]) == ("OLD@2019-12-31", "2016-01", "2016-02", ["sector"], "1600")
    assert (row["was"]["sector"], row["would_be"]["sector"], row["votes_were"], row["votes_would_be"]) == ("Industrials", "Utilities", {"Industrials": 2}, {"Utilities": 1, "Industrials": 1})


def test_a_difference_in_the_words_alone_is_a_difference_and_not_another_sector():
    got = script.compared(_run(), _run(industry="Construction"), MONTHS)
    assert (got["member_months_that_differ"], got["member_months_with_another_sector"], got["changed"][0]["what_differs"]) == (2, 0, ["industry"])


def test_a_name_scored_on_another_sector_in_the_control_table_is_named():
    got = script.beside_the_control_table(_run(), {"AAA": ["Software"], "OLD@2019-12-31": ["Utilities"]})
    assert (got["names_scored"], got["the_same_sector"]) == (2, 1)
    assert got["another"] == {"OLD@2019-12-31": {"in_the_control_table": ["Utilities"], "now": "Industrials"}}


def test_a_commits_own_code_is_taken_out_whole(tmp_path):
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=script.REPO, capture_output=True, text=True, check=True).stdout.strip()
    folder = script.taken_out(head, tmp_path / "out")
    assert (folder / "engine" / "data" / "sp400.txt").is_file() and (folder / "research" / "lab" / "profiles.py").is_file()
    assert (folder / "research" / "workstreams" / "ws-00" / "past_members.csv").is_file()
