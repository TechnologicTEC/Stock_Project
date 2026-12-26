# The 20 drawn member months of the S&P 500, worked out by hand

These are entries 1 to 20 of `research/reviews/market_caps/results/sample.json`, worked out from the raw
files on disk by the steps of `research/reviews/market_caps/by_hand_rule.md`. No code of the lab's and no
part of the red team's own reader was used. No call was made to any source and no return was computed.

**Result: 18 agree, 2 agree with a doubt (S03 Carnival, S13 Cardinal Health), none differs, none is left
unchecked.** All 20 lab figures equal count x split factor x close exactly.

What holds for every row, so it is not repeated:

- Counts are from `raw/edgar/companyfacts/CIK<number>.json.gz`; names and acceptance times from
  `raw/edgar/submissions` (and `raw/edgar_phase1/submissions_older` where there is one); closes from
  `raw/alpaca/phase1_2016/raw/<key>.json`; the second pull from `raw/alpaca/raw_and_split/<key>.json`.
- "Cover" is the cover-page tag, "sheet" the balance sheet's, "average" the quarter's basic average count.
  Acceptance times are UTC as SEC's list writes them.
- **The first page of the report that gave the count is not on disk for any of the 20.** So no count was read
  on the page itself; each rests on SEC's facts file.
- "One class" means: no ruling in `share_class_rulings.csv`, no class tag in the facts file, and a cover count
  close to the average. The facts file leaves out figures reported by class, so this is good evidence and
  not proof.
- No used count has a day after its filing day, and no day it describes was filed at two values by the
  as-of day.
- Between the count's day and the as-of day the ratio of traded to split-adjusted close is flat at 1 in all
  20, and the typed list of corporate actions has no split. The split factor is 1 throughout.

## S01 STX, 30 September 2025

- Company: 0001137789, Seagate Technology Holdings plc; SEC's list of 2025-08-19 has STX as this number.
- Count: cover 212,677,178 for 2025-07-29, 10-K filed 2025-08-01 (0001137789-25-000157), accepted 20:14 that
  day. Sheet 212,668,547 for 2025-06-27, same filing. One class.
- Size: 1.003 of the nearest average (212,000,000 to 2025-03-28), 1.002 of the count before (212,217,463).
- Close: 236.06 (before 229.14, after 256.84); second pull 236.06. Figure 50,204,574,638.68.
- **agrees**

## S02 MET, 30 April 2020

- Company: 0001099219, MetLife Inc, no former name.
- Count: cover 915,828,071 for 2020-02-14, 10-K filed 2020-02-21 (0001099219-20-000064), accepted 00:45 that
  day. Sheet 915,338,098 for 2019-12-31. The next count describes the as-of day itself (907,588,731) but was
  filed 2020-05-08, so it was not known yet. One class of common; the other tickers are preferred.
- Size: 0.985 of the average to 2019-09-30 (929,600,000), 0.996 of the count before (919,631,257).
- Splits: the only step (1.122) is the spin-off of 2017-08-07, before the count.
- Close: 36.08 (before 37.48, after 34.68); before the second pull starts. Figure 33,043,076,801.68.
- **agrees**

## S03 CCL, 31 March 2026

- Company: 0000815097, Carnival Corp on the day (renamed Carnival Corp Ltd. after 2026-04-29); SEC's list of
  2026-03-29 has CCL as this number. The same list has a second registrant, Carnival plc, 0001125259, under CUK.
- Count: cover 1,239,000,212 for 2026-03-19, 10-Q filed 2026-03-27 (0000815097-26-000037), accepted 15:12 that
  day. There is no sheet count in the facts file.
- Classes: the average in that same 10-Q is 1,379,000,000 (quarter to 2026-02-28). The cover count is 0.898 of
  it, about 140 million shares short. The gap closes once the two companies become one: the typed list turns
  CUK into CCL on 2026-05-08, and the next cover count is 1,369,649,119 (2026-06-19), 0.991 of its average.
  So the count used appears to be Carnival Corp's own shares without Carnival plc's, while the average covers
  both. That the two were one business under two listings is general knowledge; the filing that says so is not
  on disk.
- Size: 1.002 of the count before (1,236,706,612). The 0.898 is inside the rule's 0.8 limit, so a limit on
  size alone would not raise it.
- Close: 25.88 (before 23.96, after 26.58); second pull 25.88. Figure 32,065,325,486.56. On the average count
  it would be 35.69 billion, so the lab's is about 10% low.
- **agrees, with a doubt**: the count leaves out Carnival plc's shares. It is not only this month: the cover
  count is 0.73 to 0.77 of the average in 2016, 2018 and early 2020, and 0.87 to 0.91 in the 2022 to 2025 rows
  read (leaving out 2022-09-22, where the average itself is filed at the wrong scale). CCL has no line in the
  rulings table.

## S04 NDAQ, 30 November 2026

- Company: 0001120193, Nasdaq, Inc.; SEC's list of 2026-11-01 has NDAQ as this number.
- Count: cover 554,962,751 for 2026-10-16, 10-Q filed 2026-10-22 (0001120193-26-000020), accepted 18:03 that
  day. Sheet 558,441,448 for 2026-09-30. One class. (Older sheet days in 2024 and 2025 were filed twice, once
  rounded to a million; not used here.)
- Size: 0.993 of the average (558,930,776), 0.993 of the count before (558,977,372).
- Splits: 3-for-1 on 2022-08-29, before the count.
- Close: 109.38 (before 109.14); second pull 109.38. The file ends on this day, so there is no bar after.
  Figure 60,701,825,704.38.
- **agrees**

## S05 KEY, 30 November 2026

- Company: 0000091576, KeyCorp /New/; SEC's list of 2026-11-01 has KEY as this number.
- Count: cover 1,055,979,769 for 2026-10-30, 10-Q filed 2026-11-03 (0000091576-26-000023), accepted 21:45 that
  day. No sheet count in the facts file. One class of common; the other tickers are preferred.
- Size: 1.001 of the average (1,054,951,000), 0.990 of the count before (1,067,128,554).
- Close: 20.34 (before 20.50); second pull 20.34; no bar after. Figure 21,478,628,501.46.
- **agrees**

## S06 PCAR, 30 September 2025

- Company: 0000075362, PACCAR Inc, no former name; SEC's list of 2025-08-19 has PCAR as this number.
- Count: cover 525,103,392 for 2025-07-25, 10-Q filed 2025-07-31 (0000950170-25-100887), accepted 20:06 that
  day. No sheet count in the facts file. One class.
- Size: 0.998 of the average (525,900,000), 1.000 of the count before (524,959,425).
- Splits: 3-for-2 on 2023-02-08, before the count.
- Close: 98.32 (before 99.85, after 97.71); second pull 98.32. Figure 51,628,165,501.44.
- **agrees**

## S07 CHTR, 28 March 2024

- Company: 0001091667, Charter Communications, Inc. /MO/; SEC's list of 2024-04-01 has CHTR as this number.
- Count: average 149,004,322 for 2023-07-01 to 2023-09-30, 10-Q filed 2023-10-27 (0001091667-23-000143),
  accepted 11:06 that day. It is the newest quarter's average, 180 days old. An ordinary count would have been
  270,927,828 for 2016-06-30, over seven years old: later ones are not in the facts file.
- Newer information: the 10-K filed 2024-02-02 gives only the year's average, 149,208,188. Four times that less
  the three quarters gives a fourth quarter near 146.3 million, so the count used is about 1.8% above the
  newest that could be worked out.
- Classes: ruled "add the classes up". Class B is one share (2016, 2021 and 2026 reports on disk). In the
  report on disk for 2021-09-30, class A is 179,291,073 against an average of 181,925,180. The average covers
  the common classes. It does not hold the partnership units that others can exchange for shares (the 10-Q for
  2026-09-30 describes them); those are not a class of share, and how many there were in 2024 was not found.
- Size: 0.993 of the quarter before (150,091,880).
- Close: 290.63 (before 293.51, after 284.15 on 1 April); second pull 290.63. The 29th was a market holiday.
  Figure 43,305,126,102.86.
- **agrees**

## S08 ROST, 30 December 2016

- Company: 0000745732, Ross Stores Inc on the day.
- Count: cover 394,120,444 for 2016-11-15, 10-Q filed 2016-12-07 (0000745732-16-000066), accepted 01:07 that
  day. The sheet's newest is 402,339,000 for 2016-01-30, older. One class.
- Size: 1.008 of the average (390,870,000), 0.994 of the count before (396,579,811).
- Splits: 2-for-1 on 2015-06-11 (`split_list_fixes.csv`), before the count.
- Close: 65.60 (before 66.37, after 65.61). Figure 25,854,301,126.40.
- **agrees**

## S09 UPS, 31 October 2018

- Company: 0001090727, United Parcel Service Inc, no former name.
- Count: average 865,000,000 for 2018-07-01 to 2018-09-30, 10-Q filed 2018-10-30 (0001090727-18-000039),
  accepted 21:04 that day, the evening before the as-of day. An ordinary count would have been 713,924,267 for
  2010-02-17, over eight years old.
- Classes: ruled "add the classes up". Two reports on disk show that the average covers both: A 194,272,074
  and B 696,142,653 add to 890,414,727 in October 2015 against an average of 895,000,000; and 870,532,608 in
  April 2021 against 872,000,000.
- Size: 0.999 of the quarter before (866,000,000).
- Close: 106.54 (before 107.07, after 107.52). Figure 92,157,100,000.
- **agrees**

## S10 AMZN, 31 May 2024

- Company: 0001018724, Amazon Com Inc, no former name; SEC's list of 2024-06-06 has AMZN as this number.
- Count: cover 10,406,627,415 for 2024-04-24, 10-Q filed 2024-05-01 (0001018724-24-000083), accepted
  2024-04-30 22:38. Sheet 10,403,000,000 for 2024-03-31. One class.
- Size: 1.001 of the average (10,393,000,000), 1.002 of the count before (10,387,381,291).
- Splits: 20-for-1 on 2022-06-06, before the count.
- Close: 176.44 (before 179.32, after 178.34); second pull 176.44. Figure 1,836,145,341,102.60.
- **agrees**

## S11 EXPE, 30 November 2017

- Company: 0001324424, Expedia, Inc. on the day (Expedia Group from March 2018).
- Count: average 152,088,000 for 2017-07-01 to 2017-09-30, 10-Q filed 2017-10-27 (0001324424-17-000061),
  accepted 2017-10-26 22:00. An ordinary count: none in the facts file.
- Classes: ruled "add the classes up". The report on disk for 2018-09-30 gives the two classes at 2017-12-31 as
  138,939,000 and 12,800,000, together 151,739,000, 0.2% below the average used. (That report came later; it
  is used here only as a check.)
- Size: 1.003 of the quarter before (151,582,000).
- Close: 122.50 (before 122.02, after 122.7099). Figure 18,630,780,000.
- **agrees**

## S12 CRM, 31 May 2019

- Company: 0001108524, Salesforce Com Inc on the day.
- Count: cover 771,000,000 for 2019-02-28, 10-K filed 2019-03-08 (0001108524-19-000009). Sheet 770,000,000 for
  2019-01-31. The next was filed 2019-06-05. The acceptance time is not on disk (the list starts 2023-08-23),
  but the filing day is 84 days earlier. The count is rounded to a million by the company. One class.
- Size: 1.014 of the average to 2018-10-31 (760,000,000), 1.008 of the count before (765,000,000).
- Close: 151.41 (before 155.66, after 145.10). Figure 116,737,110,000.
- Beside the point here: the sheet count for 2018-01-31 was filed as 707,460,000 in 2018, the same as the year
  before, and as 730,000,000 in 2019. The first looks like a carried-forward figure. A later cover count
  replaced it, so it does not touch this month.
- **agrees**

## S13 CAH, 30 November 2017

- Company: 0000721371, Cardinal Health Inc.
- Count: cover 320,063,302 for 2017-10-31, 10-Q filed 2017-11-07 (0000721371-17-000145), accepted 21:22 that
  day. No sheet count in the facts file. One class.
- The doubt: the 10-Q filed 2016-11-02 (0000721371-16-000323) gave the same number, 320,063,302, for
  2016-10-27. The same to the last share a year apart is not likely to be chance. The counts either side are
  316,453,664 (2017-07-31) and 314,706,914 (2018-01-31), and the average to 2017-09-30 is 316,000,000. The
  same 10-Q also tags 364 million issued and 44 million in treasury for 2017-09-30, again last year's figures,
  where the reports before and after have 327 and 11 million. So the filing's tags seem to have been carried
  forward from the year before.
- Size: 1.013 of the average, 1.011 of the count before: inside any limit on size.
- Close: 59.19 (before 59.11, after 58.90). Figure 18,944,546,845.38. On 314.7 to 316 million shares it would
  be 18.63 to 18.70 billion, so the lab's is 1% to 2% high.
- The report's first page is not on disk, so whether the page has the same number as the tag was not checked.
- **agrees, with a doubt**: the filed count looks like the year before's, about 1% to 2% too high.

## S14 ON, 30 December 2022

- Company: 0001097864, ON Semiconductor Corp; SEC's list of 2023-01-03 has ON as this number.
- Count: cover 432,423,573 for 2022-10-26, 10-Q filed 2022-10-31 (0001628280-22-027363), accepted 14:23 that
  day. Sheet 432,406,805 for 2022-09-30. One class.
- Size: 0.999 of the average (432,900,000), 0.998 of the count before (433,236,398).
- Close: 62.37 (before 62.71, after 61.61); second pull 62.37. Figure 26,970,258,248.01.
- **agrees**

## S15 GLW, 30 November 2016

- Company: 0000024741, Corning Inc /NY, no former name.
- Count: cover 951,225,180 for 2016-10-14, 10-Q filed 2016-10-27 (0000024741-16-000118). No sheet count in the
  facts file, but shares issued less treasury shares (1,689 less 738 million, 2016-09-30) give 951 million. The
  acceptance time is not on disk; the filing day is 34 days earlier. One class.
- Size: 0.973 of the average (978,000,000), 0.917 of the count before (1,036,877,161). The fall is a buyback:
  3.884 billion dollars spent in nine months against 1.515 in six, so 2.369 billion in the quarter.
- Close: 24.03 (before 24.17, after 23.53). Figure 22,857,941,075.40.
- **agrees**

## S16 REG, 31 October 2019

- Company: 0000910606, Regency Centers Corp.
- Count: cover 167,557,086 for 2019-08-02, 10-Q filed 2019-08-06 (0001564590-19-029450), accepted 21:05 that
  day. No sheet count in the facts file. The next was filed 2019-11-04, after the day. One class of common.
- Size: 1.000 of the average (167,536,000), 1.000 of the count before (167,518,691).
- Close: 67.24 (before 69.75, after 67.09). Figure 11,266,538,462.64.
- **agrees**

## S17 PTC, 31 May 2022

- Company: 0000857005, PTC Inc.; SEC's list of 2022-06-05 has PTC as this number.
- Count: cover 116,975,944 for 2022-05-04, 10-Q filed 2022-05-05 (0001564590-22-018300), accepted 20:43 that
  day. Sheet 116,976,000 for 2022-03-31. One class.
- Size: 1.000 of the average (117,008,000), 1.000 of the count before (116,952,189).
- Close: 116.53 (before 118.65, after 116.42); second pull 116.53. Figure 13,631,206,754.32.
- **agrees**

## S18 GILD, 31 October 2018

- Company: 0000882095, Gilead Sciences Inc.
- Count: cover 1,296,340,593 for 2018-07-30, 10-Q filed 2018-08-06 (0000882095-18-000022), accepted 20:16 that
  day. Sheet 1,296,000,000 for 2018-06-30. The next was filed 2018-11-06, after the day. One class.
- Size: 0.999 of the average (1,298,000,000), 0.997 of the count before (1,300,260,832).
- Close: 68.18 (before 72.04, after 70.31). Figure 88,384,501,630.74.
- **agrees**

## S19 GPN, 30 November 2022

- Company: 0001123360, Global Payments Inc, no former name; SEC's list of 2022-12-04 has GPN as this number.
- Count: cover 270,401,146 for 2022-10-26, 10-Q filed 2022-10-31 (0001123360-22-000030), accepted 13:50 that
  day. Sheet 270,307,707 for 2022-09-30. One class.
- Size: 0.983 of the average (275,030,000), 0.976 of the count before (277,162,888).
- Splits: 2-for-1 on 2015-11-02 (`split_list_fixes.csv`), before the count.
- Close: 103.78 (before 99.83, after 103.53); second pull 103.78. Figure 28,062,230,931.88.
- **agrees**

## S20 BAC, 29 January 2016

- Company: 0000070858, Bank of America Corp /DE/ in the filing list. The facts file under this number is headed
  "BofA Finance LLC", which looks like a co-registrant's name; the counts are the bank's.
- Count: cover 10,412,479,671 for 2015-10-29, 10-Q filed 2015-10-30 (0000070858-15-000103). Sheet 10,427,305,035
  for 2015-09-30. The next was filed 2016-02-24, after the day. The acceptance time is not on disk (the list
  starts 2025-12-02); the filing day is 91 days earlier. One class of common; the others are preferred.
- Size: 0.997 of the average (10,444,291,000), 0.995 of the count before (10,468,545,156).
- Close: 14.14 (before 13.53, after 13.96). Figure 147,232,462,547.94.
- **agrees**

## All 20

| id | key | as-of day | lab, $bn | hand, $bn | ratio | verdict | note |
|---|---|---|---:|---:|---:|---|---|
| S01 | STX | 2025-09-30 | 50.205 | 50.205 | 1.0000 | agrees | |
| S02 | MET | 2020-04-30 | 33.043 | 33.043 | 1.0000 | agrees | |
| S03 | CCL | 2026-03-31 | 32.065 | 32.065 | 1.0000 | agrees, with a doubt | Carnival plc's shares left out; about 10% low |
| S04 | NDAQ | 2026-11-30 | 60.702 | 60.702 | 1.0000 | agrees | no bar after the day |
| S05 | KEY | 2026-11-30 | 21.479 | 21.479 | 1.0000 | agrees | no bar after the day |
| S06 | PCAR | 2025-09-30 | 51.628 | 51.628 | 1.0000 | agrees | |
| S07 | CHTR | 2024-03-28 | 43.305 | 43.305 | 1.0000 | agrees | average, 180 days old; about 1.8% above the implied fourth quarter |
| S08 | ROST | 2016-12-30 | 25.854 | 25.854 | 1.0000 | agrees | |
| S09 | UPS | 2018-10-31 | 92.157 | 92.157 | 1.0000 | agrees | average; filed the evening before |
| S10 | AMZN | 2024-05-31 | 1,836.145 | 1,836.145 | 1.0000 | agrees | |
| S11 | EXPE | 2017-11-30 | 18.631 | 18.631 | 1.0000 | agrees | average |
| S12 | CRM | 2019-05-31 | 116.737 | 116.737 | 1.0000 | agrees | acceptance time not on disk |
| S13 | CAH | 2017-11-30 | 18.945 | 18.945 | 1.0000 | agrees, with a doubt | last year's count filed again; 1% to 2% high |
| S14 | ON | 2022-12-30 | 26.970 | 26.970 | 1.0000 | agrees | |
| S15 | GLW | 2016-11-30 | 22.858 | 22.858 | 1.0000 | agrees | 8% fall in the count is a buyback; acceptance time not on disk |
| S16 | REG | 2019-10-31 | 11.267 | 11.267 | 1.0000 | agrees | |
| S17 | PTC | 2022-05-31 | 13.631 | 13.631 | 1.0000 | agrees | |
| S18 | GILD | 2018-10-31 | 88.385 | 88.385 | 1.0000 | agrees | |
| S19 | GPN | 2022-11-30 | 28.062 | 28.062 | 1.0000 | agrees | |
| S20 | BAC | 2016-01-29 | 147.232 | 147.232 | 1.0000 | agrees | facts file carries another name; acceptance time not on disk |

## Could not be checked

- The first page of the report behind each count: none of the 20 is on disk.
- The acceptance time of three filings (S12, S15, S20). Each was filed a month or more before the as-of day.
- The second pull of closes for the ten rows before 10 November 2020.

## Seen in the same files, outside the 20

- CCL's cover count for 2021-01-14 is in the facts file as 932,485,510,000, a thousand times too large.
- CCL's average count for the quarter to 2022-08-31 is there as 1,185,000, a thousand times too small.
- These cover counts, too, repeat to the last share for two or more different days: CCL (2013, 2014 and three
  times in 2015), MET (2013), PTC (2013 and 2014) and GPN (2013). All describe days before 2016. A repeat of
  the kind in S13 can be found by looking for equal counts at different days.
