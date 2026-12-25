"""WS02-ACCR, low balance sheet accruals (registry ws_02.yaml). Tier A.

    value = -(change in current_assets - change in (cash + short_term_investments) - change in current_liabilities
              + change in the debt in them - depreciation) / the average of assets and assets a year before

The debt in them is current_debt_all, or debt_due_in_a_year + short_term_borrowings where current_debt_all has not both years. Zero
may be read in short_term_investments, debt_due_in_a_year and short_term_borrowings."""
from __future__ import annotations

from research.lab.features.ws_02 import parts


def debt_change(view):
    """The year's change in the debt that is in the current liabilities."""
    due, borrowed = parts.change(view, "debt_due_in_a_year", zero=True), parts.change(view, "short_term_borrowings", zero=True)
    return parts.change(view, "current_debt_all").fillna(due + borrowed)


def work(view):
    liquid = parts.change(view, "cash") + parts.change(view, "short_term_investments", zero=True)
    worn, _ = parts.pair(view, "depreciation")
    accruals = parts.change(view, "current_assets") - liquid - parts.change(view, "current_liabilities") + debt_change(view) - worn
    return -parts.over(accruals, parts.average_assets(view))


FEATURE = parts.feature("WS02-ACCR", ("current_assets", "cash", "short_term_investments", "current_liabilities", "current_debt_all", "debt_due_in_a_year",
                                      "short_term_borrowings", "depreciation", "assets", "operating_cash_flow"), "Sloan (1996), The Accounting Review 71(3)", work)
