"""What WS-18's two features share (registry ws_18.yaml; research/workstreams/ws_18/design.md, Sections 2, 4 and 5). Each is twelve months of one filed figure over the lab's market cap.

  the figure      the lab's filed figures as the view hands them over (research.lab.features.filed), cut off at its day: the newest twelve months, its period ended no more than 200 days before,
                  under the first of the item's tags that has one. One the lab blanks stays blank
  a blank         stays a blank. Nothing is read as zero, whatever may_be_zero says
  the market cap  the lab's own, for the whole company, at the close of the view's day. A name with none has no value
  the SIC code    the view's day's own. A name with no code is kept

There is one division and nothing before it, so equal companies get equal numbers, to the last digit."""
from __future__ import annotations

from typing import Callable

import pandas as pd

from research.lab.features import filed
from research.lab.features.interface import Feature, Label

LAG_RULE = ("filed figures by the day each became public, and the market cap and SIC code of the as-of day, the prior month's last trading day; no period ended over 200 days "
            "before it")


def sic_codes(view) -> pd.Series:
    """The code of every name of the month on the view's day, as a number; blank where it has none."""
    codes = view.table("sic_codes")
    today = codes[(codes["date"] == view.as_of).to_numpy()]
    return pd.Series(today["sic"].astype(int).to_numpy(), index=today["key"].to_numpy(), dtype=float).reindex(view.keys())


def feature(entry_id: str, item: str, literature_ref: str, *, left_out: tuple, keep: Callable | None = None) -> Feature:
    """The Feature of one entry: `item` over the market cap. `left_out`: the first and the last SIC code of the companies with no value. `keep`: says which figures are kept, where not all are."""
    def compute(view, as_of) -> pd.Series:
        amount = filed.figures(view, item)["value"]
        if keep is not None:
            amount = amount.where(keep(amount))
        codes = view.remember("ws-18: SIC codes", lambda: sic_codes(view))
        return (amount / filed.market_caps(view)).mask(codes.between(*left_out))

    return Feature(Label(id=entry_id, workstream="ws-18", inputs=(item, "market_caps", "sic_codes"), lag_rule=LAG_RULE, expected_sign=1, literature_ref=literature_ref), compute)
