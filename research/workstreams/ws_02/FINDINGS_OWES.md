# What WS-02's findings report owes

Begun 24 Dec 2026, before any result. From the check before the first run
(`research/reviews/ws_02/pre_run_check.md`), its low issues 3, 4 and 5. Every figure is measured again on the tables of filed figures made
that evening; where the check's own figure has moved, both are given. **S&P 500 / S&P 400.** Tick a line only when the report has it.

*25 Dec 2026: the report has them all (`research/findings/ws_02.md`), and `tests/research/ws_02/test_findings.py` holds it to them.*

## From issue 3: WS02-NOA's lowest ranks that are not the company's

Under "Data", by name. A new holding company's own first balance sheet stands for the year before, so WS02-NOA divides by next to nothing.
From `research/reviews/ws_02/results/loose_ends_sp500.json` and `loose_ends_sp400.json`.

| Name | Index | Months | Assets a year before, in dollars | WS02-NOA |
|---|---|---|---|---|
| WRK | S&P 500 | 3, from September 2016 | 10 | -1,527,800,000 |
| AMCR | S&P 500 | 3, from June 2020 | 130 | -80,567,692 |
| LIN | S&P 500 | 4, from December 2019 | 8,929,551 | -6,690 |
| ARRS | S&P 400 | 4, from December 2016 | 13,211,000 | -315 |
| AM | S&P 400 | 3, between October 2019 and April 2020 | 39,408,000 and 47,705,000 | -126 to -165 |

- [x] These 17 name-months, each at the bottom of its month's ranking. The check found 18: FTI's one, May 2018, has no value any more.
- [x] HRC in December 2021, S&P 400: assets of 4,999.1 dollars, a figure at another scale. It is the top rank of that month in WS02-GPA (317,677),
  WS02-DGPA (317,677) and WS02-CFOA (95,237).
- [x] That both are known limits of the lab's tables, and that nine more values over 5 in size (AMD, CHTR, INCY, LOGM) are not this fault.
- [x] BKR for six months of 2018: assets of exactly nil a year before, so no value (`coverage_change.py`).

## From issue 4: last year's figure is not always of the day of last year's assets

Under "Data". From `what_is_read_*.json` and `loose_ends_*.json`, in the same folder.

- [x] In 21 / 54 places a line's figure a year before is of another day than assets a year before, of 228,533 / 169,727 read into values (the check: 21 of
  261,716 / 57 of 195,993). Two kinds: one year-end balance filed under two dates a few days apart, with one value; and a balance sheet restated on the first day of
  a new year, taken because it is a day nearer to 365.
- [x] For assets alone, 106 / 79 name-months of 40,515 / 30,000 have two balance sheets 355 to 373 days before with different values, over 5% apart in 16 / 15
  (the check: 71 of 40,524 / 51 of 30,002, and 16 / 15).
- [x] That the registry takes "before" "as the lab hands it over", so the values stand as registered.

## From issue 5: four differences from the list's code that the entries do not state

A line each, beside the entry's definition. None changes a tier, and no registry line changes.

- [x] WS02-NOA's equity is all of shareholders' equity, preferred stock in it. The list's code has common equity.
- [x] WS02-NOA's prior evidence (Hou, Xue and Zhang, 0.44% a month, t 3.25) is for the paper's measure, which counts debt due within a year too.
- [x] The list's code leaves financial companies in for NOA, ChInv, PctAcc and Accruals, and drops them only for GP. Here they have no value in any of the seven.
- [x] Where the cash flow is missing, the list's PctAcc falls back on the balance sheet. WS02-PACC has no value there.

## From the new tables (24 Dec 2026)

The registry's words give the coverage before them and are not changed, so the report gives the new one.

- [x] Coverage by year of every entry and of `WS02-ALL`, before and after (`results/coverage_change_*.json`). WS02-NOA and WS02-ACCR first of all.
- [x] That WS02-ACCR covers 42.2% / 43.1% of the companies that are not financial. The list's own limit was half (`CANDIDATES.md`, "The limits").
- [x] What took the lost values, and how many rest on a total of debt or a tag for another part of debt alone.
- [x] That a zero can still be wrong where a line was filed under a tag on none of the lab's lists. `zero_readings` finds none left under the tags it looks for, but
  for CTLT in March to May 2024, where the zero is right: the other figure was filed for a day not yet over.

## Owed already (the hand-over of part 2)

- [x] Coverage by year of WS02-GPA and WS02-DGPA.
- [x] The share of `short_term_investments` that came from each tag, for WS02-NOA (its test plan says so).
- [x] Beside each incremental row, that the controls skip the fourth quarter on about 84% of name-dates and these figures do not.
