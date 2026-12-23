"""
The identity rule as the lab applies it (registry ws-00.yaml, WS00-H2016,
identity_rule; the owner's rulings of 7 Dec 2026 on the 30 names its count flagged).

A bar is a company's own only on days SEC's dated ticker lists carry that
company's number. Two things the count of 7 Dec did not know, by his word:
  - "Before January 2021 the change log governs, as registered: no cut": a day
    before the first dated list is never flagged.
  - "A change of company number with the same shares ... not a cut. Teach the
    rule the carried-on numbers already ruled, so they are not flagged": two
    numbers ruled one company's shares are one company for the rule.
"""
from __future__ import annotations

from datetime import date

from research.lab import identity
from research.lab0 import identity as phase0

OLD, NEW, OTHER, NOWHERE = "0000000001", "0000000002", "0000000003", "0000000009"


def _history() -> list:
    """Five monthly copies. OLD is carried to March and gone from April; NEW is carried from April;
    OTHER is carried throughout; NOWHERE is in no copy."""
    def copy(day, numbers):
        return (date.fromisoformat(day), {f"T{n}": (number, "a company") for n, number in enumerate(numbers)})
    return [copy("2021-01-03", [OLD, OTHER]), copy("2021-02-03", [OLD, OTHER]), copy("2021-03-01", [OLD, OTHER]),
            copy("2021-04-06", [NEW, OTHER]), copy("2021-05-04", [NEW, OTHER])]


HISTORY = _history()
FIRST = HISTORY[0][0]


def _span(number):
    return phase0.listed_span(number, HISTORY)


def _flag(day: str, number, together=None):
    return identity.flag(date.fromisoformat(day), number, span_of=_span, first_copy=FIRST, together=together or {})


def test_a_day_the_lists_carry_the_number_on_is_not_flagged():
    assert _flag("2021-02-10", OLD) is None and _flag("2021-04-20", NEW) is None and _flag("2021-05-20", OTHER) is None


def test_a_day_after_the_first_copy_without_the_number_is_flagged_after():
    assert _flag("2021-04-06", OLD) is None                      # the copy's own day: nothing is known to be wrong yet
    assert _flag("2021-04-07", OLD) == "after"


def test_a_day_before_the_last_copy_without_the_number_is_flagged_before():
    assert _flag("2021-02-10", NEW) == "before"
    assert _flag("2021-03-01", NEW) is None                      # from the last copy without it, nothing is known to be wrong


def test_a_number_in_no_copy_is_flagged_never_from_the_first_copy_on():
    assert _flag("2021-01-04", NOWHERE) == "never"
    assert _flag("2021-01-03", NOWHERE) == "never"


def test_a_day_before_the_first_list_is_never_flagged_because_the_change_log_governs():
    for number in (OLD, NEW, NOWHERE):
        assert _flag("2020-12-31", number) is None, number
        assert _flag("2016-01-04", number) is None, number


def test_a_day_with_no_company_number_is_not_flagged():
    assert _flag("2021-04-07", None) is None


def test_two_numbers_ruled_the_same_shares_are_one_company_for_the_rule():
    together = identity.one_company([(OLD, NEW)])

    assert _flag("2021-04-07", OLD, together) is None            # the weeks between the change and SEC's next copy
    assert _flag("2021-02-10", NEW, together) is None
    assert _flag("2021-04-07", OLD) == "after"                   # without the ruling it is flagged


def test_a_ruling_on_one_pair_teaches_nothing_about_another_number():
    together = identity.one_company([(OLD, NEW)])

    assert _flag("2021-01-04", NOWHERE, together) == "never"
    assert together[OLD] == together[NEW] == frozenset({OLD, NEW}) and OTHER not in together


def test_a_chain_of_rulings_is_one_company():
    together = identity.one_company([(OLD, NEW), (NEW, OTHER)])

    assert together[OLD] == frozenset({OLD, NEW, OTHER})


def test_the_pairs_are_the_changes_ruled_carried_on_and_the_ones_a_filing_shows_one_share_for_one(tmp_path):
    carried = tmp_path / "carried_on.csv"
    carried.write_text("key,earlier_cik,new_cik,ruling,form,filed,accession,what_the_new_companys_filing_shows\n"
                       f"APA,{OLD},{NEW},carried on,8-K12B,2021-03-01,x,one for one\n"
                       f"AZPN,{OTHER},{NOWHERE},not carried on,8-K12B,2022-05-17,y,cash and 0.42 of a share\n", encoding="utf-8")
    same = tmp_path / "identity_same_shares.csv"
    same.write_text("key,earlier_cik,new_cik,form,filed,accession,what_the_filing_shows\n"
                    "TKO,0000000005,0000000006,8-K,2023-09-12,z,one share of TKO for each share of WWE\n", encoding="utf-8")

    got = identity.read_pairs(carried, same)

    assert sorted(got) == [(OLD, NEW), ("0000000005", "0000000006")]         # the "not carried on" row is in neither


def test_the_labs_own_rulings_cut_the_names_the_owner_ruled_and_leave_the_ones_he_did_not():
    import csv

    from research.lab import prices

    with open(prices.default_files().rulings, encoding="utf-8", newline="") as handle:
        rulings = {row["key"]: row for row in csv.DictReader(handle)}

    # the day a filing gives: the new company's first day under the ticker, or the old company's last
    assert (rulings["CR"]["ruling"], rulings["CR"]["not_before"]) == ("cut before", "2023-04-04")
    assert (rulings["SW"]["ruling"], rulings["SW"]["not_before"]) == ("cut before", "2024-07-08")
    assert (rulings["WRK"]["ruling"], rulings["WRK"]["not_after"]) == ("end", "2024-07-05")
    assert (rulings["CCE"]["ruling"], rulings["CCE"]["not_after"]) == ("end", "2016-05-30")
    for key in ("CR", "SW", "WRK", "CCE"):
        assert "0001" in rulings[key]["evidence"] or "0000" in rulings[key]["evidence"], f"{key}: no filing number in the evidence"
    # the list's own date: the first copy of SEC's ticker list that no longer carries the number
    assert {key: rulings[key]["not_after"] for key in ("NE", "CLB", "INFO", "SPWR", "UNIT", "NAVI")} == {
        "NE": "2022-11-05", "CLB": "2023-06-01", "INFO": "2022-04-01", "SPWR": "2025-01-11", "UNIT": "2025-08-19", "NAVI": "2026-11-01"}
    # not cut, by his word of 7 Dec ("leave them as they are"): Realogy (its number is a subsidiary's: a
    # question about the number, not the bars) and the four names flagged on days from 2021
    for key in ("RLGY", "APO", "FERG", "MRVL", "ROIV", "TKO", "DINO", "RCM", "ISCA"):
        assert key not in rulings, key


def test_aspen_is_cut_where_its_shares_became_cash_and_part_of_a_new_share():
    # The owner, 7 Dec 2026: "Aspen: a cut, by rule A. I listed it as same shares in error; the filing ($87.69 in
    # cash and 0.42 of a share) settles it." Both sides of the day are the key's own bars, so it is two
    # piece rows on its one file, met by a link that is not one share for one.
    import csv

    from research.lab import prices, series

    with open(prices.default_files().pieces, encoding="utf-8", newline="") as handle:
        rows = [row for row in csv.DictReader(handle) if row["key"] == "AZPN"]

    assert [(row["piece"], row["not_before"], row["not_after"], row["link"]) for row in rows] == [
        ("first", "", "2022-05-16", series.NOT_ONE_FOR_ONE), ("first", "2022-05-17", "", "")]
    assert "0001140361-22-019477" in rows[0]["evidence"] and "0.42" in rows[0]["evidence"]
    assert "0001897982" not in identity.one_company(identity.read_pairs(identity.default_carried_on(), identity.default_same_shares()))


def test_the_labs_own_lists_hold_the_names_the_owner_ruled_the_same_shares():
    pairs = identity.read_pairs(identity.default_carried_on(), identity.default_same_shares())
    together = identity.one_company(pairs)

    for earlier, new in (("0000006769", "0001841666"),           # APA
                         ("0001144519", "0001996862"),           # Bunge
                         ("0000034088", "0002115436"),           # Exxon
                         ("0000353569", "0001906324"),           # Quidel
                         ("0000048039", "0001915657"),           # HF Sinclair: its notice shows one share for one
                         ("0001472595", "0001910851"),           # R1: its notice shows one share for one
                         ("0001091907", "0001973266")):          # TKO: one TKO share for each WWE share
        assert new in together[earlier], (earlier, new)
    assert "0001897982" not in together.get("0000929940", ())    # Aspen: cash and 0.42 of a share. NOT the same shares
