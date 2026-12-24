# Ten zeros held back by the second kind of tag alone, read against SEC's facts

24 Dec 2026. The draw, its seed (2,000,900) and the rule of the reading are `second_kind_ten.py`, committed at `75d33ea`
before the draw. The figures are `results/second_kind_ten.json`, but for those marked (*), which were looked up by hand in the
same facts files after the draw. Dollars in millions. No return was read.

**The question**: the line had been read as zero, and the lab now holds that zero back because of a total of debt, or a tag for another
part of debt. Was the zero right?

## Bottom line

| | Right | Wrong on that day | Not settled |
|---|---|---|---|
| WS02-NOA, long-term debt | 1 | 0 | 4 |
| WS02-ACCR, short-term borrowings | 4 | 0 | 1 |

- **For WS02-NOA the zero was very likely wrong in three of the four that are not settled.** SEC's facts for the day do not say when their
  debt falls due. Those for their last year-end do, three to six months before: billions fell due after a year.
- **For WS02-ACCR the zero was right in four of five.** The total of current debt was the long-term debt falling due and nothing else, to
  the dollar. Those four values were good, and are blank now.
- Ten are a look and not an estimate. No share of the whole is taken from them.

## WS02-NOA: was there no long-term debt?

| | Name, month | Day | What held it back | What the facts show | The zero was |
|---|---|---|---|---|---|
| 1 | TOL, 2020-07, S&P 400 | 30 Apr 2020 | SeniorNotes 2,660.8; LoansPayable 1,556.6; LineOfCredit 1,240.6 | No current liabilities and no debt due within a year are filed for the day. At the last year-end, 31 Oct 2019, 1,203.0 fell due in years two to five (*) | Not settled for the day; wrong six months before |
| 2 | DHI, 2017-03, S&P 500 | 31 Dec 2016 | NotesPayable 3,217.6 | The same. At 30 Sep 2016, 2,502.9 fell due after the first year (*) | Not settled for the day; wrong three months before |
| 3 | GM, 2022-05, S&P 500 | 31 Mar 2022 | A total of 109,867, filed for 31 Dec 2021 (*) | SEC's facts file holds no figure of its debt for the day. At 31 Dec 2021 the total was above all current liabilities, 74,408 (*), so at least 35,459 was due later | Not settled for the day; wrong three months before |
| 4 | MEDP, 2022-09, S&P 400 | 30 Jun 2022 | LineOfCredit 249.7 | It is ShortTermBorrowings, 249.7, and the payments due in the next twelve months, 249.7. No other debt is filed | **Right** |
| 5 | HCSG, 2018-09, S&P 400 | 30 Jun 2018 | LineOfCredit 40.5 | Current liabilities are 164.4, so it could be inside them. Nothing says when it falls due | Not settled |

## WS02-ACCR: were there no short-term borrowings, on the day and a year before?

| | Name, month | Day | What held it back | What the facts show | The zero was |
|---|---|---|---|---|---|
| 6 | RH, 2022-02, S&P 400 | 30 Oct 2021 | NotesAndLoansPayableCurrent 20.0; NotesPayableCurrent 53.0 a year before | By SEC's definition both are long-term notes falling due. But the line for that holds 18.9 and 22.5, so they are not in it. Neither line has them | Not settled. The value missed them: a change of 33.0, or 0.8% of average assets |
| 7 | CHRW, 2019-11, S&P 500 | 30 Jun 2019 | DebtCurrent 66.0, a year before | It is LongTermDebtCurrent, 66.0. On the day both kinds are nil: all the debt, 1,253.8, is due later | **Right**, both days |
| 8 | GME, 2023-04, S&P 400 | 28 Jan 2023 | DebtCurrent 4.1 a year before | It is LongTermDebtCurrent, 4.1. On the day all the debt, 39.5, is 10.8 falling due and 28.7 later | **Right**, both days |
| 9 | WOR, 2022-03, S&P 400 | 30 Nov 2021 | DebtCurrent 0.5, filed for 31 May 2021 (*) | It is LongTermDebtCurrent, 0.5 (*). On both days the facts hold that line (0.3 and 0.2) and the later part, and no other debt | **Right**, both days |
| 10 | GTLS, 2023-12, S&P 400 | 30 Sep 2023 | ConvertibleNotesPayableCurrent 256.7, a year before | It is LongTermDebtCurrent, 256.7. All the debt is accounted for on both days: 4,077.0 is 277.1 and 3,799.9; 837.5 is 256.7 and 580.8 | **Right**, both days |

## What it points to

The two entries lose their values to different things. **A total of debt is a fair reason to hold back a zero in long-term debt.** A
total, or another part, that **equals the other line's own figure for the same day** is not a reason to hold back a zero: it is that other line
again. How many of the lost values are of that kind is counted in `second_kind_equal.py`, written after this reading and before its count.

**Counted** (`results/second_kind_equal.json`), S&P 500 / S&P 400: of WS02-ACCR's 883 / 918 values whose lost lines are all debt and rest on the second kind alone,
295 / 233 rest only on a figure that is the other line's again. With them back the entry would cover 42.9% / 43.9% of the companies that are not financial, in place of
42.2% / 43.1%. For WS02-NOA it is 0 of 225 and 22 of 327. So the ten showed more of this kind than there is: four of five drawn, and about three in ten counted.
