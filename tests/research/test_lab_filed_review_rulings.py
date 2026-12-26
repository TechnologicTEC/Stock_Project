"""
The decisions of 24 Dec 2026 on the red team's review of the filed figures (research/plans/filed-figures-design.md, rules 14 to 16): for which items a
blank may be a zero, a year before that was filed again far from the first, and the six names whose months had another company. On made-up
facts; the one file read is the committed list of rulings. Beside each figure or flag that must go is a control that stays.
"""
from __future__ import annotations

import hashlib
import json
import re
from datetime import date
from pathlib import Path
from types import SimpleNamespace

import pandas as pd
import pytest

from research.lab import calendar, company_numbers, feature_tables, filed_figures
from research.lab import filed_other_tags as tags
from research.lab.features import filed, interface
from research.lab.filed_other_tags import OTHER_TAGS
from research.workstreams.phase_2 import filed_figures_make as make

D = date.fromisoformat
AS_OF = D("2023-05-31")
OCF, BOUGHT, INTEREST = "NetCashProvidedByUsedInOperatingActivities", "PaymentsForRepurchaseOfCommonStock", "InterestExpense"
REPO = Path(__file__).resolve().parents[2]


def fact(start, end, val, filed_on, accn=None):
    return {**({"start": start} if start else {}), "end": end, "val": val, "filed": filed_on, "accn": accn or filed_on, "form": "10-Q"}


def facts(**tags):
    return {"facts": {"us-gaap": {tag: {"units": {"shares" if "SharesOutstanding" in tag else "USD": rows}} for tag, rows in tags.items()}}}


def balance(val, end="2023-03-31", day="2023-05-01"):
    return fact(None, end, val, day)


def pieces(n, year, first, part):
    """The year n, its first quarter as first filed, and the first quarter of the year after: twelve months to March of n + 1."""
    return [fact(f"{n}-01-01", f"{n}-12-31", year, f"{n + 1}-02-20"), fact(f"{n}-01-01", f"{n}-03-31", first, f"{n}-05-01"),
            fact(f"{n + 1}-01-01", f"{n + 1}-03-31", part, f"{n + 1}-05-01")]


NOW = pieces(2022, 120.0, 26.0, 30.0)                                                    # 124 to March 2023; its first quarter of 2022 is the year before's too
THEN = pieces(2021, 100.0, 20.0, 26.0)                                                   # 106 to March 2022


def view(companies: dict, *, as_of=AS_OF, accepted=None, splits=()):
    made = [{**row, "filings": name} for name, tags in companies.items() for row in filed_figures.table_rows(facts(**tags), accepted or {})]
    month, keys = calendar.Month("2023-06", as_of, D("2023-06-01")), list(companies)
    tables = {"filed_figures": pd.DataFrame(made, columns=list(filed_figures.COLUMNS)),
              "filed_for": pd.DataFrame([{"date": as_of, "key": key, "filings": key} for key in keys], columns=["date", "key", "filings"])}
    source = SimpleNamespace(name=lambda key, day, entry: SimpleNamespace(splits=tuple(splits)))
    return interface.Panel(source, [month], {"2023-06": keys}, universe="sp500", tables=tables).at(as_of)


def zero(item, **lines):
    return bool(filed.figures(view({"A": lines}), item).loc["A", "may_be_zero"])


def before(item, **lines):
    """(the figure, the year before or None)."""
    got = filed.figures(view({"A": lines}), item).loc["A"]
    return got["value"], None if pd.isna(got["before"]) else got["before"]


# --- rule 14: for which items a blank may be a zero ---------------------------------------------------------

def test_the_list_of_items_is_the_one_committed_before_it_was_built():
    text = (REPO / "research" / "plans" / "filed-figures-items.md").read_text(encoding="utf-8").split("## 7. The items whose blank may be a zero", 1)[1].split("## 8. ", 1)[0]
    listed = set(re.findall(r"[a-z]+(?:_[a-z]+)*", " ".join(row.split("|")[1] for row in text.splitlines() if row.startswith("| ") and "Items" not in row)))

    assert filed_figures.MAY_BE_ZERO == listed and len(listed) == 16 and listed <= set(filed_figures.ITEMS)
    assert set(filed_figures.DEBT) == {name for name in listed if "debt" in name or "borrowings" in name} - {"debt_raised", "debt_repaid"} and len(filed_figures.DEBT) == 5


@pytest.mark.parametrize("item", list(filed_figures.ITEMS))
def test_a_blank_may_be_zero_for_the_items_on_the_list_alone(item):
    """The company files an operating cash flow and nothing else at all."""
    assert zero(item, **{OCF: NOW}) is (item in filed_figures.MAY_BE_ZERO)


def test_every_word_the_maker_writes_is_one_the_table_can_hold():
    """A mark's tag outside the maker's own list would be refused there (filed_figures_make.typed), after two minutes' work."""
    lines = {tag: one(item, 5.0) for item, tag in EVERY_TAG} | {GROUP: [balance(105.0)], "StockholdersEquity": [balance(100.0)], BOTH: [balance(60.0)], CASH: [balance(50.0)]}
    rows = pd.DataFrame(filed_figures.table_rows(facts(**lines), {}))

    assert len(make.typed(rows)) == len(rows) and {"minority_interest", "short_term_investments"} <= set(rows.loc[rows["tag"].isin([one[0] for one in tags.OF_TWO_FIGURES.values()]), "item"])


def quarter(val, end="2022-09-30", day="2022-11-01", start="2022-07-01"):
    return [fact(start, end, val, day)]


def test_no_debt_item_may_be_zero_where_all_are_blank_beside_an_interest_cost():
    """One quarter's interest, of which no twelve months can be made. Buybacks, and a company with no interest, are the controls."""
    for item in filed_figures.DEBT:
        assert not zero(item, **{OCF: NOW, INTEREST: quarter(3.0)}) and zero(item, **{OCF: NOW})
    assert zero("buybacks", **{OCF: NOW, INTEREST: quarter(3.0)})


@pytest.mark.parametrize("tag", filed_figures.ITEMS["interest_expense"].tags)
def test_the_interest_cost_counts_under_any_tag_of_its_item(tag):
    assert not zero("long_term_debt", **{OCF: NOW, tag: quarter(3.0)}) and zero("long_term_debt", **{OCF: NOW, "IncomeTaxesPaid": quarter(3.0)})


@pytest.mark.parametrize("rows, expected", [
    (quarter(0.0), True), (quarter(-3.0), True), (quarter(-3.0) + quarter(3.0, "2022-06-30", "2022-08-01", "2022-04-01"), False),
    (quarter(3.0, "2022-03-31", "2022-05-01", "2022-01-01"), True), (quarter(3.0, "2022-04-01", "2022-05-01", "2022-01-02"), False),
    (quarter(3.0, day="2023-06-01"), True), (quarter(3.0, day="2023-05-31"), False)])
def test_the_interest_cost_is_above_zero_in_the_cash_flows_twelve_months_and_public_by_the_day(rows, expected):
    """The cash flow is the twelve months to 31 March 2023."""
    assert zero("long_term_debt", **{OCF: NOW, INTEREST: rows}) is expected


def test_beside_one_debt_item_that_is_there_the_others_are_judged_by_their_own_marks():
    lines = {OCF: NOW, INTEREST: quarter(3.0), "LongTermDebtNoncurrent": [balance(50.0)]}

    assert zero("short_term_borrowings", **lines) and zero("current_debt_all", **lines)
    assert not zero("short_term_borrowings", **{**lines, "LongTermDebtNoncurrent": []})
    assert not zero("short_term_borrowings", **{**lines, "ShortTermBorrowings": [balance(5.0, "2022-06-30", "2022-08-01")]})                    # its own mark


def test_a_debt_item_blanked_by_a_ruling_counts_as_blank_beside_the_interest_cost():
    """A long-term debt below zero is no figure. The control's is there."""
    below, there = ({OCF: NOW, INTEREST: quarter(3.0), "LongTermDebtNoncurrent": [balance(val)]} for val in (-50.0, 50.0))

    assert not zero("current_debt_all", **below) and zero("current_debt_all", **there)


# --- rules 17 to 19: another tag for the same line, and last year's balance -----------------------------------

EVERY_TAG = [(item, tag) for item, tags in OTHER_TAGS.items() for tag in tags]


def one(item, val, end="2022-12-31", day="2023-02-20"):
    """One figure of the item's kind, for a period that ended in the cash flow's twelve months."""
    return [fact("2022-10-01" if filed_figures.ITEMS[item].flow else None, end, val, day)]


def test_the_lists_are_for_the_16_items_and_hold_the_checks_own_whole():
    """The counts are the ones written in filed-figures-items.md, Section 8, before anything was counted."""
    text = (REPO / "research" / "plans" / "filed-figures-items.md").read_text(encoding="utf-8").split("## 8. ", 1)[1]
    said = {row.split("|")[1].strip(): int(re.match(r"\d+", row.split("|")[2].strip())[0]) for row in text.splitlines() if row.startswith("| ") and "Items" not in row and "| Tags |" not in row}

    assert said == {item: len(tags) for item, tags in OTHER_TAGS.items()} and set(OTHER_TAGS) == filed_figures.MAY_BE_ZERO
    for item, own in (("short_term_investments", tags.CHECKS_INVESTMENTS), ("minority_interest", tags.CHECKS_MINORITY), ("long_term_debt", tags.CHECKS_LONG_DEBT + tags.CHECKS_ALL_DEBT),
                      ("debt_due_in_a_year", tags.CHECKS_CURRENT_DEBT), ("short_term_borrowings", tags.CHECKS_CURRENT_DEBT)):
        assert OTHER_TAGS[item][:len(own)] == own
    for item, names in OTHER_TAGS.items():
        assert len(set(names)) == len(names) and not set(names) & set(filed_figures.ITEMS[item].tags + filed_figures.DROPPED.get(item, ())), item


@pytest.mark.parametrize("item", list(OTHER_TAGS))
def test_a_figure_under_any_other_tag_holds_the_zero_back_and_gives_no_figure(item):
    """A company for each tag of the item, and beside it one that filed a zero under the same tag."""
    got = filed.figures(view({f"{tag} {val}": {OCF: NOW, tag: one(item, val)} for tag in OTHER_TAGS[item] for val in (5.0, 0.0)}), item)

    assert list(got["may_be_zero"]) == [False, True] * len(OTHER_TAGS[item]) and got["value"].isna().all() and got["tag"].isna().all()


def test_another_tag_counts_from_the_day_it_is_public_and_a_strange_one_never():
    after, on = ({OCF: NOW, "LongTermNotesPayable": one("long_term_debt", 5.0, day=day)} for day in ("2023-06-01", "2023-05-31"))

    assert zero("long_term_debt", **after) and not zero("long_term_debt", **on)
    assert zero("long_term_debt", **{OCF: NOW, "NotesReceivableNet": one("long_term_debt", 5.0)})
    assert zero("goodwill", **on)                                                                                          # another item's tag


GROUP, BOTH = "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest", "CashCashEquivalentsAndShortTermInvestments"
CASH = "CashAndCashEquivalentsAtCarryingValue"


@pytest.mark.parametrize("group, parent, expected", [(105.0, 100.0, False), (95.0, 100.0, False), (100.0, 100.0, True), (105.0, None, True)])
def test_the_groups_equity_apart_from_the_parents_is_a_minority_interest(group, parent, expected):
    assert zero("minority_interest", **{OCF: NOW, GROUP: [balance(group)], **({"StockholdersEquity": [balance(parent)]} if parent else {})}) is expected


@pytest.mark.parametrize("both, cash, expected", [(60.0, 50.0, False), (50.0, 50.0, True), (40.0, 50.0, True), (60.0, None, True)])
def test_cash_with_investments_above_cash_is_an_investment(both, cash, expected):
    lines = {OCF: NOW, BOTH: [balance(both)]}

    assert zero("short_term_investments", **lines, **({CASH: [balance(cash)]} if cash else {})) is expected
    restricted = "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents"
    assert zero("short_term_investments", **lines, **({restricted: [balance(cash)]} if cash else {})) is expected


def test_a_mark_of_two_figures_waits_for_the_later_and_takes_them_of_one_day():
    parent = {OCF: NOW, "StockholdersEquity": [balance(100.0)]}

    assert not zero("minority_interest", **parent, **{GROUP: [balance(105.0, day="2023-05-31")]})
    assert zero("minority_interest", **parent, **{GROUP: [balance(105.0, day="2023-06-01")]})
    assert zero("minority_interest", **parent, **{GROUP: [balance(105.0, "2022-12-31", "2023-02-20")]})


@pytest.mark.parametrize("end, expected", [("2022-03-31", False), ("2022-03-22", False), ("2022-03-21", True), ("2023-03-31", False), ("2023-04-01", True)])
def test_a_balances_mark_looks_back_374_days(end, expected):
    """From 31 March 2023: last year's own day is 365 days before, 22 March 374."""
    rows = [balance(5.0, end, "2023-05-01")]

    assert zero("short_term_borrowings", **{OCF: NOW, "CommercialPaper": rows}) is expected
    assert zero("goodwill", **{OCF: NOW, "GoodwillGross": rows}) is expected
    if end < "2022-11-01":                                                                                                  # its own tag, too old to be a figure
        assert zero("goodwill", **{OCF: NOW, "Goodwill": rows}) is expected


def test_a_line_of_twelve_months_and_the_interest_cost_keep_their_365_days():
    a_year_ago, the_day_after = ([fact("2022-01-01", end, 3.0, "2022-05-01")] for end in ("2022-03-31", "2022-04-01"))

    assert zero("buybacks", **{OCF: NOW, "TreasuryStockValueAcquiredCostMethod": a_year_ago}) and zero("long_term_debt", **{OCF: NOW, INTEREST: a_year_ago})
    assert not zero("buybacks", **{OCF: NOW, "TreasuryStockValueAcquiredCostMethod": the_day_after}) and not zero("long_term_debt", **{OCF: NOW, INTEREST: the_day_after})


# --- rule 15: the year before, filed again -------------------------------------------------------------------

@pytest.mark.parametrize("again, expected", [(4.5, 4.5), (5.0, 4.5), (4.05, 4.5), (5.01, None), (4.04, None), (-4.5, None)])
def test_a_balance_a_year_before_filed_again_over_10_percent_from_the_first_is_blank(again, expected):
    """10% of the larger of the two: 4.5 against 5.0 is just 10% and stays."""
    lines = [balance(9.0), balance(4.5, "2022-03-31", "2022-05-01"), balance(again, "2022-03-31", "2023-05-01")]

    assert before("assets", Assets=lines) == (9.0, expected)


def test_a_version_filed_after_the_day_never_blanks_it_and_one_accepted_after_it_does_not():
    lines = [balance(9.0), balance(4.0, "2022-03-31", "2022-05-01")]

    assert before("assets", Assets=lines + [balance(8.0, "2022-03-31", "2023-06-01")]) == (9.0, 4.0)
    assert before("assets", Assets=lines + [balance(8.0, "2022-03-31", "2023-05-31")]) == (9.0, None)
    late = {"A": {"Assets": lines + [fact(None, "2022-03-31", 8.0, "2023-05-31", "late")]}}
    assert filed.figures(view(late, accepted={"late": D("2023-06-01")}), "assets").loc["A", "before"] == 4.0


def test_once_filed_again_far_from_the_first_it_stays_blank():
    lines = [balance(9.0), balance(4.0, "2022-03-31", "2022-05-01"), balance(8.0, "2022-03-31", "2022-08-01"), balance(4.0, "2022-03-31", "2023-05-01")]

    assert before("assets", Assets=lines) == (9.0, None)


def test_nothing_fills_the_blank_and_its_period_end_is_blank_too():
    """A second period, eight days off, has a figure. Without the first one it would be the year before."""
    near = balance(3.0, "2022-04-08", "2022-05-01")
    lines = [balance(9.0), balance(4.0, "2022-03-31", "2022-05-01"), balance(8.0, "2022-03-31", "2023-05-01"), near]
    got = filed.figures(view({"A": {"Assets": lines}, "B": {"Assets": [lines[0], near]}}), "assets")

    assert pd.isna(got.loc["A", "before"]) and got.loc["A", "before_period_end"] is None and got.loc["A", "value"] == 9.0
    assert got.loc["B", "before"] == 3.0


def test_a_full_year_filed_again_is_blank_as_the_year_before():
    then, now = fact("2021-01-01", "2021-12-31", 100.0, "2022-02-20"), fact("2022-01-01", "2022-12-31", 120.0, "2023-02-20")

    assert before("net_income", NetIncomeLoss=[then, now]) == (120.0, 100.0)
    assert before("net_income", NetIncomeLoss=[then, now, {**then, "val": 85.0, "filed": "2023-02-20", "accn": "x"}]) == (120.0, None)
    a_day_off = {**then, "start": "2021-01-02", "val": 85.0, "filed": "2023-02-20", "accn": "x"}                       # another period, by its exact days
    assert before("net_income", NetIncomeLoss=[then, now, a_day_off]) == (120.0, 100.0)


@pytest.mark.parametrize("year, part, expected", [(None, None, 106.0), (95.0, None, 106.0), (89.0, None, None), (None, 36.0, 106.0), (None, 38.0, None),
                                                  (95.0, 20.0, None), (None, 20.0, 106.0)])
def test_twelve_months_put_together_are_held_to_their_own_sum_made_again_from_the_newest_versions(year, part, expected):
    """106 = 100 + 26 - 20. A piece may move by a third and the sum by less than a tenth; two small moves together can be over it."""
    again = ([fact("2021-01-01", "2021-12-31", year, "2023-02-20", "x")] if year else []) + ([fact("2022-01-01", "2022-03-31", part, "2023-05-01", "y")] if part else [])
    # the first quarter of 2022 is a piece of the newer figure too, where rule 10 holds it: another tag would not do, so the newer is a full year
    year_now = [fact("2022-04-01", "2023-03-31", 130.0, "2023-05-01", "z")]

    assert before("net_income", NetIncomeLoss=THEN + year_now + again) == (130.0, expected)


def test_a_figure_made_from_two_others_is_held_to_both_lines():
    lines = {"Assets": [balance(100.0), balance(90.0, "2022-03-31", "2022-05-01")],
             "StockholdersEquity": [balance(40.0), balance(50.0, "2022-03-31", "2022-05-01")]}
    again = {**lines, "StockholdersEquity": lines["StockholdersEquity"] + [balance(44.0, "2022-03-31", "2023-05-01")]}
    near = {**lines, "StockholdersEquity": lines["StockholdersEquity"] + [balance(46.0, "2022-03-31", "2023-05-01")]}

    assert before("liabilities", **lines) == before("liabilities", **near) == (60.0, 40.0)
    assert before("liabilities", **again) == (60.0, None) and before("assets", **again) == (100.0, 90.0)


def test_a_share_count_filed_again_is_not_covered():
    """A split of two for one on 10 August 2022: the later filing gives the old count on the new basis, and the lab puts the split in itself."""
    lines = {"CommonStockSharesOutstanding": [balance(20.0), balance(10.0, "2022-03-31", "2022-05-01"), balance(20.0, "2022-03-31", "2023-05-01")]}
    got = filed.figures(view({"A": lines}, splits=((D("2022-08-10"), 2.0),)), "shares_engine_tag").loc["A"]

    assert (got["value"], got["before"]) == (20.0, 20.0)


def test_the_table_says_it_on_the_day_of_the_later_filing_and_the_figure_itself_is_as_it_was():
    lines = facts(Assets=[balance(4.0, "2022-03-31", "2022-05-01"), balance(8.0, "2022-03-31", "2023-05-01"), balance(9.0, "2022-03-31", "2023-08-01")])
    got = [(row["date"], row["kind"], row["value"]) for row in filed_figures.table_rows(lines, {}) if row["item"] == "assets" and row["kind"] != filed_figures.MARK]

    assert got[0] == (D("2022-05-01"), "balance", 4.0) and [one[:2] for one in got[1:]] == [(D("2023-05-01"), filed_figures.AGAIN)]


def test_a_blank_and_a_figure_never_filed_again_have_no_such_row():
    kinds = {row["kind"] for row in filed_figures.table_rows(facts(Assets=[balance(-4.0), balance(8.0, day="2023-08-01")], NetIncomeLoss=THEN + NOW[:1]), {})}

    assert not kinds & {filed_figures.AGAIN, filed_figures.AGAIN_YEAR}


# --- rule 16: the six names ----------------------------------------------------------------------------------------

MONTHS = {"JCI": ("2015-12-31", "2016-01-29", "2016-02-29", "2016-03-31", "2016-04-29", "2016-05-31", "2016-06-30", "2016-07-29", "2016-08-31"), "CB": ("2015-12-31",),
          "KNX": ("2017-07-31", "2017-08-31"), "AVGO": ("2015-12-31", "2016-01-29"), "SKYD": ("2025-05-30", "2025-06-30", "2025-07-31"), "ARRS": ("2015-12-31",)}
THE_LISTS = [("9999999999", None)]


@pytest.fixture(scope="module")
def rulings():
    return company_numbers.read_filed_for_rulings(feature_tables.FILED_FOR_RULINGS)


@pytest.mark.parametrize("key, expected", [("JCI", []), ("CB", []), ("KNX", []), ("AVGO", []), ("SKYD", [("0000813828", None)]), ("ARRS", [("0001141107", None)])])
def test_each_of_the_six_is_ruled_in_its_own_months_and_in_no_other(rulings, key, expected):
    days = [D(day) for day in MONTHS[key]]
    around = [date(min(days).year - 1, 6, 30), date(max(days).year + (max(days).month == 12), max(days).month % 12 + 1, 28)]

    assert [company_numbers.as_ruled(key, day, THE_LISTS, rulings) for day in days] == [expected] * len(days)
    assert [company_numbers.as_ruled(key, day, THE_LISTS, rulings) for day in around] == [THE_LISTS] * 2


def test_the_list_holds_the_six_and_each_row_names_its_filing(rulings):
    assert set(rulings) == set(MONTHS) and sum(map(len, MONTHS.values())) == 18
    assert company_numbers.as_ruled("TYC", D("2016-03-31"), THE_LISTS, rulings) == THE_LISTS
    assert all(row["accession"] and row["evidence"] and row["filed"] for rows in rulings.values() for row in rows)


def test_a_ruling_that_is_neither_a_blank_nor_a_company_is_an_error(tmp_path):
    path, head = tmp_path / "rulings.csv", "key,first_as_of,last_as_of,ruling,cik,market_cap,accession,evidence\n"
    path.write_text(head + "XYZ,2016-01-29,2016-02-29,own company,0000000001,,a,b\n", encoding="utf-8")
    assert company_numbers.read_filed_for_rulings(path)["XYZ"]                             # the control

    for row in ("XYZ,2016-01-29,2016-02-29,own company,,,a,b\n", "XYZ,2016-01-29,2016-02-29,another,0000000001,,a,b\n", "XYZ,2016-01-29,2016-02-29,blank,0000000001,,a,b\n"):
        path.write_text(head + row, encoding="utf-8")
        with pytest.raises(ValueError, match="XYZ"):
            company_numbers.read_filed_for_rulings(path)


def test_the_maker_asks_the_rulings_after_the_lists():
    source = SimpleNamespace(today={"JCI": "0000833444", "TYC": "0000833444"}, earlier={}, carried=set())
    in_it, after = calendar.Month("2016-04", D("2016-03-31"), D("2016-04-01")), calendar.Month("2016-10", D("2016-09-30"), D("2016-10-03"))

    assert make.parts_for("JCI", in_it, source) == () and make.parts_for("JCI", after, source) == (("0000833444", None),) == make.parts_for("TYC", in_it, source)


def test_jcis_market_cap_is_blank_in_its_months_and_every_other_stays(tmp_path):
    path, as_of = tmp_path / "universe_sp500.parquet", {"2016-04": D("2016-03-31"), "2016-12": D("2016-11-30")}        # to 31 Oct since 25 Dec 2026
    pd.DataFrame([(month, key, sic, cap, "cover page", 30.0) for month, key, sic, cap in (("2016-04", "JCI", "3585", 7.0), ("2016-04", "TYC", "3585", 6.0),
                                                                                          ("2016-12", "JCI", "3585", 8.0), ("2016-12", "CB", "6331", 9.0))],
                 columns=["month", "ticker", "sic", "market_cap", "share_count_source", "share_count_age_days"]).to_parquet(path)
    record = tmp_path / "feature_tables.json"
    record.write_text(json.dumps({"sic_codes": {"sp500": {"file": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}}}), encoding="utf-8")

    got = feature_tables.market_caps(path, record, "sp500", as_of)

    assert [(row.date, row.key, row.market_cap) for row in got.frame.itertuples()] == [(D("2016-03-31"), "TYC", 6.0), (D("2016-11-30"), "CB", 9.0), (D("2016-11-30"), "JCI", 8.0)]
    assert (got.about["member_months_blank_by_a_ruling"], got.about["member_months_with_no_market_cap"]) == (1, 1)
    assert len(feature_tables.sic_codes(path, record, "sp500", as_of).frame) == 4                             # the codes are not touched
