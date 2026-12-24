"""
COUNTS FOR THE REVIEW'S LAST PART: what the skill's words leave a workstream to find out for itself. Counting only: no
rule passes or fails here, no return is read, no call is made. What is counted was written down and committed before it
was counted. It reads the lab's side as compare_reader.py kept it (`lab_handed_<index>.parquet`: what the lab's helper
hands a feature, a row a member month and item), in the months of the test window (as-of days to 30 April 2024).

COUNTED, by index
  1 the year before      for each item WS-02 reads: the share (%) of member months with a figure, and with a figure AND the
                         figure a year before, all years and by year. A feature on a change over a year has the second
  2 the tag              for each of those items: the share (%) of its figures that came from each tag (a made figure
                         counts under "made"), all years
  3 may_be_zero          for each of those items: member months where it is True. Then three places where reading the
                         blank as zero looks unsafe, each a count of member months and of names:
       debt              all five debt items blank and every one `may_be_zero`, while the same name has an interest
                         expense handed that is over 0.5% of its assets handed
       inventory         inventory blank and `may_be_zero`, while cost of revenue is handed and current assets are
                         handed (a company that sells goods or services and files a classified balance sheet)
       gross profit      gross_profit blank and `may_be_zero` (a bank's or a property company's blank is not a zero
                         gross profit)
  4 two period ends      for each pair a quality entry is likely to divide (net_income, operating_cash_flow and
                         gross_profit over assets; net_income over equity; current_assets over current_liabilities):
                         member months with both figures, and the share whose two period ends are not the same day

    (from the working copy's top) RESEARCH_DATA_ROOT=<the data folder> python -m research.reviews.filed_figures.words_evidence
"""
from __future__ import annotations

from pathlib import Path

from research.reviews.filed_figures import compare_reader as compare
from research.reviews.filed_figures.sample_to_filings import ITEMS

RESULT = Path(__file__).resolve().parent / "results" / "words_evidence.json"
DEBT = ("long_term_debt", "debt_due_in_a_year", "short_term_borrowings", "current_debt_all", "long_term_debt_total")
PAIRS = (("net_income", "assets"), ("operating_cash_flow", "assets"), ("gross_profit", "assets"), ("net_income", "equity"),
         ("current_assets", "current_liabilities"))
ALSO = ("interest_expense", "cost_of_revenue")


def _share(part: int, whole: int) -> float | None:
    return round(100.0 * part / whole, 1) if whole else None


def main() -> None:
    import pandas as pd

    from research.lab import paths, results
    from research.lab0 import guard

    guard.use_scratch(paths.scratch_db())
    out: dict = {"what_it_is": __doc__, "no_return_read": True, "indexes": {}}
    for index in compare.INDEXES:
        lab = pd.read_parquet(paths.must_exist(compare.LOCAL / f"lab_handed_{index}.parquet"))
        lab = lab[(lab["date"] <= compare.WINDOW_END).to_numpy() & lab["item"].isin(ITEMS + ALSO).to_numpy()]
        lab = lab.assign(year=[day.year if day.month < 12 else day.year + 1 for day in lab["date"]])          # the year of the month entered
        member_months = lab.groupby("item").size().iloc[0]
        by_year = lab[lab["item"] == "assets"].groupby("year").size()
        mine: dict = {"member_months": int(member_months), "the_year_before": {}, "the_tag": {}, "may_be_zero": {}, "two_period_ends": {}}
        for item in ITEMS:
            rows = lab[lab["item"] == item]
            has, both = rows["value"].notna(), rows["value"].notna() & rows["before"].notna()
            mine["the_year_before"][item] = {
                "a figure": _share(int(has.sum()), len(rows)), "and the year before": _share(int(both.sum()), len(rows)),
                "by year": {str(year): [_share(int(has[(rows["year"] == year).to_numpy()].sum()), int(n)),
                                        _share(int(both[(rows["year"] == year).to_numpy()].sum()), int(n))] for year, n in by_year.items()}}
            tags = rows.loc[has, "tag"].map(lambda tag: "made: " + tag if " less " in tag else tag).value_counts()
            mine["the_tag"][item] = {tag: _share(int(n), int(has.sum())) for tag, n in tags.items()}
            mine["may_be_zero"][item] = int(rows["may_be_zero"].sum())
        wide_value = lab.pivot(index=["date", "key"], columns="item", values="value")
        wide_zero = lab.pivot(index=["date", "key"], columns="item", values="may_be_zero").astype(bool)
        wide_end = lab.pivot(index=["date", "key"], columns="item", values="period_end")

        def said(rows) -> dict:
            return {"member months": int(rows.sum()), "names": int(rows[rows].index.get_level_values("key").nunique())}

        no_debt = wide_zero[list(DEBT)].all(axis=1)
        cost = wide_value["interest_expense"] / wide_value["assets"]
        mine["may_be_zero"]["unsafe"] = {
            "debt: all five blank and may be zero": said(no_debt),
            "debt: of them, with an interest expense handed": said(no_debt & wide_value["interest_expense"].notna()),
            "debt: of them, interest expense over 0.5% of assets": said(no_debt & (cost > 0.005)),
            "inventory: blank and may be zero": said(wide_zero["inventory"]),
            "inventory: of them, with cost of revenue and current assets handed": said(wide_zero["inventory"] & wide_value["cost_of_revenue"].notna()
                                                                                      & wide_value["current_assets"].notna()),
            "gross profit: blank and may be zero": said(wide_zero["gross_profit"])}
        for top, bottom in PAIRS:
            have = wide_value[top].notna() & wide_value[bottom].notna()
            apart = have & (wide_end[top] != wide_end[bottom])
            mine["two_period_ends"][f"{top} over {bottom}"] = {"member months with both": int(have.sum()), "two period ends": int(apart.sum()),
                                                              "share": _share(int(apart.sum()), int(have.sum()))}
        out["indexes"][index] = mine
        print(index, "member months", mine["member_months"], "unsafe:", {word: n["member months"] for word, n in mine["may_be_zero"]["unsafe"].items()})
    print(results.write_new(RESULT, out, default=str).name)


if __name__ == "__main__":
    from research.lab import pull

    with pull.no_network():
        main()
