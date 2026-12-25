"""Whether a figure that holds a zero back is only the other line's again (research/workstreams/ws_02/second_kind_equal.py), on made-up facts."""
from __future__ import annotations

from datetime import date

from research.workstreams.phase_2 import filed_figures_make as make
from research.workstreams.ws_02 import coverage_change as cc
from research.workstreams.ws_02 import second_kind_equal as equal

D = date.fromisoformat
DAY, AS_OF = D("2021-12-31"), D("2022-05-31")


def facts(**tags) -> dict:
    """{tag: [(day, value, filed), ...]} as SEC gives them."""
    return {"facts": {"us-gaap": {tag: {"units": {"USD": [{"end": end, "val": value, "filed": filed, "form": "10-K", "accn": f"{tag}{end}{filed}"} for end, value, filed in rows]}}
                                  for tag, rows in tags.items()}}}


def left(line: str, tags: list, **found) -> list:
    return equal.not_explained(line, tags, facts(**found), {}, DAY, AS_OF)


def test_a_total_that_is_the_debt_falling_due_to_the_dollar_is_that_line_again():
    due = [("2021-12-31", 66.0, "2022-02-20")]
    assert left("short_term_borrowings", ["DebtCurrent"], DebtCurrent=due, LongTermDebtCurrent=due) == []
    assert left("short_term_borrowings", ["DebtCurrent"], DebtCurrent=due, LongTermDebtAndCapitalLeaseObligationsCurrent=due) == []
    assert left("short_term_borrowings", ["DebtCurrent"], DebtCurrent=due, LongTermDebtCurrent=[("2021-12-31", 65.9, "2022-02-20")]) == ["DebtCurrent"]      # near is not equal
    assert left("short_term_borrowings", ["DebtCurrent"], DebtCurrent=due) == ["DebtCurrent"]                                                               # no other line
    assert left("short_term_borrowings", ["DebtCurrent"], DebtCurrent=due, LongTermDebtCurrent=[("2021-09-30", 66.0, "2021-11-01")]) == ["DebtCurrent"]     # of another day


def test_every_figure_that_holds_the_line_must_be_explained_last_years_too():
    total = [("2021-12-31", 66.0, "2022-02-20"), ("2020-12-31", 40.0, "2021-02-20")]
    assert left("short_term_borrowings", ["DebtCurrent"], DebtCurrent=total, LongTermDebtCurrent=total) == []
    assert left("short_term_borrowings", ["DebtCurrent"], DebtCurrent=total, LongTermDebtCurrent=total[:1]) == ["DebtCurrent"]
    older = [("2021-12-31", 66.0, "2022-02-20"), ("2020-12-20", 40.0, "2021-02-20")]                                                                       # 376 days before: it holds nothing
    assert left("short_term_borrowings", ["DebtCurrent"], DebtCurrent=older, LongTermDebtCurrent=older[:1]) == []
    later = total + [("2021-06-30", 9.0, "2022-08-01")]                                                                                                    # not public by the day
    assert left("short_term_borrowings", ["DebtCurrent"], DebtCurrent=later, LongTermDebtCurrent=total) == []


def test_each_line_has_its_own_other_lines():
    one, two, both = [("2021-12-31", 30.0, "2022-02-20")], [("2021-12-31", 20.0, "2022-02-20")], [("2021-12-31", 50.0, "2022-02-20")]
    assert left("debt_due_in_a_year", ["CommercialPaper"], CommercialPaper=one, ShortTermBorrowings=one) == []
    assert left("debt_due_in_a_year", ["CommercialPaper"], CommercialPaper=one, LongTermDebtCurrent=one) == ["CommercialPaper"]                             # that is the line itself
    assert left("long_term_debt", ["LineOfCredit"], LineOfCredit=one, ShortTermBorrowings=one) == []
    assert left("long_term_debt", ["LoansPayable"], LoansPayable=both, ShortTermBorrowings=one, LongTermDebtCurrent=two) == []                              # the two added up
    assert left("long_term_debt", ["LoansPayable"], LoansPayable=both, ShortTermBorrowings=one) == ["LoansPayable"]


def test_a_value_comes_back_only_where_all_its_lines_do(monkeypatch):
    due = [("2021-12-31", 66.0, "2022-02-20")]
    monkeypatch.setattr(make, "read_parts", lambda parts: (facts(DebtCurrent=due, LongTermDebtCurrent=due, LinesOfCreditCurrent=[("2021-12-31", 5.0, "2022-02-20")]), {}))
    row = {"entry": cc.ACCR, "month": "2022-06", "key": "A", "filings": "0000000001", "day": "2021-12-31", "as_of": "2022-05-31"}
    rows = equal.some_rows(("0000000001", [{**row, "lines": {"short_term_borrowings": ["DebtCurrent"]}},
                                           {**row, "key": "B", "lines": {"short_term_borrowings": ["DebtCurrent"], "debt_due_in_a_year": ["LinesOfCreditCurrent"]}}]))
    after = {"not_financial": 10, "each": {cc.NOA: {"name_months": 7}, cc.ACCR: {"name_months": 4}}}
    got = equal.told(rows, after)
    assert (got[cc.ACCR]["values_looked_at"], got[cc.ACCR]["would_come_back"], got[cc.ACCR]["by_lines"]) == (2, 1, {"short_term_borrowings": 1})
    assert (got[cc.ACCR]["of_those_not_financial_now"], got[cc.ACCR]["and_with_them_back"]) == (40.0, 50.0)
    assert got[cc.ACCR]["the_figures_not_explained_by_tag"] == {"LinesOfCreditCurrent": 1} and got[cc.NOA]["values_looked_at"] == 0
