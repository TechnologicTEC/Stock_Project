# The 20 largest jumps the price does not explain, by hand

Worked by `research/reviews/market_caps/by_hand_rule.md` from the filings, facts files and closes on disk, with no code of the lab's and no call to any source. The rows are the list `jumps` in `research/reviews/market_caps/results/sample.json`, in its order.

In all 40 months the hand figure, following the lab's own rule, equals the lab's to 0.01%. What is in question is whether the count was the right one for the company on that day. In 16 of the 20 one side is wrong by 1.8 to 3 times, and the wrong count was in use in 44 member months, 40 of them on or before 2024-04-30. In 15 of the 44 the right count had already been filed and the lab was holding it as pending.

"Factor" is always over 1, with "too small" or "too big" beside it. It compares the count in use with the first count filed after the event (for J09, the count the 10-K gives for the day of the deal). 8-K items and report days are from the filing lists on disk; where the text of the 8-K is not on disk, item 2.01 shows that a deal was completed and does not name it.

## J01. VAL, sp400, 2019-03-29 to 2019-04-30

- By hand: 437,071,204 x 3.93 = $1.718bn, then 437,071,204 x 0.25 x 13.97 = $1.526bn. Both equal the lab's. Filings: 0000314808-19-000021 (10-K, filed 2019-02-28) and 0000314808-19-000021 (10-K, filed 2019-02-28).
- Both months use one count, 437,071,204. The 8-K filed 2019-04-11 (0001104659-19-020867, items 2.01 and 3.02, on disk at raw/edgar_phase1/filings_read) says every four shares became one, and that about 131.8 million Rowan shares had just become about 362.4 million of this company's old shares.
- Alpaca's typed list has the same split (ESV, 1 for 4, ex 2019-04-11). The close steps with it (raw/alpaca/phase1_2016_earlier: raw 3.93 against split-adjusted 15.72 on 2019-03-29; both 13.97 on 2019-04-30). So the split is handled rightly.
- The merger is not: (437.1 + 362.4) / 4 = 199.9 million by the 8-K, and the 10-Q filed 2019-05-02 has 197,536,254 at 2019-04-26. The lab has 109,267,801 on 2019-04-30.
- The sample file gives 1.0 as the split factor between the two months, so this jump is in the 20 partly because the sample read a price file without the split (raw/alpaca/phase1_2016/raw/VAL.json is a flat 112.99 at zero volume on these days, the bars of another company). The lab did not use that file.

**Verdict: known limit: the count from before a deal.** Wrong side: now, 1.81 times too small. Member months at the wrong level: 1 (2019-04-30), 1 in the window.

## J02. ARNC, sp500, 2017-01-31 to 2017-02-28

- By hand: 1,315,374,511 x 22.79 = $29.977bn, then 440,535,657 x 28.79 = $12.683bn. Both equal the lab's. Filings: 0001193125-16-664835 (10-Q, filed 2016-07-29) and 0001193125-17-062657 (10-K, filed 2017-02-28).
- The count in use to 2017-01-31 is 1,315,374,511 at 2016-07-22, from before the split. The 8-K filed 2016-10-07 (0001193125-16-733851) has shareholders approving 1 for 3; the 10-K filed 2017-02-28 (first pages on disk) says it took effect on 6 October 2016. The typed list has it under AA only (ex 2016-10-06, 1 for 3).
- Under AA the lab scales it: 438,458,170 shares and $12.59bn on 2016-10-31. The same company number then goes by ARNC, whose price file starts on 2016-11-01, after the split; nothing scales the count and it returns to 1,315,374,511.
- The 10-Q filed 2016-11-09 (0001193125-16-763784) already had 438,478,283 at 2016-11-07. The lab held it pending, because it is under half the last accepted count. So the right figure was on file for all three months.
- By hand on 2017-01-31: 438,478,283 x 22.79 = $9.99bn, against the lab's $29.98bn. The shares did not change; the figure is three times the company.
- The lab's README says a company number's counts can run across Alcoa, Arconic and Howmet, "each key with its own list". It does not say the result is three times too large.

**Verdict: a split not handled.** Wrong side: before, 3.0 times too big. Member months at the wrong level: 3 (2016-11-30, 2016-12-30, 2017-01-31), 3 in the window.

## J03. SBRA, sp400, 2017-10-31 to 2017-11-30

- By hand: 65,437,678 x 19.92 = $1.304bn, then 178,232,213 x 19.24 = $3.429bn. Both equal the lab's. Filings: 0001492298-17-000026 (10-Q, filed 2017-08-02) and 0001492298-17-000043 (10-Q, filed 2017-11-01).
- Count before: 65,437,678 at 2017-07-26. Count after: 178,232,213 at 2017-10-30 (balance sheet 175,832,213 at 2017-09-30).
- 8-K filed 2017-08-17 (0001193125-17-261061, report day 2017-08-17) has item 2.01; the last bar of CCP on disk is 2017-08-16. An S-4 was filed 2017-06-12. That CCP is the company bought is likely, but no text on disk says so.
- Two prospectus supplements (424B5) were filed on 2017-09-25 and 2017-09-26, so part of the rise is a share sale. Their text is not on disk.
- The factor is therefore smaller at first. Worked back from the third quarter's average (112,149,638), about 160 million shares were out on 2017-08-31: the lab is about 2.4 times too small then, and 2.7 times by 2017-09-29. The 2.4 is derived, not filed.
- The name joined the S&P 400 table on 2017-08-31, so every one of its first three months is wrong.

**Verdict: known limit: the count from before a deal.** Wrong side: before, 2.72 times too small. Member months at the wrong level: 3 (2017-08-31, 2017-09-29, 2017-10-31), 3 in the window.

## J04. COLB, sp400, 2023-04-28 to 2023-05-31

- By hand: 78,677,504 x 21.36 = $1.681bn, then 208,458,075 x 20.03 = $4.175bn. Both equal the lab's. Filings: 0000887343-23-000072 (10-K, filed 2023-02-24) and 0000887343-23-000220 (10-Q, filed 2023-05-09).
- Count before: 78,677,504 at 2023-01-31 (10-K filed 2023-02-24, days before the deal closed). Count after: 208,458,075 at 2023-05-01.
- 8-K filed 2023-03-01 (0001193125-23-056342, report day 2023-02-28) has item 2.01. The typed list has UMPQ into COLB at 0.5958, effective 2023-03-01; the last UMPQ bar on disk is 2023-02-28.
- The 10-Q's balance sheet has 208,429,244 at 2023-03-31, so the first wrong month is wrong by the whole 2.65 times.
- The name joined the S&P 400 table on 2023-03-31: its first two months are wrong.

**Verdict: known limit: the count from before a deal.** Wrong side: before, 2.65 times too small. Member months at the wrong level: 2 (2023-03-31, 2023-04-28), 2 in the window.

## J05. KRG, sp400, 2022-01-31 to 2022-02-28

- By hand: 84,546,649 x 20.88 = $1.765bn, then 218,945,844 x 21.93 = $4.801bn. Both equal the lab's. Filings: 0001286043-21-000109 (10-Q, filed 2021-08-06) and 0001286043-22-000024 (10-K, filed 2022-02-28).
- Count before: 84,546,649 at 2021-08-03. 8-K filed 2021-10-22 (0001104659-21-129010) has item 2.01; the typed list has RPAI into KRG at 0.623, effective 2021-10-22.
- The 10-Q filed 2021-11-05 (0001286043-21-000126) has 219,017,936 on its cover at 2021-11-03. Its balance sheet, at 2021-09-30, still has 84,575,441. The new level is over 2 times the old, the other source disagrees, and the lab holds it.
- So three of the four wrong months (November to January) come after the right count was filed. It is accepted with the 10-K of 2022-02-28.
- The name joined the S&P 400 table on 2021-10-29: its first four months are wrong.

**Verdict: known limit: the count from before a deal.** Wrong side: before, 2.59 times too small. Member months at the wrong level: 4 (2021-10-29, 2021-11-30, 2021-12-31, 2022-01-31), 4 in the window.

## J06. CHX, sp400, 2020-07-31 to 2020-08-31

- By hand: 77,505,318 x 9.51 = $0.737bn, then 199,808,901 x 10.24 = $2.046bn. Both equal the lab's. Filings: 0001723089-20-000066 (10-Q, filed 2020-05-11) and 0001723089-20-000138 (10-Q, filed 2020-08-07).
- Count before: 77,505,318 at 2020-05-07. Count after: 199,808,901 at 2020-08-03; the same 10-Q's balance sheet has 199,800,000 at 2020-06-30.
- 8-K filed 2020-06-04 (0001193125-20-159803, report day 2020-06-03) has item 2.01. SEC's former name for the number is Apergy Corp to 2020-06-03. S-4/As were filed in April 2020.
- The balance sheet shows the new shares were out on the first wrong day, 2020-06-30.

**Verdict: known limit: the count from before a deal.** Wrong side: before, 2.58 times too small. Member months at the wrong level: 2 (2020-06-30, 2020-07-31), 2 in the window.

## J07. IFF, sp500, 2021-04-30 to 2021-05-28

- By hand: 106,933,358 x 142.17 = $15.203bn, then 248,919,878 x 141.67 = $35.264bn. Both equal the lab's. Filings: 0000051253-20-000055 (10-Q, filed 2020-11-09) and 0000051253-21-000025 (10-Q, filed 2021-05-10).
- Count before: 106,933,358 at 2020-10-30. 8-K filed 2021-02-04 (0001193125-21-027533, report day 2021-02-01) has item 2.01. The facts file has 141,740,461 shares issued for acquisitions in the first quarter of 2021 (10-Q 0000051253-21-000025).
- The 10-K filed 2021-02-22 (0000051253-21-000011) has 248,726,256 on its cover at 2021-02-15. Its balance sheet is of 2020-12-31 (106,937,990), so the other source disagrees and the lab holds the new count.
- So in all three wrong months the right count was already filed: $14.5bn, $14.9bn and $15.2bn where the filed count gives $33.7bn, $34.7bn and $35.4bn.

**Verdict: known limit: the count from before a deal.** Wrong side: before, 2.33 times too small. Member months at the wrong level: 3 (2021-02-26, 2021-03-31, 2021-04-30), 3 in the window.

## J08. CAA, sp400, 2016-01-29 to 2016-02-29

- By hand: 276,312,411 x 32.49 = $8.977bn, then 121,292,793 x 30.34 = $3.680bn. Both equal the lab's. Filings: 0000878560-15-000109 (10-Q, filed 2015-07-31) and 0000878560-16-000190 (10-K, filed 2016-02-29).
- Count before: 276,312,411 at 2015-07-30. Count after: 121,292,793 at 2016-02-26. 8-K filed 2015-10-05 (0001193125-15-337611, report day 2015-10-01) has items 2.01, 3.03 and 5.03. The annual report filed in 2017 (first pages on disk) dates the Ryland merger to 1 October 2015.
- The split's ratio, from the facts file: the average for the first quarter of 2015 is 273,635,605 as first filed and 54,727,121 when filed again in May 2016, exactly 5 to 1.
- The price files start in January 2016, so this split is in no price file's list, and it is not in split_list_fixes.csv. (The README says three two-for-one splits of 2015 were added by hand; this one was not.)
- The 10-Q filed 2015-11-05 (0000878560-15-000156) already had 121,017,696 at 2015-11-04. The lab held it pending: its balance sheet, at 2015-09-30, has 55,444,065, after the split and before the merger.
- By hand on 2016-01-29: 121,017,696 x 32.49 = $3.93bn, against the lab's $8.98bn. 2015-12-31 was also a member month but has no close and no market cap.

**Verdict: a split not handled.** Wrong side: before, 2.28 times too big. Member months at the wrong level: 1 (2016-01-29), 1 in the window.

## J09. JCI, sp500, 2016-10-31 to 2016-11-30

- By hand: 426,224,367 x 40.32 = $17.185bn, then 936,718,105 x 44.98 = $42.134bn. Both equal the lab's. Filings: 0000833444-16-000197 (10-Q, filed 2016-07-29) and 0000833444-16-000216 (10-K, filed 2016-11-23).
- Count before: 426,224,367 at 2016-07-22, filed by the number when it was Tyco International plc (SEC's former name, to 2016-09-07). Count after: 936,718,105 at 2016-10-31.
- 8-K filed 2016-09-06 (0001104659-16-143068, on disk): the merger was consummated on 2 September 2016, after a 0.955-for-one consolidation of Tyco's shares. The 10-K filed 2016-11-23 has 935,500,000 shares outstanding at 2016-09-02.
- The count in use misses the new shares. It is also not scaled by 0.955 (split_list_fixes.csv: scaling "none"), which alone would make it 4.7% too large.
- By hand on 2016-10-31: 935,500,000 x 40.32 = $37.7bn, against the lab's $17.2bn.
- Apart from this jump: on the as-of days 2016-01-29 to 2016-08-31 (8 member months, all in the window) the table multiplies Tyco's count by the close of the old Johnson Controls, another company (0000053669, whose facts are not on disk). research/workstreams/phase_2/filed_for_rulings.csv says so and rules its market cap "blank", but the universe table read here still shows a figure ($18.70bn on 2016-08-31). These 8 are not in the counts below.

**Verdict: known limit: the count from before a deal.** Wrong side: before, 2.19 times too small. Member months at the wrong level: 2 (2016-09-30, 2016-10-31), 2 in the window.

## J10. CHFC, sp400, 2019-10-31 to 2019-11-29

- By hand: 71,558,755 x 39.59 = $2.833bn, then 153,406,792 x 42.49 = $6.518bn. Both equal the lab's. Filings: 0000019612-19-000170 (10-Q, filed 2019-07-31) and 0000019612-19-000218 (10-Q, filed 2019-11-12).
- Count before: 71,558,755 at 2019-07-26. Count after: 153,406,792 at 2019-11-08.
- 8-K filed 2019-08-01 (0000019612-19-000187) has items 2.01, 3.03 and 5.03. SEC's former name for the number is Chemical Financial Corp to 2019-08-01. The last bar of the old TCF on disk is 2019-07-31.
- The 10-Q's facts have 153,500,000 shares at 2019-08-01, so all three months are wrong by the whole 2.1 times. The month before, 2019-07-31, is right.

**Verdict: known limit: the count from before a deal.** Wrong side: before, 2.14 times too small. Member months at the wrong level: 3 (2019-08-30, 2019-09-30, 2019-10-31), 3 in the window.

## J11. CZR, sp400, 2020-07-31 to 2020-08-31

- By hand: 77,816,973 x 31.05 = $2.416bn, then 160,833,608 x 45.8 = $7.366bn. Both equal the lab's. Filings: 0001564590-20-024352 (10-Q, filed 2020-05-11) and 0001590895-20-000007 (10-Q, filed 2020-08-06).
- Count before: 77,816,973 at 2020-05-06. Count after: 160,833,608 at 2020-07-31, the very day of the wrong month, filed 2020-08-06.
- 8-K filed 2020-07-21 (0001193125-20-196232) has item 2.01; the typed list has the old CZR taken at 0.30846 of a share plus cash, effective 2020-07-20. SEC's former name for the number is Eldorado Resorts, Inc. to 2020-07-17.
- By hand on 2020-07-31: 160,833,608 x 31.05 = $4.99bn, against $2.42bn.
- Two smaller gaps of the same kind, not counted below: on 2020-06-30 the balance sheet has 98,565,678 against the 77,816,973 in use (1.27 times too small, after the share sale of June 2020), and on 2020-10-30 the next cover count, dated that day, is 208,277,138 against 160,833,608 (1.30 times too small, after the sale of 30 September 2020).

**Verdict: known limit: the count from before a deal.** Wrong side: before, 2.07 times too small. Member months at the wrong level: 1 (2020-07-31), 1 in the window.

## J12. LDOS, sp400, 2016-10-31 to 2016-11-30

- By hand: 72,800,585 x 41.57 = $3.026bn, then 150,363,756 x 51.2 = $7.699bn. Both equal the lab's. Filings: 0001336920-16-000108 (10-Q, filed 2016-07-29) and 0001336920-16-000126 (10-Q, filed 2016-11-04).
- Count before: 72,800,585 at 2016-07-19. Count after: 150,363,756 at 2016-10-25; balance sheet 150 million at 2016-09-30.
- The day: the third quarter's average is 112 million, which puts the new shares out for about half of a 91-day quarter, so from about 16 August. The same 10-Q cuts its option figures at 2016-08-15 / 2016-08-16 and states a share price for 2016-08-16.
- The filing list on disk for this number starts on 2020-03-04 (its older page is not on disk) and no 8-K of 2016 is on disk. So the deal itself cannot be named from disk. Likely the merger with a Lockheed Martin business paid in shares (NOT on disk, unverified).

**Verdict: known limit: the count from before a deal.** Wrong side: before, 2.07 times too small. Member months at the wrong level: 3 (2016-08-31, 2016-09-30, 2016-10-31), 3 in the window.

## J13. LOGM, sp400, 2017-04-28 to 2017-05-31

- By hand: 25,486,892 x 113.0 = $2.880bn, then 52,625,213 x 111.0 = $5.841bn. Both equal the lab's. Filings: 0001193125-16-750730 (10-Q, filed 2016-10-28) and 0001193125-17-159878 (10-Q, filed 2017-05-05).
- Count before: 25,486,892 at 2016-10-24. 8-K filed 2017-02-01 (0001193125-17-027557) has item 2.01, after S-4 filings from September 2016. Its text is not on disk, and its report day (2017-01-26) is that of its first event, so the closing day is known only as on or before 2017-02-01.
- The 10-K filed 2017-03-01 (0001193125-17-063977) has 52,572,017 on its cover at 2017-02-24. Its balance sheet is of 2016-12-31 (25,552,000), so the lab holds the new count. It is accepted with the 10-Q of 2017-05-05.
- So two of the three wrong months come after the right count was filed.
- The name joined the S&P 400 table on 2017-02-28: its first three months are wrong.

**Verdict: known limit: the count from before a deal.** Wrong side: before, 2.06 times too small. Member months at the wrong level: 3 (2017-02-28, 2017-03-31, 2017-04-28), 3 in the window.

## J14. IR, sp500, 2020-07-31 to 2020-08-31

- By hand: 205,211,761 x 31.59 = $6.483bn, then 417,059,081 x 35.06 = $14.622bn. Both equal the lab's. Filings: 0001140361-20-004146 (10-K, filed 2020-02-26) and 0001140361-20-017479 (10-Q, filed 2020-08-04).
- Count before: 205,211,761 at 2020-02-19, from the 10-K filed 2020-02-26, days before the deal.
- 8-K filed 2020-03-04 (0001140361-20-004816, on disk): each SpinCo share became 0.8824 of a share of this company, and afterwards about 50.1% of the shares were held by the other side's holders. SEC's former name for the number is Gardner Denver Holdings, Inc. to 2020-02-26.
- The 8-K dates the deal's completion to 29 February 2020, and the typed list changes the symbol from GDI to IR on 2020-03-02, both before the first wrong month.
- The 10-Q filed 2020-05-15 (0001140361-20-011736) has 416,592,698 at 2020-05-13. That is 2.03 times the last count, just over the line of 2, and no balance-sheet count exists to agree, so the lab holds it until the 10-Q of 2020-08-04.
- So three of the five wrong months come after the right count was filed. The name joined the S&P 500 table on 2020-03-31: its first five months are wrong ($5.1bn to $6.5bn where the filed count gives $10.3bn to $13.2bn).

**Verdict: known limit: the count from before a deal.** Wrong side: before, 2.03 times too small. Member months at the wrong level: 5 (2020-03-31, 2020-04-30, 2020-05-29, 2020-06-30, 2020-07-31), 5 in the window.

## J15. UAA, sp500, 2016-03-31 to 2016-04-29

- By hand: 215,743,000 x 84.83 = $18.301bn, then 433,626,000 x 40.8 = $17.692bn. Both equal the lab's. Filings: 0001336917-15-000050 (10-Q, filed 2015-11-04) and 0001336917-16-000077 (10-Q, filed 2016-04-29).
- Counts: the average for the third quarter of 2015, 215,743,000, and for the first quarter of 2016, 433,626,000 (restated for the class C shares). The 10-Q filed 2016-04-29 (its data file is on disk) says class C "was issued through a stock dividend on a one-for-one basis" and distributed on 7 April 2016.
- The count is on the right side of the hand-out in both months. It was close: the 10-Q was accepted at 20:16 UTC (4:16pm New York) on the as-of day itself.
- The close is in doubt. For 2016-04-29 the file UAA has 40.80 and the file UA (raw/alpaca/phase1_2016_earlier/raw/UAA.json, asked as UA) has 43.94. On 2016-12-06 / 2016-12-07 the two files cross: UAA goes 25.41 to 32.27, UA goes 30.94 to 27.03. Read crosswise (30.94 to 32.27, and 25.41 to 27.03) both are smooth. The UA file is the dearer on 166 of 169 days from 2016-04-08 to 2016-12-06, and the UAA file on 268 of 268 days from 2016-12-07 to the end of 2017.
- So up to 2016-12-06 the UAA file looks like the class C share, and the class A share is in the UA file. research/workstreams/phase-1/aliases_2016_2021.csv agrees: the index log adds class C as UA.C on 2016-04-08, so class A was still UA. price_pieces.csv calls the UAA file "class A under UAA" from 2016-04-08. No filing on disk states the day the symbols changed, so this rests on the prices.
- Size of it: half the shares at each close gives $18.37bn on 2016-04-29 against the lab's $17.69bn, 3.7% low. The count is not wrong, so no month is counted below. The as-of days with this close and a market cap are 2016-04-29 to 2016-11-30, 8 member months, all in the window.
- The step in the UAA file on 2016-12-07 is not a move of either class. Anything that reads that file across the day takes it as one.

**Verdict: other: the change of count is real and both counts are right, but the close of the later month appears to be the class C share's.** Wrong side: now, by the close only.

## J16. NEOG, sp400, 2022-12-30 to 2023-01-31

- By hand: 107,837,730 x 15.23 = $1.642bn, then 216,154,283 x 21.41 = $4.628bn. Both equal the lab's. Filings: 0001193125-22-255421 (10-Q, filed 2022-09-30) and 0001193125-23-004875 (10-Q, filed 2023-01-09).
- Count before: 107,837,730 at 2022-08-31, on the 10-Q filed 2022-09-30. Count after: 216,154,283 at 2022-11-30, filed 2023-01-09.
- 8-K filed 2022-09-01 (0001140361-22-032001, report day 2022-09-01) has item 2.01. The average for the company's second fiscal quarter (from 2022-09-01) is 216,134,000, so the new shares were out from the first day.
- A cover page filed a month after the deal still gave the count from the day before it. Here "until the next count is filed" is not enough: a count was filed after the deal and was still the old one, so the error lasts four months. The new level is 2.004 times the old and was accepted at once because the balance sheet agrees.

**Verdict: known limit: the count from before a deal.** Wrong side: before, 2.0 times too small. Member months at the wrong level: 4 (2022-09-30, 2022-10-31, 2022-11-30, 2022-12-30), 4 in the window.

## J17. WBS, sp400, 2022-01-31 to 2022-02-28

- By hand: 90,588,670 x 56.81 = $5.146bn, then 179,590,244 x 60.21 = $10.813bn. Both equal the lab's. Filings: 0000801337-21-000035 (10-Q, filed 2021-11-03) and 0000801337-22-000011 (10-K, filed 2022-02-25).
- Count before: 90,588,670 at 2021-10-29. Count after: 179,590,244 at 2022-02-18 (10-K filed 2022-02-25).
- 8-K filed 2022-02-01 (0001567619-22-002141, report day 2022-01-31) has item 2.01; the typed list has STL into WBS at 0.463, effective 2022-01-31.
- STL still has a bar on 2022-01-31 (26.29, 24.7 million shares), so at that day's close the two companies still traded apart. The figure for 2022-01-31 is right at the close. The hour of the deal is not on disk; if the day is counted as after the deal, this is one more wrong month (1.98 times too small).

**Verdict: a real change, both right.** Neither figure is wrong.

## J18. RYN, sp400, 2026-01-30 to 2026-02-27

- By hand: 153,899,831 x 22.74 = $3.500bn, then 302,298,328 x 21.49 = $6.496bn. Both equal the lab's. Filings: 0000052827-25-000187 (10-Q, filed 2025-11-07) and 0000052827-26-000036 (10-K, filed 2026-02-23).
- Count before: 153,899,831 at 2025-10-31. Count after: 302,298,328 at 2026-02-13 (10-K filed 2026-02-23).
- 8-K 0001193125-26-032194 (report day 2026-01-30, accepted 23:29 UTC that day, 6:29pm New York, dated 2026-02-02) has item 2.01; the typed list has PCH into RYN at 1.8185 plus cash, effective 2026-02-02. PCH still has a bar on 2026-01-30 (41.73).
- So at the close of 2026-01-30 the old count was the right one. The new count was in use by the next as-of day.

**Verdict: a real change, both right.** Neither figure is wrong.

## J19. PNFP, sp400, 2026-04-30 to 2026-05-29

- By hand: 77,661,626 x 98.94 = $7.684bn, then 151,106,812 x 97.74 = $14.769bn. Both equal the lab's. Filings: 0002082866-26-000018 (10-K, filed 2026-03-02) and 0002082866-26-000043 (10-Q, filed 2026-05-06).
- Two companies merged into a new one on 1 January 2026: 8-K12B filed 2026-01-02 (0001140361-26-000050, on disk), 0.5237 of a new share for each Synovus share and one for one for the old Pinnacle.
- January and February use 77,575,457 at 2025-10-31, filed by the old number (0001115055). March and April use 77,661,626 at 2025-12-31, from the first 10-K under the new number, filed 2026-03-02. That report says its figures are of "Legacy Pinnacle ... as of December 31, 2025", the day before the merger.
- The first quarter's average is 150,998,000 (10-Q filed 2026-05-06), so the new shares were out for the whole quarter.
- As in J16, a count filed after the deal was still the one from before it. All four months are after the test window.

**Verdict: known limit: the count from before a deal.** Wrong side: before, 1.95 times too small. Member months at the wrong level: 4 (2026-01-30, 2026-02-27, 2026-03-31, 2026-04-30), 0 in the window.

## J20. LUMN, sp500, 2017-10-31 to 2017-11-30

- By hand: 549,609,275 x 18.99 = $10.437bn, then 1,069,003,333 x 14.59 = $15.597bn. Both equal the lab's. Filings: 0000018926-17-000055 (10-Q, filed 2017-08-07) and 0000018926-17-000074 (10-Q, filed 2017-11-09).
- Count before: 549,609,275 at 2017-07-27 (the balance sheet at 2017-09-30 has 549,654,000). Count after: 1,069,003,333 at 2017-11-02, filed 2017-11-09.
- 8-K filed 2017-11-01 (0001193125-17-329388, report day 2017-11-01) has item 2.01. The as-of day before it is 2017-10-31.
- Both months are right: the old count was true on 2017-10-31 and the new one was on file by 2017-11-30.

**Verdict: a real change, both right.** Neither figure is wrong.

## All 20

| Id | Index | Key | As-of day of the jump | Before, $bn | After, $bn | What moved the count | Wrong side and factor | Member months wrong | In the window | Right count filed but held | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| J01 | sp400 | VAL | 2019-04-30 | 1.72 | 1.53 | the same filed count in both months, divided by four for the reverse split of 11 April 2019; the shares issued in the merger of the same day are not in it | now, 1.81x too small | 1 | 1 | 0 | known limit: the count from before a deal |
| J02 | sp500 | ARNC | 2017-02-28 | 29.98 | 12.68 | a 1-for-3 reverse split that the lab applies under the key AA and loses when the key becomes ARNC | before, 3.0x too big | 3 | 3 | 3 | a split not handled |
| J03 | sp400 | SBRA | 2017-11-30 | 1.30 | 3.43 | a merger paid in shares, then a share sale in late September 2017; both reach the count with the 10-Q of 2017-11-01 | before, 2.72x too small | 3 | 3 | 0 | known limit: the count from before a deal |
| J04 | sp400 | COLB | 2023-05-31 | 1.68 | 4.18 | a merger paid in shares | before, 2.65x too small | 2 | 2 | 0 | known limit: the count from before a deal |
| J05 | sp400 | KRG | 2022-02-28 | 1.77 | 4.80 | a merger paid in shares; the next count was filed in a fortnight and then held pending until the filing after it | before, 2.59x too small | 4 | 4 | 3 | known limit: the count from before a deal |
| J06 | sp400 | CHX | 2020-08-31 | 0.74 | 2.05 | a merger paid in shares | before, 2.58x too small | 2 | 2 | 0 | known limit: the count from before a deal |
| J07 | sp500 | IFF | 2021-05-28 | 15.20 | 35.26 | a merger paid in shares; the 10-K gave the new count three weeks later and it was held pending | before, 2.33x too small | 3 | 3 | 3 | known limit: the count from before a deal |
| J08 | sp400 | CAA | 2016-02-29 | 8.98 | 3.68 | a 1-for-5 reverse split and a merger paid in shares, both on 1 October 2015; neither is in the count until the 10-K of 2016-02-29 | before, 2.28x too big | 1 | 1 | 1 | a split not handled |
| J09 | sp500 | JCI | 2016-11-30 | 17.19 | 42.13 | a merger paid in shares, with a 0.955-for-1 consolidation of Tyco's own shares | before, 2.19x too small | 2 | 2 | 0 | known limit: the count from before a deal |
| J10 | sp400 | CHFC | 2019-11-29 | 2.83 | 6.52 | a merger paid in shares | before, 2.14x too small | 3 | 3 | 0 | known limit: the count from before a deal |
| J11 | sp400 | CZR | 2020-08-31 | 2.42 | 7.37 | a merger paid partly in shares, and a share sale in June 2020 | before, 2.07x too small | 1 | 1 | 0 | known limit: the count from before a deal |
| J12 | sp400 | LDOS | 2016-11-30 | 3.03 | 7.70 | about 77 million new shares in mid-August 2016, first counted in the 10-Q of 2016-11-04 | before, 2.07x too small | 3 | 3 | 0 | known limit: the count from before a deal |
| J13 | sp400 | LOGM | 2017-05-31 | 2.88 | 5.84 | a merger paid in shares; the 10-K gave the new count and it was held pending | before, 2.06x too small | 3 | 3 | 2 | known limit: the count from before a deal |
| J14 | sp500 | IR | 2020-08-31 | 6.48 | 14.62 | a merger paid in shares; the next 10-Q gave the new count and it was held pending | before, 2.03x too small | 5 | 5 | 3 | known limit: the count from before a deal |
| J15 | sp500 | UAA | 2016-04-29 | 18.30 | 17.69 | one new class C share handed out for each class A and class B share on 7 April 2016, which doubles the count and roughly halves the close | now, by the close only (about 3.7% low) | 0 | 0 | 0 | other: the change of count is real and both counts are right, but the close of the later month appears to be the class C share's |
| J16 | sp400 | NEOG | 2023-01-31 | 1.64 | 4.63 | a merger paid in shares, one day after the day the 10-Q's cover count describes | before, 2.0x too small | 4 | 4 | 0 | known limit: the count from before a deal |
| J17 | sp400 | WBS | 2022-02-28 | 5.15 | 10.81 | a merger paid in shares, dated the as-of day itself | neither | 0 | 0 | 0 | a real change, both right |
| J18 | sp400 | RYN | 2026-02-27 | 3.50 | 6.50 | a merger paid in shares, reported for the evening of the as-of day | neither | 0 | 0 | 0 | a real change, both right |
| J19 | sp400 | PNFP | 2026-05-29 | 7.68 | 14.77 | a merger paid in shares into a new company number; the new number's first cover count is still that of the old company | before, 1.95x too small | 4 | 0 | 0 | known limit: the count from before a deal |
| J20 | sp500 | LUMN | 2017-11-30 | 10.44 | 15.60 | a merger paid in shares on the day after the as-of day | neither | 0 | 0 | 0 | a real change, both right |
| Total | | | | | | | | 44 | 40 | 15 | |
