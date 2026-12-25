"""WS02-NOA, low net operating assets (registry ws_02.yaml). Tier A.

    value = -(long_term_debt + minority_interest + equity - cash - short_term_investments) / assets a year before

long_term_debt_total stands in where long_term_debt is blank and may not be read as zero. Minority interest is not added where the
equity is already the whole group's. Zero may be read in long_term_debt, minority_interest and short_term_investments."""
from __future__ import annotations

from research.lab.features.ws_02 import parts

WHOLE_GROUP = "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"


def work(view):
    debt, _ = parts.pair(view, "long_term_debt", zero=True)
    total, _ = parts.pair(view, "long_term_debt_total")
    minority, _ = parts.pair(view, "minority_interest", zero=True)
    equity, _ = parts.pair(view, "equity")
    cash, _ = parts.pair(view, "cash")
    invested, _ = parts.pair(view, "short_term_investments", zero=True)
    _, assets_before = parts.pair(view, "assets")
    minority[parts.tag(view, "equity") == WHOLE_GROUP] = 0.0
    return -parts.over(debt.fillna(total) + minority + equity - cash - invested, assets_before)


FEATURE = parts.feature("WS02-NOA", ("long_term_debt", "long_term_debt_total", "minority_interest", "equity", "cash", "short_term_investments", "assets",
                                     "operating_cash_flow"), "Hirshleifer, Hou, Teoh and Zhang (2004), Journal of Accounting and Economics 38", work)
