# The 60 member months worked out by hand: how, and what counts as agreeing

Written and committed before the sample is drawn and before the jumps are measured. The 40 and the 20 are
drawn by `sample.py`, by the rule in the first lines of `own_caps.py`.

## How one member month is worked out

From the files on disk alone, with no code of the lab's and none of the red team's own reading
(`own_caps.py`): a few lines of Python that open a file and print its rows are the hand's tools.

1. **The company.** The company number the lab's table gives the key that month. SEC's name for that number
   on the day, from its filing list on disk (the name, and the former names with their dates), and, from
   January 2021, SEC's dated ticker list nearest the day. Is it the company the index member was? Said as
   yes, no, or cannot be told from disk.
2. **The count.** Every row of the cover-page tag (`dei:EntityCommonStockSharesOutstanding`) and of the
   balance sheet's (`us-gaap:CommonStockSharesOutstanding`) filed on or before the day, in annual and
   quarterly reports: the newest by the day it describes, with its filing, its form, the day filed and the
   value. Where the report's own first page is on disk (`raw/edgar_phase1/annual_reports`,
   `raw/edgar_phase1/filings_read`), the count is read there too and set beside the facts file's.
3. **Its classes.** Does the company have more than one class of common share, as far as disk shows (the
   rulings table; class tags in its facts; the cover page where it is on disk)? If so, what the count used
   covers.
4. **Its size beside the other figures.** The count beside the quarter's average count nearest its day and
   beside the count before it: a count over 1.25 times or under 0.8 of either is said, with the reason
   where one is on disk (a split, a merger, a share issue, a buyback).
5. **Splits.** Any step in (close as traded) over (split-adjusted close) after the day the count describes
   and on or before the as-of day, with Alpaca's typed list on disk for the same day. Is the count on the
   basis before or after it?
6. **The close.** The close as traded on the as-of day in the name's raw price file, with the two bars
   either side; from 10 November 2020, the same day in the second pull (`raw/alpaca/raw_and_split`).
7. **The figure.** Count x splits x close, beside the lab's.

## What is said of each

- **agrees**: the hand figure is within 0.01% of the lab's, the count is the newest one filed by the day,
  it is in age, the company is the member, and nothing in 3 to 5 puts the count in doubt;
- **agrees, with a doubt**: the same figure, and something in 1 or 3 to 6 that makes it the wrong figure for
  the company's size, said in one line with its evidence;
- **differs**: by how much, and which part differs;
- **could not be checked**: which part, and what is missing from disk.

For a jump, both months are worked out, and one line says what moved the count between them and which of
the two figures, if either, is wrong.
